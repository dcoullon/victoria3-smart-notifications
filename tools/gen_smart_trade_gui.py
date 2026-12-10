"""Build Smart Trade's GUI and its localization from readable templates.

The GUI has no variables, so every number is one nested expression, often
300+ characters (a first-week price after the transfer is ~10 levels deep).
Writing those by hand is how typos survive. Each formula is defined once by
name (@@NAME@@ tokens) and expanded into the templates. Player-facing text
lives in tools/smart_trade_i18n.py, in all 11 languages.

Writes:  smart_trade/gui/00_smart_trade.gui
         smart_trade/localization/<lang>/smart_trade_l_<lang>.yml
         smart_trade/localization/replace/<lang>/smart_trade_treasury_l_<lang>.yml

Usage:  python tools/gen_smart_trade_gui.py           (writes all)
        python tools/gen_smart_trade_gui.py --check   (exit 1 if stale)
"""
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
OUT_GUI = REPO / "smart_trade" / "gui" / "00_smart_trade.gui"


def mul(a, b): return f"Multiply_CFixedPoint({a}, {b})"
def div(a, b): return f"Divide_CFixedPoint({a}, {b})"
def sub(a, b): return f"Subtract_CFixedPoint({a}, {b})"
def add(a, b): return f"Add_CFixedPoint({a}, {b})"
def neg(a): return f"Negate_CFixedPoint({a})"
def fx(v): return f"'(CFixedPoint){v}'"
def gt0(a): return f"GreaterThan_CFixedPoint({a}, {fx(0)})"
def nz(a): return f"GreaterThan_CFixedPoint(Abs_CFixedPoint({a}), {fx(0)})"
def clamp1(a): return f"Max_CFixedPoint(Min_CFixedPoint({a}, {fx(1)}), {fx(-1)})"


MMP = "GetGoods('merchant_marine').WithMarketContext(GetPlayer.GetMarket.Self).GetMarketPrice"

# --- Signed treaty, per article (context: Article) -------------------------
A_Q = "Article.GetQuantity"
A_PH = "Article.GetGoods.WithMarketContext(Article.GetSourceCountry.GetMarket.Self).GetMarketPrice"
A_PP = "Article.GetGoods.WithMarketContext(Article.GetTargetCountry.GetMarket.Self).GetMarketPrice"
A_SALE = mul(A_Q, A_PP)
A_BUY = mul(A_Q, A_PH)
A_MARGIN = mul(A_Q, sub(A_PP, A_PH))
A_LANE_MM = "Article.GetShippingLane.GetMerchantMarineDemandRaw"
A_UNITS = "Article.MakeScope.ScriptValue('st_article_lane_units')"
T_UNITS_A = "Article.GetTreaty.MakeScope.ScriptValue('st_treaty_lane_units')"
A_SHIP = mul(div(A_UNITS, T_UNITS_A), mul(A_LANE_MM, MMP))
A_NET_LANE = sub(A_MARGIN, A_SHIP)
A_NET_LAND = A_MARGIN
A_HAS_LANE = gt0("Article.MakeScope.ScriptValue('st_article_has_lane')")
A_DIST = div(A_LANE_MM, T_UNITS_A)
A_MINE = "Article.GetSourceCountry.IsLocalPlayer"

# --- Signed treaty, totals (context: Treaty) -------------------------------
T_MARGIN = "Treaty.MakeScope.ScriptValue('st_treaty_margin')"
T_MONEY = "Treaty.MakeScope.ScriptValue('st_treaty_money')"
T_SHIP = mul("Treaty.GetShippingLaneOf(GetPlayer.Self).GetMerchantMarineDemandRaw", MMP)
T_HAS_LANE = gt0("Treaty.MakeScope.ScriptValue('st_treaty_has_lane')")
T_GOODS_LANE = sub(T_MARGIN, T_SHIP)
T_NET_LANE = add(T_GOODS_LANE, T_MONEY)
T_NET_LAND = add(T_MARGIN, T_MONEY)
T_ANY = f"Or({nz(T_MARGIN)}, {nz(T_MONEY)})"
T_SHOW_LANE = f"And({T_ANY}, {T_HAS_LANE})"
T_SHOW_LAND = f"And({T_ANY}, Not({T_HAS_LANE}))"
T_DAYS = "NotZero(Treaty.GetBindingDaysLeft)"
T_PENDING = "Treaty.IsBindingPeriodPending"

# --- Player totals (treasury line; context: any, uses GetPlayer) -----------
P_DIFF = sub("GetPlayer.PredictTreatyIncome", "GetPlayer.PredictTreatyExpenses")
P_MONEY = "GetPlayer.MakeScope.ScriptValue('st_player_treaty_money')"
P_TRADE = sub(P_DIFF, P_MONEY)
P_SHIP = mul("GetPlayer.MakeScope.ScriptValue('st_player_lane_units')", MMP)
P_NET = sub(P_DIFF, P_SHIP)

# --- Draft maths, shared by the article and every goods card ---------------
# Context: ArticleDraft (+ TreatyDraft). `g` is the goods expression without a
# market context: "ArticleDraft.GetGoods" for the article, "Goods" for a card.

def sel(c, a, b): return f"Select_CFixedPoint({c}, {a}, {b})"
def lt(a, b): return f"LessThan_CFixedPoint({a}, {b})"
def gt(a, b): return f"GreaterThan_CFixedPoint({a}, {b})"
def mn(a, b): return f"Min_CFixedPoint({a}, {b})"
def mx(a, b): return f"Max_CFixedPoint({a}, {b})"
def safe(a): return mx(a, fx(0.01))


def ratio(b, s):
    return div(sub(b, s), safe(mn(b, s)))


def f_imb(b, s):
    """Vanilla price rule, confirmed in game 2026-10-03 to reproduce today's
    price from buy and sell orders exactly: base x (1 + 0.75 x clamp((buy -
    sell) / min(buy, sell))). PRICE_RANGE 0.75, BUY_SELL_DIFF_AT_MAX_FACTOR 2."""
    return mul(fx(0.75), clamp1(ratio(b, s)))


# Route multiplier for drafts that go by sea: a lane's real merchant marine
# demand per estimated unit (quantity / traded quantity). Was 1.25 for every
# route (Damien, 2026-10-05). Measured 2026-11-13 on Spain's lanes, constant
# over time: 1.00 to Sardinia-Piedmont (same continent), 1.52 to Siam, 1.56 to
# Great Qing, 1.62 to Japan (other continents); in the 1836 AI run 24 of 40
# lanes were exactly 1.00. So 1.0 when both capitals share one of vanilla's
# five geographic regions, 1.6 when not (st_far_route_sgui decides). The
# suggestions and the losing-transfer alert use the same factors
# (tools/gen_st_recommender.py imports these). ROUTE_HI is the top of the
# draft hover's "by route length" range, above the highest lane measured
# (1.63 in the AI run).
ROUTE_NEAR = 1.0
ROUTE_FAR = 1.6
ROUTE_HI = 1.7

# The price model's 4/3 (Market.ph1/pp1; tools/gen_st_recommender.py uses
# this same constant for the suggestions).
FOUR_THIRDS = 1.33333

# Best-quantity search shapes (see Market.chain / Market.register).
# 10 to 10,000 units. Was 5 decades (to 1,000,000) until 2026-11-20: no goods
# transfer in the observer logs (111, 1836-1909) went past 157 units, and a
# card only pays for the decades it climbs through, so the cap leaves the
# opening time alone and takes 0.63 MB off the GUI file (Damien). A best
# quantity past 10,000 shows the gain at the best point up to 10,000, or at
# the climb's limit or a kink, which are still tried wherever they fall.
CHAIN_DECADES = 3
# Points per decade: 10 -> worst 1.31% low, 8 -> 2.04%. 8 since 2026-10-16
# (Damien: 2% is well inside how much a deal's gain moves week to week), to
# cut the per-frame cost of the goods cards (Workshop report: 60 -> 6-11 fps).
# Measured again 2026-11-20 with the half-decade pick: 7 points leaves the
# dearest card path unchanged and the figure worst 2.60% low; 6 fails the 3%.
CHAIN_POINTS = 8
# Acceptance search (Market.accept_search): one walk per acceptance value
# 1..KMAX. The quantity score tops out near 10 x 1.375 (pricier) x 1.25
# (AI strategy) = 17.2, so 18 covers it; above that the button keeps
# vanilla's top of range. 17 power-of-two steps reach down from 131,071.
ACCEPT_KMAX = 18
ACCEPT_STEPS = 17
REGISTER_FACTORS = [2 ** e for e in (12, 11, 10, 9, 8, 7, 6, 5, 4, 3, 2, 1, 0.5, 0.25, 0.125, 0.0625, 0.03125)]

D_ADJ = ("GetScriptedGui('st_markets_adjacent_sgui').IsValid(GuiScope.SetRoot("
         "ArticleDraft.GetFirstOrSource.MakeScope).AddScope('st_other', "
         "ArticleDraft.GetSecondOrTarget.MakeScope).End)")
# The two capitals are on different continents: the ROUTE_FAR estimate.
D_FAR = ("GetScriptedGui('st_far_route_sgui').IsValid(GuiScope.SetRoot("
         "ArticleDraft.GetFirstOrSource.MakeScope).AddScope('st_other', "
         "ArticleDraft.GetSecondOrTarget.MakeScope).End)")


class Market:
    """Every per-good draft formula, for one goods expression."""

    def __init__(self, g, home="ArticleDraft.GetFirstOrSource.GetMarket.Self",
                 partner="ArticleDraft.GetSecondOrTarget.GetMarket.Self",
                 adj=D_ADJ, far=D_FAR, points=CHAIN_POINTS, q0=None, base=None, qx=None):
        """adj: the "markets border" test, or True/False when the caller has
        already settled it (the goods cards: one branch per answer, so no
        formula inside repeats the check). far: the "other continent" test
        for the route factor, settled the same way. q0: what the player
        already sends the partner of this good (q0_expr), for the JOINT gain
        (gen_st_recommender.gain); None leaves every formula as it was.
        base: what the treaty being renegotiated already sends of this good
        (qa_expr). The draft's quantity q replaces it, so prices move by
        q - base from today's orders: our buy orders and the partner's sell
        orders are taken without it (bhx, spx) everywhere except each side's
        price scale K, which stays anchored on today's real prices, and the
        AI's cap. The climb's limit and the kinks move up by base.
        None leaves every formula as it was (2026-12-02: a renegotiation
        draft priced the 153 already sent as 153 more).
        qx: what the player sends of this good to OTHER partners (qx_expr).
        The deal raises our price for those units too, so the gain loses
        qx x (our price after q - today's), and our price slope weighs
        q + q0 + qx (gen_st_recommender.gain, 2026-12-02). None leaves every
        formula as it was."""
        self.points = points
        self.q0 = q0
        self.qx = qx
        # Anything already sent, to this partner or others (stacked() in the
        # mirror): what the q0 > 0 gates test.
        self.q_any = q0 if qx is None else qx if q0 is None else add(q0, qx)
        self.qa = base   # not self.base: that is the good's base price (below)
        gh = f"{g}.WithMarketContext({home})"
        gp = f"{g}.WithMarketContext({partner})"
        self.bh, self.sh = f"{gh}.GetMarketBuyOrders", f"{gh}.GetMarketSellOrders"
        self.bp, self.sp = f"{gp}.GetMarketBuyOrders", f"{gp}.GetMarketSellOrders"
        self.bhx, self.spx = ((self.bh, self.sp) if base is None
                              else (sub(self.bh, base), sub(self.sp, base)))
        self.ph, self.pp = f"{gh}.GetMarketPrice", f"{gp}.GetMarketPrice"
        self.base, self.tq = f"{g}.GetBasePrice", f"{g}.GetTradedQuantity"
        # Shipping per unit by sea, by continent (ROUTE_NEAR / ROUTE_FAR);
        # zero overland.
        route = (fx(ROUTE_FAR) if far is True else fx(ROUTE_NEAR) if far is False
                 else sel(far, fx(ROUTE_FAR), fx(ROUTE_NEAR)))
        sea = mul(div(MMP, self.tq), route)
        self.ship_unit = fx(0) if adj is True else sea if adj is False else sel(adj, fx(0), sea)
        # First-unit margin after shipping: the deal pays only if this is > 0.
        self.edge = sub(sub(self.pp, self.ph), self.ship_unit)
        # Today's spread, the real prices' difference: the joint gain takes
        # q0 x (spread(q) - this) for the units already sent.
        self.spread0 = sub(self.pp, self.ph)
        # "h" is always the SENDER's market, "p" the receiver's (the article's
        # source and target), whichever side the player is on.
        #
        # What the AI accepts (common/treaty_articles/13_goods_transfer.txt,
        # inherent_accept_score): an AI RECEIVING goods scores quantity up to
        # its shortage + 10 and loses 0.3 per unit beyond; an AI SENDING goods
        # scores quantity up to 30% of its surplus + 10 and loses 0.25 per unit
        # beyond (x6 for grain, x3 for fish, meat, fruit, groceries).
        # "Accept" = the top of that range: the most quantity the AI still
        # fully values. "Max" = Accept, capped by what the player's own market
        # can spare (sending) or use (receiving): Damien's min(their need, our
        # side), 2026-10-05. Both floored at vanilla's minimum of 10.
        # Today's orders, base or not. Vanilla scores the AI's acceptance from
        # market_goods_delta, which can differ from them (tools/st_happy.py,
        # 2026-12-10; not changed here until a run confirms it), and Best climbs past this cap only while the game's own
        # acceptance figure stays positive (past_cap).
        self.q_accept_send = mx(fx(10), add(sub(self.bp, self.sp), fx(10)))
        self.q_max_send = mx(fx(10), mn(self.q_accept_send, sub(self.sh, self.bh)))
        # Receiving: script values (D_QMAX_RECV, accept_search's reach).
        self.q_ai = self.q_accept_send
        self.cap = self.q_accept_send
        # THE PRICE MODEL (one for every prediction; the Python mirror and its
        # rationale: sides() in tools/gen_st_recommender.py). A side's price
        # after q units is K x (4/3 + c(q)), K = real price today / (4/3 +
        # c(0)). Before 2026-11-19 the cards, Best and the suggestions used
        # k = 0.75 x base for both sides, i.e. the price rebuilt from orders.
        self.kh = div(self.ph, add(clamp1(ratio(self.bh, self.sh)), fx(FOUR_THIRDS)))
        self.kp = div(self.pp, add(clamp1(ratio(self.bp, self.sp)), fx(FOUR_THIRDS)))
        # Where the climb stops: our own price reaches the rule's ceiling at
        # 2 sh - bh (home_ceiling in the mirror); only above 10, never above the
        # cap, floor 10. The mirror's max(10, ...) is left out: the cap is
        # already at least 10, and the ceiling is used only above 10.
        self.hc = sub(mul(self.sh, fx(2)), self.bhx)
        self.lim = sel(gt(self.hc, fx(10)), mn(self.cap, self.hc), self.cap)
        # Where the marginal gain JUMPS down: the partner's price leaves its
        # ceiling (supply passes half its demand) or ours leaves its floor
        # (demand passes half our supply). The best quantity often sits
        # exactly there, so these are always tried as candidates.
        self.kinks = [sub(div(self.bp, fx(2)), self.spx), sub(div(self.sh, fx(2)), self.bhx)]
        # Profitable at its own best quantity <=> profitable at 10 units: the
        # margin per unit only falls as quantity grows, so if 10 units lose,
        # so does every larger quantity (and 10 is vanilla's minimum).
        self.pays10 = gt(self.gain(fx(10)), fx(0))
        self.pays10_only = self.pays10
        if self.q_any is not None:
            # Not with a good already sent: the joint gain can dip below zero
            # in the first units and pay later (st_rec_gate, stack_pays in
            # gen_st_recommender; code review 2026-12-02). Then the limit, the
            # cap and each kink within the limit are tried too, the points
            # register() and the scan try.
            later = [gt(self.gain(self.lim), fx(0)), gt(self.gain(self.cap), fx(0))]
            for kk in self.kinks:
                k10 = mx(kk, fx(10))
                later.append(f"And(Not({gt(k10, self.lim)}), {gt(self.gain(k10), fx(0))})")
            any_later = later[0]
            for c in later[1:]:
                any_later = f"Or({any_later}, {c})"
            self.pays10 = f"Or({self.pays10}, And({gt(self.q_any, fx(0))}, {any_later}))"
            # No first-unit shortcut with q0: the joint gain can pay at 10
            # units with a first unit that does not (5 of 690 shapes stored
            # nothing, check_price_model 2026-12-02). The 10-unit test decides.
            self.edge = fx(1)
        if base is not None:
            # No first-unit shortcut either: below base units the prices sit
            # better than today's, so a first unit at today's prices that
            # loses says nothing about q.
            self.edge = fx(1)

    # Best quantity, GUI only (run 10 proved the GUI cannot hand values to a
    # script value: docs/engine-notes.md). Two methods, both checked in
    # Python against brute force on 5,000 random market shapes (2026-10-05):
    #   chain()     the best GAIN, for display: find the decade the optimum is
    #               in from whether the gain still rises at its start, then
    #               the max over its grid points plus the kinks and the limit
    #               (best_gain_leaf). Worst 2.04% low at 8 points (1.31% at
    #               10; check_price_model holds it to 3%). The goods cards
    #               also pick the decade's half first (half_up).
    #   register()  the best QUANTITY, for buttons: the draft's own quantity
    #               is the only variable the GUI has, so a click climbs it in
    #               ratio steps (x4096 down to x1.02) while the marginal gain
    #               stays positive, then tries the cap and the kinks. 0.76% of
    #               shapes more than 2% short, all at kinks below 20 units
    #               where whole units cost a few pounds. Relies on GetQuantity
    #               reading back a SetQuantity from the same click (run 11).
    def rh(self, q):
        return ratio(add(self.bhx, q), self.sh)

    def rp(self, q):
        return ratio(self.bp, add(self.spx, q))

    def spread(self, q):
        """Partner price minus home price after q units move (the price model)."""
        return sub(self.pp1(q), self.ph1(q))

    def gain(self, q):
        if self.q0 is None:
            out = mul(q, sub(self.spread(q), self.ship_unit))
        else:
            # (q + q0) x spread(q) - q x shipping - q0 x spread(0): the spread
            # written once, so a formula grows by the q0 read only.
            out = mul(add(q, self.q0), self.spread(q))
            if self.ship_unit != fx(0):
                out = sub(out, mul(q, self.ship_unit))
            out = sub(out, mul(self.q0, self.spread0))
        return out if self.qx is None else sub(out, self.cross(q))

    def cross(self, q):
        """What q units cost the qx sent to other partners: qx x (our price
        after q - today's). In a renegotiation ph1(base) is today's price,
        so this is the move from today's quantity, as the stack is."""
        return mul(self.qx, sub(self.ph1(q), self.ph))

    def marginal(self, q):
        """d gain / d q: spread - shipping - q x (price slopes). A slope is
        zero while that price sits at its cap. K first, then divide, so
        small slopes keep their precision."""
        b, s = add(self.bhx, q), add(self.spx, q)
        free = lambda r: lt(f"Abs_CFixedPoint({r})", fx(1))
        slope_h = sel(free(self.rh(q)), mx(div(self.kh, safe(self.sh)),
                                          div(div(mul(self.kh, self.sh), safe(b)), safe(b))), fx(0))
        slope_p = sel(free(self.rp(q)), mx(div(div(mul(self.kp, self.bp), safe(s)), safe(s)),
                                          div(self.kp, safe(self.bp))), fx(0))
        held = q if self.q0 is None else add(q, self.q0)
        out = sub(sub(self.spread(q), self.ship_unit), mul(held, add(slope_h, slope_p)))
        return out if self.qx is None else sub(out, mul(self.qx, slope_h))

    def over_lim(self, p):
        """p > lim, for a literal quantity p >= 10, without building lim (49
        steps): past the cap, or past a home ceiling that is above 10. "10 <
        hc < p" is written |hc - (p + 10)/2| < (p - 10)/2, one hc instead of
        two. 31 steps against 51."""
        c1, c2 = fx(round((p + 10) / 2, 4)), fx(round((p - 10) / 2, 4))
        return f"Or({gt(fx(p), self.cap)}, {lt(f'Abs_CFixedPoint({sub(self.hc, c1)})', c2)})"

    def grid(self, lo, i):
        """The i-th search point of the decade starting at lo, as written."""
        return round(lo * 10 ** (i / self.points), 3)

    def rises(self, a, b):
        """gain(b) > gain(a), for two literal quantities a < b. Written as one
        difference so each side's K (35 and 30 steps) is computed once, not
        twice: K x (b c(b) - a c(a) + 4/3 (b - a)) per side, against shipping
        x (b - a). About half the steps of the marginal it replaced
        (2026-11-20), and it answers the same question at grid resolution."""
        k43 = fx(round(FOUR_THIRDS * (b - a), 5))
        # With q0 each side weighs (b + q0) c(b) - (a + q0) c(a): the joint
        # gain's difference (its q0 x spread(0) cancels).
        w = (lambda x: fx(x)) if self.q0 is None else (lambda x: add(fx(x), self.q0))
        # With qx our side also weighs qx (c(b) - c(a)): qx x (ph1(b) -
        # ph1(a)), the cross cost's difference (today's price cancels).
        wh = w if self.qx is None else (lambda x: add(w(x), self.qx))
        side = lambda k, c, w: mul(k, add(sub(mul(w(b), c(fx(b))), mul(w(a), c(fx(a)))), k43))
        diff = sub(side(self.kp, lambda q: clamp1(self.rp(q)), w),
                   side(self.kh, lambda q: clamp1(self.rh(q)), wh))
        ship = fx(0) if self.ship_unit == fx(0) else mul(self.ship_unit, fx(round(b - a, 3)))
        return gt(diff, ship)

    def kink_gains(self):
        """The gain at each kink, -10,000,000 when the kink is below 10 or
        past the climb's limit. At a kink one side's ratio is exactly +1 or
        -1, so that side's price is K x 7/3 or K x 1/3 and its ratio is not
        computed: the partner leaves its ceiling at bp/2 - sp, our price
        leaves its floor at sh/2 - bh. Below 10 the kink used to be tried at
        10: decade 0's first point is 10 already, and higher decades never
        need it (check_price_model).

        The partner's kink is tested against the limit (2026-11-20): tested
        against the cap only, it was tried past our own price ceiling, where
        Best and the suggestions stop, and the card promised up to +96,967 a
        week where Best reached 394 (a tiny home market against a large
        shortage; 104 of 2,786 random shapes more than 1% above brute
        force). Our own kink needs only the cap test, 38 steps cheaper: it
        always sits 1.5 sh below the home ceiling."""
        out = []
        top = fx(round(FOUR_THIRDS + 1, 5))
        low = fx(round(FOUR_THIRDS - 1, 5))
        for x, past, at, home in ((self.kinks[0], self.lim,
                                   lambda x: sub(sub(mul(self.kp, top), self.ph1(x)), self.ship_unit),
                                   self.ph1),
                                  (self.kinks[1], self.cap,
                                   lambda x: sub(sub(self.pp1(x), mul(self.kh, low)), self.ship_unit),
                                   lambda x: mul(self.kh, low))):
            # With q0: (x + q0) x at(x) - q0 x (spread(0) - shipping), the
            # joint gain at the kink (at(x) is spread(x) - shipping).
            g = (mul(x, at(x)) if self.q0 is None else
                 sub(mul(add(x, self.q0), at(x)), mul(self.q0, sub(self.spread0, self.ship_unit))))
            # With qx: minus qx x (our price there - today's).
            if self.qx is not None:
                g = sub(g, mul(self.qx, sub(home(x), self.ph)))
            out.append(sel(f"Or({gt(x, past)}, {lt(x, fx(10))})", fx(-10000000), g))
        return out

    def half_up(self, lo):
        """Is the best grid point of the decade starting at lo in its upper
        half: the point after the middle is within the limit and gains more
        than the middle one. Then the upper half starts at a point known to
        be within the limit, so it needs no test either."""
        mid = self.points // 2
        a, b = self.grid(lo, mid), self.grid(lo, mid + 1)
        return f"And(Not({self.over_lim(b)}), {self.rises(a, b)})"

    def best_gain_leaf(self, lo, hi, half=None):
        """Max gain over one decade [lo, hi]: its grid points, the kinks and
        the climb's limit. Points past the limit (the home ceiling or the cap)
        do not count.

        Decade 0 starts at 10, which always counts. A higher decade is entered
        only when its second point is within the limit and gains more than its
        first (enter), so the first point can never be the best and the second
        needs no limit test.

        Not the cap: when the cap is within the home ceiling it IS the limit,
        and past the ceiling our price sits at K x 7/3 against the partner's
        K x 4/3 or less at the cap, a loss unless the partner's real price is
        1.75 times further off the rule than ours (seen: 24% at most).
        Not the 10-unit start outside decade 0 (port() compares it; the Best
        button and the suggestions do). check_price_model holds the figure to
        3% of brute force.

        half: None for the whole decade (the live fallback chain), "a" for
        its lower half (points up to the middle one), "b" for its upper half
        (from the point after the middle). The goods cards pick the half
        first (half_up), so each runs half the grid."""
        first = 0 if lo == 10 else 1
        mid = self.points // 2
        idx = {None: range(first, self.points + 1), "a": range(first, mid + 1),
               "b": range(mid + 1, self.points + 1)}[half]
        cands = []
        for i in idx:
            g = self.gain(fx(self.grid(lo, i)))
            # The first point of each range is known to be within the limit.
            cands.append(g if i == idx[0] else sel(self.over_lim(self.grid(lo, i)), fx(-10000000), g))
        cands += self.kink_gains()
        cands.append(self.gain(self.lim))
        best = cands[0]
        for c in cands[1:]:
            best = mx(best, c)
        return best

    def enter(self, lo):
        """Does the search go on into the decade starting at lo: its second
        point is within the climb's limit and gains more than its first (the
        sign of the marginal gain at lo until 2026-11-20, twice the steps)."""
        a, b = self.grid(lo, 0), self.grid(lo, 1)
        return f"And(Not({self.over_lim(b)}), {self.rises(a, b)})"

    def chain(self):
        """Nested containers, one per decade: decade d is entered only when
        the gain still rises at its start (enter); the deepest one entered
        shows its whole-decade leaf. The live fallback when no stored figure
        exists: computed every frame, so it is kept to the simplest form."""
        enter = self.enter
        out = ""
        for d in reversed(range(CHAIN_DECADES)):
            lo, hi = 10 * 10 ** d, 10 * 10 ** (d + 1)
            leaf_vis = "" if d == CHAIN_DECADES - 1 else f'\n\tvisible = "[Not({enter(hi)})]"'
            leaf = ("textbox = {" + leaf_vis + "\n\tautoresize = yes\n\talign = nobaseline\n"
                    "\tusing = fontsize_small\n\talwaystransparent = yes\n"
                    f'\traw_text = "@money![{self.best_gain_leaf(lo, hi)}|D+=]"\n}}')
            body = leaf + ("\n" + out if out else "")
            vis = "" if d == 0 else f'\tvisible = "[{enter(lo)}]"\n'
            out = "container = {\n" + vis + "\t" + body.replace("\n", "\n\t") + "\n}"
        return out

    def lazy_pick(self, tag):
        """Name of the state that computes the decade the optimum is in,
        picked the way chain() nests its containers: decade d when the
        gain still rises at the start of every decade up to d and not at the
        next one (enter). One expression, every test evaluated: the goods
        cards use lazy_widgets() instead, one test per step; this stays as
        the reference tools/check_price_model.py compares with."""
        enter = self.enter
        name = f"'st_{tag}{CHAIN_DECADES - 1}'"
        for d in reversed(range(CHAIN_DECADES - 1)):
            name = f"Select_CString({enter(10 * 10 ** (d + 1))}, {name}, 'st_{tag}{d}')"
        return name

    def leaf_text(self, d, half=None):
        """Decade d's best gain as text, whole units: the GUI's one
        number-to-text route is FixedPointToInt + ToString_int32.
        FixedPointToInt rounds to the nearest unit, while the draft's own
        figure (|D format) drops the fraction: Denmark furniture read 160 on
        the card and 159 once picked, at 11 x (52.50 - 38.00) = 159.5
        (Damien, 2026-11-14). Subtracting 0.5 first rounds down instead, so
        both read the same; the cards only show positive gains."""
        lo = 10 * 10 ** d
        return f"ToString_int32(FixedPointToInt({sub(self.best_gain_leaf(lo, 10 * lo, half), fx(0.5))}))"

    def register(self, guard=None, reset=True):
        """onclick statements that leave the draft at the best quantity.
        reset=False climbs from wherever the quantity already is (the
        acceptance button: from the smallest fully-accepted quantity)."""
        q = "ArticleDraft.GetQuantity"
        g = (lambda c: f"And({guard}, {c})") if guard else (lambda c: c)
        out = []
        if reset:
            out.append(f"ArticleDraft.SetQuantity({sel(guard, fx(10), q) if guard else fx(10)})")
        for f in REGISTER_FACTORS:
            t = mx(add(q, fx(1)), mul(q, fx(round(f, 5))))
            ok = f"And(Not({gt(t, self.lim)}), {gt(self.marginal(t), fx(0))})"
            out.append(f"ArticleDraft.SetQuantity({sel(g(ok), t, q)})")
        # Where the climb stopped (home ceiling or cap), by gain.
        out.append(f"ArticleDraft.SetQuantity({sel(g(gt(self.gain(self.lim), self.gain(q))), self.lim, q)})")
        for kk in self.kinks:
            near = f"And({gt(kk, q)}, Not({gt(kk, mn(self.cap, add(mul(q, fx(1.2)), fx(2))))}))"
            if self.q_any is not None:
                # within the limit too, only when q0 > 0 (port() in
                # gen_st_recommender): q0 is an expression even when it reads
                # 0, and an ungated limit moved Best off the scan's quantity
                # for goods not sent (code review 2026-12-02: 692 -> 656).
                # q0 + qx since qx exists (stacked() in the mirror).
                near = f"And({near}, Or(Not({gt(self.q_any, fx(0))}), Not({gt(kk, self.lim)})))"
            ok = f"And({near}, {gt(self.gain(kk), self.gain(q))})"
            out.append(f"ArticleDraft.SetQuantity({sel(g(ok), kk, q)})")
        # A good already sent: each kink within the limit, wherever it lies
        # (port() in gen_st_recommender: the joint gain can peak at a kink),
        # floored at 10 as port() does.
        if self.q_any is not None:
            for kk in self.kinks:
                k10 = mx(kk, fx(10))
                ok = (f"And(And({gt(self.q_any, fx(0))}, Not({gt(k10, self.lim)})), "
                      f"{gt(self.gain(k10), self.gain(q))})")
                out.append(f"ArticleDraft.SetQuantity({sel(g(ok), k10, q)})")
        # One more unit if it pays: whole-unit rounding left tobacco at 19
        # where 20 earned a little more (run 11).
        up = add(q, fx(1))
        ok = f"And(Not({gt(up, self.cap)}), {gt(self.gain(up), self.gain(q))})"
        out.append(f"ArticleDraft.SetQuantity({sel(g(ok), up, q)})")
        # The cap, then the 10-unit start, by gain (port() in the mirror).
        out.append(f"ArticleDraft.SetQuantity({sel(g(gt(self.gain(self.cap), self.gain(q))), self.cap, q)})")
        out.append(f"ArticleDraft.SetQuantity({sel(g(gt(self.gain(fx(10)), self.gain(q))), fx(10), q)})")
        return out

    def past_cap(self, guard=None):
        """Best may go past shortage + 10 while the partner's net acceptance
        of this good stays positive (Damien, run 12: tea at 104 is +9 from
        quantity, -3 "too high", still +5). Runs after register(): if the
        profit was still rising at the cap, climb on in powers of two, and
        step back from any quantity the game's own acceptance figure puts at
        0 or below. A step back is allowed only above the cap, so a good the
        AI never wanted (acceptance <= 0 at the cap) stays where it was."""
        q = "ArticleDraft.GetQuantity"
        acc = "ArticleDraft.GetAcceptance(TreatyDraft.GetRightCountry.Self)"
        g = (lambda c: f"And({guard}, {c})") if guard else (lambda c: c)
        above = gt(q, add(self.cap, fx(0.5)))
        out = []
        # Not past our own price ceiling either (the climb's limit, see
        # home_ceiling in the mirror), unless that ceiling is at 10 or below.
        in_range = lambda up: f"Or(Not({gt(self.hc, fx(10))}), Not({gt(up, self.hc)}))"
        for e in range(ACCEPT_STEPS - 1, -1, -1):
            d = fx(2 ** e)
            up = add(q, d)
            # A step needs the slope at its far end still positive (so it
            # stays before the peak) AND to earn more: past a sharp peak (a
            # kink) the slope can turn positive again, and Best went from
            # 1,224 to 3,856 earning 5,727 where 1,324 earned 83,274
            # (check_price_model section 5, 2026-12-02; 3 of 172 plain shapes
            # more than 2% short with the AI accepting past the cap). The
            # gain test alone was worse, 13 of 172: it steps over the peak.
            ok = f"And(And({in_range(up)}, {gt(self.marginal(up), fx(0))}), {gt(self.gain(up), self.gain(q))})"
            out.append(f"ArticleDraft.SetQuantity({sel(g(ok), up, q)})")
            out.append(f"ArticleDraft.SetQuantity({sel(g(f'And(Not(GreaterThan_int32({acc}, {chr(39)}(int32)0{chr(39)})), {above})'), sub(q, d), q)})")
        # One more unit if it pays, as register() ends: the climb stops once
        # the slope one step ahead turns negative, so a peak at 13.75 ended
        # at 13 (262) where 14 earned 270 (check_price_model, 2026-12-02).
        # Then back again if the AI refuses that unit.
        up = add(q, fx(1))
        ok = f"And({in_range(up)}, {gt(self.gain(up), self.gain(q))})"
        out.append(f"ArticleDraft.SetQuantity({sel(g(ok), up, q)})")
        out.append(f"ArticleDraft.SetQuantity({sel(g(f'And(Not(GreaterThan_int32({acc}, {chr(39)}(int32)0{chr(39)})), {above})'), sub(q, fx(1)), q)})")
        return out

    def accept_search(self, reach=None):
        """onclick statements for the thumbs-up when the PLAYER sends: the
        smallest quantity that still gets the AI's full acceptance, then the
        profit climb from there (so a profitable good ends at the larger of
        that and Best).

        Why a search: the AI's quantity score (13_goods_transfer.txt,
        receiver block) is min(q, shortage + 10) x import value / 2 /
        consumption, capped at min(import value / 2, 10), so it stops rising
        well before the shortage + 10 that vanilla's range ends at (run 11:
        tools gave +12 at 300 and at 2,330, for -2.45K vs -37K a week). The
        import value is engine-only, so the cap point cannot be computed;
        the game's own acceptance figure is read instead.

        How, without variables: start at shortage + 10 (full acceptance A),
        then walk down in powers of two, keeping a step while acceptance
        stays at A. A is not stored anywhere, so there is one copy of the
        walk per possible A (1..ACCEPT_KMAX), each moving only while the
        acceptance equals its own A. A copy for a higher A, run before any
        step, must not undo a step that never happened: its "step back" is
        allowed only once the quantity has left shortage + 10.

        reach: the PARTNER sends (home = its market). The same walk from the
        top of ITS range, and no profit climb: goods we receive cost our
        treasury nothing. reach is that top as a script value, 0.3 x
        market_goods_delta + 10, at least 10: the orders, which the GUI could
        read, are another number and started 13 of 240 simulated walks in the
        wrong place (tools/check_st_happy.py, 2026-12-10)."""
        q = "ArticleDraft.GetQuantity"
        acc = "ArticleDraft.GetAcceptance(TreatyDraft.GetRightCountry.Self)"
        # The button carries datacontext = the partner's market, so these
        # 612 statements can use the short names (the file is ~40% smaller).
        g = "ArticleDraft.GetGoods.WithMarketContext(Market.Self)"
        shortage = sub(f"{g}.GetMarketBuyOrders", f"{g}.GetMarketSellOrders")
        top = self.cap
        # "Has left shortage + 10": q < cap - 0.999, written without the
        # cap's Max(10, ...) (when the cap is 10 no step can move anyway).
        # 0.999, not less: if the game keeps whole units, the start is
        # floor(cap), up to 0.999 below cap, and must still read as "not
        # moved" (simulated: 0.9 sent 14 of 150 cases to 65,000+ units).
        moved = lt(add(q, fx(-9.001)), shortage)
        if reach:
            top, moved = reach, lt(add(q, fx(0.999)), reach)
        out = [f"ArticleDraft.SetQuantity({top})"]
        for k in range(ACCEPT_KMAX, 0, -1):
            for e in range(ACCEPT_STEPS - 1, -1, -1):
                d = fx(2 ** e)
                down = sub(q, d)
                out.append(f"ArticleDraft.SetQuantity({sel(f'And(EqualTo_int32({acc}, {chr(39)}(int32){k}{chr(39)}), {gt(down, fx(9.9))})', down, q)})")
                out.append(f"ArticleDraft.SetQuantity({sel(f'And(LessThan_int32({acc}, {chr(39)}(int32){k}{chr(39)}), {moved})', add(q, d), q)})")
        return out if reach else out + self.register(reset=False)

    def ph1(self, q):
        """Our first-week price after q units (the price model)."""
        return mul(self.kh, add(clamp1(self.rh(q)), fx(FOUR_THIRDS)))

    def pp1(self, q):
        """The partner's first-week price after q units (the price model)."""
        return mul(self.kp, add(clamp1(self.rp(q)), fx(FOUR_THIRDS)))

    def margin(self, q):
        return mul(q, sub(self.pp1(q), self.ph1(q)))

    def gain_short(self, q):
        """First-week gain on a short route (exact price rule)."""
        return sub(self.margin(q), mul(q, self.ship_unit))



def q0_expr(goods):
    """What the player already sends the draft's partner of `goods`, summed
    over every treaty (st_draft_q0, gen_st_recommender.script_values): a
    script value through GuiScope with real scopes and no .End, confirmed by
    the --probe-q0 run (2026-12-02: 153 against the scan's 153; docs/engine-
    notes.md, "The GUI cannot pass a number to a script value").

    The same in a renegotiation draft, for the cards and the pick: a good
    picked there is a NEW article, and the amended treaty's own transfer
    keeps running beside it, so it stacks on everything already sent. The
    draft's existing rows are another matter: their article REPLACES what
    the amended treaty sends, so a renegotiation shows them through DR
    (base = qa_expr). 0.17 read 0 here in a renegotiation, which showed the
    old figure (the 0.17 run: +669 for a 153 that earns about 1,698)."""
    return (f"GuiScope.SetRoot(ArticleDraft.GetSecondOrTarget.MakeScope)"
            f".AddScope('st_pg', {goods}.MakeScope).ScriptValue('st_draft_q0')")


def qa_expr(goods):
    """What the treaty being renegotiated already sends the draft's partner
    of `goods` (st_draft_qa): the amended treaty passed as a scope.
    TreatyDraft.GetAmendedTreaty is in the engine's function list but no
    vanilla file calls it, and on a draft that amends nothing it has no
    treaty to return, so this is only ever evaluated where the draft is a
    renegotiation: renegotiation-only widgets (visible containers), the
    buttons shown only then (a click). 2026-12-02, after the 0.17 run."""
    return (f"GuiScope.SetRoot(ArticleDraft.GetSecondOrTarget.MakeScope)"
            f".AddScope('st_pg', {goods}.MakeScope)"
            f".AddScope('st_pt', TreatyDraft.GetAmendedTreaty.MakeScope).ScriptValue('st_draft_qa')")


def qx_expr(goods, value="st_draft_qx"):
    """What the player sends of `goods` to countries OTHER than the draft's
    partner (st_draft_qx, gen_st_recommender.script_values): a new deal
    raises our price for those units too (2026-12-02, measured on Spain's
    archives: a median 22% of the figure shown). The player passed as a
    scope, whose treaties the value walks. value="st_draft_qsent": q0 + qx
    in one walk, for the goods cards' gate."""
    return (f"GuiScope.SetRoot(ArticleDraft.GetSecondOrTarget.MakeScope)"
            f".AddScope('st_pg', {goods}.MakeScope)"
            f".AddScope('st_pp', GetPlayer.MakeScope).ScriptValue('{value}')")


Q0_D = q0_expr("ArticleDraft.GetGoods")
Q0_C = q0_expr("Goods")
QX_D = qx_expr("ArticleDraft.GetGoods")
QX_C = qx_expr("Goods")
QANY_C = qx_expr("Goods", "st_draft_qsent")
D = Market("ArticleDraft.GetGoods", q0=Q0_D, qx=QX_D)
C = Market("Goods")
D_Q = "ArticleDraft.GetQuantity"
D_PH1, D_PP1 = D.ph1(D_Q), D.pp1(D_Q)
D_MARGIN = D.margin(D_Q)
# What this draft changes on the units already sent (0 when none): the
# joint gain minus the draft's own.
D_STACK = mul(Q0_D, sub(D.spread(D_Q), D.spread0))
D_HAS_Q0 = gt(Q0_D, fx(0))
C_HAS_Q0 = gt(Q0_C, fx(0))
# What this draft changes on the units sent to other partners (0 when none),
# shown as a change, so negative: minus the cost (Market.cross).
D_CROSS = sub(fx(0), D.cross(D_Q))
D_HAS_QX = gt(QX_D, fx(0))
C_HAS_QX = gt(QX_C, fx(0))
D_TQ = D.tq
D_SHIP_LO = mul(div(D_Q, D_TQ), MMP)
D_SHIP_HI = mul(D_SHIP_LO, fx(ROUTE_HI))
D_SHIP_MID = mul(D_SHIP_LO, sel(D_FAR, fx(ROUTE_FAR), fx(ROUTE_NEAR)))
D_NET_LO = sub(D_MARGIN, D_SHIP_HI)
D_NET_HI = sub(D_MARGIN, D_SHIP_LO)
D_NET_MID = add(add(sub(D_MARGIN, D_SHIP_MID), D_STACK), D_CROSS)
D_NET_LAND = add(add(D_MARGIN, D_STACK), D_CROSS)
# A renegotiation draft (2026-12-02, after the 0.17 run): the article's
# quantity replaces what the amended treaty already sends (QA, the market's
# base), so the net is what the article earns at that quantity, priced from
# today's orders minus QA; other treaties' transfers of the good stay q0
# (Q0R). Shown only in a renegotiation (TreatyDraft.IsRenegotiation), and
# the normal lines only outside one: qa_expr says why.
QA_D = qa_expr("ArticleDraft.GetGoods")
QA_HAS = gt(QA_D, fx(0))
Q0R_D = sub(Q0_D, QA_D)
DR = Market("ArticleDraft.GetGoods", q0=Q0R_D, base=QA_D, qx=QX_D)
R_PH1, R_PP1 = DR.ph1(D_Q), DR.pp1(D_Q)
R_MARGIN = DR.margin(D_Q)
R_STACK = mul(Q0R_D, sub(DR.spread(D_Q), DR.spread0))
R_HAS_Q0 = gt(Q0R_D, fx(0))
R_CROSS = sub(fx(0), DR.cross(D_Q))
R_NET_MID = add(add(sub(R_MARGIN, D_SHIP_MID), R_STACK), R_CROSS)
R_NET_LAND = add(add(R_MARGIN, R_STACK), R_CROSS)
RENEG = "TreatyDraft.IsRenegotiation"
D_QAI = D.q_ai
D_QMAX_SEND, D_QACC_SEND = D.q_max_send, D.q_accept_send
# Profitable at its own best quantity, not merely on the first unit (the
# floor of 10 units can turn a positive first-unit margin into a loss).
# With a good already sent the full test (Market.pays10: the limit, the cap,
# the kinks) is 933 calls, too many for a binding that runs every frame, so
# such a draft just never shows the "no quantity pays" hint; the net under
# the quantity still shows a loss (2026-12-02).
# Hidden in a renegotiation too: its own test would read QA every frame.
D_PAYS = f"Or(Or({D.pays10_only}, {gt(QX_D, fx(0))}), Or({D_HAS_Q0}, {RENEG}))"
D_SHOW = "And(ArticleDraft.HasType('goods_transfer'), Country.IsLocalPlayer)"
# Same tests without relying on the widget's Country context (the goods
# popup), and only once a good is picked (run 11: the row showed "Net -80.1"
# and the buttons beside "Select a Good").
D_MINE_SRC = ("And(And(ArticleDraft.HasType('goods_transfer'), ArticleDraft.HasInputValue('goods')), "
              "ArticleDraft.GetFirstOrSource.IsLocalPlayer)")
D_MINE_TGT = ("And(And(ArticleDraft.HasType('goods_transfer'), ArticleDraft.HasInputValue('goods')), "
              "ArticleDraft.GetSecondOrTarget.IsLocalPlayer)")

C_MINE = "And(ArticleDraft.HasType('goods_transfer'), ArticleDraft.GetFirstOrSource.IsLocalPlayer)"
# Only goods that gain at their own best quantity (run 7: dye showed -0.76,
# because the first unit paid but the floor of 10 units did not).
C_SHOW = f"And({C_MINE}, {C.pays10})"
# The chain is only ever shown for a good the PLAYER sends, inside a type
# whose datacontext is the partner's market: shorter names, ~12% smaller.
CHAIN_CTX = dict(home="GetPlayer.GetMarket.Self", partner="Market.Self")
C_CHAIN = Market("Goods", **CHAIN_CTX).chain()

# Goods cards: each card's figure is computed once, when the card is
# created, and stored as text; the card only reads it. FPS run 2026-10-16
# (Portugal to Spain, goods list open, paused): 6 fps computing every frame,
# 73 reading the stored figure, 77 with no figure at all.
C_SHOW_LAND = f"And({C_MINE}, {Market('Goods', adj=True).pays10})"
C_SHOW_SEA = f"And({C_MINE}, {Market('Goods', adj=False, far=False).pays10})"
C_SHOW_FAR = f"And({C_MINE}, {Market('Goods', adj=False, far=True).pays10})"
ONCE_KEY = "Concatenate4('st_g_', ArticleDraft.GetSecondOrTarget.GetIDString, '_', Goods.GetKey)"
ONCE_SHOWN = f"And(GetVariableSystem.Exists({ONCE_KEY}), Not(GetVariableSystem.HasValue({ONCE_KEY}, 'n')))"
ONCE_MISSING = f"Not(GetVariableSystem.Exists({ONCE_KEY}))"
ONCE_TEXT = f"@money!#P +[GetVariableSystem.Get({ONCE_KEY})]#!"
# The computation is a chain of animation states, each doing only what the
# step before picked: 1. on creation, does it pay, and land or sea (a good
# that does not pay stops here); 2. which decade; 3. that decade's figure,
# with no border test inside. Vanilla's pattern: an item's trigger_on_create
# state calling FindChild(...).TriggerAnimation(...) (gui/achievements/popup.gui).
#
# Split further 2026-11-19 (the price model made each test dearer): a
# Select_CString evaluates every argument, so step 1 used to run all three
# routes' "does it pay" tests and the decade pick all four decade tests.
# Now step 1 picks only the route (the two border tests), the route's state
# runs its one "does it pay" test, and each decade's state runs one decade
# test (lazy_widgets). Measured statically in the commit that did this.
#
# Cheaper again 2026-11-20 (the ~0.3 s stall on opening the list): the
# player-sends test comes before the two border tests, a card whose first
# unit already loses stops before the 10-unit test (edge), the decade tests
# compare two gains (Market.enter), and a decade's figure runs half its grid
# (Market.half_up). tools/st_card_cost.py counts each path.
LAZY_STEP1 = f"PdxGuiWidget.FindChild('st_mine').TriggerAnimation(Select_CString({C_MINE}, 'st_go', 'st_none'))"
# The route (land, near sea, far sea) is the same for every card of one
# partner: the first card to get there runs the two border tests (IsValid,
# about 45 steps each by the 2026-10-16 fit) and stores the answer as l, f or
# s under this key; the others read it. Keyed by partner and day, so a border
# that changes is picked up the next day at the latest.
ROUTE_KEY = ("Concatenate4('st_rt_', ArticleDraft.GetSecondOrTarget.GetIDString, '_', "
             "TimeKeeper.GetCurrentDate.GetString)")
# A good the player already sends this partner (2026-12-02) takes its own
# route: st_wcq / st_wxq, then the joint gain (Market q0), one chain for land
# and both seas (tag k in LAZY_MARKETS). Every other card the player sends
# pays one st_draft_q0 read here and runs the chain it always ran; a card the
# player receives stopped at st_mine and pays nothing.
LAZY_GO = (f"PdxGuiWidget.FindChild('st_way').TriggerAnimation(Select_CString({gt(QANY_C, fx(0))}, "
           f"Select_CString(GetVariableSystem.Exists({ROUTE_KEY}), 'st_wcq', 'st_wxq'), "
           f"Select_CString(GetVariableSystem.Exists({ROUTE_KEY}), 'st_wc', 'st_wx')))")
LAZY_WAY_Q = "PdxGuiWidget.FindChild('st_route').TriggerAnimation('st_rk')"
LAZY_WAY_SET = (f"GetVariableSystem.Set({ROUTE_KEY}, Select_CString({D_ADJ}, 'l', "
                f"Select_CString({D_FAR}, 'f', 's')))")
LAZY_WAY = (f"PdxGuiWidget.FindChild('st_route').TriggerAnimation(Select_CString("
            f"GetVariableSystem.HasValue({ROUTE_KEY}, 'l'), 'st_rl', Select_CString("
            f"GetVariableSystem.HasValue({ROUTE_KEY}, 'f'), 'st_rf', 'st_rs')))")
# The chain's outer widget carries datacontext = the partner's market (it adds
# to the card's Goods context), so its formulas use the short names, as the
# live fallback chain does (CHAIN_CTX): about 17% fewer steps. The player is
# the sender in every branch (C_MINE in the route test), so the home market
# is GetPlayer's.
LAZY_MARKETS = (("l", Market("Goods", adj=True, **CHAIN_CTX)),
                ("s", Market("Goods", adj=False, far=False, **CHAIN_CTX)),
                ("f", Market("Goods", adj=False, far=True, **CHAIN_CTX)),
                # k: a good already sent, the route read from the stored l/f/s
                # (GUI variable reads, no border test inside).
                ("k", Market("Goods", adj=f"GetVariableSystem.HasValue({ROUTE_KEY}, 'l')",
                             far=f"GetVariableSystem.HasValue({ROUTE_KEY}, 'f')", q0=Q0_C, qx=QX_C,
                             **CHAIN_CTX)))
# The first unit's margin after shipping (Market.edge): the margin per unit
# only falls as quantity grows, so a card at or below 0 here cannot pay at 10
# units either, and skips the 10-unit test (139 steps against 22).
LAZY_EDGE = {tag: gt(m.edge, fx(0)) for tag, m in LAZY_MARKETS}
LAZY_ROUTE = {tag: m.pays10 for tag, m in LAZY_MARKETS}
LAZY_CONTEXT = "ArticleDraft.GetSecondOrTarget.GetMarket"
# Fallback, no stored figure (no hook ran): computed live every frame, one
# border test per card picking the land or sea chain.
C_CHAIN_LAND = Market("Goods", adj=True, **CHAIN_CTX).chain()
C_CHAIN_SEA = Market("Goods", adj=False, far=False, **CHAIN_CTX).chain()
C_CHAIN_FAR = Market("Goods", adj=False, far=True, **CHAIN_CTX).chain()

# Picking a good lands where Best would (Damien: the default IS Best),
# including past the cap while acceptance stays positive.
CP = Market("Goods", q0=Q0_C, qx=QX_C)
C_PICK_ONCLICKS = "\n".join(f'onclick = "[{s}]"' for s in CP.register(C_MINE) + CP.past_cap(C_MINE))
# Best and thumbs-up only show when the player sends, and both buttons carry
# datacontext = the partner's market: short names again.
DB = Market("ArticleDraft.GetGoods", home="GetPlayer.GetMarket.Self", partner="Market.Self", q0=Q0_D, qx=QX_D)
D_BEST_ONCLICKS = "\n".join(f'onclick = "[{s}]"' for s in DB.register() + DB.past_cap())
D_ACCEPT_ONCLICKS = "\n".join(f'onclick = "[{s}]"' for s in DB.accept_search())
# The same two buttons for a renegotiation draft, shown only then.
DBR = Market("ArticleDraft.GetGoods", home="GetPlayer.GetMarket.Self", partner="Market.Self",
             q0=Q0R_D, base=QA_D, qx=QX_D)
# Best always lands on a quantity the AI accepts, in a renegotiation too
# (Damien, 2026-12-02): the AI scores a renegotiated quantity on today's
# orders, which already hold it, so Best can land well below what the treaty
# sends (the run: tobacco accepted to about 74, 153 scored -23). The lower
# figure says not to renegotiate that deal. A "keep today's quantity" step
# was tried and dropped the same day.
D_BEST_ONCLICKS_R = "\n".join(f'onclick = "[{s}]"' for s in DBR.register() + DBR.past_cap())
D_ACCEPT_ONCLICKS_R = "\n".join(f'onclick = "[{s}]"' for s in DBR.accept_search())

# --- Happiness: the most acceptance a good can buy (2026-12-10, Damien) ------
# One figure per card, on both lists, in place of vanilla's thumb, which
# scores the good at a quantity the engine picks (coffee to Austria: -45 at
# 347, a thumbs-down on a good the partner accepts at 60). The figure and its
# quantity are script values (tools/st_happy.py says why they are a formula
# and not the thumbs-up button's search). Computed once when the card is
# created, stored as text, like the money figure.
WAR = "PdxGuiWidget.HasContext('WarGoalDraft')"
C_THEIRS = (f"And(And(ArticleDraft.HasType('goods_transfer'), Not({WAR})), "
            "Not(ArticleDraft.GetFirstOrSource.IsLocalPlayer))")


def happy(value, goods, player_sends):
    """st_happy_pts / st_happy_q for `goods`. player_sends: which side the
    partner is on, settled by the caller (one state or button per side)."""
    partner = "ArticleDraft.GetSecondOrTarget" if player_sends else "ArticleDraft.GetFirstOrSource"
    sender = "GetPlayer" if player_sends else partner
    return (f"GuiScope.SetRoot({partner}.MakeScope).AddScope('st_pg', {goods}.MakeScope)"
            f".AddScope('st_pp', GetPlayer.MakeScope).AddScope('st_hc', {partner}.MakeScope)"
            f".AddScope('st_hs', {sender}.MakeScope).ScriptValue('{value}')")


HAPPY_Q_SEND, HAPPY_Q_RECV = happy("st_happy_q", "Goods", True), happy("st_happy_q", "Goods", False)
HAPPY_PTS_RECV = happy("st_happy_pts", "Goods", False)
HAPPY_Q_DRAFT_RECV = happy("st_happy_q", "ArticleDraft.GetGoods", False)
# Goods we receive: Max, and the goods panel's rows (the same quantity).
HAPPY_ROW_RECV = happy("st_happy_row", "Goods", False)
D_QMAX_RECV = happy("st_happy_row", "ArticleDraft.GetGoods", False)
# One GUI variable per card: the points as text, "-1" for anything negative.
# The thumb is told from the text, so the figure is computed once (it was
# three times until 2026-12-10, and the list opened slower). Keyed by both
# countries, so a list for another partner or direction can never show it.
_HAPPY_ID = ("Concatenate4(ArticleDraft.GetFirstOrSource.GetIDString, '_', "
             "ArticleDraft.GetSecondOrTarget.GetIDString, Goods.GetKey)")
HAPPY_KEY = f"Concatenate('st_ht_', {_HAPPY_ID})"
HAPPY_HAS = f"And(ArticleDraft.HasType('goods_transfer'), GetVariableSystem.Exists({HAPPY_KEY}))"
HAPPY_DOWN, HAPPY_MEH = (f"GetVariableSystem.HasValue({HAPPY_KEY}, '{v}')" for v in ("-1", "0"))
HAPPY_UP = f"Not(Or({HAPPY_DOWN}, {HAPPY_MEH}))"     # read under HAPPY_HAS only
HAPPY_SHOW = f"And(Not({WAR}), TreatyDraft.GetRightCountry.IsAI)"
HAPPY_TEXT = f"#P +[GetVariableSystem.Get({HAPPY_KEY})]#!"
HAPPY_GO = (f"PdxGuiWidget.FindChild('st_happy').TriggerAnimation(Select_CString({C_MINE}, 'st_ho', "
            f"Select_CString({C_THEIRS}, 'st_hi', 'st_none')))")


def happy_widget():
    """The card's happiness step: one state per direction, one read each."""
    def state(name, sends):
        v = happy("st_happy_pts", "Goods", sends)
        return (f"state = {{\n\tname = {name}\n"
                f"\ton_start = \"[GetVariableSystem.Set({HAPPY_KEY}, ToString_int32(FixedPointToInt({v})))]\"\n}}\n")
    return ("widget = {\n\tname = \"st_happy\"\n\tsize = { 0 0 }\n"
            "state = {\n\tname = st_none\n}\n" + state("st_ho", True) + state("st_hi", False) + "}")


# A good the partner sends: picking it starts at the quantity the card's
# figure is for, when there is one to be had; otherwise vanilla's.
C_PICK_RECV = (f"ArticleDraft.SetQuantity({sel(f'And({C_THEIRS}, {gt(HAPPY_PTS_RECV, fx(0.5))})', HAPPY_Q_RECV, 'ArticleDraft.GetQuantity')})")


def happy_log(where, goods, sends, when=None):
    """Dev check, run on a click: does the game's own acceptance of the draft
    read what the card says? Writes ST_HAPPY|<where>_OK or _OFF to debug.log
    (st_rec_sgui.txt). TEMPORARY: once a run has confirmed the figures, take
    out happy_log's call sites and the st_happy_*_sgui before any release;
    package_release would strip the lines but ship the calls. `when`: cases that
    can be compared at all. The GUI cannot hand script a number, so it picks
    which scripted GUI to run."""
    pts = happy("st_happy_pts", goods, sends)
    acc = "ArticleDraft.GetAcceptance(TreatyDraft.GetRightCountry.Self)"
    partner = "ArticleDraft.GetSecondOrTarget" if sends else "ArticleDraft.GetFirstOrSource"
    sender = "GetPlayer" if sends else partner
    comparable = gt(pts, fx(0.5))
    if when:
        comparable = f"And({when}, {comparable})"
    which = (f"Select_CString({comparable}, Select_CString(EqualTo_int32({acc}, FixedPointToInt({pts})), "
             f"'st_happy_{where}_ok_sgui', 'st_happy_{where}_off_sgui'), 'st_happy_skip_sgui')")
    return (f"GetScriptedGui({which}).Execute(GuiScope.SetRoot(GetPlayer.MakeScope).AddScope('st_pg', {goods}.MakeScope)"
            f".AddScope('st_pp', GetPlayer.MakeScope).AddScope('st_hc', {partner}.MakeScope)"
            f".AddScope('st_hs', {sender}.MakeScope).End)")


C_PICK_LOG = happy_log("card", "Goods", False, C_THEIRS)
HAPPY_ROW_LOG = ("GetScriptedGui('st_happy_row_sgui').Execute(GuiScope.SetRoot(GetPlayer.MakeScope)"
                 ".AddScope('st_pg', Goods.MakeScope).AddScope('st_pp', GetPlayer.MakeScope)"
                 ".AddScope('st_hc', ArticleDraft.GetFirstOrSource.MakeScope)"
                 ".AddScope('st_hs', ArticleDraft.GetFirstOrSource.MakeScope).End)")
D_ACCEPT_ONCLICKS += f'\nonclick = "[{happy_log("btn", "ArticleDraft.GetGoods", True)}]"'
# The thumbs-up for goods the partner sends: the export button's own search,
# on the other side's range (2026-12-10; it used to jump to the top of that
# range). It reads the game's live acceptance, so it lands right even where a
# card's formula would not, and pressing it after picking a card checks one
# against the other. The button carries datacontext = the partner's market.
D_ACCEPT_RECV_ONCLICKS = "\n".join(f'onclick = "[{s}]"' for s in Market(
    "ArticleDraft.GetGoods", home="Market.Self", partner="GetPlayer.GetMarket.Self").accept_search(
        reach=happy("st_happy_reach", "ArticleDraft.GetGoods", False))
    + [happy_log("btn", "ArticleDraft.GetGoods", False, f"Not({RENEG})")])

# Draft header: does the partner's market border ours? (Context: Country is
# one side of the header, TreatyDraft present.)
H_ADJ = ("GetScriptedGui('st_markets_adjacent_sgui').IsValid(GuiScope.SetRoot("
         "Country.MakeScope).AddScope('st_other', "
         "TreatyDraft.GetOtherCountry(Country.Self).MakeScope).End)")
H_SHOW = f"And(And(PdxGuiWidget.HasContext('TreatyDraft'), Not(Country.IsLocalPlayer)), {H_ADJ})"

TOKENS = {k: v for k, v in globals().items() if k.isupper() and isinstance(v, str)
          and k not in ("REPO",)}

GUI = r'''# GENERATED by tools/gen_smart_trade_gui.py. Edit the generator, not this file.
#
# Smart Treaties (id smart_trade). Any line tagged raw_text = "dev..." is an
# exploration probe; tools/package_release.py refuses to ship a file with one.
#
# Redefines five vanilla types from our own file. THE FILENAME IS
# LOAD-BEARING: `00_` sorts before the vanilla files below, and the engine
# keeps the first definition it reads (docs/engine-notes.md, "A partial .gui
# override works"; check_type_overrides_sort_first enforces it).
#   goods_transfer_article        vanilla gui/treaty_panel.gui:1213
#   total_influence_cost          vanilla gui/treaty_panel.gui:756
#   article_draft_influence_cost  vanilla gui/treaty_draft_panel.gui:884
#   outliner_compact_treaty_item  vanilla gui/outliner_pinnable_types.gui:366
#   article_input_goods_list      vanilla gui/right_click_menu.gui:10047,
#       copied verbatim from the installed game at generation time with one
#       insertion (the gain figure on each goods card), so a patch that
#       changes it makes the generator's --check fail until regenerated.
#
# Read-only: no effect is called anywhere. Numbers: the SENDING treasury buys
# at its own market price, sells at the partner's, and pays the lane's
# merchant marine at its own market price (docs/smart-trade-investigation.md).

# @constants are file-scoped: ours must equal vanilla's @entry_width
# (gui/outliner_pinnable_types.gui:1); check_st_entry_width_matches_vanilla.
@st_entry_width = 350

types smart_trade_types {
	type smart_trade_article_tooltip = RegularTooltip {
		blockoverride "tooltip_content" {
			flowcontainer = {
				direction = vertical
				minimumsize = { 380 -1 }

				custom_tooltip_textbox = { text = "ST_A_HEADER" }
				custom_tooltip_textbox = {
					visible = "[Not(@@A_MINE@@)]"
					text = "ST_A_PAID_BY"
				}
				flowcontainer = {
					direction = vertical
					visible = "[@@A_MINE@@]"
					custom_tooltip_textbox = { text = "ST_A_SALE" }
					custom_tooltip_textbox = { text = "ST_A_PURCHASE" }
					custom_tooltip_textbox = {
						visible = "[@@A_HAS_LANE@@]"
						text = "ST_A_SHIP"
					}
					custom_tooltip_textbox = {
						visible = "[Not(@@A_HAS_LANE@@)]"
						text = "ST_SHIP_NONE"
					}
					custom_tooltip_textbox = {
						visible = "[@@A_HAS_LANE@@]"
						text = "ST_A_NET_LANE"
					}
					custom_tooltip_textbox = {
						visible = "[Not(@@A_HAS_LANE@@)]"
						text = "ST_A_NET_LAND"
					}
					custom_tooltip_textbox = {
						visible = "[@@A_HAS_LANE@@]"
						text = "ST_A_MM_NOTE"
					}
				}
			}
		}
	}

	type smart_trade_treaty_tooltip = RegularTooltip {
		blockoverride "tooltip_content" {
			flowcontainer = {
				direction = vertical
				minimumsize = { 300 -1 }

				custom_tooltip_textbox = { text = "ST_T_HEADER" }
				custom_tooltip_textbox = {
					visible = "[@@T_HAS_LANE@@]"
					text = "ST_T_GOODS_LANE"
				}
				custom_tooltip_textbox = {
					visible = "[Not(@@T_HAS_LANE@@)]"
					text = "ST_T_GOODS_LAND"
				}
				custom_tooltip_textbox = { text = "ST_T_MONEY" }
			}
		}
	}

	type smart_trade_draft_tooltip = RegularTooltip {
		blockoverride "tooltip_content" {
			flowcontainer = {
				direction = vertical
				minimumsize = { 380 -1 }

				custom_tooltip_textbox = { text = "ST_D_HEADER" }
				# A renegotiation draft has its own lines (_R: the article
				# replaces what the amended treaty sends, gen_smart_trade_gui
				# DR); the normal ones are hidden then, and the _R ones
				# otherwise, so the amended treaty is never read for a draft
				# that amends nothing (qa_expr).
				custom_tooltip_textbox = {
					visible = "[Not(@@RENEG@@)]"
					text = "ST_D_MARGIN"
				}
				# Under a hidden ancestor, not its own visible: a hidden
				# ancestor's descendants are not evaluated (measured: the
				# cards' hidden live chain, 74 fps against 6 computed, the
				# 0.11 run of 2026-10-16), so the _R text never reads the
				# amended treaty outside a renegotiation.
				flowcontainer = {
					direction = vertical
					visible = "[@@RENEG@@]"
					custom_tooltip_textbox = {
						visible = "[@@QA_HAS@@]"
						text = "ST_D_RENEG_NOW_R"
					}
					custom_tooltip_textbox = { text = "ST_D_MARGIN_R" }
				}
				custom_tooltip_textbox = {
					visible = "[@@D_ADJ@@]"
					text = "ST_SHIP_NONE"
				}
				custom_tooltip_textbox = {
					visible = "[Not(@@D_ADJ@@)]"
					text = "ST_D_SHIP_SEA"
				}
				flowcontainer = {
					direction = vertical
					visible = "[Not(@@RENEG@@)]"
					custom_tooltip_textbox = {
						visible = "[@@D_HAS_Q0@@]"
						text = "ST_D_STACK"
					}
					custom_tooltip_textbox = {
						visible = "[@@D_HAS_QX@@]"
						text = "ST_D_CROSS"
					}
					custom_tooltip_textbox = {
						visible = "[@@D_ADJ@@]"
						text = "ST_D_NET_LAND"
					}
					custom_tooltip_textbox = {
						visible = "[Not(@@D_ADJ@@)]"
						text = "ST_D_NET_SEA"
					}
				}
				flowcontainer = {
					direction = vertical
					visible = "[@@RENEG@@]"
					custom_tooltip_textbox = {
						visible = "[@@R_HAS_Q0@@]"
						text = "ST_D_STACK_R"
					}
					custom_tooltip_textbox = {
						visible = "[@@D_HAS_QX@@]"
						text = "ST_D_CROSS_R"
					}
					custom_tooltip_textbox = {
						visible = "[@@D_ADJ@@]"
						text = "ST_D_NET_LAND_R"
					}
					custom_tooltip_textbox = {
						visible = "[Not(@@D_ADJ@@)]"
						text = "ST_D_NET_SEA_R"
					}
				}
				custom_tooltip_textbox = {
					visible = "[Not(@@D_PAYS@@)]"
					text = "ST_D_NO_PROFIT"
				}
				custom_tooltip_textbox = {
					visible = "[Not(@@D_ADJ@@)]"
					text = "ST_D_MM_NOTE"
				}
			}
		}
	}

	type smart_trade_card_tooltip = RegularTooltip {
		blockoverride "tooltip_content" {
			flowcontainer = {
				direction = vertical
				minimumsize = { 300 -1 }
				custom_tooltip_textbox = { text = "ST_C_TIP" }
				custom_tooltip_textbox = {
					visible = "[@@C_HAS_Q0@@]"
					text = "ST_C_STACK"
				}
				custom_tooltip_textbox = {
					visible = "[@@C_HAS_QX@@]"
					text = "ST_C_CROSS"
				}
			}
		}
	}
@@Q0_PROBE_TYPE@@
	# Best weekly gain for the good in the Goods context (see
	# Market.chain in the generator). Used on the goods cards, and with
	# datacontext = "[ArticleDraft.GetGoods]" for the good being drafted.
	# The Market context sits on an inner container so that an instance's
	# own datacontext (the Goods) adds to it instead of replacing it.
	type smart_trade_best_gain = container {
		# The border and continent tests once each, then a chain with neither
		# inside (it used to embed the border test in every step).
		container = {
			visible = "[@@D_ADJ@@]"
			smart_trade_best_gain_land = {}
		}
		container = {
			visible = "[Not(@@D_ADJ@@)]"
			container = {
				visible = "[@@D_FAR@@]"
				smart_trade_best_gain_far = {}
			}
			container = {
				visible = "[Not(@@D_FAR@@)]"
				smart_trade_best_gain_sea = {}
			}
		}
	}

	# The same for a goods card with no stored figure: no border test inside
	# (the card tests the border once and picks one of these).
	type smart_trade_best_gain_land = container {
		container = {
			datacontext = "[ArticleDraft.GetSecondOrTarget.GetMarket]"
			@@C_CHAIN_LAND@@
		}
	}

	type smart_trade_best_gain_sea = container {
		container = {
			datacontext = "[ArticleDraft.GetSecondOrTarget.GetMarket]"
			@@C_CHAIN_SEA@@
		}
	}

	type smart_trade_best_gain_far = container {
		container = {
			datacontext = "[ArticleDraft.GetSecondOrTarget.GetMarket]"
			@@C_CHAIN_FAR@@
		}
	}

	type smart_trade_best_tip = RegularTooltip {
		blockoverride "tooltip_content" {
			# Two lines, the figure alone after a label, so no language has
			# to wrap its sentence around a widget.
			flowcontainer = {
				direction = vertical
				custom_tooltip_textbox = { text = "ST_BEST_TIP" }
				flowcontainer = {
					spacing = 4
					custom_tooltip_textbox = { text = "ST_BEST_TIP_GAIN" }
					smart_trade_best_gain = { datacontext = "[ArticleDraft.GetGoods]" }
				}
			}
		}
	}

	# 58 wide (was 46) so translated labels fit: "Optimal", "Оптимум"
	# (check_st_button_labels_fit).
	type smart_trade_best_button = button {
		using = default_button
		size = { 58 20 }
		enabled = "[ArticleDraft.CanBeModified]"
		block "action" {
			@@D_BEST_ONCLICKS@@
		}
		block "tip" {
			tooltipwidget = { smart_trade_best_tip = {} }
		}

		flowcontainer = {
			parentanchor = center
			spacing = 2

			# The "acceptance" buttons show vanilla's own thumbs-up (the icon
			# the goods cards use for "AI likes this") instead of a word.
			icon = {
				block "thumb" {
					visible = no
				}
				parentanchor = vcenter
				size = { 16 16 }
				texture = "gfx/interface/icons/generic_icons/approval_icon.dds"
			}

			textbox = {
				parentanchor = vcenter
				autoresize = yes
				align = nobaseline
				using = fontsize_small
				block "label" {
					text = "ST_BTN_BEST"
				}
			}
		}
	}
}

types treaty_panel_types {
	# Vanilla body (gui/treaty_panel.gui:1213-1241) with the amount moved into
	# a vertical flow so the net can sit on its own line under it.
	type goods_transfer_article = widget {
		visible = "[Article.HasType('goods_transfer')]"
		size = { 145 40 }
		using = tooltip_ne

		tooltipwidget = {
			smart_trade_article_tooltip = {}
		}

		flowcontainer = {
			datacontext = "[Article.GetGoods]"
			parentanchor = vcenter
			spacing = 2

			icon = {
				parentanchor = vcenter
				size = { 30 30 }
				texture = "[Goods.GetTexture]"
			}

			flowcontainer = {
				direction = vertical
				parentanchor = vcenter

				textbox = {
					autoresize = yes
					align = nobaseline
					max_width = 110
					using = elide_fontsize_min
					text = "TREATY_SELECTED_ARTICLE_AMOUNT"

					block "text_format" {
						default_format = "#black"
					}
				}

				textbox = {
					visible = "[And(@@A_MINE@@, @@A_HAS_LANE@@)]"
					autoresize = yes
					align = nobaseline
					using = fontsize_small
					margin_top = 1
					text = "ST_ROW_A_LANE"
				}
				textbox = {
					visible = "[And(@@A_MINE@@, Not(@@A_HAS_LANE@@))]"
					autoresize = yes
					align = nobaseline
					using = fontsize_small
					margin_top = 1
					text = "ST_ROW_A_LAND"
				}
			}
		}
	}

	# Vanilla body (gui/treaty_panel.gui:756-807) with the influence chip put
	# in a vertical flow so the treaty's net sits under it on the signed-treaty
	# panel (Treaty context) instead of pushing into the header's middle box.
	type total_influence_cost = hbox {
		minimumsize = { 64 -1 }
		using = tooltip_ne
		tooltip = "TREATY_TOTAL_INFLUENCE_COST"

		block "expand_before" {}

		vbox = {
			hbox = {
				margin = { 0 2 }
				spacing = 2

				block "horizontal_margins" {
					margin_left = 2
					margin_right = 5
				}

				background = {
					using = entry_bg_simple_solid

					block "background_alpha" {
						alpha = 0.4
					}

					block "background_margin" {
						margin_left = 10
					}
				}

				### INFLUENCE ICON
				icon = {
					size = { 25 25 }
					texture = "gfx/interface/icons/topbar/influence_icon.dds"
				}

				### INFLUENCE COST
				textbox = {
					autoresize = yes
					align = nobaseline
					using = elide_fontsize_min
					max_width = 35

					block "text_minimumsize" {}

					block "influence_number" {
						raw_text = "#v [Treaty.GetCost(Country.Self)|0]#!"
					}
				}
			}

			### SMART TRADE: the treaty's net to the player
			textbox = {
				visible = "[And(And(PdxGuiWidget.HasContext('Treaty'), Country.IsLocalPlayer), @@T_SHOW_LANE@@)]"
				autoresize = yes
				align = nobaseline
				using = fontsize_small
				margin_top = 3
				text = "ST_ROW_T_LANE"
				tooltipwidget = { smart_trade_treaty_tooltip = {} }
			}
			textbox = {
				visible = "[And(And(PdxGuiWidget.HasContext('Treaty'), Country.IsLocalPlayer), @@T_SHOW_LAND@@)]"
				autoresize = yes
				align = nobaseline
				using = fontsize_small
				margin_top = 3
				text = "ST_ROW_T_LAND"
				tooltipwidget = { smart_trade_treaty_tooltip = {} }
			}

			### SMART TRADE, draft only: the partner's market borders ours
			textbox = {
				visible = "[@@H_SHOW@@]"
				autoresize = yes
				align = nobaseline
				using = fontsize_small
				margin_top = 3
				text = "ST_NO_SHIPPING"
				tooltip = "SMART_TRADE_OVERLAND_TT"
			}
		}

		block "expand_after" {
			expand = {}
		}
	}
}

types treaty_draft_panel_types {
	# Vanilla's cell (gui/treaty_draft_panel.gui:884-892) wrapped in a vbox so
	# the predicted net can sit under it. The cell's Country is the article's
	# maintenance payer, which for a goods transfer is the sender.
	type article_draft_influence_cost = vbox {
		layoutpolicy_horizontal = expanding

		article_influence_cost = {
			blockoverride "influence_cost_alpha" {
				alpha = "[TransparentIfZero(ArticleDraft.GetCostFor(Country.Self))]"
			}

			blockoverride "influence_cost_text" {
				raw_text = "#v [ArticleDraft.GetCostFor(Country.Self)|0]#!"
			}
		}

		textbox = {
			visible = "[And(And(@@D_SHOW@@, Not(@@RENEG@@)), @@D_ADJ@@)]"
			autoresize = yes
			align = right|nobaseline
			using = fontsize_small
			margin_bottom = 4
			text = "ST_ROW_D_LAND"
			tooltipwidget = { smart_trade_draft_tooltip = {} }
		}
		textbox = {
			visible = "[And(And(@@D_SHOW@@, Not(@@RENEG@@)), Not(@@D_ADJ@@))]"
			autoresize = yes
			align = right|nobaseline
			using = fontsize_small
			margin_bottom = 4
			text = "ST_ROW_D_SEA"
			tooltipwidget = { smart_trade_draft_tooltip = {} }
		}
		# A renegotiation's nets, under a hidden ancestor (see the draft
		# tooltip's ST_D_MARGIN_R for why).
		flowcontainer = {
			direction = vertical
			visible = "[And(@@D_SHOW@@, @@RENEG@@)]"
			textbox = {
				visible = "[@@D_ADJ@@]"
				autoresize = yes
				align = right|nobaseline
				using = fontsize_small
				margin_bottom = 4
				text = "ST_ROW_D_LAND_R"
				tooltipwidget = { smart_trade_draft_tooltip = {} }
			}
			textbox = {
				visible = "[Not(@@D_ADJ@@)]"
				autoresize = yes
				align = right|nobaseline
				using = fontsize_small
				margin_bottom = 4
				text = "ST_ROW_D_SEA_R"
				tooltipwidget = { smart_trade_draft_tooltip = {} }
			}
		}
	}
}

types pinnable_outliner_items {
	# Vanilla body (gui/outliner_pinnable_types.gui:1660-1671); added: the
	# estimated net of all treaties after the group's title, the same figure
	# as the treasury tooltip's (ST) line.
	type outliner_treaties = pinnable_outliner_group {
		datacontext = "[Outliner.AccessCategory('treaties')]"

		blockoverride "title_text" {
			raw_text = "[OutlinerEntry.GetTitle]  ~@money![@@P_NET@@|D+=]"
		}

		blockoverride "fixedgridbox_cell_size" {
			addcolumn = @st_entry_width
			addrow = 30
		}

		blockoverride "item" {
			treaty_outliner_item = {}
		}
	}

	# Vanilla body (gui/outliner_pinnable_types.gui:366); added: the treaty's
	# net to the player at the right, left of the time remaining. Names get a
	# narrower max width only on rows that show a net. 1.15's "binding period
	# on hold" badge is wider (45, ending at -65), so on those rows the net
	# sits at -70 instead of -52.
	type outliner_compact_treaty_item = flowcontainer {
		direction = vertical

		tooltipwidget = {
			FancyTooltip_Treaty = {}
		}

		# TREATY NAME & DURATION
		widget = {
			block "size" {
				size = { @st_entry_width 30 }
			}

			background = {
				using = fade_center_colored_black
			}

			### NAME
			flowcontainer = {
				position = { 5 0 }
				parentanchor = vcenter
				spacing = 5

				### LEFT COUNTRY FLAG
				tiny_flag_no_interact = {
					parentanchor = vcenter
					datacontext = "[Treaty.GetLeftCountry]"

					blockoverride "tooltip" {}
				}

				### RIGHT COUNTRY FLAG
				tiny_flag_no_interact = {
					parentanchor = vcenter
					datacontext = "[Treaty.GetRightCountry]"

					blockoverride "tooltip" {}
				}

				textbox = {
					visible = "[And(And(@@T_DAYS@@, Not(@@T_PENDING@@)), Not(@@T_ANY@@))]"
					parentanchor = vcenter
					autoresize = yes
					align = nobaseline
					using = elide_fontsize_min
					max_width = 230
					margin_left = 2
					text = "[Treaty.GetNameNoFormatting]"
				}
				textbox = {
					visible = "[And(And(@@T_DAYS@@, @@T_PENDING@@), Not(@@T_ANY@@))]"
					parentanchor = vcenter
					autoresize = yes
					align = nobaseline
					using = elide_fontsize_min
					max_width = 210
					margin_left = 2
					text = "[Treaty.GetNameNoFormatting]"
				}
				textbox = {
					visible = "[And(And(@@T_DAYS@@, Not(@@T_PENDING@@)), @@T_ANY@@)]"
					parentanchor = vcenter
					autoresize = yes
					align = nobaseline
					using = elide_fontsize_min
					max_width = 165
					margin_left = 2
					text = "[Treaty.GetNameNoFormatting]"
				}
				textbox = {
					visible = "[And(And(@@T_DAYS@@, @@T_PENDING@@), @@T_ANY@@)]"
					parentanchor = vcenter
					autoresize = yes
					align = nobaseline
					using = elide_fontsize_min
					max_width = 150
					margin_left = 2
					text = "[Treaty.GetNameNoFormatting]"
				}
				textbox = {
					visible = "[And(Not(@@T_DAYS@@), Not(@@T_ANY@@))]"
					parentanchor = vcenter
					autoresize = yes
					align = nobaseline
					using = elide_fontsize_min
					max_width = 260
					margin_left = 2
					text = "[Treaty.GetNameNoFormatting]"
				}
				textbox = {
					visible = "[And(Not(@@T_DAYS@@), @@T_ANY@@)]"
					parentanchor = vcenter
					autoresize = yes
					align = nobaseline
					using = elide_fontsize_min
					max_width = 165  # SMART TRADE: same as the row with days; the figure sits at -52 either way (195 ran into it: Vietnamese-Portuguese Treaty, Workshop shot)
					margin_left = 2
					text = "[Treaty.GetNameNoFormatting]"
				}
			}

			### SMART TRADE: net to the player, one column for every row, left of
			### the time remaining. Never further right: the pin star appears
			### there on hover (run 4, Damien's screenshot).
			textbox = {
				visible = "[And(And(@@T_DAYS@@, Not(@@T_PENDING@@)), @@T_SHOW_LANE@@)]"
				position = { -52 0 }
				parentanchor = right|vcenter
				autoresize = yes
				align = nobaseline
				using = fontsize_small
				raw_text = "@money![@@T_NET_LANE@@|D+=]"
				tooltipwidget = { smart_trade_treaty_tooltip = {} }
			}
			textbox = {
				visible = "[And(And(@@T_DAYS@@, Not(@@T_PENDING@@)), @@T_SHOW_LAND@@)]"
				position = { -52 0 }
				parentanchor = right|vcenter
				autoresize = yes
				align = nobaseline
				using = fontsize_small
				raw_text = "@money![@@T_NET_LAND@@|D+=]"
				tooltipwidget = { smart_trade_treaty_tooltip = {} }
			}
			textbox = {
				visible = "[And(And(@@T_DAYS@@, @@T_PENDING@@), @@T_SHOW_LANE@@)]"
				position = { -70 0 }
				parentanchor = right|vcenter
				autoresize = yes
				align = nobaseline
				using = fontsize_small
				raw_text = "@money![@@T_NET_LANE@@|D+=]"
				tooltipwidget = { smart_trade_treaty_tooltip = {} }
			}
			textbox = {
				visible = "[And(And(@@T_DAYS@@, @@T_PENDING@@), @@T_SHOW_LAND@@)]"
				position = { -70 0 }
				parentanchor = right|vcenter
				autoresize = yes
				align = nobaseline
				using = fontsize_small
				raw_text = "@money![@@T_NET_LAND@@|D+=]"
				tooltipwidget = { smart_trade_treaty_tooltip = {} }
			}
			textbox = {
				visible = "[And(Not(@@T_DAYS@@), @@T_SHOW_LANE@@)]"
				position = { -52 0 }
				parentanchor = right|vcenter
				autoresize = yes
				align = nobaseline
				using = fontsize_small
				raw_text = "@money![@@T_NET_LANE@@|D+=]"
				tooltipwidget = { smart_trade_treaty_tooltip = {} }
			}
			textbox = {
				visible = "[And(Not(@@T_DAYS@@), @@T_SHOW_LAND@@)]"
				position = { -52 0 }
				parentanchor = right|vcenter
				autoresize = yes
				align = nobaseline
				using = fontsize_small
				raw_text = "@money![@@T_NET_LAND@@|D+=]"
				tooltipwidget = { smart_trade_treaty_tooltip = {} }
			}

			textbox = {
				visible = "[And(@@T_DAYS@@, Not(@@T_PENDING@@))]"
				position = { -20 0 }
				align = nobaseline
				parentanchor = right|vcenter
				autoresize = yes
				using = elide_fontsize_min
				max_width = 25
				text = "[LabelingHelper.GetRemainingDuration(Treaty.GetBindingPeriodEndGameDate.Self, '_SHORT')]"
			}

			### BINDING PERIOD PENDING
			textbox = {
				visible = "[And(@@T_DAYS@@, @@T_PENDING@@)]"
				position = { -20 0 }
				align = nobaseline
				parentanchor = right|vcenter
				autoresize = yes
				using = elide_fontsize_min
				max_width = 45
				tooltip = "TREATY_BINDING_PERIOD_PENDING_TOOLTIP"
				text = "TREATY_BINDING_PERIOD_PENDING_OUTLINER"
			}
		}
	}
}
'''

# --- Localization: 11 languages from tools/smart_trade_i18n.py ---------------
# Two files per language:
#   localization/<lang>/smart_trade_l_<lang>.yml   every key the mod defines
#   localization/replace/<lang>/smart_trade_treasury_l_<lang>.yml
#       "Net treaty income" in the top-bar treasury tooltip. That tooltip is
#       assembled by engine code from loc entries. Damien wants the line at
#       the end of the revenue lines (2026-10-05), so it is PREPENDED to the
#       expenses header: "Fixed National Expenses" when the tooltip splits
#       fixed and temporary, "National Expenses" otherwise. Appending to a
#       section header instead puts the line between the header and its own
#       sub-lines (run 3). Vanilla's text follows, read VERBATIM from the
#       installed game in that language, so --check goes stale when a patch
#       changes it (REPLACED_LOC_BASELINE also hashes the English).
import smart_trade_i18n as I18N

REPLACED_KEYS = ("FIXED_EXPENSES_BREAKDOWN", "EXPENSES_BREAKDOWN")


def vanilla_loc_value(lang, key):
    import re
    for path in sorted((GAME / "localization" / lang).rglob("*.yml")):
        m = re.search(rf'(?m)^\s*{key}:\d*\s*"(.*)"\s*$', path.read_text(encoding="utf-8-sig"))
        if m:
            return m.group(1)
    raise KeyError(f"vanilla {lang} has no {key}; the patch renamed it, review the treasury line")


def loc_files():
    out = {}
    head = " # GENERATED by tools/gen_smart_trade_gui.py from tools/smart_trade_i18n.py. Edit those, not this file.\n"
    for lang in I18N.LANGS:
        strings = dict((k, v[lang]) for k, v in I18N.S.items())
        note = strings.pop("ST_MM_NOTE")
        strings["ST_A_MM_NOTE"] = note.replace("{TQ}", "Article.GetGoods.GetTradedQuantity")
        strings["ST_D_MM_NOTE"] = note.replace("{TQ}", D_TQ)
        # A real newline inside a loc value truncates it; the game wants \n.
        body = "".join(f' {k}:0 "{v}"\n'.replace("\n", "\\n")[:-2] + "\n" for k, v in strings.items())
        out[REPO / "smart_trade" / "localization" / lang / f"smart_trade_l_{lang}.yml"] = f"l_{lang}:\n{head}{body}"
        line = (f"#bold {I18N.NET_TREATY_INCOME[lang]}#! #tooltippable #tooltip:[GetPlayer.GetTooltipTag],"
                f"SMART_TRADE_TREATIES_TT ~@money![@@P_NET@@|D+=]#!#!\\n\\n")
        # The line is left out while the net rounds to £0, e.g. no goods
        # treaties (Damien, 2026-11-13). AddLocalizationIf has vanilla loc
        # precedent (STATE_TT_UNREALIZED_TAXES).
        show = f"GreaterThanOrEqualTo_CFixedPoint(Abs_CFixedPoint(@@P_NET@@), {fx(0.5)})"
        rep = f' ST_TREASURY_LINE:0 "{line}"\n' + "".join(
            f' {k}:0 "[AddLocalizationIf({show}, \'ST_TREASURY_LINE\')]{vanilla_loc_value(lang, k)}"\n'
            for k in REPLACED_KEYS)
        out[REPO / "smart_trade" / "localization" / "replace" / lang / f"smart_trade_treasury_l_{lang}.yml"] = \
            f"l_{lang}:\n{head}{rep}"
    return out

# --- Goods picker: vanilla types copied from the installed game ------------
# Each is copied verbatim at generation time with named insertions, so a game
# patch that changes them makes --check fail (the output would differ) and an
# insertion point that disappears makes generation fail outright.
GAME = Path(r"C:\Program Files (x86)\Steam\steamapps\common\Victoria 3\game")
PICKER_SRC = GAME / "gui" / "right_click_menu.gui"

# 1. Each goods card: the estimated best weekly gain, top-left.
#    The goods icon is shrunk 45 -> 38px and lowered 5 -> 14px so the figure
#    in the top-left corner no longer overlaps it (run 7 screenshot). This
#    is grid_button's own "entire_icon_button" block with only those numbers
#    changed (vanilla gui/right_click_menu.gui, type grid_button); the card's
#    "texture" override still lands in the inner block "texture".
CARD_ANCHOR = 'blockoverride "additional_widgets" {'
# Vanilla's own thumb on the card: kept for the other articles that list goods
# (no tariffs...), and when our figure is missing.
THUMB_ANCHOR = '''treaty_draft_input_acceptance_button_icon = {
							visible = "[And(Not(PdxGuiWidget.HasContext('WarGoalDraft')), TreatyDraft.GetRightCountry.IsAI)]"
							parentanchor = right
							position = { -5 5 }
						}'''
_THUMB = '''icon = {
									visible = "[%s]"
									size = { 22 22 }
									parentanchor = right
									texture = "gfx/interface/icons/generic_icons/%s_icon.dds"
									alwaystransparent = yes
								}'''
THUMB_OURS = '''container = {
							### SMART TRADE: vanilla's thumb, unless we have our own
							visible = "[@@HAPPY_SHOW@@]"
							parentanchor = right
							position = { -5 5 }
							container = {
								visible = "[Not(@@HAPPY_HAS@@)]"
								treaty_draft_input_acceptance_button_icon = {}
							}
							### SMART TRADE: the most acceptance this good can buy,
							### at its best quantity (tools/st_happy.py). Stored when
							### the card was created. The number only when it helps.
							widget = {
								visible = "[@@HAPPY_HAS@@]"
								size = { 30 40 }
								parentanchor = right
								alwaystransparent = yes
								''' + _THUMB % ("@@HAPPY_UP@@", "approval") + '''
								''' + _THUMB % ("@@HAPPY_DOWN@@", "disapproval") + '''
								''' + _THUMB % ("@@HAPPY_MEH@@", "maybe") + '''
								textbox = {
									visible = "[@@HAPPY_UP@@]"
									position = { 0 21 }
									parentanchor = right
									autoresize = yes
									align = nobaseline
									using = fontsize_small
									alwaystransparent = yes
									raw_text = "@@HAPPY_TEXT@@"
								}
							}
						}'''
# The card's tooltip: vanilla's acceptance line is for the engine's own
# quantity, so a card with a figure says what that figure is instead.
TIP_ANCHOR = '''flowcontainer = {
									visible = "[And(Not(PdxGuiWidget.HasContext('WarGoalDraft')), TreatyDraft.GetRightCountry.IsAI)]"
									spacing = 5'''
_TIP_LINE = '''flowcontainer = {
									visible = "[And(@@HAPPY_SHOW@@, And(@@%s@@, And(@@HAPPY_HAS@@, @@HAPPY_UP@@)))]"
									spacing = 5
									icon = {
										size = { 22 22 }
										texture = "gfx/interface/icons/generic_icons/approval_icon.dds"
									}
									textbox = {
										parentanchor = vcenter
										autoresize = yes
										multiline = yes
										maximumsize = { 480 -1 }
										align = nobaseline
										text = "%s"
									}
								}
								'''
TIP_OURS = ("### SMART TRADE: what the card's thumb and number say\n\t\t\t\t\t\t\t\t"
            + _TIP_LINE % ("C_MINE", "ST_C_HAPPY_SEND") + _TIP_LINE % ("C_THEIRS", "ST_C_HAPPY_RECV")
            + TIP_ANCHOR.replace("TreatyDraft.GetRightCountry.IsAI)]",
                                 "And(TreatyDraft.GetRightCountry.IsAI, Not(And(@@HAPPY_HAS@@, @@HAPPY_UP@@))))]"))
CARD_CHIP = '''blockoverride "entire_icon_button" {
						button = {
							name = "interaction_icon"
							size = { 60 60 }
							position = { 0 13 }
							gfxtype = buttongfx
							parentanchor = hcenter
							alwaystransparent = yes

							block "highlight_glow" {}

							button = {
								size = { 40 40 }
								parentanchor = hcenter
								alwaystransparent = yes

								block "texture" {
									texture = "gfx/interface/icons/generic_icons/generic_concept_icon.dds"
								}
							}
						}
					}

					''' + CARD_ANCHOR + '''
						### SMART TRADE: the good suggested in the market panel,
						### outlined with vanilla's selection frame (see 1c).
						icon = {
							visible = "[Or(GetVariableSystem.HasValue('st_rec_good', Goods.GetKey), GetVariableSystem.HasValue('st_rec_good_in', Goods.GetKey))]"
							using = highlighted_square_selection
							alwaystransparent = yes
						}
						### SMART TRADE: best weekly gain for this good (estimate).
						### The figures inside are hover-transparent, so each
						### fixed-size widget carries the tooltip. Nested so a
						### hidden branch's tests never run: the stored figure
						### first, the live search only when there is none.
						container = {
							parentanchor = top|left
							position = { 5 2 }

							container = {
								### The figure stored when the card was created
								### (whole units; see LAZY_STEP1 in the generator).
								widget = {
									visible = "[@@ONCE_SHOWN@@]"
									size = { 60 16 }
									tooltipwidget = { smart_trade_card_tooltip = {} }
									textbox = {
										autoresize = yes
										align = nobaseline
										using = fontsize_small
										alwaystransparent = yes
										raw_text = "@@ONCE_TEXT@@"
									}
								}
								### No stored figure (no hook ran): computed live,
								### one border test per card picking land or sea.
								container = {
									visible = "[@@ONCE_MISSING@@]"
									container = {
										visible = "[@@D_ADJ@@]"
										widget = {
											visible = "[@@C_SHOW_LAND@@]"
											size = { 60 16 }
											tooltipwidget = { smart_trade_card_tooltip = {} }
											smart_trade_best_gain_land = {}
										}
									}
									container = {
										visible = "[And(Not(@@D_ADJ@@), Not(@@D_FAR@@))]"
										widget = {
											visible = "[@@C_SHOW_SEA@@]"
											size = { 60 16 }
											tooltipwidget = { smart_trade_card_tooltip = {} }
											smart_trade_best_gain_sea = {}
										}
									}
									container = {
										visible = "[And(Not(@@D_ADJ@@), @@D_FAR@@)]"
										widget = {
											visible = "[@@C_SHOW_FAR@@]"
											size = { 60 16 }
											tooltipwidget = { smart_trade_card_tooltip = {} }
											smart_trade_best_gain_far = {}
										}
									}
								}
							}
						}'''

# 1b. The card's figure, computed once when the card is created (see
#     LAZY_STEP1). Each step triggers the next one's state on a child
#     widget, as vanilla does; a state runs only its own on_start lines.
def lazy_widgets():
    """The card's creation chain, one widget per step, each nested in the one
    before (a state triggers a child's state by name):
      st_mine   st_go: the player sends (LAZY_STEP1) -> is the route stored
      st_way    st_wc: read the stored route; st_wx: border tests, store, read
                (ROUTE_KEY) -> st_r<tag>
      st_route  st_r<tag>: the first unit pays (LAZY_EDGE) -> st_q<tag> or st_none
      st_edge   st_q<tag>: 10 units pay (LAZY_ROUTE) -> st_p<tag> or st_none
      st_pick   st_p<tag>: decade 1's test -> st_<tag>e1, or decade 0's half test
      st_e<d>   st_<tag>l<d-1>: decade d-1's half test -> st_<tag>a/b<d-1>;
                st_<tag>e<d>: decade d+1's test -> st_<tag>e<d+1>, or decade d's
                half test (at the last decade, always its half test)
      st_h<d>   (inside st_e<d>) st_<tag>a<d-1> / st_<tag>b<d-1>: the lower or
                upper half's figure, stored; st_h<last> also holds the last
                decade's two.
    Same decade as Market.lazy_pick and same half as Market.half_up, one
    test per step."""
    last = CHAIN_DECADES - 1
    none = "state = {\n\tname = st_none\n}"
    trig = lambda child, sel_: f"\ton_start = \"[PdxGuiWidget.FindChild('{child}').TriggerAnimation({sel_})]\"\n"
    state = lambda name, body: f"state = {{\n\tname = {name}\n{body}}}"
    store = lambda m, d, h: f"\ton_start = \"[GetVariableSystem.Set({ONCE_KEY}, {m.leaf_text(d, h)})]\"\n"
    half = lambda tag, m, d, child: trig(child, f"Select_CString({m.half_up(10 * 10 ** d)}, "
                                                f"'st_{tag}b{d}', 'st_{tag}a{d}')")
    head = {"st_mine": [none, state("st_go", f"\ton_start = \"[{LAZY_GO}]\"\n")],
            "st_way": [none, state("st_wc", f"\ton_start = \"[{LAZY_WAY}]\"\n"),
                       state("st_wx", f"\ton_start = \"[{LAZY_WAY_SET}]\"\n\ton_start = \"[{LAZY_WAY}]\"\n"),
                       state("st_wcq", f"\ton_start = \"[{LAZY_WAY_Q}]\"\n"),
                       state("st_wxq", f"\ton_start = \"[{LAZY_WAY_SET}]\"\n\ton_start = \"[{LAZY_WAY_Q}]\"\n")],
            "st_route": [none], "st_edge": [none], "st_pick": [none]}
    levels = {d: [none] for d in range(1, last + 1)}      # st_e<d>
    halves = {d: [none] for d in range(1, last + 1)}      # st_h<d>
    for tag, m in LAZY_MARKETS:
        head["st_route"].append(state(f"st_r{tag}", trig("st_edge", f"Select_CString({LAZY_EDGE[tag]}, "
                                                                    f"'st_q{tag}', 'st_none')")))
        head["st_edge"].append(state(f"st_q{tag}", trig("st_pick", f"Select_CString({LAZY_ROUTE[tag]}, "
                                                                   f"'st_p{tag}', 'st_none')")))
        head["st_pick"].append(state(f"st_p{tag}", trig("st_e1", f"Select_CString({m.enter(100)}, "
                                                                 f"'st_{tag}e1', 'st_{tag}l0')")))
        for d in range(1, last + 1):
            levels[d].append(state(f"st_{tag}l{d - 1}", half(tag, m, d - 1, f"st_h{d}")))
            for h in ("a", "b"):
                halves[d].append(state(f"st_{tag}{h}{d - 1}", store(m, d - 1, h)))
            if d < last:
                levels[d].append(state(f"st_{tag}e{d}", trig(f"st_e{d + 1}", f"Select_CString("
                                       f"{m.enter(10 * 10 ** (d + 1))}, 'st_{tag}e{d + 1}', 'st_{tag}l{d}')")))
            else:
                levels[d].append(state(f"st_{tag}e{d}", half(tag, m, d, f"st_h{d}")))
                for h in ("a", "b"):
                    halves[d].append(state(f"st_{tag}{h}{d}", store(m, d, h)))

    def widget(name, parts, ctx=""):
        inner = "\n".join(parts)
        return (f"widget = {{\n\tname = \"{name}\"\n\tsize = {{ 0 0 }}\n{ctx}\t"
                + inner.replace("\n", "\n\t").rstrip("\t") + "\n}")
    out = ""
    for d in reversed(range(1, last + 1)):
        out = widget(f"st_e{d}", levels[d] + [widget(f"st_h{d}", halves[d])] + ([out] if out else []))
    for name in ("st_pick", "st_edge", "st_route", "st_way", "st_mine"):
        ctx = f"\tdatacontext = \"[{LAZY_CONTEXT}]\"\n" if name == "st_mine" else ""
        out = widget(name, head[name] + [out], ctx)
    return out


# 1c. A good suggested in the market panel (gen_st_recommender.py, GUI_ROW):
#     the row's treaty button leaves the good's key in the GUI variable
#     st_rec_good. Last try (Damien, 2026-11-13), two methods in one build:
#     (a) the card for that good, in a Goods Transfer the player sends,
#     selects itself at the best quantity when created, as a click would,
#     and clears the key; (b) the card is outlined with vanilla's selection
#     frame while the key is set, in case (a) does not fire. The first try
#     also matched the partner by GetIDString; probes showed the right card,
#     source and target, and that check never passing, so it is gone.
REC_PICK_COND = f"And(GetVariableSystem.HasValue('st_rec_good', Goods.GetKey), {C_MINE})"
# The same for a good the PARTNER sends (the goods panel's import rows,
# st_rec_good_in), at the row's quantity: the import Max button's.
REC_PICK_COND_IN = f"And(GetVariableSystem.HasValue('st_rec_good_in', Goods.GetKey), {C_THEIRS})"
REC_PICK_STEP = (f"PdxGuiWidget.FindChild('st_rec_pre').TriggerAnimation("
                 f"Select_CString({REC_PICK_COND}, 'st_rec_go', Select_CString({REC_PICK_COND_IN}, 'st_rec_in', 'st_none')))")
REC_PICK_WIDGET = ("widget = {\n\tname = \"st_rec_pre\"\n\tsize = { 0 0 }\n"
                   "state = {\n\tname = st_none\n}\n"
                   "state = {\n\tname = st_rec_go\n"
                   "\ton_start = \"[GetVariableSystem.Clear('st_rec_good')]\"\n"
                   "\ton_start = \"[ArticleDraft.SetGood(Goods.Self)]\"\n"
                   + "".join(f"\ton_start = {l[len('onclick = '):]}\n" for l in C_PICK_ONCLICKS.splitlines())
                   + "}\nstate = {\n\tname = st_rec_in\n"
                   "\ton_start = \"[GetVariableSystem.Clear('st_rec_good_in')]\"\n"
                   "\ton_start = \"[ArticleDraft.SetGood(Goods.Self)]\"\n"
                   f"\ton_start = \"[ArticleDraft.SetQuantity({HAPPY_ROW_RECV})]\"\n"
                   f"\ton_start = \"[{HAPPY_ROW_LOG}]\"\n"
                   + "}\n}")

ITEM_ANCHOR = 'item = {\n\t\t\tcontainer = {'
# --perf (dev only, never committed or released): every card creation also
# logs ST_PERF|created|<date> through st_perf_sgui, so a run can count how
# often the goods list is rebuilt (paused, and at each speed). Answers whether
# the card's creation cost is paid once per opening or on every tick, which
# decides how much the price model's dearer cards cost a player who does not
# pause (Damien's baseline 2026-11-19: list open 140-150 fps paused, 110
# unpaused). The normal build has neither the call nor the file, and
# check_st_generated_files_current reports a --perf build as STALE.
PERF = "--perf" in sys.argv
PERF_SGUI = REPO / "smart_trade" / "common" / "scripted_guis" / "st_perf_sgui.txt"
# --perf also times the opening (added 2026-11-20 for the ~0.3 s stall), in
# one launch, three modes that take turns, one per opening of the list:
#   new  this build's creation chain
#   old  Smart Treaties 0.14's chain (PERF_OLD_REF), its widgets renamed so_*
#   off  no chain at all: what the list costs without the card figures
# Each good keeps its own mode key and moves it on at every creation, so
# opening 1 runs new, 2 old, 3 off, 4 new... with nothing to click (the first
# try's card button never took a click, run of 2026-11-20).
# Timing: the chain runs PERF_REPEAT times per card, so an opening lasts
# seconds and debug.log's 1 s timestamps can time it. Every card logs
# ST_PERF|begin|<mode> before and ST_PERF|end|<mode>|ok|bad after;
# tools/st_perf_report.py turns them into seconds per opening. ok means a
# mod-7 counter ticked in the chain's route step came out at
# PERF_REPEAT % 7, so the repeats really ran (bad: the engine skipped
# re-triggered states and the timing means nothing). The first try's
# frame-time meter (a looping state reading PdxProfilerGetFrameTimeMs)
# never wrote anything; likely cause, unconfirmed: a state with no animated
# property logs "Animation triggered has no valid state properties" and
# never reaches its next.
PERF_OLD_REF = "94f2b1b"          # Smart Treaties 0.14
PERF_REPEAT = 100
PERF_MODE_KEY = "Concatenate('st_pmode_', Goods.GetKey)"
PERF_MODE_IS = lambda m: f"GetVariableSystem.HasValue({PERF_MODE_KEY}, '{m}')"
PERF_PICK = lambda new, old, off: f"Select_CString({PERF_MODE_IS('old')}, '{old}', Select_CString({PERF_MODE_IS('off')}, '{off}', '{new}'))"
PERF_MODE_NAME = PERF_PICK("new", "old", "off")
PERF_MODE_NEXT = f"Select_CString({PERF_MODE_IS('new')}, 'old', Select_CString({PERF_MODE_IS('old')}, 'off', 'new'))"
PERF_TICK_OK = f"GetVariableSystem.HasValue('st_perf_tick', '{PERF_REPEAT % 7}')"
PERF_LOGS = ("b_new", "b_old", "b_off", "e_new_ok", "e_new_bad", "e_old_ok", "e_old_bad", "e_off")


def perf_tick():
    """st_perf_tick moves on by one, 0 to 6 and round again."""
    out = "'0'"
    for i in reversed(range(6)):
        out = f"Select_CString(GetVariableSystem.HasValue('st_perf_tick', '{i}'), '{i + 1}', {out})"
    return f"GetVariableSystem.Set('st_perf_tick', {out})"


def perf_ticked(widgets):
    """The chain's route states (st_rl/st_rf/st_rs, one per run) tick first."""
    import re
    out, n = re.subn(r"\n(\t*)name = (st_rl|st_rf|st_rs)\n",
                     lambda m: f"{m.group(0)}{m.group(1)}on_start = \"[{perf_tick()}]\"\n", widgets)
    assert n == 3, n
    return out


def perf_log(name):
    return (f"state = {{\n\tname = st_pl_{name}\n\ton_start = \"[GetScriptedGui('st_perf_{name}')"
            ".Execute(GuiScope.SetRoot(GetPlayer.MakeScope).End)]\"\n}\n")


def perf_old_chain():
    """0.14's creation chain (LAZY_STEP1, lazy_widgets) from git, its
    widget names prefixed so_ so they never meet this build's."""
    import importlib.util
    import re
    import subprocess
    import tempfile
    src = subprocess.run(["git", "show", f"{PERF_OLD_REF}:tools/gen_smart_trade_gui.py"], cwd=REPO,
                         capture_output=True, text=True, encoding="utf-8", check=True).stdout
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "st_gui_old.py"
        path.write_text(src, encoding="utf-8")
        spec = importlib.util.spec_from_file_location("st_gui_old", path)
        old = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(old)
    ren = lambda t: re.sub(r"FindChild\('st_(\w+)'\)", r"FindChild('so_\1')", re.sub(r'name = "st_(\w+)"', r'name = "so_\1"', t))
    return ren(old.LAZY_STEP1), ren(old.lazy_widgets())


def perf_item():
    """The --perf card: mode, logged and repeated chains, mode label."""
    old_step, old_widgets = perf_old_chain()
    find = lambda w, s: f"\ton_start = \"[PdxGuiWidget.FindChild('{w}').TriggerAnimation({s})]\"\n"
    tick_ok = lambda m: f"Select_CString({PERF_TICK_OK}, 'st_pl_e_{m}_ok', 'st_pl_e_{m}_bad')"
    created = ("state = {\n\tname = st_created\n\ttrigger_on_create = yes\n"
               f"\ton_start = \"[GetVariableSystem.Set({ONCE_KEY}, 'n')]\"\n"
               f"\ton_start = \"[GetVariableSystem.Set({PERF_MODE_KEY}, {PERF_MODE_NEXT})]\"\n"
               f"\ton_start = \"[GetVariableSystem.Set('st_perf_ran', {PERF_MODE_NAME})]\"\n"
               "\ton_start = \"[GetVariableSystem.Set('st_perf_tick', '0')]\"\n"
               + find("st_perf_lb", PERF_PICK("st_pl_b_new", "st_pl_b_old", "st_pl_b_off"))
               + find("st_ab", PERF_PICK("st_ab_new", "st_ab_old", "st_none"))
               + find("st_perf_le", f"Select_CString({PERF_MODE_IS('off')}, 'st_pl_e_off', "
                                    f"Select_CString({PERF_MODE_IS('old')}, {tick_ok('old')}, {tick_ok('new')}))")
               + f"\ton_start = \"[{REC_PICK_STEP}]\"\n}}\n")
    logs = lambda w, p: (f"widget = {{\n\tname = \"{w}\"\n\tsize = {{ 0 0 }}\n"
                         + "".join(perf_log(n) for n in PERF_LOGS if n.startswith(p)) + "}\n")
    ab = ("widget = {\n\tname = \"st_ab\"\n\tsize = { 0 0 }\n"
          "state = {\n\tname = st_none\n}\n"
          "state = {\n\tname = st_ab_new\n" + "\ton_start = \"[@@LAZY_STEP1@@]\"\n" * PERF_REPEAT + "}\n"
          "state = {\n\tname = st_ab_old\n" + f"\ton_start = \"[{old_step}]\"\n" * PERF_REPEAT + "}\n"
          + perf_ticked(lazy_widgets()) + "\n" + perf_ticked(old_widgets) + "\n}\n")
    label = ("textbox = {\n\tparentanchor = top|right\n\tposition = { -4 2 }\n\tautoresize = yes\n"
             "\talign = nobaseline\n\tusing = fontsize_small\n\talwaystransparent = yes\n"
             "\traw_text = \"#P [GetVariableSystem.Get('st_perf_ran')] t[GetVariableSystem.Get('st_perf_tick')]#!\"\n}\n")
    return created + logs("st_perf_lb", "b_") + logs("st_perf_le", "e_") + ab + REC_PICK_WIDGET, label


# The mode label goes after vanilla's grid_button, so it draws on top.
PERF_GRID_ANCHOR = 'using = default_button\n\t\t\t\t\t}\n\t\t\t\t}\n\n\t\t\t\twidget = {'
PERF_ITEM, PERF_OVERLAY = perf_item() if PERF else ("", "")
ITEM_STATE = (ITEM_ANCHOR + "\n### SMART TRADE: the card's figure, computed once on creation\n"
              + (PERF_ITEM if PERF else
                 "state = {\n\tname = st_created\n\ttrigger_on_create = yes\n"
                 f"\ton_start = \"[GetVariableSystem.Set({ONCE_KEY}, 'n')]\"\n"
                 "\ton_start = \"[@@LAZY_STEP1@@]\"\n"
                 f"\ton_start = \"[GetVariableSystem.Clear({HAPPY_KEY})]\"\n"
                 f"\ton_start = \"[{HAPPY_GO}]\"\n"
                 f"\ton_start = \"[{REC_PICK_STEP}]\"\n}}\n" + lazy_widgets() + "\n" + happy_widget()
                 + "\n" + REC_PICK_WIDGET))

PICK_ANCHOR = 'onclick = "[ArticleDraft.SetGood(Goods.Self)]"'
PICK_BEST = PICK_ANCHOR + '''
						### SMART TRADE: start from the best quantity
						@@C_PICK_ONCLICKS@@
						### SMART TRADE: a good the partner sends, at the quantity
						### its thumb is for
						onclick = "[@@C_PICK_RECV@@]"
						onclick = "[@@C_PICK_LOG@@]"'''

# 3. The quantity row under the goods: a Best button next to "/ week", for
#    after the player has moved the slider (Damien's option 3).
ROW_ANCHOR = 'text = "SLASH_PER_WEEK"\n\t\t\t\t}\n\t\t\t}'
ROW_BEST = ROW_ANCHOR + '''

			### SMART TRADE: its own row under the quantity
			flowcontainer = {
				parentanchor = hcenter
				spacing = 4
				margin_top = -2

				### SMART TRADE: live net at the current quantity, then the
				### Best and Max buttons. Shown for every good the player sends,
				### profitable or not (Damien: consistent UX; the player may
				### take a loss on purpose).
				textbox = {
					visible = "[And(And(@@D_MINE_SRC@@, Not(@@RENEG@@)), @@D_ADJ@@)]"
					parentanchor = vcenter
					autoresize = yes
					align = nobaseline
					using = fontsize_small
					text = "ST_ROW_D_LAND"
					tooltipwidget = { smart_trade_draft_tooltip = {} }
				}
				textbox = {
					visible = "[And(And(@@D_MINE_SRC@@, Not(@@RENEG@@)), Not(@@D_ADJ@@))]"
					parentanchor = vcenter
					autoresize = yes
					align = nobaseline
					using = fontsize_small
					text = "ST_ROW_D_SEA"
					tooltipwidget = { smart_trade_draft_tooltip = {} }
				}
				# A renegotiation's nets, under a hidden ancestor (see the
				# draft tooltip's ST_D_MARGIN_R for why).
				flowcontainer = {
					visible = "[And(@@D_MINE_SRC@@, @@RENEG@@)]"
					parentanchor = vcenter
					textbox = {
						visible = "[@@D_ADJ@@]"
						parentanchor = vcenter
						autoresize = yes
						align = nobaseline
						using = fontsize_small
						text = "ST_ROW_D_LAND_R"
						tooltipwidget = { smart_trade_draft_tooltip = {} }
					}
					textbox = {
						visible = "[Not(@@D_ADJ@@)]"
						parentanchor = vcenter
						autoresize = yes
						align = nobaseline
						using = fontsize_small
						text = "ST_ROW_D_SEA_R"
						tooltipwidget = { smart_trade_draft_tooltip = {} }
					}
				}@@Q0_PROBE_ROW@@
				### Goods the player sends: Best, Max, Accept
				smart_trade_best_button = {
					visible = "[And(@@D_MINE_SRC@@, Not(@@RENEG@@))]"
					parentanchor = vcenter
					datacontext = "[ArticleDraft.GetSecondOrTarget.GetMarket]"
				}
				# A renegotiation draft's Best: the renegotiation market (DBR),
				# no figure in its tooltip (the figure's chain has no base).
				smart_trade_best_button = {
					visible = "[And(@@D_MINE_SRC@@, @@RENEG@@)]"
					parentanchor = vcenter
					datacontext = "[ArticleDraft.GetSecondOrTarget.GetMarket]"
					blockoverride "action" {
						@@D_BEST_ONCLICKS_R@@
					}
					blockoverride "tip" { tooltip = "ST_BEST_TIP" }
				}
				smart_trade_best_button = {
					visible = "[@@D_MINE_SRC@@]"
					parentanchor = vcenter
					blockoverride "action" { onclick = "[ArticleDraft.SetQuantity(@@D_QMAX_SEND@@)]" }
					blockoverride "label" { text = "ST_BTN_MAX" }
					blockoverride "tip" { tooltip = "SMART_TRADE_MAX_SEND_TT" }
				}
				smart_trade_best_button = {
					visible = "[And(@@D_MINE_SRC@@, Not(@@RENEG@@))]"
					parentanchor = vcenter
					datacontext = "[ArticleDraft.GetSecondOrTarget.GetMarket]"
					blockoverride "action" {
						@@D_ACCEPT_ONCLICKS@@
					}
					blockoverride "label" { raw_text = "" }
					blockoverride "thumb" { visible = yes }
					blockoverride "tip" { tooltip = "SMART_TRADE_ACCEPT_SEND_TT" }
				}
				smart_trade_best_button = {
					visible = "[And(@@D_MINE_SRC@@, @@RENEG@@)]"
					parentanchor = vcenter
					datacontext = "[ArticleDraft.GetSecondOrTarget.GetMarket]"
					blockoverride "action" {
						@@D_ACCEPT_ONCLICKS_R@@
					}
					blockoverride "label" { raw_text = "" }
					blockoverride "thumb" { visible = yes }
					blockoverride "tip" { tooltip = "SMART_TRADE_ACCEPT_SEND_TT" }
				}
				### Goods the partner sends: Max, Accept (no treasury effect)
				smart_trade_best_button = {
					visible = "[@@D_MINE_TGT@@]"
					parentanchor = vcenter
					blockoverride "action" { onclick = "[ArticleDraft.SetQuantity(@@D_QMAX_RECV@@)]" }
					blockoverride "label" { text = "ST_BTN_MAX" }
					blockoverride "tip" { tooltip = "SMART_TRADE_MAX_RECV_TT" }
				}
				smart_trade_best_button = {
					visible = "[@@D_MINE_TGT@@]"
					parentanchor = vcenter
					datacontext = "[ArticleDraft.GetFirstOrSource.GetMarket]"
					blockoverride "action" {
						@@D_ACCEPT_RECV_ONCLICKS@@
					}
					blockoverride "label" { raw_text = "" }
					blockoverride "thumb" { visible = yes }
					blockoverride "tip" { tooltip = "SMART_TRADE_ACCEPT_RECV_TT" }
				}
			}'''

# 4. The row's own height. Vanilla's right column fills its 70 exactly
#    (slider 5 + 20, gap 5, quantity box 40). The popup grows downward from
#    a fixed top and vanilla leaves only ~17px under Cancel/Add at 1080p, so
#    92 (+22 for our buttons) pushed them ~5px off screen (2026-10-16
#    screenshot). Tightened instead: slider margin 5 -> 0, gaps 5 -> 3,
#    quantity box 40 -> 30, our buttons 22 -> 20 high.
ROW_GAP = 3
ROW_HEIGHT = 0 + 20 + ROW_GAP + 30 + ROW_GAP + (-2 + 20)  # slider, gap, box, gap, our row
ROW_SIZE_ANCHOR = 'size = { 400 70 }'
ROW_SIZE = f'size = {{ 400 {ROW_HEIGHT} }}  # SMART TRADE: was 70; our button row, tightened (see generator)'
ROW_TIGHTEN = [
    ("margin_top = 5", "margin_top = 0  # SMART TRADE: was 5", 3),
    ("size = { 150 40 }", "size = { 150 30 }  # SMART TRADE: was 40", 3),
    ("parentanchor = vcenter|right\n\t\t\tspacing = 5",
     f"parentanchor = vcenter|right\n\t\t\tspacing = {ROW_GAP}  # SMART TRADE: was 5", 1),
]

PICKER_TYPES = [
    ("article_input_goods_list", [(ITEM_ANCHOR, ITEM_STATE), (THUMB_ANCHOR, THUMB_OURS), (TIP_ANCHOR, TIP_OURS),
                                  (CARD_ANCHOR, CARD_CHIP), (PICK_ANCHOR, PICK_BEST)]
     + ([(PERF_GRID_ANCHOR, PERF_GRID_ANCHOR.replace("\n\n", "\n### SMART TRADE --perf: timing readout\n"
                                                    + PERF_OVERLAY + "\n", 1))] if PERF else [])),
    ("selected_goods_and_amount", [(ROW_SIZE_ANCHOR, ROW_SIZE), (ROW_ANCHOR, ROW_BEST)] + ROW_TIGHTEN),
]


def copy_vanilla_type(lines, name, inserts):
    import re
    start = next(i for i, l in enumerate(lines) if l.strip().startswith(f"type {name} "))
    depth = 0
    for i in range(start, len(lines)):
        stripped = re.sub(r"#.*", "", lines[i])
        depth += stripped.count("{") - stripped.count("}")
        if depth == 0:
            end = i
            break
    body = "\n".join(lines[start:end + 1])
    for anchor, replacement, *count in inserts:
        n = count[0] if count else 1
        assert body.count(anchor) == n, f"vanilla {name} changed shape near {anchor!r}; review the insertion"
        body = body.replace(anchor, replacement)
    return (f"\t# Vanilla {name}, copied verbatim at generation time from\n"
            f"\t# gui/right_click_menu.gui:{start + 1}-{end + 1}, with Smart Trade insertions.\n"
            f"{body}\n")


def picker_block() -> str:
    lines = PICKER_SRC.read_text(encoding="utf-8-sig").split("\n")
    return ("\ntypes article_input_types {\n"
            + "\n".join(copy_vanilla_type(lines, n, ins) for n, ins in PICKER_TYPES)
            + "}\n")

# ---------------------------------------------------------------------------
# DEV PROBE --probe-q0 (2026-12-02), ANSWERED the same day: all four passed
# (A = 153.0 against the scan's 153); A is q0_expr. Kept as the worked example
# and for a patch that might break A. The suggestions now count what a new deal
# costs a transfer of the same good already sent to that partner (Q0;
# gen_st_recommender.gain). The cards, Best and the draft figure need Q0 too,
# but the GUI has no variables and cannot sum a list, and no mechanism for a
# draft to read Q0 for its own good is confirmed. One run, every candidate,
# each on its own line so one that fails to parse blanks only itself (run 10):
#   A1/A  GuiScope.SetRoot(partner).AddScope('st_pg', goods).ScriptValue(...)
#         without .End: run 9 saw VALUE scopes arrive as none; real scope
#         objects never tried. A1 = 10 if the root arrives, +1 if the goods.
#   B1/B  per-good variables on the partner (st_probe_set_sgui stores them on
#         the button's click), read with a computed name, Var(Concatenate(..)).
#         B1 reads a literal-named one: 7 once the click ran.
#   C     a scripted GUI's IsValid with goods passed as a scope (confirmed for
#         countries and, in an Execute, for goods): "yes" if the player sends
#         this good to the partner. The fallback route (bit by bit) needs it.
#   D     the treaty list itself: GetTreatiesWith(partner), each treaty's
#         GetAllArticles, the article of this good the player sends: its
#         GetQuantity. Dn counts the treaties.
# The truth for the same pair: ST_REC|STACK|<good>|<partner>|q0= in
# debug.log, from the monthly scan or the refresh button.
# Recipe: build with --probe-q0, load a save where the player sends a good
# to a country, open a new treaty with that country, add a Goods Transfer
# of that good, click "dev Q0" under the quantity, then hover it and take a
# screenshot. A candidate passes when its number equals the STACK line's q0.
PROBE_Q0 = "--probe-q0" in sys.argv
PROBE_Q0_SGUI = REPO / "smart_trade" / "common" / "scripted_guis" / "st_probe_q0_sgui.txt"
PROBE_Q0_VALUES = REPO / "smart_trade" / "common" / "script_values" / "st_probe_q0_values.txt"
_PQ_PARTNER = "ArticleDraft.GetSecondOrTarget"
_PQ_GOODS = "ArticleDraft.GetGoods"
_PQ_TOP = f"GuiScope.SetRoot({_PQ_PARTNER}.MakeScope).AddScope('st_pg', {_PQ_GOODS}.MakeScope)"


def _pq_line(text, visible=None):
    vis = f'\n\t\t\t\t\tvisible = "[{visible}]"' if visible else ""
    return (f"\t\t\t\ttextbox = {{{vis}\n\t\t\t\t\tautoresize = yes\n\t\t\t\t\tusing = fontsize_small\n"
            f"\t\t\t\t\talign = nobaseline\n\t\t\t\t\traw_text = \"{text}\"\n\t\t\t\t}}\n")


Q0_PROBE_TYPE = ("" if not PROBE_Q0 else
    "\n\t# DEV PROBE --probe-q0: never ships (raw_text \"dev...\", package_release).\n"
    "\ttype smart_trade_q0_probe_tooltip = RegularTooltip {\n"
    "\t\tblockoverride \"tooltip_content\" {\n\t\t\tflowcontainer = {\n\t\t\t\tdirection = vertical\n"
    "\t\t\t\tminimumsize = { 300 -1 }\n"
    + _pq_line(f"dev A1=[{_PQ_TOP}.ScriptValue('st_probe_one')|0]")
    + _pq_line(f"dev A=[{_PQ_TOP}.ScriptValue('st_probe_q0')|1]")
    + _pq_line(f"dev B1=[{_PQ_PARTNER}.MakeScope.Var('st_q0_probe').GetValue|0]")
    + _pq_line(f"dev B=[{_PQ_PARTNER}.MakeScope.Var(Concatenate('st_q0_', {_PQ_GOODS}.GetKey)).GetValue|1]")
    + _pq_line("dev C=[Select_CString(GetScriptedGui('st_probe_sends_sgui').IsValid(GuiScope.SetRoot("
               f"GetPlayer.MakeScope).AddScope('st_other', {_PQ_PARTNER}.MakeScope).AddScope('st_pg', "
               f"{_PQ_GOODS}.MakeScope).End), 'yes', 'no')]")
    + _pq_line(f"dev Dn=[GetDataModelSize(GetPlayer.GetTreatiesWith({_PQ_PARTNER}.Self))]")
    + "\t\t\t\tflowcontainer = {\n\t\t\t\t\tdirection = vertical\n"
    f"\t\t\t\t\tdatamodel = \"[GetPlayer.GetTreatiesWith({_PQ_PARTNER}.Self)]\"\n"
    "\t\t\t\t\titem = {\n\t\t\t\t\t\tflowcontainer = {\n\t\t\t\t\t\t\tdirection = vertical\n"
    "\t\t\t\t\t\t\tdatamodel = \"[Treaty.GetAllArticles]\"\n\t\t\t\t\t\t\titem = {\n"
    + "".join("\t\t\t" + l + "\n" for l in _pq_line(
        "dev D=[Article.GetQuantity|1]",
        f"And(Article.GetSourceCountry.IsLocalPlayer, EqualTo_string(Article.GetGoods.GetKey, "
        f"{_PQ_GOODS}.GetKey))").rstrip("\n").split("\n"))
    + "\t\t\t\t\t\t\t}\n\t\t\t\t\t\t}\n\t\t\t\t\t}\n\t\t\t\t}\n"
    "\t\t\t}\n\t\t}\n\t}\n")

Q0_PROBE_ROW = ("" if not PROBE_Q0 else
    "\n\t\t\t\t### DEV PROBE --probe-q0: click stores B's variables, hover shows the answers.\n"
    "\t\t\t\tbutton = {\n"
    "\t\t\t\t\tvisible = \"[@@D_MINE_SRC@@]\"\n\t\t\t\t\tparentanchor = vcenter\n\t\t\t\t\tsize = { 44 20 }\n"
    "\t\t\t\t\tonclick = \"[GetScriptedGui('st_probe_set_sgui').Execute(GuiScope.SetRoot(GetPlayer.MakeScope).End)]\"\n"
    "\t\t\t\t\ttooltipwidget = { smart_trade_q0_probe_tooltip = {} }\n"
    "\t\t\t\t\ttextbox = {\n\t\t\t\t\t\tautoresize = yes\n\t\t\t\t\t\tusing = fontsize_small\n"
    "\t\t\t\t\t\talign = nobaseline\n\t\t\t\t\t\traw_text = \"dev Q0\"\n\t\t\t\t\t}\n\t\t\t\t}")


def _pq_goods():
    import re
    text = (GAME / "common/goods/00_goods.txt").read_text(encoding="utf-8-sig")
    return [m[1] for m in re.finditer(r"^(\w+)\s*=\s*\{", text, re.M)]


PROBE_Q0_HEAD = ("# DEV-ONLY PROBE: written by tools/gen_smart_trade_gui.py --probe-q0. Never\n"
                 "# commit, never release: rerun the generator without --probe-q0, which\n"
                 "# deletes this file. See PROBE_Q0 in the generator.\n")
# A: root = the partner, scope:st_pg = the goods. every_scope_X = { add }:
# vanilla 00_infamy_values.txt; the article test is st_rec_pair_ok's.
PROBE_Q0_VALUES_TEXT = PROBE_Q0_HEAD + """
st_probe_one = {
	value = 0
	if = { limit = { exists = capital } add = 10 }
	if = { limit = { exists = scope:st_pg } add = 1 }
}

st_probe_q0 = {
	value = 0
	every_scope_treaty = {
		every_scope_article = {
			limit = {
				has_type = goods_transfer
				input_goods = scope:st_pg
				source_country = { is_player = yes }
				target_country = root
			}
			add = input_quantity
		}
	}
}
"""
# C: root = the player. B: the click stores, on every country the player sends
# goods to, st_q0_probe = 7 and st_q0_<good> = the quantity of one article
# (set, not summed: a probe). save_temporary_scope_value_as: vanilla
# 00_ai_regional_objectives.txt.
PROBE_Q0_SGUI_TEXT = PROBE_Q0_HEAD + """
st_probe_sends_sgui = {
	scope = country
	saved_scopes = { st_other st_pg }
	is_valid = {
		any_scope_treaty = {
			binds = scope:st_other
			any_scope_article = {
				has_type = goods_transfer
				input_goods = scope:st_pg
				source_country = root
			}
		}
	}
	ai_is_valid = { always = no }
	ai_chance = { base = 0 }
}

st_probe_set_sgui = {
	scope = country
	effect = {
		every_scope_treaty = {
			every_scope_article = {
				limit = { has_type = goods_transfer source_country = root }
				save_temporary_scope_value_as = { name = st_pq value = input_quantity }
				target_country = { set_variable = { name = st_q0_probe value = 7 } }
""" + "".join(f"\t\t\t\tif = {{ limit = {{ input_goods = g:{k} }} target_country = {{ set_variable = "
              f"{{ name = st_q0_{k} value = scope:st_pq }} }} }}\n" for k in (_pq_goods() if PROBE_Q0 else [])) + """			}
		}
	}
	ai_is_valid = { always = no }
	ai_chance = { base = 0 }
}
"""

# Derived tokens used by the templates.
TOKENS.update({
    "Q0_PROBE_TYPE": Q0_PROBE_TYPE, "Q0_PROBE_ROW": Q0_PROBE_ROW,
    "NEG_A_BUY": neg(A_BUY), "NEG_A_SHIP": neg(A_SHIP),
    "PU_LANE": div(A_NET_LANE, A_Q), "PU_LAND": div(A_NET_LAND, A_Q),
    "NEG_D_SHIP_LO": neg(D_SHIP_LO), "NEG_D_SHIP_HI": neg(D_SHIP_HI),
    "NEG_D_SHIP_MID": neg(D_SHIP_MID),
    "NEG_P_SHIP": neg(P_SHIP),
})


def expand(text: str) -> str:
    # Longest names first so @@A_NET_LANE@@ is never clobbered by a shorter token.
    for name in sorted(TOKENS, key=len, reverse=True):
        text = text.replace(f"@@{name}@@", TOKENS[name])
    assert "@@" not in text, [l for l in text.splitlines() if "@@" in l][:3]
    return "﻿" + text


# The script-value best quantity (smart_trade_best_quantity.txt, runs 9-10)
# is gone: the GUI cannot pass values into a script value. Without .End the
# inputs arrive as 'none'; with .End the expression fails to parse ("Could
# not find promote for 'End'"). check_no_gui_value_passing blocks a return.

OUTPUTS = {OUT_GUI: GUI + picker_block(), **loc_files()}

PERF_SGUI_TEXT = ("# DEV ONLY: written by tools/gen_smart_trade_gui.py --perf. Never commit,\n"
                  "# never release: rerun the generator without --perf, which deletes this file.\n"
                  + "".join(f"st_perf_{n} = {{\n\tscope = country\n\teffect = {{\n"
                            f"\t\tdebug_log = \"ST_PERF|{'begin' if n[0] == 'b' else 'end'}|{n[2:].replace('_', '|')}"
                            "|[TimeKeeper.GetCurrentDate.GetString]\"\n\t}\n"
                            "\tai_is_valid = { always = no }\n\tai_chance = { base = 0 }\n}\n" for n in PERF_LOGS))

if __name__ == "__main__":
    stale = []
    if "--check" in sys.argv:
        if PERF_SGUI.is_file():
            stale.append(PERF_SGUI.relative_to(REPO).as_posix() + " (a --perf build)")
    elif PERF:
        PERF_SGUI.write_text("﻿" + PERF_SGUI_TEXT, encoding="utf-8")
        print(f"wrote {PERF_SGUI.relative_to(REPO)} (--perf: dev only)")
    elif PERF_SGUI.is_file():
        PERF_SGUI.unlink()
        print(f"deleted {PERF_SGUI.relative_to(REPO)} (normal build)")
    for path, text in ((PROBE_Q0_SGUI, PROBE_Q0_SGUI_TEXT), (PROBE_Q0_VALUES, PROBE_Q0_VALUES_TEXT)):
        if "--check" in sys.argv:
            if path.is_file():
                stale.append(path.relative_to(REPO).as_posix() + " (a --probe-q0 build)")
        elif PROBE_Q0:
            path.write_text("﻿" + text, encoding="utf-8")
            print(f"wrote {path.relative_to(REPO)} (--probe-q0: dev only)")
        elif path.is_file():
            path.unlink()
            print(f"deleted {path.relative_to(REPO)} (normal build)")
    for path, template in OUTPUTS.items():
        want = expand(template)
        if "--check" in sys.argv:
            have = path.read_text(encoding="utf-8") if path.is_file() else ""
            if have != want:
                stale.append(path.relative_to(REPO).as_posix())
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(want, encoding="utf-8")
            print(f"wrote {path.relative_to(REPO)} ({len(want.splitlines())} lines)")
    if "--check" in sys.argv:
        if stale:
            print(f"STALE vs generator: {', '.join(stale)}; rerun tools/gen_smart_trade_gui.py.")
            sys.exit(1)
        print("OK: Smart Trade GUI and treasury loc match the generator.")
