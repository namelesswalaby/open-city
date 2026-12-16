# Building Sheet: `damhead_boathouse`

*By Gemini, 2026-12-14, `staging/gemini/PACK.md` item 4. Saved as given. **Checked by Claude:** the boathouse stands in block `base:damhead_boathouse` (`mods/base/blocks/damhead_boathouse.tscn`), not `base:damhead_shore`, which does not exist; read every `at` below as `base:damhead_boathouse`.*

## Chosen
- **Block & trade keys**: Assigned to `base:damhead_shore` (the shoreline lot fixing the timber landing `0.65 m` above Damhead Water) and mapped in `mods/base/hours/shops.json` to trade `"boathouse"` (`open: [6, 20]`, `sign: "#f2ebd6"`), matching dawn flat-water rowing through dusk lock-up.
- **Door shutter rule**: `STAFF_DOOR` (`+2.25, -6.50`, `1.38 × 2.28 m`) takes the standard `hours_keeper.gd` shutter at `20:00`, while `LAKE_OPENING` (`-2.10, +6.50`, `3.60 × 2.75 m` onto the `15.36 m` timber landing) gets a wide double-width shutter entry in `core/blocks/trade.gd` so the whole shed locks cleanly overnight.
- **Unbaked hulls**: `art/damhead_boathouse.py` leaves the two padded timber trestles (`x = +2.10, z = +1.85` and `-1.25`) and the `3.60 × 15.36 m` landing apron unbaked on purpose; usable objects place a loose rowing skiff at the landing edge and loose gear inside without duplicating baked wall oars.

## Why it is here
Built by the Promenade hoteliers in 1929 after the electric car line brought summer regattas to Damhead Water, this twin-bay timber shed survived on a `0.85 m` stone flood plinth because the Works Board forbade petrol launches on the city's drinking reservoir. Today the Weir & Dormer Inn and a small subscription rowing club split its upkeep: hotel guests hire stable skiffs by the hour, while retired Port Accord solicitors keep slender sculls on the west racks and argue about wake rules. It earns its polygons as the one seamless land-to-water threshold where a player can walk straight through a building onto a `15.36 m` pier.

## Who works here
Rows for `mods/base/people/jobs.json` (paired with `"base:damhead_shore": { "damhead_boathouse": "boathouse" }` in `mods/base/hours/shops.json`, open `[6, 20]`):

```json
{ "name": "Boatman", "at": ["base:damhead_shore"], "share": 1, "hours": [6, 15], "only_near": true },
{ "name": "Slipway hand", "at": ["base:damhead_shore"], "share": 1, "hours": [12, 20], "only_near": true }
```

## Who lives here
Nobody (`homes.json`: omitted / `0`). Open king-post trusses (`EAVES = 3.30 m`, twin ridges `4.55 m`) with no loft floor.

## Three things a player can use
1. **Moored Wooden Skiff at the Landing** (`street/skiff` or `vehicles/rowboat`, `seats` + `enter`)
   - Record: Until a rowable boat vehicle lands, placed as `props/wooden_skiff` (`made_of: "wood"`, `mass: 85.0`, `box: [1.35, 0.52, 3.80]`, `heft: "heavy"`, `height: "knee"`, `verbs: ["step_on", "push", "sit"]`, `seats: {"height": 0.42, "each": 1.10, "back": "-z"}`, `shot: "break"`, `burned: "burns"`, `health: 380`) tied alongside the east edge of the timber landing (`x = -0.10, y = -0.35, z = +14.20`), clear of the outboard mooring posts (`x = -0.19` and `-4.01`).
   - Where it stands: Floating/resting flush against the mid-landing planks outside `LAKE_OPENING` (`z = +6.95..+22.31`).
   - When used: Offers `[E] Sit` on its three thwarts (`y = 0.42 m`) so two or three players can sit out over Damhead Water; pushing (`heavy`: slow slide) or ramming shoves it off the tie line.
   - Before You, After You: Morning hotel guests walk down through `STAFF_DOOR` (`+2.25, -6.50`), pause by the landing mooring posts (`z = +14.00`), and sit on the mid-thwart for `40–90 s` looking across toward the bell-mouth spillway before walking back ashore.
2. **Loose Buoyancy Aid** (`props/lifejacket`)
   - Record: `made_of: "soft"`, `mass: 1.4`, `box: [0.34, 0.32, 0.18]`, `heft: "pocket"`, `height: "low"`, `verbs: ["pick_up", "throw"]`, `shot: "shove"`, `car: "shoves"`, `pushed: "kicked"`, `burned: "scorches"`, `health: 0`.
   - Where it stands: Dropped on a timber crate just forward of the rear-east drying pegs (`x = +3.35, y = 0.42, z = -3.40`), clear of the `STAFF_DOOR` entry path (`x = +2.25`).
   - When used: `[E] Pick up` (`pocket` heft) puts the amber vest in hand to toss at another player or chuck off the pier (floats if water buoyancy applies to `soft` `150 kg/m³`).
   - Before You, After You: At `19:30`, the `Slipway hand` walks from the landing apron (`z = +8.00`) back to the rear-east pegs (`x = +3.86, z = -3.40`) carrying damp vests (`pose: "carry"`) before shutting the doors at `20:00`.
3. **Spar-Varnish Tin on the East Workbench** (`props/varnish_tin`)
   - Record: `made_of: "metal"`, `mass: 2.2`, `box: [0.16, 0.20, 0.16]`, `heft: "pocket"`, `height: "low"`, `verbs: ["pick_up", "throw"]`, `shot: "burst"`, `car: "shoves"`, `pushed: "kicked"`, `burned: "explodes"`, `health: 15`.
   - Where it stands: On the south end of the east rigger workbench (`x = +3.80, y = 0.91, z = +5.05`), beside the cast-iron vice (`z = +4.85`) and reachable from `BENCH_POS` (`+3.00, 0.00, +4.10`).
   - When used: `[E] Pick up` and `throw` hurls a `2.2 kg` solvent tin; shooting it (`shot: "burst"`) sprays amber varnish splash and alerts anyone inside the `9 × 13 m` shed.
   - Before You, After You: All morning (`07:00–11:30`), the `Boatman` alternates between `BENCH_POS` (`+3.00, 0.00, +4.10`) and `TRESTLE_POS_N` (`+0.95, 0.00, +1.85`), checking fittings on the empty trestles.

## What people say
*(Rewritten in American Midwest voice per `PACK.md`.)*
```json
{ "id": "damhead_boatman_1", "job": ["Boatman"], "hours": [6, 11], "text": "Oars and paddles only on Damhead Reservoir. Water authority caught a guy from downtown with a gas outboard back in nineteen and fined him half what his truck was worth." },
{ "id": "damhead_boatman_2", "job": ["Boatman"], "text": "Stay clear of the northeast buoy line. That bell-mouth intake doesn't care how strong a swimmer you are." },
{ "id": "damhead_boatman_3", "job": ["Boatman"], "mood": ["short"], "text": "Don't lean on the sawhorses with gravel on your jacket. Took me three coats to get that cedar right." },
{ "id": "damhead_boatman_4", "job": ["Boatman"], "weather": ["clear"], "text": "Water's flat as glass clear across to the dam today. Row past the point and you're floating right over old Lower Street." },
{ "id": "damhead_sliphand_1", "job": ["Slipway hand"], "hours": [12, 17], "text": "Inn guests rent a skiff for an hour and bring it back in twelve minutes with blisters. Every sunny afternoon." },
{ "id": "damhead_sliphand_2", "job": ["Slipway hand"], "hours": [17, 20], "text": "Counting oars back onto the west rack before eight. One missing means somebody drifted down by the gauge house again." },
{ "id": "damhead_sliphand_3", "job": ["Slipway hand"], "mood": ["warm"], "text": "Head on out to the end of the dock if you want. Best breeze in Damhead and nobody charges you just to stand on wood." },
{ "id": "damhead_sliphand_4", "job": ["Slipway hand"], "weather": ["rain", "storm"], "text": "Nobody rows when a squall rolls across the county. One rumble of thunder and every lawyer on the lake rows like his life depends on it." }
```

## Its sign
- Name over the door: `DAMHEAD BOAT CLUB` (smaller lower line: `ROWBOAT RENTALS · NO GAS MOTORS`).
- Colours: Board `#3d5448` (painted boathouse spruce-green matching `COLOURS["trim"]` mounted across the west bay `+Z` timber gable tie at `x = -2.10, y = 3.12, z = +6.52`, mirrored by a small `0.90 × 0.28 m` board above `STAFF_DOOR` at `-Z`), lettering `#f2ebd6` (chalky off-white matching `lamp`), blade-stripe accent `#c98e32` (`tin_yellow`); `landlord: "private"`.
- Lettering: Stencilled block boatyard capitals with an oar-blade emblem at each end, lit by a caged marine bulkhead lamp until `20:00`.

## What a player will try
1. Drive a car straight through the `3.60 × 2.75 m` `LAKE_OPENING` (`x = -2.10, z = +6.50`) and use the `15.36 m` timber landing as a launch ramp into Damhead Water: You cannot enter from the landward `-Z` side in a car (`STAFF_DOOR` is `1.38 m` wide), so the player will thread a car along the shoreline bank onto the `3.60 m`-wide landing planks (`z = +6.95..+22.31`), bounce between the solid `0.22 m` mooring posts (`3.60 m` clear between posts), reverse inside the west bay for a run-up, and launch off the `0.65 m` pier end straight into the reservoir.
2. Shoot the `2.2 kg` varnish tin on the east workbench during a gunfight inside the shed: The tin bursts (`shot: "burst"`), spattering the vice bench and sending both the `Boatman` and `Slipway hand` sprinting out opposing exits (`STAFF_DOOR` uphill, `LAKE_OPENING` down the pier—where a cornered low-nerve NPC leaps into the water or cowers at `z = +22.00`).
3. Shove a bystander sitting on the edge of the `15.36 m` landing into the reservoir: Bumping or shoving an NPC near the open pier edge (`x = -3.70..-0.50`, no handrails along the boarding edge by design) unseats or ragdolls them `0.65 m` down into the water, triggering `swim` / splash recovery and witness barks from the shore.

Next: `staging/gemini/sheet_damhead_spa.md`.
