# Reserve Survey — `study-mrmc_assembly`

- **Work key**: `study-mrmc_assembly` (Reserve index row 72)
- **Live anchor verified**: cell `-70,1` · block `base:mrmc_e2` (`region.json` turn `0`) · scene [`mods/base/blocks/mrmc_e2.tscn`](../../mods/base/blocks/mrmc_e2.tscn) · node `Assembly1` (`transform = Transform3D(1.0, 0, 0.0, 0, 1, 0, -0.0, 0, 1.0, 0.0, 0.0, 35.0)`)
- **Model & source**: `mods/base/models/mrmc_assembly.glb` · [`art/mrmc.py`](../../art/mrmc.py) (lines 236–295) · git blob `f302daabae7014010f89d2aba9dbc0426c79bac4`
- **Mesh footprint**: `180,664 B` · `3,108` triangles (`mrmc_assembly` `2,748` tris / 15 materials + `solid-colonly` `360` tris covering perimeter walls with 4 open doorways, roof, 2 conveyor lines, 14 robot pedestals, and foreman's office) · bounds `90.60 × 71.10 × 12.65 m`
- **Reuse & references**: `4` live instances across `mrmc_e2`, `mrmc_e3`, `mrmc_f2`, `mrmc_f3`; built by `tools/make_mrmc.py:61`; zero GDScript node-name references.
- **Proofs**: [current view](study-mrmc_assembly_current.jpg) · [measured drawing](study-mrmc_assembly_drawing.svg)
- **Verdict**: `survey-done` (one demonstrated floating-fixture defect: all 32 overhead luminaire boxes hover `1.28 m` in mid-air beneath the roof soffit with zero suspension rods across all 4 walkable assembly halls)

## Direct answer to the Reserve question

> *Draw the working envelope and locate the nearest human contact or obstruction.*

- **Working envelope**: Inside the `90.0 × 70.0 × 12.0 m` walkable assembly hall (`4` open portals: `8.0 × 6.5 m` front roller bay at `x = -20`, `1.4 × 2.4 m` front staff door at `x = +10`, and twin `6.0 × 5.0 m` end doors at `x = ±45, z = -35`), two `70.0 m`-long conveyor lines run east–west along `z = -24.0` and `z = -46.0` (`1.40 m` wide, `0.90 m` tall solid beds), flanked on alternating sides by 14 yellow articulated robot arms on `1.20 × 1.20 × 0.80 m` solid bases (`bz = z ± 2.20 m`, reaching `±2.80 m` from each line centerline).
- **Nearest human contact / obstruction**: Three `2.40 m`-wide green pedestrian walkways edged in yellow paint run straight across the hall at `z = -14.0`, `z = -35.0`, and `z = -56.0` (`y = 0.11 m`, `10 cm` step up from external grade at the doorway onto the `0.10 m` painted floor). The tightest horizontal clearance beside a walkway is **`1.80 m`** between the south walkway's outer yellow line (`z = -12.80`) and the glazed foreman's office (`x = 26..38, z = -5..-11`), while the closest active robot pedestal (`z = -21.20`) sits **`6.00 m` clear** of the south walkway (`7.00 m` clear of the center aisle).

## Demonstrated problem (one thing to fix)

- **32 overhead fluorescent lamp boxes float `1.28 m` detached beneath the ceiling (`art/mrmc.py:261,265`)**: Line 261 places the flat roof slab at `a.box((0, AS_H + 0.2, -SHED_D / 2), (SHED_W + 0.4, 0.4, SHED_D + 0.4))` so the interior ceiling soffit sits at **`y = 12.00 m`** (`AS_H = 12.0`). Line 265 places four rows of eight `1.60 × 0.25 × 0.60 m` white lamp fixtures (`32` total) at `a.box((x, AS_H - 1.4, z), (1.6, 0.25, 0.6), m["white"])` (`y = 10.475..10.725 m`) with **zero ceiling drop rods, conduit stems, or trusses**. Every lamp hovers completely unsupported **`1.275 m` below the ceiling** in panel 2 of `study-mrmc_assembly_current.jpg` across all `4` walkable MRMC assembly halls.
- **Remedy (staged design note only)**: In `art/mrmc.py:265`, either mount the 32 luminaires flush to the ceiling soffit (`y = AS_H - 0.125 = 11.875 m`) or add paired vertical suspension rods (`0.04 × 1.30 × 0.04 m`) from each lamp box (`y = 10.725`) up into the `y = 12.00 m` roof deck.

## Matching in-game check (Godot)

- Teleport to cell `-70,1` (`mrmc_e2`), walk through the open `8 × 6.5 m` front roller bay (`x = -20, z = +35`) onto the south green walkway at `1.65 m` eye height and look up toward the ceiling (`y = 10.5..12.0 m`) to verify all 32 white luminaire boxes floating disconnected `1.28 m` below the roof soffit.

## Missing evidence

- No live Godot in-engine screenshot of `mrmc_e2` was captured in this pass; assessment is based on the headless Blender 5.3.0 EEVEE render of `mods/base/models/mrmc_assembly.glb`, `art/mrmc.py`, and `mods/base/blocks/mrmc_e2.tscn`.
