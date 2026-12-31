# Oxgate: built models that are placed nowhere (2026-12-31)

Read from the files by Gemini for Mr. Scott; nothing was run in the game. Check a row against today's maker before building on it. Order: street already on main first.

| Model (`mods/base/models/*.glb`) | Planned place & plot centre (m) + source | Maker script | Street on `main`? | Certainty |
|---|---|---|---|---|
| `oxgate_park_shelter_painted` | Riverside Park shelter `(-8192, 7788)` (`tools/make_oxgate_park.py:58`); also Mill Park `(-7190, 6206)` (`tools/plan_oxgate_districts.py:95`) | `make_oxgate_park.py` (`make_oxgate_north.py`) | Yes (`oxgate_park_road`; swap unpainted `oxgate_park_shelter`) | High |
| `oxgate_truck_wash_painted` | Ostrander's truck stop wash `(-6215, 5346)` (`tools/plan_oxgate_districts.py:101`) | `make_oxgate_highway.py` | Yes (`col_-4_2` + truck stop drive; `oxgate_highway_62_53` empty) | High |
| `oxgate_library_painted` | Downtown Carnegie library `(-7924, 7821)` (`tools/plan_oxgate_downtown.py:124`) | `make_oxgate_downtown.py` | Yes (`farm_town_link` / Cherry St via `oxgate_main_14n`) | High |
| `oxgate_newspaper_painted` | Downtown newspaper & press hall `(-7419, 7800)` (`tools/plan_oxgate_downtown.py:128`) | `make_oxgate_downtown.py` | Yes (Mill St via `oxgate_hall_75_78` + `mill_street`) | High |
| `oxgate_beepis_boiler_house_painted` | Cereal works boiler house `(-7390, 7401)` (`tools/plan_oxgate_works.py:89`) | `make_oxgate_cereal.py` | Yes (`mill_street` way `z=7230..7650`) | High |
| `oxgate_works_gate_painted` | Glass works gate `(-7815, 8720)` (`tools/plan_oxgate_flats.py:141`); also cereal gate `(-7410, 7086)` (`tools/plan_oxgate_works.py:93`) | `make_oxgate_works_west.py` / `make_oxgate_cereal.py` | Yes at glass works (Second St `R09` + Viaduct St); partial at cereal (`mill_street` gap `z=7050..7230`) | High |
| `oxgate_glass_bottling_hall_painted` | Glass works bottling hall `(-7765, 8590)` (`tools/plan_oxgate_flats.py:137`) | `make_oxgate_works_west.py` | Yes (Second St `R09`; bare lot reserved at L59, internal works lane only) | High |
| `oxgate_heating_plant_painted` | University heating plant `(-7210, 7620)` (`tools/plan_oxgate_university.py:95`) | `make_oxgate_quad.py` | Yes (Station St `R23` `x=-7250..-6650`) | High |
| `oxgate_fieldhouse_painted` | University fieldhouse `(-7105, 7620)` (`tools/plan_oxgate_university.py:97`) | `make_oxgate_quad.py` | Yes (Station St `R23`) | High |
| `oxgate_grandstand_painted` | University stadium grandstand `(-6950, 7634)` (`tools/plan_oxgate_university.py:99`) | `make_oxgate_quad.py` | Yes (Station St `R23`) | High |
| `oxgate_coop_store_painted` | Freight row farm co-op `(-7688, 7601)` (`tools/plan_oxgate_downtown.py:153`) | `make_oxgate_downtown.py` | Yes (Depot St via `oxgate_hall_77_77..75_77`) | High |
| `oxgate_freight_house_painted` | Freight row freight house `(-7546, 7601)` (`tools/plan_oxgate_downtown.py:153`) | `make_oxgate_downtown.py` | Yes (Depot St via `oxgate_hall_76_77..75_77`) | High |
| `oxgate_arena_painted` | Downtown Beepis arena `(-7306, 8100)` (`tools/plan_oxgate_quarter.py:102`) | `make_oxgate_downtown.py` | Yes (Sixth St via `oxgate_big_72_81`) | High |
| `oxgate_coke_site_painted` | Cleared old coke works `(-7350, 8500)` (`tools/plan_oxgate_town.py:130`, `tools/make_town_plan.py:185`) | `make_oxgate_downtown.py` | Yes (Sixth St via `oxgate_porch_72_84..86`) | High |
| `oxgate_river_warehouse_painted` | Downtown river warehouse `(-8019, 7675)` (`tools/plan_oxgate_downtown.py:118`) | `make_oxgate_downtown.py` | Yes (Water St `col_-5_1`; Depot St north edge unbuilt) | High |
| `oxgate_car_wash_painted` | Strip 4-bay car wash `(-6493, 8291)` (`tools/plan_oxgate_crossroads.py:44`) | `make_oxgate_crossroads.py` | Yes (`col_-4_2`; `oxgate_strip_8w` has `kit_tunnel_wash_painted`) | High |
| `oxgate_corner_bar_painted` | Warp St corner bar `(-7871, 6772)` (`tools/plan_oxgate_districts.py:92`) | `make_oxgate_north.py` | Yes (Warp St `R51`; `oxgate_north_79_68` has `kit_corner_tavern_painted`) | High |
| `oxgate_flats_grocer_painted` | Flats Bottom Rd grocery `(-7920, 9520)` (`tools/plan_oxgate_flats.py:159`) | `make_oxgate_flats.py` | Yes (`row_6_1`; `oxgate_flats_bottle_1` has `kit_grocery_painted`) | High |
| `oxgate_laundromat_painted` | Flats Bottom Rd laundromat `(-7900, 9528)` (`tools/plan_oxgate_flats.py:160`) | `make_oxgate_flats.py` | Yes (`row_6_1`; `oxgate_flats_bottle_1` has `kit_laundromat_front_painted`) | High |
| `oxgate_flats_corner_painted` | Flats Bottom Rd grocery+laundromat `(-7920, 9520)` (`tools/plan_oxgate_flats.py:159-160`, combined alt) | `make_oxgate_flats.py` | Yes (`row_6_1`; same lot as above) | Medium |
| `oxgate_church_clapboard_painted` | Walnut St Gospel Hall `(-7698, 8125)` (`tools/plan_oxgate_downtown.py:142`; alt Water/Depot `(-8027, 7725)` `:119`) | `make_oxgate_county.py` (`make_oxgate_downtown.py`) | Yes (Walnut St `oxgate_county_77_81` has `oxgate_church_portico_painted`; Water St `col_-5_1` exists) | Medium |
| `oxgate_bandshell_painted` | Riverside Park bandshell, no pinned centre (`docs/towns/oxgate.md:61`, `tools/make_town_plan.py:133`, `tools/plan_oxgate_landing.py:33`) | `make_oxgate_park.py` | Yes (`oxgate_park_road`, shelf built) | Medium |
| `oxgate_funeral_home_painted` | Main St east of crossing, no pinned lot (`tools/plan_oxgate_quarter.py:123`) | `make_oxgate_main.py` | Yes (`row_5_1`; `oxgate_main_7s..5s` hold Victorian kits) | Medium |
| `oxgate_exhibit_hall_painted` | County Fairgrounds, no free barn box (`tools/plan_oxgate_districts.py:123`, `(-5825..-5715, 9650..9749)`) | `make_oxgate_south.py` | Yes (`row_6_1` + `oxgate_fair_lane`; all 4 boxes already hold barns at L789-792) | Medium |
| `oxgate_canal_drydock_painted` | Canal trail dry dock, no pinned centre (`tools/make_town_plan.py:138-139` line `x=-8100, z=5800..7600`, `docs/towns/oxgate.md:63`) | `make_oxgate_park.py` / new | Yes (Water St `col_-5_1` runs parallel; check W1 river bank) | Medium |
| `oxgate_scrapyard_painted` | North-door highway zone, no pinned centre (`tools/make_town_plan.py:125-126` `[-6750..-6500, 5300..5630]`, dropped in `plan_oxgate_districts.py`) | `make_oxgate_highway.py` | Yes (`col_-4_2`; lumber yard occupies `oxgate_highway_66_55`) | Low |
| `oxgate_country_gambrel_house` | South country-house pool (`tools/make_oxgate_south.py:57`, Heron Lane) & Cannery Lane (`tools/plan_oxgate_edges.py:34`) | `make_oxgate_south.py` / new edge maker | Yes on Heron Lane (`oxgate_heron_lane` exists, RNG didn't pick it); No on Cannery Lane | High |
| `oxgate_tech_college_painted` | Second college main hall `(-3050, 7795)` (`tools/plan_oxgate_districts.py:138`) | `make_oxgate_college.py` | Yes (`main_street_east`; superseded by `oxgate_college_main_hall`) | High |
| `oxgate_tech_shop_painted` | Second college workshops `(-2745, 7660)` (`tools/plan_oxgate_districts.py:138`) | `make_oxgate_college.py` | Yes (`main_street_east`; superseded by `oxgate_college_workshops`) | High |
| `oxgate_hotel_painted` | Grand Station Hotel `(-7404, 7700)` (`tools/plan_oxgate_downtown.py:122,176`) | `make_oxgate_downtown.py` | Partial (Mill St exists on west; front door on Depot St E of Mill unbuilt) | High |
| `oxgate_boatyard_store_painted` | Downtown riverfront 3-storey lot `(-7980, 7675)` (`tools/plan_oxgate_downtown.py:118`) | `make_oxgate_downtown.py` | No (Depot St W of Third St unbuilt) | High |
| `oxgate_brewery_painted` | Freight row brewery `(-7846, 7601)` (`tools/plan_oxgate_downtown.py:152`) | `make_oxgate_downtown.py` | No (Depot St W of Third St unbuilt) | High |
| `oxgate_union_station_painted` | Union Station `(-7378, 7620)` (`tools/plan_oxgate_downtown.py:154`; rail node `(-7262, 7540)` `tools/plan_oxgate_town.py:160`) | `make_oxgate_downtown.py` / new rail maker | No (Depot St stops at Mill `-7450`; railways unbuilt) | High |
| `oxgate_substation_painted` | Power substation at viaduct foot `(-7400, 8718)` (`tools/plan_oxgate_quarter.py:108-109`) | `make_oxgate_downtown.py` / `make_oxgate_south.py` | No (Viaduct St stops at Sixth `-7250` & Second `-7850`; `oxgate_south_74_88` has `roads: false`) | High |
| `oxgate_north_school` | North School `(-7408, 5816)` (`tools/plan_oxgate_districts.py:96`) | `make_oxgate_north.py` (piece > 4) | No (Mill St `R43` stops at `z=6050`, 234 m south) | High |
| `oxgate_cemetery_lodge_painted` | Old Cemetery chapel/lodge `(-4205, 8252)` (`tools/plan_oxgate_districts.py:116`) | `make_oxgate_east.py` | No (Cemetery Lane unbuilt; `row_5_1` is 302 m north) | High |
| `oxgate_engine_house_painted` | Rail yards works/engine shed `(-6895, 7368)` (`tools/plan_oxgate_districts.py:98`) | None yet (rail yards maker) | No (yard drives & freight line unbuilt) | High |
| `oxgate_dump_painted` | Town dump across river `(-8645, 9325)` (`tools/plan_oxgate_town.py:135`; `tools/make_town_plan.py:247` `(-8610, 9335)`) | None yet (west-bank maker) | No (access lane off Bottom Rd `row_6_1` 225 m south unbuilt) | High |
| `oxgate_sawmill_farmhouse` | Sawmill Lane #1 `(-7185, 3387)` (`tools/plan_oxgate_edges.py:52,54`, `docs/towns/oxgate_town.md:203`) | None yet (edge-lanes maker) | No (Sawmill Lane unbuilt; `row_2_1` 237 m north) | High |
| `oxgate_sawmill_long_house` | Sawmill Lane #2 `(-7111, 3295)` (`tools/plan_oxgate_edges.py:52,58`, `docs/towns/oxgate_town.md:204`) | None yet (edge-lanes maker) | No (Sawmill Lane unbuilt) | High |
| `oxgate_sawmill_cabin` | Sawmill Lane #3 `(-7169, 3486)` (`tools/plan_oxgate_edges.py:52,61`, `docs/towns/oxgate_town.md:205`) | None yet (edge-lanes maker) | No (Sawmill Lane unbuilt) | High |
| `oxgate_sawmill_mobile_home` | Sawmill Lane #4 `(-7141, 3655)` (`tools/plan_oxgate_edges.py:52,63`, `docs/towns/oxgate_town.md:206`) | None yet (edge-lanes maker) | No (Sawmill Lane unbuilt) | High |
| `oxgate_sawmill_brick_house` | Sawmill Lane #5 `(-7209, 3571)` (`tools/plan_oxgate_edges.py:52,65`, `docs/towns/oxgate_town.md:207`) | None yet (edge-lanes maker) | No (Sawmill Lane unbuilt) | High |
| `oxgate_sawmill_barn_home` | Sawmill Lane #6 `(-7170, 3760)` (`tools/plan_oxgate_edges.py:52,67`, `docs/towns/oxgate_town.md:208`) | None yet (edge-lanes maker) | No (Sawmill Lane unbuilt) | High |
| `oxgate_country_brick_farmhouse` | Hollow Road plots, no pinned lot (`tools/plan_oxgate_edges.py:31`) | None yet (edge-lanes maker) | No (Hollow Road unbuilt) | High |
| `oxgate_country_quarry_house` | Quarry Turn plots, no pinned lot (`tools/plan_oxgate_edges.py:29`) | None yet (edge-lanes maker) | No (Quarry Turn unbuilt) | High |
| `oxgate_country_quonset` | Meadow Lane plots, no pinned lot (`tools/plan_oxgate_edges.py:35`) | None yet (edge-lanes maker) | No (Meadow Lane unbuilt) | High |
| `oxgate_country_split_level` | Levee Lane plots, no pinned lot (`tools/plan_oxgate_edges.py:33`) | None yet (edge-lanes maker) | No (Levee Lane unbuilt) | High |
| `oxgate_country_crib_barn` | Big country home plots, no pinned lot (`tools/plan_oxgate_edges.py:27-38`) | None yet (edge-lanes maker) | No (home-plot lanes unbuilt) | High |
| `oxgate_country_garage` | Big country home plots, no pinned lot (`tools/plan_oxgate_edges.py:27-38`) | None yet (edge-lanes maker) | No (home-plot lanes unbuilt) | High |
| `oxgate_river_gallery_house` | Ferry Lane river homes, no pinned lot (`tools/plan_oxgate_edges.py:42`) | None yet (river-homes maker) | No (Ferry Lane unbuilt) | High |
| `oxgate_river_camp` | Landing Road river homes, no pinned lot (`tools/plan_oxgate_edges.py:44`) | None yet (river-homes maker) | No (Landing Road unbuilt) | High |
| `oxgate_river_ell_house` | Skiff / Anchor / Tiller Lanes, no pinned lot (`tools/plan_oxgate_edges.py:43,45`) | None yet (river-homes maker) | No (river lanes unbuilt) | High |
| `oxgate_river_aframe` | Long Reach Lane river homes, no pinned lot (`tools/plan_oxgate_edges.py:46`) | None yet (river-homes maker) | No (Long Reach Lane unbuilt) | High |
| `oxgate_river_boat_shed` | River home lots, no pinned lot (`tools/plan_oxgate_edges.py:41-46`) | None yet (river-homes maker) | No (river lanes unbuilt) | High |
| `oxgate_center_tower_painted` | no planned place (downtown tall-building study unmade, `docs/cards/Q31_downtown-tall-buildings.md:12,28`) | `make_oxgate_downtown.py` (after Q31) | N/A | High |
| `oxgate_senior_tower_painted` | no planned place (unmade Q31 study, `docs/cards/Q31_downtown-tall-buildings.md:12,28`) | `make_oxgate_downtown.py` (after Q31) | N/A | High |
| `oxgate_parking_garage_painted` | no planned place (unmade Q31 study, `docs/cards/Q31_downtown-tall-buildings.md:12,28`) | `make_oxgate_downtown.py` (after Q31) | N/A | High |
| `oxgate_county_home_flats_painted` | no planned place (item 552 converted institution, `docs/cards/Q31_downtown-tall-buildings.md:12`) | `make_oxgate_downtown.py` / north (after Q31) | N/A | High |
| `oxgate_phone_exchange_painted` | no planned place (item 552 tall building; not in any Oxgate plan file) | `make_oxgate_downtown.py` (after Q31) | N/A | High |
| `oxgate_armory_painted` | no planned place (standing-list model; absent from all Oxgate plans) | None assigned | N/A | High |
| `oxgate_bus_depot_painted` | no planned place (noted as missing in `docs/towns/oxgate.md:282`, no plot drawn) | None assigned | N/A | High |
| `oxgate_ice_house_painted` | no planned place (standing-list rail cold-storage; absent from all Oxgate plans) | None assigned | N/A | High |
| `oxgate_market_house_painted` | no planned place (standing-list 1894 market hall; absent from all Oxgate plans) | None assigned | N/A | High |
| `oxgate_rec_hall_painted` | no planned place (standing-list gym/rec hall; absent from all Oxgate plans) | None assigned | N/A | High |
| `oxgate_roller_rink_painted` | no planned place (standing-list strip/main-drag rink; absent from all Oxgate plans) | None assigned | N/A | High |
| `oxgate_veterinary_painted` | no planned place (standing-list county vet/barn; absent from all Oxgate plans) | None assigned | N/A | High |

**Notes:**
- **Excluded 16 non-building unused `oxgate_*.glb` props/structures:** rail/crossing/footbridge (`oxgate_boxcar_painted[_b]`, `oxgate_hopper_painted[_b]`, `oxgate_freight_engine_painted`, `oxgate_crossing_gate_painted`, `oxgate_footbridge_painted`), newer bridge kit (`oxgate_newer_bridge_{east_end,west_end,pier,span,span_20}`), and gorge lift/rails (`oxgate_river_lift_{car,shaft}`, `oxgate_river_rail[_ladder]`).
- **Street verification:** checked against `mods/base/maps/region.json` (`ways`, 54 grid `roads`, and built `cells` with `roads != false`).
- **Best immediate wins (empty planned lots, existing street, High certainty):** `oxgate_truck_wash_painted`, `oxgate_library_painted`, `oxgate_newspaper_painted`, `oxgate_beepis_boiler_house_painted`, `oxgate_works_gate_painted` (glass works), `oxgate_glass_bottling_hall_painted`, `oxgate_heating_plant_painted`, `oxgate_fieldhouse_painted`, `oxgate_grandstand_painted`, `oxgate_coop_store_painted`, `oxgate_freight_house_painted`, `oxgate_arena_painted`, `oxgate_coke_site_painted`, `oxgate_river_warehouse_painted` — plus drop-in swaps for `oxgate_park_shelter_painted`, `oxgate_car_wash_painted`, `oxgate_corner_bar_painted`, `oxgate_flats_grocer_painted`, and `oxgate_laundromat_painted`.
