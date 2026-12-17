# Visual Planning Study · `study-kit_shed`

## Verified site & source
- **Reserve row**: `study-kit_shed` (`staging/gemini/reserve.csv`)
- **Question**: *Compare the road silhouette with the path edge and measure one point of contact with the ground*
- **Verified cell & block**: `(-63, 75)` -> `base:oxgate_edge_n4` (`turn = 0` in `mods/base/maps/region.json`)
- **Named instance & transform**: `Buildings/Shed` in `mods/base/blocks/oxgate_edge_n4.tscn` — `Transform3D(0.99756, 0, 0.06976, 0, 1, 0, -0.06976, 0, 0.99756, 2.0, 0, -6.0)` (rotated `4°` on open grass `20 m` NE of `Farmhouse` at `(-18.0, 12.0)` and `22 m` north of gravel `Drive` at `(-6.0, 30.0)`)
- **Source & GLB**: `art/kit_shed.py` (git blob `aedafb1f164fa24890a7dd5419737c07f98c42f0`) -> `mods/base/models/kit_shed.glb` (`87,700` bytes, `1,440` tris = `1,200` seen across `13` surfaces + `240` `solid-colonly`, bbox `3.56 × 4.73 × 3.66 m`)
- **Reuse & script references**: **`104` live instances** across `6` Oxgate Edge blocks (`oxgate_edge_*`) and `21` Flats alley blocks (`oxgate_flats_*`). Zero `.gd` script overrides (`tools/make_oxgate_edge.py` and `tools/make_oxgate_flats.py` place and game-paint `siding`/`siding_line`/`roof`/`trim`/`door`).
- **Proof & drawing**: [study-kit_shed_current.jpg](study-kit_shed_current.jpg) (Blender 5.3.0 EEVEE: 3/4 road/yard silhouette `h=1.25 m` + close-up `h=1.35 m` on swung-open Z-braced doors and mower ramp contact), [study-kit_shed_drawing.svg](study-kit_shed_drawing.svg)

## Answer to the row's question
From the road/yard approach (`h=1.25 m`), `kit_shed` reads immediately as a crisp `3.00 × 3.80 m` (`10 × 12 ft`) Midwest garden shed (`2.18 m` eaves, `3.20 m` front-gable ridge with `0.28 / 0.26 m` overhangs, louvered gable vents, 4-pane east window with planted flower box, and swung-open Z-braced `door` leaves folded cleanly flat outside the `1.36 × 1.94 m` doorway). At the ground contact point (`z = +2.55 m`, toe of the `1.56 × 0.65 m` sloped wooden mower ramp), the ramp rises `0.14 m` (`y = 0.02 -> 0.16 m`, `1:4.6` grade) cleanly into the `FLOOR_Y = 0.16 m` plank deck with its underside embedded **`-0.08 m`** below grade, while the concrete deck-block foundation skirt extends **`-0.30 m`** below grade so all `104` instances seat flush on grass, gravel, or alley aprons without floating.

## Verdict: **KEEP** (one thing worth keeping as-is)
Keep `kit_shed` untouched across all `104` live instances:
- Cleanly broken horizontal siding lines, properly grounded rear shelves (`y = 0.16..1.48 m`), folded-flat doors leaving the full `1.36 × 1.94 m` opening (`+0.19 m` headroom over a `1.75 m` person) unobstructed, embedded `-0.30 m` foundation skirt and `-0.08 m` ramp toe, and crisp `1,440`-triangle budget.

## Matching in-game Godot check
- At `(-63, 75)` (`oxgate_edge_n4`), walk north off `Drive` (`-6.0, 30.0`) past `Farmhouse` to `Shed` (`2.0, -6.0`) at noon and rain-21 to verify the `-0.08 m` buried mower ramp meets the uneven edge lawn cleanly and confirm `1.75 m` player entry clearance under the `1.94 m` door head (`y = 2.10 m`).

## Missing evidence
- No live Godot 4.7.2 runtime capture (noon / rain-21 on terrain/grass), frame GPU ms, or interactive player walk-in check (no `.godot/` import cache in this staging worktree; live files remain untouched).
