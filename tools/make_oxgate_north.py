#!/usr/bin/env python3
"""Oxgate's north side, a piece at a time (docs/towns/oxgate_town.md, "The north side, the old village and the second corner").

Where every street, lot and shop is comes from the plan (tools/plan_oxgate_districts.py). Its lots are kept in
tools/oxgate_north_lots.json, because the plan reads the squares already in the game and would draw round these.
A piece is some streets, the squares they open and what stands there. A lot is built once the street it faces is.

Piece 1, the second corner: Station Street from the mile road down to the farm road, Corner Street from Spindle to
Thrush, and those two up to the mile road. Two old families own the four corner buildings. A grocer, a barber, a
cobbler and a bar rent them. Round them, people rent from Beepis, and what stands in a yard says who.
Station Street stops at the farm road until there is a station to go to.

Piece 2, west to Beamer Street: Corner Street goes on, with Mill, Heron, Carder, Loom, Canal and Bobbin Streets, the Mill
Street church hall, whose hall the co-op rents on weekdays, and the first houses on the mile road itself.

Piece 3, south to Cooper Street: Weft, Warp and Cooper Streets and the ends of the streets piece 2 began, the Warp Street bar,
the Beepis housing office, and the homes along the west mile road as far as Cooper Street. Mill Street stops short, at the works' trees.

Piece 4, over the mile road: Mill Street's north end and Plover Street round Mill Park (a ballfield, a shelter, a playground)
and Mill School, whose buses turn in off Plover Street and whose yard is behind it.

Piece 5, the rest of the straight streets over the mile road and east of Thrush Street: Finch, Reed, Wren and Wicket Streets, the
ends of Heron, Carder, Thrush and Corner Streets, and the west mile road's homes as far as Finch Street. Six of them stop in the
fields, as the plan has them.

Lots for a row of five stay grass until that model is painted (WAIT).

The farm road (farm_town_link in tools/make_region.py) crossed Station Street where the squares have no corner, so the
two could not have met. bend() takes it through the corner at (-7150, 6850).

    python tools/make_oxgate_north.py       writes the squares and checks them: OXGATE_NORTH: PASS or FAIL
    --break=air | overlap | door | drive | plain | dark | lamp | edge    made faults, each must FAIL (nothing is written)
After it: tools/make_region.py, then tools/oxgate_painted.py with this tool's squares (--names prints them; --arms the
crossings for tools/oxgate_north.gd).
"""
import json
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import oxgate_painted as P                                  # noqa: E402  (which painting each house wears, and what a model holds)
import oxgate_painted                                       # noqa: E402  (by its own name too: that is how oxgate_painted.py knows this maker dresses its blocks)

OUT = os.path.join(HERE, "..", "mods", "base", "blocks")
REGION = os.path.join(HERE, "..", "mods", "base", "maps", "region.json")
BREAK = next((a.split("=", 1)[1] for a in sys.argv[1:] if a.startswith("--break=")), "")
CELL, PAVE_IN, PAVE_OUT = 100.0, 39.0, 43.0
GRASS, PAVEMENT, ASPHALT = "Color(0.36, 0.42, 0.27, 1)", "Color(0.553, 0.553, 0.533, 1)", "Color(0.24, 0.24, 0.25, 1)"
GRAVEL, WALK = "Color(0.56, 0.54, 0.48, 1)", "Color(0.72, 0.7, 0.66, 1)"
CARS_MOST, PAINT_MOST, YARDS_MOST = 6, 40, 2                # a square's most: parked cars, painted rectangles, yard sets (ten surfaces each)
COLOURS = ["Color(0.75, 0.08, 0.1, 1)", "Color(0.15, 0.2, 0.38, 1)", "Color(0.88, 0.86, 0.8, 1)", "Color(0.55, 0.57, 0.6, 1)", "Color(0.2, 0.36, 0.22, 1)", "Color(0.62, 0.5, 0.3, 1)"]
TREES = {"models": ["models/tree_oak.glb", "models/tree_oak.glb", "models/tree_poplar.glb"], "leaves": ["#5a8a4c", "#66944f", "#4f7e45"], "height": [7.0, 11.0]}

# ---- the pieces ---------------------------------------------------------------------------------------------------------
# streets: name -> its run in corners of the squares (corner (i, j) is at ((i - 0.5) * 100, (j - 0.5) * 100)).
PIECES = {
    1: {"streets": {"Station Street": [[-71, 64], [-71, 69]], "Corner Street": [[-73, 65], [-69, 65]], "Spindle Street": [[-73, 64], [-73, 65]], "Thrush Street": [[-69, 64], [-69, 65]]},
        "squares": [(i, j) for j in (64, 65) for i in range(-73, -69)] + [(i, j) for j in (66, 67, 68) for i in (-72, -71) if (i, j) != (-71, 68)]},
    2: {"streets": {"Corner Street": [[-78, 65], [-69, 65]], "Mill Street": [[-74, 64], [-74, 67]], "Spindle Street": [[-73, 64], [-73, 67]], "Heron Street": [[-75, 64], [-75, 65]],
                    "Carder Street": [[-77, 64], [-77, 66]], "Beamer Street": [[-78, 64], [-78, 66]], "Loom Street": [[-76, 66], [-76, 67]], "Canal Street": [[-78, 66], [-74, 66]], "Bobbin Street": [[-76, 67], [-73, 67]]},
        "squares": [(i, j) for j in (64, 65) for i in range(-79, -73)] + [(i, 66) for i in range(-78, -72)] + [(i, 67) for i in (-76, -75, -74)]},
    3: {"streets": {"Weft Street": [[-78, 69], [-71, 69]], "Warp Street": [[-80, 68], [-76, 68]], "Cooper Street": [[-80, 70], [-74, 70]], "Canal Street": [[-80, 66], [-74, 66]],
                    "Beamer Street": [[-78, 64], [-78, 70]], "Loom Street": [[-76, 66], [-76, 70]], "Mill Street": [[-74, 64], [-74, 71]], "Spindle Street": [[-73, 64], [-73, 69]]},
        "squares": [(i, j) for j in (64, 65) for i in (-81, -80)] + [(i, 66) for i in (-81, -80, -79)] + [(i, 67) for i in (-81, -80, -79, -78, -77, -73)] + [(i, 68) for i in range(-81, -72)]
                   + [(i, 69) for i in range(-81, -71)] + [(i, 70) for i in range(-80, -73)]},
    4: {"streets": {"Mill Street": [[-74, 61], [-74, 71]], "Plover Street": [[-74, 61], [-70, 61], [-70, 64]]},
        "squares": [(i, 60) for i in range(-74, -70)] + [(i, j) for j in (61, 62, 63) for i in range(-75, -69)]},
    5: {"streets": {"Finch Street": [[-80, 62], [-74, 62]], "Reed Street": [[-79, 61], [-77, 61]], "Wren Street": [[-70, 61], [-65, 61]], "Wicket Street": [[-67, 61], [-67, 65]],
                    "Heron Street": [[-75, 61], [-75, 65]], "Carder Street": [[-77, 59], [-77, 66]], "Thrush Street": [[-69, 59], [-69, 65]], "Corner Street": [[-78, 65], [-65, 65]]},
        "squares": [(-81, j) for j in (61, 62, 63)] + [(i, j) for j in (61, 62, 63) for i in range(-80, -75)] + [(-79, 60), (-78, 60), (-77, 60), (-78, 59), (-77, 59)]
                   + [(-70, 59), (-69, 59)] + [(i, 60) for i in range(-70, -65)] + [(i, j) for j in (61, 62, 63, 64, 65) for i in range(-69, -65)]},
}
DEAD_ENDS = [(-7450.0, 7050.0), (-7950.0, 6050.0), (-7750.0, 5850.0), (-7550.0, 6050.0), (-6950.0, 5850.0), (-6550.0, 6050.0), (-6550.0, 6450.0)]                             # where the plan stops a street on purpose
BUILT = 4                                                   # the pieces that are in the game; --pieces=N to look at more or fewer
ONLY = next((int(a.split("=", 1)[1]) for a in sys.argv[1:] if a.startswith("--pieces=")), BUILT)
PIECES = {n: p for n, p in PIECES.items() if n <= ONLY}
if BREAK == "air":
    PIECES[max(n for n, p in PIECES.items() if "Corner Street" in p["streets"])]["streets"]["Corner Street"][1] = [-70, 65]     # stops a square short of Thrush Street
STREETS = {}
for piece in PIECES.values():
    STREETS.update(piece["streets"])
SQUARES = [k for piece in PIECES.values() for k in piece["squares"]]
MILE = {"row_4_1": ("z", 6350.0), "col_-5_1": ("x", -8050.0)}                                  # roads of the map's own with houses along them: a footpath, no kerb and no lamps
PATH_IN, PATH_OUT = 40.4, 42.0                              # that footpath, from the square's middle
WAIT = {"row"}                    # their painted models are being made: whole ground until then
# The mile road and the farm road are ways: a square beside one draws no pavement along it, and nothing stands within `clear` of its middle.
WAYS = {"row_4_1": 9.0, "farm_town_link": 9.0, "farm_town_street_ew": 9.0, "farm_town_street_ns": 9.0, "col_-5_1": 9.0, "col_-4_2": 14.0}

# ---- the homes: kind -> [(model, how often, the front doors' places across it)] ------------------------------------------
HOMES = {"house": [("kit_shotgun_house", 5, [0.95]), ("kit_gable_cottage", 4, [1.6]), ("kit_bungalow", 3, [1.7]), ("kit_cape_cod", 2, [0.0])],
         "big house": [("kit_foursquare", 3, [1.95]), ("kit_victorian_frame", 2, [-1.1])],
         "fourplex": [("oxgate_fourplex", 1, [-1.7])],
         "duplex": [("mill_glebe_duplex", 3, [-4.35, 4.35]), ("damhead_hillside_duplex", 2, [-3.0, 3.0])]}
IN_IT = {"house": 1, "big house": 1, "duplex": 2, "fourplex": 4, "row": 5, "country house": 1}
# Who rents it: (how often, cars, what stands behind).
FOLK = [("a widow", 3, [], ["kit_backyard_a", "kit_shed"]), ("a family", 4, ["base:sedan"], ["kit_backyard_c"]), ("a line worker", 5, ["base:pickup"], ["kit_garage"]),
        ("two sisters", 2, ["base:sedan"], ["kit_shed"]), ("nobody since spring", 1, [], ["kit_shed"]), ("a man who mends mowers", 2, ["base:pickup"], ["kit_shed", "kit_garage"]),
        ("a night shift", 3, ["base:sedan"], [])]

# ---- the shops and their yards: (name, model, x, z, the way it faces in degrees: 0 south, 90 east, 180 north, tall) ------------------
# Blocks of flats stand here too. Each is wider than its drawn lot and takes the lot next door as well: name -> the homes in it.
FLATS = {"OldMill": 40, "OldHospital": 40, "WeftFlats": 24, "BeamerFlats": 24, "SpindleFlats": 24, "OldSchool": 20}
SHOPS = [("OldMill", "oxgate_mill_flats", -7601.7, 6982.8, 180, 25.0), ("OldHospital", "oxgate_old_hospital_flats", -7284.0, 6818.4, 0, 22.9), ("WeftFlats", "kit_garden_flats", -7309.6, 6872.0, 180, 13.3),
         ("OldSchool", "oxgate_school_flats", -7482.8, 6893.0, 90, 14.4), ("BeamerFlats", "kit_garden_flats_b", -7871.6, 6890.0, 90, 11.9), ("SpindleFlats", "kit_garden_flats", -7371.6, 6796.0, 90, 13.3),
         ("MillSchool", "oxgate_mill_school", -7113.0, 6223.0, 0, 25.8),
         ("ChurchHall", "oxgate_mill_church_hall", -7480.2, 6609.0, 90, 9.6),
         ("Grocer", "oxgate_second_corner_grocer", -7128.0, 6429.2, 0, 13.5), ("Barber", "oxgate_second_corner_barber", -7168.8, 6431.5, 0, 10.8),
         ("Cobbler", "oxgate_second_corner_cobbler", -7168.0, 6467.0, 90, 9.3), ("Tavern", "oxgate_second_corner_bar", -7131.6, 6468.8, -90, 9.1),
         ("WarpBar", "kit_corner_tavern", -7867.3, 6768.3, 90, 10.0), ("HousingOffice", "oxgate_housing_office", -7427.5, 6869.0, 180, 8.7), ("BinsWarp", "kit_dumpster_pen", -7880.0, 6780.0, 180, 0),
         ("BinsGrocer", "kit_dumpster_pen", -7112.0, 6411.0, 90, 0), ("BinsTavern", "kit_dumpster_pen", -7117.0, 6483.0, 90, 0)]
NO_WINDOWS = ("oxgate_playground", "oxgate_picnic", "oxgate_ballfield", "kit_park_shelter", "kit_shed", "kit_garage", "kit_bay_row", "kit_compost_bins", "kit_backyard", "kit_dumpster", "tree_")      # nothing here to light (kit_garage's one window has nobody behind it)
STAIRS = [(-27.0, 7.0), (-9.0, 7.0), (9.0, 7.0), (27.0, 7.0)]
DOOR_AT = {"MillSchool": [(-7.0, 14.0)], "ChurchHall": [(-6.2, 16.2)], "OldMill": [(23.0, 16.0)], "OldHospital": [(0.0, 19.6)], "OldSchool": [(0.0, 20.0)], "WeftFlats": STAIRS, "BeamerFlats": STAIRS, "SpindleFlats": STAIRS}                      # a front door that is not in the middle: in the model's own metres (the shops' are on their corners)
# car parks: (name, box, bays: (x, z, the way their mouth faces), the way in: its box, lamps [(x, z)], cars [(thing, x, z)])
PARKS = [("ParkLot", (-7326.0, 6280.0, -7280.0, 6316.0), [(-7303.0, 6283.0, 0), (-7303.0, 6313.0, 180)], (-7323.0, 6316.0, -7317.0, 6345.6), (-7282.0, 6298.0), [("base:sedan", -7308.4, 6283.0), ("base:pickup", -7292.2, 6283.0)]),
         ("BusLoop", (-7146.0, 6250.0, -7061.0, 6258.0), [], (-7061.0, 6250.5, -7057.0, 6257.5), (-7090.0, 6260.0), []),
         ("SchoolLot", (-7146.0, 6280.0, -7066.0, 6316.0), [(-7117.8, 6283.0, 0), (-7085.3, 6283.0, 0), (-7117.8, 6313.0, 180), (-7085.3, 6313.0, 180)], (-7066.0, 6295.0, -7057.0, 6301.0), (-7144.0, 6298.0), [("base:sedan", -7123.2, 6283.0), ("base:sedan", -7101.6, 6283.0), ("base:pickup", -7090.7, 6283.0), ("base:sedan", -7079.9, 6313.0)]),
         ("OldMillLot", (-7640.0, 6997.0, -7552.0, 7016.0), [(-7618.0, 7000.0, 0), (-7585.4, 7000.0, 0), (-7618.0, 7013.0, 180), (-7585.4, 7013.0, 180)], (-7559.5, 6957.0, -7553.5, 6997.0), (-7638.0, 7006.5), [("base:sedan", -7607.2, 7000.0), ("base:pickup", -7588.1, 7000.0), ("base:sedan", -7623.4, 7013.0)]),
         ("OldHospitalLot", (-7316.0, 6779.0, -7245.0, 6797.5), [(-7298.0, 6781.9, 0), (-7265.6, 6781.9, 0), (-7298.0, 6794.6, 180), (-7265.6, 6794.6, 180)], (-7251.5, 6797.5, -7245.5, 6843.0), (-7314.0, 6788.3), [("base:sedan", -7270.9, 6781.9), ("base:sedan", -7300.7, 6794.6)]),
         ("WeftLot", (-7346.0, 6882.0, -7262.0, 6896.0), [(-7328.0, 6893.1, 180), (-7295.6, 6893.1, 180)], (-7271.0, 6857.0, -7265.0, 6882.0), (-7264.0, 6889.0), [("base:sedan", -7325.4, 6893.1), ("base:pickup", -7290.2, 6893.1)]),
         ("OldSchoolLot", (-7519.0, 6866.0, -7504.0, 6935.0), [(-7516.1, 6884.0, 90), (-7516.1, 6916.5, 90)], (-7504.0, 6926.0, -7457.0, 6932.0), (-7510.0, 6867.5), [("base:sedan", -7516.1, 6878.7), ("base:pickup", -7516.1, 6924.6)]),
         ("BeamerLot", (-7895.5, 6855.0, -7880.5, 6935.0), [(-7892.6, 6872.0, 90), (-7892.6, 6904.4, 90)], (-7880.5, 6928.5, -7857.0, 6934.5), (-7888.0, 6856.5), [("base:sedan", -7892.6, 6869.4), ("base:sedan", -7892.6, 6915.2)]),
         ("SpindleLot", (-7402.0, 6752.0, -7387.0, 6832.0), [(-7399.1, 6775.0, 90), (-7399.1, 6807.4, 90)], (-7387.0, 6752.0, -7357.0, 6757.5), (-7394.0, 6830.5), [("base:pickup", -7399.1, 6772.4), ("base:sedan", -7399.1, 6799.4)]),
         ("WarpLot", (-7908.0, 6762.0, -7884.0, 6796.0), [(-7905.0, 6779.2, 90)], (-7896.0, 6757.0, -7890.0, 6762.0), (-7886.0, 6779.0), [("base:pickup", -7905.0, 6771.0), ("base:sedan", -7905.0, 6784.5)]),
         ("HousingLot", (-7439.0, 6886.0, -7400.0, 6916.0), [(-7420.0, 6889.2, 0), (-7420.0, 6912.8, 180)], (-7443.0, 6897.6, -7439.0, 6904.0), (-7402.0, 6901.0), [("base:van", -7409.2, 6889.2), ("base:van", -7414.6, 6889.2), ("base:sedan", -7428.1, 6912.8)]),
         ("ChurchLot", (-7542.0, 6586.0, -7499.0, 6632.0), [(-7522.0, 6589.2, 0), (-7522.0, 6606.4, 180), (-7522.0, 6628.8, 180)], (-7504.8, 6632.0, -7499.4, 6643.0), (-7540.0, 6612.0), [("base:sedan", -7529.6, 6589.2), ("base:pickup", -7518.8, 6628.8)]),
         ("GrocerLot", (-7100.0, 6408.0, -7064.0, 6436.0), [(-7082.0, 6411.0, 0), (-7082.0, 6428.5, 180)], (-7098.8, 6436.0, -7092.8, 6443.0), (-7066.0, 6419.0), [("base:sedan", -7072.0, 6411.0), ("base:pickup", -7088.2, 6411.0), ("base:sedan", -7077.4, 6428.5)]),
         ("TavernLot", (-7106.0, 6461.0, -7068.0, 6498.0), [(-7086.0, 6465.0, 0), (-7086.0, 6494.8, 180)], (-7105.0, 6457.0, -7099.0, 6461.0), (-7070.0, 6480.0), [("base:pickup", -7078.0, 6494.8)]),
         ("CobblerYard", (-7196.0, 6496.0, -7161.0, 6530.0), [(-7178.6, 6499.2, 0), (-7178.6, 6526.6, 180)], (-7161.0, 6508.0, -7157.0, 6514.0), (-7194.0, 6513.0), [("base:sedan", -7170.4, 6499.2), ("base:pickup", -7186.6, 6526.6)])]
# the grocer's van gets from the car park to his back door, the bar's beer from its car park
YARDS = [("WarpYard", (-7884.0, 6763.0, -7873.0, 6782.0), GRAVEL), ("GrocerYard", (-7138.0, 6407.0, -7100.0, 6417.0), GRAVEL), ("TavernYard", (-7124.0, 6475.0, -7106.0, 6487.0), GRAVEL), ("CobblerBack", (-7180.0, 6474.0, -7170.0, 6496.0), GRAVEL)]
# what stands in a park, once its painted model is here (until then nothing does): (name, model, x, z, deg)
FURNITURE = [(n, m, x, z, d) for n, m, x, z, d in [
    ("Backstop", "oxgate_ballfield_backstop", -7319.0, 6201.0, 45), ("StandFirst", "oxgate_ballfield_bleachers", -7301.0, 6191.5, 0), ("StandThird", "oxgate_ballfield_bleachers", -7331.0, 6221.0, 90),
    ("DugoutFirst", "oxgate_ballfield_dugout", -7299.5, 6197.6, 0), ("DugoutThird", "oxgate_ballfield_dugout", -7324.0, 6219.0, 90), ("Scoreboard", "oxgate_ballfield_scoreboard", -7252.0, 6262.0, 225),
    ("Shelter", "kit_park_shelter", -7190.0, 6208.0, 0), ("Playground", "oxgate_playground", -7216.0, 6224.0, 0), ("TableA", "oxgate_picnic_table", -7207.0, 6231.5, 20), ("TableB", "oxgate_picnic_table", -7176.5, 6214.0, 75),
    ("TableC", "oxgate_picnic_table", -7139.0, 6175.0, 10), ("TableD", "oxgate_picnic_table", -7133.5, 6173.6, -15)] if P.has(m + "_painted")]
DIRT, SAND = "Color(0.6, 0.45, 0.31, 1)", "Color(0.76, 0.69, 0.52, 1)"
YARDS += [("Baseline1", (-7320.0, 6200.0, -7293.0, 6207.0), DIRT), ("Baseline2", (-7320.0, 6207.0, -7313.0, 6227.0), DIRT), ("Baseline3", (-7313.0, 6220.0, -7293.0, 6227.0), DIRT), ("Baseline4", (-7300.0, 6207.0, -7293.0, 6220.0), DIRT),
          ("Mound", (-7308.0, 6212.0, -7305.0, 6215.0), DIRT), ("FoulLine1", (-7293.0, 6203.9, -7246.0, 6204.05), WALK), ("FoulLine2", (-7316.05, 6227.0, -7315.9, 6272.0), WALK),
          ("PlaySand", (-7223.0, 6219.0, -7209.0, 6229.0), SAND), ("ParkPath1", (-7280.0, 6290.0, -7232.0, 6292.0), WALK), ("ParkPath2", (-7234.0, 6240.0, -7232.0, 6290.0), WALK), ("ParkPath3", (-7234.0, 6238.0, -7146.0, 6240.0), WALK),
          ("ParkPath4", (-7191.0, 6212.6, -7189.0, 6238.0), WALK), ("ParkPath5", (-7217.0, 6229.0, -7215.0, 6238.0), WALK), ("ParkPath6", (-7148.0, 6202.0, -7146.0, 6238.0), WALK),
          ("StandPath1", (-7337.0, 6186.0, -7296.0, 6188.0), WALK), ("StandPath2", (-7337.0, 6188.0, -7335.0, 6284.0), WALK), ("StandPath3", (-7335.0, 6282.0, -7326.0, 6284.0), WALK),
          ("SchoolYard", (-7148.0, 6178.0, -7104.0, 6202.0), ASPHALT), ("SchoolFront", (-7146.0, 6241.0, -7083.0, 6250.0), WALK), ("BusLink", (-7146.0, 6258.0, -7140.0, 6280.0), ASPHALT)]
# where people walk in a square no street passes: along the park's paths, and back (the ballfield's goes on through its car park, clear of the bays, to the park's)
WALKS = {(-73, 62): [(-7336.0, 6248.0), (-7336.0, 6187.0), (-7298.0, 6187.0)], (-72, 62): [(-7233.0, 6248.0), (-7233.0, 6239.0), (-7152.0, 6239.0)], (-73, 63): [(-7336.0, 6252.0), (-7336.0, 6283.0), (-7324.0, 6283.0), (-7324.0, 6291.0), (-7252.0, 6291.0)], (-72, 63): [(-7248.0, 6291.0), (-7233.0, 6291.0), (-7233.0, 6252.0)]}
OPEN = [(-7322.0, 6198.0, -7246.0, 6274.0)]                 # the ballfield: no trees
BAYS = "kit_bay_row_single_12"
# the allotments behind Corner Street, in from the mile road: the people in the flats grow what they eat. (name, the beds, what stands there)
SOIL = "Color(0.3, 0.235, 0.17, 1)"
PLOTS = [("AllotmentsWest", [(-7296.0, 6364.0, -7291.5, 6379.0), (-7289.0, 6363.0, -7285.0, 6374.0), (-7281.5, 6366.0, -7276.0, 6384.0), (-7262.0, 6363.5, -7257.0, 6381.0), (-7246.0, 6368.0, -7236.0, 6373.0), (-7246.0, 6375.5, -7236.0, 6381.0)],
          [("kit_shed", -7270.0, 6381.0, 180), ("kit_compost_bins", -7287.0, 6383.0, 0), ("kit_shed", -7230.0, 6364.5, 90)]),
         ("AllotmentsEast", [(-7088.0, 6364.0, -7074.0, 6369.0), (-7085.0, 6372.0, -7074.0, 6376.5), (-7068.0, 6363.0, -7063.0, 6381.0), (-7046.0, 6366.0, -7041.5, 6388.0), (-7038.0, 6370.0, -7033.0, 6385.0)],
          [("kit_shed", -7054.5, 6386.0, 0), ("kit_compost_bins", -7059.0, 6370.0, 90)])]


# ---- geometry -------------------------------------------------------------------------------------------------------------
def spun(x, z, deg):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return c * x + s * z, -s * x + c * z


def file_of(kit):
    """The file a kit model is measured by: its first painting, or itself."""
    return kit + "_painted" if P.has(kit + "_painted") else kit


def box_of(kit, x, z, deg):
    lo, hi = P.model(file_of(kit))["box"]
    q = [spun(a, b, deg) for a in (lo[0], hi[0]) for b in (lo[2], hi[2])]
    return x + min(p[0] for p in q), z + min(p[1] for p in q), x + max(p[0] for p in q), z + max(p[1] for p in q)


def hit(a, b, by=0.05):
    return a[0] < b[2] - by and b[0] < a[2] - by and a[1] < b[3] - by and b[1] < a[3] - by


def square_of(x, z):
    return math.floor(x / CELL + 0.5), math.floor(z / CELL + 0.5)


def corner(p):
    return (p[0] - 0.5) * CELL, (p[1] - 0.5) * CELL


CROSSING = {"farm_town_link": [(-7105.0, 6813.0), (-7150.0, 6850.0), (-7193.7, 6912.5), (-7237.5, 6975.0)]}      # (their squares go on carry_ways in tools/map_sections.json)
BEND = [[-7105.0, 6813.0], [-7150.0, 6850.0], [-7193.7, 6912.5]]       # (the first opens its corner with Station Street past 50 degrees, tools/check_section.py R2; the last so that no two places are over 150 m apart, tools/check_ways.py)


def bend(ways, before=False):
    """The farm road through the corner where Station Street comes down to it, so the two meet. `before`: though no square is written yet."""
    for w in ways:
        if w["name"] == "farm_town_link" and (before or cells()) and BEND[1] not in w["run"]:
            w["run"][1:3] = BEND


def streets(mile=False):
    """[(name, a, b)] in metres; `mile`: the mile road too, along the squares that are here."""
    out = [(n, corner(p), corner(q)) for n, r in STREETS.items() for p, q in zip(r, r[1:])]     # (a street that turns is two of them)
    if mile:
        for n, (axis, v) in MILE.items():
            i, j = (0, 1) if axis == "z" else (1, 0)
            along = [k[i] * CELL for k in SQUARES if abs(abs(k[j] * CELL - v) - 50) < 1]
            if along:
                lo, hi = min(along) - 50, max(along) + 50
                out.append((n, (lo, v), (hi, v)) if axis == "z" else (n, (v, lo), (v, hi)))
    return out


SIDES = {"w": (-50, 0), "e": (50, 0), "n": (0, -50), "s": (0, 50)}


def mile_sides(k):
    """The sides of a square a road of the map's own runs along: {"n": its name}."""
    return {s: n for s, (dx, dz) in SIDES.items() for n, (axis, v) in MILE.items() if abs((k[0] * CELL + dx if axis == "x" else k[1] * CELL + dz) - v) < 1 and (dx if axis == "x" else dz)}


def posts():
    """The marker posts every country road has, one in the middle of each square's side: no drive or door opens on one."""
    return [(z_ if axis == "x" else n * CELL, n * CELL if axis == "x" else z_) for axis, v in MILE.values() for n in range(-90, 80) for z_ in (v - 4.4, v + 4.4)]


def through(k):
    """The roads of the map's own that cross a square: [(a place, how far from its middle to keep clear)], a place every 4 m."""
    out = []
    for n, run in CROSSING.items():
        for a, b in zip(run, run[1:]):
            m = max(1, int(math.dist(a, b) / 4))
            out += [((a[0] + (b[0] - a[0]) * t / m, a[1] + (b[1] - a[1]) * t / m), WAYS[n]) for t in range(m + 1)]
    return [q for q in out if square_of(*q[0]) == k and k in SQUARES]


def side_streets(k):
    """The sides of a square a street of ours runs along: {"w": the street's name, ...}."""
    x, z, out = k[0] * CELL, k[1] * CELL, {}
    for s, (dx, dz) in {"w": (-50, 0), "e": (50, 0), "n": (0, -50), "s": (0, 50)}.items():
        for n, a, b in streets():
            if min(a[0], b[0]) <= x + dx <= max(a[0], b[0]) and min(a[1], b[1]) <= z + dz <= max(a[1], b[1]):
                out[s] = n
    return out


# ---- what stands where ----------------------------------------------------------------------------------------------------
def on_street(x, z, by, but=""):
    """Is a place within `by` of the middle of a street of ours (not `but`)?"""
    return any((n, c, d) != but and min(c[0], d[0]) - by < x < max(c[0], d[0]) + by and min(c[1], d[1]) - by < z < max(c[1], d[1]) + by for n, c, d in streets())


def homes():
    """Every lot whose street is built: [{"who", "model", "at", "deg", "box", "drive", "walks", "cars", "yard"}]."""
    out, taken = [], [(p[3][0], p[3][1] - 1, p[3][2], p[3][3] + 1) for p in PARKS] + [(lambda b, g: (b[0] - g, b[1] - g, b[2] + g, b[3] + g))(box_of(m, x, z, d), 2.0 if name in FLATS else 0) for name, m, x, z, d, _ in SHOPS] + [p[1] for p in PARKS if square_of((p[1][0] + p[1][2]) / 2, p[1][1] + 9) in SQUARES] + [y[1] for y in YARDS] + [box_of(m, x, z, d) for _, m, x, z, d in FURNITURE] + [b for p in PLOTS for b in p[1]]
    skipped = {}
    last = {}
    road = [q for k in SQUARES for q in through(k)]
    lots = []
    for l in json.load(open(os.path.join(HERE, "oxgate_north_lots.json"), encoding="utf-8"))["lots"]:
        if l["kind"] == "apartments":                       # the painted flats are wider than their lots: where FLATS has none, two fourplexes
            a, b, c, d = l["lot"]
            half = lambda p, q: [(p[0] + q[0]) / 2, (p[1] + q[1]) / 2]
            lots += [dict(l, kind="fourplex", lot=q, n=len(lots) + e) for e, q in ((0, [a, half(a, b), half(c, d), d]), (900, [half(a, b), b, c, half(c, d)]))]
        else:
            lots.append(dict(l, n=len(lots)))
    for l in lots:
        n = l["n"]
        a, b, c = l["lot"][0], l["lot"][1], l["lot"][2]
        near = lambda s: all(min(s[1][0], s[2][0]) - 12 <= p[0] <= max(s[1][0], s[2][0]) + 12 and min(s[1][1], s[2][1]) - 12 <= p[1] <= max(s[1][1], s[2][1]) + 12 for p in (a, b))
        run = next((s for s in sorted(streets(True), key=lambda s: not near(s)) if s[0] == l["street"]), None)
        if square_of(*l["house"]) not in SQUARES:
            continue
        if not run:
            skipped["on a street a later piece brings"] = skipped.get("on a street a later piece brings", 0) + 1
            continue
        w, deep = math.dist(a, b), math.dist(b, c)
        u, v = ((b[0] - a[0]) / w, (b[1] - a[1]) / w), ((c[0] - b[0]) / deep, (c[1] - b[1]) / deep)
        if min(abs(v[0]), abs(v[1])) < 0.05:                # (the plan rounds a bent street's corners: its lots a hair off square)
            u, v = (float(round(u[0])), float(round(u[1]))), (float(round(v[0])), float(round(v[1])))
        (sx0, sz0), (sx1, sz1) = run[1], run[2]
        if any(not (min(sx0, sx1) - 12 <= p[0] <= max(sx0, sx1) + 12 and min(sz0, sz1) - 12 <= p[1] <= max(sz0, sz1) + 12) for p in (a, b)):
            skipped["on a stretch of street a later piece brings"] = skipped.get("on a stretch of street a later piece brings", 0) + 1
            continue
        if l["kind"] in WAIT:
            skipped[l["kind"]] = skipped.get(l["kind"], 0) + 1
            continue
        rnd = random.Random("%s %d" % (l["street"], n))
        at = lambda s, t: (a[0] + u[0] * s + v[0] * t, a[1] + u[1] * s + v[1] * t)
        deg = round(math.degrees(math.atan2(-v[0], -v[1])))
        hand = 1 if spun(1, 0, deg)[0] * u[0] + spun(1, 0, deg)[1] * u[1] > 0 else -1       # the model's +X runs along the lot, or against it
        span = lambda m: (P.model(file_of(m))["box"][0], P.model(file_of(m))["box"][1])
        free = [n * 0.5 for n in range(int(w * 2) + 1) if not on_street(*at(n * 0.5, 14.0), 11.4, run)]     # a corner lot gives up what the other street's pavement takes
        if not free or free[-1] - free[0] < 9.5:
            skipped["too narrow beside a street"] = skipped.get("too narrow beside a street", 0) + 1
            continue
        w0, w1 = free[0], min(free[-1], w)
        fit = [q for q in HOMES[l["kind"]] if w1 - w0 - (span(q[0])[1][0] - span(q[0])[0][0]) >= 4.2 and q[0] != last.get((l["street"], deg))]
        kind = l["kind"] if fit else "house"
        fit = fit or [("kit_shotgun_house", 1, [0.95])]     # a lot too narrow for its own kind still takes one narrow house
        model, _, doors = rnd.choices(fit, [q[1] for q in fit])[0]
        last[(l["street"], deg)] = model
        lo, hi = span(model)
        left = math.dist(l["house"], at(0, 0)) < math.dist(l["house"], at(w, 0))            # the plan's own side for the drive
        x0, x1 = (lo[0], hi[0]) if hand > 0 else (-hi[0], -lo[0])
        kerb = (50.0 - PATH_IN if l["street"] in MILE else 11.0) - abs((a[0] - sx0) * v[0] + (a[1] - sz0) * v[1])       # the pavement's inner edge, in the lot
        front = max(kerb + 1.9, round((l["house"][0] - a[0]) * v[0] + (l["house"][1] - a[1]) * v[1] - 6.0, 1))
        t = front + hi[2]
        for left in (left, not left):
            s = w0 + 0.6 - x0 if left else w1 - 0.6 - x1
            d0, d1 = (s + x1 + 0.6, w1 - 0.4) if left else (w0 + 0.4, s + x0 - 0.6)
            mid = (d0 + d1) / 2
            if l["street"] not in MILE or not any(math.dist(at(mid, -5.6), q) < 2.6 or math.dist(at(s + hand * d, -5.6), q) < 1.2 for q in posts() for d in doors):
                break                                       # (a marker post in the way: the drive goes to the other side)
        d0, d1 = max(d0, mid - 1.6), min(d1, mid + 1.6)
        who, _, cars, yard = rnd.choices(FOLK, [f[1] for f in FOLK])[0]
        back = t - lo[2]                                    # the house's back wall, from the street
        h = {"who": who, "model": model, "at": at(s, t), "deg": deg, "kind": kind, "street": l["street"], "box": box_of(model, *at(s, t), deg), "yard": [], "cars": []}
        lay = lambda s0, t0, s1, t1: (lambda p, q: (min(p[0], q[0]), min(p[1], q[1]), max(p[0], q[0]), max(p[1], q[1])))(at(s0, t0), at(s1, t1))
        end = back + 1.0 if "kit_garage" in yard else front + 9.0
        if "kit_garage" in yard:
            g = P.model(file_of("kit_garage"))["box"]
            if end + g[1][2] - g[0][2] < deep - 1:
                h["yard"].append(("kit_garage", at(mid, end + g[1][2]), deg))
        else:
            end = front + (9.0 if cars else 7.0)
        h["drive"] = lay(d0, kerb - (5.2 if l["street"] in MILE else 0), d1, end)
        h["walks"] = [lay(s + hand * d - 0.6, kerb, s + hand * d + 0.6, front + 0.4) for d in doors]
        h["doors"] = [lay(s + hand * d - 0.5, min(0.0, kerb), s + hand * d + 0.5, front - 0.1) for d in doors]       # the way in, kept clear
        if cars:
            h["cars"].append((cars[0], at(mid, max(front + 3.4, kerb + 3.5)), deg))
        for y in yard:
            if y == "kit_garage":
                continue
            g = P.model(file_of(y))["box"]
            r = max(g[1][0], -g[0][0]) + 0.3
            s_, t_ = (w0 + r if not left else w1 - r) if y == "kit_shed" and "kit_garage" not in yard else rnd.uniform(w0 + r, w1 - r) if y != "kit_shed" else (w1 - r if not left else w0 + r), back + 2.0 + g[1][2] + rnd.uniform(0, 3)
            if t_ - g[0][2] < deep - 0.5 or y == "kit_shed":
                h["yard"].append((y, at(s_, min(t_, deep + g[0][2] - 0.5)), deg + 180 if y != "kit_shed" else deg))
        # nothing in a yard may stand in another thing's place
        keep = []
        for y in h["yard"]:
            b_ = box_of(y[0], *y[1], y[2])
            if not any(math.hypot(max(b_[0] - q[0], 0, q[0] - b_[2]), max(b_[1] - q[1], 0, q[1] - b_[3])) < by for q, by in road) and not any(hit(b_, q) for q in taken + [h["box"]] + [box_of(k[0], *k[1], k[2]) for k in keep] + ([h["drive"]] if y[0] != "kit_garage" else [])) and not any(hit(b_, (min(c_[0], d_[0]) - 11.4, min(c_[1], d_[1]) - 11.4, max(c_[0], d_[0]) + 11.4, max(c_[1], d_[1]) + 11.4)) for _, c_, d_ in streets()):
                keep.append(y)
        h["yard"] = keep
        if any(math.hypot(max(b_[0] - q[0], 0, q[0] - b_[2]), max(b_[1] - q[1], 0, q[1] - b_[3])) < by + 0.3 for b_ in (h["box"], h["drive"]) for q, by in road):
            skipped["the farm road crosses it"] = skipped.get("the farm road crosses it", 0) + 1
            continue
        if any(hit(h["box"], q) or hit(h["drive"], q) for q in taken):
            skipped["no room beside a shop"] = skipped.get("no room beside a shop", 0) + 1
            continue
        taken += [h["box"], h["drive"]] + [box_of(k[0], *k[1], k[2]) for k in keep]
        out.append(h)
    if BREAK == "overlap":
        out[1]["at"], out[1]["box"] = out[0]["at"], box_of(out[1]["model"], *out[0]["at"], out[1]["deg"])
    if BREAK == "door":
        out[0]["deg"] += 180                                # its front door on the back garden
    if BREAK == "drive":
        out[0]["drive"] = tuple(v + (30 if n % 2 == (0 if out[0]["deg"] in (90, -90) else 1) else 0) for n, v in enumerate(out[0]["drive"]))
    return out, skipped


def name_of(k):
    return "oxgate_north_%d_%d" % (-k[0], k[1])


def scene(k, all_homes):
    """A square's own: (its text, its counts)."""
    ox, oz = k[0] * CELL, k[1] * CELL
    mine = lambda x, z: square_of(x, z) == k
    sides = side_streets(k)
    rnd = random.Random(name_of(k))
    here = [h for h in all_homes if mine(*h["at"])]
    paint, models, cars, yards, clear = [], [], [], 0, []

    def lay(name, r, colour):                               # the part of a painted rectangle that is in this square
        x0, z0, x1, z1 = max(r[0], ox - 50), max(r[1], oz - 50), min(r[2], ox + 50), min(r[3], oz + 50)
        if x1 - x0 > 0.05 and z1 - z0 > 0.05:
            paint.append((name, (x0 - ox, z0 - oz, x1 - ox, z1 - oz), colour))
            clear.append([round(v, 1) for v in (x0 - ox - 1, z0 - oz - 1, x1 - ox + 1, z1 - oz + 1)])

    way_side = mile_sides(k)
    trod = [s for s in "wsen" if s in way_side and any(h["street"] == way_side[s] for h in all_homes if square_of(*h["at"]) == k)]       # (the ones with houses have a footpath)
    for s in trod:
        ends = ("n", "s") if s in "we" else ("w", "e")
        lo, hi = [e * (PAVE_OUT if q in sides else PATH_IN if q in trod and s in "ns" else PATH_OUT if q in trod else 44.5 if q in way_side else 50) for q, e in zip(ends, (-1, 1))]
        r = {"w": (-PATH_OUT, lo, -PATH_IN, hi), "e": (PATH_IN, lo, PATH_OUT, hi), "n": (lo, -PATH_OUT, hi, -PATH_IN), "s": (lo, PATH_IN, hi, PATH_OUT)}[s]
        lay("Footpath" + ("" if s == "n" else s.upper()), (r[0] + ox, r[1] + oz, r[2] + ox, r[3] + oz), WALK)
    crossed, cut = through(k), {}
    for s in sides:                                         # its pavements: up to the kerb of a street that crosses, on to the next square where none does
        ends = ("n", "s") if s in "we" else ("w", "e")
        lo, hi = [-PAVE_OUT if ends[0] in sides else -44.5 if ends[0] in way_side else -50.0, PAVE_OUT if ends[1] in sides else 44.5 if ends[1] in way_side else 50.0]
        i, o = PAVE_IN, PAVE_OUT
        m = {"w": -41, "e": 41, "n": -41, "s": 41}[s]
        if crossed:                                         # a pavement stops short of a road that crosses it
            clear_ = [t for t in range(int(lo), int(hi) + 1) if all(math.dist((m + ox, t + oz) if s in "we" else (t + ox, m + oz), q) >= by for q, by in crossed)]
            if clear_ and (clear_[0], clear_[-1]) != (int(lo), int(hi)):
                lo, hi = cut[s] = (lo if clear_[0] == int(lo) else clear_[0], hi if clear_[-1] == int(hi) else clear_[-1])
        r = {"w": (-o, lo, -i, hi), "e": (i, lo, o, hi), "n": (lo, -o, hi, -i), "s": (lo, i, hi, o)}[s]
        lay("Pavement" + s.upper(), (r[0] + ox, r[1] + oz, r[2] + ox, r[3] + oz), PAVEMENT)
    for name, r, colour in YARDS:
        lay(name, r, colour)
    for name, r, bays, way, lamp, parked in PARKS:
        lay(name, r, ASPHALT)
        lay(name + "WayIn", way, ASPHALT)
        for n, (x, z, deg) in enumerate(bays):
            if mine(x, z):
                models.append(("%sBays%d" % (name, n + 1), BAYS, x - ox, z - oz, deg, None))
        cars += [(t, x - ox, z - oz, 0) for t, x, z in parked if mine(x, z)]
    for name, m, x, z, deg, tall in SHOPS:
        if mine(x, z):
            models.append((name, m, x - ox, z - oz, deg, tall or False))
            b = box_of(m, x, z, deg)
            if name in DOOR_AT:                             # a hall: a walk from its door, over the grass
                for e, door in enumerate(DOOR_AT[name]):
                    a, f = spun(*door, deg), spun(0, 1, deg)
                    far = max(0.4, PAVE_IN - abs((x + a[0] - ox) * f[0] + (z + a[1] - oz) * f[1]))
                    lay(name + "Walk" + "abcd"[e], (x + a[0] - 1.3 * abs(f[1]) + min(0, f[0]) * far, z + a[1] - 1.3 * abs(f[0]) + min(0, f[1]) * far, x + a[0] + 1.3 * abs(f[1]) + max(0, f[0]) * far, z + a[1] + 1.3 * abs(f[0]) + max(0, f[1]) * far), WALK)
            else:                                           # a shop: paved from under its awning to the pavement, on the sides that have one
                w, n_, e, s_ = (ox - PAVE_IN if "w" in sides else b[0]), (oz - PAVE_IN if "n" in sides else b[1]), (ox + PAVE_IN if "e" in sides else b[2]), (oz + PAVE_IN if "s" in sides else b[3])
                for side, r in {"W": (w, n_, b[0] + 2, s_), "E": (b[2] - 2, n_, e, s_), "N": (b[0] + 2, n_, b[2] - 2, b[1] + 2), "S": (b[0] + 2, b[3] - 2, b[2] - 2, s_)}.items():
                    if side.lower() in sides and min(r[2] - r[0], r[3] - r[1]) < 6 and r[2] > r[0] + 0.35 and r[3] > r[1] + 0.35:
                        lay(name + "Front" + side, r, WALK)
    models += [(name, m, x - ox, z - oz, deg, False) for name, m, x, z, deg in FURNITURE if mine(x, z)]
    clear += [[round(max(-60, r[0] - ox), 1), round(max(-60, r[1] - oz), 1), round(min(60, r[2] - ox), 1), round(min(60, r[3] - oz), 1)] for r in OPEN if hit(r, (ox - 50, oz - 50, ox + 50, oz + 50))]
    for n, h in enumerate(all_homes):                       # (a lot on two squares: each thing goes to the square it stands on)
        if max(abs(h["at"][0] - ox), abs(h["at"][1] - oz)) > 100:
            continue
        label = "Home%d" % (n + 1)
        if mine(*h["at"]):
            models.append((label, h["model"], h["at"][0] - ox, h["at"][1] - oz, h["deg"], round(P.model(file_of(h["model"]))["box"][1][1], 1)))
        lay("Drive%d" % (n + 1), h["drive"], (GRAVEL, GRAVEL, WALK)[n % 7 % 3])
        for m, r in enumerate(h["walks"]):
            lay("Walk%d%s" % (n + 1, "ab"[m]), r, WALK)
        for m, (y, at, deg) in enumerate(h["yard"]):
            if not mine(*at):
                continue
            if y.startswith("kit_backyard"):
                yards += 1
                if yards > YARDS_MOST:
                    continue
            models.append(("%sYard%d" % (label, m + 1), y, at[0] - ox, at[1] - oz, deg, False if y.startswith("kit_backyard") else 3.4))
        if h["cars"] and len(cars) < CARS_MOST and mine(*h["cars"][0][1]):
            t, at, deg = h["cars"][0]
            cars.append((t, at[0] - ox, at[1] - oz, deg))
    for name, beds, things in PLOTS:
        for n, r in enumerate(beds):
            lay("%sBed%d" % (name, n + 1), r, SOIL)
        models += [("%s%d" % (name, n + 1), m, x - ox, z - oz, deg, 3.4 if m == "kit_shed" else False) for n, (m, x, z, deg) in enumerate(things) if mine(x, z)]
    for _, m, x, z, deg, tall in models:
        b = box_of(m, x, z, deg)
        clear.append([round(b[0] - 2.5, 1), round(b[1] - 2.5, 1), round(b[2] + 2.5, 1), round(b[3] + 2.5, 1)])
    clear += [[round(q[0] - ox - by, 1), round(q[1] - oz - by, 1), round(q[0] - ox + by, 1), round(q[1] - oz + by, 1)] for q, by in crossed[::2]]
    # lamps on the kerb, their arms over the street: one by a corner, one somewhere along, no two sides alike
    lamps = []
    doors = [(q[0] - ox, q[1] - oz, q[2] - ox, q[3] - oz) for q in before_doors(all_homes)]
    for s in sorted(sides):
        for p in (rnd.choice((-1, 1)) * 40.0, rnd.uniform(-22, 22)):
            for _ in range(90):                             # not in anybody's drive, nor before a door
                p = round(p, 1)                             # (as it is written, so that the check judges the same place)
                x, z = {"w": (-42.4, p), "e": (42.4, p), "n": (p, -42.4), "s": (p, 42.4)}[s]
                if not any(r[0] - 1 < x < r[2] + 1 and r[1] - 4.5 < z < r[3] + 4.5 or r[0] - 4.5 < x < r[2] + 4.5 and r[1] - 1 < z < r[3] + 1 for q, r, _ in paint if q.startswith("Drive") or "WayIn" in q) and not any(hit((x, z, x, z), q, 0.0) for q in doors):
                    break
                p = max(-40.0, min(40.0, p + 1.0)) if p < 40 else -38.0
            else:
                continue                                    # a side that is all drives and doors goes without
            if s in cut and not cut[s][0] < p < cut[s][1]:
                continue
            if not any(math.dist((x, z), l[:2]) < 8 for l in lamps):
                lamps.append([round(x, 1), round(z, 1), {"w": -90, "e": 90, "n": 180, "s": 0}[s]])
    lamps += [[round(p[4][0] - ox, 1), round(p[4][1] - oz, 1), 90 if p[4][0] < (p[1][0] + p[1][2]) / 2 else -90] for p in PARKS if mine(*p[4])]
    # where people walk: along its pavements and back
    order, at = [s for s in "wsen" if s in sides or s in trod], {}      # (a footpath by the mile road is walked beside a street's pavement too: walknet_region)
    m = (PAVE_IN + PAVE_OUT) / 2
    at = {"w": [(-m, -m), (-m, m)], "s": [(-m, m), (m, m)], "e": [(m, m), (m, -m)], "n": [(m, -m), (-m, -m)]}
    for s, (lo, hi) in cut.items():                         # (not on to the road that crosses)
        at[s] = [(p[0], max(lo + 1, min(hi - 1, p[1]))) if s in "we" else (max(lo + 1, min(hi - 1, p[0])), p[1]) for p in at[s]]
    if len(order) == 2 and set(order) in ({"w", "e"}, {"n", "s"}):
        order = order[:1]
    if order == ["w", "e", "n"]:
        order = ["e", "n", "w"]
    elif order == ["w", "s", "n"]:
        order = ["n", "w", "s"]
    elif order == ["w", "n"]:
        order = ["n", "w"]
    foot = [p for s in order for p in at[s]]
    foot = [p for n, p in enumerate(foot) if n == 0 or p != foot[n - 1]]
    if not foot and k in WALKS:
        foot = [(x - ox, z - oz) for x, z in WALKS[k]]
    foot += foot[-2:0:-1]
    fair = 7 if len(here) > 2 else 11
    more = {"roads": False, "pavement_ring": False, "paint_reach": 50, "lamps": lamps,
            "scatter": [dict(TREES, kind="tree", count=fair, area=[-39 if "w" in way_side else -46, -39 if "n" in way_side else -46, 39 if "e" in way_side else 46, 39 if "s" in way_side else 46], gap=9.0, seed=abs(k[0]) * 100 + k[1], clear=clear)]}
    # each way out, for tools/oxgate_north.gd: its name, where a car's nose is, and the middle of the street it comes out on (from the square's middle)
    ways_out = []
    for n, h in enumerate(all_homes):
        if mine(*h["at"]):
            d, f = h["drive"], spun(0, 1, h["deg"])
            m = ((d[0] + d[2]) / 2, (d[1] + d[3]) / 2)
            half = (d[2] - d[0]) / 2 if abs(f[0]) > 0.5 else (d[3] - d[1]) / 2
            nose = (m[0] + f[0] * (half - 1.2), m[1] + f[1] * (half - 1.2))
            ways_out.append(["Drive%d" % (n + 1), nose[0] - ox, nose[1] - oz, nose[0] + f[0] * 11 - ox, nose[1] + f[1] * 11 - oz])
    for name, r, _, way, _, _ in PARKS:
        m = ((way[0] + way[2]) / 2, (way[1] + way[3]) / 2)
        if square_of(m[0], m[1]) == k:
            f = (0, 1 if way[1] >= r[3] - 1 else -1) if way[1] >= r[3] - 1 or way[3] <= r[1] + 1 else (1 if way[0] >= r[2] - 1 else -1, 0)
            m = (m[0] + f[0] * (way[2] - way[0]) / 2, m[1] + f[1] * (way[3] - way[1]) / 2)      # (its street end)
            ways_out.append([name, m[0] - f[0] * 8 - ox, m[1] - f[1] * 8 - oz, m[0] + f[0] * 9 - ox, m[1] + f[1] * 9 - oz])
    ways_out = [[w[0]] + [round(v, 1) for v in w[1:]] for w in ways_out]
    if foot:
        more["paths"] = {"pavement": [[p[0], 0, p[1]] for p in foot]}
    nm = name_of(k)
    title = "%s, Oxgate" % (sides.get("e") or sides.get("w") or sides.get("s") or "The north side")
    out = ['[gd_scene format=3]', '', '[ext_resource type="Script" path="res://core/blocks/block.gd" id="block"]', '[ext_resource type="Script" path="res://core/blocks/paint.gd" id="paint"]',
           '[ext_resource type="Script" path="res://core/blocks/spawn.gd" id="spawn"]']
    file = lambda q: q if BREAK == "plain" and q == "kit_shed" or not P.has(q + "_painted") else q + "_painted"
    out += ['[ext_resource type="PackedScene" path="res://mods/base/models/%s.glb" id="%s"]' % (f, f) for f in sorted({file(q[1]) for q in models})]
    out += ['', '[node name="%s" type="Node3D"]' % nm, 'script = ExtResource("block")', 'title = "%s"' % title, 'ground_color = %s' % GRASS, 'more = ' + json.dumps(more),
            'metadata/_about = "A square of Oxgate\'s north side (docs/towns/oxgate_town.md). Written by tools/make_oxgate_north.py: do not edit by hand."', 'metadata/ways_out = ' + json.dumps(ways_out), '', '[node name="Paint" type="Node3D" parent="."]', '']
    num = lambda v: round(v + 0.0, 2) + 0.0
    for name, r, colour in paint:
        out += ['[node name="%s" type="Node3D" parent="Paint"]' % name, 'transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, %s, 0, %s)' % (num((r[0] + r[2]) / 2), num((r[1] + r[3]) / 2)),
                'script = ExtResource("paint")', 'size = Vector2(%s, %s)' % (num(r[2] - r[0]), num(r[3] - r[1])), 'color = %s' % colour, '']
    out += ['[node name="Buildings" type="Node3D" parent="."]', '']
    turn = lambda x, y, z, deg: 'transform = Transform3D(%s, 0, %s, 0, 1, 0, %s, 0, %s, %s, %s, %s)' % (*(round(v, 5) + 0.0 for v in (math.cos(math.radians(deg)), math.sin(math.radians(deg)), -math.sin(math.radians(deg)), math.cos(math.radians(deg)))), num(x), y, num(z))
    for label, m_, x, z, deg, tall in models:
        out += ['[node name="%s" parent="Buildings" instance=ExtResource("%s")]' % (label, file(m_)), turn(x, 0, z, deg)]
        out += ['metadata/pad = false', ''] if not tall else ['metadata/pad = "%s"' % label.lower(), 'metadata/height = %s' % tall, 'metadata/walk_in = true', '']
    if cars:
        out += ['[node name="Vehicles" type="Node3D" parent="."]', '']
    for n, (t, x, z, deg) in enumerate(cars):
        out += ['[node name="Car%d" type="Node3D" parent="Vehicles"]' % (n + 1), turn(x, 0.3, z, deg), 'script = ExtResource("spawn")', 'thing = "%s"' % t, 'use_color = true', 'color = %s' % rnd.choice(COLOURS), '']
    return "\n".join(out), {"foot": foot, "models": models, "paint": paint, "cars": cars, "lamps": lamps, "homes": here}


def cells():
    """The map's cells for the squares written (tools/make_region.py)."""
    return [{"at": list(k), "block": "base:" + name_of(k)} for k in SQUARES if os.path.exists(os.path.join(OUT, name_of(k) + ".tscn"))]


def roads():
    """The map's streets of the pieces written."""
    return [r for r in STREETS.values()] if cells() else []


def before_doors(all_homes):
    """The ground straight out from every front door as far as the kerb, a metre to spare each side: no lamp stands there."""
    out = [(d, spun(0, 1, h["deg"])) for h in all_homes for d in h["doors"]]
    for name, m, x, z, deg, _ in SHOPS:
        for door in DOOR_AT.get(name, []):
            a = spun(*door, deg)
            out.append(((x + a[0] - 0.9, z + a[1] - 0.9, x + a[0] + 0.9, z + a[1] + 0.9), spun(0, 1, deg)))
    return [(d[0] + min(0, f[0]) * 8 - abs(f[1]) * 0.8, d[1] + min(0, f[1]) * 8 - abs(f[0]) * 0.8, d[2] + max(0, f[0]) * 8 + abs(f[1]) * 0.8, d[3] + max(0, f[1]) * 8 + abs(f[0]) * 0.8) for d, f in out]


def check():
    all_homes, skipped = homes()
    made = {k: scene(k, all_homes) for k in SQUARES}
    bad = []
    # a street's ends: each on another street, or on a place of a road the map has
    ways = [w for w in json.load(open(REGION, encoding="utf-8"))["ways"] if w["name"] in WAYS]
    bend(ways, True)
    places = {tuple(p[:2]) for w in ways for p in w["run"]}
    on = lambda p, a, b: min(a[0], b[0]) <= p[0] <= max(a[0], b[0]) and min(a[1], b[1]) <= p[1] <= max(a[1], b[1])
    for n, a, b in streets():
        for p in (a, b):
            if p not in places and p not in DEAD_ENDS and not any((m, c, d) != (n, a, b) and on(p, c, d) for m, c, d in streets()):
                bad.append("%s stops in the air at (%d, %d)" % (n, *p))
    solid = []                                              # everything a body bumps into: (what, box)
    for k, (_, c) in made.items():
        for label, m, x, z, deg, tall in c["models"]:
            if m != BAYS:
                solid.append(("%s %s" % (name_of(k), label), box_of(m, x + k[0] * CELL, z + k[1] * CELL, deg)))
        if len(c["paint"]) > PAINT_MOST or len(c["cars"]) > CARS_MOST:
            bad.append("%s: %d painted, %d cars" % (name_of(k), len(c["paint"]), len(c["cars"])))
    for n, (a, p) in enumerate(solid):
        bad += ["%s and %s stand in one place" % (a, b) for b, q in solid[n + 1:] if hit(p, q)]
        for s, c, d in streets():                           # clear of the pavements
            if hit(p, (min(c[0], d[0]) - 11, min(c[1], d[1]) - 11, max(c[0], d[0]) + 11, max(c[1], d[1]) + 11), 0.3):
                bad.append("%s stands on %s or its pavement" % (a, s))
        for w in ways:
            for c, d in zip(w["run"], w["run"][1:]):
                for t in range(0, 21):
                    x, z = c[0] + (d[0] - c[0]) * t / 20, c[1] + (d[1] - c[1]) * t / 20
                    if math.hypot(max(p[0] - x, 0, x - p[2]), max(p[1] - z, 0, z - p[3])) < WAYS[w["name"]]:
                        bad.append("%s stands on %s" % (a, w["name"]))
                        break
    bad += ["%s: a street passes and nobody has anywhere to walk" % name_of(k) for k, (_, c) in made.items() if (side_streets(k) or k in WALKS) and not c["foot"]]
    if BREAK == "lamp":                                     # one stands before the first front door
        q = before_doors(all_homes)[0]
        k = square_of((q[0] + q[2]) / 2, (q[1] + q[3]) / 2)
        made[k][1]["lamps"].append([(q[0] + q[2]) / 2 - k[0] * CELL, (q[1] + q[3]) / 2 - k[1] * CELL, 0])
    for k, (_, c) in made.items():
        for l in c["lamps"]:
            x, z = l[0] + k[0] * CELL, l[1] + k[1] * CELL
            bad += ["%s: a lamp at (%.0f, %.0f) stands before a door" % (name_of(k), x, z) for q in before_doors(all_homes) if hit((x, z, x, z), q, 0.0)]
    if BREAK == "edge":                                     # a drive runs on to a square that is not ours
        all_homes[0]["drive"] = all_homes[0]["drive"][:2] + (all_homes[0]["drive"][2] + 300, all_homes[0]["drive"][3])
    band = lambda n, c, d: 50 - PATH_IN + 0.05 if n in MILE else 11.05
    reached = lambda r: any(hit(r, (min(c[0], d[0]) - band(n, c, d), min(c[1], d[1]) - band(n, c, d), max(c[0], d[0]) + band(n, c, d), max(c[1], d[1]) + band(n, c, d)), 0.0) for n, c, d in streets(True))
    whole = lambda r: all((i, j) in SQUARES for i in range(square_of(r[0] + 0.1, 0)[0], square_of(r[2] - 0.1, 0)[0] + 1) for j in range(square_of(0, r[1] + 0.1)[1], square_of(0, r[3] - 0.1)[1] + 1))
    bad += ["%s: part of a drive or a walk at (%d, %d) is on a square nobody lays" % (h["street"], *h["at"]) for h in all_homes for r in [h["drive"]] + h["walks"] if not whole(r)]
    bad += ["%s: %s is not on carry_ways in tools/map_sections.json, and a road crosses it" % (name_of(k), "it") for k in SQUARES if through(k) and "base:" + name_of(k) not in json.load(open(os.path.join(HERE, "map_sections.json"), encoding="utf-8"))["carry_ways"]]
    for h in all_homes:                                     # every front door faces its street with nothing in the way, and every drive gets there
        what = "%s, the %s at (%d, %d)" % (h["street"], h["model"], *h["at"])
        face = spun(0, 1, h["deg"])
        out = (h["at"][0] + face[0] * 30, h["at"][1] + face[1] * 30)
        if not any(on(p, (min(c[0], d[0]) - 12, min(c[1], d[1]) - 12), (max(c[0], d[0]) + 12, max(c[1], d[1]) + 12)) for _, c, d in streets(True) for p in [(h["at"][0] + face[0] * t, h["at"][1] + face[1] * t) for t in range(8, 30)]):
            bad.append("%s faces no street" % what)
        for r in h["doors"]:
            bad += ["%s: %s stands before its door" % (what, a) for a, p in solid if hit(r, p)]
            if not reached(r):
                bad.append("%s: its door has no way to the street" % what)
        bad += ["%s: %s stands on its drive" % (what, a) for a, p in solid if hit(h["drive"], p)]
        bad += ["%s: a marker post stands in its way out" % what for q in posts() for r in [h["drive"]] + h["doors"] if hit((q[0] - 0.3, q[1] - 0.3, q[0] + 0.3, q[1] + 0.3), r, 0.0)]
        if not reached(h["drive"]):
            bad.append("%s: its drive does not reach the street" % what)
    for name, r, _, way, _, _ in PARKS:
        if square_of((r[0] + r[2]) / 2, (r[1] + r[3]) / 2) not in SQUARES:
            continue
        if not reached(way) or not hit(way, (r[0] - 0.1, r[1] - 0.1, r[2] + 0.1, r[3] + 0.1), 0.0):
            bad.append("%s has no way in" % name)
        bad += ["%s: %s stands in it" % (name, a) for a, p in solid if hit(r, p) or hit(way, p)]
    for name, beds, _ in PLOTS:
        bad += ["%s: %s stands on a bed" % (name, a) for a, p in solid for b in beds if hit(b, p)]
    laid = {n for _, c in made.values() for n, _, _ in c["paint"]}
    bad += ["%s has no drive painted" % h["street"] for n, h in enumerate(all_homes) if "Drive%d" % (n + 1) not in laid]
    texts = {k: t for k, (t, _) in made.items()}
    # every building with windows lights them at night, near and far (mods/base/painted.json, written by tools/make_painted_json.py --add)
    lit = {g for g, m in json.load(open(os.path.join(os.path.dirname(REGION), "..", "painted.json"), encoding="utf-8"))["models"].items() if m.get("lit", {}).get("windows")}
    if BREAK == "dark":
        lit.discard("oxgate_second_corner_grocer_far")      # one entry lost
    for g in sorted({g for t in texts.values() for g, _ in P.MODEL.findall(t)}):
        if not g.startswith(NO_WINDOWS):
            bad += ["%s has no lit windows in painted.json: run tools/make_painted_json.py --add" % q for q in (g, g + "_far") if P.has(q) and q not in lit]
    for k, t in texts.items():
        used = {g for g, _ in P.MODEL.findall(t)}
        bad += ["%s: no such model as %s" % (name_of(k), g) for g in used if not P.has(g)]
        bad += ["%s: %s is painted, and the plain one stands here" % (name_of(k), g) for g in used if P.has(g + "_painted")]
        bad += ["%s: %s has no far copy" % (name_of(k), g) for g in used if not P.has(g + "_far") and not g.startswith(("kit_backyard", "kit_bay", "kit_dumpster"))]
    tris = surfaces = placed = 0
    for k, (_, c) in made.items():
        cost = P.cost(file_of(m[1]) for m in c["models"])
        placed, tris, surfaces = placed + len(c["models"]), tris + cost[0], surfaces + cost[1]
        print("  %s: %d homes, %d models, %d triangles in %d surfaces, %d painted, %d cars, %d lamps" % (name_of(k), len(c["homes"]), len(c["models"]), *cost, len(c["paint"]), len(c["cars"]), len(c["lamps"])))
    kinds = {}
    for h in all_homes:
        kinds[h["model"]] = kinds.get(h["model"], 0) + 1
    print("%d lots built, %s; left as ground: %s" % (len(all_homes), kinds, skipped))
    print("counted: %d squares, %d homes in %d houses, %d shops and halls, %d marked bays, %d drives" % (len(made), sum(IN_IT[h["kind"]] for h in all_homes) + sum(FLATS.get(m[0], 0) for _, c in made.values() for m in c["models"]), len(all_homes),
          sum(c["models"][n][5] is not False and c["models"][n][0] in {s[0] for s in SHOPS} for _, c in made.values() for n in range(len(c["models"]))), 12 * sum(m[1] == BAYS for _, c in made.values() for m in c["models"]), len(all_homes)))
    print("in all %d models placed, %d triangles, %d surfaces near by" % (placed, tris, surfaces))
    if not bad and not BREAK:
        P.town().update({name_of(k): P.buildings(t) for k, t in texts.items() if cells_in_map(k)})      # (all of them, so that each square's paintings are chosen beside its new neighbours)
        for k, t in texts.items():
            open(os.path.join(OUT, name_of(k) + ".tscn"), "w", encoding="utf-8", newline="\n").write(oxgate_painted.dress(name_of(k), t) if cells_in_map(k) else t)
    print("OXGATE_NORTH: %s (%d squares)%s" % ("FAIL" if bad else "PASS", len(made), "".join("\n  " + b for b in bad[:12])))
    return not bad


def cells_in_map(k):
    """Is the square on the map yet? (Which painting a house wears depends on its neighbours there.)"""
    return any(tuple(c["at"]) == k for c in json.load(open(REGION, encoding="utf-8"))["cells"])


def arms():
    """How many roads meet at each crossing, corner and end of ours, as drawn: for ARMS in tools/oxgate_north.gd."""
    meet = {}
    for run in STREETS.values():
        for (a, b), (c, d) in zip(run, run[1:]):
            m = max(abs(c - a), abs(d - b))
            line = [(a + (c - a) // m * t, b + (d - b) // m * t) for t in range(m + 1)]
            for p, q in zip(line, line[1:]):
                meet.setdefault(p, set()).add(q)
                meet.setdefault(q, set()).add(p)
    for p in meet:
        for axis, v in MILE.values():
            if corner(p)[1 if axis == "z" else 0] == v:
                meet[p] |= {(p[0] - 1, p[1]), (p[0] + 1, p[1])} if axis == "z" else {(p[0], p[1] - 1), (p[0], p[1] + 1)}
        for run in CROSSING.values():
            meet[p] |= {("way", n) for n in range(2) if corner(p) in run}
    straight = lambda p, v: len(v) == 2 and all(isinstance(q[0], int) for q in v) and tuple(sum(q[n] for q in v) for n in (0, 1)) == (2 * p[0], 2 * p[1])
    return {p: len(v) for p, v in sorted(meet.items()) if not straight(p, v)}


if __name__ == "__main__":
    if "--arms" in sys.argv:
        print(", ".join("Vector2i(%d, %d): %d" % (*p, n) for p, n in arms().items()))
        raise SystemExit(0)
    if "--names" in sys.argv:
        print(" ".join(name_of(k) for k in SQUARES))
        raise SystemExit(0)
    raise SystemExit(0 if check() else 1)
