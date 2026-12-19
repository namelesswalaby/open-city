# Design Sheet — `damhead_canteen` (Damhead 1909 The Camp Canteen & Summer Dance Hall)

## Why it exists
The canonical Damhead lore (`mods/base/lore/city.md:629–635`) names **the Canteen (1909)** built by the Works Board for the six hundred men who constructed the great dam of 1908–1913: *"The dam builders' mess. A dance hall on summer Saturdays."* Survived along the old camp rows beside the lake as a beloved board-and-batten timber summer dance hall and canteen.

## Already there (Damhead)
- **Existing models (`art/` & `mods/base/models/`):** `damhead_arts_hall`, `damhead_bait_shack`, `damhead_bakery`, `damhead_boathouse`, `damhead_boutique_inn`, `damhead_brewery`, `damhead_church`, `damhead_city_hall`, `damhead_country_club`, `damhead_courthouse`, `damhead_fine_dining_terrace`, `damhead_gallery`, `damhead_glass_courtyard_home`, `damhead_hillside_duplex`, `damhead_ice_cream`, `damhead_library`, `damhead_marina_clubhouse`, `damhead_outlet`, `damhead_pavilion`, `damhead_penthouse_flats`, `damhead_realty_office`, `damhead_rescue_house`, `damhead_spa`, `damhead_store`, `damhead_tavern`, `damhead_terraced_villa`, `damhead_water_office`.
- **Lore (`mods/base/lore/city.md:629–635`):** 1908–1913 Camp board huts with verandas added, Canteen (1909) mess & Saturday dance hall.
- **Gap filled:** The canonical 1909 Camp Canteen has no model yet.

## Footprint & massing
- **Overall bounds:** `~19.2 × 13.4 × 7.9 m` (`+Z` Camp-row veranda front, `-Z` lakeside kitchen rear, origin `(0, 0, 0)` on ground at center).
- **Main board-and-batten timber hall (`-8.00..+8.00 m` X, `-4.10..+3.50 m` Z):** `16.0 × 7.6 m` weathered warm-cream & forest-green timber hall on `0.54 m` fieldstone piers (`4.15 m` eaves, `6.45 m` ridge) with split ribbed verdigris-tin gable roof, full-length raised glazed ridge ventilator monitor (`7.75 m`), and stepped west red-brick mess-kitchen chimney (`7.85 m`).
- **Front shaded timber veranda (`-8.00..+8.00 m` X, `+3.50..+6.10 m` Z):** `2.6 m` deep covered timber porch with seven square posts, diagonal timber knee braces, warm glowing festoon string-light globes beneath the front fascia beam, timber railings, and outdoor wooden tables.

## Doors, stairs & interior
- **Front stairs & west step-free ramp:** Broad central 3-step timber staircase (`4.00 m` wide, `3 × 0.18 m`, dual handrails) on `+Z` plus a west `1:12` timber access ramp (`6.48 m` run) along the west flank onto the veranda, and a 3-step rear exit stair on `-Z`.
- **Walk-through doors:** Wide open `2.60 × 2.50 m` double front dance-hall doors (`+Z`) and open `1.80 × 2.35 m` rear exit doors (`-Z`).
- **Walkable interior:** Honey-pine dance floor with long west oak mess/refreshment counter, raised east timber bandstand (`0.36 m`) with upright wooden piano & drum riser, exposed timber ceiling trusses, and warm tin-shaded dance lamps.

## Parts, colliders & signs
- **Parts (2):** `damhead_canteen` (visual) + `solid-colonly` (stone piers, deck, stairs, ramp, walls, chimney, veranda posts & railings, counter, bandstand, roofs).
- **Signs (blank `sign_panel`, zero text/brands):**
  1. Wide dark-green framed veranda outer-eave fascia signboard (`5.20 × 0.56 m`) proudly mounted above the `+Z` stairs.
  2. Freestanding timber Saturday-dance poster board (`1.36 × 0.88 m`) beside the front-east veranda steps.
- **Target budget:** `<= 6,000` triangles; minimum thickness `>= 0.03 m`.
