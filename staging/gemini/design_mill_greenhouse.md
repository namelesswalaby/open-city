# Design Sheet — `mill_greenhouse` (Tolvermill 1864 Village Seed Nursery & Glasshouse)

## Why it exists
Tolvermill's farms, kitchen gardens, and village cottages round the green (`mods/base/lore/city.md:592–598`) relied on hardy vegetable starts, orchard grafts, and seed stock. Built beside the village lane in 1864, this creek-stone potting shed and attached Victorian white-timber glasshouse conservatory supplies seedlings, potting loam, and seasonal plants.

## Already there (Tolvermill)
- **Existing models (`art/` & `mods/base/models/`):** `mill_bandstand`, `mill_barber`, `mill_boarded_house`, `mill_boathouse`, `mill_cafe`, `mill_church`, `mill_cider_house`, `mill_clinic`, `mill_cooperage`, `mill_creamery`, `mill_dam`, `mill_firehouse`, `mill_frame_house`, `mill_garage`, `mill_glebe_duplex`, `mill_grain_barn`, `mill_hardware`, `mill_laundromat`, `mill_miller_house`, `mill_pharmacy`, `mill_post_office`, `mill_pub`, `mill_schoolroom`, `mill_smithy`, `mill_store`, `mill_union_hall`, `mill_works_shelter` (plus mill waterworks parts).
- **Lore (`mods/base/lore/city.md:583–606`):** 1800–1860 timber-and-stone village around the Wend falls and green.
- **Gap filled:** No seed nursery, potting shed, or village greenhouse exists yet.

## Footprint & massing
- **Overall bounds:** `~14.2 × 9.2 × 6.2 m` (`+Z` village lane front, `-Z` garden yard rear, origin `(0, 0, 0)` on ground at center).
- **West Potting & Seed Shop (`-6.20..-1.40 m` X, `-3.10..+3.10 m` Z):** `4.8 × 6.2 m` creek-stone plinth & cream clapboard timber shop with split Welsh-slate gable roof (`3.40 m` eaves, `5.25 m` ridge) and stepped west red-brick boiler chimney (`6.05 m`).
- **East Victorian Glasshouse Conservatory (`-1.40..+6.40 m` X, `-3.10..+3.10 m` Z):** `7.8 × 6.2 m` glazed timber conservatory seated on a `0.86 m` coursed creek-stone kneewall with crisp white structural mullions & rafters, translucent glass roof & side panes revealing lush greenery inside, and a raised ridge ventilation sash (`5.25 m`).
- **Front Nursery Bench & Cold Frames (`+Z`):** Outdoor cedar plant-display bench loaded with terracotta pots and flowering starts, plus a timber garden cold frame.

## Doors, stairs & interior
- **Potting Shop door (`+Z`):** `1.25 m` wide × `2.20 m` clear high, step-free (`y = 0.04 m` floor), connecting internally via an open `1.45 × 2.20 m` archway directly into the glasshouse.
- **Glasshouse walk-through doors (`+Z` and `-Z`):** Open `1.50 m` × `2.25 m` doorways straight through the flagstone conservatory aisle.
- **Walkable interior:** Potting shop with seed-drawer counter, soil bins, and cast-iron boiler stove; glasshouse with flagstone floor, three raised cedar potting tables overflowing with terracotta flowerpots & bright leafy seedlings, and warm hanging garden lamps.

## Parts, colliders & signs
- **Parts (2):** `mill_greenhouse` (visual) + `solid-colonly` (plinths, shop walls, stone kneewalls, chimney, glasshouse structural frame, benches, counters, roofs).
- **Signs (blank `sign_panel`, zero text/brands):**
  1. Front `+Z` dark-green framed potting-shop gable fascia signboard (`3.20 × 0.44 m`).
  2. Freestanding timber seasonal-starts signboard (`1.24 × 0.76 m`) beside the front outdoor plant bench.
- **Target budget:** `<= 5,000` triangles; minimum thickness `>= 0.03 m`.
