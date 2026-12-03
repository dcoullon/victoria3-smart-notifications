"""Smart Treaties: one price model everywhere, checked without the game.

    python tools/check_price_model.py           all checks (about a minute)
    python tools/check_price_model.py --quick   fewer shapes (validate_syntax)

The model and its search live in tools/gen_st_recommender.py's Python mirror
(sides(), gain(), marginal(), port()). This evaluates what the generators
actually wrote and compares it with that mirror, on random market shapes with
real prices on and off vanilla's price rule:

1. GUI formulas (tools/gen_smart_trade_gui.py Market): first-week prices,
   gain and marginal at random quantities, equal to the mirror.
2. GUI searches: the Best button's onclick sequence (register) and the goods
   card's creation path (lazy_pick, then that decade's best_gain_leaf), against
   brute force over [10, min(cap, home ceiling)] plus the cap.
3. Script: the generated st_rec_values.txt and st_rec_search effect,
   interpreted, against port() (same quantity) and brute force.

Added 2026-11-19 with the price model (rollback tag st-before-price-ratio):
before it, nothing tested the GUI's searches against brute force.
"""
import math
import random
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gen_smart_trade_gui as G  # noqa: E402
import gen_st_recommender as R  # noqa: E402

REPO = Path(__file__).resolve().parent.parent
MOD = REPO / "smart_trade"


# ---------------------------------------------------------------------------
# GUI expression evaluator (the CFixedPoint data functions the generator uses)
# ---------------------------------------------------------------------------
H, P = "H", "P"
ACC = re.compile(r"G\.WithMarketContext\((H|P)\)\.(GetMarketBuyOrders|GetMarketSellOrders|GetMarketPrice)")
NAMES = {("H", "GetMarketBuyOrders"): "bh", ("H", "GetMarketSellOrders"): "sh",
         ("P", "GetMarketBuyOrders"): "bp", ("P", "GetMarketSellOrders"): "sp",
         ("H", "GetMarketPrice"): "ph", ("P", "GetMarketPrice"): "pp"}
FUNCS = {
    "Add_CFixedPoint": lambda a, b: a + b,
    "Subtract_CFixedPoint": lambda a, b: a - b,
    "Multiply_CFixedPoint": lambda a, b: a * b,
    "Divide_CFixedPoint": lambda a, b: a / b if b else 0.0,
    "Negate_CFixedPoint": lambda a: -a,
    "Abs_CFixedPoint": abs,
    "Min_CFixedPoint": min,
    "Max_CFixedPoint": max,
    "LessThan_CFixedPoint": lambda a, b: a < b,
    "GreaterThan_CFixedPoint": lambda a, b: a > b,
    "Select_CFixedPoint": lambda c, a, b: a if c else b,
    "Select_CString": lambda c, a, b: a if c else b,
    "And": lambda a, b: a and b,
    "Or": lambda a, b: a or b,
    "Not": lambda a: not a,
    "FixedPointToInt": lambda a: int(round(a)),
    "GreaterThan_int32": lambda a, b: _i32(a) > _i32(b),
    "LessThan_int32": lambda a, b: _i32(a) < _i32(b),
    "EqualTo_int32": lambda a, b: _i32(a) == _i32(b),
    "ToString_int32": str,
    "True": lambda: True,
    "False": lambda: False,
}


_STATES = {}


def _i32(x):
    return int(x[len('(int32)'):]) if isinstance(x, str) else int(x)


def chain_states():
    """Every state of the generated creation chain: name -> its on_start lines."""
    if not _STATES:
        for name, body in re.findall(r"name = (st_\w+)\n((?:\t*on_start = \"\[.*?\]\"\n)*)", G.lazy_widgets()):
            _STATES[name] = re.findall(r'on_start = "\[(.*?)\]"', body)
    return _STATES


def card_chain(m, route, mine=True, gui_vars=None, seen=None):
    # With m["q0"] > 0 the card takes the stacked route (st_gq, LAZY_MARKETS
    # tag k), the route itself still stored as l/s/f.
    """Walk the goods card's generated creation chain (lazy_widgets) state by
    state, as the game would, for a card on `route` ('l' land, 's' near sea,
    'f' far sea). Returns the stored figure (whole units) or None.
    mine=False: the player receives the good. gui_vars: the GUI variables
    other than the card's own (the stored route), shared between calls to
    play several cards of one list; None starts empty. seen(line) is called
    with every on_start line run, before it is evaluated."""
    states = chain_states()
    mk = dict(G.LAZY_MARKETS)["k" if R.stacked(m) else route]
    extra = [(G.C_MINE, "True()" if mine else "False()"), (G.ONCE_KEY, "'key'"), (G.ROUTE_KEY, "'route'"),
             (G.Q0_C, "@q0"), (G.QX_C, "@qx"), (G.QANY_C, "@qany")]
    env = gui_env(m)
    env["mmp"] = m["ship"] / (G.ROUTE_FAR if route == "f" else G.ROUTE_NEAR)
    gv = {} if gui_vars is None else gui_vars
    todo = [G.LAZY_STEP1]
    for _ in range(40):
        step = todo.pop(0)
        if seen:
            seen(step)
        step = step.replace(G.D_ADJ, "True()" if route == "l" else "False()")
        step = step.replace(G.D_FAR, "True()" if route == "f" else "False()")
        for a, b in extra:
            step = step.replace(a, b)
        step = re.sub(r"GetVariableSystem\.Exists\('(\w+)'\)",
                      lambda x: "True()" if x[1] in gv else "False()", step)
        step = re.sub(r"GetVariableSystem\.HasValue\('(\w+)', '(\w+)'\)",
                      lambda x: "True()" if gv.get(x[1]) == x[2] else "False()", step)
        t = re.fullmatch(r"PdxGuiWidget\.FindChild\('\w+'\)\.TriggerAnimation\((.*)\)", step)
        if t:
            name = gui_eval(t[1], env, mk)
            if name == "st_none":
                return None
            # A triggered state runs after the rest of the current one.
            todo += states[name]
            continue
        s = re.fullmatch(r"GetVariableSystem\.Set\('(\w+)', (.*)\)", step)
        assert s, step[:120]
        if s[1] == "key":
            return float(gui_eval(s[2], env, mk))
        gv[s[1]] = gui_eval(s[2], env, mk)
    raise RuntimeError("chain did not end")


def gui_eval(expr, env, market=None, extra=()):
    """Evaluate one generated expression. env: bh sh bp sp ph pp base tq mmp q.
    market: a Market built with other names than G/H/P (e.g. the cards'
    LAZY_MARKETS), whose accessor strings are substituted; extra: further
    (text, replacement) pairs, applied first."""
    s = expr
    for a, b in extra:
        s = s.replace(a, b)
    if market is not None:
        for attr in ("bh", "sh", "bp", "sp", "ph", "pp", "base", "tq"):
            s = s.replace(getattr(market, attr), "@" + attr)
    s = ACC.sub(lambda m: "@" + NAMES[(m[1], m[2])], s)
    s = s.replace(G.MMP, "@mmp").replace("G.GetBasePrice", "@base").replace("G.GetTradedQuantity", "@tq")
    s = s.replace("ArticleDraft.GetQuantity", "@q")
    pos = 0

    def parse():
        nonlocal pos
        if s[pos] == "'":
            end = s.index("'", pos + 1)
            lit = s[pos + 1:end]
            pos = end + 1
            return float(lit[len("(CFixedPoint)"):]) if lit.startswith("(CFixedPoint)") else lit
        if s[pos] == "@":
            m = re.match(r"@(\w+)", s[pos:])
            pos += m.end()
            return env[m[1]]
        m = re.match(r"(\w+)\(", s[pos:])
        if not m:
            raise ValueError(f"cannot parse at {s[pos:pos + 80]!r}")
        pos += m.end()
        args = []
        while s[pos] != ")":
            while s[pos] == " ":
                pos += 1
            args.append(parse())
            while s[pos] == " ":
                pos += 1
            if s[pos] == ",":
                pos += 1
                continue
            if s[pos] == ")":
                break
            raise ValueError(f"unexpected {s[pos:pos + 40]!r}")
        pos += 1
        if m[1] not in FUNCS:
            raise ValueError(f"unknown function {m[1]}")
        return FUNCS[m[1]](*args)

    out = parse()
    if pos != len(s):
        raise ValueError(f"trailing text {s[pos:pos + 40]!r}")
    return out


def gui_env(m, q=10.0):
    # Shipping per unit = mmp / tq x route; route 1 (same continent), tq 1.
    return dict(bh=m["bh"], sh=m["sh"], bp=m["bp"], sp=m["sp"], ph=m["ph"], pp=m["pp"],
                base=m["base"], tq=1.0, mmp=m["ship"], q=q, q0=m.get("q0", 0.0), qx=m.get("qx", 0.0),
                qany=m.get("q0", 0.0) + m.get("qx", 0.0))


def gui_market(m):
    """The GUI's Market for a shape: overland when shipping is 0, else by sea."""
    q0 = "@q0" if "q0" in m else None   # the env's q0 (gui_env), a good already sent
    qx = "@qx" if "qx" in m else None   # and to other partners
    if m["ship"] == 0:
        return G.Market("G", home=H, partner=P, adj=True, far=False, q0=q0, qx=qx)
    return G.Market("G", home=H, partner=P, adj=False, far=False, q0=q0, qx=qx)


def shipped_register(m, which="DB"):
    """The Best button (G.DB) or the goods pick default (G.CP, behind C_MINE)
    exactly as generated, their q0 read included, quantity carried click to
    click. Until 2026-12-02 the checks rebuilt Best with q0=None, a path no
    longer generated, and missed Best leaving the scan's quantity for goods
    not sent (code review: 692 -> 656)."""
    mk = getattr(G, which)
    q0 = G.Q0_D if which == "DB" else G.Q0_C
    qx = G.QX_D if which == "DB" else G.QX_C
    extra = [(q0, "@q0"), (qx, "@qx"), (G.C_MINE, "True()"),
             (G.D_ADJ, "True()" if m["ship"] == 0 else "False()"), (G.D_FAR, "False()")]
    q = 10.0
    for stmt in (mk.register() if which == "DB" else mk.register(G.C_MINE)):
        q = gui_eval(stmt[len("ArticleDraft.SetQuantity("):-1], gui_env(m, q), mk, extra)
    return q


def stacked_shape(rnd):
    """A shape with a good already sent. The orders hold it (the observer:
    sender buy orders +1.00 per unit sent, receiver sell orders +1.00), so q0
    never exceeds our buy orders or the partner's sell orders, and q0 + qx
    (sent to other partners) never exceeds our buy orders. A third each: to
    this partner only, to others only, both (qx since 2026-12-02)."""
    m = shape(rnd, True)
    kind = rnd.randrange(3)
    m["q0"] = 0.0 if kind == 1 else min(10 ** rnd.uniform(1, 3), m["bh"], m["sp"])
    if kind:
        m["qx"] = max(0.0, min(10 ** rnd.uniform(1, 3), m["bh"] - m["q0"]))
    return m


def shape(rnd, deviate):
    m = R.random_shape(rnd, deviate)
    m["cap"] = max(10.0, m["bp"] - m["sp"] + 10)   # the GUI's cap: the AI's shortage + 10
    return m


def brute(m):
    hi = max(10.0, min(m["cap"], R.home_ceiling(m)))
    xs = [10 + i * (hi - 10) / 4000 for i in range(4001)] + [m["cap"]]
    return max(R.gain(m, x) for x in xs)


def brute_top(m, unit=False):
    """The most a search may show: brute force plus the exact kinks and
    limit inside [10, limit], so a kink between two sampled points is never
    mistaken for a search promising too much. unit=True also allows one unit
    past the limit (within the cap): the Best button and the suggestions end
    with "one more unit if it pays" (run 11, tobacco 19 against 20), which
    can step just past our price ceiling at small quantities."""
    hi = max(10.0, min(m["cap"], R.home_ceiling(m)))
    exact = [x for x in (m["bp"] / 2 - m["sp"], m["sh"] / 2 - m["bh"], hi) if 10 <= x <= hi]
    if unit:
        exact.append(min(hi + 1, max(hi, m["cap"])))
    return max([brute(m)] + [R.gain(m, x) for x in exact])


# ---------------------------------------------------------------------------
# Paradox script: values and the search effect, interpreted
# ---------------------------------------------------------------------------
TOKEN = re.compile(r'"[^"]*"|[{}]|\?=|>=|<=|!=|[=<>]|[^\s{}=<>?]+')


def parse_script(text):
    text = re.sub(r"#[^\n]*", "", text)
    toks = TOKEN.findall(text)
    pos = 0

    def block():
        nonlocal pos
        items = []
        while pos < len(toks) and toks[pos] != "}":
            key = toks[pos]
            op = toks[pos + 1]
            pos += 2
            if toks[pos] == "{":
                pos += 1
                val = block()
                pos += 1
            else:
                val = toks[pos]
                pos += 1
            items.append((key, op, val))
        return items

    return block()


class Script:
    def __init__(self):
        vals = parse_script((MOD / "common/script_values/st_rec_values.txt").read_text(encoding="utf-8-sig"))
        effs = parse_script((MOD / "common/scripted_effects/st_rec_effects.txt").read_text(encoding="utf-8-sig"))
        self.values = {k: v for k, _, v in vals}
        self.effects = {k: v for k, _, v in effs}
        self.var = {}

    def num(self, x, temps):
        if isinstance(x, list):
            return self.run_value(x, {})
        if re.fullmatch(r"-?\d+(\.\d+)?", x):
            return float(x)
        if x.startswith("var:"):
            return self.var[x[4:]]
        if x.startswith("scope:"):
            return temps[x[6:]]
        return self.value(x)

    def cond(self, items, temps):
        for k, op, v in items:
            a, b = self.num(k, temps), self.num(v, temps)
            ok = {">": a > b, "<": a < b, ">=": a >= b, "<=": a <= b, "=": a == b, "!=": a != b}[op]
            if not ok:
                return False
        return True

    def run_value(self, items, temps, acc=0.0):
        for k, op, v in items:
            if k == "value":
                acc = self.num(v, temps)
            elif k == "add":
                acc += self.num(v, temps)
            elif k == "subtract":
                acc -= self.num(v, temps)
            elif k == "multiply":
                acc *= self.num(v, temps)
            elif k == "divide":
                d = self.num(v, temps)
                acc = acc / d if d else 0.0
            elif k == "min":
                acc = max(acc, self.num(v, temps))
            elif k == "max":
                acc = min(acc, self.num(v, temps))
            elif k == "save_temporary_value_as":
                temps[v] = acc
            elif k == "if":
                limit = next(x for kk, _, x in v if kk == "limit")
                if self.cond(limit, temps):
                    acc = self.run_value([i for i in v if i[0] != "limit"], temps, acc)
            elif k.startswith("scope:") or k in ("market", "global_var:st_rec_player"):
                raise KeyError(f"input value read in a test: {k}")
            else:
                raise KeyError(f"unsupported script value op {k}")
        return acc

    def value(self, name):
        return self.run_value(self.values[name], {})

    def run_effect(self, items):
        for k, op, v in items:
            if k == "set_variable":
                d = {kk: vv for kk, _, vv in v}
                self.var[d["name"]] = self.num(d["value"], {})
            elif k == "if":
                limit = next(x for kk, _, x in v if kk == "limit")
                if self.cond(limit, {}):
                    self.run_effect([i for i in v if i[0] != "limit"])
            elif v == "yes" and k in self.effects:
                self.run_effect(self.effects[k])
            else:
                raise KeyError(f"unsupported effect {k}")

    def search(self, m):
        """st_rec_try_partner's inputs (minus the scope reads) and search."""
        self.var = dict(st_rec_bh=m["bh"], st_rec_sh=m["sh"], st_rec_bp=m["bp"], st_rec_sp=m["sp"],
                        st_rec_ph=m["ph"], st_rec_pp=m["pp"], st_rec_ship=m["ship"], st_rec_cap=m["cap"],
                        st_rec_q0=m.get("q0", 0.0), st_rec_qx=m.get("qx", 0.0),
                        st_rec_qs=m.get("q0", 0.0) + m.get("qx", 0.0))
        for n in ("kh", "kp", "hc", "lim"):
            self.var[f"st_rec_{n}"] = self.value(f"st_rec_in_{n}")
        # st_rec_gate as generated: 10 units, and with q0 the later points.
        self.run_effect(self.effects["st_rec_gate"])
        if self.var["st_rec_gq"] <= 0:
            return None
        self.run_effect(self.effects["st_rec_search"])
        return self.var["st_rec_q"]

    def gain(self, m, t):
        self.var.update(st_rec_t=t)
        return self.value("st_rec_gain")


# ---------------------------------------------------------------------------
def rel(a, b):
    return abs(a - b) / max(abs(a), abs(b), 1.0)


def run(n):
    ok = True
    sc = Script()

    # 1. GUI formulas equal the mirror; every third shape with a good already
    # sent (q0: the joint gain).
    worst = 0.0
    rnd = random.Random(1)
    for i in range(n):
        m = shape(rnd, i % 2 == 1)
        if i % 3 == 2:
            m["q0"] = 10 ** rnd.uniform(1, 3)
        if i % 5 >= 3:
            m["qx"] = 10 ** rnd.uniform(1, 3)
        mk = gui_market(m)
        for _ in range(4):
            q = 10 ** rnd.uniform(1, 4)
            env = gui_env(m, q)
            ph, pp, *_ = R.sides(m, q)
            scale = max(ph, pp, 1.0)
            # Gain and marginal compared per unit, against the price level: 4/3
            # is written 1.33333, a 1e-5 relative difference that a large q
            # turns into whole pounds on a gain near zero.
            held = q + m.get("q0", 0) + m.get("qx", 0)
            slope = max(scale, abs(R.marginal(m, q) - (pp - ph - m["ship"])))
            for got, want in ((gui_eval(mk.ph1("ArticleDraft.GetQuantity"), env) / scale, ph / scale),
                              (gui_eval(mk.pp1("ArticleDraft.GetQuantity"), env) / scale, pp / scale),
                              (gui_eval(mk.gain("ArticleDraft.GetQuantity"), env) / held / scale,
                               R.gain(m, q) / held / scale),
                              (gui_eval(mk.marginal("ArticleDraft.GetQuantity"), env) / slope,
                               R.marginal(m, q) / slope)):
                worst = max(worst, abs(got - want))
    good = worst < 1e-4
    ok &= good
    print(f"[{'ok' if good else 'FAIL'}] GUI prices, gain and marginal vs the mirror: worst gap {worst:.2e} of the price")

    # 1a. The goods cards' two shortcuts (2026-11-20) equal their plain form:
    # Market.rises(a, b) is gain(b) > gain(a), Market.over_lim(p) is p > lim.
    # Shapes with the home ceiling at or below 10 included (sh small).
    bad = tried = 0
    rnd = random.Random(4)
    for i in range(n):
        m = shape(rnd, i % 2 == 1)
        if i % 4 == 0:
            m["sh"] = rnd.uniform(1, 12)
        if i % 3 == 2:
            m["q0"] = 10 ** rnd.uniform(1, 3)
        if i % 5 >= 3:
            m["qx"] = 10 ** rnd.uniform(1, 3)
        mk, env = gui_market(m), gui_env(m)
        lim = gui_eval(mk.lim, env)
        for _ in range(4):
            a = round(10 ** rnd.uniform(1, 4), 3)
            b = round(a * 10 ** (1 / G.CHAIN_POINTS), 3)
            ga, gb = R.gain(m, a), R.gain(m, b)
            if abs(gb - ga) > 1e-4 * max(abs(ga), abs(gb), 1.0):     # float noise decides ties
                tried += 1
                bad += gui_eval(mk.rises(a, b), env) != (gb > ga)
            if abs(a - lim) > 1e-3:
                tried += 1
                bad += gui_eval(mk.over_lim(a), env) != (a > lim)
    ok &= bad == 0
    print(f"[{'ok' if bad == 0 else 'FAIL'}] card shortcuts (rises, over_lim) equal gain(b) > gain(a) and p > lim: "
          f"{tried - bad} of {tried}")

    # 1b. Script formulas equal the mirror; every third shape with a good
    # already sent (q0, the joint gain: gen_st_recommender.gain).
    worst = 0.0
    rnd = random.Random(2)
    for i in range(n):
        m = shape(rnd, i % 2 == 1)
        if i % 3 == 2:
            m["q0"] = 10 ** rnd.uniform(1, 3)
        if i % 5 >= 3:
            m["qx"] = 10 ** rnd.uniform(1, 3)
        sc.var = dict(st_rec_bh=m["bh"], st_rec_sh=m["sh"], st_rec_bp=m["bp"], st_rec_sp=m["sp"],
                      st_rec_ph=m["ph"], st_rec_pp=m["pp"], st_rec_ship=m["ship"], st_rec_cap=m["cap"],
                      st_rec_q0=m.get("q0", 0.0), st_rec_qx=m.get("qx", 0.0))
        sc.var["st_rec_kh"] = sc.value("st_rec_in_kh")
        sc.var["st_rec_kp"] = sc.value("st_rec_in_kp")
        for _ in range(4):
            q = 10 ** rnd.uniform(1, 4)
            sc.var["st_rec_t"] = q
            ph, pp, *_ = R.sides(m, q)
            scale = max(ph, pp, 1.0)
            # The marginal against the larger of the price and its slope term:
            # with q0 the slopes are multiplied by q + q0, so 4/3's 1e-5
            # rounding grows with it (2.3e-4 of the price, 2e-5 of the term).
            slope_term = abs(R.marginal(m, q) - (pp - ph - m["ship"]))
            worst = max(worst, abs(sc.value("st_rec_gain") - R.gain(m, q)) / (q + m.get("q0", 0) + m.get("qx", 0)) / scale,
                        abs(sc.value("st_rec_marginal") - R.marginal(m, q)) / max(scale, slope_term))
    good = worst < 1e-4
    ok &= good
    print(f"[{'ok' if good else 'FAIL'}] script gain and marginal vs the mirror: worst gap {worst:.2e} of the price")

    # 1c. The draft's net under the quantity (overland: D_NET_LAND), as
    # generated with its q0 and qx reads, equals the mirror's joint gain
    # (2026-12-02: nothing checked it before qx entered it).
    worst = 0.0
    rnd = random.Random(9)
    ex = [(G.Q0_D, "@q0"), (G.QX_D, "@qx")]
    for i in range(n):
        m = shape(rnd, i % 2 == 1)
        m["ship"] = 0.0
        m["q0"] = 0.0 if i % 3 == 0 else min(10 ** rnd.uniform(1, 3), m["bh"], m["sp"])
        m["qx"] = 0.0 if i % 3 == 1 else max(0.0, min(10 ** rnd.uniform(1, 3), m["bh"] - m["q0"]))
        for _ in range(4):
            q = 10 ** rnd.uniform(1, 3.5)
            ph, pp, *_ = R.sides(m, q)
            got = gui_eval(G.D_NET_LAND, gui_env(m, q), G.D, ex)
            worst = max(worst, abs(got - R.gain(m, q)) / (q + m["q0"] + m["qx"]) / max(ph, pp, 1.0))
    good = worst < 1e-4
    ok &= good
    print(f"[{'ok' if good else 'FAIL'}] draft net (overland) as generated vs the mirror's joint gain: "
          f"worst gap {worst:.2e} of the price")

    # 2 and 3. Searches against brute force, prices on and off the rule.
    for deviate in (False, True):
        label = "real prices off the rule" if deviate else "real prices on the rule"
        rnd = random.Random(3)
        stats = {k: [0, 0, 0.0, 0.0] for k in ("Best button", "goods pick", "card figure", "suggestion scan")}
        same_q = chain_same = chain_n = 0
        for _ in range(n):
            m = shape(rnd, deviate)
            mk = gui_market(m)
            if R.gain(m, 10) <= 0:
                continue
            b = brute(m)
            if b < 0.01:   # under a penny a week: float noise decides "profitable"
                continue
            top, top1 = brute_top(m), brute_top(m, unit=True)
            # Best button and the pick default as generated (q0 reads 0 here).
            got = {"Best button": R.gain(m, shipped_register(m, "DB")),
                   "goods pick": R.gain(m, shipped_register(m, "CP"))}
            # Card: the decade lazy_pick names, the half half_up picks, then
            # that half's best figure.
            env = gui_env(m)
            name = gui_eval(mk.lazy_pick("x"), env)
            d = int(name[len("st_x"):])
            half = "b" if gui_eval(mk.half_up(10 * 10 ** d), env) else "a"
            leaf = gui_eval(mk.best_gain_leaf(10 * 10 ** d, 100 * 10 ** d, half), env)
            got["card figure"] = leaf
            # The chain the generator writes, walked state by state, must store
            # that same figure (rounded down to whole units).
            # Twice with the same GUI variables: the first card of a list
            # runs the border tests, the next reads the stored route.
            route, gv = "l" if m["ship"] == 0 else "s", {}
            fig, fig2 = card_chain(m, route, gui_vars=gv), card_chain(m, route, gui_vars=gv)
            chain_same += fig is not None and fig == fig2 and int(fig) == int(round(leaf - 0.5))
            chain_n += 1
            # Script: interpreted st_rec_search.
            qs = sc.search(m)
            got["suggestion scan"] = R.gain(m, qs) if qs is not None else 0.0
            # Same choice as port(), by gain: the script writes its step factors
            # to 5 decimals, so quantities differ in the 4th decimal.
            qp = R.port(m)
            if qs is not None and qp is not None and rel(R.gain(m, qs), R.gain(m, qp)) < 1e-5:
                same_q += 1
            for k, g in got.items():
                gap = (b - g) / b
                s = stats[k]
                s[0] += 1
                s[1] += gap > 0.02
                s[2] = max(s[2], gap)
                t = top if k == "card figure" else top1
                s[3] = max(s[3], (g - t) / t)
        # The card shows the best of 8 points per decade: historically up to
        # 2.04% low (CHAIN_POINTS), so it gets 3%. The searches get 2%.
        # None may show more than the best within the limit: the card did,
        # by up to 245 times, until 2026-11-20 (Market.kink_gains).
        for k, (tested, short, worst, over) in stats.items():
            limit = 0.03 if k == "card figure" else 0.02
            bad = worst > limit if k == "card figure" else short > 0
            ok &= not bad
            print(f"[{'FAIL' if bad else 'ok'}] {k}, {label}: {tested} shapes, {short} more than 2% "
                  f"below brute force, worst {100 * worst:.2f}%")
            bad = over > 1e-4
            ok &= not bad
            print(f"[{'FAIL' if bad else 'ok'}] {k} never above the best within the limit"
                  f"{'' if k == 'card figure' else ' (+1 unit)'}, {label}: worst {100 * max(over, 0):.3f}% above")
        good = chain_same == chain_n
        ok &= good
        print(f"[{'ok' if good else 'FAIL'}] card creation chain as generated stores that figure, {label}: "
              f"{chain_same} of {chain_n}")
        good = same_q == stats["suggestion scan"][0]
        ok &= good
        print(f"[{'ok' if good else 'FAIL'}] suggestion scan picks port()'s quantity, {label}: "
              f"{same_q} of {stats['suggestion scan'][0]}")

    # 4. A good already sent (2026-12-02, docs/smart-treaties-next.md "a
    # second deal on a good already sent"): the interpreted script search on
    # the joint gain, against brute force and port(). Suggestions only: the
    # cards and Best do not read q0 yet.
    rnd = random.Random(5)
    tested = short = same = 0
    worst = 0.0
    best_worst = best_over = card_worst = card_over = 0.0
    best_short = card_n = card_bad = card_grid = card_far = 0
    lose10 = 0
    # Two realistic shapes that lose at 10 units and pay 12,422 and 22,812 a
    # week later (our price reaches its ceiling within 10 units): 2 of 20,000
    # random ones, so pinned here or a run rarely meets one (code review
    # 2026-12-02; before st_rec_gate the scan, cards and Best skipped them).
    pinned = [
        dict(bh=23.669419541668248, sh=14.961900139730279, bp=7920.0142456293315, sp=1602.2424335458525,
             base=68.99934324134318, ship=3.018138928530156, cap=6327.771812083479, ph=91.79629857086799,
             pp=120.30260064108622, q0=21.5547643631719),
        dict(bh=179.6191823196387, sh=92.03432722723491, bp=4808.767178878847, sp=190.98737669581985,
             base=26.902485023075087, ship=0.0, cap=4627.779802183027, ph=42.89455881640425,
             pp=54.16836116846918, q0=137.84466684412502)]
    for i in range(n + len(pinned)):
        # No "loses at 10 units" skip here: with q0 the joint gain can lose at
        # 10 and pay later (st_rec_gate), and the skip hid exactly those
        # shapes from this check (code review 2026-12-02).
        m = pinned[i - n] if i >= n else stacked_shape(rnd)
        b = brute(m)
        if b < 0.01:
            continue
        lose10 += R.gain(m, 10) <= 0
        qs = sc.search(m)
        g = R.gain(m, qs) if qs is not None else 0.0
        tested += 1
        gap = (b - g) / b
        worst = max(worst, gap)
        short += gap > 0.02
        qp = R.port(m)
        same += qs is not None and qp is not None and rel(R.gain(m, qs), R.gain(m, qp)) < 1e-5
        # The Best button as generated (G.DB, its q0 read included).
        gb = R.gain(m, shipped_register(m, "DB"))
        best_worst = max(best_worst, (b - gb) / b)
        best_short += (b - gb) / b > 0.02
        best_over = max(best_over, (gb - brute_top(m, unit=True)) / brute_top(m, unit=True))
        # The card: the stacked chain as generated (st_gq, tag k), per route.
        route = "l" if m["ship"] == 0 else ("f" if i % 2 else "s")
        fig = card_chain(m, route)
        top = brute_top(m)
        card_n += 1
        if fig is None:
            card_bad += 1
        else:
            # Whole units rounded down: one unit of slack (a 1.9 gain stores 1).
            gap = max(0.0, b - fig - 1) / b
            card_worst = max(card_worst, gap)
            # The card is the best of 8 points a decade. With q0 the curve can
            # peak sharply between two of them in a tiny market (the partner's
            # whole supply already ours): 7 shown against 8.9, 102 against
            # 106.7 (2 of 764 realistic shapes, 2026-12-02). Best, which sets
            # the quantity, stays within 0.11%. So over 3% fails only when it
            # is also 5 a week or more.
            card_grid += gap > 0.03 and b - fig - 1 < 5
            card_far += gap > 0.03 and b - fig - 1 >= 5
            # one unit of slack, per shape (it once used the last shape's b)
            card_over = max(card_over, (fig - top - 1) / top)
    good = short == 0 and same == tested
    ok &= good
    print(f"[{'ok' if good else 'FAIL'}] suggestion scan, a good already sent: {tested} shapes, {short} more "
          f"than 2% below brute force, worst {100 * worst:.2f}%; picks port()'s quantity {same} of {tested}; "
          f"{lose10} of them lose at 10 units")
    good = best_short == 0 and best_over <= 1e-4
    ok &= good
    print(f"[{'ok' if good else 'FAIL'}] Best button, a good already sent: {best_short} of {tested} more than 2% "
          f"below brute force, worst {100 * best_worst:.2f}%; worst {100 * max(best_over, 0):.3f}% above")
    # The card stores whole units rounded down: 1 unit of slack above.
    good = card_bad == 0 and card_far == 0 and card_over <= 1e-4
    ok &= good
    print(f"[{'ok' if good else 'FAIL'}] card figure, a good already sent (stacked chain): {card_n - card_bad} of "
          f"{card_n} stored, worst {100 * card_worst:.2f}% below brute force ({card_grid} over 3% by under 5 a week, "
          f"{card_far} by more), {100 * max(card_over, 0):.3f}% above")

    # 5. A renegotiation draft (2026-12-02, after the 0.17 run): the row's
    # article replaces what the amended treaty sends (qa), so the draft
    # market DR / DBR prices it from today's orders minus qa. The net as
    # generated equals the mirror's joint gain moved by qa, and Best as
    # generated (register, then past_cap with the game's acceptance taken as
    # positive) lands within 2% of brute force over [10, our price ceiling].
    ok &= renegotiation_checks(n)
    ok &= past_cap_checks(n)
    return ok


def reneg_total(m, qa, qo, T, qx=0.0):
    """What a renegotiated article of T earns a week, plus what it changes
    on the qo other treaties send: the joint gain of moving T - qa with qa +
    qo already sent, plus what the qa earn today (gen_smart_trade_gui DR).
    qx: sent to other partners (their cost moves with T - qa too)."""
    return R.gain(dict(m, q0=qa + qo, qx=qx), T - qa) + qa * (m["pp"] - m["ph"] - m["ship"])


ACC_EXPR = "ArticleDraft.GetAcceptance(TreatyDraft.GetRightCountry.Self)"


def acc_at(m, q):
    """The AI's acceptance of q, as a stand-in for the game's: +5 at the cap
    (shortage + 10), -0.3 a unit past it (13_goods_transfer.txt, receiver
    block). The 0.17 run fits it: tobacco renegotiated at 72, cap 58, +1."""
    return 5 - math.floor(0.3 * max(0.0, q - m["cap"]))


def reachable(cap, hi, kinks):
    """What Best can land on in [10, hi]: any quantity up to the AI's cap
    (register climbs by ratios and tries the kinks there), whole units past
    it (past_cap steps in whole units from the cap). A brute force over every
    real quantity past the cap counted a peak at 12.79 that no whole unit
    reaches (2026-12-02)."""
    top = min(cap, hi)
    xs = [10 + k * (top - 10) / 2000 for k in range(2001)] if top > 10 else [10.0]
    xs += [x for x in kinks if 10 <= x <= top]
    xs += [float(x) for x in range(int(cap) + 1, int(hi) + 1)]
    return xs


def accepted_top(m, hi):
    """The largest quantity up to hi the stand-in still accepts (> 0)."""
    return min(hi, max(x for x in range(int(m["cap"]), int(m["cap"]) + 60) if acc_at(m, x) > 0))


def reneg_extra(m):
    return [(G.QA_D, "@qa"), (G.Q0_D, "@q0all"), (G.QX_D, "@qx"), (G.D_ADJ, "True()" if m["ship"] == 0 else "False()"),
            (G.D_FAR, "False()"), (ACC_EXPR, "@acc")]


def past_cap_checks(n):
    """Best as generated (register, then past_cap) on plain shapes, the
    game's acceptance stood in by acc_at: within 5% of brute force over what
    the AI accepts, and never ending where it refuses. Before 2026-12-02
    past_cap stepped on a positive slope alone and could climb past a sharp
    peak: 2 of 734 shapes more than 90% short (now 0; one shape stays 3.9%
    short either way)."""
    rnd = random.Random(6)
    tested = bad = refused = 0
    worst = 0.0
    for i in range(n):
        m = shape(rnd, i % 2 == 1)
        hc = 2 * m["sh"] - m["bh"]
        if hc <= 11 or R.gain(m, 10) <= 0:
            continue
        tested += 1
        ex = [(G.Q0_D, "@q0"), (G.QX_D, "@qx"), (G.D_ADJ, "True()" if m["ship"] == 0 else "False()"),
              (G.D_FAR, "False()"), (ACC_EXPR, "@acc")]
        q = 10.0
        for stmt in G.DB.register() + G.DB.past_cap():
            q = gui_eval(stmt[len("ArticleDraft.SetQuantity("):-1], dict(gui_env(m, q), q0=0.0, acc=acc_at(m, q)),
                         G.DB, ex)
        refused += acc_at(m, q) <= 0 and q > m["cap"] + 0.5
        hi = accepted_top(m, hc)
        xs = reachable(m["cap"], hi, [m["bp"] / 2 - m["sp"], m["sh"] / 2 - m["bh"]])
        b, g = max(R.gain(m, x) for x in xs), R.gain(m, q)
        if b > 0.01 and b - g > 0.5:
            worst = max(worst, (b - g) / b)
            bad += (b - g) / b > 0.05
    good = bad == 0 and refused == 0
    print(f"[{'ok' if good else 'FAIL'}] Best past the cap as generated (acceptance -0.3 a unit past it): "
          f"{tested} shapes, {bad} more than 5% below brute force, worst {100 * worst:.2f}%; "
          f"{refused} ending where the AI refuses")
    return good


def renegotiation_checks(n):
    ok = True
    # The 0.17 run's tobacco (Spain to Hungary, April 1894), rebuilt from its
    # tooltip: 153 sent by the treaty being renegotiated.
    tob = dict(bh=14800.0, sh=24500.0, ph=20.2, bp=751.0, sp=703.0, pp=42.0, base=40.0, ship=10.70)
    tob["cap"] = max(10.0, tob["bp"] - tob["sp"] + 10)
    rnd = random.Random(8)
    shapes = [(tob, 153.0, 0.0, 0.0)]
    while len(shapes) < max(n // 4, 50):
        m = shape(rnd, True)
        # A quarter with qa 0: a good the amended treaty does not send (Best
        # once set those to 0 when every quantity lost, code review 2026-12-02)
        qa = 0.0 if rnd.random() < .25 else min(10 ** rnd.uniform(1, 3), m["bh"], m["sp"])
        room = min(m["bh"], m["sp"]) - qa
        qo = 0.0 if rnd.random() < .6 or room < 1 else rnd.uniform(0, room)
        if 2 * m["sh"] - (m["bh"] - qa) <= 10 + 1:
            continue   # Best's climb has no ceiling then; covered by section 4's shapes
        left = m["bh"] - qa - qo
        qx = 0.0 if rnd.random() < .5 or left < 1 else rnd.uniform(0, left)
        shapes.append((m, qa, qo, qx))
    net_gap = best_short = below10 = refused = 0
    worst_net = worst_best = 0.0
    tob_seen = None
    for m, qa, qo, qx in shapes:
        env0 = dict(gui_env(m), qa=qa, q0all=qa + qo, qx=qx)
        ex = reneg_extra(m)
        for T in (10.0, max(qa, 10.0), qa * 1.3 + 10, 10 ** rnd.uniform(1, 3.5)):
            env = dict(env0, q=T)
            got = gui_eval(G.R_NET_LAND if m["ship"] == 0 else G.R_NET_MID, env, G.DR, ex)
            want = reneg_total(m, qa, qo, T, qx)
            ph, pp, *_ = R.sides(dict(m, q0=qa + qo), T - qa)
            gap = abs(got - want) / (T + qo + qx) / max(ph, pp, 1.0)
            worst_net = max(worst_net, gap)
            net_gap += gap > 1e-4
        q = 10.0
        for stmt in G.DBR.register() + G.DBR.past_cap():
            q = gui_eval(stmt[len("ArticleDraft.SetQuantity("):-1], dict(env0, q=q, acc=acc_at(m, q)), G.DBR, ex)
        hc = 2 * m["sh"] - (m["bh"] - qa)
        hi = accepted_top(m, hc)
        below10 += q < 9.999
        refused += acc_at(m, q) <= 0 and q > m["cap"] + 0.5
        xs = reachable(m["cap"], hi, [m["bp"] / 2 - m["sp"] + qa, m["sh"] / 2 - m["bh"] + qa])
        b = max(reneg_total(m, qa, qo, x, qx) for x in xs)
        g = reneg_total(m, qa, qo, q, qx)
        if b > 0.01:
            short = (b - g) / b
            worst_best = max(worst_best, short)
            # 5%: Damien's bar for Best (2026-12-02), against what Best can
            # reach (reachable: whole units past the cap)
            best_short += short > 0.05 and b - g > 0.5
        if m is tob:
            tob_seen = (q, g, reneg_total(m, qa, qo, 153), acc_at(m, q))
    good = net_gap == 0
    ok &= good
    print(f"[{'ok' if good else 'FAIL'}] renegotiation net as generated vs the mirror: {len(shapes) * 4} points, "
          f"worst gap {worst_net:.2e} of the price")
    good = best_short == 0 and below10 == 0 and refused == 0
    ok &= good
    print(f"[{'ok' if good else 'FAIL'}] renegotiation Best as generated (acceptance as past_cap_checks): "
          f"{best_short} of {len(shapes)} more than 5% below brute force, worst {100 * worst_best:.2f}%; "
          f"{below10} ending below vanilla's minimum of 10, {refused} where the AI refuses")
    q, g, now, acc = tob_seen
    # Best always lands where the AI accepts (Damien, 2026-12-02): the AI
    # takes about 74 here (cap 58; the run scored 72 at +1, 153 at -23, 203
    # at -38), so Best cuts the 153 to about 74, earning less than today:
    # the sign not to renegotiate that deal.
    good = 70 <= q <= 75 and acc > 0 and abs(now - 1698) < 20 and g < now
    ok &= good
    print(f"[{'ok' if good else 'FAIL'}] the 0.17 run's tobacco renegotiated: Best goes to {q:.0f} (accepted, "
          f"{acc:+d}) earning {g:.0f}, below the {now:.0f} the 153 earn today")
    return ok


if __name__ == "__main__":
    n = 300 if "--quick" in sys.argv else 2000
    sys.exit(0 if run(n) else 1)
