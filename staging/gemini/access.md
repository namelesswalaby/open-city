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

### Medical drive-through canopies (bonus verification)
- **`oxgate_emergency` (North `-Z` Station Street ambulance canopy, E–W lane `z = -30.24..-23.00`)**: `7.24 m` clear solid & mirror-height lane width (`+2.25 m`/side beyond Borg mirrors), `4.36 m` solid / `4.29 m` visual overhead (`+2.29 m` above Borg roof). **BOTH exit probes OK at `0.00 m` and `±0.10 m`**. **PASS**.
- **`oxgate_hospital` (South `+Z` Visitor Porte-Cochère, E–W lane `z = +26.50..+33.18`)**: `6.68 m` clear solid & mirror-height lane width (`+1.97 m`/side beyond Borg mirrors), `4.36 m` solid / `4.29 m` visual overhead. **BOTH exit probes OK at `0.00 m` and `±0.10 m`**. **PASS**.

---

Next unfinished route: **Group 2 — Can someone actually get upstairs? (`kit_motor_court`, `kit_road_hotel`, `oxgate_grandstand`, and multi-storey University/Medical buildings)**.
