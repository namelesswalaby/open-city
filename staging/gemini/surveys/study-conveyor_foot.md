# Reserve Survey — `study-conveyor_foot`

- **Work key**: `study-conveyor_foot` (Reserve index row 103)
- **Live anchor verified**: cell `75,53` · block `base:quarry_bench` (`region.json` turn `0`) · scene [`mods/base/blocks/quarry_bench.tscn`](../../mods/base/blocks/quarry_bench.tscn) · node `ConveyorFoot` (`transform = Transform3D(-0.74329, 0, 0.66896, 0, 1, 0, -0.66896, 0, -0.74329, -22.0, 0, 18.0)`)
- **Model & source**: `mods/base/models/conveyor_foot.glb` · [`art/quarry_pit.py`](../../art/quarry_pit.py) (lines 63–146) · git blob `534f2f886b58c2c765a3e551a51d9a9108f8c29d`
- **Mesh footprint**: `96,136 B` · `1,656` triangles (`conveyor_foot` `1,320` tris / 7 materials + `solid-colonly` `336` tris covering the inclined belt slope, concrete footings, trestle/hopper/tower legs, transfer deck, chute, and hidden walkable stair ramp) · bounds `38.265 × 5.34 × 12.706 m`
- **Reuse & references**: `1` live instance (`quarry_bench.tscn`); built by `tools/make_quarry_pit.py:297`; zero GDScript node-name references.
- **Proofs**: [current view](study-conveyor_foot_current.jpg) · [measured drawing](study-conveyor_foot_drawing.svg)
- **Verdict**: `survey-done` (one demonstrated floating-handrail defect: the `11.3 m`-long sloped steel access-stair handrail floats `0.90 m` in mid-air above the outer stringer with zero vertical posts or newels)

## Direct answer to the Reserve question

> *Draw the working envelope and locate the nearest human contact or obstruction.*

- **Working envelope**: `conveyor_foot` spans `38.27 m` overall (`x = -9.60..+28.67 m`), climbing from the ground-level steel stair foot (`x = -9.60, y = 0.00, z = +2.30..+3.30`) up `24` steps (`0.40 m` run × `0.25 m` rise) to a `1.60 × 2.70 m` tail landing at `y = 6.06 m` beside the `3.80 × 4.00 m` feed hopper (`y = 6.60..8.90 m`), then running `26.90 m` along a walkable `1.20 m`-wide inclined conveyor belt (`y = 6.00..10.20 m`, framed by `1.80 m`-wide yellow steel truss chords and `0.90 m`-high grind rails) to a four-legged steel transfer tower and chute (`x = +26.90, y = 9.45..12.60 m`).
- **Nearest human contact / obstruction**: A walker climbs directly up the `1.00 m`-wide steel side stair (`z = +2.30..+3.30 m`, passing `0.30 m` clear outside the south hopper wall at `z = +2.00 m`) onto the `y = 6.06 m` landing and onto the `1.20 m`-wide solid belt ramp. At `1.65 m` eye height ascending the stairs (`study-conveyor_foot_current.jpg` right panel), the unguarded inner drop (`z = +2.30`) and the completely floating outer handrail bar (`z = +3.30, y = 0.90..6.90 m`) sit directly in hand and eye reach.

## Demonstrated problem (one thing to fix)

- **Access-stair outer handrail (`11.3 m` long) floats `0.90 m` in mid-air with zero stanchion posts (`art/quarry_pit.py:129-133`)**: Lines 129–130 place twin steel stair stringers from `(-9.60, 0.00)` up to `(0.00, 5.90)` along `z = 2.30` and `z = 3.30`. Line 133 then adds the outer handrail as a single floating beam `c.beam((-n_steps * STAIR_STEP[0], 0.9, STAIR_Z[1]), (0.0, TAIL_Y + 0.9, STAIR_Z[1]), 0.05, 0.05, m["steel_light"])` spanning `(-9.60, 0.90, 3.30)` to `(0.00, 6.90, 3.30)` with **zero vertical stanchion posts, end newels, or landing connection**. Open sky runs uninterrupted underneath the entire `11.3 m` hovering bar in both panels of `study-conveyor_foot_current.jpg`.
- **Remedy (staged design note only)**: In `art/quarry_pit.py:133`, add vertical steel stanchion posts (`0.05 × 0.95 × 0.05 m`) every `1.60 m` (6–7 posts from `x = -9.60` to `0.00`, connecting the outer stringer at `y_stringer` cleanly up to the handrail at `y_stringer + 0.90 m`) plus a corner return post onto the `y = 6.06 m` landing.

## Matching in-game check (Godot)

- Teleport to cell `75,53` (`quarry_bench`), walk up to the foot of `ConveyorFoot` `(-22, 0, 18)` at `1.65 m` eye height and sight along the outer stair edge (`z = +3.30` local) to verify the `11.3 m` steel handrail floating `90 cm` above the stringer with zero vertical posts.

## Missing evidence

- No live Godot in-engine screenshot of `quarry_bench` was captured in this pass; assessment is based on the headless Blender 5.3.0 EEVEE render of `mods/base/models/conveyor_foot.glb`, `art/quarry_pit.py`, and `mods/base/blocks/quarry_bench.tscn`.
