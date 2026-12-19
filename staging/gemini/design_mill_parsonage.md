# `mill_parsonage` — 1838 Tolvermill Glebe Parsonage & Study

**Town**: Tolvermill (The Green / Glebe edge beside Tolvermill Church)  
**Round**: Standing List Round 21 (1/4)  
**Canonical lore**: `mods/base/lore/city.md:592-605` — *"Civic: Tolvermill Church (1834); the Schoolroom (1852)... No house newer than 1860 until 2005. The miller's family owned the land round the green and never sold a lot; the new row is on the glebe, which the church sold."*

## Already there

Checked `art/data/mill_*.json` (37 models), `mods/base/blocks/mill*.tscn`, and `mods/base/lore/city.md`:

- **Existing Tolvermill models (37)**: `mill_bandstand`, `mill_barber`, `mill_boarded_house`, `mill_boathouse`, `mill_cafe`, `mill_church`, `mill_cider_house`, `mill_clinic`, `mill_cooperage`, `mill_covered_bridge`, `mill_creamery`, `mill_dam`, `mill_firehouse`, `mill_frame_house`, `mill_garage`, `mill_gate`, `mill_glebe_duplex`, `mill_grain_barn`, `mill_greenhouse`, `mill_hardware`, `mill_headgate`, `mill_laundromat`, `mill_livery_stable`, `mill_miller_house`, `mill_pharmacy`, `mill_post_office` (held), `mill_pub`, `mill_schoolroom`, `mill_shaft`, `mill_smithy`, `mill_stone_bed`, `mill_stones`, `mill_stone_bed`, `mill_store`, `mill_township_hall`, `mill_union_hall`, `mill_wheel`, `mill_works_shelter` (plus `mill.tscn` / `mill_falls.tscn` blocks).
- **Gap filled**: Tolvermill has its 1834 church (`mill_church`), 1852 schoolroom (`mill_schoolroom`), and modern glebe duplexes (`mill_glebe_duplex`), but no historic 1838 Glebe Parsonage anchoring the edge between the churchyard and the old glebe land.

## Why it exists

Provides a dignified two-storey 1838 Federal-Revival white-clapboard parsonage matching Tolvermill Church's heritage woodwork, visually bridging the historic church green and the 2005 glebe housing row.

## Size & siting

- **Overall footprint**: ~`14.0 × 10.6 × 9.0 m` (`x = -6.70 .. +7.30 m`, `z = -5.40 .. +5.20 m`, `y = 0.00 .. 9.00 m`).
- **Orientation**: `+Z` is the symmetrical 5-bay front facade facing the green; `-Z` is the rear garden & glebe side; `+X` carries the deep columned side study veranda overlooking the churchyard.
- **Main block**: `11.20 × 8.40 m` (`x = -6.40 .. +4.80 m`, `z = -4.20 .. +4.20 m`), 2 storeys (`y = 0.68 .. 6.18 m` eaves, `8.28 m` slate gable ridge) over a `0.68 m` coursed creek-limestone foundation, flanked by twin brick end chimneys rising to `9.00 m`.

## Access, doors & stairs

- **Front portico (`+Z`, `x = -0.80 m`)**: 4-step creek-limestone stair (`4 × 0.170 m` risers, `0.30 m` treads) with dark-iron handrails climbing to a pedimented Georgian columned stoop and open walk-in front doorway (`1.24 × 2.24 m`) crowned by a semicircular glazed fanlight.
- **Rear entrance & `1:12` ramp (`-Z`)**: Open rear garden doorway (`1.20 × 2.20 m` at `x = -0.80 m`) served by a `1.40 m` deep rear landing, a 4-step stone stair (`-X` side), and a full `1:12` timber access ramp (`8.16 m` run along `-Z` from `x = +6.60, y = 0.00` to `x = -1.56, y = 0.68`) with white spindle/rail guardrails.
- **East side veranda (`+X`, `x = +4.80 .. +7.20 m`)**: Columned timber study porch with painted slate-grey deck (`y = 0.68 m`), white spindle balustrade, and two wooden porch chairs under a standing-seam dark-tin shed roof.
- **Walkable ground floor**: Center-hall pine passage from front to back; west parlor with brick hearth fireplace, mantle & seating; east pastor's study with built-in bookshelves, oak writing desk & brass desk lamp.

## Signs (blank `sign_panel`)

- **Freestanding parish notice board**: `0.78 × 0.56 m` blank `sign_panel` in a dark bottle-green timber frame on twin white posts beside the front stoop (`x = -4.20, z = +5.05 m`, `+Z` face).

## Parts & materials

- **Two parts**: `mill_parsonage` (visible mesh) + `solid-colonly` (plinth, exterior walls leaving `+Z`/`-Z` doorways open, front/rear stairs & `1:12` ramp, porch deck & railings, interior furniture).
- **Role palette**: `clapboard` (warm off-white painted clapboard siding), `trim` (crisp white Federal cornice, cornerboards, portico columns & spindle balusters), `shutter_green` (heritage bottle-green louvered shutters, open front door leaf & notice-board frame), `stone` (coursed creek-limestone plinth & steps), `brick` (warm red-brick end chimneys & parlor hearth), `slate` (dark Welsh-slate main gable roof & porch tin), `porch_deck` (slate-grey painted porch & ramp boards), `floor_pine` (interior honey-pine plank floor), `oak` (study desk, bookshelves, chairs & interior mantle), `iron` (stoop handrails & chimney pots), `glass` (multipane windows & fanlight), `lamp` (portico lantern & study desk lamp), `sign_panel` (blank parish notice board).
