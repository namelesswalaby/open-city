# Reserve visual planning study: `omni_mart_forecourt`

## Verified placement & source
- **Reserve row:** `#128` · `study-omni_mart_forecourt`
- **Anchor:** cell `22,16` (`mods/base/maps/region.json` → `base:omni_mart_quarry_road`, `turn 0`), node `Station/Forecourt/Model` in [omni_mart_quarry_road.tscn](../../../mods/base/blocks/omni_mart_quarry_road.tscn#L23-L30)
- **Scene transform:** parent `Station` at `Transform3D(-0.82812, 0, 0.56056, 0, 1, 0, -0.56056, 0, -0.82812, 29.098, 0, -35.851)` (local `+Z` entry arrows face Quarry Road)
- **Source script:** [art/omni_mart.py](../../../art/omni_mart.py#L148-L162) (blob `fa7c2fd8`)
- **Reuse:** `1` live instance (`omni_mart_quarry_road.tscn`); `0` script/tool refs.
- **Measured mesh (`mods/base/models/omni_mart_forecourt.glb`):** `180` triangles (`168` seen, `12` `solid-colonly`), `11,868` bytes, bounds `32.00 × 0.07 × 32.00 m` (`X × Y × Z`).

## Question answered
> *Draw the vehicle sweep and nearest pedestrian crossing with the tightest clearance.*

- **Vehicle sweep:** `32.00 × 32.00 m` solid concrete apron (`x = -16.0..+16.0, z = -26.0..+6.0`, slab top at `y = 0.06 m`). Two painted white entry arrows at `x = ±8.0, z = +3.2..+5.5` guide drivers in from Quarry Road (`+Z`) into the canopy lanes (`z = -5.5..+5.5`), and `7` painted stripes at `3.00 m` centers (`x = -9.0..+9.0, z = -13.75..-9.25`) define `6` nose-in shop parking bays (`3.00 × 4.50 m` each) directly ahead of the shop kerb (`z = -11.6`).
- **Nearest pedestrian crossing & tightest clearance:** Shoppers stepping from the `6` parking bays onto the shop kerb (`z = -11.6`) have `0.70 m+` door-opening clearance inside each `3.00 m`-wide bay and cross a `3.75 m` circulation apron between the bay tail line (`z = -9.25`) and the canopy edge (`z = -5.50`).

## Worth keeping (`keep`)
Ultra-clean, low-triangle (`180` tris) shared-origin station pad: the `0.06 m` concrete slab sits flush on `y = 0.00 m` with crisp `0.005 m`-proud painted entry arrows and `3.00 m` parking-bay lines that align accurately with the companion canopy, sign, and shop models ([study-omni_mart_forecourt_current.jpg](study-omni_mart_forecourt_current.jpg)).

## Godot in-game check
Approach `omni_mart_quarry_road` (`22,16`) along Quarry Road: verify the `0.06 m` concrete pad transition from the road shoulder is smooth to drive onto, the painted arrows don't z-fight with the `y = 0.06 m` top surface, and the `6` bay stripes align cleanly in front of `Station/Shop`.

## Evidence & gaps
- **Present:** Blender 5.3.0 EEVEE 2-panel render ([study-omni_mart_forecourt_current.jpg](study-omni_mart_forecourt_current.jpg)), measured apron plan & slab profile ([study-omni_mart_forecourt_drawing.svg](study-omni_mart_forecourt_drawing.svg)), verified `.py` and `.tscn` data.
- **Missing:** Live Godot runtime check of the concrete pad lip (`0.06 m`) against Quarry Road asphalt in cell `22,16`.
