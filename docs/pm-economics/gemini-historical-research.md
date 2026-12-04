# Historical GDP drivers 1836 to 1936, checked against the game

Gemini Deep Research reply (prompt: `history-research-prompt.md`), checked
2026-12-04. Three verifier agents read the primary sources, or later papers
that reproduce their tables with page numbers. I checked the game-side claims
against the 1.15.3 files. Derived figures were recomputed in code.

**Use this file, not the raw Gemini reply.** About half of Gemini's numbers
were wrong in figure, period, measure or attribution (section 4). Section 1
gives the historical facts that survived, section 2 the game mapping,
section 3 what follows for the PM economics series.

Tags follow `insights.md`. **[sourced: X]** is a figure read in the named
source. **[secondary: X]** comes from a later paper quoting the source,
because the original was not accessible. **[calc]** was computed from
those. **[data]** was read from game files. **[unverified]** means no
source was found.

## 1. Historical facts that survived the check

Comparable units do not exist across these rows. The steam figures are
UK labour productivity, the electricity figures US manufacturing TFP, the
railway figures social savings (an upper bound, Crafts 2006 suggests
overstated by about 2x). Rank within a row, never across rows.

### Steam and railways

| Claim | Figure | Source | Check |
|---|---|---|---|
| Steam's contribution to UK labour productivity growth, % per year, by period | 1760-1800 0.01; 1800-30 0.02; 1830-50 0.20; 1850-70 0.41; 1870-1910 0.31 | [sourced: Crafts 2004, Economic Journal 114, Table 8 p. 348] | Sum of Tables 5 to 7 [calc]. Gemini's "0.56" peak is in neither version of the paper |
| Split of the 1850-70 peak | stationary 0.12, railways 0.26, steamships 0.03 | [sourced: Crafts 2004, Tables 5 to 7] | Stationary steam is 29% of the peak [calc]. Railways were the bigger part |
| US railway social saving, 1890 | agriculture 2.7% of GNP (0.6 interregional + 2.1 intraregional), presented as an upper bound; all freight 4.7%, a rough extrapolation | [secondary: Fogel 1964 p. 223, via NBER w19213 pp. 4-5] | Gemini's "4.0-10.0%" is wrong. 10% is Fishlow's 2000 critique |
| US freight social saving, 1859 | 3.7% of GNP | [secondary: Fishlow 1965 pp. 37, 52, via Herranz-Loncán 2006 Table 1] | Passenger figure not found |
| England and Wales, 1865 | freight 4.1% of GNP; passenger 2.1% or 5.8%; Hawke's preferred total about 9% | [secondary: Hawke 1970 p. 196, via Leunig 2005/2010] | Gemini's 11.0% not found |
| Mexico, 1910 | 24.9% or 38.5% of GDP (freight) | [secondary: Coatsworth 1979 p. 952, via Herranz 2006] | Confirmed. Gemini's "10-24% for Mexico and Brazil" contradicts its own table |
| Brazil, 1913 | 18.0% or 38.0% | [secondary: Summerhill 2003 p. 89] | |
| Spain | 1878: 2.4% to 6.4% (11.9% in the original Gómez Mendoza estimate); 1912: 7.0% to 18.9%, depending on the GDP series | [secondary: Herranz-Loncán 2006 Table 1, thesis via Crafts 2006] | No single figure is quotable. State the source and year |
| Market access re-estimate (US 1890) | no railroads: -60% agricultural land value; annual GNP loss 3.40% vs Fogel's comparable 2.7%, "moderately larger" | [sourced: Donaldson & Hornbeck, NBER w19213 p. 2, p. 39; QJE 2016 abstract] | Gemini's "vastly larger" is wrong |

Pattern that holds across the railway rows: the gain is largest where the
alternative transport was poor (Mexico, Brazil) and smallest where canals
and coastal shipping existed (US, Britain) [sourced, same rows].

### Electricity, the engine and the 1920s to 1930s

| Claim | Figure | Source | Check |
|---|---|---|---|
| US manufacturing TFP growth 1919-29 | 5.12% per year; 4.5% in a later re-estimate | [secondary: Kendrick 1961 Table D-1, via Field 2018 Table 1; Bakker, Crafts & Woltjer 2015 Table 4] | Gemini's "fastest decade in modern history" has no source |
| Electricity's share | David's cross-industry regression explains about half of the 5-point *acceleration* over 1909-19, not half of the growth. BCW: electrical capital 28% of 1920s manufacturing TFP growth | [sourced: David 1990 AER p. 359; BCW 2015] | Range of published views: 28% to about 50%, on different measures |
| Electric share of US factory mechanical drive | <5% 1899, about 25% 1909, >53% 1919, about 78% 1929 | [sourced: Devine 1983 JEH pp. 349, 352, 369] | 50% crossed by 1919, not 1923 as Gemini says. UK and Germany dates unverified |
| US private non-farm TFP 1929-41 | 2.31% per year raw, 2.78% cyclically adjusted (Field 2011); Field 2018: 2.80 and 3.29 | [secondary: via BCW 2015 fn 4; Field 2018] | Gemini's 1.9-2.3% is wrong; 1.87 is BCW's own figure for a different aggregate |
| Drivers of 1929-41 TFP | manufacturing, wholesale/retail and railroads above 90%; plus roads, bridges, water, sewer and hydro infrastructure | [secondary: Field 2011 Table 2.5, via Field 2018 pp. 28, 48] | Radio and R&D labs not supported as drivers |
| Aggregate TFP around 1900 | US 1899-1909: 0.9 (BCW) or 1.2 (Kendrick); UK 1873-1913: 0.45 | [secondary: BCW Table 4; Matthews, Feinstein & Odling-Smee 1982 p. 229] | Gemini's "about 1% or less" holds broadly |
| Gordon's great inventions | electricity and the internal combustion engine are the "principal" ones; TFP in 1920-70 "almost triple" 1890-1920 | [secondary: Gordon AER 2016 P&P; IMF F&D 2016] | Gordon's periods are 1890-1920 and 1920-70, not 1870-1920 |

### Market integration, health, farming, other

| Claim | Figure | Source | Check |
|---|---|---|---|
| Liverpool over Chicago wheat price gap | 57.6% 1870, 17.8% 1895, 15.6% 1912 | [sourced: O'Rourke & Williamson, NBER w7632 pp. 16-17, from Harley 1980] | Confirmed. Freight rate falls: US routes index 100 to 55, British tramp 100 to 78 (1869/71 to 1911/13). Gemini's 50-70% is wrong |
| Telegraph | Wheat, Chicago-Liverpool: shock half-life 4.2 to 1.7 weeks; efficiency gains 3.6% to 9.4% of trade value per year. Cotton: mean price gap fell by about a third, variance by more than 90% | [sourced: Ejrnæs & Persson 2010; secondary: Steinwender AER 2018, via VoxEU snippet] | Gemini's "cotton spread fell 70%" is wrong and misattributed |
| US steel rail price | $91.70 (1871) to $24.00 (1895), -73.8%; -80.8% to 1898 | [sourced: Taussig, AISA series] | [calc]. Gemini's 1867 start price unverified |
| German share of world dye output, 1913 | more than 80% of production, 90% of trade | [sourced: von Hippel, Cambridge UP] | Murmann's 85% not checked |
| Clean water, 13 US cities 1900-36 | 43% of the total mortality decline, 74% of infant, 62% of child | [sourced: Cutler & Miller, NBER w10511 pp. 14-15] | 13/30 = 43% [calc]. Gemini's "typhoid cut 80%+" is not their headline |
| US farms with tractors | 23.1% 1940, 46.9% 1950, 60.1% 1954 | [sourced: Olmstead & Rhode 2001 Table 1] | Mostly after the game ends. Gemini's 1.5-2.0% farm productivity growth unverified |
| Haber-Bosch | 2% of world fixed N in 1913, 64% in 1934; use "limited" between the wars; 3.7 Mt N in 1950 to 85 Mt in 2000 | [secondary: Morrison 1937 via an industry deck; sourced: Smil] | Volume effect mostly after 1945 |
| Schooling (Goldin & Katz) | 14.3% of US output-per-worker growth 1915-40; 13.6% over 1915-2005 | [secondary: lecture slide reproducing their table] | Gemini's period (1870-1940) and range (15-25%) both wrong |
| UK TFP around 1830-60 | 0.46 to 1.0% per year depending on the estimate | [sourced: Crafts & Harley 1992; Crafts 2019, 2020] | Gemini's textile-share claim is unsupported |
| US passes UK in total GDP | 1862; per capita 1880 | [calc on Maddison Project 2023] | Gemini's "1870s" is wrong |

Unverified, do not reuse: dynamite's 30-50% blasting cost cut, petroleum
refining TFP "3-4%" (the 3.6% in Lorant 1967 is capital productivity from
thermal cracking), every 10% and 50% adoption date in Gemini's table except
those above, and the claim that impacts follow a "power law".

## 2. Game mapping, corrected [data, game 1.15.3]

Gemini only saw production techs (my prompt's table), so its "missing"
verdicts for society-side history are mostly wrong.

| Historical technology | Game techs | Corrections to Gemini |
|---|---|---|
| Stationary steam | `atmospheric_engine` (era 2): pumps in 6 mine types; `watertube_boiler` (era 2): 5 factory types and condensing pumps in 6 mine types | Gemini right that they score high because they touch many buildings |
| Railways | `railways` (era 2): 17 automation steps (mines, logging, plantations, oil rigs, trams), plus infrastructure; `steel_railway_cars`, `electric_railway`, diesel trains under `compression_ignition` | Value is indirect: market access and freed labour. Crude score 0 |
| Steamships | `screw_frigate` (military, era 2) unlocks `pm_complex_shipbuilding` in civilian shipyards | Gemini's "only military hulls" is wrong |
| Telegraph | `electric_telegraph`: military, era 3, one modifier: war support loss from casualties -25% | No economic effect at all. A real gap against Ejrnæs & Persson and Steinwender |
| Steel | `steelworking` (era 1, unlocks steel mill), `bessemer_process` (2), `open_hearth_process` (3), `electric_arc_process` (4) | Ranks 14, 28, 38, 45 of 74 in the crude measure |
| Petroleum | `pumpjacks` unlocks the oil rig building | `distillation` and `fractional_distillation` are liquor stills and sugar: Gemini's petroleum mapping is wrong |
| Irrigation | `pumpjacks` (era 3): automatic irrigation on 10 plantation, vineyard and rubber types | This, not oil, is its #2 crude score. My own previous turn got this wrong too |
| Internal combustion | `combustion_engine` (era 4, automotive industry), `compression_ignition` (era 5) | `compression_ignition`'s #1 score comes mostly from diesel pumps in 6 mine types, plus diesel tractors, trains, engines and car mass production. Gemini credited farm mechanisation |
| Fertiliser | `improved_fertilizer` (era 3), `nitrogen_fixation` (era 4, chemical fertiliser on farms) | Ranks 11 and 18 of 74. Gemini's "huge immediate jumps" doesn't fit |
| Electricity | `electrical_generation` (era 3): power plant, electric saw mills, streetlights, fencing; `electrical_capacitors`, `steam_turbine`, `arc_welding` | Power plant scores 0 in the crude measure (building unlock) |
| Finance | `banking`, `stock_exchange` (MAPI +0.10), `corporate_charters`, `joint_stock_companies`, `investment_banks`, `central_banking`, `mutual_funds`, `modern_financial_instruments` | Gemini mapped finance to `centralization` and `central_planning`: wrong |
| Public health | `modern_sewerage` (era 2: infrastructure from population, construction), `medical_degrees`, `pharmaceuticals`, `malaria_prevention`, `antibiotics` | Gemini mapped it to `urban_planning`: wrong |
| Schooling | `academia` (education access) | Gemini mapped it to `tech_bureaucracy`: wrong |
| Roads | `paved_roads` (era 5: infrastructure from car consumption) | Not in Gemini's mapping |

Crude ranks are from `history-research-prompt.md`'s table, 74 techs, 45 with
a positive score.

## 3. What this means for the PM economics series

**The comparison can only be about timing and rough order, never one
ranked list.** The published measures differ in country, period and
denominator (section 1). What history supports, with sources:

1. Railways first. Railways contributed more than stationary steam to UK
   growth at steam's 1850-70 peak (0.26 vs 0.12 points), and the gain was
   largest where other transport was poor.
2. Electricity and internal combustion drove the 1920s to 1930s. US factory
   drive was more than half electric by 1919. Manufacturing TFP ran at about
   5% a year in the 1920s.
3. Fertiliser at scale, tractors and diesel came mostly after 1936.
4. Market integration (railways, steamships, telegraph) was a large part of
   the 19th century gain and works through prices, not factory output.

How each point maps to a game measure:

- **Railways (1, 4):** the crude measure gives 0, by construction. The
  matching game measure is GDP gained when a state's market access rises,
  via local prices (the MAPI section of `insights.md`). Prediction from
  history: the gain is large where infrastructure binds and small where it
  doesn't. Needs a state below 100% market access in the observer data.
- **Stationary steam (1):** `atmospheric_engine` and `watertube_boiler` rank
  3 and 5 on the crude measure, mostly through mine pumps. History puts
  stationary steam below railways. Recheck on the level-weighted ranking
  before calling it overvalued: mines may hold few levels.
- **Electricity (2):** the power plant scores 0 in the crude measure, and
  electricity's effect in the game runs through methods that consume the
  electricity good, unlocked by other techs. It needs the construction view
  (GDP per construction point including the power plant) before any verdict.
- **Late techs (3):** diesel, tractors and chemical fertiliser sit in eras 4
  and 5 [data], which matches history's timing. `compression_ignition` at #1
  is a statement about one level of each building; whether it is "too strong"
  depends on the weighted ranking and on how late it is reached in play.
- **Telegraph (4):** a clean finding for a post. History measures real
  market efficiency gains from the telegraph (3.6% to 9.4% of trade value a
  year for transatlantic wheat). The game gives it none: one military
  modifier [data].
- **Automation:** labour-saving techs add GDP only when freed workers move to
  better jobs. That matches `insights.md`'s automation rule. The historical
  case (farm labour moving to industry) is structural change, not the
  machine itself.

On Damien's yardstick:

- Criterion (a), the biggest game gains matching history, should be stated
  as timing and order: railways and market integration early, electricity
  and the engine late.
- Criterion (b), meaningful differences between techs, has support: steam's
  contribution varied 20-fold across periods in the same economy (0.02 vs
  0.41 points). How concentrated impact was across all inventions is not
  measured in any source checked here.

## 4. Gemini errors, for reference

Wrong or misattributed:

- Steam peak 0.56.
- US railway range 4-10%.
- UK railway upper bound 11%.
- Mexico and Brazil at 10-24%.
- Donaldson and Hornbeck "vastly larger".
- Field's 1.9-2.3%.
- Electricity "half of growth" (it was half of the acceleration).
- US electric drive at 50% in 1923.
- Refining TFP.
- Goldin and Katz's period and range.
- Freight falls of 50-70%.
- The telegraph cotton figure.
- US GDP overtaking the UK in the 1870s.
- Every game mapping for finance, health, schooling and petroleum.
- `pumpjacks` as oil.
- The "only military hulls" claim.

Every invented adoption date is unverified.

Not accessed by the verifiers (paywalled or scanned):

- Kendrick 1961, Field 2011, Gordon 2016.
- Enos 1962, Goldin and Katz 2008, Temin 1964.
- Allen 1981, Murmann 2003, Smil 2001's tables.
- Devine's Table 3.
- Fogel, Fishlow, Hawke and Summerhill's books.

Figures from these rest on later papers quoting them, tagged
**[secondary]** above.
