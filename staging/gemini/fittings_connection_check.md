# Playtest Fittings — Placement Connection Audit (19 December)

- **Checked against `main`:** `c304d2c31` (2026-12-19)
- **Scope:** Read-only placement audit per `staging/gemini/PACK.md` ("Backlog handoff · 19 December"). No placement, no new construction, and no model regeneration.
- **Mesh check:** `python3 tools/model_holes.py kit_lift_car kit_core_stair kit_type3_barricade kit_jersey_barrier kit_blast_edge` → `MODEL_HOLES: PASS (5 models, 8 parts: no inside-out shells, flipped or turned-in faces, or backwards normals)`.

## 1. Existing fittings status (in PACK order)

| # | Model | Status on `c304d2c31` | Placement evidence |
|---|---|---|---|
| 1 | `kit_lift_car` (`mods/base/models/kit_lift_car.glb`) | **Connected & placed** | `mods/base/sets/branches_trail_access.tscn:9, 29` (`TrailLift`, `car_model`), animated in `mods/base/sets/branches_trail_lift.gd:13-20, 73-74` (`DoorL`/`DoorR`), instanced by `mods/base/blocks/branches_e1.tscn:3` (Windows 571, item 602; proof `pictures/branches_water/Lift.jpg`). |
| 2 | `kit_core_stair` (`mods/base/models/kit_core_stair.glb`) | **Connected & placed** | `mods/base/sets/branches_switchback.tscn:3, 7, 10` (`Out`/`Back` at `y = 0, 1.75 m`), instanced 7 times (`Stair1`..`Stair7`) in `mods/base/sets/branches_trail_access.tscn:7, 32-55` inside `mods/base/blocks/branches_e1.tscn:3` (Windows 571, item 602). |
| 3 | `kit_type3_barricade` (`mods/base/models/kit_type3_barricade.glb`) | **First missing connection** | **0 references** in `mods/`, `core/`, or `tools/`. Target site (`item 647`, East End of East–West) still renders only a procedural red/white `BoxMesh` barrier. |
| 4 | `kit_jersey_barrier` (`mods/base/models/kit_jersey_barrier.glb`) | Unconnected (same East End Piece 2 hook) | **0 references** in `mods/`, `core/`, or `tools/`. Targets the same `SEAL_X = 9532.0` underpass seal (`tools/plan_east_end.py:54, 319`). |
| 5 | `kit_blast_edge` (`mods/base/models/kit_blast_edge.glb`) | Unconnected (same East End Piece 2 hook) | **0 references** in `mods/`, `core/`, or `tools/`. Targets `BLAST_X = 9572.0` just east of the `col_6_2` bridge (`tools/plan_east_end.py:55, 320`). |

## 2. First missing connection: `kit_type3_barricade`

### Asset verified on disk
- **Model:** `mods/base/models/kit_type3_barricade.glb` (`art/kit_type3_barricade.py`, `art/data/kit_type3_barricade.json`)
- **Geometry:** `2.44 × 1.22 × 1.52 m` (8 ft wide × 4 ft skid depth × 5 ft tall, MUTCD 11th Ed. §6K.02), `+Z` traffic face, origin on ground at center, `144` tris, 1 mesh part (`kit_type3_barricade`), `MODEL_HOLES: PASS`.
- **Collision note:** Single visual mesh part (no `-colonly` body baked into the GLB); placement should pair it with a `StaticBody3D`/`BoxShape3D` (`2.44 × 1.52 × 1.22 m` per barricade) or sit immediately in front of the closure barrier collider.

### Missing connection & current runtime files
1. **`mods/base/scripts/perimeter.gd:262-305`** (reading `mods/base/rules/perimeter.json:57-74`): For every shut road edge other than `west_cut`, `_build()` still generates a single procedural `30.0 × 1.3 × 0.7 m` 8-band red/white `BoxMesh` (`PerimeterRoad/Barrier`) `88 m` inward from the east edge (`x ≈ 9862, z ≈ -391` on `east_west`). It does not load `kit_type3_barricade.glb`.
2. **`tools/make_region.py:581-593, 3055-3100`** and **`mods/base/maps/region.json:30`**: Windows 530 landed Piece 1 of item 647 (the western ramps `east_west_to_col_6_2_1`, `col_6_2_to_east_west_1`, and the two `40 m` roundabouts `roundabout_east_end_north`, `roundabout_east_end_south`). `east_west` still runs unobstructed past `col_6_2` (`[9528.1, -370.5]` through `[9882.0, -392.6]`).
3. **`tools/plan_east_end.py:54-57, 74-75, 355-356`**: Defines Piece 2 of item 647 (currently held behind item 660's ramp overhaul per `NOW.md:250, 272`):
   - Underpass seal across both carriageways at `SEAL_X = 9532.0` (`z ≈ -370.8`, west face of the `col_6_2` bridge at `x = 9550`), with Type 3 barricades (`R11-2` "ROAD CLOSED") at `SEAL_X - 8 = 9524.0` facing approaching traffic (rotate model `+Z` by `-90°` around Y to face `-X` toward eastbound drivers).
   - Barricaded ends of the two `40 m` eastern ramp stubs (`NE exit` near `(9597, -560)` and `SE entrance` near `(9597, -180)`).
   - *(Note: `kit_jersey_barrier.glb` at `SEAL_X = 9532.0` and `kit_blast_edge.glb` at `BLAST_X = 9572.0` belong to this same Piece 2 handoff.)*

## 3. Proposed in-game verification views (for PC item 647 Piece 2)

1. **Eastbound driver/approach view (primary check for `kit_type3_barricade`):**
   - **Camera:** `(9490.0, ground + 1.8, -361.0)` looking toward `(9536.0, ground + 1.1, -371.0)` (eastbound outer/middle lanes approaching the `col_6_2` bridge underpass).
   - **Checks:** `kit_type3_barricade` row faces approaching eastbound traffic (`+Z` orange/white striped rails readable), 4 ft skid feet sit flush on the asphalt with no floating or Z-fighting, spacing spans the carriageway cleanly in front of the `SEAL_X = 9532.0` Jersey-barrier line, and clearance to the `col_6_2` bridge deck (`16.4 m`) and abutments is clean.
2. **Elevated crossing overview (paired context shot):**
   - **Camera:** `(9485.0, ground + 24.0, -305.0)` looking toward `(9560.0, ground + 1.0, -372.0)`.
   - **Checks:** Shows the west-face underpass barricade/Jersey seal (`x = 9524..9532`), the `col_6_2` bridge (`x = 9550`), and the cut road edge (`x = 9572`) together in one frame.

---

## 4. Branches / Trailhead / Garage Fittings Audit (36 items, checked on `ebe1ac88f`)

- **Mesh integrity:** `python3 tools/model_holes.py` across all 35 GLB files (`kit_trailhead_kiosk` through `kit_jack_pine` + `branches_signs`) → **`MODEL_HOLES: PASS (35 models, 69 parts: no inside-out shells, flipped or turned-in faces, or backwards normals)`**. Zero regeneration needed.

### A. Directly wired as `.glb` instances on `ebe1ac88f` (3 items)
| Item | Model | Live placement evidence |
|---|---|---|
| 3 | `kit_wheel_stop` | `mods/base/sets/branches_garage.gd:5, 112-130` (MultiMesh batched across all P1 & P2 stall runs via `Stops_*` markers). |
| 12 | `kit_clearance_bar` | `mods/base/sets/branches_garage.gd:6, 169-182` (batched across all three inbound P1 aisles with `clearance.svg`). |
| 13 | `kit_level_sign` | `mods/base/sets/branches_garage.gd:7, 144-165` (`Plate` part batched onto P1/P2 columns with `level_p1.svg`/`level_p2.svg`; `Hanging` twin deliberately skipped to protect headroom). |

### B. Superseded / already baked into bespoke garage geometry (6 items — do not duplicate)
| Item | Model | Existing built-in equivalent on `ebe1ac88f` |
|---|---|---|
| 8 | `kit_soffit_light` | `art/branches_garage.py:108-138, 203-213` (steel raceways + linear lamps baked into `branches_garage.glb`). |
| 10 | `kit_lot_column_wrap` | `art/branches_garage.py:91-102` (impact boots, enamel reflectors & P1/P2 floor-colour collars baked over column sleeves). |
| 11 | `kit_garage_gate` | `mods/base/sets/branches_garage.gd:167-168` explicitly notes *"The east edge is open across all three aisles, including the north route to P2. Mark the inbound halves only. No gate."* |
| 14 | `kit_stair_lift_door` | `art/branches_garage.py:308-375` + `mods/base/sets/branches_trail_access.tscn:10` (fluted landing surrounds, call panels & `branches_leaf.glb` sliding shaft doors already built in). |
| 15 | `kit_deck_parapet` | `art/branches_garage.py:140-145` & `art/branches_parking.py` (structural deck edge & north ramp parapets). |
| 16 | `kit_trench_drain` | `art/branches_garage.py:302-306` (`5.9 m` flush iron slot drains baked at `x = 5.25, 86.71` across all 3 aisles on P1 & P2). |

### C. First missing connection in the 36-item kit: `kit_trailhead_kiosk`
- **Model on disk:** `mods/base/models/kit_trailhead_kiosk.glb` (`art/kit_trailhead_kiosk.py`, `art/data/kit_trailhead_kiosk.json`): `2.56 × 1.50 × 3.065 m`, `684` tris (2 parts: `kit_trailhead_kiosk` + `solid-colonly`), `+Z` visitor front, blank `1.60 × 1.00 m` map board + `1.80 × 0.30 m` header (`sign_panel`), `MODEL_HOLES: PASS`.
- **Runtime/map references on `ebe1ac88f`:** **0** across `mods/`, `core/`, and `tools/`.
- **Current target site files:** `mods/base/blocks/branches_ramp_flank.tscn:14-18` instances `mods/base/models/branches_lake_walk.glb` (`art/branches_lake_walk.py`, heights in `art/data/branches_lake_walk_heights.json`), which builds only the ramp sidewalk, service-road zebra crossing, and `2.0 m` crushed-stone path starting at `(6760.7, 34.93, -5440.0)` north to the reservoir arrival at `(6767.7, 30.40, -5580.0)` — currently dressed only with bare directional sign posts (`mods/base/sets/branches_route.gd`, proof `pictures/branches_water/Path.jpg`).
- **Proposed in-game verification view (if wired into `branches_ramp_flank.tscn`):**
  - **Camera:** `(6760.7, 36.6, -5433.0)` (on the north edge of the `damhead_service` crossing) looking north toward `(6763.0, 36.3, -5442.0)` — verifies kiosk placement clear east of the `2.0 m` path mouth, post grounding on the sloped verge (`~34.9 m`), `+Z` front readability, and clean blank `sign_panel` proportions before trail map artwork is applied.

### D. Remaining unconnected fittings (26 more items — 0 runtime refs, all `MODEL_HOLES: PASS`)
- **Trailhead & P1 lot companions (`branches_ramp_flank.tscn` / `branches_garage.gd`, 6 items):** `kit_trail_milepost`, `kit_lot_bollard` (`Bollard` + hinged `Gate` at the crushed-stone path mouth), `kit_water_edge_rail` (at the `(6767.7, -5580)` bank arrival), `kit_bike_rack`, `kit_waste_station`, `kit_ev_charger`.
- **Branches sign parts (`mods/base/blocks/branches_w1.tscn:197-199`, `branches_signage.gd`, item 577, 2 items):** `SouthExit` and `AptPlaque` exist inside `mods/base/models/branches_signs.glb` but are not yet listed in `branches_w1.tscn`'s `places` array (`NOW.md:295`: places unsettled).
- **Station level public floor (`y = 34 m`, 7 items, awaiting blank-panel text approval & placement):** `kit_branches_ticket_desk`, `kit_branches_cafe_counter`, `kit_branches_gift_shelves`, `kit_branches_bike_rack_rental`, `kit_branches_lockers`, `kit_branches_exhibit_case`, `kit_branches_housing_desk`.
- **Residential garden & roof forest (11 items, awaiting placement):** `kit_raised_bed`, `kit_seed_cabinet`, `kit_porch_rocker`, `kit_compost_bins`; `kit_boardwalk`, `kit_pond_weir`, `kit_forestry_shed`, `kit_sketch_boulder`, `kit_wind_chime_post`, `kit_mast_beacon`, `kit_jack_pine`.

