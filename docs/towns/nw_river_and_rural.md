# NW Quadrant Detail Spec — Layer 3: Riverfront Boat-Dock Homesteads, Boating & Rural Zones

**Status:** PAPER SPEC — Layer 3 of [nw_spec.md](nw_spec.md) (**Do NOT assign coding agents before Jan 1 ships.**)  
**Scope:** Exact square-by-square manifest for the **3 public boat launches**, **30 riverfront boat-dock homesteads** (14 Upper Wend + 16 Lower Wend), **5 family farms & orchards**, the **Machine-Farm Belt + Wendwater Water-Intake**, and **24 inland rural / kettle-pond housing pockets** (`Pieces P1, P5, P6`).

**Hard Rules Across Every Square Below:**
- **1-Material Painted-Sheet Gate:** Every building and dock `.glb` placed must be a **`mats == 1` painted-sheet mesh + `_far.glb` LOD** (optional glass/door sub-mesh only). Unpainted multi-material meshes fail `nw_rural_blocks`.
- **Boating & Swim-Out Physics:**
  - Navigable Wend channel & dock basins: bed depth `<= -4.0 m` (never add extra `waters` sheets).
  - Every public boarding pier and private homestead dock deck: `y <= 1.0 m` above local water surface (guarantees player climb-out, max `1.1 m`) with steps or ladder-lip geometry.
  - Every road bridge over the navigable Lower Wend (`row_-3_1` at `(-4310, -4862)` and Ring approaches): `>= 4.5 m` air clearance above water.
- **Density & Draw-Call Restraint:** Maximum **1–2 homes** and **`<= 3` parked vehicles** per rural square (`<= 6` at public boat launches, max 2 static boat-trailer props per launch—no towed trailers).
- **Zero dairy/cattle & strict American English** on every sign, mailbox, and farmstand.

---

## 1. Three Public Boat Launches (Piece P1 Earthworks + Props)

| Launch | Exact Square | Access Road | Water Reach & Level | Exact Layout & Models (`1-Mat` Painted + `_far`) | Max Cars |
|---|---|---|---|---|---|
| **Launch 1 — Upper Wend Public Launch** | **`[-79, -78]`** | Gravel spur off `old_highway` (`(-7910, -7840)`) | Upper Wend / Mill Pond reach (above Tolvermill Dam) | `kit_boat_ramp.glb` *(1-mat baked)* sloped `1:8` into `-4.0 m` basin + `kit_water_fishing_pier.glb` boarding dock (`y = 0.9 m`) + `kit_bay_rows_6_painted.glb` (4 boater bays, 1 static trailer prop) + `kit_park_shelter_painted.glb` + county sign (`UPPER WEND BOAT LAUNCH — NO WAKE NEAR DOCKS`). | `4` |
| **Launch 2 — Tolvermill Wharf Launch** | **`[-65, -66]`** | `mill_town_bridge` / Fairground access | Lower Wend (just below Tolvermill Falls, `y = 0.0 m`) | Covered in [nw_tolvermill_blocks.md](nw_tolvermill_blocks.md): `kit_boat_ramp`, `kit_boardwalk`, `nw_covered_boat_slips_painted`, 3 permanent boat spawn berths (Ferry, Aluminum Skiff, Wooden Runabout). | `4` |
| **Launch 3 — Lower Wend Bridge Launch** | **`[-44, -49]`** | West bank gravel turn-off from `row_-3_1` (`(-4380, -4880)`), `450 m` east of Outcropping 1 Omni Mart | Mid-Lower Wend (`y = 0.0 m`), direct run south to Port Accord Ring (`ferry_coldacre` at `[-22, -26]`) | `kit_boat_ramp.glb` *(1-mat baked)* + `oxgate_river_dock.glb` *(1-mat)* boarding pier (`y = 0.9 m`) + `kit_bay_rows_6_painted.glb` (6 boater bays, max 2 static trailer props) + `kit_dumpster_pen_painted.glb` + clearance sign on `row_-3_1` bridge (`BRIDGE CLEARANCE 15 FT`). | `6` |

---

## 2. Upper Wend Boat-Dock Homesteads — 14 Squares (`[-94..-68, -89..-71]`)
Spaced rural riverfront lots above Tolvermill Dam along the Wend (`(-10000, -9200)` → `(-7051, -7166)`). At least **5 of 14** use an enterable interior shell (porch + main room + back deck door leading straight down to the private dock).

| Square | Bank | Road Tie-In | House Model (`1-Mat` Painted + `_far`) | Dock / Water Asset (`y <= 1.0 m`) | Enterable? | Max Cars |
|---|---|---|---|---|---|---|
| **`[-94, -88]`** | NE | `old_highway` | `oxgate_sawmill_cabin` | `nw_private_dock_painted` (6 m timber pier) | No | `1` |
| **`[-93, -89]`** | SW | Gravel spur off `col_-6_1` | `kit_ranch_house_painted` (`a`) + `kit_shed_painted` | `nw_private_dock_painted` + moored rowboat prop | **Yes** | `2` |
| **`[-90, -86]`** | NE | `old_highway` | `kit_gable_cottage_painted` (`a`) | `oxgate_river_boat_shed` (1-slip covered) | No | `2` |
| **`[-89, -85]`** | SW | Shared gravel lane | `kit_cape_cod_painted` (`b`) | `nw_private_dock_painted` | No | `1` |
| **`[-87, -83]`** | NE | `old_highway` | `kit_farmhouse_painted` (`a`) + `kit_backyard_a_painted` | `oxgate_river_boat_shed` + `kit_water_fishing_pier` | **Yes** | `2` |
| **`[-85, -83]`** | SW | Shared gravel lane | `oxgate_sawmill_cabin` | `nw_private_dock_painted` | No | `1` |
| **`[-83, -81]`** | NE | `old_highway` | `kit_bungalow_painted` (`a`) | `nw_private_dock_painted` | No | `2` |
| **`[-82, -80]`** | SW | Gravel lane off `col_-5_1` | `kit_ranch_house_painted` (`b`) + `kit_garage_painted` | `oxgate_river_boat_shed` | **Yes** | `2` |
| **`[-77, -77]`** | NE | `old_highway` (200 m SE of Launch 1) | `kit_gable_cottage_painted` (`b`) | `nw_private_dock_painted` + bench | No | `2` |
| **`[-76, -76]`** | SW | Gravel spur | `kit_mobile_home_painted` (`a`) + `kit_shed_painted` | `nw_private_dock_painted` (weathered) | No | `1` |
| **`[-74, -75]`** | NE | `old_highway` | `kit_foursquare_painted` (`a`) | `oxgate_river_boat_shed` | **Yes** | `2` |
| **`[-73, -74]`** | SW | Gravel spur | `oxgate_sawmill_cabin` | `nw_private_dock_painted` | No | `1` |
| **`[-71, -73]`** | NE | `old_highway` | `kit_cape_cod_painted` (`a`) | `nw_private_dock_painted` | No | `2` |
| **`[-69, -71]`** | SW | Creek lane north of mill pond | `oxgate_sawmill_barn_home` (converted river barn) | `oxgate_river_boat_shed` + private slip | **Yes** | `2` |

---

## 3. Lower Wend Boat-Dock Homesteads — 16 Squares (`[-60..-28, -64..-32]`)
Spaced riverfront homesteads & weekend cabins below Tolvermill Falls (`(-6109, -6433)` → `(-2684, -3115)`), giving boaters a continuous scenic run from Port Accord up to Tolvermill's Thu–Sat Boat Festival. At least **6 of 16** use an enterable interior shell.

| Square | Bank | Road Tie-In | House Model (`1-Mat` Painted + `_far`) | Dock / Water Asset (`y <= 1.0 m`) | Enterable? | Max Cars |
|---|---|---|---|---|---|---|
| **`[-60, -64]`** | NE | Lane off `old_highway` | `kit_gable_cottage_painted` (`c`) | `nw_private_dock_painted` | No | `2` |
| **`[-59, -62]`** | SW | Gravel spur off `col_-4_2` | `oxgate_sawmill_cabin` | `nw_private_dock_painted` | No | `1` |
| **`[-56, -60]`** | NE | Lane off `old_highway` | `kit_ranch_house_painted` (`c`) + `kit_shed_painted` | `oxgate_river_boat_shed` | **Yes** | `2` |
| **`[-55, -59]`** | SW | Gravel spur | `kit_bungalow_painted` (`b`) | `nw_private_dock_painted` | No | `1` |
| **`[-53, -57]`** | NE | Lane off `old_highway` | `kit_foursquare_painted` (`b`) | `oxgate_river_boat_shed` | **Yes** | `2` |
| **`[-52, -56]`** | SW | Spur off `col_-3_1` | `kit_cape_cod_painted` (`c`) | `nw_private_dock_painted` | No | `2` |
| **`[-49, -54]`** | NE | `col_-3_1` | `kit_house_frame_painted` | `nw_private_dock_painted` + fishing bench | No | `2` |
| **`[-47, -52]`** | SW | `col_-3_1` | `oxgate_sawmill_barn_home` | `oxgate_river_boat_shed` | **Yes** | `2` |
| **`[-42, -47]`** | NE | `row_-3_1` (250 m SE of Launch 3) | `kit_ranch_house_painted` (`a`) | `nw_private_dock_painted` | No | `2` |
| **`[-41, -46]`** | SW | Gravel lane south of `row_-3_1` | `oxgate_sawmill_cabin` + `kit_shed_painted` | `nw_private_dock_painted` | No | `1` |
| **`[-39, -44]`** | NE | `old_highway` | `kit_cape_cod_painted` (`a`) | `oxgate_river_boat_shed` | **Yes** | `2` |
| **`[-37, -42]`** | SW | Gravel spur | `kit_bungalow_painted` (`c`) | `nw_private_dock_painted` | No | `1` |
| **`[-35, -40]`** | NE | `old_highway` | `kit_foursquare_painted` (`c`) + `kit_garage_painted` | `oxgate_river_boat_shed` + `kit_water_fishing_pier` | **Yes** | `2` |
| **`[-33, -38]`** | SW | Spur off `col_-2_1` | `kit_gable_cottage_painted` (`a`) | `nw_private_dock_painted` | No | `2` |
| **`[-31, -35]`** | NE | `old_highway` | `kit_ranch_house_painted` (`b`) | `nw_private_dock_painted` | No | `2` |
| **`[-28, -32]`** | SW | Spur off `row_-2_1` (Ring approach) | `oxgate_sawmill_farmhouse` | `oxgate_river_boat_shed` (last dock before Ring) | **Yes** | `2` |

---

## 4. Family Farms & Orchards — 5 Homesteads (`[-84..-68, -66..-52]`)
Directly across Tolvermill's covered bridge along `mill_town_bridge`, `row_-4_1`, and `col_-5_1`. Multi-generational family crop & fruit farms contrasting visually with Megacorp's autonomous machine-farm belt to the east. **Zero cows, zero dairy barns, zero milk tanks.**

| Square | Farmstead | Exact Models (`1-Mat` Painted + `_far`) | Fields & Props | Max Cars |
|---|---|---|---|---|
| **`[-74, -65]`** | **Mill Bridge Orchard & Farmstand** | `kit_farmhouse_painted` (`a`) + **`kit_farm_stand_painted.glb`** (roadside stand facing `mill_town_bridge`: `"FRESH APPLES, SWEET CORN & TOLVERMILL FLOUR"`) | Apple orchard rows, `kit_fencerow_20_painted`, 3-car gravel pull-off. **Enterable farmstand/porch.** | `3` |
| **`[-78, -64]`** | **West Creek Grain Farm** | `oxgate_sawmill_farmhouse` + `kit_gambrel_barn` *(baked `1-mat` in P1.5)* + 2 × `kit_grain_bin` *(1-mat)* | Corn/soy fields, `kit_field_gate`, gravel farmyard. | `2` |
| **`[-82, -62]`** | **Old Section Homestead** | `kit_farmhouse_painted` (`b`) + `kit_corn_crib` *(1-mat)* + `kit_machine_shed` *(1-mat)* | Tree windbreak along `col_-5_1`, `kit_hay_bales` (straw bales, no livestock). | `2` |
| **`[-75, -58]`** | **South Bridge Berry & Orchard Lot** | `kit_ranch_house_painted` (`c`) + `kit_shed_painted` + `kit_raised_bed_painted` | Cherry/apple orchard rows, `kit_fencerow_grown_a`. | `2` |
| **`[-71, -55]`** | **Hollis Ridge Grainstead** | `kit_foursquare_painted` (`a`) + `kit_gambrel_barn` *(1-mat)* + `kit_grain_bin` *(1-mat)* | Rolling grain fields bordering `col_-4_2` / `row_-3_1`. | `2` |

---

## 5. Machine-Farm Belt & Wendwater Water-Intake (`[-28..-12, -86..-76]`)
Immediately west of Wendwater Laboratories (`[-11..-2, -84..-81]`) along `row_-5_1` (`z = -8050`). Clean, sterile, Megacorp-teal automated agriculture contrasting sharply with the weathered timber family farms.

- **Automated Greenhouses (`[-16, -82]`, `[-15, -82]`, `[-16, -80]`, `[-15, -80]`)**: Rows of `nw_auto_greenhouse_painted.glb` *(baked `1-mat` from `mill_greenhouse.glb` with white/teal Megacorp trim)*, chain-link perimeter (`kit_chain_link_10.glb` + `kit_chain_link_gate.glb`), and `kit_ev_charger.glb` autonomous-tractor charging pads.
- **Precision Crop Grids (`[-26..-18, -85..-78]`)**: Laser-straight crop rows, concrete drainage culverts (`kit_ditch_culvert.glb`), zero wooden barns, zero farmhouses—only unmanned metal sensor masts (`kit_mast_beacon.glb`) and `MEGACORP AGRI-SYSTEMS — AUTONOMOUS ZONE — KEEP CLEAR` signs.
- **Wendwater River Water-Intake Station (`[-27, -81]` + pipeline easement west toward the Wend)**: Fenced concrete pump house (`kit_mill_bay_painted_empty` trimmed or small concrete utility block) with Megacorp teal stripe and sign: `WENDWATER LABORATORIES — WATER INTAKE #1 — LICENSED DRAW` (ties directly into the `city.md` water-lease conflict with Tolvermill's miller).

---

## 6. Inland Rural Housing & Kettle-Pond Pockets — 24 Squares
Low-density Michigan-style rural housing scattered along mile roads and around the 7 kettle ponds so every 2–3 minute drive passes lived-in countryside without exceeding draw-call budgets. Each listed square holds **1–2 houses** (`<= 2` parked cars) drawn strictly from already-painted `1-mat` kits (`kit_ranch_house_painted`, `kit_cape_cod_painted`, `kit_bungalow_painted`, `kit_gable_cottage_painted`, `kit_mobile_home_painted`, `oxgate_sawmill_cabin`) + `kit_mailbox_rural.glb` + gravel drive:

- **Kettle-Pond Cabin Pockets (7 squares)**: `[-39, -89]`, `[-55, -88]`, `[-76, -89]`, `[-41, -72]`, `[-22, -69]`, `[-19, -56]`, `[-88, -39]` (1–2 rustic cabins/cottages + small `nw_private_dock_painted` on each kettle pond).
- **North Mile-Road Lots (`row_-6_1`, 5 squares)**: `[-89, -96]`, `[-75, -96]`, `[-54, -96]`, `[-38, -96]`, `[-23, -96]`.
- **Mid-County Lots (`row_-4_2` & `row_-3_1`, 6 squares)**: `[-37, -64]`, `[-23, -64]`, `[-9, -64]`, `[-56, -48]`, `[-72, -48]`, `[-89, -48]`.
- **South-West Rural Lots (`row_-2_1` & `row_-1_1`, 6 squares)**: `[-89, -32]`, `[-72, -32]`, `[-56, -32]`, `[-41, -32]`, `[-88, -16]`, `[-72, -16]`.

---

## 7. Net-New / Baked Assets Needed for Layer 3 (Piece P1.5)
- **Net-new `1-mat` painted + `_far` (1 model)**:
  1. **`nw_private_dock_painted.glb`** (`mats == 1` + `_far`): 6 m modular timber private dock with cleats and `y <= 1.0 m` swim-out steps (reused across all 30 riverfront homesteads + 7 kettle ponds).
- **Bake existing meshes to `1-mat` painted + `_far` in P1.5**:
  - `kit_boat_ramp.glb`, `oxgate_river_dock.glb`, `kit_gambrel_barn.glb`, `kit_grain_bin.glb`, `kit_corn_crib.glb`, `mill_greenhouse.glb` (→ `nw_auto_greenhouse_painted.glb`).

---

## 8. Verification Hooks Specific to Layer 3 (`nw_boating` + `nw_rural_blocks`)
- **`nw_boating` (host + guest)**: Spawns aluminum skiff & wooden runabout at Launch 1 (`[-79, -78]`), Launch 2 (`[-65, -66]`), and Launch 3 (`[-44, -49]`); navigates Lower Wend under `row_-3_1` bridge (`>= 4.5 m` clearance); pulls alongside 3 sampled private docks (`[-87, -83]`, `[-53, -57]`, `[-35, -40]`); player jumps in water and climbs onto dock (`y <= 1.0 m`). `--break=lowbridge`, `--break=highdock`, `--break=dryramp`.
- **`nw_rural_blocks`**: Verifies `mats <= 2` + `_far.glb` on every placed building/dock, `<= 3` cars/square across all 69 rural squares, `<= 6` cars/square at launches, zero buildings overlapping mile roads or Wend water channel, and zero dairy/British-spelling violations.
