# Reserve visual planning study: `omni_mart_shop`

## Verified placement & source
- **Reserve row:** `#129` · `study-omni_mart_shop`
- **Anchor:** cell `22,16` (`mods/base/maps/region.json` → `base:omni_mart_quarry_road`, `turn 0`), node `Station/Shop/Model` in [omni_mart_quarry_road.tscn](../../../mods/base/blocks/omni_mart_quarry_road.tscn#L50-L59)
- **Scene transform:** parent `Station` at `Transform3D(-0.82812, 0, 0.56056, 0, 1, 0, -0.56056, 0, -0.82812, 29.098, 0, -35.851)` (`metadata/walk_in = true`; local `+Z` storefront faces the pump canopy & Quarry Road)
- **Source script:** [art/omni_mart.py](../../../art/omni_mart.py#L232-L305) (blob `fa7c2fd8`)
- **Reuse:** `1` live instance (`omni_mart_quarry_road.tscn`); `0` script/tool refs.
- **Measured mesh (`mods/base/models/omni_mart_shop.glb`):** `3,704` triangles (`3,308` seen, `396` `solid-colonly`), `217,096` bytes, bounds `17.05 × 5.40 × 12.45 m` (`X × Y × Z`).

## Question answered
> *Locate the public approach or operating point and measure its tightest clearance at human height.*

- **Public approach:** From the forecourt parking bays, shoppers step onto the `2.40 m`-deep front kerb walk (`y = 0.00..0.10 m, z = -14.0..-11.6`, flanked by the ice chest at `x = -6.6`, litter bin at `x = +6.8`, and air line at `x = +8.6`) and pass through the centered open storefront doorway (`2.00 m` wide × `2.50 m` high at `(0.0, 0.0, -14.0)`).
- **Tightest clearance at human height (`1.75 m`):** Inside the walkable `15.40 × 9.40 m` retail floor, the three east gondola aisles (`x = 1.5, 4.0, 6.5`, shelf width `0.90 m` + `0.12 m` goods each side) maintain **`1.36 m` clear aisle width** between adjacent shelf rows and **`1.45 m`** between the east-most shelf and east wall (`x = +7.7`); the checkout zone west of the door holds `1.80 m` clear between the cashier counter (`z = -16.8`) and front glass (`z = -14.15`) — all well above the `0.70 × 1.80 m` player.

## Demonstrated problem (`survey-done`)
**The `3.60 m`-wide solid cigarette/back-counter wall behind the cashier floats `0.60 m` in mid-air with zero floor plinth or legs** ([art/omni_mart.py](../../../art/omni_mart.py#L286-L291)):
- Line 291 builds `b.box((-4.6, 1.5, -18.6), (3.6, 1.8, 0.4), m["shelf"], solid=True)`, placing its bottom face at **`y = +0.60 m`** (`1.50 - 0.90`) and top at `y = +2.40 m`, standing free in the middle of the retail floor (`x = -6.40..-2.80, z = -18.80..-18.40` — `1.30 m` clear of the west wall `x = -7.70` and `5.10 m` forward of the rear coolers).
- In [study-omni_mart_shop_current.jpg](study-omni_mart_shop_current.jpg) (right panel), the large cream slab hovers visibly `0.60 m` above the grey floor behind the purple checkout counter with empty space underneath it.

## Godot in-game check
Walk inside `Station/Shop` (`22,16`, `omni_mart_quarry_road`) through the `2.00 m` front doorway and look left past the purple cashier counter at `1.65 m` eye height: confirm the `3.60 × 1.80 m` cigarette display wall hovering `0.60 m` off the floor with no base beneath it.

## Evidence & gaps
- **Present:** Blender 5.3.0 EEVEE 2-panel render ([study-omni_mart_shop_current.jpg](study-omni_mart_shop_current.jpg)), measured shop floor plan & checkout section ([study-omni_mart_shop_drawing.svg](study-omni_mart_shop_drawing.svg)), verified `.py` and `.tscn` data.
- **Missing:** Live Godot runtime capture of `Station/Shop` interior lighting (`Shop1`/`Shop2` + `night_glass.gd`) in cell `22,16`.
