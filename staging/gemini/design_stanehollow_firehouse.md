# Design Sheet: Stanehollow Volunteer Firehouse (`stanehollow_firehouse`)

*By Gemini, 2026-12-18 — Standing List Round 7 ("The next buildings", Stanehollow).*

## Chosen
- **Why Stanehollow needs it**: Every other town now has dedicated emergency cover (`damhead_rescue_house`, `mill_firehouse`, `oxgate_firehouse`), while Stanehollow (`art/stanehollow_*.py`) has its chapel, pub, railway and quarry stations, works shops, village hall, post office, garage, schoolhouse, feed mill, and general store—yet **no volunteer firehouse**. A rural quarry-and-farming valley with timber feed mills, hay barns, and blasting yards needs its own single-bay volunteer fire & brush-truck station right off Station Street.
- **Voice & naming**: Midwest limestone-quarry and rural-volunteer character, original names only, zero real agencies/brands/people, zero currency units, strictly blank `sign_panel` surfaces for game-painted station numbers and names.

## Why it is here (Star Trek V)
Built in 1962 by Stanehollow's volunteer fire association using quarried local limestone blocks for the lower walls and barn-red corrugated steel siding above, paid for by annual township fish-fry fundraisers and a standing mutual-aid stipend from the quarry company. In 2030 twelve local mechanics, quarry operators, and farmers still staff the pumper-tanker on pager call—making the single concrete bay, overhead siren pole, and gear pegs along the east wall a working piece of village life rather than a museum.

## Footprint, orientation & doors (metres)
- **Footprint**: `8.60 × 7.80 m` single-bay quarry-stone & red-steel firehouse (`x ∈ [-4.30, +4.30]`, `z ∈ [-3.90, +3.90]`), plus a `1.60 m` flush concrete apparatus apron along `+Z` (`z ∈ [+3.90, +5.50]`, overall depth `9.40 m`).
- **Origin & facing**: Origin `(0, 0, 0)` on ground at the main building footprint center; `+Z` faces Station Street, `-Z` faces the rear fill-hydrant yard.
- **Heights**: Flush grade-level concrete bay floor `FLOOR_Y = 0.04 m`, eaves `4.30 m`, pitched galvanized-steel gable roof ridge `5.95 m` (ridge along `Z`), topped near the front ridge by a short steel roof siren mast (`y = 7.35 m` peak) with yellow civil-defense/volunteer horn housing.
- **Doors** (all measured for a rural pumper truck and a `0.70 × 1.80 m` player, step-free flush grade at `0.04 m`):
  - **Main apparatus bay (`+Z`)**: `3.60 × 3.85 m` clear drive-in opening at `x = -1.65`, with a rolled-up white glazed sectional overhead door tucked cleanly at the bay header, flanked by yellow steel bumper bollards and a red flashing beacon.
  - **Front volunteer duty door (`+Z`)**: `1.15 × 2.20 m` clear opening at `x = +2.55`, fire-red steel entry door pinned cleanly open inward (`>= 0.94 m` clear pass-through) under a short metal rain brow.
  - **Rear hose & tanker-fill door (`-Z`)**: `1.15 × 2.15 m` clear opening at `x = +2.55` opening onto a rear concrete pad.
- **Windows**:
  - East front duty-room window (`+Z`, `x = +2.55`? No, beside door at `x = +1.10` or on east wall `+X`, `z = +0.55`, `1.50 × 1.25 m`), west bay window (`-X`, `z = 0.0`, `1.60 × 1.25 m`), and rear bay window (`-Z`, `x = -1.65`, `1.80 × 1.25 m`).

## Interior plan & exterior props
- **Walkable interior (`8.04 × 7.24 m` clear)**:
  1. **West full-depth concrete pumper bay (`x ∈ [-4.00, +0.55]`)**: Painted yellow wheel-guide strips on the concrete slab, coiled tan fire-hose rack along the rear wall (`-Z`), and a blue/brass high-flow tanker refill pipe manifold along the west wall.
  2. **East volunteer turnout-gear wall & radio desk (`x ∈ [+1.15, +3.85]`)**: Open steel bunker-gear bench and coat pegs stocked with yellow-striped coats, red helmets, and tall rubber boots (`z = -1.65`), plus a compact oak volunteer radio & pager desk near the front entry (`x = +2.55, z = +1.35`).
  3. **2030 Quarry-Blast & Brush-Fire Weather Telemetry Panel (One Note Different, `x = +3.94, z = +1.85`)**: Wall-mounted brushed-steel monitor inside the duty alcove showing county wind speed, dry-field fire index, and today's quarry blasting window so volunteers don't roll the pumper on scheduled shot noise.
- **Front facade & apron (`+Z`, `z ∈ [+3.90, +5.50]`)**:
  - Blank white-trimmed front gable fascia `sign_panel` (`4.80 × 0.56 m`) above the bay door lit by twin gooseneck barn lamps.
  - Blank exterior fire-danger & pancake-breakfast notice board (`sign_panel`, `0.85 × 1.00 m`) beside the duty door.
  - Classic red cast-iron fill hydrant bolted cleanly to the west apron corner (`x = -3.75, z = +4.85`) and a steel folding-sign A-frame (`sign_panel`) or hose-bib post beside the east apron.

## Three things a player can use (`docs/objects.md`)
1. **Volunteer Pager & Quarry-Blast Telemetry Board (`x = +3.94, z = +1.85`)**: 2030 digital weather and blasting-schedule screen beside the duty desk. Using it checks today's rural brush-fire index and next quarry blast window. *Before You / After You*: A volunteer mechanic wipes grease off his hands and checks the wind gust bar; after the player taps the panel, the dry-grass indicator updates and logs a radio check.
2. **Volunteer Turnout-Gear Rack (`x = +3.55, z = -1.65`)**: Open steel pegs with bunker coats, boots, and numbered red helmets. Using it reads the current on-call volunteer crew list. *Before You / After You*: A local farmer hangs a freshly washed turnout jacket on the end hook; after the player inspects the pegs, the roster chalk marks full crew on call.
3. **Roof Siren Test Switch & Radio Desk (`x = +2.55, z = +1.35`)**: Oak dispatcher table with base-station microphone and noon-whistle toggle box. Using it checks the weekly Saturday noon siren test schedule. *Before You / After You*: The volunteer chief logs battery voltage on a clipboard; after the player flips the lamp check, the desk indicator blinks green.

## Materials, collider & budget
- **Role materials**: `limestone_quarry`, `metal_red`, `roof_galv`, `trim_white`, `fire_red`, `concrete_floor`, `apron_concrete`, `plaster_in`, `safety_yellow`, `oak_wood`, `steel_grey`, `hose_tan`, `iron_dark`, `brass`, `glass_dark`, `beacon_red`, `lamp_glow`, `screen_teal`, `sign_panel` (blank role material).
- **Parts**: 2 parts (`stanehollow_firehouse` + `solid-colonly`); minimum part thickness `>= 0.04 m`; triangle budget `<= 3,500` tris.

Next: `art/stanehollow_firehouse.py`.
