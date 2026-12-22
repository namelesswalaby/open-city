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

    python3 tools/make_oxgate_south.py              writes the squares' scenes, then the checks (OXGATE_SOUTH: PASS or FAIL)
    python3 tools/make_oxgate_south.py --break=road | overlap | twin | door | cars | nocell | track | shore | lane | grass | dark | path | orphan      made faults, each must FAIL
                                                    (nothing is written)
"""
import json
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import check_section  # noqa: E402  (the map checks' own rule of what a way runs through)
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
         "horses": "oxgate_fair_horse_barn", "grandstand": "oxgate_fair_grandstand", "bales": "kit_hay_bales", "table": "oxgate_picnic_table"}
FLAT = {"vegetables", "pool", "swing", "bays", "bales", "table"}      # no level pad, no box in the far view
# What the drawing calls a house, in the kit's models: (model, how often). A kind that is not here has no painted model yet, and
# its lot stays open grass (the fourplex, the row of five and the apartments).
HOUSES = {"house": [("kit_bungalow", 4), ("kit_gable_cottage", 5), ("kit_shotgun_house", 3), ("kit_cape_cod", 3)],
          "big house": [("kit_foursquare", 4), ("kit_victorian_frame", 3)],
          "duplex": [("mill_glebe_duplex", 1)],
          "country house": [("kit_ranch_house", 4), ("kit_farmhouse", 4), ("oxgate_country_gambrel_house", 2)]}
HOMES = {"house": 1, "big house": 1, "duplex": 2, "country house": 1}
# Who lives there: (who, how often, garage or shed, yard, cars, lawn, tree)
WHO = [("an old couple who never moved", 4, "garage", "vegetables", 1, "kept", True),
       ("a family with three children", 5, "shed", "swing", 2, "worn", True),
       ("a man who mends cars for the street", 2, "garage", None, 3, "gravel", False),
       ("tenants who pay by the week", 5, None, None, 1, "worn", False),
       ("a widow who gave up the car", 2, "shed", None, 0, "long", True),
       ("a couple with work at the mall", 4, None, "pool", 1, "kept", False),
       ("a brother and sister who share it", 4, "shed", None, 2, "long", True)]
PASTURE = "Color(0.36, 0.42, 0.27, 1)"
LAWN = {"kept": "Color(0.35, 0.46, 0.25, 1)", "worn": "Color(0.45, 0.45, 0.29, 1)", "long": "Color(0.4, 0.45, 0.25, 1)", "gravel": "Color(0.5, 0.47, 0.37, 1)"}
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
STREETS = {"row_6_1", "Heron Lane", "Withy Lane"}       # the streets whose lots are built, where one of the squares holds them
FRONT = {"row_6_1": 10.0}   # m from a street's middle line to its lots (7.5 for the rest: tools/plan_oxgate_districts.py)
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

LANES = {"Heron Lane": HERON, "Withy Lane": WITHY}


def ways(theirs=()):
    """The map's ways for the south side (tools/make_region.py): the fairgrounds' oval and the lane to it, Heron Lane and Withy Lane.
    `theirs` are the map's own so far: Bottom Road is given a place where Heron Lane leaves it."""
    for w in theirs:
        if w["name"] == "row_6_1" and list(HERON[0]) not in [list(p) for p in w["run"]]:
            w["run"].insert(next(i for i, p in enumerate(w["run"]) if p[0] > HERON[0][0]), list(HERON[0]))
    ring = oval()
    lane = LANE + [min(ring, key=lambda p: math.dist(p, LANE[-1]))]
    dirt = {"lanes": 2, "speed": 12, "rank": 1, "traffic": False}         # ("traffic": no everyday car is meant to take it; the game does not read it yet)
    return [dict({"name": "oxgate_fair_oval", "kind": "dirt_track", "run": [list(p) for p in ring], "closed": True}, **dirt),
            dict({"name": "oxgate_fair_lane", "kind": "dirt_track", "run": [list(p) for p in lane]}, **dict(dirt, speed=8))] + \
        [{"name": n, "kind": "country", "run": [list(p) for p in run], "lanes": 2, "speed": 10, "rank": 1} for n, run in (("oxgate_heron_lane", HERON), ("oxgate_withy_lane", WITHY))]


def earthworks():
    """The shelf under the grandstand."""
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
    return [dict(zip(("street", "kind", "x", "z", "deg", "side", "wide", "deep", "back", "left", "room"), r))
            for r in json.load(open(os.path.join(HERE, "oxgate_south_lots.json"), encoding="utf-8"))["lots"]]


def square_of(q):
    x, z = at_lot(q, q["wide"] / 2, q["back"] + 6)
    return math.floor(x / CELL + .5), math.floor(z / CELL + .5)


def new_square():
    return {"models": [], "paint": [], "cars": [], "trees": [], "lamps": [], "homes": 0, "bays": 0, "doors": [], "rows": [], "drives": []}


def at_lot(q, u, v):
    """A place in a lot: u along the street, v back from the lot's front line."""
    a = math.radians(q["deg"])
    ux, uz = math.cos(a), math.sin(a)
    return q["x"] + ux * u - uz * q["side"] * v, q["z"] + uz * u + ux * q["side"] * v


PIECES["heron"] = {(-71, 99): "The end of Withy Lane, Oxgate's south side", (-69, 98): "Heron Lane, Oxgate's south side"}      # (the second: a drive's last metre)
PIECES["heron"].update({square_of(q): "%s, Oxgate's south side" % ("Bottom Road" if q["street"] == "row_6_1" else q["street"])
                   for q in lots() if q["street"] in STREETS and q["kind"] in HOUSES and square_of(q) not in {k for p in PIECES.values() for k in p}})
SQUARES = {k: t for p in PIECES.values() for k, t in p.items()}


def lay(S, k, name, r, colour):
    """Paint, in the square it belongs to and in each other one of ours it runs into (BREAK short: in its own only, as it was)."""
    for j in {k} | {(math.floor(p[0] / CELL + .5), math.floor(p[1] / CELL + .5)) for p in r}:
        x0, z0, x1, z1 = max(r[0][0], j[0] * CELL - 50), max(r[0][1], j[1] * CELL - 50), min(r[2][0], j[0] * CELL + 50), min(r[2][1], j[1] * CELL + 50)
        if j in S and x1 - x0 > .1 and z1 - z0 > .1 and (j == k or BREAK != "short"):
            S[j]["paint"].append((name if j == k else "%s_%d_%d" % (name, -k[0], k[1]), rect(x0, z0, x1, z1), colour))


def build():
    """Everything, by square: models [(name, model, x, z, degrees, who)], paint [(name, corners, colour)], cars, trees, in the map's metres."""
    S, waits, last, taken = {k: new_square() for k in SQUARES}, [], {}, []        # taken: the ground every lot before this one uses
    for q in sorted(lots(), key=lambda q: (q["street"], q["side"], q["x"], q["z"])):
        if q["street"] not in STREETS:
            continue
        k = square_of(q)
        if k not in S:
            continue
        if q["kind"] not in HOUSES:
            waits.append(q)
            continue
        s, rnd = S[k], random.Random("%s %s %s" % (q["street"], q["x"], q["z"]))
        row = (q["street"], q["side"])
        # who, then the house: never the household or the house next door has
        who = rnd.choices([w for w in WHO if w[0] != last.get(row, ("", ""))[1]], [w[1] for w in WHO if w[0] != last.get(row, ("", ""))[1]])[0]
        fits = [(m, n) for m, n in HOUSES[q["kind"]] if plan_of(m)[2] - plan_of(m)[0] + 4.6 <= q["wide"]] or HOUSES[q["kind"]][:1]
        pick = [(m, n) for m, n in fits if m != last.get(row, ("", ""))[0]] or fits
        model = rnd.choices([m for m, _ in pick], [n for _, n in pick])[0]
        if BREAK == "twin":
            model = "kit_gable_cottage"
        last[row] = (model, who[0])
        x0, z0, x1, z1, tall, step = plan_of(model)
        face = (math.degrees(math.atan2(*[at_lot(q, 0, -1)[n] - at_lot(q, 0, 0)[n] for n in (0, 1)])) + 360) % 360     # the model's +Z to the street
        deg = face + rnd.uniform(-1.6, 1.6)
        flip = -q["side"]                                   # the model's own +x runs along the street this way
        square_on = abs(math.sin(math.radians(2 * q["deg"]))) < .1      # (its street runs along the squares; else what it paints is laid in steps)
        spare = max(0.0, q["wide"] - (x1 - x0) - (5.0 if square_on else 6.8))
        off = 0.7 + rnd.uniform(0, spare)                   # the wall's distance from the lot's side away from the drive
        uc = off + (x1 - x0) / 2 if q["left"] else q["wide"] - off - (x1 - x0) / 2
        ud = q["wide"] - 2.4 if q["left"] else 2.4          # the drive's middle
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
        way_in = lambda mv, bk: [at_lot(q, ud + mv + a, b) for a, b in ((-1.7, 0), (1.7, 0), (1.7, back + bk + 6), (-1.7, back + bk + 6))]
        fine = lambda mv, bk: all(abs(p[c] - k[c] * CELL) < INSIDE - .3 for p in stand(mv, bk) for c in (0, 1)) and not any(meet(g, t) for g in (stand(mv, bk), way_in(mv, bk)) for t in taken) \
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
        taken += [stand(move, back - q["back"]) if BREAK != "road" else stand(move, 0), way_in(move, 0)]
        uc, ud = uc + move, ud + move
        near = 3.7 - FRONT.get(q["street"], 7.5)            # the road's edge, from the lot's front line, or where the lane really is before this drive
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
        held = lambda m: (square_on or clear(m)) and all(abs(p[c] - k[c] * CELL) < INSIDE for p in quad(m[1], *m[2:5]) for c in (0, 1))
        s["rows"].append((q["street"], q["side"], q["x"], q["z"], model, who[0]))
        if square_on:
            paint("Lawn%d" % n, move + inset[0], -3.0, move + q["wide"] - inset[1], min(q["deep"], house_back + 14) - inset[2], LAWN[who[5]])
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
                for t in range(int((end - near - 3.4) / 2.4) + 1):
                    x, z = P(ud, near + 1.2 + 2.4 * t)
                    lay(S, k, "Drive%d_%d" % (n, t), rect(x - 1.6, z - 1.6, x + 1.6, z + 1.6), GRAVEL)
            s["drives"].append(("Drive%d" % n, q["street"], P(ud, near + .3), P(ud, min(back + 2.0, end - .4)), P(ud, near - 3.6)))
        du = uc + flip * (step - (x0 + x1) / 2)
        if square_on:
            paint("Walk%d" % n, du - .6, -5.2, du + .6, back + (3.0 if BREAK == "door" else 0.0), PATH)
        s["doors"].append(("Home%d" % n, [P(du, back - .2), P(du, -5.2)]))
        yard = who[3]
        if yard and house_back + 7.5 <= q["deep"] + 3 and sum(1 for m in s["models"] if m[1] in (STAND["vegetables"], STAND["pool"], STAND["swing"])) < 1:
            m = ("Yard%d" % n, STAND[yard], *P(uc, house_back + 4.6), face + 180, None)
            s["models"] += [m] if held(m) else []
        if who[2] == "shed":
            u = 2.6 + move if q["left"] else q["wide"] - 2.6 + move
            x, z = P(u, min(q["deep"], house_back + 14) - 3.0)
            x, z = (max(c * CELL - 45, min(c * CELL + 45, v)) for c, v in zip(k, (x, z)))
            m = ("Shed%d" % n, STAND["shed"], x, z, face + rnd.uniform(-9, 9), None)
            if square_on or clear(m) and not any(meet(quad(m[1], *m[2:5]), quad(o[1], *o[2:5])) for o in s["models"]):
                s["models"].append(m)
        s["parked"] = s.get("parked", []) + [(who[4], q, ud, back, end, face, rnd.random(), rnd.random())]
        if who[6]:                                          # one tree, where nothing else stands
            t = P(uc + rnd.uniform(-4, 4), house_back + rnd.uniform(10, 13))
            s["trees"].append((OAKS, 1, (t[0] - 1.5, t[1] - 1.5, t[0] + 1.5, t[1] + 1.5), 2.0, rnd.randrange(999), (6, 10)))
    for k, s in S.items():                                  # the cars, a few a square: whoever has most, first
        want = sorted(s.pop("parked", []), key=lambda c: (-c[0], c[6]))
        room = (3 if k != (-69, 95) else 2) if BREAK != "cars" else 99
        for most in (1, 2) if BREAK != "cars" else (1, 2, 3):
            for has, q, ud, back, end, face, r1, r2 in want:
                v = back + 1.0 - 5.6 * (most - 1) + r1
                if has >= most and room > 0 and (v < end or BREAK == "cars"):
                    s["cars"].append((*at_lot(q, ud, v), face + (180 if r2 < .6 else 0), int(r1 * 97), int(r2 * 89)))
                    room -= 1
    if (-69, 95) in S:
        stores(S[(-69, 95)])
    allotments(S)
    end = WITHY[-1]                                         # where Withy Lane ends: gravel to turn round on
    S[(math.floor(end[0] / CELL + .5), math.floor(end[1] / CELL + .5))]["paint"].append(("TurnRound", rect(end[0] - 14, end[1] - 9, end[0] + 7, end[1] + 11), GRAVEL))
    if (-61, 98) in S:
        fair(S)
    return S, waits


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
            if rnd.random() < .82:
                n += 1
                S[k]["paint"].append(("Strip%d" % n, rect(x, 9453.0 + rnd.uniform(0, 3), x + w, 9453.0 + d), SOIL[rnd.randrange(4)]))
            x += w + rnd.uniform(.8, 2.6)
        # the way to them: a track off Bottom Road at the end of the stores' lot, then along the strips' foot
        if k[0] == -68:
            S[k]["paint"].append(("Track", rect(-6847.6, 9486.0, -6844.8, 9546.4), GRAVEL))
        S[k]["paint"].append(("TrackAlong", rect(-6847.6 if k[0] == -68 else -6750.0, 9486.0, -6750.0 if k[0] == -68 else -6668.0, 9488.6), GRAVEL))
        S[k]["models"].append(("StripShed", STAND["shed"], k[0] * CELL + (-22.0 if k[0] == -68 else 17.0), 9482.0, 172.0 if k[0] == -68 else 187.0, None))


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
    paint("FieldDrive", -6253.5, 9553.6, -6246.5, 9700.0, GRAVEL)
    paint("FieldTrack", -6252.6, 9700.0, -6247.4, 9925.0, TROD)
    # people: from Bottom Road through the gate, past the food to the stand; and from the car field to the same place
    paint("GateWalk", -6067.0, 9554.6, -6059.0, 9660.0, GRAVEL)
    paint("Midway", -6122.0, 9651.0, -5956.0, 9668.0, TROD)
    paint("FieldWalk", -6247.0, 9656.0, -6122.0, 9660.5, TROD)
    paint("StandWalk", -6066.0, 9668.0, -6057.0, 9696.0, TROD)
    paint("BarnWalk", -5956.0, 9657.0, -5790.0, 9661.5, TROD)
    paint("Rail", -6080.0, 9718.0, -5938.0, 9738.0, DUST)   # the ground between the stand and the oval, where people stand
    home(-6250.0, 9560.0)["drives"].append(("FieldDrive", "row_6_1", (-6250.0, 9554.0), (-6250.0, 9640.0), (-6250.0, 9550.0)))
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


def write(k, s):
    nm, cx, cz = name_of(k), k[0] * CELL, k[1] * CELL
    put = lambda x, z, deg, y=0: "transform = Transform3D(%s, 0, %s, 0, 1, 0, %s, 0, %s, %s, %s, %s)" % (
        "%g" % round(math.cos(math.radians(deg)), 5), "%g" % round(math.sin(math.radians(deg)), 5), "%g" % round(-math.sin(math.radians(deg)), 5), "%g" % round(math.cos(math.radians(deg)), 5), num(x - cx), num(y), num(z - cz))
    scatter = [dict(kind, kind="tree", count=c, area=[round(a[0] - cx, 1), round(a[1] - cz, 1), round(a[2] - cx, 1), round(a[3] - cz, 1)], gap=g, seed=sd, height=list(h), clear=[])
               for kind, c, a, g, sd, h in s["trees"] + fields(k, s)]
    o = ['[gd_scene format=3]', ''] + ['[ext_resource type="Script" path="res://core/blocks/%s.gd" id="%s"]' % (f, f) for f in ["block", "paint", "spawn"] + (["lamp"] if s["lamps"] else [])]
    o += ['[ext_resource type="PackedScene" path="res://mods/base/models/%s.glb" id="%s"]' % (g, g) for g in sorted({m[1] for m in s["models"]})]
    o += ['', '[node name="%s" type="Node3D"]' % nm, 'script = ExtResource("block")', 'title = "%s"' % SQUARES[k], 'ground_color = %s' % PASTURE,
          'more = ' + json.dumps({"roads": False, "pavement_ring": False, "land_ground": True, "paint_reach": 50, "scatter": scatter}),
          'metadata/walks = ' + json.dumps([[n] + [round(v, 2) for p in w for v in (p[0] - cx, p[1] - cz)] for n, w in s["doors"]]),       # (for tools/oxgate_south.gd: each door and where one comes to it from; each drive and the middle of its street)
          'metadata/ways_out = ' + json.dumps([[d[0]] + [round(v, 2) for p in d[3:5] for v in (p[0] - cx, p[1] - cz)] for d in s["drives"]]),
          'metadata/_about = "A square of Oxgate\'s south side (docs/towns/oxgate_town.md). Written by tools/make_oxgate_south.py: do not edit by hand."', '', '[node name="Paint" type="Node3D" parent="."]', '']
    for n, r, colour in s["paint"]:
        xs, zs = [max(-50, min(50, p[0] - cx)) for p in r], [max(-50, min(50, p[1] - cz)) for p in r]
        o += ['[node name="%s" type="Node3D" parent="Paint"]' % n, 'transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, %s, 0, %s)' % (num((min(xs) + max(xs)) / 2), num((min(zs) + max(zs)) / 2)),
              'script = ExtResource("paint")', 'size = Vector2(%s, %s)' % (num(max(xs) - min(xs)), num(max(zs) - min(zs))), 'color = %s' % colour, '']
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
    if not BREAK:
        open(os.path.join(OUT, nm + ".tscn"), "w", encoding="utf-8", newline="\n").write(text)
    return text


def cells():
    """The map's cells for the south side's squares (tools/make_region.py)."""
    return [{"at": list(k), "block": "base:" + name_of(k)} for k in SQUARES if os.path.exists(os.path.join(OUT, name_of(k) + ".tscn"))]


# Painted, and dark at night by right: nobody is in a shed or a garage, and bays are paint on the ground.
NO_WINDOWS = ("kit_shed_", "kit_garage_", "kit_bay_row")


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
    laid = ways()
    if BREAK == "lane":
        laid[1]["run"][0][0] += 12.0
    if BREAK == "grass":
        laid[3]["run"] = laid[3]["run"][:-3]
    dirt = [w for y in laid for w in strip([tuple(p) for p in y["run"]] + ([tuple(y["run"][0])] if y.get("closed") else []), DIRT_CLEAR)]
    rows = {}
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
                bad += ["%s %s stands on %s" % (nm, n, pn) for n, g, q in quads if g != STAND["bays"] and meet(q, r, 0.3)]
        carq = [rect(c[0] - 1.0, c[1] - 2.4, c[0] + 1.0, c[1] + 2.4) for c in s["cars"]]
        bad += ["%s car %d stands in %s" % (nm, n + 1, m) for n, c in enumerate(carq) for m, g, q in quads if g != STAND["bays"] and meet(c, q)]
        bad += ["%s cars %d and %d touch" % (nm, a + 1, b + 1) for a in range(len(carq)) for b in range(a) if meet(carq[a], carq[b])]
        bad += ["%s car %d blocks the way to %s" % (nm, n + 1, d) for n, c in enumerate(carq) for d, (p, q) in s["doors"] if meet(c, rect(p[0] - .5, p[1], q[0] + .5, q[1]))]
        if len(s["cars"]) > CARS_MOST or len(s["paint"]) > PAINT_MOST:
            bad.append("%s has %d cars and %d painted pieces" % (nm, len(s["cars"]), len(s["paint"])))
        for street, side, x, z, g, who in s["rows"]:
            rows.setdefault((street, side), []).append((x, z, g, who))
        text = write(k, s)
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
        for n, street, a, b, _ in s["drives"]:
            steps = max(2, int(math.dist(a, b) / .8))
            for t in range(steps + 1):
                p = (a[0] + (b[0] - a[0]) * t / steps, a[1] + (b[1] - a[1]) * t / steps)
                here = {(math.floor((p[0] + d) / CELL + .5), math.floor((p[1] + e) / CELL + .5)) for d in (-.2, .2) for e in (-.2, .2)}
                if not any(max(r[0][0], j[0] * CELL - 50) - .1 <= p[0] <= min(r[2][0], j[0] * CELL + 50) + .1 and max(r[0][1], j[1] * CELL - 50) - .1 <= p[1] <= min(r[2][1], j[1] * CELL + 50) + .1 for j in here for r in on_ground.get(j, ())):
                    bad.append("%s %s is not there %.1f m from %s" % (name_of(k), n, math.dist(p, a), street))
                    break
            line = LANES.get(street) or ROADS[0]
            off = min(to_line(a, u, v) for u, v in zip(line, line[1:])) - ROAD_EDGE
            if off > .8:
                bad.append("%s %s stops %.1f m short of %s" % (name_of(k), n, off, street))
    bad += ["%s and %s overlap" % (a[0], b[0]) for i, a in enumerate(solid) for b in solid[i + 1:] if meet(a[1], b[1])]
    for key, r in rows.items():                             # nothing mirrored or evenly spaced along a row
        r.sort()
        r = [(x if abs(r[-1][0] - r[0][0]) > 1 else z, z, g, who) for x, z, g, who in r]
        bad += ["twins next door at x %.0f in row %s: %s, %s" % (a[0], key[0], a[2], a[3]) for a, b in zip(r, r[1:]) if a[2] == b[2] and "duplex" not in a[2] or a[3] == b[3]]
        gaps = [round(b[0] - a[0], 1) for a, b in zip(r, r[1:])]
        if len(gaps) > 4 and max(gaps) - min(gaps) < 4:
            bad.append("row %s is evenly spaced: %s" % (key[0], gaps))
    whole = json.load(open(os.path.join(HERE, "..", "mods", "base", "maps", "region.json"), encoding="utf-8"))
    region = whole["cells"]
    if laid:                                                # the lane leaves a place of Bottom Road and ends on a place of the oval; both are on the map
        road = next(w for w in whole["ways"] if w["name"] == "row_6_1")["run"]
        for w in laid[2:]:                                  # each lane starts on a road, and ends on one or on its turning ground
            others = [p[:2] for o in whole["ways"] if o["name"] != w["name"] for p in o["run"]]
            off = [min(math.dist(e, p) for p in others) for e in (w["run"][0], w["run"][-1])]
            if off[0] > 1.0 or off[1] > 1.0 and not any(n == "TurnRound" and r[0][0] < w["run"][-1][0] < r[2][0] and r[0][1] < w["run"][-1][1] < r[2][1] for t in S.values() for n, r, _ in t["paint"]):
                bad.append("%s stops in the grass: %.1f m from a road at its start, %.1f m at its end" % (w["name"], *off))
        ends = [min(math.dist(laid[1]["run"][0], p[:2]) for p in road), min(math.dist(laid[1]["run"][-1], p) for p in laid[0]["run"])]
        if max(ends) > 1.0:
            bad.append("the trucks' lane stops %.1f m from Bottom Road and %.1f m from the oval" % tuple(ends))
        there = {w["name"]: w["run"] for w in whole["ways"]}
        bad += ["%s is not on the map as it is here: run tools/make_region.py" % w["name"] for w in laid if there.get(w["name"]) != w["run"]]
        if "oxgate_fair_stand" not in [e["name"] for e in whole["earthworks"]]:
            bad.append("the grandstand's shelf is not on the map: run tools/make_region.py")
        print("  the fairgrounds' field: room for %d cars on grass" % ((FIELD[2] - FIELD[0]) * (FIELD[3] - FIELD[1]) / 36))
    on = sorted((tuple(c["at"]), c["block"]) for c in region if "oxgate_south_" in c["block"])
    if BREAK == "nocell":
        on = on[1:]
    if on != sorted((k, "base:" + name_of(k)) for k in SQUARES):
        bad.append("the map has %d of the %d squares: run tools/make_region.py" % (len(on), len(SQUARES)))
    files = sorted(f[:-5] for f in os.listdir(OUT) if f.startswith("oxgate_south_") and f.endswith(".tscn")) + (["oxgate_south_1_1"] if BREAK == "orphan" else [])
    bad += ["%s.tscn stands on no square of ours: take it out" % f for f in files if f not in {name_of(k) for k in SQUARES}]
    sections = json.load(open(os.path.join(HERE, "map_sections.json"), encoding="utf-8"))["carry_ways"]
    if BREAK == "carry":
        sections = [b for b in sections if b != "base:oxgate_south_71_98"]
    look = check_section.load()[2]                          # a square a way of ours runs through is on the sections' list, by the map check's own rule (B1)
    takes = 50 - check_section.STREET_TAKES
    for k in S:
        for w in laid:
            run = w["run"] + ([w["run"][0]] if w.get("closed") else [])
            if "base:" + name_of(k) not in sections and any(math.hypot(max(abs(x - k[0] * CELL) - takes, 0), max(abs(z - k[1] * CELL) - takes, 0)) < check_section.half_width(w, look) for x, z in check_section.samples(run)):
                bad.append("%s is crossed by %s and is not in tools/map_sections.json, carry_ways" % (name_of(k), w["name"]))
                break
    bad += ["%s is another block's square too" % (k,) for k in SQUARES if sum(1 for c in region if tuple(c["at"]) == k) > 1]
    print("  lots left as open grass until their models are painted: %d (%s)" % (len(waits), ", ".join("%s at %.0f, %.0f" % (q["kind"], q["x"], q["z"]) for q in waits)))
    for b in bad[:30]:
        print("  FAULT", b)
    print("  %d squares, %d buildings, %d homes, %d parking bays and %d cars parked; %d models, %d triangles in %d surfaces, %d painted pieces" % (
        len(S), tot["buildings"], tot["homes"], tot["bays"], tot["cars"], tot["models"], tot["tris"], tot["surfaces"], tot["paint"]))
    print("OXGATE_SOUTH: %s (%d faults)" % ("FAIL" if bad else "PASS", len(bad)))
    return not bad


if __name__ == "__main__":
    raise SystemExit(0 if check() else 1)
