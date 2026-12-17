# Reserve Survey — `study-branches_approach`

- **Work key**: `study-branches_approach` (Reserve index row 58)
- **Live anchor verified**: cell `67,-53` · block `base:branches_e1` (`region.json` turn `0`) · scene [`mods/base/blocks/branches_e1.tscn`](../../mods/base/blocks/branches_e1.tscn) · node `WestLanding4` (`transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, -74.8, 49.59, 45)`)
- **Model & source**: `mods/base/models/branches_approach.glb` · [`art/branches_banks.py`](../../art/branches_banks.py) (lines 138–144) · git blob `e13fa8499d8b3bbef2597e81b7fe9c052bda36b3`
- **Mesh footprint**: `10,076 B` · `132` triangles (`GalleryApproach` `108` tris / 3 materials + `solid-colonly` `24` tris) · bounds `19.60 × 30.00 × 5.21 m`
- **Reuse & references**: `8` live instances across `branches_e1.tscn` (`1`), `branches_e2.tscn` (`1`), `branches_e4.tscn` (`2`), `branches_w2.tscn` (`2`), and `branches_w4.tscn` (`2`); zero GDScript node-name references.
- **Proofs**: [current view](study-branches_approach_current.jpg) · [measured drawing](study-branches_approach_drawing.svg)
- **Verdict**: `keep` (clean flush bank-landing infill slab & lit soffit replacing omitted residential shells at tower-to-bridge joints)

## Direct answer to the Reserve question

> *Measure the narrowest passage and trace what a traveller can see on both sides.*

- **Narrowest passage**: `branches_approach` is a completely column-free **`19.60 × 30.00 m`** flush stone landing (`x = -9.80..+9.80`, `z = -15.00..+15.00`, `-0.13..0.00` finish slab) topped by a matching soffit slab (`y = H..STOREY`, `4.10 m` clear ceiling height) carrying seven centered `3.20 × 0.20 m` linear lamps every `4.00 m`. There are zero interior posts or thresholds across the entire `19.60 m` width.
- **Sightlines on both sides**: Standing anywhere on the landing at `1.65 m` eye height (`study-branches_approach_current.jpg`, left panel), both open flanks preserve unbroken horizontal sightlines between the adjacent tower galleries (`branches_r*`) and the river-crossing bank ends (`branches_n_end` / `branches_s_end`), with overhead linear lamps guiding cross-bank circulation cleanly.

## One thing worth keeping

- **Minimal `132`-tri exact-register joint infill (`art/branches_banks.py:139-144`)**: Using a dedicated `-0.13..0.00` stone deck and `H..5.08` lit soffit wherever a `branches_b` residence shell is omitted keeps every bridge-to-tower joint flush to `0.00 m` with zero step lip, zero z-fighting, and minimal geometry across all `8` bank landings.

## Matching in-game check (Godot)

- Teleport to cell `67,-53` (`branches_e1`), walk onto `WestLanding4` `(-74.8, 49.59, 45)` at `1.65 m` eye height, verify smooth flush stone floor transitions into the adjacent gallery ring and river bridge landing, and confirm the seven linear ceiling lamps illuminate the open landing cleanly.

## Missing evidence

- No live Godot in-engine screenshot of `branches_e1` bank joints was captured in this pass; assessment is based on the headless Blender 5.3.0 EEVEE render of `mods/base/models/branches_approach.glb`, `art/branches_banks.py`, and `mods/base/blocks/branches_e1.tscn`.
