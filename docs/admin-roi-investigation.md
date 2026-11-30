# Government Administration ROI: investigation

Idea (2026-11-29): show, per state, whether one more level of Government
Administration is net positive for the treasury. Working plan: a column in
Bulk Construction's "where to build" list (`build_building_map_list_panel`),
since a standalone mod would have to override the same type and would
conflict with Build All.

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

**Bureaucracy deficit** (vanilla comment, not yet checked in game):
`administrative_overburden` adds up to 100% tax waste and government dividends
waste "at 2x usage to production", capped by `MAX_POWER_EFFECT = 1.0`. Assumed
linear: waste = min(1, (usage - production) / production). One level adds
+50 / +65 / +100 bureaucracy (by PM) and costs 1.

**Paper price after the new demand:** reuse Smart Treaties' price rule
(`tools/gen_smart_trade_gui.py`, confirmed 2026-10-03).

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
3. Bureaucracy linearity between 1x and 2x usage: one top-bar tooltip in a
   country with a deficit settles it.
4. `reference/data_types` is from 1.13 and lacks the State tax functions; they
   exist in 1.15.2 because vanilla loc calls them.
