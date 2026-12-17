# Reserve Survey — `study-branches_gallery_base`

- **Work key**: `study-branches_gallery_base` (Reserve index row 63)
- **Live anchor verified**: cell `67,-53` · block `base:branches_e1` (`region.json` turn `0`) · scene [`mods/base/blocks/branches_e1.tscn`](../../mods/base/blocks/branches_e1.tscn) · node `WestGallery` (`transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 49.59, 0)`)
- **Model & source**: `mods/base/models/branches_gallery_base.glb` · [`art/branches_homes.py`](../../art/branches_homes.py) (`gallery()`, git blob `6c3faae8295284c236407ef3255008c92882f9cf`, invoked by `art/branches_rings.py` blob `db5fe988`)
- **Mesh footprint**: `781,024 B` · `14,064` triangles (`WestGallery` + `solid-colonly`) · bounds `169.22 × 120.00 × 20.19 m`
- **Reuse & references**: `7` live instances across the Branches tower blocks (`branches_e1..e4`, `branches_w1`, `branches_w3`, `branches_w4`; `branches_w2` uses the dedicated `branches_school_gallery_base` variant); zero GDScript node-name references.
- **Proofs**: [current view](study-branches_gallery_base_current.jpg) · [measured drawing](study-branches_gallery_base_drawing.svg)
- **Verdict**: `keep` (clean `169 × 120 m` podium gallery base anchoring all four twin-core bays, lit perimeter colonnade, and flush court-to-ring vertical register)

## Direct answer to the Reserve question

> *Trace one actual connection in section and check how the next level is visible at eye height.*

- **Connection in section (`branches_e1.tscn` · `WestGallery` at `y = 49.59 m`)**: `branches_gallery_base` forms the structural podium ring (`169.22 × 120.00 m` wide, `20.19 m` tall spanning the station-to-garden base rise plus the ground gallery deck) beneath the stepped `branches_r1..r4` residential rings. Four exact rectangular shaft cutouts (`x = ±41..±54, z = ±43..±55`, clearly visible in `study-branches_gallery_base_current.jpg`, left panel) receive `branches_cores` cleanly with zero gap, while the ground-level gallery floor (`y = 0.00`) links the perimeter colonnade, court shops/doors, and river-crossing bank landings flush at `y = 0.00`.
- **Next level visibility at eye height (`1.65 m`)**: Walking along the lit outer perimeter colonnade (`study-branches_gallery_base_current.jpg`, right panel) or facing inward around the `80 m` central garden court at `1.65 m` eye height, the overhanging gallery soffit (`+5.08 m` deck pitch) frames the sky and stepped upper `branches_r1..r4` rings rising directly overhead with unobstructed visual continuity across the courtyard.

## One thing worth keeping

- **Unified podium-to-ring modular register (`art/branches_homes.py`, `art/branches_rings.py`)**: Sharing one crisp `169.22 × 120.00 m` podium base across `7` of the `8` Branches towers guarantees exact horizontal and vertical alignment with `branches_cores`, `branches_r1..r4`, `branches_approach`, and the shop links while keeping recessed ceiling lighting and court facades uniform across the entire district.

## Matching in-game check (Godot)

- Teleport to cell `67,-53` (`branches_e1`), walk around the Level 1 podium gallery (`y = 49.59 m`) past all four `branches_cores` shaft bays and along the lit outer colonnade at `1.65 m` eye height, verifying flush `y = 0.00` deck continuity, clean solid-colonly floor/wall collision, and clear upward views to `Gallery4` (`branches_r2`).

## Missing evidence

- No live Godot in-engine screenshot of `branches_e1` podium level was captured in this pass; assessment is based on the headless Blender 5.3.0 EEVEE render of `mods/base/models/branches_gallery_base.glb`, `art/branches_homes.py`, `art/branches_rings.py`, and `mods/base/blocks/branches_e1.tscn`.
