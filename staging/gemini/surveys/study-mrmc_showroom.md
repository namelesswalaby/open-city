# Reserve visual planning study: `mrmc_showroom`

## Verified placement & source
- **Reserve row:** `#125` · `study-mrmc_showroom`
- **Anchor:** cell `-66,2` (`mods/base/maps/region.json` → `base:mrmc_i3`, `turn 0`), node `Showroom1` in [mrmc_i3.tscn](../../../mods/base/blocks/mrmc_i3.tscn)
- **Scene transform:** `Transform3D(0.0, 0, 1.0, 0, 1, 0, -1.0, 0, 0.0, 20.0, 0.0, 0.0)` (rotated `+90°` so local `+Z` doorway faces `+X` east toward the MRMC street)
- **Source script:** [art/mrmc.py](../../../art/mrmc.py#L334-L356) (blob `f302daab`)
- **Reuse:** `1` live instance (`mrmc_i3.tscn`); referenced by `tools/make_mrmc.py:62`.
- **Measured mesh (`mods/base/models/mrmc_showroom.glb`):** `1,284` triangles (`1,008` seen, `276` `solid-colonly`), `70,460` bytes, bounds `39.00 × 7.60 × 21.00 m` (`X × Y × Z`).

## Question answered
> *Locate the public approach or operating point and measure its tightest clearance at human height.*

- **Public approach:** From the MRMC east avenue (`+X`), visitors step onto the `38.00 × 20.00 m` stone plinth (`y = 0.00..0.30 m`, projecting `1.00 m` all round outside the glass walls) and enter the centered open doorway at `(0.0, 0.30, 0.0)` (`3.20 m` wide × `2.70 m` clear height above the plinth floor, framed cleanly between mullions at `x = ±2.00 m`).
- **Tightest clearance at human height (`1.75 m`):** `3.20 m` wide × `2.70 m` high at the open front doorway (well clear of the `0.70 × 1.80 m` player). Inside the `36.0 × 18.0 m` open glass hall, three `4.40 m`-diameter cylindrical robot display plinths (`y = 0.30..0.82 m` at `(-11, -9)`, `(0, -10)`, `(+11, -9)`) leave `> 6.50 m` clear circulation on every side.

## Worth keeping (`keep`)
Crisp Miesian glass-pavilion silhouette: the `1.50 m` overhanging white roof slab with amber stripe, clean vertical mullions aligned clear of the `3.20 m` doorway, transparent full-height glazing, and three banded circular display plinths read cleanly both from the avenue and inside ([study-mrmc_showroom_current.jpg](study-mrmc_showroom_current.jpg)).

## Godot in-game check
Walk up to `Showroom1` in cell `-66,2` (`mrmc_i3`) and step onto the `0.30 m` stone plinth into the `3.20 m` doorway at `1.65 m` eye height: verify the `0.30 m` plinth riser is climbable without snagging and that the three robot plinths inside sit cleanly on the `y = 0.30 m` stone floor.

## Evidence & gaps
- **Present:** Blender 5.3.0 EEVEE 2-panel render ([study-mrmc_showroom_current.jpg](study-mrmc_showroom_current.jpg)), measured pavilion plan & section ([study-mrmc_showroom_drawing.svg](study-mrmc_showroom_drawing.svg)), verified `.py` and `.tscn` data.
- **Missing:** Live Godot runtime step-up check on the `0.30 m` plinth perimeter in cell `-66,2`.
