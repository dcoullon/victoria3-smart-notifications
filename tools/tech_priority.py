"""Tech priority for GDP: what each tech adds, weighted by where GDP actually is.

    python tools/tech_priority.py                 # tables by era and overall
    python tools/tech_priority.py --json <path>   # also write the scores (for the tech tree visual)

Score of a tech = the % of country GDP it adds if every building it improves
switches to the method it unlocks:

    sum over buildings b of  share_b x (gain per level / GDP per level of b)

- gain per level: the step from the previous method in the same group to the
  one the tech unlocks, at the era's observed prices (pm_rank_prices.py).
  Steps that lose GDP (automation) count 0 here; their value is in workers.
- GDP per level of b: its max-GDP method combination at the same prices.
- share_b: the building type's share of GDP in that era, from real
  countries (pm_lens1.py, docs/pm-economics/lens1.json).
- Direct throughput bonuses on a building type (cotton gin, sericulture)
  add share x bonus.

Per research point: score / the era's tech cost x 10,000.

Two weight sets: "ai" (AI economies, share set by tech era as below) and
"spain" (Damien's 1885 Spain, the only player economy logged so far, used for
every era). Economies of scale cap techs (mechanized workshops +10, shift work
+20) add the GDP the higher cap gives the buildings above it, from their real
levels (pm_lens1.py).

Mapping of tech eras to data [assumed]: era 1 techs use 1836 prices and
shares, era 2 uses 1841, eras 3 to 5 use 1885 prices and 1883-85 shares
(no mid-game data yet, so era 3 is the weakest estimate).

Not scored here, listed instead: techs that unlock a new building type (their
value is the construction view), construction-sector techs (lens 1's points
per money), and enablers (tax capacity, market access price impact,
companies, investment pool). Laws and companies are outcome 5.

Acceptance (2026-12-04): every scored tech traces to named steps (--json
keeps them); scores are % of GDP and sum per era is printed; reruns the
crude base-price ranking when shares are equal and prices are base
(--crude), which must put compression ignition, pumpjacks and watertube
boiler in its top 3 as base-price-pass.md section 8 does.
"""
import argparse
import json
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pm_economics as E  # noqa: E402
import pm_rank_prices as P  # noqa: E402

LENS1 = Path(__file__).resolve().parent.parent / "docs/pm-economics/lens1.json"
ERA_DATA = {1: ("1836", "1836"), 2: ("1841", "1841"), 3: ("1885", "1883-85"),
            4: ("1885", "1883-85"), 5: ("1885", "1883-85")}  # era -> (price set, share set)
ENABLER_KEYS = ("tax_capacity", "market_access_price_impact", "investment_pool", "construction",
                "minting", "dividends", "bureaucracy")

g = P.g


def era_num(t):
    return P.ERA.get(g.tech_era(t), 0)


def tech_mods(t):
    mods = E.get(g.techs.get(t, []), "modifier") or []
    return [(k, E.num(v)) for k, _, v in mods if k] if isinstance(mods, list) else []


EOS_TECH = {"mechanized_workshops": "20-30", "shift_work": "30-50"}  # +10 then +20 levels of cap


def score(buildings, prices_by_set, shares_by_set, crude=False, share_of_era=None, eos_gain=None):
    """share_of_era(era) -> share set name; eos_gain[set][cap step] -> % GDP."""
    share_of_era = share_of_era or (lambda e: ERA_DATA.get(e, ("1885", "1883-85"))[1])
    techs = defaultdict(lambda: dict(score=0.0, steps=[], unlocks=[], auto=0))
    ref = {}  # (set, building) -> best VA per level
    for ps, prices in prices_by_set.items():
        for cap in range(1, 6):
            for r in P.rank(buildings, prices, cap):
                ref[(ps, cap, r["b"])] = r["gdp"]
    for bname, B in buildings.items():
        b = bname[9:]
        for t in E.bare(E.get(g.buildings[bname], "unlocking_technologies")):
            techs[t]["unlocks"].append(b)
        for pmg, kind, pms in B["groups"]:
            if any(x in pmg for x in P.LABOUR) or kind == "transport":
                continue
            for a, p in zip(pms, pms[1:]):
                if p["laws"] or not p["techs"]:
                    continue
                for t in p["techs"]:
                    e = era_num(t)
                    ps, ss = ERA_DATA.get(e, ("1885", "1883-85"))[0], share_of_era(e)
                    if crude:
                        ps, ss = "base", "equal"
                    prices = prices_by_set[ps]
                    dg = defaultdict(float)
                    for k, v in p["goods"].items():
                        dg[k] += v
                    for k, v in a["goods"].items():
                        dg[k] -= v
                    d = E.value(dg, prices)
                    if d <= 0:
                        techs[t]["auto"] += 1
                        continue
                    if crude:
                        techs[t]["score"] += d
                        techs[t]["steps"].append((b, p["pm"], round(d)))
                        continue
                    va = ref.get((ps, max(e, B["era"]), b)) or 0
                    share = shares_by_set[ss].get(b, 0.0)
                    if va <= 0 or share <= 0:
                        continue
                    # Relative to the building's GDP per level BEFORE the step:
                    # the best combination minus this step's gain.
                    before = va - d if va - d > 0 else va
                    gain = share * d / before
                    techs[t]["score"] += gain
                    techs[t]["steps"].append((b, p["pm"], round(d), round(share * 100, 2), round(gain * 100, 3)))
    if not crude:
        for t in g.techs:
            for k, v in tech_mods(t):
                if k.startswith("building_") and k.endswith("_throughput_add"):
                    b = k[len("building_"):-len("_throughput_add")]
                    ss = share_of_era(era_num(t))
                    share = shares_by_set[ss].get(b, 0.0)
                    if share and b != "construction_sector":
                        techs[t]["score"] += share * v
                        techs[t]["steps"].append((b, k, v, round(share * 100, 2), round(share * v * 100, 3)))
        for t, step in EOS_TECH.items():
            ss = share_of_era(era_num(t))
            v = (eos_gain or {}).get(ss, {}).get(step, 0.0) / 100
            if v:
                techs[t]["score"] += v
                techs[t]["steps"].append(("economies of scale cap", step, round(v * 100, 3)))
    return techs


def enablers():
    out = defaultdict(list)
    for t in g.techs:
        for k, v in tech_mods(t):
            if any(x in k for x in ENABLER_KEYS):
                out[t].append(f"{k} {v:g}")
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--json", type=Path)
    ap.add_argument("--crude", action="store_true")
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    import io, contextlib
    buildings = P.load_buildings()
    if a.crude:
        techs = score(buildings, {"base": P.BASE}, {}, crude=True)
        rows = sorted(((t, v["score"] / g.era_cost.get(g.tech_era(t), 1) * 1e4) for t, v in techs.items()), key=lambda x: -x[1])
        print("crude (base prices, one level of each building), per 10k RP:")
        for t, s in rows[:6]:
            print(f"  {t:<30}{g.tech_era(t):<7}{s:8.0f}")
        return
    prices = {}
    for label, (folder, date, cap) in P.RUNS.items():
        with contextlib.redirect_stdout(io.StringIO()):
            prices[label], _ = P.observed_prices(folder, date)
    lens = json.loads(LENS1.read_text(encoding="utf-8"))
    eos = lens.pop("_eos_cap_gain_pct", {})
    shares = {era: {r["type"]: r["share"] for r in rows} for era, rows in lens.items()}
    sets = {"ai": None, "spain": lambda e: "spain-1885"}
    scored = {k: score(buildings, prices, shares, share_of_era=f, eos_gain=eos) for k, f in sets.items()}
    en = enablers()
    rows = []
    for t in g.techs:
        e = era_num(t)
        cost = g.era_cost.get(g.tech_era(t), 0)
        r = dict(tech=t, era=e, cost=cost, enables=en.get(t, []))
        for k, techs in scored.items():
            v = techs.get(t, dict(score=0, steps=[], unlocks=[], auto=0))
            sfx = "" if k == "ai" else "_" + k
            r["gdp_pct" + sfx] = v["score"] * 100
            r["per10k" + sfx] = v["score"] * 100 / cost * 1e4 if cost else 0
            r["steps" + sfx] = sorted(v["steps"], key=lambda s: -s[-1])
            r["unlocks"], r["auto"] = v["unlocks"], v["auto"]
        rows.append(r)
    for e in range(1, 6):
        er = sorted([r for r in rows if r["era"] == e and r["gdp_pct"] > 0], key=lambda r: -r["gdp_pct"])
        print(f"\n==== era {e}: {len(er)} techs with a GDP score (prices {ERA_DATA[e][0]}, shares {ERA_DATA[e][1]})")
        for r in er[:10]:
            top = "; ".join(f"{s[0]} {s[-1]:.2f}" for s in r["steps"][:3])
            print(f"  {r['tech']:<30} AI +{r['gdp_pct']:5.2f}%  Spain +{r['gdp_pct_spain']:5.2f}%  ({r['per10k']:.2f} per 10k RP)  {top}")
        ub = [r for r in rows if r["era"] == e and r["unlocks"]]
        print("  unlock buildings: " + ", ".join(f"{r['tech']} ({', '.join(r['unlocks'])})" for r in ub))
        enb = [r for r in rows if r["era"] == e and r["enables"]]
        print("  enablers: " + "; ".join(f"{r['tech']}: {', '.join(r['enables'])}" for r in enb))
    if a.json:
        a.json.write_text(json.dumps(rows, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
