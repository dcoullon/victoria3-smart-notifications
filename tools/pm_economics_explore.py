"""Draft exploration of production-method economics (base-price pass, 2026-12-02).

    python tools/pm_economics_explore.py steps|auto|marg|rank|gov|tech

Run `steps` first: the other modes read docs/pm-economics/steps.json.
The parser lives in tools/pm_economics.py. Numbers checked in nums mode
feed docs/pm-economics/base-price-pass.md.
"""
import sys, json, itertools, re
from collections import defaultdict
sys.path.insert(0, r"D:\Dropbox\_Damien\Perso et tech\Claude-code\vic3mods\tools")
import pm_economics as E

g = E.Game(E.DEFAULT_GAME)
P = g.goods
R = g.price_range
ERA = {f"era_{i}": i for i in range(1, 6)}


def era_of(techs):
    return max([ERA.get(g.tech_era(t), 0) for t in techs] or [0])


def band(dgoods):
    lo = sum(q * P[k] * ((1 - R) if q > 0 else (1 + R)) for k, q in dgoods.items())
    hi = sum(q * P[k] * ((1 + R) if q > 0 else (1 - R)) for k, q in dgoods.items())
    return lo, hi


def wu(staff):
    return sum(v * g.wage.get(k, 1) for k, v in staff.items())


buildings = {}
for bname, b in g.buildings.items():
    bg = E.get(b, "building_group")
    chain = g.bg_root(bg)
    if not bg or (bg not in E.KEEP_BG and any(x in E.SKIP_BG for x in chain)):
        continue
    groups = []
    for pmg in E.bare(E.get(b, "production_method_groups")):
        pms = []
        for p in E.bare(E.get(g.pmgs.get(pmg, []), "production_methods")):
            goods, staff, other = g.pm_effects(p)
            ul = g.pm_unlock(p)
            pms.append(dict(pm=p, goods=goods, staff=staff, other=other, techs=ul["techs"],
                            laws=ul["laws"] + ul["principles"], era=era_of(ul["techs"])))
        if pms:
            groups.append((pmg, E.group_kind(pmg), pms))
    cost = E.get(b, "required_construction")
    buildings[bname] = dict(bg=bg, groups=groups, cp=g.svals.get(cost, E.num(cost)),
                            era=era_of(E.bare(E.get(b, "unlocking_technologies"))))

mode = sys.argv[1] if len(sys.argv) > 1 else "steps"

if mode == "steps":
    # consecutive steps within each group
    out = []
    for bname, B in buildings.items():
        for pmg, kind, pms in B["groups"]:
            for a, b2 in zip(pms, pms[1:]):
                dg = defaultdict(float)
                for k, v in b2["goods"].items(): dg[k] += v
                for k, v in a["goods"].items(): dg[k] -= v
                dg = {k: v for k, v in dg.items() if abs(v) > 1e-9}
                ds = defaultdict(float)
                for k, v in b2["staff"].items(): ds[k] += v
                for k, v in a["staff"].items(): ds[k] -= v
                ds = {k: v for k, v in ds.items() if abs(v) > 1e-9}
                dgdp = E.value(dg, P)
                dst = sum(ds.values())
                lo, hi = band(dg)
                do = {k: b2["other"].get(k, 0) - a["other"].get(k, 0) for k in set(a["other"]) | set(b2["other"])}
                do = {k: v for k, v in do.items() if abs(v) > 1e-9 and "pollution" not in k}
                out.append(dict(b=bname[9:], kind=kind, step=f"{a['pm']} -> {b2['pm']}", era=b2["era"],
                                laws=b2["laws"], dgdp=dgdp, dst=dst, ds=ds, dg=dg, lo=lo, hi=hi, other=do))
    json.dump(out, open(E.OUT / "steps.json", "w"), indent=0, default=str)
    for kind in ("base", "secondary", "automation", "transport"):
        rows = [r for r in out if r["kind"] == kind]
        print(f"\n=== {kind}: {len(rows)} steps")
        bad = [r for r in rows if r["dgdp"] <= 0 and r["dst"] >= 0]
        print(f"  GDP down (or flat) and no workers freed at base prices: {len(bad)}")
        for r in sorted(bad, key=lambda r: r["dgdp"]):
            print(f"   {r['b']:<28} {r['step']:<70} dGDP {r['dgdp']:+.0f} dStaff {r['dst']:+.0f} band [{r['lo']:+.0f},{r['hi']:+.0f}] {r['other'] or ''} {r['laws'] or ''}")
        never = [r for r in rows if r["hi"] <= 0 and r["dst"] >= 0]
        print(f"  ...of which bad even at the most favourable prices in the band: {len(never)}")
elif mode == "auto":
    out = json.load(open(E.OUT / "steps.json"))
    rows = [r for r in out if r["kind"] == "automation"]
    for r in sorted(rows, key=lambda r: (-r["dgdp"] / -r["dst"]) if r["dst"] < 0 else 1e9):
        be = (-r["dgdp"] / -r["dst"] * 1000) if r["dst"] < 0 else None
        print(f"{r['b']:<24} {r['step']:<62} dGDP {r['dgdp']:+6.0f} dStaff {r['dst']:+6.0f} "
              f"breakeven {be if be is None else round(be)} per 1k freed  {json.dumps(r['ds'])} {json.dumps(r['dg'])}")

def combos(B, cap, allow_laws=False):
    sets = []
    for pmg, kind, pms in B["groups"]:
        if not allow_laws and ("exploitation" in pmg or "working_conditions" in pmg):
            sets.append([next((p for p in pms if "default" in p["pm"]), pms[-1])]); continue
        ok = [p for p in pms if p["era"] <= cap and (allow_laws or not p["laws"])]
        if not ok:
            ok = [pms[0]]
        sets.append(ok)
    for c in itertools.product(*sets):
        goods = defaultdict(float); staff = defaultdict(float)
        for p in c:
            for k, v in p["goods"].items(): goods[k] += v
            for k, v in p["staff"].items(): staff[k] += v
        yield c, goods, staff

def B_cp(r):
    return buildings["building_"+r["b"]]["cp"]

if mode == "rank":
    rows = []
    for bname, B in buildings.items():
        if B["bg"] in ("bg_construction", "bg_bureaucracy"):
            continue
        for cap in range(1, 6):
            if B["era"] > cap:
                continue
            best = None
            for c, goods, staff in combos(B, cap):
                gdp = E.value(goods, P); hd = sum(staff.values()); w = wu(staff)
                rec = dict(b=bname[9:], bg=B["bg"][3:], cap=cap, gdp=gdp, hd=hd, per1k=gdp / hd * 1000 if hd else 0,
                           perwu=gdp / w * 1000 if w else 0, percp=gdp / B["cp"] if B["cp"] else 0,
                           combo=[p["pm"] for p in c], staff=dict(staff))
                if best is None or rec["gdp"] > best["gdp"]:
                    best = rec
            rows.append(best)
    json.dump(rows, open(E.OUT / "rank.json", "w"), default=str)
    CPT = {1: 720, 2: 720, 3: 540, 4: 540, 5: 526.7}  # base-price goods per construction point, best construction PM by era
    for cap in (1, 3, 5):
        rs = sorted([r for r in rows if r["cap"] == cap], key=lambda r: -r["per1k"])
        print(f"\n=== techs up to era {cap}: max-GDP combo per building, sorted by GDP per 1k workers ({len(rs)} buildings)")
        print(f"{'building':<24}{'group':<18}{'GDP/lvl':>8}{'staff':>7}{'/1k wkr':>8}{'/1k wage':>9}{'/constr pt':>11}{'payback wk':>11}")
        for r in rs:
            print(f"{r['b']:<24}{r['bg']:<18}{r['gdp']:>8.0f}{r['hd']:>7.0f}{r['per1k']:>8.0f}{r['perwu']:>9.0f}{r['percp']:>11.2f}{(B_cp(r)*CPT[cap]/r['gdp']) if r['gdp']>0 and B_cp(r) else 0:>11.0f}")

if mode == "marg":
    out = json.load(open(E.OUT / "steps.json"))
    rows = [r for r in out if r["kind"] in ("base", "secondary") and not r["laws"] and r["b"] not in ("construction_sector", "government_administration")]
    up = [r for r in rows if r["dst"] > 0]
    print("Steps that ADD workers, sorted by GDP gained per 1k added workers (lowest first)")
    for r in sorted(up, key=lambda r: r["dgdp"] / r["dst"])[:25]:
        print(f"  {r['b']:<22} {r['step']:<66} dGDP {r['dgdp']:+6.0f} dStaff {r['dst']:+6.0f} -> {r['dgdp']/r['dst']*1000:6.0f}/1k  band [{r['lo']:+.0f},{r['hi']:+.0f}] {json.dumps(r['ds'])}")
    print("\nSteps that add GDP AND cut workers (free lunch at base price):")
    for r in sorted([r for r in rows if r["dst"] < 0 and r["dgdp"] > 0], key=lambda r: -r["dgdp"]):
        print(f"  {r['b']:<22} {r['step']:<66} dGDP {r['dgdp']:+6.0f} dStaff {r['dst']:+6.0f} band [{r['lo']:+.0f},{r['hi']:+.0f}]")
    print("\nSteps that are positive across the WHOLE price band (dominant), count:",
          sum(1 for r in rows if r["lo"] > 0), "of", len(rows))
    print("Steps whose sign depends on prices:", sum(1 for r in rows if r["lo"] <= 0 < r["hi"]))
    print("Steps negative across the whole band:", sum(1 for r in rows if r["hi"] <= 0))

if mode == "gov":
    for name in ("building_construction_sector", "building_government_administration"):
        B = buildings[name]
        print(name, "construction points:", B["cp"])
        for pmg, kind, pms in B["groups"]:
            for p in pms:
                print(f"   {pmg:<55} {p['pm']:<35} goods {p['goods']} staff {p['staff']} other { {k:v for k,v in p['other'].items() if 'mortality' not in k} } era {p['era']} laws {p['laws']}")
    print()
    for p in buildings["building_construction_sector"]["groups"][0][2]:
        cost = -E.value(p["goods"], P); pts = p["other"]["country_construction_add"]
        lo = -sum(q * P[k] * (1 - R) for k, q in p["goods"].items()); hi = -sum(q * P[k] * (1 + R) for k, q in p["goods"].items())
        print(f"   {p['pm']:<28} {pts:>4.0f} pts/level  goods {cost:>6.0f}/wk  = {cost/pts:6.1f} per point at base (band {lo/pts:.0f}..{hi/pts:.0f}); workers per point {sum(p['staff'].values())/pts:.0f}")

if mode == "tech":
    out = json.load(open(E.OUT / "steps.json"))
    by = defaultdict(list)
    for bname, B in buildings.items():
        for pmg, kind, pms in B["groups"]:
            for i, p in enumerate(pms):
                if not p["techs"] or p["laws"]:
                    continue
                prev = pms[i - 1] if i else None
                dg = defaultdict(float)
                for k, v in p["goods"].items(): dg[k] += v
                if prev:
                    for k, v in prev["goods"].items(): dg[k] -= v
                dgdp = E.value(dg, P)
                dst = sum(p["staff"].values()) - (sum(prev["staff"].values()) if prev else 0)
                for t in p["techs"]:
                    by[t].append((bname[9:], kind, p["pm"], dgdp, dst))
    unl = defaultdict(list)
    for bname, B in buildings.items():
        for t in E.bare(E.get(g.buildings[bname], "unlocking_technologies")):
            unl[t].append(bname[9:])
    techs = set(by) | set(unl)
    rows = []
    for t in techs:
        era = g.tech_era(t); cost = g.era_cost.get(era, 0)
        gains = [x for x in by[t] if x[1] in ("base", "secondary")]
        best = max([x[3] for x in gains] or [0])
        tot = sum(max(0, x[3]) for x in gains)
        rows.append((t, era, cost, best, tot, len(gains), [x for x in by[t] if x[1] == "automation"], unl[t], gains))
    for r in sorted(rows, key=lambda r: -r[4] / r[2] if r[2] else 0):
        t, era, cost, best, tot, n, auto, ub, gains = r
        print(f"{t:<32}{era:<7}{cost:>6.0f}  +GDP/lvl summed over buildings {tot:>6.0f} (best {best:>5.0f}, {n} PMs) per 10k RP {tot/cost*1e4 if cost else 0:>6.0f}  unlocks bld {ub}  auto {len(auto)}")


if mode == "nums":
    import json, statistics
    out=json.load(open(E.OUT / "steps.json"))
    rows=[r for r in out if not r["laws"] and r["b"] not in ("construction_sector","government_administration")
          and r["dgdp"]<0 and r["dst"]<0 and "exploitation" not in r["step"] and "labour" not in r["step"]]
    be=sorted([((-r["dgdp"])/(-r["dst"])*1000, i) for i,r in enumerate(rows)])
    print("automation-like steps:",len(be))
    vals=[x for x,_ in be]; print("breakeven per 1k freed: min %.0f median %.0f max %.0f"%(min(vals),statistics.median(vals),max(vals)))
    for v,i in be[:8]+be[-6:]: print(f"  {v:5.0f}  {rows[i]['b']:<20}{rows[i]['step']}  freed {json.dumps(rows[i]['ds'])}")
    print("subsistence GDP per 1k peasants:", (1*20+0.5*20+0.5*20+0.5*30)/5000*1000)
    staff_wu=500*1.5+500*4; vert=300/15
    print("wage units per admin level", staff_wu, "vertical cost per extra point", vert)
    for amort_weeks,cpt in ((None,0),(260,540),(260,720),(520,720)):
        cons = 0 if amort_weeks is None else 100*cpt/amort_weeks
        R=(vert*49-300-cons)/staff_wu*10000
        print(f"new horizontal level beats vertical if normal wage rate < {R:.0f} per 10k (construction amortised {cons:.0f}/wk)")
    print("new level wage bill at R=500:", 500/10000*staff_wu, "cost/pt:", round((300+500/10000*staff_wu)/49,2))
    def G(n,cap): return n*(1+0.01*min(max(n-1,0),cap))
    for cap in (20,30,50):
        print("cap",cap, [(n, round(G(n+1,cap)-G(n,cap),2)) for n in (1,10,20,30,40,50,60)])
    p=lambda b,s: 30*(1+0.75*max(-1,min(1,(b-s)/min(b,s))))
    for b,s,add in ((1000,1000,200),(1000,1000,100),(500,1000,200)):
        print(f"paper buy {b} sell {s} +{add} demand: {p(b,s):.2f} -> {p(b+add,s):.2f}")

if mode == "autotech":
    # Automation-like steps (GDP down, workers down; labour regimes excluded),
    # grouped by the tech that unlocks the target method. R* is the wage rate
    # (weekly £ per 10,000 workers, times wage_weight: unverified unit) above
    # which the wage saving beats the extra inputs, i.e. owner profit rises.
    import statistics as st
    out = json.load(open(E.OUT / "steps.json"))
    rows = []
    for r in out:
        if r["dgdp"] >= 0 or r["dst"] >= 0 or r["b"] in ("construction_sector", "government_administration"):
            continue
        tgt = r["step"].split(" -> ")[1]
        if "labour" in tgt or "exploitation" in tgt:
            continue
        freed_wu = -sum(v * g.wage.get(k, 1) for k, v in r["ds"].items())
        rows.append(dict(b=r["b"], step=r["step"], tech=",".join(g.pm_unlock(tgt)["techs"]) or "(none)",
                         be=-r["dgdp"] / -r["dst"] * 1000,
                         R=(-r["dgdp"] * 10000 / freed_wu) if freed_wu > 0 else None, freed=r["ds"]))
    json.dump(rows, open(E.OUT / "automation_steps.json", "w"), indent=0)
    by = defaultdict(list)
    for x in rows:
        by[x["tech"]].append(x["be"])
    print(f"{len(rows)} automation-like steps; median break-even {st.median(x['be'] for x in rows):.0f} per 1k freed")
    for t, v in sorted(by.items(), key=lambda kv: st.median(kv[1])):
        print(f" {t:<34} n={len(v):>2} min {min(v):5.0f} median {st.median(v):6.0f} max {max(v):5.0f}")
