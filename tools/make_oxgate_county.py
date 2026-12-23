"""Oxgate's county building, its police and the streets behind them: six squares, Third Street to Mill, Court to Poplar.

What stands where is the signed drawings': tools/plan_oxgate_slice.py (the county building and jail, the county lot, the police
beside them) and tools/plan_oxgate_downtown.py (the shops, the church and the fire house on Walnut, the city's lot). One part is
not: the drawing has 25 fronts of shops with flats above on the two squares south of Walnut Street, Third to Fifth, and here
are eight shops, eighteen flats and eight houses. The homes stay by Dave's ruling of 2026-12-22, as walaby asked for flats and
duplexes in this town. It is written the way tools/make_oxgate_downtown.py writes the rest of downtown, by that tool's own hand; what is this
piece's own is the tables below.

    python tools/make_oxgate_county.py          writes the squares and their checks: OXGATE_COUNTY: PASS or FAIL
    --break=overlap | drive | door | cell | name | gate | half | reach      made faults: each must FAIL, and nothing is written

New squares: tools/make_region.py first, then this. The names over the shops and on the county's, the police's and the fire
house's own blank boards are art/oxgate_county_signs.py's, from ROWS and BOARDS here.

A square is 100 m, its own metres run x east and z south from its middle; its lots end 39 m out, its kerbs are 43 m out.
"""
import importlib.util
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import make_oxgate_downtown as WEST                         # noqa: E402  (the squares west of these: their shops' names are taken)

_spec = importlib.util.spec_from_file_location("oxgate_county_hand", os.path.join(HERE, "make_oxgate_downtown.py"))
D = importlib.util.module_from_spec(_spec)                  # a copy of that tool, holding these squares in place of its own
_spec.loader.exec_module(D)
M, P = D.M, D.oxgate_painted
BREAK, LOT, KERB = D.BREAK, D.LOT, D.KERB
CARS_MOST = 6

THIRD, COUNTY, POLICE, LOW, FLATS, LOTS = (-77, 81), (-76, 81), (-75, 81), (-77, 82), (-76, 82), (-75, 82)
SQUARES = {"oxgate_county_%d_%d" % (-i, j): (i, j) for i, j in (THIRD, COUNTY, POLICE, LOW, FLATS, LOTS)}
# The shops, west to east, as tools/make_oxgate_downtown.py has them: (front, name, its sign, how deep), or a passage that wide.
ROWS = {
    (THIRD, "n"): [("narrow_d", "Shoelaces", "hand | They take yours at the door | shoe", 20), ("wide_b", "Fines & Fees Financing", "raised:slab | Owe us instead", 30), ("narrow_c", "Dog Licenses", "plain | Bring the dog", 25),
                   ("wide", "Small Claims Antiques", "gilt:roman | Nothing over five thousand | clock", 30), 4.5, ("narrow", "Visitor Lockers", "painted:gothic | Leave it here, not in there | key", 20),
                   ("wide_b", "Commissary Baskets", "script | Soap, soup, stamps | ring", 25), ("corner", "The Alibi Room", "deco | You were here all night | mug", 30)],
    (THIRD, "s"): [("narrow_b", "Smoke Detectors", "box | Next door will thank you | bolt", 20), 3.0, ("wide", "Choir Robes & Gowns", "script | Rented by the voice | note", 25), ("narrow_d", "Chili Parlor", "painted:casual | The fire house eats here | cup", 20)],
    (LOW, "n"): [("corner_b", "Walnut Street Tavern", "gilt:slab | Shuffleboard | mug", 30), ("narrow_d", "Upholstery Remnants", "hand", 20), ("wide", "Transmission Shop", "painted:gothic | It is the transmission | wrench", 30), 4.5,
                 ("narrow_b", "Polka Records", "painted:poster || disc", 25), ("wide_b", "Ukrainian Home", "raised | Dinners Friday, everybody | star", 30), ("narrow", "Mops & Buckets", "painted:slab || drop", 25), ("wide", "Coin Laundry & Pinball", "box | Two kinds of quarters | drop", 30)],
}
HAND_ROWS = []                                              # the rows of any other tool that borrows this one's hand
# The words on the big buildings' blank boards: model -> [(x, y, z out from its middle, how wide, how tall, style, face, tint, the words, a second line)].
BOARDS = {"oxgate_county_boards": [(0, 11.95, 17.27, 17.0, 1.35, "plain", "roman", "brown", "Oxgate County", ""), (0, 3.68, 17.88, 7.4, .62, "plain", "light", "navy", "County Building", "")],
          "oxgate_police_boards": [(0, 7.36, 4.90, 4.9, .62, "plain", "slab", "navy", "Oxgate Police", "")],
          "oxgate_fire_boards": [(0, 7.48, 5.30, 4.9, .62, "gilt", "slab", "red", "Oxgate Fire House", "")],
          "oxgate_impound_board": [(0, 1.75, 0.02, 5.2, 1.0, "painted", "gothic", "navy", "City Impound", "Cash only. Bring the other key")]}
# The homes on Poplar Street, west to east: (model, from its middle to its front, its height, how far back from its lot line, off its lot's middle, homes in it, who).
HOMES = {
    LOW: [("oxgate_fourplex", 7.0, 9.9, 5.2, -.6, 4, "four flats, one bass player"), ("mill_glebe_duplex", 5.2, 6.9, 7.4, 1.1, 2, "two sisters, one wall"),
          ("kit_foursquare", 8.5, 10.1, 4.4, .4, 1, "a jailer, his wife and her four brothers"), ("kit_gable_cottage", 8.1, 8.1, 6.6, -1.3, 1, "a retired bailiff")],
    FLATS: [("damhead_hillside_duplex", 5.4, 7.7, 6.8, .8, 2, "a bondsman and the man who owes him"), ("kit_bungalow", 7.0, 7.7, 5.0, -1.2, 1, "three deputies on three shifts"),
            ("oxgate_fourplex", 7.0, 9.9, 7.6, .5, 4, "four flats, five dogs"), ("kit_shotgun_house", 9.1, 6.2, 4.2, 1.6, 1, "a court reporter who hums")],
}
BACK = {LOW: [None, "kit_alley_garage_2", "kit_carriage_house", "kit_shed"], FLATS: ["kit_alley_garage_1", None, "kit_backyard_a", "kit_shed"]}      # behind each
TREES = {THIRD: [(11.4, 36.6, 6.0), (15.4, 14.6, 7.5)], COUNTY: [(36.2, 21.0, 7.5), (-35.0, 36.4, 5.0)], POLICE: [(-21.0, -35.4, 9.5), (-13.6, -31.6, 7.5), (-6.4, -36.0, 10.5)],
         LOW: [(-20.4, 34.8, 9.5), (.2, 33.6, 7.0), (19.0, 35.6, 11.0), (37.0, 12.4, 8.5)], FLATS: [(-19.0, 36.0, 10.0), (-1.4, 33.2, 8.0), (18.4, 34.4, 6.5), (-34.5, 14.0, 9.0), (-37.4, -36.6, 6.5), (2.6, -36.8, 7.5)],
         LOTS: [(44.6, -30.0, 9.5), (45.2, -14.0, 11.0), (44.0, 5.0, 8.0), (45.6, 21.0, 12.0), (-30.0, 45.0, 10.0), (-4.0, 46.0, 8.5), (19.0, 44.6, 11.5)]}
STREET_TREES = {THIRD: "n-28 n6 s-34 s-5", COUNTY: "n-22 n25 s-30 s1.5 s24", POLICE: "n-31 n-12 s22", LOW: "n-31 n12 s-9 s28", FLATS: "n-16 n30 s-25 s8", LOTS: "n-20 n3 n31"}
CIVIC = ("Church", "County", "Police", "Fire")              # one of each at most to a square; tools/oxgate_downtown.gd walks into them
BOUNDS = {}                                                 # a square whose buildings are not held to its lot lines: (x0, z0, x1, z1)
OPEN = ()                                                   # a building that is a yard as much as a house: things stand inside its outline
HYDRANT = {}                                                # which side its hydrant is on, if not the north (-1)
OWN, NAME, SCRIPT = "oxgate_county_", "OXGATE_COUNTY", "tools/make_oxgate_county.py"      # (tools/make_oxgate_campus.py is written by this hand too)
RING = {LOTS: False}                                        # no streets of its own: Mill Street and Poplar stop short of the rails
D.SQUARES, D.ROWS = SQUARES, ROWS
D.STREETS_X.update({-77: ("Third", "Fourth"), -76: ("Fourth", "Fifth"), -75: ("Fifth", "Mill")})


def cells():
    """The map's cells for these squares (tools/make_region.py)."""
    return [{"at": list(at), "block": "base:" + nm} for nm, at in sorted(SQUARES.items())]


rows = D.rows                                               # (art/oxgate_county_signs.py)


def new():
    q = D.new()
    q["drives"], q["marker"], q["back_trees"] = [], [], []                       # drives: lines a pickup must be able to go, beside the alley; marker: nodes other files name
    q["lay"] = lambda n, x0, z0, x1, z1, c: q["paint"].append((n, min(x0, x1), min(z0, z1), max(x0, x1), max(z0, z1), c))
    return q


def alley(q, off):
    q["lay"]("Alley", -KERB, off - 3, KERB, off + 3, M.ASPHALT)
    q["alley"] = [[-45.0, off], [45.0, off]]


def shop_row(q, at, side, x_end=LOT):
    """One row of shops, their passages and what is behind the short ones; as tools/make_oxgate_downtown.py court_square has it."""
    s, row = {"n": -1, "s": 1}[side], D.shops(at, side)
    for a in row:
        q["buildings"].append(("Shop%d" % a["no"], M.model_of(dict(a, painted=False)), (a["x0"] + a["x1"]) / 2, s * (LOT - a["deep"] / 2), side,
                               {"pad": "shops", "height": M.TALL[a["model"][len(D.KIT):]], "walk_in": True, "front": a["deep"] / 2, "about": a["name"]}))
        q["doors"].append(("Shop%d" % a["no"], M.door_x(a, -s), s))
    ends = [-LOT] + [e for a in row for e in (a["x0"], a["x1"])] + [x_end]
    for k in range(0, len(ends), 2):
        if ends[k + 1] - ends[k] > .3:
            q["lay"]("Passage%s%d" % (side, k), ends[k], s * 9.0, ends[k + 1], s * LOT, M.WALK)
    q["signs"].append(("oxgate_downtown_signs_%d_%d%s" % (-at[0], at[1], side), side))


def civic(q, n, g, boards, x, z, f, meta):
    q["buildings"].append((n, g, x, z, f, dict({"pad": "shops", "walk_in": True}, **meta)))
    if boards:
        q["extras"].append(("Boards" + n, boards, x, z, f))


def third():
    """Court to Walnut, Third to Fourth: the shops that live off the county, the white church, the fire house on its corner."""
    q = new()
    lay = q["lay"]
    lay("YardNorth", -LOT, -19.0, LOT, -6.8, M.WALK)
    alley(q, -3.8)
    shop_row(q, THIRD, "n")
    lay("YardSouth", -LOT, -.8, -9.0, 19.0, M.WALK)
    q["bays"].append(("kit_bay_rows_6", -25.4, 5.4))
    lay("Bays", -36.0, -.8, -15.0, 11.0, M.ASPHALT)
    shop_row(q, THIRD, "s", -9.0)
    civic(q, "Church", "oxgate_church_portico", "", 2.6, 23.0, "s", {"height": 11.0, "front": 13.6, "deep": 9.0, "wide": 12.0, "about": "The white church on Walnut Street"})
    q["doors"].append(("Church", 1.2, 1))
    lay("PathChurch", -5.6, 36.0, 10.4, LOT, M.WALK)
    civic(q, "Fire", "oxgate_firehouse", "oxgate_fire_boards", 27.0, 23.4, "s", {"height": 10.6, "front": 5.2, "deep": 3.0, "wide": 12.0, "about": "Oxgate's downtown fire house"})
    lay("Apron", 20.0, 29.0, 34.6, KERB, M.ASPHALT)         # room for an engine to stand off the walk, and to be washed
    lay("FireYard", 18.0, -.8, 37.6, 17.4, M.ASPHALT)
    q["drives"] += [[[23.65, 47.0], [23.65, 24.0]], [[28.05, 47.0], [28.05, 32.0]]]
    q["props"] += [("Engine", "base:fire_engine", 28.05, 23.2, "s", .4, "")]
    q["cars"] += [(-29.45, 2.7, "s", 2), (-18.65, 8.1, "n", 4), (21.6, 4.6, "n", 1), (33.4, 4.4, "s", 0)]
    return q


def county():
    """The county building on Court Street with the jail behind it, the alley to the jail's garage, the county lot on Walnut."""
    q = new()
    lay = q["lay"]
    M.lot(q, lambda n, x0, x1, a, b, c: lay(n, x0, a, x1, b, c), 1, [(0, 6, 0, 1), (1, 3, 5, 0), (2, 17, 1, 1), (3, 9, 3, 0), (3, 21, 2, 0)])
    civic(q, "County", "oxgate_county_building", "oxgate_county_boards", 0.0, -21.05, "n", {"height": 13.6, "front": 16.4, "deep": 5.0, "wide": 3.4, "about": "The county building: births, deaths and driveways. The jail is behind it"})
    q["doors"].append(("County", 0.0, -1))
    lay("Alley", -LOT, -4.2, LOT, 2.2, M.ASPHALT)
    for n, s in (("West", -1), ("East", 1)):                # the city's lamp stands at the middle of each side: the alley's mouths step round it
        lay("Mouth" + n, s * LOT, .9, s * KERB, 6.9, M.ASPHALT)
    q["alley"] = [[-45.0, 3.9], [-36.4, 3.9], [-31.0, -1.0], [31.0, -1.0], [36.4, 3.9], [45.0, 3.9]]
    q["drives"] += [[[-20.7, 1.6], [-20.7, -9.6]]]          # in at the jail's garage door, to the steel one that stays shut
    return q


def police():
    """The police station on Court Street at Fifth, its visitors' parking, its yard behind a wall, and the impound on Walnut."""
    q = new()
    lay = q["lay"]
    civic(q, "Police", "oxgate_police_station", "oxgate_police_boards", -32.4, -31.6, "n", {"height": 10.6, "front": 4.8, "deep": 3.0, "wide": 10.0, "about": "Oxgate's police: the desk is open all hours"})
    q["doors"].append(("Police", -32.4, -1))
    lay("PathPolice", -36.0, -LOT, -28.8, -36.0, M.WALK)
    lay("Visitors", -1.0, -LOT, 37.0, -27.4, M.ASPHALT)
    lay("VisitorsIn", 30.0, -KERB, 36.0, -LOT, M.ASPHALT)
    lay("VisitorsOut", 0.0, -KERB, 6.0, -LOT, M.ASPHALT)
    q["bays"] += [("kit_bay_row_single_12", 18.0, -30.2), ("kit_bay_row_single_12", 2.0, 11.6)]
    q["drives"] += [[[33.0, -47.0], [33.0, -36.4], [3.0, -36.4], [3.0, -47.0]]]
    # the yard: a wall round it and a gate on Fifth Street, with a barrier either side of the guard
    lay("Yard", -LOT, -27.0, 38.0, 15.0, M.ASPHALT)
    lay("GateIn", -KERB, -13.6, -LOT, -8.4, M.ASPHALT)
    wall = [(-23.4 + 6 * k, -27.0, "s") for k in range(10)] + [(35.0, -27.0, "s")]
    wall += [(-38.0, z, "e") for z in (-22.2, -16.9, -5.0, 1.0, 7.0, 12.0)] + [(38.0, z, "e") for z in (-24.0, -18.0, -12.0, -6.0, 0.0, 6.0, 12.0)]
    if BREAK == "gate":
        wall.append((-38.0, -11.0, "e"))
    q["extras"] += [("YardWall%d" % (k + 1), "yard_wall", x, z, f) for k, (x, z, f) in enumerate(wall)]
    q["buildings"].append(("Garage", "police_garage", 29.0, -19.8, "s", {"pad": "shops", "height": 4.9, "walk_in": True, "front": 6.2, "about": "The police garage"}))
    q["marker"].append(("YardGate", -37.0, -7.7))
    q["props"] += [("PoliceCar1", "base:police_car", -8.8 + 2.7, 11.6, "n", .3, ""), ("PoliceCar2", "base:police_car", 2.0 + 1.35, 11.6, "n", .3, ""), ("PoliceVan", "base:police_van", 14.15, 11.6, "n", .3, ""), ("PoliceCar3", "base:police_car", -19.0, -22.4, "e", .3, "")]
    q["drives"] += [[[-47.0, -11.0], [20.0, -11.0]], [[-29.55, -11.0], [-29.55, -27.2]], [[25.75, 2.0], [25.75, -19.0]], [[32.25, 2.0], [32.25, -19.0]]]      # in at the gate; into the station's own bay; into the garage
    q["lamps"] += [(12.0, -25.6, 0), (-22.0, 13.6, 180), (22.0, 36.6, 180)]
    # the impound: a chain fence, a gate on Walnut, whatever was parked wrong
    lay("Impound", -38.0, 15.4, 38.0, 38.4, "Color(0.4, 0.38, 0.35, 1)")
    lay("ImpoundIn", -17.4, 38.4, -11.8, KERB, M.ASPHALT)
    fence = [(-32.9, 38.4, "s"), (-22.8, 38.4, "s"), (-6.4, 38.4, "s"), (3.8, 38.4, "s"), (14.0, 38.4, "s"), (24.2, 38.4, "s"), (32.9, 38.4, "s")] + [(x, 15.4, "s") for x in (-32.9, -22.7, -12.5, -2.3, 7.9, 18.1, 28.3, 32.9)]
    fence += [(s * 38.0, z, "e") for s in (-1, 1) for z in (20.5, 30.7, 33.3)]
    q["extras"] += [("Fence%d" % (k + 1), "pharma_fence", x, z, f) for k, (x, z, f) in enumerate(fence)]
    q["extras"] += [("Hut", "kit_shed", -22.4, 33.4, "e"), ("BoardImpound", "oxgate_impound_board", -6.6, 38.56, "s")]
    q["drives"] += [[[-14.6, 47.0], [-14.6, 22.0]], [[-14.6, 25.0], [16.0, 25.0]]]
    q["cars"] += [(8.6, 32.0, "n", 3), (-14.4, 18.0, "e", 1)]
    return q


def homes(q, at):
    """A row of homes on Poplar Street, each with its path, and something behind it on the alley."""
    lay = q["lay"]
    for k, ((g, front, high, lawn, dx, n, who), shed) in enumerate(zip(HOMES[at], BACK[at])):
        lot = -29.25 + 19.5 * k
        x, z = lot + dx + (8.0 if BREAK == "overlap" and at == LOW and k == 1 else 0.0), LOT - lawn - front
        q["buildings"].append(("Home%d" % (k + 1), g, x, z, "s", {"pad": "flats", "height": high, "walk_in": True, "front": front, "about": who, "homes": n}))
        q["doors"].append(("Home%d" % (k + 1), x, 1))
        lay("Path%d" % (k + 1), x - .8, LOT - lawn - .3, x + .8, LOT, M.WALK)
        lay("Back%d" % (k + 1), lot - 7.0, -.8, lot - 5.8, z - 6.0, M.WALK)
        if shed:
            deep = {"kit_carriage_house": 4.9, "kit_backyard_a": 2.8}.get(shed, 3.5)
            q["extras"].append(("Shed%d" % (k + 1), shed, lot + 4.6, .2 + deep, "n"))


def low():
    """Walnut to Poplar, Third to Fourth: the low end of the shops, and the homes behind them."""
    q = new()
    q["lay"]("YardNorth", -LOT, -19.0, LOT, -6.8, M.WALK)
    alley(q, -3.8)
    shop_row(q, LOW, "n")
    homes(q, LOW)
    q["lay"]("Pad", -34.6, -.8, -28.4, 5.6, M.ASPHALT)      # the fourplex has no garage: a pad for two
    q["cars"] += [(-33.0, 2.4, "n", 0), (-30.0, 2.6, "s", 5), (-20.2, -12.6, "e", 2)]
    return q


def flats():
    """Walnut to Poplar, Fourth to Fifth: three floors of flats across from the county lot, their row of cars, four homes behind."""
    q = new()
    alley(q, -3.8)
    lay = q["lay"]
    q["buildings"].append(("Home9", "kit_garden_flats_b", 0.0, -27.4, "n", {"pad": "flats", "height": 11.9, "walk_in": True, "front": 7.1, "deep": 3.0, "wide": 60.0, "about": "Walnut Court: eighteen flats", "homes": 18}))
    for k, x in enumerate(M.LONG["kit_garden_flats_b"]):
        lay("Hall%d" % (k + 1), x - .9, -LOT, x + .9, -34.2, M.WALK)
        lay("Yard%d" % (k + 1), x - .9, -20.6, x + .9, -12.4, M.WALK)
        q["doors"].append(("Home9", x, -1))
    lay("Bays", -36.2, -12.4, 29.0, -6.8, M.ASPHALT)
    q["bays"] += [("kit_bay_row_single_12", x, -9.6) for x in (-19.8, 12.6)]
    homes(q, FLATS)
    q["cars"] += [(-31.95, -9.6, "s", 1), (-15.75, -9.6, "n", 3), (11.25, -9.6, "s", 0), (22.05, -9.6, "n", 4)]
    return q


def lots():
    """South of Walnut, Fifth to the rails: the city's lot, open to anyone, in two halves with a lane between, as the drawing has it.
    Mill Street and Poplar do not come here."""
    q = new()
    lay = q["lay"]
    ways_in = []
    for out, rows in ((-1, [(0, 8, 1, 0), (1, 20, 4, 0), (3, 13, 0, 1)]), (1, [(0, 15, 3, 1), (2, 6, 5, 0)])):
        part = "" if out < 0 else "2"

        def half(n, x0, x1, a, b, c, part=part, out=out):   # (both its ways in are on Fifth: there is no street on its other side)
            z0, z1 = sorted((a * out, b * out))
            if n in ("LotIn", "LotOut"):
                x0, x1 = -KERB, -LOT
                ways_in.append((z0, z1))
            lay(n + part, x0, z0, x1, z1, c)
        M.lot(q, half, out, rows)
    if BREAK == "half":
        q["paint"] = [p for p in q["paint"] if p[0] != "Lot2"]
    lay("Lane", -LOT, -2.2, LOT, 2.2, M.ASPHALT)
    lay("PavementNorth", -50.0, -KERB, 46.0, -LOT, M.WALK)
    ways_in.sort()
    for k, (a, b) in enumerate(zip([-LOT] + [w[1] for w in ways_in], [w[0] for w in ways_in] + [50.0])):
        lay("PavementWest%d" % (k + 1), -KERB, a, -LOT, b, M.WALK)
    return q


FILL = {THIRD: third, COUNTY: county, POLICE: police, LOW: low, FLATS: flats, LOTS: lots}


def square(nm):
    at = SQUARES[nm]
    q = FILL[at]()
    q["trees"] = list(TREES[at])
    ways_in = [(p[1], p[3], -1 if p[2] < 0 else 1) for p in q["paint"] if abs(p[2] + p[4]) / 2 > 40 and p[0].endswith(("In", "Out", "Apron"))]      # where a drive crosses the walk

    def aside(x, s):                                        # the nearest place to x on that walk before no door and in no drive
        return next(v for d in range(60) for v in (x + d * .4, x - d * .4) if abs(v) < 39.5 and all(abs(v - dx) > 2.0 for _, dx, side in q["doors"] if side == s)
                    and all(not a - 1.0 < v < b + 1.0 for a, b, side in ways_in if side == s))
    for w in STREET_TREES[at].split():
        s = -1 if w[0] == "n" else 1
        q["trees"].append((round(aside(float(w[1:]), s), 1), 42.3 * s, 5.5 + (len(q["trees"]) * 7 % 5) * .5))
    s = HYDRANT.get(at, -1)
    q["things"].append(["base:hydrant", round(aside(36.8 if at[0] % 2 else -36.4, s), 1), 42.4 * s, 0])
    if BREAK == "drive" and at == COUNTY:
        q["cars"].append((10.0, -1.0, "e", 1))
    if BREAK == "door" and at == COUNTY:
        q["trees"].append((.4, -42.3, 6.0))
    return q


def write(nm, q):
    """The scene, by tools/make_oxgate_downtown.py's hand, and this piece's own additions."""
    at = SQUARES[nm]
    cost = D.write(nm, dict(q, paint=q["paint"]))
    path = os.path.join(D.OUT, nm + ".tscn")
    text = open(path, encoding="utf-8").read()
    text = text.replace("tools/make_oxgate_downtown.py: do not edit", SCRIPT + ": do not edit")
    text = re.sub(r'(?m)^(\[node name="Church" .*\]\n.*)$', r"\1\nmetadata/stairs = true", text, count=1)      # its floor is 2.3 m up thirteen steps
    holds = [sum(b[0].startswith(p) for b in q["buildings"]) for p in ("Shop", "Home", "Carriage")] + [sum(b[0] in CIVIC for b in q["buildings"])]
    text = re.sub(r"(?m)^metadata/holds = .*$", "metadata/holds = %s" % holds, text, count=1)
    if not RING.get(at, True):
        text = text.replace('"street_mix": false}', '"street_mix": false, "roads": false, "pavement_ring": false%s}' % (', "paint_reach": %d' % reach(at) if reach(at) > LOT else ""), 1)
    text = re.sub(r"(?m)^(metadata/alley = .*)$", lambda m: m.group(1) + "\nmetadata/drives = %s" % json.dumps(q["drives"]), text, count=1)
    if q["marker"]:
        text = text.rstrip("\n") + "\n\n" + "\n".join(['[node name="Outside" type="Node3D" parent="."]', ''] + [l for n, x, z in q["marker"] for l in ('[node name="%s" type="Marker3D" parent="Outside"]' % n, M.put("w", x, z), "")])
    open(path, "w", encoding="utf-8", newline="\n").write(text)
    return cost


def reach(at):
    """How far from its middle the ground draws a square's paint (core/square.gd): to its lot line, or to its edge where it has no
    ring of pavement and lays its own."""
    return LOT if RING.get(at, True) or BREAK == "reach" else 50.0


def near_line(b, line, half=1.05):
    """Does a box touch a pickup's width along a line of places? (Every 0.25 m.)"""
    for (ax, az), (bx, bz) in zip(line, line[1:]):
        n = max(1, int((abs(bx - ax) + abs(bz - az)) * 4))
        if any(b[0] - half < ax + (bx - ax) * i / n < b[2] + half and b[1] - half < az + (bz - az) * i / n < b[3] + half for i in range(n + 1)):
            return True
    return False


def check():
    bad, made = [], []

    def ok(name, good, note):
        print("  %-44s %s  %s" % (name, "pass" if good else "FAIL", note))
        if not good:
            bad.append(name)
    hit = lambda a, b, by=.05: min(a[2], b[2]) - max(a[0], b[0]) > by and min(a[3], b[3]) - max(a[1], b[1]) > by
    region = json.load(open(os.path.join(HERE, "..", "mods", "base", "maps", "region.json"), encoding="utf-8"))
    on_map = sorted((str(c["block"])[5:], tuple(c["at"])) for c in region["cells"] if str(c.get("block", "")).startswith("base:" + OWN) or tuple(c["at"]) in SQUARES.values())
    ours = sorted(SQUARES.items())[1 if BREAK == "cell" else 0:]
    print("the map")
    ok("these squares and the map's are the same", on_map == ours, "%d" % len(ours) if on_map == ours else "%s: run tools/make_region.py" % sorted(set(on_map) ^ set(ours))[:3])
    for nm, at in SQUARES.items():
        q = square(nm)
        print("%s %s" % (nm, at))
        lots_ = {"Shop%d" % a["no"]: (a["x0"], min(s * LOT, s * (LOT - a["deep"])), a["x1"], max(s * LOT, s * (LOT - a["deep"]))) for side, s in (("n", -1), ("s", 1)) if (at, side) in ROWS for a in D.shops(at, side)}
        solid = [(b[0], lots_.get(b[0]) or D.box(b[1], b[2], b[3], b[4])) for b in q["buildings"]]
        bits = [(e[0], D.box(e[1], e[2], e[3], e[4])) for e in q["extras"] if not e[0].startswith("Board")]
        long_ = {"Engine": (1.2, 3.6), "PoliceVan": (1.1, 2.8)}
        parked = [("a car", x, z, f, (1.0, 2.3)) for x, z, f, _ in q["cars"]] + [(p[0], p[2], p[3], p[4], long_.get(p[0], (1.0, 2.4))) for p in q["props"]]
        parked = [(n, (x - (h[0] if f in "ns" else h[1]), z - (h[1] if f in "ns" else h[0]), x + (h[0] if f in "ns" else h[1]), z + (h[1] if f in "ns" else h[0]))) for n, x, z, f, h in parked]
        trunks = [("a tree", (x - .3, z - .3, x + .3, z + .3)) for x, z, _ in q["trees"]]
        posts = [("a lamp", (x - .2, z - .2, x + .2, z + .2)) for x, z, _ in q["lamps"]] + [(t[0][5:], (t[1] - .5, t[2] - .5, t[1] + .5, t[2] + .5)) for t in q["things"]]
        all_ = solid + bits + parked + trunks + posts
        fence = lambda n: n.startswith(("YardWall", "Fence"))
        into = [(a[0], b[0]) for i, a in enumerate(all_) for b in all_[i + 1:] if hit(a[1], b[1]) and not (fence(a[0]) and fence(b[0])) and (a[0], b[0]) != ("Fire", "Engine") and a[0] not in OPEN]
        ok("nothing stands in anything else", not into, "%d things" % len(all_) if not into else "%s" % into[:4])
        x0, z0, x1, z1 = BOUNDS.get(at, (-LOT, -LOT, LOT, LOT))
        over = [n for n, b in solid + bits if not n.startswith("Post") and (b[0] < x0 - .4 or b[2] > x1 + .4 or b[1] < z0 - .4 or b[3] > z1 + .4)]
        ok("all of it inside its lot lines", not over, "%s" % (over[:4] or "%g to %g, %g to %g" % (x0, x1, z0, z1)))
        lines = ([q["alley"]] if q["alley"] else []) + q["drives"]
        shut = sorted({n for n, b in bits + parked + trunks + posts for r in lines if near_line(b, r) and n != "Engine"} | {n for n, b in solid for r in ([q["alley"]] if q["alley"] else []) if near_line(b, r)})
        ok("the alley and every drive are clear", not shut, "%d of them" % len(lines) if not shut else "%s" % shut[:4])
        walks = [p for p in q["paint"] if p[0].startswith(("Path", "Back", "Passage", "Hall"))]
        in_way = sorted({(n, p[0]) for n, b in bits + parked + trunks + posts for p in walks if hit(b, p[1:5])})
        ok("the paths are clear", not in_way, "%d of them" % len(walks) if not in_way else "%s" % in_way[:4])
        near = [(n, w) for n, x, s in q["doors"] for w, b in trunks + posts if b[1] * s > LOT - 6 and b[0] - 1.0 < x < b[2] + 1.0]
        ok("nothing stands before a door", not near, "%d doors" % len(q["doors"]) if not near else "%s" % near[:4])
        ok("at most %d parked" % CARS_MOST, len(parked) <= CARS_MOST, "%d" % len(parked))
        names = [p[0] for p in q["paint"]]
        ok("at most 40 painted rectangles, all named apart", len(names) <= 40 and len(set(names)) == len(names), "%d" % len(names))
        unseen = [p[0] for p in q["paint"] if max(-min(p[1], p[2]), max(p[3], p[4])) > 50.0 or not RING.get(at, True) and max(-min(p[1], p[2]), max(p[3], p[4])) > reach(at)]
        ok("the ground draws all of its paint", not unseen, "to %g m" % reach(at) if not unseen else "%s" % unseen[:4])
        for side in "ns":
            if (at, side) in ROWS:
                r, want = D.shops(at, side), 30.0 if (at, side) == (THIRD, "s") else 78.0
                ok("row %s wall to wall, with its passages" % side, abs(sum(a["x1"] - a["x0"] for a in r) + sum(g for g in ROWS[(at, side)] if not isinstance(g, tuple)) - want) < .51, "%d shops" % len(r))
                twin = [b["name"] for a, b in zip(r, r[1:]) if a["model"] == b["model"]]
                ok("row %s: no two alike side by side" % side, not twin, "%d fronts" % len({a["model"] for a in r}) if not twin else "%s" % twin)
        if at == COUNTY:
            spaces = sum({"kit_bay_rows": 24, "kit_bay_row_single_12": 12}[b[0]] for b in q["bays"])
            ok("the county lot is the drawing's", spaces == 96, "92 spaces, the 4 under the blue among them left out" if spaces == 96 else "%d" % spaces)
        if at == LOTS:
            halves = [p for p in q["paint"] if p[0] in ("Lot", "Lot2")]
            spaces = sum({"kit_bay_rows": 24, "kit_bay_row_single_12": 12}[b[0]] for b in q["bays"]) - 8
            ok("the city's lot is the drawing's two halves", spaces == 184 and len(halves) == 2 and min(p[2] for p in halves) == -LOT and max(p[4] for p in halves) == LOT, "%d spaces, the 4 under the blue among them left out" % spaces)
        gone = sorted({b[1] for b in q["buildings"]} | {e[1] for e in q["extras"]} | {b[0] for b in q["bays"]} | {s[0] for s in q["signs"]})
        gone = [g for g in gone if not P.has(g)]
        ok("every model is made", not gone, "%s" % (gone or "yes"))
        if not gone:
            made.append((nm, q))
    print("all of them")
    plan = M.plan()
    taken = [f["name"] for f in plan[1]] + [f["name"] for f in plan[0].back_rows()[0]] + [r[1] for v in WEST.ROWS.values() for r in v if isinstance(r, tuple) and r[1]]
    taken += [r[1] for v in HAND_ROWS for r in v if isinstance(r, tuple) and r[1]]
    mine = [r[1] for v in ROWS.values() for r in v if isinstance(r, tuple)] + (["Pawlak Butcher"] if BREAK == "name" else [])
    again = sorted(n for n in mine if n in taken or mine.count(n) > 1)
    ok("no shop's name used twice, or elsewhere", not again, "%d names" % len(mine) if not again else "%s" % again)
    if not bad and not BREAK:
        cost = [write(nm, q) for nm, q in made]
        b = [b for _, q in made for b in q["buildings"]]
        print("%d squares, %d buildings (%d shops), %d homes; %d triangles in %d surfaces as first made, %d in %d painted" % (
            len(made), len(b), sum(x[0].startswith("Shop") for x in b), sum(x[5].get("homes", 0) for x in b), *(sum(c[i][k] for c in cost) for i in (0, 1) for k in (0, 1))))
        for n, why in P.LEFT.items():
            print("  not painted: %s, %s" % (n, why))
    print(NAME + ": %s" % ("PASS (%d squares)" % len(SQUARES) if not bad else "FAIL (%s)" % "; ".join(sorted(set(bad)))))
    return not bad


if __name__ == "__main__":
    raise SystemExit(0 if check() else 1)
