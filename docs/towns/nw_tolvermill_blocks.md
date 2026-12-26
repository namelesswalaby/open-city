# Wend County (NW): Layer 1, Tolvermill block by block

As walaby gave it on 2026-12-25. Where the build had to read it another way, the DEVLOG entry says so.

Coordinate convention: square [i, j] spans x = (i-0.5)*100 .. (i+0.5)*100, z = (j-0.5)*100 .. (j+0.5)*100. North -z, South +z, West -x, East +x.

## Hard rules across every square

- 1-material painted-sheet gate (critical): zero raw 13–24-mat .glb models may be placed. Every placed building must be mats == 1 painted-sheet + _far.glb (optional glass/door sub-mesh only).
  - Already-painted 1-mat kit swaps: `kit_country_church_painted` (+ working +4 min clock hand), `kit_school_small_painted`, `kit_bandstand_painted`, `kit_fire_house_painted`, `mill_glebe_duplex_painted` (a/b/c), `kit_ranch_house_painted` (a/b/c), `kit_cape_cod_painted`, `kit_bungalow_painted`, `kit_gable_cottage_painted`, `kit_farmhouse_painted`, `kit_house_frame_painted`, `kit_backyard_a/b_painted`, `kit_shed_painted`, `kit_park_shelter_painted`, `kit_fair_stand_painted`, `kit_bay_rows_6_painted`, `kit_mailbox_cluster_painted`, `kit_bike_rack_painted`, `oxgate_river_boat_shed`, `kit_water_fishing_pier`.
  - The 7 baked models from `agy/nw-p15-assets`: `mill_store_painted`, `mill_post_office_painted`, `mill_cafe_painted`, `mill_boarded_house_painted`, `mill_works_shelter_painted`, `mill_festival_pavilion_painted`, `mill_boathouse_painted`.
  - For the 6 landmarks still baking (`mill_clinic`, `mill_cider_house`, `mill_toll_house`, `mill_cooperage`, `mill_township_hall`, `mill_miller_house`) and the 2 net-new boating assets (`nw_covered_boat_slips_painted`, `aluminum_skiff`), place clean 1-mat painted kit stand-ins with clear TODO comments so every lot, road clearance, interior and check passes now and swaps cleanly later.
- Parked cars: <= 6 per 100 m square (total <= 58 across all 23 squares, max 18 within 110 m).
- Road clearance: no building or bollard within 6 m of a road centerline (`mill_town_street_ew`, `mill_town_street_ns`, `mill_town_link`, `mill_town_bridge`) unless in `carry_ways`.
- Ghost-town tone (Sun–Wed): sparse parked cars (1–2/square in the core), boarded-up Megacorp Properties houses, shuttered festival booths until Thu–Sat.
- Canon: zero dairy or cattle (do not place `mill_creamery.glb`), zero prisons, strict American English (`Parking Lot`, `General Store & Post Office`, `Miles`, `Trucks`).

## Sub-zone A: Mill grounds (walking only), 2 squares

- [-64, -67] existing (`base:mill_falls`): keep Dam, Headgate, mill_gate, Falls, Pool (y=2.62m), Inlet, Bridge, Mill, Race, FallsSound unchanged. Add only: 3 `kit_lot_bollard.glb` at the east bridge apron (-6356,-6745) and 3 at the west apron (-6444,-6745) with 1.8 m pedestrian gaps (blocks a 1.8 m sedan, lets players walk or bike); interactive Mill Porch Flour Shop counter + flour sacks ("Tolvermill Flour — Family Ground Since 1808"); 2 overlook benches on the east bank. 0 cars.
- [-65, -67] West bridge approach and mill overlook: `mill_toll_house_painted` (or 1-mat stand-in) unmanned tourist kiosk north of the bridge approach facing south + 4-space gravel pull-off (`kit_bay_rows_6_painted`) west of the bollards + timber river overlook rail and path descending north to the pond edge (y <= 1.0 m). Max 2 cars.

## Sub-zone B: Village green and ghost-town core, 9 squares ([-63..-61, -69..-67])

Roads: `mill_town_street_ew` (z=-6850, x=-6350..-6150), `mill_town_street_ns` (x=-6250, z=-6950..-6750).

- [-63, -69] Village green (NW) and Works bus stop: grass green + shade trees; `mill_works_shelter_painted` at (-6262,-6862) facing `mill_town_street_ns` with timetable sign ("WENDWATER WORKS SHUTTLE: 05:40 / 13:40 / 21:40"); `kit_bandstand_painted` near (-6300,-6900). Max 1 car (bus layby).
- [-62, -69] Church (1834) and schoolroom (1852): `kit_country_church_painted` at (-6225,-6885) facing west (steeple clock +4 min ahead); `kit_school_small_painted` behind at (-6185,-6915) + gravel yard + `kit_bike_rack_painted`; parsonage (`kit_house_frame_painted`) at (-6180,-6870). Enterable church + schoolroom. Max 3 cars.
- [-61, -69] East edge residential: lived-in `kit_house_frame_painted` + `kit_porch_rocker` + `kit_shed_painted` (west lot); `mill_boarded_house_painted` (east lot) with faded "MEGACORP PROPERTIES — NO TRESPASSING" yard sign; `kit_fencerow_grown_a`. 1 enterable. Max 2 cars.
- [-63, -68] Main commercial strip (west of cross): north of the street: `mill_store_painted` (General Store) + `mill_post_office_painted` facing south + `kit_mailbox_rural_4`. South of the street: `mill_miller_house_painted` (or 1-mat stand-in) facing north with footpath west to [-64,-67]. Enterable store and post office. Max 4 cars.
- [-62, -68] Main cross and Early Shift Cafe: NE: `mill_cafe_painted` ("Early Shift Cafe", warm dusk/dawn glow) facing W/S. SE: `mill_township_hall_painted` (or 1-mat stand-in) + `kit_fire_house_painted` (closed bay Sun–Wed). SW: `mill_boarded_house_painted`. Enterable cafe + township hall vestibule. Max 5 cars.
- [-61, -68] East Main ghost-town strip: north: shuttered hardware/barber (1-mat painted kit stand-ins). South: `mill_clinic_painted` (or 1-mat stand-in, clean Wendwater teal trim) + 4-space gravel lot. Enterable clinic waiting room. Max 3 cars.
- [-63, -67] Riverbank terrace (east of falls): grassy terrace down to the Wend below the dam; `mill_cooperage_painted` (or 1-mat stand-in) flour loading shed + `kit_park_shelter_painted` picnic overlook + footpath mill->green. Max 1 car.
- [-62, -67] South green houses: 2 lived-in `kit_house_frame_painted` + 1 `mill_boarded_house_painted` + `kit_backyard_a_painted`. 1 enterable. Max 3 cars.
- [-61, -67] SE edge and creek woods: 1 `kit_gable_cottage_painted` NW corner + wooded creek buffer (`kit_forest_wall` / pines). Max 1 car.

## Sub-zone C: Workers' row (the Glebe), 6 squares ([-63..-60, -71..-70])

Modest post-2004 commuter housing along `mill_town_link`:

- [-63, -70]: west of link: 2x `mill_glebe_duplex_painted` (a, b) facing east + gravel drives + `kit_mailbox_cluster_painted`. Max 4 cars.
- [-62, -70]: east of link: 2x `mill_glebe_duplex_painted` (b, c) + `kit_ranch_house_painted` facing west + gravel cul-de-sac stub. Max 5 cars.
- [-61, -70]: 2x `kit_ranch_house_painted` (a, b) + 1x `kit_cape_cod_painted` (a) + `kit_backyard_b_painted` + `kit_shed_painted`. Max 4 cars.
- [-60, -70]: 1x `kit_bungalow_painted` + wooded windbreak separating the town from the Old Highway. Max 2 cars.
- [-63, -71]: 2x `kit_ranch_house_painted` (b, c) facing link + shared commuter carport (1-mat painted). Max 4 cars.
- [-62, -71]: 2x `mill_glebe_duplex_painted` (a, c) + small retention pond (`kit_pond_weir`) at the north town edge. Max 4 cars.

([-61,-71] and [-60,-71] stay open meadow and wooded buffer.)

## Sub-zone D: Festival fairground, wharf and boat slips, 6 squares ([-66..-64, -66..-64])

- [-65, -66] Public boat launch (Launch 2) and covered slips: `kit_boat_ramp` into the Wend (bed <= -4.0 m) + `kit_boardwalk` (y=0.9m, swim-out safe) + `mill_boathouse_painted` + `nw_covered_boat_slips_painted` (or 1-mat dock stand-in, 4 slips, y=0.9m) + 3 permanent boat spawn berths. Max 4 cars (+ max 2 boat-trailer props).
- [-64, -66] Wharf shops and promenade: `oxgate_boatyard_store` ("Wendwater Marine & Bait", 1-mat stand-in if unbaked) + `mill_cider_house_painted` ("Mill Bank Tap & Cider", 1-mat stand-in if unbaked) + `ferry_shelter` + `ferry_board` + `kit_water_fishing_pier`. Both shops enterable. Max 2 cars.
- [-66, -66] Fairground entrance and pavilion: `mill_festival_pavilion_painted` + 2x `kit_fair_stand_painted` + wooden entrance arch/sign + 6 m gravel fire-lane loop. Max 6 cars.
- [-66, -65] Midway pad and seasonal booths: flat gravel pad (slope <= 2%) + power/string-light poles + shuttered carnival booths/food stands + `kit_park_shelter_painted` west tree line. Max 3 cars.
- [-65, -65] Fairground lawn and boat-show apron: open lawn sloping to the lower Wend + `kit_boardwalk` + 2 tie-up piers (y <= 1.0 m) for visiting boaters. Max 2 cars.
- [-64, -65] South wharf and boat-yard buffer: `oxgate_river_boat_shed` + gravel turnaround + wooded river bend (>= 60 m clear river channel). Max 2 cars.

([-66,-64] stays open fairground overflow meadow.)

## Verification hooks (`tools/make_nw_tolvermill.py` + headless check `nw_tolvermill_blocks`)

- Material gate: every placed building .glb has mats <= 2 and a matching _far.glb; zero raw 13–24-mat models.
- Car cap: <= 6 parked cars per square, <= 58 total, <= 18 within 110 m.
- [-64,-67] `base:mill_falls` dam, falls and bridge untouched; `boatdam` D1–D7 stays green; bollards block a 1.8 m sedan while allowing walking and biking.
- Launch 2 ([-65,-66]) and the fairground docks ([-65,-65]) pass swim-out height <= 1.0 m and bed depth <= -4.0 m.
- Sign-text linter rejects British terms and any creamery or dairy text.
