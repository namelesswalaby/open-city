# Reserve visual planning study: `damhead_terraced_villa`

## Verified placement & source
- **Reserve row:** `#114` · `study-damhead_terraced_villa`
- **Anchor:** cell `75,-61` (`mods/base/maps/region.json` → `base:damhead_terrace`, `turn 0`), node `Villa/Model` in [damhead_terrace.tscn](../../../mods/base/blocks/damhead_terrace.tscn#L32-L41)
- **Scene transform:** `Villa` at `position = Vector3(29, 0.095, 0)`, `rotation = Vector3(0, -1.5707963, 0)` (local `-Z` street door faces `+X` toward Reservoir Terrace via `Drive` at `z = 3.2`; local `+Z` covered loggia and upper cedar penthouse face `-X` toward the reservoir)
- **Source script:** [art/damhead_terraced_villa.py](../../../art/damhead_terraced_villa.py) (blob `fbf174f9`)
- **Reuse:** `1` live instance across `mods/base/blocks/` (`damhead_terrace.tscn`); `0` script/tool refs.
- **Measured mesh (`mods/base/models/damhead_terraced_villa.glb`):** `1,440` triangles (`948` seen, `492` `solid-colonly`), `88,500` bytes, bounds `11.44 × 8.10 × 10.00 m` (`X × Y × Z`), `11.00 × 9.00 m` footprint on a `1.50 m` skirt (`y = -1.50..0.00 m`).

## Question answered
> *Trace the address from the street to the threshold and identify the first sign of habitation.*

- **Street-to-threshold address:** From Reservoir Terrace (`x = 41.75 m`), `Drive` and stone apron (`z = 3.2 m`) align squarely with the `-Z` rear arrival hood (`0.70 m` deep, `2.47 m` soffit) and flush open `REAR_DOOR` (`1.44 m` wide × `2.30 m` high, tightest doorway clearance) at `(+3.20, 0.00, -4.50)`.
- **First sign of habitation:** The propped-open oiled-cedar entry door leaf (`0.82 × 2.22 m`) opening directly past the kitchen island (`1.60 m+` clear walk) to the `2.20 × 2.35 m` `LOGGIA_DOOR`, built-in blue-fabric window seat beside the stone hearth, and `1.50 m`-deep reservoir loggia (`TERRACE_EXIT` `1.50 m` clear).

## Demonstrated problem (`survey-done`)
**The tilted upper roof slab leaves a `42 cm` open air gap above the upper cedar storey, the rear entry light sits on top of its concrete hood, and all four interior/loggia lights float `12.5 cm` below the ceiling** ([art/damhead_terraced_villa.py](../../../art/damhead_terraced_villa.py#L43-L49), [L98](../../../art/damhead_terraced_villa.py#L98), [L104-L115](../../../art/damhead_terraced_villa.py#L104-L115), [L145-L147](../../../art/damhead_terraced_villa.py#L145-L147)):
1. **Open `42 cm` upper-roof wedge gap:** The upper cedar master box ends flat at `UY0 = 6.04 m` (`GF + 0.24 + 2.65`), while the sloped slate roof slab rises linearly from `UY0` at its back edge (`z = -4.48`) to `UY0 + 0.42 m` at its front edge (`z = +1.15`) with **no sloped fascia or spandrel walls** closing the triangle. In [study-damhead_terraced_villa_current.jpg](study-damhead_terraced_villa_current.jpg) (left panel), blue sky shows straight through the `42 cm` slot under the front eave.
2. **Hood lamp atop roof & floating soffit lights:** The rear concrete hood occupies `y = 2.47..2.57 m`, while the arrival lamp at `(+3.20, 2.55, -4.80)` sits at `y = 2.53..2.615 m` **on top of the concrete canopy** (clearly visible in the right panel); all `4` interior + loggia lights (`top y = 3.025 m`) float **`12.5 cm` detached** below the `3.15 m` oak ceiling soffit.

## Godot in-game check
Approach `Villa` from Reservoir Terrace (`75,-61`) along `Drive` at `1.65 m` eye height: spot the arrival lamp sitting on top of the rear concrete hood, then walk round to the reservoir side (`-X`) and look up at the upper cedar master storey to see sky shining through the `42 cm` open wedge under the tilted slate roof.

## Evidence & gaps
- **Present:** Blender 5.3.0 EEVEE 2-panel render ([study-damhead_terraced_villa_current.jpg](study-damhead_terraced_villa_current.jpg)), measured plan & section ([study-damhead_terraced_villa_drawing.svg](study-damhead_terraced_villa_drawing.svg)), verified `.tscn` and `.py` measurements.
- **Missing:** Live Godot runtime verification of `Villa` (`metadata/height = 6.6`) roof-wedge visibility from the reservoir promenade and terrace walk in cell `75,-61`.
