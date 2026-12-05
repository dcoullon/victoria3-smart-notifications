"""Production buildings and methods ranked at prices observed in real games.

    python tools/pm_rank_prices.py                 # all three price sets
    python tools/pm_rank_prices.py --check         # base prices: must match base-price-pass.md

The base-price pass (tools/pm_economics_explore.py, base-price-pass.md) ranks
everything at base prices. Real prices sit far from base for some goods
(plantations at 0.34 to 0.56 of base revenue in the 1885 Spain run), so this
reruns the same three questions at prices the observer logged:

1. Which buildings are best: the max-GDP method combination per building, by
   GDP per level, per construction point and per 1,000 workers.
2. Which method steps make the biggest jumps over the previous method.
3. Which steps are bad: GDP down or flat at those prices with no workers
   freed (law-gated labour regimes excluded, they are not optimisation).

GDP follows the rule observed 2026-12-04 (insights.md, How the game counts
GDP): output minus inputs at market prices, a loss counting as zero.

Price sets: for each good, the median market price over the 10 largest
markets by GDP in one yearly snapshot. Early: Feb 1836 and Feb 1841 (Lucca
run, 2026-12-04). Late: Feb 1885 (Spain run, 2026-12-04). Tech cap per set:
era 1 for 1836, era 2 for 1841, era 4 for 1885 (an assumption about what is
researched by then, stated in the output).

Acceptance (2026-12-04): --check reproduces the base-price pass (tobacco
plantation 2,160 GDP per level and 432 per 1,000 workers at era 3; chemical
plant 1,500); every observed price sits inside 0.25x to 1.75x base; each
table prints for each price set.

Does not write steps.json (pm_economics_explore.py owns it).
"""
import argparse
import itertools
import statistics
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pm_economics as E  # noqa: E402

LOGS = Path.home() / "OneDrive/Documents/Paradox Interactive/Victoria 3/logs"
RUNS = {  # label -> (log folder, snapshot date, tech era cap)
    "1836": ("pme_run_2026-12-04_lucca", "February 1, 1836", 1),
    "1841": ("pme_run_2026-12-04_lucca", "February 1, 1841", 2),
    "1885": ("pme_run_2026-12-04", "February 1, 1885", 4),
}
ERA = {f"era_{i}": i for i in range(1, 6)}
LABOUR = ("exploitation", "working_conditions", "slave", "labour")

g = E.Game(E.DEFAULT_GAME)
BASE = dict(g.goods)


def era_of(techs):
    return max([ERA.get(g.tech_era(t), 0) for t in techs] or [0])


def load_buildings():
    out = {}
    for bname, b in g.buildings.items():
        bg = E.get(b, "building_group")
        chain = g.bg_root(bg)
        if not bg or (bg not in E.KEEP_BG and any(x in E.SKIP_BG for x in chain)):
            continue
        if bg in ("bg_construction", "bg_bureaucracy"):
            continue
        groups = []
        for pmg in E.bare(E.get(b, "production_method_groups")):
            pms = []
            for p in E.bare(E.get(g.pmgs.get(pmg, []), "production_methods")):
                goods, staff, _ = g.pm_effects(p)
                ul = g.pm_unlock(p)
                pms.append(dict(pm=p, goods=goods, staff=staff, techs=ul["techs"],
                                laws=ul["laws"] + ul["principles"], era=era_of(ul["techs"])))
            if pms:
                groups.append((pmg, E.group_kind(pmg), pms))
        cost = E.get(b, "required_construction")
        out[bname] = dict(bg=bg, groups=groups, cp=g.svals.get(cost, E.num(cost)),
                          era=era_of(E.bare(E.get(b, "unlocking_technologies"))))
    return out


def gdp(goods, prices):
    """Output minus inputs at these prices, floored at zero (the game's rule)."""
    return max(0.0, E.value(goods, prices))


def combos(B, cap):
    sets = []
    for pmg, kind, pms in B["groups"]:
        if any(x in pmg for x in LABOUR):
            # law-neutral labour: the default method (the last one is radio stations for tobacco)
            sets.append([next((p for p in pms if "default" in p["pm"]), pms[-1])])
            continue
        ok = [p for p in pms if p["era"] <= cap and not p["laws"]] or [pms[0]]
        sets.append(ok)
    for c in itertools.product(*sets):
        goods, staff = defaultdict(float), defaultdict(float)
        for p in c:
            for k, v in p["goods"].items():
                goods[k] += v
            for k, v in p["staff"].items():
                staff[k] += v
        yield c, goods, staff


def rank(buildings, prices, cap):
    rows = []
    for bname, B in buildings.items():
        if B["era"] > cap:
            continue
        best = None
        for c, goods, staff in combos(B, cap):
            v = gdp(goods, prices)
            hd = sum(staff.values())
            rec = dict(b=bname[9:], gdp=v, hd=hd, per1k=v / hd * 1000 if hd else 0,
                       percp=v / B["cp"] if B["cp"] else 0, combo=[p["pm"] for p in c])
            if best is None or rec["gdp"] > best["gdp"]:
                best = rec
        if best:
            rows.append(best)
    return rows


def steps(buildings, prices, cap):
    out = []
    for bname, B in buildings.items():
        for pmg, kind, pms in B["groups"]:
            if any(x in pmg for x in LABOUR) or kind == "transport":
                continue
            for a, b in zip(pms, pms[1:]):
                if b["era"] > cap or b["laws"]:
                    continue
                dg = defaultdict(float)
                for k, v in b["goods"].items():
                    dg[k] += v
                for k, v in a["goods"].items():
                    dg[k] -= v
                d = E.value(dg, prices)
                base_a = E.value(a["goods"], prices)
                dst = sum(b["staff"].values()) - sum(a["staff"].values())
                out.append(dict(b=bname[9:], kind=kind, step=f"{a['pm']} -> {b['pm']}", era=b["era"],
                                d=d, rel=(d / base_a) if base_a > 0 else None, dst=dst))
    return out


def observed_prices(folder, date):
    """Median market price per good over the 10 largest markets by GDP."""
    import pme_obs_report as R
    log = R.Log(R.read(R.log_files(LOGS / folder)))
    snap = next((i for i, (d, _) in enumerate(log.snaps) if d == date), None)
    if snap is None:
        sys.exit(f"no snapshot dated {date} in {folder}: have {[d for d, _ in log.snaps]}")
    mk = [m for (s, _), m in log.markets.items() if s == snap and m.get("prices")]
    mk.sort(key=lambda m: -(m.get("gdp2") or m.get("gdp") or 0))
    top = mk[:10]
    prices = {}
    for good in BASE:
        xs = [m["prices"][good] for m in top if m["prices"].get(good)]
        prices[good] = statistics.median(xs) if xs else BASE[good]
    bad = [k for k, v in prices.items() if BASE[k] and not 0.25 - 1e-6 <= v / BASE[k] <= 1.75 + 1e-6]
    if bad:
        sys.exit(f"prices outside 0.25x to 1.75x base: {bad}")
    return prices, [m.get("owner") for m in top]


def show(label, prices, cap, buildings, n=12):
    rows = rank(buildings, prices, cap)
    print(f"\n######## {label}: techs up to era {cap}")
    print("\n1. Best buildings, max-GDP methods, by GDP per construction point")
    print(f"{'building':<26}{'GDP/lvl':>8}{'per pt':>8}{'per 1k wkr':>11}")
    for r in sorted(rows, key=lambda r: -r["percp"])[:n]:
        print(f"{r['b']:<26}{r['gdp']:>8.0f}{r['percp']:>8.2f}{r['per1k']:>11.0f}")
    print(f"... bottom 5: " + ", ".join(f"{r['b']} {r['percp']:.2f}" for r in sorted(rows, key=lambda r: r["percp"])[:5]))
    st = steps(buildings, prices, cap)
    up = [s for s in st if s["kind"] in ("base", "secondary")]
    print("\n2. Biggest jumps over the previous method (GDP per level)")
    for s in sorted(up, key=lambda s: -s["d"])[:n]:
        rel = f"{s['rel']*100:+.0f}%" if s["rel"] is not None else "from 0"
        print(f"  {s['b']:<24}{s['step']:<62}{s['d']:+7.0f} {rel:>7} staff {s['dst']:+.0f}")
    bad = [s for s in st if s["d"] <= 0 and s["dst"] >= 0]
    print(f"\n3. Bad steps: GDP down or flat, no workers freed ({len(bad)})")
    for s in sorted(bad, key=lambda s: s["d"]):
        print(f"  {s['b']:<24}{s['step']:<62}{s['d']:+7.0f} staff {s['dst']:+.0f}")
    return rows, st


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", action="store_true", help="base prices only, compare to base-price-pass.md")
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    buildings = load_buildings()
    if a.check:
        rows = {r["b"]: r for r in rank(buildings, BASE, 3)}
        for b, want_gdp, want_1k in (("tobacco_plantation", 2160, 432), ("chemical_plant", 1500, 300)):
            got = rows[b]
            ok = round(got["gdp"]) == want_gdp and round(got["per1k"]) == want_1k
            print(f"{b}: GDP/lvl {got['gdp']:.0f} (want {want_gdp}), per 1k {got['per1k']:.0f} (want {want_1k}) {'OK' if ok else 'MISMATCH'}")
        return
    for label, (folder, date, cap) in RUNS.items():
        prices, owners = observed_prices(folder, date)
        print(f"\n==== prices {date} ({folder}), median of: {', '.join(o or '?' for o in owners)}")
        far = sorted(((prices[k] / BASE[k], k) for k in BASE if BASE[k]), key=lambda x: x[0])
        print("cheapest vs base: " + ", ".join(f"{k} {r:.2f}" for r, k in far[:6]))
        print("dearest vs base:  " + ", ".join(f"{k} {r:.2f}" for r, k in far[-6:]))
        show(label, prices, cap, buildings)


if __name__ == "__main__":
    main()
