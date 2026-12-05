"""Lens 1 data from the observer logs: GDP share, profit and wages by building type.

    python tools/pm_lens1.py                  # tables per era
    python tools/pm_lens1.py --check          # input-cost estimate against logged input costs
    python tools/pm_lens1.py --json <path>    # also write the per-era table

Per era, per building type, from real buildings in the 10 largest countries:

- GDP share: the type's value added (revenue minus inputs, a loss counting as
  zero, ownership buildings and trade centers left out: the observed GDP
  rule) as a share of the country's total, averaged over countries so each
  country weighs the same.
- Per level per week (median over buildings): revenue, inputs, wages,
  profit (revenue minus inputs minus wages), and value added.
- Per construction point: value added and profit, per week.
- The GDP gained if the economies of scale cap rose 20 to 30 (mechanized
  workshops) and 30 to 50 (shift work), from each building's real level.

Values are at local prices, as the buildings trade, and at real staffing and
throughput, so they differ from the base-price and observed-price passes,
which assume full staffing.

Eras: 1836 and 1841 (Lucca run, input costs logged), 1883 to 1885 (Spain runs
2026-12-03 and 12-04, input costs not logged: estimated from the active
methods' inputs at the building's local prices, scaled by level, throughput
and staffing; --check tests the estimate on the early eras, where both exist).

Acceptance (2026-12-04): --check prints the estimate's median ratio to the
logged input cost and its spread; shares sum to 1 per country; every era
prints.
"""
import argparse
import json
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pme_obs_report as R  # noqa: E402

LOGS = Path.home() / "OneDrive/Documents/Paradox Interactive/Victoria 3/logs"
# label -> [(log folder, year filter, country filter)]. A country filter
# starting with "-" excludes that country. "1883-85" is AI only: Damien's
# Spain is its own set (the only player economy logged so far).
ERAS = {
    "1836": [("pme_run_2026-12-04_lucca", "1836", None)],
    "1841": [("pme_run_2026-12-04_lucca", "1841", None)],
    "1883-85": [("pme_run_2026-12-04", None, "-Spain"), ("pme_run_2026-12-03", None, None)],
    "spain-1885": [("pme_run_2026-12-04", None, "Spain")],
}
EOS_CAPS = ((20, 30), (30, 50))  # mechanized workshops +10, shift work +20 (game files)

st = R.Static(R.E.DEFAULT_GAME)
CP = {}
for bname, b in st.game.buildings.items():
    cost = R.E.get(b, "required_construction")
    CP[bname] = st.game.svals.get(cost, R.E.num(cost)) or 0


def method_io(b):
    """(inputs per level, staff per level) of the building's active methods, or None."""
    pms = st.pms(b.get("type"), b.get("pm"))
    if not pms:
        return None
    ins, staff = Counter(), 0.0
    for pm in pms:
        goods, s, _ = st.game.pm_effects(pm)
        for g, q in goods.items():
            if q < 0:
                ins[g] += -q
        staff += sum(s.values())
    return ins, staff


def est_inputs(b):
    io = method_io(b)
    lp = b.get("lp")
    if io is None or not lp:
        return None
    ins, staff = io
    lvl = b.get("lvl") or 0
    if not lvl or not staff:
        return None
    filled = min(1.0, (b.get("emp") or 0) / (lvl * staff))
    per_level = sum(q * (lp.get(g) or st.game.goods.get(g, 0)) for g, q in ins.items())
    return per_level * lvl * (1 + (b.get("tp") or 0)) * filled


_LOGS = {}


def load(folder, year, country=None):
    if folder not in _LOGS:
        _LOGS[folder] = R.Log(R.read(R.log_files(LOGS / folder)))
    log = _LOGS[folder]
    seen, out = set(), []
    for b in log.buildings:
        if b.get("country") == "Lucca" or b.get("rev") is None:
            continue
        if year and not (b.get("date") or "").endswith(year):
            continue
        if country and ((country[0] == "-") == (b.get("country") == country.lstrip("-"))):
            continue
        k = (b.get("country"), b.get("date"), b.get("state"), b.get("type"))
        if k in seen:
            continue
        seen.add(k)
        out.append(b)
    return out


def counted(b):
    t = b.get("type") or ""
    return st.category(t) != "owner" and not t.endswith("trade_center")


def check():
    ratios = []
    for era in ("1836", "1841"):
        for folder, year, country in ERAS[era]:
            for b in load(folder, year, country):
                e, m = est_inputs(b), b.get("mat")
                if e and m and m > 0:
                    ratios.append(e / m)
    ratios.sort()
    q = lambda p: ratios[int(p * (len(ratios) - 1))]
    print(f"input estimate / logged input cost, {len(ratios)} buildings with inputs: "
          f"median {statistics.median(ratios):.3f}, middle half {q(.25):.3f} to {q(.75):.3f}, "
          f"10th to 90th {q(.1):.3f} to {q(.9):.3f}")


def era_table(era):
    blds = [b for folder, year, country in ERAS[era] for b in load(folder, year, country)]
    shares = defaultdict(list)  # type -> per-country share
    by_country = defaultdict(lambda: defaultdict(float))
    per = defaultdict(lambda: defaultdict(list))
    eos = defaultdict(float)  # (old, new) cap -> value added gained, summed over countries
    estimated = 0
    for b in blds:
        t = (b.get("type") or "")[9:]
        rev, wages, lvl = b.get("rev") or 0, b.get("wages") or 0, b.get("lvl") or 0
        mat = b.get("mat")
        if mat is None:
            mat = est_inputs(b)
            estimated += 1
            if mat is None:
                continue
        va = rev - mat
        if counted(b):
            by_country[(b.get("country"), b.get("date"))][t] += max(0.0, va)
            if st.eos.get(b.get("type")) == "eos" and va > 0:
                for old, new in EOS_CAPS:
                    if lvl > old:  # +1% throughput per level up to the cap
                        eos[(old, new)] += va * 0.01 * (min(lvl, new) - old) / (1 + 0.01 * old)
        if lvl > 0 and (b.get("emp") or 0) > 0:
            p = per[t]
            for k, v in (("rev", rev), ("mat", mat), ("wages", wages), ("profit", rev - mat - wages), ("va", va)):
                p[k].append(v / lvl)
    for c, d in by_country.items():
        tot = sum(d.values())
        for t, v in d.items():
            shares[t].append(v / tot if tot else 0)
    n = len(by_country)
    total = sum(sum(d.values()) for d in by_country.values())
    eos_pct = {f"{o}-{nw}": (eos[(o, nw)] / total * 100 if total else 0) for o, nw in EOS_CAPS}
    rows = []
    for t in set(shares) | set(per):
        s = sum(shares.get(t, [])) / n if n else 0  # countries without the type count as 0
        p = per.get(t, {})
        m = {k: statistics.median(v) for k, v in p.items()} if p else {}
        cp = CP.get("building_" + t) or 0
        rows.append(dict(type=t, share=s, n=len(p.get("rev", [])), cp=cp, **m,
                         va_per_cp=(m.get("va", 0) / cp) if cp and m else None,
                         profit_per_cp=(m.get("profit", 0) / cp) if cp and m else None))
    return rows, n, len(blds), estimated, eos_pct


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--json", type=Path)
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if a.check:
        check()
        return
    dump = {"_eos_cap_gain_pct": {}}
    for era in ERAS:
        rows, n, nb, est, eos_pct = era_table(era)
        dump[era] = rows
        dump["_eos_cap_gain_pct"][era] = eos_pct
        print(f"\n==== {era}: {n} country snapshots, {nb} buildings ({est} with estimated inputs)")
        print(f"{'type':<28}{'GDP share':>9}{'n':>6}{'VA/lvl':>8}{'wages':>7}{'profit':>8}{'VA/pt':>7}{'profit/pt':>10}")
        for r in sorted(rows, key=lambda r: -r["share"])[:25]:
            if "va" not in r:
                continue
            print(f"{r['type']:<28}{r['share']*100:>8.1f}%{r['n']:>6}{r['va']:>8.0f}{r['wages']:>7.0f}{r['profit']:>8.0f}"
                  f"{(r['va_per_cp'] or 0):>7.2f}{(r['profit_per_cp'] or 0):>10.2f}")
        print(f"shares sum to {sum(r['share'] for r in rows):.3f}; GDP gained by raising the economies of scale cap "
              + ", ".join(f"{k}: +{v:.2f}%" for k, v in eos_pct.items()) + " (all countries pooled)")
    if a.json:
        a.json.write_text(json.dumps(dump, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
