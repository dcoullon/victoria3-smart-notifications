# The construction-loop rule at base prices

`tools/pm_loop_check.py`, 2026-12-04. All figures at base prices, full
staffing, best method combination per era **[calc]**.

Damien's hypothesis: the simplest optimal GDP play is "always build
construction-loop inputs, unless another good's price makes its building
temporarily better".

**At base prices it does not hold as stated.** Loop buildings are among the
worst GDP per construction point. The loop is worth building for a different
reason, which gives a sharper rule.

## Findings

GDP per construction point per week:

| Era | Best building | Loop building alone | Loop building with its suppliers |
|---|---|---|---|
| 1 | tobacco 6.80 | logging camp 5.00 | logging 4.00, steel mill 1.33 |
| 2 | coffee 9.40, tobacco 6.80 | logging 5.00, iron mine 3.95 | steel mill 2.60 (36th of 39) |
| 3 | tobacco 10.80 | steel mill 1.88, glassworks 3.17 | steel mill 3.08 (40th of 43); tobacco with suppliers 6.14 |

For a loop building to tie the best non-loop one, its good would have to
sell at: wood 1.30x base (era 1) or 1.73x (era 2), iron 1.76x, steel 2.19x
(era 3), glass 3.86x. Prices cap at 1.75x, so steel, glass, tools and
explosives makers never beat a plantation at base price on GDP per point.

## Why the loop still matters

Construction goods set what a point costs. Share of a point's cost at base
price:

| Construction method | Goods |
|---|---|
| wooden (era 1) | wood 75%, fabric 25% |
| iron frame (era 2) | iron 56%, wood 22%, fabric 11%, tools 11% |
| steel frame (era 3) | steel 46%, glass 30%, tools 15%, explosives 9% |

With every construction good at 1.75x, the same money buys 43% fewer points.
That loss hits everything you build afterwards, which no per-building GDP
figure shows.

## Why plantations don't win in play

Their goods have only pop demand, which grows slowly, so building them
pushes their price down. Each stops beating a logging camp (eras 1-2) at:

| Era | Building | Price | Market then sells / buys |
|---|---|---|---|
| 1 | tobacco | 0.74x | 1.34 |
| 1 | coffee | 0.80x | 1.27 |
| 1 | dye | 0.83x | 1.22 |
| 2 | coffee | 0.65x | 1.47 |
| 2 | tobacco | 0.74x | 1.34 |
| 2 | sugar | 0.93x | 1.09 |
| 2 | sulfur | 0.94x | 1.08 |

## Proposed rule (to test in the model)

1. Fix any shortage first (output penalty up to 50% on every building using
   the good).
2. Keep every construction good at or below base price: build its chain
   until it is. Its value is points per money, not GDP.
3. Otherwise build the highest GDP per point at current prices, and stop on
   a building once its good falls below its threshold above.

That is Damien's current play (shortages, loop, highest price) with the
thresholds made explicit. What base prices cannot say is how far below base
step 2 should push construction goods: that trade (cheaper points against
GDP elsewhere) is what the closed-market model answers, by running the rule
with and without step 2 and comparing GDP after N years.
