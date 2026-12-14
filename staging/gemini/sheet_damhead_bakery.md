# Building Sheet: `damhead_bakery`

*By Gemini, 2026-12-14, from `staging/gemini/PACK.md` item 1. Saved as Gemini gave it. **Checked by Claude:** `base:damhead_upper` is right: the bakery stands in `mods/base/blocks/damhead_upper.tscn`.*

## Chosen
- **Block & trade keys**: Damhead's scene blocks are not yet listed in `mods/base/people/jobs.json` or `mods/base/hours/shops.json`. Chosen block id `base:damhead_upper` (matching Upper Street's placement above the 1913 waterline) with `only_near: true` so Damhead residents staff their own bakehouse rather than commuting from Port Accord, and mapped to `shops.json` trade `"baker"` (`open: [5, 13]`, `sign: "#ffd080"`).
- **Jobs**: Split into `"Damhead baker"` (`[4, 13]`, arriving an hour before the 05:00 shutter opens to fire the rear-west masonry deck oven) and `"Bakehouse counter hand"` (`[6, 14]`, covering morning loaves, lakeside hotel crate dispatch, and clean-down).
- **No baked loose duplicates**: Because `art/damhead_bakery.py` bakes the counter (`COUNTER_FRONT`), hotel order crate (`PACK_FRONT`), deck oven (`OVEN_FRONT`), and flour pallet into the static mesh, usable interactions bind either to scene interaction markers on those exact coordinates or to unbaked props placed in clear floor bays (`x: +1.05..+3.14` east passage and `S + 0.35` exterior sill).

## Why it is here
Built of local gritstone on Upper Street in the 1820s, this bakehouse survived the 1913 flooding of Lower Street when the Works Board filled Damhead Water. The Orme family still owns the freehold—having refused Megacorp Properties twice—and pays its bills in 2030 through a standing 05:30 wholesale contract supplying sourdough and pastry crates to the Promenade hotels, the boutique inn, and the terrace restaurant downhill. Uphill villagers buy tin loaves over the worn front counter before noon, while weekenders from the AC queue out under the slate hood for hiked-price hill-butter buns.

## Who works here
Rows for `mods/base/people/jobs.json` (paired with `"base:damhead_upper": { "damhead_bakery": "baker" }` in `mods/base/hours/shops.json`, open `[5, 13]`):

```json
{ "name": "Damhead baker", "at": ["base:damhead_upper"], "share": 1, "hours": [4, 13], "only_near": true },
{ "name": "Bakehouse counter hand", "at": ["base:damhead_upper"], "share": 1, "hours": [6, 14], "only_near": true }
```

## Who lives here
Nobody. `damhead_bakery` is a single-storey 7.0 × 9.0 m stone shop and rear bakehouse (`GF = 3.05 m`, stepped roof ridges at `4.93 m` and `5.36 m`) with no upper dwelling floor (`homes.json`: omitted / `0`).

## Three things a player can use

1. **Packed Hotel Bread Crate** (`props/bread_crate`, `like: "crate"`)
   - Record: `made_of: "wood"`, `mass: 14.0`, `box: [0.48, 0.28, 0.36]`, `heft: "armful"`, `height: "low"`, `verbs: ["step_on", "push", "carry"]`, `shot: "break"`, `car: "shoves"`, `pushed: "slides"`, `burned: "burns"`, `health: 63`.
   - Where it stands: Two loose crates stacked on the clear flagstones just inside the east passage (`x = +2.15, y = 0.00, z = +1.10`), clear of the `2.09 m` front-to-back route and beside the `PACK_FRONT` (`+0.55, 0.00, +1.95`) counter end.
   - When used: Pressing `[E] Carry` lifts the crate at a walk (`armful`: no throw; dropped cleanly on release). Carrying it out through `DOOR` (`+1.55, +4.50`) while the counter hand or baker has sight triggers a theft reaction/bark; loading it into a pickup bed or dropping it lets physics scatter loaves if broken (`health: 63`).
   - Before You, After You: Between `05:30` and `08:30`, the counter hand walks an errand from `PREP_BENCH_POS` (`+1.45, 0.00, -1.55`) to the east passage, sets a crate down (`pose: "carry"`), and checks the till; after the player leaves (or past 300 m, when knocked-loose/displaced props reset), a hotel porter walks up from the lakeside road to carry one downhill.
2. **Exterior Gritstone Window Bench** (`street/stone_bench`, `like: "bench"`)
   - Record: `made_of: "stone"`, `mass: 210.0` (estimated from solid box × `2600 kg/m³`), `box: [1.65, 0.46, 0.42]`, `heft: "anchored"`, `loose_at: 11.4`, `height: "knee"`, `verbs: ["step_on", "sit"]`, `seats: {"height": 0.46, "each": 0.55, "back": "-z"}` (3 seats facing `+Z` down Upper Street).
   - Where it stands: Against the front stone apron directly beneath the deep-set west shop window (`x = -1.15, y = 0.00, z = +4.82`), clear of the `DOOR` (`x = +1.55`) threshold and rain hood.
   - When used: Offers `[E] Sit` via `core/offers.gd`. Sitting places the player in `stance: "sit"` looking out over Upper Street while their view turns freely; a car hitting the bench under `11.4 m/s` stops dead without hurting the sitter, while `>= 11.4 m/s` knocks the stone bench loose into a rigid body and throws the sitter.
   - Before You, After You: Retired Upper Street residents and off-shift water engineers sit here for `20–120 s` in dry morning hours (`07:00–11:00`), standing up if rain starts or a shot is heard, and leaving the warm spot beside the bread window for the next passer-by.
3. **Rear Flour Sack Stack** (`props/flour_sack`)
   - Record: `made_of: "soft"`, `mass: 11.5`, `box: [0.54, 0.18, 0.42]`, `heft: "light"`, `height: "low"`, `verbs: ["step_over", "push", "carry", "throw"]`, `shot: "burst"`, `car: "shoves"`, `pushed: "kicked"`, `burned: "scorches"`, `health: 25`.
   - Where it stands: Under the `1.05 m` rear slate delivery canopy just outside `DELIVERY_DOOR` (`x = +2.45, y = 0.00, z = -4.95`), continuing the indoor dunnage stack (`x = +2.79, z = -3.51`) without blocking the `1.28 m` clear doorway.
   - When used: Being `light` (`<= 12 kg`), walking into it kicks it aside without stopping the player; `[E] Carry` lets the player heave and throw it (`throw` verb), and shooting or smashing it (`shot: "burst"`) pops a white flour dust puff and leaves a burst cloth sack.
   - Before You, After You: At `04:15` the baker hauls a sack in through `DELIVERY_DOOR` straight to `PREP_BENCH_POS` (`+1.45, 0.00, -1.55`); after the shop shuts at `13:00`, the afternoon flour van leaves fresh sacks dry under the rear canopy for tomorrow's bake.

## What people say
Lines in the form of `mods/base/talk/talk.json`:

```json
{ "id": "damhead_baker_1", "job": ["Damhead baker"], "hours": [4, 9], "text": "Deck's been hot since four. Sixty loaves for the Promenade before the day-trippers even find their shoes." },
{ "id": "damhead_baker_2", "job": ["Damhead baker"], "text": "Lower Street's still under forty feet of city water, and they still complain in the AC when our crust costs twenty pence more." },
{ "id": "damhead_baker_3", "job": ["Damhead baker"], "mood": ["short"], "text": "Megacorp Properties asked after the lease again on Tuesday. Told them the oven weighs twelve tons and doesn't take offers." },
{ "id": "damhead_baker_4", "job": ["Damhead baker"], "weather": ["clear"], "text": "Dry week like this, you can almost spot the old fulling-mill chimney out in the reservoir. Bad for water engineers, fine for rye." },
{ "id": "damhead_bakehand_1", "job": ["Bakehouse counter hand"], "hours": [6, 11], "text": "Green crates are for the boutique inn, loose cobs are for the street. Touch the hotel trays and {first} gets an earful." },
{ "id": "damhead_bakehand_2", "job": ["Bakehouse counter hand"], "text": "City weekenders always look round the ceiling for Safe Grid domes. Nothing up there but flour spiders and an extractor fan, love." },
{ "id": "damhead_bakehand_3", "job": ["Bakehouse counter hand"], "mood": ["warm"], "text": "Take a tin loaf while it's warm. Once the shutters drop at one, you're eating hotel terrace crackers at nine pounds a basket." },
{ "id": "damhead_bakehand_4", "job": ["Bakehouse counter hand"], "hours": [12, 14], "text": "Racks are bare bar two seeded batches. That's what happens when half the AC drives uphill on a sunny morning." }
```

## Its sign
- Name over the door: `ORME'S BAKEHOUSE` (with a faint ghost sign painted directly onto the upper gritstone courses above: `BREAD & FLOUR · 1828`).
- Colours: Board `#3a4038` (weathered slate-green painted over the `5.20 × 0.34 m` fascia at `z = S + 0.025`), lettering `#efe2be` (warm flour-cream), border rule `#d2ae54` (dull ochre-gold); no Megacorp plaque (`landlord: "private"`).
- Lettering: Hand-painted serif capitals centred between the dressed gritstone quoins in the `lake_town` / `towns` family style (`core/shopfront.gd`), lit softly in `#ffd080` from `05:00` to `13:00` and dark when the grey shutter (`#5a5d60`) closes `DOOR` and `DELIVERY_DOOR`.

## What a player will try
1. Hurl an 11.5 kg flour sack straight into the cast-iron deck oven (`OVEN_FRONT` at `-0.85, -1.90`) or shoot a sack while the baker is peeling loaves: The sack bursts (`shot: "burst"`) in a 3 m white flour cloud that coats the flagstones, triggers a cough/shove bark from the baker (`temper_from: 0.4` goes after the player with bare hands; low-nerve counter hand flees out `DOOR`), and—once fire rules land—ignites a brief flash-scorch at the firebox mouth without damaging the stone shell.
2. Back a Borg 220 pickup under the rear `1.05 m` slate delivery canopy (`z = -5.55`, clear drip `2.40 m`) to ram `DELIVERY_DOOR` after `13:00`: The truck's cab roof (`~1.95 m`) clears the `2.40 m` timber-bracketed canopy, hits the shut `1.28 m` delivery door lock at `>= 5.0 m/s` (`shops.json` `rammed: 5.0`), smashes the shutter open across host and guests, and sets `shop_bell.wav` ringing for 60 seconds while the `0.36 m` stone jambs stop the bumper dead.
3. Wedge a motorcycle through the `1.42 × 2.30 m` front customer door, rev down the `2.09 m` east passage, and try to jump out the rear `1.28 m` flour door: Because both doorways are genuinely open with flush `4 mm` dished sills (`y = 0.000 m`) and an unobstructed straight east lane (`x = +1.05..+3.14`), the bike actually makes it clean through the shop—scattering the loose bread crates, terrifying customers out both ends, and raising `trespass` / reckless-driving witnesses on Upper Street.

Next: `staging/gemini/sheet_damhead_boutique_inn.md`.
