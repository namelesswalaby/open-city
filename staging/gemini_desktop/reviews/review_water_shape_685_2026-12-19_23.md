# Antagonistic Review — Round 23 (Kind 2: Pre-Build Design Audit of `NOW.md:329` Item `685` — *"Water as a shape, before the reservoir is redrawn"*)

*Rule 6 Execution Notice: Godot was **not** run during this review (`GEMINI.md` forbids launching Godot from Gemini sessions). Every claim below is `[READ]` directly from live code and data at `main` (`a86c8db96f40a20146e1e93e5bab609ff630b059`), `[MODELED]` with explicit geometry and arithmetic, or tagged `[UNCHECKED]` where runtime or GPU verification is required.*

## Single Review Question

Before writing and implementing `NOW.md:329` item `685` (`[opus medium]`, *"Water as a shape, before the reservoir is redrawn"*, feeding item `686`'s `DAMHEAD_LAKE` redraw), what breaks in the proposed reader list, south-dam geometry, multi-arm mesh triangulation, and `water_at` / `water_over` queries if lakes move from `100 m` cell lists (`waters[n].cells`) to centerline-and-width arms?

## Summary Verdict

Four pre-build design defects (`1` P0, `3` P1; `4` `shown`, `0` `guess`), none yet documented in `NOW.md:329-331`:

1. **`R23-1` (P0, `shown`) — `DAMHEAD_LAKE`'s `320 m`-wide south arm (`[6400, -5500]`) overruns the pinned `z = -5470` dam wall by `36.2 m` (flat butt cap) to `130.0 m` (round cap) into mid-air at `y = 30.0 m`, breaks `city.gd:_outlet_sheet` (`100 x 100 m` cell hole contract), and opens `2.0 m` (`STEP`) shoreline air gaps unless the sheet mesh carries an explicit bank-tuck margin clipped at the dam line.**
2. **`R23-2` (P1, `shown`) — `NOW.md:329` lists only `7` water readers and omits `13` additional runtime and Python CI readers (`city_shape.gd`, `city.gd:410` `water_over`, `ads.gd`, `map_view.gd`, `main.gd` `--autotest`, `baked.gd:381` `water_of`, and `6` Python `tools/check_*.py` gates that hard-crash with `KeyError: 'cells'` or break Stanehollow's `"The Sump"`).**
3. **`R23-3` (P1, `shown`) — All `5` side coves of `DAMHEAD_LAKE` start on centerline vertices of the `320 m`-wide main arm (`160 m` inside its half-width); per-arm translucent quad strips overlap at identical `y = 30.00` / `29.99`, causing double-alpha dark wedges and Z-fighting unless arms are 2D-unioned and outlet-clipped before triangulation.**
4. **`R23-4` (P1, `shown`) — Keeping cell-quantized `_water_of[Vector2i]` for `water_at` / `water_over` floods dry hillsides, side ravines, and the downstream dam toe (`z in [-5470, -5450]`) inside any `100 m` square touched by an arm whenever `height(x, z) < 30.0 m`.**

## Detailed Findings

### `R23-1` (P0, `shown`) — South Dam Overhang (`+36.2 m` to `+130.0 m`), `_outlet_sheet` Cell-Hole Mismatch, and `2.0 m` Shoreline Mesh Gaps

- **Evidence:**
  - `[READ tools/make_town_plan.py:28-30]` `DAMHEAD_LAKE[0]` begins at `[6400, -5500]` going to `[6300, -5720]` with width `"w": 320` (half-width `r = 160.0 m`).
  - `[READ NOW.md:331]` Item `686` pins the south dam and its earthworks (`damhead_outlet`, `damhead_rowing_bank`, `x = 6250..6550` at `z = -5470`), the boathouse at `(65, -55)`, and the shore to The Branches' upper reservoir walk (`(6205, -5458)` to `(6296, -5464)`).
  - `[MODELED]` From `[6400, -5500]` (`30.0 m` north of `z = -5470`) with `r = 160.0 m`:
    - A semicircular capsule cap reaches `z = -5500 + 160 = -5340.0` (`130.0 m` **south past the dam wall**, suspending a `30.0 m`-high water shelf in open air over the lower river gorge).
    - Even a flat butt cap perpendicular to segment `(6400, -5500)` to `(6300, -5720)` (`delta = (-100, -220)`, length `241.66 m`, unit left normal `(-0.910366, +0.413803)`) places its southwest corner at `(6400, -5500) + 160 * (-0.910366, +0.413803) = (6254.34, -5433.79)` — still **`36.21 m` south past the `z = -5470` dam crest** — while placing its southeast corner at `(6545.66, -5566.21)` (`96.21 m` north of the dam, leaving the east dam bank and `(65, -55)` boathouse dry).
  - `[READ core/city.gd:3020-3026, 3052-3068]` Today `city.gd` skips emitting the `100 x 100 m` quad for `outlet.get("cell")` and calls `outlet.call("sheet", verts, half)` (`half = 50.0 m`, `damhead_outlet.tscn`) to stitch the intake opening cleanly into that exact `100 x 100 m` square. An arm-extruded mesh has no `100 x 100 m` cell grid, so without clipping the `outlet.cell` `Rect2` out of the lake polygon first, `Water2` draws a solid sheet straight over the `damhead_outlet` intake shaft.
  - `[READ core/square.gd:48]` & `[READ tools/check_ways.py:1163]` Ground triangles step every `STEP = 2.0 m` and open-country terrain adds up to `+-2.5 m` of `roll`. `[MODELED]` If the lake mesh terminates at exact shoreline half-width `r` where `height == 30.0 m`, diagonal `2.0 m` ground chords and negative `roll` pockets dip below `30.0 m` just outside `r`, exposing sky/seabed slits along the bank; the rendered water polygon must extend a `bank_tuck` skirt (`6.0–8.0 m`) past the `30.0 m` cut contour everywhere **except** pinned dam/headwall clip edges (`clip_poly`), where surrounding terrain drops below `30.0 m`.
- **Required Design Specification (`docs/` for Item `685`):**
  1. Support an explicit `clip_poly` (or pinned south basin polygon) on a `waters` record so the south shore meets `z = -5470`, `(65, -55)` boathouse, and `(6205, -5458)..(6296, -5464)` cleanly while the winding `arms` drive the valley north of the pinned basin.
  2. Define two offsets per arm: `shore_half = w * 0.5` (where the terrain cut reaches `level`, suppressing `roll` within `shore_half + face + 4.0 m`) and `sheet_half = w * 0.5 + skirt` (`skirt = 6.0 m`, clipped by `clip_poly` so water never pokes through the downstream dam face), then subtract `outlet.cell`'s `100 x 100 m` `Rect2` before calling `_outlet_sheet`.

### `R23-2` (P1, `shown`) — Thirteen Unlisted Runtime and Python CI Readers Beyond the Seven Named in `NOW.md:329`

- **Evidence:**
  `NOW.md:329` names `7` readers (`core/city.gd:3016`, `core/city.gd:451` `water_depth_at`, `core/buoyancy.gd`, `core/held_water.gd`, `core/earthworks.gd`, `core/square.gd`, `core/baked.gd` `MAP_PLACES`). Repo-wide search shows `13` additional callers that read `waters`, `w["cells"]`, `_water_of`, or `water_of`:
  1. `[READ core/city_shape.gd:24, 43-48]` Populates `_water_of[Vector2i(int(c[0]), int(c[1]))] = level` from `w.get("cells", [])`.
  2. `[READ core/city.gd:408-421]` `water_over(p)` reads `_water_of` directly at `:410` instead of calling `water_at(p.x, p.z)`. Since `water_depth_at(p)` (`:451-453`) calls `water_over(p)`, updating `square.gd:140` `water_at` alone leaves swimming (`player.gd:978`), drowning (`combat.gd:663`), car flooding, and wading footsteps (`footsteps.gd:130`) reading `0.0 m` sea level across the `30 m` reservoir.
  3. `[READ core/ads.gd:432]` Roadside billboard placement tests `city._water_of.has(cell)` to stay out of high-water lakes.
  4. `[READ core/map_view.gd:327]` Map water rasterization tests `city.height(x, z) <= city.water_at(x, z)` across the map grid.
  5. `[READ core/main.gd:3947, 4836-4837]` `--autotest` reads `city.waters[0]` cell counts (`hw_cells.size()`, `hw_mid`, `hw_low_rim`).
  6. `[READ core/square.gd:146-147, 163]` `water_of(k)` feeds open-country `"water"` scatter bands.
  7. `[READ core/baked.gd:381]` `inputs_of(city, k)` stamps each baked square with `[q, city.water_of(q)]` across its `5 x 5` neighborhood (`MAP_PLACES` at `:61` merely excludes `"waters"` from `world_part`; `inputs_of` at `:381` is what actually invalidates touched baked squares when a lake shore moves).
  8. `[READ tools/check_lines.py:182]` `held = {(c[0], c[1]): w["level"] for w in m.get("waters", []) for c in w["cells"]}` — hard `KeyError: 'cells'` if `"cells"` is omitted.
  9. `[READ tools/check_ways.py:385, 388, 626, 1167]` Four direct `w["cells"]` comprehensions (river headwater check, bridge clearances `B1..B4`) — hard `KeyError: 'cells'`.
  10. `[READ tools/check_earth.py:210, 217, 399]` Reads and mutates `waters` `"cells"` entries.
  11. `[READ tools/check_quarry_ground.py:258]` Stanehollow's `"The Sump"` (`G4`) validates `w["cells"]` on `"The Sump"` — proving `"waters"` must support **both** `"cells"` and `"arms"` rather than breaking existing cell-defined pools.
  12. `[READ tools/check_scatter.py:128]` Iterates `w.get("cells", [])`.
  13. `[READ tools/make_town_plan.py:7-8]` `EXISTING` layer renders `region.json` `"waters"` `"cells"`.
- **Required Design Specification:**
  Include all `20` readers (`7` listed + `13` above) in the item `685` design doc, retain `"cells"` alongside `"arms"` (and derive touched cells + exact polygon membership in a shared Python/GDScript helper) so `"The Sump"` and all `check_*.py` scripts stay strict, and hash local clipped arm segments inside `Baked.inputs_of(city, k)` (`core/baked.gd:381`).

### `R23-3` (P1, `shown`) — Multi-Arm Junction Overlap Double-Alpha and Inside-Bend Foldover in `Water2` Sheet Mesh

- **Evidence:**
  - `[READ tools/make_town_plan.py:29-35]` Every secondary arm of `DAMHEAD_LAKE` starts on an interior vertex of arm `0` (`[6300, -5720]`, `[6420, -5940]`, `[7080, -5960]`, `[7540, -6240]`, `[6760, -6060]`), so the first `160 m` of each side arm overlaps arm `0`'s `320 m` corridor. Arm `0` also turns sharply with `r = 160 m` over `241.7 m` and `335.3 m` segments, folding naive offset quads across the inside miter.
  - `[READ core/city.gd:3031-3047]` `Water2` builds both top (`y = level`, `Vector3.UP`) and swimmer-underside (`y = level - 0.01`, `Vector3.DOWN`) triangles in one translucent `Look.mat(..., water_look)` `ArrayMesh`. `[MODELED]` Independent per-arm triangle strips draw two to three coplanar alpha layers at `y = 30.00` and `y = 29.99` over every cove mouth and concave bend, producing dark double-composited wedges and depth-buffer shimmer.
- **Required Design Specification:**
  Build each arm segment as a 2D capsule polygon (`Geometry2D.offset_polyline` with `JOIN_ROUND`, `END_ROUND`, clipped by `clip_poly`), union all arms of water `n` via `Geometry2D.merge_polygons`, clip out `outlet.cell` via `Geometry2D.clip_polygons`, and triangulate the resulting disjoint simple polygons once (`Geometry2D.triangulate_polygon`, plus hole-bridging if an island ring arises) at `y = level` and reversed at `y = level - 0.01`.

### `R23-4` (P1, `shown`) — Cell-Rounded `_water_of` Floods Dry Downstream Valleys and Side Ravines Below `30.0 m`

- **Evidence:**
  - `[READ core/city.gd:408-420]` & `[READ core/square.gd:140-142]` Both `water_over(p)` and `water_at(x, z)` look up `_water_of.get(Vector2i(roundi(x / cell_size), roundi(z / cell_size)), water_level)`, and `water_over(p)` declares any point `p` with `p.y < base` and `height(p.x, p.z) < base` to be **underwater** (`return base`).
  - `[MODELED]` Along a diagonal `110–320 m`-wide valley lake at `base = 30.0 m`, dozens of `100 x 100 m` squares straddle the shoreline or the `z = -5470` dam crest (for example cell `(64, -55)` spans `z = -5550..-5450`, including `20 m` of downstream dam toe south of `z = -5470` where ground drops well below `30.0 m`). Any cell-level `_water_of` entry on a straddling square submerges dry land outside the lake bank in `30.0 m` phantom water whenever `height(x, z) < 30.0 m`.
- **Required Design Specification:**
  Replace `float` `_water_of[Vector2i]` with a cell-bucketed spatial index `_water_shapes_in` `# [NEW]` mapping each `100 m` `Vector2i` square touched by a lake's polygon to that lake's `{level, polys, holes}`, and have a single helper `city._map_water_at(x: float, z: float) -> float` `# [NEW]` (called by both `water_at` and `water_over`) return `30.0` only when `Vector2(x, z)` lies inside the exact 2D lake polygon (or legacy `"cells"` `Rect2`).

## What Was Not Checked

- `[UNCHECKED]` Visual sightlines from The Branches tower and Damhead promenade `(75, -60)` once `DAMHEAD_LAKE` is cut into `country_north_east` (item `686` post-design build step; `Godot` not run per Rule 6).
