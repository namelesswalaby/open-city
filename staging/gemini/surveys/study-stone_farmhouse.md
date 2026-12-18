# Reserve visual survey: `study-stone_farmhouse`

- **Reserve row:** `#156` (`study`, `stone_farmhouse`)
- **Verified placement:** cell `(70, 55)` · region block `base:stone_farm` (turn `0`) · scene `mods/base/blocks/stone_farm.tscn` · node `Farmhouse`
- **Transform:** `transform = Transform3D(-1, 0, 0, 0, 1, 0, 0, 0, -1, -22.0, 0, -32.0)`
- **Source:** `art/stone_farm.py` (blob `4d2f8399`) · GLB `mods/base/models/stone_farmhouse.glb` (`112064` bytes, `1944` tris, bbox `12.40 × 8.90 × 9.17 m` in GLB/data order)
- **Live reuse:** `1` direct scene instance(s): `mods/base/blocks/stone_farm.tscn` (1x); script refs: none; tool refs: `tools/make_stone_farm.py`
- **Status:** `survey-done` · **Next eligible key:** `study-stone_hall`
- **Proof views:** [`study-stone_farmhouse_current.jpg`](study-stone_farmhouse_current.jpg) (Blender 5.3.0 EEVEE current GLB) · [`study-stone_farmhouse_drawing.svg`](study-stone_farmhouse_drawing.svg)

## Question answered
> Trace the address from the street to the threshold and identify the first sign of habitation

- **Approach & operating point:** Yard-to-porch address trace (+Z facade at z=0.00 m); first sign of habitation is the gabled stone porch, four symmetrically paired sash windows, and twin gable chimneys.
- **Tightest clearance / measured span (human scale `1.75 m`, eye `1.65 m`):** 1.60 m wide clear passage between stone porch cheeks (x=-0.80..+0.80 m, depth 1.50 m) leading to the 1.00 x 2.20 m shut front door.
- **Ground contact:** 0.10 m stone porch floor slab (z=0.00..+1.50 m), both 0.30 m porch cheeks, and 0.50 m stone house walls sit flush on grade at y=0.00 m.

## Finding
- Demonstrated problem: both stone porch cheeks stop at `y = 2.20 m` (`art/stone_farm.py:97`) while the slate porch gable roof starts at `y = 2.30 m` (`art/stone_farm.py:98`), leaving a glaring `0.10 m` open sky gap right under both sides of the porch roof.

## Matching Godot in-game check
- Approach the farmhouse porch in `stone_farm` (70, 55, rotated 180 deg) at eye height (`1.65 m`) from the farmyard; verify the `0.10 m` daylight slot separating the stone porch cheeks from the floating porch gable roof.

## Missing evidence
- Missing: Godot live check of `stone_farm` walled-yard path alignment with the farmhouse porch.
