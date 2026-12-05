# Closed-market model of a GDP-maxing economy: spec

Draft 2026-12-04. Replaces AI prices and GDP shares as the source for
outcomes 1 (best buildings), 3 (visuals) and 4 (tech priority).
`rankings-draft.md` is the baseline it has to beat or explain.

## Question it answers

If a player always reinvests everything into construction and builds what
pays best, what building mix and prices does their market end up with,
early, mid and late? And how much GDP does each tech add in that economy?

## Version 1 scope

- One country, one market, no trade.
- **Workers are not a constraint** (Damien, 2026-12-04): peasants are an
  unlimited reserve at a fixed wage. Lens 2 comes later.
- No laws beyond one fixed default set, no companies, no states or
  infrastructure, no population growth.

## Monthly loop

1. **Production.** Each building type: its methods' outputs and inputs x
   levels x economies of scale (+1% per level from the first, cap 20)
   x the shortage penalty.
2. **Demand.** Building inputs; construction goods (points used x goods per
   point of the construction method); government building goods; pops
   spending wages and dividends on a fixed basket.
3. **Prices.** The game's formula: base x (1 + 0.75 x clamped (buy - sell) /
   min(buy, sell)), 0.25x to 1.75x base (observed: 0.011% median error).
4. **Shortage.** Supply below half of demand: output penalty 5% to 50% on
   buildings using the good, 75% if missing entirely (defines). The build
   rule avoids it.
5. **Money.** Profit = revenue - inputs - wages. Dividends are taxed; a
   share is reinvested into the investment pool. Wages are taxed (income,
   consumption). Treasury = taxes + minting. Both the treasury and the pool
   go into construction.
6. **Construction.** Money buys construction points at the current cost per
   point. Damien's build rule: fix any good near shortage first, otherwise
   build the highest expected profit per construction point at current
   prices. A variant rule mimics the AI (for validation).
7. **Methods and techs.** Each building switches to its best method at
   current prices among those unlocked. Techs arrive on a timeline
   (assumed, with a sensitivity run).

GDP each month is computed with the observed rule (value added, a loss
counting as zero, market prices).

## Inputs and where they come from

| Input | Source |
|---|---|
| Methods, goods, base prices, construction costs, tech eras | game files (parser exists) |
| Price formula, GDP rule | observed, already confirmed |
| Shortage penalty | defines |
| Wage rate | observed wage rates in the logs, one value per era [assumed fixed] |
| Pop basket (what pops buy with their income) | market buy orders in the logs minus building inputs, construction and government use |
| Tax and reinvestment rates | default laws from game files [assumed] |
| Tech timeline | Damien's rough years if given; else assumed, tested for sensitivity |

## Acceptance

- Reproduces the observed price formula exactly on logged buy/sell pairs.
- With the AI-like build rule, building shares land within a few points of
  the observed 1836-41 shares (excluding subsistence).
- With Damien's rule, the building mix over time is one Damien recognises
  from his own games.
- Each output figure traces to a named input.

## What it produces

- Building mix and prices by period, and the share of construction that
  feeds the construction loop.
- Best buildings under lens 1, with the construction-loop effect built in.
- Tech value: GDP with the tech minus GDP without it, at the date it
  arrives.

## Where version 1 (`tools/gdp_model.py`) differs

Results in `model-v1.md`. Deliberate changes from the plan above:

- **Pop basket:** the game's own buy package (wealth 15) instead of logged
  buy orders net of building use, plus a constant income standing in for
  the subsistence and urban economy the model leaves out. Both calibrated
  on the 1841 fit (36.8% of GDP misplaced with wealth 10 and no extra
  income, 25.6% with both).
- **Wage rate:** one value, Feb 1836 (257.6), not one per era.
- **Methods: prepare, then switch.** Each building type wants the best
  method at base prices and switches once the market can feed the new
  inputs; until then those inputs count as demand for the build rule,
  which builds their producers first. Choosing at today's prices made big
  producers flip-flop monthly; switching at once cut GDP by up to 85% at
  each new era under missing-input penalties.
- **Construction method:** the same: the goods of the next, cheaper
  construction method count as demand until the switch. Switching first
  stalled construction for 15 years.
- **Resource cap:** 300 levels per farm, plantation, ranch, logging, fishing,
  mining or oil type; every crop allowed (no climate).
- **Left out:** military industry, shipyards, gold (no army demand).

## Runs needed from Damien

None to build it. Everything above comes from the game files and the logs
already archived.

One run later, for validation only: a normal GDP-maxing game of his, played
as usual for about 10 in-game years with the archiver on. It shows a real
player's building mix and prices, which the model's run with his build rule
should match. Nothing AI-driven can show that.
