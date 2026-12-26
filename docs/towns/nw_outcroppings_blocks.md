# NW Quadrant Detail Spec — Layer 2: Major-Intersection Commercial Outcroppings

**Status:** PAPER SPEC — Layer 2 of [nw_spec.md](nw_spec.md) (**Do NOT assign coding agents before Jan 1 ships.**)  
**Scope:** Exact 100 m × 100 m lot plans, parallel pull-in access (`carry_ways`), `1-mat` painted-sheet model assignments, enterable interiors (Gully's benchmark), and automated checks for all **3 major-intersection rural commercial outcroppings** in Wend County (`Piece P4`).

**Hard Rules Across All 3 Outcroppings:**
- **1-Material Painted-Sheet Gate:** Every placed building `.glb` must be a **painted-sheet single-material mesh (`mats == 1, imgs == 1`) with a `_far.glb` LOD** (except enterable glass/door sub-meshes). Raw `13–24`-material meshes (`omni_mart_shop.glb`, `mill_hardware.glb`, etc.) are **banned** until baked in prerequisite **Piece P1.5**.
- **Parallel Pull-In Access (No Direct Backing onto Mile Roads):** Every outcropping uses a setback gravel/asphalt service apron parallel to the mile road with 1–2 defined driveway mouths (`width 8 m`, flared `4 m` radii) registered in `tools/map_sections.json` `carry_ways`. No parked car or gas island within `10 m` of the mile-road centerline.
- **Clearances & Parking Caps:** Fuel canopies `>= 4.5 m` underside clearance (clears Borg 220 & box trucks); `<= 6` parked vehicles per 100 m square.
- **Zero real brands / zero dairy / strict American English** (`Omni Mart`, `Gas`, `Bait & Tackle`, `Auto & Farm Supply`, `Parking Lot`).

---

## Outcropping 1: Lower Wend Crossroads (`[-49..-48, -49..-48]`)
**Location:** Intersection of `row_-3_1` (`z = -4850`) and `col_-3_1` (`x = -4850`), `450 m` west of **Launch 3 (Lower Wend Public Boat Ramp at `[-44, -49]`)** and right beside `old_highway`. This is the main gateway stop between Port Accord and the Lower Wend homesteads.

| Square | Lot Role | Exact Models (1-Mat Painted + `_far`) | Orientation & Access | Interior (Gully's Benchmark) | Max Cars |
|---|---|---|---|---|---|
| **`[-49, -49]`** | **Omni Mart #1 (NW Corner)** | **`omni_mart_shop_painted.glb`** *(baked in P1.5 from `omni_mart_shop.glb`)* + **`omni_mart_canopy_painted.glb`** (8-pump island, `4.6 m` clearance) + **`omni_mart_sign_painted.glb`** (price sign + `"BOAT FUEL / ICE"` panel) + **`kit_dumpster_pen_painted.glb`** behind shop. | Shop set back `28 m` north of `row_-3_1`, facing south; canopy `15 m` north of road; 2 drive mouths (one on `row_-3_1`, one on `col_-3_1`). Register square in `carry_ways`. | **Yes**: Checkout counter, beverage coolers, 3 snack/grocery aisles, ice chest outside, working sliding/hinged front door + restroom hallway. | `5` |
| **`[-48, -49]`** | **Wend Bait & Marine Supply (NE Corner)** | **`oxgate_boatyard_store_painted.glb`** *(or baked `1-mat` variant)* re-signed as **`WEND BAIT & MARINE`** + outdoor boat/skiff rack + **`kit_bay_rows_6_painted.glb`** gravel/paved boater parking apron (leaves room for boat-launch visitors) + 1 static boat-trailer prop max. | Set back `22 m` north of `row_-3_1`, facing south; single `8 m` apron mouth off `row_-3_1` heading east toward Launch 3. | **Yes**: Tackle pegboard wall, live-bait cooler, marine oil/life-jacket shelves, wooden counter. | `4` |
| **`[-49, -48]`** | **SW Corner — Wooded Buffer & Crossroads Sign** | Open grass/wooded corner + Wend County wooden highway mileage sign (`TOLVERMILL 3 MI  •  LOWER WEND LAUNCH 0.3 MI  •  PORT ACCORD 4 MI`). No commercial sprawl. | Clean sightline triangle (`30 m × 30 m` clear of trees/signs). | None | `0` |
| **`[-48, -48]`** | **SE Corner — Rural Mailbox & Pull-Off** | **`kit_mailbox_cluster_painted.glb`** + small gravel turnaround shoulder for delivery/county trucks; wooded slope east toward the Wend River. | Clear `10 m` setback from both roads. | None | `1` |

---

## Outcropping 2: Shift-Road Crossroads (`[-33..-32, -81..-80]`)
**Location:** Intersection of `row_-5_1` (`z = -8050`, the direct commuter corridor between Tolvermill and Wendwater Laboratories) and `col_-2_1` (`x = -3250`), right at the western edge of the **Machine-Farm Belt**. Serves 24-hour Wendwater shift traffic and autonomous-ag maintenance crews.

| Square | Lot Role | Exact Models (1-Mat Painted + `_far`) | Orientation & Access | Interior (Gully's Benchmark) | Max Cars |
|---|---|---|---|---|---|
| **`[-33, -81]`** | **Omni Mart #2 (NW Corner — 24-Hr Shift Stop)** | **`omni_mart_shop_painted.glb`** *(same baked P1.5 shell as Outcropping 1)* + **`omni_mart_canopy_painted.glb`** (6-pump island, `4.6 m` clearance) + **`kit_ev_charger.glb`** (2 fleet-charger posts on east edge for Wendwater/ag vans) + **`kit_dumpster_pen_painted.glb`**. | Shop set back `26 m` north of `row_-5_1`, facing south; pull-in mouths on `row_-5_1` and `col_-2_1`. Register in `carry_ways`. | **Yes**: Standardized enterable Omni Mart shell with coffee/hot-food counter near entrance for 05:40/13:40/21:40 shift workers. | `6` |
| **`[-32, -81]`** | **County Line Auto & Farm Supply (NE Corner)** | **`kit_muffler_shop_painted.glb`** (re-signed as **`COUNTY LINE AUTO & FARM SUPPLY`**, 2-bay brick/metal garage) + **`kit_machine_shed.glb`** *(painted `1-mat`)* parts annex + **`kit_fuel_tanks_farm.glb`** fenced off-road diesel tank pad in rear yard. | Garage bays face south toward `row_-5_1` (`24 m` setback); gravel apron along east side; single `9 m` truck-friendly mouth off `row_-5_1`. | **Yes**: Parts counter + tire/filter shelves + 1 open drive-in service bay with lift/workbench props. | `4` |
| **`[-33, -80]`** | **SW Corner — Shift Diner / Coffee Shack** | **`kit_roadside_diner_painted.glb`** (re-signed as **`SHIFT-LINE DINER`**, modest Midwest steel/brick roadside diner) + **`kit_bay_rows_6_painted.glb`** gravel lot. | Set back `20 m` south of `row_-5_1`, facing north; single pull-in off `col_-2_1` so diners don't block fast `row_-5_1` shift traffic. | **Yes**: Counter stools, 4 window booths, kitchen pass-through, menu board. | `4` |
| **`[-32, -80]`** | **SE Corner — Machine-Farm Buffer** | Clean row-crop edge + Wendwater teal-striped directional sign (`WENDWATER LABORATORIES — 1.5 MI EAST — EMPLOYEES & DELIVERIES ONLY`). | `30 m × 30 m` clear sightline triangle. | None | `0` |

---

## Outcropping 3: West County Corners (`[-81..-80, -49..-48]`)
**Location:** Intersection of `row_-3_1` (`z = -4850`) and `col_-5_1` (`x = -8050`), directly south of the **Family Farms & Orchards** belt (`[-84..-68, -66..-52]`). Deliberately smaller, older, and non-Megacorp compared to the two Omni Mart crossroads.

| Square | Lot Role | Exact Models (1-Mat Painted + `_far`) | Orientation & Access | Interior (Gully's Benchmark) | Max Cars |
|---|---|---|---|---|---|
| **`[-81, -49]`** | **Westside Hardware & Feed (NW Corner)** | **`kit_grocery_painted.glb`** *(or baked `mill_hardware_painted.glb`, `1-mat`)* re-signed as **`WESTSIDE HARDWARE & FEED`** (seed, grain, fencing, orchard supplies—**zero cattle/dairy branding**) + **`kit_seed_cabinet.glb`** porch display + timber lumber overhang on west side. | Set back `20 m` north of `row_-3_1`, facing south; gravel lot with single `8 m` mouth on `row_-3_1`. | **Yes**: Seed/grain sack pallets, hardware pegboards, checkout counter, wooden floor. | `4` |
| **`[-80, -49]`** | **2-Pump Independent Gas & Tire Garage (NE Corner)** | **`kit_gas_station_painted.glb`** (older independent rural 2-pump station + single service bay, `4.5 m` canopy, re-signed as **`WEST COUNTY GAS & TIRE`**) + **`kit_bay_rows_6_painted.glb`** trimmed gravel apron. | Set back `18 m` north of `row_-3_1`, facing SW toward the intersection; mouths on `row_-3_1` and `col_-5_1`. Register in `carry_ways`. | **Yes**: Small glass-front office (register, oil cans, tire pressure gauge) + open 1-car service bay. | `3` |
| **`[-81, -48]`** | **SW Corner — Rural Bulletin & Mailboxes** | **`kit_mailbox_rural_4.glb`** + county wood bulletin kiosk (Tolvermill Boat Festival poster `tolvermill_fest_tall` + local farmstand flyer) + gravel turnout. | Clear `10 m` setback; open sightline. | None | `1` |
| **`[-80, -48]`** | **SE Corner — Open Orchard / Field Edge** | Fencerow (`kit_fencerow_20_painted.glb`) + field gate (`kit_field_gate.glb`) transitioning into west-side rural housing. | Clean `30 m × 30 m` sightline triangle. | None | `0` |

---

## Asset Readiness & Bake Requirements for Layer 2 (Piece P1.5)
- **Ready-to-Place Today (`mats == 1, imgs == 1` + `_far`):**
  - `kit_gas_station_painted`, `kit_muffler_shop_painted`, `kit_roadside_diner_painted`, `kit_grocery_painted`, `kit_bay_rows_6_painted`, `kit_dumpster_pen_painted`, `kit_mailbox_cluster_painted`, `kit_fencerow_20_painted`.
- **Must Bake to `1-mat` Painted Sheet + `_far` in P1.5 Before P4 Lands:**
  - `omni_mart_shop.glb` (currently `24 mats, 0 imgs`) → `omni_mart_shop_painted.glb` + `_far` (reused across both NW Omni Marts and future quadrants!).
  - `omni_mart_canopy.glb` + `omni_mart_sign.glb` → `1-mat` painted versions.
  - `oxgate_boatyard_store.glb` → verify `1-mat` painted + `_far` (shared with Tolvermill Wharf).
  - `kit_machine_shed.glb` → verify `1-mat` painted + `_far`.

---

## Verification Hooks Specific to Layer 2 (`nw_outcroppings_blocks`)
- **Material/Draw Gate:** Every building `.glb` placed in `[-49..-48, -49..-48]`, `[-33..-32, -81..-80]`, and `[-81..-80, -49..-48]` passes `mats <= 2` (1 painted sheet + optional glass) and has a matching `_far.glb`.
- **Clearance Gate:** Every fuel canopy (`omni_mart_canopy`, `kit_gas_station_painted`) passes `>= 4.5 m` vertical clearance; no building or pump island within `10 m` of `row_-3_1`, `row_-5_1`, `col_-3_1`, `col_-2_1`, or `col_-5_1` centerline.
- **Parking & Sightline Gate:** `<= 6` parked cars per square; `30 m × 30 m` corner sightline triangles clear of trees/walls at all 3 intersections.
- **Enterable Interior Gate:** All 6 named commercial shops (2 Omni Marts, Wend Bait & Marine, County Line Auto & Farm, Shift-Line Diner, Westside Hardware & Feed, West County Gas & Tire) have walkable doors with `0` collision blocks and `>= 3` interior props.
