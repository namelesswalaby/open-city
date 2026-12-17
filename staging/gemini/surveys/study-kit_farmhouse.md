# Study: `kit_farmhouse` — Farmhouse on Oxgate's north edge (`oxgate_edge_n4`)

- **Reserve key:** `study-kit_farmhouse` (`staging/gemini/reserve.csv` row 20)
- **Site verified in `mods/base/maps/region.json`:** cell `(-63, 75)` → `base:oxgate_edge_n4` (`turn = 0`)
- **Block & placement:** `mods/base/blocks/oxgate_edge_n4.tscn` · node `Buildings/Farmhouse` · `Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, -18.0, 0, 12.0)` (front porch faces due South `+Z`, no rotation)
- **Source blob:** `df662a2d6c1127f55215dc6b29a86c6907a04a6f` (`art/kit_farmhouse.py`)
- **Built asset:** `mods/base/models/kit_farmhouse.glb` (`480,984 B`, `8,688` tris: `kit_farmhouse` `7,272` tris / 15 surfaces, `solid-colonly` `1,416` tris / 1 surface; bbox `10.94 × 14.57 × 11.15 m`)
- **Reuse:** `3` live instances across `mods/base/blocks/` (`oxgate_edge_n4.tscn`, `oxgate_edge_s4.tscn`, `oxgate_edge_w8.tscn`); `0` runtime `.gd` references; `1` layout generator reference (`tools/make_oxgate_edge.py:74`).
- **Status / verdict:** `keep`
- **Proof & drawing:** [study-kit_farmhouse_current.jpg](study-kit_farmhouse_current.jpg) · [study-kit_farmhouse_drawing.svg](study-kit_farmhouse_drawing.svg)

## Question

> Trace the address from the street to the threshold and identify the first sign of habitation.

## Measured findings

1. **Street-to-threshold trace on `oxgate_edge_n4`:**
   - The cell carries no street mesh (`roads: false, pavement_ring: false, land_ground: true`); entry is from the south edge via a `3.50 × 28.0 m` gravel `Drive` strip (`x = -7.75 .. -4.25 m`, `z = +16.0 .. +44.0 m`), passing `12.0 m` east of the farmhouse centreline (`x = -18.0, z = +12.0`) toward the detached `Shed` at `(2.0, 0, -6.0)`. Both tree scatters (`x = +10..+44` orchard east and `x = -44..-28` windbreak west) keep the south lawn and driveway sightlines completely open.
   - Turning west across the front yard brings a pedestrian to the central `2.20 m`-wide front stair (`z = +7.01 .. +6.20` local, three `0.15 m` risers × `0.32 m` treads up to `FLOOR_Y = 0.45 m`), framed between two collared porch posts (`x = ±1.15`, `2.14 m` clear between `0.16 m` shafts / `2.06 m` between `0.24 m` base collars) under a `2.37 m`-clear porch beam (`POST_TOP = 2.82 m`, standing-seam roof soffit `2.86 m`).
   - Across the `2.40 m`-deep porch deck (`z = +6.20 .. +3.80`), the central front doorway (`1.15 × 2.25 m`) has full trim casing and an inward-swung green `door` leaf (`0.06 × 2.21 × 1.04 m` parked at `x = +0.535`), leaving **`1.07 m` clear walk-in width × `2.25 m` height** into the oak-floored front hall. A straight walkable route continues through the `2.20 × 2.35 m` plaster partition arch (`x = -1.40`) or east through the `1.10 × 2.20 m` kitchen doorway into the `4.40 × 2.60 m` rear mudroom ell and out the `1.05 × 2.15 m` back door down 3 rear steps.

2. **First sign of habitation:**
   - **From the south approach / gravel drive (`15–30 m`):** the tall brick ridge chimney (`+10.65 m`), symmetrical forest-green louvered shutters, full-width standing-seam front porch with spindle balustrade, and open front doorway immediately mark an occupied homestead rather than an outbuilding or barn.
   - **Approaching the front steps (`0–8 m`):** the swung-in green `door` leaf (role `door`) and, seen through both the open doorway and the front-left parlour window (`x = -3.05`, sill `+1.23 m`, head `+2.75 m`), the west-wall red-brick fireplace hearth (`0.50 × 2.70 × 1.70 m`) with dark firebox and timber mantel give an unmistakable domestic interior cue right from the yard.

3. **Ground contact & geometry check:**
   - Main brick foundation extends `-0.50 m` below grade (`y = -0.50 .. +0.45 m`), rear ell foundation `-0.50 m`, and front porch brick skirt `-0.30 m`, so sloped edge lots never show floating corners.
   - All five game-painted roles (`siding`, `siding_line`, `roof`, `trim`, `door`) are present; clapboard shadow lines break cleanly at every window and doorway via `wall_pieces` (`art/kit_farmhouse.py:148-162`).
   - Visual inspection of [study-kit_farmhouse_current.jpg](study-kit_farmhouse_current.jpg) confirms clean roof overhangs, collared posts, crisp green shutters, grounded steps, and zero floating parts or z-fighting.

## One thing worth keeping

Keep the whole current `kit_farmhouse` mesh and material-role split unchanged: it already combines a buried `-0.50 m` brick skirt, cleanly broken clapboard courses, collared porch posts with `2.14 m` step clearance, an open inward-swung `door` leaf (`1.07 m` clear), and a street-visible interior brick hearth. (On `oxgate_edge_n4`, any future lot polish such as a roadside mailbox or front stepping path belongs to block layout rather than modifying the kit.)

## Matching in-game Godot check (when live verification runs)

1. Load cell `(-63, 75)` (`oxgate_edge_n4`) at noon and rain-21, walk from the gravel `Drive` (`x = -6, z = +30`) onto the porch (`-18, 0.45, +17.5`), through the front doorway (`-18, 0.45, +15.8`), and out the rear mudroom ell door (`-15.4, 0.45, +5.6`) to confirm smooth 3-step collider climbing and zero floor-height snags.
2. Verify game recolouring on all three live placements (`oxgate_edge_n4`, `oxgate_edge_s4`, `oxgate_edge_w8`) swaps `siding`/`siding_line`/`roof`/`trim`/`door` cleanly while keeping `brick`, `shutter`, and `roof_metal` coherent.

## Missing evidence

- No live Godot 4.7.2 runtime screenshots (noon or rain-21), GPU frame-time measurements, or interactive walk-through check (staging worktree has no `.godot/` import cache; current proof is a Blender 5.3.0 EEVEE render of `mods/base/models/kit_farmhouse.glb`).
- No surrounding `oxgate_edge_n4` terrain slope, gravel `Drive` paint, `Shed`, or oak/poplar scatter rendered in the isolated Blender proof.
