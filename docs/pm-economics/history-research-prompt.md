# Prompt for Gemini Deep Research: which technologies drove GDP growth, 1836 to 1936

Copy everything below the line into Gemini Deep Research. The table at the end
comes from `python tools/pm_economics_explore.py tech` (game 1.15.3,
2026-12-04).

---

## Who I am and why I'm asking

I'm analysing the economy of Victoria 3, a grand strategy game set from 1836
to 1936. I am measuring, from the game's own data files, how much GDP each
technology adds in the game. I want to compare that ranking with economic
history: which real technologies produced the largest increases in GDP over
the same century, and when.

My working assumption, which you should test rather than accept: a good
historical game should (a) give the biggest GDP gains to the technologies that
gave the biggest gains in history, and (b) make techs differ enough in impact
that choosing between them matters. If the literature says (a) is the wrong
yardstick, for example because no single invention can be credited with a
measurable share of GDP, tell me and propose the yardstick economists would
use.

## What I need from you

### 1. Historical ranking of technologies by GDP impact, 1830 to 1940

For each major technology or cluster (candidates below, add any I missed),
report:

- When it was invented, when it reached 10% and 50% adoption in its sector in
  the leading economy (Britain, then the US), and in at least one follower
  (Germany, France, Japan, Russia or a Latin American country).
- Its measured contribution to growth, in the form economists actually
  publish: contribution to labour productivity growth or TFP growth in
  percentage points per year, social savings as a share of GDP, or
  growth-accounting shares. Give the period each figure covers.
- How much of the effect came from direct productivity in the sector using
  it, and how much from indirect effects: lower transport and communication
  costs, market integration, trade, urbanisation, new industries.
- The lag between invention and measurable GDP effect.
- Whether the effect showed up in world GDP or only in leader countries.

Candidates: stationary steam engine (low then high pressure), railways,
steamships (iron and steel hulls, screw propeller, compound engine),
telegraph and submarine cable, Bessemer and open-hearth steel, machine tools
and interchangeable parts, mechanised textiles (late diffusion), coal mining
technology, chemical fertiliser (guano, superphosphate, Haber-Bosch), farm
mechanisation (reaper, thresher, tractor), refrigeration and canning,
industrial chemistry (dyes, explosives), electricity (generation, motors,
factory electrification), internal combustion engine and motor vehicles,
petroleum, telephone and radio, public health and sanitation, mass schooling,
organisational and financial innovations (joint stock companies, banking,
stock exchanges).

### 2. The time profile

A decade-by-decade view, 1830s to 1930s: which technologies drove most of
the productivity growth in Britain, the US, and the world in each decade.
I need to know whether the big jumps were early (steam, rail) or late
(electricity, internal combustion), and how big the gap between the top
technology and the median one was.

### 3. Comparison with the game

The table below lists the game's production technologies with their era (1 to
5, covering 1836 to 1936 in order; the game assigns no calendar years), their
research cost, and my first crude GDP measure. For each historical technology
in section 1, map it to the game tech id(s) that represent it, or say none
exists. Then flag:

- Historical heavyweights the game undervalues or represents only
  indirectly.
- Game techs that score high but had small or late real-world effects.
- Mismatches in timing: the game's era against the real adoption period.

Read the game measure correctly before comparing:

- In the game, a technology unlocks production methods, which change the
  inputs, outputs and staff of one level of a building. My measure is the GDP
  gained per building level, summed over every building the tech touches,
  per 10,000 research points, at the game's base prices. GDP in the game is
  value added (output value minus input value at market prices).
- It counts one level of each affected building, so it favours techs that
  touch many buildings and ignores how many levels a real economy has of each.
  The next step weights it by the building levels players actually have,
  which is closer to a growth-accounting weight. Say which historical figure
  is comparable to each of the two versions.
- Techs that unlock a new building type score 0, and so do techs whose effect
  is indirect. Railways in the game unlock labour-saving methods (fewer
  workers for the same output) and infrastructure, which raises market
  access and so lowers local price distortions. None of that shows up in this
  measure. Tell me how economic historians quantify the market-integration
  effect of railways and steamships (price convergence, social savings,
  market access elasticities), so I can build the matching game measure.
- Labour-saving techs add no GDP in a building unless the freed workers find
  other work. Tell me how the literature handles this for mechanisation
  (released farm labour moving to industry).

### 4. Evidence against

For every ranking claim, list the strongest counter-evidence or dissenting
estimate. The literature disagrees on several of these (for example how large
the railway's social saving was, or how fast steam and electricity raised
productivity). Show the range of published estimates, not one number.

## Sourcing rules

- Prefer primary academic sources and name them precisely: author, title,
  journal or publisher, year, and the table or page the figure comes from.
  Examples of the level I want: Crafts on steam and British growth, Fogel and
  Fishlow on US railways, the later social-savings work on other countries,
  David on electrification and the dynamo, Field on 1930s TFP, Gordon on the
  great inventions, Mokyr, O'Rourke and Williamson on market integration,
  Broadberry, the Maddison Project Database for GDP series.
- Give the date of every figure and the period it measures.
- If a figure only appears on aggregator, encyclopedia or blog sites, mark it
  unverified.
- Label every number as either reported by a source (name it) or derived by
  you (show the calculation).
- If something is unknown or disputed, say so rather than picking a number.

## Output format

1. A one-page summary: the five technologies with the largest measured GDP
   impact over 1836 to 1936, with the size and timing of each, and how
   unequal the impacts were.
2. The full table from section 1, as CSV with these columns: technology,
   invention year, adoption 10% leader, adoption 50% leader, follower and its
   adoption, effect measure, value or range, period covered, direct or
   indirect, source, confidence (high, medium, low).
3. The decade-by-decade view from section 2.
4. The mapping to game tech ids from section 3, as CSV: historical
   technology, game tech ids, game era, real adoption period, verdict
   (matches, undervalued, overvalued, missing, indirect only), one-line reason.
5. Section 4's counter-evidence, per claim.
6. Your answer on whether my yardstick is the right one.

## Game technology table

Columns: tech id, era, research cost (RP), GDP per level summed over
buildings at base prices (only gains counted, losses set to 0), same per
10,000 RP, number of output-changing production methods unlocked (some lose
GDP), number of automation (labour-saving) methods, building types
unlocked.

| Tech id | Era | RP cost | GDP per level | GDP per 10k RP | Output methods | Automation methods | Unlocks buildings |
|---|---|---|---|---|---|---|---|
| compression_ignition | 5 | 17500 | 7150 | 4086 | 12 | 0 |  |
| pumpjacks | 3 | 12500 | 4560 | 3648 | 10 | 0 | oil_rig |
| watertube_boiler | 2 | 10000 | 3170 | 3170 | 7 | 5 |  |
| combustion_engine | 4 | 15000 | 3600 | 2400 | 3 | 0 | automotive_industry |
| atmospheric_engine | 2 | 10000 | 1850 | 1850 | 6 | 0 | motor_industry |
| nitroglycerin | 2 | 10000 | 1790 | 1790 | 7 | 0 |  |
| mechanized_workshops | 2 | 10000 | 1730 | 1730 | 4 | 1 |  |
| mechanical_tools | 2 | 10000 | 1530 | 1530 | 5 | 0 |  |
| dynamite | 3 | 12500 | 1760 | 1408 | 8 | 0 |  |
| chemical_bleaching | 2 | 10000 | 1300 | 1300 | 2 | 0 |  |
| improved_fertilizer | 3 | 12500 | 1500 | 1200 | 6 | 0 |  |
| lathe | 1 | 7500 | 850 | 1133 | 3 | 0 |  |
| screw_frigate | 2 | 10000 | 1100 | 1100 | 1 | 0 |  |
| steelworking | 1 | 7500 | 800 | 1067 | 2 | 0 | steel_mill |
| vulcanization | 3 | 12500 | 1300 | 1040 | 2 | 0 |  |
| artillery | 1 | 7500 | 750 | 1000 | 2 | 0 |  |
| rifling | 2 | 10000 | 900 | 900 | 1 | 0 |  |
| nitrogen_fixation | 4 | 15000 | 1300 | 867 | 6 | 0 |  |
| shell_gun | 2 | 10000 | 800 | 800 | 2 | 0 |  |
| electrical_generation | 3 | 12500 | 950 | 760 | 3 | 0 | power_plant |
| gantry_cranes | 3 | 12500 | 950 | 760 | 3 | 0 |  |
| breech_loading_artillery | 3 | 12500 | 950 | 760 | 1 | 0 |  |
| electrical_capacitors | 4 | 15000 | 1100 | 733 | 2 | 1 |  |
| plastics | 4 | 15000 | 1000 | 667 | 1 | 0 |  |
| bolt_action_rifles | 4 | 15000 | 1000 | 667 | 1 | 0 |  |
| fractional_distillation | 2 | 10000 | 610 | 610 | 4 | 0 |  |
| electric_railway | 4 | 15000 | 900 | 600 | 4 | 0 |  |
| bessemer_process | 2 | 10000 | 450 | 450 | 1 | 0 |  |
| automatic_machine_guns | 4 | 15000 | 600 | 400 | 1 | 0 |  |
| baking_powder | 2 | 10000 | 400 | 400 | 1 | 0 |  |
| repeaters | 3 | 12500 | 500 | 400 | 1 | 0 |  |
| art_silk | 4 | 15000 | 600 | 400 | 1 | 0 |  |
| distillation | 1 | 7500 | 250 | 333 | 2 | 0 |  |
| rotary_valve_engine | 3 | 12500 | 390 | 312 | 1 | 8 |  |
| canneries | 2 | 10000 | 300 | 300 | 2 | 0 |  |
| intensive_agriculture | 2 | 10000 | 275 | 275 | 6 | 0 | chemical_plant, explosives_factory |
| arc_welding | 5 | 17500 | 450 | 257 | 2 | 0 |  |
| open_hearth_process | 3 | 12500 | 300 | 240 | 1 | 0 |  |
| vacuum_canning | 3 | 12500 | 300 | 240 | 1 | 0 |  |
| radio | 4 | 15000 | 340 | 227 | 2 | 0 |  |
| mechanized_farming | 4 | 15000 | 325 | 217 | 6 | 0 |  |
| crystal_glass | 2 | 10000 | 200 | 200 | 1 | 0 |  |
| steam_turbine | 4 | 15000 | 250 | 167 | 1 | 0 |  |
| oil_turbine | 5 | 17500 | 270 | 154 | 1 | 0 |  |
| electric_arc_process | 4 | 15000 | 200 | 133 | 1 | 0 |  |
| steam_donkey | 3 | 12500 | 0 | 0 | 1 | 6 |  |
| dough_rollers | 5 | 17500 | 0 | 0 | 0 | 1 |  |
| percussion_cap | 2 | 10000 | 0 | 0 | 0 | 0 | munition_plant |
| railways | 2 | 10000 | 0 | 0 | 0 | 17 |  |
| conveyors | 4 | 15000 | 0 | 0 | 0 | 7 |  |
| gunsmithing | 1 | 7500 | 0 | 0 | 0 | 0 | arms_industry, artillery_foundry |
| mobile_armor | 5 | 17500 | 0 | 0 | 1 | 0 |  |
| urban_planning | 1 | 7500 | 0 | 0 | 1 | 0 |  |
| automatic_bottle_blowers | 4 | 15000 | 0 | 0 | 1 | 0 |  |
| central_planning | 4 | 15000 | 0 | 0 | 1 | 0 |  |
| aniline | 3 | 12500 | 0 | 0 | 0 | 0 | synthetics_plant |
| pasteurization | 4 | 15000 | 0 | 0 | 3 | 0 |  |
| military_aviation | 4 | 15000 | 0 | 0 | 1 | 0 |  |
| rubber_mastication | 3 | 12500 | 0 | 0 | 0 | 0 | rubber_plantation |
| prospecting | 1 | 7500 | 0 | 0 | 0 | 0 | gold_mine, gold_field |
| manufacturies | 1 | 7500 | 0 | 0 | 0 | 0 | food_industry, textile_mill, furniture_manufactory, glassworks +2 more |
| enclosure | 1 | 7500 | 0 | 0 | 0 | 0 | rye_farm, wheat_farm, rice_farm, maize_farm +12 more |
| tech_bureaucracy | 1 | 7500 | 0 | 0 | 0 | 0 | government_administration |
| telephone | 4 | 15000 | 0 | 0 | 0 | 0 | electrics_industry |
| steel_railway_cars | 3 | 12500 | 0 | 0 | 0 | 0 |  |
| steel_frame_buildings | 3 | 12500 | 0 | 0 | 1 | 0 |  |
| shaft_mining | 1 | 7500 | 0 | 0 | 0 | 0 | coal_mine, iron_mine, lead_mine, sulfur_mine +1 more |
| central_archives | 2 | 10000 | 0 | 0 | 1 | 0 |  |
| field_works | 2 | 10000 | 0 | 0 | 1 | 0 |  |
| urbanization | 1 | 7500 | 0 | 0 | 0 | 0 | construction_sector |
| navigation | 1 | 7500 | 0 | 0 | 0 | 0 | shipyard, whaling_station |
| centralization | 1 | 7500 | 0 | 0 | 1 | 0 |  |
| threshing_machine | 3 | 12500 | 0 | 0 | 5 | 0 |  |
| flash_freezing | 5 | 17500 | 0 | 0 | 2 | 0 |  |
