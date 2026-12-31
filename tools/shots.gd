extends Node
## Development tool: flies a camera round the city and saves pictures, so the look
## of the game can be checked without playing it. Start a normal (windowed) copy with
##     -- --host --shots
## Pictures go to .test/shots/. The game quits when the tour is done.
## Add a view by adding a line to VIEWS: name, where the camera is, what it looks at,
## and optionally "hour" (time of day) or "ui" ("spawn" or "rules" to open a menu).

const VIEWS := [
	{"name": "01_overview", "from": [0, 65, 75], "at": [0, 0, -5]},
	{"name": "02_street", "from": [-4, 1.7, 16], "at": [4, 2, -8]},
	{"name": "03_shop_inside", "from": [-20.5, 1.7, -11.5], "at": [-12, 1.4, 6]},
	{"name": "04_junction", "from": [38, 3, 38], "at": [70, 1, 70]},
	{"name": "05_road", "from": [50, 2.5, -40], "at": [50, 1, 60]},
	{"name": "06_terrace", "from": [66, 7, 46], "at": [100, 2, 0]},
	{"name": "07_diner_inside", "from": [105, 1.7, -2.5], "at": [98, 1.3, 8]},
	{"name": "08_park", "from": [100, 9, -54], "at": [100, 1, -100]},
	{"name": "09_police_station", "from": [-58, 9, 146], "at": [0, 2, 100]},
	{"name": "10_far_view", "from": [0, 14, 0], "at": [200, 0, 200]},
	{"name": "11_night_street", "from": [-4, 1.7, 16], "at": [4, 2, -8], "hour": 22.0},
	{"name": "12_dusk_overview", "from": [0, 55, 70], "at": [0, 0, 0], "hour": 17.4},
	{"name": "16_hill_street", "from": [150, 2.5, 40], "at": [150, 6, -200]},
	{"name": "17_shore", "from": [-672, 2.2, 10], "at": [-740, 1, 60]},
	{"name": "18_hilltop", "from": [150, 6, -262], "at": [60, 0, -100]},
	{"name": "20_shore_road", "from": [-650, 2.5, -120], "at": [-662, 0, 60]},
	{"name": "19_bank", "from": [60, 3, -62], "at": [110, 0, -110]},
	{"name": "13_player_view", "player": true},
	{"name": "14_spawn_menu", "player": true, "ui": "spawn"},
	{"name": "15_rules_panel", "player": true, "ui": "rules"},
]

## --nightshots: the town from dusk to dawn (Iteration 217, walaby: "Ive never seen the map at
## night"). Pictures go to .test/night/.
const NIGHT_VIEWS := [
	{"name": "n01_dusk_overview", "from": [0, 55, 70], "at": [0, 0, 0], "hour": 19.9},
	{"name": "n02_night_overview", "from": [0, 55, 70], "at": [0, 0, 0], "hour": 21.5},
	{"name": "n03_night_street", "from": [-4, 1.7, 16], "at": [4, 2, -8], "hour": 21.5},
	{"name": "n04_night_junction", "from": [38, 3, 38], "at": [70, 1, 70], "hour": 22.0, "settle": 4.0},
	{"name": "n05_night_road", "from": [50, 2.5, -40], "at": [50, 1, 60], "hour": 22.0, "settle": 4.0},
	{"name": "n06_night_terrace", "from": [66, 7, 46], "at": [100, 2, 0], "hour": 23.0},
	{"name": "n07_night_far", "from": [0, 14, 0], "at": [200, 0, 200], "hour": 22.0},
	{"name": "n08_night_sky", "from": [0, 2, 0], "at": [-60, 70, 100], "hour": 0.0},
	{"name": "n09_night_player", "player": true, "hour": 22.0},
	{"name": "n10_dawn_overview", "from": [0, 55, 70], "at": [0, 0, 0], "hour": 6.0},
]

## The wider island, one view per kind of district:  -- --host --districts
## Some of them only, by part of their names:           -- --host --districts=park,woods
const DISTRICTS := [
	{"name": "d01_towers", "from": [-548, 14, -252], "at": [-500, 24, -200]},
	{"name": "d02_downtown_street", "from": [-450, 2, -260], "at": [-450, 12, 100]},
	{"name": "d03_offices", "from": [-400, 26, -138], "at": [-400, 0, -205]},
	{"name": "d04_shops", "from": [-345, 11, -182], "at": [-292, 1, -206]},
	{"name": "d05_houses", "from": [152, 7, -352], "at": [215, 2, -415]},
	{"name": "d06_hill_street", "from": [350, 4, -455], "at": [350, -20, 0]},
	{"name": "d07_docks", "from": [-548, 12, 548], "at": [-500, 3, 500]},
	{"name": "d08_field", "from": [352, 4, 48], "at": [425, 1, 10]},
	{"name": "d09_woods", "from": [452, 3.5, 46], "at": [500, 3, 0]},
	{"name": "d10_coast_road", "from": [650, 3, -130], "at": [650, 0, 100]},
	{"name": "d11_country_road", "from": [550, 3, -330], "at": [550, 0, 0]},
	{"name": "d12_harbour_night", "from": [-260, 9, 560], "at": [-400, 2, 600], "hour": 21.5},
	{"name": "d13_mountain_from_town", "from": [0, 25, 60], "at": [450, 0, -450]},
	{"name": "d14_from_the_mountain", "from": [400, 3, -500], "at": [0, 0, 0]},
	{"name": "d15_street_up_the_bluff", "from": [-236, 2, 50], "at": [-450, 3, 50]},
	{"name": "d16_bay", "from": [480, 6, 380], "at": [600, -3, 480]},
	{"name": "d17_rolling_field", "from": [520, 2, 150], "at": [600, 0, 80]},
	{"name": "d18_houses_on_the_slope", "from": [150, 4, -450], "at": [300, 0, -500]},
	{"name": "d19_skyline_from_the_docks", "from": [-150, 4, 548], "at": [-450, 10, 0]},
	{"name": "d21_old_town_uphill", "from": [50, 2, 60], "at": [50, 2, -200]},
	{"name": "d22_old_town_from_above", "from": [150, 30, -230], "at": [-100, 0, 100]},
	{"name": "d23_across_the_island", "from": [-450, 40, -100], "at": [450, 30, -450]},
	{"name": "d24_junction_markings", "from": [50, 24, 66], "at": [50, 0, 50]},
	{"name": "d25_shop_fronts", "from": [-288, 2, -152], "at": [-312, 3, -167]},
	{"name": "d26_terrace_fronts", "from": [72, 2.2, -47], "at": [100, 3, -30]},
	{"name": "d27_tower_door", "from": [-450, 2, -70], "at": [-480, 6, -90]},
	{"name": "c01_town_hall", "from": [-42, 12, 128], "at": [-100, 6, 100]},
	{"name": "c02_town_hall_above", "from": [-40, 70, 100.5], "at": [-100, 0, 100]},
	{"name": "c03_police", "from": [-60, 9, 70], "at": [0, 4, 100]},
	{"name": "c04_police_above", "from": [-55, 70, 100.5], "at": [0, 0, 100]},
	{"name": "c05_hospital", "from": [-62, 14, 245], "at": [0, 8, 200]},
	{"name": "c06_hospital_above", "from": [-55, 75, 200.5], "at": [0, 0, 200]},
	{"name": "c07_fire_station", "from": [78, 9, 262], "at": [100, 4, 205]},
	{"name": "c08_fire_station_above", "from": [100.5, 75, 262], "at": [100, 0, 200]},
	{"name": "c09_civic_quarter", "from": [-150, 60, 260], "at": [20, 0, 130]},
	{"name": "c10_town_hall_door", "from": [-72, 1.7, 93], "at": [-92, 3, 100]},
	{"name": "c11_town_hall_inside", "from": [-93, 1.7, 100], "at": [-100, 1.2, 104]},
	{"name": "c12_police_door", "from": [-28, 1.7, 97], "at": [-13, 2, 91]},
	{"name": "c13_fire_bays", "from": [86, 1.7, 232], "at": [94, 3, 205]},
	{"name": "c14_fire_inside", "from": [94, 1.7, 197], "at": [86, 2, 186]},
	{"name": "c15_hospital_door", "from": [-32, 1.7, 201], "at": [-12, 2, 207]},
	{"name": "c16_school", "from": [228, 12, 238], "at": [200, 3, 300]},
	{"name": "c17_school_above", "from": [200.5, 75, 236], "at": [200, 0, 300]},
	{"name": "w01_northgate", "from": [-120, 60, -880], "at": [0, 0, -1100]},
	{"name": "w02_north_suburbs", "from": [300, 50, -680], "at": [320, 0, -900]},
	{"name": "w03_lake", "from": [-160, 40, -1720], "at": [100, 0, -1900]},
	{"name": "w04_village", "from": [420, 25, -1640], "at": [500, 0, -1800]},
	{"name": "w05_parkway", "from": [750, 30, -250], "at": [750, 0, -800]},
	{"name": "w06_east_side", "from": [780, 60, 120], "at": [1000, 0, -300]},
	{"name": "w07_airport_land", "from": [1250, 40, -40], "at": [1700, 0, -400]},
	{"name": "w08_port", "from": [1000, 50, 320], "at": [1300, 0, 620]},
	{"name": "w09_works", "from": [1180, 40, 80], "at": [1500, 0, 350]},
	{"name": "w10_tor", "from": [1500, 30, -1000], "at": [1800, 40, -1600]},
	{"name": "w11_north_coast", "from": [700, 80, -1500], "at": [1000, 0, -2200]},
	{"name": "w12_whole_from_south_west", "from": [-700, 420, 700], "at": [800, 0, -800]},
	{"name": "w13_from_the_mountain", "from": [450, 12, -450], "at": [1500, 0, -1500]},
	{"name": "w14_old_north_edge", "from": [200, 30, -480], "at": [200, 0, -800]},
	{"name": "w15_bay_east", "from": [640, 30, 340], "at": [820, 0, 520]},
	{"name": "w16_suburb_street", "from": [-250, 1.7, -850], "at": [-250, 2, -950]},
	{"name": "w17_whole_from_north_east", "from": [2300, 400, -2300], "at": [800, 0, -800]},
	{"name": "n01_bungalows", "from": [-425, 42, -1540], "at": [-500, 0, -1500]},
	{"name": "n02_estate", "from": [-575, 42, -1060], "at": [-500, 0, -1100]},
	{"name": "n03_retail", "from": [725, 42, -1160], "at": [800, 0, -1200]},
	{"name": "n04_works", "from": [825, 42, 340], "at": [900, 0, 300]},
	{"name": "n05_warehouses", "from": [975, 42, 460], "at": [900, 0, 500]},
	{"name": "n06_terminal", "from": [1040, 42, 675], "at": [1000, 0, 600]},
	{"name": "n07_farm", "from": [-640, 42, -875], "at": [-600, 0, -800]},
	{"name": "n08_village_green", "from": [460, 42, -1875], "at": [500, 0, -1800]},
	{"name": "n09_filling_station", "from": [-25, 42, -840], "at": [-100, 0, -800]},
	{"name": "n10_sports_ground", "from": [225, 42, -860], "at": [300, 0, -900]},
	{"name": "n11_retail_inside", "from": [804, 1.7, -1226], "at": [816, 1.2, -1180]},
	{"name": "n12_retail_front", "from": [766, 1.7, -1230], "at": [800, 3, -1197]},
	{"name": "n13_filling_station_forecourt", "from": [-64, 1.7, -766], "at": [-86, 2.5, -792]},
	{"name": "n14_village_green_ground", "from": [490, 1.7, -1835], "at": [522, 6, -1782]},
	{"name": "n15_bungalows_close", "from": [-463, 1.7, -1500], "at": [-520, 1.5, -1500]},
	{"name": "n16_terminal_quay", "from": [964, 1.7, 612], "at": [1020, 12, 626]},
	{"name": "n17_works_gate", "from": [862, 1.7, 302], "at": [905, 10, 310]},
	{"name": "n18_sports_pitch", "from": [273, 1.7, -930], "at": [322, 3, -890]},
	{"name": "n19_estate_ground", "from": [-534, 1.7, -1102], "at": [-488, 10, -1090]},
	{"name": "n20_farm_yard", "from": [-620, 1.7, -822], "at": [-622, 3, -788]},
	{"name": "s01_lane", "from": [-647, 2.2, -975], "at": [-644, 2.5, -880]},
	{"name": "s02_lane_from_above", "from": [-690, 35, -960], "at": [-610, 0, -900]},
	{"name": "s03_jetty", "from": [-690, 6, 62], "at": [-728, 0, 30]},
	{"name": "s04_shore_boats", "from": [-535, 6, 645], "at": [-575, 0, 668]},
	{"name": "s05_boat_close", "from": [-702, 1.6, -971], "at": [-710, 0.3, -978]},
	{"name": "g01_house_fronts", "from": [-25, 1.7, -358.5], "at": [10, 1, -362]},
	{"name": "g02_house_backs", "from": [-20, 14, -400], "at": [5, 0, -380]},
	{"name": "g03_houses_above", "from": [-45, 30, -340], "at": [0, 0, -390]},
	{"name": "g04_shop_fronts", "from": [341, 3, -40], "at": [334, 2, 20]},
	{"name": "g05_shop_backs", "from": [304, 3, -28], "at": [318, 1, 10]},
	{"name": "g06_bungalow_gardens", "from": [102, 9, -664], "at": [120, 0, -690]},
	{"name": "p01_trolley_bay", "from": [298, 2.2, 14], "at": [309, 1, 23]},
	{"name": "p02_shops_car_park", "from": [300, 9, -8], "at": [310, 0, 24]},
	{"name": "p03_paddock", "from": [1218, 4, -790], "at": [1231, 0.5, -768]},
	{"name": "p04_retail_trolleys", "from": [800, 5, -2], "at": [780, 0.5, -18]},
	{"name": "a01_airport_from_south_west", "from": [1150, 160, -150], "at": [1700, 0, -450]},
	{"name": "a02_airport_from_north", "from": [1700, 140, -860], "at": [1700, 0, -500]},
	{"name": "a03_terminal_front", "from": [1652, 1.7, -642], "at": [1700, 6, -600]},
	{"name": "a04_terminal_inside", "from": [1668, 1.7, -596], "at": [1730, 2, -592]},
	{"name": "a05_terminal_air_side", "from": [1676, 1.7, -556], "at": [1734, 12, -570]},
	{"name": "a06_hangars", "from": [1500, 1.7, -540], "at": [1480, 5, -590]},
	{"name": "a07_hangar_inside", "from": [1477, 1.7, -582], "at": [1470, 3, -612]},
	{"name": "a08_car_park", "from": [1600, 14, -652], "at": [1600, 0, -595]},
	{"name": "a09_apron", "from": [1630, 9, -545], "at": [1700, 0, -480]},
	{"name": "a10_runway_from_west_end", "from": [1256, 5, -400], "at": [1400, 0, -400]},
	{"name": "a11_runway_number_east", "from": [2232, 45, -400], "at": [2192, 0, -400]},
	{"name": "a12_runway_number_west", "from": [1268, 45, -400], "at": [1308, 0, -400]},
	{"name": "a13_runway_from_tower", "from": [1734, 28, -566], "at": [1400, 0, -400]},
	{"name": "a14_taxiway_link", "from": [2000, 7, -535], "at": [2000, 0, -420]},
	{"name": "a15_fence_corner", "from": [1238, 6, -238], "at": [1300, 0, -300]},
	{"name": "a16_airport_from_town", "from": [300, 140, -250], "at": [1700, 0, -450]},
	{"name": "a17_airport_road", "from": [1320, 1.7, -653], "at": [1500, 3, -640]},
	{"name": "a18_runway_on_the_ground", "from": [1500, 1.7, -400], "at": [1900, 1, -400]},
	{"name": "a19_fence_meets_outline", "from": [1292, 10, -548], "at": [1259, 1, -580]},
	{"name": "r01_shop_day", "from": [-20.5, 1.7, -11.5], "at": [-12, 1.4, 6]},
	{"name": "r02_shop_night", "from": [-20.5, 1.7, -11.5], "at": [-12, 1.4, 6], "hour": 22.0},
	{"name": "r03_diner_night", "from": [105, 1.7, -2.5], "at": [98, 1.3, 8], "hour": 22.0},
	{"name": "r04_town_hall_day", "from": [-93, 1.7, 100], "at": [-100, 1.2, 104]},
	{"name": "r05_town_hall_night", "from": [-93, 1.7, 100], "at": [-100, 1.2, 104], "hour": 22.0},
	{"name": "r06_retail_day", "from": [804, 1.7, -1226], "at": [816, 1.2, -1180]},
	{"name": "r07_retail_night", "from": [804, 1.7, -1226], "at": [816, 1.2, -1180], "hour": 22.0},
	{"name": "r08_terminal_day", "from": [1668, 1.7, -596], "at": [1730, 2, -592]},
	{"name": "r09_terminal_night", "from": [1668, 1.7, -596], "at": [1730, 2, -592], "hour": 22.0},
	{"name": "r10_hangar_day", "from": [1477, 1.7, -582], "at": [1470, 3, -612]},
	{"name": "r11_hangar_night", "from": [1477, 1.7, -582], "at": [1470, 3, -612], "hour": 22.0},
	{"name": "r12_shop_from_street_night", "from": [-34, 1.7, 22], "at": [-12, 2, 0], "hour": 22.0},
	{"name": "r13_terminal_from_road_night", "from": [1652, 1.7, -642], "at": [1700, 6, -600], "hour": 22.0},
	{"name": "r14_fire_station_night", "from": [94, 1.7, 197], "at": [86, 2, 186], "hour": 22.0},
	{"name": "i01_police_cells", "from": [-11.6, 1.7, 88.5], "at": [-5, 1.2, 86]},
	{"name": "i02_hospital_rooms", "from": [-8.5, 1.7, 203], "at": [2, 1.2, 208]},
	{"name": "i03_fire_station_back", "from": [94, 1.7, 197], "at": [88, 1.6, 186]},
	{"name": "i04_terminal_end_rooms", "from": [1712, 1.7, -596], "at": [1735, 1.6, -601]},
	{"name": "i05_retail_stock_room", "from": [824, 1.7, -1218], "at": [828.5, 1.2, -1221]},
	{"name": "i06_hangar_store", "from": [1475, 1.7, -596], "at": [1463, 1.5, -611]},
	{"name": "i07_police_inside_cell", "from": [-4.6, 1.7, 86.3], "at": [-7.5, 1.2, 84.2]},
	{"name": "i08_terminal_office", "from": [1664.5, 1.7, -606], "at": [1663, 1.2, -598]},
	{"name": "f01_police_office", "from": [-12.0, 1.7, 97.5], "at": [-5.0, 1, 93]},
	{"name": "f02_police_cell", "from": [-6.6, 1.7, 86.2], "at": [-4.8, 0.5, 84.4]},
	{"name": "f03_fire_mess", "from": [91, 1.7, 185.4], "at": [82, 0.8, 182.5]},
	{"name": "f04_fire_kit_room", "from": [109.5, 1.7, 185.4], "at": [97, 1.0, 181.5]},
	{"name": "f05_hospital_treatment", "from": [1.2, 1.7, 203.8], "at": [5, 0.8, 199]},
	{"name": "f06_hospital_waiting", "from": [-9.5, 1.7, 217.5], "at": [-1.5, 0.8, 208]},
	{"name": "f07_diner", "from": [-6.5, 1.7, -100], "at": [4, 0.7, -98]},
	{"name": "f08_cafe", "from": [280.5, 1.7, 11], "at": [272.5, 0.6, 4]},
	{"name": "f09_terminal_seats", "from": [1690, 1.9, -594], "at": [1676, 0.6, -588]},
	{"name": "f10_terminal_office", "from": [1666.8, 1.7, -603], "at": [1663.5, 0.8, -608.5]},
	{"name": "f11_hangar_bench", "from": [1385, 1.7, -606], "at": [1393, 0.8, -614]},
	{"name": "f12_town_hall", "from": [-93.0, 1.7, 100], "at": [-99.5, 0.9, 106]},
	{"name": "f13_school", "from": [189.5, 1.7, 306.0], "at": [196, 1, 311.5]},
	{"name": "f14_depot_office", "from": [-122, 1.7, 15], "at": [-128, 0.8, 8.5]},
	{"name": "f15_grocer", "from": [319.5, 1.7, -10.5], "at": [330.5, 1, -3]},
	{"name": "f16_bar", "from": [482, 1.7, -1784.5], "at": [475, 0.8, -1780.5]},
	# Aircraft (iteration 70): parked at the hangars. (Pictures of one flying: tools/flight.gd in a window.)
	{"name": "v01_plane_on_the_concrete", "from": [1542, 1.7, -560], "at": [1533, 1.2, -569]},
	{"name": "v02_plane_side", "from": [1533, 1.5, -557], "at": [1533, 1.2, -569]},
	{"name": "v03_plane_in_hangar", "from": [1484, 1.7, -581], "at": [1477, 1.3, -594]},
	{"name": "v04_hangars_and_aircraft", "from": [1500, 9, -540], "at": [1505, 1, -590]},
	{"name": "v05_plane_at_night", "from": [1542, 1.7, -560], "at": [1533, 1.2, -569], "hour": 22.0},
	{"name": "d28_park", "from": [58, 5, -146], "at": [100, 3, -100]},
	{"name": "d29_in_the_woods", "from": [472, 2, 34], "at": [505, 5, -5]},
	{"name": "d30_lamp_post", "from": [35, 2.4, -9], "at": [43, 4.6, 0.5]},
	{"name": "d31_lamps_at_night", "from": [47, 2.2, 30], "at": [44, 4, 0], "hour": 21.5},
	{"name": "d32_park_lantern_night", "from": [110, 2, -90], "at": [97, 3, -103], "hour": 21.5},
	{"name": "d33_windbreak", "from": [372, 3, -22], "at": [420, 5, -38]},
	{"name": "d20_mountain_road", "from": [350, 3, -340], "at": [350, 2, -600]},
	{"name": "d34_brick_close", "from": [86, 2, -44], "at": [97, 3, -31]},
	{"name": "d35_containers", "from": [-492, 2.5, 504], "at": [-505, 2, 516]},
	{"name": "d36_shed", "from": [-497, 2.5, 503], "at": [-514, 5, 482]},
	{"name": "d37_barn", "from": [406, 2.5, 18], "at": [426, 3, 26]},
	{"name": "d38_office_wall", "from": [-288, 3, -372], "at": [-300, 7, -390]},
	{"name": "d39_towers_night", "from": [-452, 12, -52], "at": [-500, 30, -100], "hour": 21.5},
	# The ways of region.json as the game draws them (Windows 37):  -- --host --districts=roads_ --map=base:region
	{"name": "roads_01_circle", "from": [-170, 45, -370], "at": [-250, 0, -450], "settle": 5.0},
	{"name": "roads_02_axis_into_circle", "from": [-250, 2.5, -585], "at": [-253, 1, -470]},
	{"name": "roads_03_six_arm_corner", "from": [-122, 20, -522], "at": [-150, 0, -550]},
	{"name": "roads_04_avenue", "from": [-178, 1.8, -518], "at": [-50, 2, -650]},
	{"name": "roads_05_motorway", "from": [445, 7, -1000], "at": [418, 0, -700], "settle": 4.0},
	{"name": "roads_06_ramp", "from": [262, 3, -763], "at": [330, 0, -722]},
	{"name": "roads_07_bridge_deck", "from": [300, 14, -444], "at": [420, 13, -450]},
	{"name": "roads_08_bridge_side", "from": [380, 3, -395], "at": [400, 10, -450]},
	{"name": "roads_09_country", "from": [-788, 2.5, -1012], "at": [-868, 0, -1152], "settle": 4.0},
	{"name": "roads_10_country_deck", "from": [-1735, 9, -2712], "at": [-1774, 6, -2781], "settle": 5.0},
	{"name": "roads_11_ring_deck", "from": [560, 16, 3330], "at": [430, 11, 3375], "settle": 5.0},
	{"name": "roads_14_greens_from_above", "from": [-120, 70, -330], "at": [-250, 0, -450], "settle": 6.0},
	{"name": "roads_15_monument", "from": [-215, 2.0, -420], "at": [-250, 8, -450], "settle": 5.0},
	{"name": "roads_16_avenue_square", "from": [-395, 12, -575], "at": [-460, 2, -640], "settle": 5.0},
	{"name": "roads_17_avenue_trees_walk", "from": [-340, 1.7, -545], "at": [-450, 3, -655], "settle": 5.0},
	# Bridges by the bridge rule (DEVLOG, iteration 135, Part 3):  -- --host --districts=bridges_ --map=base:region
	{"name": "bridges_01_mill_from_bank", "from": [-6422, 1.8, -6895], "at": [-6560, 7.7, -6803], "settle": 5.0},
	{"name": "bridges_02_mill_from_under", "from": [-6504, 3.2, -6814], "at": [-6601, 4.7, -6791], "settle": 5.0},
	{"name": "bridges_03_mill_from_car", "from": [-6420, 3.4, -6833.5], "at": [-6560, 9.7, -6801], "settle": 5.0},
	{"name": "bridges_04_mill_abutment", "from": [-6380, 1.8, -6870], "at": [-6430, 1.6, -6830], "settle": 5.0},
	{"name": "bridges_05_ring_from_bank", "from": [-747, 1.8, 3261], "at": [-900, 7.3, 3290], "settle": 5.0},
	{"name": "bridges_06_ring_from_under", "from": [-850, 2.0, 3300], "at": [-990, 4.1, 3262], "settle": 5.0},
	{"name": "bridges_07_west_from_bank", "from": [-770, 1.8, -395], "at": [-950, 2.5, -450], "settle": 5.0},
	{"name": "bridges_08_west_from_car", "from": [-790, 3.7, -451.5], "at": [-950, 4.0, -451.5], "settle": 5.0},
	{"name": "bridges_09_west_canal_side", "from": [-860, 9.0, -385], "at": [-860, 2.0, -450], "settle": 5.0},
	{"name": "bridges_10_west_between", "from": [-940, 1.8, -400], "at": [-900, 3.0, -450], "settle": 5.0},
	# The junction rule's map half (J7; DEVLOG, iteration 135, Part 2): the kinds of junction and the circle:  -- --host --districts=junc_ --map=base:region
	{"name": "junc_01_circle_above", "from": [-160, 60, -360], "at": [-250, 0, -450], "settle": 5.0},
	{"name": "junc_02_circle_driver", "from": [-128, 1.4, -452], "at": [-200, 1, -452], "settle": 5.0},
	{"name": "junc_03_six_arm_above", "from": [-115, 32, -515], "at": [-150, 0, -550], "settle": 5.0},
	{"name": "junc_04_six_arm_driver", "from": [-112, 1.4, -592], "at": [-150, 1, -550], "settle": 5.0},
	{"name": "junc_05_slip_above", "from": [520, 40, 7995], "at": [575, 0, 7945], "settle": 5.0},
	{"name": "junc_06_slip_driver", "from": [536, 1.4, 7952], "at": [620, 1, 7946], "settle": 5.0},
	{"name": "junc_07_country_meeting_above", "from": [7895, 40, -4795], "at": [7950, 0, -4850], "settle": 5.0},
	{"name": "junc_08_lake_link_from_street_end", "from": [7600, 35, -5200], "at": [7665, 0, -5235], "settle": 5.0},
	{"name": "junc_09_mill_centre_above", "from": [-6195, 45, -6820], "at": [-6250, 0, -6900], "settle": 5.0},
	# The city QC in pictures (queue item 15, Windows 48): each of the five bridges from the bank, from under it and from a car on it,
	# and the four kinds of junction and the circle from above and from a driver's seat.  -- --host --districts=qc_ --map=base:region
	# "abs_from" / "abs_at": that height is above sea level, not above the ground (a deck's height, or an eye over the water).
	# The east-west motorway's true cut east of the interchange (item 48), and the place where the
	# Ditch Line's College Hill will stand in it, beside its north wall.  -- --host --districts=qc_m48 --map=base:region
	# The Wend ferry's landings (item 242).  -- --host --districts=qc_ferry --map=base:region
	{"name": "qc_ferry_yards_platform", "from": [-780, 4.8, -244], "at": [-850, 2.6, -268], "abs_from": true, "abs_at": true, "settle": 6.0},
	{"name": "qc_ferry_yards_water", "from": [-975, 5.0, -235], "at": [-870, 2.8, -266], "abs_from": true, "abs_at": true, "settle": 6.0},
	{"name": "qc_ferry_meet", "from": [-820, 6.0, 975], "at": [-905, 2.6, 1000], "abs_from": true, "abs_at": true, "settle": 6.0},
	{"name": "qc_ferry_coldacre", "from": [-2285, 6.0, -2535], "at": [-2200, 2.6, -2560], "abs_from": true, "abs_at": true, "settle": 6.0},
	{"name": "qc_m48_cut_above","from": [990, 48, 40], "at": [1200, 2.0, 120], "abs_from": true, "abs_at": true, "settle": 5.0},
	{"name": "qc_m48_cut_driver", "from": [930, 3.8, 142.5], "at": [1300, 3.6, 121], "abs_from": true, "abs_at": true, "settle": 5.0},
	{"name": "qc_m48_college_hill", "from": [1130, 3.8, 121], "at": [1230, 5.0, 104], "abs_from": true, "abs_at": true, "settle": 5.0},
	{"name": "qc_b1_east_bank","from": [362, 1.8, -392], "at": [414, 13.0, -450], "abs_at": true, "settle": 5.0},
	{"name": "qc_b1_east_under", "from": [407, 1.4, -510], "at": [414, 4.0, -400], "settle": 5.0},
	{"name": "qc_b1_east_car", "from": [295, 9.9, -448.25], "at": [414, 16.0, -448.25], "abs_from": true, "abs_at": true, "settle": 5.0},
	{"name": "qc_b2_south_bank", "from": [-196, 1.8, 140], "at": [-250, 8.0, 200], "abs_at": true, "settle": 5.0},
	{"name": "qc_b2_south_under", "from": [-312, 1.4, 201], "at": [-200, 4.0, 195], "settle": 5.0},
	{"name": "qc_b2_south_car", "from": [-251.75, 8.6, 85], "at": [-251.75, 9.6, 200], "abs_from": true, "abs_at": true, "settle": 5.0},
	{"name": "qc_b3_mill_bank", "from": [-6566, 1.8, -6706], "at": [-6570, 3.5, -6798], "abs_at": true, "settle": 5.0},
	{"name": "qc_b3_mill_bank_far", "from": [-6479, 1.8, -6816], "at": [-6570, 3.5, -6798], "abs_at": true, "settle": 5.0},
	{"name": "qc_b3_mill_under", "from": [-6540, 1.2, -6835], "at": [-6600, 3.0, -6785], "abs_from": true, "abs_at": true, "settle": 5.0},
	{"name": "qc_b3_mill_car", "from": [-6420, 4.6, -6834.5], "at": [-6560, 6.1, -6801], "abs_from": true, "abs_at": true, "settle": 5.0},
	{"name": "qc_b4_west_bank", "from": [-1121, 1.8, -370], "at": [-1076, 3.5, -450], "abs_at": true, "settle": 5.0},
	{"name": "qc_b4_west_bank_far", "from": [-989, 1.8, -419], "at": [-1076, 3.5, -450], "abs_at": true, "settle": 5.0},
	{"name": "qc_b4_west_under", "from": [-1060, 1.2, -415], "at": [-1092, 3.0, -456], "abs_from": true, "abs_at": true, "settle": 5.0},
	{"name": "qc_b4_west_car", "from": [-790, 4.5, -451.75], "at": [-1076, 6.1, -451.75], "abs_from": true, "abs_at": true, "settle": 5.0},
	{"name": "qc_b5_north_west_bank", "from": [-1280, 1.8, -767], "at": [-1241, 3.5, -850], "abs_at": true, "settle": 5.0},
	{"name": "qc_b5_north_west_bank_far", "from": [-1153, 1.8, -824], "at": [-1241, 3.5, -850], "abs_at": true, "settle": 5.0},
	{"name": "qc_b5_north_west_under", "from": [-1225, 1.2, -815], "at": [-1257, 3.0, -856], "abs_from": true, "abs_at": true, "settle": 5.0},
	{"name": "qc_b5_north_west_car", "from": [-800, 4.5, -851.75], "at": [-1241, 6.1, -851.75], "abs_from": true, "abs_at": true, "settle": 5.0},
	{"name": "qc_x1_north_west_deck_side", "from": [-1110, 1.2, -822], "at": [-1300, 3.2, -847], "abs_from": true, "abs_at": true, "settle": 5.0},
	{"name": "qc_x2_south_deck_end", "from": [-247, 10.0, 300], "at": [-251, 7.0, 322], "abs_from": true, "abs_at": true, "settle": 5.0},
	{"name": "qc_j1_circle_above", "from": [-160, 60, -360], "at": [-250, 0, -450], "settle": 5.0},
	{"name": "qc_j1_circle_driver", "from": [-128, 1.4, -452], "at": [-200, 1, -452], "settle": 5.0},
	{"name": "qc_j2_six_arm_above", "from": [-115, 32, -515], "at": [-150, 0, -550], "settle": 5.0},
	{"name": "qc_j2_six_arm_driver", "from": [-112, 1.4, -592], "at": [-150, 1, -550], "settle": 5.0},
	{"name": "qc_j3_slip_above", "from": [100, 40, 140], "at": [49, 0, 182], "settle": 5.0},
	{"name": "qc_j3_slip_driver", "from": [-30, 1.4, 186], "at": [49, 1, 182], "settle": 5.0},
	{"name": "qc_j4_ramp_end_above", "from": [-200, 40, 410], "at": [-250, 0, 360], "settle": 5.0},
	{"name": "qc_j4_ramp_end_driver", "from": [-251.75, 8.7, 300], "at": [-251.75, 1, 380], "abs_from": true, "settle": 5.0},
	{"name": "qc_j5_country_cross_above", "from": [-6400, 40, -100], "at": [-6450, 0, -50], "settle": 5.0},
	{"name": "qc_j5_country_cross_driver", "from": [-6530, 1.4, -48.25], "at": [-6450, 1, -48.25], "settle": 5.0},
	# The kerb and junction QC walk (PC item 38, Windows 81): each kerbed avenue end and bridge end of the city, the four
	# towns' crossings and five country meetings, from above, a driver's seat and (kerbed) a walker's pavement.  -- --host --districts=qc_k --map=base:region
	{"name": "qc_k1_ne_avenue_end_above", "from": [216, 32, -942], "at": [250, 0, -950], "settle": 6.0},
	{"name": "qc_k1_ne_avenue_end_driver", "from": [219.9, 1.4, -916.4], "at": [250, 1, -950], "settle": 6.0},
	{"name": "qc_k1_ne_avenue_end_walker", "from": [226.7, 1.7, -942.2], "at": [246, 0.5, -962], "settle": 6.0},
	{"name": "qc_k2_se_avenue_end_above", "from": [242, 32, 16], "at": [250, 0, 50], "settle": 6.0},
	{"name": "qc_k2_se_avenue_end_driver", "from": [216.4, 1.4, 19.9], "at": [250, 1, 50], "settle": 6.0},
	{"name": "qc_k2_se_avenue_end_walker", "from": [242.2, 1.7, 26.7], "at": [262, 0.5, 46], "settle": 6.0},
	{"name": "qc_k3_sw_avenue_end_above", "from": [-716, 32, 42], "at": [-750, 0, 50], "settle": 6.0},
	{"name": "qc_k3_sw_avenue_end_driver", "from": [-719.9, 1.4, 16.4], "at": [-750, 1, 50], "settle": 6.0},
	{"name": "qc_k3_sw_avenue_end_walker", "from": [-726.7, 1.7, 42.2], "at": [-746, 0.5, 62], "settle": 6.0},
	{"name": "qc_k4_nw_avenue_old_highway_above", "from": [-742, 32, -916], "at": [-750, 0, -950], "settle": 6.0},
	{"name": "qc_k4_nw_avenue_old_highway_driver", "from": [-716.4, 1.4, -919.9], "at": [-750, 1, -950], "settle": 6.0},
	{"name": "qc_k4_nw_avenue_old_highway_walker", "from": [-742.2, 1.7, -926.7], "at": [-762, 0.5, -946], "settle": 6.0},
	{"name": "qc_k5_axis_north_end_above", "from": [-272, 32, -523], "at": [-250, 0, -550], "settle": 6.0},
	{"name": "qc_k5_axis_north_end_driver", "from": [-253.5, 1.4, -505.1], "at": [-250, 1, -550], "settle": 6.0},
	{"name": "qc_k5_axis_north_end_walker", "from": [-263.8, 1.7, -529.6], "at": [-260, 0.5, -557], "settle": 6.0},
	{"name": "qc_k6_axis_east_end_above", "from": [-180, 32, -468], "at": [-150, 0, -450], "settle": 6.0},
	{"name": "qc_k6_axis_east_end_driver", "from": [-195.0, 1.4, -447.5], "at": [-150, 1, -450], "settle": 6.0},
	{"name": "qc_k6_axis_east_end_walker", "from": [-172.0, 1.7, -461.0], "at": [-144, 0.5, -461], "settle": 6.0},
	{"name": "qc_k7_west_bridge_city_end_above", "from": [-780, 32, -468], "at": [-750, 0, -450], "settle": 6.0},
	{"name": "qc_k7_west_bridge_city_end_driver", "from": [-795.0, 1.4, -447.5], "at": [-750, 1, -450], "settle": 6.0},
	{"name": "qc_k7_west_bridge_city_end_walker", "from": [-772.0, 1.7, -461.0], "at": [-744, 0.5, -461], "settle": 6.0},
	{"name": "qc_k8_west_bridge_far_end_above", "from": [-1320, 32, -432], "at": [-1350, 0, -450], "settle": 6.0},
	{"name": "qc_k8_west_bridge_far_end_driver", "from": [-1305.0, 1.4, -452.5], "at": [-1350, 1, -450], "settle": 6.0},
	{"name": "qc_k8_west_bridge_far_end_walker", "from": [-1328.0, 1.7, -439.0], "at": [-1356, 0.5, -439], "settle": 6.0},
	{"name": "qc_k9_nw_bridge_far_end_above", "from": [-1420, 32, -832], "at": [-1450, 0, -850], "settle": 6.0},
	{"name": "qc_k9_nw_bridge_far_end_driver", "from": [-1405.0, 1.4, -852.5], "at": [-1450, 1, -850], "settle": 6.0},
	{"name": "qc_k9_nw_bridge_far_end_walker", "from": [-1428.0, 1.7, -839.0], "at": [-1456, 0.5, -839], "settle": 6.0},
	{"name": "qc_k10_east_bridge_ramps_above", "from": [600, 32, -432], "at": [570, 0, -450], "settle": 6.0},
	{"name": "qc_k10_east_bridge_ramps_driver", "from": [615.0, 1.4, -452.5], "at": [570, 1, -450], "settle": 6.0},
	{"name": "qc_k10_east_bridge_ramps_walker", "from": [592.0, 1.7, -439.0], "at": [564, 0.5, -439], "settle": 6.0},
	{"name": "qc_k11_east_bridge_end_above", "from": [620, 32, -468], "at": [650, 0, -450], "settle": 6.0},
	{"name": "qc_k11_east_bridge_end_driver", "from": [605.0, 1.4, -447.5], "at": [650, 1, -450], "settle": 6.0},
	{"name": "qc_k11_east_bridge_end_walker", "from": [628.0, 1.7, -461.0], "at": [656, 0.5, -461], "settle": 6.0},
	{"name": "qc_k12_south_bridge_ramps_above", "from": [-268, 32, 390], "at": [-250, 0, 360], "settle": 6.0},
	{"name": "qc_k12_south_bridge_ramps_driver", "from": [-247.5, 1.4, 405.0], "at": [-250, 1, 360], "settle": 6.0},
	{"name": "qc_k12_south_bridge_ramps_walker", "from": [-261.0, 1.7, 382.0], "at": [-261, 0.5, 354], "settle": 6.0},
	{"name": "qc_k13_south_bridge_end_above", "from": [-232, 32, 420], "at": [-250, 0, 450], "settle": 6.0},
	{"name": "qc_k13_south_bridge_end_driver", "from": [-252.5, 1.4, 405.0], "at": [-250, 1, 450], "settle": 6.0},
	{"name": "qc_k13_south_bridge_end_walker", "from": [-239.0, 1.7, 428.0], "at": [-239, 0.5, 456], "settle": 6.0},
	{"name": "qc_k14_crescent_north_end_above", "from": [1084, 32, -960], "at": [1050, 0, -950], "settle": 6.0},
	{"name": "qc_k14_crescent_north_end_driver", "from": [1078.7, 1.4, -984.7], "at": [1050, 1, -950], "settle": 6.0},
	{"name": "qc_k14_crescent_north_end_walker", "from": [1073.0, 1.7, -958.7], "at": [1054, 0.5, -938], "settle": 6.0},
	{"name": "qc_k15_crescent_south_end_above", "from": [1057, 32, -3016], "at": [1050, 0, -3050], "settle": 6.0},
	{"name": "qc_k15_crescent_south_end_driver", "from": [1082.4, 1.4, -3018.6], "at": [1050, 1, -3050], "settle": 6.0},
	{"name": "qc_k15_crescent_south_end_walker", "from": [1056.9, 1.7, -3026.4], "at": [1038, 0.5, -3047], "settle": 6.0},
	{"name": "qc_k16_mill_town_centre_above", "from": [-6220, 32, -6832], "at": [-6250, 0, -6850], "settle": 6.0},
	{"name": "qc_k16_mill_town_centre_driver", "from": [-6205.0, 1.4, -6852.5], "at": [-6250, 1, -6850], "settle": 6.0},
	{"name": "qc_k17_lake_town_centre_above", "from": [7880, 32, -5232], "at": [7850, 0, -5250], "settle": 6.0},
	{"name": "qc_k17_lake_town_centre_driver", "from": [7895.0, 1.4, -5252.5], "at": [7850, 1, -5250], "settle": 6.0},
	{"name": "qc_k18_quarry_town_centre_above", "from": [7180, 32, 5468], "at": [7150, 0, 5450], "settle": 6.0},
	{"name": "qc_k18_quarry_town_centre_driver", "from": [7195.0, 1.4, 5447.5], "at": [7150, 1, 5450], "settle": 6.0},
	{"name": "qc_k19_farm_town_centre_above", "from": [-6820, 32, 6768], "at": [-6850, 0, 6750], "settle": 6.0},
	{"name": "qc_k19_farm_town_centre_driver", "from": [-6805.0, 1.4, 6747.5], "at": [-6850, 1, 6750], "settle": 6.0},
	{"name": "qc_k20_country_cross_above", "from": [-8020, 32, -1632], "at": [-8050, 0, -1650], "settle": 6.0},
	{"name": "qc_k20_country_cross_driver", "from": [-8005.0, 1.4, -1652.5], "at": [-8050, 1, -1650], "settle": 6.0},
	{"name": "qc_k21_country_mill_link_above", "from": [-6462, 32, -8017], "at": [-6450, 0, -8050], "settle": 6.0},
	{"name": "qc_k21_country_mill_link_driver", "from": [-6439.5, 1.4, -8006.2], "at": [-6450, 1, -8050], "settle": 6.0},
	{"name": "qc_k22_country_ramp_above", "from": [-8068, 32, 304], "at": [-8050, 0, 274], "settle": 6.0},
	{"name": "qc_k22_country_ramp_driver", "from": [-8047.5, 1.4, 319.0], "at": [-8050, 1, 274], "settle": 6.0},
	{"name": "qc_k23_old_highway_cross_above", "from": [-3074, 32, -4885], "at": [-3070, 0, -4850], "settle": 6.0},
	{"name": "qc_k23_old_highway_cross_driver", "from": [-3099.2, 1.4, -4884.3], "at": [-3070, 1, -4850], "settle": 6.0},
	{"name": "qc_k24_old_highway_ring_ramp_above", "from": [-1959, 32, -3141], "at": [-1960, 0, -3106], "settle": 6.0},
	{"name": "qc_k24_old_highway_ring_ramp_driver", "from": [-1984.7, 1.4, -3143.7], "at": [-1960, 1, -3106], "settle": 6.0},
	# The ring of 1968 in the game (item 244, Windows 184): its junctions, the cut, the levee by the college, the Sedge
	# bridge, the south half junction and the trestle, from above and from a driver's seat.  -- --host --districts=qc_ring --map=base:region
	{"name": "qc_ring1_north_arc_old_highway_above", "from": [-1805, 160, -2664], "at": [-1812, 0, -2915], "settle": 6.0},
	{"name": "qc_ring1_north_arc_old_highway_driver", "from": [-1922.7, 1.4, -2840.8], "at": [-1739.5, 1.0, -2949.9], "settle": 6.0},
	{"name": "qc_ring2_north_south_north_above", "from": [351, 160, -3164], "at": [500, 0, -3365], "settle": 6.0},
	{"name": "qc_ring2_north_south_north_driver", "from": [409.7, 14.9, -3370.8], "at": [578.2, 16.9, -3348.4], "abs_from": true, "abs_at": true, "settle": 6.0},
	{"name": "qc_ring3_lake_road_above", "from": [2106, 160, -2240], "at": [2344, 0, -2162], "settle": 6.0},
	{"name": "qc_ring3_lake_road_driver", "from": [2322.2, 18.1, -2249.5], "at": [2353.2, 19.9, -2082.3], "abs_from": true, "abs_at": true, "settle": 6.0},
	{"name": "qc_ring4_the_cut_above", "from": [2328, 160, -1278], "at": [2563, 0, -1191], "settle": 6.0},
	{"name": "qc_ring4_the_cut_driver", "from": [2543.3, 3.8, -1284.9], "at": [2568.1, 3.0, -1110.7], "abs_from": true, "abs_at": true, "settle": 6.0},
	{"name": "qc_ring5_college_levee_above", "from": [2338, 160, -742], "at": [2478, 0, -534], "settle": 6.0},
	{"name": "qc_ring5_college_levee_driver", "from": [2526.7, 1.4, -687.3], "at": [2436.6, 1.0, -466.1], "settle": 6.0},
	{"name": "qc_ring6_east_west_junction_above", "from": [1799, 160, -107], "at": [1966, 0, 80], "settle": 6.0},
	{"name": "qc_ring6_east_west_junction_driver", "from": [1996.3, 10.1, -3.9], "at": [1933.2, 10.4, 153.6], "abs_from": true, "abs_at": true, "settle": 6.0},
	{"name": "qc_ring7_sedge_bridge_above", "from": [1742, 160, 509], "at": [1987, 0, 564], "settle": 6.0},
	{"name": "qc_ring7_sedge_bridge_driver", "from": [1962.1, 6.2, 499.2], "at": [2003.0, 5.8, 642.3], "abs_from": true, "abs_at": true, "settle": 6.0},
	{"name": "qc_ring8_quarry_road_above", "from": [1776, 160, 1009], "at": [1842, 0, 1250], "settle": 6.0},
	{"name": "qc_ring8_quarry_road_driver", "from": [1898.9, 12.9, 1180.1], "at": [1780.2, 14.8, 1301.4], "abs_from": true, "abs_at": true, "settle": 6.0},
	{"name": "qc_ring9_south_levee_above", "from": [973, 160, 1467], "at": [867, 0, 1694], "settle": 6.0},
	{"name": "qc_ring9_south_levee_driver", "from": [1017.3, 1.4, 1674.2], "at": [786.4, 1.0, 1692.8], "settle": 6.0},
	{"name": "qc_ring10_north_south_south_above", "from": [489, 160, 1475], "at": [365, 0, 1693], "settle": 6.0},
	{"name": "qc_ring10_north_south_south_driver", "from": [455.2, 9.6, 1688.7], "at": [285.2, 9.8, 1686.1], "abs_from": true, "abs_at": true, "settle": 6.0},
	{"name": "qc_ring11_the_trestle_above", "from": [-1052, 160, 986], "at": [-1249, 0, 1142], "settle": 6.0},
	{"name": "qc_ring11_the_trestle_driver", "from": [-1164.6, 19.0, 1171.1], "at": [-1320.2, 18.6, 1105.0], "abs_from": true, "abs_at": true, "settle": 6.0},
	{"name": "qc_ring12_east_west_west_above", "from": [-2225, 160, 293], "at": [-2475, 0, 306], "settle": 6.0},
	{"name": "qc_ring12_east_west_west_driver", "from": [-2417.3, 14.5, 375.2], "at": [-2512.0, 15.7, 234.3], "abs_from": true, "abs_at": true, "settle": 6.0},
	{"name": "roads_12_avenue_night", "from": [-178, 1.8, -518], "at": [-50, 2, -650], "hour": 22.0},
	{"name": "roads_13_motorway_night", "from": [445, 7, -1000], "at": [418, 0, -700], "hour": 22.0, "settle": 4.0},
]

var main: Node
var cam: Camera3D
var reach_secs := 0.0      # --reach=N (item 391)


func run(m: Node, views: Array = VIEWS, folder: String = "shots") -> void:
	main = m
	for arg in OS.get_cmdline_user_args():      # --views=<file>: a JSON list of views like VIEWS, in place of them (any map, any place)
		if arg.begins_with("--reach="):      # (item 391) wait up to N s for the camera's squares to be built; never built, the view says SHOT UNREACHED and saves nothing
			reach_secs = float(arg.get_slice("=", 1))
		if arg.begins_with("--views=") and views == VIEWS:
			var read = JSON.parse_string(FileAccess.get_file_as_string(arg.get_slice("=", 1)))
			if read is Array:
				views = read
	get_window().size = Vector2i(1280, 720)
	for arg in OS.get_cmdline_user_args():      # --shots-size=1920x1080: the pictures' size, where a look is judged at 1080p (Windows 723)
		if arg.begins_with("--shots-size=") and arg.get_slice("=", 1).split("x").size() == 2:
			get_window().size = Vector2i(int(arg.get_slice("=", 1).get_slice("x", 0)), int(arg.get_slice("=", 1).get_slice("x", 1)))
	var dir := _out_dir(folder)
	cam = Camera3D.new()
	cam.far = 2500.0
	main.add_child(cam)
	await _wait(1.0)
	var me: Node3D = main.local_player()
	var home: Vector3 = me.position

	for view in views:
		Rules.set_value("base:time_of_day", float(view.get("hour", 13.0)))
		var view_rules: Dictionary = view.get("rules", {}) if view.get("rules") is Dictionary else {}
		for r: String in view_rules:      # (item 386) rules set for the view, e.g. base:weather_hold 2 for overcast
			Rules.set_value(r, view_rules[r])
		for t in view.get("things", []):      # (item 336) things stood for the view: {"id", "at" (absolute), "yaw" in degrees}
			var put: Vector3 = _v3(t["at"])
			if t.get("on_ground", false):      # (item 378) "at"'s height is above the ground there, not absolute
				put = main.ground(put)
			main.spawn_entity({"id": str(t["id"]), "xform": Transform3D(Basis(Vector3.UP, deg_to_rad(float(t.get("yaw", 0.0)))), put), "transient": true})
		main.spawn_menu.visible = view.get("ui", "") == "spawn"
		main.rules_panel.visible = view.get("ui", "") == "rules"
		if view.get("player", false):
			cam.current = false
			me.visible = true
			me.position = main.ground(Vector3(home.x, 0.2, home.z))
			me.velocity = Vector3.ZERO
			me.rotation.y = 0.0
			me.pitch = -0.2
			me.pivot.rotation.x = -0.2
			var own: Camera3D = me.find_children("*", "Camera3D", true, false)[0]
			own.current = true
		else:
			var from: Vector3 = _v3(view["from"]) if view.get("abs_from", false) else main.ground(_v3(view["from"]))      # heights in the list are above the ground, unless "abs_from"
			# Blocks load around players, not cameras, so the player comes along (hidden).
			me.visible = false
			me.position = main.ground(Vector3(from.x, 1.0, from.z))
			me.velocity = Vector3.ZERO
			var at: Vector3 = _v3(view["at"]) if view.get("abs_at", false) else main.ground(_v3(view["at"]))
			cam.look_at_from_position(from, at, Vector3.UP)
			cam.current = true
		main.city.refresh()
		await _wait(float(view.get("settle", 2.5)))      # let blocks load and traffic turn up
		if reach_secs > 0.0 and not view.get("player", false):      # (item 391, postcards) no picture of a place that is not there
			var waited := 0.0
			var spot: Vector3 = cam.global_position
			while not main.city.ground_ready(spot) and waited < reach_secs:
				await _wait(0.5)
				waited += 0.5
			if not main.city.ground_ready(spot):
				print("SHOT UNREACHED %s: the squares round the camera at (%d, %d) were not built after %.0f s (off the map, or not streamed in)" % [view["name"], spot.x, spot.z, float(view.get("settle", 2.5)) + waited])
				continue
		for r in view.get("rings", []):      # splashes on the water, [x, z, strength], a second before the picture (core/water_view.gd)
			main.water_view.ring(Vector3(r[0], 0.0, r[1]), float(r[2]))
		if view.has("rings"):
			await _wait(1.0)
		await RenderingServer.frame_post_draw
		var image := get_viewport().get_texture().get_image()
		image.save_png(dir.path_join(view["name"] + ".png"))
		print("SHOT ", view["name"])
		if "--shots-frames" in OS.get_cmdline_user_args():      # (item 348) the mean frame time here over 120 frames; run with --disable-vsync. (It was --frames, which core/main.gd also takes: tools/frames.gd then flew about at the same time)
			var t0 := Time.get_ticks_usec()
			var worst := 0.0
			var last := t0
			for i in 120:
				await RenderingServer.frame_post_draw
				var now := Time.get_ticks_usec()
				worst = maxf(worst, (now - last) / 1000.0)
				last = now
			print("SHOT FRAMES %s: %.2f ms mean over 120 frames, worst %.2f ms" % [view["name"], (last - t0) / 120000.0, worst])
	get_tree().quit()


## --clip: a slow drive-by past the first block, one picture every other frame.
## Still pictures cannot show corners wobbling; a run of frames can.
func clip(m: Node) -> void:
	main = m
	get_window().size = Vector2i(960, 540)
	var dir := _out_dir("clip")
	cam = Camera3D.new()
	cam.far = 2500.0
	main.add_child(cam)
	await _wait(1.0)
	var me: Node3D = main.local_player()
	me.visible = false
	Rules.set_value("base:time_of_day", 13.0)
	cam.current = true
	var from: Vector3 = main.ground(Vector3(-7, 1.7, 18))
	var to: Vector3 = main.ground(Vector3(1, 1.7, 13))
	var at: Vector3 = main.ground(Vector3(4, 2, -8))
	cam.look_at_from_position(from, at, Vector3.UP)
	main.city.refresh()
	await _wait(4.0)
	for i in 48:
		cam.look_at_from_position(from.lerp(to, i / 47.0), at, Vector3.UP)
		await get_tree().process_frame
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png(dir.path_join("f%02d.png" % i))
		await get_tree().process_frame
	print("CLIP done")
	get_tree().quit()


## --people: pedestrians walking past a close camera, and the player standing armed,
## so character models and their movement can be looked at. Pictures go to .test/people.
func people(m: Node) -> void:
	main = m
	get_window().size = Vector2i(1280, 720)
	var dir := _out_dir("people")
	cam = Camera3D.new()
	cam.fov = 50.0
	main.add_child(cam)
	for rule in ["base:pedestrians", "base:traffic", "base:police"]:
		Rules.set_value(rule, 0)
	Rules.set_value("base:time_of_day", 13.0)
	await _wait(1.0)
	var me: Node3D = main.local_player()
	me.position = main.ground(Vector3(2.2, 0.1, 10.0))
	me.rotation.y = PI * 0.8          # mostly facing the camera
	me.weapon = "base:pistol"
	cam.look_at_from_position(main.ground(Vector3(0, 1.5, 15.5)), main.ground(Vector3(0, 1.0, 9)), Vector3.UP)
	cam.current = true
	main.city.refresh()
	for i in 5:
		var z := 9.0 + (i % 2) * 1.6
		var a: Vector3 = main.ground(Vector3(-7, 0.95, z))
		var b: Vector3 = main.ground(Vector3(7, 0.95, z))
		var at := a.lerp(b, 0.15 + i * 0.17)
		main.spawn_entity({"id": "base:pedestrian", "xform": Transform3D(Basis(), at + Vector3(i * 0.31, 0, 0)), "path": [b, a] if i % 2 == 0 else [a, b], "transient": true})
	await _wait(2.0)
	for i in 4:
		await _wait(0.45)
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png(dir.path_join("people_%d.png" % i))
	# A line-up: eight strangers standing still, to see how different they are, then their faces.
	for e in main.entities.get_children():
		if e.is_in_group("npcs"):
			e.queue_free()
	me.position = main.ground(Vector3(9, 0.1, 16))
	var row: Array = []
	for i in 8:
		var at: Vector3 = main.ground(Vector3(-4.2 + i * 1.2, 0.95, 9.0 + (i % 3) * 0.37))
		row.append(main.spawn_entity({"id": "base:pedestrian", "xform": Transform3D(Basis(), at), "path": [at + Vector3(0, 0, 0.25)], "transient": true}))
	await _wait(2.5)
	cam.look_at_from_position(main.ground(Vector3(0, 1.5, 15.2)), main.ground(Vector3(0, 0.95, 9)), Vector3.UP)
	await _picture(dir, "people_4_line_up")
	cam.fov = 24.0
	for i in [1, 3, 5, 7]:
		var head: Vector3 = row[i].global_position + Vector3(0, 0.72 * row[i].figure.size.y, 0)
		cam.look_at_from_position(head + Vector3(-0.6 if i % 4 == 1 else 0.5, 0.08, 1.9), head + Vector3(0.45 if i < 7 else -0.45, -0.12, 0), Vector3.UP)
		await _picture(dir, "people_%d_faces" % (5 + i / 2))
	cam.look_at_from_position(row[4].global_position + Vector3(2.4, 0.9, -2.6), row[4].global_position + Vector3(-0.6, 0.55, 0), Vector3.UP)
	cam.fov = 40.0
	await _picture(dir, "people_9_from_behind")
	for person in row:
		print("PEOPLE %s: %s, %.2f wide, %.2f tall" % [person.name, person.figure.look, person.figure.size.x / person.figure.size.y, person.figure.size.y])
	print("PEOPLE done")
	get_tree().quit()


## --weapons: the player holds each weapon in turn, photographed from the front, the side,
## behind (where the camera usually is) and through their own eyes, then fires one shot
## with the camera on the muzzle. Pictures go to .test/weapons.
func weapons(m: Node) -> void:
	main = m
	get_window().size = Vector2i(1280, 720)
	var dir := _out_dir("weapons")
	cam = Camera3D.new()
	cam.fov = 40.0
	main.add_child(cam)
	for rule in ["base:pedestrians", "base:traffic", "base:police"]:
		Rules.set_value(rule, 0)
	Rules.set_value("base:time_of_day", 13.0)
	await _wait(1.0)
	var me: Node3D = main.local_player()
	me.position = main.ground(Vector3(2.2, 0.1, 10.0))
	me.rotation.y = 0.0               # facing -Z
	main.city.refresh()
	await _wait(1.0)
	var chest: Vector3 = me.global_position + Vector3(0, 1.25, 0)
	for id in main.combat.order:
		var def: Dictionary = main.combat.weapons[id]
		if not def.has("model"):
			continue
		var short := str(id).get_slice(":", 1)
		me.weapon = id
		me.pitch = 0.0
		me.first_person = false
		me._update_camera()
		cam.current = true
		await _wait(0.4)
		var views := {"front": Vector3(-1.1, 0.25, -2.6), "side": Vector3(3.0, 0.1, -0.3), "left": Vector3(-2.6, 0.3, -1.2), "behind": Vector3(0.9, 0.7, 2.6)}
		for view in views:
			cam.look_at_from_position(chest + views[view], chest + Vector3(0, 0, -0.3), Vector3.UP)
			await _picture(dir, "%s_%s" % [short, view])
		# Through the player's own eyes.
		me.first_person = true
		me._update_camera()
		me.cam.current = true
		await _wait(0.3)
		await _picture(dir, "%s_eyes" % short)
		# One shot, seen from the side: where the flame and the tracer start.
		me.first_person = false
		me._update_camera()
		cam.current = true
		cam.look_at_from_position(chest + Vector3(2.4, 0.2, -0.9), chest + Vector3(0, 0.1, -0.9), Vector3.UP)
		await _wait(0.3)
		var at: Vector3 = me.muzzle()
		main.combat.shoot(id, me.global_position + Vector3.UP * 1.4, me.global_position + Vector3(0, 1.4, -40), me.peer_id, [me.get_rid()])
		await _picture(dir, "%s_shot" % short)
		var held: Node3D = me.figure.held
		print("WEAPONS %s: muzzle %.2f m ahead of the player, %.2f m up, %.2f m to the right; gun tilt %.1f degrees" % [short,
			-(at - me.global_position).z, (at - me.global_position).y, (at - me.global_position).x,
			rad_to_deg((held.global_basis.z).angle_to(-me.global_basis.z)) if held else -1.0])
		await _wait(0.3)
		# A hand weapon: each of its moves held still, from the side and the front, and through the player's eyes.
		if str(def.get("kind", "")) == "melee":
			var move_poses: Array = [str(def.get("pose", "")), str(def.get("strike_pose", ""))]
			for step in def.get("combo", []):
				if step is Dictionary and step.has("pose"):
					move_poses.append(str(step["pose"]))
			for key in ["running", "ground", "behind", "block"]:
				if def.get(key) is Dictionary and def[key].has("pose"):
					move_poses.append(str(def[key]["pose"]))
			var done_poses: Array = []
			for pose_name in move_poses:
				if pose_name == "" or done_poses.has(pose_name):
					continue
				done_poses.append(pose_name)
				for f in 30:                   # (held there: the player would let the pose go after a moment)
					me.figure.pose = pose_name
					me._strike = 1.0
					await get_tree().process_frame
				for view in ["side", "front"]:
					cam.look_at_from_position(chest + views[view], chest + Vector3(0, 0, -0.3), Vector3.UP)
					me.figure.pose = pose_name
					me._strike = 1.0
					await _picture(dir, "%s_pose_%s_%s" % [short, pose_name, view])
			me._strike = 0.01
			await _wait(0.3)
			me.first_person = true
			me._update_camera()
			me.cam.current = true
			await _wait(0.3)
			main.combat.shoot(id, me.global_position + Vector3.UP * 1.4, me.global_position + Vector3(0, 1.4, -40), me.peer_id, [me.get_rid()])
			for f in 6:
				await get_tree().process_frame
			await _picture(dir, "%s_eyes_swing" % short)
			me.first_person = false
			me._update_camera()
			cam.current = true
			await _wait(0.5)
	# Looking up and down: the arms and the gun tip together, and the hands stay on it.
	for id in ["base:pistol", "base:shotgun"]:
		me.weapon = id
		for look in [0.6, -0.6]:
			me.pitch = look
			await _wait(0.5)
			cam.look_at_from_position(chest + Vector3(3.0, 0.1, -0.3), chest + Vector3(0, 0, -0.3), Vector3.UP)
			await _picture(dir, "%s_look_%s" % [str(id).get_slice(":", 1), "up" if look > 0.0 else "down"])
			var front: Vector3 = me.global_basis.inverse() * me.figure.held.global_basis.z
			print("WEAPONS %s looking %.1f: the gun points %.2f %s level" % [id, look, absf(asin(front.y)), "above" if front.y > 0.0 else "below"])
	# A shot kicks the gun up for a moment.
	me.pitch = 0.0
	await _wait(0.5)
	var before: Vector3 = me.figure.held.global_basis.z
	main.combat.shoot("base:shotgun", me.global_position + Vector3.UP * 1.4, me.global_position + Vector3(0, 1.4, -40), me.peer_id, [me.get_rid()])
	await get_tree().process_frame
	await get_tree().process_frame
	await get_tree().process_frame
	print("WEAPONS kick: three frames after a shotgun blast the gun has tipped %.1f degrees; " % rad_to_deg(before.angle_to(me.figure.held.global_basis.z)))
	await _wait(0.5)
	print("WEAPONS kick: half a second later, %.1f degrees" % rad_to_deg(before.angle_to(me.figure.held.global_basis.z)))
	# Fists: a guard, and a punch.
	me.weapon = "base:fists"
	await _wait(0.5)
	cam.look_at_from_position(chest + Vector3(-1.3, 0.2, -2.4), chest + Vector3(0, 0, -0.2), Vector3.UP)
	await _picture(dir, "fists_guard")
	main.combat.shoot("base:fists", me.global_position + Vector3.UP * 1.4, me.global_position + Vector3(0, 1.4, -40), me.peer_id, [me.get_rid()])
	await get_tree().process_frame
	await get_tree().process_frame
	await get_tree().process_frame
	print("WEAPONS fists: pose '%s' standing, '%s' just after a punch" % [me._pose, me.figure.pose])
	cam.look_at_from_position(chest + Vector3(3.0, 0.1, -0.3), chest + Vector3(0, 0, -0.3), Vector3.UP)
	await _picture(dir, "fists_punch")
	# Losing the arm that holds the gun: the gun goes with the arm.
	me.weapon = "base:pistol"
	await _wait(0.5)
	var gun: Node3D = me.figure.held
	var arm_at: Vector3 = me.figure.parts["forearm_r"].global_transform * Vector3(0, -0.15, 0)
	for n in 3:
		main.combat.damage(me, 20.0, 0, {"at": arm_at, "sever": true})
	await _wait(0.9)
	cam.look_at_from_position(chest + Vector3(2.2, 0.5, -2.2), chest + Vector3(0, -0.7, -0.5), Vector3.UP)
	await _picture(dir, "arm_off")
	print("WEAPONS arm off: lost %s, weapon now '%s', the gun %s" % [me.figure.cuts, me.weapon,
		"went with the arm" if is_instance_valid(gun) and gun.is_inside_tree() and not me.is_ancestor_of(gun) else "is gone"])
	# Dying with a gun in the hands: the limp body keeps hold of it.
	main.combat.heal(me.peer_id)
	await _wait(0.5)
	me.weapon = "base:shotgun"
	await _wait(0.5)
	main.combat.damage(me, 500.0, 0, {})
	await _wait(1.6)
	cam.look_at_from_position(chest + Vector3(2.0, 0.6, 1.6), me.global_position + Vector3(0, 0.3, 0), Vector3.UP)
	await _picture(dir, "shotgun_dead")
	print("WEAPONS dead: %s, holding %s" % [me.dead, me.figure.held != null])
	print("WEAPONS done")
	get_tree().quit()


## --gore: four people stand in a row and each loses something (an arm, a head, a leg,
## both arms), photographed as it happens and after the pieces land. Pictures go to .test/gore.
func gore(m: Node) -> void:
	main = m
	get_window().size = Vector2i(1280, 720)
	var dir := _out_dir("gore")
	cam = Camera3D.new()
	cam.fov = 45.0
	main.add_child(cam)
	for rule in ["base:pedestrians", "base:traffic", "base:police"]:
		Rules.set_value(rule, 0)
	Rules.set_value("base:time_of_day", 13.0)
	await _wait(1.0)
	var me: Node3D = main.local_player()
	me.position = main.ground(Vector3(-12, 0.1, 22))
	cam.look_at_from_position(main.ground(Vector3(0, 1.6, 15.0)), main.ground(Vector3(0, 0.9, 9)), Vector3.UP)
	cam.current = true
	main.city.refresh()
	var people: Array = []
	for i in 4:
		var at: Vector3 = main.ground(Vector3(-2.4 + i * 1.6, 0.95, 9.0))
		people.append(main.spawn_entity({"id": "base:pedestrian", "xform": Transform3D(Basis(), at + Vector3(i * 0.31, 0, 0)), "path": [at + Vector3(0, 0, 0.2)], "transient": true}))
	await _wait(1.5)
	var cuts := [["upper_arm_l"], ["head"], ["thigh_r"], ["forearm_l", "forearm_r"]]
	for i in 4:
		for part_name in cuts[i]:
			var fig: Node3D = people[i].figure
			if fig.parts.has(part_name):
				var at: Vector3 = fig.parts[part_name].global_position + (Vector3.UP if part_name == "head" else Vector3.DOWN) * 0.12
				for n in 4:
					main.combat.damage(people[i], 25.0, 0, {"at": at})
	for i in 5:
		await _wait([0.08, 0.2, 0.4, 1.2, 3.0][i])
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png(dir.path_join("gore_%d.png" % i))
	print("GORE done ", people.map(func(p): return [p.lost, p.dead, p.legless]))
	get_tree().quit()


## --cars: three cars in a row. One is left alone, one is shot in chosen places, and one
## is driven nose first into a dumpster that will not move. Pictures go to .test/cars.
func cars(m: Node) -> void:
	main = m
	get_window().size = Vector2i(1280, 720)
	var dir := _out_dir("cars")
	cam = Camera3D.new()
	cam.fov = 50.0
	main.add_child(cam)
	for rule in ["base:pedestrians", "base:traffic", "base:police"]:
		Rules.set_value(rule, 0)
	Rules.set_value("base:time_of_day", 13.0)
	await _wait(1.0)
	var me: Node3D = main.local_player()
	me.position = main.ground(Vector3(40, 0.1, 62))
	me.visible = false
	cam.look_at_from_position(main.ground(Vector3(40, 3.2, 53)), main.ground(Vector3(40, 0.6, 43)), Vector3.UP)
	cam.current = true
	main.city.refresh()
	var turned := Basis(Vector3.UP, 0.5)          # three-quarter view, noses towards the camera
	var plain: Node3D = main.spawn_entity({"id": "base:sedan", "xform": Transform3D(turned, main.ground(Vector3(34, 0.5, 43))), "color": "#3b6ea5", "transient": true})
	var shot: Node3D = main.spawn_entity({"id": "base:police_car", "xform": Transform3D(turned, main.ground(Vector3(40, 0.5, 43))), "transient": true})
	var wall: Node3D = main.spawn_entity({"id": "base:dumpster", "xform": Transform3D(Basis(), main.ground(Vector3(46, 0.7, 47.5))), "frozen": true, "transient": true})
	var crasher: Node3D = main.spawn_entity({"id": "base:sedan", "xform": Transform3D(Basis(), main.ground(Vector3(46, 0.5, 34))), "color": "#c9a227", "transient": true})
	await _wait(2.0)
	await _picture(dir, "cars_0_whole")
	for part_name in ["door_fl", "bonnet", "windscreen", "headlight_l", "wheel_fl", "bumper_f"]:
		var at: Vector3 = shot.figure.parts[part_name].global_transform * shot.figure.parts[part_name].mesh.get_aabb().get_center()
		for n in 8:
			main.combat.damage(shot, 25.0, 0, {"at": at})
	crasher.linear_velocity = Vector3(0, 0, 15)
	await _wait(0.25)
	await _picture(dir, "cars_1_parts_flying")
	await _wait(0.6)
	await _picture(dir, "cars_2_crash")
	await _wait(2.5)
	await _picture(dir, "cars_3_after")
	cam.look_at_from_position(main.ground(Vector3(43, 1.6, 52.5)), crasher.global_position, Vector3.UP)
	await _picture(dir, "cars_4_crashed_close")
	print("CARS done shot=[%s] health %.0f, crashed=[%s] health %.0f, plain=[%s]" % [shot.lost, shot.health, crasher.lost, crasher.health, plain.lost])
	# The two body styles side by side, then the pickup with a load.
	for old in [shot, crasher, wall]:
		old.queue_free()
	var truck: Node3D = main.spawn_entity({"id": "base:pickup", "xform": Transform3D(turned, main.ground(Vector3(40, 0.5, 43))), "color": "#6b7f4a", "transient": true})
	await _wait(1.5)
	cam.look_at_from_position(main.ground(Vector3(37, 2.6, 54.5)), main.ground(Vector3(37, 0.8, 43)), Vector3.UP)
	await _picture(dir, "cars_5_saloon_and_pickup")
	cam.look_at_from_position(main.ground(Vector3(27.5, 1.5, 47.2)), main.ground(Vector3(36.5, 0.8, 43)), Vector3.UP)
	await _picture(dir, "cars_6_side_on")
	for n in 3:
		main.spawn_entity({"id": "base:crate" if n < 2 else "base:barrel", "xform": Transform3D(Basis(), truck.global_transform * Vector3(0.3 - n * 0.3, 1.6 + n * 1.1, -0.9 - n * 0.5)), "transient": true})
	await _wait(2.5)
	cam.look_at_from_position(truck.global_transform * Vector3(-2.6, 2.6, -4.6), truck.global_transform * Vector3(0, 0.9, -0.8), Vector3.UP)
	await _picture(dir, "cars_7_pickup_loaded")
	# The third body: a van, beside the other two, then from behind.
	var van: Node3D = main.spawn_entity({"id": "base:van", "xform": Transform3D(turned, main.ground(Vector3(50, 0.5, 47))), "transient": true})
	await _wait(1.5)
	cam.look_at_from_position(main.ground(Vector3(48.5, 3.4, 61.5)), main.ground(Vector3(43, 0.9, 45)), Vector3.UP)
	await _picture(dir, "cars_8_all_three")
	cam.look_at_from_position(van.global_transform * Vector3(-3.4, 1.9, 5.6), van.global_transform * Vector3(0, 1.0, 0), Vector3.UP)
	await _picture(dir, "cars_9_van_front")
	cam.look_at_from_position(van.global_transform * Vector3(3.2, 2.2, -5.8), van.global_transform * Vector3(0, 1.0, 0), Vector3.UP)
	await _picture(dir, "cars_10_van_back")
	get_tree().quit()


## --street: the things that stand on pavements (mods/base/street). Finds the nearest of
## each kind to the middle of town and looks at it from the front and from along the
## pavement, then one wide view down a street. Pictures go to .test/street.
## -- --host --drivers (needs a window): each vehicle with someone at the wheel, from the
## front, the side and close up; then one the player has got into. Pictures: .test/drivers.
func drivers(m: Node) -> void:
	main = m
	get_window().size = Vector2i(1280, 720)
	var dir := _out_dir("drivers")
	cam = Camera3D.new()
	cam.fov = 50.0
	main.add_child(cam)
	for rule in ["base:pedestrians", "base:traffic", "base:police"]:
		Rules.set_value(rule, 0)
	Rules.set_value("base:time_of_day", 13.0)
	await _wait(1.0)
	var me: Node3D = main.local_player()
	me.position = main.ground(Vector3(32, 0.1, 70))
	cam.look_at_from_position(main.ground(Vector3(32.5, 3.6, 61)), main.ground(Vector3(32.5, 0.8, 48)), Vector3.UP)
	cam.current = true
	main.city.refresh()
	var turned := Basis(Vector3.UP, 0.5)          # three-quarter view, noses towards the camera
	var ids := ["base:sedan", "base:police_car", "base:pickup", "base:van"]
	var made: Array = []
	for i in ids.size():          # in a row in the road, clear of the street's things
		var car: Node3D = main.spawn_entity({"id": ids[i], "xform": Transform3D(turned, main.ground(Vector3(23.0 + i * 6.3, 0.5, 48))), "transient": true})
		made.append(car)
	await _wait(1.5)
	await _picture(dir, "drivers_0_empty")
	for car in made:
		car.autopilot = true                   # the game "drives" it: it stands still with someone at the wheel
	await _wait(0.6)
	await _picture(dir, "drivers_1_at_the_wheel")
	for i in made.size():
		var car: Node3D = made[i]
		print("DRIVERS %s: %s" % [ids[i], car.driver_seen()])
		var front: Vector3 = car.global_basis.z
		var left: Vector3 = car.global_basis.x
		cam.look_at_from_position(car.global_position + front * 4.2 + left * 1.6 + Vector3.UP * 1.7, car.global_position + Vector3.UP * 1.15, Vector3.UP)
		await _picture(dir, "drivers_2_%s_front" % ids[i].get_slice(":", 1))
		cam.look_at_from_position(car.global_position + left * 4.6 + front * 0.6 + Vector3.UP * 1.5, car.global_position + front * 0.4 + Vector3.UP * 1.1, Vector3.UP)
		await _picture(dir, "drivers_3_%s_side" % ids[i].get_slice(":", 1))
	# The player gets into the saloon: the driver becomes the player, in the player's colours.
	var saloon: Node3D = made[0]
	saloon.autopilot = false
	me.position = saloon.global_position + saloon.global_basis.x * 2.0 + Vector3.UP * 0.5
	me.pending_vehicle = saloon
	saloon.request_enter()
	await _wait(0.8)
	cam.look_at_from_position(saloon.global_position + saloon.global_basis.z * 4.2 + saloon.global_basis.x * 1.6 + Vector3.UP * 1.7, saloon.global_position + Vector3.UP * 1.15, Vector3.UP)
	await _picture(dir, "drivers_4_player_in_saloon")
	print("DRIVERS player in the saloon: %s (in car %s)" % [saloon.driver_seen(), me.in_car])
	# The wheel at full lock, from outside; then the view from each driver's seat (V),
	# looking ahead, turning left, turning right and glancing down.
	me.auto_drive = Vector3(0, 1, 1)
	await _wait(0.8)
	await _picture(dir, "drivers_6_wheel_turned_left")
	cam.look_at_from_position(saloon.global_position + saloon.global_basis.x * 2.6 + saloon.global_basis.z * 1.3 + Vector3.UP * 1.9, saloon.global_position + saloon.global_basis.x * 0.4 + saloon.global_basis.z * 0.5 + Vector3.UP * 1.15, Vector3.UP)
	await _picture(dir, "drivers_6_wheel_turned_left_side")
	print("DRIVERS wheel at full left lock: %s" % saloon.wheel_seen())
	me.auto_drive = Vector3.ZERO
	me._use()
	await _wait(0.5)
	for i in made.size():
		var car: Node3D = made[i]
		var kind: String = ids[i].get_slice(":", 1)
		car.autopilot = false
		me.position = car.global_position + car.global_basis.x * 2.0 + Vector3.UP * 0.5
		me.pending_vehicle = car
		car.request_enter()
		await _wait(0.8)
		me.first_person = true
		me.pitch = -0.14
		me._update_camera()
		me.cam.make_current()
		await _wait(0.3)
		await _picture(dir, "drivers_7_%s_seat" % kind)
		me.auto_drive = Vector3(0, 1, 1)
		await _wait(0.8)
		await _picture(dir, "drivers_7_%s_seat_left" % kind)
		me.auto_drive = Vector3(0, -1, 1)
		await _wait(1.2)
		await _picture(dir, "drivers_7_%s_seat_right" % kind)
		print("DRIVERS %s from the seat: eyes at %s in the car, wheel %s" % [kind, car.eye_point(), car.wheel_seen()])
		me.auto_drive = Vector3.ZERO
		me.pitch = -0.7
		await _wait(0.8)
		await _picture(dir, "drivers_7_%s_seat_down" % kind)
		me.pitch = -0.14
		me.car_look = 1.3
		me._look_idle = 0.0
		await _wait(0.2)
		await _picture(dir, "drivers_7_%s_seat_look_left" % kind)
		me.first_person = false
		me._use()
		cam.current = true
		await _wait(0.5)
		car.autopilot = true
	saloon.autopilot = false
	# A door off and the windscreen out: what shows of the driver then.
	for part_name in ["door_fl", "windscreen"]:
		var at: Vector3 = saloon.figure.parts[part_name].global_transform * saloon.figure.parts[part_name].mesh.get_aabb().get_center()
		for n in 8:
			main.combat.damage(saloon, 25.0, 0, {"at": at})
	await _wait(1.5)
	cam.look_at_from_position(saloon.global_position + saloon.global_basis.x * 3.6 + saloon.global_basis.z * 2.2 + Vector3.UP * 1.6, saloon.global_position + Vector3.UP * 1.1, Vector3.UP)
	await _picture(dir, "drivers_5_door_off")
	print("DRIVERS done")
	get_tree().quit()


func street(m: Node) -> void:
	main = m
	get_window().size = Vector2i(1280, 720)
	var dir := _out_dir("street")
	cam = Camera3D.new()
	cam.fov = 50.0
	main.add_child(cam)
	for rule in ["base:traffic", "base:police"]:
		Rules.set_value(rule, 0)
	Rules.set_value("base:time_of_day", 14.0)
	await _wait(1.0)
	var city: Node = main.city
	var me: Node3D = main.local_player()
	me.visible = false
	cam.current = true
	# Nearest of each kind, searching the cells round the middle.
	var nearest: Dictionary = {}           # id -> [distance, where in the world (Transform3D), cell]
	var counts: Dictionary = {}
	for k: Vector2i in city.cells:
		if absi(k.x) > 3 or absi(k.y) > 3:
			continue
		for t in city.street_things(k):
			counts[t["id"]] = int(counts.get(t["id"], 0)) + 1
			var at: Transform3D = Transform3D(Basis(), city.origin(k)) * t["xform"]
			var far: float = at.origin.length()
			if not nearest.has(t["id"]) or far < nearest[t["id"]][0]:
				nearest[t["id"]] = [far, at, k]
	print("STREET within three blocks of the middle: ", counts)
	var ids: Array = nearest.keys()
	ids.sort()
	var n := 0
	for id: String in ids:
		var at: Transform3D = nearest[id][1]
		me.position = at.origin + at.basis.z * 14.0 + Vector3.UP
		city.refresh()
		await _wait(1.2)
		var tall: float = 2.6 if id.contains("shelter") or id.contains("sign") else 1.2
		var back: float = 6.5 if id.contains("shelter") else (4.5 if id.contains("sign") else 3.2)
		cam.look_at_from_position(at * Vector3(back * 0.45, tall * 0.9 + 0.4, back), at * Vector3(0, tall * 0.5, 0), Vector3.UP)
		await _picture(dir, "street_%d_%s" % [n, id.get_slice(":", 1)])
		cam.look_at_from_position(at * Vector3(-back * 1.6, 1.7, 0.6), at * Vector3(0, tall * 0.45, 0), Vector3.UP)
		await _picture(dir, "street_%d_%s_along" % [n, id.get_slice(":", 1)])
		n += 1
	# A whole street, from head height on the pavement.
	me.position = main.ground(Vector3(0, 1, 6))
	city.refresh()
	await _wait(1.5)
	cam.look_at_from_position(main.ground(Vector3(-36, 1.7, 41.5)), main.ground(Vector3(20, 1.0, 42.5)), Vector3.UP)
	await _picture(dir, "street_%d_pavement" % n)
	cam.look_at_from_position(main.ground(Vector3(-30, 9.0, 60)), main.ground(Vector3(5, 0.5, 42)), Vector3.UP)
	await _picture(dir, "street_%d_from_above" % (n + 1))
	get_tree().quit()


func _picture(dir: String, file: String) -> void:
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(dir.path_join(file + ".png"))


## Where pictures go: .test/<name>, or .test/<X> with --out=X.
func _out_dir(fallback: String) -> String:
	var folder := fallback
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--out="):
			folder = arg.get_slice("=", 1)
	var dir := ProjectSettings.globalize_path("res://.test/" + folder)
	DirAccess.make_dir_recursive_absolute(dir)
	return dir


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout


func _v3(a: Array) -> Vector3:
	return Vector3(a[0], a[1], a[2])
