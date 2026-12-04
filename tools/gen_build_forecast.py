"""Generate Build Forecast (WIP mod, not published): what a Government
Administration earns the treasury, in two places.

1. The "where to build" list's Upkeep column (vanilla's
   GetExpansionRevenueImpact) shows, for Government Administration only, the
   net weekly value of one more level, with its parts in a tooltip:

       net = tax recovered + waste recovered - running cost - paper price rise

   The Tax column stays vanilla: it shows the capacity deficit, which is worth
   seeing on its own (Damien's call, 2026-12-03; it first replaced Tax).

2. The Government Administration panel shows, next to "Governmental
   Expenses", the building's whole weekly net: what the state would lose in
   taxes without it, minus what it costs.

3. The production method menu's hover, on an administration's base methods,
   shows the predicted change in that net from switching to the hovered one.

Writes:
    build_forecast/gui/00_build_forecast_list.gui
    build_forecast/gui/00_build_forecast_panel.gui
    build_forecast/gui/00_build_forecast_pm.gui
    build_forecast/localization/<lang>/build_forecast_l_<lang>.yml

Run:    python tools/gen_build_forecast.py
Check:  python tools/gen_build_forecast.py --check   (exit 1 if any output is stale)

Both .gui files are copies of vanilla types with one cell changed, read from
the INSTALLED game, so a patch that changes those types makes --check fail
(check_references.py runs it) instead of shipping a stale copy. Each copy also
carries its vanilla file's @constants: a constant is file-scoped, and a type
that borrows one from another file dies silently (docs/engine-notes.md).

The arithmetic is generated because each term appears in a cell, a tooltip
line and a total, and a hand-edited copy drifts. It lives in raw_text, not
loc, so the loc stays words only. Formulas and evidence:
docs/admin-roi-investigation.md.
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from check_references import VANILLA_ROOT  # noqa: E402

MOD = ROOT / "build_forecast"
OUT_LIST = MOD / "gui" / "00_build_forecast_list.gui"
OUT_PANEL = MOD / "gui" / "00_build_forecast_panel.gui"
VANILLA_LIST = VANILLA_ROOT / "gui" / "map_list_panel.gui"
VANILLA_PANEL = VANILLA_ROOT / "gui" / "building_details_panel.gui"
VANILLA_PM_MENU = VANILLA_ROOT / "gui" / "switch_production_method_menu.gui"
VANILLA_PMS = VANILLA_ROOT / "common" / "production_methods" / "07_government.txt"
VANILLA_GOODS = VANILLA_ROOT / "common" / "goods" / "00_goods.txt"
OUT_PM = MOD / "gui" / "00_build_forecast_pm.gui"

# Government Administration's base production methods, simplest first.
BASE_PMS = ["pm_simple_organization", "pm_horizontal_drawer_cabinets",
            "pm_vertical_filing_cabinets", "pm_switch_boards"]


def _block(text: str, name: str) -> str:
    """The body of a top-level `name = { ... }` block (no strings or braces in comments there)."""
    m = re.search(rf"^{name}\s*=\s*\{{", text, re.M)
    if not m:
        sys.exit(f"FAIL: {name} not found in vanilla (game patch?)")
    depth, i = 1, m.end()
    while depth:
        depth += {"{": 1, "}": -1}.get(text[i], 0)
        i += 1
    return text[m.end():i - 1]


def _num(body: str, key: str) -> float:
    m = re.search(rf"\b{key}\s*=\s*(-?[\d.]+)", body)
    return float(m.group(1)) if m else 0.0


def _vanilla_tables():
    if not (VANILLA_PMS.is_file() and VANILLA_GOODS.is_file()):
        # Game not installed: main() reports it; zeros keep the import alive.
        zero = {"cap": 0, "bur": 0, "paper": 0, "telephones": 0}
        return {pm: dict(zero) for pm in BASE_PMS}, {"paper": 0, "telephones": 0}
    pms_text = VANILLA_PMS.read_text(encoding="utf-8-sig")
    table = {}
    for pm in BASE_PMS:
        body = _block(pms_text, pm)
        table[pm] = {"cap": _num(body, "state_tax_capacity_add"),
                     "bur": _num(body, "country_bureaucracy_add"),
                     "paper": _num(body, "goods_input_paper_add"),
                     "telephones": _num(body, "goods_input_telephones_add")}
    goods_text = VANILLA_GOODS.read_text(encoding="utf-8-sig")
    prices = {g: _num(_block(goods_text, g), "cost") for g in ("paper", "telephones")}
    return table, prices


# Per-level figures and base prices, read from the installed game so a patch
# that changes them changes the generated GUI (and --check flags it).
PM_TABLE, BASE_PRICE = _vanilla_tables()


def fx(v):
    return f"'(CFixedPoint){v}'"


def add(a, b): return f"Add_CFixedPoint({a}, {b})"
def sub(a, b): return f"Subtract_CFixedPoint({a}, {b})"
def mul(a, b): return f"Multiply_CFixedPoint({a}, {b})"
def div(a, b): return f"Divide_CFixedPoint({a}, {b})"
def mn(a, b): return f"Min_CFixedPoint({a}, {b})"
def mx(a, b): return f"Max_CFixedPoint({a}, {b})"
def neg(a): return f"Negate_CFixedPoint({a})"
def sel(c, a, b): return f"Select_CFixedPoint({c}, {a}, {b})"
def gt(a, b): return f"GreaterThan_CFixedPoint({a}, {b})"


def sv(scope, name): return f"{scope}.MakeScope.ScriptValue('{name}')"
def sv_player(name): return sv("GetPlayer", name)


ADMIN = "GetBuildingType('building_government_administration').Self"
TRADE = "GetBuildingType('building_trade_center').Self"
IS_ADMIN = f"ObjectsEqual(Building.GetBuildingType, {ADMIN})"
NOT_TRADE = f"Not(ObjectsEqual(Building.GetBuildingType, {TRADE}))"

# --- Shared ----------------------------------------------------------------
def clamp(v, lo, hi): return mn(mx(v, fx(lo)), fx(hi))


def waste_rate(prod, usage):
    """Tax waste from a bureaucracy deficit: (usage - production) / production,
    0 to 1 (confirmed 2026-11-29)."""
    return clamp(div(sub(usage, prod), mx(prod, fx(1))), 0, 1)


BUR_PROD = sv_player("bf_admin_bur_prod")
BUR_USE = sv_player("bf_admin_bur_usage")
W_NOW = sv_player("bf_admin_waste_now")
# Taxes exposed to waste = wasted / rate while there is waste; with none today,
# income + poll + consumption taxes (ASSUMPTION, unverified: only matters
# when a change would open a deficit).
W_BASE = sel(gt(W_NOW, fx(0.001)),
             div("GetPlayer.GetUnrealizedTaxesFromWaste", mx(W_NOW, fx(0.001))),
             add(add("GetPlayer.GetIncomeTaxIncome", "GetPlayer.GetPollTaxIncome"),
                 "GetPlayer.GetConsumptionTaxIncome"))


def price(good, base, extra_buy):
    """A good's price in the player's market with extra_buy more bought:
    base x (1 + 0.75 x clamp((buy - sell) / min(buy, sell), -1, 1)), the rule
    Smart Treaties confirmed in game on 2026-10-03."""
    buy = add(sv_player(f"bf_admin_{good}_buy"), extra_buy)
    sell = sv_player(f"bf_admin_{good}_sell")
    f = clamp(div(sub(buy, sell), mx(mn(buy, sell), fx(1))), -1, 1)
    return mul(fx(base), add(fx(1), mul(fx(0.75), f)))


# --- One more level here (the list) ---------------------------------------
# A new level adds its PM output x (1 + throughput), and below level 50 it also
# raises every level's throughput by 1% (vanilla's "+1% Throughput per Level,
# capped at Level 50"). The throughput today is the state's own
# administration's, or for a state without one, the capital's less its
# level-based part. Assumes the new level is fully staffed.
S = "State"
LVL = sv(S, "bf_admin_levels")
OWN = f"{S}.GetBuilding('building_government_administration')"
CAP_ADMIN = "GetPlayer.GetCapital.GetBuilding('building_government_administration')"
CAP_LVL = sv_player("bf_admin_capital_levels")
EOS = sel(gt(fx(50), LVL), fx(0.01), fx(0))
T_AFTER = sel(gt(LVL, fx(0)),
              add(f"{OWN}.GetThroughputBonusCurrent", EOS),
              add(sub(f"{CAP_ADMIN}.GetThroughputBonusCurrent", mul(fx(0.01), mn(CAP_LVL, fx(50)))),
                  fx(0.01)))
GAIN = add(add(fx(1), T_AFTER), mul(LVL, EOS))
DC_NEW = mul(sv(S, "bf_admin_dc"), GAIN)
DB_NEW = mul(sv(S, "bf_admin_pm_bureaucracy"), GAIN)
QP_NEW = mul(sv(S, "bf_admin_pm_paper"), GAIN)

# Tax capacity: penalty = shortfall / usage (confirmed 2026-11-29), so dC of
# new capacity recovers uncollected x min(dC, shortfall) / shortfall.
SHORT = mx(neg(f"{S}.CalcTaxCapacityBalance"), fx(0))
TAX = div(mul(f"{S}.GetUncollectedTaxAmount", mn(DC_NEW, SHORT)), mx(SHORT, fx(1)))

# Bureaucracy waste: the level adds its bureaucracy and costs 1
# (BUILDING_LEVEL_BUREAUCRACY_COST).
WASTE = mul(W_BASE, mx(sub(W_NOW, waste_rate(add(BUR_PROD, DB_NEW), add(BUR_USE, fx(1)))), fx(0)))

# Running cost per level: this state's administration, or the capital's when
# the state has none.
COST = sel(gt(LVL, fx(0)),
           div(f"{OWN}.GetGovernmentExpenses", mx(LVL, fx(1))),
           div(f"{CAP_ADMIN}.GetGovernmentExpenses", mx(CAP_LVL, fx(1))))

# Paper price rise on the paper the government's administrations buy (stored
# monthly, at base) and the level's own.
GOV_PAPER = sv_player("bf_admin_gov_paper_stored")


def paper_price(extra): return price("paper", BASE_PRICE["paper"], extra)


def tel_price(extra): return price("tel", BASE_PRICE["telephones"], extra)


PAPER = mul(sub(paper_price(QP_NEW), paper_price(fx(0))), add(GOV_PAPER, QP_NEW))

NET = sub(add(TAX, WASTE), add(COST, PAPER))

# --- This whole building (the panel) --------------------------------------
# What the state would lose without the building, at today's staffing. The
# building's output: levels x per-level PM output x (1 + throughput) x
# employment; capacity also carries the state's capacity multiplier (inside
# bf_admin_dc). Checkable in game: the tooltip's two output lines must equal
# the panel's own Taxation Capacity and Bureaucracy lines.
BS = "Building.GetState"
SCALE = mul(mul(sv(BS, "bf_admin_levels"), add(fx(1), "Building.GetThroughputBonusCurrent")),
            "Building.GetEmploymentPercentage")
CB = mul(SCALE, sv(BS, "bf_admin_dc"))
BB = mul(SCALE, sv(BS, "bf_admin_pm_bureaucracy"))

# Tax: the shortfall grows by the building's capacity, capped at the usage.
# Tax lost per point of shortfall = uncollected / shortfall while there is
# one (the list's rate); with no shortfall today, the state's taxes before
# any loss / usage (ASSUMPTION: GetTaxationRevenue is net of both losses).
USAGE = f"{BS}.CalcTaxCapacityUsage"
B_SHORT = mx(neg(f"{BS}.CalcTaxCapacityBalance"), fx(0))
B_SHORT_WO = mn(USAGE, mx(add(neg(f"{BS}.CalcTaxCapacityBalance"), CB), fx(0)))
RATE = sel(gt(B_SHORT, fx(0.5)),
           div(f"{BS}.GetUncollectedTaxAmount", mx(B_SHORT, fx(1))),
           div(add(f"{BS}.GetTaxationRevenue", f"{BS}.GetTaxWasteAmount"), mx(USAGE, fx(1))))
B_TAX = mul(RATE, sub(B_SHORT_WO, B_SHORT))

# Waste: the country's waste rate with the building's bureaucracy removed.
B_WASTE = mul(W_BASE, mx(sub(waste_rate(sub(BUR_PROD, BB), BUR_USE), W_NOW), fx(0)))

B_COST = "Building.GetGovernmentExpenses"
B_NET = sub(add(B_TAX, B_WASTE), B_COST)

# --- Switching this building's base production method (the PM menu) -------
# The hovered method's per-level figures against the current one's, scaled
# like the panel. Tax and waste as above; the cost is the change in paper and
# telephones bought, with paper's price rise on all government paper.
# Wages do not change: every base method employs the same 500 clerks a level.
#
# The menu has no Building in context (run 3, 2026-12-03: error.log "No
# context supplied ... wanted context of type 'Building'"), so the figures are
# computed for all four methods when the building panel opens the menu, and
# stored as text (GetVariableSystem holds strings only). Every other opener
# clears the ready flag, so a menu opened elsewhere never shows them.
def pm_net(pm):
    """(net, taxes) of switching this building to `pm`; Building context."""
    def delta(field, current):
        return mul(SCALE, sub(fx(PM_TABLE[pm][field]), sv(BS, current)))
    dc = mul(delta("cap", "bf_admin_pm_capacity"), sv(BS, "bf_admin_cap_mult"))
    short_after = mn(USAGE, mx(neg(add(f"{BS}.CalcTaxCapacityBalance", dc)), fx(0)))
    tax = mul(RATE, sub(B_SHORT, short_after))
    waste = mul(W_BASE, sub(W_NOW, waste_rate(add(BUR_PROD, delta("bur", "bf_admin_pm_bureaucracy")), BUR_USE)))
    dp = delta("paper", "bf_admin_pm_paper")
    dt = delta("telephones", "bf_admin_pm_telephones")
    goods = add(add(mul(dp, paper_price(dp)),
                    mul(GOV_PAPER, sub(paper_price(dp), paper_price(fx(0))))),
                mul(dt, tel_price(dt)))
    taxes = add(tax, waste)
    return sub(taxes, goods), taxes


def money_text(v):
    """v as text like "+3.1K": FixedPointToInt (rounds) + ToString_int32 is
    the GUI's only number-to-text route (docs/engine-notes.md)."""
    tenths = f"FixedPointToInt({div(f'Abs_CFixedPoint({v})', fx(100))})"
    sign = f"Select_CString({gt(fx(-50), v)}, '-', '+')"
    return (f"Concatenate({sign}, Concatenate(ToString_int32(Divide_int32({tenths}, '(int32)10')), "
            f"Concatenate('.', Concatenate(ToString_int32(Modulo_int32({tenths}, '(int32)10')), 'K'))))")


READY = "bf_pm_ready"
# onclick statements for an opener that has the building (the panel).
PM_STORE = ([f"GetVariableSystem.Set('{READY}', Select_CString({IS_ADMIN}, '1', '0'))"]
            + [s for pm in BASE_PMS for s in (
                f"GetVariableSystem.Set('bf_pm_net_{pm}', {money_text(pm_net(pm)[0])})",
                f"GetVariableSystem.Set('bf_pm_tax_{pm}', {money_text(pm_net(pm)[1])})")])
# onclick statement for every other opener.
PM_CLEAR = [f"GetVariableSystem.Set('{READY}', '0')"]

# Shown only on the four base methods, not on the active one, and only when
# the building panel opened the menu.
PM_SHOW = (f"And(GetVariableSystem.HasValue('{READY}', '1'), And(Not(ChangeProductionMethodMenuItem.IsActive), "
           + "Or(Or(" + ", ".join(f"EqualTo_string(ProductionMethod.GetKey, '{pm}')" for pm in BASE_PMS[:2])
           + "), Or(" + ", ".join(f"EqualTo_string(ProductionMethod.GetKey, '{pm}')" for pm in BASE_PMS[2:])
           + "))))")
PM_NET_TEXT = "[GetVariableSystem.Get(Concatenate('bf_pm_net_', ProductionMethod.GetKey))]"
PM_TAX_TEXT = "[GetVariableSystem.Get(Concatenate('bf_pm_tax_', ProductionMethod.GetKey))]"


# --- Reading vanilla -------------------------------------------------------
def block_end(text: str, open_brace: int) -> int:
    """Index just past the block whose `{` is at open_brace. Skips braces in
    strings and # comments (vanilla comments do contain braces)."""
    depth, i, n, in_str = 0, open_brace, len(text), False
    while i < n:
        c = text[i]
        if in_str:
            if c == '"':
                in_str = False
        elif c == '"':
            in_str = True
        elif c == "#":
            i = text.find("\n", i)
            if i < 0:
                break
        elif c == "{":
            depth += 1
        elif c == "}":
            depth -= 1
            if depth == 0:
                return i + 1
        i += 1
    sys.exit("FAIL: unbalanced braces while reading a vanilla file")


def vanilla_type(text: str, name: str) -> str:
    m = re.search(rf"^\ttype {name} = ", text, re.M)
    if not m:
        sys.exit(f"FAIL: vanilla type {name} not found (game patch?)")
    return text[m.start():block_end(text, text.index("{", m.end()))]


def constants(text: str) -> str:
    """The file's top-level @constants, verbatim."""
    return "".join(line + "\n" for line in text.splitlines() if re.match(r"@\w+\s*=", line))


def textbox_at(block: str, after: int):
    m = re.compile(r"\n(\t+)textbox = \{").search(block, after)
    start = m.start() + 1
    return start, block_end(block, m.end() - 1), m.group(1)


def one_sub(pattern: str, repl: str, text: str) -> str:
    out, n = re.subn(pattern, lambda _: repl, text)
    if n != 1:
        sys.exit(f"FAIL: expected one match of {pattern!r} in a vanilla cell, found {n} (game patch?)")
    return out


VANILLA_UPKEEP_VIS = f'visible = "[{NOT_TRADE}]"'


def patch_row(block: str) -> str:
    """Hide vanilla's Upkeep cell for Government Administration and add ours
    beside it, same size and place."""
    start, end, ind = textbox_at(block, block.index("productivity_or_other_information = {"))
    cell = block[start:end]
    if "GetExpansionRevenueImpact(" not in cell or VANILLA_UPKEEP_VIS not in cell:
        sys.exit("FAIL: the Upkeep cell is not where expected in a vanilla row (game patch?)")
    vanilla = cell.replace(VANILLA_UPKEEP_VIS, f'visible = "[And({NOT_TRADE}, Not({IS_ADMIN}))]"')
    ours = cell.replace(VANILLA_UPKEEP_VIS, f'visible = "[{IS_ADMIN}]"')
    ours = one_sub(r'raw_text = "[^"\n]*"', f'raw_text = "#v [{NET}|K+=]#!"', ours)
    ours = one_sub(r'tooltip = "[^"\n]*"',
                   "using = tooltip_ne\n" + ind + "\ttooltipwidget = { bf_admin_roi_tooltip = {} }", ours)
    ours = one_sub(r'datacontext = "\[MapListOption\.GetBuildingData\.GetBuilding\]"',
                   'datacontext = "[MapListOption.GetBuildingData.GetBuilding]"\n'
                   + ind + '\tdatacontext = "[Building.GetState]"', ours)
    note = f"{ind}# Build Forecast: Government Administration's Upkeep cell is the net weekly value of one more level\n"
    return block[:start] + vanilla + "\n\n" + note + ours + block[end:]


H_TYPE = "MapListBuildingPanel.GetBuildingType"
H_NOT_TRADE = f'visible = "[Not(ObjectsEqual({H_TYPE}, {TRADE}))]"'
H_IS_ADMIN = f"ObjectsEqual({H_TYPE}, {ADMIN})"


def patch_header(block: str) -> str:
    """Label the Upkeep header "Net" for Government Administration.
    The click still sorts by vanilla upkeep: MapListPanel.Sort takes only the
    engine's own keys, so a sort by our figure is impossible."""
    hits = []
    for m in re.finditer(r"sort_button = \{", block):
        end = block_end(block, m.end() - 1)
        btn = block[m.start():end]
        if "Sort('profit_impact')" in btn and H_NOT_TRADE in btn:
            hits.append((m.start(), end, btn))
    if len(hits) != 1:
        sys.exit(f"FAIL: expected one Upkeep header in a vanilla header type, found {len(hits)} (game patch?)")
    start, end, btn = hits[0]
    ind = block[block.rfind("\n", 0, start) + 1:start]
    vanilla = btn.replace(H_NOT_TRADE, f'visible = "[And(Not(ObjectsEqual({H_TYPE}, {TRADE})), Not({H_IS_ADMIN}))]"')
    ours = btn.replace(H_NOT_TRADE, f'visible = "[{H_IS_ADMIN}]"')
    ours = one_sub(r'text = "BUILDING_MAP_LIST_PANEL_PROFIT_IMPACT_HEADER"', 'text = "BF_NET_HEADER"', ours)
    ours = one_sub(r'tooltip = "BUILDING_MAP_LIST_PANEL_PROFIT_IMPACT_TOOLTIP"', 'tooltip = "BF_NET_HEADER_TOOLTIP"', ours)
    note = f"{ind}# Build Forecast: the column shows net income for Government Administration; the click still sorts by upkeep\n"
    return block[:start] + vanilla + "\n\n" + note + ind + ours + block[end:]


def patch_panel(block: str) -> str:
    """Add the building's net after vanilla's Governmental Expenses."""
    i = block.index('text = "GOVERNMENTAL_EXPENSES"')
    ts = block.rfind("textbox = {", 0, i)
    ind = block[block.rfind("\n", 0, ts) + 1:ts]
    end = block_end(block, block.index("{", ts))
    t = ind + "\t"
    ours = (
        f"\n\n{ind}# Build Forecast: the building's whole weekly net\n"
        f"{ind}textbox = {{\n{t}visible = \"[{IS_ADMIN}]\"\n{t}text = \"BF_BLD_LABEL\"\n"
        f"{t}autoresize = yes\n{t}parentanchor = vcenter\n{t}align = left|nobaseline\n"
        f"{t}using = tooltip_ne\n{t}tooltipwidget = {{ bf_admin_building_tooltip = {{}} }}\n{ind}}}\n"
        f"{ind}textbox = {{\n{t}visible = \"[{IS_ADMIN}]\"\n{t}raw_text = \"@money![{B_NET}|K+=]\"\n"
        f"{t}autoresize = yes\n{t}parentanchor = vcenter\n{t}align = left|nobaseline\n"
        f"{t}using = tooltip_ne\n{t}tooltipwidget = {{ bf_admin_building_tooltip = {{}} }}\n{ind}}}"
    )
    return block[:end] + ours + block[end:]


def add_onclicks(block: str, needle: str, stmts) -> str:
    """After the one onclick line containing `needle`, add an onclick per
    statement (several onclick lines on one button all run, in order)."""
    lines = block.split("\n")
    hits = [i for i, l in enumerate(lines) if "onclick" in l and needle in l]
    if len(hits) != 1:
        sys.exit(f"FAIL: expected one onclick with {needle!r} in a vanilla type, found {len(hits)} (game patch?)")
    i = hits[0]
    ind = lines[i][:len(lines[i]) - len(lines[i].lstrip())]
    ours = [f"{ind}# Build Forecast: production method menu figures (see gen_build_forecast.py)"]
    ours += [f'{ind}onclick = "[{s}]"' for s in stmts]
    return "\n".join(lines[:i + 1] + ours + lines[i + 1:])


def row(key, expr, fmt="K+=", money=True, visible=None):
    """One tooltip line: a label from loc, the figure in raw_text."""
    icon = "@money!" if money else ""
    vis = f'\n					visible = "[{visible}]"' if visible else ""
    return f"""				flowcontainer = {{{vis}
					custom_tooltip_textbox = {{
						text = "{key}"
						minimumsize = {{ 300 -1 }}
					}}
					custom_tooltip_textbox = {{
						raw_text = "{icon}[{expr}|{fmt}]"
					}}
				}}
"""


def tooltip(name, rows):
    return f"""	type {name} = RegularTooltip {{
		blockoverride "tooltip_content" {{
			flowcontainer = {{
				direction = vertical
				minimumsize = {{ 400 -1 }}

{rows}			}}
		}}
	}}
"""


HEADER = """# GENERATED by tools/gen_build_forecast.py from the installed game's
# gui/{src}. Edit the generator, not this file; --check fails on drift.
#
# {what}
#
# THE FILENAME IS LOAD-BEARING: the engine keeps the first definition of a
# type it reads, in filename order, so this must sort before {src}.
# The @constants below are vanilla's, copied because a constant is
# file-scoped and the copied type needs them.

"""

# A tooltip line under £0.50 is noise; hide it.
def shown(expr): return gt(expr, fx(0.5))


def build_list() -> str:
    text = VANILLA_LIST.read_text(encoding="utf-8-sig")
    rows = (row("BF_ROI_CAP", DC_NEW, "+1", money=False) + row("BF_TAX", TAX, visible=shown(TAX))
            + row("BF_WASTE", WASTE, visible=shown(WASTE)) + row("BF_COST", neg(COST))
            + row("BF_PAPER", neg(PAPER), visible=shown(PAPER)) + row("BF_NET", NET))
    tip = '				custom_tooltip_textbox = { text = "BF_ROI_HEADER" }\n' + rows
    return (HEADER.format(src="map_list_panel.gui",
                          what="The \"where to build\" rows and headers, with Government Administration's\n"
                               "# Upkeep column showing the net weekly value of one more level, headed \"Net\".\n"
                               "# Build All redefines a different type (build_building_map_list_panel), so the\n"
                               "# two do not collide.")
            + constants(text)
            + "\ntypes map_list_panel_types {\n"
            + patch_row(vanilla_type(text, "construction_interaction_item_condensed")) + "\n\n"
            + patch_row(vanilla_type(text, "construction_interaction_item_full")) + "\n\n"
            + patch_header(vanilla_type(text, "construction_headers_condensed")) + "\n\n"
            + patch_header(vanilla_type(text, "construction_headers_full")) + "\n}\n\n"
            + "types bf_admin_roi_types {\n" + tooltip("bf_admin_roi_tooltip", tip) + "}\n")


def build_panel() -> str:
    text = VANILLA_PANEL.read_text(encoding="utf-8-sig")
    rows = (row("BF_BLD_CAP", CB, "1", money=False) + row("BF_BLD_BUR", BB, "1", money=False)
            + row("BF_TAX", B_TAX, visible=shown(B_TAX)) + row("BF_WASTE", B_WASTE, visible=shown(B_WASTE))
            + row("BF_COST", neg(B_COST)) + row("BF_NET", B_NET))
    tip = '				custom_tooltip_textbox = { text = "BF_BLD_HEADER" }\n' + rows
    return (HEADER.format(src="building_details_panel.gui",
                          what="The building panel's overview, with the building's whole weekly net added\n"
                               "# after Government Administration's Governmental Expenses, and its production\n"
                               "# method buttons, which store the menu's figures when they open it.")
            + constants(text)
            + "\ntypes building_panels {\n"
            + patch_panel(vanilla_type(text, "building_details_panel_overview_content")) + "\n\n"
            + add_onclicks(vanilla_type(text, "condensed_building_information_pms"),
                           "ToggleSwitchProductionMethodMenu(", PM_STORE) + "\n}\n\n"
            + "types bf_admin_panel_types {\n" + tooltip("bf_admin_building_tooltip", tip) + "}\n")


# The menu's other openers, which only clear the ready flag. (vanilla file,
# its types block, type, the opener's onclick text, our output file).
OTHER_OPENERS = [
    ("production_methods.gui", "production_methods", "buildings_production_method_item",
     "ToggleSwitchProductionMethodMenu(", "00_build_forecast_pm_screen.gui"),
    ("production_methods.gui", "production_methods", "old_buildings_production_method_item",
     "ToggleSwitchProductionMethodMenuForType(", "00_build_forecast_pm_screen.gui"),
    ("building_browser_panel.gui", "building_browser_panel_types", "building_browser_building_type_item",
     "ToggleSwitchProductionMethodMenu(", "00_build_forecast_browser.gui"),
    ("goods_state_panel.gui", "goods_state_panel", "goods_state_panel_input_output_item",
     "ToggleSwitchProductionMethodMenu(", "00_build_forecast_goods.gui"),
]


def build_openers():
    """One file per vanilla source (constants are file-scoped)."""
    by_out = {}
    for src, types_name, type_name, needle, out in OTHER_OPENERS:
        by_out.setdefault(out, (src, types_name, []))[2].append((type_name, needle))
    for out, (src, types_name, items) in by_out.items():
        text = (VANILLA_ROOT / "gui" / src).read_text(encoding="utf-8-sig")
        body = "\n\n".join(add_onclicks(vanilla_type(text, t), n, PM_CLEAR) for t, n in items)
        yield MOD / "gui" / out, (
            HEADER.format(src=src, what="Production method menu openers that have no building: they clear\n"
                                        "# Build Forecast's ready flag so the menu never shows another building's figures.")
            + constants(text) + f"\ntypes {types_name} {{\n" + body + "\n}\n")


def build_pm() -> str:
    """The production method menu's items, their tooltip swapped for ours:
    vanilla's, plus the predicted net on Government Administration's base
    methods (loc BF_PM_TOOLTIP)."""
    text = VANILLA_PM_MENU.read_text(encoding="utf-8-sig")
    block = vanilla_type(text, "production_methods_right_click_menu_item")
    old = 'tooltip = "CHANGE_PRODUCTION_METHOD_TOOLTIP"'
    if block.count(old) != 2:
        sys.exit(f"FAIL: expected 2 production method tooltips in the vanilla menu item, found {block.count(old)} (game patch?)")
    return (HEADER.format(src="switch_production_method_menu.gui",
                          what="The production method menu's items, with a tooltip that adds the predicted\n"
                               "# net income when hovering a Government Administration base method.")
            + constants(text)
            + "\ntypes production_methods_right_click {\n"
            + block.replace(old, 'tooltip = "BF_PM_TOOLTIP"') + "\n}\n")


# --- Localization -----------------------------------------------------------
# Words only, except the capacity line's two figures and the production
# method line, whose figures live in loc because a tooltip key is all the
# vanilla menu item takes.
CAP_USE = "[State.CalcTaxCapacityUsage|0]"
CAP = "[State.CalcTaxCapacity|0]"

KEYS = ["BF_ROI_HEADER", "BF_ROI_CAP", "BF_TAX", "BF_WASTE", "BF_COST", "BF_PAPER", "BF_NET",
        "BF_BLD_LABEL", "BF_BLD_HEADER", "BF_BLD_CAP", "BF_BLD_BUR",
        "BF_NET_HEADER", "BF_NET_HEADER_TOOLTIP", "BF_PM_LINE"]
# Format codes, identical in every language. No "(Forecast)" tag anywhere:
# Damien's call, 2026-12-03.
WRAP = {"BF_ROI_HEADER": ("#tooltip_header ", "#!"),
        "BF_NET": ("#bold ", "#!"),
        "BF_BLD_HEADER": ("#tooltip_header ", "#!")}

LOC = {
    "english": [
        "One more level", f"Taxation capacity ({CAP_USE} used of {CAP})",
        "Taxes collected", "Less bureaucracy waste", "Running cost", "Paper price rise", "Net",
        "Net:", "This building, per week", "Taxation capacity", "Bureaucracy",
        "Net", "Weekly net income of one more level. Sorts by upkeep.",
        "Net income: {NET} from current (taxes {TAXES})",
    ],
    "french": [
        "Un niveau de plus", f"Capacité d’imposition ({CAP_USE} utilisés sur {CAP})",
        "Impôts perçus", "Moins de gaspillage bureaucratique", "Coût de fonctionnement",
        "Hausse du prix du papier", "Net",
        "Net :", "Ce bâtiment, par semaine", "Capacité d’imposition", "Bureaucratie",
        "Net", "Revenu net hebdomadaire d’un niveau de plus. Trie par entretien.",
        "Revenu net : {NET} par rapport à l’actuel (impôts {TAXES})",
    ],
    "german": [
        "Eine Stufe mehr", f"Besteuerungskapazität ({CAP_USE} von {CAP} genutzt)",
        "Eingenommene Steuern", "Weniger Bürokratieverschwendung", "Laufende Kosten",
        "Papierpreisanstieg", "Netto",
        "Netto:", "Dieses Gebäude, pro Woche", "Besteuerungskapazität", "Bürokratie",
        "Netto", "Wöchentlicher Nettoertrag einer weiteren Stufe. Sortiert nach Unterhalt.",
        "Netto: {NET} gegenüber jetzt (Steuern {TAXES})",
    ],
    "spanish": [
        "Un nivel más", f"Capacidad tributaria ({CAP_USE} usados de {CAP})",
        "Impuestos recaudados", "Menos desperdicio burocrático", "Coste de funcionamiento",
        "Subida del precio del papel", "Neto",
        "Neto:", "Este edificio, por semana", "Capacidad tributaria", "Burocracia",
        "Neto", "Ingreso neto semanal de un nivel más. Ordena por mantenimiento.",
        "Neto: {NET} respecto al actual (impuestos {TAXES})",
    ],
    "braz_por": [
        "Mais um nível", f"Capacidade de tributação ({CAP_USE} usados de {CAP})",
        "Impostos arrecadados", "Menos desperdício burocrático", "Custo de operação",
        "Alta do preço do papel", "Líquido",
        "Líquido:", "Este edifício, por semana", "Capacidade de tributação", "Burocracia",
        "Líquido", "Renda líquida semanal de mais um nível. Ordena por manutenção.",
        "Líquido: {NET} em relação ao atual (impostos {TAXES})",
    ],
    "polish": [
        "Jeszcze jeden poziom", f"Kompetencja podatkowa (wykorzystano {CAP_USE} z {CAP})",
        "Zebrane podatki", "Mniej marnotrawstwa biurokracji", "Koszt utrzymania",
        "Wzrost ceny papieru", "Netto",
        "Netto:", "Ten budynek, na tydzień", "Kompetencja podatkowa", "Biurokracja",
        "Netto", "Tygodniowy dochód netto z kolejnego poziomu. Sortuje według utrzymania.",
        "Netto: {NET} względem obecnej (podatki {TAXES})",
    ],
    "russian": [
        "Ещё один уровень", f"Потенциал налогообложения (используется {CAP_USE} из {CAP})",
        "Собранные налоги", "Меньше бюрократических потерь", "Расходы на содержание",
        "Рост цены бумаги", "Итого",
        "Итого:", "Это здание, в неделю", "Потенциал налогообложения", "Бюрократия",
        "Итого", "Чистый недельный доход от ещё одного уровня. Сортирует по содержанию.",
        "Чистый доход: {NET} к текущему (налоги {TAXES})",
    ],
    "japanese": [
        "もう1レベル", f"課税キャパシティ（{CAP_USE} / {CAP} 使用中）",
        "徴収される税", "行政力の浪費の減少", "運営費", "紙の値上がり", "純額",
        "純額：", "この建物（週あたり）", "課税キャパシティ", "行政力",
        "純額", "1レベル追加時の週間純収入。並べ替えは維持費順。",
        "純収入：現在から {NET}（税 {TAXES}）",
    ],
    "korean": [
        "한 단계 더", f"조세 역량 ({CAP_USE} / {CAP} 사용 중)",
        "징수되는 세금", "행정력 낭비 감소", "운영 비용", "종이 가격 상승", "순액",
        "순액:", "이 건물, 주당", "조세 역량", "행정력",
        "순액", "한 단계 더 지었을 때의 주간 순수입. 유지비 기준으로 정렬됩니다.",
        "순수입: 현재 대비 {NET} (세금 {TAXES})",
    ],
    "simp_chinese": [
        "再建一级", f"征税能力（已用 {CAP_USE} / {CAP}）",
        "征收的税款", "行政浪费减少", "运营成本", "纸张涨价", "净额",
        "净额：", "该建筑，每周", "征税能力", "行政力",
        "净额", "再建一级的每周净收入。按维护费排序。",
        "净收入：较当前 {NET}（税收 {TAXES}）",
    ],
    "turkish": [
        "Bir seviye daha", f"Vergilendirme kapasitesi ({CAP_USE} / {CAP} kullanılıyor)",
        "Toplanan vergiler", "Daha az bürokrasi israfı", "İşletme maliyeti",
        "Kâğıt fiyatı artışı", "Net",
        "Net:", "Bu bina, haftalık", "Vergilendirme kapasitesi", "Bürokrasi",
        "Net", "Bir seviye daha eklemenin haftalık net geliri. Bakım giderine göre sıralar.",
        "Net gelir: mevcuda göre {NET} (vergiler {TAXES})",
    ],
}


def vanilla_pm_tooltip(lang: str) -> str:
    """Vanilla's CHANGE_PRODUCTION_METHOD_TOOLTIP in this language, as written in its .yml."""
    path = VANILLA_ROOT / "localization" / lang / f"interfaces_l_{lang}.yml"
    m = re.search(r'^\s*CHANGE_PRODUCTION_METHOD_TOOLTIP:\d*\s*"(.*)"\s*$',
                  path.read_text(encoding="utf-8-sig"), re.M)
    if not m:
        sys.exit(f"FAIL: CHANGE_PRODUCTION_METHOD_TOOLTIP not found in {path} (game patch?)")
    return m.group(1)


def loc_text(lang: str) -> str:
    texts = dict(zip(KEYS, LOC[lang]))
    assert len(LOC[lang]) == len(KEYS), lang
    lines = [f"l_{lang}:"]
    for key in KEYS[:-1]:
        pre, post = WRAP.get(key, ("", ""))
        lines.append(f' {key}:0 "{pre}{texts[key]}{post}"')
    # The production method tooltip: vanilla's header, our line, vanilla's body.
    pm_line = texts["BF_PM_LINE"].format(NET=f"#v @money!{PM_NET_TEXT}#!",
                                         TAXES=f"@money!{PM_TAX_TEXT}")
    lines.append(f' BF_PM_NET:0 "\\n{pm_line}"')
    lines.append(' BF_EMPTY:0 ""')
    vanilla = vanilla_pm_tooltip(lang)
    cut = vanilla.find("#!\\n")
    if cut < 0:
        sys.exit(f"FAIL: no header end in {lang} CHANGE_PRODUCTION_METHOD_TOOLTIP (game patch?)")
    cut += 2
    lines.append(f' BF_PM_TOOLTIP:0 "{vanilla[:cut]}'
                 f"[SelectLocalization({PM_SHOW}, 'BF_PM_NET', 'BF_EMPTY')]{vanilla[cut:]}\"")
    return "\n".join(lines) + "\n"


def outputs():
    yield OUT_LIST, build_list()
    yield OUT_PANEL, build_panel()
    yield OUT_PM, build_pm()
    yield from build_openers()
    for lang in LOC:
        yield MOD / "localization" / lang / f"build_forecast_l_{lang}.yml", loc_text(lang)


# Earlier layouts of this mod's GUI; a leftover would redefine a type twice.
RETIRED = [MOD / "gui" / "00_build_forecast_admin.gui"]


def main() -> int:
    check = "--check" in sys.argv[1:]
    for p in (VANILLA_LIST, VANILLA_PANEL, VANILLA_PM_MENU, VANILLA_PMS, VANILLA_GOODS):
        if not p.is_file():
            print(f"FAIL: {p} not found (game not installed?)")
            return 1
    stale = [p for p in RETIRED if p.exists()]
    if not check:
        for p in stale:
            p.unlink()
            print(f"removed {p.relative_to(ROOT)} (retired layout)")
        stale = []
    for path, content in outputs():
        # git's autocrlf may rewrite these to CRLF on checkout; that is not drift.
        current = (path.read_text(encoding="utf-8-sig").replace("\r\n", "\n")
                   if path.exists() else None)
        if current == content:
            continue
        if check:
            stale.append(path)
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content, encoding="utf-8-sig", newline="\n")
            print(f"wrote {path.relative_to(ROOT)} ({len(content.splitlines())} lines)")
    if stale:
        print("FAIL: stale, rerun python tools/gen_build_forecast.py: "
              + ", ".join(str(p.relative_to(ROOT)) for p in stale))
        return 1
    if check:
        print("PASS: Build Forecast generated files are current")
    return 0


if __name__ == "__main__":
    sys.exit(main())
