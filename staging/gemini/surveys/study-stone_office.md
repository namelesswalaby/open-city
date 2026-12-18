# Reserve visual survey: `study-stone_office`

- **Reserve row:** `#159` (`study`, `stone_office`)
- **Verified placement:** cell `(71, 55)` · region block `base:stanehollow_works` (turn `0`) · scene `mods/base/blocks/stanehollow_works.tscn` · node `Office`
- **Transform:** `transform = Transform3D(-1, 0, 0, 0, 1, 0, 0, 0, -1, 24.0, 0, -34.0)`
- **Source:** `art/stanehollow_works_shops.py` (blob `2f2d39d3`) · GLB `mods/base/models/stone_office.glb` (`127620` bytes, `2208` tris, bbox `11.40 × 8.65 × 10.20 m` in GLB/data order)
- **Live reuse:** `1` direct scene instance(s): `mods/base/blocks/stanehollow_works.tscn` (1x); script refs: none; tool refs: `tools/make_stanehollow_works_shops.py`
- **Status:** `keep` · **Next eligible key:** `study-stone_post_office`
- **Proof views:** [`study-stone_office_current.jpg`](study-stone_office_current.jpg) (Blender 5.3.0 EEVEE current GLB) · [`study-stone_office_drawing.svg`](study-stone_office_drawing.svg)

## Question answered
> Locate the public approach or operating point and measure its tightest clearance at human height

- **Approach & operating point:** Public street approach (+Z facade at z=0.00 m) beneath the raised quarry-company clock gable to the shut office entrance.
- **Tightest clearance / measured span (human scale `1.75 m`, eye `1.65 m`):** 1.20 m wide x 2.30 m high shut front doorway on a 1.50 x 0.40 m dressed stone step (y=0.00..0.08 m), with unobstructed street sightline to the clock dial centered at y=7.25 m.
- **Ground contact:** 0.08 m front step, 0.50 m stone walls, and corner quoins ground cleanly at y=0.00 m.

## Finding
- Worth keeping: distinctive 11.0 x 8.0 m two-storey quarry-company office anchored by its raised central clock pediment (`y = 6.00..8.90 m`), stone-ringed dial (`R = 0.75 m`), and dark company board (`y = 2.95 m`); minor note: hand angles (`150 deg` short, `30 deg` long) read ~10:10 rather than the source docstring's 'ten to two', purely cosmetic.

## Matching Godot in-game check
- Approach `Office` in `stanehollow_works` (71, 55, rotated 180 deg) from the street at `1.65 m` eye height; confirm the clock dial reads crisply above the eaves and the shut door step meets the pavement cleanly.

## Missing evidence
- Missing: Godot live check of `stone_office` beside `stone_hall` in cell (71, 55).
