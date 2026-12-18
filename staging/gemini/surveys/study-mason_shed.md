# Reserve visual planning study: `mason_shed`

## Verified placement & source
- **Reserve row:** `#122` · `study-mason_shed`
- **Anchor:** cell `71,55` (`mods/base/maps/region.json` → `base:stanehollow_works`, `turn 0`), node `MasonShed` in [stanehollow_works.tscn](../../../mods/base/blocks/stanehollow_works.tscn)
- **Scene transform:** `Transform3D(-1, 0, 0, 0, 1, 0, 0, 0, -1, -24.0, 0, -16.0)` (turned `180°` so its open `+Z` front faces north `-Z` toward `MasonStones` in the mason's yard)
- **Source script:** [art/stanehollow_works_shops.py](../../../art/stanehollow_works_shops.py#L244-L263) (blob `2f2d39d3`)
- **Reuse:** `1` live instance (`stanehollow_works.tscn`); referenced by `tools/make_stanehollow_works_shops.py:174`.
- **Measured mesh (`mods/base/models/mason_shed.glb`):** `216` triangles (`120` seen, `96` `solid-colonly`), `16,096` bytes, bounds `8.40 × 3.919 × 5.719 m` (`X × Y × Z`).

## Question answered
> *Draw the working envelope and locate the nearest human contact or obstruction.*

- **Working envelope:** `8.00 × 5.00 m` open-fronted stone lean-to shelter enclosing a `3.00 × 1.00 × 0.90 m` solid stone mason's banker (`(0.5, 0..0.90, -3.4)`) with a `0.80 × 0.40 × 0.50 m` block on top and a `2.40 × 4.00 m` flagged work bay on the west side (`x = -2.6`). Two `0.25 × 0.25 m` timber posts at `x = ±1.40, z = -0.20` divide the open front into three bays: `2.55 m` central bay (`x = -1.275..+1.275`) and two `1.975 m` flanking bays (`2.79 m` headroom beneath the `0.22 m` timber header).
- **Nearest human contact / obstruction:** Solid timber posts (`x = ±1.40`) and the `0.90 m`-tall stone banker inside (`1.60 m` clear working depth between the front post line and banker face, well clear of the `0.70 × 1.80 m` player).

## Demonstrated problem (`survey-done`)
**Both stone side walls stop flat at `2.80 m`, leaving an open `0.80 m`-tall triangular gap below the sloped lean-to slate roof** ([art/stanehollow_works_shops.py](../../../art/stanehollow_works_shops.py#L251-L257)):
- The rear wall rises to `SHED_BACK_H = 3.60 m`, and the lean-to slate roof beam slopes from `y = 3.05 m` at `z = +0.4` up to `y = 3.85 m` at `z = -5.3` (underside at `y = 3.67 m` at `z = -4.5`).
- However, lines 252–253 build both side stone walls (`x = -3.75` and `x = +3.75`) to a **constant flat height `SHED_FRONT_H = 2.80 m`** with no sloped spandrel wedge above them. In [study-mason_shed_current.jpg](study-mason_shed_current.jpg) (both panels, especially the side-rear 3/4 on the right), daylight pours straight through the `0.80 m × 4.50 m` open triangle between the roof underside and both stone side walls.

## Godot in-game check
Walk beside and behind `MasonShed` in `stanehollow_works` (`71,55`) at `1.65 m` eye height: look along either stone gable side wall (`x = ±4.0 m`) to verify the large `0.80 m` open wedge of sky visible beneath the sloped slate roof.

## Evidence & gaps
- **Present:** Blender 5.3.0 EEVEE 2-panel render ([study-mason_shed_current.jpg](study-mason_shed_current.jpg)), measured plan & side elevation ([study-mason_shed_drawing.svg](study-mason_shed_drawing.svg)), verified `.py` and `.tscn` data.
- **Missing:** Live Godot runtime capture of the rotated shed facing `MasonStones` in cell `71,55`.
