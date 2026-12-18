# Reserve Survey — `study-mrmc_hut`

- **Work key**: `study-mrmc_hut` (Reserve index row 85)
- **Live anchor verified**: cell `-72,0` · block `base:mrmc_c1` (`region.json` turn `0`) · scene [`mods/base/blocks/mrmc_c1.tscn`](../../mods/base/blocks/mrmc_c1.tscn) · node `Hut1` (`transform = Transform3D(-1.0, 0, 0.0, 0, 1, 0, -0.0, 0, -1.0, -12.0, 0.0, -40.0)`)
- **Model & source**: `mods/base/models/mrmc_hut.glb` · [`art/mrmc.py`](../../art/mrmc.py) (lines 464–476) · git blob `f302daabae7014010f89d2aba9dbc0426c79bac4`
- **Mesh footprint**: `12,636 B` · `144` triangles (`mrmc_hut` `108` tris / 7 materials + `solid-colonly` `36` tris covering the concrete plinth, grey dado, and glazing box) · bounds `5.05 × 3.80 × 3.25 m`
- **Reuse & references**: `2` live instances (`mrmc_c1.tscn`, `mrmc_j2.tscn`); built by `tools/make_mrmc.py:63`; lit after dark via `NightGlass`; zero GDScript node-name references.
- **Proofs**: [current view](study-mrmc_hut_current.jpg) · [measured drawing](study-mrmc_hut_drawing.svg)
- **Verdict**: `survey-done` (one demonstrated floating-prop defect: the corner security camera box hovers `10 cm` east and `5 cm` forward of the hut corner in mid-air with zero bracket across both live MRMC guard huts)

## Direct answer to the Reserve question

> *Locate the public approach or operating point and measure its tightest clearance at human height.*

- **Operating point & approach**: On `mrmc_c1.tscn`, `Hut1` stands at `(-12.0, 0, -40.0)` rotated `180°` so its glazed front counter window (`4.20 m` wide, glass sill `y = 1.20..2.80 m`) faces north (`-Z`) toward arriving lorries at the works gate. The concrete base plinth (`4.60 × 3.40 × 0.30 m`) seats flush at `y = 0.00`, and the `5.00 × 3.80 m` overhanging navy-and-amber flat roof (`y = 2.80..3.25 m`) provides `1.15 m` clear overhead clearance above `1.65 m` eye height.
- **Tightest clearance at human height**: Between the east roof edge of `Hut1` (`x = -9.50 m`) and the west tip-rest post of `Barrier1` (`x = -1.80 m`) lies **`7.70 m` clear apron** (`~7.0 m` past the floating camera box); behind `Hut1` (`z = -36.6 m`) lies **`20+ m` clear tarmac** to `Yard1`. Walking right up to the glazed security window (`y = 1.20..2.80 m`), a driver or pedestrian at `1.65 m` eye height stands eye-to-eye with the floating corner camera (`y = 1.45..1.75 m`).

## Demonstrated problem (one thing to fix)

- **Corner security camera box floats detached in mid-air with zero mounting bracket (`art/mrmc.py:469-474`)**: The hut's glazing box spans `x = -2.10..+2.10 m, z = -3.00..0.00 m` and the front-east steel mullion spans `x = +2.05..+2.15 m, z = -0.01..+0.05 m` (line 471). Line 474 places the `0.30 × 0.30 × 0.20 m` dark-steel camera box at `h.box((2.4, 1.6, 0.2), (0.3, 0.3, 0.2), m["steel_dark"])`, occupying **`x = +2.25..+2.55 m, z = +0.10..+0.30 m`**. This leaves a clean **`0.10 m` (`10 cm`) air gap in X** and **`0.05 m` (`5 cm`) air gap in Z** (`11.2 cm` diagonal gap) between the corner mullion and the camera box with zero arm or bracket — clearly visible (along with its detached floating ground shadow!) in both panels of `study-mrmc_hut_current.jpg` across both live MRMC guard huts.
- **Remedy (staged design note only)**: In `art/mrmc.py:474`, either add a `0.06 × 0.06 m` steel mounting arm (`h.beam((2.10, 1.6, 0.02), (2.4, 1.6, 0.2), 0.06, 0.06, m["frame"])`) or shift the camera box flush onto the corner mullion/fascia (`(2.15, 2.75, 0.08)`).

## Matching in-game check (Godot)

- Teleport to cell `-72,0` (`mrmc_c1`), walk around the northwest corner of `Hut1` `(-12, 0, -40)` at `1.65 m` eye height to verify the dark-steel corner camera hovering `11 cm` clear of the corner mullion in thin air with its detached shadow on the tarmac.

## Missing evidence

- No live Godot in-engine screenshot of `mrmc_c1` was captured in this pass; assessment is based on the headless Blender 5.3.0 EEVEE render of `mods/base/models/mrmc_hut.glb`, `art/mrmc.py`, and `mods/base/blocks/mrmc_c1.tscn`.
