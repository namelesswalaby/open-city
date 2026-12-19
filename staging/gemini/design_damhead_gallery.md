# Design Sheet — `damhead_gallery` (Damhead Upper Street Fine Arts & Sculpture Gallery)

## Why it exists
Damhead's Upper Street district plan specifically calls for *"the historic courthouse, limestone buildings, independent shops, galleries, the bakery and the church"* (`docs/towns/damhead.md:44, 57`), alongside commissioned bronze art along the walk. This two-storey Indiana-limestone gallery and open sculpture courtyard anchors Upper Street's gallery row.

## Already there (Damhead)
- **Existing models (`art/` & `mods/base/models/`):** `damhead_arts_hall`, `damhead_bait_shack`, `damhead_bakery`, `damhead_boathouse`, `damhead_boutique_inn`, `damhead_brewery`, `damhead_church`, `damhead_city_hall`, `damhead_country_club`, `damhead_courthouse`, `damhead_fine_dining_terrace`, `damhead_glass_courtyard_home`, `damhead_hillside_duplex`, `damhead_ice_cream`, `damhead_library`, `damhead_marina_clubhouse`, `damhead_outlet`, `damhead_pavilion`, `damhead_penthouse_flats`, `damhead_realty_office`, `damhead_rescue_house`, `damhead_spa`, `damhead_store`, `damhead_tavern`, `damhead_terraced_villa`, `damhead_water_office`.
- **Plan (`docs/towns/damhead.md:44–59`):** Historic limestone Upper Street district connecting the courthouse green to Midtown and the marina.
- **Gap filled:** No dedicated Upper Street fine arts and sculpture gallery exists yet.

## Footprint & massing
- **Overall bounds:** `~18.0 × 12.6 × 9.5 m` (`+Z` Upper Street front, `-Z` alley/garden rear, origin `(0, 0, 0)` on ground at center).
- **Main limestone gallery hall (`-8.20..+3.00 m` X, `-5.40..+5.00 m` Z):** `11.2 × 10.4 m` two-storey dressed Indiana-limestone gallery on a polished dark-granite plinth (`7.45 m` parapet cornice) with bronze-mullioned storefront display vitrines, upstairs tall studio windows, cantilevered bronze-and-glass entry canopy, and a dual-bay north-light glazed rooftop skylight monitor (`~9.5 m`).
- **East Sculpture Courtyard (`+3.00..+8.40 m` X, `-5.00..+4.80 m` Z):** Travertine-paved open courtyard enclosed by low limestone walls and bronze picket railings, centered around a bronze abstract sculpture on a limestone plinth flanked by boxwood hedges, teak benches, and warm bronze bollard lamps.

## Doors, stairs & interior
- **Front Upper Street entry (`+Z`):** `2.20 m` wide × `2.85 m` clear high, step-free (`y = 0.04 m` floor) beneath cantilevered bronze entry awning.
- **Courtyard side door (`+X`) & Rear door (`-Z`):** Open `1.60 × 2.45 m` east doorway straight into the sculpture courtyard, plus open `1.50 × 2.40 m` rear doorway for walk-through circulation.
- **Walkable interior:** Pale-oak & white-walled gallery floor featuring 6 framed color-field canvases hung along the walls, central travertine plinth with bronze gallery sculpture, oak reception desk, and overhead warm track lighting bars.

## Parts, colliders & signs
- **Parts (2):** `damhead_gallery` (visual) + `solid-colonly` (plinth, gallery walls, parapet, courtyard walls & sculpture pedestal, reception desk, benches, roof).
- **Signs (blank `sign_panel`, zero text/brands):**
  1. Front `+Z` bronze-framed limestone fascia signboard (`4.60 × 0.56 m`) proudly mounted above the entrance canopy.
  2. Freestanding bronze exhibition poster vitrine (`1.12 × 1.48 m`) beside the sculpture courtyard gateway (`+Z`).
- **Target budget:** `<= 4,500` triangles; minimum thickness `>= 0.03 m`.
