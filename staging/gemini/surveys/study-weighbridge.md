# Reserve visual survey: `study-weighbridge`

- **Reserve row:** `#162` (`study`, `weighbridge`)
- **Verified placement:** cell `(74, 54)` · region block `base:quarry_gate` (turn `0`) · scene `mods/base/blocks/quarry_gate.tscn` · node `Weighbridge`
- **Transform:** `transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, -24.0, 0, 41.5)`
- **Source:** `art/quarry_works.py` (blob `278e18d9`) · GLB `mods/base/models/weighbridge.glb` (`17524` bytes, `240` tris, bbox `21.80 × 4.60 × 0.54 m` in GLB/data order)
- **Live reuse:** `1` direct scene instance(s): `mods/base/blocks/quarry_gate.tscn` (1x); script refs: none; tool refs: `tools/make_old_pit.py`, `tools/make_old_pit.py`, `tools/make_quarry_works.py`
- **Status:** `survey-done` · **Next eligible key:** `site-branches_e1`
- **Proof views:** [`study-weighbridge_current.jpg`](study-weighbridge_current.jpg) (Blender 5.3.0 EEVEE current GLB) · [`study-weighbridge_drawing.svg`](study-weighbridge_drawing.svg)

## Question answered
> Measure the narrowest passage and trace what a traveller can see on both sides

- **Approach & operating point:** Narrowest haul-road passage across the 16.0 x 3.40 m raised steel weighbridge deck between yellow side kerbs, with open 360-deg sightlines to the weigh-clerk hut and quarry gateway.
- **Tightest clearance / measured span (human scale `1.75 m`, eye `1.65 m`):** 3.40 m clear width between the twin 0.20 m yellow safety kerbs (z=-1.70..+1.70 m; +1.46 m side margin for a 1.94 m Borg 220), climbed via 2.40 m long 1:8 concrete end ramps to deck height y=0.30 m.
- **Ground contact:** Concrete apron slab (21.8 x 4.6 m, y=0.00..0.04 m) and central steel deck (16.0 x 3.4 m, y=0.00..0.30 m) sit at y=0.00 m, but both kerbs hover 0.26 m above the apron.

## Finding
- Demonstrated problem: both `16.0 m` yellow side kerbs (`art/quarry_works.py:177`, `y = 0.30..0.50 m`, `z = ±1.80 m`) sit completely outside the `3.40 m` steel deck (`z = ±1.70 m`) and hover `0.26 m` in mid-air above the concrete apron (`y = 0.04 m`), while each thin `0.08 m` sloped ramp slab leaves an open hollow triangular wedge underneath.

## Matching Godot in-game check
- Walk and drive alongside `Weighbridge` in `quarry_gate` (74, 54) from both east and west ramps at eye height (`1.65 m`) and low kerb level; verify the `0.26 m` daylight gap under both yellow kerbs and the hollow underside of both `1:8` ramp slabs.

## Missing evidence
- Missing: Godot live vehicle suspension check driving a heavy lorry over the 1:8 concrete ramp transition onto the `0.30 m` steel deck.
