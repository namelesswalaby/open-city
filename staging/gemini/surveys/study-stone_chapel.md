# Reserve visual survey: `study-stone_chapel`

- **Reserve row:** `#154` (`study`, `stone_chapel`)
- **Verified placement:** cell `(72, 54)` · region block `base:stanehollow_chapel` (turn `0`) · scene `mods/base/blocks/stanehollow_chapel.tscn` · node `Chapel`
- **Transform:** `transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, -30.0, 0, 35.0)`
- **Source:** `art/stanehollow_chapel.py` (blob `a2ccb01f`) · GLB `mods/base/models/stone_chapel.glb` (`238428` bytes, `4248` tris, bbox `11.60 × 17.95 × 11.15 m` in GLB/data order)
- **Live reuse:** `1` direct scene instance(s): `mods/base/blocks/stanehollow_chapel.tscn` (1x); script refs: none; tool refs: `tools/make_stanehollow_chapel.py`
- **Status:** `survey-done` · **Next eligible key:** `study-stone_coop`
- **Proof views:** [`study-stone_chapel_current.jpg`](study-stone_chapel_current.jpg) (Blender 5.3.0 EEVEE current GLB) · [`study-stone_chapel_drawing.svg`](study-stone_chapel_drawing.svg)

## Question answered
> Locate the public approach or operating point and measure its tightest clearance at human height

- **Approach & operating point:** Public gable-front approach (+Z doorway at z=0.00 m) into the single-room nave and pulpit aisle.
- **Tightest clearance / measured span (human scale `1.75 m`, eye `1.65 m`):** 1.80 m wide x 2.80 m high open double doorway; 2.00 m wide central nave aisle between east/west pew blocks (x=-1.00..+1.00 m) leading to the communion table (z=-13.0 m) and 0.50 m raised pulpit platform (z=-14.1 m).
- **Ground contact:** 0.08 m dressed front threshold step (z=0.00..+0.60 m), 0.60 m stone walls, and 0.04 m interior flagged floor ground cleanly at y=0.00 m.

## Finding
- Demonstrated problem: inside the walk-in nave, continuous unperforated interior dado (`y = 0..2.00 m`) and plaster (`y = 2.00..6.40 m`) panels (`art/stanehollow_chapel.py:141-144`, full length `z = -16.40..-0.60 m`) span straight across all six tall side windows (`y = 1.40..4.90 m`), completely walling them off from inside.

## Matching Godot in-game check
- Walk through the open front doorway of `stone_chapel` in `stanehollow_chapel` (72, 54) down the `2.00 m` aisle; look left and right at the side walls and confirm that all six exterior side windows disappear behind solid blank interior plaster and dado panels.

## Missing evidence
- Missing: Godot live interior lighting check once side-wall dado/plaster openings are cut around the six tall side windows.
