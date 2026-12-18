# Reserve visual planning study: `damhead_fine_dining_terrace`

## Verified placement & source
- **Reserve row:** `#108` · `study-damhead_fine_dining_terrace`
- **Anchor:** cell `75,-60` (`mods/base/maps/region.json` → `base:damhead_promenade`, `turn 0`), node `Dining/Model` in [damhead_promenade.tscn](../../../mods/base/blocks/damhead_promenade.tscn#L72-L81)
- **Scene transform:** `Dining` at `position = Vector3(29, 0.095, -10)`, `rotation = Vector3(0, -1.5707963, 0)` (local `+Z` pergola terrace faces `-X` toward the reservoir; rear `-Z` `SERVICE_DOOR` faces `+X` toward Reservoir Promenade, with two stone drives `DiningDrive0`/`DiningDrive1` at `z = -14.4` and `-2.0`)
- **Source script:** [art/damhead_fine_dining_terrace.py](../../../art/damhead_fine_dining_terrace.py) (blob `3b82c07e`)
- **Reuse:** `1` live instance across `mods/base/blocks/` (`damhead_promenade.tscn`); `0` script/tool refs.
- **Measured mesh (`mods/base/models/damhead_fine_dining_terrace.glb`):** `1,560` triangles (`1,044` seen, `516` `solid-colonly`), `94,824` bytes, bounds `13.44 × 6.53 × 10.68 m` (`X × Y × Z`), `13.00 × 10.00 m` deck on a `1.50 m` skirt (`y = -1.50..0.00 m`).

## Question answered
> *Locate the public approach or operating point and measure its tightest clearance at human height.*

- **Public approach:** From Reservoir Promenade (`x = 41.75 m`), guests walk along the painted south flank path (`z = -2.0 m`) round to the reservoir-facing `+Z` terrace balustrade entry `TERRACE_ENTRY` (`1.80 m` wide clear at `x = +3.50..+5.30, z = +5.00`) and straight into `HOST_DOOR` (`1.60 m` wide × `2.38 m` high at `x = +4.40, z = +2.60`), or via the `2.40 × 2.40 m` `TERRACE_DOOR` slider onto the `2.40 m`-deep pergola deck.
- **Tightest clearance at human height (`1.75 m`):** `1.38 m` wide × `2.28 m` high at rear `SERVICE_DOOR` (`(-4.40, 0.00, -5.00)`), and `1.60 m` × `2.38 m` at the public `HOST_DOOR` (both well over `0.70 × 1.80 m`; dining hall interior has `> 2.40 m` clear around the host podium and show-kitchen pass).

## Demonstrated problem (`survey-done`)
**All six practical light boxes float detached in mid-air beneath the ceiling and open pergola** ([art/damhead_fine_dining_terrace.py](../../../art/damhead_fine_dining_terrace.py#L83-L90), [L167-L169](../../../art/damhead_fine_dining_terrace.py#L167-L169)):
- The `4` interior dining/kitchen lamps sit at `y = 3.25 m` (trim top `y = 3.315 m`) beneath the flat `GF = 3.50 m` timber ceiling — leaving an unsupported **`18.5 cm` air gap** with zero suspension rods.
- The `2` front pergola terrace lamps at `(-2.40, 2.96, +3.80)` and `(+2.20, 2.96, +3.80)` (trim top `y = 3.025 m`) sit **`11.5 cm` below the cedar pergola rafters** (`y = 3.14..3.30 m`) and offset horizontally between the integer `1.00 m` rafter spacing (`x = -2, -3, +2, +3`), hovering visibly in open sky in [study-damhead_fine_dining_terrace_current.jpg](study-damhead_fine_dining_terrace_current.jpg) (right panel).

## Godot in-game check
Walk onto `Dining`'s west-facing pergola terrace (`75,-60`) and look up under the cedar rafters and through the glazed dining-hall front at `1.65 m` eye height: confirm the two terrace lamp squares hovering below the open pergola slats and the four interior lamp squares detached `18.5 cm` beneath the oak ceiling.

## Evidence & gaps
- **Present:** Blender 5.3.0 EEVEE 2-panel render ([study-damhead_fine_dining_terrace_current.jpg](study-damhead_fine_dining_terrace_current.jpg)), measured plan & section ([study-damhead_fine_dining_terrace_drawing.svg](study-damhead_fine_dining_terrace_drawing.svg)), verified `.tscn` and `.py` measurements.
- **Missing:** Live Godot runtime check of the rotated promenade-to-terrace walk path (`Dining` `+Z` faces west away from `x = 41.75` promenade; painted path wraps via `z = -2.0`).
