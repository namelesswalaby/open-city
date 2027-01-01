# Oxgate model cracks

The survey reads the block scenes named by the Oxgate cells of `base:region`. The signal tower on Main, square (-73, 79), has a lookout cab, an outside stair, and a 3.54 m landing. The park bandstands in (-71, 82) and (-80, 97) have a roof, steps and an open stage. The water towers at the mall and cereal works have an 18.30 m catwalk. All three profiles fit the description. The strongest match is the signal tower because its open stair and landing had drawn guard bars and no guard collision.

## Measured repairs

| Place | Collision in the scene | Drawing in the art source |
|---|---|---|
| Signal tower | Two sloping boxes follow the stair and two close the landing's exposed edges. The arrival and cab doorway are open. | Square steel bars replace the pairs of coincident faces. |
| Park bandstands | Two boxes extend the stair curbs to the handrails. The main stage rails already have solid beams. | The stair rails and balusters have depth. The stage rails gain undersides. |
| Water towers | Sixteen boxes follow the outside of each catwalk, leaving the deck width for walking. | The ring and its eight uprights have four sides and end caps. |
| Grain elevator | Two 26.2 m runs at the gallery roof's edges, 28.95 m up. | The existing gallery rails already have thickness. |
| Garden flats B | Three boxes per balcony, twelve balconies per building. | The front, returns and posts have depth. |
| Motor court | A sloping box on the outer edge of each exterior stair. | The outer handrail and posts have depth. |

The game turns the GLB materials into shaders. The cutout shader already draws both sides. The signal tower handrails have two opposite faces in the same plane, so a glance along the plane sees zero width. Disabling culling would draw more back faces across the material and still leave that edge invisible. The replacement adds eight triangles per square bar in place of a two-sided strip, with the same material. The tower's 19 bars add 152 near triangles. The water tower adds 192 triangles. For the updated models run `python3 art/build.py oxgate_signal_tower_painted kit_bandstand_painted kit_water_tower_painted kit_garden_flats_b_painted kit_motor_court_painted` on a machine with Blender. The art source needs a Blender build before these visual changes reach the game.

## Survey of the shipped GLBs

Run `python3 tools/oxgate_railings.py --probes .test/rail-probes.json` from the root. The results below are **candidates** from the shipped models and the block boxes after the collision changes. The model survey found 275 readings on 162 of 447 distinct placed models. Each row reports the highest sampled crossing or a sightline, with other findings for that model in the last column. The height is local floor height in metres. The point is on the drawn edge in model coordinates. The block count is the number of distinct scenes placing that model.

A fall is a crossing with a lower sampled floor on the far side. A crossing can also be a step, seat, decorative trim or a roof edge. A back face is a sample where a ray from standing eye height sees the face with culling off and misses it with culling on. A flat strip has coincident opposite faces, so it can disappear edge-on. Inspect the named point before adding collision. If it is a real guard, fit the solid to the run and leave the access open. For a visible back, close the missing side or use the existing two-sided cutout path where appropriate. Give edge-on strips depth.

The offline pass samples upright faces with edges at least 0.35 m long, every 0.6 m or closer, 0.5 to 1.35 m above a surface. It uses the model's ground datum, imported collision triangles and local boxes. The step test approximates the middle of a standing capsule. Short pickets, tall fences, hidden edges, terrain, neighbouring pieces and generated props need a separate check. The live scene casts the actual player shape against the built world. The table covers the offline pass. A model's floor height alone does not establish the drop or access to the spot.

| Model | Risk | Floor | Local point | Blocks | Other readings |
|---|---|---:|---|---:|---|
| `oxgate_grain_elevator_painted` | Fall | 37.20 | `(-2.13,38.30,3.70)` | 1 | Crossing |
| `kit_mill_bay_painted` | Fall | 24.40 | `(-9.12,25.40,20.00)` | 6 | Back face |
| `oxgate_church_stone_painted` | Fall | 22.94 | `(7.34,23.90,11.33)` | 1 | Crossing, Back face |
| `oxgate_city_hall_painted` | Fall | 17.24 | `(-10.72,17.74,19.60)` | 1 | Crossing |
| `oxgate_beepis_boiler_house_painted` | Fall | 16.20 | `(-42.20,17.50,16.50)` | 1 | Crossing |
| `oxgate_campus_library_painted` | Fall | 16.07 | `(-35.24,16.76,-38.54)` | 1 | — |
| `oxgate_science_hall_painted` | Fall | 14.82 | `(-35.26,15.44,-38.56)` | 1 | Back face, Flat strip |
| `kit_grain_elevator_painted` | Fall | 13.68 | `(10.20,14.46,-0.78)` | 1 | Crossing |
| `kit_flatiron_painted_glass` | Fall | 13.66 | `(-11.53,14.17,14.60)` | 1 | Crossing |
| `oxgate_clinic_painted` | Fall | 12.65 | `(-35.34,13.20,-17.64)` | 1 | — |
| `oxgate_college_dorm_west` | Fall | 12.30 | `(-7.13,12.89,29.28)` | 1 | Crossing, Back face |
| `kit_shopfront_wide_e_painted` | Fall | 11.95 | `(-0.81,12.52,15.10)` | 5 | Crossing |
| `oxgate_mill_flats_painted` | Fall | 11.33 | `(1.00,12.27,11.26)` | 2 | Crossing, Flat strip |
| `kit_shopfront_narrow_e_painted` | Fall | 11.13 | `(-3.46,11.65,14.72)` | 1 | Crossing |
| `kit_country_church_painted` | Fall | 10.68 | `(0.00,11.24,8.17)` | 3 | Crossing, Flat strip |
| `oxgate_beepis_warehouse_painted` | Fall | 10.20 | `(60.80,10.78,-69.30)` | 1 | Crossing, Back face |
| `kit_garden_flats_b_painted` | Fall | 9.64 | `(-35.70,10.40,5.65)` | 3 | Crossing, Flat strip |
| `oxgate_brewery_painted` | Fall | 9.60 | `(-27.90,10.83,-12.07)` | 1 | Crossing |
| `oxgate_emergency_painted` | Fall | 9.09 | `(-24.19,9.60,30.59)` | 1 | Back face |
| `oxgate_college_library` | Fall | 9.03 | `(8.05,9.60,-5.49)` | 1 | Crossing, Back face |
| `kit_shopfront_wide_d_painted` | Fall | 8.95 | `(-3.98,9.53,15.17)` | 8 | Crossing |
| `oxgate_church_portico_painted` | Fall | 8.92 | `(-0.81,10.10,6.40)` | 2 | Crossing, Back face, Flat strip |
| `kit_medical_offices_painted` | Fall | 8.69 | `(-39.29,9.20,-17.59)` | 3 | — |
| `oxgate_fair_grandstand` | Fall | 8.55 | `(27.10,9.15,0.97)` | 1 | Crossing |
| `kit_shopfront_wide_c_painted` | Fall | 8.45 | `(-0.70,9.12,15.15)` | 9 | Crossing |
| `oxgate_row_five_painted` | Fall | 7.89 | `(-8.40,8.46,-0.26)` | 32 | Back face, Flat strip |
| `kit_shopfront_narrow_f_painted` | Fall | 7.72 | `(-0.09,8.22,14.78)` | 3 | — |
| `kit_school_small_painted` | Fall | 7.70 | `(-12.23,8.31,-16.78)` | 1 | Crossing, Back face |
| `oxgate_fair_gate_painted` | Fall | 7.40 | `(-4.08,8.30,-0.28)` | 1 | — |
| `oxgate_college_workshops` | Fall | 7.31 | `(20.06,7.85,-0.83)` | 1 | Crossing, Back face |
| `oxgate_fourplex_painted` | Fall | 7.25 | `(4.45,7.80,0.58)` | 129 | Crossing |
| `oxgate_bowling_alley_painted` | Fall | 6.73 | `(1.17,7.95,17.19)` | 1 | Crossing, Back face |
| `kit_motor_court_painted` | Fall | 6.64 | `(-29.51,7.40,6.04)` | 2 | Crossing, Back face, Flat strip |
| `kit_carriage_house_painted` | Fall | 5.40 | `(1.98,6.33,-1.84)` | 12 | — |
| `oxgate_chicken_drive_thru` | Fall | 5.17 | `(-1.92,5.88,-3.38)` | 1 | Crossing |
| `oxgate_drive_in_painted` | Fall | 4.86 | `(11.09,6.03,44.33)` | 1 | — |
| `oxgate_school_flats_painted` | Fall | 4.81 | `(-28.53,5.56,7.98)` | 1 | Crossing, Back face |
| `kit_lecture_hall_painted` | Fall | 4.70 | `(34.78,5.23,-4.60)` | 1 | Back face |
| `oxgate_pond_school` | Fall | 4.50 | `(-1.28,5.63,9.84)` | 1 | Crossing, Flat strip |
| `kit_victorian_brick_painted_c` | Fall | 4.49 | `(-1.50,5.03,8.10)` | 10 | — |
| `oxgate_college_shops` | Fall | 4.40 | `(-21.90,5.04,9.86)` | 1 | Crossing, Back face |
| `oxgate_mill_school` | Fall | 4.15 | `(-13.70,4.84,6.95)` | 1 | Crossing, Back face, Flat strip |
| `oxgate_works_gate_painted` | Fall | 4.15 | `(-11.30,4.70,3.44)` | 1 | Crossing, Flat strip |
| `oxgate_post_street_shops` | Fall | 3.96 | `(2.00,4.64,-5.80)` | 1 | Crossing, Flat strip |
| `oxgate_viaduct_shops` | Fall | 3.90 | `(9.40,4.40,-0.59)` | 1 | Crossing, Back face, Flat strip |
| `oxgate_lumber_yard_painted` | Fall | 3.70 | `(52.18,4.22,-2.76)` | 1 | — |
| `oxgate_self_storage_painted` | Fall | 3.48 | `(21.48,4.18,30.73)` | 1 | Crossing |
| `oxgate_roadside_bar` | Fall | 2.94 | `(-4.38,3.45,6.41)` | 1 | — |
| `oxgate_pawn_loans` | Fall | 2.59 | `(0.96,3.83,7.87)` | 1 | — |
| `oxgate_boatyard_store_painted` | Fall | 1.45 | `(2.66,2.06,9.66)` | 1 | Crossing, Back face |
| `oxgate_old_main_painted` | Fall | 1.44 | `(-7.19,1.97,21.52)` | 1 | — |
| `oxgate_post_office_painted` | Fall | 1.44 | `(-19.14,1.97,23.72)` | 1 | Crossing |
| `oxgate_bank_tower_painted` | Fall | 1.29 | `(-7.67,2.40,-6.20)` | 1 | — |
| `oxgate_east_bank` | Fall | 1.14 | `(-2.75,1.84,-1.40)` | 1 | Crossing, Back face, Flat strip |
| `oxgate_hospital_painted` | Fall | 1.12 | `(-2.01,2.14,9.79)` | 1 | Crossing |
| `oxgate_dining_hall_painted` | Fall | 1.10 | `(17.42,1.76,-7.91)` | 1 | Flat strip |
| `oxgate_south_church` | Fall | 1.10 | `(-4.75,1.67,15.29)` | 1 | — |
| `oxgate_police_station_painted` | Fall | 1.06 | `(-1.21,2.32,-0.11)` | 1 | Crossing |
| `kit_roadside_diner_painted` | Fall | 1.00 | `(3.64,1.56,-0.40)` | 3 | Crossing |
| `kit_roadside_diner_painted_b` | Fall | 1.00 | `(3.64,1.56,-0.40)` | 5 | Crossing |
| `oxgate_firehouse_painted` | Fall | 1.00 | `(-3.62,1.58,-4.16)` | 1 | Back face |
| `steves_store` | Fall | 1.00 | `(5.90,1.55,2.77)` | 1 | Crossing |
| `oxgate_mill_church_hall` | Fall | 0.92 | `(6.80,2.15,-12.18)` | 1 | Crossing, Flat strip |
| `kit_backyard_wide_a_painted` | Fall | 0.85 | `(4.62,1.77,2.64)` | 3 | Crossing, Flat strip |
| `kit_backyard_wide_a_painted_b` | Fall | 0.85 | `(4.62,1.77,2.64)` | 2 | Crossing, Flat strip |
| `oxgate_church_brick_painted` | Fall | 0.72 | `(-0.28,1.61,11.68)` | 2 | Crossing, Flat strip |
| `oxgate_old_hospital_flats_painted` | Fall | 0.72 | `(9.67,1.64,-8.53)` | 1 | Crossing |
| `oxgate_grandstand_painted` | Fall | 0.60 | `(-88.30,1.18,-5.30)` | 1 | — |
| `oxgate_church_clapboard_painted` | Fall | 0.54 | `(-2.44,1.47,9.84)` | 1 | Crossing, Back face, Flat strip |
| `oxgate_campus_chapel_painted` | Crossing | 31.00 | `(0.00,31.90,20.88)` | 1 | Back face |
| `oxgate_courthouse_painted` | Crossing | 30.30 | `(-2.82,31.06,-3.10)` | 1 | — |
| `oxgate_student_union_painted` | Crossing | 17.00 | `(-2.31,18.33,2.60)` | 1 | — |
| `oxgate_college_dorm_north` | Crossing | 15.43 | `(2.60,16.00,-2.80)` | 1 | Back face |
| `oxgate_county_building_painted` | Crossing | 12.96 | `(-37.10,13.60,0.60)` | 1 | Flat strip |
| `oxgate_gorge_stair` | Crossing | 11.11 | `(-11.08,11.62,2.52)` | 1 | — |
| `oxgate_second_corner_grocer` | Crossing | 10.60 | `(5.53,11.80,-6.70)` | 1 | Flat strip |
| `oxgate_glass_warehouse_painted` | Crossing | 10.40 | `(-78.14,11.19,-97.44)` | 1 | Flat strip |
| `oxgate_beepis_packaging_painted` | Crossing | 9.30 | `(55.63,9.92,-66.81)` | 1 | — |
| `oxgate_fair_barn_painted` | Crossing | 8.86 | `(-3.58,9.66,-2.84)` | 2 | — |
| `oxgate_college_classroom_wing` | Crossing | 7.86 | `(-10.00,9.06,-28.40)` | 1 | Back face |
| `kit_foursquare_painted` | Crossing | 7.85 | `(-1.35,8.58,3.37)` | 47 | — |
| `kit_foursquare_painted_b` | Crossing | 7.85 | `(-1.35,8.58,3.37)` | 27 | — |
| `kit_foursquare_painted_c` | Crossing | 7.85 | `(-1.35,8.58,3.37)` | 49 | — |
| `oxgate_second_corner_bar_painted` | Crossing | 7.00 | `(-2.03,7.80,-2.50)` | 1 | Flat strip |
| `oxgate_garden_centre` | Crossing | 6.60 | `(-6.25,7.65,4.42)` | 1 | — |
| `oxgate_heating_plant_painted` | Crossing | 6.56 | `(-19.50,7.76,-1.14)` | 1 | — |
| `oxgate_implement_dealer_painted` | Crossing | 6.28 | `(-4.45,6.81,8.95)` | 1 | — |
| `oxgate_filling_garage` | Crossing | 5.90 | `(-4.59,6.43,-0.40)` | 1 | — |
| `oxgate_movie_palace_painted` | Crossing | 5.81 | `(-6.45,6.82,19.24)` | 1 | Flat strip |
| `kit_showroom_painted` | Crossing | 5.62 | `(-9.04,6.47,-3.50)` | 1 | Back face |
| `kit_tire_shop_painted` | Crossing | 5.07 | `(6.68,6.15,-2.60)` | 4 | — |
| `kit_muffler_shop_painted` | Crossing | 4.77 | `(-8.18,5.80,-1.75)` | 3 | — |
| `kit_shoe_outlet_painted` | Crossing | 4.77 | `(-6.82,5.65,-4.90)` | 3 | — |
| `kit_branch_bank_painted` | Crossing | 4.67 | `(-0.83,5.47,-2.60)` | 3 | — |
| `kit_branch_bank_painted_b` | Crossing | 4.67 | `(-0.83,5.47,-2.60)` | 3 | — |
| `kit_roadside_pharmacy_painted` | Crossing | 4.67 | `(-6.96,5.53,-2.50)` | 1 | — |
| `oxgate_truck_stop_painted` | Crossing | 4.60 | `(0.18,5.60,10.40)` | 1 | — |
| `kit_drugstore_painted` | Crossing | 4.57 | `(-5.82,5.42,-2.60)` | 3 | — |
| `kit_drugstore_painted_b` | Crossing | 4.57 | `(-5.82,5.42,-2.60)` | 1 | — |
| `kit_drive_in_cafe` | Crossing | 4.55 | `(-0.90,5.29,-3.60)` | 1 | — |
| `kit_drive_in_cafe_painted` | Crossing | 4.55 | `(-0.90,5.29,-5.40)` | 4 | — |
| `kit_drive_in_cafe_painted_b` | Crossing | 4.55 | `(-0.90,5.29,-5.40)` | 3 | — |
| `kit_victorian_brick_painted_b` | Crossing | 4.49 | `(-1.18,5.14,7.93)` | 12 | — |
| `kit_medical_supply_painted` | Crossing | 4.47 | `(3.04,5.35,-3.45)` | 3 | — |
| `kit_laundromat_front_painted` | Crossing | 4.07 | `(-0.60,4.87,-1.75)` | 2 | — |
| `oxgate_bottom_road_stores` | Crossing | 3.90 | `(-1.10,4.40,-4.40)` | 1 | Flat strip |
| `oxgate_second_corner_barber` | Crossing | 3.60 | `(-1.00,4.46,3.60)` | 1 | Flat strip |
| `kit_used_car_office_painted` | Crossing | 3.59 | `(-5.31,4.28,4.88)` | 4 | — |
| `kit_mobile_home_painted_c` | Crossing | 3.38 | `(-4.71,4.64,-1.43)` | 3 | — |
| `oxgate_bait_stall` | Crossing | 2.92 | `(-2.15,4.20,2.97)` | 2 | — |
| `oxgate_library_painted` | Crossing | 1.68 | `(6.98,2.85,4.00)` | 1 | Back face |
| `oxgate_mall_painted` | Crossing | 0.80 | `(-1.63,1.75,1.90)` | 1 | — |
| `oxgate_college_main_hall` | Crossing | 0.60 | `(3.48,1.47,4.80)` | 1 | Back face |
| `kit_road_hotel_painted` | Crossing | 0.30 | `(-7.50,1.10,0.58)` | 1 | — |
| `kit_house_frame_painted` | Crossing | 0.18 | `(-4.36,1.14,0.50)` | 3 | Flat strip |
| `oxgate_ballfield_bleachers_painted` | Crossing | 0.04 | `(-3.40,0.60,-1.52)` | 5 | Flat strip |
| `oxgate_fair_horse_barn` | Crossing | 0.04 | `(-2.79,1.35,15.29)` | 1 | — |
| `oxgate_second_corner_cobbler` | Crossing | 0.04 | `(-1.80,0.90,-3.00)` | 1 | Flat strip |
| `oxgate_south_school` | Crossing | 0.04 | `(-1.60,0.90,6.40)` | 1 | Back face, Flat strip |
| `bench` | Crossing | 0.00 | `(-0.57,0.67,-0.24)` | 1 | — |
| `crash_barrier` | Crossing | 0.00 | `(-1.71,0.68,0.05)` | 8 | — |
| `crate` | Crossing | 0.00 | `(-0.24,1.00,0.48)` | 10 | — |
| `kit_backyard_a_painted` | Crossing | 0.00 | `(-2.74,0.76,-0.56)` | 142 | — |
| `kit_backyard_a_painted_b` | Crossing | 0.00 | `(-2.74,0.76,-0.56)` | 120 | — |
| `kit_backyard_c_painted` | Crossing | 0.00 | `(-2.45,0.56,0.61)` | 80 | Flat strip |
| `kit_backyard_c_painted_b` | Crossing | 0.00 | `(-2.45,0.56,0.61)` | 90 | Flat strip |
| `kit_backyard_wide_b_painted` | Crossing | 0.00 | `(0.15,0.56,-2.75)` | 2 | Flat strip |
| `kit_backyard_wide_b_painted_b` | Crossing | 0.00 | `(0.15,0.56,-2.75)` | 1 | Flat strip |
| `kit_bus_stop_post_painted` | Crossing | 0.00 | `(-0.43,0.86,-0.17)` | 9 | Back face |
| `kit_farmhouse_painted` | Crossing | 0.00 | `(3.75,0.80,4.37)` | 18 | — |
| `kit_garden_flats_painted` | Crossing | 0.00 | `(-4.88,0.60,6.50)` | 4 | — |
| `kit_hay_bales` | Crossing | 0.00 | `(-3.22,1.15,-0.93)` | 4 | — |
| `kit_mailbox_cluster` | Crossing | 0.00 | `(0.78,1.23,0.25)` | 3 | — |
| `kit_town_limit_sign_painted` | Crossing | 0.00 | `(-0.26,1.20,0.11)` | 4 | — |
| `kit_yard_sale` | Crossing | 0.00 | `(0.22,0.90,0.76)` | 3 | — |
| `kit_yard_sale_painted` | Crossing | 0.00 | `(0.22,0.90,0.76)` | 2 | Flat strip |
| `mill_glebe_duplex_painted_b` | Crossing | 0.00 | `(-1.52,0.60,4.70)` | 68 | Back face |
| `mrmc_lorry` | Crossing | 0.00 | `(0.50,1.05,-7.75)` | 2 | — |
| `oxgate_arm_wall_stair` | Crossing | 0.00 | `(-2.35,0.55,0.25)` | 1 | — |
| `oxgate_gullys` | Crossing | 0.00 | `(-4.74,1.02,0.75)` | 1 | — |
| `oxgate_motors_painted` | Crossing | 0.00 | `(3.20,1.26,4.34)` | 1 | — |
| `pharma_trailer` | Crossing | 0.00 | `(0.50,1.05,-7.75)` | 10 | — |
| `quarry_lorry` | Crossing | 0.00 | `(0.50,1.10,2.40)` | 1 | — |
| `oxgate_glass_forming_hall_painted` | Back face | 14.30 | `(82.50,14.82,22.60)` | 1 | — |
| `kit_shopfront_corner_b_k_painted_glass` | Back face | 0.08 | `(-7.30,1.14,9.28)` | 5 | — |
| `kit_shopfront_corner_b_painted_glass` | Back face | 0.08 | `(7.30,1.14,8.18)` | 7 | — |
| `oxgate_fair_poultry_barn` | Back face | 0.04 | `(13.76,0.81,-2.41)` | 1 | — |
| `kit_bungalow_painted_b` | Back face | 0.00 | `(-1.27,1.01,6.82)` | 87 | — |
| `kit_cape_cod_painted_b` | Back face | 0.00 | `(-2.27,0.95,5.82)` | 16 | — |
| `mill_glebe_duplex_painted` | Back face | 0.00 | `(5.29,0.88,0.35)` | 66 | — |
| `mill_glebe_duplex_painted_c` | Back face | 0.00 | `(5.29,0.88,0.35)` | 76 | — |
| `kit_water_tower_painted` | Flat strip | 18.30 | `(4.65,19.43,1.67)` | 2 | — |
| `kit_farmhouse_painted_b` | Flat strip | 7.52 | `(-2.69,8.05,1.75)` | 17 | — |
| `oxgate_southeast_school` | Flat strip | 4.00 | `(4.38,4.86,-7.50)` | 1 | — |
| `oxgate_signal_tower_painted` | Flat strip | 3.55 | `(-1.30,4.52,-0.02)` | 1 | — |
| `kit_backyard_b_painted` | Flat strip | 0.47 | `(-3.05,1.34,-2.10)` | 52 | — |
| `kit_backyard_b_painted_b` | Flat strip | 0.47 | `(-3.05,1.34,-2.10)` | 69 | — |
| `kit_dumpster_pen_painted` | Flat strip | 0.06 | `(-1.76,1.02,1.88)` | 6 | — |
| `oxgate_ballfield_dugout_painted` | Flat strip | 0.04 | `(-2.38,0.84,1.27)` | 2 | — |
| `kit_fencerow_20_painted` | Flat strip | 0.00 | `(1.27,0.77,0.18)` | 7 | — |
| `oxgate_ballfield_backstop_painted` | Flat strip | 0.00 | `(-1.80,0.95,-1.35)` | 3 | — |
| `oxgate_coal_pile` | Flat strip | 0.00 | `(1.01,0.82,2.39)` | 1 | — |
