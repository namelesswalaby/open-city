# Reserve Survey — `study-pharma_car_park`

- **Work key**: `study-pharma_car_park` (Reserve index row 50)
- **Live anchor verified**: cell `-68,0` · block `base:mrmc_g1` (`region.json` turn `0`) · scene [`mods/base/blocks/mrmc_g1.tscn`](../../mods/base/blocks/mrmc_g1.tscn) · node `CarPark1` (`transform = Transform3D(1.0, 0, 0.0, 0, 1, 0, -0.0, 0, 1.0, 0.0, 0.0, -20.0)`)
- **Model & source**: `mods/base/models/pharma_car_park.glb` · [`art/pharma_works.py`](../../art/pharma_works.py) · git blob `bf1c1289768f374f97e917aae8b02a557e56bd59`
- **Mesh footprint**: `91,784 B` · `1,656` triangles (`pharma_car_park` `1,656` tris / 3 materials, visual-only `solid_name=None`) · bounds `90.00 × 40.00 × 0.045 m`
- **Reuse & references**: `18` live instances across 10 scenes (`mrmc_g1/h1/i1/i2/i4`, `wendwater_b1/c1/d1/f1/g1`); built by `tools/make_mrmc.py:64` and `tools/make_prison.py:74`; zero GDScript node-name references.
- **Proofs**: [current view](study-pharma_car_park_current.jpg) · [measured drawing](study-pharma_car_park_drawing.svg)
- **Verdict**: `survey-done` (zero pedestrian crossing across 84 m unbroken stall rows + `Lamp1`/`Lamp2` planted inside active stalls on `mrmc_g1.tscn`)

## Direct answer to the Reserve question

> *Draw the vehicle sweep and nearest pedestrian crossing with the tightest clearance.*

- **Vehicle sweep**: Each `90.0 × 40.0 m` tarmac lot lays out four east–west rows of `2.60 × 5.00 m` stalls (`x = -42.0..+42.0`, `32` bays per row = `128` stalls per lot) separated by two **`7.70 m`** wide driving aisles (`z = -15.0..-7.3` and `+7.3..+15.0`), giving comfortable clearance for a `4.6 m` passenger car's `~6.0 m` 90° turning sweep (`+1.7 m` margin) and `3.0 m` end turnaround aprons (`x = ±42..±45`).
- **Nearest pedestrian crossing & tightest clearance**: There is **no marked pedestrian crossing or walkway** anywhere across the `84.0 m`-long unbroken stall rows or `80.0 m` N–S span of paired lots (`CarPark1` + `CarPark2` in `mrmc_g1.tscn`). Meanwhile, the `5.00 m` central strip (`z = -2.5..+2.5`) between the two inner bay rows carries a single roadway yellow centreline (`art/pharma_works.py:339`) instead of a zebra crossing or safe walkway — narrower than a `6.0 m` turning sweep yet styled like a two-way lane.

## Demonstrated problem (one thing to fix)

- **Unbroken `84 m` bays with zero pedestrian crossing, ambiguous `5.0 m` yellow-striped middle gap, and live lamp poles inside stalls (`art/pharma_works.py:332-339` & `mrmc_g1.tscn:29-35`)**:
  1. **Zero pedestrian crossing**: Across `90 × 40 m` (`128` bays; `256` bays where doubled on `mrmc_g1`), pedestrians walking from parked cars toward the works gatehouse must weave between `84 m` of unbroken nose-to-nose stalls with zero painted zebra crossings or marked walkways.
  2. **Live pole-in-bay obstruction (`mrmc_g1.tscn:29-35`)**: Because `CarPark1` (`z = -20.0`) and `CarPark2` (`z = +20.0`) meet nose-to-nose at `z = 0.0`, `Lamp1` (`-40.0, 0, 0.0`) and `Lamp2` (`+40.0, 0, 0.0`) sit directly inside the outer parking bays (`x = ±40.0` within the `x = -42.0..+42.0` bay range) instead of inside the `x = ±43.5` apron margin.
- **Remedy (staged design note only)**: In `art/pharma_works.py:332-339`, convert the `5.0 m` middle gap (`z = -2.5..+2.5`) into a cross-hatched pedestrian walkway (or butt the inner bays nose-to-nose and add a marked `2.4 m` central N–S zebra crossing at `x = 0`), and on `mrmc_g1` shift `Lamp1`/`Lamp2` out to `x = ±44.0` clear of the stalls.

## Matching in-game check (Godot)

- Teleport to cell `-68,0` (`mrmc_g1`), walk to `(-40, 0, 0)` and `(+40, 0, 0)` to confirm `Lamp1`/`Lamp2` stand directly on the painted stall boundary inside the `CarPark1`/`CarPark2` bay rows, and inspect the `5.0 m` yellow-striped central gap (`z = -20`) between inner bay rows.

## Missing evidence

- No live Godot in-engine screenshot of `mrmc_g1` was captured in this pass; assessment is based on the headless Blender 5.3.0 EEVEE render of `mods/base/models/pharma_car_park.glb`, `art/pharma_works.py`, and `mods/base/blocks/mrmc_g1.tscn`.
