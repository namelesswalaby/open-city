# Reserve Survey — `study-stone_cottage`

- **Work key**: `study-stone_cottage` (Reserve index row 41)
- **Live anchor verified**: cell `71,54` · block `base:stanehollow_pub` (`region.json` turn `0`) · scene [`mods/base/blocks/stanehollow_pub.tscn`](../../mods/base/blocks/stanehollow_pub.tscn) · node `Cottage1` (`transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, -15.0, 0, 36.0)`)
- **Model & source**: `mods/base/models/stone_cottage.glb` · [`art/stanehollow_pub.py`](../../art/stanehollow_pub.py) · git blob `3bdeb7b7050c88d89e26f5223485cbd05e8b4507`
- **Mesh footprint**: `49,780 B` · `792` triangles (`stone_cottage` `480` tris / 9 materials + `solid-colonly` `312` tris) · bounds `6.40 × 7.15 × 8.67 m`
- **Reuse & references**: `16` live instances across `mods/base/blocks/stone_row.tscn` (`11`), `stanehollow_pub.tscn` (`3`), and `stanehollow_shops.tscn` (`2`); built by `tools/make_stanehollow_pub.py`, `tools/make_stanehollow_works_shops.py`, and `tools/make_stone_row.py`; zero GDScript node-name references.
- **Proofs**: [current view](study-stone_cottage_current.jpg) · [measured drawing](study-stone_cottage_drawing.svg)
- **Verdict**: `keep` (solid proportions, true wall-depth reveals, walkable threshold step, and seamless 6.0 m terrace overlap)

## Direct answer to the Reserve question

> *Trace the address from the street to the threshold and identify the first sign of habitation.*

- **Address trace**: On `stanehollow_pub.tscn`, `Cottage1` stands on the north side of the street (`z = +36.0`, front wall flush to the pavement edge facing `+z`). From the roadway across the pavement, a pedestrian steps up onto the low dressed-stone threshold (`1.30 × 0.40 × 0.08 m`, `z = 0.00..+0.40`) centered under the front door (`x = -1.40`, `1.00 × 2.10 m` clear reveal, `0.19 m` deep inside the `0.50 m` front stone wall) with the parlour sash window (`1.10 × 1.30 m`, sill `0.90 m`) immediately to the east (`x = +1.30`).
- **First sign of habitation**: Approaching from the street at `1.65 m` eye height, habitation reads immediately in three layered domestic cues: (1) the low worn-stone doorstep projecting `+0.40 m` onto the footway, (2) the recessed dark-green front door (`#2f4a3a`) with its brass knob at `y = 1.00 m` flanked by cream-framed 2×2 glazed parlour and bedroom sashes with dressed lintels/sills, and (3) the east-gable stone chimney stack rising to `8.67 m` with coping stone and dark clay pot.

## One thing worth keeping

- **True `0.50 m` masonry depth and continuous terrace roof pitch (`art/stanehollow_pub.py:228-259`)**: Unlike flat-textured boxes, `stone_cottage` cuts genuine full-depth openings into its `0.50 m` front wall (`holed()`), setting the shut door `0.19 m` back and window glass `0.225 m` back behind proud dressed lintels and sills. Meanwhile, the `6.00 m` gable-to-gable wall width paired with the `6.40 m` slate roof (`0.20 m` overhang each side) lets terraced rows pitched at `6.00 m` overlap seamlessly with zero daylight seams between houses. *(Minor non-blocking observation: the brass doorknob box at `z = -0.15` clears the door face at `z = -0.19` by `1 cm`, invisible at street distance and not worth churning 16 clean live cottages over.)*

## Matching in-game check (Godot)

- Teleport to cell `71,54` (`stanehollow_pub`), walk down the pavement past `Cottage1`–`Cottage3` at `1.65 m` eye height, and verify the `0.08 m` doorstep meets the pavement cleanly without z-fighting and adjacent terrace gables butt cleanly with zero daylight gap.

## Missing evidence

- No live Godot screenshot of `stanehollow_pub` or `stone_row` was captured in this pass; assessment is based on the headless Blender 5.3.0 EEVEE render of `mods/base/models/stone_cottage.glb`, `art/stanehollow_pub.py`, and `mods/base/blocks/stanehollow_pub.tscn`.
