"""Closed-market model of a GDP-maxing economy, version 1 (docs/pm-economics/model-spec.md).

    python tools/gdp_model.py                       # all four build rules, 1836 to 1900
    python tools/gdp_model.py --rule loop           # one rule, with its full detail
    python tools/gdp_model.py --rule returned --returned-net 1   # money returned per point, netted
    python tools/gdp_model.py --techs               # rank techs by GDP added (profit rule)
    python tools/gdp_model.py --techs --top 15      # only the 15 best from tech_priority.json
    python tools/gdp_model.py --accept              # acceptance checks 1 to 5
    python tools/gdp_model.py --json <path>         # also write the run summaries

One country, one closed market, monthly steps from January 1836 to December
1900. Every flow is computed per week, as the game does, and a month is
52 / 12 = 4.33 weeks.

Each month:
1. Methods. Each building type takes the method combination with the highest
   profit per level (see 7 for the prices used), among those its techs allow. Labour
   groups take their law-neutral default method; methods
   gated by a law are left out; combinations needing a good no modelled
   building makes (services, transportation) are left out.
2. Production. Methods' goods x levels x throughput. Throughput = economies of
   scale (+1% per level, cap 20, +10 with mechanized workshops, +20 more with
   shift work; one building per type, so a type's levels all count) + tech
   throughput bonuses (cotton gin...). Output x (1 - shortage penalty).
3. Shortage penalty (defines): a building's worst input with supply below
   half of demand costs 5% of output at a ratio of 0.5, rising linearly to
   50% near 0; 75% when the input has no supply at all. The construction
   sector gets the same penalty on points.
4. Demand. Building inputs; construction goods; government administration
   paper; pops' spending on the wealth 15 basket.
5. Prices. base x (1 + 0.75 x clamp((buy - sell) / min(buy, sell), -1, 1)),
   0.25x when nothing is bought, 1.75x when nothing is sold. Damped over 4
   passes a month (half way each pass) so pop demand and prices settle.
   Building methods: each type wants the best combination at base prices
   for goods the rule can make (market price for the rest) and switches
   once the market can feed the new inputs; until then those inputs count
   as demand for the build rule, which builds their producers first. The construction
   method is the cheapest per point at the prices the switch would cause.
   While a cheaper method (at base prices) is unlocked and the rule can
   make its goods, the build rule treats those goods as already demanded,
   so it builds the inputs first and the switch follows.
6. Money. Profit = revenue - inputs - wages. Dividends = positive profit.
   Treasury = income tax on wages + dividend tax. A share of the treasury
   goes to non-construction spending (army, interest...); administration
   paper and wages come out of that share, the rest is paid out as wages.
   Investment pool = a share of after-tax dividends. Treasury remainder +
   pool buy construction points at the current cost per point.
7. Construction. Points bank up; the build rule picks a building type; one
   level is added when the bank covers its construction cost, then prices
   move before the next pick.

GDP per week = sum over building types of max(0, revenue - inputs) at market
prices (the observed rule). Monthly GDP = weekly x 52 / 12. Also tracked at
base prices ("real" GDP), because market-price GDP rises when goods are
scarce: an economy that starves a market of manufactured goods scores
higher for a while without producing more.

Build rules:
- profit: fix the worst good with supply/demand under 0.6 first (build its
  best-paying producer), otherwise the highest profit per construction point
  for the new level at the prices it would face.
- loop: same shortage fix, then always the best building making a good the
  current construction method uses, unless another building's profit per
  point beats it by more than the margin (default 1.25x). Exceptions counted.
- ai: same shortage fix (at 0.5), then a random pick among profitable types,
  weighted by profit per point (seeded). Crude stand-in for the AI.
- agrarian: profit rule limited to farms, plantations, ranches, logging and
  fishing.
- returned: same shortage fix, then the most construction money returned per
  construction point (Damien, 2026-12-04):
      (r_p x marginal profit + t_w x wages + loop kept) / construction points
  marginal profit = the new level's profit minus the price change it causes
  on the existing levels' output and inputs of that type (exact price
  formula difference; price_slope gives its derivative); r_p = the share of a unit of profit that reaches
  construction: (1 - overhead) x dividend tax + reinvest x (1 - dividend
  tax); t_w = (1 - overhead) x income tax, the same for wages; loop kept =
  for the current construction method's goods, the price drop the new level
  causes x construction's weekly use x (1 - r_p): a transfer from producers
  to construction, worth only the part producers' profit would not have
  returned anyway. Both shares come from the Params money split, no new
  constants.
  --returned-net 1: the own-price correction also credits the other
  buildings that buy (or sell) the same goods, since their profit returns at
  the same r_p; without it the rule prices like a monopolist that owns only
  the sellers.

Assumptions (all [assumed], defaults in Params, every one a CLI flag):
- Wage rate 257.6 per 10,000 weighted workers per week, fixed: the median
  production-building wage rate in the Lucca run, February 1836
  (pme_run_2026-12-04_lucca). Workers unlimited (lens 1 only).
- Taxes: income 20%, dividends 10% (proportional taxation, medium level);
  consumption tax and minting left out.
- 40% of tax revenue goes to non-construction spending.
- 25% of after-tax dividends goes to the investment pool (between the
  capitalist 0.30 and aristocrat 0.20 base rates, no economic system
  modifier).
- Government administration: one level per 25 production levels, on the best
  paper method its techs allow.
- Pops spend all their income on the wealth 15 buy package (--wealth).
- The part of the 1836 economy not modelled (subsistence farms and urban
  centres: 41.3% of observed 1836 GDP, 0.704x the rest, lens1.json) adds a
  constant pop income of 0.704x the model's first-month GDP, spent on the
  same basket (--other-income). It supplies nothing.
  Wealth 15 and this income are calibrated: with wealth 10 and no other
  income the ai rule put 36.8% of Feb 1841 GDP in a different type than
  observed; with both, 25.6% (wealth 20: 26.0%). Inside a need,
  goods split by entry weight x the good's market supply, clamped to the
  entry's min and max share; the need's default good takes it all when none
  of its goods is supplied. Goods no modelled building makes are dropped.
- Resource cap: at most 300 levels per farm, plantation, ranch, logging,
  fishing, mining or oil type, all of them available (no climate limits) (generous for a mid-size country; 0 = none).
- No states, no infrastructure, no trade, no population.
- Military industry, shipyards and gold are left out (no military demand).
- Starting state: 250 production levels split to match the observed 1836
  GDP shares (lens1.json) at the observed value added per level.
- Tech timeline: every tech of era k is researched on 1 January of
  1836, 1850, 1865, 1880, 1895 for eras 1 to 5.

Acceptance (2026-12-04), run with --accept:
1. The price formula matches hand-computed values on synthetic buy/sell
   pairs, including the 0.25x/1.75x clamps and zero supply or demand.
2. GDP counts a loss-making building as zero.
3. Each rule runs 1836 to 1900 in under a minute.
4. The ai rule's GDP shares in February 1841 against the observed 1841
   shares (modelled types only, renormalised): the gap per top type is
   printed, no threshold.
5. loop against profit: final GDP, how often the loop exception fires and
   for which buildings.
"""
import argparse
import contextlib
import io
import itertools
import json
import sys
import time
from collections import Counter, defaultdict
from dataclasses import dataclass, field, replace
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pm_economics as E  # noqa: E402
import pm_rank_prices as P  # noqa: E402

REPO = Path(__file__).resolve().parent.parent
LENS1 = REPO / "docs/pm-economics/lens1.json"
TECH_PRIORITY = REPO / "docs/pm-economics/tech_priority.json"
WEEKS_PER_MONTH = 52 / 12
g = P.g

GOODS = sorted(g.goods)
GI = {k: i for i, k in enumerate(GOODS)}
NG = len(GOODS)
BASEP = np.array([g.goods[k] for k in GOODS], dtype=float)

EXCLUDE_BG = {"bg_military_industry", "bg_ship_construction", "bg_gold_fields"}
EXCLUDE_B = {"building_gold_mine"}
AGRARIAN_BG = {"bg_agriculture", "bg_staple_crops", "bg_plantations", "bg_ranching",
               "bg_logging", "bg_fishing", "bg_rubber"}
EOS_TECHS = {"mechanized_workshops": 10, "shift_work": 20}
CONSTRUCTION_PMS = ["pm_wooden_buildings", "pm_iron_frame_buildings",
                    "pm_steel_frame_buildings", "pm_arc_welded_buildings"]
ADMIN_PMS = ["pm_simple_organization", "pm_horizontal_drawer_cabinets",
             "pm_vertical_filing_cabinets", "pm_switch_boards"]
ADMIN_STAFF = {"clerks": 500.0, "bureaucrats": 500.0}  # base group + professional bureaucrats
KEY_GOODS = ["grain", "wood", "fabric", "clothes", "furniture", "iron", "coal", "tools",
             "steel", "glass", "explosives", "paper", "liquor", "sugar"]


@dataclass
class Params:
    wage: float = 257.6
    income_tax: float = 0.20
    dividend_tax: float = 0.10
    overhead: float = 0.40
    reinvest: float = 0.25
    admin_per_levels: float = 25.0
    start_levels: int = 250
    resource_cap: int = 300
    wealth: int = 15
    other_income: float = 0.704
    loop_margin: float = 1.25
    returned_net: int = 0   # returned rule: 1 = credit the price change to the other buildings
                            # that buy or sell the same goods (also returned at r_p)
    fix_threshold: float = 0.6
    ai_fix_threshold: float = 0.5
    era_year: dict = field(default_factory=lambda: {1: 1836, 2: 1850, 3: 1865, 4: 1880, 5: 1895})
    start: int = 1836
    end: int = 1900
    seed: int = 1


# ---------------------------------------------------------------- formulas

def price(buy, sell, base=BASEP):
    """The game's price formula, vectorised; buy and sell in units per week."""
    buy, sell = np.asarray(buy, float), np.asarray(sell, float)
    lo = np.minimum(buy, sell)
    with np.errstate(divide="ignore", invalid="ignore"):
        d = np.where(lo > 0, (buy - sell) / np.where(lo > 0, lo, 1), 0.0)
    d = np.clip(d, -1, 1)
    d = np.where((sell <= 0) & (buy > 0), 1.0, d)
    d = np.where((buy <= 0) & (sell > 0), -1.0, d)
    return base * (1 + 0.75 * d)


def price_slope(buy, sell, base=BASEP):
    """(dp/dsell, dp/dbuy) of the price formula; 0 at the 0.25x/1.75x clamps.

    sell < buy: p = base (1 + 0.75 (buy - sell) / sell): dp/dsell = -0.75 base buy / sell^2,
                dp/dbuy = 0.75 base / sell.
    sell >= buy: p = base (1 + 0.75 (buy - sell) / buy): dp/dsell = -0.75 base / buy,
                 dp/dbuy = 0.75 base sell / buy^2."""
    buy, sell = np.asarray(buy, float), np.asarray(sell, float)
    pos = (buy > 0) & (sell > 0)
    b, s = np.where(pos, buy, 1.0), np.where(pos, sell, 1.0)
    short = s < b
    ds = np.where(short, -0.75 * base * b / s ** 2, -0.75 * base / b)
    db = np.where(short, 0.75 * base / s, 0.75 * base * s / b ** 2)
    with np.errstate(divide="ignore", invalid="ignore"):
        x = np.where(short, (b - s) / s, (b - s) / b)
    inside = pos & (np.abs(x) < 1)
    return np.where(inside, ds, 0.0), np.where(inside, db, 0.0)


def shortage_penalty(r):
    """Output penalty for the worst input's supply/demand ratio r (defines)."""
    r = np.asarray(r, float)
    pen = np.where(r < 0.5, 0.05 + 0.45 * (0.5 - r) / 0.5, 0.0)
    return np.where(r <= 0, 0.75, pen)


def gdp_week(revenue, inputs):
    """Observed GDP rule: value added per building type, a loss counting as zero."""
    return float(np.maximum(0.0, np.asarray(revenue, float) - np.asarray(inputs, float)).sum())


def wage_weight(staff):
    return sum(v * g.wage.get(k, 1.0) for k, v in staff.items())


def gvec(goods):
    v = np.zeros(NG)
    for k, q in goods.items():
        if k in GI:
            v[GI[k]] += q
    return v


def tech_era(t):
    return P.ERA.get(g.tech_era(t), 0)


# ---------------------------------------------------------------- static data

class Static:
    def __init__(self):
        raw = P.load_buildings()
        self.names, self.cp, self.bg, self.btechs, self.combos = [], [], [], [], []
        keep = {b: B for b, B in raw.items() if b not in EXCLUDE_B and B["bg"] not in EXCLUDE_BG and B["cp"]}
        producible = set()
        for B in keep.values():
            for _, _, pms in B["groups"]:
                for p in pms:
                    producible |= {k for k, v in p["goods"].items() if v > 0}
        self.producible = producible
        for bname, B in sorted(keep.items()):
            sets = []
            for pmg, kind, pms in B["groups"]:
                if any(x in pmg for x in P.LABOUR):
                    # Law-neutral labour: the default method. (pms[-1], as in
                    # pm_rank_prices.py, is radio stations for tobacco.)
                    sets.append([p for p in pms if "default" in p["pm"]][:1] or [pms[-1]])
                    continue
                sets.append([p for p in pms if not p["laws"]] or [pms[0]])
            rows = []
            for c in itertools.product(*sets):
                goods, staff, techs = defaultdict(float), defaultdict(float), set()
                for p in c:
                    for k, v in p["goods"].items():
                        goods[k] += v
                    for k, v in p["staff"].items():
                        staff[k] += v
                    techs |= set(p["techs"])
                if any(v < 0 and k not in producible for k, v in goods.items()):
                    continue
                rows.append((gvec(goods), wage_weight(staff), frozenset(techs), [p["pm"] for p in c]))
            if not rows:
                continue
            self.names.append(bname[9:])
            self.cp.append(B["cp"])
            self.bg.append(B["bg"])
            self.btechs.append(frozenset(E.bare(E.get(g.buildings[bname], "unlocking_technologies"))))
            net = np.array([r[0] for r in rows])
            self.combos.append(dict(net=net, out=np.maximum(net, 0), inp=np.maximum(-net, 0),
                                    ww=np.array([r[1] for r in rows]), techs=[r[2] for r in rows],
                                    pms=[r[3] for r in rows]))
        self.cp = np.array(self.cp, float)
        self.nb = len(self.names)
        self.idx = {n: i for i, n in enumerate(self.names)}
        self.agrarian = np.array([bg in AGRARIAN_BG for bg in self.bg])
        self.resource = np.array([bool({"bg_agriculture", "bg_extraction", "bg_plantations", "bg_ranching"}
                                       & set(g.bg_root(bg))) for bg in self.bg])
        # Tech throughput bonuses on building types.
        self.tp_tech = defaultdict(dict)  # building index -> {tech: bonus}
        for t, blk in g.techs.items():
            mods = E.get(blk, "modifier") or []
            if not isinstance(mods, list):
                continue
            for k, _, v in mods:
                if k and k.startswith("building_") and k.endswith("_throughput_add"):
                    b = k[len("building_"):-len("_throughput_add")]
                    if b in self.idx:
                        self.tp_tech[self.idx[b]][t] = E.num(v)
        # Construction methods: (techs, points per level per week, goods vector, wage weight).
        self.cons = []
        for pm in CONSTRUCTION_PMS:
            goods, staff, other = g.pm_effects(pm)
            self.cons.append(dict(pm=pm, techs=frozenset(g.pm_unlock(pm)["techs"]),
                                  pts=other.get("country_construction_add", 0.0),
                                  goods=-gvec(goods), ww=wage_weight(staff)))
        self.admin = []
        for pm in ADMIN_PMS:
            goods, _, _ = g.pm_effects(pm)
            if any(k not in producible for k in goods):
                continue
            self.admin.append(dict(pm=pm, techs=frozenset(g.pm_unlock(pm)["techs"]), goods=-gvec(goods)))
        self.admin_ww = wage_weight(ADMIN_STAFF)
        self._needs = {}
        # Techs that change something in the model.
        rel = set()
        for C in self.combos:
            for ts in C["techs"]:
                rel |= ts
        for ts in self.btechs:
            rel |= ts
        for d in self.tp_tech.values():
            rel |= set(d)
        rel |= set(EOS_TECHS)
        for c in self.cons + self.admin:
            rel |= c["techs"]
        self.relevant_techs = sorted(t for t in rel if t in g.techs)

    def needs(self, wealth):
        if wealth not in self._needs:
            self._needs[wealth] = self._basket(wealth)
        return self._needs[wealth]

    def _basket(self, wealth):
        root = Path(E.DEFAULT_GAME)
        needs = E.load_dir(root / "common/pop_needs")
        pkg = E.get(E.load_dir(root / "common/buy_packages")[f"wealth_{wealth}"], "goods")
        out = []
        for need, _, qty in pkg:
            blk = needs.get(need, [])
            entries = []
            for k, _, e in blk:
                if k != "entry":
                    continue
                gd = E.get(e, "goods")
                if gd not in self.producible:
                    continue
                entries.append((GI[gd], E.num(E.get(e, "weight") or 1), E.num(E.get(e, "min_supply_share") or 0),
                                E.num(E.get(e, "max_supply_share") or 1)))
            if not entries:
                continue
            default = E.get(blk, "default")
            dflt = GI[default] if default in self.producible else entries[0][0]
            out.append(dict(need=need, qty=E.num(qty), entries=entries, default=dflt))
        return out


_STATIC = None


def static():
    global _STATIC
    if _STATIC is None:
        with contextlib.redirect_stdout(io.StringIO()):
            _STATIC = Static()
    return _STATIC


# ---------------------------------------------------------------- the model

class Model:
    def __init__(self, rule="profit", params=None, exclude=(), start_levels=None):
        self.S = S = static()
        self.rule, self.p = rule, params or Params()
        self.exclude = set(exclude)
        self.L = np.zeros(S.nb) if start_levels is None else np.array(start_levels, float)
        if start_levels is None:
            self._start_state()
        self.prices = BASEP.copy()
        self.mult = np.ones(S.nb)
        self.choice = np.full(S.nb, -1)
        self.bank = 0.0
        self.project = None
        self.rng = np.random.default_rng(self.p.seed)
        self.researched = None
        self.log = dict(gdp=[], real=[], builds=[], snap={}, exceptions=Counter(), fixes=Counter(), points=[])

    def _start_state(self):
        S = self.S
        rows = json.loads(LENS1.read_text(encoding="utf-8"))["1836"]
        w = np.zeros(S.nb)
        for r in rows:
            i = S.idx.get(r["type"])
            if i is not None and r.get("va", 0) > 0:
                w[i] = r["share"] / r["va"]
        x = w / w.sum() * self.p.start_levels
        L = np.floor(x)
        rem = int(self.p.start_levels - L.sum())
        L[np.argsort(-(x - L))[:rem]] += 1
        self.L = L

    # -- tech state
    def techs_at(self, year):
        return {t for t in g.techs if 0 < tech_era(t) and self.p.era_year.get(tech_era(t), 9999) <= year} - self.exclude

    def set_techs(self, R):
        S = self.S
        self.researched = R
        self.avail = [np.array([ts <= R for ts in C["techs"]]) if S.btechs[i] <= R else np.zeros(len(C["techs"]), bool)
                      for i, C in enumerate(S.combos)]
        self.unlocked = np.array([a.any() for a in self.avail])
        self.eos_cap = 20 + sum(v for t, v in EOS_TECHS.items() if t in R)
        self.tp_bonus = np.array([sum(v for t, v in S.tp_tech.get(i, {}).items() if t in R) for i in range(S.nb)])
        allowed = self.unlocked & (S.agrarian if self.rule == "agrarian" else True)
        self.makeable = np.zeros(NG, bool)
        for i in np.nonzero(allowed)[0]:
            self.makeable |= (S.combos[i]["out"][self.avail[i]] > 0).any(0)
        cons = [c for c in S.cons if c["techs"] <= R]
        self.cons_opts = cons
        adm = [a for a in S.admin if a["techs"] <= R]
        self.admin_goods = adm[-1]["goods"] if adm else np.zeros(NG)

    def throughput(self, L):
        return 1 + 0.01 * np.minimum(L, self.eos_cap) + self.tp_bonus

    # -- one month
    def choose_methods(self):
        """Prepare, then switch: the method each type wants and when it gets it.

        Wanted: the best combination at base prices for goods the rule can
        make (market price for the rest), 5% better than the current one.
        The switch happens only once the market can feed it: every input it
        adds keeps supply at 90% of demand or more after the switch. Until
        then the added inputs count as demand in the build rule
        (self.virtual), so the shortage fix builds their producers.
        Tried and dropped: choosing at today's prices (big producers
        flip-flopped monthly); at the prices the switch would cause (no large
        type ever upgraded); switching at once (each new era cut GDP by up to
        85% under missing-input penalties)."""
        S = self.S
        wage = self.p.wage / 1e4
        sell, buy = getattr(self, "_sell", None), getattr(self, "_buy", None)
        pe = np.where(self.makeable, BASEP, self.prices)
        tp = self.throughput(np.maximum(self.L, 1))
        self.virtual_m = np.zeros(NG)
        for i, C in enumerate(S.combos):
            a = self.avail[i]
            cur = self.choice[i]
            if not a.any():
                self.choice[i] = max(cur, 0)
                continue
            prof = np.where(a, C["net"] @ pe - C["ww"] * wage, -np.inf)
            best = int(np.argmax(prof))
            if not (cur < 0 or not a[cur] or prof[best] > prof[cur] + 0.05 * abs(prof[cur])):
                continue
            if sell is None or cur < 0 or self.L[i] == 0:
                self.choice[i] = best
                continue
            sc = self.L[i] * tp[i]
            extra = sc * np.maximum(C["inp"][best] - C["inp"][cur], 0)
            need = extra > 0
            if need.any() and (sell[need] < 0.9 * (buy[need] + extra[need])).any():
                self.virtual_m += extra
                continue
            sell = np.maximum(sell + sc * (C["out"][best] - C["out"][cur]), 0)
            buy = np.maximum(buy + sc * (C["inp"][best] - C["inp"][cur]), 0)
            self.choice[i] = best
        # Construction method: the cheapest per point at the prices the
        # switch would cause (5% hysteresis). Before switching, the player
        # prepares: the goods of the cheapest method at base prices whose
        # inputs the rule can make (the target) count as extra demand in the
        # build rule until the switch happens (self.virtual), so steel
        # mills, glassworks and explosives factories get built first.
        # (Switching first at base-price cost stalled construction for 15
        # years at 75% shortage penalty.)
        wage = self.p.wage / 1e4
        cur = getattr(self, "cm", None)
        if cur is not None and cur not in self.cons_opts:
            cur = None
        lc = getattr(self, "_levels_c", 0.0)

        def cost(c):
            """Money per point actually delivered, shortage penalty included."""
            if sell is None or cur is None:
                return (c["goods"] @ self.prices + c["ww"] * wage) / c["pts"]
            b2 = np.maximum(buy + lc * (c["goods"] - cur["goods"]), 0)
            pe = price(b2, sell)
            with np.errstate(divide="ignore", invalid="ignore"):
                r = np.where(b2 > 0, sell / np.where(b2 > 0, b2, 1), np.inf)
            rc = np.min(np.where(c["goods"] > 0, r, np.inf))
            pen = float(shortage_penalty(rc if np.isfinite(rc) else 1.0))
            return (c["goods"] @ pe + c["ww"] * wage) / c["pts"] / (1 - pen)
        best = min(self.cons_opts, key=cost)
        if cur is None or cost(best) < 0.95 * cost(cur):
            self.cm = best
        ok = [c for c in self.cons_opts if self.makeable[c["goods"] > 0].all()] or [self.cm]
        target = min(ok, key=lambda c: (c["goods"] @ BASEP + c["ww"] * wage) / c["pts"])
        self.virtual_c = np.zeros(NG) if target is self.cm else lc * np.maximum(target["goods"] - self.cm["goods"], 0)
        self.virtual = self.virtual_m + self.virtual_c

    def chosen(self):
        S = self.S
        out = np.array([C["out"][self.choice[i]] for i, C in enumerate(S.combos)])
        inp = np.array([C["inp"][self.choice[i]] for i, C in enumerate(S.combos)])
        ww = np.array([C["ww"][self.choice[i]] for i, C in enumerate(S.combos)])
        return out, inp, ww

    def basket(self, sell, p):
        """Units per basket and basket cost at prices p."""
        d = np.zeros(NG)
        for n in self.S.needs(self.p.wealth):
            gi = np.array([e[0] for e in n["entries"]])
            raw = np.array([e[1] for e in n["entries"]]) * sell[gi]
            if raw.sum() <= 0:
                d[n["default"]] += n["qty"]
                continue
            sh = raw / raw.sum()
            sh = np.clip(sh, [e[2] for e in n["entries"]], [e[3] for e in n["entries"]])
            sh = sh / sh.sum()
            np.add.at(d, gi, n["qty"] * sh)
        return d, float(d @ p)

    def step(self):
        """One month of production, demand, prices and money. Returns the month's state."""
        S, pr = self.S, self.p
        out, inp, ww = self.chosen()
        tp = self.throughput(self.L)
        scale = (self.L * tp)[:, None]
        wages_b = self.L * ww * pr.wage / 1e4
        total_lvls = self.L.sum()
        admin_lvls = total_lvls / pr.admin_per_levels
        has_in = inp > 0
        p = self.prices
        cm = self.cm
        c_in = cm["goods"] > 0
        for it in range(6):
            sell_pre = getattr(self, "_sell", None)
            buy_pre = getattr(self, "_buy", None)
            if sell_pre is None:
                r = np.full(NG, np.inf)
            else:
                with np.errstate(divide="ignore", invalid="ignore"):
                    r = np.where(buy_pre > 0, sell_pre / np.where(buy_pre > 0, buy_pre, 1), np.inf)
            rmin = np.min(np.where(has_in, r[None, :], np.inf), axis=1)
            mult = self.mult = 0.5 * self.mult + 0.5 * (1 - shortage_penalty(np.where(np.isfinite(rmin), rmin, 1.0)))
            sell = (scale * mult[:, None] * out).sum(0)
            binp = (scale * inp).sum(0)
            rev = (scale[:, 0] * mult) * (out @ p)
            cost = scale[:, 0] * (inp @ p)
            profit = rev - cost - wages_b
            divs = np.maximum(profit, 0).sum()
            wages = wages_b.sum()
            tax = pr.income_tax * wages + pr.dividend_tax * divs
            over = pr.overhead * tax
            admin_goods = admin_lvls * self.admin_goods
            admin_cost = float(admin_goods @ p)
            admin_wage = admin_lvls * S.admin_ww * pr.wage / 1e4
            gov_wages = max(0.0, over - admin_cost)  # admin wages are part of this
            budget = (1 - pr.overhead) * tax + pr.reinvest * (1 - pr.dividend_tax) * divs
            cpp = (cm["goods"] @ p + cm["ww"] * pr.wage / 1e4) / cm["pts"]
            rc = np.min(np.where(c_in, r, np.inf))
            cpen = float(shortage_penalty(rc if np.isfinite(rc) else 1.0))
            levels_c = budget / cpp / cm["pts"]
            self._levels_c = levels_c  # construction sector levels the budget runs per week
            cons_goods = levels_c * cm["goods"]
            cons_wages = levels_c * cm["ww"] * pr.wage / 1e4
            if not hasattr(self, "_other"):
                self._other = pr.other_income * gdp_week(rev, cost)
            income = self._other + wages * (1 - pr.income_tax) + divs * (1 - pr.dividend_tax) * (1 - pr.reinvest) + gov_wages + cons_wages
            bunits, bcost = self.basket(sell, p)
            pop = bunits * (income / bcost if bcost > 0 else 0)
            buy = binp + admin_goods + cons_goods + pop
            self._sell, self._buy = sell, buy
            p = 0.5 * p + 0.5 * price(buy, sell)
        self.prices = p
        gdp = gdp_week(rev, cost)
        real = gdp_week((scale[:, 0] * mult) * (out @ BASEP), scale[:, 0] * (inp @ BASEP))
        pts_week = levels_c * cm["pts"] * (1 - cpen)
        return dict(gdp=gdp, real=real, rev=rev, cost=cost, profit=profit, wages=wages, divs=divs, tax=tax, budget=budget,
                    cpp=cpp, cpen=cpen, cm=cm["pm"], pts_week=pts_week, sell=sell, buy=buy, admin=admin_wage,
                    loop_goods=set(np.nonzero(c_in)[0]))

    # -- build rules
    def candidates(self, st):
        """Profit per point of one new level of each type, at the prices it would face."""
        S = self.S
        out, inp, ww = self.chosen()
        tpn = self.throughput(self.L + 1)
        add_out, add_in = out * tpn[:, None], inp * tpn[:, None]
        sell, buy = st["sell"][None, :] + add_out, st["buy"][None, :] + self.virtual + add_in
        pn = price(buy, sell)
        prof = (add_out * pn).sum(1) - (add_in * pn).sum(1) - ww * self.p.wage / 1e4
        ppp = prof / S.cp
        ok = self.unlocked.copy()
        if self.rule == "agrarian":
            ok &= S.agrarian
        if self.p.resource_cap:
            ok &= ~(S.resource & (self.L >= self.p.resource_cap))
        return np.where(ok, ppp, -np.inf), out

    def returned_shares(self):
        pr = self.p
        r_p = (1 - pr.overhead) * pr.dividend_tax + pr.reinvest * (1 - pr.dividend_tax)
        t_w = (1 - pr.overhead) * pr.income_tax
        return r_p, t_w

    def returned_scores(self, st, ok):
        """Construction money returned per construction point per week, one new level of each type."""
        S, pr = self.S, self.p
        r_p, t_w = self.returned_shares()
        out, inp, ww = self.chosen()
        tp_old, tp_new = self.throughput(self.L), self.throughput(self.L + 1)
        sell, buy = st["sell"], st["buy"] + self.virtual
        add_out, add_in = out * tp_new[:, None], inp * tp_new[:, None]
        ex_out = out * (self.L * tp_old)[:, None]           # existing levels' output
        ex_in = inp * (self.L * tp_old)[:, None]
        # Price change from the new level, per good: the formula's exact
        # difference, not its slope (price_slope): one level is a large lump
        # in a small market, where the linear slope overshoots (with only
        # the profit term kept, the slope version reached 47.8M in 1900
        # against the profit rule's 82.5M).
        p0 = price(buy, sell)
        pn = price(buy[None, :] + add_in, sell[None, :] + add_out)
        dp = pn - p0[None, :]
        new_prof = (add_out * pn).sum(1) - (add_in * pn).sum(1) - ww * pr.wage / 1e4
        own_effect = (ex_out * dp).sum(1) - (ex_in * dp).sum(1)
        mprof = new_prof + own_effect
        if pr.returned_net:
            # The price change is a transfer: other buildings buying the good
            # gain what sellers lose, and their profit returns at the same r_p.
            all_in, all_out = ex_in.sum(0), ex_out.sum(0)
            mprof = mprof - (dp * (all_in[None, :] - ex_in)).sum(1) + (dp * (all_out[None, :] - ex_out)).sum(1)
        wages = ww * pr.wage / 1e4
        cons_use = getattr(self, "_levels_c", 0.0) * self.cm["goods"]
        loop_kept = -(dp * cons_use[None, :]).sum(1) * (1 - r_p)
        score = (r_p * mprof + t_w * wages + loop_kept) / S.cp
        self.last_returned = dict(mprof=mprof, loop_kept=loop_kept)
        return np.where(ok, score, -np.inf)

    def pick(self, st):
        ppp, out = self.candidates(st)
        thr = self.p.ai_fix_threshold if self.rule == "ai" else self.p.fix_threshold
        sell, buy = st["sell"], st["buy"] + self.virtual
        with np.errstate(divide="ignore", invalid="ignore"):
            r = np.where(buy > 0, sell / np.where(buy > 0, buy, 1), np.inf)
        for gi in np.argsort(r):
            if r[gi] >= thr:
                break
            makers = np.isfinite(ppp) & (out[:, gi] > 0)
            if makers.any():
                b = int(np.argmax(np.where(makers, ppp, -np.inf)))
                return b, "fix:" + GOODS[gi]
        if not np.isfinite(ppp).any():
            return None, None
        best = int(np.argmax(ppp))
        if self.rule in ("profit", "agrarian"):
            return (best, "profit") if ppp[best] > 0 else (None, None)
        if self.rule == "loop":
            loop = np.isfinite(ppp) & (out[:, list(st["loop_goods"])] > 0).any(1)
            if not loop.any():
                return (best, "profit") if ppp[best] > 0 else (None, None)
            bl = int(np.argmax(np.where(loop, ppp, -np.inf)))
            other = np.where(loop, -np.inf, ppp)
            bo = int(np.argmax(other))
            if np.isfinite(other[bo]) and other[bo] > 0 and other[bo] > self.p.loop_margin * ppp[bl]:
                return bo, "exception"
            return (bl, "loop") if ppp[bl] > 0 or other[bo] <= 0 else (bo, "exception")
        if self.rule == "returned":
            sc = self.returned_scores(st, np.isfinite(ppp))
            b = int(np.argmax(sc))
            return (b, "returned") if sc[b] > 0 else (None, None)
        if self.rule == "ai":
            w = np.where(np.isfinite(ppp) & (ppp > 0), ppp, 0)
            if w.sum() <= 0:
                return None, None
            return int(self.rng.choice(len(w), p=w / w.sum())), "ai"
        raise ValueError(self.rule)

    def build(self, st, months_pts, date):
        self.bank += months_pts
        S = self.S
        for _ in range(10000):
            if self.project is None:
                self.project, why = self.pick(st)
                self.why = why
                if self.project is None:
                    return
            b = self.project
            if self.bank < S.cp[b]:
                return
            self.bank -= S.cp[b]
            out, inp, _ = self.chosen()
            tp = self.throughput(self.L + 1)[b]
            loop = bool((out[b, list(st["loop_goods"])] > 0).any())
            self.L[b] += 1
            st["sell"] = st["sell"] + out[b] * tp
            st["buy"] = st["buy"] + inp[b] * tp
            self.log["builds"].append((date, S.names[b], self.why, S.cp[b], loop))
            if self.why == "exception":
                self.log["exceptions"][S.names[b]] += 1
            elif self.why and self.why.startswith("fix:"):
                self.log["fixes"][(S.names[b], self.why[4:])] += 1
            self.project = None

    def snapshot(self, st):
        S = self.S
        va = np.maximum(0, st["rev"] - st["cost"])
        tot = va.sum()
        return dict(levels={S.names[i]: int(self.L[i]) for i in range(S.nb) if self.L[i] > 0},
                    share={S.names[i]: va[i] / tot for i in range(S.nb) if va[i] > 0},
                    prices={k: float(self.prices[GI[k]] / BASEP[GI[k]]) for k in KEY_GOODS},
                    gdp_month=st["gdp"] * WEEKS_PER_MONTH, cons_method=st["cm"], cpp=st["cpp"],
                    budget_share=st["budget"] / st["gdp"] if st["gdp"] else 0)

    def run(self, until=None, snap_years=(1836, 1841, 1845, 1860, 1880, 1900)):
        end = until if until is not None else self.p.end + 1
        for m in range((end - self.p.start) * 12):
            year, month = self.p.start + m // 12, m % 12 + 1
            if month == 1 or self.researched is None:
                R = self.techs_at(year)
                if R != self.researched:
                    self.set_techs(R)
            self.choose_methods()
            st = self.step()
            self.log["gdp"].append(((year, month), st["gdp"] * WEEKS_PER_MONTH))
            self.log["real"].append(((year, month), st["real"] * WEEKS_PER_MONTH))
            if month == 2 and year in snap_years:
                self.log["snap"][year] = self.snapshot(st)
            if month == 12 and year == end - 1:
                self.log["snap"].setdefault(year, self.snapshot(st))
            self.build(st, st["pts_week"] * WEEKS_PER_MONTH, (year, month))
            self.log["points"].append(st["pts_week"] * WEEKS_PER_MONTH)
        return self

    def gdp_at(self, year, real=False):
        """Average monthly GDP over the year; real=True values goods at base prices."""
        vals = [v for (y, _), v in self.log["real" if real else "gdp"] if y == year]
        return sum(vals) / len(vals) if vals else None


# ---------------------------------------------------------------- reports

def loop_share(model, y0, y1):
    pts = [b[3] for b in model.log["builds"] if y0 <= b[0][0] < y1]
    lp = [b[3] for b in model.log["builds"] if y0 <= b[0][0] < y1 and b[4]]
    return (sum(lp) / sum(pts)) if pts else 0.0, len(pts)


def summary(model, top=10):
    lines = []
    for y in (1836, 1845, 1860, 1880, 1900):
        s = model.log["snap"].get(y)
        if not s:
            continue
        tops = sorted(s["share"].items(), key=lambda x: -x[1])[:top]
        lines.append(f"  {y}: GDP {s['gdp_month']:,.0f}/month, construction {s['cons_method'][3:]} at {s['cpp']:.0f} per point, "
                     f"construction budget {s['budget_share']*100:.1f}% of GDP, {sum(s['levels'].values())} levels")
        lines.append("    " + ", ".join(f"{b} {v*100:.1f}% ({s['levels'].get(b, 0)})" for b, v in tops))
        lines.append("    prices vs base: " + ", ".join(f"{k} {v:.2f}" for k, v in s["prices"].items()))
    for y0, y1 in ((1836, 1850), (1850, 1865), (1865, 1880), (1880, 1901)):
        sh, n = loop_share(model, y0, y1)
        lines.append(f"  construction points to loop-goods buildings {y0}-{min(y1, 1900)}: {sh*100:.0f}% ({n} levels built)")
    return "\n".join(lines)


def gdp_path(model, real=False):
    return {y: model.gdp_at(y, real) for y in range(1836, 1901, 4) if model.gdp_at(y)}


def run_rule(rule, params=None, **kw):
    t = time.perf_counter()
    m = Model(rule, params, **kw).run()
    m.seconds = time.perf_counter() - t
    return m


# ---------------------------------------------------------------- techs

def tech_value(tech, rule="profit", horizon=10, params=None, baseline=None):
    """GDP (monthly, averaged over the horizon year) with the tech minus without it.

    Without = only this tech removed from the timeline; techs needing it
    still arrive (measures the tech's own unlocks)."""
    pr = params or Params()
    year = min(pr.era_year.get(tech_era(tech), pr.start) + horizon, pr.end)
    base = baseline or Model(rule, pr).run(until=year + 1)
    alt = Model(rule, pr, exclude={tech}).run(until=year + 1)
    a, b = base.gdp_at(year), alt.gdp_at(year)
    ra, rb = base.gdp_at(year, True), alt.gdp_at(year, True)
    return a - b, (a - b) / b * 100 if b else 0.0, year, (ra - rb) / rb * 100 if rb else 0.0


def rank_techs(rule="profit", horizon=10, top=None, params=None):
    pr = params or Params()
    S = static()
    techs = S.relevant_techs
    if top:
        tp = json.loads(TECH_PRIORITY.read_text(encoding="utf-8"))
        best = [r["tech"] for r in sorted(tp, key=lambda r: -r.get("gdp_pct", 0))]
        techs = [t for t in best if t in set(techs)][:top]
    baselines = {}
    rows = []
    for t in techs:
        year = min(pr.era_year.get(tech_era(t), pr.start) + horizon, pr.end)
        if year not in baselines:
            baselines[year] = Model(rule, pr).run(until=year + 1)
        d, pct, y, real = tech_value(t, rule, horizon, pr, baselines[year])
        rows.append(dict(tech=t, era=tech_era(t), year=y, gdp_added=d, pct=pct, real_pct=real,
                         per10k=pct / g.era_cost.get(g.tech_era(t), 1) * 1e4))
    return sorted(rows, key=lambda r: -r["pct"])


# ---------------------------------------------------------------- acceptance

def accept():
    ok = True
    print("1. price formula on synthetic pairs")
    base = np.array([20.0])
    cases = [((100, 100), 20.0), ((150, 100), 20 * 1.375), ((300, 100), 35.0), ((100, 150), 20 * (1 - 0.75 * 0.5)),
             ((100, 300), 5.0), ((0, 0), 20.0), ((50, 0), 35.0), ((0, 50), 5.0), ((101, 100), 20 * (1 + 0.75 * 0.01))]
    for (b, s), want in cases:
        got = float(price([b], [s], base)[0])
        flag = abs(got - want) < 1e-9
        ok &= flag
        print(f"   buy {b:>3} sell {s:>3}: {got:.4f} (want {want:.4f}) {'ok' if flag else 'FAIL'}")
    print("2. GDP rule: a loss counts as zero")
    got = gdp_week([100, 50, 0], [40, 80, 10])
    flag = abs(got - 60) < 1e-9
    ok &= flag
    print(f"   revenue 100/50/0, inputs 40/80/10: GDP {got} (want 60) {'ok' if flag else 'FAIL'}")
    print("3. each rule 1836 to 1900 under a minute")
    models = {}
    for rule in ("profit", "loop", "ai", "agrarian"):
        models[rule] = m = run_rule(rule)
        flag = m.seconds < 60
        ok &= flag
        print(f"   {rule:<9} {m.seconds:5.1f} s, GDP Dec 1900 {m.log['gdp'][-1][1]:,.0f}/month {'ok' if flag else 'FAIL'}")
    print("4. ai rule shares Feb 1841 against observed 1841 (modelled types, renormalised)")
    obs = {r["type"]: r["share"] for r in json.loads(LENS1.read_text(encoding="utf-8"))["1841"]}
    S = static()
    obs = {k: v for k, v in obs.items() if k in S.idx}
    tot = sum(obs.values())
    obs = {k: v / tot for k, v in obs.items()}
    mod = models["ai"].log["snap"][1841]["share"]
    start = models["ai"].log["snap"][1836]["share"]
    gaps = []
    for k in sorted(obs, key=lambda k: -obs[k])[:12]:
        gaps.append(abs(mod.get(k, 0) - obs[k]))
        print(f"   {k:<24} observed {obs[k]*100:5.1f}%  model {mod.get(k, 0)*100:5.1f}%  (model Feb 1836 {start.get(k, 0)*100:5.1f}%)")
    l1 = 0.5 * sum(abs(mod.get(k, 0) - obs.get(k, 0)) for k in set(mod) | set(obs))
    print(f"   share of GDP in a different type than observed (half the summed gaps, all types): {l1*100:.1f}%")
    print("5. loop against profit")
    for rule in ("profit", "loop"):
        m = models[rule]
        print(f"   {rule:<7} GDP Dec 1900 {m.log['gdp'][-1][1]:,.0f}/month, levels {int(m.L.sum())}")
    lp = models["loop"]
    n = sum(1 for b in lp.log["builds"] if b[2] == "exception")
    print(f"   loop exception fired on {n} of {len(lp.log['builds'])} levels built: "
          + ", ".join(f"{k} {v}" for k, v in lp.log["exceptions"].most_common(8)))
    print("acceptance:", "PASS" if ok else "FAIL (see above)")
    return models


# ---------------------------------------------------------------- CLI

def dump(models):
    out = {}
    for rule, m in models.items():
        out[rule] = dict(snap=m.log["snap"], gdp_path=gdp_path(m), gdp_path_base_prices=gdp_path(m, True), seconds=m.seconds,
                         exceptions=dict(m.log["exceptions"]),
                         fixes={f"{b}<-{gd}": n for (b, gd), n in m.log["fixes"].items()},
                         loop_share={f"{a}-{b}": loop_share(m, a, b)[0] for a, b in
                                     ((1836, 1850), (1850, 1865), (1865, 1880), (1880, 1901))})
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--rule", choices=["profit", "loop", "ai", "agrarian", "returned"])
    ap.add_argument("--techs", action="store_true")
    ap.add_argument("--top", type=int)
    ap.add_argument("--horizon", type=int, default=10)
    ap.add_argument("--accept", action="store_true")
    ap.add_argument("--json", type=Path)
    for k, v in Params().__dict__.items():
        if isinstance(v, (int, float)):
            ap.add_argument("--" + k.replace("_", "-"), type=type(v), default=v)
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    pr = Params(**{k: getattr(a, k) for k, v in Params().__dict__.items() if isinstance(v, (int, float))})
    if a.accept:
        models = accept()
        if a.json:
            a.json.write_text(json.dumps(dump(models), indent=1, default=str), encoding="utf-8")
        return
    if a.techs:
        rows = rank_techs(a.rule or "profit", a.horizon, a.top, pr)
        print(f"tech value, rule {a.rule or 'profit'}: GDP with minus without, {a.horizon} years after the tech's era date")
        for r in rows:
            print(f"  {r['tech']:<32} era {r['era']}  {r['year']}  {r['pct']:+6.2f}%  ({r['per10k']:+.2f} per 10k RP)"
                  f"  at base prices {r['real_pct']:+6.2f}%")
        if a.json:
            a.json.write_text(json.dumps(rows, indent=1), encoding="utf-8")
        return
    rules = [a.rule] if a.rule else ["profit", "loop", "ai", "agrarian"]
    models = {}
    for rule in rules:
        m = models[rule] = run_rule(rule, pr)
        print(f"\n==== rule {rule} ({m.seconds:.1f} s)")
        print(summary(m))
        print("  GDP per month: " + ", ".join(f"{y} {v:,.0f}" for y, v in gdp_path(m).items()))
        print("  at base prices: " + ", ".join(f"{y} {v:,.0f}" for y, v in gdp_path(m, True).items()))
        if m.log["exceptions"]:
            n = sum(m.log["exceptions"].values())
            print(f"  loop exception: {n} of {len(m.log['builds'])} levels: "
                  + ", ".join(f"{k} {v}" for k, v in m.log["exceptions"].most_common(8)))
        fx = Counter()
        for (b, gd), n in m.log["fixes"].items():
            fx[f"{b} ({gd})"] += n
        print(f"  shortage fixes: {sum(fx.values())} levels: " + ", ".join(f"{k} {v}" for k, v in fx.most_common(8)))
    if a.json:
        a.json.write_text(json.dumps(dump(models), indent=1, default=str), encoding="utf-8")


if __name__ == "__main__":
    main()
