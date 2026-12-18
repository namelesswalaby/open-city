# Reserve visual planning study: `damhead_boutique_inn`

## Verified placement & source
- **Reserve row:** `#107` · `study-damhead_boutique_inn`
- **Anchor:** cell `75,-60` (`mods/base/maps/region.json` → `base:damhead_promenade`, `turn 0`), node `Inn/Model` in [damhead_promenade.tscn](../../../mods/base/blocks/damhead_promenade.tscn#L32-L41)
- **Scene transform:** `Inn` at `position = Vector3(29, 0.095, -31)`, `rotation = Vector3(0, 1.5707963, 0)` (local `+Z` front portico faces `+X` toward the Reservoir Promenade at `x = 41.75 m` via `InnDrive0` and stone apron)
- **Source script:** [art/damhead_boutique_inn.py](../../../art/damhead_boutique_inn.py) (blob `a9617030`)
- **Reuse:** `1` live instance across `mods/base/blocks/` (`damhead_promenade.tscn`); `0` script/tool refs.
- **Measured mesh (`mods/base/models/damhead_boutique_inn.glb`):** `1,836` triangles (`1,284` seen, `552` `solid-colonly`), `108,632` bytes, bounds `14.44 × 10.25 × 11.58 m` (`X × Y × Z`), `14.00 × 10.00 m` wall footprint on a `1.50 m` foundation skirt (`y = -1.50..0.00 m`).

## Question answered
> *Locate the public approach or operating point and measure its tightest clearance at human height.*

- **Public approach:** From Reservoir Promenade (`x = 41.75 m`), guests cross the `3.60 m` stone apron (`InnDrive0` / `InnUpper0` / `InnLower0`) to the `+Z` stone-and-timber front portico (`2.28 m` clear between the `0.22 m` square columns at `x = ±1.25 m`, `2.58 m` soffit height) and enter the flush open main door `DOOR` at `(0.00, 0.00, +5.00)` (`1.64 m` wide × `2.38 m` high).
- **Tightest clearance at human height (`1.75 m`):** `1.40 m` wide × `2.28 m` high at `REAR_DOOR` (`(-1.20, 0.00, -5.00)`), and `1.64 m` × `2.38 m` at the public front `DOOR` — both well above the `0.70 × 1.80 m` player envelope. Inside the lobby, the central axis passes between the reception desk (`x = -4.20..-1.60`) and east bar (`x = +4.95..+5.59`) with `> 2.60 m` clear width.

## Demonstrated problem (`survey-done`)
**Two interior lobby fixtures float detached in mid-air with zero structural supports** ([art/damhead_boutique_inn.py](../../../art/damhead_boutique_inn.py#L174-L179)):
1. **Floating key board:** `b.box((-2.90, 1.55, -2.40), (1.60, 0.90, 0.08), m["timber"])` and its brass pigeonhole panel (`z = -2.35`) sit at `z = -2.40 m`, `y = 1.10..2.00 m`, where **no interior partition wall exists** — the rear wall inner face is `2.26 m` behind it at `z = -4.66 m`. In [study-damhead_boutique_inn_current.jpg](study-damhead_boutique_inn_current.jpg) (right panel), the board hangs visibly in empty air behind the reception desk and eclipses the rear window.
2. **Floating luggage rail:** `b.box((-6.30, 1.55, 2.85), (0.06, 0.06, 1.56), m["tin_yellow"])` hovers `1.07 m` above the wooden luggage plinth (`y = 0.00..0.48 m`) and `0.33 m` clear of the west wall (`x = -6.66 m`) with zero vertical stanchions or wall brackets (visible at upper left of the right panel).

## Godot in-game check
Walk from Reservoir Promenade (`75,-60`) into `Inn` through the east-facing `+Z` portico, look left past the reception desk toward the west wall and rear wall at `1.65 m` eye height: verify the hovering key board (`z = -2.40`) and hovering brass rail (`x = -6.30, y = 1.55`), and confirm `Inn` skirt seating (`y = 0.095 m` base) meets the stone apron cleanly.

## Evidence & gaps
- **Present:** Blender 5.3.0 EEVEE 2-panel render ([study-damhead_boutique_inn_current.jpg](study-damhead_boutique_inn_current.jpg)), measured plan & section ([study-damhead_boutique_inn_drawing.svg](study-damhead_boutique_inn_drawing.svg)), verified `.tscn` and `.py` source measurements.
- **Missing:** Live Godot runtime capture in cell `75,-60` (untested in headless pass; apron-to-threshold step height on sloped terrain not captured).
