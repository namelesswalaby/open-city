# `mill_miller_house` — The Miller's House (Tolvermill, 1812)

## Already there
Checked `mods/base/models/` (`mill_*`, 25 models), `mods/base/lore/city.md` ("Tolvermill", lines 583–616), and `staging/gemini/models.md`:
- **Existing `mill_*` models:** `mill_barber`, `mill_boarded_house`, `mill_cafe`, `mill_church`, `mill_clinic`, `mill_dam`, `mill_firehouse`, `mill_frame_house`, `mill_garage`, `mill_gate`, `mill_glebe_duplex`, `mill_hardware`, `mill_headgate`, `mill_laundromat`, `mill_pharmacy`, `mill_post_office` (HOLD), `mill_pub`, `mill_schoolroom`, `mill_shaft`, `mill_stone_bed`, `mill_stones`, `mill_store`, `mill_union_hall`, `mill_wheel`, `mill_works_shelter`.
- **Lore (`mods/base/lore/city.md:587-588, 598, 611`):** *"Built: the grist mill on its stone base at the dam's end, the miller's house, the covered bridge."* · *"The miller's family never sold it, or its water, and set the stones grinding again: Tolvermill Flour is ground there and is not Megacorp's."*
- **Gap:** No model exists for the miller's house — one of the village's three founding 1800–1825 structures.

## Why it exists
The 1812 sandstone-and-clapboard house built by the founding miller overlooking the millpond and green, visibly older and more substantial than the standard village frame houses (`mill_frame_house`), reflecting the independent family that still owns the mill and its water rights.

## Size & Footprint
- **Overall footprint:** `12.6 × 13.8 m` (`x ∈ [-6.3, +6.3]`, `z ∈ [-7.4, +6.4]`), height `9.6 m` to the brick chimney pots (`+Z` green/mill lane front, `-Z` rear kitchen ell & yard, origin on ground at middle `y = 0.00 m`).
- **Main Block:** `11.2 × 8.6 m` (`x ∈ [-5.6, +5.6]`, `z ∈ [-4.3, +4.3]`), two storeys: coursed sandstone ground floor (`y = 0..3.25 m`), pale-cream clapboard second floor (`y = 3.25..6.20 m`) with forest-green louvered shutters, pitched Welsh-slate gable roof (`ridge = 8.65 m`), paired gable-end red-brick chimneys (`9.6 m`).
- **Front Covered Porch (`+Z`):** `8.4 × 1.8 m` (`x ∈ [-4.2, +4.2]`, `z ∈ [+4.3, +6.1]`), sloped dark-slate porch roof on four square cream columns, flanked by a low stone front garden wall and a weathered granite millstone display beside the front walk.
- **Rear Kitchen & Sample Ell (`-Z`):** `4.6 × 2.8 m` (`x ∈ [+0.6, +5.2]`, `z ∈ [-7.1, -4.3]`), single-storey stone-and-clapboard rear ell under a pitched slate roof (`ridge = 5.10 m`).

## Doors, Access, Stairs & Interior
- **Step-free entry (`FLOOR_Y = 0.04 m`):** Flush flagged walk onto the front porch through an open `1.30 × 2.25 m` forest-green front door (`x = 0.0, z = +4.30`), and a step-free `1.15 × 2.15 m` rear kitchen ell door (`x = +2.90, z = -7.10`).
- **Interior stair:** Straight-flight oak staircase rising along the west central hall edge toward the closed second floor (`FLOOR2_Y = 3.25 m`).
- **Walkable ground floor:** Central oak hall with open `1.60 × 2.40 m` doorways west and east; west parlor with sandstone hearth, oak mantel, braided rug & settee; east miller's office with ledger desk, blank water-rights wall map board, and stacked canvas sacks of Tolvermill Flour leading through an open passage into the rear kitchen & grain-sample ell.

## Parts & Blank Signs
- **Parts (2):** `mill_miller_house` (visual mesh) + `solid-colonly` (walls, roofs, chimneys, porch columns, garden wall, millstone, stair & main furniture; doorways and passages open).
- **Blank `sign_panel` faces (no text):**
  1. Front porch header carved sandstone date/name tablet (`1.10 × 0.34 m`, `+Z`, centered over front door).
  2. Front gatepost wooden plaque (`0.72 × 0.34 m`, `+Z`, at `x = -2.25, z = +6.15`).
  3. Interior east-office wall water-rights map board (`1.30 × 0.85 m`, `-X`).
- **Triangle budget:** `<= 7,000` total (`<= 5,500` visual).
