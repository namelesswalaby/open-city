# Reserve Survey — `study-belt_roller`

- **Work key**: `study-belt_roller` (Reserve index row 53)
- **Live anchor verified**: cell `75,53` · block `base:quarry_bench` (`region.json` turn `0`) · scene [`mods/base/blocks/quarry_bench.tscn`](../../mods/base/blocks/quarry_bench.tscn) · node `quarry_roller` (`transform = Transform3D(0.0, 0.0, -1.0, 0.0, 1.0, 0.0, 1.0, 0.0, 0.0, 2.45820, 6.02957, 0.0)`)
- **Model & source**: `mods/base/models/belt_roller.glb` · [`art/quarry_machines.py`](../../art/quarry_machines.py) · git blob `722b77f9ac3d83a06c53ffdcbdbb34694f72c3c3`
- **Mesh footprint**: `9,164 B` · `140` triangles (`belt_roller` / `roller_mesh`, 4 materials: `steel`, `band`, `iron`, `steel_light`; zero collider `solid_name=None` because it rotates live) · bounds `1.60 × 0.20 × 0.215 m`
- **Reuse & references**: `12` live instances (`quarry_bench.tscn` `6`, `quarry_crusher.tscn` `6`); rotated about its local `x`-axis by `QuarryDrive` (`tools/quarry_machines.py:124`); zero blocking GDScript node renames.
- **Proofs**: [current view](study-belt_roller_current.jpg) · [measured drawing](study-belt_roller_drawing.svg)
- **Verdict**: `keep` (purpose-built rotating conveyor idler with high-contrast turning strakes, clean axle centering, well clear overhead)

## Direct answer to the Reserve question

> *Draw the working envelope and locate the nearest human contact or obstruction.*

- **Working envelope**: `belt_roller` is a `1.30 m`-long × `0.18 m`-diameter (`R = 0.09 m`) 12-sided steel return-idler drum centered at `(0, 0, 0)` along its local `x`-axis, fitted with two pale opposite longitudinal strakes (`1.20 × 0.035 × 0.05 m` at `y = ±0.09 m`, sweeping a `0.215 m` max cylindrical envelope as it turns), two dark-iron `0.10 × 0.20 × 0.20 m` end caps (`x = ±0.70 m`), and `0.06 × 0.04 × 0.04 m` steel spindle ends (`x = ±0.77 m`, total `1.60 m` span). *(Note: in the neutral Blender preview, the `y = 0` studio ground bisects the centered axle; in-game the roller is mounted elevated under the conveyor stringers.)*
- **Nearest human contact / obstruction**: On `quarry_bench.tscn`, `quarry_roller` sits at **`y = 6.03 m`** underneath the inclined quarry conveyor belt — **`+4.17 m` above a `1.75 m` person's head** (`+4.27 m` above `1.65 m` eye height), completely clear of pedestrian contact and framed cleanly against the underside of the belt where its turning strakes read from the bench yard.

## One thing worth keeping

- **Readable low-poly motion cues (`art/quarry_machines.py:134-145`)**: Adding two contrasting pale longitudinal strakes (`m["band"]`) opposite each other on a `140`-triangle drum makes `QuarryDrive`'s rotation unmistakably legible from ground level `4–6 m` below, while keeping the origin strictly on the `x`-axle and omitting collision avoids snagging or jitter across all `12` live quarry idlers.

## Matching in-game check (Godot)

- Teleport to cell `75,53` (`quarry_bench`), walk beneath the quarry conveyor line near `(2.46, 0, 0)` looking up toward `y = 6.03 m`, and verify all six `belt_roller` idlers spin smoothly about their `x`-axles with their pale strakes clearly visible from `1.65 m` eye height.

## Missing evidence

- No live Godot in-engine screenshot or motion capture of `QuarryDrive` spinning `belt_roller` was captured in this pass; assessment is based on the headless Blender 5.3.0 EEVEE render of `mods/base/models/belt_roller.glb`, `art/quarry_machines.py`, and `mods/base/blocks/quarry_bench.tscn`.
