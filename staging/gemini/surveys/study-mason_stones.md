# Reserve visual planning study: `mason_stones`

## Verified placement & source
- **Reserve row:** `#123` · `study-mason_stones`
- **Anchor:** cell `71,55` (`mods/base/maps/region.json` → `base:stanehollow_works`, `turn 0`), node `MasonStones` in [stanehollow_works.tscn](../../../mods/base/blocks/stanehollow_works.tscn)
- **Scene transform:** `Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, -27.0, 0, -24.0)` (front of the mason's yard, `8.0 m` north of `MasonShed`)
- **Source script:** [art/stanehollow_works_shops.py](../../../art/stanehollow_works_shops.py#L267-L289) (blob `2f2d39d3`)
- **Reuse:** `1` live instance (`stanehollow_works.tscn`); referenced by `tools/make_stanehollow_works_shops.py:174`.
- **Measured mesh (`mods/base/models/mason_stones.glb`):** `1,068` triangles (`540` seen, `528` `solid-colonly`), `61,640` bytes, bounds `14.95 × 2.00 × 2.82 m` (`X × Y × Z`).

## Question answered
> *Draw the working envelope and locate the nearest human contact or obstruction.*

- **Working envelope:** Three clustered yard stations across `14.95 × 2.82 m` (`x = -7.10..+7.85, z = -2.37..+0.45`):
  1. West dressing trestles (`x = -7.10..-4.90, z = -1.50..-0.50`) holding a `2.20 × 0.60 × 0.90 m` half-dressed ashlar block at `y = 0.90..1.60 m` (waist-to-chest working height).
  2. Central display of `12` upright headstones in two rows (`z = 0.0` and `z = -2.2`, `x = -3.0..+3.0`, `1.20 m` center-to-center spacing, heights `1.02–1.32 m`).
  3. East raw-block stack (`x = +5.40..+7.85, z = -1.50..+0.55`, five `1.2 × 1.0 × 1.0 m` cut blocks stacked to `2.00 m`).
- **Nearest human contact / obstruction:** Every headstone, trestle, and cut block is solid (`solid-colonly`). Clear working passages exist between the trestles and headstones (`1.50 m` clear), between the two headstone rows (`1.86 m` clear), and between the headstones and east stack (`2.00 m` clear); tightest gap is `0.40 m` between adjacent headstone plinths (`< 0.70 m`, blocking sideways weaving through a row).

## Worth keeping (`keep`)
Tells the entire masonry craft story in one compact, grounded yard prop: trestles support the half-dressed block cleanly at `y = 0.90 m`, all twelve headstones seat squarely on dark plinth feet at `y = 0.00 m`, and the five-block stack steps up cleanly to `2.00 m` with zero floating geometry ([study-mason_stones_current.jpg](study-mason_stones_current.jpg)).

## Godot in-game check
Walk through the mason's yard (`71,55`, `stanehollow_works`) between `MasonShed` and `MasonStones` at `1.65 m` eye height: verify the `1.50–2.00 m` working passages around the trestles and rows are walkable and that all plinth feet and trestle legs seat flush on the yard surface.

## Evidence & gaps
- **Present:** Blender 5.3.0 EEVEE 2-panel render ([study-mason_stones_current.jpg](study-mason_stones_current.jpg)), measured plan & elevation ([study-mason_stones_drawing.svg](study-mason_stones_drawing.svg)), verified `.py` and `.tscn` data.
- **Missing:** Live Godot runtime capture showing `MasonStones` in context beside `MasonShed` in cell `71,55`.
