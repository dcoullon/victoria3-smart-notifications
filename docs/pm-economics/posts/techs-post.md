# Draft: techs post (r/victoria3)

Image: `techs.png`. Data: `techs.json`, from `python tools/pm_post_techs.py`.

---

**Title:** Which techs add the most GDP through production methods ? Scored on every building, and on a real 1836-1901 campaign (1.15)

I wanted to know which techs actually move GDP, so I scored every tech that unlocks a better production method. The score is the % of GDP the tech adds once every building it improves has switched.

The math is simple: for each building the tech improves, take the gain of the new method (value added per level), divide by what that building made before, and multiply by that building's share of your GDP. Then add it up over buildings.

The catch is that the answer depends on what you built and on your prices. A tech that improves steel mills adds nothing if you have no steel mills, and more output of a good you already flood is worth little. So the chart has 2 versions:

- **Orange dots: every building type counted equally, at base prices.** This shows how big the step is, whatever you built.
- **Blue bars: my Khalsa Raj campaign, with its own buildings and market prices.** I logged every building every year with an observer mod. For each era I used the median year my buildings first ran a method from that era (1845 for era 1, 1868 for era 2, 1888 for era 3). I haven't reached era 4 and 5 methods yet, so those use 1901, where my save is now.

[techs.png]

What stands out:

1) **Steelworking and mechanical tools are the early priorities.** +7.7% and +5.8% in my campaign, through saw mills on logging camps and tooling workshops (plus ranches and paper mills for mechanical tools). Logging camps were 10.5% of my GDP in 1845. Part of that was already from saw mills, so the real gain sits between +4.6% and +7.7% for steelworking (and +4.4% to +6.4% at base prices for mechanical tools).

2) **Pumpjacks looks like the biggest tech at base prices, but not at mine.** +10.6% with equal weights, through automatic irrigation on plantations (opium, tea, silk, cotton and more). The plantations it improves were 21% of my GDP in 1888, but at my prices it drops to +4.8%: tea was far below base (my buildings make over 70% of the tea in my market), so irrigating tea adds nothing once you pay for the engines. None of my buildings ran automatic irrigation by 1901, which turns out to be less of a mistake than I thought.

3) **What you built matters as much as the tech.** Compression ignition is +8.4% with equal weights but +3.8% for me, because mines were only 6% of my GDP in 1901. Improved fertilizer is +4.9% equal and +0.5% for me: in 1888 chemical plants were 0.4% of my GDP, and grain farms outside subsistence under 1%. Shift work only has a campaign score (+4.7%): its value is the economies of scale cap going from 30 to 50 levels, which depends on how many of your buildings are above 30 levels.

4) **Automation steps score 0 here.** Automation lowers value added per level and frees workers, so its value depends on what those workers do next. That is the next post. (Watertube boiler still scores +5.1% from its non-automation steps, mostly mine pumps.)

What's not scored: techs whose value isn't a production method (tax capacity, bureaucracy, companies, construction), and new buildings a tech unlocks (pumpjacks also unlocks oil rigs). My guess is that leaving traditionalism plus the tax and company techs matter at least as much as anything in this chart, but I haven't measured it yet.

Method notes:

- Victoria 3 1.15 game files, full staffing. Labour-law methods (slavery, debt bondage) are left out.
- Throughput techs (cotton gin, sericulture) count as their bonus x the building's share.
- The campaign comes from one game, with a slow industrial start (I'm Punjab). A faster industrializer would weight the industry techs more.

Which techs would you rank higher than this, and why ?
