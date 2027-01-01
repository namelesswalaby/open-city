#!/usr/bin/env python3
"""Oxgate's highway outside the strip: the shops along it, the truck stop and the lumber yard, a place at a time.

The drawing is tools/plan_oxgate_districts.py, SITES "highway" (docs/towns/oxgate_town.md, "The highway"): where each place
stands, who owns it, how a car or a truck gets in. This stands it in the game: PLACES below are in the drawing's own metres
(x east, z south) and are cut into the game's 100 m squares here, one block a square. A building may stand a few metres
from its drawn box, so that it does not lie across two squares.

    python tools/make_oxgate_highway.py            writes the scenes, checks them, prints OXGATE_HIGHWAY: PASS or FAIL
    python tools/make_oxgate_highway.py --count    the same, and what each place costs (models, triangles, surfaces)
    --break=shut | road | door | square | bays | lights     made faults (nothing is written), each must FAIL:
        a fence across a drive; a lamp where a wider highway goes; a crate in a doorway; a square somebody has; a car park too small;
        a painted building with no lit windows listed

The highway stays as it is, two lanes (its width is walaby's open decision): every way in is paint that runs up to today's
road, and nothing solid stands nearer its middle than CLEAR, the wide road's own edge in the drawing, so a wider one covers
some paint and touches nothing else.

Not here, and why:
  Self-storage and the farm machinery dealer      each stands already at the town's north edge (oxgate_edge_n3 and _n2); their plots,
                                                  (-6655..-6520, 5400..5460) and (-6424..-6360, 6975..7060), are left as country
"""
import collections
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import oxgate_painted as P                                  # noqa: E402  (what a model's file holds, and its doorways)

OUT = os.path.join(HERE, "..", "mods", "base", "blocks")
REGION = os.path.join(HERE, "..", "mods", "base", "maps", "region.json")
BREAK = next((a.split("=", 1)[1] for a in sys.argv[1:] if a.startswith("--break=")), "")
CELL, HWY = 100.0, -6450.0
CLEAR = 20.0                # nothing solid nearer the highway's middle than this (the drawing's highway is 40 m wide)
ROAD = 3.0                  # a way in is painted to here, under the edge of today's road (3.5 m a lane)
INSIDE = 49.0               # a building stands this near its square's middle, whole
PAINT_MOST, CARS_MOST, STOCK_MOST = 40, 6, 12               # a square, and one with a dealer's stock on it (core/blocks/paint.gd; Windows 370)
STALL, STALL_W = 5.4, 2.7
PASTURE = "Color(0.36, 0.42, 0.27, 1)"
COLOURS = {"asphalt": "Color(0.24, 0.24, 0.25, 1)", "worn": "Color(0.3, 0.3, 0.29, 1)", "gravel": "Color(0.62, 0.59, 0.53, 1)",
           "walk": "Color(0.6, 0.59, 0.56, 1)", "line": "Color(0.82, 0.82, 0.78, 1)", "dirt": "Color(0.45, 0.39, 0.31, 1)"}
DRIVEN = ("asphalt", "worn", "gravel", "dirt")              # what a car may be on
OAKS = {"models": ["models/tree_oak.glb"], "leaves": ["#5a8a4c", "#66944f", "#4f7e45"]}
MIXED = {"models": ["models/tree_oak.glb", "models/tree_oak.glb", "models/tree_poplar.glb"], "leaves": ["#5a8a4c", "#66944f", "#4f7e45"]}
RED, BLUE, CREAM, BLACK, GREY, GREEN, TAN = ("Color(0.75, 0.08, 0.1, 1)", "Color(0.15, 0.2, 0.38, 1)", "Color(0.88, 0.86, 0.8, 1)", "Color(0.1, 0.1, 0.11, 1)",
                                             "Color(0.55, 0.57, 0.6, 1)", "Color(0.2, 0.36, 0.22, 1)", "Color(0.62, 0.5, 0.3, 1)")
# Which way a model's +Z front looks: the turn, and its basis by rows (x of x, x of z, z of x, z of z).
FACE = {"s": (0, 1, 0, 0, 1), "e": (90, 0, 1, -1, 0), "n": (180, -1, 0, 0, -1), "w": (-90, 0, -1, 1, 0)}


def trees(kind, count, area, gap, seed, height):
    return dict(kind, kind="tree", count=count, area=list(area), gap=gap, seed=seed, height=list(height), clear=[])


# A place: the piece it lands with; "buildings" (label, model, x, z, the way it faces, its colour from far off); "paint" (label,
# colour, x0, z0, x1, z1), in the order it is laid; "bays" (label, x0, z0, x1, z1): a row of parking, its bays across its short side (over 8 m deep: two back to back); "plain_bays": one with no lines, on gravel;
# "cars" (thing, x, z, the way it faces, colour); "lamps" (x, z, degrees); "things" (thing, x, y, z); "stands" (label, model, x, z, facing):
# models too small to be buildings; "words" (label, the building, model x, y, z of the words' middle, metres to a pixel, colour, text);
# "trees"; "gates": where its ways in meet the highway (z, on the place's own side); "around": the points a drive goes through, in order.
PLACES = {
    "Pawn and loans": {
        "piece": 1, "side": "e", "title": "The pawnshop on the highway, Oxgate",
        "buildings": [("Pawnshop", "oxgate_pawn_loans", -6391.5, 7357.9, "w", "#9a7d43")],
        "paint": [("Lot", "worn", -6424.5, 7336, -6404, 7372), ("Drive", "asphalt", HWY + ROAD, 7363.5, -6424.5, 7371),
                  ("Walk", "walk", -6404, 7354.5, -6400, 7360.5)],
        "bays": [("RowRoad", -6424, 7337.2, -6418.6, 7361.5), ("RowWall", -6409.4, 7338.4, -6404, 7351.9)],
        "cars": [("base:sedan", -6406.7, 7347.9, "e", GREY), ("base:pickup", -6421.3, 7357.5, "w", TAN)],
        "lamps": [(-6403.2, 7353.2, 200)], "gates": [7367.2],
        "trees": [trees(MIXED, 3, (-6380, 7354, -6354, 7392), 8.0, 101, (7, 10))]},
    "Drive-through chicken": {
        "piece": 1, "side": "w", "title": "The drive-through chicken place on the highway, Oxgate",
        "buildings": [("Chicken", "oxgate_chicken_drive_thru", -6493, 7041, "e", "#8c8474")],
        # one lane round the building: in by the north, behind, past the order board and the two windows on its south side, and out
        "paint": [("LaneNorth", "asphalt", -6513, 7026.4, HWY - ROAD, 7030.8), ("LaneBack", "asphalt", -6513, 7030.8, -6507.4, 7066),
                  ("LaneSouth", "asphalt", -6507.4, 7047.7, -6468, 7052.0), ("LaneMouth", "asphalt", -6474, 7051.2, HWY - ROAD, 7055.8),
                  ("Lot", "worn", -6530, 7066, -6474, 7085.4), ("Overflow", "gravel", -6530, 7085.4, -6491, 7096),
                  ("Drive", "asphalt", -6474, 7071.6, HWY - ROAD, 7078.8),
                  ("Walk", "walk", -6478.4, 7036.6, -6476.4, 7066), ("Porch", "walk", -6483.4, 7036.6, -6478.4, 7041.2)],
        "bays": [("RowShop", -6506, 7066, -6479, 7071.4), ("RowBack", -6526, 7079, -6482.8, 7084.4)],
        "cars": [("base:sedan", -6493.9, 7068.7, "n", RED), ("base:sedan", -6483.1, 7068.7, "s", CREAM), ("base:pickup", -6488.5, 7068.7, "n", BLUE),
                 ("base:sedan", -6508.5, 7081.7, "s", GREEN)],
        "lamps": [(-6476, 7083.5, 90), (-6515, 7062, 0)], "stands": [("Table", "oxgate_picnic_table_painted", -6494.5, 7058.4, "s")],
        "gates": [7028.6, 7053.5, 7075.2],
        "around": [(HWY - ROAD - 1, 7028.6), (-6510.2, 7028.6), (-6510.2, 7049.9), (HWY - ROAD - 1, 7053.5)],
        "trees": [trees(MIXED, 5, (-6547, 7056, -6533, 7096), 6.0, 102, (8, 12)), trees(OAKS, 2, (-6547, 7028, -6519, 7046), 8.0, 103, (8, 11))]},
    "Tyres and exhausts": {
        "piece": 1, "side": "w", "title": "The tyre shop on the highway, Oxgate",
        "buildings": [("TyreShop", "kit_tire_shop_painted", -6512, 6976, "e", "#a89f8c")],
        "paint": [("Lot", "asphalt", -6502.4, 6955, -6474, 7000), ("Drive", "asphalt", -6474, 6989.4, HWY - ROAD, 6997),
                  ("SideWay", "dirt", -6531.5, 6990, -6502.4, 6996), ("Heap", "dirt", -6531.5, 6966, -6522.6, 6990)],
        "bays": [("RowRoad", -6479.4, 6961, -6474, 6988), ("RowNorth", -6500.2, 6955.2, -6489.4, 6960.6)],
        "cars": [("base:pickup", -6476.7, 6978.5, "e", GREEN), ("base:sedan", -6498.8, 6957.9, "n", BLUE), ("base:sedan", -6476.7, 6965, "w", TAN)],
        "lamps": [(-6500.8, 6998.6, 45)],
        "words": [("TyreWords", "TyreShop", 0, 5.14, 9.14, 0.008, "Color(0.72, 0.1, 0.08, 1)", "PUGH TIRE & EXHAUST   no relation")],
        "things": [("base:tire", -6527.4 + dx, .11 + .22 * k, 6974.0 + dz) for dx, dz, n in ((0, 0, 3), (.75, .3, 2), (.2, 1.1, 4), (-.7, .9, 1)) for k in range(n)],
        "gates": [6993.2],
        "trees": [trees(MIXED, 4, (-6547, 6954, -6536, 6990), 6.0, 104, (6, 9))]},
    "Motel": {
        # (the model has its desk in the block's own north end, so the drawing's hut out in front is not wanted)
        "piece": 3, "side": "e", "title": "The motor court on the highway, Oxgate",
        "buildings": [("Motel", "kit_motor_court_painted", -6367.5, 6881.4, "w", "#a99a80")],
        "paint": [("Lot", "worn", -6402.5, 6851.5, -6375.4, 6911), ("Drive", "asphalt", HWY + ROAD, 6901.2, -6402.5, 6908.8)],
        "bays": [("RowRooms", -6381.4, 6856.4, -6376, 6902.3), ("RowRoad", -6402.2, 6858, -6396.8, 6876.9)],
        "cars": [("base:sedan", -6378.7, 6871.3, "e", CREAM), ("base:pickup", -6378.7, 6892.9, "w", BLUE), ("base:sedan", -6399.5, 6864.8, "e", BLACK)],
        "lamps": [(-6401, 6908.6, 135), (-6401.4, 6854, 45)], "gates": [6905],
        "trees": [trees(OAKS, 2, (-6426, 6858, -6408, 6884), 8.0, 105, (8, 11)), trees(MIXED, 4, (-6357, 6862, -6352, 6940), 9.0, 106, (7, 10))]},
    "Used cars": {
        "piece": 3, "side": "w", "title": "Lyle Pugh's used cars on the highway, Oxgate",
        "buildings": [("Office", "kit_used_car_office_painted", -6494.5, 6638.2, "e", "#3b4a5e")],
        "paint": [("Lot", "worn", -6505, 6570, -6474, 6624), ("BackRow", "gravel", -6530, 6570, -6505, 6624), ("Front", "asphalt", -6489.2, 6624, -6474, 6645),
                  ("Drive", "asphalt", -6474, 6608.4, HWY - ROAD, 6616), ("BehindHut", "dirt", -6518, 6624, -6501.4, 6647)],
        "bays": [("RowRoad", -6479.6, 6572.4, -6474.2, 6604.8), ("RowMiddle", -6496, 6574, -6490.6, 6611.8)],
        "plain_bays": [("RowFence", -6529.6, 6573, -6524.2, 6610.8)], "stock": True,
        "cars": [("base:sedan", -6476.9, 6573.8, "e", RED), ("base:pickup", -6476.9, 6579.2, "e", CREAM), ("base:sedan", -6476.9, 6587.3, "e", GREEN), ("base:sedan", -6476.9, 6592.7, "e", TAN),
                 ("base:pickup", -6493.3, 6583.5, "w", RED), ("base:sedan", -6493.3, 6599.6, "e", GREY), ("base:sedan", -6512, 6633.5, "n", TAN), ("base:pickup", -6508.4, 6640, "s", GREY)],
        "lamps": [(-6472.6, 6606.6, 270), (-6506, 6571.4, 45)], "gates": [6612.2],
        "words": [("PughWords", "Office", 0, 3.87, 5.08, 0.0052, "Color(0.72, 0.1, 0.08, 1)", "LYLE PUGH MOTORS   my face, my word")],
        "trees": [trees(MIXED, 4, (-6547, 6556, -6535, 6640), 9.0, 107, (7, 11))]},
    "Boat and caravan sales": {
        "piece": 4, "side": "e", "title": "Boats and campers on the highway, south of Oxgate",
        "buildings": [("BoatShop", "oxgate_boat_caravan_sales", -6411.5, 8821, "w", "#b8ad8e")],
        "paint": [("Lot", "gravel", -6424, 8834, -6380.4, 8890), ("Drive", "gravel", HWY + ROAD, 8861.6, -6424, 8869.4), ("Yard", "gravel", -6404, 8813, -6391, 8834), ("Front", "dirt", -6424, 8812.6, -6418.6, 8834)],
        "plain_bays": [("RowRoad", -6423.8, 8836, -6418.4, 8860.3), ("RowSouth", -6417, 8884.4, -6387.3, 8889.8), ("RowField", -6386, 8842, -6380.6, 8869)],
        "cars": [("base:pickup", -6421.1, 8848.2, "w", BLUE), ("base:sedan", -6383.3, 8851.5, "e", GREY)],
        "lamps": [(-6403, 8834.8, 180)], "gates": [8865.5],
        "trees": [trees(MIXED, 5, (-6378, 8800, -6353, 8848), 7.0, 108, (7, 11))]},
    "Roadside bar": {
        "piece": 4, "side": "w", "title": "The Jake Brake, the highway south of Oxgate",
        "buildings": [("Bar", "oxgate_roadside_bar", -6510, 9138.5, "e", "#7e8877")],
        "paint": [("Lot", "gravel", -6496.4, 9120, -6470, 9180), ("Back", "gravel", -6541, 9149.4, -6496.4, 9180), ("Drive", "gravel", -6470, 9166, HWY - ROAD, 9174), ("Trodden", "dirt", -6503, 9133.6, -6496.4, 9143)],
        "plain_bays": [("RowRoad", -6475.6, 9121, -6470.2, 9164.2), ("RowBar", -6496.2, 9148.6, -6490.8, 9159.4), ("RowBack", -6540.6, 9174.4, -6497.4, 9179.8)],
        "cars": [("base:pickup", -6472.9, 9141.3, "e", GREEN), ("base:pickup", -6472.9, 9155, "w", BLACK), ("base:sedan", -6493.5, 9152.7, "w", TAN), ("base:pickup", -6520.4, 9177.1, "n", GREY)],
        "lamps": [(-6489.4, 9146.4, 90)], "gates": [9170],
        "trees": [trees(OAKS, 3, (-6547, 9112, -6524, 9143), 9.0, 109, (8, 12))]},
    "Farm stall and bait shop": {
        "piece": 4, "side": "e", "title": "The bait shop on the highway, south of Oxgate",
        "buildings": [("BaitShop", "oxgate_bait_stall", -6418.6, 9443.4, "w", "#b5ab90")],
        "paint": [("Lot", "gravel", -6424, 9450.6, -6403.8, 9500), ("Drive", "gravel", HWY + ROAD, 9471, -6424, 9478.4), ("Front", "dirt", -6426, 9437, -6423, 9455)],
        "plain_bays": [("RowField", -6409.4, 9457, -6404, 9494.8)],
        "cars": [("base:pickup", -6406.7, 9466.4, "e", TAN), ("base:sedan", -6406.7, 9485.4, "w", BLUE)], "gates": [9474.7],
        "trees": [trees(MIXED, 4, (-6401, 9440, -6362, 9496), 9.0, 110, (6, 10))]},
    "Bowling alley": {
        "piece": 2, "side": "e", "title": "The bowling alley on the highway, Oxgate",
        "buildings": [("Alley", "oxgate_bowling_alley_painted", -6375.3, 7220.2, "s", "#a08f78")],
        # the front lot is painted; the back of it is gravel nobody ever painted, for league nights
        "paint": [("Side", "worn", -6424.4, 7190, -6404, 7246), ("Lot", "worn", -6424.4, 7246, -6351, 7272), ("League", "gravel", -6424.4, 7272, -6351, 7300),
                  ("DriveNorth", "asphalt", HWY + ROAD, 7251.2, -6424.4, 7258.2), ("DriveSouth", "gravel", HWY + ROAD, 7281.8, -6424.4, 7289),
                  ("Step", "walk", -6373, 7240.6, -6350.4, 7246), ("BackWalk", "walk", -6402.6, 7196.4, -6364.8, 7199.4), ("BackDoor", "walk", -6368.8, 7199.4, -6366.4, 7201.2)],
        "bays": [("RowSide", -6423.6, 7191.5, -6418.2, 7245.5), ("RowFront", -6397, 7253.4, -6356.5, 7264.2)],
        "plain_bays": [("RowLeague", -6393, 7271.6, -6366, 7282.4)],
        "cars": [("base:sedan", -6420.9, 7230.7, "w", RED), ("base:pickup", -6420.9, 7203.7, "e", GREY), ("base:sedan", -6390.2, 7256.1, "s", CREAM), ("base:sedan", -6374, 7261.5, "n", BLUE), ("base:pickup", -6371.3, 7256.1, "n", TAN)],
        "lamps": [(-6402.6, 7259, 90), (-6352.4, 7269, 270), (-6402.8, 7194.6, 0)], "gates": [7254.7, 7285.4],
        "words": [("AlleyWords", "Alley", -13, 8.3, 16.38, 0.0078, "Color(0.72, 0.1, 0.08, 1)", "OLD BOYS BOWL")]},
    "Grain elevator": {
        # trucks: in by the south gate, the booth and the scale at the shed's mouth, tip under the roof, out behind and off by the north gate;
        # the staff come off the mile road by a drive of their own and walk in at the east end
        "piece": 5, "side": "e", "title": "The Beepis grain elevator on the highway, north of Oxgate",
        "buildings": [("Elevator", "oxgate_grain_elevator_painted", -6298, 6168.8, "s", "#c2baa6")],
        "paint": [("TruckIn", "asphalt", HWY + ROAD, 6231.4, -6340, 6238.6), ("Yard", "gravel", -6340, 6196, -6252, 6238.6), ("Mouth", "asphalt", -6268.6, 6179.6, -6256.8, 6196), ("Under", "asphalt", -6268.2, 6160.2, -6259.8, 6179.6),
                  ("Tail", "asphalt", -6268.6, 6137.4, -6259.6, 6160.2), ("Turn", "gravel", -6284, 6107, -6252, 6137.4), ("Behind", "gravel", -6396, 6107, -6284, 6115),
                  ("Bend", "gravel", -6396, 6115, -6384, 6136.4), ("TruckOut", "gravel", HWY + ROAD, 6128.4, -6396, 6136.4),
                  ("StaffLot", "worn", -6235, 6245, -6170, 6265), ("StaffWay", "asphalt", -6170, 6257.4, -6159.6, 6265), ("StaffDrive", "asphalt", -6165.6, 6265, -6159.6, 6346.8),
                  ("Walk", "walk", -6251.6, 6159, -6246, 6161.6), ("WalkSouth", "walk", -6248.4, 6161.6, -6246, 6249), ("WalkLot", "walk", -6246, 6246.6, -6235, 6249)],
        "bays": [("RowNorth", -6233, 6245.2, -6195.2, 6250.6), ("RowSouth", -6216, 6259.4, -6178.2, 6264.8)],
        "cars": [("base:pickup", -6226.2, 6247.9, "n", BLUE), ("base:sedan", -6201.9, 6247.9, "s", GREY), ("base:pickup", -6198.4, 6262.1, "s", RED)],
        "lamps": [(-6346, 6229, 0), (-6250, 6200, 270), (-6236.4, 6256, 90)], "gates": [6235, 6132.4],
        "road_z": 6350.0, "back_gate": (-6162.6, 6343),
        "truck_half": 1.75, "truck": [(-6444, 6235), (-6330, 6226), (-6264, 6215), (-6264, 6168), (-6264, 6130), (-6340, 6111), (-6390, 6126), (-6444, 6132.4)],
        "words": [("BeepisWords", "Elevator", -24, 27.4, 0.46, 0.0062, "Color(0.13, 0.25, 0.2, 1)", "BEEPIS\\nWE BUY GRAIN")],
        "trees": [trees(MIXED, 6, (-6347, 6052, -6256, 6100), 12.0, 112, (8, 12))]},
    "Fruit stand": {
        "piece": 5, "side": "e", "title": "The fruit stand on the highway, north of Oxgate", "open": True,
        "buildings": [("FruitStand", "kit_farm_stand_painted", -6425.8, 6014, "w", "#8a6f4d")],
        # a lay-by: in at one end, out at the other
        "paint": [("LayBy", "gravel", -6430, 6020.4, -6414, 6060), ("In", "gravel", HWY + ROAD, 6022, -6430, 6028.6), ("Out", "gravel", HWY + ROAD, 6051.8, -6430, 6058), ("Trodden", "dirt", -6430, 6009.6, -6421.4, 6020.4)],
        "plain_bays": [("Row", -6419.6, 6027.6, -6414.2, 6049.2)], "cars": [("base:pickup", -6416.9, 6034.4, "e", GREEN)],
        "stands": [("Table", "oxgate_picnic_table_painted", -6418, 6014.6, "s")], "gates": [6025.3, 6054.9],
        "trees": [trees(OAKS, 1, (-6412, 6006, -6404, 6020), 6.0, 111, (9, 11))]},
    "Lumber yard": {
        # trucks: in by the north gate, down between the two sheds into the yard, load, and off by the south one; the shop's own customers
        # park in front of its door and come and go by the south gate
        "piece": 6, "side": "w", "title": "Truss and Daughters, lumber and coal, on the highway north of Oxgate", "wide": True,
        "level": {"name": "oxgate_lumber_yard", "y": 24.65, "face": 8.0, "line": (-6676, 5476, -6518, 5568)},
        "buildings": [("LumberYard", "oxgate_lumber_yard_painted", -6597, 5522, "s", "#a98a5c")],
        "yard": [(-6667, 5494.6, -6569.4, 5559.4)],
        "paint": [("TruckIn", "gravel", -6572, 5476.5, HWY - ROAD, 5483.5), ("Between", "gravel", -6571, 5483.5, -6563, 5524), ("Edge", "dirt", -6671, 5486, -6666.5, 5558),
                  ("Lot", "worn", -6563, 5524, -6521, 5556.4), ("LotWay", "gravel", -6547, 5556.4, -6540, 5588.4),
                  ("OutLeg", "gravel", -6616, 5559, -6608, 5588.4), ("TruckOut", "gravel", -6616, 5588.4, HWY - ROAD, 5595.6)],
        "bays": [("RowShop", -6562, 5525.6, -6524.2, 5531), ("RowMid", -6558.6, 5538, -6523.5, 5548.8)],
        "cars": [("base:pickup", -6552.55, 5528.3, "n", TAN), ("base:pickup", -6530.95, 5528.3, "s", GREEN), ("base:van", -6541.05, 5540.7, "s", CREAM)],
        "lamps": [(-6521.6, 5560, 90), (-6561.6, 5558.6, 0)], "gates": [5480, 5592],
        "truck_half": 1.75, "truck": [(-6456, 5480), (-6567, 5482), (-6567, 5512), (-6612, 5512), (-6612, 5570), (-6606, 5592), (-6456, 5592)],
        "words": [("LumberWords", "LumberYard", 57, 3.69, -2.5, 0.0044, "Color(0.13, 0.25, 0.2, 1)", "TRUSS & DAUGHTERS   lumber and coal")],
        "trees": [trees(MIXED, 5, (-6720, 5572, -6655, 5606), 11.0, 121, (8, 12))]},
    "Truck stop": {
        # trucks: in by the north gate, off the drive onto the apron, under the tall canopy to the bays behind the shop, back out past its
        # north side, and round the east end to the lorry park and the south gate; cars have a gate, a lot and pumps of their own
        "piece": 7, "side": "e", "title": "Ostrander's truck stop on the highway, north of Oxgate", "wide": True,
        "level": {"name": "oxgate_truck_stop", "y": 22.7, "face": 10.0, "line": (-6349.5, 5168, -6251, 5306)},
        "buildings": [("TruckStop", "oxgate_truck_stop_painted", -6300, 5237, "w", "#b0a48e")],
        "yard": [(-6339, 5178, -6261, 5296)],
        "paint": [("NorthDrive", "asphalt", HWY + ROAD, 5152, -6167, 5162), ("Apron", "asphalt", -6350, 5162, -6338.6, 5229), ("EastDrive", "asphalt", -6177, 5162, -6167, 5401),
                  ("SouthDrive", "asphalt", HWY + ROAD, 5401, -6167, 5411), ("NorthCorner", "asphalt", -6187, 5162, -6177, 5170), ("SouthCorner", "asphalt", -6187, 5393, -6177, 5401),
                  ("LorryPark", "gravel", -6167, 5152, -6102, 5418),
                  ("CarIn", "asphalt", HWY + ROAD, 5301.5, -6385, 5308.5), ("Lot", "worn", -6385, 5300, -6310, 5331), ("Front", "asphalt", -6350, 5237, -6338.6, 5300), ("Walk", "walk", -6323, 5296.4, -6320.6, 5300)],
        "bays": [("RowMid", -6368, 5308.6, -6314, 5319.4), ("RowSouth", -6368, 5325.4, -6314, 5330.8)],
        "stands": [("Lorry1", "mrmc_lorry", -6124, 5204, "e"), ("Lorry2", "quarry_lorry", -6126, 5221, "e"), ("Trailer", "pharma_trailer", -6122, 5317, "e"), ("Lorry3", "mrmc_lorry", -6125, 5333.4, "w")],
        "cars": [("base:sedan", -6350.45, 5311.3, "n", GREY), ("base:van", -6336.95, 5316.7, "n", CREAM), ("base:pickup", -6361.25, 5328.1, "s", BLUE), ("base:sedan", -6323.45, 5311.3, "s", RED), ("base:van", -6331.55, 5328.1, "n", GREEN)],
        "lamps": [(-6388, 5311, 180), (-6310, 5333, 0), (-6165, 5190, 0), (-6165, 5290, 0), (-6165, 5384, 0)], "gates": [5157, 5406, 5305],
        "truck_half": 1.75, "truck": [(-6444, 5157), (-6345, 5170), (-6345, 5202), (-6303, 5202), (-6276, 5202), (-6276, 5223.4), (-6303, 5223.4), (-6200, 5157), (-6172, 5280), (-6140, 5270), (-6200, 5406), (-6444, 5406)],
        "around": [(-6344, 5270), (-6328.5, 5237)],
        "words": [("PylonWords", "TruckStop", 48, 13.06, 34.37, 0.0066, "Color(0.72, 0.1, 0.08, 1)", "OSTRANDER'S"),
                  ("PylonSmall", "TruckStop", 48, 12.3, 34.37, 0.0044, "Color(0.1, 0.27, 0.28, 1)", "SHOWERS"),
                  ("CanopyWords", "TruckStop", 9, 5.03, 34.08, 0.0046, "Color(0.72, 0.1, 0.08, 1)", "OSTRANDER'S   Loretta cooks here")],
        "trees": [trees(OAKS, 3, (-6246, 5180, -6192, 5385), 30.0, 131, (9, 12))]},
}
BUILT = int(next((a.split("=")[1] for a in sys.argv[1:] if a.startswith("--built=")), 7))  #                                                  # the pieces that stand


def block_name(sq):
    return "oxgate_highway_%d_%d" % (-sq[0], sq[1])


def square_of(x, z):
    return int(math.floor(x / CELL + .5)), int(math.floor(z / CELL + .5))


def turned(model_x, model_z, x, z, facing):
    _, a, b, c, d = FACE[facing]
    return x + a * model_x + b * model_z, z + c * model_x + d * model_z


def drawn(model, x, z, facing):
    """A model's outline on the ground, all it draws: (x0, z0, x1, z1)."""
    lo, hi = P.model(model)["box"]
    pts = [turned(a, b, x, z, facing) for a in (lo[0], hi[0]) for b in (lo[2], hi[2])]
    return min(p[0] for p in pts), min(p[1] for p in pts), max(p[0] for p in pts), max(p[1] for p in pts)


def standing():
    return {n: p for n, p in PLACES.items() if p["piece"] <= BUILT}


def bay_lines(row):
    """The white lines of a row of bays, and the middle of each bay's open end and its back."""
    label, x0, z0, x1, z1 = row
    along = x1 - x0 > z1 - z0
    n = int(round((x1 - x0 if along else z1 - z0) / STALL_W))
    lines = [(x0 + k * STALL_W - .06, z0, x0 + k * STALL_W + .06, z1) if along else (x0, z0 + k * STALL_W - .06, x1, z0 + k * STALL_W + .06) for k in range(n + 1)]
    a, b = (z0, z1) if along else (x0, x1)
    deep = [(a + b) / 2] if b - a < 8 else [a + STALL / 2, b - STALL / 2]
    spots = [(x0 + (k + .5) * STALL_W, d) if along else (d, z0 + (k + .5) * STALL_W) for k in range(n) for d in deep]
    return lines, spots


def squares():
    """Everything that stands, by the square it is in: {square: {...}}."""
    out = {}
    at = lambda sq: out.setdefault(sq, {"places": [], "paint": [], "buildings": [], "cars": [], "lamps": [], "things": [], "stands": [], "words": [], "trees": []})
    for name, p in standing().items():
        def lay(label, colour, box):
            for i in range(square_of(box[0] + .01, 0)[0], square_of(box[2] - .01, 0)[0] + 1):
                for j in range(square_of(0, box[1] + .01)[1], square_of(0, box[3] - .01)[1] + 1):
                    b = (max(box[0], i * CELL - 50), max(box[1], j * CELL - 50), min(box[2], i * CELL + 50), min(box[3], j * CELL + 50))
                    if b[2] - b[0] > .05 and b[3] - b[1] > .05:
                        at((i, j))["paint"].append((label, colour, b))
                        if name not in out[i, j]["places"]:
                            out[i, j]["places"].append(name)
        for label, colour, *box in p["paint"]:
            lay(label, colour, box)
        for row in p.get("bays", []):
            for k, line in enumerate(bay_lines(row)[0]):
                lay("%s%d" % (row[0], k + 1), "line", line)
        for kind in ("buildings", "stands", "cars"):
            for t in p.get(kind, []):
                at(square_of(*((t[2], t[3]) if kind != "cars" else (t[1], t[2]))))[kind].append(t)
        for t in p.get("lamps", []):
            at(square_of(t[0], t[1]))["lamps"].append(t)
        for t in p.get("things", []):
            at(square_of(t[1], t[3]))["things"].append(t)
        for t in p.get("words", []):
            b = next(b for b in p["buildings"] if b[0] == t[1])
            at(square_of(b[2], b[3]))["words"].append(t + (b,))
        for t in p.get("trees", []):
            a = t["area"]
            at(square_of((a[0] + a[2]) / 2, (a[1] + a[3]) / 2))["trees"].append(t)
    return out


def materials(model):
    """A model's materials: {name: is it painted (does it wear a picture)}."""
    raw = open(os.path.join(P.MODELS, model + ".glb"), "rb").read()
    doc = json.loads(raw[20:20 + int.from_bytes(raw[12:16], "little")])
    return {m.get("name", ""): "baseColorTexture" in m.get("pbrMetallicRoughness", {}) for m in doc.get("materials", [])}


def has_glass(model):
    return materials(model).get("glass") is False


def unlit(model, entries):
    """What keeps a building's windows dark at night, in plain words."""
    out = []
    if any(materials(model).values()):
        for m in [model] + ([model + "_far"] if P.has(model + "_far") else []):
            if not entries.get(m, {}).get("lit", {}).get("windows"):
                out.append("%s has no windows in mods/base/painted.json (tools/make_painted_json.py --add)" % m)
        if not P.has(model + "_far"):
            out.append("%s has no far version" % model)
    elif not has_glass(model):
        out.append("%s has neither painted windows nor glass" % model)
    return out


def write(sq, S):
    nm = block_name(sq)
    cx, cz = sq[0] * CELL, sq[1] * CELL
    num = lambda v: ("%.3f" % v).rstrip("0").rstrip(".").replace("-0", "0") if abs(v) < .0005 else ("%.3f" % v).rstrip("0").rstrip(".")
    where = lambda x, z, y=0.0: "%s, %s, %s" % (num(x - cx), num(y), num(z - cz))
    basis = lambda f: "Transform3D(%d, 0, %d, 0, 1, 0, %d, 0, %d, " % FACE[f][1:]
    title = PLACES[S["places"][0]]["title"] if S["places"] else "Beside the highway, Oxgate"
    scatter = [dict(t, area=[round(v, 2) for v in (t["area"][0] - cx, t["area"][1] - cz, t["area"][2] - cx, t["area"][3] - cz)]) for t in S["trees"]]
    out = ['[gd_scene format=3]', '',
           '[ext_resource type="Script" path="res://core/blocks/block.gd" id="block"]',
           '[ext_resource type="Script" path="res://core/blocks/paint.gd" id="paint"]']
    out += ['[ext_resource type="Script" path="res://core/blocks/spawn.gd" id="spawn"]'] if S["cars"] or S["things"] else []
    out += ['[ext_resource type="Script" path="res://core/blocks/lamp.gd" id="lamp"]'] if S["lamps"] else []
    out += ['[ext_resource type="Script" path="res://core/blocks/night_glass.gd" id="night_glass"]'] if any(has_glass(b[1]) for b in S["buildings"]) else []
    out += ['[ext_resource type="PackedScene" path="res://mods/base/models/%s.glb" id="%s"]' % (m, m) for m in sorted({b[1] for b in S["buildings"] + S["stands"]})]
    out += ['', '[node name="%s" type="Node3D"]' % nm, 'script = ExtResource("block")', 'title = "%s"' % title, 'ground_color = %s' % PASTURE,
            'more = ' + json.dumps({"roads": False, "pavement_ring": False, "land_ground": True, "paint_reach": 50, "scatter": scatter}),
            'metadata/_about = "Oxgate\'s highway (docs/towns/oxgate_town.md). Written by tools/make_oxgate_highway.py: do not edit by hand."', '']

    def folder(name, things):
        return ['[node name="%s" type="Node3D" parent="."]' % name, ''] if things else []
    out += folder("Paint", S["paint"])
    seen = {}
    for label, colour, b in S["paint"]:
        seen[label] = seen.get(label, 0) + 1
        out += ['[node name="%s" type="Node3D" parent="Paint"]' % (label if seen[label] == 1 else "%s_%d" % (label, seen[label])),
                'transform = %s%s)' % (basis("s"), where((b[0] + b[2]) / 2, (b[1] + b[3]) / 2)), 'script = ExtResource("paint")',
                'size = Vector2(%s, %s)' % (num(b[2] - b[0]), num(b[3] - b[1])), 'color = %s' % COLOURS[colour], '']
    out += folder("Buildings", S["buildings"] + S["stands"] + S["words"])
    for label, model, x, z, f, far in S["buildings"]:
        out += ['[node name="%s" parent="Buildings" instance=ExtResource("%s")]' % (label, model), 'transform = %s%s)' % (basis(f), where(x, z)),
                'metadata/pad = %s' % ('"%s"' % label.lower() if not any(PLACES[n].get("wide") and b in PLACES[n]["buildings"] for n in S["places"] for b in [(label, model, x, z, f, far)]) else "false"), 'metadata/height = %.1f' % P.model(model)["box"][1][1], 'metadata/walk_in = true', 'metadata/far_color = "%s"' % far, '']
        if has_glass(model):                                # (a plain model's panes; a painted one's windows are lit by mods/base/painted.json alone)
            out += ['[node name="NightGlass" type="Node3D" parent="Buildings/%s"]' % label, 'script = ExtResource("night_glass")', 'target = NodePath("..")', 'role = "glass"', 'share = 0.5', 'by_world = true', '']
    for label, model, x, z, f in S["stands"]:
        out += ['[node name="%s" parent="Buildings" instance=ExtResource("%s")]' % (label, model), 'transform = %s%s)' % (basis(f), where(x, z)), 'metadata/pad = false', '']
    for label, _, mx, my, mz, size, colour, text, b in S["words"]:
        x, z = turned(mx, mz, b[2], b[3], b[4])
        out += ['[node name="%s" type="Label3D" parent="Buildings"]' % label, 'transform = %s%s)' % (basis(b[4]), where(x, z, my)), 'metadata/pad = false',
                'pixel_size = %s' % size, 'shaded = true', 'double_sided = false', 'modulate = %s' % colour, 'outline_size = 0', 'font_size = 96', 'text = "%s"' % text, '']
    out += folder("Vehicles", S["cars"])
    for k, (thing, x, z, f, colour) in enumerate(S["cars"]):
        out += ['[node name="Car%d" type="Node3D" parent="Vehicles"]' % (k + 1), 'transform = %s%s)' % (basis(f), where(x, z, .3)), 'script = ExtResource("spawn")',
                'thing = "%s"' % thing, 'use_color = true', 'color = %s' % colour, '']
    out += folder("Things", S["things"])
    for k, (thing, x, y, z) in enumerate(S["things"]):
        out += ['[node name="Thing%d" type="Node3D" parent="Things"]' % (k + 1), 'transform = %s%s)' % (basis("s"), where(x, z, y)), 'script = ExtResource("spawn")', 'thing = "%s"' % thing, '']
    out += folder("Lamps", S["lamps"])
    for k, (x, z, deg) in enumerate(S["lamps"]):
        c, s = round(math.cos(math.radians(deg)), 5), round(math.sin(math.radians(deg)), 5)
        out += ['[node name="Lamp%d" type="Node3D" parent="Lamps"]' % (k + 1), 'transform = Transform3D(%s, 0, %s, 0, 1, 0, %s, 0, %s, %s)' % (c, s, -s, c, where(x, z)), 'script = ExtResource("lamp")', '']
    from oxgate_blocks import railings
    text = railings.add_rails("\n".join(out), "oxgate_grain_elevator_painted", railings.gallery())
    open(os.path.join(OUT, nm + ".tscn"), "w", encoding="utf-8", newline="\n").write(text)


def earthworks():
    """A place wider than its square stands on one level (a building's own level patch stops short of a square's edge)."""
    out = []
    for p in standing().values():
        v = p.get("level")
        if v:
            x0, z0, x1, z1 = v["line"]
            out.append({"name": v["name"], "kind": "works", "ways": ["col_-4_2"], "face": v["face"], "bare": True, "color": "",
                        "levels": [{"how": "set", "y": v["y"], "line": [[x0, z0], [x1, z0], [x1, z1], [x0, z1]]}], "ramps": []})
    return out


def cells():
    """The map's cells for the highway's squares (tools/make_region.py)."""
    return [{"at": list(sq), "block": "base:" + block_name(sq)} for sq in sorted(squares())]


# ------------------------------------------------------------------ the checks
GRID = 0.25
ROUTES = {}
ROUTES_FILE = os.path.join(HERE, "oxgate_highway_routes.json")


def world_solid(model, x, z, facing, y0, y1):
    """The outlines of what stands between two heights in a placed model, on the map."""
    return [tuple(turned(px, pz, x, z, facing) for px, pz in s) for s in P.shadow(P.model(model)["solid"], y0, y1)]


def near(outlines, r, box):
    """The squares of a GRID m net, over `box`, where something r wide each way from its middle cannot be."""
    out = set()
    for s in outlines:
        x0, x1, z0, z1 = min(p[0] for p in s) - r, max(p[0] for p in s) + r, min(p[1] for p in s) - r, max(p[1] for p in s) + r
        for i in range(math.ceil(max(x0, box[0]) / GRID), math.floor(min(x1, box[2]) / GRID) + 1):
            for k in range(math.ceil(max(z0, box[1]) / GRID), math.floor(min(z1, box[3]) / GRID) + 1):
                if (i, k) not in out and P.apart((i * GRID, k * GRID), s) < r - 1e-6:
                    out.add((i, k))
    return out


def flood(free, starts):
    """Everywhere joined to the starts, each square with the one it was come to from (nearest first)."""
    todo, seen = collections.deque(q for q in starts if q in free), {q: None for q in starts if q in free}
    while todo:
        i, k = todo.popleft()
        for q in ((i + 1, k), (i - 1, k), (i, k + 1), (i, k - 1)):
            if q in free and q not in seen:
                seen[q] = (i, k)
                todo.append(q)
    return seen


def way_to(seen, q):
    """The way a flood came to q, a point about every metre: [[x, z], ...]."""
    out = []
    while q is not None:
        out.append(q)
        q = seen[q]
    out = out[::-4][:-1] + [out[0]] if len(out) > 1 else out
    return [[round(i * GRID, 2), round(k * GRID, 2)] for i, k in out]


rect = lambda x0, z0, x1, z1: ((x0, z0), (x1, z0), (x1, z1), (x0, z1))
CAR = 1.1                                                   # half a car's width and a hand (a pickup is 2 m wide)


def check_place(name, p):
    """What is wrong with one place, in plain words."""
    import plan_oxgate_districts as D                       # (the drawing: SITES; it reads the map, so make_region.py is spared it)
    bad = []
    drives, walks, rigs = [], [], []                        # (what tools/oxgate_highway.gd goes along in the game)
    site = next(s for s in D.SITES if s[1] == name)
    side = 1 if p["side"] == "e" else -1
    solid = [("building " + b[0], b[1], b[2], b[3], b[4]) for b in p["buildings"]] + [(s[0], s[1], s[2], s[3], s[4]) for s in p.get("stands", [])]
    fences = [("a fence in the drive", rect(HWY + side * 24 - .1, p["gates"][0] - 7, HWY + side * 24 + .1, p["gates"][0] + 7))] if BREAK == "shut" else []
    crates = []
    b = p["buildings"][0]
    ways_in = P.doorways(P.model(b[1])["solid"], 0.0) or P.doorways(P.model(b[1])["solid"], 0.08)
    if BREAK == "door" and ways_in:                        # a crate in the front doorway (the fruit stand has none)
        d = max(ways_in, key=lambda d: d[1])
        cx, cz = turned((d[0] + d[2]) / 2, (d[1] + d[3]) / 2, b[2], b[3], b[4])
        crates = [("a crate in the door", rect(cx - .6, cz - .6, cx + .6, cz + .6))]
    lamps = [("a lamp", rect(x - .1, z - .1, x + .1, z + .1)) for x, z, _ in p.get("lamps", [])] + ([("a lamp by the road", rect(HWY + side * 9, p["gates"][0] + 8, HWY + side * 9.2, p["gates"][0] + 8.2))] if BREAK == "road" else [])
    cars = [("a car", (lambda a, b: rect(x - a, z - b, x + a, z + b))(*((2.3, 1.0) if f in "ew" else (1.0, 2.3)))) for _, x, z, f, _ in p.get("cars", [])]
    heaps = [("a thing", rect(x - .35, z - .35, x + .35, z + .35)) for _, x, _, z in p.get("things", [])]
    # near the road, and in each other's way
    boxes = [(n, drawn(m, x, z, f)) for n, m, x, z, f in solid]
    loose = [(n, (min(q[0] for q in s), min(q[1] for q in s), max(q[0] for q in s), max(q[1] for q in s))) for n, s in lamps + cars + heaps + fences]
    for n, b in boxes + loose:
        reach = min(abs(b[0] - HWY), abs(b[2] - HWY))
        if reach < CLEAR or (b[0] - HWY) * side < 0:
            bad.append("%s stands %.1f m from the highway's middle" % (n, reach))
    everything = boxes + loose
    yards = {}                                              # (a model with a yard of its own: by what stands in it, not by its box)
    for b in p["buildings"] if p.get("wide") else []:
        yards["building " + b[0]] = near(world_solid(b[1], b[2], b[3], b[4], .3, 1.75), .1, drawn(*b[1:5]))
    for i, (n, a) in enumerate(everything):
        for m, b in everything[i + 1:]:
            if n in yards:
                if any(b[0] <= q[0] * GRID <= b[2] and b[1] <= q[1] * GRID <= b[3] for q in yards[n]):
                    bad.append("%s stands in %s" % (m, n))
                continue
            if n != "a thing" and a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]:
                bad.append("%s and %s in one place" % (n, m))
    for t in p.get("trees", []):
        a = t["area"]
        for n, b in everything + [(q[0], q[2:]) for q in p["paint"]]:
            if a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]:
                bad.append("trees may grow in %s" % n)
    for label, _, x0, z0, x1, z1 in p["paint"]:              # the highway's own marker posts, one every 50 m each side (mods/base/ways/ways_look.json)
        if min(abs(x0 - HWY), abs(x1 - HWY)) < 8 and math.floor((z1 + .5) / 50) * 50 > z0 - .5:
            bad.append("a marker post of the highway's stands in %s" % label)
    # room for the cars the drawing asks
    spots = [s for row in p.get("bays", []) + p.get("plain_bays", []) for s in bay_lines(row)[1]]
    want = site[6] + (100 if BREAK == "bays" else 0)
    if len(spots) < want:
        bad.append("%d spaces, and the drawing asks for %d" % (len(spots), want))
    # a car: from the highway in, to every bay, along every lane, and out again
    xs = [v for q in p["paint"] for v in (q[2], q[4])]
    zs = [v for q in p["paint"] for v in (q[3], q[5])]
    area = (min(xs) - 2, min(zs) - 2, max(xs) + 2, max(zs) + 2)
    ground = set()
    for _, colour, x0, z0, x1, z1 in p["paint"] + [("", "asphalt", *y) for y in p.get("yard", [])]:
        if colour in DRIVEN + ("walk",):                    # (a car may cross a painted walk)
            ground |= {(i, k) for i in range(math.ceil(x0 / GRID), math.floor(x1 / GRID) + 1) for k in range(math.ceil(z0 / GRID), math.floor(z1 / GRID) + 1)}
    n = round(CAR / GRID)
    held = lambda half: {q for q in ground if all((q[0] + a, q[1] + b) in ground for a, b in ((-half, 0), (half, 0), (0, -half), (0, half), (-half, -half), (half, half), (-half, half), (half, -half)))}
    hard = [s for _, m, x, z, f in solid for s in world_solid(m, x, z, f, .3, 1.6)] + [s for _, s in lamps + fences + crates]
    free = held(n) - near(hard, CAR, area)
    gates = [(round((HWY + side * (ROAD + 1.5)) / GRID), round(z / GRID)) for z in p["gates"]]
    if p.get("back_gate"):                                  # (a way in from another road; the trucks' way and the staff's need not join)
        gates.append(tuple(round(v / GRID) for v in p["back_gate"]))
    been = flood(free, gates if p.get("back_gate") else gates[:1])
    for z, g in zip(p["gates"], gates):
        if g not in been:
            bad.append("the way in at z %.0f does not join" % z)
    parked = near([s for _, s in cars], CAR, area)
    lane = flood(free - parked, gates[-1:] if p.get("back_gate") else gates[:1])
    for i, g in enumerate(gates):
        if g in lane:
            drives.append(way_to(lane, g))
    if lane and spots:                                      # (and as far in as the lane goes)
        drives.append(way_to(lane, max(lane, key=lambda q: math.dist(q, gates[-1 if p.get("back_gate") else 0]))))
    for a in p.get("around", []):
        drives.append(way_to(lane, (round(a[0] / GRID), round(a[1] / GRID)))) if (round(a[0] / GRID), round(a[1] / GRID)) in lane else None
    lost = sum((round(x / GRID), round(z / GRID)) not in flood_to(lane, free, (x, z)) for x, z in spots)
    if lost:
        bad.append("%d of %d spaces cannot be driven to" % (lost, len(spots)))
    for a in p.get("around", []):
        if (round(a[0] / GRID), round(a[1] / GRID)) not in been:
            bad.append("the lane is shut at (%.0f, %.0f)" % a)
    half = p.get("truck_half")
    if half:                                                # a truck's own way round: this much room each side of its middle, all the way
        room = held(round(half / GRID)) - near(hard + [s for _, s in cars], half, area)
        way = flood(room, [(round(p["truck"][0][0] / GRID), round(p["truck"][0][1] / GRID))])
        for a in p["truck"]:
            if (round(a[0] / GRID), round(a[1] / GRID)) not in way:
                bad.append("a truck is stopped before (%.0f, %.0f)" % a)
            else:
                rigs = [way_to(way, (round(a[0] / GRID), round(a[1] / GRID)))]
    # on foot: every doorway somebody could reach in the model by itself, they still can
    doors = 0
    for label, model, x, z, f, _ in p["buildings"]:
        b = drawn(model, x, z, f)
        room = (b[0] - 3, b[1] - 3, b[2] + 3, b[3] + 3)
        cells_ = {(i, k) for i in range(math.ceil(room[0] / GRID), math.floor(room[2] / GRID) + 1) for k in range(math.ceil(room[1] / GRID), math.floor(room[3] / GRID) + 1)}
        own = world_solid(model, x, z, f, .55, 1.75)
        others = [s for n_, m, ax, az, af in solid if (m, ax, az) != (model, x, z) for s in world_solid(m, ax, az, af, .3, 1.75)] + [s for _, s in lamps + cars + heaps + fences + crates]
        start = [(math.ceil(room[0] / GRID), math.ceil(room[1] / GRID))]
        alone = flood(cells_ - near(own, .3, room), start)
        now = flood(cells_ - near(own + others, .3, room), start)
        for d in {tuple(round(v, 1) for v in d) for fl in (0.0, .08, .1) for d in P.doorways(P.model(model)["solid"], fl)}:
            mid = turned((d[0] + d[2]) / 2, (d[1] + d[3]) / 2, x, z, f)
            around_ = {(round(mid[0] / GRID) + i, round(mid[1] / GRID) + k) for i in (-1, 0, 1) for k in (-1, 0, 1)}
            doors += bool(around_ & alone.keys())
            if around_ & alone.keys() and not around_ & now.keys():
                bad.append("the door of %s at (%.1f, %.1f) is shut" % (label, *mid))
            wide_x = d[2] - d[0] > d[3] - d[1]
            ends = [turned((d[0] + d[2]) / 2 + (0 if wide_x else u), (d[1] + d[3]) / 2 + (u if wide_x else 0), x, z, f) for u in (-1.0, 1.0)]
            if all((round(e[0] / GRID), round(e[1] / GRID)) in now for e in ends):
                walks.append([label] + [[round(v, 2) for v in e] for e in ends])
        if len(now) < .97 * (len(alone) - len(near(others, .3, room) & alone.keys())):
            bad.append("a part of %s can no longer be walked to" % label)
    if not doors and not p.get("open"):                    # ("open": a stand, all counter and no room)
        bad.append("no door anyone can walk to")
    ROUTES[name] = {"squares": sorted({square_of(b[2], b[3]) for b in p["buildings"]} | {square_of(*a) for w in drives + rigs for a in w}), "buildings": [b[0] for b in p["buildings"]],
                    "drives": [w for w in drives if len(w) > 2], "walks": sorted(walks), "trucks": rigs,
                    "paving": [list(t[2:]) for t in p["paint"] if t[1] in DRIVEN] + [list(y) for y in p.get("yard", [])] if rigs else []}
    return bad, len(spots), doors


def flood_to(lane, free, spot):
    """A bay is driven to if a car's own way out of it, over its bay, comes to the lane."""
    x, z = spot
    q = (round(x / GRID), round(z / GRID))
    here = {(i, k) for i in range(q[0] - 26, q[0] + 27) for k in range(q[1] - 26, q[1] + 27) if (i, k) in free}
    got = flood(here, [q])
    return got if got.keys() & lane.keys() else {}


def check():
    ok = True
    S = squares()
    if BREAK == "square":
        S[(-64, 75)] = S.pop(sorted(S)[0])
    mine = {"base:" + block_name(sq) for sq in S}
    region = json.load(open(REGION, encoding="utf-8"))
    taken = {tuple(c["at"]): c["block"] for c in region["cells"] if not str(c["block"]).startswith("base:oxgate_highway_")}
    both = sorted("%s has %s" % (sq, taken[sq]) for sq in S if sq in taken)
    bad = both[:]
    for sq, s in sorted(S.items()):
        b = [(q[0], drawn(*q[1:5])) for q in s["buildings"] + s["stands"]]
        over = [n for n, r in b if min(r[0] - sq[0] * CELL, r[1] - sq[1] * CELL) < -INSIDE - .01 or max(r[2] - sq[0] * CELL, r[3] - sq[1] * CELL) > INSIDE + .01]
        wide = {q[0] for n in s["places"] if PLACES[n].get("wide") for q in PLACES[n]["buildings"]}      # (it stands on a level of its own)
        bad += ["%s: %s lies over the square's edge" % (block_name(sq), n) for n in over if BREAK != "square" and n not in wide]
        if len(s["paint"]) > PAINT_MOST:
            bad.append("%s: %d painted, and a square can have %d" % (block_name(sq), len(s["paint"]), PAINT_MOST))
        most = STOCK_MOST if any(PLACES[n].get("stock") for n in s["places"]) else CARS_MOST
        if len(s["cars"]) > most:
            bad.append("%s: %d parked cars, and %d is the most" % (block_name(sq), len(s["cars"]), most))
        if not BREAK:
            write(sq, s)
        print("  %-24s %d buildings, %d painted, %d cars, %d lamps: %s" % (block_name(sq), len(s["buildings"]), len(s["paint"]), len(s["cars"]), len(s["lamps"]), ", ".join(s["places"])))
    if not BREAK:
        for f in os.listdir(OUT):                           # (a square that is no longer one of these)
            if f.startswith("oxgate_highway_") and f.endswith(".tscn") and "base:" + f[:-5] not in mine:
                os.remove(os.path.join(OUT, f))
    total = [0, 0, 0]
    for name, p in standing().items():
        wrong, spaces, doors = check_place(name, p)
        used = [b[1] for b in p["buildings"] + p.get("stands", [])]
        cost = [len(used), sum(P.model(m)["tris"] for m in used), sum(P.model(m)["surfaces"] for m in used)]
        total = [a + b for a, b in zip(total, cost)]
        print("  %-24s %d spaces, %d doors to walk in by%s: %s" % (name, spaces, doors, ("; %d models, %d triangles, %d surfaces" % tuple(cost)) if "--count" in sys.argv else "", "; ".join(wrong) or "right"))
        bad += wrong
        for m in used:                                      # no plain model where its painted one is ready
            if P.has(m + "_painted"):
                bad.append("%s has a painted one" % m)
    if "--count" in sys.argv:
        print("  in all: %d models, %d triangles, %d surfaces near by" % tuple(total))
    entries = json.load(open(os.path.join(HERE, "..", "mods", "base", "painted.json"), encoding="utf-8"))["models"]
    houses = sorted({b[1] for p in standing().values() for b in p["buildings"]})
    if BREAK == "lights":                                   # one far version's windows not written down
        entries.pop(next(m for m in houses if P.has(m + "_far")) + "_far", None)
    bad += [w for m in houses for w in unlit(m, entries)]
    for b in both:
        print("  taken: " + b)
    ok = not bad
    if not BREAK:
        rows = ["%s: %s" % (json.dumps(n), json.dumps(r, separators=(",", ":"))) for n, r in ROUTES.items()]
        open(ROUTES_FILE, "w", encoding="utf-8", newline="\n").write("{\n" + ",\n".join(rows) + "\n}\n")
    print("OXGATE_HIGHWAY: %s (%d places in %d squares%s)" % ("PASS" if ok else "FAIL", len(standing()), len(S), "" if ok else ", %d faults, the first: %s" % (len(bad), bad[0])))
    return ok


if __name__ == "__main__":
    raise SystemExit(0 if check() else 1)
