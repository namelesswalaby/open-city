# Reserve Survey — `study-crusher_jaw`

- **Work key**: `study-crusher_jaw` (Reserve index row 104)
- **Live anchor verified**: cell `74,53` · block `base:quarry_crusher` (`region.json` turn `0`) · scene [`mods/base/blocks/quarry_crusher.tscn`](../../mods/base/blocks/quarry_crusher.tscn) · node `quarry_jaw` (`transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, 0.0, 4.3, 0.35)` on `Crusher` at `(28.0, 0, 0.0)`)
- **Model & source**: `mods/base/models/crusher_jaw.glb` · [`art/quarry_machines.py`](../../art/quarry_machines.py) (lines 49–50, 95–109) · git blob `722b77f9ac3d83a06c53ffdcbdbb34694f72c3c3`
- **Mesh footprint**: `9,240 B` · `108` triangles (`crusher_jaw` `108` tris / 4 materials; visual-only `solid_name=None`, rocks about its X eccentric axle via `core/blocks/quarry_drive.gd`; enclosed inside `quarry_crusher`'s solid frame per `tools/model_audit.py:48`) · bounds `1.50 × 0.975 × 1.216 m`
- **Reuse & references**: `1` live instance (`quarry_crusher.tscn`); built by `tools/make_quarry_works.py:248,292`; audited by `tools/model_audit.py:48`.
- **Proofs**: [current view](study-crusher_jaw_current.jpg) · [measured drawing](study-crusher_jaw_drawing.svg)
- **Verdict**: `keep` (clean `1.30 × 1.00 m` ribbed manganese swing jaw pivoted on its eccentric shaft bearing with rear toggle plate, operating safely enclosed `3.30 m` above the siding)

## Direct answer to the Reserve question

> *Draw the working envelope and locate the nearest human contact or obstruction.*

- **Working envelope**: Pivoted at its top eccentric shaft (`origin = (0, 0, 0)`, `1.50 × 0.36 × 0.36 m` iron bearing housing), `crusher_jaw` hangs `1.00 m` downward and leans `0.35 m` forward (`-Z`), wearing six vertical ribbed manganese crushing bars on its `-Z` face and braced behind by a `0.90 m`-wide angled steel toggle plate extending to `z = +0.45 m`. Driven by `quarry_drive.gd`, it rocks smoothly through a compact `1.50 × 0.98 × 1.22 m` kinetic crushing throat inside the crusher body.
- **Nearest human contact / obstruction**: On `quarry_crusher.tscn`, `quarry_jaw` mounts elevated at **`y = 4.30 m`** (`y = 3.30..4.48 m` world) directly inside the solid steel crusher tower above `Wagon1` `(28.0, 0, 0.0)`. Its lowest moving edge clears a `1.75 m` walker standing on the siding by **`+1.55 m` vertically** (`+1.65 m` above `1.65 m` eye height), while the surrounding `quarry_crusher` frame and parked `Wagon1` hold pedestrians safely outside the crushing chamber.

## One thing worth keeping

- **Authentic mechanical jaw-and-toggle silhouette**: At just `108` triangles, modelling the eccentric top bearing, inclined `6`-rib manganese crushing plate, and rear angled toggle link makes the live rocking action inside Stanehollow's crusher genuinely mechanical rather than a generic vibrating block.

## Matching in-game check (Godot)

- Teleport to cell `74,53` (`quarry_crusher`), stand beneath/beside `Crusher` `(28, 0, 0)` at `1.65 m` eye height looking up into the throat at `y = 3.3..4.3 m` to confirm `quarry_jaw` rocks cleanly on its eccentric shaft in phase with both `quarry_flywheel` wheels without clipping the tower frame.

## Missing evidence

- No live Godot in-engine motion capture of `quarry_drive.gd` was recorded in this pass; note that panel 1 of the standalone Blender render uses the standard `y = 0` studio floor (at the eccentric axle), while panel 2 looks cleanly beneath `y = 0` to verify the full hanging jaw stock, manganese ribs, and rear toggle plate. Assessment combines `mods/base/models/crusher_jaw.glb`, `art/quarry_machines.py`, and `mods/base/blocks/quarry_crusher.tscn`.
