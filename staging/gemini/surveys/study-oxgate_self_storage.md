# Reserve visual planning study: `oxgate_self_storage`

## Verified placement & source
- **Reserve row:** `#141` · `study-oxgate_self_storage`
- **Anchor:** cell `-64,75` (`mods/base/maps/region.json` → `base:oxgate_edge_n3`, `turn 0`), node `Storage` in [oxgate_edge_n3.tscn](../../../mods/base/blocks/oxgate_edge_n3.tscn)
- **Scene transform:** `Transform3D(0.99756, 0, -0.06976, 0, 1, 0, 0.06976, 0, 0.99756, 9.0, 0, -3.0)` (slight `~4°` angle on north edge parcel; `+Z` gate & office face highway access road)
- **Source script:** [art/oxgate_self_storage.py](../../../art/oxgate_self_storage.py) (blob `dfc6a010`)
- **Reuse:** `1` live instance (`oxgate_edge_n3.tscn`); referenced by `tools/make_oxgate_edge.py:73`.
- **Measured mesh (`mods/base/models/oxgate_self_storage.glb`):** `16,512` triangles (`15,948` seen, `564` `solid-colonly`), `1,005,140` bytes, bounds `73.10 × 4.43 × 62.28 m` (`X × Y × Z`).

## Question answered
> *Locate the public approach or operating point and measure its tightest clearance at human height.*

- **Public approach:** Vehicles and renters arrive at the South `+Z` perimeter (`z = +31.0`), passing either straight through the open `6.00 m`-wide sliding chain-link gate (`x = +10.0..+16.0`, flanked by yellow crash bollards and keypad pedestal) into `9.00 m`-wide gravel drive aisles between three `60.0 × 9.0 m` orange-door unit rows (`120` bays total), or walking into the adjacent `8.0 × 6.0 m` rental office (`x = +24.0, z = +27.5`).
- **Tightest clearance at human height (`1.75 m`):** `1.20 m` wide × `2.20 m` high at the open rental-office front door (`FLOOR_Y = 0.06 m`); the two open walk-in storage lockers on the middle row measure `2.50 × 2.35 m` clear, and all drive aisles are `9.00 m` wide — well above the `0.70 × 1.80 m` player.

## Worth keeping (`keep`)
Highly convincing, grounded Midwest edge self-storage compound: three crisp ribbed orange-door storage rows with two walkable stacked-box open bays, transparent diamond chain-link perimeter fence with open `6.0 m` sliding gate and keypad bollard, and walkable rental office with blank fascia `sign_panel` — zero floating parts ([study-oxgate_self_storage_current.jpg](study-oxgate_self_storage_current.jpg)).

## Godot in-game check
Drive through the open `6.00 m` sliding gate in cell `-64,75` (`oxgate_edge_n3`), test turning down the `9.00 m` aisles between unit rows, and step inside both the `1.20 m` rental office door and the two open middle-row lockers at `1.65 m` eye height.

## Evidence & gaps
- **Present:** Blender 5.3.0 EEVEE 2-panel render ([study-oxgate_self_storage_current.jpg](study-oxgate_self_storage_current.jpg)), measured compound plan & aisle section ([study-oxgate_self_storage_drawing.svg](study-oxgate_self_storage_drawing.svg)), verified `.py` and `.tscn` data.
- **Missing:** Live Godot runtime capture of the two open middle-row locker interiors and chain-link fence draw distance in cell `-64,75`.
