# Design Sheet — `damhead_pavilion` (Damhead 1931 Lakefront Promenade Pavilion)

## Why it exists
The lore records Damhead's Promenade civic landmark as **the Pavilion (1931)** (`mods/base/lore/city.md:637–642`), built in white boards with wrap-around verandas after the car line reached the lake. In the Midwest lake-town plan (`docs/towns/damhead.md:49, 57`), it anchors the summer evening walk past lakeside concerts to the sunset reservoir overlook.

## Already there (Damhead)
- **Existing models (`art/` & `mods/base/models/`):** `damhead_arts_hall`, `damhead_bait_shack`, `damhead_bakery`, `damhead_boathouse`, `damhead_boutique_inn`, `damhead_brewery`, `damhead_church`, `damhead_city_hall`, `damhead_country_club`, `damhead_courthouse`, `damhead_fine_dining_terrace`, `damhead_glass_courtyard_home`, `damhead_hillside_duplex`, `damhead_ice_cream`, `damhead_library`, `damhead_marina_clubhouse`, `damhead_outlet`, `damhead_penthouse_flats`, `damhead_realty_office`, `damhead_rescue_house`, `damhead_spa`, `damhead_store`, `damhead_tavern`, `damhead_terraced_villa`, `damhead_water_office`.
- **Lore & plan (`mods/base/lore/city.md:637–643`, `docs/towns/damhead.md:44–59`):** 1931 Promenade lakefront pavilion for summer evening concerts, dancing, and sunset views over Damhead Water.
- **Gap filled:** No lakefront promenade pavilion exists yet (`damhead_arts_hall` is the indoor City Centre concert hall; `damhead_marina_clubhouse` is the private marina club).

## Footprint & massing
- **Overall bounds:** `~22.8 × 15.8 × 11.2 m` (`+Z` Promenade/lawn approach, `-Z` Sunset Reservoir overlook, origin `(0, 0, 0)` on ground at center).
- **Raised Indiana-limestone plinth (`y = 0.00..0.72 m`):** `19.6 × 12.2 m` terrace platform with dressed limestone coping and wrap-around `2.40 m` shaded resort veranda supported by 18 turned white columns and spindle balustrades.
- **Pavilion hall (`14.4 × 7.6 m`):** Crisp white resort clapboard & wide glazed casement walls (`5.00 m` eaves) topped by a sweeping four-sided verdigris-copper hipped roof (`8.05 m` ridge deck) and a central glazed white octagonal cupola lantern with verdigris-copper dome and brass finial (`~11.2 m`).

## Doors, stairs & interior
- **Front Promenade stairs (`+Z`) & Rear Lakefront stairs (`-Z`):** Broad `5.00 m` four-step dressed limestone staircases (`4 × 0.18 m` risers) with dark-bronze handrails, leading directly through open `4.40 × 3.20 m` triple-bay veranda portals (straight walk-through sightline to the water).
- **Step-free east ramp (`+X`):** `8.64 m` long `1:12` limestone/timber side ramp (`0.72 m` rise) with continuous `0.90 m` dark-bronze handrails along the east promenade flank onto the east veranda deck.
- **Walkable interior:** Honey-varnished maple dance/concert floor, west raised oak band stage (`0.42 m`) with warm wood acoustic backdrop & brass music stands, east corner refreshment counter, and three suspended warm-glow globe chandeliers.

## Parts, colliders & signs
- **Parts (2):** `damhead_pavilion` (visual) + `solid-colonly` (plinth, stairs, sloped ramp, columns, balustrades, walls, band stage, counter, roof).
- **Signs (blank `sign_panel`, zero text/brands):**
  1. Front Promenade veranda cornice fascia signboard (`5.20 × 0.56 m`, navy-and-gold frame, mounted proudly on outer `+Z` fascia).
  2. Freestanding lakeside concert/event schedule kiosk (`1.60 × 1.00 m`) beside the front-east Promenade steps.
- **Target budget:** `<= 7,500` triangles; minimum thickness `>= 0.03 m`.
