# Reserve Survey — `study-pharma_tank`

- **Work key**: `study-pharma_tank` (Reserve index row 49)
- **Live anchor verified**: cell `-10,-83` · block `base:wendwater_b3` (`region.json` turn `0`) · scene [`mods/base/blocks/wendwater_b3.tscn`](../../mods/base/blocks/wendwater_b3.tscn) · node `Tank1` (`transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, -25.0, 0, -15.0)`)
- **Model & source**: `mods/base/models/pharma_tank.glb` · [`art/pharma_works.py`](../../art/pharma_works.py) · git blob `bf1c1289768f374f97e917aae8b02a557e56bd59`
- **Mesh footprint**: `51,068 B` · `944` triangles (`pharma_tank` `856` tris / 4 materials + `solid-colonly` `88` tris) · bounds `8.60 × 8.625 × 15.60 m`
- **Reuse & references**: `20` live instances across 4 Wendwater Laboratories scenes (`wendwater_b3.tscn` `6`, `wendwater_h2.tscn` `6`, `wendwater_h3.tscn` `6`, `wendwater_e3.tscn` `2`); zero GDScript node-name references.
- **Proofs**: [current view](study-pharma_tank_current.jpg) · [measured drawing](study-pharma_tank_drawing.svg)
- **Verdict**: `survey-done` (major floating-geometry defect on ladder safety cage and top rail across all 20 live process tanks)

## Direct answer to the Reserve question

> *Draw the working envelope and locate the nearest human contact or obstruction.*

- **Working envelope**: Each vertical process tank stands `14.70 m` tall (`15.60 m` to ladder stiles) on an `8.60 m`-across octagonal concrete plinth (`R = 4.30 m`, `y = 0.00..0.60 m`) supporting a `7.00 m`-diameter 16-sided steel tank (`R = 3.50 m`, `y = 0.60..14.00 m`) and stepped top cap (`R = 3.10 m`, `y = 14.00..14.70 m`). In `wendwater_b3.tscn`, six tanks sit on a `17.0 m` E–W × `21.0 m` N–S grid (`Tank1`–`Tank6`), giving **`8.40 m`** clear maintenance aisles east–west and **`12.40 m`** north–south between adjacent concrete plinths, with `Piperack1` `14.20 m` south of the front row.
- **Nearest human contact / obstruction**: On the ground (`y = 0.00`), the nearest physical contact is the `0.60 m`-high octagonal concrete plinth (`R = 4.30 m`, solid) and the bottom of the yellow steel ladder (`z = +3.85 m`, non-solid, descending into the plinth perimeter on the south `+z` face). All maintenance aisles remain wide open at `1.65 m` eye height.

## Demonstrated problem (one thing to fix)

- **Six ladder-cage bars and the roof handrail float completely detached in thin air (`art/pharma_works.py:230-232`)**:
  1. **Floating cage sticks (`lines 230-231`)**: `for y in range(3, int(TANK_H) + 1, 2): t.box((0, y, TANK_R + 0.8), (0.9, 0.05, 0.05), m["yellow"])` places six isolated `0.90 m` horizontal yellow rods at `z = +4.30 m` — **`0.45 m` out in front of the ladder stiles (`z = +3.85 m`) with zero side return arms and zero vertical cage straps**. Every stick hovers visibly in mid-air in `study-pharma_tank_current.jpg` (especially unmistakable in the close-up right panel!).
  2. **Floating roof rail (`line 232`)**: `t.box((0, TANK_H + 1.4, 0), (TANK_R * 2 - 1.0, 0.05, 0.05), m["yellow"])` places a single `6.00 m` horizontal yellow bar across the centre of the tank at `y = 15.40 m` — **`0.70 m` above the tank top cap (`y = 14.70 m`) with zero vertical stanchions**, floating detached in the upper-right of the close-up render.
- **Remedy (staged design note only)**: In `art/pharma_works.py:230-232`, connect each cage bar back to the ladder stiles with two `0.45 m` side return bars at `x = ±0.45` plus two vertical cage straps (`y = 3..14 m`), and support the top rail with vertical posts down to the tank cap (`y = 14.70 m`) — or replace the single floating centreline bar with a posted perimeter rail on all 20 live tanks.

## Matching in-game check (Godot)

- Teleport to cell `-10,-83` (`wendwater_b3`), stand southeast of `Tank1` (`-25, 0, -15`) looking up along the `+z` yellow ladder from a `45°` oblique angle, and confirm the six detached horizontal yellow bars floating `0.45 m` off the ladder and the unsupported yellow bar hovering `0.70 m` above the tank dome.

## Missing evidence

- No live Godot in-engine screenshot of `wendwater_b3` was captured in this pass; assessment is based on the headless Blender 5.3.0 EEVEE render of `mods/base/models/pharma_tank.glb`, `art/pharma_works.py`, and `mods/base/blocks/wendwater_b3.tscn`.
