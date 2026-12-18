# Reserve Survey — `study-mrmc_van`

- **Work key**: `study-mrmc_van` (Reserve index row 65)
- **Live anchor verified**: cell `-73,3` · block `base:mrmc_b4` (`region.json` turn `0`) · scene [`mods/base/blocks/mrmc_b4.tscn`](../../mods/base/blocks/mrmc_b4.tscn) · node `Van1` (`transform = Transform3D(0.0, 0, 1.0, 0, 1, 0, -1.0, 0, 0.0, -14.0, 0.0, 26.0)`)
- **Model & source**: `mods/base/models/mrmc_van.glb` · [`art/mrmc.py`](../../art/mrmc.py) (lines 420–441) · git blob `f302daabae7014010f89d2aba9dbc0426c79bac4`
- **Mesh footprint**: `51,944 B` · `848` triangles (`mrmc_van` `836` tris / 10 materials + `solid-colonly` `12` tris single box `2.10 × 2.60 × 5.60 m`) · bounds `2.22 × 5.64 × 2.75 m`
- **Reuse & references**: `7` live instances (`3` in `mrmc_b4.tscn`, `3` in `mrmc_c4.tscn`, `1` in `mrmc_i3.tscn`); built by `tools/make_mrmc.py:62`; zero GDScript node-name references.
- **Proofs**: [current view](study-mrmc_van_current.jpg) · [measured drawing](study-mrmc_van_drawing.svg)
- **Verdict**: `keep` (grounded autonomous delivery van, tucked wheel arches, roof lidar dome, clean single-box collider, generous test-track clearance)

## Direct answer to the Reserve question

> *Draw the working envelope and locate the nearest human contact or obstruction.*

- **Working envelope**: `mrmc_van` spans `2.10 m` wide (`2.22 m` across side M emblems) × `5.60 m` long × `2.75 m` tall to top of the roof-mounted cylindrical lidar (`R = 0.30 m, y = 2.45..2.75 m`), carried on four `0.30 × 0.70 × 0.70 m` rubber wheels grounded at `y = 0.00` that tuck `0.25 m` cleanly into the `y = 0.45..2.45 m` white van body (zero floating gap). A single `2.10 × 2.60 × 5.60 m` `solid-colonly` box covers the full chassis.
- **Nearest human contact / obstruction**: On `mrmc_b4.tscn`, `Van1` sits centered on the `8.0 m`-wide oval test track at `(-14.0, 0, 26.0)` facing east, leaving **`2.95 m` clear tarmac on each flank** (`(8.00 - 2.10) / 2`) and **`16.5 m` longitudinal separation** behind `Robot1` (`6.0, 0, 26.0`). At `1.65 m` eye height, a viewer stands level with the corporate side emblem (`y = 1.80 m`) and dark sensor windscreen (`y = 1.55..2.25 m`), with the roof lidar visible at `2.75 m`.

## One thing worth keeping

- **Cohesive autonomous-vehicle storytelling without floating parts (`art/mrmc.py:420-441`)**: Omitting cab doors, adding a dark front sensor band, roof fairing, `12`-sided black roof lidar, rear amber beacon bar, and recessed wheels seated cleanly into the body (`y = 0.45..0.70` overlap) reads immediately as a driverless MRMC delivery van across all `7` live vehicles.

## Matching in-game check (Godot)

- Teleport to cell `-73,3` (`mrmc_b4`), walk out onto the south straight of `Track1` to `Van1` `(-14, 0, 26)` at `1.65 m` eye height, verify all four wheels contact the track tarmac cleanly (`y = 0.00`), check the `2.10 × 5.60 m` solid collider around the body, and confirm the roof lidar and side M emblem read clearly.

## Missing evidence

- No live Godot in-engine screenshot of `mrmc_b4` was captured in this pass; assessment is based on the headless Blender 5.3.0 EEVEE render of `mods/base/models/mrmc_van.glb`, `art/mrmc.py`, and `mods/base/blocks/mrmc_b4.tscn`.
