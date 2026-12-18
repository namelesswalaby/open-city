# Reserve visual planning study: `damhead_glass_courtyard_home`

## Verified placement & source
- **Reserve row:** `#109` · `study-damhead_glass_courtyard_home`
- **Anchor:** cell `75,-61` (`mods/base/maps/region.json` → `base:damhead_terrace`, `turn 0`), node `Court/Model` in [damhead_terrace.tscn](../../../mods/base/blocks/damhead_terrace.tscn#L119-L128)
- **Scene transform:** `Court` at `position = Vector3(29, 0.095, -15)`, `rotation = Vector3(0, -1.5707963, 0)` (local `-Z` street arrival door faces `+X` toward Reservoir Terrace street at `x = 41.75 m` via `CourtDrive0`; local `+Z` open U-courtyard faces `-X` toward the reservoir)
- **Source script:** [art/damhead_glass_courtyard_home.py](../../../art/damhead_glass_courtyard_home.py) (blob `fdd827af`)
- **Reuse:** `1` live instance across `mods/base/blocks/` (`damhead_terrace.tscn`); `0` script/tool refs.
- **Measured mesh (`mods/base/models/damhead_glass_courtyard_home.glb`):** `1,668` triangles (`1,032` seen, `636` `solid-colonly`), `98,940` bytes, bounds `12.48 × 5.01 × 11.16 m` (`X × Y × Z`), `12.00 × 10.00 m` U-plan footprint on a `1.50 m` skirt (`y = -1.50..0.00 m`).

## Question answered
> *Trace the address from the street to the threshold and identify the first sign of habitation.*

- **Street-to-threshold address:** From Reservoir Terrace (`x = 41.75 m`), `CourtDrive0` and the `3.60 m` stone apron lead straight west to the `-Z` cantilevered dark-zinc arrival canopy (`2.40 × 0.76 m`, soffit `2.53 m`) and flush open `REAR_DOOR` (`1.50 m` wide × `2.35 m` high at `(0.00, 0.00, -5.00)`).
- **First sign of habitation:** The propped-open cedar arrival door leaf (`0.84 × 2.28 m`) framing a direct axial sightline (`2.40 m` wide clear through `COURT_DOOR`) to the planted courtyard stone curb (`tin_green` architectural shrub box at `(+1.10, +3.85)`) and the backlit reservoir view beyond. Tightest doorway clearance is `1.44 × 2.35 m` (`EAST_COURT_DOOR`), well clear of the `0.70 × 1.80 m` player.

## Demonstrated problem (`survey-done`)
**All five interior architectural downlight housings float `11 cm` detached beneath the oak ceiling soffit** ([art/damhead_glass_courtyard_home.py](../../../art/damhead_glass_courtyard_home.py#L75-L82), [L131-L138](../../../art/damhead_glass_courtyard_home.py#L131-L138), [L158-L160](../../../art/damhead_glass_courtyard_home.py#L158-L160)):
- The flat roof soffit sits at `y = GF = 3.15 m`, while all `5` interior fixtures (`LIGHTS[:5]`) place their lamp box at `y = 2.98 m` and trim bezel at `y = 3.02 m` (top face `y = 3.04 m`), leaving an **`11 cm` open gap** with no stem or recessed ceiling collar. In [study-damhead_glass_courtyard_home_current.jpg](study-damhead_glass_courtyard_home_current.jpg) (right panel), the central gallery lamp clearly floats below the warm oak soffit inside `REAR_DOOR` (whereas the exterior canopy light at `(0, 2.55, -5.30)` meets the `2.53 m` canopy soffit).

## Godot in-game check
Approach `Court` from Reservoir Terrace (`75,-61`) along `CourtDrive0` at `1.65 m` eye height: check the open cedar leaf and axial courtyard sightline, then step inside `REAR_DOOR` and look up at the five interior downlights hovering `11 cm` beneath the `3.15 m` timber ceiling.

## Evidence & gaps
- **Present:** Blender 5.3.0 EEVEE 2-panel render ([study-damhead_glass_courtyard_home_current.jpg](study-damhead_glass_courtyard_home_current.jpg)), measured plan & section ([study-damhead_glass_courtyard_home_drawing.svg](study-damhead_glass_courtyard_home_drawing.svg)), verified `.tscn` and `.py` measurements.
- **Missing:** Live Godot runtime verification of `CourtDrive0` grade transition into the `y = 0.095 m` floor datum in cell `75,-61`.
