# Reserve Survey — `study-quarry_lorry`

- **Work key**: `study-quarry_lorry` (Reserve index row 80)
- **Live anchor verified**: cell `76,55` · block `base:quarry_slip` (`region.json` turn `0`) · scene [`mods/base/blocks/quarry_slip.tscn`](../../mods/base/blocks/quarry_slip.tscn) · node `DrownedLorry` (`transform = Transform3D(1, 0, 0, 0, 0.99504, -0.09950, 0, 0.09950, 0.99504, 0.0, 0, 15.0)`)
- **Model & source**: `mods/base/models/quarry_lorry.glb` · [`art/quarry_works.py`](../../art/quarry_works.py) (lines 424–446) · git blob `278e18d9648746407ae54b212e01690eac36ad06`
- **Mesh footprint**: `20,708 B` · `276` triangles (`quarry_lorry` `264` tris / 8 materials + `solid-colonly` `12` tris single box `2.50 × 2.90 × 8.20 m`) · bounds `2.55 × 8.325 × 2.90 m`
- **Reuse & references**: `3` live instances across `quarry_slip.tscn` (`1`: `DrownedLorry`, pitched 1-in-10 down the boat slip) and `quarry_yard.tscn` (`2`); built by `tools/make_quarry_pit.py:331` and `tools/make_quarry_works.py:304`; zero GDScript node-name references.
- **Proofs**: [current view](study-quarry_lorry_current.jpg) · [measured drawing](study-quarry_lorry_drawing.svg)
- **Verdict**: `survey-done` (one demonstrated floating-body defect: the `5.90 m`-long steel tipper body hovers `0.05 m` detached above the chassis rail and rear axles across all 3 live quarry lorries)

## Direct answer to the Reserve question

> *Draw the working envelope and locate the nearest human contact or obstruction.*

- **Working envelope**: `quarry_lorry` occupies a `2.50 m` wide (`2.55 m` across side cab windows) × `8.20 m` long × `2.90 m` high three-axle tipper envelope (`1.10 m`-tall wheels grounded cleanly at `y = 0.00`), enclosed by a single `2.50 × 2.90 × 8.20 m` `solid-colonly` collision box.
- **Nearest human contact / obstruction**: On `quarry_slip.tscn`, `DrownedLorry` sits centered on the `8.00 m`-wide concrete slipway (`Slip`, `x = -4.0..+4.0`) at `(0, 0, 15.0)`, pitched 1-in-10 down into the flooded Sump so its cab roof and upper tipper emerge near the waterline (`2.75 m` clear concrete slipway on each side of the `2.50 m` hull). On `quarry_yard.tscn`, two dry-land instances park on the gravel yard where a walker at `1.65 m` eye height stands directly beside the ochre tipper wall (`y = 1.15..2.70 m`) and looks straight through the horizontal air slot underneath it (`y = 1.10..1.15 m`).

## Demonstrated problem (one thing to fix)

- **`5.90 m` tipper bed floats `0.05 m` detached above the steel chassis rail (`art/quarry_works.py:430,442`)**: Line 430 places the `1.00 m`-wide steel chassis rail at `l.box((0, 0.95, 0), (1.0, 0.3, LORRY_LEN - 0.4), m["steel"])`, spanning `y = 0.80..1.10 m`, and line 433 tops all six wheels at `y = 1.10 m`. However, line 442 starts the `5.90 m`-long ochre tipper body slab at **`y = 1.15 m`** (`1.15..2.70 m`) with zero tipping subframe, pivot hinges, or crossbearers bridging `y = 1.10..1.15 m`. A continuous bright **`5 cm` horizontal daylight slot** cuts cleanly all the way beneath the floating tipper bed in panel 2 of `study-quarry_lorry_current.jpg` across all `3` live quarry lorries.
- **Remedy (staged design note only)**: In `art/quarry_works.py:442`, lower the tipper body slab bottom from `y = 1.15 m` to `y = 1.08 m` (seating `2 cm` cleanly into the `y = 1.10 m` chassis rail) or add two longitudinal subframe rails (`y = 1.08..1.16 m`) underneath the bed.

## Matching in-game check (Godot)

- Teleport to cell `76,55` (`quarry_slip`, or `quarry_yard` for the two dry-land parked lorries), walk alongside the tipper bed at `1.15 m`–`1.65 m` eye height to verify the continuous `5 cm` daylight gap separating the ochre tipper body from the grey chassis rail and rear tandem wheels.

## Missing evidence

- No live Godot in-engine screenshot of `quarry_slip` or `quarry_yard` was captured in this pass; assessment is based on the headless Blender 5.3.0 EEVEE render of `mods/base/models/quarry_lorry.glb`, `art/quarry_works.py`, and `mods/base/blocks/quarry_slip.tscn`.
