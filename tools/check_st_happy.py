"""Smart Treaties: the happiness figures (tools/st_happy.py), checked without the game.

    python tools/check_st_happy.py           about 20 s
    python tools/check_st_happy.py --quick   fewer shapes (validate_syntax)

Vanilla's own score (13_goods_transfer.txt, inherent_accept_score, read from
the installed game and interpreted as written, not our copy of it) is the
reference, its total truncated toward zero as the game shows it. On random
markets, both directions, every strategy and the food goods:

1. st_happy_pts, as generated and called by the GUI, is the highest whole
   figure any whole quantity reaches, within the slider and the range the AI
   fully values.
2. st_happy_q reads that figure, and two units less does not (rounding the
   full-score quantity up can cost one unit).
3. The import thumbs-up (Market.accept_search, sends=False), as generated,
   reads the same figure, with no larger a quantity than one unit more.
4. st_imp_pts is vanilla's score at st_imp_q, which never passes our
   shortage + 10, the partner's range, nor the slider.
"""
import math
import random
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_price_model as C  # noqa: E402
import gen_smart_trade_gui as G  # noqa: E402
import gen_st_recommender as R  # noqa: E402
import st_happy as H  # noqa: E402

TOKEN = re.compile(r'"[^"]*"|[{}]|\?=|>=|<=|!=|[=<>]|[^\s{}=<>?]+')
MG = {"market_goods_production": "prod", "market_goods_consumption": "cons", "market_goods_delta": "delta",
      "market_goods_cheaper": "cheaper", "market_goods_pricier": "pricier", "market_import_cap": "icap",
      "market_export_cap": "ecap", "treaty_imports": "ti", "treaty_exports": "te",
      "market_goods_buy_orders": "buy", "market_goods_sell_orders": "sell"}


def parse(text):
    toks = [t.strip('"') for t in TOKEN.findall(re.sub(r"#[^\n]*", "", text.replace("﻿", "")))]
    pos = 0

    def block():
        nonlocal pos
        items = []
        while pos < len(toks) and toks[pos] != "}":
            key, op = toks[pos], toks[pos + 1]
            pos += 2
            if toks[pos] == "{":
                pos += 1
                items.append((key, op, block()))
                pos += 1
            else:
                items.append((key, op, toks[pos]))
                pos += 1
        return items
    return block()


class Run:
    """Script values over saved scopes. A market_goods is a dict, a country a
    string, a good 'g:x'. Saved scopes are seen by nested values and die with
    the block that saved them."""

    def __init__(self, named, ctx):
        self.named, self.ctx = named, ctx

    def link(self, name, this, t):
        if name in ("this", "root"):
            return this if name == "this" else t["root"]
        if name.startswith("scope:article.input_market_goods"):
            return t["hm"]
        if name.startswith("scope:article."):
            return t[name[len("scope:article."):]]
        if name.startswith("scope:"):
            return t.get(name[6:])
        if name.startswith("g:"):
            return name
        if name == "goods":
            return this["good"]
        if name == "market":
            return ("market", this)
        if name.startswith("mg:"):
            good = self.ctx["good"]
            return self.ctx["mg"][this[1]] if good == "g:" + name[3:] else None
        raise KeyError(f"link {name}")

    def num(self, x, this, t):
        if isinstance(x, list):
            return self.value(x, this, dict(t))
        if re.fullmatch(r"-?\d+(\.\d+)?", x):
            return float(x)
        if x in MG:
            return this[MG[x]]
        if x.startswith("ai_treaty_"):
            return this["ex" if "export" in x else "im"]
        if x.startswith("scope:"):
            return t[x[6:]] if not x.startswith("scope:article.") else t[x[len("scope:article."):]]
        return self.value(self.named[x], this, dict(t))

    def cond(self, items, this, t):
        for k, op, v in items:
            if k == "OR":
                ok = any(self.cond([i], this, t) for i in v)
            elif k == "AND":
                ok = self.cond(v, this, t)
            elif k == "NOT":
                ok = not self.cond(v, this, t)
            elif k == "always":
                ok = v == "yes"
            elif k == "exists":
                ok = self.link(v, this, t) is not None
            elif k == "has_strategy":
                ok = self.ctx["strategy"] == v
            elif k == "save_temporary_scope_as":
                t[v] = this
                ok = True
            elif op in (">", "<", ">=", "<="):
                a, b = self.num(k, this, t), self.num(v, this, t)
                ok = {">": a > b, "<": a < b, ">=": a >= b, "<=": a <= b}[op]
            elif isinstance(v, list):
                to = self.link(k, this, t)
                ok = to is not None and self.cond(v, to, t)
            else:
                ok = self.link(k, this, t) == self.link(v, this, t)
            if not ok:
                return False
        return True

    def value(self, items, this, t, acc=0.0):
        taken = False
        for k, op, v in items:
            if k in ("if", "else_if", "else"):
                if k == "if":
                    taken = False
                if taken:
                    continue
                body, tt = [i for i in v if i[0] != "limit"], t
                limit = next((x for kk, _, x in v if kk == "limit"), [])
                tt = dict(t)
                if self.cond(limit, this, tt):
                    taken = True
                    acc = self.value(body, this, tt, acc)
            elif k == "value":
                acc = self.num(v, this, t)
            elif k == "add":
                acc += self.num(v, this, t)
            elif k == "subtract":
                acc -= self.num(v, this, t)
            elif k == "multiply":
                acc = fp(acc * self.num(v, this, t))
            elif k == "divide":
                acc = fp(acc / self.num(v, this, t))
            elif k == "min":
                acc = max(acc, self.num(v, this, t))
            elif k == "max":
                acc = min(acc, self.num(v, this, t))
            elif k == "floor":
                acc = math.floor(acc + 1e-7)
            elif k == "ceiling":
                acc = math.ceil(acc - 1e-7)
            elif k == "desc":
                pass
            elif k == "save_temporary_value_as":
                t[v] = acc
            elif k == "save_temporary_scope_as":
                t[v] = this
            else:
                to = self.link(k, this, t)
                if to is not None:
                    acc = self.value(v, to, t, acc)
        return acc


def fp(x):
    """The game's fixed point: 5 decimals, the rest dropped."""
    return math.trunc(x * 1e5 + math.copysign(1e-4, x)) / 1e5


def trunc(x):
    return math.trunc(x + math.copysign(1e-7, x))


def market(rnd, good):
    """One market's figures for a good. Delta as the trigger's own text:
    production + imports - consumption - exports. Orders are another measure:
    over 60,179 market readings in Damien's logs the two differed by more than
    1 unit in 27% (2026-12-10), so here they differ in half the shapes."""
    prod, cons = 10 ** rnd.uniform(0, 4), 10 ** rnd.uniform(0, 4)
    size = prod + cons
    side = rnd.choice(("cheaper", "pricier", None))
    off = rnd.uniform(0, 0.75)
    prod, cons = fp(prod), fp(cons)
    delta = fp(prod - cons + rnd.uniform(-0.1, 0.1) * size)
    gap = rnd.choice((0.0, rnd.uniform(-0.1, 0.1) * size))
    return dict(good=good, prod=prod, cons=cons, delta=delta, buy=size, sell=fp(size + delta + gap),
                cheaper=fp(off) if side == "cheaper" else 0.0, pricier=fp(off) if side == "pricier" else 0.0,
                ex=rnd.choice((0.0, fp(10 ** rnd.uniform(0, 3)))), im=rnd.choice((0.0, fp(10 ** rnd.uniform(0, 3)))),
                icap=cons * rnd.uniform(0.2, 1), ecap=prod * rnd.uniform(0.2, 1), ti=0.0, te=0.0)


STRATEGIES = ["ai_strategy_" + s for s in ("industrial_expansion", "agricultural_expansion", "resource_expansion",
                                           "plantation_economy", "something_else")]


def main(n):
    named = {k: v for k, _, v in parse((R.MOD / "common/script_values/st_happy_values.txt").read_text(encoding="utf-8"))}
    vanilla = parse(H.vanilla_score(R.GAME))
    goods = ["g:" + g for g, _ in R.goods_table()]
    focus = ["g:" + g for g in ("grain", "fish", "groceries", "coal", "coffee", "tools", "explosives")]
    search = G.Market("ArticleDraft.GetGoods", home="Market.Self", partner="GetPlayer.GetMarket.Self").accept_search(reach="@reach")
    export = G.DB.accept_search()[:1 + 2 * G.ACCEPT_KMAX * G.ACCEPT_STEPS]   # without the profit climb
    rnd = random.Random(12)
    bad = dict(pts=0, q=0, button=0, export=0, imp=0)
    buttons = {True: 0, False: 0}
    tested = up = past = past_by = 0
    for i in range(n):
        good = rnd.choice(focus if i % 2 else goods)
        theirs, ours, sends = market(rnd, good), market(rnd, good), i % 4 < 2
        run = Run(named, dict(good=good, mg={"partner": theirs, "player": ours}, strategy=rnd.choice(STRATEGIES)))
        src = "player" if sends else "partner"
        t = dict(root="partner", st_pg=good, st_pp="player", st_hc="partner", st_hs=src)
        pts = run.value(named["st_happy_pts"], "partner", dict(t))
        q = run.value(named["st_happy_q"], "partner", dict(t))
        score = lambda x: trunc(run.value(vanilla, "partner", dict(
            root="partner", hm=theirs, input_goods=good, input_quantity=float(x), source_country=src,
            target_country="partner" if sends else "player")))
        a, b = (ours, theirs) if sends else (theirs, ours)
        top = max(10.0, min(b["icap"] - b["ti"], a["ecap"] - a["te"]))
        ai_top = -theirs["delta"] + 10 if sends else 0.3 * theirs["delta"] + 10
        last = int(top)
        # whole quantities; a dense grid once the range is long
        xs = sorted({10, last, *(x for x in range(int(ai_top) - 2, int(ai_top) + 3) if 10 <= x <= last),
                     *(round(10 + (last - 10) * k / 300) for k in range(301))})
        # up to the range the AI fully values, as the button's walk; one unit
        # past a range that ends on a fraction can read one point more
        most = max(score(x) for x in xs)
        best = max(score(x) for x in xs if x <= max(10, ai_top))
        past += most > best
        past_by = max(past_by, most - best)
        tested += 1
        up += pts > 0
        if pts != max(best, -1):      # the card keeps no figure below -1
            bad["pts"] += 1
            if bad["pts"] < 4:
                print(f"  points {pts} vs best {best}: {good} sends={sends} q={q:.2f} top={top:.1f} {theirs}")
        if pts > 0 and (score(q) != pts or (q > 11.5 and score(q - 2) >= pts)):
            bad["q"] += 1
            if bad["q"] < 4:
                print(f"  quantity {q} reads {score(q)}, two less {score(q - 2)}, want {pts}: {good} {sends} {theirs}")
        if pts > 0 and buttons[sends] < n // 25:
            buttons[sends] += 1
            env = dict(bh=theirs["buy"], sh=theirs["sell"], bp=0.0, sp=0.0,
                       reach=run.value(named["st_happy_reach"], "partner", dict(t)))   # the partner is the sender: h
            ex = [("ArticleDraft.GetGoods.WithMarketContext(Market.Self).GetMarketSellOrders", "@sh"),
                  ("ArticleDraft.GetGoods.WithMarketContext(Market.Self).GetMarketBuyOrders", "@bh"),
                  (C.ACC_EXPR, "@acc")]
            x = 10.0
            for stmt in (export if sends else search):
                x = C.gui_eval(stmt[len("ArticleDraft.SetQuantity("):-1], dict(env, q=x, acc=score(x)), None, ex)
                x = min(max(10.0, float(int(x))), float(last))       # whole units, the slider's range
            if score(x) != pts or x > max(q, 10) + 1:
                bad["export" if sends else "button"] += 1
                if not sends and bad["button"] < 4:
                    print(f"  thumbs-up lands on {x} reading {score(x)}, card {pts} at {q}: {good} {theirs}")
        if not sends:
            tt = dict(t, st_hm=theirs, st_ho=ours)
            iq = run.value(named["st_imp_q"], "player", dict(tt))
            ip = run.value(named["st_imp_pts"], "player", dict(tt))
            room = max(10.0, min(ours["buy"] - ours["sell"] + 10, ai_top, top))
            bad["imp"] += ip != score(iq) or iq > room or iq < math.floor(room)
    for key, what in (("pts", "card points = the most any quantity reaches"),
                      ("q", "card quantity is the smallest that reads them, within one unit"),
                      ("button", f"import thumbs-up lands on the card's figure ({buttons[False]} shapes)"),
                      ("imp", "import row: vanilla's score at its quantity, within both sides' range")):
        print(f"[{'FAIL' if bad[key] else 'ok'}] {what}: {bad[key]} wrong of {tested} shapes ({up} thumbs up)")
    print(f"    export thumbs-up (starts from the orders): {bad['export']} of {buttons[True]} shapes off the card's figure")
    print(f"    one unit past the AI's range reads more in {past} shapes, by {past_by} at most (left out on purpose)")
    return not any(v for k, v in bad.items() if k != "export") and past_by <= 1


if __name__ == "__main__":
    sys.exit(0 if main(400 if "--quick" in sys.argv else 6000) else 1)
