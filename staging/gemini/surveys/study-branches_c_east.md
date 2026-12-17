# Reserve Survey — `study-branches_c_east`

- **Work key**: `study-branches_c_east` (Reserve index row 46)
- **Live anchor verified**: cell `64,-52` · block `base:branches_north` (`region.json` turn `0`) · scene [`mods/base/blocks/branches_north.tscn`](../../mods/base/blocks/branches_north.tscn) · node `Up1WestEstate` (`transform = Transform3D(-1,0,0,0,1,0,0,0,-1,-34,0.000,-6)`)
- **Model & source**: `mods/base/models/branches_c_east.glb` · [`art/branches_span.py`](../../art/branches_span.py) · git blob `0675aa70f44f895ce7392dc01fb42f5706ac1f64`
- **Mesh footprint**: `252,752 B` · `4,512` triangles (`SpanEstate` `3,408` tris / 12 materials + `solid-colonly` `1,104` tris) · bounds `48.216 × 24.09 × 5.08 m`
- **Reuse & references**: `24` live instances across `mods/base/blocks/branches_north.tscn` (`12`) and `branches_south.tscn` (`12`), mirroring `branches_c` symmetrically across the central river lounge (`48 - x` reversal in `estate(reverse=True)` without negative node scales); zero GDScript node-name references.
- **Proofs**: [current view](study-branches_c_east_current.jpg) · [measured drawing](study-branches_c_east_drawing.svg)
- **Verdict**: `keep` (true positive-scale mirror preserving exact `5.08 m` stack, flush thresholds, and river-terrace sightlines)

## Direct answer to the Reserve question

> *Trace one actual connection in section and check how the next level is visible at eye height.*

- **Connection in section (`branches_north.tscn` · `Up1WestEstate`)**: Placed at `(-34, 0, -6)` rotated `180°` along the south side of the `6.0 m` shared bridge walk (`branches_walk`), `branches_c_east` reverses `branches_c` cleanly in local `x` (`ends(a, b) = (48 - b, 48 - a)`) so the `1.26 m` service entry (`x = 10.67..11.93`) sits toward the outer bank and the `2.10 m` foyer portal (`x = 22.95..25.05`) stays centered toward the core landing. Both doors cross flush `9 mm` brass thresholds (`2.53 m` clear height under brass/walnut transoms) straight into the `48 × 18 m` four-suite oak interior and out through six `2.20 m`-wide open glazing sliders onto the `48 × 6 m` river terrace (`z = 18..24`).
- **Next level visibility at eye height (`1.65 m`)**: Vertically identical to `branches_c` (`STOREY = 5.08 m`, `-0.13..0.00` finish floor meeting the lower unit's `H..4.95` structural soffit cleanly with zero seam). At `1.65 m` eye height on the terrace (`+0.53 m` above the `1.12 m` brass-capped clear-glass balustrade), the next deck's cantilevered soffit (`+5.08 m` pitch) frames the upper river horizon without blocking outward sightlines.

## One thing worth keeping

- **Positive-scale geometric mirroring (`art/branches_span.py:15-22`)**: Reversing the estate coordinates inside Python (`48 - b, 48 - a`) rather than applying a `-1` scene scale avoids inverted normals and physics-collider glitches across all `24` live east-mirrored spans while keeping foyer, service, and `6 × 2.20 m` slider dimensions identical to `branches_c`.

## Matching in-game check (Godot)

- Teleport to cell `64,-52` (`branches_north`), walk west along the `6 m` shared promenade to `Up1WestEstate` (`-34, 0, -6`), enter through the `2.10 m` foyer portal (`1.65 m` eye height) onto the `48 × 6 m` terrace, and verify outward normals, flush `0.00 m` threshold contact, and solid balustrade collision.

## Missing evidence

- No live Godot in-engine screenshot of `branches_north` was captured in this pass; assessment is based on the headless Blender 5.3.0 EEVEE render of `mods/base/models/branches_c_east.glb`, `art/branches_span.py`, and `mods/base/blocks/branches_north.tscn`.
