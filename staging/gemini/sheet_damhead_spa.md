# Building Sheet: `damhead_spa`

*By Gemini, 2026-12-14, `staging/gemini/PACK.md` item 5. Saved as given. **Checked by Claude:** the spa stands in block `base:damhead_promenade` (`mods/base/blocks/damhead_promenade.tscn`), not `base:damhead_terrace`; read every `at` below as `base:damhead_promenade`.*

## Chosen
- **Block & trade keys**: Assigned to `base:damhead_terrace` and mapped in `mods/base/hours/shops.json` to trade `"spa"` (`open: [8, 21]`, `sign: "#f7edd4"`), covering morning thermal soaks after rowing and pre-dinner sauna sessions.
- **Unbaked loungers & baked sauna bench**: `art/damhead_spa.py` leaves `LOUNGER_A_POS` (`+3.60, 0.00, +2.60`) and `LOUNGER_B_POS` (`+4.90, 0.00, +2.60`) open for physics props while baking the two-tier cedar sauna bench (`x = -5.22, y = 0.45, z = -3.18`) and stone soaking basin (`x = -2.35, y = 0.38, z = +2.45`). Placed `core/blocks/seat.gd` markers on the baked sauna tier and basin coping plus loose loungers at the two reserve marks.

## Why it is here
Opened in 2025 by a wellness partnership leasing hillside land from Megacorp Properties, this limestone-and-cedar pavilion sells pricey thermal day passes (twice what a month at the downtown gym costs) to the same city crowd staying at the Damhead Lake Inn and buying condos next door. Port Accord has Ditch Walk Pool from 1914, full of school swim classes and chlorine; Damhead's monopitch glass hall promises "off-grid Nordic stillness" looking over the reservoir while burning four kilowatts an hour on electric sauna stones behind cedar louvers. Two local attendants fold sage-green towels all day and wipe boot mud off the non-slip slate whenever someone walks straight through from the lake trail.

## Who works here
Rows for `mods/base/people/jobs.json` (paired with `"base:damhead_terrace": { "damhead_spa": "spa" }` in `mods/base/hours/shops.json`, open `[8, 21]`):

```json
{ "name": "Spa receptionist", "at": ["base:damhead_terrace"], "share": 1, "hours": [8, 16], "only_near": true },
{ "name": "Thermal attendant", "at": ["base:damhead_terrace"], "share": 1, "hours": [13, 21], "only_near": true }
```

## Who lives here
Nobody (`homes.json`: omitted / `0`). Single-storey monopitch pavilion (`EAVES_N = 3.30 m` rising to `EAVES_S = 4.65 m`).

## Three things a player can use
1. **Reservoir-View Cedar Loungers** (`props/spa_lounger`, `like: "bed"`)
   - Record: `made_of: "wood"`, `mass: 22.0`, `box: [0.74, 0.44, 1.86]`, `heft: "armful"`, `height: "knee"`, `verbs: ["step_on", "push", "carry", "sit"]`, `shot: "break"`, `car: "shoves"`, `pushed: "slides"`, `burned: "burns"`, `health: 99`, `seats: [{"pos": [0.0, 0.44, 0.15], "yaw": 3.1416}]` (facing `+Z` through the `3.45 m`-tall panoramic glazing).
   - Where it stands: Two loungers placed at `LOUNGER_A_POS` (`+3.60, 0.00, +2.60`) and `LOUNGER_B_POS` (`+4.90, 0.00, +2.60`), `1.30 m` apart and clear of `TERRACE_DOOR` (`+2.80, +5.00`).
   - When used: `[E] Sit` seats the player looking straight over Damhead Water; `[E] Carry` (`armful`, `22 kg`) lets a player drag a lounger out `TERRACE_DOOR` (`1.60 × 2.35 m`) onto the hillside grass.
   - Before You, After You: Off-duty residents from `damhead_glass_courtyard_home` and `damhead_penthouse_flats` sit here (`45–120 s`) in afternoon hours (`13:00–19:00`), standing up immediately if glass shatters or someone walks in with a drawn weapon.
2. **Upper Cedar Sauna Bench** (`core/blocks/seat.gd` scene markers `sauna_seat_0..2`)
   - Record: Fixed scene seats (`m:<cx,cz>:sauna_seat_0..2`, `heft: "static"` part of building) along the baked `2.60 m` upper cedar bench (`x = -5.10, y = 0.45, z = -4.05, -3.18, -2.30`), yaw `+1.5708` (facing `+X` toward the glazed sauna partition and `SAUNA_DOOR` at `-2.65, -3.15`).
   - Where it stands: Inside the enclosed rear-west cedar sauna room (`x: -5.66..-2.65, z: -4.66..-1.70`).
   - When used: Offers `[E] Sit` inside the `2.75 m`-high timber room, giving players a secluded 3-person booth with a narrow `1.40 m` observation window onto the main hall (`z = -1.70`).
   - Before You, After You: One or two visitors sit quietly in the sauna (`60–120 s`); every half-hour the `Thermal attendant` walks in through `SAUNA_DOOR` (`1.34 × 2.25 m`), pauses at `SAUNA_BENCH_POS` (`-4.10, 0.00, -3.15`) for `8 s` to check the heat, and returns to `ROBE_COUNTER_POS` (`+3.20, 0.00, -1.00`).
3. **Rolled Sage Towel Bundle** (`props/towel_bundle`)
   - Record: `made_of: "soft"`, `mass: 2.0`, `box: [0.34, 0.18, 0.28]`, `heft: "pocket"`, `height: "low"`, `verbs: ["pick_up", "throw"]`, `shot: "shove"`, `car: "shoves"`, `pushed: "kicked"`, `burned: "scorches"`, `health: 0`.
   - Where it stands: A loose stack on the west end of the sage-stone robe counter (`x = +2.10, y = 0.97, z = -1.85`), distinct from the baked towel stack at `x = +4.05` and reachable from `ROBE_COUNTER_POS` (`+3.20, 0.00, -1.00`).
   - When used: `[E] Pick up` (`pocket`) and `throw` lets players pelt guests in the soaking basin or across the lobby (`soft` material makes a dull thud, zero lethal damage, triggers `bumped`/`insulted` reactions if it hits an NPC).
   - Before You, After You: Arriving guests pause at `SPA_RECEPTION_POS` (`+3.20, 0.00, -3.10`), step to `ROBE_COUNTER_POS` (`+3.20, 0.00, -1.00`), and carry a towel (`pose: "carry"`) toward the basin edge (`BASIN_EDGE_POS` at `+0.20, 0.00, +2.50`).

## What people say
*(Rewritten in American Midwest voice per `PACK.md`.)*
```json
{ "id": "damhead_spadesk_1", "job": ["Spa receptionist"], "hours": [8, 13], "text": "Day pass is twice what a week at the Y costs, robes are behind me, and please kick your boots off before you walk around the soaking pool." },
{ "id": "damhead_spadesk_2", "job": ["Spa receptionist"], "text": "Brochure says the pool's fed by a natural limestone spring. It's county city water through a boiler under the slab, same as your shower." },
{ "id": "damhead_spadesk_3", "job": ["Spa receptionist"], "mood": ["short"], "text": "Phones on silent, please. Half of downtown drives out here just to stop flinching every time an alert pings." },
{ "id": "damhead_spadesk_4", "job": ["Spa receptionist"], "mood": ["warm"], "text": "Early morning's the best slot. Just sunrise off the lake and two retirees napping on the cedar loungers." },
{ "id": "damhead_spaatt_1", "job": ["Thermal attendant"], "hours": [13, 18], "text": "Sauna's sitting at one-eighty-five. Do ten minutes, not forty—I'm not dragging another broker out by his ankles." },
{ "id": "damhead_spaatt_2", "job": ["Thermal attendant"], "hours": [18, 21], "text": "Forty wet towels to run before nine, and the nearest laundromat's clear over in Tolvermill if our washer quits again." },
{ "id": "damhead_spaatt_3", "job": ["Thermal attendant"], "text": "Megacorp Properties hiked the lease again in April. Good thing stressed-out city executives never run out of cash." },
{ "id": "damhead_spaatt_4", "job": ["Thermal attendant"], "weather": ["rain", "storm"], "text": "Everybody loves watching a thunderstorm roll across the reservoir through fourteen-foot glass when they're neck-deep in hot water." }
```

## Its sign
- Name over the door: `HEADWATER SPA` (smaller sub-line: `SAUNA & SOAKING HOUSE`).
- Colours: Board `#353c42` (matte slate-zinc matching `COLOURS["roof"]` mounted on the `-Z` street arrival canopy fascia at `x = +3.20, y = 2.52, z = -5.64`), lettering `#f7edd4` (soft warm travertine-cream), cedar end-trim `#9a6c40`; small `Megacorp Properties` brass landlord plaque beside `REAR_DOOR` (`landlord: "megacorp_properties"`).
- Lettering: Thin-stroke geometric sans capitals spaced wide across the `2.10 m` arrival canopy edge, under-lit from `08:00` to `21:00`.

## What a player will try
1. Walk straight into the `0.38 m`-high stone-coped thermal soaking basin (`x = -2.35, z = +2.45`) in dirty boots and combat gear: Because `0.38 m` is `knee` height (`<= climb.least 0.55 m`), `step_on` with a hop puts the player right onto the `tin_blue` water slab; standing in the basin triggers indignant `word` / `back_off` barks from the `Thermal attendant` and any lounger sitters (`"Boots out of the water!"`).
2. Pelt someone sitting inside the cedar sauna with a thrown `2 kg` towel bundle through `SAUNA_DOOR` (`-2.65, -3.15`): Hitting a seated NPC unseats them (`stood_for: "hurt"` / `"bumped"`): a low-nerve guest bolts out `TERRACE_DOOR` (`+2.80, +5.00`) in panic, while a `hothead` guest storms out of the `1.34 m` sauna doorway fists-up in a narrow slate hall.
3. Carry both `22 kg` cedar loungers out `TERRACE_DOOR` (`+2.80, +5.00`) and block `REAR_DOOR` (`+3.20, -5.00`) with them at `20:59` closing time: `hours_keeper.gd` lets anyone inside walk through the closing shutter at `21:00`, and an NPC walking into an `armful` (`22 kg`) lounger slides it aside (`hands.push`) rather than getting permanently wedged in the doorway (`give_up` safeguard in `people.md` section 6).

Next: `staging/gemini/sheet_damhead_realty_office.md`.
