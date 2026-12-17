# Visual Planning Study · `study-kit_ranch_house`

## Verified site & source
- **Reserve row**: `study-kit_ranch_house` (`staging/gemini/reserve.csv`)
- **Question**: *Trace the address from the street to the threshold and identify the first sign of habitation*
- **Verified cell & block**: `(-59, 78)` -> `base:oxgate_edge_e3` (`turn = 0` in `mods/base/maps/region.json`)
- **Named instance & transform**: `Buildings/RanchNorth` in `mods/base/blocks/oxgate_edge_e3.tscn` — `Transform3D(0.96593, 0, 0.25882, 0, 1, 0, -0.25882, 0, 0.96593, -20.0, 0, -24.0)` (rotated `+15°` on the north side of the half-built cul-de-sac `Stub`, served by the `4.0 × 11.0 m` asphalt `DriveNorth` at `(-14.0, -9.0)` with `YardSale` on the front lawn at `(-26.0, -8.0)`)
- **Source & GLB**: `art/kit_ranch_house.py` (git blob `2add65a55ea166d5e0cb0842084b515a8569f144`) -> `mods/base/models/kit_ranch_house.glb` (`151,140` bytes, `2,544` tris = `1,788` seen across `16` surfaces + `756` `solid-colonly`, bbox `18.40 × 12.68 × 6.34 m`)
- **Reuse & script references**: **`5` live instances** across Oxgate Edge blocks (`oxgate_edge_e3` 2×, plus `e2`, `w2`, `s2` / edge lots). Zero `.gd` script overrides (`tools/make_oxgate_edge.py` places and game-paints `siding`/`siding_line`/`roof`/`trim`).
- **Proof & drawing**: [study-kit_ranch_house_current.jpg](study-kit_ranch_house_current.jpg) (Blender 5.3.0 EEVEE: cul-de-sac approach `h=1.25 m` + `1.65 m` eye view into the recessed L-stoop and open front doorway), [study-kit_ranch_house_drawing.svg](study-kit_ranch_house_drawing.svg)

## Answer to the row's question
Approaching `RanchNorth` off `Stub` up `DriveNorth`, the **first signs of habitation** read strongly from `20 m` away: the built-in buff-brick flower planter with three green shrubs directly beneath the `2.85 m` living-room picture window (`-2.55, +4.42`), slate-teal window shutters, the squat mid-century brick chimney, and the paneled two-car sectional garage door. Stepping off the driveway onto the `1.75 m` wide concrete step (`z = +5.56`, two easy `13 cm` risers up to `FLOOR_Y = 0.26 m`), visitors enter the `4.40 × 1.40 m` recessed L-corner stoop sheltered by a flatter porch roof (`y = 2.68 m`) on a decorative wrought-iron column (`-1.40, +5.25`) and pass through the open `1.12 × 2.15 m` front doorway (`x = +1.10`) straight toward the kitchen peninsula (`+0.85, -2.20`) and out the `1.80 × 2.15 m` rear patio doorway (`-1.30, -4.20`).

## Demonstrated problem (staged for later — do not edit live yet)
Inspecting `study-kit_ranch_house_current.jpg` (right) and `art/kit_ranch_house.py` (lines 28–46, 128–133) exposes three clear finish defects across all **`5` live instances**:
1. **No `door` material role and zero swung-in door leaves**: Both the `1.12 × 2.15 m` front doorway and `1.80 × 2.15 m` rear patio opening are empty frames with no door leaves (and `kit_ranch_house` cannot receive the game painter's `door` accent colour).
2. **Broken lower brick veneer right of the front door**: The buff brick wainscoting stops at `x = +0.48` (left of the doorway) and does not resume between the right door jamb (`+1.66`) and the brick garage return wall (`+2.80`), leaving an awkward pale bare patch right inside the front stoop.
3. **No horizontal siding shadow lines on the siding walls** (`siding_line` is used only on the garage door panels) and **no porch/garage coach light** (`lamp_warm` absent).

## Matching in-game Godot check
- At `(-59, 78)` (`oxgate_edge_e3`), walk up `DriveNorth` (`-14.0, -9.0`) past `YardSale` to `RanchNorth`'s front stoop at noon and rain-21, verify the two `13 cm` concrete steps and wrought-iron column clearance, and walk straight through to the rear concrete patio (`z = -5.50`).

## Missing evidence
- No live Godot 4.7.2 runtime capture (noon / rain-21 with game-painted siding palettes), frame GPU ms, or interactive player collision walk-through (no `.godot/` import cache in this staging worktree; live files remain untouched).
