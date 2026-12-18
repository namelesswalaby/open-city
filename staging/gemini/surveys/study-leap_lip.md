# Reserve visual planning study: `leap_lip`

## Verified placement & source
- **Reserve row:** `#120` · `study-leap_lip`
- **Anchor:** cell `78,56` (`mods/base/maps/region.json` → `base:quarry_leap`, `turn 0`), node `Ledge` in [quarry_leap.tscn](../../../mods/base/blocks/quarry_leap.tscn)
- **Scene transform:** `Transform3D(0.95783, 0, -0.28735, 0, 1, 0, 0.28735, 0, 0.95783, 34.943, 0, 33.524)` (broken ramp ledge cantilevers `-X` out over the quarry rim)
- **Source script:** [art/quarry_pit.py](../../../art/quarry_pit.py#L345-L361) (blob `534f2f88`)
- **Reuse:** `1` live instance (`quarry_leap.tscn`); referenced by `tools/make_quarry_pit.py:342`.
- **Measured mesh (`mods/base/models/leap_lip.glb`):** `148` triangles (`128` seen, `20` `solid-colonly`), `10,948` bytes, bounds `6.509 × 0.76 × 10.00 m` (`X × Y × Z`).

## Question answered
> *Locate the public approach or operating point and measure its tightest clearance at human height.*

- **Public approach:** Players or vehicles approach from the land side (`+X`, `x = +2.00 m`) where the `10.00 m`-wide broken concrete ramp slab starts flush with the ground (`y = 0.00 m`) and rises gently (`~1 in 24`) to `y = +0.25 m` at its cantilevered pit lip (`x = -4.00..-4.40 m`).
- **Tightest clearance at human height (`1.75 m`):** Open sky and `10.0 m` unrestricted ramp width across the ledge (zero overhead obstruction); six rusted rebar stubs project `0.50 m` past the broken lip (`x = -4.50 m`) below deck level (`y = 0.00..-0.40 m`).

## Demonstrated problem (`survey-done`)
**All three decorative concrete crack bars float up to `23 cm` in mid-air above the sloped ramp slab** ([art/quarry_pit.py](../../../art/quarry_pit.py#L351-L355)):
- The concrete slab's top face slopes linearly from `y = 0.00 m` at the landward edge (`x = +2.00 m`) up to `y = +0.25 m` at the pit lip (`x = -4.00 m`).
- However, lines 354–355 draw the three `5.00 m`-long crack strips (`x = -3.50..+1.50 m` at `z = -3.0, +0.5, +3.4`) as **horizontal flat boxes at constant `y = +0.255 m`**. At their landward ends (`x = +1.50 m`), the sloped slab surface is at `y = +0.021 m`, leaving all three dark concrete strips **floating `23.4 cm` in empty air** casting floating shadows across the ramp surface, clearly visible in [study-leap_lip_current.jpg](study-leap_lip_current.jpg) (both panels, especially the low-angle profile on the right).

## Godot in-game check
Walk or drive onto `Ledge` from the land side in cell `78,56` (`quarry_leap`) at `1.65 m` eye height: look down at the three dark crack bars hovering `~23 cm` above the entry slope and sticking out like rigid grey rods in mid-air.

## Evidence & gaps
- **Present:** Blender 5.3.0 EEVEE 2-panel render ([study-leap_lip_current.jpg](study-leap_lip_current.jpg)), measured plan & section ([study-leap_lip_drawing.svg](study-leap_lip_drawing.svg)), verified `.py` and `.tscn` data.
- **Missing:** Live Godot runtime capture of `Ledge` against the rim rock face in cell `78,56` (rebar visibility over the drop untested in engine).
