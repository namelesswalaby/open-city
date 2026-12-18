# Reserve visual survey: `study-stone_coop`

- **Reserve row:** `#155` (`study`, `stone_coop`)
- **Verified placement:** cell `(72, 55)` · region block `base:stanehollow_shops` (turn `0`) · scene `mods/base/blocks/stanehollow_shops.tscn` · node `Coop`
- **Transform:** `transform = Transform3D(-1, 0, 0, 0, 1, 0, 0, 0, -1, -24.0, 0, -34.0)`
- **Source:** `art/stanehollow_works_shops.py` (blob `2f2d39d3`) · GLB `mods/base/models/stone_coop.glb` (`114884` bytes, `1980` tris, bbox `14.40 × 10.75 × 9.10 m` in GLB/data order)
- **Live reuse:** `1` direct scene instance(s): `mods/base/blocks/stanehollow_shops.tscn` (1x); script refs: none; tool refs: `tools/make_stanehollow_works_shops.py`
- **Status:** `survey-done` · **Next eligible key:** `study-stone_farmhouse`
- **Proof views:** [`study-stone_coop_current.jpg`](study-stone_coop_current.jpg) (Blender 5.3.0 EEVEE current GLB) · [`study-stone_coop_drawing.svg`](study-stone_coop_drawing.svg)

## Question answered
> Locate the public approach or operating point and measure its tightest clearance at human height

- **Approach & operating point:** Public street approach (+Z open doorway at z=0.00 m) into the single-room co-op shop floor and back counter.
- **Tightest clearance / measured span (human scale `1.75 m`, eye `1.65 m`):** 1.50 m wide x 2.40 m high open doorway at x=0.00 m; 6.70 m clear sales floor depth from front wall (z=-0.50 m) to the 8.00 m timber service counter (z=-7.20 m), with 1.20 m clear behind counter.
- **Ground contact:** 0.08 m front threshold step (z=0.00..+0.50 m), 0.50 m stone walls, and 0.04 m interior boarded floor ground cleanly at y=0.00 m.

## Finding
- Demonstrated problem: the shut rear door (`art/stanehollow_works_shops.py:318`, `x = +4.50 m, z = -9.75 m`) is placed without a matching gap in `back_and_gables(back_windows=[-4.5])`, burying it completely inside the `0.50 m` solid north stone wall, while the 3 full-width goods shelves (`y = 1.00/1.55/2.10 m`) run straight across the rear window at `x = -4.50 m`.

## Matching Godot in-game check
- Walk inside `stone_coop` in `stanehollow_shops` (72, 55, rotated 180 deg) to the service counter; look at the north wall behind the counter to confirm the shelves cut across the west rear window and the east back door is buried inside solid stone.

## Missing evidence
- Missing: Godot live lighting capture of the co-op interior and rear yard elevation.
