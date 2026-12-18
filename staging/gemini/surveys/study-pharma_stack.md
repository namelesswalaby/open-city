# Reserve Survey — `study-pharma_stack`

- **Work key**: `study-pharma_stack` (Reserve index row 88)
- **Live anchor verified**: cell `-7,-83` · block `base:wendwater_e3` (`region.json` turn `0`) · scene [`mods/base/blocks/wendwater_e3.tscn`](../../mods/base/blocks/wendwater_e3.tscn) · node `Stack1` (`transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, -15.0, 0, -12.0)`)
- **Model & source**: `mods/base/models/pharma_stack.glb` · [`art/pharma_works.py`](../../art/pharma_works.py) (lines 236–245) · git blob `bf1c1289768f374f97e917aae8b02a557e56bd59`
- **Mesh footprint**: `16,556 B` · `276` triangles (`pharma_stack` `204` tris / 4 materials + `solid-colonly` `72` tris covering octagonal concrete plinth and 12-sided steel flue) · bounds `4.80 × 4.80 × 32.00 m`
- **Reuse & references**: `2` live instances (`Stack1` at `(-15, 0, -12)` and `Stack2` at `(+15, 0, -12)` on `wendwater_e3.tscn`); zero GDScript node-name references.
- **Proofs**: [current view](study-pharma_stack_current.jpg) · [measured drawing](study-pharma_stack_drawing.svg)
- **Verdict**: `keep` (clean `32.0 m` industrial landmark stack with twin red warning bands and a solidly grounded `4.8 m` octagonal concrete plinth)

## Direct answer to the Reserve question

> *Compare the road silhouette with the path edge and measure one point of contact with the ground.*

- **Road silhouette vs. path edge**: Rising `32.00 m` above grade with twin `1.00 m`-tall red aviation bands (`y = 28.0..29.0 m` and `30.5..31.5 m`) above a `26.0 m` dark-steel collar ring, the paired `Stack1`/`Stack2` chimneys (`30.0 m` center-to-center) provide the primary long-distance industrial skyline landmark for Wendwater Laboratories (`17+ m` taller than the adjacent `14.7 m` process tanks and `15.3 m` halls). Walking up to the base at `1.65 m` eye height (`study-pharma_stack_current.jpg` right panel), the `12`-sided `2.40 m`-diameter steel cylinder meets a crisp `1.00 m`-tall octagonal concrete plinth (`r = 2.40 m`, `4.80 m` wide).
- **Measured ground contact**: The octagonal concrete plinth seats flush at exact **`y = 0.00`** with zero undercut or float, and the `2.40 m`-diameter steel flue shaft seats cleanly on top of the plinth at `y = 1.00 m` (`solid-colonly` fitted to both). On `wendwater_e3.tscn`, `Stack1` leaves **`25.2 m` clear** laterally to `Stack2` (`x = +15.0`) and **`13.1 m` clear** south to `Piperack1` (`z = +5.0`, `±1.5 m` legs).

## One thing worth keeping

- **Minimalist skyline anchor with crisp grounded plinth**: At `276` triangles, pairing a solid `4.8 m` octagonal concrete pedestal, `32 m` faceted steel shaft, dark collar band, and twin red upper warning stripes gives Wendwater a sharp distant silhouette and clean ground-level contact.

## Matching in-game check (Godot)

- Teleport to cell `-7,-83` (`wendwater_e3`), approach `Stack1` `(-15, 0, -12)` from the south pipe-rack apron at `1.65 m` eye height to confirm the octagonal concrete plinth rests flush at `y = 0.00` and the twin `32 m` red-banded stacks anchor the campus skyline cleanly.

## Missing evidence

- No live Godot in-engine screenshot of `wendwater_e3` was captured in this pass; assessment is based on the headless Blender 5.3.0 EEVEE render of `mods/base/models/pharma_stack.glb`, `art/pharma_works.py`, and `mods/base/blocks/wendwater_e3.tscn`.
