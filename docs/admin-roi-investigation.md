# Government Administration ROI: investigation

Idea (2026-11-29): show, per state, whether one more level of Government
Administration is net positive for the treasury, in the "where to build"
list (see Spec v1). Since 2026-12-03 (v2) the figure sits in the Upkeep
column, vanilla's Tax column is back, and the admin panel shows the whole
building's net.

**Lives in `build_forecast/`, a WIP unpublished mod (split from Build All
2026-12-02, Damien's call).** The first plan put it in Build All on the
belief that a standalone mod would conflict with it. Wrong: Build All
redefines `build_building_map_list_panel`, this redefines the row types it
contains (`construction_interaction_item_condensed` / `_full`) and the
building panel's `building_details_panel_overview_content`, so both load side
by side. Reasons to
split: a different product, and an untested feature should not put Build
All's published users at risk.

## Direction: open, decide before investing further

Whether this becomes a published mod at all is undecided. Questions to settle
(Damien, after the first admin run):

1. Does the admin figure hold up in game? If the formula misses by more than
   10% (criterion 6), the whole "forecast" idea is shakier than it looks.
2. Scope: admin only, or a build-list forecast mod (admin + infrastructure
   after queued builds, then staffing)? The demand evidence below is for the
   theme, not for admin alone.
3. Is it worth a fifth mod to maintain through every patch? Each one adds
   patch-day work and a Workshop page to keep up.
4. Name and tag. "Build Forecast" and "(Forecast) " are placeholders.

Decided 2026-12-03 (Damien): **admin only.** Infrastructure after queued
builds and staffing are simple enough for a player to work out directly, so
they are dropped, along with the Build All filter. Question 1 is answered (run
4 matched vanilla within 1.04%), and the tag is gone (no tag, CLAUDE.md).
Question 3 decided the same day (Damien): **keep it private**, not
published. Reasons: thin demand for the admin figure alone, and it redefines
vanilla types that popular UI mods also override (building panel overview,
build list rows), so a public release would bring load-order conflicts.
Revisit only if that changes; folding into Build All is the option to weigh
then, not a fifth Workshop page. The name stays a placeholder.

## Demand check (2026-12-02)

The closest comparable is Essential UI (Workshop 3019598652), a UI-only
economy mod. Among other things it put a tax capacity prognosis for Government
Administration, and infrastructure and labor prognoses, in this same build
list.

- Steam API, 2026-12-02: 3,609 current subscribers, 10,550 lifetime. For
  scale, Build All has 1,024.
- Its description supports game 1.6.2. The last update was 2025-09-12, which
  the author said was in-progress work saved before leaving the game, with no
  plans to resume.
- Comments are still asking for it: "Is there an alternative to this
  beautiful mod?" (2025-06-24), "Is it working?" (2026-03-20), "UPDATE PLS"
  (2026-05-31). The June 2025 one asked specifically for infrastructure after
  queued builds.
- One search found no maintained 1.15 replacement covering the build list.
  That search was not exhaustive.

Its subscriber count covers the whole package (market panel, state buildings
tab, alerts), so it shows demand for the theme, not for the admin figure
alone.

## Confirmed formulas

**Tax capacity penalty** (confirmed 2026-11-29, Korea 1851, game 1.15.2):

    tax collection penalty = (usage - capacity) / usage      when usage > capacity

- Evidence: Yangho state panel showed "Using 513 of 181", "-64.5% Tax
  Collection", balance -331, and no other collection modifier. (513 - 181) / 513
  = 0.647; with the displayed balance, 331 / 513 = 0.645. Display rounding
  allows 0.6436..0.6468, so the observed 0.645 fits.
  Screenshots `20261129225908_1.jpg`, `20261129225854_1.jpg`.
- Rejected: shortfall / capacity capped at 1 (the bureaucracy shape). It
  predicts -100% for Yangho.
- Vanilla source: `insufficient_tax_capacity` in
  `common/static_modifiers/00_code_static_modifiers.txt` (state_tax_collection_mult
  = -1, "scales with deficiency"); usage = population / 10,000
  (`INDIVIDUALS_TAXED_PER_TAX_CAPACITY`).

**Consequence for one more level.** If capacity is the only collection penalty,
adding dC capacity (dC <= shortfall) recovers

    uncollected x dC / shortfall

because the penalty falls by dC / usage and the penalised base is
uncollected / penalty. All inputs are GUI functions vanilla already uses:
`State.GetUncollectedTaxAmount`, `State.CalcTaxCapacity`,
`State.CalcTaxCapacityUsage`. Yangho at +10 capacity per level
(horizontal drawer cabinets): 10.8K x 10 / 331 = about 326 per week per level.

**Bureaucracy deficit** (confirmed 2026-11-29, Korea July 1866):

    tax waste and government dividends waste = min(1, (usage - production) / production)

- Evidence: top-bar tooltip showed generation 1104.5, usage parts
  618 + 377 + 208 + 10 = 1213, balance -110, and "Effects from 10% Bureaucracy
  deficit: +10% Government Dividends Waste, +10% Tax Waste". 110 / 1104.5 =
  9.96%; rounding of the parts allows 9.64..10.00%. Dividing by usage instead
  gives 8.8..9.1%, which would display as 9%. Screenshot `20261129233010_1.jpg`.
- Vanilla source: `administrative_overburden` ("100% at 2x usage to
  production"), capped by `MAX_POWER_EFFECT = 1.0`.
- One level adds +50 / +65 / +100 bureaucracy (by PM) and costs 1
  (`BUILDING_LEVEL_BUREAUCRACY_COST`; the tooltip's "208 from 208 Nationally
  Owned Building Levels" counts all state-owned levels, not only admin).
- Size in that game: one +50 level takes the waste from 9.96% to 5.28% of all
  taxes and government dividends (+65: 3.93%, +100: 0.91%). It is the
  dominant term whenever bureaucracy is in deficit.

**Capacity multiplier scales building capacity** (confirmed 2026-11-30,
Korea January 1907): Gyeonggi (capital) tooltip showed 697 = +290 from its
Government Administration, +175 from Joseon (100 base, 75 technology), and
+25% capital state, +25% Joseon (Appointed Bureaucrats). (290 + 175) x 1.5
= 697.5, shown 697. Multiplier on the base only would give 552.5. So one
level adds PM capacity x (1 + state_tax_capacity_mult). Screenshot
`20261130011741_1.jpg`.

**Per-level PM figures** (common/production_methods/07_government.txt, all
`workforce_scaled`, so they assume a fully staffed level):

| PM | Tax capacity | Bureaucracy | Paper |
|---|---|---|---|
| pm_simple_organization | 2 | 10 | 0 |
| pm_horizontal_drawer_cabinets | 10 | 50 | 10 |
| pm_vertical_filing_cabinets | 15 | 65 | 20 |
| pm_switch_boards | 30 | 100 | 20 (+5 telephones) |

Simple organization's +10 bureaucracy was missing from the first draft.

**Paper price after the new demand:** reuse Smart Treaties' price rule
(`tools/gen_smart_trade_gui.py`, confirmed 2026-10-03).

## Built 2026-11-30 (not yet run in game)

Damien chose option B: the cell shows the net weekly figure; vanilla's Tax
sort still orders by balance, and the tooltip says so.

Paths below are after the 2026-12-02 split (names were `bc_admin_*` /
`BC_ROI_*` in Build All before it).

- `build_forecast/gui/00_build_forecast_admin.gui`, generated by
  `tools/gen_build_forecast.py`: redefined `productivity_or_other_information`;
  only the Government Administration textbox changed. Retired in v2 (below).
- `build_forecast/common/script_values/bf_admin_values.txt`: per-level PM
  figures, dC, waste rate now and after, paper price factors and rise.
- `build_forecast/common/on_actions/bf_admin_on_actions.txt`: monthly store
  of the paper the administrations buy (`var:bf_gov_paper`), plus dev
  `BF_ADMIN|` debug lines.
- `build_forecast_l_*.yml` in all 11 languages (generated).

Formula as built: net = uncollected x min(dC, shortfall) / max(shortfall, 1)
+ wasted taxes x waste drop / max(waste now, 0.01) - admin expenses / levels
(capital's when the state has none) - paper price rise x (government admin
paper + this level's paper).

Assumptions the run must test: the new level uses the state's admin PMs, or
the capital's when the state has none; bureaucracy is the only tax-waste
source; `GetUnrealizedTaxesFromWaste` and `GetGovernmentExpenses` are
positive weekly amounts. Not counted: government dividends waste,
universities' paper.

**Run recipe** (one confirmation run, Korea save):
0. In the launcher playset, enable "Build Forecast (WIP) - Dev" alongside
   Build All. The mod folder is junctioned into the game's mod folder.
1. Load, unpause, let one month pass (the paper store and `BF_ADMIN|` lines
   fill on the monthly pulse). Claude reads them with `scan_logs.py`.
2. Construction, pick Government Administration. Screenshot the list, then
   hover Yangho's (or any red-balance state's) figure and screenshot the
   tooltip; same for Gyeonggi.
3. Claude checks: error.log has no line naming `bf_admin`; each tooltip line
   matches the formula from that state's panel figures; the cell equals the
   tooltip's net; other buildings show vanilla's productivity figure.
4. Criterion 6 later: queue one level in the deficit state, let it staff,
   and compare its uncollected tax with the tooltip's tax line.

## Run 1, 2026-12-03 (Spain save, October 1910)

Damien: "looks good". Read from his screenshots:

- Alta Andalucía tooltip: using 276 of 216, one more level adds 10.0; tax
  +0.85K, waste 0.00K, running cost -0.76K, paper -0.03K, net +0.05K. Cells
  and tooltip agree. No error.log line names a file or key of this mod.
- No `BF_ADMIN|` lines: the run went from 2 to 7 October, no month boundary.
  Criterion 7 still open.
- The same state's panel, 2.5 minutes later: capacity 237, not 216, with
  vertical filing cabinets (4 levels, +4% throughput: +62.4 capacity, +270.4
  bureaucracy, both equal 4 x PM x 1.04). The 21-point gap fits a switch from
  horizontal to vertical cabinets between the shots (4 x 5 x 1.04 = 20.8),
  which also fits the running cost (0.76K then, 4.34K / 4 levels after).
  Confirmed: Damien switched the production method between the two shots
  (2026-12-03). The tooltip's 216 was right for the state at the time.
- dC leaves out throughput: it said 10.0 where the level would give 10.4
  here. Left as is (4%).

Damien's calls the same day: keep vanilla's Tax column, which shows the
deficit; put the net in the Upkeep column instead; also show the building's
net in the Government Administration panel.

## v2 built 2026-12-03 (not yet run in game)

- `00_build_forecast_list.gui`: copies of vanilla's two row types with the
  Upkeep cell (`GetExpansionRevenueImpact`) hidden for Government
  Administration and the net beside it, same size and tooltip as before.
  `productivity_or_other_information` is no longer redefined, so Tax is
  vanilla again.
- `00_build_forecast_panel.gui`: a copy of
  `building_details_panel_overview_content` with "(Forecast) Net: £X" after
  Governmental Expenses, and a tooltip.
- The same file copies vanilla's two header types (`construction_headers_condensed`,
  `_full`) so the column's header reads "Net income" (since v3: "Net") for
  Government Administration. Clicking it still sorts by vanilla upkeep:
  `MapListPanel.Sort` takes only the engine's own keys, the engine dump has no
  datamodel sort, and script cannot see the money terms, so no sort by the
  net is possible. Damien's call: keep the upkeep sort, rename the header.
- Both are generated from the installed game; `gen_build_forecast.py --check`
  (run by `check_references.py`) fails when a patch changes those types.

Panel formula, whole building, at today's staffing:

| Term | Formula |
|---|---|
| Output | levels x PM output x (1 + throughput) x employment; capacity also x (1 + state mult) |
| Tax | rate x (min(usage, shortfall + its capacity) - shortfall); rate = uncollected / shortfall when there is a shortfall, else (state taxation revenue + state waste) / usage |
| Waste | taxes exposed x (waste rate without its bureaucracy - rate now); exposed = wasted / rate when there is waste, else income + poll + consumption taxes |
| Cost | `Building.GetGovernmentExpenses` |

Assumptions, unverified: `State.GetTaxationRevenue` is net of both losses;
the no-waste-today base. Both only matter in states with no shortfall, or
countries with no deficit today. Paper price effect left out (the tooltip
says so).

Acceptance criteria for v2, beside 1-8 (where 5 now reads: Tax and Upkeep
cells of every other building are vanilla's):

9. Government Administration picked: the Tax column shows the vanilla
   balance; the Upkeep column, headed "Net", shows the net, equal to the
   tooltip's net. Other buildings' header still reads Upkeep or Earnings.
   (Run 2: passed with the "Net income" header; Damien found it too long.)
10. Admin panel tooltip: its bureaucracy line equals the panel's own
    Bureaucracy output line, and its capacity line equals the panel's
    Taxation Capacity output line x the state's capacity multiplier, within
    0.1. (Run 3: pass.)
11. Admin panel, state with a shortfall: tax line = uncollected / shortfall x
    (min(usage, shortfall + capacity line) - shortfall); cost line equals
    Governmental Expenses; net = tax + waste - cost.

## Run 2, 2026-12-03 evening (same Spain save, 1 October 1910)

Damien: "looks good". His calls from it:
- Header "Net", not "Net income" (too long).
- No "(Forecast)" on hovers. The panel label keeps it.
- Hover text short: only what the player needs.
- Show the predicted net on the production method menu's hover, for the
  hovered method.

He asked why the list said one more level adds 12.5 while vanilla's "+"
hover says +10 Taxation Capacity. The +10 is the method's per-level
figure. 12.5 was that times the state's capacity multiplier (1.25 here),
but it left out throughput. At 64 levels the economies of scale alone add
+50% (capped at level 50), so one more level adds at least 10 x 1.25 x 1.5
= 18.75. The 4% we accepted in run 1 (4 levels) was the small case of the
same gap.

**Throughput scales an administration's tax capacity and paper** (confirmed
2026-12-03, Spain March 1873, Castilla la Nueva, screenshot
`20261203211426_1.jpg`): 27 levels of filing cabinets, throughput +27%
(economies of scale only). The output tooltip reads "+342.9 is due to: +10
Taxation Capacity, a multiplier of 34.29" = 27 x 1.27, and the panel's paper
input is 342. Both equal 27 x 10 x 1.27 = 342.9. So one more level there
adds 10 x (1.28 + 27 x 0.01) = 15.5 before the state multiplier.

## v3 built 2026-12-03 (not yet run in game)

- List: one more level now adds PM x capacity multiplier x (1 + throughput
  after) + levels x 1% while under level 50. Throughput comes from the
  state's administration (`GetThroughputBonusCurrent`), or for a state
  without one, the capital's less its levels x 1%. The same factor applies
  to its bureaucracy and paper. The waste and paper price-rise terms moved
  from script to the GUI so they can use it; script now gives raw inputs
  (buy and sell orders, bureaucracy produced and used).
- Header "Net"; tooltips cut to label and figure lines; lines under £0.50
  hidden; no notes.
- Production method menu (`00_build_forecast_pm.gui`, a copy of
  `production_methods_right_click_menu_item` with its tooltip swapped for
  `BF_PM_TOOLTIP`): on Government Administration's four base methods,
  except the active one, a line under the header reads "Net income: X from
  current (taxes Y)". X = tax and waste change from the capacity and
  bureaucracy change, minus the change in paper and telephones bought, with
  paper's price rise on all government paper. Wages are left out: every
  base method employs the same 500 clerks a level. Per-level figures and
  base prices are read from the installed game's files by the generator.
  `BF_PM_TOOLTIP` is each language's vanilla header + our line + vanilla's
  body, so `check_references` exempts it from the English parity check.

Unverified, to settle in run 3:
- Whether the menu has `Building` in context. Vanilla never reads it there
  (its body is one engine call). The menu is opened with the building
  (`ToggleSwitchProductionMethodMenu(Building.AccessSelf, ...)`), so it
  probably does. If not, the line is blank and error.log names it; the
  fallback is storing the figures as text from the panel's button.
- Opened from the country-wide production methods screen (no building),
  the line will fail the same way.
- Expected in Castilla la Nueva (64 levels, drawer cabinets, short by 251):
  capacity line at least +18.75 and tax about 2.5K, up from 12.5 and 1.68K
  (computed for throughput 0.50 to 0.75: 18.75 to 21.88, 2.52K to 2.94K).
- Vanilla's own "Predicted Weekly Balance ... from current" for the same
  switch should be close to our goods cost (it includes the paper price
  rise on this building only; ours adds the rise on other government
  paper).

## Run 3, 2026-12-03 night (Spain, July to August 1879)

Screenshots `20261203213723_1.jpg` to `20261203213847_1.jpg`.
- List, Castilla la Nueva (27 levels, 580 used of 616): capacity line 19.3.
  Expected 15.5 x 1.25 = 19.375 (the 1.25 is read off the panel below).
  Pass, within display rounding. Taxes collected 0.00K: correct, no
  shortfall. In August a waste line appeared (+4.38K, net +3.11K).
- Panel tooltip: capacity 428.6 = 342.9 output x 1.25 (it includes the
  state multiplier, unlike the panel's own output line; criterion 10
  amended), bureaucracy 1714.5 = the panel's +1714.5. Net +183K = 51.7 +
  161 - 29.7. The +161K waste term has not been checked against anything.
- Production method hover: the line showed with blank figures. error.log:
  "No context supplied (Use SetDataContext), wanted context of type
  'Building'". The menu has no Building in context. Fallback built below.
- No `BF_ADMIN` lines, but the logs on disk are from a later launch
  (21:39) than the screenshots, so criterion 7 is still open.
- Damien: drop "(Forecast)" everywhere, the panel label included.

## v4 built 2026-12-03 (not yet run in game)

- The building panel's production method buttons
  (`condensed_building_information_pms`) get extra onclicks: when they open
  the menu, they compute net and taxes for all four base methods and store
  them as text ("+3.1K", via FixedPointToInt, Divide_int32, Modulo_int32,
  ToString_int32, Concatenate) in `bf_pm_net_<pm>` / `bf_pm_tax_<pm>`, and
  set `bf_pm_ready` to 1 for an administration, 0 otherwise.
- The menu's other four openers (production methods screen, its old
  variant, the building browser, the state goods panel) set `bf_pm_ready`
  to 0, so a menu opened there never shows another building's figures.
- The hover line reads the stored text for the hovered method.
- Taxes collected is hidden when under £0.50, like the other lines.
- No "(Forecast)" anywhere.

### Run 4, 2026-12-03 late (Spain, July 1883): v4 passes

Screenshots `20261203215806_1.jpg` to `20261203215836_1.jpg`. Castilla la
Nueva, 67 levels, filing cabinets, 663 used of 1443 capacity.
- Active method hovered: no line. Correct.
- Standardized Filing System, opened from the panel: "Net income: -38.9K
  from current (taxes +0.0K)". Vanilla, same hover: balance -38.5K from
  current. Our goods cost is 1.04% off vanilla's. Taxes 0 is right: large
  capacity surplus and no bureaucracy deficit, so the switch buys nothing.
- Same method opened from the building browser: no line. Criterion 14 pass.
- error.log: no line names this mod.
- Still no `BF_ADMIN` lines: this launch (21:57) had not reached a month
  boundary. Criterion 7 stays open; it is dev logging only.

Acceptance criteria for v4: 13 as below, plus
14. Open the menu from the country Production Methods screen right after
    opening it from an admin panel: no net line.

Acceptance criteria for v3, beside 1-11:

12. List tooltip in Castilla la Nueva: capacity line between 18.75 and
    21.88 per the throughput the panel shows; tax line = uncollected x
    capacity line / shortfall.
13. Production method hover on a non-active base method of an admin
    building: the line shows a figure, no error.log line names BF_PM.
    For filing cabinets to standardized: net = taxes - goods, with goods
    within 25% of vanilla's balance change.

## Spec v1 (drafted 2026-11-29)

**What the player sees.** Bulk Construction, Government Administration picked,
"where to build" list. Vanilla already has a "Tax" column there: the cell
`productivity_or_other_information` in `gui/map_list_panel.gui` prints
`State.CalcTaxCapacityBalance`. v1 (option B, decided 2026-11-30) replaces
it with the net weekly value of one more level, green when positive and red
when negative, and adds a tooltip headed "(Forecast) One more level here":
the capacity line, tax recovered, waste recovered, running cost, paper price
rise, net per week, and a note that the column's sort still orders by
balance.

**Inputs, per row** (as built; GUI functions checked against the 1.15.2 dump):

| Term | Formula | Source |
|---|---|---|
| dC, capacity per new level | PM capacity (2 / 10 / 15 / 30) x (1 + state_tax_capacity_mult) x throughput gain (since v3, see above) | script `bf_admin_dc`; GUI `GetThroughputBonusCurrent` |
| Tax recovered | uncollected x min(dC, shortfall) / shortfall | `State.GetUncollectedTaxAmount`, `CalcTaxCapacityBalance` |
| Waste recovered | wasted taxes x (w_b now - w_b after) / w_b now, where w_b = min(1, (usage - production) / production); the level adds its PM's bureaucracy and costs 1 | `GetPlayer.GetUnrealizedTaxesFromWaste`; script `bf_admin_waste_now`, `bf_admin_bur_prod`, `bf_admin_bur_usage` (GUI arithmetic since v3) |
| Running cost | admin government expenses / levels in this state; capital's admin if the state has none | `State.GetBuilding('building_government_administration').GetGovernmentExpenses`, `GetPlayer.GetCapital`; script `bf_admin_levels` |
| Paper price rise | base 30 x (factor after - factor now) x (government admin paper + this level's paper), factor = 0.75 x clamp((buy - sell) / min(buy, sell)) | script `bf_admin_paper_buy`/`_sell`, monthly `var:bf_gov_paper` (GUI arithmetic since v3) |

Waste recovered differs per row only through the PM the new level would use.

**Paper price rise is in v1.** The government pays the higher price on all
the paper it already buys, not only the new level's 10. Grid (base 30, +10
paper per level, buy >= sell): the rise is 7.5% of base with 100 paper sold
in the market, 0.38% with 2000. Extra weekly cost on 50..500 paper already
bought: 112..1125 at 100 sold, 6..56 at 2000 sold. In a small market that is
the same order as the 326/wk Yangho tax gain. The GUI cannot sum the
government's paper across states (no fold over a datamodel), so v1 needs a
script value that sums admin levels x paper per level over owned states,
read in the GUI with `.ScriptValue`. Built that way, stored monthly because
summing every state per row per frame is too slow for large countries.
Fallback if it fails: `Country.GetGovernmentGoodsExpenses` / paper price,
an upper bound that also counts non-paper goods.

**Acceptance criteria**

1. Government Administration picked, a state with a capacity shortfall and
   recovered tax above running cost: the cell shows a green positive figure
   equal to the tooltip's net; the tax line equals uncollected x dC /
   shortfall to within display rounding.
2. Same, but running cost above everything recovered: red, net negative.
3. A state with no shortfall while bureaucracy is in surplus: tax and waste
   lines are 0, net is minus the running cost and paper rise.
4. Bureaucracy in deficit: every row's waste line is the same figure, and is
   zero when bureaucracy is in surplus.
5. Any building other than Government Administration: the cell shows what
   vanilla shows (productivity, or trade capacity for a trade center).
   Nothing new appears. (v2: Tax and Upkeep cells both vanilla's.)
6. After building one level in a deficit state and letting it staff up, the
   state's uncollected tax falls by the tooltip's tax line, within 10%.

7. error.log has no line naming `bf_admin`, and the monthly `BF_ADMIN|`
   lines show plausible script figures (Gyeonggi dc = PM capacity x 1.5,
   `gov_paper` > 0 if any admin uses paper).
8. The build list stays responsive with Government Administration picked
   (no visible frame drop against another building).

Checks, in order: (1) `check_references.py` type-checks every new `[...]`
chain against the refreshed dump (done: a sabotaged copy fails, the real one
passes). (2) Script values: scopes checked by hand against
`reference/script_docs`; the `BF_ADMIN|` debug lines and error.log cover the
figures. (3) GUI values cannot be logged, so
1 to 3 and 6 are screenshot recipes (run recipe above).

**Out of v1:** taxes on the new clerks' wages, government dividends waste,
universities' paper, construction cost and payback, staffing risk when the
state has no jobseekers, a Build All filter "only net-positive states".

**Resolved before coding (2026-11-30):** the multiplier scales building
capacity (Confirmed formulas). `Building.AccessProductionMethod(Arg0)` takes
a production method group (vanilla `building_details_panel.gui:3394`); the
build reads PMs in script instead (`has_active_production_method`).

**Engine dump refreshed 2026-11-30** (game 1.15.2) by Damien's debug launch;
`reference/data_types` now has the State tax functions. `script_docs` ran in
a second launch the same day (`reference/script_docs/`): every trigger and
link in `bf_admin_values.txt` is valid for the scope it runs in. Not in the dump
under the spec's earlier names: `Country.GetAverageTaxWaste` (does not
exist; the build divides by the script-side waste rate instead).

**Cost as built:** one override of a 38-line vanilla type (generated), 8 loc
keys x 11 languages, 16 script values, one monthly on_action. Build Forecast
stays at 0.01 (WIP) until the direction questions above are settled.

## Open questions

1. Not every tax is hit by the collection penalty. Yangho showed 7.36K
   collected and 10.8K uncollected; if the 64.5% penalty applied to all of it,
   collected would be about 5.94K. So about 1.4K/week is outside the penalty.
   Which tax type it is does not matter for the formula above, which works
   from the uncollected amount.
2. How other collection penalties (obstinance -50% scaled) combine with the
   capacity penalty: additive before a floor, or multiplicative. Matters only
   in states that have both. The uncollected-amount formula overstates the
   gain there if they add.
3. Resolved 2026-11-29: bureaucracy waste is linear in deficit / production
   (see Confirmed formulas). One in-game point (10% at 1.10x) plus the
   vanilla endpoint (100% at 2x); a second in-game point at a deeper deficit
   would rule out a curve between them.
4. Resolved 2026-11-30: dump refreshed to 1.15.2.
5. The paper sum is a script value (`bf_admin_gov_paper`, `every_scope_state`
   as vanilla's `je_values.txt` does), stored monthly. Unconfirmed until the
   run's `BF_ADMIN|COUNTRY` line shows a non-zero `gov_paper`.
