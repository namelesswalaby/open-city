# Reserve visual planning study: `oxgate_implement_dealer`

## Verified placement & source
- **Reserve row:** `#136` · `study-oxgate_implement_dealer`
- **Anchor:** cell `-65,75` (`mods/base/maps/region.json` → `base:oxgate_edge_n2`, `turn 0`), node `Dealer` in [oxgate_edge_n2.tscn](../../../mods/base/blocks/oxgate_edge_n2.tscn)
- **Scene transform:** `Transform3D(0.97815, 0, -0.20791, 0, 1, 0, 0.20791, 0, 0.97815, -4.0, 0, 2.0)` (rotated `~12°` on the north edge parcel)
- **Source script:** [art/oxgate_implement_dealer.py](../../../art/oxgate_implement_dealer.py) (blob `005ac4f1`)
- **Reuse:** `1` live instance (`oxgate_edge_n2.tscn`); referenced by `tools/make_oxgate_edge.py:73`.
- **Measured mesh (`mods/base/models/oxgate_implement_dealer.glb`):** `1,260` triangles (`804` seen, `456` `solid-colonly`), `78,352` bytes, bounds `33.42 × 8.425 × 25.42 m` (`X × Y × Z`).

## Question answered
> *Locate the public approach or operating point and measure its tightest clearance at human height.*

- **Public approach:** Customers walk straight off the gravel display yard through a dedicated `2.80 m`-wide break in the `0.16 m` concrete display kerb (`x = +8.10..+10.90, z = +15.0`) to the SE showroom corner entrance (`2.20 × 2.50 m` open doorway at `x = +9.50, z = +10.0`), while farm equipment and service trucks drive directly into two tall `4.80 × 4.60 m` open tractor service bays (`x = -9.0` and `-1.5`, yellow protective bollards placed cleanly outside at `±2.66 m`).
- **Tightest clearance at human height (`1.75 m`):** `1.40 m` wide × `2.30 m` high at the interior passage door connecting the glazed parts-counter showroom to the main tractor shop (`2.20 × 2.50 m` exterior showroom entry; `4.80 × 4.60 m` service bays) — all well clear of the `0.70 × 1.80 m` player.

## Worth keeping (`keep`)
Authentic Midwest agricultural-equipment showroom: cream steel panels with green-and-gold trim, roof-edge steel truss carrying the `14.0 × 1.50 m` blank `sign_panel`, cleanly broken gravel-yard display kerb (`2.80 m` walk gap), yellow bollards clear of both `4.80 m` bay openings, and walkable showroom/parts interior with zero floating parts ([study-oxgate_implement_dealer_current.jpg](study-oxgate_implement_dealer_current.jpg)).

## Godot in-game check
Walk from the gravel display yard through the `2.80 m` kerb opening into the SE showroom of `Dealer` (`-65,75`, `oxgate_edge_n2`) and through the `1.40 m` interior shop door into the `4.80 m` service bays at `1.65 m` eye height.

## Evidence & gaps
- **Present:** Blender 5.3.0 EEVEE 2-panel render ([study-oxgate_implement_dealer_current.jpg](study-oxgate_implement_dealer_current.jpg)), measured shop/showroom plan & bay elevation ([study-oxgate_implement_dealer_drawing.svg](study-oxgate_implement_dealer_drawing.svg)), verified `.py` and `.tscn` data.
- **Missing:** Live Godot runtime drive-in test of the `4.80 × 4.60 m` service bays on the rotated edge parcel `-65,75`.
