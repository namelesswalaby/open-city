# Reserve Survey — `study-pharma_yard`

- **Work key**: `study-pharma_yard` (Reserve index row 62)
- **Live anchor verified**: cell `-73,0` · block `base:mrmc_b1` (`region.json` turn `0`) · scene [`mods/base/blocks/mrmc_b1.tscn`](../../mods/base/blocks/mrmc_b1.tscn) · node `Yard1` (`transform = Transform3D(1.0, 0, 0.0, 0, 1, 0, -0.0, 0, 1.0, 0.0, 0.0, 6.0)`)
- **Model & source**: `mods/base/models/pharma_yard.glb` · [`art/pharma_works.py`](../../art/pharma_works.py) (lines 343–351) · git blob `bf1c1289768f374f97e917aae8b02a557e56bd59`
- **Mesh footprint**: `10,724 B` · `156` triangles (`pharma_yard` `156` tris / 3 materials: `concrete`, `concrete_joint`, `yellow`; visual-only `solid_name=None`) · bounds `90.00 × 40.00 × 0.045 m`
- **Reuse & references**: `8` live instances across `mrmc_b1/c1/d1/e1/j2.tscn` (`5`) and `wendwater_i1/i2/i3.tscn` (`3`); built by `tools/make_mrmc.py:64`; zero GDScript node-name references.
- **Proofs**: [current view](study-pharma_yard_current.jpg) · [measured drawing](study-pharma_yard_drawing.svg)
- **Verdict**: `keep` (clean `156`-tri `90 × 40 m` concrete lorry apron with `10 m` expansion grid, yellow dock-edge warning line, and generous articulated-lorry turning room)

## Direct answer to the Reserve question

> *Draw the vehicle sweep and nearest pedestrian crossing with the tightest clearance.*

- **Vehicle sweep**: The `90.0 × 40.0 m` concrete apron (`x = -45..+45`, `z = -20..+20`, raised cleanly `0.005..0.035 m` above grade with `10.0 × 10.0 m` poured-slab expansion joints) gives a `16.5 m`-long articulated lorry (`mrmc_lorry` / `pharma_trailer`) **`40.0 m` of clear turning & backing depth** — exceeding a `~25 m` full-lock turnaround circle by **`+15.0 m`** with zero interior bollards or obstructions.
- **Nearest pedestrian crossing & tightest clearance**: Inside the fenced MRMC/Wendwater freight compound (`mrmc_b1.tscn`), `Yard1` is a dedicated heavy-vehicle loading apron separated from public roads by `mrmc_fence`; pedestrians enter along the perimeter edge behind the `0.20 m`-wide yellow safety line (`z = +19.0 m`, `1.00 m` inset from the south edge), leaving **`39.0 m` clear freight space** north of the safety line.

## One thing worth keeping

- **Disciplined `156`-tri heavy-apron texture rhythm (`art/pharma_works.py:343-351`)**: Scoring the `90 × 40 m` concrete slab into `10 × 10 m` poured-bay expansion joints (`0.08 m` wide, `+0.005 m` proud so they never z-fight) plus a crisp `0.20 m` yellow dock-edge safety stripe breaks up a huge industrial apron visually at minimal geometry cost across all `8` live yards.

## Matching in-game check (Godot)

- Teleport to cell `-73,0` (`mrmc_b1`), walk out onto `Yard1` `(0, 0, 6)` next to the parked `mrmc_lorry`, verify the `0.035 m` slab sits cleanly on `y = 0.00` without z-fighting the block ground plane, and confirm the `10 m` joint grid and yellow edge stripe read sharply at `1.65 m` eye height.

## Missing evidence

- No live Godot in-engine screenshot of `mrmc_b1` was captured in this pass; assessment is based on the headless Blender 5.3.0 EEVEE render of `mods/base/models/pharma_yard.glb`, `art/pharma_works.py`, and `mods/base/blocks/mrmc_b1.tscn`.
