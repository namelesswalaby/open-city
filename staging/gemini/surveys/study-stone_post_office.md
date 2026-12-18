# Reserve visual survey: `study-stone_post_office`

- **Reserve row:** `#160` (`study`, `stone_post_office`)
- **Verified placement:** cell `(72, 55)` · region block `base:stanehollow_shops` (turn `0`) · scene `mods/base/blocks/stanehollow_shops.tscn` · node `PostOffice`
- **Transform:** `transform = Transform3D(-1, 0, 0, 0, 1, 0, 0, 0, -1, -8.0, 0, -34.0)`
- **Source:** `art/stanehollow_works_shops.py` (blob `2f2d39d3`) · GLB `mods/base/models/stone_post_office.glb` (`59760` bytes, `948` tris, bbox `7.40 × 8.15 × 9.40 m` in GLB/data order)
- **Live reuse:** `1` direct scene instance(s): `mods/base/blocks/stanehollow_shops.tscn` (1x); script refs: none; tool refs: `tools/make_stanehollow_works_shops.py`
- **Status:** `keep` · **Next eligible key:** `study-stone_pub`
- **Proof views:** [`study-stone_post_office_current.jpg`](study-stone_post_office_current.jpg) (Blender 5.3.0 EEVEE current GLB) · [`study-stone_post_office_drawing.svg`](study-stone_post_office_drawing.svg)

## Question answered
> Locate the public approach or operating point and measure its tightest clearance at human height

- **Approach & operating point:** Public street approach (+Z facade at z=0.00 m) to the shut post-office door and grounded red pillar post box.
- **Tightest clearance / measured span (human scale `1.75 m`, eye `1.65 m`):** 1.00 m wide x 2.10 m high shut doorway at x=+2.00 m; 0.60 m clear gap between door jamb (x=+2.50 m) and the red pillar post box (x=+3.10..+3.70 m, z=+0.30..+0.90 m), whose letter slot sits at 1.12 m ergonomic reach height.
- **Ground contact:** 0.08 m front door step (1.30 x 0.40 m), 0.06 m iron post-box plinth, and 0.50 m stone walls sit cleanly at y=0.00 m.

## Finding
- Worth keeping: immediately legible 7.0 x 7.0 m village post office with bold red fascia (`y = 2.62 m`), wide shop window, shut green door, and freestanding red post box (`1.54 m` tall, slot at `1.12 m`) cleanly clear of the door swing.

## Matching Godot in-game check
- Approach `PostOffice` in `stanehollow_shops` (72, 55, rotated 180 deg) from the street at `1.65 m` eye height; verify clear pedestrian passage past the red post box (`0.60 m` from door edge) and flush plinth grounding.

## Missing evidence
- Missing: Godot live street-view check between `stone_coop` and `stone_cottage` in cell (72, 55).
