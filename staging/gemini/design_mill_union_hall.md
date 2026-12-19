# Design Sheet: Tolvermill Workers' Union & Village Meeting Hall (`mill_union_hall`)

*By Gemini, 2026-12-18 — Standing List Round 7 ("The next buildings", Tolvermill / Mill Village).*

## Chosen
- **Why Tolvermill needs it**: `staging/gemini/town_mill.md` (lines 10, 20) establishes Tolvermill (`base:mill_falls`) as a three-shift working-class village for Wendwater Laboratories plant hands, mill retirees, and independent shopkeepers, noting that the village still has **no community or union meeting hall** (whereas Stanehollow has `stanehollow_village_hall`). Adding a 1948 Midwest union & village hall fills Tolvermill's gap for shift-union meetings, town suppers, blood drives, and late-evening gatherings.
- **Voice & naming**: Midwest working river-village character, original names only, zero real unions/brands/people, zero currency units, strictly blank `sign_panel` surfaces for game-painted hall numbers and bulletins.

## Why it is here (Star Trek V)
Raised in 1948 by the old grist-mill and quarry-rail workers on a flat lot off Main Street using red-brick foundation piers and painted wood clapboard framing. After the mill shut in 1962, the hall survived as Tolvermill's shared civic meeting room; since 2004 the Wendwater Laboratories hourly local has leased the hall jointly with the village council, paying the heating bill in exchange for holding three-shift contract meetings, Friday fish fries, and winter warming nights under one unbranded roof.

## Footprint, orientation & doors (metres)
- **Footprint**: `9.60 × 7.60 m` enclosed brick-base & clapboard timber meeting hall (`x ∈ [-4.80, +4.80]`, `z ∈ [-3.80, +3.80]`), plus a full-width `1.50 m` covered front porch along `+Z` (`z ∈ [+3.80, +5.30]`, overall depth `9.10 m`).
- **Origin & facing**: Origin `(0, 0, 0)` on ground at main building footprint center; `+Z` faces Main Street / Village Green, `-Z` faces the rear parking lane.
- **Heights**: Completely step-free flush maple assembly floor `FLOOR_Y = 0.04 m`, eaves `3.70 m`, pitched dark-shingle gable roof ridge `5.45 m` (ridge along `Z`, flush front gable with crisp white rake bargeboards).
- **Doors** (all measured for a `0.70 × 1.80 m` player, step-free flush grade at `0.04 m`):
  - **Front assembly double doorway (`+Z`)**: `1.45 × 2.25 m` clear opening at `x = 0.0`, union-navy glazed timber entry door pinned cleanly open inward (`>= 1.15 m` clear pass-through).
  - **Rear kitchen & fire-exit door (`-Z`)**: `1.15 × 2.15 m` clear opening at `x = +2.85` under a dark-iron rain canopy.
- **Windows**:
  - Twin tall front sash windows flanking the entry (`+Z`, `x = ±3.05`, `1.45 × 1.45 m`).
  - Three evenly spaced tall hall windows along both west and east side walls (`x = ±4.80`, `z = -2.10, 0.0, +2.10`, `1.20 × 1.45 m`) plus a rear kitchen window (`-Z`, `x = -1.95`, `1.60 × 1.20 m`).

## Interior plan & exterior props
- **Walkable interior (`9.04 × 7.04 m` clear, `>= 2.20 m` center aisle)**:
  1. **North raised oak speaker stage & lectern (`x = 0.0, z = -2.55`)**: Low `0.24 m` timber platform with side access step, solid oak podium with brass gooseneck mic, and a blank framed hall banner/projection board (`sign_panel`, `2.60 × 0.85 m`) centered on the north wall.
  2. **Assembly seating rows (`x = -2.35` and `+2.15`, `z = +0.25` and `+1.45`)**: Two tidy banks of grounded navy-and-steel meeting chairs facing the podium, leaving a wide open central aisle and full wall circulation.
  3. **East coffee-urn & potluck serving counter (`x = +3.95, z = -0.35`)**: Long oak serving bar holding twin 40-cup stainless coffee urns, mug stacks, and serving trays.
  4. **South-west 2030 Shift-Coach & Meeting-Vote Board (One Note Different, `x = -3.85, z = +2.15`)**: Glowing teal wall display beside the front doors showing live ETA for the `05:40`, `13:40`, and `21:40` Wendwater works coaches alongside tonight's hall schedule, so outgoing night-shift workers know exactly when to sprint for the shelter.
- **Covered front porch (`+Z`, `z ∈ [+3.80, +5.30]`)**:
  - Four square white columns seated on red-brick plinth piers supporting a sloped dark-shingle porch canopy.
  - Blank white-framed front gable fascia `sign_panel` (`4.60 × 0.56 m`) lit by three gooseneck lamps above the porch roof.
  - Blank glass-fronted union & town bulletin case (`sign_panel`, `0.86 × 1.02 m`) mounted beside the front doors.
  - Grounded slatted timber porch bench on the west porch (`x = -2.95, z = +4.45`) and a heavy galvanized ash/trash drum + notice stand on the east porch (`x = +3.35, z = +4.45`).

## Three things a player can use (`docs/objects.md`)
1. **Speaker Podium & Hall Mic (`x = 0.0, z = -2.25`)**: Oak lectern on the low north platform. Using it taps the brass microphone and reads tonight's posted village/shift-union agenda. *Before You / After You*: A shop steward straightens a sheaf of shift-bus schedules; after the player taps the mic, a brief hollow thump rings through the hall.
2. **East Coffee-Urn Serving Counter (`x = +3.95, z = -0.35`)**: Twin 40-cup stainless urns along the east wall. Using it pours a hot mug of hall coffee. *Before You / After You*: Two retirees top off chipped mugs before the evening meeting; after the player flips the spigot, steam rises from the drip tray.
3. **Shift-Coach & Bulletin Display (`x = -3.85, z = +2.15`)**: 2030 wall screen inside the front-west corner. Using it checks the next Wendwater works coach departure and upcoming town supper dates. *Before You / After You*: A night-shift packer glances at the countdown timer while zipping her jacket; after the player taps it, the screen cycles from bus ETA to Friday's hall calendar.

## Materials, collider & budget
- **Role materials**: `brick_red`, `clapboard_sage`, `trim_white`, `union_navy`, `roof_shingle`, `porch_wood`, `maple_floor`, `plaster_in`, `oak_wood`, `stainless`, `ceramic_cream`, `iron_dark`, `brass`, `glass_dark`, `lamp_glow`, `screen_teal`, `sign_panel` (blank role material).
- **Parts**: 2 parts (`mill_union_hall` + `solid-colonly`); minimum part thickness `>= 0.036 m`; triangle budget `<= 4,000` tris.

Next: `art/mill_union_hall.py`.
