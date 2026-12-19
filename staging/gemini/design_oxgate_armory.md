# Design Sheet — `oxgate_armory` (Oxgate 1916 Castellated Brick Municipal Armory)

## Why it exists
Nearly every Midwest county seat the size of Oxgate (`docs/towns/oxgate.md:288`) built a fortress-style early-20th-century brick armory with crenellated corner towers and a wide clear-span drill hall behind it — serving first as militia drill hall and later as civic emergency shelter, community hall, and local exhibition floor.

## Already there (Oxgate)
- **Existing models (`art/` & `mods/base/models/`):** `oxgate_arena`, `oxgate_bandshell`, `oxgate_bank_tower`, `oxgate_beepis_*`, `oxgate_boatyard_store`, `oxgate_bowling_alley`, `oxgate_brewery`, `oxgate_bus_depot`, `oxgate_campus_*`, `oxgate_canal_drydock`, `oxgate_cemetery_lodge`, `oxgate_center_tower`, `oxgate_church_*`, `oxgate_city_hall`, `oxgate_clinic`, `oxgate_coke_site`, `oxgate_coop_store`, `oxgate_county_*`, `oxgate_courthouse`, `oxgate_dining_hall`, `oxgate_drive_in`, `oxgate_dump`, `oxgate_emergency`, `oxgate_engine_house`, `oxgate_exhibit_hall`, `oxgate_fair_*`, `oxgate_fieldhouse`, `oxgate_firehouse`, `oxgate_flats_corner`, `oxgate_footbridge`, `oxgate_freight_house`, `oxgate_funeral_home`, `oxgate_glass_*`, `oxgate_grain_elevator`, `oxgate_grandstand`, `oxgate_gullys`, `oxgate_heating_plant`, `oxgate_hospital*`, `oxgate_hotel`, `oxgate_implement_dealer`, `oxgate_library`, `oxgate_lumber_yard`, `oxgate_mall`, `oxgate_market_house`, `oxgate_mill_flats`, `oxgate_motors`, `oxgate_movie_palace`, `oxgate_newspaper`, `oxgate_nursing_home`, `oxgate_office_block_1920s`, `oxgate_old_hospital_flats`, `oxgate_old_main`, `oxgate_park_shelter`, `oxgate_parking_garage`, `oxgate_phone_exchange`, `oxgate_police_station`, `oxgate_post_office`, `oxgate_president_house`, `oxgate_river_warehouse`, `oxgate_sale_ring`, `oxgate_school_flats`, `oxgate_science_hall`, `oxgate_scrapyard`, `oxgate_self_storage`, `oxgate_senior_tower`, `oxgate_signal_tower`, `oxgate_silo`, `oxgate_student_union`, `oxgate_substation`, `oxgate_tech_*`, `oxgate_truck_stop`, `oxgate_union_station`, `oxgate_works_gate`.
- **Lore & plan (`docs/towns/oxgate.md`):** Early-1900s Midwest red-brick and Indiana-limestone civic stock.
- **Gap filled:** No castellated brick municipal armory and drill hall exists yet.

## Footprint & massing
- **Overall bounds:** `~22.4 × 19.2 × 12.6 m` (`+Z` street crenellated headhouse front, `-Z` drill-hall motor bay rear, origin `(0, 0, 0)` on ground at center).
- **Castellated front headhouse (`-10.40..+10.40 m` X, `+2.20..+7.60 m` Z):** Two-storey red-brick & Indiana-limestone fortress front flanked by twin crenellated square corner towers (`11.6 m` stone-capped merlons) with recessed limestone-framed sally-port entrance, crenellated central parapet (`9.4 m`), front-west ceremonial flagpole (`12.6 m`, navy-and-gold civic flag), and front-east stone notice kiosk.
- **Clear-span Drill Hall (`-9.20..+9.20 m` X, `-8.60..+2.20 m` Z):** Buttressed red-brick drill hall topped by a three-segment dark-slate barrel-vault roof (`10.1 m`) and raised glazed skylight ridge monitor (`10.95 m`).

## Doors, stairs & interior
- **Front sally-port entrance (`+Z`):** `3.60 m` wide × `3.40 m` clear high, step-free (`y = 0.04 m` floor) through a rusticated Indiana-limestone portal into the headhouse foyer and drill hall.
- **Rear motor-bay roll-up portal (`-Z`):** Wide open `4.20 m` × `3.80 m` drive-in bay flanked by yellow safety bollards for straight walk-through or civic-vehicle access.
- **Walkable interior:** Hardwood drill floor & stone-flagged lobby with twin oak glass archive display cases, exposed steel ceiling trusses, and six hanging warm high-bay lamps.

## Parts, colliders & signs
- **Parts (2):** `oxgate_armory` (visual) + `solid-colonly` (plinth, headhouse & tower walls, drill-hall walls & buttresses, interior cases, flagpole plinth, bollards, roofs).
- **Signs (blank `sign_panel`, zero text/brands):**
  1. Carved Indiana-limestone civic name & crest frieze tablet (`5.20 × 0.78 m`) proudly centered over the `+Z` sally-port portal.
  2. Freestanding limestone-and-iron civic bulletin kiosk (`1.44 × 0.88 m`) on the front-east plaza.
- **Target budget:** `<= 6,000` triangles; minimum thickness `>= 0.03 m`.
