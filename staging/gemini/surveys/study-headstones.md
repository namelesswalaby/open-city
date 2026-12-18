# Reserve visual planning study: `headstones`

## Verified placement & source
- **Reserve row:** `#119` · `study-headstones`
- **Anchor:** cell `72,54` (`mods/base/maps/region.json` → `base:stanehollow_chapel`, `turn 0`), node `Headstones` in [stanehollow_chapel.tscn](../../../mods/base/blocks/stanehollow_chapel.tscn)
- **Scene transform:** `Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, -27.5, 0, 2.5)` (west yard of the chapel; `metadata/pad = false`)
- **Source script:** [art/stanehollow_chapel.py](../../../art/stanehollow_chapel.py#L218-L246) (blob `a2ccb01f`)
- **Reuse:** `1` live instance (`stanehollow_chapel.tscn`); referenced by `tools/make_stanehollow_chapel.py` and `tools/stanehollow_chapel.gd`.
- **Measured mesh (`mods/base/models/headstones.glb`):** `2,388` triangles (`1,848` seen, `540` `solid-colonly`), `132,924` bytes, bounds `20.00 × 1.231 × 18.81 m` (`X × Y × Z`).

## Question answered
> *Compare the road silhouette with the path edge and measure one point of contact with the ground.*

- **Road silhouette vs path edge:** From the lane/road, the graveyard reads as a low, rhythmic stone field (`0.85–1.23 m` tall headstones plus two `0.98 m` chest tombs at `z = +8.6`) staying well below the `1.65 m` eye line so the chapel gable remains unobstructed behind them. Along the center (`z = 0`), a `20.00 × 2.40 m` stone-flagged path (`z = -1.20..+1.20 m`) holds a clean `> 2.30 m` clear corridor between the south side of row `z = -4.0` (mounds end at `z = -2.4`) and north face of row `z = +3.5` (stones at `z = +3.44`).
- **Measured ground contact:** Every headstone shaft (`0.75–1.15 m` tall) starts at exact `y = 0.00 m`, each grave mound sits `0.00..0.04 m` flush on grade, both chest tombs rest at `y = 0.00..0.98 m`, and the `20.0 × 2.4 m` flagged path sits `0.00..0.03 m` flush on grade (`solid-colonly` covers only the upright stones and tombs, leaving the low mounds and path walkable).

## Worth keeping (`keep`)
Atmospheric, grounded churchyard layout: randomized stone widths, heights, slight leans, mossy bases, and occasional row gaps give a lived-in upland graveyard rhythm while preserving a crisp `2.40 m` central approach path and clean `y = 0` contact everywhere ([study-headstones_current.jpg](study-headstones_current.jpg)).

## Godot in-game check
Walk down the `2.40 m` flagged path in `stanehollow_chapel` (`72,54`) toward the chapel at `1.65 m` eye height: verify none of the headstones or grave mounds float on the yard grade and confirm the flagged path lines up cleanly with the churchyard gate.

## Evidence & gaps
- **Present:** Blender 5.3.0 EEVEE 2-panel render ([study-headstones_current.jpg](study-headstones_current.jpg)), measured plan & cross-section ([study-headstones_drawing.svg](study-headstones_drawing.svg)), verified `.py` and `.tscn` data.
- **Missing:** Live Godot runtime capture of the graveyard gate-to-chapel approach in cell `72,54`.
