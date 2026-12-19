# `mill_grain_barn` — Tolvermill Grain Receiving Barn & Flour Shed (1842)

## Already there
Checked `mods/base/models/` (`mill_*`, 26 models), `mods/base/lore/city.md` ("Tolvermill", lines 583–616), and `staging/gemini/models.md`:
- **Existing `mill_*` models:** `mill_barber`, `mill_boarded_house`, `mill_cafe`, `mill_church`, `mill_clinic`, `mill_dam`, `mill_firehouse`, `mill_frame_house`, `mill_garage`, `mill_gate`, `mill_glebe_duplex`, `mill_hardware`, `mill_headgate`, `mill_laundromat`, `mill_miller_house`, `mill_pharmacy`, `mill_post_office` (HOLD), `mill_pub`, `mill_schoolroom`, `mill_shaft`, `mill_stone_bed`, `mill_stones`, `mill_store`, `mill_union_hall`, `mill_wheel`, `mill_works_shelter`.
- **Lore (`mods/base/lore/city.md:585-588, 592`):** *"The farms brought their grain... The miller's family never sold it, or its water, and set the stones grinding again: Tolvermill Flour is ground there and is not Megacorp's. In autumn, when the corn is in, the festival's tents go up on the street."*
- **Gap:** No grain receiving barn or flour-loading wagon shed exists for Tolvermill's independent mill.

## Why it exists
The 1842 sandstone-base and barn-red vertical-board grain barn standing beside the mill road where valley farms tip wheat and corn and load bagged Tolvermill Flour — giving the independent mill an authentic working-farm receiving & storage outbuilding distinct from `mill_hardware` and `mill_firehouse`.

## Size & Footprint
- **Overall footprint:** `14.6 × 10.6 m` (`x ∈ [-7.3, +7.3]`, `z ∈ [-5.3, +5.3]`), height `8.8 m` to the louvered cupola weathervane (`+Z` mill-lane wagon front, `-Z` rear drive-through exit, origin on ground at middle `y = 0.00 m`).
- **Main Timber Grain Barn (`x ∈ [-5.8, +4.2]`, `z ∈ [-4.6, +4.6]`):** Coursed sandstone foundation plinth (`0.85 m`), weathered barn-red vertical board-and-batten siding with crisp cream corner trim, steep pitched dark-metal gable roof (`eaves = 4.60 m`, `ridge = 7.45 m`), projecting front hay/grain-hoist hood with iron pulley beam, and centered louvered ridge cupola (`8.8 m`).
- **East Covered Bagged-Flour Loading Lean-To (`x ∈ [+4.2, +7.0]`, `z ∈ [-3.8, +3.8]`):** Open-sided timber shed roof extending over a raised `0.78 m` timber flour-loading dock with steps and stacked canvas sacks of Tolvermill Flour.

## Doors, Access & Interior
- **Drive-through wagon bay (`FLOOR_Y = 0.04 m`):** Open `3.80 × 3.80 m` front double sliding barn doors (`x = -2.20, z = +4.60`, rolled open along iron overhead track) aligned straight through to an open `3.80 × 3.80 m` rear wagon exit (`x = -2.20, z = -4.60`).
- **East flour-dock door:** Step-free `1.30 × 2.20 m` side doorway connecting the barn floor to the covered east loading bay, plus 3 timber steps climbing onto the `0.78 m` truck-height dock deck.
- **Walkable interior:** Open drive-through plank wagon alley (`4.2 m` clear), west slatted wooden wheat/corn grain cribs, platform sack scale with brass beam, timber hand truck, and stacked pallets of linen flour sacks under exposed dark-timber cross-ties.

## Parts & Blank Signs
- **Parts (2):** `mill_grain_barn` (visual mesh) + `solid-colonly` (walls, roofs, lean-to posts, loading dock, grain cribs, scale, flour pallets; wagon drive-through and side doorway open).
- **Blank `sign_panel` faces (no text):**
  1. Front gable painted barn fascia board (`4.60 × 0.62 m`, `+Z`, centered beneath the hoist hood).
  2. East loading-dock timber grain-price chalkboard (`1.20 × 0.72 m`, `+X`).
- **Triangle budget:** `<= 5,000` total (`<= 3,800` visual).
