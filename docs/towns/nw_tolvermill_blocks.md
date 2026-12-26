# NW Quadrant Detail Spec — Layer 1: Tolvermill Block-by-Block Layout

**Status:** PAPER SPEC — Layer 1 of [nw_spec.md](nw_spec.md) (**Do NOT assign coding agents before Jan 1 ships.**)  
**Scope:** Exact 100 m × 100 m square-by-square layout for Tolvermill's 4 sub-zones (`[-66..-60, -71..-64]`), mapped directly onto verified `.glb` assets in `mods/base/models/` and exact road/river coordinates in `mods/base/maps/region.json`.

**Coordinate Convention (`tools/map_sections.json`):**  
Square `[i, j]` spans `x = (i - 0.5)*100 .. (i + 0.5)*100`, `z = (j - 0.5)*100 .. (j + 0.5)*100`. North is `-z`, South is `+z`, West is `-x`, East is `+x`.

**Hard Rules Across Every Square Below:**
- **1-Material Painted-Sheet Gate (CRITICAL):** Zero unpainted multi-material `.glb` models (`13–24 mats, 0 imgs`) may be placed in Tolvermill. Every placed building must be a **`mats == 1` painted-sheet mesh + `_far.glb` LOD** (optional glass/door sub-mesh only). Swap directly to already-painted `1-mat` kit models (`kit_country_church_painted`, `kit_school_small_painted`, `mill_glebe_duplex_painted`, etc.) where they fit, and bake remaining unique `mill_*` landmarks in prerequisite **Piece P1.5** before P2/P3 place blocks.
- **Parked cars:** `<= 6` per 100 m square (curb, driveways, and lots combined).
- **Road clearance:** No building or bollard within `6 m` of road centerline (`mill_town_street_ew`, `mill_town_street_ns`, `mill_town_link`, `mill_town_bridge`) unless registered in `carry_ways`.
- **Ghost-town tone (Sun–Wed):** Sparse parked cars (1–2 per square in core), visibly boarded-up Megacorp Properties houses, shuttered festival booths until Thu–Sat.
- **Zero dairy/cattle:** Do **NOT** place `mill_creamery.glb` (violates 2030 no-cows canon).
- **Strict American English** on every sign (`Parking Lot`, `General Store & Post Office`, `Miles`, `Trucks`).

---

## Sub-Zone A: Mill Grounds (Walking-Only) — 2 Squares

### Square `[-64, -67]` (`x -6450..-6350, z -6750..-6650`) — **EXISTING (`base:mill_falls`)**
- **Keep untouched:** `Dam`, `Headgate`, `mill_gate`, `Falls`, `Pool` (`y = 2.62 m`), `Inlet`, `Bridge` (covered bridge), `Mill` (`x +28, z +4.5` local), `Race`, `FallsSound`.
- **Additions (no geometry change to dam/falls/bridge):**
  - **Walking-only bollards (`kit_lot_bollard.glb`)**: 3 removable-look bollards at the east bridge apron (`(-6356, -6745)`) and 3 at the west bridge apron (`(-6444, -6745)`), leaving `1.8 m` pedestrian gaps so cars cannot enter mill grounds while players walk/bike freely.
  - **Mill Porch Flour Shop**: Interactive porch counter + flour-sack props inside the existing `Mill` porch (`Tolvermill Flour — Family Ground Since 1808`, non-Megacorp).
  - **Overlook benches**: 2 benches facing the falls on the east bank path.
  - **Parked cars:** `0` (walking-only).

### Square `[-65, -67]` (`x -6550..-6450, z -6750..-6650`) — **West Bridge Approach & Mill Overlook**
- **Road:** `mill_town_bridge` runs diagonally through south edge toward `(-8050, -6450)`.
- **Buildings & Props:**
  - `mill_toll_house.glb` (historic 1820s stone/timber toll cottage, now unmanned tourist info kiosk with Tolvermill Boat Festival poster board `tolvermill_fest_tall` + `tolvermill_flour_wide`) on north side of bridge approach, facing south.
  - Small 4-space gravel pull-off parking bay (`kit_bay_rows_6_painted.glb` trimmed/4 bays) west of the bollards for mill visitors.
  - Timber river overlook rail + path descending north toward the mill pond edge (`y <= 1.0 m` shore edge).
- **Parked cars:** `2` max.

---

## Sub-Zone B: Village Green & Ghost-Town Core — 9 Squares (`[-63..-61, -69..-67]`)

Roads bisecting this zone:
- `mill_town_street_ew` runs E–W along `z = -6850` from `x = -6350` to `-6150`.
- `mill_town_street_ns` runs N–S along `x = -6250` from `z = -6950` to `-6750` (meeting `mill_town_link` going north at `(-6250, -6950)`).

| Square | Role | Exact Models & Placement (Facing) | Interior? | Max Cars |
|---|---|---|---|---|
| **`[-63, -69]`** | **Village Green (NW Quadrant) & Works Bus Stop** | Open grass green + mature shade trees (`kit_jack_pine.glb` / hardwoods); **`mill_works_shelter.glb`** at SE corner `(-6262, -6862)` facing `mill_town_street_ns` with timetable sign (`WENDWATER WORKS SHUTTLE: 05:40 / 13:40 / 21:40`); **`mill_bandstand.glb`** near green center `(-6300, -6900)` (empty Sun–Wed, live music Thu–Sat). | Open pavilion | `1` (bus layby) |
| **`[-62, -69]`** | **Tolvermill Church (1834) & The Schoolroom (1852)** | **`mill_church.glb`** at `(-6225, -6885)` facing west toward the green (steeple clock set **+4 minutes** ahead of game time to match the works bus); **`mill_schoolroom.glb`** tucked directly behind church at `(-6185, -6915)` with small gravel yard + bike rack (`kit_bike_rack_painted.glb`); **`mill_parsonage.glb`** at NE corner `(-6180, -6870)`. | **Yes** (Church nave + Schoolroom classroom) | `3` |
| **`[-61, -69]`** | **East Edge Residential (Half-Empty)** | **`mill_frame_house.glb`** (lived-in, porch rocker `kit_porch_rocker.glb`, `kit_shed_painted.glb`) on west lot; **`mill_boarded_house.glb`** on east lot with faded `"MEGACORP PROPERTIES — NO TRESPASSING"` yard sign; overgrown hedge/fencerow (`kit_fencerow_grown_a.glb`). | 1 enterable | `2` |
| **`[-63, -68]`** | **Main Commercial Strip (West of Cross)** | North of `mill_town_street_ew` (`z = -6850`): **`mill_store.glb`** (General Store) + **`mill_post_office.glb`** (attached/adjacent tin-porch Post Office) facing south onto the street, with **`kit_mailbox_rural_4.glb`** out front. South of street: **`mill_miller_house.glb`** (independent miller's family home) facing north with footpath straight west to `[-64, -67]` mill grounds. | **Yes** (General Store & Post Office) | `4` |
| **`[-62, -68]`** | **Main Cross & Early Shift Cafe** | NE quadrant of `(-6250, -6850)` cross: **`mill_cafe.glb`** (**Early Shift Cafe**, open early/late shifts, warm interior glow at dusk/dawn) facing west/south. SE quadrant: **`mill_township_hall.glb`** (small Wend County Township Hall / records noticeboard) + **`mill_firehouse.glb`** (1-bay volunteer firehouse, closed bay door Sun–Wed). SW quadrant: **`mill_boarded_house.glb`** (boarded-up former barber/shop). | **Yes** (Early Shift Cafe + Township Hall vestibule) | `5` |
| **`[-61, -68]`** | **East Main Ghost-Town Strip** | North side: **`mill_hardware.glb`** (shuttered/for-lease storefront) + **`mill_barber.glb`** (closed, faded striped pole). South side: **`mill_clinic.glb`** (small Wendwater-funded rural clinic, clean teal trim, open daytime) + 4-space gravel lot. | **Yes** (Rural Clinic waiting room) | `3` |
| **`[-63, -67]`** | **Riverbank Terrace (East of Falls)** | South of Miller's House: terraced grassy slope down to the Wend below the dam; **`mill_cooperage.glb`** (historic barrel/flour-sack storage shed, now Tolvermill Flour loading shed) + **`kit_park_shelter_painted.glb`** picnic overlook; footpath connecting mill grounds to Village Green. | Shed open bay | `1` |
| **`[-62, -67]`** | **South Green Houses (Mixed Lived-In / Boarded)** | **`mill_frame_house.glb`** (2 lived-in wood-frame houses along `mill_town_street_ns` south end) + **`mill_boarded_house.glb`** (1 boarded-up Megacorp Properties house) + **`kit_backyard_a_painted.glb`** yards. | 1 enterable | `3` |
| **`[-61, -67]`** | **South-East Edge & Creek Woods** | 1 **`kit_gable_cottage_painted.glb`** on NW corner; rest of square is wooded creek buffer (`kit_forest_wall.glb` / scattered pines) transitioning cleanly into the Lower Wend Boat-Dock Homesteads (`[-60, -64]`). | Exterior | `1` |

---

## Sub-Zone C: Workers' Row (The Glebe) — 6 Squares (`[-63..-60, -71..-70]`)

Post-2004 modest commuter housing built on the old church glebe along `mill_town_link` (running north toward `row_-5_1` and Wendwater Labs). Visually cleaner and newer than the 1800s green, creating the exact lore contrast between old Tolvermill and Wendwater's shift workforce.

| Square | Exact Models & Layout | Max Cars |
|---|---|---|
| **`[-63, -70]`** | West side of `mill_town_link`: 2 × **`mill_glebe_duplex_painted.glb`** (variant `a` & `b`) facing east toward the link road, short gravel drives, **`kit_mailbox_cluster_painted.glb`** at road shoulder. | `4` |
| **`[-62, -70]`** | East side of `mill_town_link` (north of Church): 2 × **`mill_glebe_duplex_painted.glb`** (variant `b` & `c`) + **`kit_ranch_house_painted.glb`** facing west; gravel cul-de-sac stub (`carry_ways` not needed, internal private drive). | `5` |
| **`[-61, -70]`** | East glebe lots: 2 × **`kit_ranch_house_painted.glb`** (`a`, `b`) + 1 × **`kit_cape_cod_painted.glb`** (`a`), backyards with **`kit_backyard_b_painted.glb`** and **`kit_shed_painted.glb`**. | `4` |
| **`[-60, -70]`** | Glebe east edge: 1 × **`kit_bungalow_painted.glb`** + wooded windbreak separating town from Old Highway (`[-6100, -7220]` passes just NE). | `2` |
| **`[-63, -71]`** | North glebe west: 2 × **`kit_ranch_house_painted.glb`** (`b`, `c`) facing `mill_town_link`, small commuter lot (`mill_garage.glb` shared repair/carport). | `4` |
| **`[-62, -71]`** | North glebe east: 2 × **`mill_glebe_duplex_painted.glb`** (`a`, `c`) + small retention pond (`kit_pond_weir.glb`) at north town edge welcoming drivers coming south off `row_-5_1`. | `4` |

*(Squares `[-61, -71]` and `[-60, -71]` stay open meadow/wooded buffer up to Old Highway so Workers' Row never bleeds into the highway.)*

---

## Sub-Zone D: Festival Fairground, Wharf & Boat Slips — 6 Squares (`[-66..-64, -66..-64]`)

Directly across the covered bridge on the west/south bank below the falls. Permanent physical grounds built in **Piece P3** (quiet/idle Sun–Wed, alive Thu–Sat in **Piece P7**).

| Square | Role | Exact Models & Placement | Boating / Access Spec | Max Cars |
|---|---|---|---|---|
| **`[-65, -66]`** | **Tolvermill Public Boat Launch (Launch 2) & Covered Slips** | **`kit_boat_ramp.glb`** sloped cleanly into the Wend (`bed <= -4.0 m`); **`kit_boardwalk.glb`** along riverfront (`y = 0.9 m`, swim-out safe); **`mill_boathouse.glb`** + **new `nw_covered_boat_slips.glb`** (4-slip timber roofed dock on brick/timber pilings). **3 permanent boat spawn berths**: Passenger River Ferry, Aluminum Skiff, Classic Wooden Runabout. | Direct water access to entire Lower Wend → Port Accord. | `4` (plus max 2 static boat-trailer props) |
| **`[-64, -66]`** | **Wharf Shops & Riverfront Promenade** | Brick-and-timber river-trade shops facing the boardwalk: **`oxgate_boatyard_store.glb`** (re-signed as **Wendwater Marine & Bait**), **`mill_cider_house.glb`** (re-signed as **Mill Bank Tap & Cider**), **`ferry_shelter.glb`** + **`ferry_board.glb`** (festival boat-tour timetable), **`kit_water_fishing_pier.glb`** jutting into the calm eddy below the falls. | **Yes** (Marine & Bait shop enterable; Cider House porch/bar enterable). | `2` |
| **`[-66, -66]`** | **Fairground Main Entrance & Festival Pavilion** | Directly off `mill_town_bridge` south shoulder: **`mill_festival_pavilion.glb`** (large permanent open-timber pavilion with Megacorp/Wendwater sponsor banners on the rafters), **`kit_fair_stand_painted.glb`** (2 permanent ticket/info booths), **`tolvermill_festival_wide`** wooden entrance arch/sign. | Gravel fire-lane loop (`6 m` wide, no dead ends). | `6` (festival gravel lot) |
| **`[-66, -65]`** | **Midway Pad & Seasonal Booth Grounds** | Compacted gravel midway pad with permanent power posts & string-light poles; **`kit_carnival_booths.glb`** and **`kit_carnival_food.glb`** (shuttered/tarped Sun–Wed, open Thu–Sat); **`kit_park_shelter_painted.glb`** picnic grove along west tree line. | Flat pad (`slope <= 2%`) so Thu–Sat tents/rides spawn cleanly in P7. | `3` |
| **`[-65, -65]`** | **Riverbank Fairground Lawn & Boat-Show Apron** | Open grass lawn sloping gently to the Lower Wend bank; wooden display cradles for classic boats during the festival; **`kit_boardwalk.glb`** continuation + 2 floating tie-up piers (`oxgate_river_dock.glb`) for visiting boaters coming upriver from Port Accord or Lower Wend homesteads. | Visiting boaters can dock right at the fairground lawn (`y <= 1.0 m`). | `2` |
| **`[-64, -65]`** | **South Wharf & Boat-Yard Buffer** | **`oxgate_river_boat_shed.glb`** (winter boat-storage shed) + gravel turnaround + wooded river bend transitioning south into Lower Wend Boat-Dock Homesteads. | Clear bank navigation (`>= 60 m` channel width). | `2` |

*(Square `[-66, -64]` stays open fairground overflow meadow bordering the Family Farms & Orchards to the west/south.)*

---

## Asset Readiness & Gap List (Zero Surprises for Builders)

### Ready-to-Place Today (`mats == 1, imgs == 1` Painted + `_far` LOD in `mods/base/models/`)
- **Civic & Town swaps (replaces raw 16–18 mat `mill_church`/`mill_schoolroom`):** `kit_country_church_painted` (+ working +4 min clock hand), `kit_school_small_painted`, `kit_bandstand_painted`, `kit_fire_house_painted`.
- **Homes & Props:** `mill_glebe_duplex_painted` (`a`/`b`/`c`), `kit_ranch_house_painted` (`a`/`b`/`c`), `kit_cape_cod_painted`, `kit_bungalow_painted`, `kit_gable_cottage_painted`, `kit_farmhouse_painted`, `kit_house_frame_painted`, `kit_backyard_a/b_painted`, `kit_shed_painted`, `kit_park_shelter_painted`, `kit_fair_stand_painted`, `kit_bay_rows_6_painted`, `kit_mailbox_cluster_painted`, `kit_bike_rack_painted`, `oxgate_river_boat_shed`, `kit_water_fishing_pier`.

### Prerequisite Piece P1.5 — Bake to `1-Mat` Painted Sheet + `_far` LOD (Before P2/P3 Land)
Only the unique Tolvermill landmarks without an already-painted `1-mat` kit match:
- **Enterable landmarks (Gully's benchmark):** `mill_store` + `mill_post_office`, `mill_cafe`, `mill_clinic`, `oxgate_boatyard_store`, `mill_cider_house`.
- **Unique village/festival exteriors:** `mill_boarded_house`, `mill_works_shelter`, `mill_festival_pavilion`, `mill_boathouse`, `mill_toll_house`, `mill_cooperage`, `mill_township_hall`.

### Net-New Models Needed for Layer 1 (Only 2!)
1. **`nw_covered_boat_slips_painted.glb`** (`mats == 1` + `_far`): 4-slip timber-roofed boat dock on brick/timber pilings for `[-65, -66]` (`y = 0.9 m` deck).
2. **`aluminum_skiff.glb`** (+ `mods/base/vehicles/aluminum_skiff.json`): Flat-bottomed aluminum fishing/river skiff (the other 2 festival boats reuse/adapt existing ferry + runabout/motorboat assets).

---

## Verification Hooks Specific to Layer 1 (`nw_tolvermill_blocks`)
- **Material Gate:** Every building `.glb` placed in `[-66..-60, -71..-64]` passes `mats <= 2` (1 painted sheet + optional glass/door) and has a matching `_far.glb`; raw `13–24`-material meshes fail the check.
- Every square in `[-66..-60, -71..-64]` has `<= 6` parked cars (`total <= 58` across all 23 squares, max `18` within `110 m` active radius).
- `[-64, -67]` (`base:mill_falls`) geometry is byte-unchanged except bollard/porch additions; `boatdam` D1–D7 stays green.
- Bollards at `[-64, -67]` block a `base:sedan` (`width 1.8 m`) while letting an on-foot player walk cleanly onto the covered bridge and mill porch.
- Launch 2 (`[-65, -66]`) and fairground docks (`[-65, -65]`) pass swim-out height (`<= 1.0 m`) and bed depth (`<= -4.0 m`).
- Sign-text linter rejects British terms (`lorry`, `car park`, `kilometres`, `motorway`, `licence`) and any `creamery`/dairy text.
