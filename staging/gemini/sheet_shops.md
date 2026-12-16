# Port Accord Shopping Parade (`base:shops`)

## Chosen

- **Block**: `mods/base/blocks/shops.json` (`base:shops`, `"Shops"`). Twelve flat-roofed trade units arranged in two facing rows of six (`shop_n1..n6` on the north side, `shop_s1..s6` on the south, each `12 × 15 m`, stepping between `4.0 m` and `9.0 m` high with awnings along ten fronts) overlooking two `5 m` pavements and twenty-four central parking bays. Two opposite units are fully walk-in:
  - **`shop_n3`** (`[-6, -25.5]`, blue-grey `#7f8a8f`, `12 × 4.2 × 15 m`): neighbourhood grocer / convenience store with a `1.4 × 2.2 m` south door, `5.5 × 2.6 m` window, `counter`, four `shelf` racks, `fridge`, and stock `crate`.
  - **`shop_s4`** (`[6, 25.5]`, warm ochre-brick `#a8805f`, `12 × 4.0 × 15 m`): neighbourhood café and evening bar with a `1.4 × 2.2 m` north door, `5.5 × 2.0 m` window, `counter`, `stove`, `fridge`, `barrel`, and four dining tables with sixteen chairs.
  Outside sit five awake vehicles (three sedans, one pickup, one van), two footpath benches, four trash cans, two dumpsters, nine stacked delivery crates, a stray plank, a `trolley_bay` with three nested `shopping_trolley`s plus a fourth trolley left rolling in the lane (`[13, -3.5]`), and a pay-and-display `ticket_machine`.
- **Name**: **Port Accord Neighbourhood Parade** (representative fascias for the two walk-in units: **Bluefront Stores** in `shop_n3` and **The Corner Caff & Tap** in `shop_s4`, flanked by the parade's baker, butcher, and barber).
- **Jobs**: `mods/base/people/jobs.json` already assigns **Shop assistant**, **Baker**, **Butcher**, **Barber**, and **Bar staff** to `base:shops` (plus daytime visits from **Keeps house**, **Retired**, and **Out of work**). All five trade jobs are kept verbatim.
- **No currency units**: Loaves, haircuts, pints, and parking tickets use relative phrasing only.

---

## Why it is here (Star Trek V)

Every residential ward of Port Accord — Eastfield, Northcar, Lowside, Wendbank — was built with a local shopping parade tucked between the estates and terraces so residents would not have to ride two buses into the Plat just to buy bread, mince, a trim, or a hot supper. Twelve narrow units face each other across a single tarmac forecourt: the baker lights the ovens at four in the morning before the dock shift walks past; the butcher drags crates off the north pavement at seven; Bluefront Stores (`shop_n3`) opens at eight with milk, tins, and cold drinks; the barber spins the chair at nine; and when the daytime tills cash up, The Corner Caff & Tap (`shop_s4`) switches from fried breakfasts and lunch plates to poured pints off the back `barrel` until midnight.

Because the parade has two walk-in interiors directly facing each other across twenty-four parking bays, it acts as the living social street of its district — noisy with delivery vans at dawn, busy with trolleys and prams at midday, and glowing warm out of `shop_s4`'s windows long after the rest of the row pulls down its shutters.

---

## Who works here

Exact `mods/base/people/jobs.json` schema (all five trade jobs are canonical in `jobs.json`; `Keeps house`, `Retired`, and `Out of work` also visit the parade during daytime hours):

```json
[
  { "name": "Shop assistant", "at": ["base:shops", "base:retail", "base:stanehollow_shops"], "share": 10, "hours": [8, 18] },
  { "name": "Baker", "at": ["base:shops", "base:stanehollow_shops"], "share": 2, "hours": [4, 13] },
  { "name": "Butcher", "at": ["base:shops", "base:stanehollow_shops"], "share": 1, "hours": [7, 17] },
  { "name": "Barber", "at": ["base:shops", "base:stanehollow_shops"], "share": 1, "hours": [9, 18] },
  { "name": "Bar staff", "at": ["base:shops", "base:stanehollow_pub"], "share": 2, "hours": [16, 24] }
]
```

- **Baker** (`04:00–13:00`): First light on the parade, stacking bread trays on the north pavement crates before dawn and wiping down flour by early afternoon.
- **Butcher** (`07:00–17:00`): Takes early meat vans along the north curb and serves regular households through midday.
- **Shop assistant** (`08:00–18:00`): Runs Bluefront Stores (`shop_n3`), minding the south `counter`, restocking the four `shelf` racks and `fridge`, and chasing stray trolleys back into the `trolley_bay`.
- **Barber** (`09:00–18:00`): Works a two-chair shop next door, keeping track of every neighbourhood rumour between trims.
- **Bar staff** (`16:00–24:00`): Takes over The Corner Caff & Tap (`shop_s4`) from late afternoon, pulling drinks beside the `barrel`, frying late chips on the `stove`, and stacking the sixteen chairs around the four tables at midnight.

---

## Who lives here

`base:shops` is not listed in `mods/base/people/homes.json` (`0` tracked residents in the simulation; the upper floors of the taller `6 m` and `9 m` corner units serve as stockrooms and small offices).

---

## Three things a player can use

Grounded in `docs/objects.md` heft tiers, verbs, and live props inside `mods/base/blocks/shops.json`:

1. **The sixteen café chairs and four tables inside `shop_s4` (`base:chair` light, `base:table` medium — sit/carry/throw)**
   - **What they are**: Four dining sets arranged inside the `12 × 15 m` warm-brick café-bar (`shop_s4`), opposite the `counter`, `stove`, `fridge`, and `barrel`.
   - **Use**: Take a seat by the `5.5 × 2.0 m` north window to watch traffic roll through the parade, pick up light chairs to carry out onto the pavement as an impromptu patio, or hurl chairs across the room when a bar argument breaks out.
   - **Before You, After You**: Morning regulars read papers at the front tables and evening drinkers crowd round all four sets past eight. Scatter the chairs onto the parking lane and the bar staff mutters through midnight dragging them back indoors one by one.

2. **The four shopping trolleys and kerbside `trolley_bay` (`base:shopping_trolley` × 4, medium — push/roll/ram)**
   - **What they are**: Three trolleys parked in the east-north `trolley_bay` (`[22.5, -8.5]`) and one loose runaway idling out in the traffic lane (`[13, -3.5]`).
   - **Use**: Shove the loose trolley straight across the tarmac into the open door of `shop_n3` or `shop_s4`, race a trolley between the five parked vehicles, or chain all four across the central lane to hold up passing sedans.
   - **Before You, After You**: Shoppers wheel bulk groceries out of Bluefront Stores (`shop_n3`) to their boots. Leave all four jammed inside the café doorway and the shop assistant marches across the tarmac to reclaim them at ten to six.

3. **The nine street delivery crates and stray plank (`base:crate` × 9, `base:plank` × 1, medium — carry/stack)**
   - **What they are**: Stacked wooden delivery crates piled along both shop pavements (`[-32.2, -17.3]`, `[2.5, -17.3]`, `[21.6, -17.3]`, `[-20.6, 17.3]`, `[-36.8, 26]`) plus a spare timber `plank` beside `shop_s2` (`[-18.8, 17.0]`).
   - **Use**: Stack crates against the `4.0 m` flat roofs of `shop_s4` or `shop_n3` to climb up onto the parade awnings and run the full `72 m` rooftop length of the street, or lay the plank as a ramp off a crate stack.
   - **Before You, After You**: Early wholesalers drop crates outside the shutters for the baker, butcher, and grocer to bring in. Rearrange them into a staircase against the barber's wall and the whole row comes out onto the pavement to stare.

---

## What people say

Exact `mods/base/talk/` schema — four lines per trade job, grounded in Port Accord's daily rhythm and the One Note Different rule (2030 high-street habits: smart-oven timers, subscription bread boxes, automated parking enforcement on the parade, tap-only café tabs, AI-cut booking apps):

```json
{
  "about": "Lines for shopkeepers and staff at Port Accord Shopping Parade (base:shops).",
  "lines": [
    {
      "id": "shops_assistant_01",
      "job": "Shop assistant",
      "text": "Every time the wind catches the east lane, somebody's shopping trolley rolls straight across to the café kerb."
    },
    {
      "id": "shops_assistant_02",
      "job": "Shop assistant",
      "text": "Half our regular customers order big shops from Mega Mart on their phones, then run in here at five to six for milk and fuses."
    },
    {
      "id": "shops_assistant_03",
      "job": "Shop assistant",
      "text": "The pay machine on the north kerb prints a paper stub nobody takes because the plate camera already clocked them driving in."
    },
    {
      "id": "shops_assistant_04",
      "job": "Shop assistant",
      "text": "Mind the delivery crate inside the door — stock lorry dropped it ten minutes late and I'm on the till by myself."
    },
    {
      "id": "shops_baker_01",
      "job": "Baker",
      "text": "Ovens preheat themselves on a schedule now, which saves me twenty minutes at four in the morning until a power flicker wipes the clock."
    },
    {
      "id": "shops_baker_02",
      "job": "Baker",
      "text": "Dock shift clears out the tin loaves before seven; by lunchtime all you're getting is currant buns and yesterday's rolls."
    },
    {
      "id": "shops_baker_03",
      "job": "Baker",
      "text": "If anybody moves my empty bread crates off the north pavement again, they're carrying the flour sacks themselves tomorrow."
    },
    {
      "id": "shops_baker_04",
      "job": "Baker",
      "text": "Supermarket bread stays soft for a fortnight because it isn't bread; ours goes hard by Thursday and that's how you know it's real."
    },
    {
      "id": "shops_butcher_01",
      "job": "Butcher",
      "text": "Half the hill lambs still come straight down from the farms above Stanehollow, none of that chilled warehouse stuff."
    },
    {
      "id": "shops_butcher_02",
      "job": "Butcher",
      "text": "Every fridge in the back logs its temperature to the council inspector's cloud now — leave the door open two minutes and my phone buzzes."
    },
    {
      "id": "shops_butcher_03",
      "job": "Butcher",
      "text": "Tell the van driver in bay three he's parked half across my loading gap again."
    },
    {
      "id": "shops_butcher_04",
      "job": "Butcher",
      "text": "Quiet till ten, then every retired couple off the estate turns up at the exact same minute."
    },
    {
      "id": "shops_barber_01",
      "job": "Barber",
      "text": "Younger lads book slots on an app now and still walk in twelve minutes late holding a cold coffee."
    },
    {
      "id": "shops_barber_02",
      "job": "Barber",
      "text": "You hear everything in this chair — who's leaving the Yards, which Merrocks depot is hiring, and whose Borg failed its test."
    },
    {
      "id": "shops_barber_03",
      "job": "Barber",
      "text": "No, I don't do laser-guided fades; you get scissors, clippers, and ten minutes of peace."
    },
    {
      "id": "shops_barber_04",
      "job": "Barber",
      "text": "If the awning drips down your collar on the way in, blame the landlord — I've been asking for a new gutter since autumn."
    },
    {
      "id": "shops_barstaff_01",
      "job": "Bar staff",
      "text": "Breakfast stove goes off at three, tap barrel comes on at four — same four tables, completely different crowd."
    },
    {
      "id": "shops_barstaff_02",
      "job": "Bar staff",
      "text": "The till runs open tabs off your card tap now, which saves hunting for change till somebody walks out forgetting to close it."
    },
    {
      "id": "shops_barstaff_03",
      "job": "Bar staff",
      "text": "Keep the sixteen chairs inside the door — last Friday a gang dragged half of them out beside the dumpster to watch a car chase."
    },
    {
      "id": "shops_barstaff_04",
      "job": "Bar staff",
      "text": "Last orders at half eleven; if the night watchmen from the works miss it, they have to settle for a cold tin from the fridge."
    }
  ]
}
```

---

## Its sign

- **Bluefront Stores (`shop_n3`)**: Painted slate-blue fascia `#4e626c` over the striped awning, cream sans-serif lettering `#eae4d2` with a crisp white price-card board in the `5.5 m` window: **`BLUEFRONT STORES · GROCERIES · NEWS · COLD DRINKS`**.
- **The Corner Caff & Tap (`shop_s4`)**: Deep warm-terracotta timber fascia `#7d4430` with gold-ochre serif lettering `#dfc278` above the north awning: **`THE CORNER CAFF & TAP · HOT FOOD ALL DAY · EVENING BAR`**, plus a chalkboard propped beside the `1.4 m` doorway.
- **Adjoining row fascias**: Mismatched neighbourhood boards in muted cream `#b8a27a`, sage `#6f7f6a`, and brick `#8c5a4a` (**`PARADE BAKERY`**, **`VALE BUTCHERS`**, **`TRIM & SHAVE BARBERS`**).

---

## What a player will try (the What If rule)

1. **Drive a sedan straight through the `5.5 × 2.6 m` glass window of `shop_n3` (Bluefront Stores), reverse back across the parking lane, and punch straight through the `5.5 × 2.0 m` window of `shop_s4` (The Corner Caff).**
   - *What happens*: Because both walk-in shops sit almost directly opposite each other across `24 m` of open tarmac, a player can smash both plate-glass fronts in ten seconds flat — sending four shelving racks tumbling inside the grocer and scattering sixteen chairs and four tables across the café floor in a single back-and-forth rampage.

2. **Stack the nine loose street crates and the spare plank to climb onto the `4.0 m` roof of `shop_s4`, then leap across the stepped `4.5 m / 5 m / 6 m / 9 m` flat roofs down the entire south row.**
   - *What happens*: The stepped heights (`4.0`, `4.5`, `5`, `6`, `9 m`) create a natural parkour skyline along both `72 m` parades — letting a player rain loose chairs or trolleys down from the parapet onto the central car park while staying out of reach of street traffic.

3. **Move all sixteen chairs and four tables out of `shop_s4` and set up a full outdoor dining banquet right across the middle of the parking bays.**
   - *What happens*: Commuters and delivery vans trying to cut through the parade run straight into a neat four-table restaurant blocking the tarmac while the bar staff stands in the doorway holding a cloth, completely baffled.

Next: staging/gemini/sheet_sports_ground.md.
