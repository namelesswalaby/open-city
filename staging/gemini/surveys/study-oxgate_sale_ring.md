# Reserve visual planning study: `oxgate_sale_ring`

## Verified placement & source
- **Reserve row:** `#140` · `study-oxgate_sale_ring`
- **Anchor:** cell `-68,69` (`mods/base/maps/region.json` → `base:oxgate_sale_yard`, `turn 3`), node `Buildings/SaleRing` in [oxgate_sale_yard.tscn](../../../mods/base/blocks/oxgate_sale_yard.tscn)
- **Scene transform:** `Transform3D(-1, 0, 0, 0, 1, 0, 0, 0, -1, -14.0, 0, -22.0)` (rotated `180°` in the yard; local `+Z` door faces north `-Z` toward the stock pens)
- **Source script:** [art/oxgate.py](../../../art/oxgate.py#L240-L260) (blob `db6db392`)
- **Reuse:** `1` live instance (`oxgate_sale_yard.tscn`); referenced by `tools/make_oxgate.py:159,164`.
- **Measured mesh (`mods/base/models/oxgate_sale_ring.glb`):** `1,092` triangles (`768` seen, `324` `solid-colonly`), `63,916` bytes, bounds `15.012 × 6.90 × 15.506 m` (`X × Y × Z`).

## Question answered
> *Locate the public approach or operating point and measure its tightest clearance at human height.*

- **Public approach:** Visitors approach the `+Z` stone threshold step (`2.20 × 0.12 × 1.00 m` centered at `(0.0, 0.06, +7.50)`) leading to the shut timber entrance door (`1.60 × 2.20 m` at `(0.0, 1.10, +7.02)`).
- **Tightest clearance at human height (`1.75 m`):** Closed exterior livestock ring (`solid-colonly` perimeter walls + shut door); open yard circulation surrounds the `14.0 m`-diameter dodecagonal pavilion with `> 3.5 m` clearance around the stone step.

## Demonstrated problem (`survey-done`)
**The flat `1.60 m` entrance door sits centered on a protruding polygon corner, slicing the door cleanly in two** ([art/oxgate.py](../../../art/oxgate.py#L244-L253)):
- Because lines 244–248 index the `12` wall chords at `a = 2π(k + 0.5) / 12` (`15°, 45°, … 345°`), angle `0°` (`x = 0, z = +7.00`) is a **sharp corner vertex**, not a flat wall face.
- Line 253 places the `1.60 × 2.20 × 0.10 m` green door box flat along `X` at `(0, 1.1, +7.02)` (`z = +6.97..+7.07`), where the angled corner walls protrude forward past `z = +6.97` — burying the middle `~1.0 m` of the green door inside the beige wall corner and leaving only **two narrow vertical green slivers** poking out on either side of the sharp corner edge, as starkly seen in [study-oxgate_sale_ring_current.jpg](study-oxgate_sale_ring_current.jpg) (both panels).

## Godot in-game check
Walk up to `SaleRing`'s stone step in cell `-68,69` (`oxgate_sale_yard`) at `1.65 m` eye height: verify the protruding 12-gon wall corner bisecting the green door into two skinny vertical strips above the stone threshold.

## Evidence & gaps
- **Present:** Blender 5.3.0 EEVEE 2-panel render ([study-oxgate_sale_ring_current.jpg](study-oxgate_sale_ring_current.jpg)), measured dodecagon plan & corner-clash detail ([study-oxgate_sale_ring_drawing.svg](study-oxgate_sale_ring_drawing.svg)), verified `.py` and `.tscn` data.
- **Missing:** Live Godot runtime capture of `SaleRing` beside the surrounding timber pens in cell `-68,69`.
