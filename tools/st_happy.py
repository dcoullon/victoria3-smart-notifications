"""Smart Treaties: the most acceptance a good can buy, and the quantity for it.

Imported by tools/gen_st_recommender.py (writes st_happy_values.txt) and
tools/gen_smart_trade_gui.py (the goods cards read it). 2026-12-10, Damien.

Why not the thumbs-up button's search (Market.accept_search)? That one reads
the game's live acceptance, which exists only for the good in the draft. The
goods list shows about 40 goods, none drafted. Script can read what the
search could not: the AI's wish to trade the good (ai_treaty_export_value /
ai_treaty_import_value, market_goods scope), so the same answer is a formula:

  wish W   partner sends: export value / 6; partner receives: import value / 2
  size Z   its market's production / consumption, at least 10
  top  T   the range it fully values: 0.3 x surplus + 10 / shortage + 10
  score(q) min(min(q, T) x W / Z, min(W, 10)) x price and strategy factors,
           minus a penalty per unit past T
  smallest quantity with the full score: max(10, min(T, Z x min(1, 10 / W)))

The score is NOT rewritten here: score_body() copies vanilla's
inherent_accept_score (13_goods_transfer.txt) at generation time, and the
quantity's constants are asserted against the same text, so a patch that
changes either fails generation. The game drops the decimals of the total
(renegotiated tobacco read +1 at 72 and 0 at 73, -23 at 153, 2026-12-02:
only truncation fits all three), so the figure is truncated and the quantity
is the smallest one that still reads it (within a unit), where the button lands.
tools/check_st_happy.py interprets the generated script against vanilla's.

Scopes: st_hc the partner, st_hs the sender, st_hm the partner's market
goods, st_ho the player's. From the GUI also st_pg (goods) and st_pp (player).
"""
import re

ARTICLE = "common/treaty_articles/13_goods_transfer.txt"


def _block(text, start):
    i, depth = text.index("{", start), 0
    for j in range(i, len(text)):
        depth += text[j] == "{"
        depth -= text[j] == "}"
        if depth == 0:
            return text[i + 1:j]
    raise ValueError("unbalanced")


def vanilla_score(game):
    text = (game / ARTICLE).read_text(encoding="utf-8-sig")
    assert text.count("inherent_accept_score = {") == 1
    return re.sub(r"#[^\n]*", "", _block(text, text.index("inherent_accept_score = {")))


def check_constants(body):
    """The quantity formula's constants, against vanilla's text."""
    flat = re.sub(r"\s+", " ", body)
    mg = r'"scope:article.input_market_goods\(root\)" \?= \{ '
    for what, pat in {
        "export wish / 6": mg + r"value = ai_treaty_export_value:root divide = 6 \} \}",
        "import wish / 2": mg + r"value = ai_treaty_import_value:root divide = 2 \} \}",
        "production, min 10": r"divide = \{ " + mg + r"value = market_goods_production \} min = 10 \}",
        "consumption, min 10": r"divide = \{ " + mg + r"value = market_goods_consumption \} min = 10 \}",
        "sender's range": r"value = scope:article.input_quantity max = \{ " + mg
                          + r"add = market_goods_delta multiply = 0.3 add = 10 \}",
        "receiver's range": r"value = scope:article.input_quantity max = \{ " + mg
                            + r"add = market_goods_delta multiply = -1 add = 10 \}",
    }.items():
        assert re.search(pat, flat), f"vanilla's goods transfer score changed ({what}): review tools/st_happy.py"
    assert len(re.findall(r"divide = [62] \} max = 10 \}", flat)) == 2, "the score's cap of 10 changed"


def score_body(game):
    """Vanilla's score with the article's reads replaced by saved scopes."""
    body = vanilla_score(game)
    check_constants(body)

    def rep(old, new, n=None):
        nonlocal body
        have = body.count(old)
        assert have and (n is None or have == n), f"vanilla's score changed: {have} x {old!r}"
        body = body.replace(old, new)

    body, n = re.subn(r"scope:article\.input_goods = \{\s*save_temporary_scope_as = input\s*\}", "", body)
    assert n == 1
    body = re.sub(r'\n\s*desc = "\w+"', "", body)
    rep('exists = "scope:article.input_market_goods(root)"', "exists = scope:st_hm", 2)
    rep('"scope:article.input_market_goods(root)" ?=', "scope:st_hm ?=")
    rep("ai_treaty_export_value:root", '"ai_treaty_export_value(scope:st_hc)"')
    rep("ai_treaty_import_value:root", '"ai_treaty_import_value(scope:st_hc)"')
    rep("scope:article.input_quantity", "scope:st_hq")
    rep("scope:source_country ?= this", "scope:st_hs = scope:st_hc", 2)
    rep("scope:target_country ?= this", "NOT = { scope:st_hs = scope:st_hc }", 1)
    rep("exists = scope:is_treaty_active", "always = no")      # a new treaty
    rep("exists = scope:is_renegotiation", "always = no")
    body, n = re.subn(r"has_strategy = (\w+)", r"scope:st_hc = { has_strategy = \1 }", body)
    assert n == 7, f"{n} strategy tests, 7 expected"
    for left in ("scope:article", "root", "scope:source", "scope:target"):
        assert left not in body, f"{left} left in the copied score"
    body = re.sub(r"^\s*value = 0\s*", "", body)
    lines = [re.sub(r"\s+$", "", l).expandtabs(4) for l in body.split("\n")]
    lines = [l for l in lines if l.strip()]
    pad = min(len(l) - len(l.lstrip()) for l in lines[1:])
    return "\n".join("\t" + re.sub(r"^( *)", lambda m: "\t" * (max(len(m[1]) - pad, 0) // 4), l) for l in lines)


def values(game, goods, header):
    body = score_body(game)
    score = lambda name, q: (f"{name} = {{\n\tvalue = {q}\n\tsave_temporary_value_as = st_hq\n\tvalue = 0\n"
                             f"{body}\n}}\n")

    def per_good(name, core, floor=None):
        """The GUI passes the good; no link takes a good as a scope, so one
        branch per good. Saved in the limit, read in the body: the form
        st_article_home_price runs in game."""
        out = []
        for i, (key, _) in enumerate(goods):
            out.append(f"\t{'if' if i == 0 else 'else_if'} = {{\n\t\tlimit = {{\n"
                       f"\t\t\tscope:st_pg = g:{key}\n"
                       f"\t\t\tscope:st_hc = {{ market ?= {{ mg:{key} ?= {{ save_temporary_scope_as = st_hm }} }} }}\n"
                       f"\t\t\tscope:st_pp = {{ market ?= {{ mg:{key} ?= {{ save_temporary_scope_as = st_ho }} }} }}\n"
                       f"\t\t}}\n\t\tadd = {core}\n\t}}")
        tail = "" if floor is None else f"\tmin = {floor}\n"
        return f"{name} = {{\n\tvalue = 0\n" + "\n".join(out) + f"\n{tail}}}\n"

    side = lambda a, b: (f"\tif = {{\n\t\tlimit = {{ scope:st_hs = scope:st_hc }}\n{a}\n\t}}\n"
                         f"\telse = {{\n{b}\n\t}}\n")
    return header + f"""#
# The most acceptance one good can buy from a partner, and the smallest
# quantity for it. What, why and the scopes: tools/st_happy.py.

# GUI entry points, root = the partner, scopes st_pg st_pp st_hc st_hs.
# The points, a whole number, -1 for anything negative: the card stores this
# one reading as text and tells its thumb from it ("-1", "0", else up).
{per_good("st_happy_pts", "st_happy_whole", -1)}
{per_good("st_happy_q", "st_happy_units")}
# The range the AI fully values (T): where the import thumbs-up starts.
{per_good("st_happy_reach", "st_happy_top")}
# The goods panel row's quantity, also the Max button of goods we receive.
{per_good("st_happy_row", "st_imp_q")}
# The AI's wish (W), its market's size (Z), the range it fully values (T).
st_happy_wish = {{
	value = 0
{side(chr(9)*2 + 'scope:st_hm = { add = "ai_treaty_export_value(scope:st_hc)" }' + chr(10) + chr(9)*2 + 'divide = 6',
      chr(9)*2 + 'scope:st_hm = { add = "ai_treaty_import_value(scope:st_hc)" }' + chr(10) + chr(9)*2 + 'divide = 2')}}}
st_happy_size = {{
	value = 0
{side(chr(9)*2 + 'scope:st_hm = { add = market_goods_production }', chr(9)*2 + 'scope:st_hm = { add = market_goods_consumption }')}	min = 10
}}
st_happy_top = {{
	value = 0
	scope:st_hm = {{ add = market_goods_delta }}
{side(chr(9)*2 + 'multiply = 0.3', chr(9)*2 + 'multiply = -1')}	add = 10
	min = 10
}}
# The slider's own maximum (vanilla's quantity_max_value).
st_happy_slider = {{
	value = 0
{side(chr(9)*2 + 'scope:st_ho = { add = market_import_cap subtract = treaty_imports }' + chr(10) + chr(9)*2 + 'max = st_happy_out_hm',
      chr(9)*2 + 'scope:st_hm = { add = market_import_cap subtract = treaty_imports }' + chr(10) + chr(9)*2 + 'max = st_happy_out_ho')}	min = 10
}}
st_happy_out_hm = {{ value = 0 scope:st_hm = {{ add = market_export_cap subtract = treaty_exports }} }}
st_happy_out_ho = {{ value = 0 scope:st_ho = {{ add = market_export_cap subtract = treaty_exports }} }}
# Smallest whole quantity with the full score: Z x min(1, 10 / W), rounded up
# (multiplied before dividing: the game keeps 5 decimals), then the two
# limits, rounded down, so the score is never read at a quantity the slider
# cannot hold.
st_happy_full = {{
	value = st_happy_size
	multiply = 10
	divide = {{ value = st_happy_wish min = 0.01 }}
	max = st_happy_size
	ceiling = yes
	max = {{ value = st_happy_top floor = yes }}
	max = {{ value = st_happy_slider floor = yes }}
	min = 10
}}
# Vanilla's score there (GENERATED copy of {ARTICLE}, inherent_accept_score).
{score("st_happy_raw", "st_happy_full")}
# What the game shows: decimals dropped, toward zero.
st_happy_whole = {{
	value = st_happy_raw
	save_temporary_value_as = st_hv
	if = {{ limit = {{ scope:st_hv > 0 }} floor = yes }}
	else = {{ ceiling = yes }}
}}
# The smallest whole quantity that still reads that figure: the score rises in
# a straight line up to st_happy_full. Minus a hair, so that exactly 10 units
# stays 10 whatever the division left behind.
st_happy_units = {{
	value = st_happy_whole
	multiply = st_happy_full
	divide = {{ value = st_happy_raw min = 0.01 }}
	subtract = 0.0005
	ceiling = yes
	min = 10
}}

# --- The good's own panel: who can send us a good we are short of ------------
# (st_rec_try_import; the partner sends, so st_hs = st_hc.) The quantity is
# the import Max button's: our shortage + 10, never more than the partner
# fully values, nor the slider's maximum. Two measures on purpose: the AI
# scores market_goods_delta (production + imports - consumption - exports),
# while our price, and the balance the player reads, follow the orders. They
# differ by more than 1 unit in 27% of 60,179 logged readings (2026-12-10).
st_imp_need = {{ value = 0 scope:st_ho = {{ add = market_goods_buy_orders subtract = market_goods_sell_orders }} add = 10 }}
st_imp_spare = {{ value = 0 scope:st_hm = {{ add = market_goods_delta }} }}
st_imp_q = {{
	value = st_happy_top
	max = st_imp_need
	max = st_happy_slider
	min = 10
	floor = yes
}}
{score("st_imp_raw", "st_imp_q")}
st_imp_pts = {{
	value = st_imp_raw
	save_temporary_value_as = st_hv
	if = {{ limit = {{ scope:st_hv > 0 }} floor = yes }}
	else = {{ ceiling = yes }}
}}
"""
