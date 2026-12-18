# Reserve visual planning study: `quarry_workshop`

## Verified placement & source
- **Reserve row:** `#151` · `study-quarry_workshop`
- **Anchor:** cell `74,55` (`mods/base/maps/region.json` → `base:quarry_yard`, `turn 0`), node `Workshop` in [quarry_yard.tscn](../../../mods/base/blocks/quarry_yard.tscn)
- **Scene transform:** `Transform3D(-1, 0, 0, 0, 1, 0, 0, 0, -1, 16.0, 0, -22.0)` (rotated `180°` so its `+Z` roller door and personnel door face north into the lorry yard)
- **Source script:** [art/quarry_works.py](../../../art/quarry_works.py#L398-L420) (blob `278e18d9`)
- **Reuse:** `1` live instance (`quarry_yard.tscn`); referenced by `tools/make_quarry_works.py:304`.
- **Measured mesh (`mods/base/models/quarry_workshop.glb`):** `1,416` triangles (`1,308` seen, `108` `solid-colonly`), `82,164` bytes, bounds `12.50 × 5.70 × 8.50 m` (`X × Y × Z`).

## Question answered
> *Locate the public approach or operating point and measure its tightest clearance at human height.*

- **Public approach:** Workers and vehicles approach the `+Z` front elevation (`12.00 m` wide × `4.50 m` eaves) featuring a shut `4.00 × 3.60 m` slatted steel roller door (`x = -2.00`) and a shut `0.90 × 2.10 m` green personnel door (`x = +3.50`), both flush at `y = 0.00 m` with open yard space ahead (`> 6.0 m` clear).
- **Tightest clearance at human height (`1.75 m`):** Closed exterior fitting shop (`solid-colonly` shell + shut roller and personnel doors); no narrow exterior pinch points.

## Demonstrated problem (`survey-done`)
**A vertical corrugated wall rib slices cleanly down the middle of the green personnel door** ([art/quarry_works.py](../../../art/quarry_works.py#L78-L83), [L408](../../../art/quarry_works.py#L408), [L413](../../../art/quarry_works.py#L413)):
- Line 408 builds the continuous front corrugated wall east of the roller door (`x = 0.0..+6.0 m`), placing vertical `0.08 × 4.50 × 0.06 m` `sheet_light` ribs every `0.4615 m` at `z = 0.00..+0.06 m` (one rib lands at `x = +3.462 m`).
- Line 413 then sticks the shut green personnel door `k.box((3.5, 1.05, +0.02), (0.9, 2.1, 0.06), m["door"])` (`z = -0.01..+0.05 m`) directly onto that un-notched wall face — so the `z = +0.06 m` light-grey wall rib protrudes `1 cm` **in front of the green door face** and cuts the door visibly in half from top to bottom, clearly seen in [study-quarry_workshop_current.jpg](study-quarry_workshop_current.jpg) (left panel).

## Godot in-game check
Walk up to the front north-facing wall of `Workshop` in cell `74,55` (`quarry_yard`) at `1.65 m` eye height: inspect the green personnel door (`x = +3.50` local) where the vertical corrugated sheet rib slices straight down the middle of the door leaf.

## Evidence & gaps
- **Present:** Blender 5.3.0 EEVEE 2-panel render ([study-quarry_workshop_current.jpg](study-quarry_workshop_current.jpg)), measured front elevation & rib-clash detail ([study-quarry_workshop_drawing.svg](study-quarry_workshop_drawing.svg)), verified `.py` and `.tscn` data.
- **Missing:** Live Godot runtime capture of `Workshop` in `quarry_yard` (`74,55`).
