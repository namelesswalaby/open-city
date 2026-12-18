# Reserve visual planning study: `quarry_shed`

## Verified placement & source
- **Reserve row:** `#149` · `study-quarry_shed`
- **Anchor:** cell `74,55` (`mods/base/maps/region.json` → `base:quarry_yard`, `turn 0`), node `Shed` in [quarry_yard.tscn](../../../mods/base/blocks/quarry_yard.tscn)
- **Scene transform:** `Transform3D(-1, 0, 0, 0, 1, 0, 0, 0, -1, -12.0, 0, -25.0)` (rotated `180°` so its `14.0 m`-wide open lorry bay faces north into the lorry yard)
- **Source script:** [art/quarry_works.py](../../../art/quarry_works.py#L375-L395) (blob `278e18d9`)
- **Reuse:** `1` live instance (`quarry_yard.tscn`); referenced by `tools/make_quarry_works.py:304`.
- **Measured mesh (`mods/base/models/quarry_shed.glb`):** `1,980` triangles (`1,848` seen, `132` `solid-colonly`), `112,248` bytes, bounds `14.60 × 9.20 × 24.60 m` (`X × Y × Z`).

## Question answered
> *Compare the road silhouette with the path edge and measure one point of contact with the ground.*

- **Road silhouette vs path edge:** Large `14.0 × 24.0 m` corrugated steel lorry barn (`7.0 m` eaves, `8.6 m` ridge) with a full-width open drive-in front (`13.20 m` clear between interior steel portal columns × `6.55 m` clear overhead beam height) and concrete floor pad (`y = 0.00..0.04 m`). However, the front gable silhouette is broken by a rectangular sheet box poking straight through both pitched roof slopes.
- **Measured ground contact:** All three corrugated perimeter walls (`x = ±6.94`, `z = -23.94`), six internal steel portal columns, the interior floor slab, and the rear tool bench all seat cleanly at `y = 0.00 m`.

## Demonstrated problem (`survey-done`)
**A full-width rectangular sheet box meant to fill the front gable pokes `+1.90 m` straight up through both sloped roof planes** ([art/quarry_works.py](../../../art/quarry_works.py#L389-L390)):
- Line 390 builds a triangular pitched corrugated roof (`ridge = "z"`) rising from `y = 7.00 m` at the side eaves (`x = ±7.30`) to `y = 8.60 m` at the center ridge (`x = 0.0`).
- Line 389 attempts to close the open south gable above the lorry bay using a **full-width rectangular box** `s.box((0, 7.0 + 0.8 + 0.3, -0.1), (14.0, 2.2, 0.12), m["sheet"])` (`y = 7.00..9.20 m` across `x = -7.00..+7.00 m`) instead of a triangle matching the roof pitch. As starkly visible in [study-quarry_shed_current.jpg](study-quarry_shed_current.jpg) (both panels), this rectangular wall slices clean through both rusty roof slopes, protruding `+0.60 m` above the ridge and **`+2.20 m` above both eaves** like a giant billboard parapet.

## Godot in-game check
Approach `Shed` across `quarry_yard` (`74,55`) at `1.65 m` eye height: look up at the open north-facing lorry bay entrance to see the grey rectangular gable sheet sticking up to `2.20 m` above the sloped corrugated roof eaves.

## Evidence & gaps
- **Present:** Blender 5.3.0 EEVEE 2-panel render ([study-quarry_shed_current.jpg](study-quarry_shed_current.jpg)), measured front elevation & roof-clash diagram ([study-quarry_shed_drawing.svg](study-quarry_shed_drawing.svg)), verified `.py` and `.tscn` data.
- **Missing:** Live Godot runtime capture of `Shed` in `quarry_yard` (`74,55`).
