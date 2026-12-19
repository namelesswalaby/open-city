# Damhead Foothills Country Club (`damhead_country_club`)

## Already there
- **Existing models (`mods/base/models/damhead_*` — 23 total)**: `damhead_arts_hall`, `damhead_bait_shack`, `damhead_bakery`, `damhead_boathouse`, `damhead_boutique_inn`, `damhead_brewery`, `damhead_church`, `damhead_courthouse`, `damhead_fine_dining_terrace`, `damhead_glass_courtyard_home`, `damhead_hillside_duplex`, `damhead_ice_cream` (HOLD), `damhead_library`, `damhead_marina_clubhouse`, `damhead_outlet`, `damhead_penthouse_flats`, `damhead_realty_office`, `damhead_rescue_house`, `damhead_spa`, `damhead_store`, `damhead_tavern`, `damhead_terraced_villa`, `damhead_water_office`.
- **Town plan (`docs/towns/damhead.md:34, 110`)**: Damhead's Foothills district below the dam features *"the golf course and country club"*. No country club or golf clubhouse exists yet.

## Why it exists
The Georgian-Revival red-brick and Indiana-limestone clubhouse anchoring Damhead's Foothills golf course below the dam — welcoming members under a grand four-column white porte-cochère on the arrival drive (`+Z`), opening onto an umbrella-shaded stone veranda overlooking the 18th green (`-Z`), and staging electric golf carts under an east colonnade shelter.

## Size and layout
- **Overall bounds**: ~`25.6 × 17.6 × 11.4 m` (X width × Z depth × Y height), origin on ground at middle (`y = 0.00 m`), `+Z` member arrival drive & porte-cochère front, `-Z` 18th-green dining terrace.
- **Georgian-Revival Two-Storey Brick Clubhouse (`x = -9.6..+9.6`, `z = -4.5..+4.5`, `19.2 × 9.0 m`)**:
  - Limestone water-table plinth (`y = 0.04..0.72 m`), heritage red-brick two-storey facade (`y = 0.72..7.10 m`) with alternating limestone corner quoins, crisp white multi-pane Georgian sash windows with dark forest-green louvered shutters, white dentil cornice, smooth hipped dark-slate roof (`y = 7.10..9.35 m`), twin end red-brick chimneys with limestone caps, and a centered octagonal white **Georgian Clock Cupola** with verdigris-copper spire cap & gilded ball finial (`y = 11.40 m`).
  - **Front Four-Column Porte-Cochère Portico (`+Z`, `x = -4.2..+4.2`, `z = +4.5..+8.2`)**: tall classical white columns on limestone plinths carrying a pedimented gable roof & blank frieze signboard (`sign_panel` 1), flanked by low manicured boxwood hedges and twin brass carriage lamps!
  - **Walkable Trophy Foyer & Pro-Shop Lobby (`FLOOR_Y = 0.04 m`)**: step-free open `2.00 × 2.55 m` white-trimmed double doors on BOTH `+Z` (arrival drive) and `-Z` (18th-green terrace) creating a gracious walk-through clubhouse foyer; dark-oak parquet floor, mahogany pro-shop counter on the east, glass-and-brass golf trophy case centered, leather club armchairs, and blank tournament-leaderboard plaque (`sign_panel` 3).
- **Covered Rear 18th-Green Stone Dining Terrace (`-Z`, `x = -9.6..+9.6`, `z = -8.2..-4.5`)**:
  - Flagged Indiana-limestone terrace (`y = 0.04 m`) sheltered under a white-columned veranda pergola/roof along the wall plus an open sunlit patio edge furnished with **three hunter-green patio café umbrellas** over wrought-iron café tables & chairs!
- **East Covered Golf-Cart Staging Portico (`x = +9.6..+13.0`, `z = -3.8..+3.8`)**:
  - White-columned flat-parapet limestone-and-slate cart bay (`3.4 × 7.6 m`) staging **two parked cream-and-forest-green golf carts** with windshields, canopies, and golf-bag racks!

## Signs (blank)
- `sign_panel` 1: `4.40 × 0.50 m` classic white-and-gold-framed frieze signboard centered on the `+Z` porte-cochère entablature (`y = 6.72 m`).
- `sign_panel` 2: `2.40 × 0.72 m` low Indiana-limestone & brick monument entry sign standing beside the front-west arrival drive (`x = -7.8, z = +7.8`).
- `sign_panel` 3: `1.60 × 1.10 m` mahogany-framed blank tournament leaderboard inside the trophy foyer.

## Parts and checks
- **2 parts**: `damhead_country_club` (visual mesh) + `solid-colonly` (clubhouse walls with open front & rear walk-through doors, portico & cart-bay columns, roofs, interior counter/trophy case, rear terrace tables, and monument sign).
- **Views to check**: front (`+Z`) red-brick Georgian facade with limestone quoins & green shutters, 4-column porte-cochère pediment & blank frieze board, front-west brick/limestone monument sign, centered clock cupola & twin chimneys, and east cart bay with 2 parked golf carts; back (`-Z`) 18th-green stone terrace with three hunter-green patio umbrellas & tables, open rear walk-through doors, and symmetrical rear Georgian facade.
