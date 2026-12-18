# Reserve visual survey: `study-stone_pub`

- **Reserve row:** `#161` (`study`, `stone_pub`)
- **Verified placement:** cell `(71, 54)` · region block `base:stanehollow_pub` (turn `0`) · scene `mods/base/blocks/stanehollow_pub.tscn` · node `Pub`
- **Transform:** `transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, 22.5, 0, 34.0)`
- **Source:** `art/stanehollow_pub.py` (blob `3bdeb7b7`) · GLB `mods/base/models/stone_pub.glb` (`199508` bytes, `3444` tris, bbox `15.50 × 9.78 × 10.90 m` in GLB/data order)
- **Live reuse:** `1` direct scene instance(s): `mods/base/blocks/stanehollow_pub.tscn` (1x); script refs: none; tool refs: `tools/make_stanehollow_pub.py`
- **Status:** `survey-done` · **Next eligible key:** `study-weighbridge`
- **Proof views:** [`study-stone_pub_current.jpg`](study-stone_pub_current.jpg) (Blender 5.3.0 EEVEE current GLB) · [`study-stone_pub_drawing.svg`](study-stone_pub_drawing.svg)

## Question answered
> Locate the public approach or operating point and measure its tightest clearance at human height

- **Approach & operating point:** Public street approach (+Z open doorway at x=-2.50 m, z=0.00 m) into the single walk-in bar room.
- **Tightest clearance / measured span (human scale `1.75 m`, eye `1.65 m`):** 1.30 m wide x 2.30 m high open front doorway; 5.65 m clear depth from front wall (z=-0.50 m) to the 7.00 m bar counter (z=-6.25 m) and clear hearth walk at the west gable.
- **Ground contact:** 0.08 m front threshold step (z=0.00..+0.50 m), 0.50 m stone walls, and 0.04 m boarded bar floor ground cleanly at y=0.00 m.

## Finding
- Demonstrated problem: the hanging Plug and Feather sign's outer iron suspension rod (`art/stanehollow_pub.py:201`, `z = 1.35 m`) sticks straight up into thin air `0.25 m` beyond the end of the horizontal iron wall bracket (`art/stanehollow_pub.py:198`, ending at `z = 1.10 m`), and inside the bar room the `7.00 m` brass footrail (`y = 0.18 m`, `z = -6.13 m`) floats `0.12 m` in front of the bar counter with zero mounting brackets.

## Matching Godot in-game check
- Look up at the hanging sign bracket outside `stone_pub` in `stanehollow_pub` (71, 54) from the street (`1.65 m` eye height) to confirm the outer hanger rod floating `0.25 m` past the arm tip, then walk inside to check the unbracketed brass footrail along the bar front.

## Missing evidence
- Missing: Godot live interior lighting check of the bar room and rear yard elevation.
