# Building Sheet: `mill_laundromat`

*By Gemini, 2026-12-14, from `staging/gemini/PACK.md` item 10.*

## Chosen
- **Block & trade keys**: `mill_laundromat` stands in `mods/base/blocks/mill_falls.tscn` as building `"id": "laundromat"` (`pos [66, 0.0, -93]`, `yaw: 90`, facing Main Street at the north end of Tolvermill beside `pharmacy` and across from the Glebe duplex). Used `base:mill_falls` as the `at` key with `only_near: true`. Added a `24`-hour self-service trade `"laundromat": { "open": [0, 24], "sign": "#c8e4f4" }` in `mods/base/hours/shops.json` so night-shift workers can run a wash after the `21:40` bus or before `05:40` without finding a shutter down.
- **Jobs**: Self-service for most of the day, tended by one `"Laundromat attendant"` (`[7, 15]`, `share: 1`, `only_near: true`) who clears the four west lint traps, refills the rear-west soap dispenser, checks the gas boiler behind the locked rear-east utility door, and clears the legacy coin box once a day.
- **Unbaked waiting bench**: `art/mill_laundromat.py` intentionally leaves the front-west bay clear at `BENCH_POS = (-2.60, 0.00, 3.40)` facing `-z` for Open City's `1.70 × 0.88 × 0.59 m` interactive bench (`props/bench` or `street/bench`); no duplicate geometry is baked there.

## Why it is here
Built in the late 1970s in painted concrete block and russet brick when Tolvermill's older 1840s frame cottages lacked mains plumbing for heavy spin-dryers, it scraped through the 1990s slump and found a second wind after Wendwater Laboratories opened in 2004. Owned by the same local family who kept the lease out of Megacorp Properties' hands, it was retrofitted in the late 2020s with blue contactless tap pads beside the blanked coin slides so shift workers, seasonal labourers, and renters from the old cottages can boil work overalls and dry heavy coats at any hour—while older villagers still feed the surviving 1980s bill-and-coin changer on the rear utility wall.

## Who works here
Row for `mods/base/people/jobs.json` (paired with `"base:mill_falls": { "laundromat": "laundromat" }` in `mods/base/hours/shops.json`, trade `"laundromat": { "open": [0, 24], "sign": "#c8e4f4" }`):

```json
{ "name": "Laundromat attendant", "at": ["base:mill_falls"], "share": 1, "hours": [7, 15], "only_near": true }
```

## Who lives here
Nobody. `mill_laundromat` is a single-storey `9.0 × 8.0 m` commercial masonry block (`GF = 3.05 m`, low-pitched metal roof to `3.82 m` carrying only the make-up air hood and boiler flue) with no dwelling space (`homes.json`: omitted / `0`).

## Three things a player can use

1. **Front-West Waiting Bench** (`props/bench`, `like: "bench"`)
   - Record: `made_of: "wood"`, `mass: 40.0`, `box: [1.70, 0.88, 0.59]`, `heft: "armful"`, `height: "knee"`, `verbs: ["step_on", "push", "carry", "sit"]`, `shot: "break"`, `car: "shoves"`, `pushed: "slides"`, `burned: "burns"`, `health: 180`, `seats: {"height": 0.45, "each": 0.55, "back": "+z"}` (3 seats facing `-Z` into the wash floor and central folding table).
   - Where it stands: Placed exactly in the unbaked reserved bay `BENCH_POS = (-2.60, 0.00, 3.40)` under the front-west storefront window (`FRONT_WIN_W`), leaving the recessed vestibule (`DOOR` at `0.00, +3.10`) and west aisle (`2.86 m` clear beside the folding table) wide open.
   - When used: `[E] Sit` seats up to three players warm and dry out of the rain while watching the street through the glass behind them or the washers ahead; `[E] Carry` lets a player haul the bench straight out through the `1.52 × 2.38 m` recessed entrance onto `LaundryWalk`.
   - Before You, After You: Off-shift workers and Glebe renters sit here for `40–120 s` waiting on a spin cycle (especially on rainy nights, since it is roofed and lit `0–24`), standing up if a weapon is drawn or a car crashes into the storefront.
2. **Loose Laundry Basket & Rolling Wire Hamper** (`props/laundry_basket`, `like: "crate"`)
   - Record: `made_of: "plastic"`, `mass: 3.0`, `box: [0.54, 0.28, 0.38]`, `heft: "light"`, `height: "low"`, `verbs: ["step_over", "push", "carry", "throw"]`, `shot: "shove"`, `car: "shoves"`, `pushed: "kicked"`, `burned: "burns"`, `health: 9`.
   - Where it stands: Two loose plastic baskets (`tin_blue` and `upvc`) resting cleanly in the wide east aisle beside the central laminate folding table (`x = +0.95, y = 0.00, z = +0.40` and `x = -1.05, y = 0.00, z = -0.35`), without obstructing the straight `DOOR` (`0.00, +3.10`) to `BACK_DOOR` (`0.00, -4.00`) sightline.
   - When used: At `3 kg` (`light`), walking through kicks a basket tumbling across the speckled VCT tiles without slowing the player; `[E] Carry` and `[E] Throw` hurl baskets down the aisle or through the `1.44 × 2.34 m` rear maintenance door onto `LaundryLanding`.
   - Before You, After You: Customers carrying a basket (`pose: "carry"`) step from the east washer bank (`x = +3.34`) to the central folding table (`-0.05, +0.05`), wait `15–30 s`, then cross to the west stacked dryers (`x = -3.48`); after the player leaves, displaced baskets reset past `300 m`.
3. **2030 Contactless Terminal & Legacy Coin Changer** (scene interaction marker on the rear-east utility wall `x = +2.02, z = -1.90..-2.86`)
   - Record: Fixed wall kiosks (`heft: "static"`, `made_of: "metal"`, `shot: "shove"` on the anti-pry steel coin changer and `shot: "shatter"` on the blue contactless touchscreen panel at `(+2.03, 1.40, -2.86)`).
   - Where it stands: Mounted side-by-side on the west face of the rear-east utility enclosure (`x = +2.10`), facing `-X` across the rear corridor toward the 4-column detergent dispenser (`-3.35, -3.72`) and `BACK_DOOR` (`0.00, -4.00`).
   - When used: Pressing `[E] Use` at the contactless terminal chimes, lights a wash cycle status on the nearest east washer (`WASHER_ZS`), and adds a low rhythmic drum-hum loop for `45 s`; smashing or shooting the legacy coin changer triggers a loud metallic clatter and an instant vandalism/theft witness check (`hears.crime: 30 m`).
   - Before You, After You: Between `07:00` and `15:00`, the attendant periodically walks to the utility door (`+2.68, -1.52`) and the coin changer to check the till bar and refill the soap dispenser (`-3.35, -3.72`); late at night, solo shift workers tap the blue NFC pad before crossing to the waiting bench.

## What people say
Lines in the form of `mods/base/talk/talk.json`:

```json
{ "id": "mill_laundry_1", "job": ["Laundromat attendant"], "hours": [7, 11], "text": "Lint traps were packed grey from the night shift. Everybody from Wendwater washes their coats on the same hot setting." },
{ "id": "mill_laundry_2", "job": ["Laundromat attendant"], "text": "Put tap pads on all six washers last year, kept the old coin box on the back wall anyway. Half the village still won't touch a screen." },
{ "id": "mill_laundry_3", "job": ["Laundromat attendant"], "mood": ["short"], "text": "Keep muddy quarry boots out of number three. Took me an hour with a scraper last time somebody tried that." },
{ "id": "mill_laundry_4", "job": ["Laundromat attendant"], "weather": ["rain", "storm"], "text": "Only dry, warm room left on Main Street after ten o'clock. Don't mind folks sitting on the bench so long as they don't pry the soap box." }
```

## Its sign
- Name over the door: `MILL FALLS WASH & DRY` (centred on the existing `6.88 × 0.48 m` cream-white `upvc` fascia panel inside the dark-bronze frame at `(0.0, 3.24, +4.065)` above the `0.74 m` cantilevered canopy).
- Colours: Sign backing `#e5e7e4` (translucent backlit acrylic matching `upvc`), frame `#3a3632` (dark anodized bronze), primary lettering `#3d7a9e` (clean utility blue matching `tin_blue`), secondary sub-line `SELF-SERVICE · OPEN ALL HOURS` in `#57756a` (1970s teal-green matching the interior floor border). Private freehold (`landlord: "private"`, no Megacorp plaque).
- Lettering: Rounded late-1970s geometric sans capitals with a clean horizontal underline rule, softly backlit in `#c8e4f4` round the clock (`[0, 24]`) alongside the three canopy soffit lamps.

## What a player will try
1. Ram a car straight into the `0.90 m` recessed front vestibule (`x: -1.06..+1.06, z: +3.10..+4.00`) or through the wide `2.76 m` anodized storefront windows (`FRONT_WIN_W`, `FRONT_WIN_E`): The masonry piers and `0.86 m` russet-brick wainscot stop a wide vehicle outside the `1.52 m` inner doorway while shattering the big triple-pane storefront glass (`glass`, `shatter`), flinging any sitters off the waiting bench (`-2.60, 3.40`) and sending people fleeing out the open `1.44 × 2.34 m` rear maintenance door (`BACK_DOOR` at `0.00, -4.00`).
2. Ride a motorcycle straight in the recessed front entrance (`x = 0.00, z = +3.10`), weave around the central folding table (`x: -0.55..+0.45`, with `>= 2.86 m` clear aisles on both sides), and burst straight out `BACK_DOOR` onto `LaundryLanding`: Both doors exceed `1.44 m` width at flush `y = 0.00 m`, so a bike—and even a narrow microcar—can cleanly use the laundromat as a glowing night-time cut-through off Main Street to shake pursuing police cars.
3. Try to break into the locked rear-east boiler/utility room (`+2.68, -1.52`) or climb onto the low `3.82 m` metal roof via the rear meter bank (`+3.16, -4.10`): The utility enclosure is solid masonry with a sealed steel door (no fake void behind it), while climbing from the rear rain hood (`y = 2.58 m`) onto the low-pitched metal roof gives an elevated vantage over Main Street and `pharmacy` next door—with the make-up air hood (`-2.35, 4.09, -0.75`) serving as waist-high cover during a shootout.

Next: `staging/gemini/sheet_mill_garage.md`.
