# `oxgate_car_wash` — 1968 Oxgate Strip 4-Bay Coin Car Wash & Vacuum Island

**Town**: Oxgate (Postwar highway strip / main drag — `docs/towns/oxgate.md` items 22 & 28)  
**Round**: Standing List Round 24 (4/4)  
**Canonical lore**: `docs/towns/oxgate.md:74, 80` — *"Postwar · The strip, on the highway through town: tall signs and uneven forecourts on both sides"*, *"The main drag, the national road east of the highway: the busiest businesses at the crossroads and at each mile road (gas, fast food, a hotel, car dealers)"*.

## Already there

Checked `art/data/oxgate_*.json` (124 models), `docs/towns/oxgate.md`, and `mods/base/lore/city.md`:

- **Existing Oxgate auto / strip models**: `oxgate_bowling_alley`, `oxgate_drive_in`, `oxgate_motors`, `oxgate_roller_rink`, `oxgate_self_storage`, `oxgate_truck_stop`.
- **Gap filled**: No self-serve coin car wash exists in Oxgate or anywhere on its postwar highway strip.

## Why it exists

Gives Oxgate's highway strip a playable 1968 Midwest auto-culture landmark: four drive-through self-serve wash bays wide and tall enough for pickups and cars, glazed ceramic divider walls with yellow safety bollards, overhead swinging wash booms, coin-selector panels, a west mechanical/vending bay crowned by a `6.85 m` Googie highway pylon sign, and an east curbed dual coin-vacuum island.

## Size & siting

- **Overall footprint**: ~`24.6 × 11.4 × 6.9 m` (`x = -12.30 .. +12.30 m`, `z = -5.60 .. +5.80 m`, `y = 0.00 .. 6.90 m`).
- **Orientation**: `+Z` is the highway-strip entrance front (prominent cantilevered aqua-and-coral canopy fascia, `6.85 m` corner pylon sign, bill-changer/vending alcove, 4 open drive-through wash bays); `-Z` is the open drive-out rear apron.
- **Layout**: `3.20 m` west mechanical/vending bay + four `4.35 m` c/c drive-through wash bays (`4.05 m` clear width × `3.45 m` clear height) + east concrete-curbed dual stainless coin-vacuum island (`x = +10.60 .. +12.10 m`).

## Access, doors & interior

- **Four unobstructed drive-through bays (`+Z` to `-Z`)**: Flush concrete slab (`y = 0.04 m`) with central steel grated trench drains, `4.05 × 3.45 m` clear drive openings, yellow bumper bollards guarding every divider end, overhead chrome wash booms mounted cleanly at `y = 3.25 m`, bay fluorescent fixtures, and wall-mounted red-and-chrome coin selector boxes.
- **West mechanical bay & vending alcove**: Recessed `+Z` front alcove with stainless bill changer & red/yellow towel vending machines; closed rear steel equipment door (`-Z`).
- **East coin-vacuum island**: Raised concrete island curb carrying two gleaming stainless coin vacuums with dark hoses, coral tops, trash receptacles, and a tall overhead lot lamp standard.

## Signs (blank `sign_panel`)

- **Highway-strip Googie corner pylon sign**: `2.20 × 1.65 m` double-sided blank `sign_panel` framed in coral & aqua atop twin chrome posts at the front-west corner (`y = 5.05 .. 6.70 m`).
- **Front canopy fascia signboard**: `14.60 × 0.84 m` blank `sign_panel` spanning the `+Z` cantilevered aqua-and-coral roof canopy.
- **Rear exit fascia signboard**: `11.20 × 0.72 m` blank `sign_panel` on the `-Z` canopy fascia.

## Parts & materials

- **Two parts**: `oxgate_car_wash` (visible mesh) + `solid-colonly` (mechanical bay, 5 bay divider walls leaving all 4 drive-through bays completely open, bumper bollards, vacuum island & machines, floor slab).
- **Role palette**: `block_cream` (glazed cream ceramic-block bay partitions & mechanical room), `aqua` (mid-century bright car-wash aqua canopy fascia & tile racing stripe), `coral` (retro coral-red speed trim, pylon frame, selector boxes & vacuum domes), `yellow` (high-visibility safety crash bollards & vending trim), `chrome` (overhead wash booms, coin vacuums, pylon posts & bill changer), `concrete` (brushed wash apron & vacuum island curb), `drain_grate` (dark steel bay trench drain grates), `roof` (flat commercial canopy roof deck), `steel` (hose drops, rear equipment door & lamp pole), `lamp` (waterproof bay fluorescent fixtures & vacuum island light), `sign_panel` (blank corner pylon, `+Z` front & `-Z` rear canopy signboards).
