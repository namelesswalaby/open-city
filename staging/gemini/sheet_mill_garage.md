# Building Sheet: `mill_garage`

*By Gemini, 2026-12-14, from `staging/gemini/PACK.md` item 11.*

## Chosen
- **Block & trade keys**: `mill_garage` stands in `mods/base/blocks/mill_falls.tscn` as building `"id": "garage"` (`pos [67, 0.0, 19]`, `yaw: 90`, facing Main Street at the south end of Tolvermill opposite the boarded house `house_2` and beside `house_10`, with `GarageDrive` and `GarageSide` gravel paths). Used `base:mill_falls` as the `at` key with `only_near: true`. Because the model has a permanently open `3.20 × 2.50 m` vehicle portal (`BAY_DOOR`, empty hinge pintles, no rolling shutter) and is a private residential timber garage rather than a commercial filling station, it is omitted from `shops.json` shutters (always physically open to drive or walk into).
- **Jobs**: Assigned one local evening job, `"Tolvermill shade-tree mechanic"` (`[15, 21]`, `share: 1`, `only_near: true`), reflecting a Wendwater/village shift worker who maintains their own car and patches neighbours' brakes and exhausts between shifts to avoid paying city dealership rates.
- **No baked loose duplicates**: `art/mill_garage.py` bakes the east workbench (`x: +1.95..+2.56, z: -1.42..+1.08`), bolted vice, red 2-drawer tool chest, 4-tier parts shelf (`z: -3.53..-1.92`), and tucked trolley jack (`2.26, -1.68`). Loose interactive props sit clear in the open bay apron (`GarageDrive`), the west wall border (`x: -2.20`), and the front-east walk corner near `SIDE_DOOR`.

## Why it is here
Put up beside the south-end frame cottages as a private one-bay timber shed by a Tolvermill shift worker who cannot afford Port Accord main-dealer labour rates or Megacorp diagnostic fees. Every patch on the shell tells the same budget story—galvanised rot flashing along the damp sill, fresher pine clapboards where rain splashed the pier, one shiny replacement corrugated roof sheet sealed with black bitumen mastic, and two spare boards tucked across the `3.22 m` collar ties. In 2030 it keeps half the village's older saloons and Borg pickups roadworthy for the daily commute out to Wendwater Laboratories and Oxgate.

## Who works here
Row for `mods/base/people/jobs.json` (private open bay, no shutter in `mods/base/hours/shops.json`):

```json
{ "name": "Tolvermill shade-tree mechanic", "at": ["base:mill_falls"], "share": 1, "hours": [15, 21], "only_near": true }
```

## Who lives here
Nobody sleeps inside the garage (`homes.json`: omitted / `0`); it is a `5.5 × 7.5 m` detached residential outbuilding belonging to the household of neighbouring `house_10` / `house_1` across the street.

## Three things a player can use

1. **Loose Spare Tyre** (`props/tyre`)
   - Record: `made_of: "plastic"` (rubber), `mass: 9.0`, `box: [0.64, 0.22, 0.64]`, `heft: "light"`, `height: "low"`, `verbs: ["step_over", "push", "carry", "throw"]`, `shot: "shove"`, `car: "shoves"`, `pushed: "kicked"`, `burned: "burns"`, `health: 27`.
   - Where it stands: Two loose seasonal tyres stacked flat against the interior west rubber door-guard strip (`x = -2.18, y = 0.00, z = +2.45`), clear of the `3.20 m` vehicle portal (`BAY_DOOR` at `x = -0.35`) and engine drip pan (`-0.35, -1.35`).
   - When used: At `9 kg` (`light`), walking into a tyre rolls or kicks it out of the way without stopping a player; `[E] Carry` and `[E] Throw` let a player heave tyres across `GarageDrive` into Main Street traffic or stack them as makeshift chocks.
   - Before You, After You: Between `15:00` and `21:00`, the shade-tree mechanic walks between the east workbench (`+1.95, -0.20`), the west tyre stack, and the front portal (`-0.35, +3.75`) inspecting the bay (`pose: "carry"` when shifting a tyre); after the player leaves, displaced tyres reset past `300 m`.
2. **Oil-Stained Workshop Stool** (`props/chair`, `like: "chair"`)
   - Record: `made_of: "wood"`, `mass: 6.0`, `box: [0.42, 0.46, 0.42]`, `heft: "light"`, `height: "knee"`, `verbs: ["step_on", "push", "carry", "throw", "sit"]`, `shot: "break"`, `car: "shoves"`, `pushed: "kicked"`, `burned: "burns"`, `health: 27`, `seats: {"height": 0.45, "count": 1}`.
   - Where it stands: Beside the front-north end of the east workbench (`x = +1.55, y = 0.00, z = +1.25`), tucked between the bolted cast-iron vice (`+2.04, +0.86`) and the open east pedestrian entrance (`SIDE_DOOR` at `x = +2.75, z = +2.18`), clear of a parked saloon's passenger door swing.
   - When used: Offers `[E] Sit` under the east daylight workbench lamp (`1.75, 2.54, -0.20`), or `[E] Carry` / `Throw` as a `6 kg` light prop; reversing a car crookedly into the bay kicks the stool skidding across the concrete without wedging the wheels.
   - Before You, After You: Neighbours dropping by for a favour sit here for `30–90 s` talking over the workbench while the owner tinkers at the vice; if a shot or car crash alarms them, they stand up and dart straight out `SIDE_DOOR` onto `GarageSide`.
3. **East Workbench & Galvanised Oil Drip Bay** (scene interaction marker on the open vehicle bay `(-0.35, 0.00, -0.50)` and workbench vice `(+1.95, 0.89, +0.86)`)
   - Record: Fixed workshop station (`heft: "static"`, `made_of: "wood"` / `"metal"`); open drive-in bay (`3.20 × 2.50 m` clear portal, `3.17 m` headroom under the `3.22 m` collar ties, rear bumper-stop rail at `z = -3.535`).
   - Where it stands: Full central slab of `mill_garage` (`x: -2.57..+1.95`, `z: -3.57..+3.57`), directly over the galvanised oil drip pan (`-0.35, -1.35`) and beside the red tool chest (`+2.30, -1.04`) and trolley jack (`+2.26, -1.68`).
   - When used: Driving a damaged saloon or pickup cleanly into the bay and pressing `[E] Patch up` at the workbench (`+1.55, +0.20`) runs a brief spanner-and-ratchet sound (`3 s`) that straightens light bodywork / clears a smoking radiator (a modest village DIY fix, slower and rougher than a full city service bay, free when no one objects or raising a bark if the player drove in hot).
   - Before You, After You: In the late afternoon (`16:00–20:00`) the shade-tree mechanic stands facing the east workbench (`+1.65, -0.20`) under the dedicated task light, occasionally stepping out onto `GarageDrive` to watch traffic pass the south field gate before going home at `21:00`.

## What people say
Lines in the form of `mods/base/talk/talk.json`:

```json
{ "id": "mill_garage_1", "job": ["Tolvermill shade-tree mechanic"], "hours": [15, 19], "text": "Main dealer inside the Collar wants a month's rent just to plug a scanner in. Give me a vice, a breaker bar, and twenty minutes." },
{ "id": "mill_garage_2", "job": ["Tolvermill shade-tree mechanic"], "text": "That shiny patch on the west roof cost me half a Saturday and a bucket of tar. Still beats letting Megacorp Properties buy the shed." },
{ "id": "mill_garage_3", "job": ["Tolvermill shade-tree mechanic"], "mood": ["short"], "text": "Mind the drip tray and don't lean on the red box. Every spanner on that pegboard is in order for a reason." },
{ "id": "mill_garage_4", "job": ["Tolvermill shade-tree mechanic"], "weather": ["rain", "storm"], "text": "Pull it right over the pan if you're dripping water. Timber sill's already had enough galvanised flashing bolted onto it." }
```

## Its sign
- Name over the door: None (`mill_garage` is an unbranded private residential timber garage with no shopfront fascia, matching `art/mill_garage.py`). At most a small weathered hand-stencilled timber strip nailed beside the empty iron hinge pintle on the east portal jamb: `PRIVATE BAY · MIND THE SILL`.
- Colours: Timber board `#d1c8b2` (matching weathered buff-cream `boards`), trim `#496354` (muted village green), stencil lettering `#373a3c` (charcoal iron), lit only by the single exterior dusk bulkhead lamp (`#f0ebd9`) centred at `(-0.35, 2.98, +3.78)` above the corrugated drip hood. Private freehold (`landlord: "private"`).
- Lettering: Rough utility stencil capitals, unlit except for the spill from the bulkhead lamp overhead.

## What a player will try
1. Ram a full-size lorry or Borg 220 pickup at high speed straight into the `3.20 × 2.50 m` open vehicle portal (`BAY_DOOR` at `x = -0.35`) to hide from police: A sedan or Borg pickup clears both the `3.20 m` width and `2.50 m` lintel cleanly, rolling over the sheet-metal oil drip pan until the front bumper meets the `0.52 m`-high rear timber bumper-stop rail (`z = -3.535`), while a tall box lorry slams straight into the heavy timber lintel (`y = 2.50 m`) and jams half-in, half-out across `GarageDrive`.
2. Duck out the pinned-open `1.08 × 2.22 m` east pedestrian door (`SIDE_DOOR` at `x = +2.75, z = +2.18`) after ditching a stolen car inside the bay: Because the bay gives full door-swing clearance along the west rubber strip and an unobstructed path past the workbench to `SIDE_DOOR`, a player can abandon a smoking car inside, slip straight onto `GarageSide` toward `MillYard`, and break line-of-sight before patrol cars pull up on Main Street.
3. Shoot the oil-stained drip pan (`-0.35, -1.35`) or the dark waste-oil jerrycan on the bottom parts shelf (`+2.30, 0.26, -2.26`) to blow the shed up: Until full fire spread lands (`docs/objects.md` job 15), bullets spark off the galvanised metal (`metal` material `hit` sound) and scatter the light loose tyres/stool while triggering a `shot_heard` flee response from anyone inside—and once fire rules land, the oil pan (`burned: "burns"`) ignites a contained floor blaze without collapsing the structural timber shell.

Next: `staging/gemini/sheet_mill_pharmacy.md`.
