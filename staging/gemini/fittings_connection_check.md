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
