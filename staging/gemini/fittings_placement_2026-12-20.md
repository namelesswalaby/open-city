# Fittings & East-End Closure Placement Audit (20 December 2026)

*Prepared by Gemini (`staging/gemini/PACK.md`, Backlog handoff · 19 December) against reconciled repository state on 20 December 2026. Read-only placement audit: no models regenerated and no files outside `staging/gemini/` modified.*

## 1. Summary of Placement Evidence Across All 43 Delivered Fittings

Checked all 5 Playtest/Closure kit models (`kit_lift_car`, `kit_core_stair`, `kit_type3_barricade`, `kit_jersey_barrier`, `kit_blast_edge`), all 36 Branches trailhead/garage/public-floor fittings (`PACK.md` items 1–36), and the 2 added `branches_signs.glb` parts (`SouthExit`, `AptPlaque`) across `mods/base/blocks/`, `mods/base/sets/`, `mods/base/ways/`, `art/branches_*.py`, and `tools/`.

- **Placed in live scenes (`5` models):**
  1. `kit_lift_car.glb` — `mods/base/sets/branches_trail_access.tscn:9, 29` (`TrailLift.car_model`).
  2. `kit_core_stair.glb` — `mods/base/sets/branches_switchback.tscn:3` (`Stair1..Stair7` in `branches_trail_access.tscn:32-55`).
  3. `kit_wheel_stop.glb` (`PACK.md` #3) — `mods/base/sets/branches_garage.gd:5, 112-120` (`_stops()` MultiMesh across `Stops_*` sockets).
  4. `kit_clearance_bar.glb` (`PACK.md` #12) — `mods/base/sets/branches_garage.gd:6`.
  5. `kit_level_sign.glb` (`PACK.md` #13) — `mods/base/sets/branches_garage.gd:7` (`Plate` and `Hanging`).
- **Held or superseded by direct geometry (`2` models):**
  - `kit_garage_gate.glb` (`PACK.md` #11) — Explicitly held unplaced (`NOW.md`: `"not the residents gate"; Antigravity's kit_garage_gate stays unplaced`).
  - `kit_lot_column_wrap.glb` (`PACK.md` #10) — Superseded inside East 1 by `art/branches_garage.py:85-100` (`posts()` bakes metal impact boots, basalt bands, and enamel reflectors directly around `COLUMN_U x COLUMN_V` on `P1` and `P2`).
- **Built, verified by `model_holes` (`Windows 545`), and currently unplaced (`36` items):**
  - **East-End `#647` piece 2 closure kit (`3` models):** `kit_type3_barricade.glb`, `kit_jersey_barrier.glb`, `kit_blast_edge.glb`.
  - **Branches trailhead, garage, signage & public-places fittings (`33` items):** `PACK.md` items `#1`, `#2`, `#4`–`#9`, `#14`–`#16`, `#17` (`SouthExit`), `#18` (`AptPlaque`), and `#19`–`#36`.

## 2. First Missing Connection — Priority Track A (`#647` Piece 2 East-End Barricade & Closure Kit)

All three `#647` closure models exist in `mods/base/models/` with front/back previews in `art/data/`, and none is referenced anywhere in `mods/base/` yet (`mods/base/ways/west_cut.gd` builds procedural `SurfaceTool` meshes for the West Cut rather than instancing `.glb` kits).

| Model (`res://mods/base/models/...`) | BBox (`x * z * y m`) & Parts | Target File & Station (`tools/plan_east_end.py:51-58, 69-76`) |
| --- | --- | --- |
| `kit_type3_barricade.glb` | `2.44 x 1.22 x 1.52 m`, 1 part `kit_type3_barricade`, `+Z` traffic face (`140` tris) | New `mods/base/ways/east_cut.gd` (or East-End closure set), arrayed across eastbound lane-drop tapers (`TAPER1`, `TAPER2`), `8 m` ahead of the underpass seal (`SEAL_X - 8.0 = 9524.0`) on both carriageways with `"ROAD CLOSED"` `R11-2` panels, and across the two `40 m` cut-ramp stubs (`STUB = 40.0` east of `col_6_2`). |
| `kit_jersey_barrier.glb` | `3.80 x 0.61 x 0.813 m`, 2 parts `kit_jersey_barrier` + `Worn`, `+Z` traffic face (`104` tris) | Same closure script at `SEAL_X = 9532.0` (`COL_X - 18.0`, west face of `col_6_2` bridge), tiled end-to-end (`3.80 m` pitch, mixing `kit_jersey_barrier` and `Worn`) across all six lanes and shoulders to seal the underpass. |
| `kit_blast_edge.glb` | Ragged blown 6-lane motorway deck edge, 1 part `kit_blast_edge` (`<= 900` tris) | Same closure script at `BLAST_X = 9572.0` (`COL_X + 22.0`, east face of `col_6_2` bridge) replacing standard `Ways` / `WayRails` geometry across squares `(95, -4)..(99, -4)` out to `RUBBLE_TO = 9617.0`. |

### Proposed `tools/shots.gd` Verification Views for `#647` Piece 2

Run once `#660` updates `DIVERGE_X` and `#647` piece 2 places the three models (`godot --path . -- --host --shots --map=base:region --views=staging/gemini/east_end_647_views.json`):

```json
[
  {"name": "east_end_taper_approach", "from": [9120.0, 14.5, -356.0], "at": [9532.0, 13.0, -371.0], "hour": 14.0},
  {"name": "east_end_underpass_seal", "from": [9495.0, 13.2, -366.0], "at": [9535.0, 12.8, -371.5], "hour": 14.0},
  {"name": "east_end_blast_edge", "from": [9552.0, 21.0, -340.0], "at": [9585.0, 12.0, -375.0], "hour": 14.0},
  {"name": "east_end_night_barricades", "from": [9495.0, 13.2, -366.0], "at": [9535.0, 12.8, -371.5], "hour": 21.5}
]
```

## 3. First Missing Connection — Priority Track B (`PACK.md` Item #1 `kit_trailhead_kiosk.glb` & Garage Core Fittings)

In `PACK.md` numerical order (`1` through `36`), the **first missing connection** is item `#1`:

- **Model**: `res://mods/base/models/kit_trailhead_kiosk.glb` (`2.56 x 1.50 x 3.07 m`, `+Z` visitor front, 2 parts `kit_trailhead_kiosk` + `solid-colonly`, `684` tris; blank `1.60 x 1.00 m` map board under roof shade + blank `1.80 x 0.30 m` fascia header panel).
- **Target file**: `mods/base/sets/branches_trail_access.tscn` (or instanced via `mods/base/sets/branches_garage.gd` in East 1's local `(u, y, v)` frame at `P1 = 17.5 m` beside the public trailhead apron, clear of `TrailLift` at `(-2.0, 10.5..34.35, 108.25)` and the `u = 2.85..4.65, v = 110.625..117.82` directional sign posts in `branches_garage.gd:33-36`).
- **Companion unplaced East 1 garage fittings ready for `mods/base/sets/branches_garage.gd`**:
  - `#14` `kit_stair_lift_door.glb` (`1.92 x 0.22 x 2.47 m`, 2 parts `kit_stair_lift_door` + hinged `Door`) at the `P1` (`y = 17.5`) and `P2` (`y = 21.0`) stair/lift lobby thresholds.
  - `#15` `kit_deck_parapet.glb` (`4.00 x 0.35 x 1.07 m`, 2 parts `kit_deck_parapet` + `solid-colonly`) along open `P1`/`P2` slab edges where `branches_garage.py` leaves unparapeted bays.
  - `#16` `kit_trench_drain.glb` (`4.00 x 0.40 x 0.04 m`, flush `y = 0`, 2 parts `kit_trench_drain` + `Round`) across the entry ramp toe and `AISLES` (`v = 72.0, 90.0, 108.0`).
  - `#4`–`#9` (`kit_lot_bollard`, `kit_bike_rack`, `kit_waste_station`, `kit_ev_charger`, `kit_soffit_light`, `kit_water_edge_rail`) for the `P1` trailhead apron and reservoir walk.
- **Proposed eye-level check view (`tools/shots.gd`, world coordinates at East 1 cell `(68, -53)`)**:
  - `{"name": "branches_p1_trailhead_kiosk", "from": [6814.0, 19.2, -5246.0], "at": [6822.0, 18.8, -5254.0], "hour": 11.0}` (verify `0.70 x 1.80 m` walker clearance to `TrailLift` and map-board legibility under deck lighting in clear weather and rain).

## 4. Complete Unplaced Fittings Ledger (`PACK.md` Items 1–36)

| `PACK.md` # | Model / Part | BBox (`x * z * y m`) | Target Scene / Script | Status |
| --- | --- | --- | --- | --- |
| 1 | `kit_trailhead_kiosk.glb` | `2.56 x 1.50 x 3.07` | `mods/base/sets/branches_trail_access.tscn` (`P1` trailhead lobby) | Unplaced |
| 2 | `kit_trail_milepost.glb` | `0.20 x 0.20 x 1.22` | `mods/base/sets/branches_trail_access.tscn` / riverwalk trail | Unplaced |
| 3 | `kit_wheel_stop.glb` | `1.80 x 0.22 x 0.15` | `mods/base/sets/branches_garage.gd:5` | **Placed** |
| 4 | `kit_lot_bollard.glb` (`Bollard`, `Gate`) | `0.85 x 3.76 x 1.04` | `mods/base/sets/branches_trail_access.tscn` (trail mouth) | Unplaced |
| 5 | `kit_bike_rack.glb` | `4.00 x 0.77 x 0.86` | `mods/base/sets/branches_garage.gd` (`P1` apron) | Unplaced |
| 6 | `kit_waste_station.glb` | `1.96 x 0.78 x 1.65` | `mods/base/sets/branches_trail_access.tscn` (`P1` trailhead) | Unplaced |
| 7 | `kit_ev_charger.glb` | `1.12 x 0.78 x 1.63` | `mods/base/sets/branches_garage.gd` (`P1` EV stalls) | Unplaced |
| 8 | `kit_soffit_light.glb` (`Lamp`) | `0.53 x 0.50 x 0.34` | `mods/base/sets/branches_garage.gd:51-55` (`AISLES` downlight sockets) | Unplaced |
| 9 | `kit_water_edge_rail.glb` (`Gap`) | `4.06 x 0.18 x 1.06` | Reservoir edge walk (`item 602`) | Unplaced |
| 10 | `kit_lot_column_wrap.glb` | `0.94 x 0.94 x 1.20` | Baked directly by `art/branches_garage.py:85-100` | Superseded in East 1 |
| 11 | `kit_garage_gate.glb` (`Arm`) | `4.23 x 2.20 x 1.16` | Held (`NOW.md`: `"not the residents gate"`) | **Held** |
| 12 | `kit_clearance_bar.glb` (`Bar`) | `3.80 x 0.20 x 3.08` | `mods/base/sets/branches_garage.gd:6` | **Placed** |
| 13 | `kit_level_sign.glb` (`Plate`, `Hanging`) | `0.60 x 0.08 x 1.11` | `mods/base/sets/branches_garage.gd:7` | **Placed** |
| 14 | `kit_stair_lift_door.glb` (`Door`) | `1.92 x 0.22 x 2.47` | `mods/base/sets/branches_trail_access.tscn` (`P1`/`P2` core) | Unplaced |
| 15 | `kit_deck_parapet.glb` | `4.00 x 0.35 x 1.07` | `mods/base/sets/branches_garage.gd` | Unplaced |
| 16 | `kit_trench_drain.glb` (`Round`) | `4.00 x 0.40 x 0.04` | `mods/base/sets/branches_garage.gd` | Unplaced |
| 17–18 | `branches_signs.glb` (`SouthExit`, `AptPlaque`) | `3.40 x 0.92`, `0.25 x 0.12` | `mods/base/sets/branches_signage.gd` (`NOW.md` item `577`) | Unplaced |
| 19–25 | `kit_branches_*` (7 station-level fittings) | `2.95..5.30 m` wide | Station-level sets (`y = 34 m`: `branches_cafe.tscn`, `branches_market.tscn`, `branches_hall.gd`) | Unplaced |
| 26–29 | `kit_raised_bed`, `kit_seed_cabinet`, `kit_porch_rocker`, `kit_compost_bins` | `1.24..3.84 m` wide | North Porch / Garden Ring set (`NOW.md` item `544`) | Unplaced |
| 30–36 | `kit_boardwalk`, `kit_pond_weir`, `kit_forestry_shed`, `kit_sketch_boulder`, `kit_wind_chime_post`, `kit_mast_beacon`, `kit_jack_pine` | `0.38..5.26 m` wide | Roof forest & pond set | Unplaced |
