"""
Read the observer's PME| lines (tools/gen_pme_observer.py) and test the PM
economics claims against a real game. Claims: docs/pm-economics/insights.md.

    python tools/pme_obs_report.py                     # log_archiver's output if any, else live logs
    python tools/pme_obs_report.py --logs-dir <dir>
    python tools/pme_obs_report.py --csv-dir <dir>     # also buildings.csv, one row per building

Sections, each printed only when its lines are in the logs:
  0. Coverage: snapshots, line counts, and every field that did not print a
     number (the candidate engine calls that fail).
  1. GDP definition: market GDP against the sum of production x price.
     Close to 1 = gross output; well below = value added (concept_gdp_desc).
  2. Economies of scale: median throughput bonus by level, for building
     types whose group has economy_of_scale = yes, against those without.
  3. Revenue against the base-price pass (observer v2, which logs the active
     methods): weekly revenue / (base-price output x level x (1 + throughput)
     x staffing). About 1 means base prices hold; it also shows whether
     GetLastRevenue is weekly.
  4. Wages: wage rate and average annual wage by country.
  5. Local against market prices, same tick, by market access band (every
     state from v4, the player's states before).
  6. Country money and construction lines (C2, C4, C5) and key laws (C6, v4).
  7. Value added (v4): building revenue minus material expenses, against GDP.

Lines are read in rotation order (debug.5 .. debug.1, debug.log), never
deduplicated: two buildings can print identical B2 or B3 lines.
"""
import argparse
import csv
import re
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gen_pme_observer as G  # noqa: E402
import pm_economics as E  # noqa: E402
from treaty_obs_report import log_files, num  # noqa: E402
from vic3_paths import VIC3_USER_DIR  # noqa: E402

LIVE_LOGS = VIC3_USER_DIR / "logs"
ARCHIVE = LIVE_LOGS / "census_archive"
LINE_RE = re.compile(r"(PME\|.*?)\s*$")
# Line types whose third field is a date, then a name; the rest are key=value
# or good=value lists.
DATED = {"SNAP", "M", "MV", "MP", "W", "C", "C2", "C3", "C4", "C5", "S", "S2", "SP", "CB"}
GOODS_LISTS = {"M", "MV", "SP"}


# ---------- parsing ----------

def read(paths):
    out = []
    for p in paths:
        with open(p, encoding="utf-8", errors="replace") as f:
            for line in f:
                m = LINE_RE.search(line)
                if m:
                    out.append(m[1].split("|")[1:])
    return out


def kv(parts):
    d = {}
    for p in parts:
        if "=" in p:
            k, v = p.split("=", 1)
            d[k] = v
    return d


def goods_list(text):
    """'coal=38.03;wood=20.1' -> {'coal': '38.03', ...} (values unparsed)."""
    return dict(x.split("=", 1) for x in text.split(";") if "=" in x)


class Log:
    def __init__(self, rows):
        self.counts = Counter(r[0] for r in rows)
        self.fields = defaultdict(Counter)   # (type, field) -> ok/blank/text
        self.snaps = []                      # (date, version)
        self.markets = defaultdict(dict)     # (snap, market) -> {owner, prices, buy, sell, prod, gdp, gdp2}
        self.world = {}
        self.countries = defaultdict(dict)   # (snap, country) -> merged C..C5 fields
        self.states = defaultdict(dict)      # (snap, state) -> S, S2 fields and sp prices
        self.buildings = []
        self.pg = []                         # monthly player lines (v4)
        snap = -1  # lines before the first SNAP line: the start was not logged
        cb = sb = None
        cur = owner = None
        last = None
        for r in rows:
            t = r[0]
            prev, last = last, t  # prev: the type of the line before this one
            if t == "SNAP":
                self.snaps.append((r[1], r[2] if len(r) > 2 else ""))
                snap = len(self.snaps) - 1
                continue
            if t in ("M", "MV", "MP", "MT") and len(r) >= 5:
                m = self.markets[(snap, r[2])]
                m["date"], m["owner"] = r[1], r[3]
                body = r[4:]
                if t == "M":
                    m["prices"] = self._goods(t, body[0])
                elif t == "MT":  # v6: imports/exports/treaty imports/treaty exports
                    parts = {g: [num(x) for x in v.split("/")] for g, v in goods_list(body[0]).items()}
                    for i, k in enumerate(("imp", "exp", "timp", "texp")):
                        m[k] = {g: (p[i] if len(p) > i else None) for g, p in parts.items()}
                    for p in parts.values():
                        self.fields[("MT", "trade")]["ok" if len(p) == 4 and None not in p else "bad"] += 1
                elif t == "MV":
                    bs = goods_list(body[0])
                    m["buy"] = {g: num(v.split("/")[0]) for g, v in bs.items()}
                    m["sell"] = {g: num(v.split("/")[-1]) for g, v in bs.items()}
                    for v in bs.values():
                        self.fields[("MV", "buy/sell")]["ok" if None not in map(num, v.split("/")) else "bad"] += 1
                else:
                    d = kv(body[:2])  # gdp=..|gdp2=..|coal=1;wood=2
                    for k in ("gdp", "gdp2"):
                        m[k] = self._num("MP", k, d.get(k))
                    m["prod"] = self._goods("MP", body[2]) if len(body) > 2 else {}
            elif t == "W" and len(r) >= 4:
                self.world[r[2]] = self._num("W", "price", r[3])
            elif t in ("C", "C2", "C3", "C4", "C5", "C6", "C10") and len(r) >= 3:
                c = self.countries[(snap, r[2])]
                c["date"] = r[1]
                owner = r[2]
                for k, v in kv(r[3:]).items():
                    c[k] = v if k == "laws" else self._num(t, k, v)
                if t == "C6":
                    self.fields[("C6", "laws")]["ok" if re.fullmatch(r"[\d/]+", c.get("laws", "")) else "text"] += 1
            elif t in ("S", "S2") and len(r) >= 3:
                s = self.states[(snap, r[2])]
                s["owner"] = owner
                for k, v in kv(r[3:]).items():
                    s[k] = self._num(t, k, v)
            elif t == "S3" and len(r) >= 4:
                self.states[(snap, r[2])]["market"] = r[3]
                self.fields[("S3", "market")]["ok" if r[3] else "blank"] += 1
            elif t == "SP" and len(r) >= 4:
                # Right after SB: a building block's state (top 10, every 5
                # years). Otherwise: the player's state in the yearly snapshot.
                key = "sp_bld" if prev == "SB" else "sp"
                prices = self._goods("SP", r[3])
                self.states[(snap, r[2])][key] = prices
                if prev == "SB" and sb is not None:
                    # The building block's own tick. states[] keeps one per
                    # snapshot year, so the player's monthly blocks overwrite it.
                    sb["sp"] = prices
            elif t == "CB" and len(r) >= 4:
                d = kv(r[3:])
                cb = {"snap": snap, "date": r[1], "country": r[2], "rank": d.get("rank"),
                      "c_gdp": self._num("CB", "gdp", d["gdp"]) if "gdp" in d else None,
                      "c_wgdp": self._num("CB", "wgdp", d["wgdp"]) if "wgdp" in d else None}
            elif t == "PG" and len(r) >= 3:
                d = {k: self._num("PG", k, v) for k, v in kv(r[3:]).items()}
                self.pg.append(dict(d, date=r[1], country=r[2]))
            elif t == "SB" and len(r) >= 2:
                sb = {"state": r[1]}
            elif t == "B":
                cur = dict(cb or {}, state=(sb or {}).get("state"), lp=(sb or {}).get("sp"), **kv(r[1:]))
                cur["lvl"] = self._num("B", "lvl", cur.get("lvl"))
                self.buildings.append(cur)
            elif t in ("B2", "B3", "B4", "B5") and cur is not None:
                for k, v in kv(r[1:]).items():
                    if k == "cash":  # v6: current/max cash reserves
                        c0, _, c1 = v.partition("/")
                        cur["cash"], cur["cash_max"] = self._num(t, k, c0), self._num(t, "cash_max", c1)
                    else:
                        cur[k] = v if k == "pm" else self._num(t, k, v)

    def _num(self, t, k, v):
        x = num(v) if v not in (None, "") else None
        self.fields[(t, k)]["ok" if x is not None else ("blank" if not v else "text")] += 1
        return x

    def _goods(self, t, text):
        out = {}
        for g, v in goods_list(text).items():
            out[g] = num(v)
            self.fields[(t, "goods")]["ok" if out[g] is not None else "bad"] += 1
        return out


# ---------- game data ----------

class Static:
    def __init__(self, root):
        self.game = E.Game(root)
        self.slots = G.pm_slots(self.game)
        self.law_groups = G.law_slots(root)
        # Economies of scale class per building type: "eos" when a group in
        # its chain says economy_of_scale = yes and none says is_subsistence
        # (the rule in 00_building_groups.txt's header), "owner" for
        # ownership buildings (their chain says yes through
        # bg_urban_facilities: shown apart to see if the engine agrees),
        # "none" otherwise.
        self.eos = {}
        for b, blk in self.game.buildings.items():
            chain = self.game.bg_root(E.get(blk, "building_group"))
            flag = lambda key: any(E.get(self.game.bgroups.get(bg, []), key) == "yes" for bg in chain)
            if not flag("economy_of_scale") or flag("is_subsistence"):
                self.eos[b] = "none"
            elif "bg_owner_buildings" in chain:
                self.eos[b] = "owner"
            else:
                self.eos[b] = "eos"
        # GDP accounting class per building type.
        self.cat = {}
        for b, blk in self.game.buildings.items():
            chain = self.game.bg_root(E.get(blk, "building_group"))
            if "bg_owner_buildings" in chain:
                self.cat[b] = "owner"
            elif any(E.get(self.game.bgroups.get(bg, []), "is_subsistence") == "yes" for bg in chain):
                self.cat[b] = "subsistence"
            elif chain and chain[-1] in ("bg_government", "bg_military", "bg_monuments_hidden"):
                self.cat[b] = "government"
            else:
                self.cat[b] = "production"

    def category(self, btype):
        # Company headquarters are not in common/buildings: ownership buildings.
        return self.cat.get(btype, "owner" if "company" in (btype or "") else "production")

    def laws(self, code):
        """'3/1/...' -> {law group: law}, skipping 0 and out of range."""
        out = {}
        for (g, laws), x in zip(self.law_groups, (code or "").split("/")):
            j = num(x)
            if j and 0 < j <= len(laws):
                out[g] = laws[int(j) - 1]
        return out

    def pms(self, btype, code):
        """'3/1/0/0' -> active method keys, None where a slot is 0 or out of range."""
        out = []
        groups = self.slots.get(btype, [])
        for i, x in enumerate((code or "").split("/")):
            j = num(x)
            if j and i < len(groups) and 0 < j <= len(groups[i]):
                out.append(groups[i][int(j) - 1])
        return out

    def per_level(self, pms):
        """Base-price output value, input value and staff per level per week."""
        out = inp = staff = 0.0
        for pm in pms:
            goods, st, _ = self.game.pm_effects(pm)
            for g, q in goods.items():
                v = q * self.game.goods.get(g, 0)
                if q > 0:
                    out += v
                else:
                    inp -= v
            staff += sum(st.values())
        return out, inp, staff


# ---------- report ----------

def med(xs):
    xs = [x for x in xs if x is not None]
    return statistics.median(xs) if xs else None


def f(x, nd=2):
    return "-" if x is None else f"{x:,.{nd}f}"


def section(title):
    print(f"\n== {title} ==")


def coverage(log):
    section("0. Coverage")
    if log.snaps:
        print("snapshots: " + ", ".join(f"{d} ({v})" for d, v in log.snaps))
    else:
        print("no SNAP line: the yearly snapshot is not in these logs (rotated away?)")
    print("lines: " + ", ".join(f"{t} {n}" for t, n in sorted(log.counts.items())))
    bad = [(t, k, c) for (t, k), c in sorted(log.fields.items()) if c["ok"] < sum(c.values())]
    if not bad:
        print("every field printed a number")
    for t, k, c in bad:
        print(f"  {t}.{k}: {c['ok']} numbers, {c['blank']} blank, "
              f"{c['text'] + c['bad']} not numbers")


def gdp(log):
    rows = []
    for (snap, name), m in log.markets.items():
        if "prod" in m and "prices" in m:
            gross = sum((q or 0) * (m["prices"].get(g) or 0) for g, q in m["prod"].items())
            rows.append((name, m.get("date"), m.get("gdp"), m.get("gdp2"), gross))
    if not rows:
        return
    # Run 2026-12-04: the `gdp` script value is annual (52.0x the weekly
    # GetMarketGDPValue in the median market), so the test uses gdp2.
    section("1. GDP definition (weekly gdp2 = GetMarketGDPValue, per market)")
    print(f"{'market':28s} {'date':18s} {'gdp/gdp2':>9s} {'gdp2':>12s} {'sum prod x price':>16s} {'gdp2/sum':>9s}")
    for name, d, g1, g2, gross in sorted(rows, key=lambda r: -(r[4] or 0))[:15]:
        print(f"{name[:28]:28s} {d or '':18s} {f(g1 / g2 if g1 and g2 else None, 1):>9s} {f(g2, 0):>12s} "
              f"{f(gross, 0):>16s} {f(g2 / gross if g2 and gross else None, 3):>9s}")
    ratios = [g2 / gross for _, _, _, g2, gross in rows if g2 and gross]
    print(f"median gdp2 / (production x price) over {len(ratios)} markets: {f(med(ratios), 3)}")
    print("market production can miss output (subsistence?): small markets come out above 1")


def gdp_definitions(log, st):
    """Observer v4: GDP on the same tick as the country's buildings (CB line).

    Each candidate definition summed over the country's buildings, as a ratio
    to the weekly GDP. The one that sits at 1.00 in every country is how the
    game counts. Revenue and material expenses are at the prices the building
    actually trades at (local). The last row revalues them at market prices:
    each building's revenue and inputs are scaled by market / local price,
    weighted by its active methods' goods. Market prices come from the yearly
    M line, so they can be up to a year older than the block (months shown).

    Found 2026-12-04 (Lucca run, insights.md "How the game counts GDP"):
    revenue minus inputs, a loss counting as zero, without ownership
    buildings and trade centers, at market prices.
    """
    own_mkt = {(snap, d.get("owner")): m for (snap, m), d in log.markets.items()}
    months = {name: i for i, name in enumerate(
        ["January", "February", "March", "April", "May", "June", "July",
         "August", "September", "October", "November", "December"])}

    def month_index(date):  # "March 1, 1836" -> 1836*12 + 2
        try:
            mon, _, year = (date or "").replace(",", "").split()
            return int(year) * 12 + months[mon]
        except (ValueError, KeyError):
            return None

    def market_ratio(b, snap):
        """(output, input) market / local price ratio, or None if unpriced."""
        lp = b.get("lp")
        s = log.states.get((snap, b.get("state")), {})
        mname = s.get("market") or own_mkt.get((snap, b.get("country")))
        mp = log.markets.get((snap, mname), {}).get("prices")
        pms = st.pms(b.get("type"), b.get("pm"))
        if not (lp and mp and pms):
            return None
        oq, iq = Counter(), Counter()
        for pm in pms:
            for g, q in st.game.pm_effects(pm)[0].items():
                (oq if q > 0 else iq)[g] += abs(q)

        def r(qs):
            m = sum(q * (mp.get(g) or 0) for g, q in qs.items())
            loc = sum(q * (lp.get(g) or 0) for g, q in qs.items())
            return m / loc if loc else 1.0
        return r(oq), r(iq)

    blocks = defaultdict(lambda: defaultdict(float))
    meta = {}
    seen = set()
    for b in log.buildings:
        if b.get("c_wgdp") is None or b.get("mat") is None:
            continue
        # A block can be logged twice (archiver overlap after a rotation, or
        # a reload); summing both doubles that month.
        dup = (b.get("country"), b.get("date"), b.get("state"), b.get("type"))
        if dup in seen:
            continue
        seen.add(dup)
        key = (b.get("country"), b.get("date"))
        meta[key] = b["c_wgdp"]
        c = st.category(b.get("type"))
        rev, mat = b.get("rev") or 0, b.get("mat") or 0
        counted = c != "owner" and not (b.get("type") or "").endswith("trade_center")
        a = blocks[key]
        a["gross, all"] += rev
        a["gross, no ownership"] += rev * (c != "owner")
        a["value added, all but ownership"] += (rev - mat) * (c != "owner")
        a["value added, production + subsistence"] += (rev - mat) * (c in ("production", "subsistence"))
        a["income (GetLastIncome), no ownership"] += (b.get("inc") or 0) * (c != "owner")
        a["VA, loss = 0, no ownership/trade center, local"] += max(0.0, rev - mat) * counted
        snap = b.get("snap")
        rr = market_ratio(b, snap) if counted else None
        ro, ri = rr or (1.0, 1.0)
        a["VA, loss = 0, no ownership/trade center, market"] += max(0.0, rev * ro - mat * ri) * counted
        if snap is not None and 0 <= snap < len(log.snaps):
            mi, si = month_index(b.get("date")), month_index(log.snaps[snap][0])
            if mi is not None and si is not None:
                meta[key + ("age",)] = mi - si
    if not blocks:
        return
    section("8. GDP definitions against weekly GDP, same tick (observer v4)")
    names = list(next(iter(blocks.values())).keys())
    keys = [k for k in blocks if meta[k]]
    for label, sel in (("countries other than the player", [k for k in keys if k not in log_player_keys(log)]),
                       ("player, monthly", [k for k in keys if k in log_player_keys(log)])):
        if not sel:
            continue
        print(f"-- {label} ({len(sel)} blocks)")
        for n in names:
            ratios = [blocks[k][n] / meta[k] for k in sel]
            near = sum(abs(x - 1) <= 0.03 for x in ratios)
            print(f"{n:50s} median {f(med(ratios), 3):>7s}   range {f(min(ratios), 3)} to {f(max(ratios), 3)}"
                  f"   within 3%: {near}")
    fresh = [k for k in keys if meta.get(k + ("age",)) == 0]
    if fresh:
        n = "VA, loss = 0, no ownership/trade center, market"
        ratios = [blocks[k][n] / meta[k] for k in fresh]
        print(f"market prices from the same month as the block only ({len(fresh)} blocks): "
              f"median {f(med(ratios), 3)}, range {f(min(ratios), 3)} to {f(max(ratios), 3)}")
    print("1.000 everywhere = that definition is the game's; the market row uses yearly"
          " market prices, so expect a few % of noise from their age")


def log_player_keys(log):
    """(country, date) of the player's monthly blocks (CB rank 0)."""
    return {(b.get("country"), b.get("date")) for b in log.buildings if b.get("rank") in ("0", 0, 0.0)}


def player_monthly(log):
    if not log.pg:
        return
    section("9. Player GDP by month (observer v4)")
    print(f"{'date':18s} {'weekly GDP':>12s} {'change':>10s} {'levels':>7s}")
    print("only the branch the player kept: a row dated at or before an earlier one drops the rows after it")
    kept = []
    for r in log.pg:  # same reload rule as kept_snaps, one month precision
        d = snap_date(r.get("date") or "")
        if d is None:
            continue
        while kept and snap_date(kept[-1]["date"]) >= d:
            kept.pop()
        kept.append(r)
    last = None
    for r in kept:
        w = r.get("wgdp")
        ch = f(w - last, 0) if w is not None and last is not None else "-"
        print(f"{r['date']:18s} {f(w, 0):>12s} {ch:>10s} {f(r.get('levels'), 0):>7s}")
        last = w


def value_added(log):
    """Observer v4: sum of building revenue minus material expenses against GDP."""
    acc = defaultdict(lambda: [0.0, 0.0, 0, None])
    for b in log.buildings:
        if b.get("mat") is None or b.get("rev") is None:
            continue
        a = acc[(b.get("country"), b.get("date"))]
        a[0] += b["rev"]
        a[1] += b["mat"]
        a[2] += 1
    if not acc:
        return
    section("7. Value added: building revenue minus material expenses, against GDP")
    print("GDP from the yearly snapshot closest in date; buildings of other kinds included")
    print(f"{'country':28s} {'date':18s} {'n':>5s} {'rev/GDP':>8s} {'mat/GDP':>8s} {'(rev-mat)/GDP':>14s}")
    for (c, d), (rev, mat, n, _) in acc.items():
        snaps = [(s, x) for (s, name), x in log.countries.items() if name == c and x.get("gdp")]
        if not snaps:
            continue
        g = snaps[-1][1]["gdp"] / 52  # annual script value (52.0x weekly, run 2026-12-04)
        print(f"{(c or '?')[:28]:28s} {d or '':18s} {n:5d} {rev / g:8.2f} {mat / g:8.2f} {(rev - mat) / g:14.2f}")


def scale(log, st):
    rows = [b for b in log.buildings if b.get("type") in st.eos and b.get("lvl") and b.get("tp") is not None]
    if not rows:
        return
    section("2. Economies of scale: median throughput bonus by level")
    classes = ["eos", "owner", "none"]
    by = {k: defaultdict(list) for k in classes}
    for b in rows:
        if b.get("emp"):
            by[st.eos[b["type"]]][min(int(b["lvl"]), 41)].append(b["tp"])
    exact = defaultdict(lambda: [0, 0])  # level -> [tp == 1% x level, all], eos class
    for lvl, tps in by["eos"].items():
        exact[lvl] = [sum(1 for t in tps if abs(t - 0.01 * min(lvl, 20)) < 5e-4), len(tps)]
    print(f"{'level':>5s} | {'EoS':>6s} {'n':>4s} {'=1%xlvl':>8s} | {'owner':>6s} {'n':>4s} | "
          f"{'none':>6s} {'n':>4s} | {'1% x (lvl-1)':>12s}")
    for lvl in list(range(1, 26)) + [30, 41]:
        cells = [by[k].get(lvl, []) for k in classes]
        if any(cells):
            label = "41+" if lvl == 41 else str(lvl)
            e = exact.get(lvl, [0, 0])
            print(f"{label:>5s} | {f(med(cells[0]), 3):>6s} {len(cells[0]):4d} {e[0]:4d}/{e[1]:<3d} | "
                  f"{f(med(cells[1]), 3):>6s} {len(cells[1]):4d} | {f(med(cells[2]), 3):>6s} "
                  f"{len(cells[2]):4d} | {0.01 * (min(lvl, 20) - 1):12.2f}")
    print("staffed buildings only; levels 26 to 40 other than 30 omitted. EoS: data says yes,")
    print("not subsistence, not an ownership building. =1%xlvl: tp exactly 1% x min(level, 20).")


def revenue(log, st):
    rows = []
    for b in log.buildings:
        pms = st.pms(b.get("type"), b.get("pm"))
        if not pms or not b.get("emp") or not b.get("lvl") or b.get("rev") is None:
            continue
        out, inp, staff = st.per_level(pms)
        if out <= 0 or staff <= 0:
            continue
        occ = min(1.0, b["emp"] / (staff * b["lvl"]))
        expect = out * b["lvl"] * (1 + (b.get("tp") or 0)) * occ
        rows.append((b["type"], b["rev"] / expect, occ))
    if not rows:
        if any("pm" in b for b in log.buildings):
            print("\n(3. revenue: pm= present but nothing decoded; check PM_SLOTS and the game version)")
        return
    section("3. Revenue / base-price output (observer v2)")
    by = defaultdict(list)
    for t, r, _ in rows:
        by[t].append(r)
    print(f"median over {len(rows)} goods-producing buildings: {f(med([r for _, r, _ in rows]), 3)}")
    print(f"{'building':40s} {'n':>5s} {'median':>8s}")
    for t, rs in sorted(by.items(), key=lambda kv_: -len(kv_[1]))[:25]:
        print(f"{t[:40]:40s} {len(rs):5d} {f(med(rs), 3):>8s}")


def wages(log):
    rows = [b for b in log.buildings if b.get("emp") and b.get("wr") is not None]
    if not rows:
        return
    section("4. Wages in staffed buildings, by building snapshot")
    by = defaultdict(list)
    for b in rows:
        by[(b.get("date"), b.get("country"))].append(b)
    print(f"{'country':28s} {'date':18s} {'n':>5s} {'wage rate':>10s} {'avg annual wage':>16s}")
    for (d, c), bs in by.items():
        print(f"{(c or '?')[:28]:28s} {d or '':18s} {len(bs):5d} {f(med([b['wr'] for b in bs])):>10s} "
              f"{f(med([b.get('aw') for b in bs])):>16s}")


def local_prices(log):
    """Same-tick local against market prices, by market access band.

    A state's market: its S3 line (v4), else the market its owner owns, else
    the player's market for the player's states (v2, v3 logged only those).
    """
    by_name = {(snap, name): m["prices"] for (snap, name), m in log.markets.items() if "prices" in m}
    by_owner = {(snap, m.get("owner")): m["prices"] for (snap, _), m in log.markets.items() if "prices" in m}
    player = {name for (_, name), c in log.countries.items() if c.get("player") == 1}
    rows = []
    for (snap, state), s in log.states.items():
        if "sp" not in s:
            continue
        mp = by_name.get((snap, s.get("market"))) or by_owner.get((snap, s.get("owner")))
        if not mp and player:
            mp = next((by_owner.get((snap, p)) for p in player if by_owner.get((snap, p))), None)
        if not mp:
            continue
        spread = [abs(v / mp[g] - 1) for g, v in s["sp"].items() if v and mp.get(g)]
        if spread:
            rows.append((snap, state, s.get("owner"), s.get("ma"), med(spread)))
    if not rows:
        return
    section("5. Local against market prices (median good per state, same tick)")
    bands = [(1.0, 9), (0.9, 1.0), (0.75, 0.9), (0.5, 0.75), (0.0, 0.5)]
    print(f"{'market access':>15s} {'states':>7s} {'median spread':>14s} {'q1':>7s} {'q3':>7s}")
    for lo, hi in bands:
        v = sorted(r[4] for r in rows if r[3] is not None and lo <= r[3] < hi)
        if v:
            label = "100%" if lo == 1.0 else f"{lo:.0%} to {hi:.0%}"
            print(f"{label:>15s} {len(v):7d} {f(med(v), 3):>14s} {f(v[len(v) // 4], 3):>7s} "
                  f"{f(v[(3 * len(v)) // 4], 3):>7s}")
    for p in sorted(player):
        v = [r[4] for r in rows if r[2] == p] or [r[4] for r in rows if r[2] is None]
        if v:
            print(f"player ({p}): {len(v)} state snapshots, median {f(med(v), 3)}, "
                  f"range {f(min(v), 3)} to {f(max(v), 3)}")


def money(log, st):
    if not log.countries:
        return
    section("6. Countries (as logged; money is weekly unless the game says otherwise)")
    keys = ["player", "gdp", "wgdp", "inc", "exp", "pool", "poolchg", "divs", "cgov", "cpriv",
            "gwages", "inctax", "divtax", "polltax", "constax", "fees", "invinc",
            "cons", "used", "ugov", "upriv", "unused", "emp", "sub", "unemp"]
    groups = ("lawgroup_economic_system", "lawgroup_taxation", "lawgroup_trade_policy",
              "lawgroup_bureaucracy", "lawgroup_labor_rights")
    for (snap, name), c in log.countries.items():
        vals = " ".join(f"{k}={f(c[k], 0)}" for k in keys if k in c)
        print(f"{name} ({c.get('date')}): {vals}")
        laws = st.laws(c.get("laws"))
        if laws:
            print("    laws: " + ", ".join(laws[g].replace("law_", "") for g in groups if g in laws))


def write_csv(log, st, d):
    d.mkdir(parents=True, exist_ok=True)
    cols = ["date", "country", "rank", "state", "type", "name", "lvl", "emp", "wr", "aw",
            "rev", "wages", "tp", "tpt", "pm", "methods"]
    with open(d / "buildings.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(cols)
        for b in log.buildings:
            row = dict(b, methods=" ".join(st.pms(b.get("type"), b.get("pm"))))
            w.writerow([row.get(c, "") for c in cols])
    print(f"\nwrote {d / 'buildings.csv'} ({len(log.buildings)} rows)")


def snap_date(text):
    import datetime
    try:
        return datetime.datetime.strptime(text.strip(), "%B %d, %Y")
    except ValueError:
        return None


def kept_snaps(log):
    """Indices of the yearly snapshots on the timeline the player kept.

    A reload (or a new game) writes a snapshot dated at or before one already
    logged: everything from that date on belongs to the abandoned branch and
    is dropped. Precision is one snapshot: a reload between two snapshots
    leaves the earlier one, which both branches share."""
    kept = []
    for i, (date, _) in enumerate(log.snaps):
        d = snap_date(date)
        if d is None:
            continue
        while kept and snap_date(log.snaps[kept[-1]][0]) >= d:
            kept.pop()
        kept.append(i)
    return kept


def player_timeline(log, game):
    """Per yearly snapshot: the player's states (gained, lost), GDP, levels and
    law changes, so wars, annexations and law switches show without notes."""
    import gen_pme_observer as G  # law order the observer encodes in C6
    slots = G.law_slots(game)
    rows = []
    for i in kept_snaps(log):
        date = log.snaps[i][0]
        pc = [(c, d) for (s, c), d in log.countries.items() if s == i and d.get("player") == 1]
        if not pc:
            continue
        name, d = pc[0]
        states = {st for (s, st), v in log.states.items() if s == i and v.get("owner") == name}
        rows.append((date, name, d, states))
    if not rows:
        return
    section("10. Player timeline by year (states, GDP, laws)")
    prev = None
    for date, name, d, states in rows:
        line = f"{date:18s} {name}: {len(states)} states, GDP {f(d.get('gdp'), 0)}, levels {f(d.get('levels'), 0)}"
        if prev:
            gained, lost = sorted(states - prev[3]), sorted(prev[3] - states)
            if gained:
                line += f"\n    gained {len(gained)}: {', '.join(gained)}"
            if lost:
                line += f"\n    lost {len(lost)}: {', '.join(lost)}"
            old, new = prev[2].get("laws", "").split("/"), d.get("laws", "").split("/")
            for (grp, laws), a, b in zip(slots, old, new):
                if a != b and a.isdigit() and b.isdigit() and 0 < int(b) <= len(laws):
                    if 0 < int(a) <= len(laws):
                        line += f"\n    {grp}: {laws[int(a) - 1]} -> {laws[int(b) - 1]}"
                    else:  # e.g. navy model once the country gains a coast
                        line += f"\n    {grp}: now available, {laws[int(b) - 1]} (game default, not a switch)"
        print(line)
        prev = (date, name, d, states)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--logs-dir", type=Path)
    ap.add_argument("--csv-dir", type=Path)
    ap.add_argument("--game", type=Path, default=E.DEFAULT_GAME)
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")  # state names: Łódź, Cataluña
    logs = a.logs_dir or (ARCHIVE if (ARCHIVE / "debug.log").exists() else LIVE_LOGS)
    files = log_files(logs)
    rows = read(files)
    if not rows:
        sys.exit(f"no PME lines in {logs}: is smart_trade_observer in the playset?")
    print(f"logs: {logs} ({', '.join(p.name for p in files)})")
    log = Log(rows)
    st = Static(a.game)
    coverage(log)
    gdp(log)
    scale(log, st)
    revenue(log, st)
    wages(log)
    local_prices(log)
    money(log, st)
    value_added(log)
    gdp_definitions(log, st)
    player_monthly(log)
    player_timeline(log, a.game)
    if a.csv_dir:
        write_csv(log, st, a.csv_dir)


if __name__ == "__main__":
    main()
