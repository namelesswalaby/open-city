# Design Sheet — `mill_boathouse` (Tolvermill 1852 Mill-Pond Skiff & Boathouse)

## Why it exists
Tolvermill sits on the dammed Wend river mill pond above the falls (`mods/base/lore/city.md:585–595`). An 1852 weathered-sage timber boathouse on creek-stone piers shelters village fishing skiffs, oars, and mill-pond maintenance tackle, opening directly onto the village lane (`+Z`) and the calm pond water (`-Z`).

## Already there (Tolvermill)
- **Existing models (`art/` & `mods/base/models/`):** `mill_bandstand`, `mill_barber`, `mill_boarded_house`, `mill_cafe`, `mill_church`, `mill_cider_house`, `mill_clinic`, `mill_cooperage`, `mill_creamery`, `mill_dam`, `mill_firehouse`, `mill_frame_house`, `mill_garage`, `mill_glebe_duplex`, `mill_grain_barn`, `mill_hardware`, `mill_laundromat`, `mill_miller_house`, `mill_pharmacy`, `mill_post_office`, `mill_pub`, `mill_schoolroom`, `mill_smithy`, `mill_store`, `mill_union_hall`, `mill_works_shelter` (plus mill waterworks parts).
- **Lore (`mods/base/lore/city.md:583–606`):** 1800–1860 timber-and-stone grist-mill village along the dammed Wend mill pond and covered bridge.
- **Gap filled:** No mill-pond boathouse or village skiff landing exists yet.

## Footprint & massing
- **Overall bounds:** `~12.6 × 10.6 × 7.4 m` (`+Z` village lane front, `-Z` mill-pond water slip end, origin `(0, 0, 0)` on ground/waterline at center).
- **Main boathouse (`-4.20..+4.20 m` X, `-4.20..+2.80 m` Z):** `8.4 × 7.0 m` weathered-sage vertical board-and-batten timber hall seated on dressed sandstone river piers, split Welsh-slate gable roof (`3.65 m` eaves, `6.10 m` ridge) with projecting `+Z` timber tackle-loft hoist beam, and a centered square louvered timber roof ventilator (`~7.4 m`).
- **East landing dock (`+4.20..+6.10 m` X, `-4.20..+2.60 m` Z):** `1.9 × 6.8 m` timber plank jetty on round timber pilings with iron mooring cleats, wooden tackle bench, and riverside oar rack.

## Doors, stairs & interior
- **Front creek-lane double doorway (`+Z`):** `2.10 m` wide × `2.35 m` clear high, step-free (`y = 0.08 m` sloped timber threshold up to `0.24 m` boat deck), flanked by swung-open timber doors and shaded by a small gabled timber rain hood.
- **Water-side twin skiff portals (`-Z`):** Two wide open `2.70 × 2.55 m` boat-slip openings over a dark pond-water basin holding two moored cedar-plank rowboats/skiffs accessible from a walkable U-shaped interior timber catwalk (`0.24 m` deck).
- **Walkable interior:** Cedar catwalk around the two skiff slips, tackle workbench, hanging life-ring buoys, oar rack, and warm hanging brass marine lamps.

## Parts, colliders & signs
- **Parts (2):** `mill_boathouse` (visual) + `solid-colonly` (stone piers, walls, timber catwalk & dock decks, pilings, moored skiff hulls, roof).
- **Signs (blank `sign_panel`, zero text/brands):**
  1. Front `+Z` gable-fascia boathouse signboard (`3.40 × 0.44 m`, cream-and-navy frame) mounted cleanly below the tackle-loft hatch.
  2. Freestanding timber pond-rules notice board (`1.16 × 0.72 m`) beside the east dock entry.
- **Target budget:** `<= 4,500` triangles; minimum thickness `>= 0.03 m`.
