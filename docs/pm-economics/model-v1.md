# Closed-market model v1: results

`tools/gdp_model.py`, 2026-12-04. Spec and deliberate changes:
`model-spec.md`. Every figure below comes from a run of that script
**[model run]**; assumptions are listed in its docstring and in the last
section here.

```
python tools/gdp_model.py              # four rules, mix, prices, GDP path
python tools/gdp_model.py --accept     # acceptance checks 1 to 5
python tools/gdp_model.py --techs      # tech value, all 60 techs the model uses (about 45 s)
python tools/test_gdp_model.py         # unit tests
```

Each rule runs 1836 to 1900 in about 2 seconds.

## Headline

1. **The model can't separate "loop" from "profit" yet.** Up to 1875 they
   stay within 4.7% of each other. After 1890, a 0.9% change in the wage
   rate moves 1900 GDP by up to 17% in either rule, and across 27
   assumption sets loop/profit runs from 0.73 to 2.12. Damien's "always
   feed the construction loop" rule is neither confirmed nor refuted.
2. **Cheap resource buildings first wins early, and loses late.** The
   agrarian rule (farms, plantations, ranches, logging, fishing only) leads
   until the late 1850s at market prices (+38% in 1846) and until the mid
   1880s at base prices. It stalls once every type hits its 300-level cap, and ends
   at 8% of the profit rule's 1900 GDP.
3. **The AI-like rule trails the profit rule by about 10% in 1900** (0.898
   at base settings), but ranges from 0.73 to 1.90 across the assumption
   grid.
4. **Tech values from the model differ from the AI-weighted first pass.**
   Lathe, mechanical tools and enclosure lead; several automation techs
   come out negative, because workers are free in lens 1.

## Acceptance

| Check | Result |
|---|---|
| 1. Price formula, 9 synthetic buy/sell pairs incl. zero supply/demand and clamps | all exact |
| 2. GDP counts a loss as zero | pass |
| 3. Each rule 1836-1900 under a minute | 1.3 to 2.0 s |
| 4. ai rule vs observed 1841 shares | 25.6% of GDP in a different type (half the summed gaps) |
| 5. loop vs profit | see below |

Check 4 per type, Feb 1841, modelled types only, renormalised:

| Type | Observed | Model |
|---|---|---|
| logging camp | 12.3% | 12.0% |
| textile mill | 7.8% | 0.0% |
| tobacco | 7.1% | 7.8% |
| tea | 6.3% | 6.6% |
| tooling workshop | 6.2% | 1.9% |
| iron mine | 5.6% | 14.0% |
| livestock ranch | 5.0% | 4.9% |
| paper mill | 5.0% | 4.8% |
| furniture | 4.5% | 0.0% |
| wheat | 4.4% | 7.1% |

Textiles and furniture add no value at the model's prices (revenue at or
below input cost), so they count zero.
Iron mines double. The wealth 15 basket and the constant non-modelled income
are calibrated on this check (36.8% without either, 25.6% with both).

## GDP by rule

Monthly GDP, £ millions, yearly average. Market prices / base prices.

| Year | profit | loop | ai | agrarian |
|---|---|---|---|---|
| 1836 | 0.92 / 0.85 | 0.92 / 0.85 | 0.92 / 0.85 | 0.95 / 0.94 |
| 1846 | 1.24 / 1.29 | 1.25 / 1.29 | 1.27 / 1.34 | 1.71 / 1.75 |
| 1860 | 2.62 / 3.15 | 2.67 / 3.24 | 2.71 / 3.26 | 2.15 / 5.33 |
| 1875 | 6.98 / 7.78 | 7.30 / 8.06 | 6.72 / 7.53 | 4.34 / 13.82 |
| 1890 | 24.51 / 33.60 | 25.34 / 36.45 | 22.85 / 31.13 | 6.54 / 21.25 |
| 1900 | 82.50 / 108.43 | 83.70 / 114.42 | 74.10 / 94.63 | 6.54 / 21.25 |

Market-price GDP rises when a market is starved (scarce goods sell near
1.75x); base-price GDP over-rates goods dumped at 0.25x. The agrarian rule
shows both effects, which is why the two columns diverge for it.

Growth is 90x in 64 years for the profit rule. Workers are free and
unlimited here, so the absolute path is not a forecast; only comparisons
between rules mean anything.

**Noise.** Ten runs with the wage raised 0.0% to 0.9%: through 1875 every
rule except ai moves 0.3% or less; in 1900, profit moves -0.7% to +17.3%,
loop -17.2% to +0.1%, ai -22.7% to +11.0%. Median loop/profit is 1.017 in
1860, 1.044 in 1875, 1.143 in 1890, 1.21 in 1900. Late gaps under about 20%
are inside the noise.

## Loop against profit (check 5)

- Final GDP (Dec 1900): profit 84.7M, loop 86.2M per month.
- The loop exception (another building beats the best loop building by more
  than 1.25x per point) fired on 5,254 of 11,056 levels: 19% of builds in
  1836-49, 26% in 1850-64, 11% in 1865-79, 52% in 1880-1900. Mostly
  plantations and farms early (tobacco, dye, coffee), then every farm and
  plantation type up to its cap after 1880.
- In 1865-79, 679 of 804 loop-rule builds were shortage fixes, not loop or
  exception picks: the fix rule drives the mid-game in both rules.
- Margin sweep, 1900 GDP: 1.0 gives 82.5M (identical to profit, as it
  should), 1.1 104.9M, 1.25 83.7M, 1.5 98.8M, 2.0 43.7M, always-loop
  64.2M. Not monotonic: path noise again. Always building loop goods
  regardless of profit is the one clearly bad setting.
- Share of construction points spent on buildings making the current
  construction method's goods: profit 21%, 37%, 27%, 26% for 1836-49,
  1850-64, 1865-79, 1880-1900; loop 24%, 41%, 33%, 25%.

## Money returned per point (rule "returned", 2026-12-04)

Score per construction point: (r_p x marginal profit + t_w x wages + loop
kept) / points. From the model's money split: r_p = 0.285 (dividend tax
reaching construction plus reinvestment), t_w = 0.12 (income tax reaching
construction). Marginal profit takes off the price change the new level
causes on the type's existing levels; loop kept is construction's saving on
its own goods, times (1 - r_p). Two versions:

- **returned:** the own-price correction as specified (only the type's own
  levels lose).
- **returned, netted** (`--returned-net 1`): the same price change also
  credits the other buildings that buy the good (and debits other sellers),
  since their profit returns at the same r_p.

Monthly GDP, £ millions, default settings, market / base prices:

| Year | profit | loop | returned | returned, netted |
|---|---|---|---|---|
| 1875 | 6.98 / 7.78 | 7.30 / 8.06 | 7.17 / 10.80 | 8.22 / 11.51 |
| 1890 | 24.51 / 33.60 | 25.34 / 36.45 | 18.81 / 27.13 | 48.40 / 62.23 |
| 1900 | 82.50 / 108.43 | 83.70 / 114.42 | 22.56 / 37.63 | 97.36 / 133.23 |

Against profit, ratio of GDP (median, lowest to highest):

| | 10 runs, wage +0.0% to +0.9% | 27 settings (overhead, reinvestment, resource cap) |
|---|---|---|
| returned, 1875 | 1.025 (1.022 to 1.028) | 0.94 (0.49 to 1.18), ahead in 13 |
| returned, 1900 | 0.274 (0.233 to 0.276) | 0.64 (0.21 to 1.81), ahead in 7 |
| netted, 1875 | 1.177 (1.176 to 1.178) | 1.17 (0.98 to 2.06), ahead in 24 |
| netted, 1890 | 1.864 (1.717 to 1.975) | not run |
| netted, 1900 | 1.186 (1.016 to 1.200) | 1.01 (0.80 to 3.12), ahead in 15 |
| loop, 1900 (for reference) | 1.032 (1.008 to 1.219) | 1.01 (0.73 to 2.12), ahead in 17 |

- **The netted version is the first rule that beats profit outside the
  noise:** +18% in 1875 in every wage run and in 24 of 27 settings, +71% or
  more in 1890 in every wage run. By 1900 its lead over profit is small
  and depends on the settings.
- **The version without netting loses badly late** (27% of profit's 1900
  GDP). Charging a new level for the price drop on its own type's output,
  without crediting the buyers, makes it avoid any type that is already
  large. It built 4,213 levels against profit's 10,613 and spread them
  thin, losing economies of scale. In a closed market the buyers are your
  own buildings, so that price drop is mostly a transfer.
- What each term does (5 wage runs each, 1900 median; full rule 22.56M):
  without the own-price term 56.01M, without loop kept 15.63M, without the
  wage term 66.36M; with only the profit term it reproduces the profit rule
  exactly (82.49M, 10,613 levels).
- Mix, netted, 1900: iron, coal, sulfur, oil and lead at the 300 cap, so
  mines over glass, steel and automotive (profit rule). Netted spends 40%,
  58%, 37%, 41% of construction points on construction goods in 1836-49,
  1850-64, 1865-79, 1880-1900, more than loop (24%, 41%, 33%, 25%).

## Building mix

GDP share (levels), February snapshot, top 5.

**profit**

| Year | Mix |
|---|---|
| 1845 | iron mine 13.8% (31), logging 12.0% (26), tobacco 7.2% (10), cotton 7.0% (10), silk 6.4% (14) |
| 1860 | tobacco 13.3% (48), iron mine 11.2% (56), logging 9.2% (34), cotton 7.8% (38), tooling 6.2% (23) |
| 1880 | iron mine 12.5% (256), tobacco 12.2% (141), silk 8.5% (83), tooling 7.2% (68), steel mill 6.6% (50) |
| 1900 | glassworks 9.4% (438), iron mine 9.3% (300), steel mill 5.5% (333), automotive 5.3% (218), oil rig 5.2% (300) |

**loop**

| Year | Mix |
|---|---|
| 1845 | same as profit |
| 1860 | tobacco 12.0% (42), iron mine 11.3% (58), logging 9.2% (40), cotton 7.4% (47), tooling 7.0% (23) |
| 1880 | iron mine 14.9% (300), tobacco 11.6% (132), textiles 8.8% (46), tooling 6.6% (86), lead mine 6.6% (29) |
| 1900 | iron mine 10.1% (300), glassworks 9.5% (528), oil rig 6.2% (300), automotive 5.4% (225), steel mill 4.7% (352) |

**agrarian**

| Year | Mix |
|---|---|
| 1845 | logging 18.7% (72), tobacco 16.0% (58), cotton 10.7% (33), textiles 9.6% (14), tea 5.7% (18) |
| 1860 | logging 13.1% (247), tooling 10.2% (9), banana 10.0% (132), textiles 9.5% (14), tobacco 9.0% (141) |
| 1880 | logging 16.4% (300), banana, dye 10.5% (300 each), cotton 9.2% (300), opium 8.7% (300) |
| 1900 | logging 15.9% (300), coffee 9.3%, dye 8.9%, cotton 7.8%, opium 7.5% (all 300) |

Prices against base, profit rule, 1880: clothes 1.53, furniture 1.50,
glass 1.51, wood 0.25, fabric 0.25, steel 1.02, iron 1.03, tools 0.78. In
1900: clothes 1.51, furniture 1.53, iron 1.29, glass 1.24, wood 0.38.
Consumer manufactures stay scarce in every rule; the model never builds
enough textile and furniture capacity, because per construction point a
600-point factory loses to a 200-point plantation or a mine feeding a
shortage.

## Tech value (profit rule)

GDP with the tech minus without it, 10 years after its era date, in %.
Era dates assumed 1836, 1850, 1865, 1880, 1895. Market prices / base prices.

First pass: `gdp_pct` in `tech_priority.json` as of this run (AI shares).

| Tech | Era, year | Market | Base | First pass |
|---|---|---|---|---|
| mechanical tools | 2, 1860 | +22.8 | +17.6 | +4.44 |
| lathe | 1, 1846 | +20.8 | +25.4 | +1.63 |
| compression ignition | 5, 1900 | +18.7 | +15.8 | +7.89 |
| enclosure | 1, 1846 | +13.8 | +30.0 | 0 (unlocks buildings) |
| shift work | 3, 1875 | +13.6 | +13.4 | +3.29 |
| steelworking | 1, 1846 | +13.1 | +9.9 | +6.41 |
| mechanized workshops | 2, 1860 | +12.8 | +11.3 | +2.74 |
| shaft mining | 1, 1846 | +9.3 | +8.1 | 0 (unlocks buildings) |
| watertube boiler | 2, 1860 | -10.2 | -7.4 | +2.25 |
| nitroglycerin | 2, 1860 | -11.0 | -9.8 | +1.24 |
| electric arc process | 4, 1890 | -20.6 | -10.4 | +0.51 |
| manufacturies | 1, 1846 | -23.1 | -26.7 | 0 (unlocks buildings) |

The two scores measure different things: the first pass is the % of GDP a
tech adds if every building switches; this one includes 10 years of
compounding and the construction money the switch costs. Values for 1875
and later sit inside the late-game noise above; era 1 and 2 values do not
(noise under 0.3% there).

Negative values have two causes in this model. Automation methods
(watertube boiler, atmospheric engine) save workers, worth nothing when
workers are free, and add coal demand the build rule must feed.
Manufacturies unlocks light industry; without it, construction goes to
200-point resource buildings, the same early lead the agrarian rule shows.
A worker-constrained lens 2 should reverse the first; the second is a real
lens 1 result worth testing in game.

## Weakest assumptions

1. **Late-game path noise.** Small input changes reorder thousands of
   build decisions after about 1885. Fix: average several perturbed runs
   per result, or report early and mid-game only.
2. **Method switching rule** ("prepare, then switch", at base prices). It
   decides most mid-game builds through the shortage fix, and earlier
   versions of it swung 1900 GDP by 4x. A real player's switching habits
   would settle it; the planned 10-year observer run shows them.
3. **No worker constraint.** Every automation tech scores negative or zero,
   and growth is 90x.
4. **Demand side.** Wealth 15 basket and the non-modelled income are
   calibrated on one check; no army, no luxury tiers; textiles and
   furniture lose money at the model's prices, against 7.8% and 4.5% of
   observed 1841 GDP.
5. **Money split.** 40% of taxes to non-construction and 25% of dividends
   reinvested are guesses; 1900 GDP for the profit rule runs from 9.0M to
   236.4M per month across overhead 0.2-0.6, reinvestment 0.15-0.35 and
   resource cap 150/300/none.
6. **One building per type** for economies of scale, every crop available,
   no infrastructure or market access.
