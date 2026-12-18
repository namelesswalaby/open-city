# Reserve visual planning study: `damhead_penthouse_flats`

## Verified placement & source
- **Reserve row:** `#111` · `study-damhead_penthouse_flats`
- **Anchor:** cell `75,-61` (`mods/base/maps/region.json` → `base:damhead_terrace`, `turn 0`), node `Flats/Model` in [damhead_terrace.tscn](../../../mods/base/blocks/damhead_terrace.tscn#L79-L88)
- **Scene transform:** `Flats` at `position = Vector3(29, 0.095, -31)`, `rotation = Vector3(0, -1.5707963, 0)` (local `-Z` rear resident arrival door faces `+X` toward Reservoir Terrace at `x = 41.75 m` via `FlatsDrive0`; local `+Z` marquee and cantilevered balconies face `-X` toward the reservoir)
- **Source script:** [art/damhead_penthouse_flats.py](../../../art/damhead_penthouse_flats.py) (blob `5f1bc870`)
- **Reuse:** `1` live instance across `mods/base/blocks/` (`damhead_terrace.tscn`); `0` script/tool refs.
- **Measured mesh (`mods/base/models/damhead_penthouse_flats.glb`):** `1,572` triangles (`1,056` seen, `516` `solid-colonly`), `93,496` bytes, bounds `13.28 × 10.97 × 11.59 m` (`X × Y × Z`), `13.00 × 10.00 m` wall footprint on a `1.50 m` skirt (`y = -1.50..0.00 m`).

## Question answered
> *Trace the address from the street to the threshold and identify the first sign of habitation.*

- **Street-to-threshold address:** From Reservoir Terrace (`x = 41.75 m`), `FlatsDrive0` and stone apron lead straight west to the `-Z` rear resident arrival hood (`0.64 m` deep, `2.47 m` soffit) and flush open `REAR_DOOR` (`1.44 m` wide × `2.30 m` high, tightest doorway clearance); the central `3.40 m`-wide concierge lobby axis runs straight through to the `+Z` front `DOOR` (`1.70 × 2.40 m`) under a `0.95 m` dark-zinc marquee.
- **First sign of habitation:** The lit ground-floor concierge desk, brass resident mailbox wall, and brushed-steel twin lift doors visible directly inside the open lobby doors, crowned by two cantilevered glass-balustrade balconies and the cedar-clad setback penthouse.

## Demonstrated problem (`survey-done`)
**The west-wall mailbox cabinet overlaps and blocks the ground-floor west window while floating `4 cm` off the wall, and all four interior lobby lights float `16 cm` below the ceiling** ([art/damhead_penthouse_flats.py](../../../art/damhead_penthouse_flats.py#L101), [L153-L154](../../../art/damhead_penthouse_flats.py#L153-L154), [L164-L166](../../../art/damhead_penthouse_flats.py#L164-L166)):
1. **Mailbox-window clash + wall gap:** The west wall has a `2.20 m`-wide window gap at `z = +1.00..+3.20 m, y = 0.70..2.45 m`, and the brass mailbox cabinet is placed right across it at `z = +1.12..+3.48 m, y = 0.50..2.00 m`, spanning `x = -6.12..-5.78 m` (`4 cm` detached from the `x = -6.16 m` inner wall face and `50 cm` above the floor). In [study-damhead_penthouse_flats_current.jpg](study-damhead_penthouse_flats_current.jpg) (right panel), the wooden mailbox block sits bluntly in front of the west window pane leaving only a sliver of glass poking out above it.
2. **Floating lobby lights:** All `4` interior fixtures (`LIGHTS[:4]`, top face `y = 3.14 m`) float **`16 cm` detached** below the `GF = 3.30 m` ceiling with no stems (clearly visible in the right panel).

## Godot in-game check
Enter `Flats` from Reservoir Terrace (`75,-61`) via `FlatsDrive0` and turn right inside the lobby at `1.65 m` eye height: verify the brass mailbox bank blocking the lower two-thirds of the west window and hovering `4 cm` off the wall, and look up at the four lobby lights floating `16 cm` below the ceiling.

## Evidence & gaps
- **Present:** Blender 5.3.0 EEVEE 2-panel render ([study-damhead_penthouse_flats_current.jpg](study-damhead_penthouse_flats_current.jpg)), measured plan & section ([study-damhead_penthouse_flats_drawing.svg](study-damhead_penthouse_flats_drawing.svg)), verified `.tscn` and `.py` measurements.
- **Missing:** Live Godot runtime capture of `Flats` in cell `75,-61` (exterior grade around the `1.50 m` skirt and west marquee view untested in engine).
