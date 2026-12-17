# Visual Planning Study · `study-kit_corner_tavern`

## Verified site & source
- **Reserve row**: `study-kit_corner_tavern` (`staging/gemini/reserve.csv`)
- **Question**: *Locate the public approach or operating point and measure its tightest clearance at human height*
- **Verified cell & block**: `(-79, 89)` -> `base:oxgate_flats_kiln_1` (`turn = 0` in `mods/base/maps/region.json`)
- **Named instance & transform**: `Buildings/Tavern` in `mods/base/blocks/oxgate_flats_kiln_1.tscn` — `Transform3D(-1, 0, 0, 0, 1, 0, 0, 0, -1, -32.1, 0, -33.0)` (rotated `180°` so the recessed model SE corner alcove faces the NW street intersection of Kiln Street at `(-38.1, -38.0)`)
- **Source & GLB**: `art/kit_corner_tavern.py` (git blob `5c1393dd6962b7c324a62651f3384a20729f212b`) -> `mods/base/models/kit_corner_tavern.glb` (`253,868` bytes, `4,176` tris = `3,384` seen across `18` surfaces + `792` `solid-colonly`, bbox `13.415 × 11.415 × 10.47 m`)
- **Reuse & script references**: **`3` live instances** across Oxgate Flats corner lots (`oxgate_flats_kiln_1` + 2 other Flats blocks). Zero `.gd` script overrides (`tools/make_oxgate_flats.py` places them).
- **Proof & drawing**: [study-kit_corner_tavern_current.jpg](study-kit_corner_tavern_current.jpg) (Blender 5.3.0 EEVEE: corner approach `h=1.25 m` + close-up `h=1.65 m` of the recessed alcove, cast-iron corner column, and `1.35 × 2.35 m` doorway), [study-kit_corner_tavern_drawing.svg](study-kit_corner_tavern_drawing.svg)

## Answer to the row's question
Patrons approach the landmark **recessed SE corner entrance** (`x = +3.70..+6.00, z = +2.70..+5.00`, rotated to face the NW Kiln Street intersection) announced from both street sides by the glowing vertical blade sign (`y = 4.30..6.80 m`) and canvas storefront awnings (lowest valance edge at `y = 2.33 m`, clearing a `1.75 m` pedestrian by `+0.58 m`). Stepping up **`0.16 m`** onto the limestone plinth (`FLOOR_Y = 0.16 m`) around the fluted cast-iron corner column at `(+5.76, +4.76)` (clear passage **`1.84 m`** between the column's `0.22 m` base and either recessed green timber wall), guests enter through the open **`1.35 × 2.35 m`** east-facing doorway (the tightest clearance at human height, `+0.60 m` overhead above `1.75 m`), turning right into the walkable bar room where the L-shaped mahogany bar, brass foot rail, 3 tap towers, and bottle backbar sit cleanly clear of the window booths (`>2.2 m` bar-room circulation).

## Demonstrated problem (staged for later — do not edit live yet)
Visual inspection of `study-kit_corner_tavern_current.jpg` (right) and `art/kit_corner_tavern.py` (line 71) exposes a clear floor-geometry leak across all **`3` live instances**:
1. **Interior oak bar-room floor protrudes outside into the open outdoor corner alcove**: Line 71 builds the interior wood `floor` as one continuous rectangle (`WX - 2*T × WZ - 2*T`), so a `1.96 × 1.96 m` square of brown indoor oak plank flooring pokes straight out through the doorway onto the exterior limestone corner porch (`x = +3.70..+5.66, z = +2.70..+4.66`). Splitting the interior floor into two rectangles clear of the recessed alcove leaves clean outdoor limestone paving around the cast-iron column.
2. **Unbeveled `16 cm` corner step, empty doorway frame, & unlit alcove soffit**: Adding a swung-in tavern `door` leaf and a recessed soffit `lamp_sign`/warm bulb under `y = 3.58 m` would complete the night-time corner invitation.

## Matching in-game Godot check
- At `(-79, 89)` (`oxgate_flats_kiln_1`), approach `Tavern` (`-32.1, -33.0`) from both Kiln Street and the cross street at `1.65 m` eye height at noon and rain-21 to verify the blade sign glow, inspect the exposed brown oak floor inside the outdoor corner alcove, and step up the `16 cm` plinth into the bar room.

## Missing evidence
- No live Godot 4.7.2 runtime capture (noon / rain-21 with blade sign glow), frame GPU ms, or interactive player collision walk-through (no `.godot/` import cache in this staging worktree; live files remain untouched).
