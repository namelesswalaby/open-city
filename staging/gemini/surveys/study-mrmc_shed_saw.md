# Reserve Survey — `study-mrmc_shed_saw`

- **Work key**: `study-mrmc_shed_saw` (Reserve index row 68)
- **Live anchor verified**: cell `-73,1` · block `base:mrmc_b2` (`region.json` turn `0`) · scene [`mods/base/blocks/mrmc_b2.tscn`](../../mods/base/blocks/mrmc_b2.tscn) · node `ShedSaw1` (`transform = Transform3D(1.0, 0, 0.0, 0, 1, 0, -0.0, 0, 1.0, 0.0, 0.0, 35.0)`)
- **Model & source**: `mods/base/models/mrmc_shed_saw.glb` · [`art/mrmc.py`](../../art/mrmc.py) (lines 166–209) · git blob `f302daabae7014010f89d2aba9dbc0426c79bac4`
- **Mesh footprint**: `163,008 B` · `2,800` triangles (`mrmc_shed_saw` `2,728` tris / 18 materials + `solid-colonly` `72` tris covering main box, roof envelope, and 4 raised concrete rear docks) · bounds `90.20 × 74.325 × 13.594 m`
- **Reuse & references**: `6` live instances across `mrmc_b2`, `mrmc_b3`, `mrmc_c2`, `mrmc_c3`, `mrmc_d2`, `mrmc_d3`; built by `tools/make_mrmc.py:61`; zero GDScript node-name references.
- **Proofs**: [current view](study-mrmc_shed_saw_current.jpg) · [measured drawing](study-mrmc_shed_saw_drawing.svg)
- **Verdict**: `keep` (crisp 7-bay north-light sawtooth silhouette, grounded cladding/bollards/docks at `y = 0.00`, and clear sheltered staff door at `1.65 m` eye height)

## Direct answer to the Reserve question

> *Compare the road silhouette with the path edge and measure one point of contact with the ground.*

- **Road silhouette vs. path edge**: From the road (`+Z` approach, `study-mrmc_shed_saw_current.jpg` left panel), `mrmc_shed_saw` reads as a `90.0 m` wide × `10.0 m` eave industrial plant crowned by seven `10.0 m`-pitch sawtooth roof bays rising `+3.50 m` to `13.50 m` glazed on their north faces (`NightGlass` lights them after dark), framed by MRMC's `1.60 m` navy fascia band and `0.40 m` amber stripe (`y = 7.95..10.00 m`) plus the round `(M)` emblem at the west front corner. Along the front path edge (`z = 0.00`), vertical cladding ribs break the `90 m` wall at regular intervals between two `6.0 × 6.0 m` roller doors (`x = ±22.0 m`, flanked by grounded yellow bollards) and a central glazed `1.20 × 2.20 m` staff door sheltered by a `2.0 × 1.2 m` steel canopy at `y = 2.45 m` (`0.80 m` clear above `1.65 m` eye height).
- **Measured ground contact**: Every wall base, roller-door jamb, bollard pair, and all four rear loading dock aprons (`x = ±10.0, ±30.0 m`, `z = -70.0..-73.0 m`, `4.0 × 3.0 m` solid concrete slabs `y = 0.00..1.20 m` with dock shelters, rubber bumpers, and red bay lights) seat solidly at exact `y = 0.00` with zero float or gap. On `mrmc_b2` (`z = +35.0`), the `70.0 m`-deep hall leaves **`15.0 m` clear frontage south** of the front wall and **`12.0 m` clear rear service court** past the `3.0 m` dock aprons.

## One thing worth keeping

- **Complete front-to-back industrial legibility**: Pairing the seven glazed north-light roof teeth (`13.5 m` silhouette) with grounded bollard-guarded roller doors, a human-scaled sheltered staff entry at the front, and four `1.20 m` concrete dock aprons with rubber bumpers and shelters at the rear gives all `6` MRMC sawtooth sheds a solid, credible industrial presence from both road and yard.

## Matching in-game check (Godot)

- Teleport to cell `-73,1` (`mrmc_b2`), stand on the south approach facing `ShedSaw1` (`z = +35`) at `1.65 m` eye height to verify the sawtooth skyline, grounded roller-door bollards, and staff-door canopy (`y = 2.45 m`), then walk around to the north rear (`z = -35..-38`) to check the four `1.20 m` concrete loading docks.

## Missing evidence

- No live Godot in-engine screenshot of `mrmc_b2` was captured in this pass; assessment is based on the headless Blender 5.3.0 EEVEE render of `mods/base/models/mrmc_shed_saw.glb`, `art/mrmc.py`, and `mods/base/blocks/mrmc_b2.tscn`.
