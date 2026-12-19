# Design Sheet — `oxgate_market_house` (Oxgate 1894 Municipal Brick Market House)

## Why it exists
Oxgate began as a chartered market street (`mods/base/lore/city.md:675–680`, *"Civic: Oxgate Market (1799)"*) before the cattle pens moved out to Yard End in 1921. An 1894 Midwest red-brick & Indiana-limestone covered municipal market house gives Oxgate's market district its permanent indoor/outdoor public farmers' and provisions market hall.

## Already there (Oxgate)
- **Existing models (`art/` & `mods/base/models/`):** `oxgate_arena`, `oxgate_bandshell`, `oxgate_bank_tower`, `oxgate_beepis_*`, `oxgate_boatyard_store`, `oxgate_bowling_alley`, `oxgate_brewery`, `oxgate_bus_depot`, `oxgate_campus_chapel`, `oxgate_campus_library`, `oxgate_canal_drydock`, `oxgate_cemetery_lodge`, `oxgate_center_tower`, `oxgate_church_*`, `oxgate_city_hall`, `oxgate_clinic`, `oxgate_coke_site`, `oxgate_coop_store`, `oxgate_county_building`, `oxgate_county_home_flats`, `oxgate_courthouse`, `oxgate_dining_hall`, `oxgate_drive_in`, `oxgate_dump`, `oxgate_emergency`, `oxgate_engine_house`, `oxgate_exhibit_hall`, `oxgate_fair_barn`, `oxgate_fair_gate`, `oxgate_fieldhouse`, `oxgate_firehouse`, `oxgate_flats_corner`, `oxgate_footbridge`, `oxgate_freight_house`, `oxgate_funeral_home`, `oxgate_glass_*`, `oxgate_grain_elevator`, `oxgate_grandstand`, `oxgate_gullys`, `oxgate_heating_plant`, `oxgate_hospital*`, `oxgate_hotel`, `oxgate_implement_dealer`, `oxgate_library`, `oxgate_lumber_yard`, `oxgate_mall`, `oxgate_mill_flats`, `oxgate_motors`, `oxgate_movie_palace`, `oxgate_newspaper`, `oxgate_nursing_home`, `oxgate_office_block_1920s`, `oxgate_old_hospital_flats`, `oxgate_old_main`, `oxgate_park_shelter`, `oxgate_parking_garage`, `oxgate_phone_exchange`, `oxgate_police_station`, `oxgate_post_office`, `oxgate_president_house`, `oxgate_river_warehouse`, `oxgate_sale_ring`, `oxgate_school_flats`, `oxgate_science_hall`, `oxgate_scrapyard`, `oxgate_self_storage`, `oxgate_senior_tower`, `oxgate_signal_tower`, `oxgate_silo`, `oxgate_student_union`, `oxgate_substation`, `oxgate_tech_college`, `oxgate_tech_shop`, `oxgate_truck_stop`, `oxgate_union_station`, `oxgate_works_gate`.
- **Lore & plan (`mods/base/lore/city.md:673–689`, `docs/towns/oxgate.md`):** Classic Midwest county-seat market town built in red brick and Indiana limestone.
- **Gap filled:** No covered municipal brick public market house exists yet (`oxgate_sale_ring` is Yard End's round livestock auction ring; `oxgate_coop_store` is the farm supply shed).

## Footprint & massing
- **Overall bounds:** `~17.2 × 23.6 × 13.0 m` (`+Z` Market Street stepped-gable front, `-Z` delivery/alley rear, origin `(0, 0, 0)` on ground at center).
- **Main brick market nave (`-6.10..+6.10 m` X, `-10.80..+10.80 m` Z):** `12.2 × 21.6 m` red-brick hall on a `1.05 m` Indiana-limestone plinth (`6.40 m` eaves, `9.55 m` gable apex) with stepped limestone-coped end parapets, stone-ringed gable oculi, split dark-slate gable roof, raised glazed clerestory ventilation monitor (`10.65 m`), and a central octagonal verdigris-copper market bell cupola housing a hanging bronze market bell (`13.0 m`).
- **Continuous side market awnings (`-8.20..-6.10 m` and `+6.10..+8.20 m` X):** Cantilevered wrought-iron & dark-slate outdoor farmers' awnings along both flanks sheltering wooden farm-produce stands & crate stacks.

## Doors, stairs & interior
- **Grand walk-through portals (`+Z` and `-Z`):** Wide open `4.20 m` × `3.80 m` step-free portals (`y = 0.04 m` floor) framed by dressed Indiana-limestone jamb piers and keystoned arch lintels, plus two side pedestrian doorways (`1.60 × 2.35 m` on `-X` and `+X` mid-flanks).
- **Walkable interior:** Stone-flagged central market promenade (`5.0 m` clear aisle) lined by six timber merchant stalls (three west, three east) with green-and-cream striped awnings, wooden produce crates, butcher/baker counters, and four hanging iron globe lamps.

## Parts, colliders & signs
- **Parts (2):** `oxgate_market_house` (visual) + `solid-colonly` (plinth, walls, stepped parapets, interior & exterior stall counters, roof, cupola).
- **Signs (blank `sign_panel`, zero text/brands):**
  1. Front `+Z` carved Indiana-limestone market frieze plaque (`4.80 × 0.72 m`) proudly centered over the grand entrance portal.
  2. Rear `-Z` carved limestone market frieze plaque (`4.80 × 0.72 m`).
  3. Freestanding front-east market-hours notice board (`1.44 × 0.88 m`) on wrought-iron posts beside the `+Z` plaza.
- **Target budget:** `<= 7,000` triangles; minimum thickness `>= 0.03 m`.
