# Design Sheet — `oxgate_rec_hall` (Oxgate 1924 Brick Civic Gymnasium & Community Rec Hall)

## Why it exists
In a Midwest town like Oxgate (`docs/towns/oxgate.md`), a neighborhood brick civic recreation hall & gymnasium anchors evening leagues, youth sports, and winter community meetings — distinct from the huge `88 × 76 m` `oxgate_arena` fieldhouse and the university's `oxgate_fieldhouse`.

## Already there (Oxgate)
- **Existing models (`art/` & `mods/base/models/`):** `oxgate_arena`, `oxgate_armory`, `oxgate_bandshell`, `oxgate_bank_tower`, `oxgate_beepis_*`, `oxgate_boatyard_store`, `oxgate_bowling_alley`, `oxgate_brewery`, `oxgate_bus_depot`, `oxgate_campus_*`, `oxgate_canal_drydock`, `oxgate_cemetery_lodge`, `oxgate_center_tower`, `oxgate_church_*`, `oxgate_city_hall`, `oxgate_clinic`, `oxgate_coke_site`, `oxgate_coop_store`, `oxgate_county_*`, `oxgate_courthouse`, `oxgate_dining_hall`, `oxgate_drive_in`, `oxgate_dump`, `oxgate_emergency`, `oxgate_engine_house`, `oxgate_exhibit_hall`, `oxgate_fair_*`, `oxgate_fieldhouse`, `oxgate_firehouse`, `oxgate_flats_corner`, `oxgate_footbridge`, `oxgate_freight_house`, `oxgate_funeral_home`, `oxgate_glass_*`, `oxgate_grain_elevator`, `oxgate_grandstand`, `oxgate_gullys`, `oxgate_heating_plant`, `oxgate_hospital*`, `oxgate_hotel`, `oxgate_implement_dealer`, `oxgate_library`, `oxgate_lumber_yard`, `oxgate_mall`, `oxgate_market_house`, `oxgate_mill_flats`, `oxgate_motors`, `oxgate_movie_palace`, `oxgate_newspaper`, `oxgate_nursing_home`, `oxgate_office_block_1920s`, `oxgate_old_hospital_flats`, `oxgate_old_main`, `oxgate_park_shelter`, `oxgate_parking_garage`, `oxgate_phone_exchange`, `oxgate_police_station`, `oxgate_post_office`, `oxgate_president_house`, `oxgate_river_warehouse`, `oxgate_sale_ring`, `oxgate_school_flats`, `oxgate_science_hall`, `oxgate_scrapyard`, `oxgate_self_storage`, `oxgate_senior_tower`, `oxgate_signal_tower`, `oxgate_silo`, `oxgate_student_union`, `oxgate_substation`, `oxgate_tech_*`, `oxgate_truck_stop`, `oxgate_union_station`, `oxgate_works_gate`.
- **Lore & plan (`docs/towns/oxgate.md`):** 1920s Midwest red-brick and Indiana-limestone civic stock.
- **Gap filled:** No neighborhood-scale civic recreation hall and community basketball gym exists yet.

## Footprint & massing
- **Overall bounds:** `~22.8 × 17.4 × 12.4 m` (`+Z` street portico front, `-Z` park/field exit rear, origin `(0, 0, 0)` on ground at center).
- **Main Georgian-Revival brick hall (`-10.60..+10.60 m` X, `-6.80..+6.80 m` Z):** `21.2 × 13.6 m` red-brick civic gymnasium on a `1.05 m` dressed Indiana-limestone plinth (`8.10 m` eaves cornice) with alternating limestone corner quoins, tall keystoned multi-pane gym windows, sweeping hipped dark-slate roof (`10.25 m`), and a central white-and-verdigris-copper Georgian octagonal cupola lantern (`12.4 m`).
- **Four-column Indiana-limestone entrance portico (`+Z`, `-3.40..+3.40 m` X, `+6.80..+9.05 m` Z):** Classical limestone pediment portico with four columns, glowing bronze porch lamps, flanking boxwood planters, west bike rack, and east community schedule signboard.

## Doors, stairs & interior
- **Front portico entrance (`+Z`) & Rear park exit (`-Z`):** Step-free (`y = 0.04 m` floor) wide open `2.60 × 2.80 m` front double doorway and `2.20 × 2.50 m` rear doorway for clean walk-through circulation.
- **Walkable interior:** Varnished maple community basketball court with painted green key lanes and center circle, twin glass-backboard hoops with orange rims at west and east ends, three-tier oak bleachers along the north flanks, front lobby check-in desk, and six warm hanging gym high-bay lamps.

## Parts, colliders & signs
- **Parts (2):** `oxgate_rec_hall` (visual) + `solid-colonly` (plinth, walls, portico columns, planters, bleachers, check-in desk, roof, cupola).
- **Signs (blank `sign_panel`, zero text/brands):**
  1. Carved Indiana-limestone portico entablature frieze plaque (`4.60 × 0.54 m`) proudly centered beneath the front triangular pediment.
  2. Freestanding brick-and-stone community schedule notice kiosk (`1.44 × 0.88 m`) on the front-east plaza.
- **Target budget:** `<= 6,500` triangles; minimum thickness `>= 0.03 m`.
