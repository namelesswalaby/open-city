# Item 532 Access Checks (Built GLB Geometry Audit)

Measured directly against the exported `.glb` binaries (`mods/base/models/<name>.glb`, both `solid-colonly` and visual mesh) in model-local coordinates (`+X` east, `+Y` up, `+Z` south).

- **Vehicle reference (`borg_220.json` + `mods/base/models/borg_220.glb`)**:
  - Physics collision box: `1.98 m` wide (`x = ±0.990`), `5.90 m` long (`z = ±2.950`), `1.84 m` tall.
  - Visible mesh: `2.730 m` mirror-to-mirror (`x = ±1.365` in mirror height band `y = 1.120..1.480 m` above floor), `6.267 m` bumper-to-bumper (`z = -3.280..+2.987`), `2.000 m` tall above chassis zero (`~1.90–2.00 m` grounded).
  - Driver/passenger exit probe (`core/player.gd` `exit_spot`): `0.35 m` radius (`0.70 m` dia, `1.80 m` tall) centered at `±1.90 m` from vehicle centerline (outer reach `±2.25 m`).
- **Player reference**: `0.70 m` wide (`0.35 m` radius), `1.80 m` tall.

---

## 1. Can a driver get out? (Auto premises & drive-through canopies)

Every auto premise was swept along its full drive path (`0.25 m` slices) centered (`0.00 m`) and offset `±0.10 m` laterally, checking narrowest `solid-colonly` gap, narrowest visual gap at mirror height (`floor_y + 1.12..1.48 m`), overhead clearance, `±1.90 m` exit probes, and `0.35 m` radius walk-past clearance. Compact `kit_garage` (`4.20 × 6.40 m`, unchanged) remains separate from alternate `kit_garage_clear`.

### `kit_garage_clear` (separate alternate to compact `kit_garage`)
- **Path**: `+Z` alley doorway (`x = 0.00, z = +4.60..-3.05, floor_y = 0.06`), parked at `z = +0.26` ahead of rear bench (`z = -3.64..-3.12`).
- **Tightest point along path**: Front alley doorway at `z = +3.85 m` (`3.040 m` wide solid & visual mirror-height, `2.420 m` solid / `2.411 m` visual overhead).
- **Centered (`0.00 m`)**: Doorway solid gap `+0.530 / +0.530 m`, mirror visual gap `+0.155 / +0.155 m`; parked at `z = +0.26`: `exit_L = OK (+0.04 m to x = -2.29)`, `exit_R = OK (+0.04 m to x = +2.29)`, walk-past `1.300 m` solid / `0.925 m` visual (`> 0.70 m`). Rear bench (`z = -3.12`) clears bumper by `0.430 m` solid / `0.245 m` visual.
- **Offset `-0.10 m` / `+0.10 m`**: Doorway mirror gap shrinks to `+0.055 m` on near side (still clears); parked near-side exit probe clips near interior wall by `0.06 m` (`2.25 + 0.10 > 2.29`) while **far-side exit probe clears cleanly (`+0.14 m`)** and `0.35 m` player walks past both sides (`1.200 / 1.400 m` solid, `0.825 / 1.025 m` visual) to West personnel door (`x = -2.29, z = +0.30, 1.04 × 2.12 m`) or front bay.
- **Verdict**: **PASS (tight at ±0.10 m near wall; driver exits cleanly centered or via far side, and walks past on both sides)**.

### `kit_tunnel_wash`
- **Path**: Drive-through tunnel (`x = +1.55, z = +13.50..-13.50, floor_y = 0.06`).
- **Tightest point along path**:
  - Solid: front/rear open ends (`z = ±13.00`, `4.200 m` wide × `3.400 m` tall; front protective bollards at `z = +13.25` sit outside door jambs at `x = -0.75 / +3.85`, clear of the `4.20 m` lane).
  - Visual at mirror height: non-solid outboard rotary brushes at `z = +0.50` (`3.360 m` wide, `x = -0.130..+3.230`).
  - Visual overhead: non-solid hanging mitter curtains at `z = +6.00` (`y = 2.550`, `2.490 m` above floor = `+0.490 m` above Borg visible roof).
- **Centered (`0.00 m`) / Offset `±0.10 m`**: Solid doorway gap `+1.110 m` (`+1.010 m` at `±0.10 m`); brush visual mirror gap `+0.315 m` (`+0.215 m` at `±0.10 m`). Parked at `z = 0.00`: **BOTH `exit_L` and `exit_R` = OK at `0.00 m`, `-0.10 m`, and `+0.10 m`** (`walk_past_solid = 2.000–2.280 m`).
- **Obstruction note**: Conveyor guide rails (`2.36 m` clear) and rotary brushes (`3.36 m` clear) are non-solid visual geometry; visually walking past a stopped truck at `z = +0.50` overlaps the `0.315 m` brush gap (no solid block).
- **Verdict**: **PASS**.

### `kit_tire_shop` (Bay 1 `x = -7.60`, Bay 2 `x = -0.60`)
- **Path**: Front bay doors (`z = +9.00`) to rear tire racks (`z = -7.8`, clear bay depth `13.8 m`, `floor_y = 0.06`).
- **Tightest point along path**: Bay doorways at `z = +9.00` (`4.000 m` wide solid & visual mirror-height, `3.620 m` solid / `3.550 m` lift header visual overhead).
- **Centered (`0.00 m`)**: Doorway gap `+1.010 m` solid / `+0.635 m` mirror. Parked centered between 2-post lift columns (`z = +1.50`, posts `4.80 m` centers -> `4.52 m` face-to-face, `±2.26 m`): **BOTH `exit_L` and `exit_R` = OK (`+0.01 m` margin)**, `walk_past_solid = 1.270 m` (`> 0.70 m`).
- **Offset `±0.10 m`**: Doorway mirror gap `+0.535 m` near side. If cab doors stop directly abreast of the `0.32 m`-deep lift posts (`z = +1.50`), near-side exit probe clips the lift post by `0.09 m` while **far-side exit probe clears cleanly (`+0.11 m`)**; stopping `±0.60 m` forward or back of `z = +1.50` clears both sides. Non-solid visual lift arms near floor (`y = 0.24 m`) narrow visual foot gap beside the post to `0.555 m` (`0.455 m` at `±0.10 m`), solid remains `1.170 m`.
- **Verdict**: **PASS (note ±0.10 m lift-post alignment sensitivity at `z = +1.50`)**.

### `kit_muffler_shop` (Bay 1 `x = -2.20`, Bay 2 `x = +3.10`, Bay 3 `x = +8.40`)
- **Path**: Front bay doors (`z = +8.00`) to rear pipe/muffler racks (`z = -7.0`, clear depth `13.9 m`, `floor_y = 0.06`).
- **Tightest point along path**: Bay doorways at `z = +8.00` (`3.800 m` wide solid & visual mirror-height, `3.420 m` solid & visual overhead -> `+0.910 m` solid / `+0.535 m` mirror centered, `+0.435 m` mirror at `±0.10 m`).
- **FLAG — Bays 1 & 2 Lift-Post Spacing (`z = +1.20`)**: Solid 2-post lift columns are `4.60 m` center-to-center (`0.26 m` wide -> inner solid face at `±2.17 m`, `4.34 m` clear face-to-face). Because `2.17 m < 2.25 m` (`exit_spot` outer reach):
  - At `0.00 m` directly abreast of `z = +1.20`: **BOTH `exit_L` and `exit_R` = BLOCK by `0.08 m` against the lift posts** (`walk_past_solid = 1.190 m > 0.70 m` once out).
  - At `±0.10 m`: far-side exit clears (`+0.02 m`), near-side clips post by `0.18 m`.
  - Stopping `±0.50 m` forward or aft of the `0.30 m`-deep post clears both sides cleanly.
- **Bay 3 (flat bay, no lift, `x = +8.40`)**: `0.00 m` and `-0.10 m`: **BOTH `exit_L` and `exit_R` = OK** (`walk_past_solid = 1.310–1.990 m`); at `+0.10 m`, `exit_R` clips East wall (`x = +10.72`, `2.32 m` from bay center) by `0.03 m` while `exit_L` clears (`1.990 m`).
- **Verdict**: **PARTIAL / BUILDER NOTE** — drive-in clears cleanly (`+0.435 m` mirror at `±0.10 m`), walk-past clears (`1.09–1.99 m`), Bay 3 clears, but Bays 1–2 lift posts (`±2.17 m` clear) clip `±2.25 m` exit probes if the truck stops centered directly between the posts (`z = +1.20`); widening those two lift pairs by `+0.20 m` in a future asset pass (or noting pull-forward parking) resolves it.

### `kit_tire_centre` (Bay 1 `x = -1.70`, Bay 2 `x = +4.10` drive-through, Bay 3 `x = +9.90`)
- **Path**: Front bay doors (`z = +10.00`) to rear racks (`z = -8.4`, Bay 2 open drive-through out `-10.00`, `floor_y = 0.04`).
- **Tightest point along path**: Bay doorways at `z = +10.00` (`4.200 m` solid & visual mirror-height, `3.600 m` solid / `3.250 m` rolled sectional door visual overhead -> `+1.110 m` solid / `+0.735 m` mirror centered, `+0.635 m` mirror at `±0.10 m`).
- **Centered (`0.00 m`) / Offset `±0.10 m`**: Lift posts at `z = +1.80` (`4.80 m` centers -> `4.54 m` face-to-face, `±2.27 m`): **BOTH `exit_L` and `exit_R` = OK centered (`+0.02 m`)**; at `±0.10 m` directly abreast of `z = +1.80`, far-side clears (`+0.12 m`) while near-side clips post by `0.08 m`; anywhere forward/aft of the `0.30 m` post both sides clear (`walk_past_solid = 1.180–1.380 m > 0.70 m`).
- **Verdict**: **PASS**.

### `kit_showroom`
- **Path**: West vehicle entrance (`x = -11.50, z = +10.50..-2.50, floor_y = 0.06`).
- **Tightest point along path**: Front vehicle portal at `z = +10.00` (`4.200 m` wide solid & mirror-height, `3.380 m` solid & visual overhead -> `+1.110 m` solid / `+0.735 m` mirror centered, `+0.635 m` mirror at `±0.10 m`).
- **Centered (`0.00 m`) / Offset `±0.10 m`**: Parked on terrazzo display floor (`z = +3.00`): **BOTH `exit_L` and `exit_R` = OK at `0.00 m`, `-0.10 m`, and `+0.10 m`** (`walk_past_solid = 4.110–5.010 m`, `walk_past_vis = 3.735–4.635 m`).
- **Verdict**: **PASS**.

### `kit_large_showroom`
- **Showroom car entrance (`x = -22.50, z = +18.00..0.00, floor_y = 0.04`)**: Tightest at `z = +17.50` (`4.400 × 3.500 m` solid & visual -> `+1.210 m` solid / `+0.835 m` mirror centered, `+0.735 m` at `±0.10 m`). Parked at `z = +7.00`: **BOTH exit probes OK at `0.00 m` and `±0.10 m`** (`walk_past = 4.635–5.010 m`).
- **Service drive-through lane (`x = +14.50, z = +18.00..-18.00`)**: Tightest at `z = ±17.50` (`4.500 × 3.600 m` solid, `3.240 m` visual rolled door -> `+1.260 m` solid / `+0.885 m` mirror centered, `+0.785 m` at `±0.10 m`). Parked beside advisor desks (`z = +4.50`): **BOTH exit probes OK at `0.00 m` and `±0.10 m`** (`walk_past_solid = 2.870–5.010 m`).
- **Service Bay 1 (`x = +21.00` drive-through) & Bay 2 (`x = +26.40`)**: Tightest at `z = +17.50` (`4.200 × 3.600 m` solid, `3.240 m` visual rolled door -> `+0.735 m` mirror centered, `+0.635 m` at `±0.10 m`). Between `4.80 m` lift posts (`z = +4.50`, `±2.26 m` clear): **BOTH exit probes OK centered (`+0.01 m`)**; at `±0.10 m` directly abreast of `z = +4.50`, far-side OK and near-side clips post by `0.09 m` (`walk_past_solid = 1.170–1.370 m > 0.70 m`).
- **Verdict**: **PASS**.

### `oxgate_heating_plant` (North Coal Yard & South Equipment Bays)
- **North Coal Yard Bay W (`x = -12.00, z = -19.50`) & Bay E (`x = +12.00, z = -19.50`, `floor_y = 0.06`)**: Tightest at North wall (`z = -19.50`, `4.400 m` wide solid & visual mirror-height -> `+1.210 m` solid / `+0.835 m` mirror centered, `+0.735 m` near side at `±0.10 m`; `4.20 m` solid / `3.79 m` visual rolled shutter overhead). Parked inside at `z = -14.50`: **BOTH exit probes OK at `0.00 m`, `-0.10 m`, and `+0.10 m`**, `walk_past_solid = 1.91–7.01 m` (`> 0.70 m`), zero body hits.
- **South Station Street Equipment Bay (`x = +18.00, z = +19.50`, `floor_y = 0.06`)**: Tightest at South wall (`z = +19.00..+19.50`, `4.200 m` wide solid & visual mirror-height -> `+1.110 m` solid / `+0.735 m` mirror centered, `+0.635 m` near side at `±0.10 m`; `4.00 m` solid / `3.59 m` visual rolled shutter overhead). Parked inside at `z = +14.50`: **BOTH exit probes OK at `0.00 m` and `±0.10 m`**, `walk_past_solid = 7.01 m`.
- **Verdict**: **PASS**.

### Medical drive-through canopies (bonus verification)
- **`oxgate_emergency` (North `-Z` Station Street ambulance canopy, E–W lane `z = -30.24..-23.00`)**: `7.24 m` clear solid & mirror-height lane width (`+2.25 m`/side beyond Borg mirrors), `4.36 m` solid / `4.29 m` visual overhead (`+2.29 m` above Borg roof). **BOTH exit probes OK at `0.00 m` and `±0.10 m`**. **PASS**.
- **`oxgate_hospital` (South `+Z` Visitor Porte-Cochère, E–W lane `z = +26.50..+33.18`)**: `6.68 m` clear solid & mirror-height lane width (`+1.97 m`/side beyond Borg mirrors), `4.36 m` solid / `4.29 m` visual overhead. **BOTH exit probes OK at `0.00 m` and `±0.10 m`**. **PASS**.

---

## 2. Can someone actually get upstairs? (Public upper floors vs. closed upper shells)

Checked directly against exported `solid-colonly` and visual meshes for a `0.70 m` wide (`0.35 m` radius) × `1.80 m` tall player: solid tread continuity, uniform risers, true cutouts in overhead slabs, vertical headroom (filtering only overhead geometry `>= y_floor + 0.55 m`), tightest lateral width, and first clear step onto the upper landing.

### `kit_motor_court` (Promised public 2nd-floor gallery at `y = 3.20 m`)
- **West 16-step flight (`x = -20.82..-15.98`, `z = +4.70..+5.86`; nominal `-21.0..-16.2`)**:
  - **Tread solids**: All **16 solid treads** present (`0.34 m` deep with `0.04 m` overlap, `0.30 m` pitch, uniform **`0.194 m` risers** from `y = 0.10 m` ground gallery to `y = 3.200 m`).
  - **Overhead slab cutout**: The `3.20 m` gallery slab is cleanly cut out across `x = -20.80..-16.00, z = +4.68..+6.00` (solid slab only occupies `z = +3.60..+4.68` behind the stair).
  - **Headroom & tightest gap**: Tightest headroom along the route is **`2.94 m`** on the ground gallery approach (`x = -21.75, y = 0.10 -> soffit y = 3.04 m`); along the flight itself headroom is **`3.10–6.01 m`** up to the upper roof overhang (`y = 6.30 m`). Tightest lateral width is **`1.05 m`** (`z = +4.72..+5.77`, `> 0.70 m`) at the top landing transition (`x = -16.00`), opening to `2.26 m` along the upper gallery (`x >= -15.40`).
  - **First clear step onto `3.20 m` gallery**: Step 16 (`x = -16.32..-15.98, y = 3.200`) meets the upper gallery slab flush at `x = -16.00` with **zero collision hits** (`first_block = None`).
- **East 16-step flight (`x = +29.22..+24.38`, `z = +4.70..+5.86`; nominal `+24.8..+29.6`)**:
  - Exact mirror image: all **16 solid treads** (`0.194 m` uniform risers), clean `3.20 m` slab cutout across `x = +24.40..+29.20, z = +4.68..+6.00`, **`2.94 m`** ground-approach headroom / **`3.10–6.01 m`** stair headroom, **`1.05 m`** tightest width at top landing (`x = +24.40`, `z = +4.72..+5.77`), flush step onto the `3.20 m` gallery with **zero collision hits** (`2.26 m` gallery width for `x <= +23.80`).
- **Verdict**: **PASS (both 16-step flights reach the `3.20 m` gallery cleanly)**.

### `kit_road_hotel` (Intentionally closed upper & side guest wings + public ground lobby)
- **Upper-floor distinction**: The 2nd and 3rd floors and both outer guest-room wings (`x = -30.0..-12.0` and `x = +12.0..+30.0`) are **intentionally closed shells**. Verified unbroken solid ceiling slab at `y = 3.80 m` over West wing, Center lobby, and East wing, bounded by solid full-height partition walls at `x = ±12.00` (`z = -7.0..+7.0`), with no misleading or blocked staircase.
- **Public ground lobby route**: South street (`+Z`) -> sheltered loggia (`z = +7.00`, `6.12 m` solid / `6.02 m` visual wide × `3.72 m` solid / `3.60 m` visual tall, `+0.08 m` threshold) -> glazed double lobby doors (`z = +4.00`, **`2.40 m` solid / `2.24 m` visual wide × `2.50 m` tall**) -> open central lobby (`14.90–22.82 m` clear width, `3.72 m` solid / `3.60 m` visual ceiling) straight to solid reception desk front (`z = -2.50`, `1.06 m` counter height) and West/East lounge seating (`x = -10.20..+10.82`) -> back. **Zero obstructions**.
- **Verdict**: **PASS (closed upper shell clearly separated; public lobby clear)**.

### `oxgate_grandstand` (Promised public top promenade at `y = 5.46 m` & 10 seating tiers)
- **Route A — Station Street (`+Z`) arcade portals -> 24-step rear stairs -> top promenade (`y = 5.46 m`)**:
  - **Tread solids & cutout**: All 7 rear flights (e.g. bay midpoint `x = +16.78`, climbing East `x = +18.72..+24.82` at `z = +4.45`) have **24 solid treads** (`0.28 m` deep, `0.265 m` pitch, uniform **`0.225 m` risers**) ascending directly through clean **`6.40 × 1.26 m` solid cutouts** (`x = ax+1.80..ax+8.20, z = +3.82..+5.08`) in the `5.46 m` top promenade slab.
  - **Headroom & tightest gap**: Tightest headroom along the entire route is **`3.20 m`** under the Station Street brick arcade portal (`y = 0.06 -> 3.26 m`); at the top step of the rear stair headroom is **`4.37 m`** (`y = 5.46 -> 9.83 m` cantilever roof underside). Tightest lateral width is **`0.99 m`** (`z = +3.82..+4.81`, `> 0.70 m`). Flush first step onto the `5.46 m` promenade (`x = ax+8.20`, `first_block = None`).
  - **Route A Verdict**: **PASS**.
- **Route B — FLAG / BLOCKED: North (`-Z`) stadium field -> 8 field-side stair aisles -> 10 seating tiers -> top promenade**:
  - **First blocked point (`z = -5.48..-5.20, y = 0.06..0.90`)**: The front field-edge solid concrete safety curb (`x = -89.20..+89.20`, `0.84 m` tall above the `0.06 m` slab) runs **continuously across all 8 field-side stair aisles** with zero cutouts, blocking direct walk-on entry from the field side (`-Z`).
  - **Second blocked condition (`z = -4.00..+3.05`)**: Along all 10 seating tiers, the continuous full-length solid concrete tier slabs (`z = tz - 0.45..tz + 0.45`, full height `y = ty`) completely swallow the 3 intermediate `0.18 m` aisle stair treads (`st = 0, 1` sit buried inside the solid tier slab), leaving **raw `0.54 m` vertical tier steps** (`0.60 -> 1.14 -> 1.68 -> ... -> 5.46 m`) on the aisle surface! Visitors entering from the Station Street top promenade (`y = 5.46 m`) can step down across the tiers, but climbing back up from row 0 requires `0.54 m` step-ups (above normal player step height).
  - **Route B Verdict**: **BLOCKED (builder fix needed in a future asset pass: gap the `0.84 m` front curb at each aisle and split/recess the tier slabs at the 8 aisles so the `0.18 m` treads are exposed)**.

### Stepped / raked public interiors (non-upper-storey level changes)
- **`kit_lecture_hall` (ground-floor raked auditorium + closed 2F/3F)**: South portal (`z = +16.0`) -> lobby (`y = 0.36`) -> NE auditorium door (`x = +6.0, z = +10.5`, `2.40 m` solid width) -> 8 raked tiers (`0.18 m` risers up to `y = 1.80 m`) -> 7 steps down to East walk door (`x = +36.0`). Tightest headroom **`2.37 m`** (`x = +33.75, y = 0.54 -> 2.91 m`), tightest width **`2.40 m` solid / `2.20 m` visual**, `first_block = None`. Upper 2F/3F classrooms are intentionally closed (`solid` ceiling at `y = 5.23 m`). **PASS**.
- **`oxgate_science_hall` (ground-floor stepped demo hall + closed 2F/3F)**: South portal (`z = +38.0`) -> atrium (`y = 0.36`) -> 5 entry steps (`0.18 m` risers up to `y = 1.26 m` rear gallery) -> 6 stepped demo tiers down (`0.18 m` risers) to demo bench apron (`y = 0.36 m`). Tightest headroom **`2.80 m`**, `first_block = None`. Upper 2F/3F labs are intentionally closed (`solid` ceiling at `y = 5.22 m` above demo hall). **PASS**.
- **`oxgate_campus_chapel` (raised 3-step chancel)**: South portal (`z = +25.75`, 3 entry steps `0.18 -> 0.36 -> 0.54 m`) -> nave centre aisle (`y = 0.54 m`) -> 3 chancel steps (`0.18 m` risers at `z = -13.75, -15.25, -16.50` -> `0.72, 0.90, 1.08 m`). Open timber ceiling (`> 9.39 m` headroom), zero obstructions. **PASS**.

### Intentionally closed upper shells (all remaining multi-storey buildings)
Every remaining multi-storey University and Medical building was verified in `solid-colonly` to have an **unbroken solid ceiling slab** over its ground-floor public hall with no misleading or blocked open staircase promising an accessible upper floor:

| Building | Nominal 2F / roof | Verified `solid-colonly` ceiling underside | Status |
| --- | --- | --- | --- |
| `oxgate_student_union` | `5.40 m` | `5.23 m` (unbroken) | Closed upper shell (2F/3F) |
| `oxgate_campus_library` | `6.20 m` | `6.02 m` (unbroken) | Closed upper shell (2F/3F) |
| `kit_lecture_hall` | `5.40 m` | `5.23 m` (unbroken) | Closed upper shell (2F/3F) |
| `oxgate_science_hall` | `5.40 m` | `5.22 m` (unbroken) | Closed upper shell (2F/3F) |
| `oxgate_dining_hall` | `5.40 m` | `5.23 m` (unbroken) | Closed upper shell (2F) |
| `oxgate_president_house` | `4.60 m` | `4.45 m` (unbroken) | Closed upper shell (2F) |
| `kit_medical_offices` | `4.30 m` | `4.15 m` (unbroken) | Closed upper shell (2F) |
| `oxgate_clinic` | `4.40 m` | `4.24 m` (unbroken) | Closed upper shell (2F/3F) |
| `oxgate_nursing_home` | `4.00 m` | `3.85 m` (unbroken) | Closed upper shell (2F) |
| `oxgate_emergency` | `4.50 m` | `4.35 m` (unbroken) | Closed upper shell (2F) |
| `oxgate_hospital_wing` | `4.60 m` | `4.43 m` (unbroken) | Closed upper shell (2F–4F) |
| `oxgate_hospital` | `4.80 m` | `4.63 m` (unbroken) | Closed upper shell (2F–5F) |

*(Single-storey double-height halls `oxgate_heating_plant` (`11.35 m` boiler hall) and `oxgate_fieldhouse` (`9.9 m` gym / `3.8 m` changing room ceiling) have no upper floor.)*

---

## 3A. Walk in from the street — Flats & Crossroads (20 premises)

Measured directly against built `.glb` (`solid-colonly` + visual mesh) for a `0.70 m` wide (`0.35 m` radius) × `1.80 m` tall player walking from outside the front threshold (`+Z`) through the entrance doorway to the first useful interior destination and back, in `PACK.md` order. Visual projections beyond each nominal plan rectangle (`W × D`, centered at `x = 0, z = 0`) are reported from the exact visual bounding box.

| Premise (`W × D` plan) | Visual projections beyond plan | Entrance threshold (model-local) | Route to first useful destination & return | Tightest clear width (solid / vis) & headroom | First obstruction | Verdict |
| --- | --- | --- | --- | --- | --- | --- |
| `kit_laundromat_front` (`6.0 × 14.2`) | `N +0.07 m` (`z = -7.17`) | Recessed front door `(-1.65, +5.20)`, `+0.08 m` step | Street `(+7.6)` -> door -> washer/dryer aisle & folding table `(0.0, -4.5)` -> back | **`1.40 / 1.36 m`** at `(-1.65, +5.20/+4.73)`, `hr = 2.35 m` | None (`fwd & ret`) | **PASS** |
| `kit_roadside_diner` (`9.0 × 18.0`) | `W +0.07`, `E +0.06`, `N +0.13 m` | Recessed front door `(-0.65, +7.90)`, `+0.10 m` step | Street `(+9.6)` -> central aisle between booths & lunch counter -> rear door `(-0.65, -9.00)` -> back | **`1.50 m`** front door; **`1.15 / 1.08 m`** at rear door `(-0.65, -8.75)`, `hr = 2.15 m` (`2.30 m` front) | None (`fwd & ret`) | **PASS** |
| `kit_tunnel_wash` (`10.0 × 26.0`) | `W +0.06`, `E +0.07`, `N +0.12`, `S +0.25 m` (front bollards) | West office door `(-3.30, +13.00)`, `+0.06 m` step | Street `(+13.6)` -> attendant office -> counter/viewing window `(-3.30, +8.50)` -> back | **`1.15 / 1.07 m`** at `(-3.30, +13.00/+12.75)`, `hr = 2.20 m` | None (`fwd & ret`) | **PASS** |
| `kit_tire_shop` (`24.0 × 18.0`) | `W +0.06`, `E +0.07`, `N +0.06`, `S +0.56 m` (front canopy) | East reception door `(+7.80, +9.00)`, `+0.08 m` step | Street `(+9.6)` -> waiting/reception -> side counter `(+5.50, +4.00)` -> back | **`1.80 / 1.64 m`** at `(+7.80, +9.00/+8.75)`, `hr = 2.35 m` | None (`fwd & ret`) | **PASS** |
| `kit_muffler_shop` (`22.0 × 16.0`) | `W +0.07`, `E +0.06`, `N +0.06`, `S +0.50 m` (front canopy) | West waiting door `(-8.00, +8.00)`, `+0.08 m` step | Street `(+8.6)` -> waiting room -> service counter front `(-8.00, +0.80)` -> back *(East counter-end staff gap `0.81 m` at `x = -5.45` leads to `1.00 m` interior shop door `(-5.00, -1.80)`)* | **`1.50 / 1.42 m`** at `(-8.00, +8.00/+7.75)`, `hr = 2.25 m` | None on customer route (`fwd & ret`) | **PASS** |
| `kit_drive_in_cafe` (`12.0 × 20.0`) | **`W +0.70 m`** (pickup hood to `x = -6.70`), `E +0.33`, `N/S +0.22 m` | Recessed front door `(0.00, +9.00)`, `+0.08 m` step | Street `(+10.6)` -> dining aisle -> order counter front `(0.00, +2.50)` -> back | **`1.80 / 1.66 m`** at `(0.00, +9.00/+8.75)`, `hr = 2.30 m` | None (`fwd & ret`) | **PASS** |
| `kit_motor_court` (`60.0 × 12.0`) | `W/E +0.32 m` (eaves), `N +0.20`, `S +0.25 m` | Office door `(-25.80, +3.60)` & Room 101 door `(-13.60, +3.60)`, `+0.10 m` step | Gallery `(+6.6)` -> office desk `(-25.80, +0.50)` -> back; Gallery -> Room 101 interior `(-13.60, +1.00)` -> back | Office **`1.40 / 1.33 m`**, `hr = 2.25 m`; Room 101 **`1.10 / 1.04 m`**, `hr = 2.15 m` | None (`fwd & ret`) | **PASS** |
| `kit_medical_supply` (`30.0 × 16.0`) | `W/E/N +0.06 m` (trim) | Recessed level front door `(0.00, +6.60)`, **`+0.02 m` zero-step** | Street `(+8.6)` -> wide central display aisle -> service counter `(0.00, -0.60)` -> back *(rear stock door at `(-10.50, -8.00)`, `1.80 m` wide)* | **`2.60 / 2.44 m`** at `(0.00, +6.60/+6.35)`, `hr = 2.45 m` | None (`fwd & ret`) | **PASS** |
| `kit_roadside_pharmacy` (`30.0 × 24.0`) | **`W +0.70 m`** (pickup hood to `x = -15.70`), `E +0.04`, **`S +0.65 m`** (canopy to `z = +12.65`) | SW corner South door `(-10.50, +12.00)` & West door `(-15.00, +8.50)`, `+0.06 m` step | South door -> checkout -> front cross-aisle -> gondola aisle `x = -2.10` (`2.80 m` wide) -> back Rx counter `(-2.10, -6.00)` -> back; West door -> checkout aisle | South **`2.40 / 2.24 m`**, `hr = 2.45 m`; West **`2.00 / 1.84 m`**, `hr = 2.45 m` | None (`fwd & ret`) | **PASS** |
| `kit_showroom` (`34.0 × 20.0`) | `W/E +0.08`, **`S +0.72 m`** (front canopy to `z = +10.72`) | Front pedestrian door `(0.00, +10.00)`, `+0.04 m` step | Street `(+10.8)` -> terrazzo display floor -> sales desks `(+7.50, 0.00)` -> back | **`2.40 / 2.24 m`** at `(0.00, +10.00/+9.75)`, `hr = 2.55 m` | None (`fwd & ret`) | **PASS** |
| `kit_branch_bank` (`20.0 × 18.0`) | **`W +0.72 m`** (drive-up hood to `x = -10.72`), `E/N/S +0.12 m` | Portico door `(0.00, +7.40)`, `+0.08 m` step | Street `(+9.6)` -> check stand -> teller counter `(+2.50, -1.00)` -> back | **`2.20 / 2.04 m`** at `(0.00, +7.40/+7.16)`, `hr = 2.45 m` | None (`fwd & ret`) | **PASS** |
| `kit_drugstore` (`30.0 × 22.0`) | `W/E/N +0.06`, `S +0.10 m` | Recessed vestibule door `(0.00, +9.40)`, `+0.08 m` step | Street `(+11.6)` -> soda fountain & low-shelf centre aisle -> back Rx counter `(0.00, -4.50)` -> back | **`2.20 / 2.04 m`** at `(0.00, +9.40/+9.15)`, `hr = 2.35 m` | None (`fwd & ret`) | **PASS** |
| `kit_shoe_outlet` (`30.0 × 20.0`) | `W/E/N +0.05`, **`S +0.70 m`** (canopy to `z = +10.70`) | Front door `(0.00, +10.00)`, `+0.06 m` step | Street `(+10.8)` -> fitting benches & racks -> checkout -> rear stock door `(0.00, -10.00)` -> back | Front **`2.40 m`**; tightest **`1.60 / 1.46 m`** at rear stock door `(0.00, -9.62)`, `hr = 2.25 m` (`2.45 m` front) | None (`fwd & ret`) | **PASS** |
| `kit_used_car_office` (`14.0 × 10.0`) | `W/E/N +0.24`, `S +0.27 m` (eaves) | Covered stoop -> office door `(0.00, +3.00)`, `+0.10 m` step | Street `(+5.6)` -> stoop -> glass office door -> sales desks `(0.00, +0.50)` -> back | **`1.40 / 1.32 m`** at `(0.00, +3.00/+2.75)`, `hr = 2.25 m` | None (`fwd & ret`) | **PASS** |
| `kit_road_hotel` (`60.0 × 14.0`) | `W/E/N +0.28`, `S +0.29 m` (cornice) | Sheltered loggia `(+7.00)` -> lobby double doors `(0.00, +4.40)`, `+0.08 m` step | Street `(+7.6)` -> loggia -> lobby doors -> reception desk `(0.00, -1.20)` & lounge -> back | **`2.40 / 2.24 m`** at `(0.00, +4.40/+4.16)`, `hr = 2.50 m` | None (`fwd & ret`) | **PASS** |
| `kit_family_restaurant` (`14.0 × 20.0`) | `W/E +0.42`, `N/S +0.39 m` (eaves) | Covered porch -> front door `(0.00, +8.20)`, `+0.08 m` step | Street `(+10.6)` -> host stand -> central dining aisle `(+1.80, -3.00)` & pie counter -> back | **`1.80 / 1.64 m`** at `(0.00, +8.20/+7.95)`, `hr = 2.35 m` | None (`fwd & ret`) | **PASS** |
| `kit_florist_uniforms` (`30.0 × 22.0`) | `W/E +0.07`, `N +0.04`, `S +0.09 m` | **Two independent recessed doors**: West Florist `(-7.50, +10.40)` & East Uniforms `(+7.50, +10.40)`, `+0.06 m` step | West door -> flower stands & rear cooler/counter `(-7.50, -4.00)` -> back; East door -> clothing rails & checkout `(+7.50, -4.00)` -> back | Both doors **`1.80 / 1.64 m`**, `hr = 2.35 m` | None on either unit (`fwd & ret`) | **PASS** |
| `kit_large_showroom` (`60.0 × 35.0`) | `W +0.04`, `E/N +0.03`, `S +0.19 m` | Showroom pedestrian door `(-11.00, +17.50)`, `+0.04 m` step | Street `(+18.2)` -> display floor -> reception desk `(-6.2, +12.6)` -> waiting lounge opening (`x = +0.6, z = +9.8..+14.5`) -> interior service passage `(+8.40, +13.20)` -> service drive -> back | Showroom door **`2.80 m`**, `hr = 2.65 m`; interior service passage **`2.20 / 2.20 m`**, `hr = 2.40 m` | None (`fwd & ret`) | **PASS** |
| `kit_tire_centre` (`26.0 × 20.0`) | `W/E +0.03`, `N +0.08`, `S +0.09 m` | Recessed West vestibule `(-8.90, +8.60)`, `+0.04 m` step | Street `(+10.6)` -> showroom counter `(-8.90, +1.00)` -> West counter end `(-11.20)` -> interior shop door `(-4.80, -2.40)` -> Bay 1 -> back | Front door **`2.00 / 1.82 m`**, `hr = 2.40 m`; interior shop door **`1.50 / 1.50 m`**, `hr = 2.30 m` | None (`fwd & ret`) | **PASS** |
| `kit_furniture_store` (`30.0 × 20.0`) | `W/E +0.07`, `N/S +0.11 m` | Recessed vestibule `(0.00, +8.80)`, `+0.06 m` step | Street `(+10.6)` -> oak promenade -> sales desk `(0.00, -3.20)` -> around desk `(-3.20)` -> rear door `(-8.50, -10.00)` -> back | Front door **`2.40 m`**, `hr = 2.55 m`; tightest **`1.40 / 1.31 m`** at rear door `(-8.50, -9.64)`, `hr = 2.25 m` | None (`fwd & ret`) | **PASS** |

- **Projection note for Crossroads placement**: Seven strip/drag models project `0.50–0.72 m` past their nominal wall rectangle on street-facing canopies or West drive-through hoods — `kit_drive_in_cafe` (`W +0.70 m`), `kit_roadside_pharmacy` (`W +0.70 m, S +0.65 m`), `kit_branch_bank` (`W +0.72 m`), `kit_showroom` (`S +0.72 m`), `kit_shoe_outlet` (`S +0.70 m`), `kit_tire_shop` (`S +0.56 m`), and `kit_muffler_shop` (`S +0.50 m`). All other Flats/Crossroads models stay within `<= 0.42 m` eaves/trim.

---

Next unfinished route: **Group 4 — Walk in from the street: University (10 buildings) & Medical (6 buildings, including each distinct main & emergency entrance)**.
