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
  5. Local against market prices in the player's states, with market access.
  6. Country money and construction lines (C2, C4, C5), as logged.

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
        snap = -1  # lines before the first SNAP line: the start was not logged
        cb = sb = None
        cur = None
        last = None
        for r in rows:
            t = r[0]
            prev, last = last, t  # prev: the type of the line before this one
            if t == "SNAP":
                self.snaps.append((r[1], r[2] if len(r) > 2 else ""))
                snap = len(self.snaps) - 1
                continue
            if t in ("M", "MV", "MP") and len(r) >= 5:
                m = self.markets[(snap, r[2])]
                m["date"], m["owner"] = r[1], r[3]
                body = r[4:]
                if t == "M":
                    m["prices"] = self._goods(t, body[0])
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
            elif t in ("C", "C2", "C3", "C4", "C5") and len(r) >= 3:
                c = self.countries[(snap, r[2])]
                c["date"] = r[1]
                for k, v in kv(r[3:]).items():
                    c[k] = self._num(t, k, v)
            elif t in ("S", "S2") and len(r) >= 3:
                s = self.states[(snap, r[2])]
                for k, v in kv(r[3:]).items():
                    s[k] = self._num(t, k, v)
            elif t == "SP" and len(r) >= 4:
                # Right after SB: a building block's state (top 10, every 5
                # years). Otherwise: the player's state in the yearly snapshot.
                key = "sp_bld" if prev == "SB" else "sp"
                self.states[(snap, r[2])][key] = self._goods("SP", r[3])
            elif t == "CB" and len(r) >= 4:
                cb = {"snap": snap, "date": r[1], "country": r[2], "rank": kv(r[3:]).get("rank")}
            elif t == "SB" and len(r) >= 2:
                sb = {"state": r[1]}
            elif t == "B":
                cur = dict(cb or {}, state=(sb or {}).get("state"), **kv(r[1:]))
                cur["lvl"] = self._num("B", "lvl", cur.get("lvl"))
                self.buildings.append(cur)
            elif t in ("B2", "B3") and cur is not None:
                for k, v in kv(r[1:]).items():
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
    player = {name for (snap, name), c in log.countries.items() if c.get("player") == 1}
    pm = {snap: m["prices"] for (snap, _), m in log.markets.items()
          if m.get("owner") in player and "prices" in m}
    rows = []
    for (snap, state), s in log.states.items():
        mp = pm.get(snap)
        if not mp or "sp" not in s:
            continue
        spread = [abs(v / mp[g] - 1) for g, v in s["sp"].items() if v and mp.get(g)]
        rows.append((state, s.get("ma"), med(spread), len(spread)))
    if not rows:
        return
    section("5. Local against market prices, player's states")
    print(f"{'state':28s} {'market access':>13s} {'median |local/market - 1|':>26s} {'goods':>6s}")
    for state, ma, sp, n in sorted(rows, key=lambda r: -(r[2] or 0)):
        print(f"{state[:28]:28s} {f(ma, 3):>13s} {f(sp, 3):>26s} {n:6d}")


def money(log):
    if not log.countries:
        return
    section("6. Countries (as logged; money is weekly unless the game says otherwise)")
    keys = ["player", "gdp", "wgdp", "inc", "exp", "pool", "poolchg", "divs", "cgov", "cpriv",
            "gwages", "inctax", "divtax", "polltax", "constax", "fees", "invinc",
            "cons", "used", "ugov", "upriv", "unused", "emp", "sub", "unemp"]
    for (snap, name), c in log.countries.items():
        vals = " ".join(f"{k}={f(c[k], 0)}" for k in keys if k in c)
        print(f"{name} ({c.get('date')}): {vals}")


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
    money(log)
    if a.csv_dir:
        write_csv(log, st, a.csv_dir)


if __name__ == "__main__":
    main()
