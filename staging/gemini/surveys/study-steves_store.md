# Reserve visual survey: `study-steves_store`

- **Reserve row:** `#152` (`study`, `steves_store`)
- **Verified placement:** cell `(-69, 67)` · region block `base:oxgate_steves` (turn `2`) · scene `mods/base/blocks/oxgate_steves.tscn` · node `Steves`
- **Transform:** `transform = Transform3D(-1, 0, 0, 0, 1, 0, 0, 0, -1, -18.0, 0, -29.0)`
- **Source:** `art/steves.py` (blob `42e18cf2`) · GLB `mods/base/models/steves_store.glb` (`379872` bytes, `6796` tris, bbox `20.60 × 16.05 × 7.67 m` in GLB/data order)
- **Live reuse:** `1` direct scene instance(s): `mods/base/blocks/oxgate_steves.tscn` (1x); script refs: none; tool refs: `tools/make_oxgate.py`, `tools/make_oxgate.py`
- **Status:** `survey-done` · **Next eligible key:** `study-stone_barn`
- **Proof views:** [`study-steves_store_current.jpg`](study-steves_store_current.jpg) (Blender 5.3.0 EEVEE current GLB) · [`study-steves_store_drawing.svg`](study-steves_store_drawing.svg)

## Question answered
> Locate the public approach or operating point and measure its tightest clearance at human height

- **Approach & operating point:** South street approach (+Z facade at z=+7.0 m), 2.00 m open doorway at x=+0.80 m, walk-in grocery floor.
- **Tightest clearance / measured span (human scale `1.75 m`, eye `1.65 m`):** 2.00 m wide x 2.60 m high open front doorway at x=+0.80 m (3.00 m clear aisle pitch between western gondolas at x=-8.0/-5.0/-2.0 m; 1.15 m tightest pass beside till at x=+5.2 m).
- **Ground contact:** 0.04 m worn stone threshold slab at z=+7.00..+8.20 m grounded flush on grade; brick base plinth and stepped produce crate stands sit cleanly at y=0.00 m.

## Finding
- Demonstrated problem: all three diagonal dark steel awning brackets (`art/steves.py:190-191`, ending at `y = AW_Y + 0.20 = 3.75 m, z = 8.85 m`) pierce straight up through the sloped green awning roof (`y = 3.35 m` top at `z = 8.85 m`), protruding `0.40 m` into the sky above the canopy as black spikes.

## Matching Godot in-game check
- Walk along the south frontage in `oxgate_steves` (-69, 67) at eye height (`1.65 m`) and from across the street; confirm the three brackets poking `0.40 m` above the green awning roof, then walk through the `2.00 m` open doorway (`x = +0.80 m`) past the west produce tables and east till counter.

## Missing evidence
- Missing: Godot live-lighting capture of `oxgate_steves` (turn 2) with neighbouring rails and street kerb.
