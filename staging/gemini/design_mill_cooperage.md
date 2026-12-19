# Design Sheet — `mill_cooperage` (Tolvermill 1844 Creek-Bank Cooperage & Barrel Shop)

## Why it exists
Tolvermill's independent grist mill (`Tolvermill Flour`) and orchard cider press both depended on dry, tight-staved oak barrels and hogsheads (`mods/base/lore/city.md:585–595`). Set along the mill race below the dam, the 1844 cooperage turns seasoned oak staves and hoop iron into flour barrels and cider casks, pairing a creek-stone & weathered-ochre workshop with a ventilated east stave-drying shed.

## Already there (Tolvermill)
- **Existing models (`art/` & `mods/base/models/`):** `mill_bandstand`, `mill_barber`, `mill_boarded_house`, `mill_cafe`, `mill_church`, `mill_cider_house`, `mill_clinic`, `mill_creamery`, `mill_dam`, `mill_firehouse`, `mill_frame_house`, `mill_garage`, `mill_glebe_duplex`, `mill_grain_barn`, `mill_hardware`, `mill_laundromat`, `mill_miller_house`, `mill_pharmacy`, `mill_post_office`, `mill_pub`, `mill_schoolroom`, `mill_smithy`, `mill_store`, `mill_union_hall`, `mill_works_shelter` (plus mill waterworks parts `mill_gate`, `mill_headgate`, `mill_shaft`, `mill_stone_bed`, `mill_stones`, `mill_wheel`).
- **Lore (`mods/base/lore/city.md:583–606`):** Independent 1800–1860 grist-mill village on the Wend around the dam, green, and covered bridge, grinding Tolvermill Flour.
- **Gap filled:** No cooperage or barrel-making workshop exists yet to supply flour barrels and cider casks.

## Footprint & massing
- **Overall bounds:** `~13.0 × 9.4 × 7.6 m` (`+Z` street/barrel-yard front, `-Z` mill-race rear, origin `(0, 0, 0)` on ground at center).
- **Main cooper's workshop (`-5.5..+2.5 m` X, `-3.1..+2.3 m` Z):** `8.0 × 5.4 m` rough-stone plinth (`0.82 m`) & weathered-ochre clapboard timber hall (`3.95 m` eaves, `6.15 m` ridge) with split Welsh-slate gable roof, stepped west stone-and-brick stave-steaming chimney (`7.55 m`), and six-pane green-framed workshop windows.
- **Front barrel-yard porch (`-5.3..+2.3 m` X, `+2.3..+4.1 m` Z):** Sloped slate porch canopy on timber posts over a stone-flagged display deck holding finished iron-hooped oak barrels, bundled steel hoops, and a timber loading rack.
- **East stave-drying shed (`+2.5..+6.1 m` X, `-2.9..+2.1 m` Z):** Open-fronted (`+Z` and `+X`) heavy-timber lean-to with flush sloped rear wall (`-Z`), slate roof, and crisscrossed air-drying oak stave cribs.

## Doors, stairs & interior
- **Front double workshop doorway (`+Z`):** `2.20 m` wide × `2.42 m` clear high, step-free (`y = 0.04 m` floor) with open outward-swung green timber leaves.
- **Rear mill-race lane door (`-Z`):** `1.30 m` wide × `2.20 m` clear high, open straight through for delivery & walk-through circulation.
- **Walkable interior:** Plank workshop floor with glowing brick stave-steaming cresset brazier against the west chimney, timber cooper's shaving horse, iron-hoop trussing workbench, wall tool rack, finished barrel stacks, and warm hanging shop lamps.

## Parts, colliders & signs
- **Parts (2):** `mill_cooperage` (visual) + `solid-colonly` (foundation, walls, chimney, posts, benches, barrel clusters, roof).
- **Signs (blank `sign_panel`, zero text/brands):**
  1. Front porch eave fascia signboard (`3.60 × 0.44 m`, dark green frame, mounted proudly on outer porch eave).
  2. Hanging wrought-iron cooper's bracket signboard (`0.96 × 0.56 m`) beside the west porch corner.
- **Target budget:** `<= 4,500` triangles; minimum thickness `>= 0.03 m`.
