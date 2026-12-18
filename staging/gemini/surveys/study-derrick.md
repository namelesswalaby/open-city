# Reserve visual planning study: `derrick`

## Verified placement & source
- **Reserve row:** `#115` · `study-derrick`
- **Anchor:** cell `77,53` (`mods/base/maps/region.json` → `base:quarry_crane`, `turn 0`), node `Derrick` in [quarry_crane.tscn](../../../mods/base/blocks/quarry_crane.tscn)
- **Scene transform:** `Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, 0.0, 0, -37.0)` (mast stands on the north rim, stiff legs back to `z = -49.0`, moving jib & hook parented at `y = 1.5 m` projecting south over the pit)
- **Source script:** [art/quarry_pit.py](../../../art/quarry_pit.py#L238-L272) (blob `534f2f88`)
- **Reuse:** `1` live instance (`quarry_crane.tscn`); referenced by `tools/make_quarry_pit.py` and `tools/check_pit_places.py` (C2 north-rim check).
- **Measured mesh (`mods/base/models/derrick.glb`):** `900` triangles (`768` seen, `132` `solid-colonly`), `54,512` bytes, bounds `20.40 × 18.024 × 14.40 m` (`X × Y × Z`).

## Question answered
> *Draw the working envelope and locate the nearest human contact or obstruction.*

- **Working envelope:** Static `18.0 m` lattice mast (`0.9 × 0.9 m` solid core) braced by two `0.35 m` stiff legs down to stone-weighted concrete sleepers at `(±9.0, 0, -12.0)` joined by a horizontal steel tie beam at `y = 0.90 m`. Together with its moving partner `derrick_jib` (`22.0 m` at `30°`), the crane's working slew arc projects `19.05 m` forward over the quarry rim.
- **Nearest human contact / obstruction:** A player approaching from the north rim encounters the `2.2 × 2.6 × 2.6 m` rusted winch house (`(-2.2, 0, -2.6)`, shut iron door facing `+X`), the `2.4 × 0.8 × 2.4 m` mast concrete plinth (`y = 0..0.80 m`), and the solid `y = 0.90 m` steel tie beam spanning `18.0 m` between the stiff-leg sleepers (`0.90 m` waist-high barrier across the rear).

## Worth keeping (`keep`)
Clean silhouette and crisp ground-contact engineering: all three footings (central mast plinth and weighted stiff-leg sleepers) seat solidly on `y = 0`, the `18.0 m` yellow lattice reads clearly against the quarry sky, the jib pin bracket sits cleanly at `y = 1.50 m` to meet `derrick_jib`, and the `solid-colonly` shell matches the mast, legs, sleepers, tie beam, and winch house with no floating parts ([study-derrick_current.jpg](study-derrick_current.jpg)).

## Godot in-game check
Stand on the north quarry rim (`77,53`, `quarry_crane`) beside the winch house and mast plinth at `1.65 m` eye height: verify the mast, sleepers, and `y = 0.90 m` tie beam sit cleanly on the rim grade without sinking or floating, and confirm `quarry_jib` pivots squarely inside the `y = 1.50 m` iron pin bracket.

## Evidence & gaps
- **Present:** Blender 5.3.0 EEVEE 2-panel render ([study-derrick_current.jpg](study-derrick_current.jpg)), measured plan & elevation ([study-derrick_drawing.svg](study-derrick_drawing.svg)), verified `.py` and `.tscn` data.
- **Missing:** Live Godot runtime capture showing `derrick` assembled with `quarry_jib` / `quarry_hook` at the quarry rim edge in cell `77,53`.
