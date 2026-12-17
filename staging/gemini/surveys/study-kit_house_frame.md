# Study: `kit_house_frame` — Framed house under construction (`oxgate_edge_e3`)

- **Reserve key:** `study-kit_house_frame` (`staging/gemini/reserve.csv` row 21)
- **Site verified in `mods/base/maps/region.json`:** cell `(-59, 78)` → `base:oxgate_edge_e3` (`turn = 0`)
- **Block & placement:** `mods/base/blocks/oxgate_edge_e3.tscn` · node `Buildings/Frame` · `Transform3D(0.10453, 0, -0.99452, 0, 1, 0, 0.99452, 0, 0.10453, 34.0, 0, 2.0)` (rotated `-84°` so local `+Z` front faces West toward the cul-de-sac turning bulb)
- **Source blob:** `7ceee17e56b59d1c3616defa070b10caaa21f8f7` (`art/kit_house_frame.py`)
- **Built asset:** `mods/base/models/kit_house_frame.glb` (`207,292 B`, `3,684` tris: `kit_house_frame` `2,460` tris / 11 surfaces, `solid-colonly` `1,224` tris / 1 surface; bbox `12.02 × 14.30 × 5.68 m`)
- **Reuse:** `3` live instances across `mods/base/blocks/` (`oxgate_edge_e3.tscn`, `oxgate_edge_s3.tscn`, `oxgate_edge_w4.tscn`); `0` runtime `.gd` references; `1` layout generator reference (`tools/make_oxgate_edge.py:75`).
- **Status / verdict:** `keep`
- **Proof & drawing:** [study-kit_house_frame_current.jpg](study-kit_house_frame_current.jpg) · [study-kit_house_frame_drawing.svg](study-kit_house_frame_drawing.svg)

## Question

> Trace the address from the street to the threshold and identify the first sign of habitation.

## Measured findings

1. **Street-to-threshold trace on `oxgate_edge_e3`:**
   - Approaching east along the `55.0 × 7.0 m` asphalt cul-de-sac `Stub` (`x = -46.0 .. +9.0, z = 0`) past finished `RanchNorth` and `RanchSouth` into the `18.0 × 18.0 m` turning bulb (`BulbWide`/`BulbDeep` centred at `(14.0, 0, 0)`, east edge at `x = +23.0`), a `3.0 × 3.5 m` gravel construction stub (`DriveFrame` at `(24.4, 0, 6.0)`, spanning `x = 22.9..25.9, z = 4.25..7.75`) leads directly toward the framed front face of `Frame` at `(34.0, 0, 2.0)`.
   - Because `Frame` is rotated `-84°`, its local `+Z` front slab edge (`z = +7.00` local) lands at block `(27.04, 0, 2.73)`, putting the `2.80 × 2.30 m` framed garage opening (`local x = +1.80, z = +6.93`) at block `(27.30, 0, 4.51)` — just `1.4 m` east of the gravel stub — and the `1.40 × 2.20 m` framed front entry (`local x = -2.20, z = +6.93`) directly facing the cul-de-sac bulb at block `(26.88, 0, 0.53)`.
   - Stepping up the single `0.18 m` slab edge (`SLAB_Y = 0.18 m`, buried stem wall to `-0.25 m`) enters a completely walkable framed shell: `_stud_wall_x` (`art/kit_house_frame.py:62-70`) cleanly cuts the `0.08 m` bottom sole plate at every doorway, giving **`1.40 × 2.20 m`** clear at the front entry, **`2.80 × 2.30 m`** at the garage opening, **`1.80 × 2.25 m`** through the central bearing stud wall (`z = -0.80`), and **`1.60 × 2.10 m`** out the rear patio slider framing (`z = -6.93`).

2. **First sign of habitation (active build crew):**
   - From `40–50 m` back along the cul-de-sac `Stub`, the open silhouette of 12 triangular pine roof trusses half-sheathed in warm OSB decking (`RIDGE_Y = 5.38 m`) reads unmistakably as a house mid-build rather than a finished residence or abandoned shell.
   - Reaching the turning bulb (`15–20 m` away), two unmistakable site-occupation cues sit immediately along the south (local `+X`) edge of the slab, clear by `1.05 m`:
     1. The molded **blue portable construction toilet** (`1.24 × 1.24 m` black skid base, translucent white dome + vent stack to `2.74 m`, local `x = +6.55, z = +5.40`, block `(29.31, 0, 9.08)`) right beside `DriveFrame`.
     2. The **banded 2×4 lumber & 4×8 OSB stack** on three sleepers (`1.35 × 4.60 m`, steel strapping bands, folded blue site tarp on top, local `x = +6.30, z = +0.50`, block `(34.16, 0, 8.32)`).

3. **Ground contact & geometry check:**
   - The `9.00 × 14.00 m` concrete slab extends `-0.25 m` below grade; the lumber stack's three `0.14 m` sleepers and the portable toilet's `0.12 m` black skid base rest flush at `y = 0.00 m`.
   - Visual inspection of [study-kit_house_frame_current.jpg](study-kit_house_frame_current.jpg) confirms crisp stud spacing, unobstructed doorway thresholds with zero sole-plate trip bars, clean OSB/Tyvek starter sheathing on the NW corner, half-sheathed roof trusses, and zero floating parts or z-fighting.

## One thing worth keeping

Keep `kit_house_frame` unchanged: its half-sheathed roof trusses, cut sole plates at all four walkable framed openings, buried `-0.25 m` concrete slab, and side-staged banded lumber stack + blue portable toilet tell the entire mid-construction story cleanly in `3,684` triangles.

## Matching in-game Godot check (when live verification runs)

1. Load cell `(-59, 78)` (`oxgate_edge_e3`) at noon and rain-21, walk from the cul-de-sac bulb across `DriveFrame` (`24.4, 0, 6.0`), step onto the `0.18 m` concrete slab through both the `1.40 m` front entry and `2.80 m` garage framing, pass through the `1.80 m` interior stud opening, and exit the rear slider opening to confirm clean collider gaps.
2. Check ground contact of the lumber sleepers and portable toilet skid on all three live edge lots (`oxgate_edge_e3`, `oxgate_edge_s3`, `oxgate_edge_w4`) to verify no sloped lot exposes the bottom edge of the skid or sleepers.

## Missing evidence

- No live Godot 4.7.2 runtime screenshots (noon or rain-21), GPU frame-time measurements, or interactive walk-through check (staging worktree has no `.godot/` import cache; current proof is a Blender 5.3.0 EEVEE render of `mods/base/models/kit_house_frame.glb`).
- No surrounding `oxgate_edge_e3` cul-de-sac asphalt, gravel `DriveFrame`, or neighbouring `RanchNorth`/`RanchSouth` rendered in the isolated Blender proof.
