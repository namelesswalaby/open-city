# Reserve Survey — `study-washing_line`

- **Work key**: `study-washing_line` (Reserve index row 42)
- **Live anchor verified**: cell `70,54` · block `base:stone_row` (`region.json` turn `2`) · scene [`mods/base/blocks/stone_row.tscn`](../../mods/base/blocks/stone_row.tscn) · node `Washing1` (`transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, -31.0, 0, -23.0)`)
- **Model & source**: `mods/base/models/washing_line.glb` · [`art/stone_row.py`](../../art/stone_row.py) · git blob `b7535482652b23f5adfa14daeb88f4e0ad84524e`
- **Mesh footprint**: `15,676 B` · `204` triangles (`washing_line` `180` tris / 6 materials + `solid-colonly` `24` tris) · bounds `5.10 × 0.60 × 2.20 m`
- **Reuse & references**: `6` live instances in `mods/base/blocks/stone_row.tscn` (alternating back yards); built by `tools/make_stone_row.py:138`; zero GDScript node-name references.
- **Proofs**: [current view](study-washing_line_current.jpg) · [measured drawing](study-washing_line_drawing.svg)
- **Verdict**: `keep` (crisp back-yard domestic silhouette, flush post ground contact, non-solid cloth pass-through)

## Direct answer to the Reserve question

> *Compare the road silhouette with the path edge and measure one point of contact with the ground.*

- **Road/lane silhouette vs. path edge**: Seen from the back lane or cottage yard path (`1.65 m` eye height), `washing_line` reads as a light, high-contrast domestic landmark: two dark timber T-posts rising `2.20 m` across a `5.00 m` span, a taut pale rope at `y = 2.00 m`, and five varied rectangular garments (two cream sheets dropping to `y = 0.90 m` and `1.00 m`, blue & red shirts to `1.30 m`, yellow towel to `1.45 m`) pegged cleanly to the line. Because only the two end posts carry collision (`solid-colonly` = `24` tris), a walker crossing the yard path can brush right under/past the hanging sheets without hitting an invisible wall.
- **Measured ground contact**: Both square timber posts (`0.10 × 2.20 × 0.10 m` at `x = -2.50 m` and `x = +2.50 m`, `z = 0.00 m`) terminate squarely at **`y = 0.00 m`** (`center y = 1.10`, half-height `1.10`), casting crisp anchored ground shadows with zero hover or sink in `study-washing_line_current.jpg`.

## One thing worth keeping

- **Disciplined collision split and legible domestic silhouette (`art/stone_row.py:157-171`)**: Keeping `solid-colonly` strictly on the two `0.10 × 0.10 m` timber posts (`24` tris) while leaving the rope, five garments, and wooden pegs visual-only preserves believable yard navigation and delivers strong colour/scale life at `204` total triangles across all 6 `stone_row` back yards.

## Matching in-game check (Godot)

- Teleport to cell `70,54` (`stone_row`), walk into the back yards past `Washing1` at `(-31.0, 0, -23.0)`, verify both post feet sit flush on the yard flags at `y = 0.00`, and confirm the player collides with the two timber posts while walking smoothly through the hanging sheets.

## Missing evidence

- No live Godot in-engine screenshot of `stone_row` yards was captured in this pass; assessment is based on the headless Blender 5.3.0 EEVEE render of `mods/base/models/washing_line.glb`, `art/stone_row.py`, and `mods/base/blocks/stone_row.tscn`.
