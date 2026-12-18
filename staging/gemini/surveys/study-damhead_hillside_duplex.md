# Reserve visual planning study: `damhead_hillside_duplex`

## Verified placement & source
- **Reserve row:** `#110` · `study-damhead_hillside_duplex`
- **Anchor:** cell `75,-61` (`mods/base/maps/region.json` → `base:damhead_terrace`, `turn 0`), node `Duplex/Model` in [damhead_terrace.tscn](../../../mods/base/blocks/damhead_terrace.tscn#L159-L168)
- **Scene transform:** `Duplex` at `position = Vector3(29, 0.095, 24)`, `rotation = Vector3(0, -1.5707963, 0)` (local `-Z` twin street doors face `+X` toward Reservoir Terrace via paired stone drives `DuplexDrive0` at `z = 21` and `DuplexDrive1` at `z = 27`; local `+Z` twin view deck faces `-X` toward the reservoir)
- **Source script:** [art/damhead_hillside_duplex.py](../../../art/damhead_hillside_duplex.py) (blob `7a373913`)
- **Reuse:** `1` live instance across `mods/base/blocks/` (`damhead_terrace.tscn`); `0` script/tool refs.
- **Measured mesh (`mods/base/models/damhead_hillside_duplex.glb`):** `1,752` triangles (`1,104` seen, `648` `solid-colonly`), `103,628` bytes, bounds `12.44 × 9.15 × 10.55 m` (`X × Y × Z`), `12.00 × 9.00 m` wall footprint on a `1.50 m` skirt (`y = -1.50..0.00 m`).

## Question answered
> *Trace the address from the street to the threshold and identify the first sign of habitation.*

- **Street-to-threshold address:** Two mirror-paired driveways (`DuplexDrive0`/`DuplexDrive1`) leave Reservoir Terrace (`x = 41.75 m`) `6.00 m` apart, aligning directly with Unit A (`x = -3.00`) and Unit B (`x = +3.00`) rear arrival hoods (`0.60 m` deep, `2.39 m` soffit) and flush open doors `DOOR_A_REAR` / `DOOR_B_REAR` (`1.40 m` wide × `2.28 m` high, tightest human clearance).
- **First sign of habitation:** Paired propped-open timber street doors (`0.78 × 2.22 m`) and the symmetrical twin slate gables split by a shared central stone chimney; on the lake side, a `2.10 m`-tall cedar privacy screen divides the `0.95 m` timber view deck between the two residences.

## Demonstrated problem (`survey-done`)
**Both front porch lights sit on top of their door canopy roofs instead of beneath them, and all four interior lights float `9 cm` below the ceiling** ([art/damhead_hillside_duplex.py](../../../art/damhead_hillside_duplex.py#L79-L86), [L141](../../../art/damhead_hillside_duplex.py#L141), [L176-L178](../../../art/damhead_hillside_duplex.py#L176-L178)):
- Both front entrance hoods sit at `y = 2.43..2.53 m` (`center 2.48, height 0.10`), while the two front porch fixtures at `(±3.00, 2.52, +4.85)` occupy `y = 2.50..2.58 m` — protruding **on top of the dark-slate hood roofs** while leaving the hood soffit underneath bare, as clearly seen in [study-damhead_hillside_duplex_current.jpg](study-damhead_hillside_duplex_current.jpg) (both panels).
- All `4` interior ceiling lamps (`LIGHTS[:4]`, top face `y = 3.01 m`) float **`9 cm` detached** below the `GF = 3.10 m` ceiling slab with no stems.

## Godot in-game check
Walk round to the west-facing reservoir deck of `Duplex` (`75,-61`) and look at both front door hoods at `1.65 m` eye height (and from slightly above on the hillside): confirm the two lamp boxes poking out of the top of the hoods and the four interior lamps hovering `9 cm` below the `3.10 m` ceiling.

## Evidence & gaps
- **Present:** Blender 5.3.0 EEVEE 2-panel render ([study-damhead_hillside_duplex_current.jpg](study-damhead_hillside_duplex_current.jpg)), measured plan & section ([study-damhead_hillside_duplex_drawing.svg](study-damhead_hillside_duplex_drawing.svg)), verified `.tscn` and `.py` measurements.
- **Missing:** Live Godot runtime check of the two street aprons (`z = 21, 27`) meeting `DOOR_A_REAR` and `DOOR_B_REAR` on the sloped terrace cell `75,-61`.
