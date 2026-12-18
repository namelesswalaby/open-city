# Reserve visual planning study: `omni_mart_canopy`

## Verified placement & source
- **Reserve row:** `#127` · `study-omni_mart_canopy`
- **Anchor:** cell `22,16` (`mods/base/maps/region.json` → `base:omni_mart_quarry_road`, `turn 0`), node `Station/Canopy/Model` in [omni_mart_quarry_road.tscn](../../../mods/base/blocks/omni_mart_quarry_road.tscn#L32-L39)
- **Scene transform:** parent `Station` at `Transform3D(-0.82812, 0, 0.56056, 0, 1, 0, -0.56056, 0, -0.82812, 29.098, 0, -35.851)` (local `+Z` canopy road face points north-west toward Quarry Road)
- **Source script:** [art/omni_mart.py](../../../art/omni_mart.py#L165-L203) (blob `fa7c2fd8`)
- **Reuse:** `1` live instance (`omni_mart_quarry_road.tscn`); `0` script/tool refs.
- **Measured mesh (`mods/base/models/omni_mart_canopy.glb`):** `3,240` triangles (`3,036` seen, `204` `solid-colonly`), `185,924` bytes, bounds `22.35 × 6.15 × 11.244 m` (`X × Y × Z`).

## Question answered
> *Draw the vehicle sweep and nearest pedestrian crossing with the tightest clearance.*

- **Vehicle sweep:** Two parallel `7.00 × 1.50 m` pump islands aligned along `X` at `x = -5.50` and `+5.50` (`z = -0.75..+0.75 m`) under a `22.00 × 11.00 m` canopy with `5.20 m` clear vertical headroom (`5.17 m` under the eight `canopy_light` panels). Drive lanes run along `X` on both the outer road side (`z = +0.75..+5.50 m`, `4.75 m` under-canopy width) and inner shop side (`z = -5.50..-0.75 m`, `4.75 m` width), easily accommodating `2.2 m`-wide passenger cars and service lorries.
- **Nearest pedestrian crossing & tightest clearance:** Pedestrians walk between the shop kerb (`z = -11.6 m`) and pump islands across the inner fuel lane (`4.75 m`), or pass between the two islands (`x = -1.925..+1.925 m`, **`3.85 m` clear** between inner yellow bumper bollards at `x = ±2.10 m`). Tightest clearance on an island is `1.45 m` between a column (`0.45 m`) and its flanking pumps (`1.90 m` center offset), all well above the `0.70 × 1.80 m` player.

## Worth keeping (`keep`)
Sharp, cohesive roadside filling-station canopy: brand colours (`mods/base/brands/omni_mart.json`) read cleanly on the plum fascia with lime stripe and crisp `OMNI MART` road lettering, both islands ground squarely at `y = 0.00 m`, all four pumps with screens/holsters/hoses seat cleanly on the `0.24 m` island kerbs, and all eight recessed `canopy_light` panels sit flush in the `5.20 m` soffit ([study-omni_mart_canopy_current.jpg](study-omni_mart_canopy_current.jpg)).

## Godot in-game check
Drive under `Station/Canopy` off Quarry Road (`22,16`, `omni_mart_quarry_road`) and walk between the two pump islands at `1.65 m` eye height: verify the `5.20 m` headroom, island bollard collision, and night illumination from `Canopy1`–`Canopy4` + `glow.gd`.

## Evidence & gaps
- **Present:** Blender 5.3.0 EEVEE 2-panel render ([study-omni_mart_canopy_current.jpg](study-omni_mart_canopy_current.jpg)), measured forecourt-lane plan & canopy section ([study-omni_mart_canopy_drawing.svg](study-omni_mart_canopy_drawing.svg)), verified `.py` and `.tscn` data.
- **Missing:** Live Godot runtime check of the spawned sedan (`Station/Things/Car` at `(5.5, 0.5, 2.6)`) clearance beside the east pump island in cell `22,16`.
