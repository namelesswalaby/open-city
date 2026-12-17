# Visual Planning Study · `study-kit_town_limit_sign`

## Verified site & source
- **Reserve row**: `study-kit_town_limit_sign` (`staging/gemini/reserve.csv`)
- **Question**: *Mark the first point the correct turn is legible and identify any obstruction*
- **Verified cell & block**: `(-58, 79)` -> `base:oxgate_edge_e5` (`turn = 0` in `mods/base/maps/region.json`)
- **Named instance & transform**: `Buildings/TownLimit` in `mods/base/blocks/oxgate_edge_e5.tscn` — `Transform3D(0.0, 0, 1.0, 0, 1, 0, -1.0, 0, 0.0, 44.0, 0, 38.0)` (rotated `+90°` so the `+Z` face points directly East `+X` toward incoming westbound drivers approaching Oxgate, positioned `6.0 m` inside the east block edge and `12.0 m` north of the south highway boundary, `57 m` east of the drive-in `Gate` at `-13.2, 44.0`)
- **Source & GLB**: `art/kit_town_limit_sign.py` (git blob `9cbfead02c10e589b37d9bd6e21f7b00d8f8786e`) -> `mods/base/models/kit_town_limit_sign.glb` (`19,560` bytes, `276` tris = `252` seen across `10` surfaces + `24` `solid-colonly`, bbox `2.44 × 0.23 × 3.10 m`)
- **Reuse & script references**: **`4` live instances** across Oxgate's four cardinal edge approaches (`oxgate_edge_e5` plus N/S/W road entrances). Zero `.gd` script overrides (`tools/make_oxgate_edge.py` places all four).
- **Proof & drawing**: [study-kit_town_limit_sign_current.jpg](study-kit_town_limit_sign_current.jpg) (Blender 5.3.0 EEVEE: `14 m` driver-height `1.25 m` approach + close-up `1.65 m` eye view showing green `sign_panel`, 4 club discs, championship board, and concrete post shoes), [study-kit_town_limit_sign_drawing.svg](study-kit_town_limit_sign_drawing.svg)

## Answer to the row's question
On `oxgate_edge_e5`, `scatter` is explicitly empty (`[]`), leaving **zero trees, poles, or berms obstructing** `TownLimit` (`44.0, 38.0`). Its blank municipal green `sign_panel` (`2.30 × 0.94 m`, mounted high at `y = 2.04..2.98 m` well above roadside weeds and vehicle hoods) and four bright civic-club discs (`y = 1.56 m`) become clearly legible to a westbound driver (`h = 1.25 m`) at **`45–55 m` east** of the sign — giving `~100 m` of clear sightline ahead of the drive-in `Gate` turn-in at `x = -13.2` (`57 m` west of the sign).

## Verdict: **KEEP** (one thing worth keeping as-is)
Keep `kit_town_limit_sign` untouched across all `4` road approaches:
- Crisp `276`-triangle silhouette, clean stepped depth (`z = +0.07` backing, `+0.11` `sign_panel` — zero z-fighting), collider restricted strictly to the two grounded steel posts (`x = ±1.00 m`, `1.90 m` clear between posts), flush concrete base shoes at `y = 0.00`, and zero real-world organisation emblems.

## Matching in-game Godot check
- At `(-58, 79)` (`oxgate_edge_e5`), drive west along the east approach road at `1.25 m` camera height at noon and rain-21 to verify the rendered town-name texture on `sign_panel` is crisp by `45 m` out and confirm zero terrain lip under the concrete post shoes (`y = 0.00`).

## Missing evidence
- No live Godot 4.7.2 runtime capture (noon / rain-21 with painted town-name text on `sign_panel`) or frame GPU ms (no `.godot/` import cache in this staging worktree; live files remain untouched).
