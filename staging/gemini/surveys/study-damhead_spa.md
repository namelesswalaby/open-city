# Reserve visual planning study: `damhead_spa`

## Verified placement & source
- **Reserve row:** `#113` · `study-damhead_spa`
- **Anchor:** cell `75,-60` (`mods/base/maps/region.json` → `base:damhead_promenade`, `turn 0`), node `Spa/Model` in [damhead_promenade.tscn](../../../mods/base/blocks/damhead_promenade.tscn#L130-L139)
- **Scene transform:** `Spa` at `position = Vector3(29, 0.095, 11)`, `rotation = Vector3(0, -1.5707963, 0)` (local `-Z` street arrival door faces `+X` toward Reservoir Promenade via `SpaDrive0` at `z = 14.2`; local `+Z` soaring monopitch glazing faces `-X` toward the reservoir)
- **Source script:** [art/damhead_spa.py](../../../art/damhead_spa.py) (blob `d3d2c993`)
- **Reuse:** `1` live instance across `mods/base/blocks/` (`damhead_promenade.tscn`); `0` script/tool refs.
- **Measured mesh (`mods/base/models/damhead_spa.glb`):** `1,368` triangles (`900` seen, `468` `solid-colonly`), `83,356` bytes, bounds `12.44 × 6.405 × 11.495 m` (`X × Y × Z`), `12.00 × 10.00 m` limestone/cedar footprint on a `1.50 m` skirt (`y = -1.50..0.00 m`).

## Question answered
> *Locate the public approach or operating point and measure its tightest clearance at human height.*

- **Public approach:** From Reservoir Promenade (`x = 41.75 m`), `SpaDrive0` (`z = 14.2 m`) leads directly west to the `-Z` rear arrival hood (`0.65 m` deep, `2.46 m` soffit) and flush open `REAR_DOOR` (`1.44 m` wide × `2.30 m` high at `x = +3.20, z = -5.00`), opening onto a `2.40 m+` slate path past the reception/robe counter into the thermal soaking hall and `+Z` `TERRACE_DOOR` (`1.60 × 2.35 m`).
- **Tightest clearance at human height (`1.75 m`):** `1.34 m` wide × `2.25 m` high at the interior cedar `SAUNA_DOOR` (`(-2.65, 0.00, -3.15)`), with `1.65 m` clear floor inside the sauna and `> 1.80 m` clear perimeter walk around the soaking basin — all well clear of the `0.70 × 1.80 m` player.

## Demonstrated problem (`survey-done`)
**All four thermal-hall downlights float `27–39 cm` detached beneath the sloped monopitch roof, and the exterior arrival light sits atop the door canopy** ([art/damhead_spa.py](../../../art/damhead_spa.py#L67-L69), [L82-L88](../../../art/damhead_spa.py#L82-L88), [L130](../../../art/damhead_spa.py#L130), [L165-L167](../../../art/damhead_spa.py#L165-L167)):
- The monopitch roof underside slopes linearly from `y = 3.30 m` at `z = -5.0` to `y = 4.65 m` at `z = +5.0` (`+0.135 m/m`), while the `4` interior downlight housings (`LIGHTS[:4]`, trim top `y = ly + 0.06 m`) sit flat in mid-air below it with zero drop stems: **`26 cm` gap** at `z = -3.0` (`y = 3.31` vs roof `3.57`), **`28 cm` gap** at `z = -1.4` (`y = 3.51` vs `3.79`), and **`39 cm` gap** at both `z = +2.4` lamps (`y = 3.91` vs `4.30 m`), clearly visible in [study-damhead_spa_current.jpg](study-damhead_spa_current.jpg) (right panel).
- In source, the rear arrival lamp at `(+3.20, 2.55, -5.35)` (`y = 2.53..2.61 m`) also sits **on top of** the rear door hood (`y = 2.46..2.58 m`), and the two interior cedar sauna benches (`y = 0.40..0.50` and `0.17..0.27`, `x = -5.56..-4.54`) float without legs `10 cm` off the west wall (`x = -5.66`).

## Godot in-game check
Enter `Spa` from Reservoir Promenade (`75,-60`) via `SpaDrive0` at `1.65 m` eye height: verify the rear lamp poking out of the top of the arrival canopy, then walk into the thermal hall and look up at the four light boxes hovering `26–39 cm` under the sloped ceiling (and step inside the cedar sauna to check the legless benches).

## Evidence & gaps
- **Present:** Blender 5.3.0 EEVEE 2-panel render ([study-damhead_spa_current.jpg](study-damhead_spa_current.jpg)), measured plan & section ([study-damhead_spa_drawing.svg](study-damhead_spa_drawing.svg)), verified `.tscn` and `.py` measurements.
- **Missing:** Live Godot runtime verification of `Spa` interior lighting and soaking-basin water readability (`tin_blue` flat plane `y = 0.385 m`) in cell `75,-60`.
