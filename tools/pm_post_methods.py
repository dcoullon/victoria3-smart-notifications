"""Reddit post data: which production method steps matter, and which don't pay.

    python tools/pm_post_methods.py     # tables + docs/pm-economics/posts/methods.json

All values at BASE prices, per building level at full staffing, from the game
files (pm_rank_prices.load_buildings). Labour-law methods (slavery, debt
bondage...) are left out: they follow a law, not a choice.

1. Ladder: each production building type's best value added per level with
   the techs of era 1..5 (P.rank picks the best method combination, so
   automation that loses value added is never in it), and per construction
   point.
2. Goods steps: every method step's change in value added. "Return on inputs"
   = extra output value / extra input value; a step that adds inputs for
   little more output (near 1) mostly makes the building depend on more
   inputs.
3. Automation: value added lost per worker freed, against two yardsticks from
   Damien's Khalsa Raj campaign (observer, last year logged): the average wage
   in his production buildings (the owner's view: automation raises profit
   when the wage saved beats the value lost) and their value added per worker
   (the economy's view: the freed worker has to produce that elsewhere).
4. Outputs that are not goods, priced at what the same output costs another
   way: government administration (bureaucracy, versus a new level) and the
   construction sector (goods and wages per construction point).

Acceptance: every flagged step names its building, methods and figures; the
yardsticks print with the year they come from.
"""
import io, contextlib, json, statistics, sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pm_economics as E  # noqa: E402
import pm_rank_prices as P  # noqa: E402
import pme_obs_report as R  # noqa: E402

OUT = Path(__file__).resolve().parent.parent / "docs/pm-economics/posts/methods.json"
COUNTRY = "Khalsa Raj"
g = P.g
BASE = P.BASE


def khalsa_yardsticks():
    with contextlib.redirect_stdout(io.StringIO()):
        log = R.Log(R.read(R.log_files(R.ARCHIVE)))
    st = R.Static(R.E.DEFAULT_GAME)
    out = {}
    for i in R.kept_snaps(log):
        bl = [b for b in log.buildings if b.get("country") == COUNTRY and b["snap"] == i]
        if not bl:
            continue
        d0 = max(b["date"] for b in bl)
        bl = [b for b in bl if b["date"] == d0]
        yr = int(log.snaps[i][0][-4:])
        prod = [b for b in bl if st.category(b.get("type")) == "production"
                and b.get("type") not in ("building_construction_sector", "building_government_administration")
                and (b.get("emp") or 0) > 0]
        emp = sum(b["emp"] for b in prod)
        wages = sum(b.get("wages") or 0 for b in prod)
        va = sum(max(0.0, (b.get("rev") or 0) - (b.get("mat") or 0)) for b in prod)
        adm = [b for b in bl if b.get("type") == "building_government_administration"]
        con = [b for b in bl if b.get("type") == "building_construction_sector"]
        lv = lambda xs: sum(b.get("lvl") or 0 for b in xs)
        out[yr] = dict(wage=wages / emp, va_per_worker=va / emp, emp=emp,
                       admin_wages_per_level=sum(b.get("wages") or 0 for b in adm) / lv(adm) if lv(adm) else None,
                       constr_wages_per_level=sum(b.get("wages") or 0 for b in con) / lv(con) if lv(con) else None,
                       constr_pms=[b.get("pm") for b in con])
    return out


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ks = khalsa_yardsticks()
    yr = max(y for y in ks if y <= 1890)  # last peacetime year before the 1891 war damage [user campaign]
    Y = ks[yr]
    print(f"yardsticks, Khalsa Raj {yr}: wage per worker {Y['wage']:.3f}/wk, value added per worker {Y['va_per_worker']:.3f}/wk, "
          f"admin wages per level {Y['admin_wages_per_level']:.1f}, construction wages per level {Y['constr_wages_per_level']:.1f}")
    buildings = P.load_buildings()

    # 1. ladder
    ladder = defaultdict(dict)
    for cap in range(1, 6):
        for r in P.rank(buildings, BASE, cap):
            ladder[r["b"]][cap] = dict(va=r["gdp"], per_cp=r["percp"], staff=r["hd"], combo=r["combo"])
    lrows = []
    for b, d in ladder.items():
        caps = sorted(d)
        first, best = d[caps[0]], d[caps[-1]]
        if first["va"] <= 0 and best["va"] <= 0:
            continue
        lrows.append(dict(b=b, first_era=caps[0], va={c: round(d[c]["va"], 1) for c in caps},
                          per_cp={c: round(d[c]["per_cp"], 2) for c in caps},
                          mult=(best["va"] / first["va"]) if first["va"] > 0 else None,
                          staff={c: d[c]["staff"] for c in caps}, combo_best=best["combo"]))
    lrows.sort(key=lambda r: -(r["mult"] or 0))
    print("\n1. Best value added per level at base prices, by tech era (x = era 5 / first era)")
    for r in lrows:
        va = "  ".join(f"e{c}:{v:6.0f}" for c, v in r["va"].items())
        print(f"  {r['b']:<26} {va}   x{(r['mult'] or 0):4.1f}   per point e5 {list(r['per_cp'].values())[-1]:5.2f}")

    # 2-3. steps
    steps = []
    for bname, B in buildings.items():
        for pmg, kind, pms in B["groups"]:
            if any(x in pmg for x in P.LABOUR) or kind == "transport":
                continue
            for a, p in zip(pms, pms[1:]):
                if p["laws"]:
                    continue
                dg = defaultdict(float)
                for k, v in p["goods"].items():
                    dg[k] += v
                for k, v in a["goods"].items():
                    dg[k] -= v
                d = E.value(dg, BASE)
                out_v = sum(v * BASE.get(k, 0) for k, v in dg.items() if v > 0)
                in_v = -sum(v * BASE.get(k, 0) for k, v in dg.items() if v < 0)
                dst = sum(p["staff"].values()) - sum(a["staff"].values())
                steps.append(dict(b=bname[9:], kind=kind, frm=a["pm"], to=p["pm"], techs=p["techs"], era=p["era"],
                                  d_va=d, out_v=out_v, in_v=in_v, ret=(out_v / in_v) if in_v > 0 else None, d_staff=dst,
                                  goods={k: v for k, v in dg.items() if v}))
    auto = [s for s in steps if s["d_staff"] < 0 and s["d_va"] < 0]
    for s in auto:
        s["cost_per_worker"] = -s["d_va"] / -s["d_staff"]
        s["pays_owner"] = s["cost_per_worker"] < Y["wage"]
        s["pays_economy"] = s["cost_per_worker"] < Y["va_per_worker"]
    auto.sort(key=lambda s: s["cost_per_worker"])
    print(f"\n3. Automation: value added lost per worker freed (wage {Y['wage']:.3f}, value added per worker {Y['va_per_worker']:.3f})")
    for s in auto:
        print(f"  {s['b']:<24} {s['frm'][3:]:<28} -> {s['to'][3:]:<32} lost {-s['d_va']:6.0f} freed {-s['d_staff']:5.0f}  "
              f"{s['cost_per_worker']:.3f}/worker  owner {'yes' if s['pays_owner'] else 'no '}  economy {'yes' if s['pays_economy'] else 'no'}")
    other_neg = [s for s in steps if s["d_va"] <= 0 and s["d_staff"] >= 0 and s["b"] not in ("government_administration",)]
    print("\n   steps that lose value added without freeing workers:")
    for s in other_neg:
        print(f"  {s['b']:<24} {s['frm'][3:]} -> {s['to'][3:]}  {s['d_va']:.0f}  staff {s['d_staff']:+.0f}  {s['goods']}")
    gains = sorted([s for s in steps if s["d_va"] > 0 and s["in_v"] > 0], key=lambda s: s["ret"])
    print("\n2. Goods steps that add inputs, lowest return on the extra inputs first")
    for s in gains[:15]:
        print(f"  {s['b']:<24} {s['frm'][3:]:<26} -> {s['to'][3:]:<30} +{s['d_va']:5.0f} VA  out {s['out_v']:6.0f} / in {s['in_v']:6.0f} = {s['ret']:.2f}  staff {s['d_staff']:+.0f}")

    # 4a. admin
    adm = []
    for p in ("pm_simple_organization", "pm_horizontal_drawer_cabinets", "pm_vertical_filing_cabinets", "pm_switch_boards"):
        goods, staff, _ = g.pm_effects(p)
        mods = {}
        blk = g.pms[p]
        for scope in ("country_modifiers", "state_modifiers"):
            for k, _, v in (E.get(E.get(blk, scope) or [], "workforce_scaled") or []):
                mods[k] = E.num(v)
        inp = -sum(v * BASE[k] for k, v in goods.items() if v < 0)
        adm.append(dict(pm=p, bureaucracy=mods.get("country_bureaucracy_add"), tax_capacity=mods.get("state_tax_capacity_add"), inputs=inp))
    w = Y["admin_wages_per_level"]
    print(f"\n4a. Government administration at base prices, wages {w:.1f} per level ({yr})")
    for i, a in enumerate(adm):
        a["new_level_per_pt"] = (a["inputs"] + w) / a["bureaucracy"]
        line = f"  {a['pm'][3:]:<28} bureaucracy {a['bureaucracy']:4.0f} tax cap {a['tax_capacity']:3.0f} inputs {a['inputs']:5.0f}  new level {a['new_level_per_pt']:6.2f}/pt"
        if i:
            b0 = adm[i - 1]
            a["step_per_pt"] = (a["inputs"] - b0["inputs"]) / (a["bureaucracy"] - b0["bureaucracy"])
            line += f"  step +{a['bureaucracy'] - b0['bureaucracy']:.0f} for +{a['inputs'] - b0['inputs']:.0f} = {a['step_per_pt']:.2f}/pt"
        print(line)

    # 4b. construction sector
    con = []
    wc = Y["constr_wages_per_level"]
    for p in E.bare(E.get(g.pmgs["pmg_base_building_construction_sector"], "production_methods")):
        goods, staff, _ = g.pm_effects(p)
        pts = None
        for scope in ("country_modifiers",):
            for k, _, v in (E.get(E.get(g.pms[p], scope) or [], "workforce_scaled") or []):
                if k == "country_construction_add":
                    pts = E.num(v)
        inp = -sum(v * BASE[k] for k, v in goods.items() if v < 0)
        con.append(dict(pm=p, points=pts, goods_cost=inp, goods_per_pt=inp / pts, wages_per_pt=wc / pts, total_per_pt=(inp + wc) / pts,
                        techs=g.pm_unlock(p)["techs"]))
    print(f"\n4b. Construction sector at base prices, wages {wc:.1f} per level ({yr})")
    for i, c in enumerate(con):
        ch = "" if not i else f"  {c['total_per_pt'] / con[i - 1]['total_per_pt'] - 1:+.1%} vs previous"
        print(f"  {c['pm'][3:]:<24} {c['points']:4.0f} pts/level  goods {c['goods_per_pt']:6.1f}/pt  wages {c['wages_per_pt']:5.1f}/pt  total {c['total_per_pt']:6.1f}/pt{ch}")

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(dict(yardstick_year=yr, yardsticks=Y, ladder=lrows, steps=steps, automation=auto,
                                   admin=adm, construction=con), indent=1, default=str), encoding="utf-8")
    print("\nwrote", OUT)


if __name__ == "__main__":
    main()
