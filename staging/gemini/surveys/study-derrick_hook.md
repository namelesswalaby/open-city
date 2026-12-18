# Reserve visual planning study: `derrick_hook`

## Verified placement & source
- **Reserve row:** `#116` · `study-derrick_hook`
- **Anchor:** cell `77,53` (`mods/base/maps/region.json` → `base:quarry_crane`, `turn 0`), node `quarry_hook` in [quarry_crane.tscn](../../../mods/base/blocks/quarry_crane.tscn)
- **Scene transform:** child of `quarry_jib` at local `(0.0, 4.30, 19.053)` (world `y = 5.80 m` at rest above the quarry rim datum, lowering `3.0 m` along `-Y` via `core/blocks/quarry_drive.gd`)
- **Source script:** [art/quarry_machines.py](../../../art/quarry_machines.py#L81-L93) (blob `722b77f9`)
- **Reuse:** `1` live instance (`quarry_crane.tscn`); referenced by `tools/make_quarry_pit.py`, `tools/quarry_machines.py`, `tools/model_audit.py`.
- **Measured mesh (`mods/base/models/derrick_hook.glb`):** `72` triangles (`derrick_hook` seen only; intentionally non-solid animated part), `7,000` bytes, bounds `2.00 × 5.90 × 1.00 m` (`X × Y × Z`, local `y = -2.50..+3.40 m`).

## Question answered
> *Draw the working envelope and locate the nearest human contact or obstruction.*

- **Working envelope:** Origin sits at `y = 0` where the `3.40 m` payout hoist rope (`y = 0..+3.40 m`) meets the `0.40 × 0.60 × 0.30 m` iron hook block (`y = -0.60..0.00 m`), twin iron slings (`y = -0.50..-1.50 m`), and slung `2.00 × 1.00 × 1.00 m` cut stone block (`y = -2.50..-1.50 m`). Under `QuarryDrive`, the load translates `-3.00 m` vertically while slewing horizontally with `quarry_jib` at `19.05 m` radius — sweeping a `2.0 × 1.0 m` stone prism `3.0 m` vertically over the pit face.
- **Nearest human contact / obstruction:** No collider (`solid_name=None` moving part). At rest its block bottom sits at `y = +3.30 m` relative to the rim datum (`+0.30 m` at maximum `-3.0 m` drop), safely overhanging the open quarry drop beyond the north rim fence.

## Worth keeping (`keep`)
Clean, purposeful animated assembly: the `3.40 m` upper rope extension cleanly overlaps `derrick_jib`'s hoist line throughout the full `3.00 m` vertical travel so no rope gap ever opens, the yellow face plate on the iron hook block makes the block read at rim distance, and both slings attach cleanly to the `2 × 1 × 1 m` cut stone block ([study-derrick_hook_current.jpg](study-derrick_hook_current.jpg)).

## Godot in-game check
Watch `quarry_hook` cycle over the pit edge in cell `77,53` (`quarry_crane`): confirm the payout rope never disconnects from `quarry_jib`'s hoist cable at maximum `-3.0 m` drop and that the swinging stone block clears the rim rock face.

## Evidence & gaps
- **Present:** Blender 5.3.0 EEVEE 2-panel render ([study-derrick_hook_current.jpg](study-derrick_hook_current.jpg)), measured elevation & vertical-travel diagram ([study-derrick_hook_drawing.svg](study-derrick_hook_drawing.svg)), verified `.py` and `.tscn` data.
- **Missing:** Live Godot animation verification of `QuarryDrive` vertical stroke and slew arc in cell `77,53`.
