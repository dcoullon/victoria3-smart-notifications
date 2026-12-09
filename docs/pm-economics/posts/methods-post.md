# Draft: production methods post (r/victoria3)

Images: `methods_ladder.png`, `methods_automation.png`. Data: `methods.json`, from `python tools/pm_post_methods.py`.

---

**Title:** Which production methods are worth switching to, and which ones don't pay ? Every building, from the 1.15 game files

I went through every production method step in the game files with 2 questions: which steps give the biggest jumps, and which ones don't make sense.

Everything is value added per building level (output minus inputs) at base prices, full staffing. Labour-law methods (slavery, debt bondage) are left out, since a law picks them for you.

**1) The biggest jumps are in mines and heavy industry**

[methods_ladder.png]

- Mines grow x3.8 to x4.6 from era 1 to era 5. A sulfur mine goes from 800 to 3,700 per level per week.
- Plantations grow x1.0 to x2.6, and banana plantations don't improve at all at base prices.
- But per construction point, plantations still win at base prices even in era 5: tobacco 10.8 per point, sugar 9.6, coffee 9.4, then sulfur mines 9.25. (Base prices flatter plantations: once you flood a cash crop, the next level mostly lowers your own price.)

**2) Automation pays when wages are high, and only then**

Automation lowers value added and frees workers. So the real question is what you lose per worker freed:

[methods_automation.png]

- For the building's owner, a step pays when the building's average annual wage is above the bar: the wages saved beat the output lost.
- For the economy, it pays only when the freed worker produces more than the bar in another job (and only if there is another job for them).
- In my Khalsa Raj campaign in 1890, the average annual wage in production buildings was 3.6, and value added per worker 11.0. At that average wage, only tractors and threshers on farms, 3 of the 4 ranch steps and the last furniture step (rotary valve engine -> assembly lines) would pay the owner, at 1.0 to 3.1 per worker. (Most automation frees laborers, who earn less than the building average, so even those are closer calls.)
- Rail transport on mines and plantations and steam donkeys need wages above 7.8 to 9.4. The first steam step in tooling, paper, steel, furniture, arms and motor industries needs 10.4 to 18.2.

**3) Vertical filing cabinets is a trap, unless you're short of workers**

Government administration makes bureaucracy, not goods, so I priced each step against the alternative of building another level (with my 1890 admin wages of 278 per level per week):

| Step | Extra bureaucracy | Cost per extra point |
|---|---|---|
| Simple organization -> horizontal drawer cabinets | +40 | 7.5 |
| Horizontal drawer cabinets -> vertical filing cabinets | +15 | 20.0 |
| Vertical filing cabinets -> switchboards | +35 | 10.0 |
| A new level on horizontal drawer cabinets | 50 | 11.6 |

Vertical filing cabinets only beats a new level when admin wages pass 700 per level per week. It also adds 5 tax capacity per level, which I didn't price, and a new level costs construction and 1,000 workers, which the step doesn't. Horizontal drawer cabinets is the best deal in the building.

**4) Arc welding barely makes construction points cheaper in money**

Cost per construction point, goods at base prices plus wages:

| Construction sector method | Cost per point | vs previous |
|---|---|---|
| Wooden buildings | 1,041 | |
| Iron frame buildings | 737 | -29% |
| Steel frame buildings | 548 | -26% |
| Arc welded buildings | 532 | -3% |

Arc welding adds electricity, copper, more explosives and more tools for 3% cheaper points. Where it helps is elsewhere: 15 points per level instead of 10, so a third fewer construction workers and levels per point, and more construction efficiency in its own state (+1% per level instead of +0.7%).

**5) Steps that mostly add inputs**

Some steps add a lot of inputs for little extra output. Extra output value / extra input value:

- Pot stills (food industry distillery): 1.07, and +350 workers for +100 value added per level.
- Radios (electrics industry): 1.10.
- Electric arc process (steel mill): 1.15.
- Elastics (textile mill) and ceramics (glassworks): 1.17.

These make the building depend on more inputs for little gain, so if those inputs go above base price, the step loses money.

I expected some grocery methods to be bad too, but at base prices the 3 bakery methods go 550 -> 700 -> 1,100 per level with the same staff. If groceries lose money, it's the sugar or grain price, not the method.

Method notes:

- Victoria 3 1.15 game files, base prices, full staffing. Automation steps include the inputs they add (coal, engines, electricity).
- Wages and value added per worker come from one campaign (Punjab, a poor country in 1890). Check your own building's average annual wage against the bars.

Which methods do you think need a rebalance that I missed ?
