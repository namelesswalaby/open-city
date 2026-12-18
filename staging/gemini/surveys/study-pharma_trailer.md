# Reserve Survey — `study-pharma_trailer`

- **Work key**: `study-pharma_trailer` (Reserve index row 69)
- **Live anchor verified**: cell `-3,-82` · block `base:wendwater_i2` (`region.json` turn `0`) · scene [`mods/base/blocks/wendwater_i2.tscn`](../../mods/base/blocks/wendwater_i2.tscn) · node `Trailer1` (`transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, -24.0, 0, -2.0)`)
- **Model & source**: `mods/base/models/pharma_trailer.glb` · [`art/pharma_works.py`](../../art/pharma_works.py) (lines 356–374) · git blob `bf1c1289768f374f97e917aae8b02a557e56bd59`
- **Mesh footprint**: `16,212 B` · `216` triangles (`pharma_trailer` `204` tris / 6 materials + `solid-colonly` `12` tris single box `2.55 × 4.00 × 16.50 m`) · bounds `2.59 × 16.58 × 4.00 m`
- **Reuse & references**: `6` live instances across `wendwater_i2.tscn` (`3`) and `wendwater_i3.tscn` (`3`); zero GDScript node-name references.
- **Proofs**: [current view](study-pharma_trailer_current.jpg) · [measured drawing](study-pharma_trailer_drawing.svg)
- **Verdict**: `survey-done` (one demonstrated floating-body defect: the `12.5 m` white trailer box hovers `0.25 m` detached above the chassis rail across all 6 live Wendwater trailers)

## Direct answer to the Reserve question

> *Locate the public approach or operating point and measure its tightest clearance at human height.*

- **Operating point & approach**: On `wendwater_i2.tscn`, three parked articulated trailers (`Trailer1` at `x = -24.0, z = -2.0`, `Trailer2` at `x = -4.0, z = -2.0`, `Trailer3` at `x = +22.0, z = +4.0`) stand on the `90 × 40 m` concrete lorry yard (`Yard1`), each occupying a `2.55 × 16.50 × 4.00 m` solid collision box facing south (`+Z`).
- **Tightest clearance at human height**: Between `Trailer1` (`x = -24.0`) and `Trailer2` (`x = -4.0`) lies a **`17.45 m` clear side aisle** (`20.00 m` center-to-center minus `2.55 m` trailer width), and **`23.45 m` clear** between `Trailer2` and `Trailer3`. Walking up to the driver cab or trailer flank at `1.65 m` eye height, the viewer looks directly across the teal side stripe (`y = 1.60 m`) and straight through the open `0.25 m` daylight slot separating the floating trailer box from its chassis (`y = 1.05..1.30 m`).

## Demonstrated problem (one thing to fix)

- **`12.5 m` white box trailer floats `0.25 m` above the chassis rail and axles (`art/pharma_works.py:362,369`)**: Identical to `mrmc_lorry` (row 64), line 362 places the steel chassis rail at `y = 0.75..1.05 m` (`center y = 0.90, height = 0.30`) and line 365 tops all ten wheels at `y = 1.00 m`. However, line 369 places the `12.50 m`-long white box at `l.box((0, 2.65, -1.5), (TR_W, 2.7, TR_LEN - 4.0))`, spanning **`y = 1.30..4.00 m`** — leaving a continuous **`0.25 m` tall open daylight gap (`y = 1.05..1.30 m`)** along the full `12.50 m` trailer length with zero fifth-wheel kingpin, crossmembers, or rear axle suspension bolsters. Daylight cuts cleanly under the floating box in both panels of `study-pharma_trailer_current.jpg` across all `6` live Wendwater trailers.
- **Remedy (staged design note only)**: In `art/pharma_works.py:369`, drop the trailer floor to `y = 1.05 m` (`center y = 2.525, height = 2.95 m`) or add solid `0.25 m` subframe/bolster rails (`y = 1.00..1.30 m`) over the rear tridem axles and fifth-wheel hitch so the trailer rests physically on its frame.

## Matching in-game check (Godot)

- Teleport to cell `-3,-82` (`wendwater_i2`), walk between `Trailer1` (`x = -24`) and `Trailer2` (`x = -4`) at `1.65 m` eye height and look along the side of the trailer at `y = 1.15 m` to confirm the continuous `25 cm` daylight slot under the floating white trailer body.

## Missing evidence

- No live Godot in-engine screenshot of `wendwater_i2` was captured in this pass; assessment is based on the headless Blender 5.3.0 EEVEE render of `mods/base/models/pharma_trailer.glb`, `art/pharma_works.py`, and `mods/base/blocks/wendwater_i2.tscn`.
