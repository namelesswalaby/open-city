"""Oxgate's university, north half: the quad, the library, the science hall, two dormitories and a block of student rentals.

What stands where is the signed drawing's (tools/plan_oxgate_university.py, detail drawing 5); the check holds the squares to it.
What the drawing leaves open is here, a table a square: paths, trees, benches, bicycle racks, trash, who lives in the rentals.

    python tools/make_oxgate_quad.py            writes the squares and their checks: OXGATE_QUAD: PASS or FAIL
    --break=lot | overlap | lane | walk | air | mouth | bollard | twin | dark | cell | street      made faults: each must FAIL, and nothing is written

tools/make_region.py puts the squares and their streets on the map: run it first, then this. A square is 100 m, its own metres run x
east and z south from its middle; its lots end 39 m out and its kerbs are 43 m out. No car crosses the campus: its five squares say
"roads": false, their streets are ROADS below, and their sidewalks are painted. The walks are on the squares' sides, so each square
paints its half. The half of Elm walk south of z 7750 is Old Main's (tools/make_oxgate_campus.py), the half north of it is here.
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import make_oxgate_main as M                                # noqa: E402  (its colours, its cars, a node's place)
import oxgate_painted                                       # noqa: E402  (the painted buildings: every scene goes through it)
import plan_oxgate_university as U                          # noqa: E402

OUT = os.path.join(HERE, "..", "mods", "base", "blocks")
REGION = os.path.join(HERE, "..", "mods", "base", "maps", "region.json")
BREAK = next((a.split("=", 1)[1] for a in sys.argv[1:] if a.startswith("--break=")), "")
LOT, KERB, SIDE, WALK_IN = 39.0, 43.0, 50.0, 46.9            # ...and where a walk's edge is: 3.1 m inside the square's side
MID = 49.25                                                 # where people walk on a walk: between two of its bollards
CARS_MOST, PAINT_MOST = 6, 40
DORMITORY = "kit_dormitory"                                 # (which of its paintings each wears: tools/oxgate_painted.py)
BOLLARD = "oxgate_campus_bollard_painted"                   # three across each walk's mouth, 1.5 m apart: a walker and a bicycle pass, a car does not

SQUARES = {"oxgate_quad_%d_77" % -i: (i, 77) for i in range(-72, -66)}
LAWN_W, LAWN_E, LIBRARY, SCIENCE, DORMS, RENTALS = [(i, 77) for i in range(-72, -66)]
ROADS = [[[-72, 78], [-72, 77], [-66, 77]]]                 # Sixth Street up to Station Street, and that to Eleventh; the rentals' square brings Tenth, Eleventh and Elm
KERBSTONE = "Color(0.675, 0.675, 0.65, 1)"
WORN, STRIPE, BALD = ("#8a7f58", .03), ("#cccccc", .05), ("#83794f", .025)      # what is laid on the ground: its colour, metres over the land

# ---- the student rentals, let by the room ----
# A row, west to east: (house, metres off its lot's middle, its lawn's depth, where its parking is off the alley: -1 west, 1 east,
# 0 none, a car there?, what else is about). The kinds are the drawing's, by their outlines.
B, F, Q = "kit_bungalow", "kit_farmhouse", "kit_foursquare"
HOUSE = {B: (7.0, 7.5, 7.7, 1.7, 1.9), F: (6.9, 7.1, 10.6, 0.0, 2.6), Q: (8.5, 7.0, 10.1, 1.95, -2.2)}      # to its front, to its back, how high, its front door and its back door off its middle
RENT = {"n": [(B, -0.3, 5.6, 1, True, "couch mail"), (F, 0.4, 6.7, 0, False, "bikes"), (F, -0.2, 5.8, -1, True, "mail"), (Q, 0.5, 6.4, 1, False, "bikes couch"), (Q, -0.4, 5.5, 0, False, "yard_a"), (B, 0.2, 6.9, -1, True, "mail")],
        "s": [(B, 0.4, 6.5, 0, False, "yard_c"), (Q, -0.5, 5.7, 1, True, "mail bikes"), (Q, 0.2, 6.8, -1, False, "couch"), (F, -0.3, 6.1, 0, False, "bikes sale"), (F, 0.5, 5.6, 1, True, "mail"), (B, -0.1, 6.6, 0, False, "yard_b")]}
WHO = ["five juniors and one bathroom", "the marching band's low brass", "four nurses in training, two on nights", "six roommates, one of them paying", "a chess club that sleeps there", "a widow and her two lodgers",
       "a professor's young family", "three brothers, all of them engineers", "the campus radio's night shift", "grad students in their seventh year", "half of the rowing eight", "a retired janitor, forty years at the science hall"]
MOUTHS = (-3.8, 3.8)                                        # the alley's two mouths step aside: a street lamp stands at the middle of each side
COUCH = {B: (-2.4, 4.3, 1.05), Q: (-2.6, 5.6, 1.1)}         # on the porch, clear of the steps
HOMES = 6                                                   # rooms let in a rental


def cells():
    """The map's cells for these squares (tools/make_region.py)."""
    return [{"at": list(at), "block": "base:" + nm} for nm, at in sorted(SQUARES.items())]


def roads():
    """The campus's own streets (region.json "roads")."""
    return ROADS


def new():
    return {"paint": [], "laid": [], "buildings": [], "extras": [], "things": [], "lamps": [], "cars": [], "props": [], "trees": [], "loop": [], "foot": [], "drives": [], "lanes": []}


def lay_in(q):
    return lambda n, x0, z0, x1, z1, c=M.WALK: q["paint"].append((n, round(min(x0, x1), 2), round(min(z0, z1), 2), round(max(x0, x1), 2), round(max(z0, z1), 2), c))


def campus(at):
    """What each campus square starts with: its sidewalks, its halves of the walks and their bollards."""
    q = new()
    lay = lay_in(q)
    west, east = at[0] == -72, at[0] == -68                 # Sixth Street's side, Tenth Street's
    for n, on, r in (("North", True, (-SIDE, -KERB, SIDE, -LOT)), ("West", west, (-KERB, -KERB, -LOT, SIDE)), ("East", east, (LOT, -KERB, KERB, SIDE))):
        if on:
            lay("Sidewalk" + n, *r)
    for n, on, r in (("North", True, (-SIDE if not west else -KERB, -KERB, SIDE if not east else KERB, -KERB + .3)), ("West", west, (-KERB, -KERB, -KERB + .3, SIDE)), ("East", east, (KERB - .3, -KERB, KERB, SIDE))):
        if on:
            lay("Kerb" + n, *r, KERBSTONE)
    lay("ElmWalk", -LOT if west else -SIDE, WALK_IN, LOT if east else SIDE, SIDE)
    posts_ = []
    for n, on, s in (("West", at[0] >= -70, -1), ("East", -71 <= at[0] <= -69, 1)):
        if on:
            lay("Walk" + n, s * WALK_IN, -LOT, s * SIDE, SIDE)
            posts_ += [(48.5, -37.6), (50.0, -37.6)] if s > 0 else [(-48.5, -37.6)]
    for on, x in ((west, -37.8), (east, 38.4)):             # Elm walk's two ends, all three posts (Old Main's half of the walk has none)
        posts_ += [(x, 48.5), (x, 50.0), (x, 51.5)] if on else []
    if BREAK == "bollard" and at == LIBRARY:
        posts_.pop()
    q["extras"] += [("Bollard%d" % (k + 1), BOLLARD, x, z, "s") for k, (x, z) in enumerate(posts_)]
    return q


def strip(line, wide):
    """A path of any shape as triangles, a piece at most 2 m long (the ground's own grid)."""
    fine = [line[0]]
    for a, b in zip(line, line[1:]):
        n = max(1, math.ceil(math.dist(a, b) / 2.0))
        fine += [(a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n) for k in range(1, n + 1)]
    side = []
    for k, p in enumerate(fine):
        a, b = fine[max(k - 1, 0)], fine[min(k + 1, len(fine) - 1)]
        d, w = math.dist(a, b), wide / 2 * (1.0 + .18 * math.sin(k * 1.7) + .1 * math.sin(k * .6))
        side.append(((a[1] - b[1]) / d * w, (b[0] - a[0]) / d * w))
    out = []
    for (a, s), (b, t) in zip(zip(fine, side), zip(fine[1:], side[1:])):
        q = [(a[0] + s[0], a[1] + s[1]), (b[0] + t[0], b[1] + t[1]), (b[0] - t[0], b[1] - t[1]), (a[0] - s[0], a[1] - s[1])]
        out += up((q[0], q[1], q[2])) + up((q[0], q[2], q[3]))
    return out


def up(t):
    """Three corners, wound to face the sky."""
    a, b, c = t
    return [a, b, c] if (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1]) > 0 else [a, c, b]


def curve(line, times=2):
    """A line with its corners rounded off, its ends kept."""
    for _ in range(times):
        out = [line[0]]
        for a, b in zip(line, line[1:]):
            out += [(a[0] * .75 + b[0] * .25, a[1] * .75 + b[1] * .25), (a[0] * .25 + b[0] * .75, a[1] * .25 + b[1] * .75)]
        line = out + [line[-1]]
    return line


def bald(x, z, r, turn):
    """Grass worn off where a game is played: a lopsided patch."""
    rim = [(x + r * (1 + .22 * math.sin(k * 2.1 + turn)) * math.cos(k * math.tau / 11), z + r * .7 * (1 + .18 * math.cos(k * 1.3 + turn)) * math.sin(k * math.tau / 11)) for k in range(11)]
    return [p for a, b in zip(rim, rim[1:] + rim[:1]) for p in up(((x, z), a, b))]


def crossing(q, x0, x1, zs):
    """Zebra stripes over a street that runs north and south (the game stripes only a street with a ring of pavement on both sides)."""
    for z in zs:
        x = math.ceil(x0 / 1.4) * 1.4
        while x + .7 <= x1:
            for t in ([(x, z - 1.3), (x + .7, z - 1.3), (x + .7, z + 1.3)], [(x, z - 1.3), (x + .7, z + 1.3), (x, z + 1.3)]):
                q["laid"].append(("stripe", up(t)))
            x += 1.4


def bench(x, z, turn):
    return ["base:bench", x, z, turn]


def bin_(x, z, turn=0):
    return ["base:bin", x, z, turn]


def rack(x, z, turn):
    return ["base:bike_rack_painted", x, z, turn]


def lawn_west():
    """The lawn's west half: the old trees, and the path everybody cuts from the station's footbridge to Old Main."""
    q = campus(LAWN_W)
    cut = curve([(-39.0, -39.0), (-24.0, -26.5), (0.0, -5.5), (22.0, 17.0), (46.0, 47.4)])
    if BREAK == "air":
        cut = cut[:-6]
    q["laid"].append(("worn", strip(cut, 1.3)))
    q["foot"] += [["the cut to Old Main", cut], ["Station Street", [(-41, -41), (50, -41)]], ["Sixth Street", [(-41, -41), (-41, 50)]], ["Elm walk", [(-39, MID), (50, MID)]]]
    q["loop"] = [(-41, -41)] + cut[1:-1:3] + [(45.6, MID), (-40.8, MID)]
    q["things"] = [bench(-8.0, 45.8, 180), bench(4.6, 45.6, 180), bench(-36.6, 9.5, 90), bench(27.4, 15.2, 128), bench(16.0, -37.4, 0), bin_(-36.9, 12.2, 90), bin_(24.6, 45.9, 180)]
    q["lamps"] = [(-20.5, -38.3, 180), (9.0, -38.3, 180), (37.0, -38.3, 180), (-38.3, -13.0, -90), (-38.3, 18.5, -90), (-24.0, 46.2, 0), (13.5, 46.2, 0)]
    q["trees"] = [(-33.0, -20.5, 14.5), (-35.0, -3.6, 12.0), (-33.8, 25.0, 15.5), (-34.6, 40.8, 11.0), (-21.0, 33.2, 16.0), (-14.6, 17.0, 13.0), (-3.4, 38.6, 14.0), (13.0, 36.4, 15.0), (29.6, 41.8, 10.5), (-10.2, -34.4, 12.5), (4.8, -32.6, 15.0),
                  (24.6, -35.2, 13.0), (43.4, -33.4, 14.0), (41.0, 27.8, 12.0)]
    return q


def lawn_east():
    """The lawn's east half: the open end, where there is room to throw something."""
    q = campus(LAWN_E)
    cut = curve([(46.9, 3.4), (36.0, 12.0), (24.0, 27.0), (8.0, 47.4)])
    q["laid"] += [("worn", strip(cut, 1.0)), ("bald", bald(-31.0, -14.5, 3.4, .4)), ("bald", bald(19.5, -10.0, 2.7, 2.2))]
    out = [(-48, -41), (MID, -41), (MID, 1.5)] + cut[1:-1:3] + [(8.4, MID), (-48, MID)]
    q["loop"] = out + out[-2:0:-1]                          # (there, and back the same way: no path on the west side)
    q["foot"] += [["the cut to the library", cut], ["Station Street", [(-50, -41), (50, -41)]], ["Elm walk", [(-50, MID), (50, MID)]], ["Seventh walk", [(MID, -41), (MID, 50)]]]
    q["things"] = [bench(45.7, -17.0, -90), bench(45.7, -5.2, -90), bench(45.6, 24.5, -90), bench(-24.0, 45.8, 180), bench(29.0, 45.7, 180), bench(-13.5, -37.2, 0), bin_(45.9, -11.2, -90), bin_(-20.4, 45.9, 180)]
    q["lamps"] = [(-29.0, -38.3, 180), (2.5, -38.3, 180), (31.0, -38.3, 180), (46.2, -26.0, 90), (46.2, 14.8, 90), (-38.0, 46.2, 0), (17.5, 46.2, 0)]
    q["trees"] = [(-40.6, -34.2, 15.0), (-20.4, -34.8, 12.0), (12.0, -34.6, 14.0), (38.4, -33.0, 16.0), (40.4, -20.6, 11.5), (42.0, 33.6, 14.5), (33.6, 40.2, 12.0), (-3.2, 40.4, 15.5), (-16.8, 41.6, 10.0), (-32.0, 38.8, 14.0), (-42.6, 24.4, 12.5), (13.0, 25.6, 13.0)]
    q["props"] = [("Ball", "base:ball", 11.0, -6.4, "s", 0.5)]
    return q


def hall(at):
    """The library or the science hall in the middle of its square, a path to each of its doors."""
    lib = at == LIBRARY
    q = campus(at)
    lay = lay_in(q)
    name, g, high = ("Library", "oxgate_campus_library", 19.4) if lib else ("Science", "oxgate_science_hall", 19.3)
    q["buildings"].append((name, g, 0.0, 3.0 if BREAK != "walk" else 9.0, "s", {"pad": name.lower(), "height": high, "walk_in": True, "about": "The university library" if lib else "The science hall"}))
    doors = [("north", (0, -40), (0, -30)), ("south", (0, MID), (0, 36)), ("west", (-MID, 3), (-31, 3))] + [("east", (MID, 3), (31, 3))] * (not lib)
    q["foot"] += [["%s, %s door" % (name.lower(), d), [a, b]] for d, a, b in doors]
    lay("PathNorth", -1.8, -LOT, 1.8, -36.0)
    lay("PathSouth", -3.2 if lib else -2.4, 42.0, 3.2 if lib else 2.4, WALK_IN)
    lay("PathWest", -WALK_IN, 1.4, -36.0, 4.6)
    if not lib:
        lay("PathEast", 36.0, 1.6, WALK_IN, 4.4)
    q["loop"] = [(-MID, -41), (MID, -41), (MID, MID), (-MID, MID)]
    q["foot"] += [["Station Street", [(-50, -41), (50, -41)]], ["Elm walk", [(-50, MID), (50, MID)]], ["the walk east", [(MID, -41), (MID, 50)]], ["the walk west", [(-MID, -41), (-MID, 50)]]]
    if lib:                                                 # the two halls' trash: a truck backs in off Station Street
        lay("DrivePen", 39.2, -KERB, 44.0, -31.9, M.ASPHALT)
        lay("PadPen", 39.0, -31.9, 44.2, -23.7, M.ASPHALT)
        lay("PathPen", 44.0, -34.2, WALK_IN, -32.4)
        q["buildings"].append(("Pen", "kit_dumpster_pen", 41.6, -27.0, "n", {"pad": False, "height": 2.2, "about": "The halls' trash"}))
        q["drives"].append([[41.6, -47.0], [41.6, -35.0]])
        q["lanes"] += ["DrivePen"]
        q["things"] = [rack(-41.4, -4.4, 90), rack(-41.6, -9.2, 90), rack(-41.2, 10.6, 90), bench(-6.8, 44.9, 0), bench(8.2, 45.1, 0), bench(-45.4, 17.4, -90), bin_(5.0, 45.2), bin_(-38.0, 6.2, -90)]
        q["lamps"] = [(-27.0, -38.3, 180), (6.0, -38.3, 180), (29.5, -38.3, 180), (-46.2, -22.0, -90), (-46.2, 7.6, -90), (46.2, -10.5, 90), (46.2, 24.0, 90), (-19.0, 46.2, 0), (21.5, 46.2, 0)]
        q["trees"] = [(-42.0, -31.0, 10.5), (-41.4, -16.4, 9.0), (-42.4, 24.0, 11.0), (-41.8, 37.4, 9.5), (42.4, -13.4, 9.0), (41.8, 5.6, 10.0), (42.6, 16.8, 8.5), (42.0, 36.8, 11.0)]
    else:
        q["things"] = [rack(-41.4, -2.6, 90), rack(41.6, 10.2, 90), rack(41.2, 15.0, 90), bench(-8.8, 45.0, 0), bench(41.0, -4.4, 90), bench(-44.9, -13.2, -90), bin_(-5.6, 45.2), bin_(38.2, 6.2, 90)]
        q["lamps"] = [(-33.0, -38.3, 180), (-6.0, -38.3, 180), (24.0, -38.3, 180), (-46.2, -17.5, -90), (-46.2, 20.0, -90), (46.2, -24.5, 90), (46.2, 7.2, 90), (-24.5, 46.2, 0), (12.0, 46.2, 0), (35.5, 46.2, 0)]
        q["trees"] = [(-42.2, -26.6, 9.5), (-41.6, 9.8, 8.5), (-42.6, 30.6, 11.0), (41.6, -33.0, 10.0), (42.2, -16.2, 11.0), (42.4, 25.2, 9.0), (41.8, 39.4, 10.5)]
    return q


def dorms():
    """Two dormitories back to back, and the court between them that both of their back doors open on."""
    q = campus(DORMS)
    lay = lay_in(q)
    for n, z, f, who in (("North", -21.0, "n", "about 200 beds, quiet hours posted"), ("South", 27.0, "s", "about 200 beds, quiet hours ignored")):
        if BREAK == "lot" and n == "South":
            continue
        s = -1 if f == "n" else 1
        q["buildings"].append(("Dorm" + n, DORMITORY, 0.0, z, f, {"pad": "dorm" + n.lower(), "height": 16.7, "walk_in": True, "about": who}))
        lay("PathWest" + n, -WALK_IN, z - 1.2, -35.8, z + 1.2)
        lay("PathEast" + n, 35.8, z - 1.2, LOT, z + 1.2)
        lay("PathFront" + n, -1.8, z + s * 12.2, 1.8, s * LOT if s < 0 else WALK_IN)
        lay("PathBack" + n, -1.2, z - s * 9.8, 1.2, .8)
        q["foot"] += [["dorm %s, front" % n.lower(), [(0, -40.5 if s < 0 else MID), (0, z + s * 7.0)]], ["dorm %s, back" % n.lower(), [(0, .8), (0, z - s * 5.5)]],
                      ["dorm %s, west" % n.lower(), [(-MID, z), (-31.0, z)]], ["dorm %s, east" % n.lower(), [(41.0, z), (31.0, z)]]]
    lay("PathCourt", -WALK_IN, -.4, LOT, 2.0)
    lay("DrivePen", 28.4, 3.2, KERB, 8.6, M.ASPHALT)
    lay("PadPen", 20.2, 3.2, 28.4, 8.6, M.ASPHALT)
    q["buildings"].append(("Pen", "kit_dumpster_pen", 23.5, 5.9, "e", {"pad": False, "height": 2.2, "about": "The dormitories' trash"}))
    q["drives"].append([[47.0, 5.9], [32.0, 5.9]])
    q["lanes"] += ["DrivePen"]
    q["foot"] += [["the court", [(-MID, .8), (41.0, .8)]], ["Station Street", [(-50, -41), (41, -41)]], ["Tenth Street", [(41, -41), (41, 50)]], ["Elm walk", [(-50, MID), (41, MID)]], ["the walk west", [(-MID, -41), (-MID, 50)]]]
    q["loop"] = [(-MID, -41), (41, -41), (41, MID), (-MID, MID)]
    for n, x, z, f in (("Table1", -13.6, 6.4, "s"), ("Table2", -19.8, 8.2, "e"), ("Table3", 11.8, 6.6, "e")):
        q["extras"].append((n, "oxgate_picnic_table", x, z, f))
    q["things"] = [rack(-5.4, -4.6, 0), rack(-10.2, -4.8, 0), rack(6.4, -4.4, 0), rack(5.2, 10.4, 0), rack(-5.6, 10.6, 0), rack(-41.6, 33.0, 90), bench(-25.4, -2.6, 0), bench(-31.6, 4.0, 180), bench(-5.2, 45.2, 0), bin_(-16.4, 3.4), bin_(2.9, 43.6), bin_(18.8, 4.4, 90)]
    q["lamps"] = [(-30.0, -38.3, 180), (-4.6, -38.3, 180), (26.5, -38.3, 180), (38.3, -4.0, 90), (38.3, 12.6, 90), (-46.2, -10.0, -90), (-46.2, 14.0, -90), (-22.6, 3.6, 0), (14.8, -2.0, 180), (-28.0, 46.2, 0), (18.0, 46.2, 0)]
    q["trees"] = [(-42.6, -33.4, 10.0), (-42.0, -7.2, 9.0), (-42.4, 8.8, 10.5), (-42.2, 39.6, 9.0), (-34.0, 7.4, 8.0), (-28.2, 8.6, 9.0), (15.2, 9.6, 8.0), (29.8, -3.4, 8.5), (-17.6, -3.6, 8.0)]
    crossing(q, KERB + .3, SIDE, (-41.0, 41.0))
    return q


def rentals():
    """A block of houses let to students by the room, six on Station Street and six on Elm, an alley between their yards."""
    q = new()
    lay = lay_in(q)
    west, east = MOUTHS if BREAK != "mouth" else (0.0, 3.8)
    lay("Alley", -36, -3.1, 36, 3.1, M.ASPHALT)
    for n, s, m in (("West", -1, west), ("East", 1, east)):
        lay("Mouth" + n, s * 36, m - 3, s * KERB, m + 3, M.ASPHALT)
        lay("Turn" + n, s * 33, min(-3.1, m - 3), s * 38, max(3.1, m + 3), M.ASPHALT)
    q["lanes"] += ["Alley", "MouthWest", "MouthEast", "TurnWest", "TurnEast"]
    q["drives"].append([[-45.0, west], [-37.0, west], [-31.0, 0.0], [31.0, 0.0], [37.0, east], [45.0, east]])
    no = 0
    for side, s in (("n", -1), ("s", 1)):
        for k, (g, dx, lawn, park, car, extra) in enumerate(RENT[side]):
            no += 1
            lot, extra = -32.5 + 13.0 * k, extra.split()
            front, behind, high, step, back = HOUSE[g]
            x, z = lot + dx + (5.0 if BREAK == "overlap" and no == 4 else 0.0), s * (LOT - lawn - front)
            if BREAK == "lane" and no == 9:
                z = s * 9.0
            step, back = x + s * step, x + s * back         # (turned about: a front that looks north has its door on the other hand)
            q["buildings"].append(("Home%d" % no, g, x, z, side, {"pad": "flats", "height": high, "walk_in": True, "front": front, "about": WHO[no - 1], "homes": HOMES}))
            lay("Path%d" % no, step - .6, s * (LOT - lawn - .3), step + .6, s * LOT)
            q["foot"] += [["house %d, front" % no, [(step, s * 41.0), (step, z + s * (front - 5.0))]]]
            away = -1 if back > lot else 1                  # the half of the yard its back path is not in
            beside = back - away * 1.1 if "yard" in " ".join(extra) else back      # (its back path goes round what is in the yard)
            wall = s * (LOT - lawn - front - behind + .3)
            lay("Back%d" % no, beside - .45, s * 3.1, beside + .45, wall)
            if beside != back:
                lay("Jog%d" % no, beside, s * 16.5, back + .45 * away, wall)
            q["foot"].append(["house %d, back" % no, [(beside, s * 2.0), (beside, s * 17.0), (back, s * 17.0), (back, z - s * (behind - 2.0))]])
            if park:
                px = lot + park * 4.4 if abs(lot + park * 4.4 - back) > 2.1 else lot + away * 4.4
                lay("Pad%d" % no, px - 1.5, s * 3.1, px + 1.5, s * 9.0, M.ASPHALT)
                q["lanes"].append("Pad%d" % no)
                if not car:
                    q["drives"].append([[px, 0.0], [px, s * 6.0]])
                else:
                    q["cars"].append((px, s * 6.1, side if no % 3 else ("s" if side == "n" else "n"), (no * 5) % 6))
            if no == 4:
                q["cars"].append((lot - 4.5, s * 35.3, "e", 3))      # one on the front lawn: there is always one
            for e in extra:
                if e.startswith("yard"):
                    q["extras"].append(("Yard%d" % no, "kit_back" + e, lot + away * 1.9, s * 13.0, "s" if side == "n" else "n"))
                elif e == "bikes":
                    q["things"].append(rack(lot + away * 3.0, s * 14.6, 0))
                elif e == "mail":
                    q["extras"].append(("Mail%d" % no, "kit_mailbox_cluster", step + 1.9 * (1 if lot > step - .5 else -1), s * (LOT - .7), side))
                elif e == "couch":
                    cx, cz, y = COUCH[g]
                    q["props"].append(("Couch%d" % no, "base:sofa", x + s * cx, z + s * cz, side, y))
                elif e == "sale":
                    q["extras"].append(("Sale%d" % no, "kit_yard_sale", lot - 4.0, s * 36.6, side))
            if no in (1, 3, 6, 8, 11):
                q["props"].append(("Can%d" % no, "base:trash_can", back + 1.1 * (1 if lot > back else -1), s * (4.0 if no != 1 else 7.8), side, 0.5))
    q["trees"] = [(-26.1, -34.8, 8.5), (-1.6, -35.4, 10.0), (25.6, -34.2, 7.5), (-25.8, 34.6, 9.5), (13.2, 35.6, 8.0), (26.4, 34.0, 10.5), (-37.8, 16.4, 9.0), (37.6, -16.8, 8.0), (-13.0, -12.4, 7.5), (12.8, 14.2, 8.5)]
    for w in "n-18.5 n6.2 n31.6 s-12.8 s8.4 s33.2".split():
        q["trees"].append((float(w[1:]), 42.3 * (-1 if w[0] == "n" else 1), 6.0 + len(q["trees"]) % 4 * .4))
    q["things"].append(["base:hydrant", -36.4, -42.4, 0])
    q["foot"] += [["Station Street", [(-41, -41), (41, -41)]], ["Eleventh Street", [(41, -41), (41, 41)]], ["Elm Street", [(41, 41), (-41, 41)]], ["Tenth Street", [(-41, 41), (-41, -41)]]]
    crossing(q, -SIDE, -KERB - .3, (-41.0, 41.0))
    return q


def square(nm):
    at = SQUARES[nm]
    return {LAWN_W: lawn_west, LAWN_E: lawn_east, LIBRARY: lambda: hall(at), SCIENCE: lambda: hall(at), DORMS: dorms, RENTALS: rentals}[at]()


TITLES = {LAWN_W: "The quad, Oxgate University", LAWN_E: "The quad, Oxgate University", LIBRARY: "The university library, Oxgate", SCIENCE: "The science hall, Oxgate University", DORMS: "The dormitories, Oxgate University", RENTALS: "Station Street, Oxgate, Tenth to Eleventh"}


def write(nm, q):
    at = SQUARES[nm]
    num = lambda v: ("%.3f" % v).rstrip("0").rstrip(".") if isinstance(v, float) else str(v)
    say = lambda v: str(v).lower() if isinstance(v, bool) else '"%s"' % v if isinstance(v, str) else num(v)
    trees = [dict(M.TREES, kind="tree", count=1, models=["models/tree_poplar.glb" if k % 6 == 4 else "models/tree_oak.glb"], leaves=[M.TREES["leaves"][(k * 2 + at[0]) % 3]], height=[h, h + .4], area=[round(x - .1, 2), round(z - .1, 2), round(x + .1, 2), round(z + .1, 2)], gap=.5,
                  seed=7700 + 40 * list(SQUARES).index(nm) + k, clear=[], anywhere=True) for k, (x, z, h) in enumerate(q["trees"])]
    more = {"paint_reach": 50, "scatter": trees, "street_things": [[t[0], round(t[1], 2), round(t[2], 2), t[3] % 360] for t in q["things"]], "street_mix": False}
    if at != RENTALS:
        more = dict({"roads": False, "pavement_ring": False}, **more)
    glbs = sorted({b[1] for b in q["buildings"]} | {e[1] for e in q["extras"]})
    used = ["block", "paint"] + ["spawn"] * bool(q["cars"] or q["props"]) + ["lamp"] * bool(q["lamps"])
    o = ['[gd_scene format=3]', ''] + ['[ext_resource type="Script" path="res://core/blocks/%s.gd" id="%s"]' % (s, s) for s in used]
    o += ['[ext_resource type="Script" path="res://mods/base/ways/laid_ground.gd" id="laid"]'] * bool(q["laid"])
    o += ['[ext_resource type="PackedScene" path="res://mods/base/models/%s.glb" id="%s"]' % (g, g) for g in glbs]
    if q["loop"]:
        o += ['', '[sub_resource type="Curve3D" id="pavement"]', '_data = {\n"points": PackedVector3Array(%s),\n"tilts": PackedFloat32Array(%s)\n}' % (", ".join("0, 0, 0, 0, 0, 0, %s, 0, %s" % (round(x, 2), round(z, 2)) for x, z in q["loop"]), ", ".join(["0"] * len(q["loop"]))), "point_count = %d" % len(q["loop"])]
    line = lambda l: [[round(float(x), 2), round(float(z), 2)] for x, z in l]
    o += ['', '[node name="%s" type="Node3D"]' % nm, 'script = ExtResource("block")', 'title = "%s"' % TITLES[at], 'ground_color = %s' % M.GRASS, 'more = ' + json.dumps(more),
          'metadata/_about = "A square of Oxgate\'s university (tools/plan_oxgate_university.py). Written by tools/make_oxgate_quad.py: do not edit by hand."',
          'metadata/holds = %d' % len(q["buildings"]), 'metadata/foot = %s' % json.dumps([[n, line(l)] for n, l in q["foot"]]), 'metadata/drives = %s' % json.dumps([line(l) for l in q["drives"]]), '', '[node name="Paint" type="Node3D" parent="."]', '']
    for n, x0, z0, x1, z1, c in q["paint"]:
        o += ['[node name="%s" type="Node3D" parent="Paint"]' % n, M.put("s", (x0 + x1) / 2, (z0 + z1) / 2), 'script = ExtResource("paint")', 'size = Vector2(%s, %s)' % (round(x1 - x0, 2), round(z1 - z0, 2)), 'color = %s' % c, '']
    if q["laid"]:
        flat = [(c, lift, [p for m, t in q["laid"] if m == n for p in t]) for n, (c, lift) in (("bald", BALD), ("worn", WORN), ("stripe", STRIPE))]
        o += ['[node name="Laid" type="Node3D" parent="."]', 'script = ExtResource("laid")', "laid = [" + ", ".join('{\n"color": "%s",\n"lift": %s,\n"at": PackedVector2Array(%s)\n}' % (c, lift, ", ".join("%s, %s" % (round(x, 2), round(z, 2)) for x, z in t)) for c, lift, t in flat if t) + "]", ""]
    o += ['[node name="Buildings" type="Node3D" parent="."]', ''] if q["buildings"] or q["extras"] else []
    for n, g, x, z, f, meta in q["buildings"]:
        o += ['[node name="%s" parent="Buildings" instance=ExtResource("%s")]' % (n, g), M.put(f, x, z)] + ['metadata/%s = %s' % (k, say(v)) for k, v in meta.items()] + ['']
    for n, g, x, z, f in q["extras"]:
        o += ['[node name="%s" parent="Buildings" instance=ExtResource("%s")]' % (n, g), M.put(f, x, z), 'metadata/pad = false', '']
    o += ['[node name="Lamps" type="Node3D" parent="."]', ''] if q["lamps"] else []
    for k, (x, z, turn) in enumerate(q["lamps"]):
        o += ['[node name="Lamp%d" type="Node3D" parent="Lamps"]' % (k + 1), M.put({0: "s", 180: "n", 90: "e", -90: "w"}[turn], x, z), 'script = ExtResource("lamp")', '']
    o += ['[node name="Vehicles" type="Node3D" parent="."]', ''] if q["cars"] or q["props"] else []
    for k, (x, z, f, c) in enumerate(q["cars"]):
        o += ['[node name="Car%d" type="Node3D" parent="Vehicles"]' % (k + 1), M.put(f, x, z, 0.3), 'script = ExtResource("spawn")', 'thing = "%s"' % M.CARS[c % 3], 'use_color = true', 'color = %s' % M.COLOURS[c % 6], '']
    for n, thing, x, z, f, y in q["props"]:
        o += ['[node name="%s" type="Node3D" parent="Vehicles"]' % n, M.put(f, x, z, y), 'script = ExtResource("spawn")', 'thing = "%s"' % thing, '']
    if q["loop"]:
        o += ['[node name="Pavement" type="Path3D" parent="."]', 'curve = SubResource("pavement")', '']
    plain = "\n".join(o)
    text = oxgate_painted.dress(nm, plain)
    open(os.path.join(OUT, nm + ".tscn"), "w", encoding="utf-8", newline="\n").write(text)
    return [oxgate_painted.cost(b[1] for b in oxgate_painted.buildings(t)) for t in (plain, text)]


# ---- the checks ----------------------------------------------------------------------------------------------------------------------
def box(g, x, z, f):
    """A model's outline on the ground where it stands: (x0, z0, x1, z1)."""
    lo, hi = oxgate_painted.model(g)["box"]
    a, b = {"s": ((lo[0], hi[0]), (lo[2], hi[2])), "n": ((-hi[0], -lo[0]), (-hi[2], -lo[2])), "e": ((lo[2], hi[2]), (-hi[0], -lo[0])), "w": ((-hi[2], -lo[2]), (lo[0], hi[0]))}[f]
    return x + a[0], z + b[0], x + a[1], z + b[1]


def to_line(p, line):
    out = 1e9
    for a, b in zip(line, line[1:]):
        dx, dz = b[0] - a[0], b[1] - a[1]
        t = min(1.0, max(0.0, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dz) / (dx * dx + dz * dz or 1)))
        out = min(out, math.dist(p, (a[0] + dx * t, a[1] + dz * t)))
    return out


def posts(region):
    """What the game itself stands along a street that a drive or an alley must not come out at: a lamp at the corners and the middle of each side of a square with a
    ring of pavement (core/square.gd, lamp_spots), and a marker post each side of a country road at every place of its line and every 50 m between."""
    out = [("a street lamp", at[0] * 100 + x * 42.6, at[1] * 100 + z * 42.6) for at in (RENTALS,) for x in (-1, 0, 1) for z in (-1, 0, 1) if (x, z) != (0, 0)]
    for w in region["ways"]:
        if w["kind"] != "country":
            continue
        for a, b in zip(w["run"], w["run"][1:]):
            d = math.dist(a[:2], b[:2])
            if d < .1 or not (min(a[0], b[0]) < -6600 and max(a[0], b[0]) > -7300 and min(a[1], b[1]) < 7800 and max(a[1], b[1]) > 7600):
                continue
            for k in range(int(d // 50) + 1):
                p = (a[0] + (b[0] - a[0]) * k * 50 / d, a[1] + (b[1] - a[1]) * k * 50 / d)
                out += [("a marker post", p[0] - (b[1] - a[1]) / d * o, p[1] + (b[0] - a[0]) / d * o) for o in (-4.5, 4.5)]
    return out


def drawn():
    """The drawing's buildings on these squares: {square: [(what it is, its middle)]}."""
    out = {at: [] for at in SQUARES.values()}
    for b in U._layout_plain()["buildings"]:
        x, z = U.D.centroid(b["poly"])
        at = (math.floor(x / 100 + .5), math.floor(z / 100 + .5))
        if at in out and b["use"] != "station":
            out[at].append((b["label"], round(x - at[0] * 100, 1), round(z - at[1] * 100, 1)))
    return out


KIND = {"Library": "library", "Science": "science", "Dorm": "dorm", "Home": "rentals"}


def twins():
    """Houses next door to one that wears the same painting, as the scenes are on disk; and how many pairs were looked at."""
    homes = sorted((t[11] > 0, t[9], g, path[10:]) for path, g, t, _ in oxgate_painted.buildings(oxgate_painted.read("oxgate_quad_67_77")) if path.startswith("Buildings/Home"))
    if BREAK == "twin":
        homes[1] = homes[1][:2] + (homes[0][2], homes[1][3])
    pairs = [(a, b) for a, b in zip(homes, homes[1:]) if a[0] == b[0]]
    return [(a[3], b[3], a[2]) for a, b in pairs if a[2] == b[2]], len(pairs)


def check():
    bad = []
    hit = lambda a, b, by=.05: min(a[2], b[2]) - max(a[0], b[0]) > by and min(a[3], b[3]) - max(a[1], b[1]) > by
    near = lambda b, p: math.dist(p, (min(max(p[0], b[0]), b[2]), min(max(p[1], b[1]), b[3])))

    def ok(name, good, note):
        print("  %-46s %s  %s" % (name, "pass" if good else "FAIL", note))
        if not good:
            bad.append(name)
    region = json.load(open(REGION, encoding="utf-8"))
    print("the map")
    on_map = {(str(c["block"])[5:], tuple(c["at"])) for c in region["cells"] if str(c.get("block", "")).startswith("base:oxgate_quad_")}
    ours = set(SQUARES.items()) - ({("oxgate_quad_70_77", LIBRARY)} if BREAK == "cell" else set())
    ok("these squares and the map's are the same", on_map == ours, "%d" % len(ours) if on_map == ours else "%s: run tools/make_region.py" % sorted(n for n, _ in on_map ^ ours))
    wide = [c["at"] for c in region["cells"] if isinstance(c, dict) and "at" in c and tuple(c["at"]) in SQUARES.values() and str(c.get("block"))[5:] not in SQUARES]
    ok("nobody else's block on one of them", not wide, "%s" % (wide or "none"))
    streets = set()                                         # every hundred metres of street the map lays here, as the game works them out
    seg = lambda a, b: tuple(sorted((tuple(a), tuple(b))))
    for run in region["roads"] if BREAK != "street" else [r for r in region["roads"] if r not in ROADS]:
        for a, b in zip(run, run[1:]):
            n = max(abs(b[0] - a[0]), abs(b[1] - a[1]))
            at = [(a[0] + (b[0] - a[0]) * k // n, a[1] + (b[1] - a[1]) * k // n) for k in range(n + 1)]
            streets |= {seg(p, r) for p, r in zip(at, at[1:])}
    i, j = RENTALS
    streets |= {seg((i, j), (i + 1, j)), seg((i, j + 1), (i + 1, j + 1)), seg((i, j), (i, j + 1)), seg((i + 1, j), (i + 1, j + 1))}
    want = set()                                            # (the drawing's Station Street and Elm go 10 m past Eleventh: they end at its corner)
    for s in U.street_list():
        if s["kind"] in ("street", "existing"):
            (x0, z0), (x1, z1) = sorted(tuple(p) for p in (s["line"][0], s["line"][-1]))
            for k in range(-72, -66):
                if z0 == z1 and z0 in (7650, 7750) and x0 <= k * 100 - 50 and k * 100 + 50 <= x1:
                    want.add(seg((k, int(z0 + 50) // 100), (k + 1, int(z0 + 50) // 100)))
            for k in range(-72, -65):
                if x0 == x1 == k * 100 - 50 and z0 <= 7650 and z1 >= 7750:
                    want.add(seg((k, 77), (k, 78)))
    here = {s for s in streets if all(-72 <= p[0] <= -66 and 77 <= p[1] <= 78 for p in s)}
    ok("the drawing's streets, and no other", here == want and len(want) == 10, "%d hundreds of metres of street" % len(here) if here == want else "wrong at %s" % sorted(here ^ want)[:4])
    import make_oxgate_edge as E
    grown = [k for k in ("w1", "w2") for t in E.EDGE[k]["trees"] if E.EDGE[k]["at"][0] * 100 + t["area"][0] < -6638.5 and E.EDGE[k]["at"][1] * 100 + t["area"][3] > (7638.5 if k == "w1" else 7600)]
    ok("no wood grows on Eleventh Street or its corner", not grown, "%s" % (grown or "clear of it by 4 m"))
    plan, stand, made, bollards = drawn(), posts(region), [], []
    for nm, at in SQUARES.items():
        q = square(nm)
        print("%s %s" % (nm, at))
        solid = [(b[0], box(b[1], b[2], b[3], b[4])) for b in q["buildings"]] + [(e[0], box(e[1], e[2], e[3], e[4])) for e in q["extras"]]
        bollards += [(at[0] * 100 + e[2], at[1] * 100 + e[3]) for e in q["extras"] if e[0].startswith("Bollard")]
        half = lambda t: (2.0, .45) if "rack" in t[0] else (.95, .5) if "bench" in t[0] and t[3] % 90 == 0 else (.7, .7) if "bench" in t[0] else (.35, .35)
        turned = lambda t, w, d: (t[1] - w, t[2] - d, t[1] + w, t[2] + d) if t[3] % 180 == 0 else (t[1] - d, t[2] - w, t[1] + d, t[2] + w)
        small = [(t[0][5:], turned(t, *half(t))) for t in q["things"]] + [("a lamp", (x - .2, z - .2, x + .2, z + .2)) for x, z, _ in q["lamps"]] + [("a tree", (x - .35, z - .35, x + .35, z + .35)) for x, z, _ in q["trees"]]
        parked = [("a car", (x - (1.0 if f in "ns" else 2.3), z - (2.3 if f in "ns" else 1.0), x + (1.0 if f in "ns" else 2.3), z + (2.3 if f in "ns" else 1.0))) for x, z, f, _ in q["cars"]]
        cans = [(n, (x - .4, z - .4, x + .4, z + .4)) for n, _, x, z, _, _ in q["props"] if n.startswith("Can")]
        all_ = solid + small + parked + cans
        into = [(a[0], b[0]) for k, a in enumerate(all_) for b in all_[k + 1:] if hit(a[1], b[1])]
        ok("nothing stands in anything else", not into, "%d things" % len(all_) if not into else "%s" % into[:4])
        ring = 0.0 if at == RENTALS else 7.9                # (a campus square has no street on its inner sides: its yard goes on to the walk)
        over = [n for n, b in solid if not n.startswith("Bollard") and (b[0] < -LOT - .3 - ring or b[2] > LOT + .3 + ring or b[1] < -LOT - .3 or b[3] > LOT + .3 + ring)]
        ok("all of it inside its lots", not over, "%s" % (over[:4] or "yes"))
        rect = {p[0]: p[1:5] for p in q["paint"]}
        shut = sorted({(n, r) for n, b in all_ for r in q["lanes"] if hit(b, rect[r]) and not (n == "a car" and r.startswith("Pad"))})
        shut += [("%s at (%.0f, %.0f)" % (n, x, z), r) for n, x, z in stand for r in q["lanes"] if near(rect[r], (x - at[0] * 100, z - at[1] * 100)) < .3]
        shut += [("a drive no street meets", r) for r in q["lanes"] if r.startswith("Drive") and max(map(abs, rect[r])) < KERB]
        ok("drives and alleys clear, and at their mouths", not shut, "%d pieces, %d of the game's own posts" % (len(q["lanes"]), len(stand)) if not shut else "%s" % shut[:4])
        walks = [p for p in q["paint"] if p[0].startswith(("Path", "Back", "Walk", "ElmWalk", "Sidewalk"))]
        worn = [l for n, l in q["foot"] if n.startswith("the cut")]
        in_way = sorted({(n, p[0]) for n, b in all_ for p in walks if hit(b, p[1:5], .1) and not n.startswith("Bollard") and not (n.startswith(("Home", "Library", "Science", "Dorm")) and p[0].startswith(("Path", "Back")))})
        in_way += [(n, "a worn path") for n, b in all_ for l in worn if to_line(((b[0] + b[2]) / 2, (b[1] + b[3]) / 2), l) < .9 + min(b[2] - b[0], b[3] - b[1]) / 2]
        ok("the walks and paths are clear", not in_way, "%d of them" % (len(walks) + len(worn)) if not in_way else "%s" % in_way[:4])
        loop = q["loop"] + q["loop"][:1]
        bump = [n for n, b in all_ if loop[1:] and min(near(b, (a[0] + (c[0] - a[0]) * k / 40, a[1] + (c[1] - a[1]) * k / 40)) for a, c in zip(loop, loop[1:]) for k in range(41)) < .4]
        ok("nobody out walking meets anything", not bump and (loop[1:] or at == RENTALS), "a loop of %d places" % len(q["loop"]) if not bump else "%s" % bump[:4])
        flat = [p[1:5] for p in walks]
        air = [(n, p) for n, l in q["foot"] if n.startswith("the cut") for p in (l[0], l[-1]) if min(near(r, p) for r in flat) > .1]
        if at == RENTALS:                                   # (its sidewalks are the game's own)
            flat += [(-KERB, s * 41 - 2, KERB, s * 41 + 2) for s in (-1, 1)] + [rect["Alley"]]
        flat += [b for n, b in solid if n != "Pen"] + [r for n, r in rect.items() if n in ("PadPen", "DrivePen")]
        for p in walks:                                     # each end of a path touches something else that is walked on
            if p[0].startswith(("Path", "Back")):
                r = p[1:5]
                long = (r[2] - r[0], r[3] - r[1])
                across = p[0] in ("PathPen", "PathCourt") or p[0].startswith(("PathWest", "PathEast"))
                m = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
                for e in (((r[0], m[1]), (r[2], m[1])) if across else ((m[0], r[1]), (m[0], r[3]))):
                    if min(near(f, e) for f in flat if f != r) > .35:
                        air.append((p[0], e))
        ok("no path ends in the air", not air, "yes" if not air else "%s" % air[:3])
        names = [p[0] for p in q["paint"]]
        ok("cars, and painted rectangles named apart", len(q["cars"]) <= CARS_MOST and len(names) <= PAINT_MOST and len(set(names)) == len(names), "%d cars, %d rectangles" % (len(q["cars"]), len(names)))
        have = sorted((next(v for k, v in KIND.items() if b[0].startswith(k)), b[2], b[3]) for b in q["buildings"] if b[0] != "Pen")
        lost = [w for w in plan[at] if not any(h[0] == w[0] and abs(h[1] - w[1]) < 1.0 and abs(h[2] - w[2]) < 3.2 for h in have)]
        ok("the drawing's buildings, on their lots", not lost and len(have) == len(plan[at]), "%d" % len(have) if not lost else "not there: %s" % lost[:3])
        for n, _, x, z, f, _ in q["props"]:                 # a couch is on the porch's boards, against nothing
            if n.startswith("Couch"):
                b = next(b for b in q["buildings"] if b[0] == "Home" + n[5:])
                k = 1 if f == "s" else -1
                lx, lz = (x - b[2]) * k, (z - b[3]) * k
                on = [t for t in oxgate_painted.model(b[1])["solid"] if min(p[0] for p in t) < lx + .94 and max(p[0] for p in t) > lx - .94 and min(p[2] for p in t) < lz + .43 and max(p[2] for p in t) > lz - .43 and max(p[1] for p in t) > .8 and min(p[1] for p in t) < 1.8]
                ok("%s stands free on the porch" % n, not on, "%d solid faces in its place" % len(on))
        gone = sorted(g for g in {b[1] for b in q["buildings"]} | {e[1] for e in q["extras"]} if not oxgate_painted.has(g))
        ok("every model is made", not gone, "%s" % (gone or "yes"))
        made.append((nm, q))
    print("all of them")
    wrong = []                                              # a car must not get between two bollards, nor round the end one on the pavement; a bicycle must
    for x in (-7050, -6950, -6850):
        got = sorted(b[0] - x for b in bollards if abs(b[0] - x) < 3.2 and b[1] < 7670)
        gaps = [b - a for a, b in zip([-3.1] + got, got + [3.1])]
        if len(got) != 3 or max(gaps) > 1.7 or min(gaps) < 1.2:
            wrong.append((x, [round(g, 1) for g in gaps]))
    for x in (-7237.8, -6761.6):
        got = sorted(b[1] - 7750 for b in bollards if abs(b[0] - x) < .5)
        if len(got) != 3 or any(not 1.2 <= b - a <= 1.7 for a, b in zip([-3.1] + got, got + [3.1])):
            wrong.append((x, got))
    ok("bollards at each walk's mouth, 1.2 to 1.7 m apart", not wrong, "5 mouths" if not wrong else "%s" % wrong)
    if not bad and not BREAK:
        cost = [write(nm, q) for nm, q in made]
        b = [b for _, q in made for b in q["buildings"]]
        print("%d squares, %d buildings (2 halls, 2 dormitories, %d rentals), %d rooms to let, %d parking places off the alley, %d bicycle racks; %d triangles in %d surfaces as first made, %d in %d painted" % (
            len(made), sum(x[0] != "Pen" for x in b), sum(x[0].startswith("Home") for x in b), sum(x[5].get("homes", 0) for x in b), sum(p[0].startswith("Pad") and p[0] != "PadPen" for _, q in made for p in q["paint"]), sum("rack" in t[0] for _, q in made for t in q["things"]),
            sum(c[0][0] for c in cost), sum(c[0][1] for c in cost), sum(c[1][0] for c in cost), sum(c[1][1] for c in cost)))
        for n, why in oxgate_painted.LEFT.items():
            print("  not painted: %s, %s" % (n, why))
    if not bad:                                             # as the scenes are on disk: every painting's windows light at night, near and far
        placed = {b[1] for nm in SQUARES for b in oxgate_painted.buildings(oxgate_painted.read(nm)) if "_painted" in b[1] and any(k in b[1] for k in ("library", "hall", "dormitory", "bungalow", "farmhouse", "foursquare"))}
        listed = json.load(open(os.path.join(HERE, "..", "mods", "base", "painted.json"), encoding="utf-8"))["models"]
        if BREAK == "dark":
            listed.pop("oxgate_campus_library_painted_far", None)
        dark = sorted(g for p in placed for g in (p, p + "_far") if not listed.get(g, {}).get("lit", {}).get("windows"))
        ok("every painting's windows are listed", not dark and len(placed) > 2, "%d paintings, near and far" % len(placed) if not dark else "%s: run tools/make_painted_json.py --add" % dark)
        same, pairs = twins()
        ok("no house wears its neighbour's painting", not same and pairs == 10, "%d pairs next door" % pairs if not same else "%s" % same[:4])
    print("OXGATE_QUAD: %s" % ("PASS (%d squares)" % len(SQUARES) if not bad else "FAIL (%s)" % "; ".join(sorted(set(bad)))))
    return not bad


if __name__ == "__main__":
    raise SystemExit(0 if check() else 1)
