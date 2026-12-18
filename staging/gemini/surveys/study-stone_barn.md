# Reserve visual survey: `study-stone_barn`

- **Reserve row:** `#153` (`study`, `stone_barn`)
- **Verified placement:** cell `(70, 55)` · region block `base:stone_farm` (turn `0`) · scene `mods/base/blocks/stone_farm.tscn` · node `Barn`
- **Transform:** `transform = Transform3D(-1, 0, 0, 0, 1, 0, 0, 0, -1, 12.5, 0, -10.0)`
- **Source:** `art/stone_farm.py` (blob `4d2f8399`) · GLB `mods/base/models/stone_barn.glb` (`56788` bytes, `936` tris, bbox `16.50 × 9.60 × 7.92 m` in GLB/data order)
- **Live reuse:** `1` direct scene instance(s): `mods/base/blocks/stone_farm.tscn` (1x); script refs: none; tool refs: `tools/make_stone_farm.py`
- **Status:** `keep` · **Next eligible key:** `study-stone_chapel`
- **Proof views:** [`study-stone_barn_current.jpg`](study-stone_barn_current.jpg) (Blender 5.3.0 EEVEE current GLB) · [`study-stone_barn_drawing.svg`](study-stone_barn_drawing.svg)

## Question answered
> Compare the road silhouette with the path edge and measure one point of contact with the ground

- **Approach & operating point:** Road-to-yard silhouette comparison and ground contact at the 4.00 m open cart doorway (z=0.00 m).
- **Tightest clearance / measured span (human scale `1.75 m`, eye `1.65 m`):** 4.00 m wide x 4.00 m high open cart doorway (x=-2.00..+2.00 m); 2.40 m clear underside headroom beneath west hay loft (y=2.40 m) with 7.40 m clear width between loft posts (x=-4.15 m) and east hay stack (x=+5.00 m).
- **Ground contact:** 0.60 m thick grey stone perimeter walls, dressed doorway jambs, 0.04 m flagged interior floor, east hay stack, and both 0.25 x 0.25 m loft posts sit squarely at y=0.00 m with zero floating gap.

## Finding
- Worth keeping: crisp 16.0 x 9.0 m quarry-stone barn silhouette with 4.80 m eaves, 7.80 m slate ridge, paired slit vents, timber cart lintel, and genuinely drive-in/walk-in flagged interior showing the west hay loft and east stacked hay.

## Matching Godot in-game check
- Drive a car or walk from the stone_farm yard (70, 55, turn 0, Barn rotated 180 deg) through the 4.00 x 4.00 m cart doorway; verify the stone plinth contact along the path edge and clear passage between loft posts and east hay stack.

## Missing evidence
- Missing: Godot live terrain slope check under the 16.5 m footprint in cell (70, 55).
