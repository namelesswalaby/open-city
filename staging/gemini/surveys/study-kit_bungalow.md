# Visual Planning Study · `study-kit_bungalow`

## Verified site & source
- **Reserve row**: `study-kit_bungalow` (`staging/gemini/reserve.csv`)
- **Question**: *Trace the address from the street to the threshold and identify the first sign of habitation*
- **Verified cell & block**: `(-59, 79)` -> `base:oxgate_edge_e4` (`turn = 0` in `mods/base/maps/region.json`)
- **Named instance & transform**: `Buildings/Bungalow` in `mods/base/blocks/oxgate_edge_e4.tscn` — `Transform3D(0.99619, 0, -0.08716, 0, 1, 0, 0.08716, 0, 0.99619, 28.0, 0, 16.0)` (rotated `-5°` facing South toward the east edge road, flanked on its west side by the `3.5 × 21.0 m` gravel `Drive` at `x = +21.0, z = +35.5` and sharing the block with `Diner` on the west half)
- **Source & GLB**: `art/kit_bungalow.py` (git blob `cfb2a6b56bcd795f9f3f778213c204d26c36c897`) -> `mods/base/models/kit_bungalow.glb` (`249,236` bytes, `4,428` tris = `3,468` seen across `12` surfaces + `960` `solid-colonly`, bbox `10.08 × 14.78 × 8.18 m`)
- **Reuse & script references**: **`5` live instances** across `4` Oxgate Edge blocks (`oxgate_edge_e4` 1×, `w3` 2×, `w5` 1×, `w6` 1×). Zero `.gd` script overrides (`tools/make_oxgate_edge.py` places and game-paints `siding`/`siding_line`/`roof`/`trim`).
- **Proof & drawing**: [study-kit_bungalow_current.jpg](study-kit_bungalow_current.jpg) (Blender 5.3.0 EEVEE: road approach `h=1.25 m` + `1.65 m` eye view at the brick steps, tapered columns, and recessed porch threshold), [study-kit_bungalow_drawing.svg](study-kit_bungalow_drawing.svg)

## Answer to the row's question
Approaching `Bungalow` off the east edge road via the `3.5 m` gravel `Drive`, visitors ascend **4 wide concrete steps** (`1.92 m` wide, `4 × 16.3 cm` rise to `FLOOR_Y = 0.65 m`, `0.34 m` treads) flanked by solid limestone-capped red-brick cheek walls (`0.75 m` high), pass between the tapered cream Craftsman columns (`1.44 m` clear between the `0.52 m` brick piers at `x = +0.72` and `+2.68`) onto the deep **`2.50 m` full-width recessed porch** (`z = +5.60..+3.10`), and step through the open **`1.12 × 2.20 m`** front doorway (`x = +1.70`) straight into the oak-floored living room and through a `2.60 × 2.30 m` cased arch to the rear kitchen stoop (`+1.90, -5.60`). Along the road approach, the **first signs of habitation** are the bold exterior tapered brick fireplace chimney on the west gable, the triple-window Craftsman shed dormer above, and — uniquely among the small kit houses — the **interior red-brick fireplace hearth and timber mantel clearly visible through the triple living-room window** from the porch steps.

## Demonstrated problem (staged for later — do not edit live yet)
Inspecting `study-kit_bungalow_current.jpg` (right) and `art/kit_bungalow.py` (lines 28–42, 108–122) reveals two clean gaps across all **`5` live instances**:
1. **No `door` material role and zero swung-in door leaves**: Unlike `kit_farmhouse`, `kit_gable_cottage`, and `kit_shotgun_house`, `kit_bungalow` omits both the game-paintable `door` role and swung-in front/rear door leaves completely — both `1.12 × 2.20 m` front and `1.05 × 2.15 m` rear doorways read as empty cut holes rather than open front/back doors.
2. **No porch ceiling lantern/sconce or mailbox/address plaque**: The deep `2.50 m` sheltered Craftsman porch drops into shadow under its `3.12 m` header with no `lamp_warm` porch light or house-number/mailbox cue.

## Matching in-game Godot check
- At `(-59, 79)` (`oxgate_edge_e4`), walk north off `Drive` (`21.0, 35.5`) up the 4 concrete front steps onto the recessed Craftsman porch at noon and rain-21 to verify hearth sightline through the triple window, porch shadow depth at rain-21, and smooth traversal out the rear kitchen stoop (`+1.90, -5.60`).

## Missing evidence
- No live Godot 4.7.2 runtime capture (noon / rain-21 with game-painted siding palettes), frame GPU ms, or interactive player collision walk-through (no `.godot/` import cache in this staging worktree; live files remain untouched).
