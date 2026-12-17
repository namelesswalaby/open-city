# Reserve Survey — `study-branches_spans`

- **Work key**: `study-branches_spans` (Reserve index row 48 · 12-model family: `branches_r1..r4`, `branches_e1..e4`, `branches_w1..w4`)
- **Live anchor verified**: cell `67,-53` · block `base:branches_e1` (`region.json` turn `0`) · scene [`mods/base/blocks/branches_e1.tscn`](../../mods/base/blocks/branches_e1.tscn) · node `Gallery4` (`transform = Transform3D(-1, 0, 0, 0, 1, 0, 0, 0, -1, 0, 64.83, 0)`)
- **Primary model & source**: `mods/base/models/branches_r2.glb` · [`art/branches_rings.py`](../../art/branches_rings.py) · git blob `db5fe988a745f6bca2a12d9fc8caa523ac453a08`
- **Mesh footprint (`branches_r2`)**: `399,548 B` · `6,744` triangles (`GalleryRing` `6,120` tris / 10 materials + `solid-colonly` `624` tris) · bounds `119.50 × 120.00 × 5.73 m`
- **Reuse & references**: `95` total live instances across all 8 tower blocks (`branches_e1..e4`, `branches_w1..w4`), including `24` live instances of `branches_r2`; zero GDScript node-name references.
- **Proofs**: [current view](study-branches_spans_current.jpg) · [measured drawing](study-branches_spans_drawing.svg)
- **Verdict**: `keep` (clean `10 m` gallery circulation around the `80 m` central court, solid `1.18 m` rail with planters, exact `5.08 m` vertical stack)

## Direct answer to the Reserve question

> *Trace one actual connection in section and check how the next level is visible at eye height.*

- **Connection in section (`branches_e1.tscn` · `Gallery4` at `y = 64.83 m`)**: Each `branches_r*` gallery ring frames the `120 × 120 m` tower footprint with continuous `10.0 m`-wide stone-paved perimeter galleries (`z = ±40..±60`, `x = ±door..±b`), leaving an open `80 m` central garden court (`z = -40..+40`) and two recessed lift-core bays (`x = ±41..±54, z = ±43..±55`) where `branches_cores` plugs straight into the gallery floor at `y = 0.00`. A `3.36 m` terrace overhang shelf (`a..a+3.36`) catches the stepped-back residences (`branches_a` / `branches_b`) cleanly at `y = -0.13..0.00`.
- **Next level visibility at eye height (`1.65 m`)**: Walking along the gallery edge (`z = ±40.10`), the solid green balustrade with brass cap rail stands **`1.18 m`** tall (`0.00..1.10 m` green + `1.10..1.18 m` brass), sitting `0.47 m` below `1.65 m` eye height. Above, the oak/walnut/brass/green fascia band (`y = H+0.04..5.08 m`) leaves the full band between `1.18 m` and `H` unobstructed — clearly revealing both the stepped-back opposite galleries across the `80 m` court and the next stacked decks `+5.08 m` above and below.

## One thing worth keeping

- **Stepped-ring reuse with integrated planters and open-air sightlines (`art/branches_rings.py:23-104`)**: Sharing four terraced ring meshes (`r1`–`r4`) across three stacked storeys each cuts geometry bloat while delivering flush `-0.13..0.00` stone galleries, `1.18 m` solid rails (`solid-colonly` = `624` tris), recessed tiled fern planters (`z = ±39.46..±40.00`), and continuous ceiling strip lighting across all `95` live tower levels.

## Matching in-game check (Godot)

- Teleport to cell `67,-53` (`branches_e1`), ride or climb the core to `Gallery4` (`y = 64.83 m`), walk out to the `z = ±40.10` brass-capped rail at `1.65 m` eye height, verify solid rail collision, flush floor transitions into `WestL2_Garden1` / `WestCores`, and clear cross-court views of adjacent stepped levels.

## Missing evidence

- Only the primary ring `branches_r2.glb` was rendered in Blender for this 12-model family row; sibling rings `r1, r3, r4` and block podiums `e1..e4, w1..w4` were verified via `art/branches_rings.py` and `reserve.csv` metadata only, with no live Godot screenshot captured.
