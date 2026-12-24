# Roofs that are off their solid

Measured on 2026-12-24 on main 34c704715 (Iteration 1109). 610 models stand in the squares' scenes. 574 of them are on no list of `tools/roof_pieces.json`, so no check holds their roofs. `tools/check_roof_solids.py` can read the solid of 457 of those, and on 105 of the 457 more than a tenth of the roof is more than 5 cm off it. Mended since: `kit_tunnel_wash`. **104 are left, 62 of them in Oxgate**, 18 of those the strip's sign posts. The numbers in the first column are kept.

**How it was measured.** `python3 tools/check_roof_solids.py` compares the highest drawn surface over 2.5 m with the highest solid, from the model's file, at a place every 0.5 m. "How far off" gives the middle value of the places that are off. "How many stand" counts every copy that the squares on the map place.

**The way up** is worked out from the model's own solid: steps of 0.5 m, climbs of 2.4 m, room to stand. A helicopter's skids reach every flat roof, so that is not said each time.

**What was not looked at.** What stands beside a building (a hill, a dumpster, the next roof). Nobody walked any of these in the game but the ones under "Looked at since". Two kinds of model read as off and may be right:
- A stair. Its steps are drawn one by one and its solid is one smooth ramp through them, by the project's rule in `art/MODELLING.md`, so it reads as off by up to half a step.
- A model under a road's deck. The gorge bridge's 1.84 m is its girders, drawn without tops, with the deck lying on them as a separate piece.

The check does not know either kind yet.

**Looked at since.**
- `oxgate_house_derelict_painted`: the 7 places are no fault. They are a rafter left over the hole in the ruined roof, and the hole is meant to be there.
- `oxgate_college_dorm_west`: the 141 places with no solid are the concrete band round the outside at 9.33 m. It stands out 12 cm from the wall and a player's body is 70 cm wide, so nobody can stand on it, from the stairs or from anywhere else.
- `kit_shopfront_corner_b_painted_glass` and `kit_shopfront_corner_b_k_painted_glass`, stood on in the game (`tools/roof_stand.gd`): the flat roof is right. The wall round the roof is a picture above the roof's level, so a player on top of it drops 0.85 m, through it. The turret is a picture too: a player let go over its top drops 3.29 m into it and stands on the flat roof. Not mended.

**Whose.** The gorge's bridge and stair are the gorge builder's. Any other is mended by whoever next touches it, the ones in Oxgate that a player can reach first; the rest come after Oxgate. A mended model goes on `tools/roof_pieces.json` and off this list.

| | Model | Share off | How far off | How many stand (in Oxgate) | The way up | Where, up to three squares |
|---|---|---|---|---|---|---|
| 1 | oxgate_gorge_stair (the gorge builder's) | 20% | feet sink 0.08 m (108 places); feet stand 0.06 m too high (120) | 1 (1) | on foot | oxgate_gorge_stair |
| 2 | kit_foursquare_painted_c | 20% | feet sink 0.08 m (104 places) | 43 (43) | climbing, from the ground | oxgate_campus_67_78, oxgate_main_4n, oxgate_main_5s |
| 3 | kit_foursquare_painted | 20% | feet sink 0.08 m (104 places) | 38 (38) | climbing, from the ground | oxgate_campus_67_78, oxgate_county_77_82, oxgate_main_5s |
| 4 | kit_foursquare_painted_b | 20% | feet sink 0.08 m (104 places) | 29 (29) | climbing, from the ground | oxgate_main_2n, oxgate_main_3s, oxgate_main_5n |
| 5 | damhead_hillside_duplex_painted | 34% | feet stand 0.07 m too high (165) | 19 (19) | climbing, from the ground | oxgate_county_76_82, oxgate_st_51_83, oxgate_st_54_84 |
| 7 | damhead_hillside_duplex_painted_b | 34% | feet stand 0.07 m too high (165) | 15 (15) | climbing, from the ground | oxgate_st_35_80, oxgate_st_41_79, oxgate_st_50_80 |
| 8 | damhead_hillside_duplex_painted_c | 34% | feet stand 0.07 m too high (165) | 15 (15) | climbing, from the ground | oxgate_st_37_80, oxgate_st_54_83, oxgate_st_54_85 |
| 9 | oxgate_college_dorm_west | 10% | feet sink 0.14 m (192 places); feet stand 0.26 m too high (17); no solid at all (141) | 1 (1) | climbing, from the ground | oxgate_college_c2 |
| 10 | kit_muffler_shop_painted | 12% | feet sink 0.12 m (160 places); no solid at all (11) | 3 (3) | climbing, from the ground | oxgate_strip_2e, oxgate_strip_5w, oxgate_strip_7e |
| 11 | oxgate_house_derelict_painted | 68% | feet sink 4.91 m (7 places); feet stand 0.10 m too high (142); no solid at all (1) | 7 (2) | climbing, from the ground | oxgate_row_b, oxgate_row_c |
| 12 | kit_mobile_home_painted_c | 21% | feet stand 0.06 m too high (80) | 7 (7) | climbing, from the ground | oxgate_edge_e6, oxgate_edge_w1, oxgate_edge_w2 |
| 13 | kit_mobile_home_painted | 21% | feet stand 0.06 m too high (80) | 4 (4) | climbing, from the ground | oxgate_edge_e7, oxgate_edge_w1 |
| 14 | kit_mobile_home_painted_b | 21% | feet stand 0.06 m too high (80) | 3 (3) | climbing, from the ground | oxgate_edge_e6, oxgate_edge_e7 |
| 15 | kit_laundromat_front | 11% | feet sink 0.12 m (36 places) | 1 (1) | climbing, from the ground | oxgate_flats_bottle_1 |
| 16 | oxgate_gorge_bridge (the gorge builder's) | 65% | feet sink 0.35 m (136 places); feet stand 1.84 m too high (4701); no solid at all (409) | 1 (1) | climbing, to 2 of 5246 places | oxgate_gorge_bridge |
| 17 | kit_shopfront_corner_b_painted_glass | 15% | feet sink 0.85 m (156 places); no solid at all (129) | 7 (7) | climbing, to 7 of 285 places | oxgate_main_10s, oxgate_main_12n, oxgate_main_13n |
| 18 | kit_shopfront_corner_b_k_painted_glass | 15% | feet sink 0.85 m (155 places); no solid at all (129) | 5 (5) | climbing, to 7 of 284 places | oxgate_main_12s, oxgate_main_13s, oxgate_main_15n |
| 19 | kit_warehouse_bay_painted | 10% | feet sink 0.11 m (196 places); feet stand 0.35 m too high (160) | 12 (12) | climbing, to 158 of 356 places | oxgate_glass_79_84, oxgate_glass_80_84 |
| 20 | kit_victorian_frame_painted_b | 11% | feet sink 0.23 m (59 places); no solid at all (12) | 24 (24) | climbing, to 12 of 71 places | oxgate_big_70_81, oxgate_big_70_82, oxgate_big_70_83 |
| 21 | kit_victorian_frame_painted_c | 11% | feet sink 0.23 m (59 places); no solid at all (12) | 21 (21) | climbing, to 12 of 71 places | oxgate_big_70_82, oxgate_big_71_81, oxgate_big_72_81 |
| 22 | kit_victorian_frame_painted | 11% | feet sink 0.23 m (59 places); no solid at all (12) | 12 (12) | climbing, to 12 of 71 places | oxgate_big_70_81, oxgate_big_70_82, oxgate_big_71_83 |
| 23 | kit_garden_flats_b | 19% | feet sink 0.44 m (643 places) | 1 (1) | climbing, to 3 of 643 places | oxgate_main_2s |
| 24 | kit_shopfront_corner_b | 14% | feet sink 0.85 m (155 places); no solid at all (104) | 1 (1) | climbing, to 7 of 259 places | oxgate_county_77_82 |
| 25 | steves_store | 12% | feet sink 0.30 m (62 places); no solid at all (92) | 1 (1) | climbing, to 40 of 154 places | oxgate_steves |
| 26 | kit_tire_shop_painted | 11% | feet sink 0.12 m (180 places); no solid at all (14) | 4 (4) | climbing, off a car parked beside it | oxgate_highway_65_70, oxgate_strip_1w, oxgate_strip_6w |
| 27 | quarry_lorry | 100% | feet stand 0.16 m too high (80) | 4 (1) | climbing, off a car parked beside it | oxgate_highway_61_52 |
| 28 | oxgate_glass_forming_hall_painted | 12% | feet sink 0.51 m (3558 places); feet stand 0.37 m too high (3031); no solid at all (431) | 1 (1) | nothing on the building; aircraft only | oxgate_glass_77_85 |
| 29 | kit_victorian_brick_painted_b | 11% | feet sink 0.63 m (81 places) | 17 (17) | nothing on the building; aircraft only | oxgate_big_70_81, oxgate_big_70_83, oxgate_big_71_81 |
| 30 | oxgate_courthouse_painted | 47% | feet sink 0.99 m (736 places); feet stand 0.06 m too high (1946); no solid at all (4) | 1 (1) | nothing on the building; aircraft only | oxgate_main_11s |
| 31 | kit_victorian_brick_painted | 11% | feet sink 0.58 m (84 places) | 17 (17) | nothing on the building; aircraft only | oxgate_big_70_81, oxgate_big_70_82, oxgate_big_70_83 |
| 32 | oxgate_president_house_painted | 57% | feet sink 0.10 m (2808 places); feet stand 0.23 m too high (1205); no solid at all (121) | 1 (1) | nothing on the building; aircraft only | oxgate_campus_72_78 |
| 33 | kit_victorian_brick_painted_c | 11% | feet sink 0.58 m (84 places) | 12 (12) | nothing on the building; aircraft only | oxgate_big_70_82, oxgate_big_70_83, oxgate_big_71_81 |
| 34 | oxgate_student_union_painted | 14% | feet sink 0.06 m (3096 places); no solid at all (156) | 1 (1) | nothing on the building; aircraft only | oxgate_campus_70_78 |
| 35 | kit_school_small | 14% | feet sink 0.17 m (587 places); no solid at all (168) | 1 (1) | nothing on the building; aircraft only | oxgate_flats_lime_0 |
| 36 | kit_garden_flats_b_painted | 17% | feet sink 0.44 m (598 places) | 1 (1) | nothing on the building; aircraft only | oxgate_county_76_82 |
| 37 | oxgate_dining_hall_painted | 21% | feet sink 0.06 m (2020 places); no solid at all (68) | 1 (1) | nothing on the building; aircraft only | oxgate_campus_68_78 |
| 38 | oxgate_gullys | 99% | feet stand 1.57 m too high (22); no solid at all (147) | 1 (1) | nothing on the building; aircraft only | oxgate_strip_3e |
| 39 | pharma_trailer | 14% | feet stand 1.00 m too high (20) | 13 (7) | nothing on the building; aircraft only | oxgate_glass_79_87, oxgate_glass_80_87, oxgate_highway_61_53 |
| 40 | kit_fire_house_painted | 11% | feet sink 0.16 m (218 places); no solid at all (72) | 1 (1) | nothing on the building; aircraft only | oxgate_campus_67_78 |
| 41 | oxgate_conveyor_half_painted | 100% | feet sink 0.37 m (264 places) | 1 (1) | nothing on the building; aircraft only | oxgate_glass_77_85 |
| 42 | kit_country_church_painted | 66% | feet sink 0.38 m (10 places); feet stand 0.11 m too high (511) | 1 (1) | nothing on the building; aircraft only | oxgate_east_church |
| 43 | mrmc_lorry | 16% | feet stand 1.00 m too high (20); no solid at all (4) | 9 (2) | nothing on the building; aircraft only | oxgate_highway_61_52, oxgate_highway_61_53 |
| 44 | oxgate_firehouse_painted | 89% | feet stand 0.08 m too high (450) | 1 (1) | nothing on the building; aircraft only | oxgate_county_77_81 |
| 45 | kit_flatiron_painted_glass | 14% | feet sink 0.06 m (271 places) | 1 (1) | nothing on the building; aircraft only | oxgate_main_15n |
| 46 | oxgate_pylon_1e | 50% | feet sink 7.40 m (12 places) | 1 (1) | a sign post: no | oxgate_strip_1e |
| 47 | oxgate_pylon_1w | 50% | feet sink 7.40 m (12 places) | 1 (1) | a sign post: no | oxgate_strip_1w |
| 48 | oxgate_pylon_2e | 50% | feet sink 7.40 m (12 places) | 1 (1) | a sign post: no | oxgate_strip_2e |
| 49 | oxgate_pylon_2w | 50% | feet sink 7.40 m (12 places) | 1 (1) | a sign post: no | oxgate_strip_2w |
| 50 | oxgate_pylon_3e | 50% | feet sink 7.40 m (12 places) | 1 (1) | a sign post: no | oxgate_strip_3e |
| 51 | oxgate_pylon_3w | 50% | feet sink 7.40 m (12 places) | 1 (1) | a sign post: no | oxgate_strip_3w |
| 52 | oxgate_pylon_4e | 50% | feet sink 7.40 m (12 places) | 1 (1) | a sign post: no | oxgate_strip_4e |
| 53 | oxgate_pylon_4w | 50% | feet sink 7.40 m (12 places) | 1 (1) | a sign post: no | oxgate_strip_4w |
| 54 | oxgate_pylon_5e | 50% | feet sink 7.40 m (12 places) | 1 (1) | a sign post: no | oxgate_strip_5e |
| 55 | oxgate_pylon_5w | 50% | feet sink 7.40 m (12 places) | 1 (1) | a sign post: no | oxgate_strip_5w |
| 56 | oxgate_pylon_6e | 50% | feet sink 7.40 m (12 places) | 1 (1) | a sign post: no | oxgate_strip_6e |
| 57 | oxgate_pylon_6w | 50% | feet sink 7.40 m (12 places) | 1 (1) | a sign post: no | oxgate_strip_6w |
| 58 | oxgate_pylon_7e | 50% | feet sink 7.40 m (12 places) | 1 (1) | a sign post: no | oxgate_strip_7e |
| 59 | oxgate_pylon_7w | 50% | feet sink 7.40 m (12 places) | 1 (1) | a sign post: no | oxgate_strip_7w |
| 60 | oxgate_pylon_8e | 50% | feet sink 7.40 m (12 places) | 1 (1) | a sign post: no | oxgate_strip_8e |
| 61 | oxgate_pylon_8w | 50% | feet sink 7.40 m (12 places) | 1 (1) | a sign post: no | oxgate_strip_8w |
| 62 | oxgate_pylon_9e | 50% | feet sink 7.40 m (12 places) | 1 (1) | a sign post: no | oxgate_strip_9e |
| 63 | oxgate_pylon_9w | 50% | feet sink 7.40 m (12 places) | 1 (1) | a sign post: no | oxgate_strip_9w |
| 64 | branches_canopy | 100% | feet sink 3.05 m (590 places); no solid at all (1207) | 1 (0) | not looked at | - |
| 65 | branches_cores | 12% | feet sink 0.11 m (124 places) | 16 (0) | not looked at | - |
| 66 | branches_lift_vines | 100% | feet sink 2.96 m (24 places); no solid at all (35) | 1 (0) | not looked at | - |
| 67 | branches_masonry_e | 46% | feet sink 1.32 m (2069 places); feet stand 0.37 m too high (340); no solid at all (1433) | 1 (0) | not looked at | - |
| 68 | branches_masonry_w | 46% | feet sink 1.30 m (2021 places); feet stand 0.37 m too high (340); no solid at all (1422) | 1 (0) | not looked at | - |
| 69 | branches_reservoir | 17% | feet sink 3.01 m (37 places); feet stand 1.10 m too high (4); no solid at all (328) | 1 (0) | not looked at | - |
| 70 | branches_roots | 100% | no solid at all (1443) | 1 (0) | not looked at | - |
| 71 | branches_terraces_e | 37% | feet sink 5.17 m (1253 places); no solid at all (382) | 1 (0) | not looked at | - |
| 72 | branches_terraces_w | 37% | feet sink 5.47 m (1233 places); no solid at all (371) | 1 (0) | not looked at | - |
| 73 | city_hall_new | 17% | feet sink 0.80 m (680 places) | 0 (0) | not looked at | - |
| 74 | city_hall_old | 17% | feet sink 0.80 m (680 places) | 0 (0) | not looked at | - |
| 75 | city_terrace_new | 11% | feet sink 9.10 m (32 places); no solid at all (80) | 0 (0) | not looked at | - |
| 76 | city_terrace_old | 11% | feet sink 9.10 m (32 places); no solid at all (80) | 0 (0) | not looked at | - |
| 77 | conveyor_foot | 30% | feet sink 0.10 m (66 places); feet stand 0.06 m too high (6) | 1 (0) | not looked at | - |
| 78 | damhead_penthouse_flats | 39% | feet sink 0.10 m (220 places) | 0 (0) | not looked at | - |
| 79 | damhead_realty_office | 22% | feet sink 0.12 m (60 places) | 0 (0) | not looked at | - |
| 80 | fountain | 100% | feet sink 1.18 m (11 places); no solid at all (2) | 0 (0) | not looked at | - |
| 81 | kit_bridge_road_130 | 44% | no solid at all (84) | 0 (0) | not looked at | - |
| 82 | mall_hall | 12% | feet sink 0.60 m (361 places); no solid at all (4) | 0 (0) | not looked at | - |
| 83 | mega_mart_billboard | 100% | no solid at all (36) | 0 (0) | not looked at | - |
| 84 | mega_mart_sign | 85% | feet sink 0.20 m (14 places); no solid at all (8) | 0 (0) | not looked at | - |
| 85 | megacorp_billboard | 100% | no solid at all (36) | 0 (0) | not looked at | - |
| 86 | megacorp_station_stair | 15% | feet sink 0.12 m (66 places); feet stand 0.12 m too high (7) | 4 (0) | not looked at | - |
| 87 | megacorp_works_lobby | 93% | feet sink 2.50 m (42 places); no solid at all (73) | 1 (0) | not looked at | - |
| 88 | mill_works_shelter | 25% | no solid at all (3) | 0 (0) | not looked at | - |
| 89 | motel_sign | 100% | feet sink 0.20 m (16 places); no solid at all (10) | 0 (0) | not looked at | - |
| 90 | mrmc_assembly | 16% | feet sink 0.25 m (3840 places); no solid at all (379) | 4 (0) | not looked at | - |
| 91 | mrmc_hut | 100% | feet sink 0.45 m (54 places); no solid at all (26) | 2 (0) | not looked at | - |
| 92 | mrmc_shed_saw | 100% | feet sink 0.07 m (1324 places); feet stand 1.70 m too high (23940); no solid at all (40) | 6 (0) | not looked at | - |
| 93 | mrmc_sign | 33% | feet sink 2.81 m (6 places) | 1 (0) | not looked at | - |
| 94 | omni_mart_sign | 100% | feet sink 0.20 m (14 places); no solid at all (2) | 1 (0) | not looked at | - |
| 95 | pharma_gatehouse | 100% | feet sink 0.45 m (104 places); no solid at all (322) | 2 (0) | not looked at | - |
| 96 | pharma_hall | 16% | feet sink 0.40 m (2032 places); no solid at all (43) | 8 (0) | not looked at | - |
| 97 | pharma_piperack | 100% | no solid at all (320) | 12 (0) | not looked at | - |
| 98 | pharma_sign | 17% | feet sink 3.08 m (2 places) | 1 (0) | not looked at | - |
| 99 | pharma_stack | 41% | feet sink 25.20 m (11 places) | 2 (0) | not looked at | - |
| 100 | pharma_tank | 78% | feet sink 0.70 m (121 places) | 20 (0) | not looked at | - |
| 101 | quarry_crusher | 22% | feet sink 1.45 m (112 places); no solid at all (13) | 1 (0) | not looked at | - |
| 102 | quarry_shelter | 15% | feet sink 0.06 m (18 places) | 2 (0) | not looked at | - |
| 103 | station_canopy | 100% | no solid at all (153) | 1 (0) | not looked at | - |
| 104 | station_stair | 18% | feet sink 0.12 m (96 places); feet stand 0.12 m too high (7) | 2 (0) | not looked at | - |
| 105 | walabys_canopy | 94% | feet stand 0.06 m too high (1269) | 0 (0) | not looked at | - |
