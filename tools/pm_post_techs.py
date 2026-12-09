"""Reddit post data: techs ranked by the GDP their production methods add.

    python tools/pm_post_techs.py            # tables + docs/pm-economics/posts/techs.json

Same score as tech_priority.py (the % of GDP a tech adds if every building it
improves switches to the method it unlocks), at BASE prices, with two weight
sets for "how much of the economy sits in each building type":

- equal: every production building type counts the same (1/N). Answers "how
  big is this tech's step on the buildings it touches", whatever you built.
- khalsa: Damien's Khalsa Raj campaign (1836-1901, observer yearly blocks),
  value added by building type in the year the tech's era was in use. The
  year per era is the median first year any of his buildings ran a method
  unlocked by a tech of that era [calc from the observer].

Steps that lose value added (automation) score 0: their value is the workers
they free, which the methods post covers. Throughput techs (cotton gin...) add
share x bonus; economies-of-scale cap techs add what the higher cap gives the
buildings above it in that year's mix (khalsa only).

Acceptance: every scored tech traces to named steps in the json; with equal
weights the per-era sum is printed; the khalsa year per era is printed with
the techs that set it.
"""
import io, contextlib, json, statistics, sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pme_obs_report as R  # noqa: E402
import pm_rank_prices as P  # noqa: E402
import tech_priority as T  # noqa: E402

OUT = Path(__file__).resolve().parent.parent / "docs/pm-economics/posts/techs.json"
COUNTRY = "Khalsa Raj"
EOS_CAPS = ((20, 30), (30, 50))
g = P.g


def khalsa_years():
    with contextlib.redirect_stdout(io.StringIO()):
        log = R.Log(R.read(R.log_files(R.ARCHIVE)))
    st = R.Static(R.E.DEFAULT_GAME)
    years = {}
    first_use = {}  # tech -> first year one of the player's buildings ran a method it unlocks
    for i in R.kept_snaps(log):
        bl = [b for b in log.buildings if b.get("country") == COUNTRY and b["snap"] == i]
        if not bl:
            continue
        d0 = max(b["date"] for b in bl)
        bl = [b for b in bl if b["date"] == d0]
        yr = int(log.snaps[i][0][-4:])
        va = defaultdict(float)
        eos = defaultdict(float)
        for b in bl:
            t = b.get("type") or ""
            if st.category(t) == "owner" or t.endswith("trade_center"):
                continue
            v = (b.get("rev") or 0) - (b.get("mat") or 0)
            va[t[9:]] += max(0.0, v)
            lvl = b.get("lvl") or 0
            if st.eos.get(t) == "eos" and v > 0:
                for old, new in EOS_CAPS:
                    if lvl > old:
                        eos[f"{old}-{new}"] += v * 0.01 * (min(lvl, new) - old) / (1 + 0.01 * old)
            for pm in st.pms(t, b.get("pm")):
                if pm:
                    for tech in g.pm_unlock(pm)["techs"]:
                        first_use.setdefault(tech, yr)
        tot = sum(va.values())
        mk = [m for (s, _), m in log.markets.items() if s == i and m.get("owner") == COUNTRY and "prices" in m]
        prices = dict(P.BASE)  # goods the market doesn't price stay at base [assumption]
        if mk:
            prices.update({k: v for k, v in mk[0]["prices"].items() if v})
        years[yr] = dict(shares={k: v / tot for k, v in va.items()}, eos={k: v / tot * 100 for k, v in eos.items()}, gdp=tot,
                         prices=prices, priced=bool(mk))
    return years, first_use


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    years, first_use = khalsa_years()
    by_era = defaultdict(list)
    for t, y in first_use.items():
        e = T.era_num(t)
        if e:
            by_era[e].append((y, t))
    era_year = {}
    print("Khalsa Raj: first year a method of each era's techs ran (median sets the weight year)")
    for e in range(1, 6):
        ys = sorted(by_era.get(e, []))
        if ys:
            era_year[e] = int(statistics.median(y for y, _ in ys))
        print(f"  era {e}: {len(ys)} techs used, years {[y for y, _ in ys]} -> {era_year.get(e, 'none')}")
    last = max(years)
    for e in range(1, 6):  # an era never reached uses the last year logged [assumption]
        era_year.setdefault(e, last)

    buildings = P.load_buildings()
    T.ERA_DATA = {e: ("base", None) for e in range(1, 6)}
    shares = {"equal": {b[9:]: 1 / len(buildings) for b in buildings}}
    eos = {}
    for e, y in era_year.items():
        shares[f"khalsa-{y}"] = years[y]["shares"]
        eos[f"khalsa-{y}"] = years[y]["eos"]
    prices = {"base": P.BASE}
    sc = {
        "equal": T.score(buildings, prices, shares, share_of_era=lambda e: "equal"),
        "khalsa": T.score(buildings, prices, shares, share_of_era=lambda e: f"khalsa-{era_year.get(e, last)}", eos_gain=eos),
    }
    # Same weights at the campaign's own market prices in the weight year.
    T.ERA_DATA = {e: (f"p{era_year[e]}", None) for e in range(1, 6)}
    cprices = {f"p{y}": years[y]["prices"] for y in set(era_year.values())}
    print("campaign prices logged for weight years:", {y: years[y]["priced"] for y in set(era_year.values())})
    sc["khalsa_market"] = T.score(buildings, cprices, shares, share_of_era=lambda e: f"khalsa-{era_year.get(e, last)}", eos_gain=eos)
    T.ERA_DATA = {e: ("base", None) for e in range(1, 6)}
    # Lower bound for techs already in use before the weight year: the shares then already include the
    # step's gain, so divide by value added after the step instead of before.
    ref = {cap: {r["b"]: r["gdp"] for r in P.rank(buildings, P.BASE, cap)} for cap in range(1, 6)}
    lower = {}
    for t, v in sc["khalsa"].items():
        e = T.era_num(t)
        tot = 0.0
        for s in v["steps"]:
            if len(s) == 5 and s[0] in ref.get(e, {}):  # (building, method, d, share %, gain %)
                after = ref[max(e, buildings["building_" + s[0]]["era"])].get(s[0]) or 0
                tot += s[4] * (after - s[2]) / after if after > s[2] else s[4]
            else:
                tot += s[-1]
        lower[t] = tot
    en = T.enablers()
    rows = []
    for t in g.techs:
        e = T.era_num(t)
        cost = g.era_cost.get(g.tech_era(t), 0)
        r = dict(tech=t, era=e, cost=cost, first_use=first_use.get(t), enables=en.get(t, []))
        for k, techs in sc.items():
            v = techs.get(t, dict(score=0, steps=[], unlocks=[], auto=0))
            r[k] = v["score"] * 100
            r[k + "_per10k"] = v["score"] * 100 / cost * 1e4 if cost else 0
            r[k + "_steps"] = sorted(v["steps"], key=lambda s: -s[-1])
            r["unlocks"], r["auto"] = v["unlocks"], v["auto"]
        r["khalsa_lower"] = lower.get(t, 0.0)
        r["used_before_weight_year"] = bool(first_use.get(t) and first_use[t] < era_year.get(e, last))
        rows.append(r)
    for e in range(1, 6):
        er = sorted([r for r in rows if r["era"] == e and (r["equal"] > 0 or r["khalsa"] > 0)], key=lambda r: -r["khalsa"])
        print(f"\n==== era {e} (khalsa weights from {era_year[e]}): {len(er)} techs scored, "
              f"equal-weight sum {sum(r['equal'] for r in er):.1f}%")
        for r in er[:12]:
            top = "; ".join(f"{s[0]} {s[-1]:.2f}" for s in r["khalsa_steps"][:3])
            print(f"  {r['tech']:<30} khalsa +{r['khalsa']:5.2f}% (already switched +{r['khalsa_lower']:5.2f}%{' *' if r['used_before_weight_year'] else ''}) "
                  f"market prices +{r['khalsa_market']:5.2f}%  equal +{r['equal']:5.2f}%  used {r['first_use']}  {top}")
    allr = sorted(rows, key=lambda r: -r["khalsa_market"])[:8]
    print("\ntop 8 overall at campaign market prices:", [(r["tech"], round(r["khalsa_market"], 2)) for r in allr])
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(dict(era_year=era_year, gdp_by_year={y: v["gdp"] for y, v in years.items()},
                                   shares_by_year={y: v["shares"] for y, v in years.items()}, techs=rows), indent=1),
                   encoding="utf-8")
    print("\nwrote", OUT)


if __name__ == "__main__":
    main()
