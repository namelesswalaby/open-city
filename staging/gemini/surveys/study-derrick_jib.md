# Reserve visual planning study: `derrick_jib`

## Verified placement & source
- **Reserve row:** `#117` · `study-derrick_jib`
- **Anchor:** cell `77,53` (`mods/base/maps/region.json` → `base:quarry_crane`, `turn 0`), node `quarry_jib` in [quarry_crane.tscn](../../../mods/base/blocks/quarry_crane.tscn)
- **Scene transform:** `Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, 0.0, 1.5, -37.0)` (pivots on `derrick` mast pin at `y = 1.50 m`; slews about `+Y` via `QuarryDrive`, carrying child `quarry_hook`)
- **Source script:** [art/quarry_machines.py](../../../art/quarry_machines.py#L61-L79) (blob `722b77f9`)
- **Reuse:** `1` live instance (`quarry_crane.tscn`); referenced by `tools/make_quarry_pit.py`, `tools/quarry_machines.py`, `tools/model_audit.py`.
- **Measured mesh (`mods/base/models/derrick_jib.glb`):** `204` triangles (`derrick_jib` seen only; non-solid moving jib), `14,112` bytes, bounds `1.00 × 16.719 × 19.403 m` (`X × Y × Z`).

## Question answered
> *Draw the working envelope and locate the nearest human contact or obstruction.*

- **Working envelope:** `22.0 m` tapered yellow lattice jib raised `30°` above horizontal from the `y = 1.50 m` mast pin to its tip sheave at `(0, +11.00, +19.053)` local (`y = 12.50 m` above rim datum), braced by two luffing ropes meeting the mast top at `y = 16.50` / `15.90 m` local (`18.0` / `17.4 m` world) and dropping a `6.70 m` hoist line to `quarry_hook`. Slewing about `Y` sweeps a `19.05 m` horizontal radius over the quarry pit.
- **Nearest human contact / obstruction:** At the mast pin (`z = 0..+1.5 m`), the jib foot rises steeply from `y = 1.50 m` (`1.65 m` eye height is passed within `0.26 m` forward of the pin; by `z = 2.0 m` ahead of the mast plinth edge, jib underside is already `y = 2.55 m` clear overhead).

## Worth keeping (`keep`)
Exact dimensional match to `derrick` and `derrick_hook`: the iron foot pin (`(0, 0, 0.15)`), twin luffing ropes (`y = MAST_H - JIB_FOOT`), and tip hoist rope (`HOOK_REST - 0.3`) align cleanly with the mast head and hook block with zero disconnected rigging ([study-derrick_jib_current.jpg](study-derrick_jib_current.jpg)).

## Godot in-game check
Stand beside the derrick mast in cell `77,53` (`quarry_crane`) while `QuarryDrive` slews `quarry_jib`: verify the iron foot pin tracks cleanly inside `derrick`'s bracket at `y = 1.50 m`, the two luffing ropes stay anchored at the `18.0 m` mast head, and the jib clears the north-rim fence posts.

## Evidence & gaps
- **Present:** Blender 5.3.0 EEVEE 2-panel render ([study-derrick_jib_current.jpg](study-derrick_jib_current.jpg)), measured side profile & slew envelope ([study-derrick_jib_drawing.svg](study-derrick_jib_drawing.svg)), verified `.py` and `.tscn` data.
- **Missing:** Live Godot animation capture of the full slew arc in cell `77,53`.
