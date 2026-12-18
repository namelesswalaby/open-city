# Reserve visual planning study: `damhead_realty_office`

## Verified placement & source
- **Reserve row:** `#112` · `study-damhead_realty_office`
- **Anchor:** cell `75,-60` (`mods/base/maps/region.json` → `base:damhead_promenade`, `turn 0`), node `Realty/Model` in [damhead_promenade.tscn](../../../mods/base/blocks/damhead_promenade.tscn#L170-L179)
- **Scene transform:** `Realty` at `position = Vector3(29, 0.095, 32)`, `rotation = Vector3(0, 1.5707963, 0)` (local `+Z` bronze showcase bay and front door face `+X` directly onto Reservoir Promenade via `RealtyDrive0` at `z = 29.9`)
- **Source script:** [art/damhead_realty_office.py](../../../art/damhead_realty_office.py) (blob `fa197afb`)
- **Reuse:** `1` live instance across `mods/base/blocks/` (`damhead_promenade.tscn`); `0` script/tool refs.
- **Measured mesh (`mods/base/models/damhead_realty_office.glb`):** `1,212` triangles (`816` seen, `396` `solid-colonly`), `75,064` bytes, bounds `8.16 × 5.75 × 9.275 m` (`X × Y × Z`), `8.00 × 8.00 m` ashlar footprint on a `1.50 m` skirt (`y = -1.50..0.00 m`).

## Question answered
> *Locate the public approach or operating point and measure its tightest clearance at human height.*

- **Public approach:** Directly from Reservoir Promenade (`x = 41.75 m`) across `RealtyDrive0` (`z = 29.9 m`) to the east-facing `+Z` showroom facade (`0.48 m`-projecting bronze listing showcase bay at left, `0.72 m` slate entry hood and open `DOOR` at right, `x = +2.10, z = +4.00`).
- **Tightest clearance at human height (`1.75 m`):** `1.36 m` wide × `2.28 m` high at `REAR_DOOR` (`(+2.10, 0.00, -4.00)`), and `1.44 m` × `2.30 m` at the public front `DOOR`; inside the `7.32 × 7.32 m` showroom, the perimeter loop around the central contour-model table maintains `> 1.65 m` clear width (well over the `0.70 × 1.80 m` player).

## Demonstrated problem (`survey-done`)
**Three showcase listing cards float in mid-air without wires, the exterior entry lamp sits on top of the door hood, and all four interior lights float `14 cm` below the ceiling** ([art/damhead_realty_office.py](../../../art/damhead_realty_office.py#L74-L80), [L122-L124](../../../art/damhead_realty_office.py#L122-L124), [L132](../../../art/damhead_realty_office.py#L132), [L152-L154](../../../art/damhead_realty_office.py#L152-L154)):
1. **Unanchored showcase cards:** Three brass-framed backlit listing panels (`0.58 × 0.78 m`) at `y = 0.99..1.77 m, z = +4.18 m` have **zero suspension wires, rails, or plinth stands** — hovering `0.54 m` above the bay sill (`y = 0.45 m`) and `0.65 m` below the bay header (`y = 2.42 m`), plainly visible in [study-damhead_realty_office_current.jpg](study-damhead_realty_office_current.jpg) (right panel).
2. **Hood light atop roof & floating interior lights:** The front entry hood occupies `y = 2.45..2.55 m`, while its lamp (`(+2.10, 2.52, +4.38)`) sits at `y = 2.50..2.58 m` **on top of the hood roof** (visible in left panel); all `4` interior lights (`top y = 3.11 m`) float **`14 cm` below** the `GF = 3.25 m` ceiling (visible through the open door in right panel).

## Godot in-game check
Walk up `RealtyDrive0` from Reservoir Promenade (`75,-60`) at `1.65 m` eye height: inspect the bronze showcase bay for the three wire-free floating listing cards, glance up at the lamp sitting atop the entry hood, and look through `DOOR` at the four interior lamps floating `14 cm` below the ceiling.

## Evidence & gaps
- **Present:** Blender 5.3.0 EEVEE 2-panel render ([study-damhead_realty_office_current.jpg](study-damhead_realty_office_current.jpg)), measured plan & section ([study-damhead_realty_office_drawing.svg](study-damhead_realty_office_drawing.svg)), verified `.tscn` and `.py` measurements.
- **Missing:** Live Godot runtime capture of `Realty` in cell `75,-60` (emissive glow strength on the blank backlit listing cards via `glow.gd` untested in engine).
