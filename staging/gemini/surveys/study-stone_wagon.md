# Reserve Survey — `study-stone_wagon`

- **Work key**: `study-stone_wagon` (Reserve index row 81)
- **Live anchor verified**: cell `74,53` · block `base:quarry_crusher` (`region.json` turn `0`) · scene [`mods/base/blocks/quarry_crusher.tscn`](../../mods/base/blocks/quarry_crusher.tscn) · node `Wagon1` (`transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, 28.0, 0, 0.0)`)
- **Model & source**: `mods/base/models/stone_wagon.glb` · [`art/quarry_works.py`](../../art/quarry_works.py) (lines 355–372) · git blob `278e18d9648746407ae54b212e01690eac36ad06`
- **Mesh footprint**: `21,528 B` · `324` triangles (`stone_wagon` `300` tris / 4 materials + `solid-colonly` `24` tris covering the steel chassis and stone tub) · bounds `2.40 × 5.00 × 2.12 m`
- **Reuse & references**: `3` live instances lined along the `quarry_crusher.tscn` rail siding (`Wagon1` at `z = 0.0`, `Wagon2` at `z = -13.0`, `Wagon3` at `z = -18.5`, all at `x = +28.0`); built by `tools/make_quarry_works.py:291`; zero GDScript node-name references.
- **Proofs**: [current view](study-stone_wagon_current.jpg) · [measured drawing](study-stone_wagon_drawing.svg)
- **Verdict**: `survey-done` (one demonstrated floating-tub defect: the `4.20 m` steel stone tub floats `2.5 cm` detached above the underframe, with wheels hovering `2 cm` off grade across all 3 live quarry wagons)

## Direct answer to the Reserve question

> *Draw the working envelope and locate the nearest human contact or obstruction.*

- **Working envelope**: `stone_wagon` occupies a `2.40 m` wide (across side bracing ribs) × `5.00 m` long (over buffer couplings; `4.60 m` chassis length) × `2.12 m` high standard-gauge rail mineral wagon envelope (`solid-colonly` covering chassis and `2.30 × 4.20 m` tub).
- **Nearest human contact / obstruction**: On `quarry_crusher.tscn`, three wagons stand along the siding (`x = +28.0`): `Wagon1` (`z = 0.0`) sits directly beneath `Crusher` `(28.0, 0, 0.0)` beside `LoadingBank` `(28.0, 0, 0.0)`, while `Wagon2` (`z = -13.0`) and `Wagon3` (`z = -18.5`) sit north along the spur with only a **`0.50 m` buffer-to-buffer coupling gap** between `Wagon2` (`z = -15.50`) and `Wagon3` (`z = -16.00`) — tightest pedestrian pinch along the siding (`8.00 m` clear gap between `Wagon1` and `Wagon2`). Walking beside the siding at `1.65 m` eye height, the viewer stands right at mid-tub height (`y = 0.90..2.10 m`) looking directly into the continuous horizontal gap between the floating tub and its steel chassis.

## Demonstrated problem (one thing to fix)

- **Steel stone tub floats `2.5 cm` detached above the chassis frame (`art/quarry_works.py:357,364`)**: Line 357 places the steel underframe at `wg.box((0, 0.75, 0), (1.6, 0.25, WAGON_LEN), m["steel"], solid=True)` (`y = 0.625..0.875 m`), while line 364 places the `2.30 × 4.20 m` dark-green stone tub slab starting at **`y = 0.90 m`** (`0.90..2.10 m`) with zero crossbearers or bolsters spanning `y = 0.875..0.90 m`. In addition, lines 360–361 place all four `0.72 m` wheels centered at `y = 0.38 m` (`y = 0.02..0.74 m`), leaving them hovering `2 cm` off grade (`y = 0.00`). A crisp bright **`2.5 cm` daylight slot** shines continuously beneath the floating wagon tub in panel 2 of `study-stone_wagon_current.jpg` across all `3` live quarry wagons.
- **Remedy (staged design note only)**: In `art/quarry_works.py:360,364`, seat the tub base directly onto the chassis at `y = 0.86 m` (`1.5 cm` overlap into the `y = 0.875 m` underframe) and lower the four wheel centers from `y = 0.38 m` to `y = 0.36 m` so every wheel rests flush at `y = 0.00`.

## Matching in-game check (Godot)

- Teleport to cell `74,53` (`quarry_crusher`), walk alongside `Wagon2` `(28, 0, -13)` and `Wagon3` `(28, 0, -18.5)` at `0.90 m`–`1.65 m` eye height to confirm the continuous `2.5 cm` daylight slot under the green steel tub and the `0.50 m` coupling pinch between wagons.

## Missing evidence

- No live Godot in-engine screenshot of `quarry_crusher` was captured in this pass; assessment is based on the headless Blender 5.3.0 EEVEE render of `mods/base/models/stone_wagon.glb`, `art/quarry_works.py`, and `mods/base/blocks/quarry_crusher.tscn`.
