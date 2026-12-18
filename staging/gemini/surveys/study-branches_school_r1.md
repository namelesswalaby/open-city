# Reserve Survey — `study-branches_school_r1`

- **Work key**: `study-branches_school_r1` (Reserve index row 100)
- **Live anchor verified**: cell `62,-51` · block `base:branches_w2` (`region.json` turn `0`) · scene [`mods/base/blocks/branches_w2.tscn`](../../mods/base/blocks/branches_w2.tscn) · node `Gallery2` (`transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 54.67, 0)`)
- **Model & source**: `mods/base/models/branches_school_r1.glb` · [`art/branches_rings.py`](../../art/branches_rings.py) (invoked via `art/branches_joins.py:97` `gallery_ring(0, school=True)`) · git blob `db5fe988a745f6bca2a12d9fc8caa523ac453a08`
- **Mesh footprint**: `384,268 B` · `6,480` triangles (`GalleryRing` `5,748` tris / 10 materials + `solid-colonly` `732` tris covering the perimeter ring deck, ceiling soffit, corner stair wells, and `1.12 m` courtyard balustrades) · bounds `130.00 × 120.00 × 5.73 m`
- **Reuse & references**: `1` live instance (`branches_w2.tscn`, level-2 first-ring deck directly above the `y = 49.59 m` school garden deck); zero GDScript node-name references.
- **Proofs**: [current view](study-branches_school_r1_current.jpg) · [measured drawing](study-branches_school_r1_drawing.svg)
- **Verdict**: `keep` (clean `130.0 × 120.0 m` perimeter gallery ring at `y = 54.67 m` with `3.80 m` clear ceiling, flush recessed strip lights, continuous green-and-brass courtyard balustrade, and open corner stair wells)

## Direct answer to the Reserve question

> *Trace one actual connection in section and check how the next level is visible at eye height.*

- **Sectional connection**: Seated at `y = 54.67 m` world (`+5.08 m` above the `y = 49.59 m` `branches_school_gallery_base` datum on `branches_w2.tscn`), `branches_school_r1` forms a continuous `130.00 × 120.00 m` closed-loop upper gallery (`5.73 m` structural height with `3.80 m` clear floor-to-soffit height and recessed perimeter lighting strips). Open corner stair-and-lift wells align vertically with the `branches_w2` core stacks so walkers emerge directly onto the wide stone perimeter walk with a `0.00 m` threshold.
- **Next-level visibility at eye height**: Walking along the gallery edge at `1.65 m` eye height (`study-branches_school_r1_current.jpg` right panel), the continuous `1.12 m` green-and-brass courtyard balustrade sits `0.53 m` below eye level, opening uninterrupted horizontal and diagonal views across the central school court to the opposite residential terraces, down `-5.08 m` to the garden/school floor below, and up `+5.08 m` to the next recessed upper gallery ring above.

## One thing worth keeping

- **Crisp continuous court-edge balustrade & ceiling rhythm**: Pairing a clean `1.12 m` green-panel-and-brass handrail with flush linear soffit luminaires around the entire `130 × 120 m` loop creates legible, luminous circulation that frames the open central courtyard from every angle.

## Matching in-game check (Godot)

- Teleport to cell `62,-51` (`branches_w2`), climb or ride to `Gallery2` (`y = 54.67 m` world) and walk the inner courtyard ring at `1.65 m` eye height to confirm flush corner core connections, clean `1.12 m` green/brass guardrail clearance, and clear sightlines across the court and to adjacent floors.

## Missing evidence

- No live Godot in-engine screenshot of `Gallery2` assembled between `Galleries` and the upper rings of `branches_w2` was captured in this pass; assessment is based on the headless Blender 5.3.0 EEVEE render of `mods/base/models/branches_school_r1.glb`, `art/branches_rings.py`, and `mods/base/blocks/branches_w2.tscn`.
