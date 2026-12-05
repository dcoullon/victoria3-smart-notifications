"""Base-price check of "always build construction-loop inputs" (2026-12-04).

    python tools/pm_loop_check.py

Three tables, all at base prices and full staffing, best method combination
per era cap:
1. Buildings ranked by GDP per construction point, loop goods marked, and the
   price multiple at which each loop building would tie the best non-loop one.
2. The price at which each building above the reference loop building falls
   to its GDP per point (logging camp eras 1-2, steel mill era 3+).
3. Supply-chain GDP per point: a building plus the levels of its input
   producers it needs in a closed market (3 levels deep).
Results and reading: docs/pm-economics/loop-rule.md.
"""
import sys, io, contextlib
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
with contextlib.redirect_stdout(io.StringIO()):
    import pm_rank_prices as P
import pm_economics as E
g = P.g
CS = ["pm_wooden_buildings", "pm_iron_frame_buildings", "pm_steel_frame_buildings", "pm_arc_welded_buildings"]
B = P.load_buildings()
for cap, cpm in zip((1, 2, 3, 5), CS):
    goods, _, other = g.pm_effects(cpm)
    loopgoods = {k: -v for k, v in goods.items() if v < 0}
    cost = sum(q * P.BASE[k] for k, q in loopgoods.items())
    rows = P.rank(B, P.BASE, cap)
    def outs(r):
        bb = B["building_" + r["b"]]
        best = {}
        for c, gd, st in P.combos(bb, cap):
            if [p["pm"] for p in c] == r["combo"]:
                best = gd
        return best
    for r in rows:
        o = outs(r)
        r["loop"] = sorted(k for k, v in o.items() if v > 0 and k in loopgoods)
        r["out"] = o
    rows.sort(key=lambda r: -r["percp"])
    print(f"\n=== era cap {cap}, construction method {cpm}: inputs/level/week {dict(loopgoods)}, cost at base {cost:.0f}")
    print("  points/level/week:", {k: v for k, v in other.items() if 'construction' in k})
    for i, r in enumerate(rows[:12]):
        print(f"  {i+1:>2} {r['b']:<26} GDP/pt/wk {r['percp']:6.3f}  GDP/lvl {r['gdp']:6.0f}  loop {','.join(r['loop']) or '-'}")
    best_non = max((r for r in rows if not r["loop"]), key=lambda r: r["percp"])
    print(f"  best non-loop: {best_non['b']} {best_non['percp']:.3f}")
    for r in rows:
        if not r["loop"]:
            continue
        o = r["out"]
        lv = sum(o[k] * P.BASE[k] for k in r["loop"])           # loop output value at base
        rest = E.value(o, P.BASE) - lv                            # everything else (other outputs - inputs)
        cp = B["building_" + r["b"]]["cp"]
        m = (best_non["percp"] * cp - rest) / lv                  # price multiple where it ties the best non-loop
        levels = {k: loopgoods[k] / o[k] for k in r["loop"]}      # levels of this building per construction sector level
        print(f"  loop {r['b']:<24} ties best non-loop at {m:5.2f}x base price of {','.join(r['loop'])}; "
              f"one construction sector level uses the output of " + ", ".join(f"{v:.2f} levels ({k})" for k, v in levels.items()))

print("\n=== price at which a building's GDP per point falls to the reference loop building's (logging eras 1-2, steel mill era 3+) at base prices")
for cap, ref in ((1, "logging_camp"), (2, "logging_camp"), (3, "steel_mill"), (5, "steel_mill")):
    rows = {r["b"]: r for r in P.rank(B, P.BASE, cap)}
    rp = rows[ref]["percp"]
    out = []
    for b, r in sorted(rows.items(), key=lambda x: -x[1]["percp"]):
        if r["percp"] <= rp:
            continue
        bb = B["building_" + b]
        gd = next(gd for c, gd, st in P.combos(bb, cap) if [p["pm"] for p in c] == r["combo"])
        main = max((k for k, v in gd.items() if v > 0), key=lambda k: gd[k] * P.BASE[k])
        mv = gd[main] * P.BASE[main]
        rest = E.value(gd, P.BASE) - mv
        t = (rp * bb["cp"] - rest) / mv
        oversupply = (1 / (1 + (t - 1) / 0.75)) if t < 1 else None  # sell/buy when price below base: t = 1 + 0.75*(buy-sell)/buy
        out.append(f"{b} ({main}) {t:.2f}x" + (f", sell/buy {1 + (1 - t) / 0.75:.2f}" if t < 1 else ""))
    print(f"  era {cap}, reference {ref} {rp:.2f}/pt: " + "; ".join(out))


for cap in (1, 2, 3, 5):
    rows = {r["b"]: r for r in P.rank(B, P.BASE, cap)}
    io_ = {}
    for b, r in rows.items():
        io_[b] = next(gd for c, gd, st in P.combos(B["building_" + b], cap) if [p["pm"] for p in c] == r["combo"])
    # cheapest producer per good: best GDP per point among buildings whose main output it is
    prod = {}
    for b, gd in io_.items():
        for k, v in gd.items():
            if v > 0 and (k not in prod or rows[b]["percp"] > rows[prod[k]]["percp"]):
                prod[k] = b
    def chain(b, levels, depth, seen):
        """-> (VA, cp) of `levels` of b plus its suppliers."""
        gd = io_[b]
        va, cp = max(0.0, E.value(gd, P.BASE)) * levels, B["building_" + b]["cp"] * levels
        if depth == 0:
            return va, cp
        for k, v in gd.items():
            if v < 0 and k in prod and prod[k] not in seen:
                s = prod[k]
                need = -v * levels / io_[s][k]
                a, c = chain(s, need, depth - 1, seen | {s})
                va, cp = va + a, cp + c
        return va, cp
    out = []
    for b in rows:
        va, cp = chain(b, 1.0, 3, {b})
        if cp:
            out.append((va / cp, b, rows[b]["percp"]))
    out.sort(reverse=True)
    print(f"\n=== era cap {cap}: GDP per point/week, building + suppliers (alone in brackets)")
    print("  " + "; ".join(f"{b} {x:.2f} ({a:.2f})" for x, b, a in out[:14]))
    for name in ("steel_mill", "tooling_workshop", "glassworks", "explosives_factory", "iron_mine", "logging_camp", "power_plant", "textile_mill", "furniture_manufactory"):
        if name in rows:
            i = [o[1] for o in out].index(name)
            print(f"  {name}: rank {i+1}/{len(out)}, chain {out[i][0]:.2f}, alone {out[i][2]:.2f}")
