# Visual Planning Study · `study-kit_gable_cottage`

## Verified site & source
- **Reserve row**: `study-kit_gable_cottage` (`staging/gemini/reserve.csv`)
- **Question**: *Trace the address from the street to the threshold and identify the first sign of habitation*
- **Verified cell & block**: `(-66, 79)` -> `base:oxgate_edge_w3` (`turn = 0` in `mods/base/maps/region.json`)
- **Named instance & transform**: `Buildings/Cottage` in `mods/base/blocks/oxgate_edge_w3.tscn` — `Transform3D(0.99939, 0, 0.0349, 0, 1, 0, -0.0349, 0, 0.99939, 0.0, 0, 12.0)` (rotated `2°` facing South toward the west edge road, set `16 m` back on open grass with `3.0 × 22.0 m` gravel `DriveMiddle` running past its east flank at `x = +7.0, z = +36.0`)
- **Source & GLB**: `art/kit_gable_cottage.py` (git blob `ef59a3b47addcb704925ce34cedb7c0d39c5f522`) -> `mods/base/models/kit_gable_cottage.glb` (`250,920` bytes, `4,452` tris = `3,612` seen across `13` surfaces + `840` `solid-colonly`, bbox `8.12 × 15.43 × 8.62 m`)
- **Reuse & script references**: **`70` live instances** across `3` Oxgate Edge blocks (`oxgate_edge_w3`, `w5`, `w6`) and `21` Flats blocks (`oxgate_flats_*`). Zero `.gd` script overrides (`tools/make_oxgate_edge.py` and `tools/make_oxgate_flats.py` place and game-paint `siding`/`siding_line`/`roof`/`trim`/`door`).
- **Proof & drawing**: [study-kit_gable_cottage_current.jpg](study-kit_gable_cottage_current.jpg) (Blender 5.3.0 EEVEE: street approach `h=1.25 m` + `1.65 m` eye view at the porch steps and `x = +1.60` doorway), [study-kit_gable_cottage_drawing.svg](study-kit_gable_cottage_drawing.svg)

## Answer to the row's question
Approaching from the south edge road (`oxgate_edge_w3`) or via `DriveMiddle` (`x = +7.0`), visitors cross open lawn (on Flats blocks, a `1.20 m` concrete front walk connects straight to `DOOR_X = +1.60`) to **3 wooden front steps** (`3 × 18.3 cm` rise, `0.32 m` treads, `1.68 m` wide, `0.55 m` total rise to `FLOOR_Y = 0.55 m`). The steps pass between the two inner porch posts (`x = +0.72` and `+2.48`, `1.60 m` clear opening) onto the `3.80 × 1.90 m` gabled porch (`z = +7.10..+5.20`, mini-gable peak `4.19 m` cleanly clearing the `4.26 m` attic window sill above) and through the open **`1.08 × 2.18 m`** front doorway (`1.02 m` clear with the game-painted `door` leaf swung flat inboard) into the parlour and through a `2.00 × 2.25 m` cased arch to the rear kitchen door (`-1.75, -5.20`). As with `kit_shotgun_house`, **the first sign of habitation** is only the painted open `door` leaf visible beneath the porch gable and the red-brick chimney above — the porch itself has no lamp, mailbox, or house number.

## Demonstrated problem (staged for later — do not edit live yet)
Visual inspection of `study-kit_gable_cottage_current.jpg` (right) and `art/kit_gable_cottage.py` (lines 195–202) exposes two clean fixes across all **`70` live instances**:
1. **Unfinished 3rd porch post (`x = +2.48`)**: While posts 1, 2, and 4 (`-0.16, +0.72, +3.36`) each have square trim base plinths (`0.24 × 0.28 m`) and capitals (`0.24 × 0.14 m`), the right step post added at line 202 (`x = +2.48`) omits both base and capital collars and reads visually thinner than its twin across the steps.
2. **Bare porch threshold at dusk/address level**: No porch sconce (`lamp_warm`), no wall mailbox/address plaque, and no handrails along the 3 wooden front steps (`0.55 m` drop).

## Matching in-game Godot check
- At `(-66, 79)` (`oxgate_edge_w3`), approach `Cottage` (`0.0, 12.0`) from the south road and `DriveMiddle` at noon and rain-21, walk up the 3 front steps through the `1.02 m` doorway, and inspect the four porch posts and rear yard steps (`-1.75, -5.20`).

## Missing evidence
- No live Godot 4.7.2 runtime capture (noon / rain-21 with game-painted siding palettes), frame GPU ms, or interactive player collision walk-through (no `.godot/` import cache in this staging worktree; live files remain untouched).
