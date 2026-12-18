# Reserve Survey — `study-mrmc_lorry`

- **Work key**: `study-mrmc_lorry` (Reserve index row 64)
- **Live anchor verified**: cell `-73,0` · block `base:mrmc_b1` (`region.json` turn `0`) · scene [`mods/base/blocks/mrmc_b1.tscn`](../../mods/base/blocks/mrmc_b1.tscn) · node `Lorry1` (`transform = Transform3D(0.0, 0, 1.0, 0, 1, 0, -1.0, 0, 0.0, -26.0, 0.0, 4.0)`)
- **Model & source**: `mods/base/models/mrmc_lorry.glb` · [`art/mrmc.py`](../../art/mrmc.py) (lines 443–460) · git blob `f302daabae7014010f89d2aba9dbc0426c79bac4`
- **Mesh footprint**: `49,740 B` · `816` triangles (`mrmc_lorry` `804` tris / 9 materials + `solid-colonly` `12` tris single box `2.55 × 4.00 × 16.50 m`) · bounds `2.745 × 16.58 × 4.00 m`
- **Reuse & references**: `7` live instances across `mrmc_b1.tscn` (`2`), `mrmc_d1.tscn` (`2`), `mrmc_e1.tscn` (`2`), and `mrmc_c1.tscn` (`1`); built by `tools/make_mrmc.py:62`; zero GDScript node-name references.
- **Proofs**: [current view](study-mrmc_lorry_current.jpg) · [measured drawing](study-mrmc_lorry_drawing.svg)
- **Verdict**: `survey-done` (one demonstrated floating-body defect: the `12.5 m` navy trailer box hovers `0.25 m` above the chassis beam across all 7 live lorries)

## Direct answer to the Reserve question

> *Draw the working envelope and locate the nearest human contact or obstruction.*

- **Working envelope**: `mrmc_lorry` occupies a `2.55 m` wide (`2.745 m` across side corporate emblems) × `16.50 m` long × `4.00 m` high articulated freight envelope carried on five axles (ten `0.45 × 1.00 × 1.00 m` wheels grounded at `y = 0.00`), wrapped in a single `2.55 × 4.00 × 16.50 m` `solid-colonly` collision box.
- **Nearest human contact / obstruction**: On `mrmc_b1.tscn`, `Lorry1` sits parked facing east on the `90 × 40 m` concrete apron (`Yard1`) at `(-26.0, 0, 4.0)` with `Lorry2` at `(22.0, 0, 14.0)` — leaving **`31.5 m` longitudinal separation** between lorries and **`16.7 m` north / `20.7 m` south clear apron** around `Lorry1`. At `1.65 m` eye height, a walker standing alongside the lorry looks directly at the lower amber trailer stripe (`y = 1.50 m`) and directly into the gap between chassis and trailer underside (`y = 1.05..1.30 m`).

## Demonstrated problem (one thing to fix)

- **`12.5 m` navy box trailer floats `0.25 m` detached in mid-air above the chassis rail (`art/mrmc.py:447,454`)**: The steel chassis beam spans `y = 0.75..1.05 m` (`center y = 0.90, height = 0.30`, line 447) and the rear wheels top out at `y = 1.00 m` (line 450). However, line 454 places the `12.50 m`-long navy trailer box at `l.box((0, 2.65, -1.5), (TR_W, 2.7, TR_LEN - 4.0))`, spanning **`y = 1.30..4.00 m`** — leaving a continuous **`0.25 m` tall open daylight gap (`y = 1.05..1.30 m`)** running the full `12.50 m` length between the trailer body and the chassis/wheels with zero fifth-wheel kingpin, crossmembers, or suspension struts. Daylight shines straight underneath the floating trailer box in both panels of `study-mrmc_lorry_current.jpg` across all `7` live MRMC lorries (identical bug in `pharma_trailer`).
- **Remedy (staged design note only)**: In `art/mrmc.py:454`, lower the trailer box bottom to `y = 1.05 m` (`center y = 2.525, height = 2.95 m`) or add a `0.25 m`-tall steel subframe/bogie bolster (`y = 1.00..1.30 m`) directly over the rear axles and fifth-wheel coupling so the trailer seats solidly on its chassis.

## Matching in-game check (Godot)

- Teleport to cell `-73,0` (`mrmc_b1`), walk up to the side of `Lorry1` `(-26, 0, 4)` at `1.65 m` eye height and crouch/look along `y = 1.15 m` to verify the continuous `25 cm` daylight slot separating the floating navy box trailer from the chassis beam and rear axles.

## Missing evidence

- No live Godot in-engine screenshot of `mrmc_b1` was captured in this pass; assessment is based on the headless Blender 5.3.0 EEVEE render of `mods/base/models/mrmc_lorry.glb`, `art/mrmc.py`, and `mods/base/blocks/mrmc_b1.tscn`.
