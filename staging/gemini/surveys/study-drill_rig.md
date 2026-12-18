# Reserve visual planning study: `drill_rig`

## Verified placement & source
- **Reserve row:** `#118` · `study-drill_rig`
- **Anchor:** cell `75,53` (`mods/base/maps/region.json` → `base:quarry_bench`, `turn 0`), node `DrillRig` in [quarry_bench.tscn](../../../mods/base/blocks/quarry_bench.tscn)
- **Scene transform:** `Transform3D(0.93969, 0, 0.34202, 0, 1, 0, -0.34202, 0, 0.93969, -9.0, 0, 30.0)` (rotated `~20°` on the south quarry bench)
- **Source script:** [art/quarry_pit.py](../../../art/quarry_pit.py#L200-L219) (blob `534f2f88`)
- **Reuse:** `1` live instance (`quarry_bench.tscn`); referenced by `tools/make_quarry_pit.py:297`.
- **Measured mesh (`mods/base/models/drill_rig.glb`):** `492` triangles (`408` seen, `84` `solid-colonly`), `32,468` bytes, bounds `15.00 × 3.00 × 4.66 m` (`X × Y × Z`).

## Question answered
> *Draw the working envelope and locate the nearest human contact or obstruction.*

- **Working envelope:** Wrecked tracked quarry drill (`5.20 × 2.90 m` tracked undercarriage, `3.00 m` tall yellow cab at `x = -1.30`, rusted engine box) with its `9.7 m` yellow drill mast toppled along `+X` from `(2.2, 1.6, -0.2)` down to a `1.2 × 0.5 × 1.0 m` stone block at `(11.8, 0.25, -2.7)` — total static footprint `15.00 × 4.66 m` (`x = -2.60..+12.40, z = -3.20..+1.46`).
- **Nearest human contact / obstruction:** Entire tracked base, body, cab, fallen mast, and rest stone are solid (`solid-colonly`, `84` triangles). At human height (`1.75 m`), the fallen mast descends from `y = 1.90 m` at the engine back to `y = 0.05 m` at the rock — forming a waist-to-knee barrier along the bench that blocks direct walking across its `9.6 m` diagonal span and forces a walk around either the cab end (`x < -2.6`) or stone tip (`x > +12.4`).

## Worth keeping (`keep`)
Compact, readable quarry wreck with solid ground contact: both rubber tracks sit flush at `y = 0.00 m`, cleats sit cleanly atop the tracks, the body rests flush at `y = 0.90 m`, and the fallen mast bears cleanly onto the resting stone at `(11.8, 0.25, -2.7)` with no floating pieces ([study-drill_rig_current.jpg](study-drill_rig_current.jpg)).

## Godot in-game check
Walk around `DrillRig` on the top bench (`75,53`, `quarry_bench`) at `1.65 m` eye height: verify both tracks and the resting stone under the fallen mast tip sit flush on the bench grade and that the `solid-colonly` hull blocks walking through the low mast cleanly.

## Evidence & gaps
- **Present:** Blender 5.3.0 EEVEE 2-panel render ([study-drill_rig_current.jpg](study-drill_rig_current.jpg)), measured plan & elevation ([study-drill_rig_drawing.svg](study-drill_rig_drawing.svg)), verified `.py` and `.tscn` data.
- **Missing:** Live Godot runtime capture on the sloped bench terrain in cell `75,53`.
