# Reserve Survey — `study-pharma_piperack`

- **Work key**: `study-pharma_piperack` (Reserve index row 55)
- **Live anchor verified**: cell `-10,-82` · block `base:wendwater_b2` (`region.json` turn `0`) · scene [`mods/base/blocks/wendwater_b2.tscn`](../../mods/base/blocks/wendwater_b2.tscn) · node `Piperack1` (`transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, 0.0, 0, -34.0)`)
- **Model & source**: `mods/base/models/pharma_piperack.glb` · [`art/pharma_works.py`](../../art/pharma_works.py) (lines 249–262) · git blob `bf1c1289768f374f97e917aae8b02a557e56bd59`
- **Mesh footprint**: `26,948 B` · `420` triangles (`pharma_piperack` `276` tris / 5 materials + `solid-colonly` `144` tris on all 12 legs) · bounds `40.30 × 3.40 × 6.75 m`
- **Reuse & references**: `12` live instances across Wendwater Laboratories (`wendwater_b2/b3/c2/c3/d3/e3/f2/f3/g2/g3/h2/h3.tscn`, 1 per works block); zero GDScript node-name references.
- **Proofs**: [current view](study-pharma_piperack_current.jpg) · [measured drawing](study-pharma_piperack_drawing.svg)
- **Verdict**: `keep` (grounded steel portal bents, `5.85 m` clear vehicle/human headroom, color-coded overhead process pipes)

## Direct answer to the Reserve question

> *Draw the working envelope and locate the nearest human contact or obstruction.*

- **Working envelope**: `pharma_piperack` spans `40.00 m` east–west (`x = -20.0..+20.0`, `40.30 m` over outer column flanges) on six dark-steel portal frames spaced every `8.00 m` (`7.70 m` clear longitudinal bay width between `0.30 × 0.30 m` legs). Each bent carries a `0.30 × 0.30 × 3.40 m` steel crossbeam centered at `y = 6.00 m` (`5.85 m` clear underside soffit), supporting five continuous color-coded process pipes along `y = 6.15..6.75 m` (steel `0.50 m`, yellow `0.36 m`, steel `0.60 m`, teal `0.30 m`, white `0.40 m`).
- **Nearest human contact / obstruction**: At grade (`y = 0.00`), the only obstructions are the twelve `0.30 × 0.30 m` solid steel legs (`solid-colonly` = `144` tris) paired `3.00 m` apart transversely (`z = ±1.50 m`, `2.70 m` clear width between legs under the rack). Overhead, the `5.85 m` crossbeam soffit clears a `1.75 m` pedestrian by **`+4.10 m`** and a `4.00 m` industrial lorry (`mrmc_lorry` / `pharma_trailer`) by **`+1.85 m`**.

## One thing worth keeping

- **Clean leg-only collision & generous lorry/walker clearance (`art/pharma_works.py:250-262`)**: Keeping `solid-colonly` strictly on the twelve grounded `0.30 × 0.30 m` steel columns (`y = 0.00..6.00`) lets both pedestrians and `4.0 m`-tall articulated lorries pass freely beneath all five `7.70 m`-wide portal bays while the five color-coded overhead pipes tie Wendwater's industrial skyline together at `420` total triangles.

## Matching in-game check (Godot)

- Teleport to cell `-10,-82` (`wendwater_b2`), walk north to `Piperack1` (`0, 0, -34`), walk both longitudinally under the `2.70 m` bent span and transversely through the `7.70 m` bays at `1.65 m` eye height, confirming solid leg collision, flush `y = 0.00` base contact, and clear `5.85 m` overhead headroom.

## Missing evidence

- No live Godot in-engine screenshot of `wendwater_b2` was captured in this pass; assessment is based on the headless Blender 5.3.0 EEVEE render of `mods/base/models/pharma_piperack.glb`, `art/pharma_works.py`, and `mods/base/blocks/wendwater_b2.tscn`.
