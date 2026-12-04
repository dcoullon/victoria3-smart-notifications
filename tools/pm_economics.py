"""Production-method economics, read straight from the installed game files.

    python tools/pm_economics.py                 base-price pass, writes docs/pm-economics/
    python tools/pm_economics.py --game <dir>    another install (a beta, an old patch)

Everything is per building level per week, at full staffing, before any
throughput bonus. Throughput (economies of scale, techs, laws) multiplies
inputs and outputs together (vanilla loc: "A bonus or penalty to both input
and output"), so it scales GDP per level and per worker but never changes
which production method wins. Staff do not scale with throughput.

GDP follows vanilla's concept_gdp_desc: market value of goods produced, minus
the market value of goods used as inputs. Bureaucracy, tax capacity,
construction points and other non-goods outputs add nothing to GDP; they are
listed separately so they can be given a shadow price later.

Prices: base price from common/goods. PRICE_RANGE (defines) bounds every
market price to base * [1 - range, 1 + range]; the range pass uses that band.
"""
from __future__ import annotations

import argparse
import csv
import itertools
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
DEFAULT_GAME = Path(r"C:\Program Files (x86)\Steam\steamapps\common\Victoria 3\game")
OUT = REPO / "docs" / "pm-economics"

# ---------------------------------------------------------------------------
# Jomini parser: a block is a list of (key, op, value); bare list items have key None
# ---------------------------------------------------------------------------
TOKEN = re.compile(r'"[^"]*"|[{}]|[<>!?]=|==|[=<>]|[^\s{}=<>!?"]+')


def _strip_comments(text: str) -> str:
    out = []
    for line in text.splitlines():
        buf, q = [], False
        for ch in line:
            if ch == '"':
                q = not q
            if ch == "#" and not q:
                break
            buf.append(ch)
        out.append("".join(buf))
    return "\n".join(out)


def parse(text: str):
    toks = TOKEN.findall(_strip_comments(text.lstrip("\ufeff")))
    pos = 0

    def block():
        nonlocal pos
        items = []
        while pos < len(toks):
            t = toks[pos]
            if t == "}":
                pos += 1
                return items
            if t == "{":
                pos += 1
                items.append((None, None, block()))
                continue
            pos += 1
            if pos < len(toks) and toks[pos] in ("=", "?=", "<=", ">=", "<", ">", "!=", "=="):
                op = toks[pos]
                pos += 1
                if toks[pos] == "{":
                    pos += 1
                    items.append((t, op, block()))
                else:
                    items.append((t, op, toks[pos].strip('"')))
                    pos += 1
            else:
                items.append((None, None, t.strip('"')))
        return items

    return block()


def get(block, key, default=None):
    for k, _, v in block:
        if k == key:
            return v
    return default


def bare(block):
    return [v for k, _, v in (block or []) if k is None and isinstance(v, str)]


def load_dir(d: Path) -> dict:
    out = {}
    for f in sorted(d.glob("*.txt")):
        for k, _, v in parse(f.read_text(encoding="utf-8-sig", errors="replace")):
            if k and isinstance(v, list):
                out[k] = v
    return out


def num(v) -> float:
    try:
        return float(v)
    except (TypeError, ValueError):
        return 0.0


# ---------------------------------------------------------------------------
# Game data
# ---------------------------------------------------------------------------
class Game:
    def __init__(self, root: Path):
        c = root / "common"
        self.goods = {k: num(get(v, "cost")) for k, v in load_dir(c / "goods").items()}
        self.pop_types = load_dir(c / "pop_types")
        self.wage = {k: num(get(v, "wage_weight", 1)) for k, v in self.pop_types.items()}
        self.pms = load_dir(c / "production_methods")
        self.pmgs = load_dir(c / "production_method_groups")
        self.buildings = load_dir(c / "buildings")
        self.bgroups = load_dir(c / "building_groups")
        self.svals = {}
        for f in (c / "script_values").glob("*.txt"):
            for k, _, v in parse(f.read_text(encoding="utf-8-sig", errors="replace")):
                if k and isinstance(v, str):
                    self.svals[k] = num(v)
        self.techs = load_dir(c / "technology" / "technologies")
        eras = load_dir(c / "technology" / "eras")
        self.era_cost = {k: num(get(v, "technology_cost")) for k, v in eras.items()}
        defines = (c / "defines" / "00_defines.txt").read_text(encoding="utf-8-sig")
        self.price_range = float(re.search(r"PRICE_RANGE\s*=\s*([\d.]+)", defines).group(1))

    def bg_root(self, bg):
        seen = []
        while bg and bg not in seen:
            seen.append(bg)
            parent = get(self.bgroups.get(bg, []), "parent_group")
            if not parent:
                break
            bg = parent
        return seen

    def pm_effects(self, name):
        """Goods in/out, staff, and everything else, per level per week at full staff."""
        pm = self.pms.get(name, [])
        goods = defaultdict(float)     # + output, - input
        staff = defaultdict(float)
        other = defaultdict(float)
        for scope in ("building_modifiers", "country_modifiers", "state_modifiers"):
            sb = get(pm, scope) or []
            for scaling, _, mods in sb:
                if not isinstance(mods, list):
                    continue
                for k, _, v in mods:
                    m = re.fullmatch(r"goods_(input|output)_(\w+?)_add", k or "")
                    e = re.fullmatch(r"building_employment_(\w+?)_add", k or "")
                    if m:
                        goods[m.group(2)] += num(v) * (1 if m.group(1) == "output" else -1)
                    elif e:
                        staff[e.group(1)] += num(v)
                    elif k:
                        other[k] += num(v)
        return dict(goods), dict(staff), dict(other)

    def pm_unlock(self, name):
        pm = self.pms.get(name, [])
        return {
            "techs": bare(get(pm, "unlocking_technologies")),
            "laws": bare(get(pm, "unlocking_laws")),
            "disallow": bare(get(pm, "disallowing_laws")),
            "principles": bare(get(pm, "unlocking_principles")),
            "default": get(pm, "is_default") == "yes",
        }

    def tech_era(self, t):
        return get(self.techs.get(t, []), "era", "?")


def value(goods: dict, prices: dict) -> float:
    return sum(q * prices.get(g, 0) for g, q in goods.items())


# ---------------------------------------------------------------------------
# Analysis
# ---------------------------------------------------------------------------
# Scope v1 (user, 2026-12-02): goods producers, government administration and
# the construction sector. Infrastructure, urban and subsistence come later.
SKIP_BG = {"bg_monuments", "bg_monuments_hidden", "bg_military", "bg_canals",
           "bg_subsistence_agriculture", "bg_subsistence_ranching", "bg_subsistence_fishing",
           "bg_private_infrastructure", "bg_infrastructure", "bg_urban_facilities", "bg_trade",
           "bg_cossack_host", "bg_service", "bg_skyscraper", "bg_technology", "bg_owner_buildings"}
KEEP_BG = {"bg_construction"}


def group_kind(pmg_name):
    n = pmg_name.lower()
    if "ownership" in n:
        return "ownership"
    if "automation" in n:
        return "automation"
    if "transportation" in n or "transport" in n:
        return "transport"
    if "base" in n:
        return "base"
    return "secondary"


def analyse(game: Game):
    base = game.goods
    rows_pm, rows_bld = [], []
    for bname, b in game.buildings.items():
        bg = get(b, "building_group")
        chain = game.bg_root(bg)
        if not bg or (bg not in KEEP_BG and any(x in SKIP_BG for x in chain)):
            continue
        pmgs = bare(get(b, "production_method_groups"))
        if not pmgs:
            continue
        cost = get(b, "required_construction")
        cpoints = game.svals.get(cost, num(cost))
        unlock = bare(get(b, "unlocking_technologies"))
        options = []
        for g in pmgs:
            pms = bare(get(game.pmgs.get(g, []), "production_methods"))
            if not pms:
                continue
            kind = group_kind(g)
            effs = []
            for p in pms:
                goods, staff, other = game.pm_effects(p)
                effs.append((p, goods, staff, other, game.pm_unlock(p)))
            options.append((g, kind, effs))
            # per-PM row, delta versus the group's first PM
            p0, g0, s0, o0, _ = effs[0]
            for p, goods, staff, other, ul in effs:
                gdp = value(goods, base)
                d_gdp = gdp - value(g0, base)
                d_staff = sum(staff.values()) - sum(s0.values())
                d_wage = sum(v * game.wage.get(k, 1) for k, v in staff.items()) - \
                    sum(v * game.wage.get(k, 1) for k, v in s0.items())
                rows_pm.append({
                    "building": bname, "group": g, "kind": kind, "pm": p,
                    "techs": " ".join(ul["techs"]), "era": " ".join(sorted({game.tech_era(t) for t in ul["techs"]})),
                    "laws": " ".join(ul["laws"]),
                    "gdp_level": round(gdp, 1), "d_gdp_vs_first": round(d_gdp, 1),
                    "staff": sum(staff.values()), "d_staff_vs_first": d_staff,
                    "d_wage_units_vs_first": d_wage,
                    "goods": json.dumps({k: v for k, v in goods.items()}),
                    "staff_detail": json.dumps(staff),
                    "other": json.dumps({k: v for k, v in other.items()}),
                })
        # building-level: every combination of non-ownership groups; ownership at its first PM
        choice_sets = []
        for g, kind, effs in options:
            choice_sets.append(effs[:1] if kind == "ownership" else effs)
        best = None
        n_combo = 0
        for combo in itertools.product(*choice_sets):
            n_combo += 1
            goods = defaultdict(float)
            staff = defaultdict(float)
            other = defaultdict(float)
            techs = set()
            for p, gd, st, ot, ul in combo:
                for k, v in gd.items():
                    goods[k] += v
                for k, v in st.items():
                    staff[k] += v
                for k, v in ot.items():
                    other[k] += v
                techs.update(ul["techs"])
            gdp = value(goods, base)
            heads = sum(staff.values())
            wu = sum(v * game.wage.get(k, 1) for k, v in staff.items())
            rec = {
                "building": bname, "bg": bg, "combo": " + ".join(p for p, *_ in combo),
                "gdp_level": round(gdp, 1), "staff": heads,
                "gdp_per_1k_workers": round(gdp / heads * 1000, 1) if heads else None,
                "gdp_per_1k_wage_units": round(gdp / wu * 1000, 1) if wu else None,
                "construction": cpoints,
                "gdp_per_construction_point": round(gdp / cpoints, 3) if cpoints else None,
                "latest_era": max([game.tech_era(t) for t in techs] or ["era_0"]),
                "techs": " ".join(sorted(techs)),
                "non_goods": json.dumps({k: v for k, v in other.items() if not k.endswith("_mult")}),
            }
            rows_bld.append(rec)
    return rows_pm, rows_bld


def write_csv(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--game", type=Path, default=DEFAULT_GAME)
    a = ap.parse_args(argv)
    game = Game(a.game)
    rows_pm, rows_bld = analyse(game)
    write_csv(OUT / "pm_rows.csv", rows_pm)
    write_csv(OUT / "building_combos.csv", rows_bld)
    (OUT / "inputs.json").write_text(json.dumps({
        "goods_base_price": game.goods, "wage_weight": game.wage,
        "era_cost": game.era_cost, "price_range": game.price_range}, indent=1), encoding="utf-8")
    print(f"{len(game.pms)} PMs, {len(game.buildings)} buildings parsed; "
          f"{len(rows_pm)} PM rows, {len(rows_bld)} building combos written to {OUT}")


if __name__ == "__main__":
    sys.exit(main())
