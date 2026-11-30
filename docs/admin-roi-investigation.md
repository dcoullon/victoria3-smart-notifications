# Government Administration ROI: investigation

Idea (2026-11-29): show, per state, whether one more level of Government
Administration is net positive for the treasury. Working plan: part of Bulk
Construction, on vanilla's existing "Tax" cell in the "where to build" list
(see Spec v1). A standalone mod would have to override the same list and
would conflict with Build All.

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

**Paper price after the new demand:** reuse Smart Treaties' price rule
(`tools/gen_smart_trade_gui.py`, confirmed 2026-10-03).

## Spec v1 (drafted 2026-11-29)

**What the player sees.** Bulk Construction, Government Administration picked,
"where to build" list. Vanilla already has a "Tax" column there: the cell
`productivity_or_other_information` in `gui/map_list_panel.gui` prints
`State.CalcTaxCapacityBalance`. v1 keeps that number, so vanilla's
`tax_capacity_balance` sort still matches what is shown, and adds:

- the number turns green when +1 level is net positive for the treasury, red
  when net negative, and stays neutral when the state has no shortfall and
  bureaucracy is not in deficit;
- a tooltip, headed "(Build All) +1 level", with four lines and a total:
  tax recovered, waste recovered, running cost, paper price rise, net per
  week.

Decision for Damien: showing the net figure in the cell instead is clearer
but breaks the sort, which would still order by balance. Recommended: colour
plus tooltip.

**Inputs, per row** (all GUI functions vanilla already calls in 1.15.2):

| Term | Formula | Source functions |
|---|---|---|
| dC, capacity per new level | PM value (2 / 10 / 15 / 30) x (1 + state_tax_capacity_mult) | `Building.AccessProductionMethod`, `State.GetModifier` |
| Tax recovered | uncollected x min(dC, shortfall) / shortfall | `State.GetUncollectedTaxAmount`, `CalcTaxCapacityBalance` |
| Waste recovered | waste amount x (w_b now - w_b after) / average waste, where w_b = min(1, (usage - production) / production) and the level adds bureaucracy (+50 / +65 / +100) and costs 1 | `GetPlayer.GetPowerIncome('bureaucracy')`, `GetPowerDelta('bureaucracy')`, `GetUnrealizedTaxesFromWaste`, `GetAverageTaxWaste` |
| Running cost | admin government expenses / levels in this state; capital's admin if the state has none | `State.GetBuilding('building_government_administration')`, `Building.GetGovernmentExpenses`, `GetExpansionLevel`, `GetPlayer.GetCapital` |

| Paper price rise | dp x (government paper bought + this level's paper), where dp = base x 0.75 x added / sell orders while buy >= sell (base x 0.75 x added x sell / buy^2 below), capped at +75% | Smart Treaties' price rule; market paper orders; government paper volume from a script value (below) |

Waste recovered is the same for every row (country-wide), so it is computed
once, not per row.

**Paper price rise is in v1.** The government pays the higher price on all
the paper it already buys, not only the new level's 10. Grid (base 30, +10
paper per level, buy >= sell): the rise is 7.5% of base with 100 paper sold
in the market, 0.38% with 2000. Extra weekly cost on 50..500 paper already
bought: 112..1125 at 100 sold, 6..56 at 2000 sold. In a small market that is
the same order as the 326/wk Yangho tax gain. The GUI cannot sum the
government's paper across states (no fold over a datamodel), so v1 needs a
script value that sums admin levels x paper per level over owned states,
read in the GUI with `.ScriptValue`. Whether a script value can iterate states
that way is unverified; fallback is `Country.GetGovernmentGoodsExpenses` /
paper price, an upper bound that also counts non-paper goods.

**Acceptance criteria**

1. Government Administration picked, a state with a capacity shortfall and
   recovered tax above running cost: balance shows green; tooltip net is
   positive and its tax line equals uncollected x dC / shortfall to within
   display rounding.
2. Same, but running cost above everything recovered: red, net negative.
3. A state with no shortfall while bureaucracy is in surplus: neutral colour,
   tooltip says nothing is recovered and shows the cost.
4. Bureaucracy in deficit: every row's waste line is the same figure, and is
   zero when bureaucracy is in surplus.
5. Any building other than Government Administration: the cell shows what
   vanilla shows (productivity, or trade capacity for a trade center).
   Nothing new appears.
6. After building one level in a deficit state and letting it staff up, the
   state's uncollected tax falls by the tooltip's tax line, within 10%.

Checks, in order: (1) `check_references.py` type-checks every new `[...]`
chain against the dump (the State tax functions need adding to
`reference/data_types` first, or the check fails on them). (2) No debug_log
route exists for GUI values, so criterion 6 is a screenshot recipe: tooltip
before, uncollected after. (3) One confirmation run carries 1, 2, 4 and 6
together, plus the capital capacity-multiplier check.

**Out of v1:** taxes on the new clerks' wages, construction cost and payback, staffing risk when the state
has no jobseekers, a Build All filter "only net-positive states".

**Unverified before coding:**
- what `Building.AccessProductionMethod` takes as its argument (the refreshed
  dump answers it);
- whether `state_tax_capacity_mult` scales building capacity or only the base
  100. Test: hover the underlined capacity number in the capital's state
  panel. The capital always carries `capital_state` (+25%), so the test works
  whatever the laws (Korea's traditionalism -25% and isolationism +25% may
  cancel elsewhere). Pass/fail: total = (100 + buildings + techs) x (1 + mult)
  means it scales buildings; total = 100 x (1 + mult) + buildings means it
  does not.

**Refreshing the engine dump** (`reference/data_types`, still 1.13): launch
with `-debug_mode` (Steam launch options; debug mode disables achievements
for that session), press `~`, run `dump_data_types` and `script_docs`. Files
land in `Documents/Paradox Interactive/Victoria 3/logs/` (OneDrive Documents
on this machine); Claude copies them in.

**Cost:** one override of a 38-line vanilla type in Build All's `00_` file,
about 10 loc keys x 11 languages, no script. Bump Build All by 0.01 once
criterion 6 passes.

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
4. `reference/data_types` is from 1.13 and lacks the State tax functions; they
   exist in 1.15.2 because vanilla loc calls them. Refresh steps above.
5. Whether a script value can sum admin levels over owned states (needed for
   the paper term).
