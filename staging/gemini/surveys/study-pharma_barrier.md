# Reserve Survey — `study-pharma_barrier`

- **Work key**: `study-pharma_barrier` (Reserve index row 74)
- **Live anchor verified**: cell `-72,0` · block `base:mrmc_c1` (`region.json` turn `0`) · scene [`mods/base/blocks/mrmc_c1.tscn`](../../mods/base/blocks/mrmc_c1.tscn) · node `Barrier1` (`transform = Transform3D(-1.0, 0, 0.0, 0, 1, 0, -0.0, 0, -1.0, 4.5, 0.0, -38.0)`)
- **Model & source**: `mods/base/models/pharma_barrier.glb` · [`art/pharma_works.py`](../../art/pharma_works.py) (lines 284–293) · git blob `bf1c1289768f374f97e917aae8b02a557e56bd59`
- **Mesh footprint**: `8,808 B` · `108` triangles (`pharma_barrier` `108` tris / 4 materials; visual-only `solid_name=None`, NO collider so traffic/walkers are not deadlocked at a static lowered boom) · bounds `6.80 × 0.60 × 1.15 m`
- **Reuse & references**: `4` live instances across `mrmc_c1`, `mrmc_j2`, `wendwater_e1`, and `wendwater_i1`; also mapped in `tools/make_mrmc.py:64` and `tools/make_prison.py:76`; zero GDScript node-name references.
- **Proofs**: [current view](study-pharma_barrier_current.jpg) · [measured drawing](study-pharma_barrier_drawing.svg)
- **Verdict**: `survey-done` (one demonstrated floating-boom defect: a `0.20 m` open air gap separates the `6.0 m` striped boom from its pedestal housing cap across all 4 live barriers)

## Direct answer to the Reserve question

> *Measure the narrowest passage and trace what a traveller can see on both sides.*

- **Narrowest passage**: On `mrmc_c1.tscn` (MRMC lorry gate), `Barrier1` is rotated `180°` at `(4.5, 0, -38.0)`: its `0.60 m`-wide yellow pedestal sits at `x = +4.50 m` and its `6.00 m` striped boom extends west to the tip rest post at `x = -1.80 m` (`6.30 m` center-to-center gate bay, boom centerline at `y = 1.00 m`). Because `pharma_barrier` is visual-only (`solid_name=None`), vehicles and walkers can pass the lowered arm; even treating the boom as a visual boundary, an open **`~7.0 m` clear apron gap** remains between the rest post (`x = -1.80`) and the east face of `Hut1` (`x = -12.0, z = -40.0`), while the gated lane provides **`6.00 m` clear vehicle width**.
- **Sightlines on both sides at `1.65 m` eye height**: Because the barrier cap peaks at `y = 1.15 m` (`0.50 m` below `1.65 m` eye height), a traveller approaching from the north road sees cleanly over the striped boom into `Yard1`, `Lorry1`, and `Hut1`, and leaving the yard has unobstructed sightlines across the perimeter road.

## Demonstrated problem (one thing to fix)

- **Boom arm detached `0.20 m` in mid-air from the barrier housing (`art/pharma_works.py:287,289`)**: Line 287 builds the dark-steel housing cap centered at `x = 0.0` with width `0.60 m` (`x = -0.30..+0.30 m`). However, line 289 places the first `1.00 m` red boom segment at `r.box((0.5 + k + 0.5, 1.0, 0), (1.0, 0.12, 0.12), ...)` — centered at `x = 1.00 m`, so the boom begins at **`x = +0.50 m`** instead of `+0.30 m`. This leaves a **`0.20 m` open daylight gap (`x = +0.30..+0.50 m`)** with zero pivot hinge or arm stub connecting the boom to its housing, clearly visible in panel 1 of `study-pharma_barrier_current.jpg` across all `4` live instances.
- **Remedy (staged design note only)**: In `art/pharma_works.py:289`, start the boom inside the housing cap (`x_center = 0.3 + k + 0.5` or add a `0.30 m` dark-steel pivot hub spanning `x = 0.25..0.55 m`) so the boom arm connects solidly to its motor housing.

## Matching in-game check (Godot)

- Teleport to cell `-72,0` (`mrmc_c1`), walk up to `Barrier1` `(4.5, 0, -38)` at `1.65 m` eye height and look directly at the junction between the grey pedestal cap and the first red boom stripe (`y = 1.00 m`) to verify the `20 cm` open air gap separating the boom from the housing.

## Missing evidence

- No live Godot in-engine screenshot of `mrmc_c1` was captured in this pass; assessment is based on the headless Blender 5.3.0 EEVEE render of `mods/base/models/pharma_barrier.glb`, `art/pharma_works.py`, and `mods/base/blocks/mrmc_c1.tscn`.
