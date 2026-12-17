# Visual Planning Study · `study-kit_mobile_home`

## Verified site & source
- **Reserve row**: `study-kit_mobile_home` (`staging/gemini/reserve.csv`)
- **Question**: *Trace the address from the street to the threshold and identify the first sign of habitation*
- **Verified cell & block**: `(-59, 81)` -> `base:oxgate_edge_e6` (`turn = 0` in `mods/base/maps/region.json`)
- **Named instance & transform**: `Buildings/HomeA` in `mods/base/blocks/oxgate_edge_e6.tscn` — `Transform3D(0.98481, 0, 0.17365, 0, 1, 0, -0.17365, 0, 0.98481, 33.5, 0, -22.0)` (rotated `+10°` along the east side of the `6.0 m` gravel trailer-court loop `LoopEast` / `LoopNorth`, side entry door facing South `+Z`)
- **Source & GLB**: `art/kit_mobile_home.py` (git blob `5792e6c173147fccae38305774cba5383af407b0`) -> `mods/base/models/kit_mobile_home.glb` (`120,852` bytes, `2,016` tris = `1,608` seen across `17` surfaces + `408` `solid-colonly`, bbox `21.36 × 6.36 × 4.15 m`)
- **Reuse & script references**: **`14` live instances** across `4` Oxgate Edge trailer-court blocks (`oxgate_edge_e6` 7×, `e7` 4×, `w1` 2×, `w2` 1×). Zero `.gd` script overrides (`tools/make_oxgate_edge.py` places and game-paints `siding`/`siding_line`/`roof`/`trim`/`door`).
- **Proof & drawing**: [study-kit_mobile_home_current.jpg](study-kit_mobile_home_current.jpg) (Blender 5.3.0 EEVEE: trailer-court approach `h=1.25 m` + close-up `h=1.65 m` on the wood steps, landing, steel awning posts, and open doorway), [study-kit_mobile_home_drawing.svg](study-kit_mobile_home_drawing.svg)

## Answer to the row's question
Approaching `HomeA` off the `6.0 m` gravel `LoopEast` road, the **first unmistakable signs of habitation** read from `20+ m` away: the horizontal 500-gallon white propane tank on concrete saddles beside the steel hitch tongue at the West end, louvered window shutters in `trim`, the rear bedroom window A/C unit (`-7.20, -2.15`), and the treated-wood entry landing under its corrugated metal patio awning (`z = +2.15..+3.70`). Visitors climb **4 uniform treated-wood steps** (`4 × 0.16 m` risers, `0.28 m` treads, `1.26 m` wide) rising from east to west (`x = +0.72 -> -0.40`) onto the `2.40 × 1.40 m` raised deck (`FLOOR_Y = 0.64 m`, guarded by railings on West and South, `2.34 m` headroom under the awning) and enter through the open `1.02 × 2.10 m` side doorway at `DOOR_X = -1.60` (`0.94 m` clear leaf-to-jamb) into the furnished kitchenette and living room.

## Demonstrated problem (staged for later — do not edit live yet)
Visual inspection of `study-kit_mobile_home_current.jpg` (right) and `art/kit_mobile_home.py` (lines 98–99, 146–147) reveals **two unambiguous geometry defects** affecting all **`14` live instances**:
1. **Both steel awning posts float `64 cm` in mid-air outside the wood deck**: Lines 146–147 place the two steel awning posts at `ax = DOOR_X - 1.28 = -2.88` and `DOOR_X + 1.88 = +0.28` (`z = +3.58`), stopping their bottoms at `FLOOR_Y = 0.64 m`. Because the wood landing only spans `x = -2.80..-0.40` (`z = +2.15..+3.55`), the left post hangs `8 cm` west of the deck in empty air (`0.64 m` above ground) and the right post hangs in empty air `10 cm` south of Step 3 (`y = 0.64 m` above grade). Extending both posts down to `y = -0.10 m` (or landing them squarely on the deck corners at `x = -2.72` and `-0.48, z = +3.50`) fixes both cleanly with zero added triangles.
2. **Two unbroken horizontal `siding_line` belt bars cut straight across the open doorway**: Lines 98–99 draw continuous `20.04 m` horizontal boxes at `y = 1.06 m` and `y = 2.49 m` across the South face without splitting around `DOOR_X = -1.60` (`wall_pieces()`), leaving two `8 cm` tall bars floating visually across the open entrance (at waist height and head height).

## Matching in-game Godot check
- At `(-59, 81)` (`oxgate_edge_e6`), walk off `LoopEast` to `HomeA` (`33.5, -22.0`) at `1.65 m` eye height at noon and rain-21: inspect both steel awning post bottoms (`x = -2.88` and `+0.28`), look across the open `DOOR_X = -1.60` doorway for the two unbroken `siding_line` strips, and climb the 4 east steps to confirm smooth step traversal.

## Missing evidence
- No live Godot 4.7.2 runtime capture (noon / rain-21 with game-painted trailer palettes), frame GPU ms, or interactive player collision walk-through (no `.godot/` import cache in this staging worktree; live files remain untouched).
