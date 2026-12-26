"""Oxgate's south side, a piece at a time: Bottom Road first (docs/towns/oxgate_town.md, "The south side and the fairgrounds").

The lots are the drawing's own (tools/oxgate_south_lots.json, from tools/plan_oxgate_districts.py): where each lot lies, how
wide, how far back its house stands and which side its drive is on. This script says who lives there, and that says the rest:
the house, the shed or garage, what is in the yard, the car, and whether anyone cuts the grass.

Piece one, Bottom Road east (x -7050 to the highway): the stores the family built and live over, their lot and the loading
door at its side; the homes on both sides of the road; the allotments behind. It all stands on the country road that is there.
Piece two, the fairgrounds: the county's, off Bottom Road. A gate for people, where the students' path will end; a drive to the
grass where cars are parked; a lane for trucks and animals at the east end, which goes on to the dirt oval a racing club rents;
the grandstand, four barns, three food stands. All of it north of SHORE.
Piece three, Bottom Road's west end and the two lanes below it: Heron Lane, which leaves Bottom Road and comes back to it, and
Withy Lane, which ends at its last house, on gravel wide enough to turn round. Houses further apart, turned to the lane.
Piece four, the east streets: Seventh, Ninth and Tenth, Forge, Wheeler, the east of Saddler, Turner and Viaduct Streets, with
pavements and lamps; the South School and its lot; the ground people rent behind. Tenth Street goes on to Bottom Road, which the
drawing stopped short of. Forge and Saddler Streets end as drawn, each with a paved place to turn.
Piece five, the west streets: Sixth, College, Brine, Hatter and Chandler, the west of Saddler, Turner and Viaduct Streets, and two
that bend, Kiln End and Bottom Street, which come out on Bottom Road; the Viaduct Street shops, Viaduct Park, the south church.

    python3 tools/make_oxgate_south.py              writes the squares' scenes, then the checks (OXGATE_SOUTH: PASS or FAIL)
    python3 tools/make_oxgate_south.py --break=road | overlap | twin | door | cars | nocell | saddler | turner | viaduct | track | shore | lane | grass | dark | path | orphan | short | carry | air | pave | marker | lamp      made faults, each must FAIL
                                                    (nothing is written)
"""
import re
import json
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import check_section  # noqa: E402  (the map checks' own rule of what a way runs through)
import all_or_nothing                                       # noqa: E402  (the scenes go in all together, or none does)
import oxgate_painted  # noqa: E402

OUT = os.path.join(HERE, "..", "mods", "base", "blocks")
BREAK = next((a.split("=", 1)[1] for a in sys.argv[1:] if a.startswith("--break=")), "")
CELL, INSIDE = 100.0, 48.5
ROAD_CLEAR = 9.0            # m from a road's middle line that nothing solid stands on (its shoulder and the people walking there)
ROAD_EDGE = 3.6             # m from its middle line to its paving's edge: a drive starts here
CARS_MOST, PAINT_MOST, TREES_MOST = 6, 40, 40      # a square's limits (docs/towns/oxgate_traps.md, Main Street 1)
SHORE = 9950.0              # nothing stands south of this z: the open water comes later (tools/plan_oxgate_town.py, SHORE: 10040 at the nearest)

# Each place's model, in one table: to put a painted one in where a plain one stands, change its name here.
STAND = {"stores": "oxgate_bottom_road_stores", "garage": "kit_garage", "shed": "kit_shed",
         "vegetables": "kit_backyard_a", "pool": "kit_backyard_b", "swing": "kit_backyard_c", "bays": "kit_bay_row_single_12_painted",
         "gate": "oxgate_fair_gate", "food": "kit_fair_stand", "barn": "oxgate_fair_barn", "poultry": "oxgate_fair_poultry_barn",
         "horses": "oxgate_fair_horse_barn", "grandstand": "oxgate_fair_grandstand", "school": "oxgate_south_school", "shops": "oxgate_viaduct_shops", "church": "oxgate_south_church", "swings": "oxgate_playground",
         "backstop": "oxgate_ballfield_backstop_painted", "bleachers": "oxgate_ballfield_bleachers_painted", "bales": "kit_hay_bales", "table": "oxgate_picnic_table"}
FLAT = {"vegetables", "pool", "swing", "bays", "bales", "table", "swings", "backstop", "bleachers"}      # no level pad, no box in the far view
# What the drawing calls a house, in the kit's models: (model, how often). A kind that is not here has no painted model yet, and
# its lot stays open grass (the apartments: 50 m of street, and the painted garden flats are 73 m).
HOUSES = {"house": [("kit_bungalow", 4), ("kit_gable_cottage", 5), ("kit_shotgun_house", 3), ("kit_cape_cod", 3)],
          "big house": [("kit_foursquare", 4), ("kit_victorian_frame", 3)],
          "duplex": [("mill_glebe_duplex", 1)], "fourplex": [("oxgate_fourplex_painted", 1)], "row": [("oxgate_row_five_painted", 1)],
          "country house": [("kit_ranch_house", 4), ("kit_farmhouse", 4), ("oxgate_country_gambrel_house", 2)]}
HOMES = {"house": 1, "big house": 1, "duplex": 2, "fourplex": 4, "row": 5, "country house": 1}
# Who lives there: (who, how often, garage or shed, yard, cars, lawn, tree)
WHO = [("an old couple who never moved", 4, "garage", "vegetables", 1, "kept", True),
       ("a family with three children", 5, "shed", "swing", 2, "worn", True),
       ("a man who mends cars for the street", 2, "garage", None, 3, "gravel", False),
       ("tenants who pay by the week", 5, None, None, 1, "worn", False),
       ("a widow who gave up the car", 2, "shed", None, 0, "long", True),
       ("a couple with work at the mall", 4, None, "pool", 1, "kept", False),
       ("a brother and sister who share it", 4, "shed", None, 2, "long", True)]
# In the streets, where people rent and move on, a few more
WHO_TOWN = WHO + [("three students who share it", 4, None, None, 2, "long", False),
                  ("a night nurse who sleeps till two", 3, None, "vegetables", 1, "kept", True),
                  ("a line worker and his mother", 5, "garage", "vegetables", 1, "kept", True),
                  ("nobody since the spring", 1, "shed", None, 0, "long", False),
                  ("a woman who fixes mowers", 2, "shed", None, 1, "gravel", False)]
WHO_FOUR = [("four tenants, and one mailbox that is always full", 4, None, None, 2, "worn", False), ("the owner on the ground floor and three tenants", 4, "garage", "vegetables", 2, "kept", True),
            ("a cook, a nurse, a drummer and a flat to let", 3, "shed", None, 2, "long", True), ("three flats let and a leak in the fourth", 3, None, None, 1, "gravel", False)]
WHO_ROW = [("five households and three cars", 4, None, None, 2, "worn", False), ("five households; the end one was born there", 4, "shed", None, 2, "kept", True),
           ("five households, one always moving out", 3, None, None, 2, "gravel", False), ("five households and somebody's drums", 3, "shed", None, 2, "long", True)]
ROW_DOORS = [-9.37, -3.6, -1.8, 4.27, 16.15]      # the foot of each home's steps along the row's front, from its middle; the fifth's are at the east end, SIDE_BACK m behind the front
SIDE_BACK = 4.7
PASTURE = "Color(0.36, 0.42, 0.27, 1)"
LAWN = {"kept": "Color(0.35, 0.46, 0.25, 1)", "worn": "Color(0.45, 0.45, 0.29, 1)", "long": "Color(0.4, 0.45, 0.25, 1)", "gravel": "Color(0.5, 0.47, 0.37, 1)"}
PAVEMENT = "Color(0.553, 0.553, 0.533, 1)"
GRAVEL, ASPHALT, PATH = "Color(0.62, 0.59, 0.53, 1)", "Color(0.24, 0.24, 0.25, 1)", "Color(0.64, 0.63, 0.59, 1)"
SOIL = ["Color(0.3, 0.23, 0.16, 1)", "Color(0.34, 0.27, 0.18, 1)", "Color(0.31, 0.36, 0.19, 1)", "Color(0.37, 0.4, 0.2, 1)"]
CARS = ["base:sedan", "base:pickup", "base:sedan", "base:switchback"]
COLOURS = ["Color(0.55, 0.17, 0.13, 1)", "Color(0.24, 0.33, 0.42, 1)", "Color(0.68, 0.66, 0.6, 1)", "Color(0.2, 0.28, 0.2, 1)", "Color(0.5, 0.42, 0.28, 1)", "Color(0.16, 0.16, 0.17, 1)"]
OAKS = {"models": ["models/tree_oak.glb"], "leaves": ["#5a8a4c", "#66944f", "#4f7e45"]}
MIXED = {"models": ["models/tree_oak.glb", "models/tree_oak.glb", "models/tree_poplar.glb"], "leaves": ["#5a8a4c", "#66944f", "#4f7e45"]}

# The squares of each piece: (i, j) -> its title. Built in this order; a square not named here has nothing of ours.
PIECES = {"bottom_east": {(i, j): "Bottom Road, Oxgate's south side" for i in range(-70, -64) for j in (95, 96) if (i, j) != (-65, 96)}}
PIECES["bottom_east"][(-69, 95)] = "The Bottom Road stores, Oxgate's south side"
PIECES["fair"] = {(i, j): "The county fairgrounds, Oxgate" for j in (96, 97, 98, 99) for i in range(-63, -56) if (i, j) != (-57, 99)}
# The town's streets, along the edges of the squares, each from corner to corner: corner (i, j) is at ((i - .5) * 100, (j - .5) * 100).
EAST = {"Seventh Street": ((-67, 88), (-67, 93)), "Ninth Street": ((-69, 91), (-69, 96)), "Tenth Street": ((-66, 91), (-66, 96)),
        "Viaduct Street": ((-67, 88), (-64, 88)), "Forge Street": ((-67, 89), (-65, 89)), "Saddler Street": ((-69, 91), (-65, 91)),
        "Turner Street": ((-69, 93), (-67, 93)), "Wheeler Street": ((-69, 94), (-64, 94))}
PIECES["east"] = {(i, j): None for j, a, b in ((87, -67, -65), (88, -68, -65), (89, -68, -66), (90, -69, -66), (91, -70, -66), (92, -70, -66), (93, -70, -65), (94, -70, -65)) for i in range(a, b + 1)}
# ...and the west ones; Saddler, Turner and Viaduct Streets run on. Hatter Street goes on to the corner at the park, 30 m past the drawing's end.
WEST = {"Sixth Street": ((-72, 88), (-72, 93)), "College Avenue": ((-71, 88), (-71, 89)), "Brine Street": ((-73, 89), (-73, 94)), "Hatter Street": ((-74, 89), (-70, 89)),
        "Chandler Street": ((-73, 92), (-69, 92)), "Saddler Street": ((-75, 91), (-65, 91)), "Turner Street": ((-75, 93), (-67, 93)), "Viaduct Street": ((-72, 88), (-64, 88))}
PIECES["west"] = {(i, j): None for j, a, b in ((87, -72, -68), (88, -74, -69), (89, -74, -69), (90, -75, -70), (91, -75, -71), (92, -75, -71), (93, -75, -71)) for i in range(a, b + 1)}
PIECES["west"].update({(-70, 89): "Viaduct Park, Oxgate", (-69, 89): "Viaduct Park, Oxgate", (-75, 89): "The end of Hatter Street, Oxgate's south side", (-73, 94): "Bottom Street, Oxgate's south side", (-72, 94): "Bottom Street, Oxgate's south side"})
GRID = dict(EAST, **WEST)
KERB, PAVE = 7.0, 11.0      # m from a street's middle line to its kerb, and to its pavement's inner edge
# where a street ends on no other: paved ground beside its end, to turn round on
TURNS = [("Forge Street", (-6550.0, 8850.0), (-6566.0, 8830.0, -6552.0, 8843.5)), ("Saddler Street", (-6550.0, 9050.0), (-6563.0, 9030.0, -6550.5, 9043.5)),
         ("Hatter Street", (-7450.0, 8850.0), (-7466.0, 8850.0, -7449.5, 8863.0)), ("Hatter Street", (-7050.0, 8850.0), (-7065.0, 8856.5, -7050.0, 8870.0))]
STREETS = ["Heron Lane", "Withy Lane", "row_6_1"] + list(GRID) + ["Kiln End", "Bottom Street"]       # the streets whose lots are built, where one of the squares holds them
FRONT = {"row_6_1": 10.0, "Viaduct Street": 9.0}   # m from a street's middle line to its lots (7.5 for the rest: tools/plan_oxgate_districts.py)
ROADS = [((-9650.0, 9550.0), (-3250.0, 9550.0)), ((-6450.0, 7950.0), (-6450.0, 10250.0))]        # middle lines, for the checks

# ---- the fairgrounds' ways and ground --------------------------------------------------------------------------------
DIRT_CLEAR = 6.5            # m from a dirt way's middle line that nothing solid stands on
OVAL_AT, OVAL = (-6010.0, 9830.0), (128.0, 78.0)
STAND_AT, STAND_Y = (-6010.0, 9706.0), 25.1         # the grandstand's middle, and the shelf it stands on: it is longer than a square
# The trucks' lane: off a place of Bottom Road, between the barns, to the oval's east end.
LANE = [(-5650.0, 9550.0), (-5664.0, 9584.0), (-5690.0, 9628.0), (-5712.0, 9672.0), (-5722.0, 9692.0), (-5737.0, 9708.0), (-5757.0, 9719.5), (-5780.0, 9727.5),
        (-5808.0, 9740.0), (-5838.0, 9757.0)]


def oval():
    """The dirt oval's places, some 21 m apart, clockwise from its east end."""
    dense = []
    for n in range(36001):
        a = math.radians(n / 100)
        c, s = math.cos(a), math.sin(a)
        dense.append((OVAL_AT[0] + OVAL[0] * math.copysign(abs(c) ** .7, c), OVAL_AT[1] + OVAL[1] * math.copysign(abs(s) ** .9, s)))
    far = [0.0]
    for a, b in zip(dense, dense[1:]):
        far.append(far[-1] + math.dist(a, b))
    count, out = round(far[-1] / 21.5), []
    for n in range(count):
        k = next(i for i, d in enumerate(far) if d >= far[-1] * n / count)
        out.append((round(dense[k][0], 1), round(dense[k][1], 1)))
    return out


# (the drawing's own curves, a place every 27 m; Heron Lane's east end comes to the corner of the squares 10 m west of where it was drawn)
HERON = [(-7430.0, 9550.0), (-7429.0, 9577.0), (-7428.9, 9604.0), (-7427.2, 9630.9), (-7420.4, 9657.0), (-7407.0, 9680.1), (-7388.1, 9699.0), (-7365.3, 9713.4), (-7341.2, 9725.5), (-7316.3, 9735.9), (-7290.9, 9745.1),
         (-7265.0, 9753.0), (-7238.9, 9759.7), (-7212.4, 9765.2), (-7185.7, 9769.2), (-7158.8, 9770.9), (-7131.9, 9769.6), (-7105.1, 9766.0), (-7078.6, 9761.0), (-7052.1, 9755.5), (-7025.7, 9750.0), (-6999.2, 9745.0),
         (-6972.4, 9741.4), (-6930.0, 9740.0), (-6892.0, 9746.1), (-6865.9, 9753.1), (-6840.3, 9761.5), (-6814.9, 9770.6), (-6789.5, 9779.9), (-6763.9, 9788.6), (-6737.9, 9795.7), (-6711.2, 9799.5), (-6684.4, 9797.8),
         (-6658.1, 9792.0), (-6633.0, 9782.4), (-6609.5, 9769.2), (-6588.3, 9752.6), (-6569.9, 9732.9), (-6555.9, 9710.1), (-6547.6, 9684.6), (-6543.3, 9657.9), (-6542.3, 9631.0), (-6544.8, 9604.0), (-6547.8, 9577.0),
         (-6550.0, 9550.0)]
WITHY = [(-6930.0, 9740.0), (-6932.6, 9766.4), (-6934.6, 9792.9), (-6939.7, 9819.0), (-6951.6, 9841.6), (-6968.2, 9860.6), (-6989.8, 9874.5), (-7015.3, 9881.9), (-7041.3, 9887.4), (-7067.5, 9891.6), (-7093.8, 9895.5),
         (-7120.0, 9900.0)]

# (as drawn, but Kiln End goes through the corner where Turner Street comes in, 5 m east of its line)
KILN = [(-7550.0, 9050.0), (-7550.6, 9083.4), (-7551.6, 9116.0), (-7552.6, 9150.0), (-7552.9, 9186.0), (-7551.6, 9219.0), (-7550.0, 9250.0), (-7552.6, 9279.0), (-7554.8, 9304.4), (-7554.6, 9331.9), (-7553.7, 9357.4), (-7550.0, 9400.0),
        (-7541.6, 9438.3), (-7529.3, 9470.4), (-7515.0, 9496.9), (-7500.7, 9518.5), (-7480.0, 9550.0)]
BOTTOM = [(-7350.0, 9350.0), (-7330.2, 9361.2), (-7301.2, 9376.9), (-7271.7, 9396.6), (-7257.1, 9411.7), (-7246.6, 9429.9), (-7235.3, 9473.9), (-7232.7, 9504.5), (-7230.0, 9550.0)]

LANES = {"Heron Lane": HERON, "Withy Lane": WITHY, "Kiln End": KILN, "Bottom Street": BOTTOM}


def ways(theirs=()):
    """The map's ways for the pieces that are here (tools/make_region.py). `theirs` are the map's own so far: Bottom Road is given a place where each of ours comes to it."""
    here = [w for w in all_ways() if WAY_OF[w["name"]] in ON_THE_MAP]
    for w in theirs:
        for e in [e for n, e in (("oxgate_heron_lane", HERON[0]), ("oxgate_kiln_end", KILN[-1]), ("oxgate_bottom_street", BOTTOM[-1])) if n in [h["name"] for h in here]]:
            if w["name"] == "row_6_1" and list(e) not in [list(p) for p in w["run"]]:
                w["run"].insert(next(i for i, p in enumerate(w["run"]) if p[0] > e[0]), list(e))
    return here


def all_ways():
    """The south side's six ways, on the map yet or not: the fairgrounds' oval and the lane to it, and the four that bend."""
    ring = oval()
    lane = LANE + [min(ring, key=lambda p: math.dist(p, LANE[-1]))]
    dirt = {"lanes": 2, "speed": 12, "rank": 1, "traffic": False}         # ("traffic": no everyday car is meant to take it; the game does not read it yet)
    return [dict({"name": "oxgate_fair_oval", "kind": "dirt_track", "run": [list(p) for p in ring], "closed": True}, **dirt),
            dict({"name": "oxgate_fair_lane", "kind": "dirt_track", "run": [list(p) for p in lane]}, **dict(dirt, speed=8))] + \
        [{"name": n, "kind": "country", "run": [list(p) for p in run], "lanes": 2, "speed": 10, "rank": 1} for n, run in (("oxgate_heron_lane", HERON), ("oxgate_withy_lane", WITHY), ("oxgate_kiln_end", KILN), ("oxgate_bottom_street", BOTTOM))]


def earthworks():
    """The shelf under the grandstand."""
    if "fair" not in ON_THE_MAP:
        return []
    (x, z), y = STAND_AT, STAND_Y
    return [{"name": "oxgate_fair_stand", "kind": "works", "ways": ["oxgate_fair_oval", "oxgate_fair_lane"], "face": 5.0, "bare": True,
             "levels": [{"how": "set", "y": y, "line": [[x - 68, z - 16], [x + 68, z - 16], [x + 68, z + 16], [x - 68, z + 16]]}]}]


# The students' path as it is drawn, from the fair's gate to Bottom Road (tools/plan_oxgate_town.py, PATHS): another builder lays it.
STUDENTS = [(-6060.0, 9627.0), (-6040.0, 9620.0), (-6011.0, 9610.0), (-5985.0, 9600.0), (-5957.0, 9589.0), (-5937.0, 9578.0), (-5926.0, 9550.0)]
PATH_CLEAR = 6.0            # m each side of its middle line kept free of trees and of anything that stands


def strip(run, half):
    """A way's own ground: a box round each of its stretches."""
    out = []
    for a, b in zip(run, run[1:]):
        L = math.dist(a, b) or 1.0
        nx, nz = -(b[1] - a[1]) / L * half, (b[0] - a[0]) / L * half
        out.append([(a[0] + nx, a[1] + nz), (b[0] + nx, b[1] + nz), (b[0] - nx, b[1] - nz), (a[0] - nx, a[1] - nz)])
    return out


def front(model):
    """A model's plan as it is painted: x0, z0, x1, z1 (front +Z), its height, and where its front steps are along x."""
    name = next((g for g in oxgate_painted.paintings(model)), model)
    m = oxgate_painted.model(name)
    (x0, _, z0), (x1, y1, z1) = m["box"]
    steps = [p[0] for t in m["solid"] for p in t if 0.02 < p[1] < 0.35 and p[2] > z1 - 1.2]
    return x0, z0, x1, z1, y1, (min(steps) + max(steps)) / 2 if steps and max(steps) - min(steps) < 4 else 0.0


def corner(c):
    return (c[0] - .5) * CELL, (c[1] - .5) * CELL


def streets():
    """The town's streets here: (name, end, end), in metres."""
    return [(n, corner(a), corner(b)) for n, (a, b) in GRID.items()]


def standing():
    """The drawn lots whose square is on the map: (those with their homes on them, those still open grass, the homes in those squares)."""
    S, waits = build()
    grass = {(q["street"], q["side"], q["x"], q["z"]) for q in waits}
    mine = [q for q in lots() if q["street"] in STREETS and on_run(q) and square_of(q) in HERE_NOW]
    return [q for q in mine if (q["street"], q["side"], q["x"], q["z"]) not in grass], [q for q in mine if (q["street"], q["side"], q["x"], q["z"]) in grass], sum(S[k]["homes"] for k in HERE_NOW)


def ground_of(half, but=""):
    """The streets' own ground, `half` m each side of the middle line: [(name, its box)]."""
    return [(n, rect(a[0] - (half if a[0] == b[0] else 0), a[1] - (half if a[1] == b[1] else 0), b[0] + (half if a[0] == b[0] else 0), b[1] + (half if a[1] == b[1] else 0)))
            for n, a, b in streets() if n != but]


def sides(k):
    """The sides of a square a street of ours runs along: {"w": its name, ...}."""
    x, z = k[0] * CELL, k[1] * CELL
    return {s: n for s, (dx, dz) in {"w": (-50, 0), "e": (50, 0), "n": (0, -50), "s": (0, 50)}.items() for n, a, b in streets()
            if a[0] <= x + dx <= b[0] and a[1] <= z + dz <= b[1]}


def streets_here():
    """The town's streets as long as the pieces on the map make them: {name: (corner, corner)}. Saddler, Turner and Viaduct run on when the west comes."""
    return dict(EAST if "east" in ON_THE_MAP else {}, **(WEST if "west" in ON_THE_MAP else {}))


def roads():
    """The map's streets of the pieces that are here (tools/make_region.py)."""
    return [[list(a), list(b)] for a, b in streets_here().values()] if cells() else []


def on_run(q):
    """Is a lot on the stretch of its street that is built?"""
    if q["street"] not in GRID:
        return True
    a, b = (corner(c) for c in GRID[q["street"]])
    x, z = at_lot(q, q["wide"] / 2, 0)
    return a[0] - 1 < x < b[0] + 1 if a[1] == b[1] else a[1] - 1 < z < b[1] + 1


_front = {}


def plan_of(model):
    if model not in _front:
        _front[model] = front(model)
    return _front[model]


def to_line(p, a, b):
    L = math.dist(a, b) or 1.0
    t = max(0.0, min(1.0, ((p[0] - a[0]) * (b[0] - a[0]) + (p[1] - a[1]) * (b[1] - a[1])) / L / L))
    return math.dist(p, (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))


def turned(x, z, deg):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return c * x + s * z, -s * x + c * z


def quad(model, x, z, deg):
    x0, z0, x1, z1 = plan_of(model)[:4]
    return [(x + a, z + b) for a, b in (turned(*p, deg) for p in ((x0, z0), (x1, z0), (x1, z1), (x0, z1)))]


def rect(x0, z0, x1, z1):
    x0, x1, z0, z1 = min(x0, x1), max(x0, x1), min(z0, z1), max(z0, z1)
    return [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]


def meet(p, q, by=0.05):
    """Two convex shapes overlap by more than `by` m."""
    for s in (p, q):
        for a, b in zip(s, s[1:] + s[:1]):
            nx, nz = b[1] - a[1], a[0] - b[0]
            L = math.hypot(nx, nz) or 1.0
            u, v = [(x * nx + z * nz) / L for x, z in p], [(x * nx + z * nz) / L for x, z in q]
            if max(u) < min(v) + by or max(v) < min(u) + by:
                return False
    return True


def lots():
    return [dict(zip(("street", "kind", "x", "z", "deg", "side", "wide", "deep", "back", "left", "room", "drive_shift"), r))
            for r in json.load(open(os.path.join(HERE, "oxgate_south_lots.json"), encoding="utf-8"))["lots"]]


def square_of(q):
    x, z = at_lot(q, q["wide"] / 2, q["back"] + 6)
    return math.floor(x / CELL + .5), math.floor(z / CELL + .5)


def new_square():
    return {"models": [], "paint": [], "cars": [], "trees": [], "lamps": [], "homes": 0, "bays": 0, "doors": [], "rows": [], "drives": [], "mouths": [], "laid": []}


def at_lot(q, u, v):
    """A place in a lot: u along the street, v back from the lot's front line."""
    a = math.radians(q["deg"])
    ux, uz = math.cos(a), math.sin(a)
    return q["x"] + ux * u - uz * q["side"] * v, q["z"] + uz * u + ux * q["side"] * v


PIECES["heron"] = {(-71, 99): "The end of Withy Lane, Oxgate's south side", (-69, 98): "Heron Lane, Oxgate's south side"}      # (the second: a drive's last metre)
PIECES["heron"].update({square_of(q): "%s, Oxgate's south side" % ("Bottom Road" if q["street"] == "row_6_1" else q["street"])
                   for q in lots() if q["street"] in STREETS[:3] and q["kind"] in HOUSES and square_of(q) not in {k for p in PIECES.values() for k in p}})
PIECES["west"].update({square_of(q): "%s, Oxgate's south side" % q["street"] for q in lots() if q["street"] in ("Kiln End", "Bottom Street") and square_of(q) not in {k for p in PIECES.values() for k in p}})
SQUARES = {k: t or "%s, Oxgate's south side" % next(sides(k)[q] for q in "snew" if q in sides(k)) for p in PIECES.values() for k, t in p.items()}

# Bottom Road west of Oxgate's end of it stands with the streets behind it: its houses there drive out on the road and on Bottom Street, not on Heron Lane.
PIECES["bottom_west"] = {k: PIECES["heron"].pop(k) for k in ((-74, 95), (-73, 95), (-73, 96), (-72, 95), (-72, 96), (-71, 96))}

# The pieces on the map so far. Every square is drawn and checked each time, so none changes when its neighbours come; only these are written.
ON_THE_MAP = ("bottom_east", "east", "west", "bottom_west", "heron", "fair")
HERE_NOW = [k for k in SQUARES if any(k in PIECES[p] for p in ON_THE_MAP)]
WAY_OF = {"oxgate_fair_oval": "fair", "oxgate_fair_lane": "fair", "oxgate_heron_lane": "heron", "oxgate_withy_lane": "heron", "oxgate_kiln_end": "west", "oxgate_bottom_street": "west"}


def mouths(S):
    """Where each street, lane and way of ours comes out on a road, for tools/oxgate_south.gd: a car goes from 14 m short of it to the road's middle."""
    ends = [(n, b, a) for n, a, b in streets()] + [(n, a, b) for n, a, b in streets()] + [(n, run[1], run[0]) for n, run in LANES.items()] + [(n + " south", run[-2], run[-1]) for n, run in LANES.items()] + [("the trucks' lane", LANE[1], LANE[0])]
    out = []
    for n, u, e in ends:
        if any(to_line(e, a, b) < .1 for a, b in ROADS) or n == "Withy Lane":
            L = math.dist(u, e)
            at = (e[0] + (u[0] - e[0]) * 14 / L, e[1] + (u[1] - e[1]) * 14 / L)
            k = next((j for j in ((math.floor((at[0] + d) / CELL + .5), math.floor((at[1] + d) / CELL + .5)) for d in (-1, 1)) if j in S), None)
            out.append((k, (n + "'s end", "", at, at, e)))
    return out


_posts = []


def posts():
    """The marker posts the game stands along our lanes and Bottom Road: one at each place of the way, then every 50 m to the next, 4.2 m from its middle on both sides (mods/base/ways, "country")."""
    if not _posts:
        xs = sorted({float(x) for x in range(-7650, -5550, 100)} | {e[0] for run in LANES.values() for e in (run[0], run[-1]) if e[1] == 9550})
        for run in list(LANES.values()) + [[(x, 9550.0) for x in xs]]:
            for a, b in zip(run, run[1:]):
                L = math.dist(a, b)
                ux, uz = (b[0] - a[0]) / L, (b[1] - a[1]) / L
                _posts.extend(rect(x - .3, z - .3, x + .3, z + .3) for d in range(0, math.ceil(L), 50) for m in (-4.2, 4.2) for x, z in [(a[0] + ux * d - uz * m, a[1] + uz * d + ux * m)])
    return _posts


def lay(S, k, name, r, colour):
    """Paint, in the square it belongs to and in each other one of ours it runs into (BREAK short: in its own only, as it was)."""
    for j in {k} | {(math.floor(p[0] / CELL + .5), math.floor(p[1] / CELL + .5)) for p in r}:
        x0, z0, x1, z1 = max(r[0][0], j[0] * CELL - 50), max(r[0][1], j[1] * CELL - 50), min(r[2][0], j[0] * CELL + 50), min(r[2][1], j[1] * CELL + 50)
        if j in S and x1 - x0 > .1 and z1 - z0 > .1 and (j == k or BREAK != "short"):
            S[j]["paint"].append((name if j == k else "%s_%d_%d" % (name, -k[0], k[1]), rect(x0, z0, x1, z1), colour))


def ribbon(S, k, P, u, v0, v1, colour):
    """A drive on a street that runs askew: paint lies square to the block and would step, so it is laid on the land
    (mods/base/ways/laid_ground.gd), 3.2 m wide, in pieces of about a metre and a half, each in the square it stands in."""
    n = max(1, math.ceil((v1 - v0) / 1.5))
    for i in range(n):
        a, b = v0 + (v1 - v0) * i / n, v0 + (v1 - v0) * (i + 1) / n
        for du in (-1.6, 0.0):
            c = [P(u + du, a), P(u + du + 1.6, a), P(u + du + 1.6, b), P(u + du, b)]
            for t in ((c[0], c[1], c[2]), (c[0], c[2], c[3])):
                if (t[1][0] - t[0][0]) * (t[2][1] - t[0][1]) - (t[1][1] - t[0][1]) * (t[2][0] - t[0][0]) < 0:
                    t = (t[0], t[2], t[1])      # (seen from above, as laid ground is read)
                j = tuple(math.floor(sum(p[x] for p in t) / 3 / CELL + .5) for x in (0, 1))
                S[j if j in S else k]["laid"].append((colour, t))


def build():
    """Everything, by square: models [(name, model, x, z, degrees, who)], paint [(name, corners, colour)], cars, trees, in the map's metres."""
    S, waits, last, taken = {k: new_square() for k in SQUARES}, [], {}, []        # taken: the ground every lot before this one uses
    for k, s in S.items():                                  # the pavements first: all else is painted over them
        pavements(k, s)
    if (-68, 89) in S:                                      # (the school and its lot before the homes round them)
        school(S)
    if (-69, 88) in S:
        shops(S)
        church(S)
        park(S)
        taken.append(rect(*PARK))
    taken += [quad(m[1], *m[2:5]) for s in S.values() for m in s["models"]] + [r for s in S.values() for n, r, _ in s["paint"] if n.startswith("Lot")]
    for q in sorted((q for q in lots() if q["street"] in STREETS and on_run(q)), key=lambda q: (STREETS.index(q["street"]), q["side"], q["x"], q["z"])):
        grid = q["street"] in GRID
        cross = [g for _, g in ground_of(PAVE + .3, q["street"])] + ([rect(a[0] - ROAD_CLEAR, a[1] - ROAD_CLEAR, b[0] + ROAD_CLEAR, b[1] + ROAD_CLEAR) for a, b in ROADS] + [rect(*t[2]) for t in TURNS] if grid else [])
        cross += [w for n in ("Kiln End", "Bottom Street") if n != q["street"] for w in strip(LANES[n], 6.6)]
        k = square_of(q)
        if k not in S:
            continue
        if q["kind"] not in HOUSES:
            waits.append(q)
            continue
        s, rnd = S[k], random.Random("%s %s %s" % (q["street"], q["x"], q["z"]))
        row = (q["street"], q["side"]) + ((q["kind"],) if q["kind"] in ("fourplex", "row") else ())      # (these have tenants of their own, and change nobody next door)
        slant = q["street"] == "Bottom Street"             # (it runs askew, and its drives are laid in square steps, which take more room)
        # who, then the house: never the household or the house next door has
        all_who = [w for w in (WHO_FOUR if q["kind"] == "fourplex" else WHO_ROW if q["kind"] == "row" else WHO_TOWN if grid else WHO) if w[0] != last.get(row, ("", ""))[1]]
        who = rnd.choices(all_who, [w[1] for w in all_who])[0]
        fits = [(m, n) for m, n in HOUSES[q["kind"]] if plan_of(m)[2] - plan_of(m)[0] + (6.4 if slant else 4.6) <= q["wide"]] or HOUSES[q["kind"]][:1]
        pick = [(m, n) for m, n in fits if m != last.get(row, ("", ""))[0]] or fits
        model = rnd.choices([m for m, _ in pick], [n for _, n in pick])[0]
        if BREAK == "twin":
            model = "kit_gable_cottage"
        last[row] = (model, who[0])
        x0, z0, x1, z1, tall, step = plan_of(model)
        face = (math.degrees(math.atan2(*[at_lot(q, 0, -1)[n] - at_lot(q, 0, 0)[n] for n in (0, 1)])) + 360) % 360     # the model's +Z to the street
        deg = face + rnd.uniform(-1.6, 1.6)
        flip = -q["side"]                                   # the model's own +x runs along the street this way
        if q["kind"] == "row":                              # its drive on the side away from the fifth home's steps, or none where the lot is too narrow
            q["left"] = flip < 0
            who = who[:4] + (0 if q["wide"] < 34.8 else who[4],) + who[5:]
        square_on = abs(math.sin(math.radians(2 * q["deg"]))) < .1      # (its street runs along the squares; else what it paints is laid in steps)
        spare = max(0.0, q["wide"] - (x1 - x0) - (5.0 if square_on else 6.8))
        off = 0.7 + rnd.uniform(0, spare)                   # the wall's distance from the lot's side away from the drive
        uc = off + (x1 - x0) / 2 if q["left"] else q["wide"] - off - (x1 - x0) / 2
        ud = q["wide"] - 2.4 if q["left"] else 2.4          # the drive's middle
        # On the sloping side of Heron Lane leave room for the bank round a level
        # house pad. Move the whole drive, including its gravel, cars and way out.
        ud += q.get("drive_shift", 0.0)
        back = q["back"] if BREAK != "road" else -6.0
        # a lot that lies over two squares: all of it goes along the street until what stands on it is in one
        move = 0.0
        along = at_lot(q, 1, 0)[0] - at_lot(q, 0, 0)[0], at_lot(q, 1, 0)[1] - at_lot(q, 0, 0)[1]
        for axis in (0, 1):
            if abs(along[axis]) > .9:
                ends = [at_lot(q, u, back + 5)[axis] - k[axis] * CELL for u in (uc - (x1 - x0) / 2 - .4, uc + (x1 - x0) / 2 + .4, ud - 2.6, ud + 2.6)]
                move = (max(0, -INSIDE - min(ends)) - max(0, max(ends) - INSIDE)) * (1 if along[axis] > 0 else -1)
        # ...and clear of what its neighbours have: along the street, or on a lane back from it too, as little as will do
        stand = lambda mv, bk: quad(model, *at_lot(q, uc + mv + flip * -(x0 + x1) / 2, back + bk + z1), deg)
        w = 2.3 if slant else 1.7
        way_in = lambda mv, bk: [at_lot(q, ud + mv + a, b) for a, b in ((-w, 0), (w, 0), (w, back + bk + 6), (-w, back + bk + 6))]
        by = [t for t in taken if abs(t[0][0] - q["x"]) + abs(t[0][1] - q["z"]) < 130] + cross
        out = lambda mv: [at_lot(q, ud + mv + a, b) for a, b in ((-1.5, -FRONT.get(q["street"], 7.5) - 1), (1.5, -FRONT.get(q["street"], 7.5) - 1), (1.5, 0), (-1.5, 0))]
        marks = [] if grid or BREAK == "marker" else [p for p in posts() if abs(p[0][0] - q["x"]) + abs(p[0][1] - q["z"]) < 80]
        fine = lambda mv, bk: not any(meet(out(mv), p, 0) for p in marks) and all(abs(p[c] - k[c] * CELL) < INSIDE - .3 for p in stand(mv, bk) for c in (0, 1)) and not any(meet(g, t) for g in (stand(mv, bk), way_in(mv, bk)) for t in by) \
            and (square_on or all(abs(p[c] - k[c] * CELL) < 50 for p in way_in(mv, bk)[2:] for c in (0, 1)))
        tries = [(move, 0)] + sorted(((a / 2, b) for a in range(-32, 33) for b in ((0,) if square_on else range(-6, 13, 2))), key=lambda t: abs(t[0]) + abs(t[1]))
        if not BREAK or BREAK not in ("road", "door"):
            if not any(fine(*t) for t in tries):            # no room left for it: its ground goes to the neighbours
                q["kind"] += ", no room"
                waits.append(q)
                last.pop(row, None)
                continue
            move, more = next(t for t in tries if fine(*t))
            back += more
        taken += [stand(move, back - q["back"]) if BREAK != "road" else stand(move, 0), way_in(move, 0) if not grid else [at_lot(q, ud + move + a, b) for a, b in ((-2.1, 0), (2.1, 0), (2.1, back + 6), (-2.1, back + 6))]]
        uc, ud = uc + move, ud + move
        near = (PAVE if grid else 3.7) - FRONT.get(q["street"], 7.5)            # the road's edge, from the lot's front line, or where the lane really is before this drive
        if q["street"] in LANES:
            near = next((v / 4 for v in range(8, -80, -1) if any(meet([at_lot(q, ud + a, v / 4 + b) for a, b in ((-.1, 0), (.1, 0), (.1, .1), (-.1, .1))], g, 0) for g in strip(LANES[q["street"]], 3.6))), near)
        n = len(s["doors"]) + 1
        P = lambda u, v: at_lot(q, u, v)
        paint = lambda name, u0, v0, u1, v1, colour: s["paint"].append((name, rect(*P(u0, v0), *P(u1, v1)), colour))
        v_mid = back + (z1 + z0) / 2 + (z1 - z0) / 2        # (the front line, z1, on the lot's own setback)
        cx, cz = P(uc, v_mid - 0.0)
        cx, cz = P(uc + flip * -(x0 + x1) / 2, back + z1)
        s["models"].append(("Home%d" % n, model, cx, cz, deg, who[0]))
        s["homes"] += HOMES[q["kind"]]
        house_back = back + z1 - z0
        inset = [rnd.uniform(.3, 1.2) for _ in range(4)]
        clear = lambda m: not any(meet(quad(m[1], *m[2:5]), g, .2) for g in taken)
        free = lambda m: clear(m) and not any(meet(quad(m[1], *m[2:5]), g) for g in [quad(o[1], *o[2:5]) for o in s["models"]] + [r for n, r, _ in s["paint"] if n.startswith("Drive")])
        held = lambda m: (square_on and not grid or free(m)) and not any(meet(quad(m[1], *m[2:5]), g) for g in cross) and all(abs(p[c] - k[c] * CELL) < INSIDE for p in quad(m[1], *m[2:5]) for c in (0, 1))
        s["rows"].append((q["street"], q["side"], q["x"], q["z"], model, who[0]))
        if square_on:
            us = [move + inset[0] + (q["wide"] - inset[1] - inset[0]) * t / 60 for t in range(61)]
            dot = lambda x, z: rect(x - .05, z - .05, x + .05, z + .05)
            us = [u for u in us if not any(meet(dot(*at_lot(q, u, 14)), g, 0) for g in cross)]      # (not on the pavement of a street that crosses)
            paint("Lawn%d" % n, us[0], near if grid else -3.0, us[-1], min(q["deep"], house_back + 14) - inset[2], LAWN[who[5]])
        end = house_back - rnd.uniform(1, 6)
        lane = q["kind"] == "duplex" and 3.6 or 2.8
        if who[2] == "garage":
            gz = plan_of(STAND["garage"])[3]
            gv = house_back + 2.0
            if gv + 7.6 <= q["deep"] + 2 and lane:
                gu = ud - (0.4 if q["left"] else -0.4)
                m = ("Garage%d" % n, STAND["garage"], *P(gu, gv + gz), face, None)
                if held(m):
                    s["models"].append(m)
                    end = gv
        if who[4] or who[2] == "garage":                    # (no car and no garage: the drive has grown over)
            if square_on:
                lay(S, k, "Drive%d" % n, rect(*P(ud - lane / 2, near - .1), *P(ud + lane / 2, end)), GRAVEL if rnd.random() < .7 else ASPHALT)
            else:
                tile_step = 2.9 if slant else 2.4
                last_t = int((end - near - 3.4) / tile_step)
                for t in range(last_t + 1):      # (the steps are the drive's ground for the checks here; what is drawn is one straight ribbon)
                    x, z = P(ud, near + 1.2 + tile_step * t)
                    lay(S, k, "Drive%d_step%d" % (n, t), rect(x - 1.6, z - 1.6, x + 1.6, z + 1.6), GRAVEL)
                if last_t >= 0:
                    ribbon(S, k, P, ud, near - .4, near + 2.8 + tile_step * last_t, GRAVEL)
            s["drives"].append(("Drive%d" % n, q["street"], P(ud, near + .3), P(ud, min(back + 2.0, end - .4)), P(ud, near - (PAVE if grid else 3.6))))
        if q["kind"] == "row":                              # five front doors, each with its own way to it
            for d, at_x in enumerate(ROW_DOORS[1:]):
                eu, ev = uc + flip * (at_x - (x0 + x1) / 2), back + (SIDE_BACK if d == 3 else 0.0)
                if square_on:
                    paint("Walk%d_%d" % (n, d + 2), eu - .5, near if grid else -5.2, eu + .5, ev, PATH)
                taken += [rect(*P(eu - .6, 0), *P(eu + .6, ev))] if d == 3 else []
                s["doors"].append(("Home%d door %d" % (n, d + 2), [P(eu, ev - .2), P(eu, near - 2.0 if grid else -5.2)]))
            step = ROW_DOORS[0]
        du = uc + flip * (step - (x0 + x1) / 2)
        if square_on:
            paint("Walk%d" % n, du - .6, near if grid else -5.2, du + .6, back + (3.0 if BREAK == "door" else 0.0), PATH)
        s["doors"].append(("Home%d" % n, [P(du, back - .2), P(du, near - 2.0 if grid else -5.2)]))
        yard = who[3]
        if yard and house_back + 7.5 <= q["deep"] + 3 and sum(1 for m in s["models"] if m[1] in (STAND["vegetables"], STAND["pool"], STAND["swing"])) < (2 if grid else 1):
            m = ("Yard%d" % n, STAND[yard], *P(uc, house_back + 4.6), face + 180, None)
            s["models"] += [m] if held(m) else []
        if who[2] == "shed":
            u = 2.6 + move if q["left"] else q["wide"] - 2.6 + move
            x, z = P(u, min(q["deep"], house_back + 14) - 3.0)
            x, z = (max(c * CELL - 45, min(c * CELL + 45, v)) for c, v in zip(k, (x, z)))
            m = ("Shed%d" % n, STAND["shed"], x, z, face + rnd.uniform(-9, 9), None)
            if not any(meet(quad(m[1], *m[2:5]), g) for g in cross) and (square_on and not grid or free(m)):
                s["models"].append(m)
        s["parked"] = s.get("parked", []) + [(who[4], q, ud, back, end, face, rnd.random(), rnd.random(), near if grid else None)]
        if who[6]:                                          # one tree, where nothing else stands
            t = P(uc + rnd.uniform(-4, 4), house_back + rnd.uniform(10, 13))
            s["trees"].append((OAKS, 1, (t[0] - 1.5, t[1] - 1.5, t[0] + 1.5, t[1] + 1.5), 2.0, rnd.randrange(999), (6, 10)))
    for k, s in S.items():                                  # the cars, a few a square: whoever has most, first
        want = sorted(s.pop("parked", []), key=lambda c: (-c[0], c[6]))
        room = (2 if k == (-69, 95) else 4 if s["homes"] > 7 else 3) if BREAK != "cars" else 99
        for most in (1, 2) if BREAK != "cars" else (1, 2, 3):
            for has, q, ud, back, end, face, r1, r2, kerb in want:
                v = back + 1.0 - 5.6 * (most - 1) + r1 if kerb is None else max(back + 1.0 + r1, kerb + 2.8) + 5.4 * (most - 1)      # (in the streets the second one stands behind, not on the pavement)
                if has >= most and room > 0 and (v < end - (0 if kerb is None else 2.4) or BREAK == "cars"):
                    s["cars"].append((*at_lot(q, ud, v), face + (180 if r2 < .6 else 0), int(r1 * 97), int(r2 * 89)))
                    room -= 1
    if (-69, 95) in S:
        stores(S[(-69, 95)])
    allotments(S)
    if (-68, 91) in S:
        plots(S)
    for _, _, t in TURNS:
        lay(S, (math.floor((t[0] + 1) / CELL + .5), math.floor((t[1] + 1) / CELL + .5)), "TurnHere", rect(*t), ASPHALT)
    for k, m in mouths(S):
        S[k]["mouths"].append(m)
    solids = [quad(m[1], *m[2:5]) for t in S.values() for m in t["models"]] + [r for t in S.values() for n, r, _ in t["paint"] if n.startswith("Drive")]
    for k, s in S.items():                                  # no tree grows in a shed, a neighbour's drive or a pavement
        s["trees"] = [t for t in s["trees"] if not any(meet(rect(*t[2]), g, 0) for g in [g for g in solids if abs(g[0][0] - t[2][0]) + abs(g[0][1] - t[2][1]) < 90] + [g for _, g in ground_of(PAVE)])]
        lamps(k, s)
    end = WITHY[-1]                                         # where Withy Lane ends: gravel to turn round on
    S[(math.floor(end[0] / CELL + .5), math.floor(end[1] / CELL + .5))]["paint"].append(("TurnRound", rect(end[0] - 14, end[1] - 9, end[0] + 7, end[1] + 11), GRAVEL))
    if (-61, 98) in S:
        fair(S)
    return S, waits


def pavements(k, s):
    """The pavements of a square: up to the kerb of a street that crosses, short of a country road, on to the next square where neither is."""
    at, x, z = sides(k), k[0] * CELL, k[1] * CELL
    o, i = 50 - KERB, 50 - PAVE
    road = {"w": x - 50 == -6450, "e": x + 50 == -6450, "n": z - 50 == 9550, "s": z + 50 == 9550}
    stop = {q: o if q in at else 44.5 if road[q] else 50.0 for q in "wens"}
    for q in at:
        r = {"w": (-o, -stop["n"], -i, stop["s"]), "e": (i, -stop["n"], o, stop["s"]), "n": (-stop["w"], -o, stop["e"], -i), "s": (-stop["w"], i, stop["e"], o)}[q]
        s["paint"].append(("Pavement" + q.upper(), rect(r[0] + x, r[1] + z, r[2] + x, r[3] + z), PAVEMENT))


def lamps(k, s):
    """A lamp somewhere along each side a street runs along, its arm over the street, in nobody's drive."""
    rnd = random.Random("lamps %d %d" % k)
    drives = [r for n, r, _ in s["paint"] if n.startswith(("Drive", "TurnHere", "Lot"))]
    for q in sorted(sides(k)):
        for _ in range(60):
            p = rnd.uniform(-38, 38)
            x, z, deg = {"w": (-42.4, p, -90), "e": (42.4, p, 90), "n": (p, -42.4, 180), "s": (p, 42.4, 0)}[q]
            x, z = x + k[0] * CELL, z + k[1] * CELL
            if not any(meet(rect(x - 5, z - 1, x + 5, z + 1) if q in "we" else rect(x - 1, z - 5, x + 1, z + 5), d, 0) for d in drives):
                s["lamps"].append((round(x, 1), round(z, 1), deg))
                break


def footpath(k):
    """Where people walk: along the square's pavements, and back."""
    at, m = sides(k), 50 - (KERB + PAVE) / 2
    if not at:
        return []
    ends = {"w": [(-m, -m), (-m, m)], "s": [(-m, m), (m, m)], "e": [(m, m), (m, -m)], "n": [(m, -m), (-m, -m)]}
    order = [q for q in "wsen" if q in at]
    order = {"we": ["w"], "sn": ["s"], "wen": ["e", "n", "w"], "wsn": ["n", "w", "s"], "wn": ["n", "w"]}.get("".join(order), order)
    foot = [p for q in order for p in ends[q]]
    foot = [p for n, p in enumerate(foot) if n == 0 or p != foot[n - 1]]
    return foot + foot[-2:0:-1]


def school(S):
    """The South School: its front to Saddler Street, 28 m east of where it was drawn, so that it stands in one square. The lot is
    between it and the street, with room for 48 cars; the buses stop on the street. Behind it, the yard."""
    s, t, x, z = S[(-68, 89)], S[(-68, 90)], -6816.0, 8918.0
    s["models"].append(("School", STAND["school"], x, z, 0.0, "the city; open on Saturdays for the library"))
    s["doors"] += [("School", [(x + 6.4, z + 18.4), (x + 6.4, 8948.0)])]
    s["paint"] += [("Yard", rect(-6838.0, 8868.0, -6799.0, 8899.0), ASPHALT), ("Walk", rect(x + 5.0, z + 8.0, x + 7.8, 8950.0), PATH), ("WalkStair", rect(x - 10.6, z + 13.0, x - 9.0, z + 21.0), PATH),
                   ("WalkGym", rect(x + 25.6, z + 6.0, x + 27.2, z + 21.0), PATH), ("WalkAlong", rect(x - 10.6, z + 19.6, -6761.0, z + 21.6), PATH)]
    t["paint"] += [("Lot", rect(-6843.0, 8987.8, -6799.6, 9023.8), ASPHALT), ("LotDrive", rect(-6841.0, 9023.8, -6835.0, 9039.0), ASPHALT), ("Walk", rect(x + 5.0, 8950.0, x + 7.8, 8987.8), PATH),
                   ("WalkTop", rect(x + 7.8, 8983.0, -6797.6, 8985.0), PATH), ("WalkOn", rect(-6799.6, 8985.0, -6797.6, 9039.0), PATH), ("Field", rect(-6846.0, 8953.0, -6816.0, 8982.0), LAWN["worn"])]
    for n, (bz, deg) in enumerate(((8990.7, 0.0), (9002.9, 180.0), (9008.3, 0.0), (9020.9, 180.0))):
        t["models"].append(("Bays%d" % (n + 1), STAND["bays"], -6816.6, bz, deg, None))
    t["bays"] += 48
    t["cars"] += [(-6806.0, 8990.9, 0.0, 0, 1), (-6827.6, 8990.7, 180.0, 1, 0), (-6811.4, 9003.0, 180.0, 0, 4)]
    t["lamps"] += [(-6844.0, 9004.0, 90.0), (-6796.8 if BREAK != "lamp" else -6798.6, 8999.0, -90.0)]
    turns = [(-6798.6, 9042.0), (-6798.6, 8984.0), (x + 6.4, 8984.0), (x + 6.4, 8950.0)]      # the path's bends, from Saddler Street to the school's own ground
    t["doors"] += [("School path %d" % (n + 1), [b, a]) for n, (a, b) in enumerate(zip(turns, turns[1:]))]
    t["drives"].append(("LotDrive", "Saddler Street", (-6838.0, 9038.6), (-6838.0, 9015.0), (-6838.0, 9050.0)))


def shops(S):
    """The Viaduct Street shops: their doors on the street's pavement, a drive at the east end, the vans' yard and a lot behind, and a small lot beside it."""
    k, x, z = (-69, 88), -6877.0, 8777.5
    S[k]["models"].append(("Shops", STAND["shops"], x, z, 180.0, "the bakery owns its half; a landlord the rest, a pawnshop and a tax man"))
    lay(S, k, "Forecourt", rect(-6902.0, 8761.0, -6852.0, 8765.2), PAVEMENT)
    lay(S, k, "LotYard", rect(-6902.0, 8790.2, -6847.4, 8826.0), ASPHALT)
    lay(S, (-68, 88), "LotDrive", rect(-6847.4, 8761.0, -6841.6, 8826.0), ASPHALT)
    lay(S, (-68, 88), "LotSide", rect(-6841.6, 8766.0, -6806.6, 8784.0), ASPHALT)
    for n, (bx, bz, deg) in enumerate(((-6874.0, 8811.0, 0.0), (-6874.0, 8823.0, 180.0), (-6823.6, 8768.9, 0.0))):
        at = (-69, 88) if bx < -6850 else (-68, 88)
        S[at]["models"].append(("LotBays%d" % (n + 1), STAND["bays"], bx, bz, deg, None))
        S[at]["bays"] += 12
    S[k]["cars"] += [(-6881.0, 8797.5, 92.0, 1, 2), (-6863.2, 8811.2, 0.0, 0, 4), (-6884.8, 8823.0, 180.0, 1, 1)]
    S[(-68, 88)]["cars"] += [(-6828.9, 8769.0, 0.0, 0, 0)]
    S[(-68, 88)]["lamps"].append((-6839.0, 8785.4, 0.0))
    S[k]["doors"] += [(n, [(x - d, 8764.2), (x - d, 8759.6)]) for n, d in (("Bakery", -19.2), ("Pawnshop", 7.4), ("TaxMan", 15.0))]
    S[(-68, 88)]["drives"].append(("LotDrive", "Viaduct Street", (-6844.5, 8761.4), (-6844.5, 8806.0), (-6844.5, 8750.0)))


def church(S):
    """The south church, its door to Chandler Street, its graves closed round it; the lot beside it, full on one morning in seven."""
    k, x, z = (-70, 92), -7008.0, 9180.2
    S[k]["models"].append(("Church", STAND["church"], x, z, 180.0, "the parish; eleven people on most Sundays"))
    lay(S, k, "Walk", rect(x - CHURCH_GATE - 1.3, 9161.0, x - CHURCH_GATE + 1.3, 9164.6), PATH)
    lay(S, (-71, 92), "Lot", rect(-7060.0, 9164.0, -7022.2, 9190.0), GRAVEL)
    lay(S, k, "LotDrive", rect(-7027.0, 9161.0, -7022.2, 9164.2), GRAVEL)
    for n, (bz, deg) in enumerate(((9166.9, 0.0), (9187.1, 180.0))):
        S[k]["models"].append(("LotBays%d" % (n + 1), STAND["bays"], -7043.4, bz, deg, None))
    S[k]["bays"] += 24
    S[k]["cars"].append((-7031.2, 9167.0, 180.0, 0, 4))
    S[k]["lamps"].append((-7021.4, 9176.0, -90.0))
    S[k]["doors"].append(("Church", [(x - CHURCH_GATE, 9163.6), (x - CHURCH_GATE, 9159.6)]))
    S[k]["drives"].append(("LotDrive", "Chandler Street", (-7024.6, 9161.4), (-7024.6, 9184.0), (-7024.6, 9150.0)))


CHURCH_GATE = -6.5          # along its front, from the model's middle
PARK = (-7046.0, 8892.0, -6902.0, 9030.0)
DIRT, OUTFIELD, SAND = "Color(0.52, 0.4, 0.27, 1)", "Color(0.37, 0.49, 0.26, 1)", "Color(0.66, 0.6, 0.45, 1)"


def park(S):
    """Viaduct Park, the city's: a ballfield the school uses on weekdays, swings by the shops' end, a table each side of them, and the
    path people take from Hatter Street to Saddler Street and the school."""
    a, b = (-70, 89), (-69, 89)
    hx, hz = -7033.0, 8902.0                                # home plate; the field plays south-east
    lay(S, a, "Outfield", rect(hx, hz, hx + 72, hz + 78), OUTFIELD)
    lay(S, a, "Infield", rect(hx - 3, hz - 3, hx + 28, hz + 28), DIRT)
    lay(S, a, "InfieldGrass", rect(hx + 3, hz + 3, hx + 21, hz + 21), OUTFIELD)
    for name, r in (("Path", (-7050.0, 8872.0, -6943.0, 8874.4)), ("PathDown", (-6945.4, 8874.4, -6943.0, 9039.0)), ("PathSwings", (-6943.0, 8908.0, -6932.0, 8910.0)), ("PathIn", (-7052.4, 8869.6, -7050.0, 8874.4))):
        lay(S, (math.floor(r[0] / CELL + .5), math.floor(r[1] / CELL + .5)), name, rect(*r), PATH)
    lay(S, b, "Swings", rect(-6932.0, 8901.0, -6917.0, 8913.0), SAND)
    for k, name, what, x, z, deg, who in ((a, "Backstop", "backstop", hx - 3.4, hz - 3.4, 45.0, None), (a, "Bleachers", "bleachers", hx - 7.6, hz + 17.0, 90.0, None),
                                          (b, "Playground", "swings", -6924.4, 8907.2, 4.0, "the city"), (b, "Table1", "table", -6927.0, 8918.5, 21.0, None), (b, "Table2", "table", -6937.4, 8898.0, 84.0, None)):
        S[k]["models"].append((name, STAND[what], x, z, deg, who))
    S[a]["lamps"].append((-7012.0, 8870.8, 0.0))
    S[b]["lamps"] += [(-6946.8, 8896.0, 90.0)]


# Ground people rent by the strip, inside the blocks: (its box, the track to it from the street, where its shed stands)
PLOTS = [((-6897.0, 9102.0, -6803.0, 9200.0), (-6868.0, 9150.0, -6865.2, 9239.0), (-6871.0, 9196.0, 4.0)),
         ((-6894.0, 9403.0, -6704.0, 9448.0), (-6778.0, 9361.0, -6775.2, 9449.0), (-6771.5, 9407.0, 91.0))]


def plots(S):
    rnd = random.Random("plots")
    at = lambda x, z: (math.floor(x / CELL + .5), math.floor(z / CELL + .5))
    for box, track, shed in PLOTS:
        for k in S:
            x0, z0, x1, z1 = max(box[0], k[0] * CELL - 49), max(box[1], k[1] * CELL - 49), min(box[2], k[0] * CELL + 49), min(box[3], k[1] * CELL + 49)
            n, x = 0, x0
            while x < x1 - 7 and z1 - z0 > 12 and n < 6:
                w, d, a = rnd.uniform(6, 13), rnd.uniform(14, 34), rnd.uniform(0, 7)
                b = rect(x, z0 + a, min(x + w, x1), min(z1, z0 + a + d))
                if rnd.random() < .8 and not meet(b, rect(track[0] - .6, track[1] - .6, track[2] + .6, track[3] + .6), 0) and not meet(b, rect(shed[0] - 3, shed[1] - 3.6, shed[0] + 3, shed[1] + 3.6), 0):
                    n += 1
                    S[k]["paint"].append(("Plot%d" % n, b, SOIL[rnd.randrange(4)]))
                x += w + rnd.uniform(1.0, 5.0)
        for z in range(int(track[1] // CELL * CELL) - 50, int(track[3]) + 50, 100):         # (the track, square by square)
            if min(track[3], z + 100) - max(track[1], z) > .2:
                S[at(track[0], z + 50)]["paint"].append(("PlotTrack", rect(track[0], max(track[1], z), track[2], min(track[3], z + 100)), GRAVEL))
        S[at(*shed[:2])]["models"].append(("PlotShed", STAND["shed"], *shed, None))


def stores(s):
    """The Bottom Road stores: the family's shop on its own ground, the lot beside it, a drive that is one way in and out, and the
    loading door on the east side, which a truck reaches across the lot."""
    x, z = -6908.0, 9524.2
    s["models"].append(("Stores", STAND["stores"], x, z, 0.0, "the family who built it, over the shop"))
    s["homes"] += 1
    s["paint"] += [("Forecourt", rect(-6921.5, 9535.2, -6894.0, 9546.4), GRAVEL), ("Loading", rect(-6896.4, 9515.0, -6889.0, 9546.4), GRAVEL),
                   ("Lot", rect(-6889.0, 9508.0, -6851.5, 9538.0), ASPHALT), ("LotDrive", rect(-6884.0, 9538.0, -6877.0, 9546.4), ASPHALT)]
    s["models"].append(("Bays", STAND["bays"], -6869.5, 9510.9, 0.0, None))
    s["bays"] += 12
    for n in range(7):                                      # six more, nose to the road, lines worn thin
        s["paint"].append(("Line%d" % (n + 1), rect(-6872.6 + 2.7 * n, 9532.6, -6872.5 + 2.7 * n, 9537.6), "Color(0.62, 0.62, 0.58, 1)"))
    s["bays"] += 6
    s["cars"] += [(-6863.0, 9535.0, 180.0, 1, 2), (-6876.2, 9511.2, 0.0, 0, 4)]
    s["lamps"].append((-6888.0, 9506.5, 0.0))
    s["doors"].append(("Stores", [(x - 2.0, 9536.6), (x - 2.0, 9546.0)]))
    s["drives"] += [("LotDrive", "row_6_1", (-6880.5, 9546.0), (-6880.5, 9526.0), (-6880.5, 9550.0)), ("Loading", "row_6_1", (-6892.7, 9546.0), (-6892.7, 9518.0), (-6892.7, 9550.0))]
    s["trees"].append((OAKS, 2, (-6946, 9508, -6938, 9530), 6.0, 77, (9, 12)))


def allotments(S):
    """Behind the houses: ground the people of Bottom Road rent by the strip, uneven, some of it let go."""
    rnd = random.Random("allotments")
    for k in ((-68, 95), (-67, 95)):
        if k not in S:
            continue
        x, n = k[0] * CELL - 44.0, 0
        while x < k[0] * CELL + 38.0 and n < 8:
            w, d = rnd.uniform(6, 11), rnd.uniform(15, 25)
            if rnd.random() < .82 and not any(meet(rect(x, 9453, x + w, 9453 + d), g, 0) for _, g in ground_of(PAVE)):
                n += 1
                S[k]["paint"].append(("Strip%d" % n, rect(x, 9453.0 + rnd.uniform(0, 3), x + w, 9453.0 + d), SOIL[rnd.randrange(4)]))
            x += w + rnd.uniform(.8, 2.6)
        # the way to them: a track off Bottom Road at the end of the stores' lot, then along the strips' foot
        if k[0] == -68:
            S[k]["paint"].append(("Track", rect(-6847.6, 9486.0, -6844.8, 9546.4), GRAVEL))
        S[k]["paint"].append(("TrackAlong", rect(-6847.6 if k[0] == -68 else -6750.0, 9486.0, -6750.0 if k[0] == -68 else -6668.0, 9488.6), GRAVEL))
        S[k]["models"].append(("StripShed", STAND["shed"], k[0] * CELL + (-22.0 if k[0] == -68 else 17.0), 9482.0, 172.0 if k[0] == -68 else 187.0, None))


# Buildings one enters with no path to the door, on purpose: animals and trucks come over the whole of a barn's yard.
OPEN_GROUND = {"Poultry": "its yard is open to the lane", "Cattle": "its yard is open to the lane", "Horses": "its yard is open to the lane", "Sheep": "its yard is open to the lane"}
NO_WAY_IN = {STAND[n] for n in ("garage", "shed", "food", "grandstand", "swings")} | {STAND[n] for n in FLAT}      # nobody goes in, or it has no inside
DUST, MOWN, TROD = "Color(0.47, 0.45, 0.32, 1)", ("Color(0.42, 0.48, 0.29, 1)", "Color(0.38, 0.44, 0.26, 1)"), "Color(0.54, 0.49, 0.37, 1)"
FIELD = (-6330.0, 9660.0, -6170.0, 9930.0)          # where the cars go on fair days: 43,200 square metres, 36 to a car with its share of the way


def fair(S):
    """The fairgrounds, on a day with no fair: the club's cars by the oval, somebody seeing to the horses, and a great deal of grass."""
    home = lambda x, z: S[(math.floor(x / CELL + .5), math.floor(z / CELL + .5))]

    def put(name, model, x, z, deg, who=None):
        home(x, z)["models"].append((name, STAND[model], x, z, deg, who))

    def paint(name, x0, z0, x1, z1, colour):                # one piece of paint, cut where it crosses from square to square
        for k in S:
            a = max(x0, k[0] * CELL - 50), max(z0, k[1] * CELL - 50), min(x1, k[0] * CELL + 50), min(z1, k[1] * CELL + 50)
            if a[2] - a[0] > .2 and a[3] - a[1] > .2:
                S[k]["paint"].append((name, rect(*a), colour))

    # the car field, mown in bands of no one width, with its drive off Bottom Road down the middle
    rnd, x, n = random.Random("fair"), FIELD[0], 0
    while x < FIELD[2] - 1:
        w = min(rnd.uniform(9, 17), FIELD[2] - x)
        paint("Mown%d" % n, x, FIELD[1] + (n * 5) % 7, x + w, FIELD[3] - (n * 11) % 9, MOWN[n % 2])
        x, n = x + w, n + 1
    paint("FieldDrive", -6249.0, 9553.6, -6242.0, 9700.0, GRAVEL)       # (beside the road's marker post at x -6250, not round it)
    paint("FieldTrack", -6248.0, 9700.0, -6242.8, 9925.0, TROD)
    # people: from Bottom Road through the gate, past the food to the stand; and from the car field to the same place
    paint("GateWalk", -6067.0, 9554.6, -6059.0, 9660.0, GRAVEL)
    paint("Midway", -6122.0, 9651.0, -5956.0, 9668.0, TROD)
    paint("FieldWalk", -6247.0, 9656.0, -6122.0, 9660.5, TROD)
    paint("StandWalk", -6066.0, 9668.0, -6057.0, 9696.0, TROD)
    paint("BarnWalk", -5956.0, 9657.0, -5790.0, 9661.5, TROD)
    paint("Rail", -6080.0, 9718.0, -5938.0, 9738.0, DUST)   # the ground between the stand and the oval, where people stand
    home(-6245.5, 9560.0)["drives"].append(("FieldDrive", "row_6_1", (-6245.5, 9554.0), (-6245.5, 9640.0), (-6245.5, 9550.0)))
    put("Gate", "gate", -6063.0, 9622.0, 180.0, "the county; a retired teacher keeps the ticket booth")
    for n, (x, z, deg) in enumerate(((-6106.5, 9644.4, 3.0), (-6095.0, 9645.2, -2.0), (-6082.4, 9643.6, 5.0))):
        put("Food%d" % (n + 1), "food", x, z, deg)
    for n, (x, z, deg) in enumerate(((-6103.0, 9655.5, 8.0), (-6097.2, 9658.0, -20.0), (-6086.0, 9656.2, 74.0), (-6041.0, 9655.0, 12.0))):
        put("Table%d" % (n + 1), "table", x, z, deg)
    put("Grandstand", "grandstand", *STAND_AT, 0.0, "the county; the racing club sells its own tickets")
    # the barns, each with a yard its animals and trucks use, on the lane
    put("Poultry", "poultry", -5822.8, 9637.4, 1.5, "the poultry club")
    put("Cattle", "barn", -5829.0, 9681.0, -3.0, "four farms that share it")
    put("Horses", "horses", -5771.0, 9684.0, 2.0, "two girls from Heron Lane, before school")
    put("Sheep", "barn", -5703.5, 9762.0, 184.0, "empty until August")
    paint("BarnYard", -5812.0, 9651.0, -5784.0, 9712.0, TROD)
    paint("LaneYard", -5757.0, 9655.0, -5719.0, 9700.0, TROD)
    paint("SheepYard", -5724.0, 9738.0, -5686.0, 9752.5, TROD)
    paint("Paddock", -5866.0, 9764.0, -5812.0, 9806.0, GRAVEL)
    for n, (x, z, deg) in enumerate(((-6156.8, 9778.0, 62.0), (-6156.4, 9880.0, 118.0), (-6121.0, 9916.0, 150.0), (-5872.0, 9898.0, 40.0), (-5903.0, 9921.0, 12.0))):
        put("Bales%d" % (n + 1), "bales", x, z, deg)        # on the outside of the bends
    for x, z, deg, c, col in ((-5856.0, 9778.0, 24.0, 3, 0), (-5846.0, 9782.0, 8.0, 0, 4), (-5829.0, 9773.0, -31.0, 1, 3),      # the club
                              (-5744.0, 9668.0, 170.0, 1, 1), (-6239.0, 9668.0, 95.0, 0, 2), (-6262.0, 9686.0, 268.0, 1, 5)):
        home(x, z)["cars"].append((x, z, deg, c, col))
    for x, z, deg in ((-6071.5, 9612.0, 0.0), (-6072.0, 9668.5, 0.0), (-5789.0, 9713.5, 0.0), (-5870.5, 9762.0, 90.0)):
        home(x, z)["lamps"].append((x, z, deg))
    S[(-61, 96)]["doors"].append(("Gate", [(-6063.0, 9628.0), (-6063.0, 9640.0)]))
    if BREAK == "track":
        put("Stray", "food", -5890.0, 9840.0, 0.0)
    if BREAK == "path":
        put("Stray", "food", -5985.0, 9600.0, 0.0)
    if BREAK == "shore":
        S[(-60, 99)]["models"].append(("Stray", STAND["barn"], -6000.0, 9960.0, 0.0, None))


def fair_trees(k):
    """Old trees at the fairgrounds' edges, few along the shore side: the water will be seen from here."""
    out = {(-63, 97): [(OAKS, 6, (-6349, 9655, -6336, 9748), 9.0, 301, (9, 13))], (-63, 98): [(MIXED, 5, (-6349, 9752, -6336, 9848), 8.0, 302, (7, 12))], (-63, 99): [(MIXED, 3, (-6349, 9852, -6336, 9925), 8.0, 303, (7, 12))],
           (-62, 96): [(OAKS, 5, (-6236, 9564, -6160, 9590), 12.0, 304, (8, 12))],     # (none in 60_96 and 59_96: the students' path goes through them, STUDENTS below)
 (-57, 97): [(MIXED, 6, (-5688, 9660, -5652, 9730), 6.0, 307, (6, 11))],
           (-57, 98): [(MIXED, 7, (-5680, 9756, -5652, 9845), 6.0, 308, (6, 10))], (-61, 97): [(OAKS, 3, (-6146, 9676, -6086, 9696), 9.0, 309, (9, 12))],
           (-58, 99): [(OAKS, 3, (-5836, 9862, -5770, 9930), 14.0, 310, (8, 12))], (-60, 98): [(OAKS, 2, (-6046, 9812, -5966, 9846), 20.0, 311, (8, 11))]}
    return out.get(k, [])


def fields(k, s):
    """What is behind the lots: a fencerow's trees along the far side, thicker on the low ground."""
    x0, z0 = k[0] * CELL - 50, k[1] * CELL - 50
    if k in PIECES["fair"]:
        return fair_trees(k)
    at = sides(k) or k in PIECES["west"]
    if at:                                                  # inside the blocks: old trees where nothing else is, a few to a square
        solid = [quad(m[1], *m[2:5]) for m in s["models"]] + [r for _, r, _ in s["paint"]] + [g for _, g in ground_of(PAVE)] + [rect(x0, 9540, x0 + 100, 9562), rect(-6462, z0, -6438, z0 + 100)] + [w for run in LANES.values() for w in strip(run, 9.0)]
        spots = [rect(x0 + 3 + 16 * a, z0 + 3 + 14 * b, x0 + 16 + 16 * a, z0 + 14 + 14 * b) for a in range(6) for b in range(7)]
        free = [t for t in spots if not any(meet(t, q, 0) for q in solid)]
        rnd = random.Random("trees %d %d" % k)
        return [(MIXED if rnd.random() < .6 else OAKS, rnd.randint(1, 3), (*t[0], *t[2]), 4.5, 600 + n, (6, 11)) for n, t in enumerate(rnd.sample(free, min(len(free), 5)))]
    if k in PIECES["heron"]:                                # hedgerow trees where no lane and no house is: one corner of the square
        solid = [quad(m[1], *m[2:5]) for m in s["models"]] + [r for _, r, _ in s["paint"]] + [w for run in (HERON, WITHY) for w in strip(run, 9.0)] + [rect(x0, 9538, x0 + 100, 9562)]
        spots = [(x0 + a, z0 + b, x0 + a + 26, z0 + b + 20) for a, b in ((4, 4), (70, 4), (4, 76), (70, 76), (37, 76), (37, 4))]
        free = [t for t in spots if not any(meet(rect(*t), q) for q in solid)]
        return [(MIXED if n else OAKS, 3 + (k[0] * 7 + n) % 4, t, 6.0, 400 - k[0] + n, (6, 11)) for n, t in enumerate(free[(k[0] + k[1]) % 2::2])]
    if k[1] == 96:
        return [(MIXED, 7 + (k[0] * 7) % 6, (x0 + 3 + (k[0] * 13) % 21, z0 + 84, x0 + 97, z0 + 97), 4.5, 100 - k[0], (5, 10))]
    return [(MIXED, 5 + (k[0] * 5) % 4, (x0 + 3, z0 + 3, x0 + 60 + (k[0] * 11) % 36, z0 + 14), 5.0, 200 - k[0], (5, 9))] if k not in ((-68, 95), (-67, 95)) else []


def name_of(k):
    return "oxgate_south_%d_%d" % (-k[0], k[1])


def num(v):
    return "%g" % (round(v, 2) + 0.0)


def scene(k, s):
    nm, cx, cz = name_of(k), k[0] * CELL, k[1] * CELL
    put = lambda x, z, deg, y=0: "transform = Transform3D(%s, 0, %s, 0, 1, 0, %s, 0, %s, %s, %s, %s)" % (
        "%g" % round(math.cos(math.radians(deg)), 5), "%g" % round(math.sin(math.radians(deg)), 5), "%g" % round(-math.sin(math.radians(deg)), 5), "%g" % round(math.cos(math.radians(deg)), 5), num(x - cx), num(y), num(z - cz))
    scatter = [dict(kind, kind="tree", count=c, area=[round(a[0] - cx, 1), round(a[1] - cz, 1), round(a[2] - cx, 1), round(a[3] - cz, 1)], gap=g, seed=sd, height=list(h), clear=[])
               for kind, c, a, g, sd, h in s["trees"] + fields(k, s)]
    o = ['[gd_scene format=3]', ''] + ['[ext_resource type="Script" path="res://core/blocks/%s.gd" id="%s"]' % (f, f) for f in ["block", "paint", "spawn"] + (["lamp"] if s["lamps"] else [])]
    o += ['[ext_resource type="Script" path="res://mods/base/ways/laid_ground.gd" id="laid"]'] * bool(s["laid"])
    o += ['[ext_resource type="PackedScene" path="res://mods/base/models/%s.glb" id="%s"]' % (g, g) for g in sorted({m[1] for m in s["models"]})]
    o += ['', '[node name="%s" type="Node3D"]' % nm, 'script = ExtResource("block")', 'title = "%s"' % SQUARES[k], 'ground_color = %s' % PASTURE,
          'more = ' + json.dumps({"roads": False, "pavement_ring": False, "land_ground": True, "paint_reach": 50, "scatter": scatter, **({"paths": {"pavement": [[p[0], 0, p[1]] for p in footpath(k)]}} if footpath(k) else {})}),
          'metadata/walks = ' + json.dumps([[n] + [round(v, 2) for p in w for v in (p[0] - cx, p[1] - cz)] for n, w in s["doors"]]),       # (for tools/oxgate_south.gd: each door and where one comes to it from; each drive and the middle of its street)
          'metadata/ways_out = ' + json.dumps([[d[0]] + [round(v, 2) for p in d[3:5] for v in (p[0] - cx, p[1] - cz)] for d in s["drives"] + s["mouths"]]),
          *(['metadata/open_ground = ' + json.dumps({m[0]: OPEN_GROUND[m[0]] for m in s["models"] if m[0] in OPEN_GROUND})] if any(m[0] in OPEN_GROUND for m in s["models"]) else []),      # (entered with no path to the door, and why)
          'metadata/_about = "A square of Oxgate\'s south side (docs/towns/oxgate_town.md). Written by tools/make_oxgate_south.py: do not edit by hand."', '', '[node name="Paint" type="Node3D" parent="."]', '']
    for n, r, colour in s["paint"]:
        if "_step" in n and BREAK != "steps":
            continue
        xs, zs = [max(-50, min(50, p[0] - cx)) for p in r], [max(-50, min(50, p[1] - cz)) for p in r]
        o += ['[node name="%s" type="Node3D" parent="Paint"]' % n, 'transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, %s, 0, %s)' % (num((min(xs) + max(xs)) / 2), num((min(zs) + max(zs)) / 2)),
              'script = ExtResource("paint")', 'size = Vector2(%s, %s)' % (num(max(xs) - min(xs)), num(max(zs) - min(zs))), 'color = %s' % colour, '']
    if s["laid"] and BREAK != "steps":
        rows = []
        for colour in sorted({c for c, _ in s["laid"]}):
            rgb = "#%02x%02x%02x" % tuple(round(float(v) * 255) for v in colour[6:-1].split(",")[:3])
            rows.append('{\n"color": "%s",\n"lift": 0.032,\n"at": PackedVector2Array(%s)\n}' % (rgb, ", ".join("%s, %s" % (num(x - cx), num(z - cz)) for c, t in s["laid"] if c == colour for x, z in t)))
        o += ['[node name="Laid" type="Node3D" parent="."]', 'script = ExtResource("laid")', 'laid = [%s]' % ", ".join(rows), '']
    o += ['[node name="Buildings" type="Node3D" parent="."]', '']
    flat = {STAND[f] for f in FLAT}
    for n, g, x, z, deg, who in s["models"]:
        o += ['[node name="%s" parent="Buildings" instance=ExtResource("%s")]' % (n, g), put(x, z, deg)]
        o += ['metadata/pad = false'] if g in flat else ['metadata/pad = "%s"' % n.lower(), 'metadata/height = %s' % num(plan_of(g)[4]), 'metadata/walk_in = true']
        o += (['metadata/_who = "%s"' % who] if who else []) + ['']
    if s["lamps"]:
        o += ['[node name="Lamps" type="Node3D" parent="."]', '']
        for n, (x, z, deg) in enumerate(s["lamps"]):
            o += ['[node name="Lamp%d" type="Node3D" parent="Lamps"]' % (n + 1), put(x, z, deg), 'script = ExtResource("lamp")', '']
    o += ['[node name="Vehicles" type="Node3D" parent="."]', '']
    for n, (x, z, deg, c, col) in enumerate(s["cars"]):
        o += ['[node name="Car%d" type="Node3D" parent="Vehicles"]' % (n + 1), put(x, z, deg, 0.3), 'script = ExtResource("spawn")', 'thing = "%s"' % CARS[c % 4], 'use_color = true', 'color = %s' % COLOURS[col % 6], '']
    text = oxgate_painted.dress(nm, "\n".join(o))
    return text


def cells():
    """The map's cells for the south side's squares (tools/make_region.py)."""
    return [{"at": list(k), "block": "base:" + name_of(k)} for k in HERE_NOW if os.path.exists(os.path.join(OUT, name_of(k) + ".tscn"))]


# Painted, and dark at night by right: nobody is in a shed or a garage, bays are paint on the ground, and a back yard's and a park's things have no windows.
NO_WINDOWS = ("kit_shed_", "kit_garage_", "kit_bay_row", "oxgate_ballfield_", "oxgate_playground_", "oxgate_picnic_table_", "kit_backyard_")


def check():
    S, waits = build()
    lists = json.load(open(os.path.join(HERE, "..", "mods", "base", "painted.json"), encoding="utf-8"))["models"]
    if BREAK == "dark":
        del lists["oxgate_bottom_road_stores_far"]
    bad, tot = [], {"homes": 0, "buildings": 0, "bays": 0, "cars": 0, "tris": 0, "surfaces": 0, "models": 0, "paint": 0}
    flat, solid = {STAND[f] for f in FLAT}, []
    if BREAK == "overlap":
        m = S[(-69, 95)]["models"]
        m.append(("Stray", "kit_shed", m[0][2] + 1.0, m[0][3], 0.0, None))
    if BREAK == "pave":
        S[(-67, 92)]["models"].append(("Stray", "kit_shed", -6741.0, 9190.0, 0.0, None))
    laid = all_ways()
    on_map = lambda w: WAY_OF[w["name"]] in ON_THE_MAP
    if BREAK == "lane":
        laid[1]["run"][0][0] += 12.0
    if BREAK == "grass":
        laid[3]["run"] = laid[3]["run"][:-3]
    dirt = [w for y in laid for w in strip([tuple(p) for p in y["run"]] + ([tuple(y["run"][0])] if y.get("closed") else []), DIRT_CLEAR)]
    rows, made = {}, {}
    for k, s in S.items():
        nm, x0, z0 = name_of(k), k[0] * CELL, k[1] * CELL
        for w in strip(STUDENTS[1:], PATH_CLEAR):
            bad += ["%s %s stands on the students' path" % (nm, m[0]) for m in s["models"] if meet(quad(m[1], *m[2:5]), w)]
            bad += ["%s has trees on the students' path" % nm for t in s["trees"] + fields(k, s) if meet(rect(*t[2]), w)]
        quads = [(m[0], m[1], quad(m[1], *m[2:5])) for m in s["models"]]
        solid += [(nm + " " + n, q) for n, g, q in quads if g != STAND["bays"]]
        for n, g, q in quads:
            if any(abs(p[0] - x0) > INSIDE or abs(p[1] - z0) > INSIDE for p in q) and g not in (STAND["bays"], STAND["grandstand"]):      # (the stand has a shelf of its own)
                bad.append("%s %s is not in its square" % (nm, n))
            if any(meet(q, w) for w in dirt):
                bad.append("%s %s stands on the oval or its lane" % (nm, n))
            if any(meet(q, rect(min(a[0], b[0]) - ROAD_CLEAR, min(a[1], b[1]) - ROAD_CLEAR, max(a[0], b[0]) + ROAD_CLEAR, max(a[1], b[1]) + ROAD_CLEAR)) for a, b in ROADS):
                bad.append("%s %s stands on a road" % (nm, n))
            if any(p[1] > SHORE for p in q):
                bad.append("%s %s stands where the water comes" % (nm, n))
        # the drives, the lot and the ways to the doors are clear
        for pn, r, _ in s["paint"]:
            if pn.startswith(("Drive", "Walk", "Lot", "Loading", "Track")):
                bad += ["%s %s stands on %s" % (nm, n, pn) for n, g, q in quads if g not in (STAND["bays"], STAND["school"], STAND["church"]) and meet(q, r, 0.3)]
        carq = [[(c[0] + a, c[1] + b) for a, b in (turned(*p, c[2]) for p in ((-1.0, -2.4), (1.0, -2.4), (1.0, 2.4), (-1.0, 2.4)))] for c in s["cars"]]
        bad += ["%s car %d stands on the pavement of %s" % (nm, n + 1, w) for n, c in enumerate(carq) for w, g in ground_of(PAVE) if meet(c, g)]
        bad += ["%s %s stands on the pavement of %s" % (nm, n, w) for n, g, q in quads for w, p in ground_of(PAVE) if meet(q, p)]
        bad += ["%s has trees on the pavement of %s" % (nm, w) for t in s["trees"] + fields(k, s) for w, p in ground_of(PAVE - .5) if meet(rect(*t[2]), p)]
        bad += ["%s car %d stands in %s" % (nm, n + 1, m) for n, c in enumerate(carq) for m, g, q in quads if g != STAND["bays"] and meet(c, q)]
        bad += ["%s cars %d and %d touch" % (nm, a + 1, b + 1) for a in range(len(carq)) for b in range(a) if meet(carq[a], carq[b])]
        bad += ["%s car %d blocks the way to %s" % (nm, n + 1, d) for n, c in enumerate(carq) for d, w in s["doors"] if meet(c, strip(w, .5)[0])]
        bad += ["%s lamp %d stands on %s" % (nm, n + 1, pn) for n, (lx, lz, _) in enumerate(s["lamps"]) for pn, r, _ in s["paint"] if pn.startswith(("Walk", "Path", "Drive", "LotDrive")) and meet(rect(lx - .3, lz - .3, lx + .3, lz + .3), r, 0)]
        ways_in = {d.split()[0] for d, _ in s["doors"]} | ({"Shops"} if any(d == "Bakery" for d, _ in s["doors"]) else set())
        bad += ["%s %s has no way to its door on the list, and no reason (OPEN_GROUND)" % (nm, m[0]) for m in s["models"] if m[1] not in NO_WAY_IN and m[0] not in ways_in and m[0] not in OPEN_GROUND]
        if len(s["cars"]) > CARS_MOST or len(s["paint"]) > PAINT_MOST:
            bad.append("%s has %d cars and %d painted pieces" % (nm, len(s["cars"]), len(s["paint"])))
        for street, side, x, z, g, who in s["rows"]:
            rows.setdefault((street, side), []).append((x, z, g, who))
        text = made[k] = scene(k, s)
        names = [b[1] for b in oxgate_painted.buildings(text)]
        plain = sorted({g for g in names if "_painted" not in g and oxgate_painted.paintings(g)})
        if plain:
            bad.append("%s has plain models that have a painting: %s%s" % (nm, plain, " (%s)" % oxgate_painted.LEFT[nm] if nm in oxgate_painted.LEFT else ""))
        # the game lights a painted model's windows from its list in painted.json (core/block_scene.gd), near and far
        dark = sorted({g + x for g in names for x in ("", "_far") if oxgate_painted.has(g + x) and "painted" in oxgate_painted.model(g)["roles"] and not g.startswith(NO_WINDOWS) and g + x not in lists})
        if dark:
            bad.append("%s has painted models that would be dark all night: %s (python3 tools/make_painted_json.py --add)" % (nm, dark))
        t, f = oxgate_painted.cost(names)
        for key, v in (("homes", s["homes"]), ("buildings", sum(1 for m in s["models"] if m[1] not in flat)), ("bays", s["bays"]), ("cars", len(s["cars"])), ("tris", t), ("surfaces", f), ("models", len(names)), ("paint", len(s["paint"]))):
            tot[key] += v
        print("  %s: %d homes, %d models (%d triangles in %d surfaces), %d painted pieces, %d cars" % (nm, s["homes"], len(names), t, f, len(s["paint"]), len(s["cars"])))
    on_ground = {k: [r for n, r, _ in s["paint"] if n.startswith(("Drive", "Lot", "Loading", "FieldDrive"))] for k, s in S.items()}      # every drive is there on the ground, from its house to its street
    for k, s in S.items():
        for n, street, a, b, e in s["drives"]:
            if any(meet(strip([b, e], 1.2)[0], p, 0) for p in posts()):
                bad.append("%s %s comes out at a marker post of %s" % (name_of(k), n, street))
            steps = max(2, int(math.dist(a, b) / .8))
            for t in range(steps + 1):
                p = (a[0] + (b[0] - a[0]) * t / steps, a[1] + (b[1] - a[1]) * t / steps)
                here = {(math.floor((p[0] + d) / CELL + .5), math.floor((p[1] + e) / CELL + .5)) for d in (-.2, .2) for e in (-.2, .2)}
                if not any(max(r[0][0], j[0] * CELL - 50) - .1 <= p[0] <= min(r[2][0], j[0] * CELL + 50) + .1 and max(r[0][1], j[1] * CELL - 50) - .1 <= p[1] <= min(r[2][1], j[1] * CELL + 50) + .1 for j in here for r in on_ground.get(j, ())):
                    bad.append("%s %s is not there %.1f m from %s" % (name_of(k), n, math.dist(p, a), street))
                    break
            line = LANES.get(street) or next(([u, v] for m, u, v in streets() if m == street), ROADS[0])
            off = min(to_line(a, u, v) for u, v in zip(line, line[1:])) - (PAVE if street in GRID else ROAD_EDGE)
            if off > .8:
                bad.append("%s %s stops %.1f m short of %s" % (name_of(k), n, off, street))
    bad += ["%s and %s overlap" % (a[0], b[0]) for i, a in enumerate(solid) for b in solid[i + 1:] if meet(a[1], b[1])]
    for key, r in rows.items():                             # nothing mirrored or evenly spaced along a row
        r.sort()
        r = [(x if abs(r[-1][0] - r[0][0]) > 1 else z, z, g, who) for x, z, g, who in r]
        bad += ["twins next door at x %.0f in row %s: %s, %s" % (a[0], key[0], a[2], a[3]) for a, b in zip(r, r[1:]) if a[2] == b[2] and "duplex" not in a[2] and "fourplex" not in a[2] and "row_five" not in a[2] or a[3] == b[3]]
        gaps = [round(b[0] - a[0], 1) for a, b in zip(r, r[1:])]
        if len(gaps) > 4 and max(gaps) - min(gaps) < 4:
            bad.append("row %s is evenly spaced: %s" % (key[0], gaps))
    # What is above is asked of the scenes, before one of them is put in place; what is below, of the map, which is made from them afterwards.
    stepped = [name_of(k) for k in HERE_NOW if re.search(r'name="Drive\d+_[^"]*" type="Node3D" parent="Paint"\]\n[^\n]*\nscript = [^\n]*\nsize = Vector2\(3\.2, 3\.2\)', made[k])]
    bad += ["%s paints a drive in square steps" % n for n in stepped]
    print("  drives painted in square steps: %d squares; drives laid straight on the land: %d squares" % (len(stepped), sum(1 for k in HERE_NOW if 'name="Laid"' in made[k])))
    if not BREAK:
        all_or_nothing.put({os.path.join(OUT, name_of(k) + ".tscn"): made[k] for k in HERE_NOW}, bad)
    whole = json.load(open(os.path.join(HERE, "..", "mods", "base", "maps", "region.json"), encoding="utf-8"))
    region = whole["cells"]
    if laid:                                                # the lane leaves a place of Bottom Road and ends on a place of the oval; both are on the map
        road = next(w for w in whole["ways"] if w["name"] == "row_6_1")["run"]
        for w in filter(on_map, laid[2:]):                  # each lane starts on a road, and ends on one or on its turning ground
            others = [p[:2] for o in whole["ways"] if o["name"] != w["name"] for p in o["run"]] + [e for _, u, v in streets() for e in (u, v)]
            off = [min(math.dist(e, p) for p in others) for e in (w["run"][0], w["run"][-1])]
            if off[0] > 1.0 or off[1] > 1.0 and not any(n == "TurnRound" and r[0][0] < w["run"][-1][0] < r[2][0] and r[0][1] < w["run"][-1][1] < r[2][1] for t in S.values() for n, r, _ in t["paint"]):
                bad.append("%s stops in the grass: %.1f m from a road at its start, %.1f m at its end" % (w["name"], *off))
        ends = [min(math.dist(laid[1]["run"][0], p[:2]) for p in road), min(math.dist(laid[1]["run"][-1], p) for p in laid[0]["run"])]
        if max(ends) > 1.0:
            bad.append("the trucks' lane stops %.1f m from Bottom Road and %.1f m from the oval" % tuple(ends))
        there = {w["name"]: w["run"] for w in whole["ways"]}
        bad += ["%s is not on the map as it is here: run tools/make_region.py" % w["name"] for w in filter(on_map, laid) if there.get(w["name"]) != w["run"]]
        if earthworks() and "oxgate_fair_stand" not in [e["name"] for e in whole["earthworks"]]:
            bad.append("the grandstand's shelf is not on the map: run tools/make_region.py")
        print("  the fairgrounds' field: room for %d cars on grass" % ((FIELD[2] - FIELD[0]) * (FIELD[3] - FIELD[1]) / 36))
    # the town's streets: on the map, and each end on another street, on a place of a road, or beside ground to turn round on
    turns = TURNS if BREAK != "air" else TURNS[1:]
    if BREAK in ("saddler", "turner", "viaduct"):
        whole["roads"].remove(list(map(list, streets_here()[BREAK.title() + " Street"])))
    bad += ["%s is not on the map as it is here: run tools/make_region.py" % n for n, v in streets_here().items() if list(map(list, v)) not in whole["roads"]]
    here = [(n, corner(a), corner(b)) for n, (a, b) in streets_here().items()]
    places = {tuple(p[:2]) for w in whole["ways"] for p in w["run"]}      # (the map's own ways: one that is still to come holds no street's end)
    for n, a, b in here:
        for e in (a, b):
            if e not in places and not any(m != n and to_line(e, c, d) < .1 for m, c, d in here) and not any(math.dist(e, t[1]) < .1 for t in turns):
                bad.append("%s stops in the air at %.0f, %.0f" % (n, *e))
    on = sorted((tuple(c["at"]), c["block"]) for c in region if "oxgate_south_" in c["block"])
    if BREAK == "nocell":
        on = on[1:]
    if on != sorted((k, "base:" + name_of(k)) for k in HERE_NOW):
        bad.append("the map has %d of the %d squares: run tools/make_region.py" % (len(on), len(HERE_NOW)))
    files = sorted(f[:-5] for f in os.listdir(OUT) if f.startswith("oxgate_south_") and f.endswith(".tscn")) + (["oxgate_south_1_1"] if BREAK == "orphan" else [])
    bad += ["%s.tscn stands on no square of ours: take it out" % f for f in files if f not in {name_of(k) for k in HERE_NOW}]
    sections = json.load(open(os.path.join(HERE, "map_sections.json"), encoding="utf-8"))["carry_ways"]
    if BREAK == "carry":
        sections = [b for b in sections if "oxgate_south_" not in b]
        laid = laid + [dict(laid[2], name="a made lane", run=[[HERE_NOW[0][0] * CELL + d, HERE_NOW[0][1] * CELL] for d in (-20.0, 20.0)])]      # (a lane through a square that is on the map, whichever pieces are)
    look = check_section.load()[2]                          # a square a way of ours runs through is on the sections' list, by the map check's own rule (B1)
    takes = 50 - check_section.STREET_TAKES
    for k in HERE_NOW:
        for w in [w for w in laid if w["name"] == "a made lane" or on_map(w)]:
            run = w["run"] + ([w["run"][0]] if w.get("closed") else [])
            if "base:" + name_of(k) not in sections and any(math.hypot(max(abs(x - k[0] * CELL) - takes, 0), max(abs(z - k[1] * CELL) - takes, 0)) < check_section.half_width(w, look) for x, z in check_section.samples(run)):
                bad.append("%s is crossed by %s and is not in tools/map_sections.json, carry_ways" % (name_of(k), w["name"]))
                break
    bad += ["%s is another block's square too" % (k,) for k in SQUARES if sum(1 for c in region if tuple(c["at"]) == k) > 1]
    print("  lots left as open grass until their models are painted: %d (%s)" % (len(waits), ", ".join("%s at %.0f, %.0f" % (q["kind"], q["x"], q["z"]) for q in waits)))
    for b in bad[:30]:
        print("  FAULT", b)
    print("  on the map: %d of the %d squares (%s)" % (len(HERE_NOW), len(SQUARES), ", ".join(ON_THE_MAP)))
    print("  %d squares, %d buildings, %d homes, %d parking bays and %d cars parked; %d models, %d triangles in %d surfaces, %d painted pieces" % (
        len(S), tot["buildings"], tot["homes"], tot["bays"], tot["cars"], tot["models"], tot["tris"], tot["surfaces"], tot["paint"]))
    print("OXGATE_SOUTH: %s (%d faults)" % ("FAIL" if bad else "PASS", len(bad)))
    return not bad


if __name__ == "__main__":
    raise SystemExit(0 if check() else 1)
