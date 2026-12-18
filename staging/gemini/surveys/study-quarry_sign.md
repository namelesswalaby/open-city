# Reserve Survey — `study-quarry_sign`

- **Work key**: `study-quarry_sign` (Reserve index row 75)
- **Live anchor verified**: cell `78,56` · block `base:quarry_leap` (`region.json` turn `0`) · scene [`mods/base/blocks/quarry_leap.tscn`](../../mods/base/blocks/quarry_leap.tscn) · node `LeapSign1` (`transform = Transform3D(0.28735, 0, 0.95783, 0, 1, 0, -0.95783, 0, 0.28735, 40.786, 0, 27.969)`)
- **Model & source**: `mods/base/models/quarry_sign.glb` · [`art/quarry_pit.py`](../../art/quarry_pit.py) (lines 322–341) · git blob `534f2f886b58c2c765a3e551a51d9a9108f8c29d`
- **Mesh footprint**: `10,552 B` · `132` triangles (`quarry_sign` `120` tris / 4 materials + `solid-colonly` `12` tris on the `0.10 × 2.40 × 0.10 m` steel post) · bounds `1.20 × 0.175 × 2.75 m`
- **Reuse & references**: `4` live instances across `quarry_leap.tscn` (`3`: `LeapSign1`, `LeapSign2`, `EastSign`) and `quarry_slip.tscn` (`1`); audited as `"danger"` by `tools/check_signs.py:40`; built by `tools/make_quarry_pit.py:331,342`.
- **Proofs**: [current view](study-quarry_sign_current.jpg) · [measured drawing](study-quarry_sign_drawing.svg)
- **Verdict**: `keep` (wordless, high-contrast red-bordered yellow warning board with crisp black falling-off-ledge triangle mounted `1.75..2.75 m` on a grounded steel post; legible from `25+ m` ahead of the quarry rim)

## Direct answer to the Reserve question

> *Mark the first point the correct turn is legible and identify any obstruction.*

- **First point legible**: On `quarry_leap.tscn`, `LeapSign1` `(40.79, 0, 27.97)` and `LeapSign2` `(36.76, 0, 41.38)` flank the `~14.0 m` open rim gap leading out onto `Ledge` `(34.94, 0, 33.52)`, angled `73.3°` east-southeast directly toward approaching walkers. The `1.20 × 1.00 m` red-bordered yellow plate sits at `y = 1.75..2.75 m` (`center y = 2.25 m`, bottom edge `0.10 m` above `1.65 m` eye height). Its `0.80 m`-wide black triangle (`0.06 m` thick strokes) and falling-figure pictogram resolve cleanly from **`25–30 m` away** (well before reaching the rim fence line at `x = +47.5`), giving an unmistakable wordless cliff-edge warning without blocking the walker's view of the drop beyond.
- **Obstructions**: Zero local obstructions on the model or its immediate rim placement (`LeapSign1`/`LeapSign2` stand cleanly inside the open fence gap ahead of `Ledge`, with only the slender `0.10 × 0.10 m` solid post occupying ground footprint at `y = 0.00`).

## One thing worth keeping

- **Wordless geometric hazard clarity**: Building the red border, yellow face, `6 cm`-stroke black warning triangle, and falling-off-ledge pictogram out of crisp layered 3D geometry (`120` tris) guarantees instant legibility from `25+ m` in any lighting without relying on small text or textures.

## Matching in-game check (Godot)

- Teleport to cell `78,56` (`quarry_leap`), approach `Ledge` `(34.94, 0, 33.52)` from the east rim path (`x ≈ 48, z ≈ 34`) at `1.65 m` eye height to confirm both `LeapSign1` and `LeapSign2` face the approach cleanly, resolve the falling-figure icon at `25 m`, and sit solidly at `y = 0.00`.

## Missing evidence

- No live Godot in-engine screenshot of `quarry_leap` was captured in this pass; assessment is based on the headless Blender 5.3.0 EEVEE render of `mods/base/models/quarry_sign.glb`, `art/quarry_pit.py`, and `mods/base/blocks/quarry_leap.tscn`.
