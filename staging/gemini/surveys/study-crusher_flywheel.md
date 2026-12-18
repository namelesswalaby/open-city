# Reserve Survey — `study-crusher_flywheel`

- **Work key**: `study-crusher_flywheel` (Reserve index row 84)
- **Live anchor verified**: cell `74,53` · block `base:quarry_crusher` (`region.json` turn `0`) · scene [`mods/base/blocks/quarry_crusher.tscn`](../../mods/base/blocks/quarry_crusher.tscn) · node `quarry_flywheel` (`transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, -1.2, 4.3, 0.35)` on `Crusher` at `(28.0, 0, 0.0)`)
- **Model & source**: `mods/base/models/crusher_flywheel.glb` · [`art/quarry_machines.py`](../../art/quarry_machines.py) (lines 51, 111–131) · git blob `722b77f9ac3d83a06c53ffdcbdbb34694f72c3c3`
- **Mesh footprint**: `23,964 B` · `384` triangles (`crusher_flywheel` `384` tris / 4 materials; visual-only `solid_name=None`, rotates about its X axle via `core/blocks/quarry_drive.gd`; enclosed by `quarry_crusher`'s frame collider per `tools/model_audit.py:47`) · bounds `0.50 × 1.208 × 1.208 m`
- **Reuse & references**: `2` live instances flanking the eccentric shaft on `quarry_crusher.tscn`; built by `tools/make_quarry_works.py:251,292`; audited by `tools/model_audit.py:47`.
- **Proofs**: [current view](study-crusher_flywheel_current.jpg) · [measured drawing](study-crusher_flywheel_drawing.svg)
- **Verdict**: `keep` (crisp `1.20 m`-diameter iron spoked flywheel with centered `0.50 m` axle shaft and high-contrast red inner counterweight arc so rotation reads cleanly from the siding at `4.30 m` elevation)

## Direct answer to the Reserve question

> *Draw the working envelope and locate the nearest human contact or obstruction.*

- **Working envelope**: `crusher_flywheel` sweeps a circular envelope of radius **`0.604 m`** (`1.208 m` diameter, `0.18 m` rim face width, `0.50 m` across axle shaft ends) centered on the crusher's eccentric shaft (`origin = (0, 0, 0)`), rotating continuously about its local X axis via `quarry_drive.gd`.
- **Nearest human contact / obstruction**: On `quarry_crusher.tscn`, both flywheels mount elevated at **`y = 4.30 m`** (`±1.20 m` laterally on `Crusher` at `(28.0, 0, 0.0)`), placing the lowest swept rim point at **`y = 3.70 m`** — **`1.95 m` clear overhead** above a `1.75 m` walker standing on the siding apron below (`2.05 m` clear above `1.65 m` eye height). The surrounding `quarry_crusher` steel tower legs and solid collision envelope hold pedestrians safely clear while leaving the spinning red counterweight arc clearly visible from the yard and loading bank.

## One thing worth keeping

- **Readable kinetic counterweight cue**: Nesting a four-segment bright-red counterweight arc (`r = 0.40 m`) inside the six-spoke dark-iron rim makes the flywheel's rotation immediately legible from `20+ m` across the quarry yard at just `384` triangles.

## Matching in-game check (Godot)

- Teleport to cell `74,53` (`quarry_crusher`), stand southwest of `Crusher` `(28, 0, 0)` at `1.65 m` eye height and look up to `y = 4.30 m` to confirm both `quarry_flywheel` wheels turn smoothly about their eccentric shaft with the red counterweight arc flashing cleanly clear of the tower frame.

## Missing evidence

- No live Godot in-engine motion capture of `quarry_drive.gd` was recorded in this pass; note also that the standalone Blender studio render places the floor at `y = 0` (mid-axle), slicing the symmetric lower semicircle below the studio plane while showing the full rim/spoke/counterweight/hub geometry cleanly above. Assessment combines `mods/base/models/crusher_flywheel.glb`, `art/quarry_machines.py`, and `mods/base/blocks/quarry_crusher.tscn`.
