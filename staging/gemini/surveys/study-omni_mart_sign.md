# Reserve visual planning study: `omni_mart_sign`

## Verified placement & source
- **Reserve row:** `#130` · `study-omni_mart_sign`
- **Anchor:** cell `22,16` (`mods/base/maps/region.json` → `base:omni_mart_quarry_road`, `turn 0`), node `Station/Sign/Model` in [omni_mart_quarry_road.tscn](../../../mods/base/blocks/omni_mart_quarry_road.tscn#L41-L48)
- **Scene transform:** parent `Station` at `Transform3D(-0.82812, 0, 0.56056, 0, 1, 0, -0.56056, 0, -0.82812, 29.098, 0, -35.851)` (local pylon centered at `(-12.0, 0, +5.0)`; twin sign faces look along local `±X` both ways for motorway and Quarry Road approaches)
- **Source script:** [art/omni_mart.py](../../../art/omni_mart.py#L205-L230) (blob `fa7c2fd8`)
- **Reuse:** `1` live instance (`omni_mart_quarry_road.tscn`); `0` script/tool refs.
- **Measured mesh (`mods/base/models/omni_mart_sign.glb`):** `3,344` triangles (`3,284` seen, `60` `solid-colonly`), `189,716` bytes, bounds `1.40 × 17.70 × 4.60 m` (`X × Y × Z`, offset at `x = -12.0, z = +5.0`).

## Question answered
> *Mark the first point the correct turn is legible and identify any obstruction.*

- **First legibility distance:** Rising `17.70 m` above the forecourt (main plum board `4.40 × 4.20 m` at `y = 13.30..17.50 m` with a `2.30 m` lime-ring road emblem and `"OMNI MART"`, plus three-row price panel at `y = 10.30..12.90 m`), the pylon projects `11.5 m` above the `6.15 m` station canopy so both motorway-exit traffic and Quarry Road drivers can read the turn `> 200 m` out.
- **Obstruction / ground clearance:** The `1.40 × 0.60 × 3.60 m` concrete plinth grounds solidly at `y = 0.00 m` at the west forecourt corner (`x = -12.0, z = +5.0`, well clear of the `x = -8.0` entry arrow lane). Both `0.35 m` steel posts leave a `2.25 m` clear visual gap between them from `y = 0.60 m` up to `y = 10.30 m` so low sightlines across the corner remain unobstructed.

## Worth keeping (`keep`)
Exemplary two-sided motorway pylon: unlike `mrmc_sign`, `omni_mart_sign` uses `right_of(n)` cleanly on both `+X` and `-X` faces so the `2.30 m` emblem, `"OMNI MART"` lettering, and three-tier amber price bars read cleanly from both directions with zero collision or floating parts ([study-omni_mart_sign_current.jpg](study-omni_mart_sign_current.jpg)).

## Godot in-game check
Drive along Quarry Road approaching cell `22,16` (`omni_mart_quarry_road`) from both east and west: confirm the `17.5 m` pylon clears the canopy skyline cleanly from `200 m+`, both faces read right-way-round, and `SignEast`/`SignWest` + `glow.gd` illuminate the emblem at dusk.

## Evidence & gaps
- **Present:** Blender 5.3.0 EEVEE 2-panel render ([study-omni_mart_sign_current.jpg](study-omni_mart_sign_current.jpg)), measured elevation & sightline diagram ([study-omni_mart_sign_drawing.svg](study-omni_mart_sign_drawing.svg)), verified `.py` and `.tscn` data.
- **Missing:** Live Godot runtime visibility check from the motorway exit ramp in cell `22,16`.
