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

Writes:
    build_forecast/gui/00_build_forecast_list.gui
    build_forecast/gui/00_build_forecast_panel.gui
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

# --- One more level here (the list) ---------------------------------------
# Tax capacity: penalty = shortfall / usage (confirmed 2026-11-29), so dC of
# new capacity recovers uncollected x min(dC, shortfall) / shortfall.
S = "State"
SHORT = mx(neg(f"{S}.CalcTaxCapacityBalance"), fx(0))
DC = sv(S, "bf_admin_dc")
TAX = div(mul(f"{S}.GetUncollectedTaxAmount", mn(DC, SHORT)), mx(SHORT, fx(1)))

# Bureaucracy waste: the taxes wasted today scale with the waste rate, so the
# level recovers wasted x (drop in rate) / (rate now). Assumes the bureaucracy
# deficit is the only source of tax waste.
WASTE = div(mul("GetPlayer.GetUnrealizedTaxesFromWaste", sv(S, "bf_admin_waste_drop")),
            mx(sv_player("bf_admin_waste_now"), fx(0.01)))

# Running cost per level: this state's administration, or the capital's when
# the state has none.
CAP_ADMIN = "GetPlayer.GetCapital.GetBuilding('building_government_administration')"
COST = sel(gt(sv(S, "bf_admin_levels"), fx(0)),
           div(f"{S}.GetBuilding('building_government_administration').GetGovernmentExpenses",
               mx(sv(S, "bf_admin_levels"), fx(1))),
           div(f"{CAP_ADMIN}.GetGovernmentExpenses",
               mx(sv_player("bf_admin_capital_levels"), fx(1))))

PAPER = sv(S, "bf_admin_paper_rise")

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
# Taxes exposed to waste = wasted / rate while there is waste; with none today,
# income + poll + consumption taxes (ASSUMPTION, unverified: only matters
# when removing the building would open a deficit).
PROD_WO = mx(sub(sv_player("bf_admin_bur_prod"), BB), fx(1))
W_WO = mn(mx(div(sub(sv_player("bf_admin_bur_usage"), PROD_WO), PROD_WO), fx(0)), fx(1))
W_NOW = sv_player("bf_admin_waste_now")
W_BASE = sel(gt(W_NOW, fx(0.001)),
             div("GetPlayer.GetUnrealizedTaxesFromWaste", mx(W_NOW, fx(0.001))),
             add(add("GetPlayer.GetIncomeTaxIncome", "GetPlayer.GetPollTaxIncome"),
                 "GetPlayer.GetConsumptionTaxIncome"))
B_WASTE = mul(W_BASE, mx(sub(W_WO, W_NOW), fx(0)))

B_COST = "Building.GetGovernmentExpenses"
B_NET = sub(add(B_TAX, B_WASTE), B_COST)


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
    """Label the Upkeep header "Net income" for Government Administration.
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


def row(key, expr, fmt="K+=", money=True):
    """One tooltip line: a label from loc, the figure in raw_text."""
    icon = "@money!" if money else ""
    return f"""				flowcontainer = {{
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


def build_list() -> str:
    text = VANILLA_LIST.read_text(encoding="utf-8-sig")
    rows = (row("BF_ROI_TAX", TAX) + row("BF_ROI_WASTE", WASTE) + row("BF_ROI_COST", neg(COST))
            + row("BF_ROI_PAPER", neg(PAPER)) + row("BF_ROI_NET", NET))
    tip = ('				custom_tooltip_textbox = { text = "BF_ROI_HEADER" }\n'
           '				custom_tooltip_textbox = { text = "BF_ROI_BALANCE" }\n'
           + rows + '				custom_tooltip_textbox = { text = "BF_ROI_NOTE" }\n')
    return (HEADER.format(src="map_list_panel.gui",
                          what="The \"where to build\" rows, with Government Administration's Upkeep cell\n"
                               "# replaced by the net weekly value of one more level. Build All redefines a\n"
                               "# different type (build_building_map_list_panel), so the two do not collide.")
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
            + row("BF_BLD_TAX", B_TAX) + row("BF_BLD_WASTE", B_WASTE)
            + row("BF_ROI_COST", neg(B_COST)) + row("BF_ROI_NET", B_NET))
    tip = ('				custom_tooltip_textbox = { text = "BF_BLD_HEADER" }\n'
           + rows + '				custom_tooltip_textbox = { text = "BF_BLD_NOTE" }\n')
    return (HEADER.format(src="building_details_panel.gui",
                          what="The building panel's overview, with the building's whole weekly net added\n"
                               "# after Government Administration's Governmental Expenses.")
            + constants(text)
            + "\ntypes building_panels {\n"
            + patch_panel(vanilla_type(text, "building_details_panel_overview_content")) + "\n}\n\n"
            + "types bf_admin_panel_types {\n" + tooltip("bf_admin_building_tooltip", tip) + "}\n")


# Tooltip labels. The figures are in the GUI above; these are words only, plus
# the capacity line, which needs no arithmetic.
CAP_USE = "[State.CalcTaxCapacityUsage|0]"
CAP = "[State.CalcTaxCapacity|0]"
DCV = "[State.MakeScope.ScriptValue('bf_admin_dc')|1]"

KEYS = ["BF_ROI_HEADER", "BF_ROI_BALANCE", "BF_ROI_TAX", "BF_ROI_WASTE",
        "BF_ROI_COST", "BF_ROI_PAPER", "BF_ROI_NET", "BF_ROI_NOTE",
        "BF_BLD_LABEL", "BF_BLD_HEADER", "BF_BLD_CAP", "BF_BLD_BUR",
        "BF_BLD_TAX", "BF_BLD_WASTE", "BF_BLD_NOTE"]
# Format codes, identical in every language. The "(Forecast) " tag goes once
# per area the mod adds to a vanilla screen: the list tooltip's header (the
# cell itself has no room) and the panel's label.
WRAP = {"BF_ROI_HEADER": ("#tooltip_header (Forecast) ", "#!"),
        "BF_ROI_NET": ("#bold ", "#!"),
        "BF_ROI_NOTE": ("#i ", "#!"),
        "BF_BLD_LABEL": ("(Forecast) ", ""),
        "BF_BLD_HEADER": ("#tooltip_header ", "#!"),
        "BF_BLD_NOTE": ("#i ", "#!")}

LOC = {
    "english": [
        "One more level here",
        f"Taxation Capacity: using {CAP_USE} of {CAP}. One more level adds {DCV}.",
        "Taxes no longer lost to low taxation capacity",
        "Taxes no longer wasted by the bureaucracy deficit",
        "Running cost (wages and paper)",
        "Paper price rise on all government paper",
        "Net per week",
        "Assumes the level is fully staffed. Sorting by this column still uses vanilla upkeep.",
        "Net:",
        "What this building earns each week",
        "Taxation capacity it provides",
        "Bureaucracy it provides",
        "Taxes it keeps from being lost to low taxation capacity",
        "Taxes it keeps from being wasted by a bureaucracy deficit",
        "Compares this state with and without the building, as staffed today. Ignores its effect on the price of paper.",
    ],
    "french": [
        "Un niveau de plus ici",
        f"Capacité d’imposition : {CAP_USE} utilisés sur {CAP}. Un niveau de plus ajoute {DCV}.",
        "Impôts qui ne sont plus perdus faute de capacité d’imposition",
        "Impôts qui ne sont plus gaspillés par le déficit de bureaucratie",
        "Coût de fonctionnement (salaires et papier)",
        "Hausse du prix sur tout le papier de l’État",
        "Net par semaine",
        "Suppose le niveau entièrement pourvu. Le tri de cette colonne suit toujours l’entretien du jeu de base.",
        "Net :",
        "Ce que ce bâtiment rapporte chaque semaine",
        "Capacité d’imposition qu’il fournit",
        "Bureaucratie qu’il fournit",
        "Impôts qu’il évite de perdre faute de capacité d’imposition",
        "Impôts qu’il évite de gaspiller par un déficit de bureaucratie",
        "Compare cet État avec et sans le bâtiment, avec ses effectifs actuels. Ignore son effet sur le prix du papier.",
    ],
    "german": [
        "Eine Stufe mehr hier",
        f"Besteuerungskapazität: {CAP_USE} von {CAP} genutzt. Eine Stufe mehr bringt {DCV}.",
        "Steuern, die nicht mehr an fehlender Besteuerungskapazität verloren gehen",
        "Steuern, die nicht mehr durch das Bürokratiedefizit verschwendet werden",
        "Laufende Kosten (Löhne und Papier)",
        "Höherer Preis für alles Papier der Regierung",
        "Netto pro Woche",
        "Setzt eine voll besetzte Stufe voraus. Die Sortierung dieser Spalte folgt weiter dem Unterhalt des Grundspiels.",
        "Netto:",
        "Was dieses Gebäude pro Woche einbringt",
        "Besteuerungskapazität, die es liefert",
        "Bürokratie, die es liefert",
        "Steuern, die es vor dem Verlust durch fehlende Besteuerungskapazität bewahrt",
        "Steuern, die es vor der Verschwendung durch ein Bürokratiedefizit bewahrt",
        "Vergleicht diesen Staat mit und ohne das Gebäude bei heutiger Besetzung. Seine Wirkung auf den Papierpreis bleibt unberücksichtigt.",
    ],
    "spanish": [
        "Un nivel más aquí",
        f"Capacidad tributaria: usando {CAP_USE} de {CAP}. Un nivel más añade {DCV}.",
        "Impuestos que ya no se pierden por falta de capacidad tributaria",
        "Impuestos que ya no se desperdician por el déficit de burocracia",
        "Coste de funcionamiento (salarios y papel)",
        "Subida del precio de todo el papel del gobierno",
        "Neto por semana",
        "Supone el nivel con plantilla completa. Ordenar por esta columna sigue usando el mantenimiento del juego base.",
        "Neto:",
        "Lo que este edificio aporta cada semana",
        "Capacidad tributaria que aporta",
        "Burocracia que aporta",
        "Impuestos que evita perder por falta de capacidad tributaria",
        "Impuestos que evita desperdiciar por un déficit de burocracia",
        "Compara este estado con y sin el edificio, con su plantilla actual. No tiene en cuenta su efecto en el precio del papel.",
    ],
    "braz_por": [
        "Mais um nível aqui",
        f"Capacidade de Tributação: usando {CAP_USE} de {CAP}. Mais um nível adiciona {DCV}.",
        "Impostos que deixam de ser perdidos por falta de capacidade de tributação",
        "Impostos que deixam de ser desperdiçados pelo déficit de burocracia",
        "Custo de operação (salários e papel)",
        "Alta do preço de todo o papel do governo",
        "Líquido por semana",
        "Supõe o nível totalmente ocupado. Ordenar por esta coluna ainda usa a manutenção do jogo base.",
        "Líquido:",
        "O que este edifício rende por semana",
        "Capacidade de tributação que fornece",
        "Burocracia que fornece",
        "Impostos que evita perder por falta de capacidade de tributação",
        "Impostos que evita desperdiçar por um déficit de burocracia",
        "Compara este estado com e sem o edifício, com a ocupação atual. Ignora seu efeito no preço do papel.",
    ],
    "polish": [
        "Jeszcze jeden poziom tutaj",
        f"Kompetencja podatkowa: wykorzystano {CAP_USE} z {CAP}. Kolejny poziom dodaje {DCV}.",
        "Podatki, których nie traci się już przez brak kompetencji podatkowej",
        "Podatki, których nie marnuje się już przez deficyt biurokracji",
        "Koszt utrzymania (płace i papier)",
        "Wzrost ceny całego papieru rządu",
        "Netto na tydzień",
        "Zakłada pełną obsadę poziomu. Sortowanie tej kolumny nadal używa utrzymania z gry podstawowej.",
        "Netto:",
        "Ile ten budynek daje co tydzień",
        "Kompetencja podatkowa, którą zapewnia",
        "Biurokracja, którą zapewnia",
        "Podatki, które ratuje przed utratą przez brak kompetencji podatkowej",
        "Podatki, które ratuje przed zmarnowaniem przez deficyt biurokracji",
        "Porównuje ten stan z budynkiem i bez niego, przy obecnej obsadzie. Pomija jego wpływ na cenę papieru.",
    ],
    "russian": [
        "Ещё один уровень здесь",
        f"Потенциал налогообложения: используется {CAP_USE} из {CAP}. Ещё один уровень добавит {DCV}.",
        "Налоги, которые больше не теряются из-за нехватки потенциала налогообложения",
        "Налоги, которые больше не теряются из-за дефицита бюрократии",
        "Расходы на содержание (зарплаты и бумага)",
        "Рост цены всей бумаги правительства",
        "Итого в неделю",
        "Предполагается, что уровень полностью укомплектован. Сортировка по этому столбцу по-прежнему идёт по содержанию из базовой игры.",
        "Итого:",
        "Что это здание приносит в неделю",
        "Потенциал налогообложения, который оно даёт",
        "Бюрократия, которую оно даёт",
        "Налоги, которые оно спасает от потерь из-за нехватки потенциала налогообложения",
        "Налоги, которые оно спасает от потерь из-за дефицита бюрократии",
        "Сравнивает эту область с этим зданием и без него при нынешнем штате. Не учитывает его влияние на цену бумаги.",
    ],
    "japanese": [
        "ここにもう1レベル",
        f"課税キャパシティ：{CAP_USE} / {CAP} 使用中。1レベル追加で {DCV} 増加。",
        "課税キャパシティ不足で失われなくなる税",
        "行政力不足で浪費されなくなる税",
        "運営費（賃金と紙）",
        "政府が買う紙すべての値上がり",
        "週あたりの純額",
        "レベルが完全に充足する前提です。この列の並べ替えは引き続きゲーム本来の維持費順です。",
        "純額：",
        "この建物が毎週もたらすもの",
        "提供する課税キャパシティ",
        "提供する行政力",
        "課税キャパシティ不足による損失から守る税",
        "行政力不足による浪費から守る税",
        "現在の雇用状況で、この建物がある場合とない場合の州を比較します。紙の価格への影響は含みません。",
    ],
    "korean": [
        "여기에 한 단계 더",
        f"조세 역량: {CAP_USE} / {CAP} 사용 중. 한 단계 더 지으면 {DCV} 증가.",
        "조세 역량 부족으로 더 이상 잃지 않는 세금",
        "행정력 부족으로 더 이상 낭비되지 않는 세금",
        "운영 비용(임금과 종이)",
        "정부가 사는 모든 종이의 가격 상승",
        "주당 순액",
        "새 단계가 완전히 채워진다고 가정합니다. 이 열의 정렬은 여전히 기본 게임의 유지비 기준입니다.",
        "순액:",
        "이 건물이 매주 가져오는 것",
        "제공하는 조세 역량",
        "제공하는 행정력",
        "조세 역량 부족으로 잃지 않게 지키는 세금",
        "행정력 부족으로 낭비되지 않게 지키는 세금",
        "현재 고용 상태로 이 건물이 있을 때와 없을 때의 주를 비교합니다. 종이 가격에 대한 영향은 무시합니다.",
    ],
    "simp_chinese": [
        "在此再建一级",
        f"征税能力：已用 {CAP_USE} / {CAP}。再建一级增加 {DCV}。",
        "不再因征税能力不足而损失的税收",
        "不再因行政力赤字而浪费的税收",
        "运营成本（工资和纸张）",
        "政府所购全部纸张的涨价",
        "每周净额",
        "假设新等级满员。按此列排序仍按原版维护费排序。",
        "净额：",
        "该建筑每周带来的收益",
        "提供的征税能力",
        "提供的行政力",
        "使税收免于因征税能力不足而损失",
        "使税收免于因行政力赤字而浪费",
        "按当前雇员情况比较该州有无此建筑的差别。不计其对纸张价格的影响。",
    ],
    "turkish": [
        "Burada bir seviye daha",
        f"Vergilendirme Kapasitesi: {CAP_USE} / {CAP} kullanılıyor. Bir seviye daha {DCV} ekler.",
        "Vergilendirme kapasitesi eksikliği yüzünden artık kaybedilmeyen vergiler",
        "Bürokrasi açığı yüzünden artık israf edilmeyen vergiler",
        "İşletme maliyeti (ücretler ve kâğıt)",
        "Devletin aldığı tüm kâğıtta fiyat artışı",
        "Haftalık net",
        "Seviyenin tam kadrolu olduğunu varsayar. Bu sütuna göre sıralama hâlâ oyunun kendi bakım maliyetine göredir.",
        "Net:",
        "Bu binanın haftalık getirisi",
        "Sağladığı vergilendirme kapasitesi",
        "Sağladığı bürokrasi",
        "Vergilendirme kapasitesi eksikliğinden kurtardığı vergiler",
        "Bürokrasi açığı yüzünden israf edilmekten kurtardığı vergiler",
        "Bu eyaleti binayla ve binasız, bugünkü kadrosuyla karşılaştırır. Kâğıt fiyatına etkisini hesaba katmaz.",
    ],
}


# The list's Upkeep header for Government Administration: label, then tooltip
# body (the tooltip's "(Forecast)" title is added by loc_text).
NET_HEADER = {
    "english": ("Net income", "Net income",
                "Weekly net income of one more level: the taxes it recovers, minus its running cost and the paper price rise. Clicking still sorts by upkeep: the game cannot sort by this figure."),
    "french": ("Revenu net", "Revenu net",
               "Revenu hebdomadaire net d'un niveau de plus : les impôts qu'il récupère, moins son coût de fonctionnement et la hausse du prix du papier. Le clic trie toujours par entretien : le jeu ne peut pas trier selon ce chiffre."),
    "german": ("Nettoertrag", "Nettoertrag",
               "Wöchentlicher Nettoertrag einer weiteren Stufe: die zurückgewonnenen Steuern abzüglich Betriebskosten und Anstieg des Papierpreises. Ein Klick sortiert weiterhin nach Unterhalt: Das Spiel kann nicht nach diesem Wert sortieren."),
    "spanish": ("Ingreso neto", "Ingreso neto",
                "Ingreso semanal neto de un nivel más: los impuestos que recupera, menos su coste de funcionamiento y la subida del precio del papel. Al hacer clic se sigue ordenando por mantenimiento: el juego no puede ordenar por esta cifra."),
    "braz_por": ("Renda líquida", "Renda líquida",
                 "Renda semanal líquida de mais um nível: os impostos que recupera, menos o custo de operação e a alta do preço do papel. Clicar ainda ordena por manutenção: o jogo não consegue ordenar por este valor."),
    "polish": ("Dochód netto", "Dochód netto",
               "Tygodniowy dochód netto z jednego poziomu więcej: odzyskane podatki minus koszt utrzymania i wzrost ceny papieru. Kliknięcie nadal sortuje według utrzymania: gra nie potrafi sortować według tej wartości."),
    "russian": ("Чистый доход", "Чистый доход",
                "Чистый недельный доход от ещё одного уровня: возвращённые налоги минус расходы на содержание и рост цены бумаги. Щелчок по-прежнему сортирует по содержанию: игра не может сортировать по этому значению."),
    "japanese": ("純収入", "純収入",
                 "レベルを1つ追加した場合の週間純収入：回収できる税から運営費と紙の価格上昇分を引いたもの。クリックすると引き続き維持費で並べ替えます。この値では並べ替えできません。"),
    "korean": ("순수입", "순수입",
               "레벨을 하나 더 늘렸을 때의 주간 순수입: 회수하는 세금에서 운영비와 종이 가격 상승분을 뺀 값입니다. 클릭하면 여전히 유지비 기준으로 정렬됩니다. 게임은 이 값으로 정렬할 수 없습니다."),
    "simp_chinese": ("净收入", "净收入",
                     "再建一级的每周净收入：收回的税款减去运营成本和纸张涨价。点击仍按维护费排序：游戏无法按此数值排序。"),
    "turkish": ("Net gelir", "Net gelir",
                "Bir seviye daha eklemenin haftalık net geliri: geri kazandığı vergiler, eksi işletme maliyeti ve kâğıt fiyatındaki artış. Tıklamak yine bakım giderine göre sıralar: oyun bu değere göre sıralayamaz."),
}


def loc_text(lang: str) -> str:
    texts = LOC[lang]
    assert len(texts) == len(KEYS), lang
    lines = [f"l_{lang}:"]
    for key, text in zip(KEYS, texts):
        pre, post = WRAP.get(key, ("", ""))
        lines.append(f' {key}:0 "{pre}{text}{post}"')
    label, title, body = NET_HEADER[lang]
    lines.append(f' BF_NET_HEADER:0 "{label}"')
    lines.append(f' BF_NET_HEADER_TOOLTIP:0 "#header (Forecast) {title}#!\\n{body}"')
    return "\n".join(lines) + "\n"


def outputs():
    yield OUT_LIST, build_list()
    yield OUT_PANEL, build_panel()
    for lang in LOC:
        yield MOD / "localization" / lang / f"build_forecast_l_{lang}.yml", loc_text(lang)


# Earlier layouts of this mod's GUI; a leftover would redefine a type twice.
RETIRED = [MOD / "gui" / "00_build_forecast_admin.gui"]


def main() -> int:
    check = "--check" in sys.argv[1:]
    for p in (VANILLA_LIST, VANILLA_PANEL):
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
