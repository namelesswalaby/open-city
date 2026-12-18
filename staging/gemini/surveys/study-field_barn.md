# Reserve Survey — `study-field_barn`

- **Work key**: `study-field_barn` (Reserve index row 70)
- **Live anchor verified**: cell `70,53` · block `base:walled_field` (`region.json` turn `0`) · scene [`mods/base/blocks/walled_field.tscn`](../../mods/base/blocks/walled_field.tscn) · node `FieldBarn` (`transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, 22.0, 0, -15.0)`)
- **Model & source**: `mods/base/models/field_barn.glb` · [`art/stone_farm.py`](../../art/stone_farm.py) (lines 167–191) · git blob `4d2f839913f7b4c4c8dc31c718422dee25a2d65f`
- **Mesh footprint**: `27,932 B` · `420` triangles (`field_barn` `324` tris / 6 materials + `solid-colonly` `96` tris covering the four `0.50 m` stone walls and interior rear hay stack) · bounds `8.40 × 5.50 × 5.51 m`
- **Reuse & references**: `1` live instance (`walled_field.tscn`); built by `tools/make_stone_farm.py:179`; viewed by `tools/stone_farm.gd:358`; zero GDScript node-name mutations.
- **Proofs**: [current view](study-field_barn_current.jpg) · [measured drawing](study-field_barn_drawing.svg)
- **Verdict**: `keep` (crisp Pennine/Yorkshire-style `8.0 × 5.0 m` walkable stone field barn with dressed quoins, lintelled slits, `2.0 × 2.4 m` open doorway, grounded flagstone floor, and solid interior hay stack)

## Direct answer to the Reserve question

> *Compare the road silhouette with the path edge and measure one point of contact with the ground.*

- **Road silhouette vs. path edge**: Viewed across the walled pasture from `SouthGate` (`x = 0, z = +42.5`, roughly `61.5 m` southwest), `field_barn` presents a compact `8.0 × 5.0 m` dry-stone agricultural gable (`3.40 m` eaves, `5.40 m` slate ridge, `5.51 m` dark stone ridge cap) anchored by five-course pale stone corner quoins and twin vertical ventilation slits (`x = ±2.6 m`, sill + lintel). Walking up to the front threshold (`z = 0.00`), the `2.00 m` wide × `2.40 m` high open doorway (`0.75 m` clear above `1.65 m` eye height) under a `2.60 × 0.30 m` pale stone lintel opens directly into a `7.0 × 4.0 m` room (`2.55 m` clear floor depth ahead of the `1.60 m`-tall stacked hay block at the rear).
- **Measured ground contact**: All four `0.50 m`-thick stone walls seat directly on `y = 0.00` with zero undercut or float; the interior flagstone floor slab (`7.00 × 4.00 m`, `y = 0.00..0.04 m`, `art/stone_farm.py:186`) meets the grass threshold with an easy **`0.04 m` (`4 cm`) lip** across the `2.00 m` doorway.

## One thing worth keeping

- **Honest walkable agricultural craft**: At just `420` triangles, combining `0.50 m`-thick reveals at the open doorway, stone quoins, lintelled ventilation slits, slate ridge coping, and an enterable flagged floor backed by warm hay gives `walled_field` a convincing, human-scale destination from both gate and threshold.

## Matching in-game check (Godot)

- Teleport to cell `70,53` (`walled_field`), enter through `SouthGate` (`0, 0, 42.5`) and walk northeast to `FieldBarn` (`22, 0, -15`) at `1.65 m` eye height to confirm the `4 cm` flagstone threshold step, `2.0 × 2.4 m` clear opening, and interior hay collision boundary.

## Missing evidence

- No live Godot in-engine screenshot of `walled_field` was captured in this pass; assessment is based on the headless Blender 5.3.0 EEVEE render of `mods/base/models/field_barn.glb`, `art/stone_farm.py`, and `mods/base/blocks/walled_field.tscn`.
