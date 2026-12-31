"""Oxgate's east side, a place at a time, outward from the hospital (docs/towns/oxgate_town.md, "The east side";
where each place is comes from tools/plan_oxgate_districts.py, SITES). Every place here stands on a road the game
already has, Main Street East (row_5_1) or the mile road (col_-3_2), inside one square, and has its own way in, its own
car park and its back, so each is whole by itself. None of the drawing's new streets is here yet, nor the students'
path: the ground the path will take (tools/plan_oxgate_town.py, PATHS) is kept clear of buildings and cars.

  grocery   (-49, 79)  north-west corner of Main and the mile road: trucks come in off the mile road to the dock behind
  bank      (-48, 79)  north-east corner: the bank below, a dentist and two lawyers over it; the teller's window has a lane
  station   (-49, 80)  south-west corner: the filling station, the garage behind it and its tow truck
  shops     (-57, 79)  Post Street shops: four shops, six flats over, cars and vans behind
  wash      (-54, 79)  the laundromat and the bar beside it: two brothers
  church    (-51, 80)  Tern Street church, a small parish, and its hall
  garden    (-41, 80)  the garden centre and feed store, a yard of gravel and pots behind
  school    (-48, 89)  South-east School, its lane off the mile road, where the buses stop at the door
  schoolyard(-47, 89)  its car park, at the lane's end, and the playground
  fieldlot  (-49, 88)  the south ballfield's car park, across the mile road
  field     (-50, 88)  the ballfield: a backstop, two dugouts, a stand and a scoreboard
  clinic    (-55, 77)  the East Side Clinic, on the south side of Station Street East: patients at the front, ambulances under the
                       canopy on its east side, the staff behind. The strip between the street and the square is paved by
                       tools/make_oxgate_streets.py (oxgate_streets/station_east.json, "aprons")
  pondlot   (-43, 76)  Pond School's way in off Pond Lane (the strip between is oxgate_streets/the_pond.json's), and its car park
  pondschool(-43, 75)  Pond School: the buses go round by its canopy and out again; the yard is behind it
  green     (-49, 89)  the grass between, with a shelter, and the walk from the field to the crossing

Where Main meets the mile road there are lights, kerbs and crossings: four people's worth of errands on three corners.
The school's lane meets the mile road the same way, without lights: the town's street has a crossing on both sides of it,
so the children get from the school to the field (ways()).
Both roads are 20 m/s country roads, so for ARM metres each way they wear the town's street (corner(), signals()).

    python tools/make_oxgate_east.py            writes the scenes, checks them, prints OXGATE_EAST: PASS or FAIL
    godot --headless --path . tools/oxgate_east.tscn -- --solo --map=base:region       the same places in the game itself
    --break=door | drive | path | even | bays | dark | lane | apart | post | sunk | period   made faults, each must FAIL (nothing is written)
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
OUT = os.path.join(HERE, "..", "mods", "base", "blocks")
MODELS = os.path.join(HERE, "..", "mods", "base", "models")
BREAK = next((a.split("=", 1)[1] for a in sys.argv[1:] if a.startswith("--break=")), "")
CELL = 100.0
CORNER = (-4850.0, 7950.0)  # where Main meets the mile road
ARM = 40.0                  # m of town street each way from it: a drive comes in farther out, where the road has no kerb
ROAD = 46.0                 # a square's drives run to here: the road's own paving covers the last of it
BUILT = ("grocery", "bank", "station", "shops", "wash", "church", "garden", "school", "schoolyard", "fieldlot", "field", "green", "clinic", "pondlot", "pondschool")      # the places written so far: a piece adds its own, in the order they were asked for
CARS_MOST = 4               # parked in a square (oxgate_traps.md, Main Street 1: six at the most)
GRASS, ASPHALT, GRAVEL, WALK = "Color(0.36, 0.42, 0.27, 1)", "Color(0.24, 0.24, 0.25, 1)", "Color(0.62, 0.59, 0.53, 1)", "Color(0.55, 0.55, 0.53, 1)"
LAWN = "Color(0.35, 0.46, 0.25, 1)"      # mown grass round a building ("lawn"), where the field the square was cut from is not green
OAK, POPLAR = "models/tree_oak.glb", "models/tree_poplar.glb"
# a car park's painted bays: model -> (spaces, across, deep)
BAYS = {"kit_bay_rows_painted": (24, 32.4, 10.8), "kit_bay_rows_6_painted": (12, 16.2, 10.8), "kit_bay_row_single_12_painted": (12, 32.4, 5.4)}
SCHOOL = (-4850.0, 8900.0)  # where the school's lane meets the mile road, which is a town street from the place before it to the place after: SCHOOL_ARM each way
SCHOOL_ARM = 50.0
LANE_MID, LANE_END = -18.0, 31.0       # the lane in the school's square: a place of its own just before the buses stop (marker_posts), and its end, where the car park goes on
# what stands in the open, named here once
BACKSTOP, DUGOUT, STAND, SCORES, SWINGS, SHELTER = "oxgate_ballfield_backstop_painted", "oxgate_ballfield_dugout_painted", "oxgate_ballfield_bleachers_painted", "oxgate_ballfield_scoreboard_painted", "oxgate_playground_painted", "kit_park_shelter_painted"
DIRT, CHALK, COURT = "Color(0.55, 0.4, 0.27, 1)", "Color(0.9, 0.89, 0.85, 1)", "Color(0.31, 0.32, 0.33, 1)"
D, H, S = "kit_bay_rows_painted", "kit_bay_rows_6_painted", "kit_bay_row_single_12_painted"
SEDAN, PICKUP = "base:sedan", "base:pickup"

# A place, in its square's own metres (x east, z south). "models": (label, model, x, z, degrees: 0 faces south, 180 north).
# "drive": what a car may go on, "walk": paved for feet, each (name, x0, z0, x1, z1). "bays": (model, x, z). "cars": (kind,
# x, z, degrees, colour). "doors": the way in of each building, in the model's own metres, a step outside it. "need": spaces.
PLACES = {
    "grocery": {"at": (-49, 79), "title": "The grocery where Main meets the mile road, Oxgate", "need": 38,
        "models": [("Grocery", "oxgate_mile_road_grocery", -16.0, -13.0, 0)], "doors": {"Grocery": [(-14.3, 14.6), (19.6, 14.2), (8.5, -14.4)]},
        "drive": [("BackLane", -43.0, -46.0, ROAD, -31.0), ("Side", 11.5, -31.0, 18.0, 6.0), ("Lot", -46.0, 6.0, 18.0, 35.5), ("Way", -46.0, 35.5, -39.5, ROAD)],
        "walk": [("Front", -42.0, 2.0, 40.5, 6.0), ("ToCorner", 36.8, 6.0, 40.5, 13.0)],
        "bays": [(D, -21.0, 17.9), (H, 4.0, 17.9), (S, -21.0, 32.8)],
        "cars": [(SEDAN, -33.1, 15.2, 0, "0.46, 0.12, 0.1"), (PICKUP, -14.2, 20.6, 180, "0.3, 0.36, 0.3"), (SEDAN, 1.3, 15.2, 180, "0.72, 0.7, 0.62")],
        "trees": [(OAK, 3, (22, 12, 34, 34), 8.0), (POPLAR, 5, (22, -26, 44, -2), 7.0)]},
    "bank": {"at": (-48, 79), "title": "The bank of the east side, Oxgate", "need": 30,
        "models": [("Bank", "oxgate_east_bank", -10.0, 11.0, 0)], "doors": {"Bank": [(-2.0, 10.4), (8.6, 10.4), (3.2, -10.2)]},
        "drive": [("Lane", -ROAD, -9.0, 5.0, -3.0), ("Teller", -28.6, -3.0, -24.6, 25.5), ("TellerSouth", -36.6, 21.5, -28.6, 25.5), ("TellerWest", -36.6, -3.0, -32.6, 21.5),
                  ("Lot", 5.0, -18.0, 47.0, 24.5), ("Way", 32.5, 24.5, 39.0, ROAD)],
        "walk": [("Front", -13.6, 21.4, 5.0, 24.5), ("ToMain", -13.6, 24.5, -10.6, 40.5), ("Back", -8.4, -3.0, -5.2, 1.2)],
        "bays": [(D, 27.0, 12.0), (H, 20.0, -5.8)],
        "cars": [(SEDAN, 14.8, 14.7, 180, "0.16, 0.2, 0.3"), (SEDAN, 33.8, 9.3, 0, "0.7, 0.72, 0.74"), (SEDAN, 14.5, -8.5, 0, "0.35, 0.1, 0.14")],
        "trees": [(OAK, 2, (-46, 2, -39, 30), 9.0), (OAK, 7, (-44, -46, 44, -21), 9.0)]},
    "station": {"at": (-49, 80), "title": "The filling station and garage where Main meets the mile road, Oxgate", "need": 12,
        "models": [("Station", "oxgate_filling_station", -18.0, -21.0, 180), ("Garage", "oxgate_filling_garage", -27.0, 17.0, 176)],
        "doors": {"Station": [(-0.85, 1.4), (2.2, -8.2)], "Garage": [(2.3, 6.4), (-4.4, -7.4)]},
        "drive": [("Forecourt", -44.0, -38.5, 6.0, 9.0), ("WayWest", -43.0, -ROAD, -35.5, -38.5), ("WayEast", -9.5, -ROAD, -2.0, -38.5), ("Bays", 6.0, -21.0, 26.0, 4.0), ("WayMile", 26.0, -2.6, ROAD, 4.0)],
        "yard": [("Yard", -44.0, 9.0, 0.0, 34.0)],
        "walk": [("ToCorner", 6.0, -40.5, 14.0, -37.0)],
        "bays": [(H, 15.0, -8.4)],
        "cars": [(PICKUP, -35.4, 18.0, 180, "0.78, 0.42, 0.1"), (SEDAN, 20.4, -11.1, 0, "0.5, 0.5, 0.46"), (PICKUP, -8.0, 26.0, 60, "0.3, 0.2, 0.16")],
        "trees": [(OAK, 2, (24, -34, 40, -14), 9.0), (POPLAR, 8, (4, 14, 44, 44), 7.0)]},
    "shops": {"at": (-57, 79), "title": "The Post Street shops, Oxgate", "need": 28,
        "models": [("Shops", "oxgate_post_street_shops", -11.0, 14.0, 0)],
        "doors": {"Shops": [(0.0, 9.0), (3.3, 9.0), (-13.2, 9.0), (-4.4, 9.0), (12.0, 9.0), (0.1, -8.6), (-6.5, -8.6), (-16.5, -8.6)]},
        "drive": [("Lot", -38.5, -33.0, 25.0, -5.5), ("Way", 18.0, -5.5, 25.0, ROAD)],
        "walk": [("Front", -35.0, 23.6, 18.0, 27.0), ("ToMain", -20.0, 27.0, -17.0, 43.0), ("Behind", -35.0, -5.5, 18.0, 3.6), ("PostStreet", -43.0, -50.0, -39.0, 44.5)],
        "bays": [(D, -20.0, -20.0), (H, 6.0, -20.0)],
        "cars": [(PICKUP, -29.5, -17.3, 180, "0.62, 0.6, 0.55"), (SEDAN, -10.6, -22.7, 0, "0.2, 0.32, 0.36"), (SEDAN, 3.3, -17.3, 0, "0.5, 0.14, 0.1")],
        "trees": [(OAK, 4, (30, -30, 46, 38), 11.0), (POPLAR, 2, (-30, -46, 14, -36), 9.0)]},
    "wash": {"at": (-54, 79), "title": "The laundromat and the bar beside it, Main Street East, Oxgate", "need": 34,
        "models": [("Laundromat", "kit_laundromat_front_painted", -37.0, 16.0, 0), ("Bar", "oxgate_main_bar", -27.2, 17.0, 0)],
        "doors": {"Laundromat": [(-1.65, 6.2)], "Bar": [(-3.7, 5.8), (-1.25, -7.6)]},
        "drive": [("Lot", -17.0, -11.0, 26.5, 33.0), ("Way", 12.0, 33.0, 18.5, ROAD)],
        "walk": [("Front", -40.5, 22.2, -17.0, 26.0), ("ToMain", -33.0, 26.0, -30.0, 43.0), ("Behind", -40.0, 4.6, -17.0, 9.4)],
        "bays": [(D, 0.0, 21.1), (H, -8.0, 3.8)],
        "cars": [(PICKUP, -9.5, 18.4, 0, "0.24, 0.26, 0.34"), (SEDAN, 6.7, 23.8, 180, "0.66, 0.58, 0.36"), (SEDAN, -13.4, 1.1, 0, "0.4, 0.4, 0.42")],
        "trees": [(POPLAR, 6, (-44, -44, -20, -4), 7.0), (OAK, 3, (31, -30, 45, 30), 12.0)]},
    "church": {"at": (-51, 80), "title": "Tern Street church and its hall, Oxgate", "need": 40,
        "models": [("Church", "kit_country_church_painted", -12.0, -16.0, 180), ("Hall", "oxgate_tern_church_hall", 22.0, -4.0, 174)],
        "doors": {"Church": [(0.0, 12.9)], "Hall": [(4.8, 8.4), (5.2, -8.4)]},
        "drive": [("Way", 36.0, -ROAD, 42.5, 13.0), ("Lot", -46.0, 13.0, 42.5, 43.0)],
        "walk": [("Path", -13.6, -43.0, -10.4, -28.4), ("Across", -10.4, -32.0, 18.8, -29.0), ("HallFront", 15.8, -29.0, 18.8, -11.6), ("Down", 6.0, -29.0, 9.0, 13.0), ("HallBack", 9.0, 4.6, 20.0, 7.4)],
        "bays": [(D, -23.0, 24.9), (H, 10.0, 24.9), (S, -23.0, 40.3)],
        "cars": [(SEDAN, -13.6, 22.2, 180, "0.3, 0.3, 0.33"), (PICKUP, 7.3, 22.2, 0, "0.56, 0.5, 0.4")],
        "trees": [(OAK, 7, (-41, -36, -22, 8), 8.0), (OAK, 2, (22, -40, 32, -22), 8.0)]},
    "garden": {"at": (-41, 80), "title": "The garden centre and feed store, Oxgate", "need": 40,
        "models": [("Store", "oxgate_garden_centre", -14.0, -13.0, 180)], "doors": {"Store": [(-8.0, 11.4), (9.7, 10.8), (2.2, -11.2)]},
        "drive": [("Lot", 5.5, -36.0, 47.0, 7.0), ("Way", 6.0, -ROAD, 12.5, -36.0)],
        "yard": [("Yard", -36.0, -2.4, 5.5, 30.0)],
        "walk": [("Front", -30.0, -27.6, 5.5, -24.2)],
        "bays": [(D, 30.0, -24.0), (D, 30.0, -6.5)],
        "cars": [(PICKUP, 17.8, -21.3, 0, "0.2, 0.34, 0.24"), (PICKUP, 39.4, -26.7, 180, "0.6, 0.2, 0.12"), (PICKUP, -20.0, 14.0, 70, "0.6, 0.58, 0.52")],
        "trees": [(OAK, 5, (8, 14, 44, 44), 10.0), (POPLAR, 3, (-46, -38, -39, 30), 9.0)]},
    # South-east School and the south ballfield, either side of the mile road (piece D). "roads": the sides a road runs along.
    # "joins": a side that goes on into another place's square. "lane": a way of the map's own through the square, not painted.
    # "props": what stands there with no door. "marks": (name, colour, x0, z0, x1, z1), over everything else.
    "school": {"at": (-48, 89), "title": "South-east School, Oxgate", "need": 0, "roads": "w",
        "models": [("School", "oxgate_southeast_school", 4.0, -30.0, 0)], "doors": {"School": [(2.2, 10.7), (2.2, -11.7), (-26.2, 0.5, "x")]},
        "lane": (-50.0, -3.6, LANE_END, 3.6),
        "drive": [("Buses", -16.0, -9.4, 27.0, -3.2), ("Lot", 28.0, -4.0, 50.0, 25.8)],
        "walk": [("Front", -39.0, -13.4, 41.0, -9.4), ("Porch", 3.4, -17.6, 9.0, -13.4), ("ToLot", 37.4, -9.4, 41.0, -4.0), ("WestDoor", -39.0, -31.0, -22.0, -28.0), ("WestSide", -39.0, -28.0, -36.0, -13.4),
                 ("Back", 4.4, -47.0, 50.0, -44.4), ("BackDoor", 4.4, -44.4, 8.0, -40.4), ("SouthWalk", -39.0, 6.4, 28.0, 9.0)],
        "cars": [(PICKUP, 22.0, -7.6, 90, "0.34, 0.36, 0.4")],
        "trees": [(OAK, 6, (-36, 15, 26, 44), 11.0), (POPLAR, 2, (36, -40, 46, -18), 9.0)]},
    "schoolyard": {"at": (-47, 89), "title": "South-east School's playground, Oxgate", "need": 36, "roads": "", "joins": {"w": "school"},
        "models": [], "doors": {}, "props": [("Swings", SWINGS, -27.0, -31.0, 8)],
        "drive": [("Lot", -50.0, -4.0, 2.0, 25.8)],
        "walk": [("Back", -50.0, -47.0, -40.0, -44.4), ("ToSwings", -42.6, -44.4, -40.0, -30.0), ("Swings", -42.6, -30.0, -33.4, -27.6), ("Down", -42.6, -27.6, -40.0, -4.0)],
        "marks": [("Court", COURT, -12.0, -40.0, 6.0, -12.0), ("CourtHalf", CHALK, -12.0, -26.1, 6.0, -25.9), ("CourtNorth", CHALK, -11.8, -39.6, 5.8, -39.4), ("CourtSouth", CHALK, -11.8, -12.6, 5.8, -12.4),
                  ("CourtWest", CHALK, -11.6, -39.6, -11.4, -12.4), ("CourtEast", CHALK, 5.4, -39.6, 5.6, -12.4)],
        "bays": [(D, -20.0, 9.0), (S, -20.0, 23.1)],
        "cars": [(SEDAN, -32.15, 6.3, 0, "0.62, 0.62, 0.6"), (SEDAN, -18.65, 11.7, 180, "0.28, 0.1, 0.12"), (PICKUP, -10.55, 23.1, 180, "0.2, 0.3, 0.26"), (SEDAN, -24.05, 6.3, 180, "0.66, 0.6, 0.42")],
        "trees": [(OAK, 5, (12, -44, 45, 44), 12.0), (POPLAR, 3, (-44, 31, 4, 45), 10.0)]},
    "fieldlot": {"at": (-49, 88), "title": "The south ballfield's car park, Oxgate", "need": 24, "roads": "e",
        "models": [], "doors": {},
        "drive": [("Lot", -38.0, -2.0, 5.0, 22.2), ("Way", 5.0, 1.2, ROAD, 7.6)],
        "walk": [("ToField", -50.0, -42.2, -20.0, -39.6), ("Up", -22.6, -39.6, -20.0, -2.0), ("Down", -8.6, 22.2, -6.0, 50.0)],
        "bays": [(D, -17.0, 10.6)],
        "cars": [(PICKUP, -29.15, 7.9, 180, "0.5, 0.16, 0.12"), (SEDAN, -7.55, 13.3, 0, "0.24, 0.3, 0.42")],
        "trees": [(OAK, 4, (12, 12, 36, 44), 10.0), (POPLAR, 4, (-14, -44, 36, -12), 11.0)]},
    "field": {"at": (-50, 88), "title": "The south ballfield, Oxgate", "need": 0, "roads": "", "joins": {"e": "fieldlot"},
        "models": [], "doors": {},
        "props": [("Backstop", BACKSTOP, -39.4, -39.4, 45), ("DugoutThird", DUGOUT, -14.0, -40.6, 0), ("DugoutFirst", DUGOUT, -41.0, -9.6, 90), ("Stand", STAND, 3.4, -40.8, 0), ("Scores", SCORES, 39.0, 31.0, -131)],
        "drive": [], "walk": [("ToStand", 10.0, -42.2, 50.0, -39.6)],
        "marks": [("Infield", DIRT, -37.0, -37.0, 0.0, 0.0), ("InfieldGrass", GRASS, -30.6, -30.6, -8.6, -8.6), ("Mound", DIRT, -21.6, -21.6, -18.4, -18.4),
                  ("ThirdLine", CHALK, -33.0, -33.06, 46.0, -32.94), ("FirstLine", CHALK, -33.06, -33.0, -32.94, 46.0),
                  ("Home", CHALK, -33.3, -33.3, -32.8, -32.8), ("First", CHALK, -33.2, -5.8, -32.7, -5.3), ("Second", CHALK, -5.8, -5.8, -5.3, -5.3), ("Third", CHALK, -5.8, -33.2, -5.3, -32.7)],
        "trees": [(OAK, 3, (-47, 18, -40, 46), 10.0)]},
    "green": {"at": (-49, 89), "title": "The green by the south ballfield, Oxgate", "need": 0, "roads": "e", "joins": {"n": "fieldlot"},
        "models": [], "doors": {}, "props": [("Shelter", SHELTER, -23.0, -20.0, 62)],
        "drive": [], "walk": [("Down", -8.6, -50.0, -6.0, -8.6), ("ToCrossing", -8.6, -8.6, 39.4, -6.0), ("ToShelter", -17.0, -21.2, -8.6, -18.8)],
        "trees": [(OAK, 7, (-46, 0, 34, 45), 12.0), (POPLAR, 2, (4, -44, 32, -16), 10.0)]},
    "clinic": {"at": (-55, 77), "title": "The East Side Clinic, Oxgate", "need": 30, "roads": "n",
        "models": [("Clinic", "oxgate_east_clinic", -33.0, -10.0, 180)], "doors": {"Clinic": [(2.6, 9.2), (-10.4, -1.0), (2.4, -9.4)]},
        "lawn": [("Lawn", -47.0, -50.0, 36.0, 14.0)],
        "drive": [("Way", -13.0, -50.0, -6.5, 11.0), ("Bay", -18.5, -14.0, -13.0, -4.0), ("Lot", -6.5, -20.0, 34.0, 11.0)],
        "walk": [("Front", -46.0, -23.6, -13.0, -20.0), ("ToStreet", -37.0, -50.0, -34.2, -23.6), ("Back", -37.4, -1.6, -33.8, 3.0), ("BackWay", -37.4, 3.0, -13.0, 5.4)],
        "bays": [(D, 15.0, -8.0), (S, 15.0, 8.2)],
        "cars": [("base:ambulance", 0.15, 8.2, 180, "0.93, 0.93, 0.9"), (SEDAN, 8.25, -10.7, 0, "0.32, 0.4, 0.46"), (PICKUP, 19.05, -5.3, 180, "0.44, 0.2, 0.14"), (SEDAN, 24.45, 8.2, 180, "0.7, 0.68, 0.6")],
        "trees": [(OAK, 5, (37, -44, 47, 44), 10.0), (POPLAR, 5, (-46, 14, 32, 46), 10.0)]},
    "pondlot": {"at": (-43, 76), "title": "Pond School's car park, Oxgate", "need": 40, "roads": "e",
        "models": [], "doors": {},
        "lawn": [("Lawn", -50.0, -50.0, 50.0, 22.0)],
        "drive": [("Way", -46.0, -25.5, 50.0, -19.0), ("UpWest", -46.0, -50.0, -39.5, -25.5), ("UpEast", 19.5, -50.0, 26.0, -25.5), ("Lot", -23.0, -19.0, 23.0, 15.6)],
        "walk": [("Up", -16.0, -50.0, -13.0, -25.5), ("ToLane", -13.0, -30.0, 50.0, -27.4)],
        "bays": [(D, 0.0, -13.6), (D, 0.0, 3.7)],
        "cars": [(SEDAN, -14.85, -16.3, 0, "0.24, 0.36, 0.42"), (SEDAN, -4.05, -10.9, 180, "0.68, 0.62, 0.5"), (PICKUP, 9.45, 1.0, 0, "0.46, 0.16, 0.12")],
        "trees": [(OAK, 5, (-46, 26, 46, 46), 11.0), (POPLAR, 3, (30, -12, 46, 20), 9.0)]},
    "pondschool": {"at": (-43, 75), "title": "Pond School, Oxgate", "need": 0, "roads": "", "joins": {"s": "pondlot"},
        "models": [("School", "oxgate_pond_school", -14.0, -4.0, 0)], "doors": {"School": [(-0.5, 10.6), (3.3, -9.7), (-25.6, -2.2, "x")]}, "props": [("Swings", SWINGS, 26.0, -34.0, -6)],
        "lawn": [("Lawn", -50.0, -50.0, 50.0, 50.0)],
        "drive": [("Buses", -46.0, 12.0, 26.0, 18.5), ("DownWest", -46.0, 18.5, -39.5, 50.0), ("DownEast", 19.5, 18.5, 26.0, 50.0)],
        "walk": [("Front", -42.6, 9.0, 15.6, 12.0), ("Up", -16.0, 18.5, -13.0, 50.0), ("Side", -42.6, -22.6, -39.6, 9.0), ("Back", -42.6, -22.6, 15.6, -20.0), ("BackDoor", -12.2, -20.0, -9.2, -13.4), ("East", 13.0, -20.0, 15.6, 9.0), ("ToSwings", 13.0, -36.0, 15.6, -22.6)],
        "marks": [("Court", COURT, -34.0, -45.0, -8.0, -27.0), ("CourtHalf", CHALK, -21.1, -45.0, -20.9, -27.0), ("CourtNorth", CHALK, -33.6, -44.8, -8.4, -44.6), ("CourtSouth", CHALK, -33.6, -27.4, -8.4, -27.2),
                  ("CourtWest", CHALK, -33.8, -44.8, -33.6, -27.2), ("CourtEast", CHALK, -8.4, -44.8, -8.2, -27.2)],
        "cars": [("base:bus", -4.0, 13.6, 90, "0.86, 0.62, 0.12")],
        "trees": [(OAK, 6, (31, -20, 47, 47), 10.0), (POPLAR, 3, (-10, 24, 16, 47), 9.0)]},
}
if BREAK == "door":                         # a car park's bays pushed up against the bank's own doors
    PLACES["bank"]["models"][0] = ("Bank", "oxgate_east_bank", 24.0, 11.0, 0)
if BREAK == "drive":                        # the grocery's trucks have a dock and no road to it
    PLACES["grocery"]["drive"] = [q for q in PLACES["grocery"]["drive"] if q[0] != "Side"]
    PLACES["grocery"]["drive"][0] = ("BackLane", -43.0, -46.0, 30.0, -31.0)
if BREAK == "path":                         # the shops moved back on to the students' path
    PLACES["shops"]["models"][0] = ("Shops", "oxgate_post_street_shops", -11.0, -38.0, 0)
if BREAK == "even":                         # the bank and the grocery set back alike, a mirrored pair
    PLACES["bank"]["models"][0] = ("Bank", "oxgate_east_bank", 16.0, -13.0, 0)
LEFT_DARK = "oxgate_east_bank_far" if BREAK == "dark" else ""      # the bank's far version has no windows listed
if BREAK == "lane":                         # the school's car park stops short of its lane
    PLACES["school"]["drive"] = PLACES["school"]["drive"][:1]
if BREAK == "apart":                        # the field's walk leads into the back of a building
    PLACES["field"]["props"].append(("Wall", "oxgate_mile_road_grocery", 30.0, -30.0, 0))
if BREAK == "post":                         # the bank's way in where it was, on a marker post of Main's
    PLACES["bank"]["drive"][-1] = ("Way", 38.0, 24.5, 44.5, ROAD)
if BREAK == "bays":
    PLACES["church"]["bays"] = PLACES["church"]["bays"][:1]
# A row of bays painted on the ground itself, as the block's other paint is (core/blocks/paint.gd: "a parking bay's line";
# core/square.gd draws a block's paint in its ground, so it lies at the ground's own height everywhere). The painted row model
# is a flat sheet stood at one height, so on land that slopes its lines go under the ground at one end and into the air at the
# other (Codex's review of Iteration 964: 0.16 m under and 0.07 m over at the garden centre). (place, row's index in "bays").
# One row first; the others are counted as owed.
TO_LINE = {("garden", 0), ("clinic", 0), ("clinic", 1)}
TO_LINE |= {("pondlot", 0), ("pondlot", 1)}
LINED = set() if BREAK == "sunk" else TO_LINE           # (--break=sunk: the row written as the model again, and it must FAIL)
BAY_FALL = 0.03             # m the ground under a row of bays may differ from its lines
LINE_COLOUR = "Color(0.894, 0.882, 0.831, 1)"           # (#e4e1d4, the painted rows' own line paint: art/kit_bay_row_single_12_painted.py)
PAINT_MOST = 40             # paint rectangles a block can have (core/square.gd, MAX_PAINT)


BAY_W, BAY_LINE = 2.70, 0.12  # a bay's width and its line's (art/kit_bay_row_single_12_painted.py)


def bay_lines(model, x, z):
    """A row of bays as paint: (x0, z0, x1, z1, stripes) each, stripes [period, line width] or None. One rectangle of stripes,
    a divider every bay across the whole row (the first and last on its ends, half of each inside it, as the model has them),
    and for a double row the line down its middle."""
    spaces, across, deep = BAYS[model]
    period = BAY_W + (0.2 if BREAK == "period" else 0.0)  # (--break=period: the stripes a bay too wide apart, and the check must FAIL)
    out = [(round(x - across / 2, 3), round(z - deep / 2, 3), round(x + across / 2, 3), round(z + deep / 2, 3), [period, BAY_LINE])]
    if deep > 6:
        out.append((round(x - across / 2, 3), round(z - BAY_LINE / 2, 3), round(x + across / 2, 3), round(z + BAY_LINE / 2, 3), None))
    return out


def stripe_bays(q):
    """How many bays a rectangle of stripes makes across its longer side, and whether its last line falls on its far edge."""
    x0, z0, x1, z1, st = q
    long = max(x1 - x0, z1 - z0)
    n = long / st[0]
    return round(n), abs(n - round(n)) < 1e-6


def turn(model, x, z):
    """A place in a model's own metres, in its square's."""
    a = math.radians(model[4])
    return model[2] + x * math.cos(a) + z * math.sin(a), model[3] - x * math.sin(a) + z * math.cos(a)


def name_of(key):
    return "oxgate_east_" + key


def cells():
    """The map's cells for the places written (tools/make_region.py)."""
    return [{"at": list(P["at"]), "block": "base:" + name_of(k)} for k, P in PLACES.items() if k in BUILT and os.path.exists(os.path.join(OUT, name_of(k) + ".tscn"))]


def signals():
    """The corner that has traffic lights, as the map counts corners."""
    return [[round(CORNER[0] / CELL + 0.5), round(CORNER[1] / CELL + 0.5)]] if cells() else []


def corner(ways):
    """Main and the mile road wear the town's street for ARM metres each way from their corner: a place more on each
    arm, and the look between them."""
    if not cells():
        return
    for w in ways:
        axis = {"row_5_1": 0, "col_-3_2": 1}.get(w["name"])
        if axis is None:
            continue
        n = next(i for i, p in enumerate(w["run"]) if math.dist(p[:2], CORNER) < 1.0)
        for i, side in ((n + 1, 1), (n, -1)):
            p = list(w["run"][n])
            p[axis] = CORNER[axis] + side * ARM
            w["run"].insert(i, p)
        own = w.get("look", [])
        w["look"] = (own if isinstance(own, list) else [own]) + [{"name": "main_street", "within": [CORNER[0], CORNER[1], ARM * 0.75]}]


def ways(theirs):
    """The school's lane, and the mile road as a town street where it comes out: a place for it, and the look."""
    if "school" not in BUILT or not os.path.exists(os.path.join(OUT, name_of("school") + ".tscn")):
        return []
    for w in theirs:
        if w["name"] == "col_-3_2":
            w["run"].insert(next(i for i, p in enumerate(w["run"]) if p[1] > SCHOOL[1]), list(SCHOOL))
            own = w.get("look", [])
            w["look"] = (own if isinstance(own, list) else [own]) + [{"name": "main_street", "within": [SCHOOL[0], SCHOOL[1], SCHOOL_ARM * 0.75]}]
    return [{"name": "oxgate_school_lane", "kind": "country", "run": [list(SCHOOL)] + [[PLACES["school"]["at"][0] * CELL + x, SCHOOL[1]] for x in (LANE_MID, LANE_END)], "lanes": 2, "speed": 8, "rank": 1}]


def marker_posts(ways):
    """The solid marker posts the game stands along country roads (mods/base/ways/ways_look.json, "country"; core/ways.gd, _along): each
    side, every 50 m counted afresh from each place of the road's line. A town street has none. [(x, z)]"""
    out = []
    for w in ways:
        if w["kind"] != "country":
            continue
        look = w.get("look", [])
        town = [q["within"] for q in (look if isinstance(look, list) else [look]) if isinstance(q, dict) and "within" in q]
        for a, b in zip(w["run"], w["run"][1:]):
            L = math.dist(a[:2], b[:2])
            u, m = ((b[0] - a[0]) / L, (b[1] - a[1]) / L), ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
            if not any(math.dist(m, t[:2]) < t[2] for t in town):
                out += [(a[0] + u[0] * d - u[1] * s, a[1] + u[1] * d + u[0] * s) for d in range(0, math.ceil(L), 50) for s in (-4.5, 4.5)]
    return out


def write(key):
    P, nm = PLACES[key], name_of(key)
    used = {m[1] for m in P["models"] + P.get("props", [])} | {b[0] for b in P.get("bays", [])}
    trees = [{"kind": "tree", "models": [m], "leaves": ["#5a8a4c", "#66944f", "#4f7e45"], "count": c, "area": list(a), "gap": g, "seed": 7 * k + len(key), "height": [6, 11], "clear": []}
             for k, (m, c, a, g) in enumerate(P["trees"])]
    out = ['[gd_scene format=3]', ''] + ['[ext_resource type="Script" path="res://core/blocks/%s.gd" id="%s"]' % (s, s) for s in ("block", "paint", "spawn")]
    out += ['[ext_resource type="PackedScene" path="res://mods/base/models/%s.glb" id="%s"]' % (m, m) for m in sorted(used)]
    out += ['', '[node name="%s" type="Node3D"]' % nm, 'script = ExtResource("block")', 'title = "%s"' % P["title"], 'ground_color = %s' % GRASS,
            'more = ' + json.dumps({"roads": False, "pavement_ring": False, "land_ground": True, "paint_reach": 50, "scatter": trees}),
            'metadata/_about = "A place on Oxgate\'s east side (docs/towns/oxgate_town.md). Written by tools/make_oxgate_east.py: do not edit by hand."',
            'metadata/ways = %s' % json.dumps([list(q[1:]) for q in P["drive"] + ([("Lane", *P["lane"])] if "lane" in P else []) if max(map(abs, q[1:])) >= ROAD]), '',      # (each way in off a road, for tools/oxgate_east.gd)
            '[node name="Paint" type="Node3D" parent="."]', '']
    if not P["models"]:
        out.insert(-3, 'metadata/open_ground = true')       # (no building with a door here, for the same check)
    for kind, colour in (("lawn", LAWN), ("yard", GRAVEL), ("drive", ASPHALT), ("walk", WALK)):
        for n, x0, z0, x1, z1 in P.get(kind, []):
            out += ['[node name="%s" type="Node3D" parent="Paint"]' % n, 'transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, %s, 0, %s)' % (round((x0 + x1) / 2, 2), round((z0 + z1) / 2, 2)),
                    'script = ExtResource("paint")', 'size = Vector2(%s, %s)' % (round(x1 - x0, 2), round(z1 - z0, 2)), 'color = %s' % colour, '']

    for n, colour, x0, z0, x1, z1, *st in P.get("marks", []) + [("Row%d%s" % (r + 1, "Bays" if q[4] else "Middle"), LINE_COLOUR, *q) for r, b in enumerate(P.get("bays", []))
                                                                if (key, r) in LINED for q in bay_lines(*b)]:
        out += ['[node name="%s" type="Node3D" parent="Paint"]' % n, 'transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, %s, 0, %s)' % (round((x0 + x1) / 2, 2), round((z0 + z1) / 2, 2)),
                'script = ExtResource("paint")', 'size = Vector2(%s, %s)' % (round(x1 - x0, 2), round(z1 - z0, 2)), 'color = %s' % colour]
        out += (['stripes = %s' % round(st[0][0], 3), 'stripe_width = %s' % round(st[0][1], 3)] if st and st[0] else []) + ['']

    def basis(deg, x, y, z):
        c, s = round(math.cos(math.radians(deg)), 5) + 0.0, round(math.sin(math.radians(deg)), 5) + 0.0
        return 'transform = Transform3D(%s, 0, %s, 0, 1, 0, %s, 0, %s, %s, %s, %s)' % (c, s, -s, c, x, y, z)
    out += ['[node name="Buildings" type="Node3D" parent="."]', '']
    for label, model, x, z, deg in P["models"]:
        out += ['[node name="%s" parent="Buildings" instance=ExtResource("%s")]' % (label, model), basis(deg, x, 0, z), 'metadata/pad = "%s"' % label.lower(),
                'metadata/doors = %s' % json.dumps([list(d) for d in P["doors"][label]]), 'metadata/height = %s' % round(box_of(model)[1][1], 1), 'metadata/walk_in = true', '']
    for label, model, x, z, deg in P.get("props", []):
        out += ['[node name="%s" parent="Buildings" instance=ExtResource("%s")]' % (label, model), basis(deg, x, 0, z), 'metadata/pad = false', '']
    out += ['[node name="Bays" type="Node3D" parent="."]', '']
    for n, (model, x, z) in enumerate(P.get("bays", [])):
        if (key, n) in LINED:
            continue                                        # (painted on the ground above)
        out += ['[node name="Row%d" parent="Bays" instance=ExtResource("%s")]' % (n + 1, model), basis(0, x, 0, z), 'metadata/pad = false', '']
    out += ['[node name="Vehicles" type="Node3D" parent="."]', '']
    for n, (kind, x, z, deg, colour) in enumerate(P.get("cars", [])):
        out += ['[node name="Car%d" type="Node3D" parent="Vehicles"]' % (n + 1), basis(deg, x, 0.3, z), 'script = ExtResource("spawn")', 'thing = "%s"' % kind, 'use_color = true', 'color = Color(%s, 1)' % colour, '']
    open(os.path.join(OUT, nm + ".tscn"), "w", encoding="utf-8", newline="\n").write("\n".join(out))


def painted():
    import oxgate_painted
    return oxgate_painted


def box_of(model):
    return painted().model(model)["box"]


# ---- the check: a car and a person let loose on each square, half a metre at a time --------------------------------
GRID = 0.5
MARK = lambda v: math.floor(v / GRID)


def fill(open_, starts):
    todo = [s for s in starts if s in open_]
    seen = set(todo)
    while todo:
        i, k = todo.pop()
        for q in ((i + 1, k), (i - 1, k), (i, k + 1), (i, k - 1)):
            if q in open_ and q not in seen:
                seen.add(q)
                todo.append(q)
    return seen


def spots(r):
    return {(i, k) for i in range(MARK(r[0]), MARK(r[2])) for k in range(MARK(r[1]), MARK(r[3]))}


def grown(taken, r):
    n = math.ceil(r / GRID)
    ring = [(a, b) for a in range(-n, n + 1) for b in range(-n, n + 1) if math.hypot(a, b) * GRID <= r]
    return {(i + a, k + b) for i, k in taken for a, b in ring}


def walls(P):
    """What stands in the square between knee and head height, on the half-metre net."""
    out = set()
    for m in P["models"] + P.get("props", []):
        for s in painted().shadow(painted().model(m[1])["solid"], 0.45, 1.75):
            q = [turn(m, *p) for p in s]
            for (ax, az), (bx, bz) in zip(q, q[1:] + q[:1]):
                for t in range(int(math.dist((ax, az), (bx, bz)) / 0.25) + 2):
                    f = t / (int(math.dist((ax, az), (bx, bz)) / 0.25) + 1)
                    out.add((MARK(ax + f * (bx - ax)), MARK(az + f * (bz - az))))
    return out


def corners_of(m):
    lo, hi = box_of(m[1])
    q = [turn(m, x, z) for x in (lo[0], hi[0]) for z in (lo[2], hi[2])]
    return min(p[0] for p in q), min(p[1] for p in q), max(p[0] for p in q), max(p[1] for p in q)


def check():
    import plan_oxgate_town as town
    bad, back, went, feet_of = [], {}, {}, {}
    theirs = [w for w in json.load(open(os.path.join(HERE, "..", "mods", "base", "maps", "region.json"), encoding="utf-8"))["ways"] if w["name"] in ("row_5_1", "col_-3_2")]
    for w in theirs:                                        # (the map as it was last written may hold them already)
        w["run"] = [p for p in w["run"] if math.dist(p[:2], SCHOOL) > 1]
        w["look"] = [q for q in w.get("look", []) if q["within"][:2] != list(SCHOOL)]
    posts = marker_posts(theirs + ways(theirs))
    sys.path.insert(0, HERE)
    import check_earth
    land = check_earth.Land(json.load(open(os.path.join(HERE, "..", "mods", "base", "maps", "region.json"), encoding="utf-8")))
    sloped = []                                             # rows of bays still a model on sloping ground: owed, one row at a time
    lit = json.load(open(os.path.join(HERE, "..", "mods", "base", "painted.json"), encoding="utf-8"))["models"]
    hit = lambda a, b: a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]
    side_at = {"w": lambda q, m: q[0] * GRID < GRID - m, "e": lambda q, m: q[0] * GRID >= m - GRID, "n": lambda q, m: q[1] * GRID < GRID - m, "s": lambda q, m: q[1] * GRID >= m - GRID}
    over = {"w": lambda q: (99, q[1]), "e": lambda q: (-100, q[1]), "n": lambda q: (q[0], 99), "s": lambda q: (q[0], -100)}      # the same spot's other side, in the square next door
    for key, P in PLACES.items():
        P = dict({"bays": [], "cars": [], "props": []}, **P)
        on_main, joins = "roads" not in P, P.get("joins", {})
        say = lambda text: bad.append("%s: %s" % (key, text))
        mx, mz = P["at"][0] * CELL, P["at"][1] * CELL
        for m in {m[1] for m in P["models"] + P["props"]} | {b[0] for b in P["bays"]}:
            if not os.path.exists(os.path.join(MODELS, m + ".glb")):
                say("no model " + m)
        for m in {m[1] for m in P["models"]}:                # its windows at night, near and far: core/block_scene.gd lights them from this file
            for name in (m, m + "_far"):
                if name == LEFT_DARK or not lit.get(name, {}).get("lit", {}).get("windows"):
                    say("no windows for %s in mods/base/painted.json (python tools/make_painted_json.py --add)" % name)
        solid = [(m[0], corners_of(m)) for m in P["models"] + P["props"]]
        south = P["at"][1] == 79                            # Main is on its south side, or its north
        lim = (-47.0, -47.0 if south else -39.0, 47.0, 39.0 if south else 47.0)
        if P["at"][0] == -49:                               # the mile road on its east
            lim = (lim[0], lim[1], 39.0, lim[3])
        if P["at"][0] == -48:
            lim = (-39.0, lim[1], lim[2], lim[3])
        if not on_main:
            lim = tuple(39.0 * k if s in P["roads"] else 47.0 * k for s, k in (("w", -1), ("n", -1), ("e", 1), ("s", 1)))
        for n, r in solid:
            if r[0] < lim[0] or r[1] < lim[1] or r[2] > lim[2] or r[3] > lim[3]:
                say("%s stands outside its lot" % n)
        for a in range(len(solid)):
            if any(hit(solid[a][1], b[1]) for b in solid[a + 1:]):
                say("two buildings in one place")
        rows = [(x - BAYS[m][1] / 2, z - BAYS[m][2] / 2, x + BAYS[m][1] / 2, z + BAYS[m][2] / 2) for m, x, z in P["bays"]]
        if any(hit(r, s) for r in rows for _, s in solid) or any(hit(a, b) for i, a in enumerate(rows) for b in rows[i + 1:]):
            say("a car park's bays lie under a building or each other")
        for n, ((m, x, z), r) in enumerate(zip(P["bays"], rows)):     # the ground under a row's lines, every half metre
            at = land.at((mx + x, mz + z))                  # (a model stands at the land under its middle)
            ground = [land.at((mx + r[0] + 0.5 * i, mz + r[1] + 0.5 * j)) for i in range(int((r[2] - r[0]) / 0.5) + 1) for j in range(int((r[3] - r[1]) / 0.5) + 1)]
            lines = ground if (key, n) in LINED else [at] * len(ground)        # (paint on the ground is at the ground's own height)
            sunk, raised = max(g - l for g, l in zip(ground, lines)), max(l - g for g, l in zip(ground, lines))
            if max(sunk, raised) > BAY_FALL:
                text = "the lines of the bays at (%.0f, %.0f) are up to %.2f m under the ground and %.2f m over it" % (x, z, sunk, raised)
                (say if (key, n) in TO_LINE else sloped.append)(text if (key, n) in TO_LINE else "%s: %s" % (key, text))
        paints = len(P["drive"]) + len(P.get("yard", [])) + len(P.get("lawn", [])) + len(P["walk"]) + len(P.get("marks", [])) + sum(len(bay_lines(*b)) for n, b in enumerate(P["bays"]) if (key, n) in LINED)
        if paints > PAINT_MOST:
            say("%d rectangles of paint, the ground draws %d" % (paints, PAINT_MOST))
        for n, b in enumerate(P["bays"]):                   # the stripes make the row's own bays, a line on each end
            for q in (bay_lines(*b) if (key, n) in LINED else []):
                if q[4]:
                    got, ends = stripe_bays(q)
                    want = BAYS[b[0]][0] // (2 if BAYS[b[0]][2] > 6 else 1)
                    if got != want or not ends:
                        say("the bays painted at (%.0f, %.0f) are %d across with %s on the far end, the row has %d" % (b[1], b[2], got, "a line" if ends else "no line", want))
        spaces = sum(BAYS[b[0]][0] for b in P["bays"])
        if spaces < P["need"]:
            say("%d spaces, it needs %d" % (spaces, P["need"]))
        if len(P["cars"]) > CARS_MOST:
            say("%d cars parked" % len(P["cars"]))
        for q in P["drive"]:                                # a drive's mouth runs on to the road's own edge: no marker post may stand there
            by = P["roads"] if not on_main else ("s" if south else "n") + {-49: "e", -48: "w"}.get(P["at"][0], "")
            m = [o + (math.copysign(50.0, v) if d in by and abs(v) >= ROAD else v) for v, o, d in zip(q[1:], (mx, mz, mx, mz), "wnes")]
            for p in posts:
                if m[0] - 0.3 < p[0] < m[2] + 0.3 and m[1] - 0.3 < p[1] < m[3] + 0.3:
                    say("a marker post stands in %s at (%.1f, %.1f)" % (q[0], *p))
        # a car, 2 m wide, from the road over asphalt and gravel, not through a bay row, a wall or a parked car
        wall = walls(P)
        lane = spots(P["lane"]) if "lane" in P else set()
        paved = lane.union(*(spots(q[1:]) for q in P["drive"] + P.get("yard", [])))
        parked = set().union(*(spots((c[1] - 1, c[2] - 1, c[1] + 1, c[2] + 1)) for c in P["cars"]))
        lanes = paved - grown(wall, 1.0) - set().union(*(spots(r) for r in rows)) - parked
        mile = {-49: 1, -48: -1}.get(P["at"][0], 0)         # the side the mile road runs along: east, west or neither
        edge = {q for q in lanes if q[1] * GRID * (1 if south else -1) > ROAD - 1.0 or q[0] * GRID * mile > ROAD - 1.0}
        if not on_main:
            edge = {q for s in P["roads"] for q in lanes if side_at[s](q, 49.0 if q in lane else ROAD - 1.0)} | {q for s, k in joins.items() for q in lanes if side_at[s](q, 50.0) and over[s](q) in went[k]}
        if not edge and P["drive"]:
            say("no way in from the road")
        # ...every drive far enough from the corner that the road has no kerb there, and each way in counted once
        for x, z in edge:
            d = (x * GRID + mx - CORNER[0], z * GRID + mz - CORNER[1])
            if min(abs(d[0]), abs(d[1])) < 5.5 and max(abs(d[0]), abs(d[1])) < ARM + 1.0:
                say("a drive comes in where the corner has its kerb")
                break
            if (x, z) not in lane and abs(x * GRID + mx - SCHOOL[0]) < 5.5 and abs(z * GRID + mz - SCHOOL[1]) < SCHOOL_ARM + 1.0:
                say("a drive comes in where the crossing has its kerb")
                break
        car = went[key] = fill(lanes, edge)
        for r, b in zip(rows, P["bays"]):
            sides = [spots((r[0], r[1] - 3.5, r[2], r[1] - 2.5)), spots((r[0], r[3] + 2.5, r[2], r[3] + 3.5))]
            got = [len(s & car) / len(s) for s in sides]
            if (min(got) if BAYS[b[0]][2] > 6 else max(got)) < 0.95:
                say("a row of bays at (%.0f, %.0f) cannot be driven to (%s)" % (b[1], b[2], ", ".join("%.0f%%" % (100 * g) for g in got)))
        for n, x0, z0, x1, z1 in P["drive"]:
            if len(spots((x0, z0, x1, z1)) & car) < 0.12 * len(spots((x0, z0, x1, z1))):
                say("%s is asphalt no car can get to" % n)
        # a person, from the road to every door of every building; no walk through a wall
        feet = spots((-50, -50, 50, 50)) - grown(wall, 0.3) - parked
        road = {q for q in feet if (q[1] * GRID > ROAD - 1 if south else q[1] * GRID < -ROAD + 1)}
        if not on_main:
            road = {q for s in P["roads"] for q in feet if side_at[s](q, 49.0)} | {q for s, k in joins.items() for q in feet if side_at[s](q, 50.0) and over[s](q) in feet_of[k]}
        seen = feet_of[key] = fill(feet, road)
        for n, *r in P["walk"]:                             # every walk is one a person can get to, from end to end
            whole = spots(r) - parked
            if len(whole - seen) > 0.35 * len(whole):
                say("%s is a walk nobody can walk" % n)
        for m in P["models"]:
            for d in P["doors"][m[0]]:
                x, z = turn(m, *d[:2])
                if (MARK(x), MARK(z)) not in seen:
                    say("nobody can walk to %s's door at (%.1f, %.1f)" % (m[0], x, z))
                if any(r[0] - 0.8 < x < r[2] + 0.8 and r[1] - 0.8 < z < r[3] + 0.8 for r in rows):
                    say("%s's door at (%.1f, %.1f) opens on a parking bay" % (m[0], x, z))
        # the students' path: 5 m of grass to anything built, driven on or parked (its walks may cross it)
        for _, line in town.PATHS[:2]:
            near = [p for p in line if abs(p[0] - mx) < 62]
            for r in [s for _, s in solid] + [q[1:] for q in P["drive"] + P.get("yard", [])]:
                w = (r[0] + mx - 7.0, r[1] + mz - 7.0, r[2] + mx + 7.0, r[3] + mz + 7.0)
                if any(w[0] < a[0] + (b[0] - a[0]) * t / 8 < w[2] and w[1] < a[1] + (b[1] - a[1]) * t / 8 < w[3] for a, b in zip(near, near[1:]) for t in range(9)):
                    say("something stands on the students' path")
                    break
        if on_main:
            front = P["models"][0]
            back[key] = (abs((front[3] + mz) - 7950.0), front[2] + mx)
        tris = sum(painted().model(m[1])["tris"] for m in P["models"] + P["props"]) + sum(painted().model(b[0])["tris"] for n, b in enumerate(P["bays"]) if (key, n) not in LINED)
        surf = sum(painted().model(m[1])["surfaces"] for m in P["models"] + P["props"]) + sum(1 for n, b in enumerate(P["bays"]) if (key, n) not in LINED)
        print("  %-8s %s: %d buildings, %d spaces (needs %d), %d cars parked, %d doors walked to; %d triangles in %d surfaces, %d paints" % (key, P["at"], len(P["models"]), spaces, P["need"],
              len(P["cars"]), sum(len(d) for d in P["doors"].values()), tris, surf, paints))
    # nothing mirrored: no two buildings the same way back from Main, or as far either side of the corner
    for a in back:
        for b in back:
            if a < b and abs(back[a][0] - back[b][0]) < 0.75 and abs(back[a][1] - back[b][1]) < 260:
                bad.append("%s and %s stand back from Main alike (%.1f m)" % (a, b, back[a][0]))
    for t in sloped:
        print("  OWED " + t + " (a model on the slope: not painted on the ground yet)")
    for t in bad:
        print("  FAULT " + t)
    if not BREAK:
        for key in BUILT:
            write(key)
    print("OXGATE_EAST: %s (%d places drawn, %d written%s; %d rows of bays painted on the ground, %d still a model on a slope)" % ("FAIL" if bad else "PASS", len(PLACES), len(BUILT),
          ", %d faults" % len(bad) if bad else "", len(LINED), len(sloped)))
    return not bad


if __name__ == "__main__":
    raise SystemExit(0 if check() else 1)
