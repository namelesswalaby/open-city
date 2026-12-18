# Reserve visual planning study: `mrmc_office`

## Verified placement & source
- **Reserve row:** `#124` · `study-mrmc_office`
- **Anchor:** cell `-66,1` (`mods/base/maps/region.json` → `base:mrmc_i2`, `turn 0`), node `Office1` in [mrmc_i2.tscn](../../../mods/base/blocks/mrmc_i2.tscn)
- **Scene transform:** `Transform3D(0.0, 0, 1.0, 0, 1, 0, -1.0, 0, 0.0, 15.0, 0.0, -4.0)` (rotated `+90°` so local `+Z` entrance canopy faces `+X` east toward the MRMC campus avenue)
- **Source script:** [art/mrmc.py](../../../art/mrmc.py#L298-L330) (blob `f302daab`)
- **Reuse:** `1` live instance (`mrmc_i2.tscn`); referenced by `tools/make_mrmc.py:61`.
- **Measured mesh (`mods/base/models/mrmc_office.glb`):** `1,920` triangles (`1,908` seen, `12` `solid-colonly`), `111,084` bytes, bounds `34.60 × 47.80 × 28.55 m` (`X × Y × Z`).

## Question answered
> *Locate the public approach or operating point and measure its tightest clearance at human height.*

- **Public approach:** Visitors approach the `+Z` entrance canopy (`14.00 m` wide × `6.00 m` deep, soffit at `y = 4.10 m`), passing cleanly between the two `0.30 × 0.30 m` steel canopy posts at `x = ±6.50, z = +5.60` (`12.70 m` clear width between posts, `4.10 m` clear headroom — well above the `0.70 × 1.80 m` player).
- **Tightest clearance at human height (`1.75 m`):** Closed exterior facade (`solid-colonly` is one `34 × 42.8 × 22 m` box behind `z = 0.00`). Under the canopy, players walk straight up to the `10.0 × 4.0 m` entrance glass plane standing `0.60 m` proud of the solid wall (`z = +0.60`), which has no collider.

## Demonstrated problem (`survey-done`)
**The `10.0 × 4.0 m` entrance glass slab stands `0.60 m` proud of the tower wall with open side ends, zero perimeter frame, and a `10 cm` gap below the canopy soffit** ([art/mrmc.py](../../../art/mrmc.py#L305), [L323-L327](../../../art/mrmc.py#L323-L327)):
- Line 323 places `o.box((0, 2.0, 0.6), (10.0, 4.0, 0.1), m["glass"])` as an isolated freestanding glass sheet (`z = 0.55..0.65 m, y = 0.00..4.00 m`) `0.55 m` clear in front of the `z = 0.00` concrete tower face and `0.05 m` in front of the `0.50 m`-deep concrete vertical fins, with **no side return walls** closing `x = ±5.0` and a **`0.10 m` open air gap** between its top (`y = 4.00 m`) and the canopy soffit (`y = 4.10 m`). In [study-mrmc_office_current.jpg](study-mrmc_office_current.jpg) (right panel), the unframed grey glass slab reads as a detached sheet floating across the concrete fins under the canopy.

## Godot in-game check
Walk under the east-facing blue canopy of `Office1` in cell `-66,1` (`mrmc_i2`) at `1.65 m` eye height: inspect the ends (`x = ±5.0`) and top edge (`y = 4.00 m`) of the entrance glass slab where it stands `0.60 m` detached in front of the concrete wall and `0.10 m` below the canopy soffit.

## Evidence & gaps
- **Present:** Blender 5.3.0 EEVEE 2-panel render ([study-mrmc_office_current.jpg](study-mrmc_office_current.jpg)), measured ground plan & canopy section ([study-mrmc_office_drawing.svg](study-mrmc_office_drawing.svg)), verified `.py` and `.tscn` data.
- **Missing:** Live Godot runtime capture of `Office1` approach along the MRMC avenue in cell `-66,1`.
