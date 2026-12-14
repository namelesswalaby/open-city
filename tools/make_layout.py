#!/usr/bin/env python3
"""The new map's layout, as walaby agreed it on 2026-12-05: where things are, in metres.

    python tools/make_layout.py          writes art/map/layout.json and art/map/layout.svg
    python tools/make_layout.py --check  only checks it, writes nothing

This is the plan the new map is built from, not a map the game reads yet: the game's
roads still run from junction to junction of 100 m squares (core/city.gd), and a ring
road cannot. When roads can lie anywhere, tools/make_map.py takes its shapes from here.

The shapes are borrowed from two real cities of the American Midwest (a ring motorway,
two motorways crossing by the centre, a circle with diagonal avenues, a race oval; two
rivers meeting beside downtown, a college town to the east), at the game's scale and
with nothing of theirs by name. x is east, z is south, the middle of the ring is 0, 0.

Change a number here and run it; do not edit what it writes. It ends with LAYOUT: PASS
or LAYOUT: FAIL, and the checks are the things walaby asked for (from a plane you cannot
see the other side) and the things a later stage relies on (the rivers meet, each
motorway crosses the ring).
"""
import json
import math
import os
import sys

M = 40.0                 # metres to one unit of the sketch the layout was agreed on
MID = (290.0, 300.0)     # the sketch's unit that is 0, 0 here

SIGHT = 3500.0           # how far a pilot sees before the haze closes (to be judged on the PC)
EDGE = [-10000.0, -10400.0, 10000.0, 10400.0]     # west, north, east, south

RING = {"rx": 3520.0, "rz": 3400.0, "lanes": 6, "speed": 31}
COUNTRY_GRID = 1600.0    # a country road every mile, both ways, outside the ring


def at(px, py):
    return [round((px - MID[0]) * M, 1), round((py - MID[1]) * M, 1)]


def curve(points, steps=24):
    """A cubic curve through sketch units, as a run of places in metres."""
    a, b, c, d = points
    out = []
    for i in range(steps + 1):
        t = i / steps
        u = 1.0 - t
        x = u * u * u * a[0] + 3 * u * u * t * b[0] + 3 * u * t * t * c[0] + t * t * t * d[0]
        y = u * u * u * a[1] + 3 * u * u * t * b[1] + 3 * u * t * t * c[1] + t * t * t * d[1]
        out.append(at(x, y))
    return out


def joined(*curves):
    out = []
    for run in curves:
        out += run if not out else run[1:]
    return out


def ring_run(steps=72):
    return [[round(RING["rx"] * math.cos(2 * math.pi * i / steps), 1),
             round(RING["rz"] * math.sin(2 * math.pi * i / steps), 1)] for i in range(steps + 1)]


MOTORWAYS = [
    {"name": "north_south", "lanes": 6, "speed": 31,
     "run": curve([(308, 40), (304, 200), (294, 380), (300, 560)])},
    {"name": "east_west", "lanes": 6, "speed": 31, "sunken": [-1200.0, 1600.0],     # between these x it runs in a cutting
     "run": curve([(40, 314), (200, 311), (380, 300), (540, 290)])},
]

RIVERS = [
    {"name": "main", "width": 60.0,
     "run": joined(curve([(40, 70), (150, 140), (240, 220), (265, 294)]),
                   curve([(265, 294), (278, 330), (262, 440), (240, 560)]))},
    {"name": "east", "width": 40.0, "into": "main",
     "run": joined(curve([(540, 215), (460, 225), (380, 260), (328, 328)]),
                   curve([(328, 328), (315, 340), (290, 340), (270, 326)], 8))},
]

LAKES = [{"name": "reservoir", "at": at(450, 150), "rx": 1040.0, "rz": 520.0, "era": "works"}]     # made by a dam: it was a valley
RIVERS.append({"name": "outflow", "width": 15.0, "into": "east",                # below the dam, down to the east river
               "run": [[6400.0, -5480.0], [6650.0, -4000.0], [6841.5, -2654.8]]})

CIRCLE = {"at": at(284, 288), "radius": 60.0, "avenues": 700.0}     # downtown's circle, and how far its four diagonals run

# The city was not always there (walaby, 2026-12-05, night: "everyone would have lived
# outside the city and then maybe once technology allowed them to control water more they
# could move into the flatlands in the center"; and, of drainage first and the great works
# after a flood: "do it your way"). So it is laid down in eras, in this order, and every
# thing on the map says which era put it there. The years are the game's own. "reach" is
# how far from the circle the city had been built by the end of that era.
ERAS = [
    {"name": "towns", "years": [1795, 1830], "reach": 0.0,
     "what": "Four towns on the high ground, and the highway that joins them. The middle, where the rivers meet, is marsh: nobody builds there."},
    {"name": "plat", "years": [1831, 1855], "reach": 600.0,
     "what": "Ditches and a canal dry a square of the flat, set back from the river, and a capital is drawn on it: a circle, four avenues, a compass grid."},
    {"name": "rail", "years": [1856, 1905], "reach": 1500.0,
     "what": "The railway comes in along the river's low bank: a depot, docks, mills and yards, workers' rows. New streets are laid by whoever owns the field, so their grids do not line up with the plat's."},
    {"name": "works", "years": [1906, 1925], "reach": 1500.0,
     "what": "The flood. Afterwards: levees and flood walls down both rivers, a pumping station where they meet, a dam in the hills and its reservoir. The city grows no wider in these years."},
    {"name": "streetcar", "years": [1926, 1950], "reach": 2600.0,
     "what": "Electric lines run out along the old roads to the towns (the metro is what is left of them), and districts of small houses follow the lines. The college, the stadium and the race oval take fields at the edge."},
    {"name": "motorway", "years": [1951, 1985], "reach": 3400.0,
     "what": "Two motorways are cut through what was there (the east-west one in the old railway's cutting), then the ring, and the airport and an army base beyond it. Wide lots and curved streets fill the ground out to the ring. The old highway is left to its motels."},
]
ERA = {e["name"]: i for i, e in enumerate(ERAS)}

CORE = {"at": CIRCLE["at"], "across": 1000.0, "era": "plat"}     # the square first drawn: the circle is its middle

DISTRICTS = [     # inside the ring; the edges are drawn when the streets are. "grid_turn": degrees its streets are turned from the compass
    {"name": "downtown", "at": at(284, 288), "era": "plat", "grid_turn": 0.0},
    {"name": "capitol", "at": at(274, 292), "era": "plat", "grid_turn": 0.0},
    {"name": "industry", "at": [-1300.0, 900.0], "era": "rail", "grid_turn": 24.0},       # square to the river, not the compass
    {"name": "east_side", "at": [900.0, -200.0], "era": "rail", "grid_turn": 7.0},
    {"name": "college", "at": at(345, 285), "era": "streetcar", "grid_turn": -11.0},
    {"name": "race_oval", "at": at(228, 272), "era": "streetcar", "grid_turn": 8.0},
    {"name": "north_side", "at": [-300.0, -2300.0], "era": "streetcar", "grid_turn": 0.0},
    {"name": "south_side", "at": [500.0, 1500.0], "era": "streetcar", "grid_turn": -6.0},
]


def on_river(name, z):
    """The place on a river's run that is nearest to a line of latitude."""
    run = [r for r in RIVERS if r["name"] == name][0]["run"]
    return min(run, key=lambda p: abs(p[1] - z))


# What a city needs one of. Each went on cheap ground just past the edge of the city of
# its day, and the city has grown round the older ones since ("by": what it must be
# beside, if anything).
PLACES = [
    {"name": "police_headquarters", "at": [-560.0, -700.0], "era": "plat"},
    {"name": "canal", "era": "plat", "run": [on_river("main", -1300.0), [-790.0, -1000.0], [-790.0, 0.0], on_river("main", 520.0)],
     "now": "a walk beside still water, down the west side of the plat"},
    {"name": "depot", "at": [-880.0, -300.0], "era": "rail", "by": "main"},            # the station, between the plat and the river
    {"name": "docks", "at": on_river("main", 900.0), "era": "rail", "by": "main"},
    {"name": "prison", "at": [500.0, -1700.0], "era": "rail"},
    {"name": "old_hospital", "at": [200.0, 620.0], "era": "rail"},
    {"name": "pumping_station", "at": on_river("east", 1040.0), "era": "works", "by": "east"},   # where the rivers meet
    {"name": "dam", "at": [6400.0, -5480.0], "era": "works"},
    {"name": "stadium", "at": [600.0, -2900.0], "era": "streetcar"},
    {"name": "general_hospital", "at": [2600.0, 900.0], "era": "motorway"},
    {"name": "army_base", "at": [1500.0, -5200.0], "era": "motorway", "outside": True},
    {"name": "dirt_track", "at": [6000.0, 4600.0], "era": "motorway", "outside": True},
    # Wendwater Laboratories' works, Megacorp's pharmaceutical company (the PC's item 287; walaby's sketch of
    # 2026-12-08, "pharma factory"): newer than every era here (2004), so "built" says when; the squares are
    # tools/make_pharma_works.py's, on the country road between the north motorway and the Old Highway.
    {"name": "pharma_works", "at": [-650.0, -8250.0], "era": "motorway", "outside": True, "built": 2004},
]
LEVEES = {"era": "works", "rivers": ["main", "east"], "where": "inside the ring", "walls": "through the plat and the rail districts"}

TOWNS = [     # all four are older than the city ("era": "towns")
    {"name": "mill_town", "kind": "mill", "at": at(132, 135), "across": 600.0},      # on the main river
    {"name": "lake_town", "kind": "lake", "at": at(488, 170), "across": 600.0},      # by the reservoir (in a valley, until the dam)
    {"name": "quarry_town", "kind": "quarry", "at": at(470, 436), "across": 600.0},  # south-east (walaby's sketch of 2026-12-05, night: these two changed places)
    {"name": "farm_town", "kind": "farm", "at": at(120, 470), "across": 600.0},      # south-west, beyond the airport
]

AIRPORT = {"at": at(186, 368), "runway": 1200.0, "runways": 2, "era": "motorway"}     # outside the ring, to the south-west


def town_at(name):
    return [t for t in TOWNS if t["name"] == name][0]["at"]


# The metro (walaby's sketch): three lines out of downtown's circle, each dead straight
# to a town. The south-west one calls at the airport, which lies on its way. The mill
# town has no line: the old highway is its road.
METRO = [     # "level": under the ground where the city was already built when the line came, on the ground beyond
    {"name": "lake_line", "run": [CIRCLE["at"], town_at("lake_town")], "stops": ["downtown", "lake_town"]},
    {"name": "quarry_line", "run": [CIRCLE["at"], town_at("quarry_town")], "stops": ["downtown", "quarry_town"]},
    {"name": "airport_line", "run": [CIRCLE["at"], AIRPORT["at"], town_at("farm_town")], "stops": ["downtown", "airport", "farm_town"]},
]
for _line in METRO:
    _line["era"] = "streetcar"
    _line["level"] = [[0.0, "under"], [600.0, "raised"], [1500.0, "ground"]]     # metres from the circle at which it changes: under the plat, on a viaduct through the rail districts, then on the ground

# The old highway (walaby's sketch): the road there was before the motorways. Out of
# downtown to the north-west, up the main river's east bank, past the mill town and on
# to the corner of the map. Two lanes, slower than a motorway.
OLD_HIGHWAY = {"name": "old_highway", "lanes": 2, "speed": 22, "era": "towns",
               "run": [CIRCLE["at"], [-3300.0, -5140.0], [-6100.0, -7220.0], [-9740.0, -9920.0]]}


def ring_gap(p):
    """How far a place is outside the ring (less than 0: inside)."""
    k = math.hypot(p[0] / RING["rx"], p[1] / RING["rz"])
    return math.hypot(p[0], p[1]) * (1.0 - 1.0 / k) if k > 0 else -min(RING["rx"], RING["rz"])


def to_run(p, run):
    best = 1e12
    for a, b in zip(run, run[1:]):
        dx, dz = b[0] - a[0], b[1] - a[1]
        n = dx * dx + dz * dz
        t = 0.0 if n == 0 else max(0.0, min(1.0, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dz) / n))
        best = min(best, math.hypot(p[0] - a[0] - dx * t, p[1] - a[1] - dz * t))
    return best


def ring_crossings(run):
    sides = [ring_gap(p) > 0 for p in run]
    return sum(1 for a, b in zip(sides, sides[1:]) if a != b)


# ---------------------------------------------------------------------------------------
# The city's story, step 1 (DEVLOG, Windows 57, Parts 1, 2 and 9): the ring the city got
# in 1968, drawn round the city that was there then, and what the story puts on the map
# before it. Nothing here is read by tools/make_region.py yet: "ring" above (the ellipse)
# is still the ring the map is built with, until the ring is remade there (Part 9, step 5).
# The years are the lore's (mods/base/lore/city.json, "roads"); the --growth checks in
# tools/check_ways.py read what is written here.

BUILT = {"old_highway": 1795, "farm_road": 1799, "lake_road": 1802, "quarry_road": 1808,
         "avenues": 1831, "country": 1850, "boulevard": 1921, "north_south": 1956, "east_west": 1961}
RING_BUILT = [1968, 1979]     # begun, and closed as a loop
for _m in MOTORWAYS:
    _m["built"] = BUILT[_m["name"]]
OLD_HIGHWAY["built"] = BUILT["old_highway"]
CIRCLE["built"] = BUILT["avenues"]


def plat_corners():
    """The plat's four corners, where the town roads left it over the ditches: the bars."""
    c, h = CORE["at"], CORE["across"] / 2
    return {"north_west": [c[0] - h, c[1] - h], "north_east": [c[0] + h, c[1] - h],
            "south_east": [c[0] + h, c[1] + h], "south_west": [c[0] - h, c[1] + h]}


def _ellipse_arc(a0, a1, step=5):
    return [[round(RING["rx"] * math.cos(math.radians(a)), 1), round(RING["rz"] * math.sin(math.radians(a)), 1)]
            for a in range(a0, a1 + 1, step)]


# Part 2's table: the line goes round in this order (clockwise on a map with north at the
# top). Each stretch: its places, how it is built ("level") and its height above the land
# in metres, and the lore's place id where it has one. The places are fitted, each within
# 200 m of the table's: the east junction's place 58 m out; the levee's first place 180 m
# out of the table's (which is 35 m from the Sedge, where 100 to 200 m was asked), and one
# more place on it at (1300, 1450), because the table's straight from there to (800, 1580)
# crosses the Sedge twice; the levee's west end 70 m south, to keep 100 m off the water;
# the cut's kink 150 m out round the college; and the west side 150 to 200 m out of the
# table's, so that the race oval is inside.
RING_STRETCHES = [
    {"name": "north_arc", "level": "land", "height": [0.0, 1.0], "places": _ellipse_arc(-135, -135) + _ellipse_arc(-130, -55, 1) + _ellipse_arc(-50, -50),
     "table": [[-2490.0, -2400.0], [1760.0, -2945.0]]},
    {"name": "north_east", "level": "bank", "height": [2.0, 3.0], "places": [[2430.0, -1700.0]],
     "table": [[2450.0, -1100.0]]},
    {"name": "the_cut", "place": "ring_trench", "level": "trench", "height": [-6.0, -6.0],
     "places": [[2540.0, -1350.0], [2590.0, -1000.0]], "table": [[2500.0, -500.0]]},
    {"name": "east_junction", "level": "levee", "height": [4.0, 4.0], "places": [[2500.0, -500.0], [1850.0, 85.0]],
     "table": [[1950.0, 80.0]]},
    {"name": "the_levee", "level": "levee", "height": [4.0, 5.0], "places": [[2120.0, 1030.0], [1350.0, 1650.0], [800.0, 1700.0], [150.0, 1690.0], [-500.0, 1460.0]],
     "table": [[2050.0, 1050.0], [800.0, 1580.0], [-500.0, 1350.0]]},
    {"name": "the_trestle", "place": "ring_viaduct", "level": "viaduct", "height": [9.0, 10.0], "places": [[-1700.0, 950.0]],
     "table": [[-1700.0, 950.0]]},
    {"name": "west", "level": "bank", "height": [2.0, 3.0], "places": [[-2550.0, 300.0], [-2600.0, -800.0], [-2600.0, -1400.0]],
     "table": [[-2400.0, 300.0], [-2400.0, -1400.0]]},
]
RING_TURN_RADIUS = 600.0     # the bends between the table's places, at most this radius


def _fillet(points, radius=RING_TURN_RADIUS, step_deg=8.0, longest=100.0):
    """A closed run through `points` with each corner rounded by an arc: places at most
    `longest` apart on the straights, and at most `step_deg` of turn on the arcs."""
    n = len(points)
    pieces = []
    for i in range(n):
        a, b, c = points[i - 1], points[i], points[(i + 1) % n]
        u = (a[0] - b[0], a[1] - b[1])
        v = (c[0] - b[0], c[1] - b[1])
        lu, lv = math.hypot(*u), math.hypot(*v)
        u, v = (u[0] / lu, u[1] / lu), (v[0] / lv, v[1] / lv)
        turn = math.pi - math.acos(max(-1.0, min(1.0, u[0] * v[0] + u[1] * v[1])))
        if turn < 1e-3:
            pieces.append([b])
            continue
        t = min(radius * math.tan(turn / 2), 0.45 * min(lu, lv))
        r = t / math.tan(turn / 2)
        p0 = (b[0] + u[0] * t, b[1] + u[1] * t)
        bis = (u[0] + v[0], u[1] + v[1])
        lb = math.hypot(*bis)
        centre = (b[0] + bis[0] / lb * r / math.cos(turn / 2), b[1] + bis[1] / lb * r / math.cos(turn / 2))
        a0 = math.atan2(p0[1] - centre[1], p0[0] - centre[0])
        p1 = (b[0] + v[0] * t, b[1] + v[1] * t)
        a1 = math.atan2(p1[1] - centre[1], p1[0] - centre[0])
        sweep = (a1 - a0 + math.pi) % (2 * math.pi) - math.pi
        k = max(1, int(math.ceil(abs(math.degrees(sweep)) / step_deg)))
        pieces.append([(centre[0] + r * math.cos(a0 + sweep * j / k), centre[1] + r * math.sin(a0 + sweep * j / k)) for j in range(k + 1)])
    run = []
    for i, piece in enumerate(pieces):
        nxt = pieces[(i + 1) % n][0]
        run += piece
        last = piece[-1]
        gap = math.hypot(nxt[0] - last[0], nxt[1] - last[1])
        k = int(math.ceil(gap / longest))
        run += [(last[0] + (nxt[0] - last[0]) * j / k, last[1] + (nxt[1] - last[1]) * j / k) for j in range(1, k)]
    out = []
    for p in run:
        q = [round(p[0], 1), round(p[1], 1)]
        if not out or math.hypot(q[0] - out[-1][0], q[1] - out[-1][1]) >= 20.0:
            out.append(q)
    if math.hypot(out[0][0] - out[-1][0], out[0][1] - out[-1][1]) < 20.0:
        out.pop()
    return out + [out[0]]


def run_along(run):
    """How far along a run each of its places is."""
    out = [0.0]
    for a, b in zip(run, run[1:]):
        out.append(out[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    return out


def along_of(p, run):
    """How far along `run` the place on it nearest to `p` is."""
    best, at, s = 1e18, 0.0, 0.0
    for a, b in zip(run, run[1:]):
        dx, dz = b[0] - a[0], b[1] - a[1]
        n = dx * dx + dz * dz
        t = 0.0 if n == 0 else max(0.0, min(1.0, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dz) / n))
        d = math.hypot(p[0] - a[0] - dx * t, p[1] - a[1] - dz * t)
        if d < best:
            best, at = d, s + math.sqrt(n) * t
        s += math.sqrt(n)
    return at


def point_along(run, s):
    """The place `s` metres along a run, and the run's heading there (a unit vector)."""
    acc = 0.0
    for a, b in zip(run, run[1:]):
        L_ = math.hypot(b[0] - a[0], b[1] - a[1])
        if acc + L_ >= s and L_ > 0:
            t = (s - acc) / L_
            return [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t], ((b[0] - a[0]) / L_, (b[1] - a[1]) / L_)
        acc += L_
    a, b = run[-2], run[-1]
    L_ = math.hypot(b[0] - a[0], b[1] - a[1])
    return list(b), ((b[0] - a[0]) / L_, (b[1] - a[1]) / L_)


def crossings(run_a, run_b):
    """Where two runs cross: a list of places."""
    out = []
    for a0, a1 in zip(run_a, run_a[1:]):
        for b0, b1 in zip(run_b, run_b[1:]):
            d = (a1[0] - a0[0]) * (b1[1] - b0[1]) - (a1[1] - a0[1]) * (b1[0] - b0[0])
            if abs(d) < 1e-9:
                continue
            t = ((b0[0] - a0[0]) * (b1[1] - b0[1]) - (b0[1] - a0[1]) * (b1[0] - b0[0])) / d
            u = ((b0[0] - a0[0]) * (a1[1] - a0[1]) - (b0[1] - a0[1]) * (a1[0] - a0[0])) / d
            if 0 <= t < 1 and 0 <= u < 1:
                out.append([round(a0[0] + (a1[0] - a0[0]) * t, 1), round(a0[1] + (a1[1] - a0[1]) * t, 1)])
    return out


def inside(p, poly):
    """Whether a place is inside a closed run."""
    c = False
    for a, b in zip(poly, poly[1:]):
        if (a[1] > p[1]) != (b[1] > p[1]) and p[0] < a[0] + (p[1] - a[1]) * (b[0] - a[0]) / (b[1] - a[1]):
            c = not c
    return c


RING_CONTROL = [p for s in RING_STRETCHES for p in s["places"]]
RING_LINE_RUN = _fillet(RING_CONTROL)

# The three town roads that are not the old highway, older than everything but it: each
# leaves the plat at a corner (its bar) and runs to its town along the metro line's way.
# The farm road crosses the Wend at once (the bar is on its east bank), keeps to the west
# bank, passes under the trestle and goes wide of the airport.
_PC = plat_corners()
RADIALS = [
    {"name": "lake_road", "built": BUILT["lake_road"], "lanes": 2, "speed": 22, "bar": "north_east", "to": "lake_town",
     "run": [_PC["north_east"], town_at("lake_town")]},
    {"name": "quarry_road", "built": BUILT["quarry_road"], "lanes": 2, "speed": 22, "bar": "south_east", "to": "quarry_town",
     "run": [_PC["south_east"], town_at("quarry_town")]},
    {"name": "farm_road", "built": BUILT["farm_road"], "lanes": 2, "speed": 22, "bar": "south_west", "to": "farm_town",
     "run": [_PC["south_west"], [-1100.0, 400.0], [-1300.0, 1300.0], town_at("farm_town")]},
]
for _r in RADIALS:
    _r["era"] = "towns"

# Ditch Walk: the north ditch filled after the flood, a wide street with two rows of trees
# on the plat's north edge, from bar to bar.
BOULEVARD = {"name": "boulevard", "built": BUILT["boulevard"], "era": "works", "lanes": 4, "median": 6.0, "pavement": 6.0,
             "trees": 2, "run": [_PC["north_west"], _PC["north_east"]]}


def _ring_line():
    run = RING_LINE_RUN
    along = run_along(run)
    total = along[-1]
    stretches = []
    for i, s in enumerate(RING_STRETCHES):
        # A stretch's places run to its end; it begins where the one before it ends. The
        # run begins at the north arc's first place, and the last stretch closes the loop.
        a = along_of(RING_STRETCHES[i - 1]["places"][-1], run) if i else 0.0
        b = along_of(s["places"][-1], run) if i + 1 < len(RING_STRETCHES) else total
        e = {"name": s["name"], "level": s["level"], "height": s["height"], "from": round(a, 1), "to": round(b, 1)}
        if "place" in s:
            e["place"] = s["place"]
        stretches.append(e)
    # The junctions: every road older than the ring that crosses it, but the farm road,
    # which passes under the trestle (the poor side has no junction, rule 8).
    roads = MOTORWAYS + [OLD_HIGHWAY] + RADIALS
    junctions, passes = [], []
    for road in roads:
        for p in crossings(run, road["run"]):
            e = {"road": road["name"], "at": p, "along": round(along_of(p, run), 1)}
            (passes if road["name"] == "farm_road" else junctions).append(e)
    for e in passes:
        e["how"] = "under"
    junctions.sort(key=lambda e: e["along"])
    # The stub: a slip road off the trestle's middle, to the right of the way round (over
    # the docks, inside), that climbs for 180 m and ends at a barrier in the air.
    tr = [s for s in stretches if s["level"] == "viaduct"][0]
    p0, d = point_along(run, (tr["from"] + tr["to"]) / 2)
    right = (-d[1], d[0])
    h0 = tr["height"][1]
    stub = []
    for k in range(5):
        s = 45.0 * k
        off = 14.0 + 0.0011 * s * s           # it leaves the edge of the deck and draws away
        stub.append([round(p0[0] + d[0] * s + right[0] * off, 1), round(p0[1] + d[1] * s + right[1] * off, 1), round(h0 + 1.5 * k / 4, 2)])
    ramps = [{"name": "ring_stub", "place": "ring_stub", "from": "ring_line", "ends": "air", "barrier": True, "run": stub}]
    return {"name": "ring_line", "built": RING_BUILT, "lanes": 6, "speed": 31, "places": RING_CONTROL,
            "turn_radius": RING_TURN_RADIUS, "run": run, "length": round(total, 1), "stretches": stretches,
            "junctions": [{"road": e["road"], "at": e["at"]} for e in junctions], "crossings": junctions + passes, "ramps": ramps}


RING_LINE = _ring_line()


def _on_road(name, metres):
    run = ([r for r in RADIALS if r["name"] == name] or [dict(OLD_HIGHWAY, run=[_PC["north_west"]] + OLD_HIGHWAY["run"][1:])])[0]["run"]
    p, d = point_along(run, metres)
    return [round(p[0] - d[1] * 60.0, 1), round(p[1] + d[0] * 60.0, 1)]     # 60 m off the road, to its right


# Three villages older than the city, swallowed by it, each a green on its town road
# (rule 12; the lore's "villages", with its ids). Sallet is just outside the ring.
VILLAGES = [
    {"name": "pennow", "on": "lake_road", "swallowed": 1934, "at": _on_road("lake_road", 1700.0), "inside_ring": True},
    {"name": "coldacre", "on": "old_highway", "swallowed": 1958, "at": _on_road("old_highway", 1900.0), "inside_ring": True},
    {"name": "sallet", "on": "quarry_road", "swallowed": 1972, "at": _on_road("quarry_road", 2200.0), "inside_ring": False},
]

# The two old edges of the city (rule 10): how far from the circle it was built by 1905
# and by 1950, by bearing (degrees from east, towards the south), further out along the
# town roads (rule 13: it grew along them first). Between two bearings the reach is
# drawn straight. The fringe belts lie on them: what needed cheap land at the edge of its day.
EDGES = [
    {"year": 1905, "reach": {-180: 1350, -135: 1650, -90: 1450, -45: 1650, 0: 1400, 45: 1500, 90: 1150, 135: 1400}},
    {"year": 1950, "reach": {-180: 2100, -135: 2600, -90: 2500, -45: 2600, 0: 2400, 8: 2200, 15: 2000, 25: 2000, 45: 2100, 90: 1550, 135: 1750}},
]


def edge_reach(edge, bearing):
    keys = sorted(edge["reach"])
    b = (bearing + 180.0) % 360.0 - 180.0
    for k0, k1 in zip(keys, keys[1:] + [keys[0] + 360]):
        if k0 <= b <= k1:
            r1 = edge["reach"].get(k1, edge["reach"][keys[0]])
            return edge["reach"][k0] + (r1 - edge["reach"][k0]) * (b - k0) / (k1 - k0)
    return edge["reach"][keys[0]]


def edge_run(edge, step=5):
    c = CIRCLE["at"]
    run = []
    for b in range(-180, 180, step):
        r = edge_reach(edge, b)
        run.append([round(c[0] + r * math.cos(math.radians(b)), 1), round(c[1] + r * math.sin(math.radians(b)), 1)])
    return run + [run[0]]


def on_edge(year, bearing):
    edge = [e for e in EDGES if e["year"] == year][0]
    r = edge_reach(edge, bearing)
    c = CIRCLE["at"]
    return [round(c[0] + r * math.cos(math.radians(bearing)), 1), round(c[1] + r * math.sin(math.radians(bearing)), 1)]


# The fringe belts' sites: where each went. Those already on the map are named by their
# place or district ("is"); the rest are new sites, on the edge itself.
FRINGE = [
    {"name": "infirmary", "belt": 1905, "is": "old_hospital"},
    {"name": "gaol", "belt": 1905, "is": "prison"},
    {"name": "cemetery", "belt": 1905, "at": on_edge(1905, 100)},
    {"name": "barracks", "belt": 1905, "at": on_edge(1905, -20)},
    {"name": "rail_yard", "belt": 1905, "at": on_edge(1905, 150)},
    {"name": "gasworks", "belt": 1905, "at": on_edge(1905, 125)},
    {"name": "park", "belt": 1905, "at": on_edge(1905, -160)},
    {"name": "college", "belt": 1950, "is": "college"},
    {"name": "stadium", "belt": 1950, "is": "stadium"},
    {"name": "race_oval", "belt": 1950, "is": "race_oval"},
    {"name": "allotments", "belt": 1950, "at": on_edge(1950, 80)},
    {"name": "water_works", "belt": 1950, "at": on_edge(1950, -110)},
]
for _f in FRINGE:
    if "is" in _f:
        _f["at"] = ([p["at"] for p in PLACES if p["name"] == _f["is"] and "at" in p] or [d["at"] for d in DISTRICTS if d["name"] == _f["is"]])[0]


def story_checks(check):
    """Step 1's own checks: that the data says what Part 2 asked, before --growth judges it."""
    run = RING_LINE["run"]
    for s in RING_STRETCHES:
        for p in s["table"]:
            check("the new ring line passes within 200 m of Part 2's place %s (%s)" % (p, s["name"]), to_run(p, run) <= 200, round(to_run(p, run)))
    gaps = [math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(run, run[1:])]
    turns = []
    for a, b, c in zip(run[-2:-1] + run[:-1], run, run[1:]):
        h0, h1 = math.atan2(b[1] - a[1], b[0] - a[0]), math.atan2(c[1] - b[1], c[0] - b[0])
        turns.append(abs(math.degrees((h1 - h0 + math.pi) % (2 * math.pi) - math.pi)))
    check("the new ring line's places are 20 to 100 m apart and it bends at most 20 degrees at a place",
          20.0 <= min(gaps) and max(gaps) <= 100.5 and max(turns) <= 20.0, [round(min(gaps)), round(max(gaps)), round(max(turns), 1)])
    region = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "mods", "base", "maps", "region.json")
    if os.path.exists(region):
        g = json.load(open(region, encoding="utf-8"))["grid"]
        out = ["%s" % [(g["origin"][0] + i) * 100, (g["origin"][1] + j) * 100] for j, row in enumerate(g["rows"]) for i, ch in enumerate(row)
               if ch != "." and not inside([(g["origin"][0] + i) * 100.0, (g["origin"][1] + j) * 100.0], run)]
        built = sum(1 for row in g["rows"] for ch in row if ch != ".")
        check("every built square of region.json (%d) is inside the new ring line (Part 3: no block moves)" % built, not out, out[:4])
    for d in DISTRICTS:
        check("district %s is inside the new ring line" % d["name"], inside(d["at"], run), round(to_run(d["at"], run)))
    for place in PLACES:
        if "at" not in place or place.get("outside") or place["name"] == "dam":
            continue
        if place["name"] == "general_hospital":
            check("general_hospital is beside the new ring line, for the ambulances (within 600 m)", to_run(place["at"], run) < 600, round(to_run(place["at"], run)))
        else:
            check("%s is inside the new ring line" % place["name"], inside(place["at"], run), round(to_run(place["at"], run)))
    want = {"main": 2, "east": 1, "outflow": 0}
    for river in RIVERS:
        x = crossings(run, river["run"])
        check("the new ring line crosses the %s river %d times" % (river["name"], want[river["name"]]), len(x) == want[river["name"]], x)
        dry = [p for p in run if to_run(p, river["run"]) < river["width"] / 2 + 40 and all(math.hypot(p[0] - q[0], p[1] - q[1]) > 250 for q in x)]
        check("away from its bridges the new ring line keeps 40 m or more off the %s river's water" % river["name"], not dry, dry[:3])
    for road in MOTORWAYS + [OLD_HIGHWAY] + RADIALS:
        want_x = 2 if road in MOTORWAYS else 1
        x = crossings(run, road["run"])
        check("the %s crosses the new ring line %d times" % (road["name"], want_x), len(x) == want_x, x)
    for r in RADIALS:
        check("%s stays clear of the airport (900 m) and the reservoir" % r["name"],
              to_run(AIRPORT["at"], r["run"]) > 900 and not any(math.hypot((p[0] - LAKES[0]["at"][0]) / LAKES[0]["rx"], (p[1] - LAKES[0]["at"][1]) / LAKES[0]["rz"]) < 1.1
                                                             for a, b in zip(r["run"], r["run"][1:]) for p in [[a[0] + (b[0] - a[0]) * k / 50, a[1] + (b[1] - a[1]) * k / 50] for k in range(51)]),
              round(to_run(AIRPORT["at"], r["run"])))
    farm = [r for r in RADIALS if r["name"] == "farm_road"][0]
    x = crossings(farm["run"], RIVERS[0]["run"])
    wet = [p for a, b in zip(farm["run"], farm["run"][1:]) for p in [[a[0] + (b[0] - a[0]) * k / 40, a[1] + (b[1] - a[1]) * k / 40] for k in range(41)]
           if to_run(p, RIVERS[0]["run"]) < 60 and all(math.hypot(p[0] - q[0], p[1] - q[1]) > 150 for q in x)]
    check("the farm road crosses the Wend once, at its bar, and keeps off the water after", len(x) == 1 and not wet, [x, wet[:2]])
    for v in VILLAGES:
        road = ([r for r in RADIALS if r["name"] == v["on"]] or [OLD_HIGHWAY])[0]
        wet = min(to_run(v["at"], r["run"]) - r["width"] / 2 for r in RIVERS)
        check("village %s is within 150 m of %s, %s the new ring line, on dry ground" % (v["name"], v["on"], "inside" if v["inside_ring"] else "outside"),
              to_run(v["at"], road["run"]) <= 150 and inside(v["at"], run) == v["inside_ring"] and wet > 100, [round(to_run(v["at"], road["run"])), round(wet)])
    c = CIRCLE["at"]
    for e in EDGES:
        er = edge_run(e)
        check("the %d edge is inside the new ring line, 150 m or more from it" % e["year"], all(inside(p, run) and to_run(p, run) >= 150 for p in er),
              round(min(to_run(p, run) for p in er)))
    check("the 1905 edge lies 250 m or more inside the 1950 edge, at every bearing",
          all(edge_reach(EDGES[1], b) - edge_reach(EDGES[0], b) >= 250 for b in range(-180, 180)), min(edge_reach(EDGES[1], b) - edge_reach(EDGES[0], b) for b in range(-180, 180)))
    for f in FRINGE:
        e = [x for x in EDGES if x["year"] == f["belt"]][0]
        d = to_run(f["at"], edge_run(e, 1))
        wet = min(to_run(f["at"], r["run"]) - r["width"] / 2 for r in RIVERS)
        check("fringe site %s is within 200 m of the %d edge, inside the ring, on dry ground" % (f["name"], f["belt"]),
              d <= 200 and inside(f["at"], run) and wet > 100, [round(d), round(wet)])
    lore = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "mods", "base", "lore", "city.json")
    if os.path.exists(lore):
        lo = json.load(open(lore, encoding="utf-8"))
        years = {r["way"]: r["built"] for r in lo["roads"]}
        mine = {r["name"]: r["built"] for r in MOTORWAYS + [OLD_HIGHWAY] + RADIALS + [RING_LINE]}
        check("every road's built year is the lore's", all(mine.get(k) == v for k, v in years.items() if k != "ring") and years.get("ring") == RING_BUILT,
              {k: [v, mine.get(k)] for k, v in years.items() if mine.get(k if k != "ring" else "ring_line") != v})
        ids = set(s.get("place") for s in RING_LINE["stretches"]) | set(r["place"] for r in RING_LINE["ramps"]) | set(p["name"] for p in PLACES)
        check("every landmark of the lore has its place in the layout", all(l["place"] in ids for l in lo["landmarks"]),
              [l["place"] for l in lo["landmarks"] if l["place"] not in ids])
        check("the lore's villages are the layout's, on the same roads", sorted((v["id"], v["on"]) for v in lo["villages"]) == sorted((v["name"], v["on"]) for v in VILLAGES), "")


def checks():
    out = []

    def check(what, ok, got):
        out.append((ok, what, got))

    towns = TOWNS
    if "--break" in sys.argv:   # P100: the first town put inside the ring, in memory (the check must go red)
        towns = [dict(TOWNS[0], at=[0.0, 0.0])] + TOWNS[1:]
    for town in towns:
        gap = ring_gap(town["at"])
        check("%s is out of a pilot's sight from the ring (more than %d m beyond it)" % (town["name"], SIGHT + 1500),
              gap > SIGHT + 1500, round(gap))
        p = town["at"]
        edge = min(p[0] - EDGE[0], EDGE[2] - p[0], p[1] - EDGE[1], EDGE[3] - p[1])
        check("%s has country behind it (2 km or more to the map's edge)" % town["name"], edge >= 2000, round(edge))
    for i, a in enumerate(TOWNS):
        for b in TOWNS[i + 1:]:
            d = math.hypot(a["at"][0] - b["at"][0], a["at"][1] - b["at"][1])
            check("from over %s you cannot see %s (more than twice a pilot's sight apart)" % (a["name"], b["name"]),
                  d > 2 * SIGHT, round(d))
    check("from over the middle a pilot does not see past the ring's far country (the edge is more than twice the sight away)",
          min(-EDGE[0], EDGE[2], -EDGE[1], EDGE[3]) > 2 * SIGHT, [round(-EDGE[0]), round(-EDGE[1])])
    for road in MOTORWAYS:
        check("the %s motorway crosses the ring twice" % road["name"], ring_crossings(road["run"]) == 2, ring_crossings(road["run"]))
    for river in RIVERS:
        if "into" in river:
            other = [r for r in RIVERS if r["name"] == river["into"]][0]
            d = to_run(river["run"][-1], other["run"])
            check("the %s river ends in the %s river" % (river["name"], river["into"]), d < other["width"], round(d))
            if river["name"] != "east":
                continue
            check("and they meet inside the ring, beside downtown", ring_gap(river["run"][-1]) < 0
                  and math.hypot(river["run"][-1][0] - CIRCLE["at"][0], river["run"][-1][1] - CIRCLE["at"][1]) < 2500,
                  round(ring_gap(river["run"][-1])))
    for d in DISTRICTS:
        check("%s is inside the ring" % d["name"], ring_gap(d["at"]) < -200, round(ring_gap(d["at"])))
    check("the airport is outside the ring, and its runway clear of it", ring_gap(AIRPORT["at"]) > AIRPORT["runway"] / 2,
          round(ring_gap(AIRPORT["at"])))
    for line in METRO:
        ends = math.hypot(line["run"][0][0] - CIRCLE["at"][0], line["run"][0][1] - CIRCLE["at"][1])
        far = min(math.hypot(line["run"][-1][0] - t["at"][0], line["run"][-1][1] - t["at"][1]) for t in TOWNS)
        check("the metro's %s runs from downtown's circle to a town, and leaves the ring once" % line["name"],
              ends < 1 and far < 1 and ring_crossings(line["run"]) == 1, [round(ends), round(far), ring_crossings(line["run"])])
    check("the airport is a stop on the metro's airport line", to_run(AIRPORT["at"], METRO[2]["run"]) < 100 and "airport" in METRO[2]["stops"],
          round(to_run(AIRPORT["at"], METRO[2]["run"])))
    served = set(stop for line in METRO for stop in line["stops"])
    check("every town but the mill town is on the metro", sorted(t["name"] for t in TOWNS if t["name"] not in served) == ["mill_town"],
          sorted(t["name"] for t in TOWNS if t["name"] not in served))
    old = OLD_HIGHWAY["run"]
    check("the old highway leaves downtown, leaves the ring once and reaches the map's north-west corner",
          old[0] == CIRCLE["at"] and ring_crossings(old) == 1 and old[-1][0] - EDGE[0] < 500 and old[-1][1] - EDGE[1] < 500,
          [ring_crossings(old), round(old[-1][0] - EDGE[0]), round(old[-1][1] - EDGE[1])])
    check("the old highway passes the mill town (within 1 km of its middle)", to_run(town_at("mill_town"), old) < 1000, round(to_run(town_at("mill_town"), old)))
    near = min(to_run(p, RIVERS[0]["run"]) for a, b in zip(old, old[1:]) for p in [[a[0] + (b[0] - a[0]) * k / 40.0, a[1] + (b[1] - a[1]) * k / 40.0] for k in range(41)])
    check("the old highway keeps to one bank of the main river (never nearer than 100 m)", near > 100, round(near))
    check("the farm town is south-west and the quarry town south-east", town_at("farm_town")[0] < 0 < town_at("farm_town")[1] and town_at("quarry_town")[0] > 0 and town_at("quarry_town")[1] > 0,
          [town_at("farm_town"), town_at("quarry_town")])
    # The eras.
    reaches = [e["reach"] for e in ERAS]
    check("the eras follow one another, and the city never shrinks", all(a["years"][1] < b["years"][0] for a, b in zip(ERAS, ERAS[1:]))
          and all(a <= b for a, b in zip(reaches, reaches[1:])), [e["years"] for e in ERAS])
    c = CIRCLE["at"]
    half = CORE["across"] / 2
    bank = min(to_run(p, RIVERS[0]["run"]) for p in [[c[0] - half, c[1] + k * half / 4.0] for k in range(-4, 5)])
    check("the plat is set back from the main river (its west side is 100 m or more from the bank)", bank > 100, round(bank))
    for d in DISTRICTS:
        far = math.hypot(d["at"][0] - c[0], d["at"][1] - c[1])
        before = ERAS[ERA[d["era"]] - 1]["reach"]
        check("%s (%s) lies where the city was growing in its era: %d to %d m from the circle" % (d["name"], d["era"], before, ERAS[ERA[d["era"]]]["reach"] + 400),
              (d["era"] == "plat" and far <= ERAS[ERA["plat"]]["reach"]) or before < far <= ERAS[ERA[d["era"]]]["reach"] + 400, round(far))
    turns = {}
    for d in DISTRICTS:
        turns.setdefault(d["era"], set()).add(d["grid_turn"])
    check("the plat's streets run by the compass, and each later era has streets that do not", turns["plat"] == {0.0}
          and all(any(t != 0.0 for t in turns[e]) for e in turns if e != "plat"), {e: sorted(t) for e, t in turns.items()})
    for place in PLACES:
        if "run" in place:
            continue
        far = math.hypot(place["at"][0] - c[0], place["at"][1] - c[1])
        era = ERA[place["era"]]
        if place.get("outside"):
            check("%s (%s) is outside the ring" % (place["name"], place["era"]), ring_gap(place["at"]) > 300, round(ring_gap(place["at"])))
        elif place["name"] == "dam":
            lake = LAKES[0]
            check("the dam is on the reservoir's shore, where its outflow leaves", abs(math.hypot((place["at"][0] - lake["at"][0]) / lake["rx"], (place["at"][1] - lake["at"][1]) / lake["rz"]) - 1.0) < 0.05
                  and place["at"] == [r for r in RIVERS if r["name"] == "outflow"][0]["run"][0], place["at"])
        elif place["era"] == "plat":
            check("%s is inside the plat's reach" % place["name"], far <= ERAS[ERA["plat"]]["reach"] + 300, round(far))
        elif place["era"] == "works":
            check("%s is where the two rivers meet" % place["name"], to_run(place["at"], RIVERS[0]["run"]) < 200, round(to_run(place["at"], RIVERS[0]["run"])))
        else:
            edge = ERAS[era - 1]["reach"]
            check("%s (%s) went just past the edge of the city of its day (%d m), and inside the ring" % (place["name"], place["era"], edge),
                  far > edge and ring_gap(place["at"]) < -150, [round(far), round(ring_gap(place["at"]))])
        if "by" in place:
            river = [r for r in RIVERS if r["name"] == place["by"]][0]
            check("%s is on the %s river's bank" % (place["name"], place["by"]), to_run(place["at"], river["run"]) < 300, round(to_run(place["at"], river["run"])))
        elif place["name"] != "dam":
            wet = min(to_run(place["at"], r["run"]) - r["width"] for r in RIVERS)
            check("%s is on dry ground (100 m or more from any river)" % place["name"], wet > 100, round(wet))
    canal = [p for p in PLACES if p["name"] == "canal"][0]["run"]
    check("the canal leaves the main river above the plat and comes back to it below", to_run(canal[0], RIVERS[0]["run"]) < 80 and to_run(canal[-1], RIVERS[0]["run"]) < 80
          and canal[0][1] < c[1] - half and canal[-1][1] > c[1] + half, [round(to_run(canal[0], RIVERS[0]["run"])), round(to_run(canal[-1], RIVERS[0]["run"]))])
    check("the mill town is on the main river", to_run(TOWNS[0]["at"], RIVERS[0]["run"]) < 400, round(to_run(TOWNS[0]["at"], RIVERS[0]["run"])))
    works = [p for p in PLACES if p["name"] == "pharma_works"][0]["at"]
    mw = [m for m in MOTORWAYS if m["name"] == "north_south"][0]["run"]
    east_of = min(abs(p[0] - works[0]) for p in mw if abs(p[1] - works[1]) < 300) if any(abs(p[1] - works[1]) < 300 for p in mw) else 0
    check("the pharmaceutical works is where walaby's sketch puts it: about 8 km north of the ring's middle and 0.6 km west, "
          "1 to 1.5 km west of the north motorway, east of the Old Highway, 5 to 6 km from Tolvermill",
          abs(works[1] + 8000) < 400 and abs(works[0] + 600) < 300 and 1000 <= east_of <= 1500
          and to_run(works, OLD_HIGHWAY["run"]) > 1500 and 5000 <= math.hypot(works[0] - town_at("mill_town")[0], works[1] - town_at("mill_town")[1]) <= 6000,
          [works, round(east_of), round(to_run(works, OLD_HIGHWAY["run"])), round(math.hypot(works[0] - town_at("mill_town")[0], works[1] - town_at("mill_town")[1]))])
    story_checks(check)
    return out


def layout():
    return {
        "about": "The new map's layout in metres (x east, z south). Written by tools/make_layout.py: change that, not this.",
        "edge": EDGE, "sight": SIGHT,
        "ring": dict(RING, run=ring_run(), built=RING_BUILT),
        "motorways": MOTORWAYS, "rivers": RIVERS, "lakes": LAKES, "circle": CIRCLE,
        "districts": DISTRICTS, "towns": TOWNS, "airport": AIRPORT, "country_grid": COUNTRY_GRID,
        "metro": METRO, "old_highway": OLD_HIGHWAY,
        "eras": ERAS, "core": CORE, "places": PLACES, "levees": LEVEES,
        "country_built": BUILT["country"],
        "plat_corners": plat_corners(),
        "ring_line": RING_LINE, "radials": RADIALS, "boulevard": BOULEVARD, "villages": VILLAGES,
        "edges": [dict(e, reach={str(k): v for k, v in e["reach"].items()}, run=edge_run(e)) for e in EDGES],
        "fringe": FRINGE,
    }


def svg():
    s = 1.0 / M

    def xy(p):
        return "%.1f,%.1f" % ((p[0] - EDGE[0]) * s, (p[1] - EDGE[1]) * s)

    def line(run, colour, width, extra=""):
        return '<polyline points="%s" fill="none" stroke="%s" stroke-width="%s" %s/>' % (" ".join(xy(p) for p in run), colour, width, extra)

    w, h = (EDGE[2] - EDGE[0]) * s, (EDGE[3] - EDGE[1]) * s
    out = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" font-family="sans-serif" font-size="11">' % (w, h),
           '<rect width="%d" height="%d" fill="#EAF3DE"/>' % (w, h)]
    k = math.ceil(EDGE[0] / COUNTRY_GRID) * COUNTRY_GRID
    while k < EDGE[2]:
        out.append(line([[k, EDGE[1]], [k, EDGE[3]]], "#B4B2A9", 0.6))
        k += COUNTRY_GRID
    k = math.ceil(EDGE[1] / COUNTRY_GRID) * COUNTRY_GRID
    while k < EDGE[3]:
        out.append(line([[EDGE[0], k], [EDGE[2], k]], "#B4B2A9", 0.6))
        k += COUNTRY_GRID
    ring = ring_run()
    out.append('<polygon points="%s" fill="#F1EFE8"/>' % " ".join(xy(p) for p in ring))
    for lake in LAKES:
        out.append('<ellipse cx="%s" cy="%s" rx="%.1f" ry="%.1f" fill="#85B7EB"/>' % (*xy(lake["at"]).split(","), lake["rx"] * s, lake["rz"] * s))
    for river in RIVERS:
        out.append(line(river["run"], "#378ADD", max(2.0, river["width"] * s * 2), 'stroke-linecap="round"'))
    c = CIRCLE["at"]
    for dx, dz in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
        r = CIRCLE["avenues"] * 0.7071
        out.append(line([c, [c[0] + dx * r, c[1] + dz * r]], "#5F5E5A", 1.2))
    out.append(line(ring, "#D85A30", 3))
    for road in MOTORWAYS:
        out.append(line(road["run"], "#D85A30", 3))
    for place in PLACES:
        if place.get("outside") or place["name"] == "dam":
            x, y = [float(v) for v in xy(place["at"]).split(",")]
            out.append('<rect x="%.1f" y="%.1f" width="8" height="8" fill="#444441"/>' % (x - 4, y - 4))
            out.append('<text x="%.1f" y="%.1f" text-anchor="middle" fill="#2C2C2A">%s</text>' % (x, y - 8, place["name"].replace("_", " ")))
    out.append(line(OLD_HIGHWAY["run"], "#B5764F", 2))
    for metro in METRO:
        out.append(line(metro["run"], "#A144A8", 2))
    for place in TOWNS + [dict(AIRPORT, name="airport")]:
        x, y = [float(v) for v in xy(place["at"]).split(",")]
        out.append('<rect x="%.1f" y="%.1f" width="12" height="12" fill="#444441"/>' % (x - 6, y - 6))
        out.append('<text x="%.1f" y="%.1f" text-anchor="middle" fill="#2C2C2A">%s</text>' % (x, y + 22, place["name"].replace("_", " ")))
    for d in DISTRICTS:
        x, y = [float(v) for v in xy(d["at"]).split(",")]
        out.append('<circle cx="%.1f" cy="%.1f" r="2" fill="#2C2C2A"/>' % (x, y))
    # Future site only. Keep this overlay out of the playable region and transit data.
    x, y = map(float, xy((4250, -2950)).split(","))
    out.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="#A5D6A7" stroke="#14573B" stroke-dasharray="3 1"/>' % (x, y, 400 * s, 400 * s))
    out.append(line([(4650, -2550), (5050, -2150)], "#14573B", 1))
    out.append('<text x="%s" y="%s" font-size="9" fill="#14573B">Forest arcology (hold)</text>' % tuple(xy((5100, -1950)).split(",")))
    x, y = [float(v) for v in xy(TOWNS[0]["at"]).split(",")]
    out.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="none" stroke="#534AB7" stroke-width="1.5" stroke-dasharray="5 4"/>' % (x, y, SIGHT * s))
    out.append(line([[EDGE[0] + 400, EDGE[3] - 400], [EDGE[0] + 2400, EDGE[3] - 400]], "#2C2C2A", 2))
    out.append('<text x="12" y="%d" fill="#2C2C2A">2 km; the dashed circle is a pilot\'s sight; purple: metro; brown: the old highway</text>' % (h - 16))
    out.append("</svg>")
    return "\n".join(out) + "\n"


def svg_city():
    """The city alone, at 4 m to a unit: the ring, the eras' reaches, and what stands where."""
    s = 1.0 / 4.0
    west, north = -3900.0, -3800.0

    def xy(p):
        return "%.1f,%.1f" % ((p[0] - west) * s, (p[1] - north) * s)

    def line(run, colour, width, extra=""):
        return '<polyline points="%s" fill="none" stroke="%s" stroke-width="%s" %s/>' % (" ".join(xy(p) for p in run), colour, width, extra)

    size = 7800 * s
    out = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" font-family="sans-serif" font-size="26">' % (size, size + 140),
           '<rect width="%d" height="%d" fill="#EAF3DE"/>' % (size, size + 140),
           '<polygon points="%s" fill="#F1EFE8"/>' % " ".join(xy(p) for p in ring_run())]
    c = CIRCLE["at"]
    cx, cy = [float(v) for v in xy(c).split(",")]
    shades = {"motorway": "#ECE9DF", "streetcar": "#E4DFD0", "rail": "#D9D2BE", "plat": "#CBC2A8"}
    for era in reversed(ERAS):
        if era["name"] in shades and era["name"] != "motorway":
            out.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s"/>' % (cx, cy, era["reach"] * s, shades[era["name"]]))
    half = CORE["across"] / 2 * s
    out.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="none" stroke="#5F5E5A" stroke-width="3"/>' % (cx - half, cy - half, half * 2, half * 2))
    for river in RIVERS:
        out.append(line(river["run"], "#378ADD", max(6.0, river["width"] * s), 'stroke-linecap="round"'))
    for place in PLACES:
        if "run" in place:
            out.append(line(place["run"], "#85B7EB", 5))
    for dx, dz in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
        r = CIRCLE["avenues"] * 0.7071
        out.append(line([c, [c[0] + dx * r, c[1] + dz * r]], "#5F5E5A", 4))
    out.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="#F1EFE8" stroke="#5F5E5A" stroke-width="4"/>' % (cx, cy, CIRCLE["radius"] * s))
    out.append(line(OLD_HIGHWAY["run"], "#B5764F", 7))
    for metro in METRO:
        out.append(line(metro["run"], "#A144A8", 7))
    out.append(line(ring_run(), "#D85A30", 10, 'stroke-opacity="0.35"'))
    for road in MOTORWAYS:
        out.append(line(road["run"], "#D85A30", 10))
    # The city's story, step 1: the old edges, the town roads, Ditch Walk, the 1968 ring
    # (its levels by colour), the stub, the junctions, the villages and the fringe sites.
    for e in EDGES:
        out.append(line(edge_run(e), "#888780", 3, 'stroke-dasharray="%s"' % ("6 10" if e["year"] == 1905 else "22 10")))
    for r in RADIALS:
        out.append(line(r["run"], "#B5764F", 7))
    out.append(line(BOULEVARD["run"], "#3B6D11", 12))
    level_colour = {"land": "#993C1D", "bank": "#C0582E", "trench": "#2C2C2A", "rise": "#7A4A3A", "levee": "#6E5A9E", "viaduct": "#1F6FB5"}
    run = RING_LINE["run"]
    along = run_along(run)
    for st in RING_LINE["stretches"]:
        idx = [i for i, s in enumerate(along) if st["from"] - 1 <= s <= st["to"] + 1]
        part = run[max(0, idx[0] - 1):idx[-1] + 2]      # one place either side: the stretches meet
        out.append(line(part, level_colour[st["level"]], 16))
    out.append(line(RING_LINE["ramps"][0]["run"], "#1F6FB5", 9))
    for j in RING_LINE["junctions"]:
        x, y = [float(v) for v in xy(j["at"]).split(",")]
        out.append('<circle cx="%.1f" cy="%.1f" r="22" fill="none" stroke="#2C2C2A" stroke-width="5"/>' % (x, y))
    for v in VILLAGES:
        x, y = [float(v_) for v_ in xy(v["at"]).split(",")]
        out.append('<circle cx="%.1f" cy="%.1f" r="14" fill="#3B6D11"/>' % (x, y))
        out.append('<text x="%.1f" y="%.1f" fill="#3B6D11">%s</text>' % (x + 18, y - 10, v["name"]))
    for f in FRINGE:
        if "is" in f:
            continue
        x, y = [float(v) for v in xy(f["at"]).split(",")]
        out.append('<rect x="%.1f" y="%.1f" width="16" height="16" fill="#888780"/>' % (x - 8, y - 8))
        out.append('<text x="%.1f" y="%.1f" fill="#5F5E5A">%s</text>' % (x + 14, y + 8, f["name"].replace("_", " ")))
    for d in DISTRICTS:
        x, y = [float(v) for v in xy(d["at"]).split(",")]
        out.append('<text x="%.1f" y="%.1f" text-anchor="middle" fill="#5F5E5A" font-style="italic" transform="rotate(%.0f %.1f %.1f)">%s</text>' % (
            x, y, -d["grid_turn"], x, y, d["name"].replace("_", " ")))
    for place in PLACES:
        if "run" in place or place["name"] == "dam" or abs(place["at"][0]) > 3800 or abs(place["at"][1]) > 3800:
            continue
        x, y = [float(v) for v in xy(place["at"]).split(",")]
        out.append('<rect x="%.1f" y="%.1f" width="18" height="18" fill="#2C2C2A"/>' % (x - 9, y - 9))
        out.append('<text x="%.1f" y="%.1f" fill="#2C2C2A">%s</text>' % (x + 16, y + 9, place["name"].replace("_", " ")))
    out.append('<text x="20" y="%d" fill="#2C2C2A">The city inside the ring. Darkest: the plat (to %d). Then what the railway years added (to %d), the streetcar years (to %d), the motorway years.</text>' % (
        size + 40, ERAS[1]["years"][1], ERAS[2]["years"][1], ERAS[4]["years"][1]))
    out.append('<text x="20" y="%d" fill="#2C2C2A">Tilted names: that district\'s streets are turned that much from the compass. Brown: the old highway. Purple: the metro. Pale blue: the canal.</text>' % (size + 80))
    out.append('<text x="20" y="%d" fill="#2C2C2A">Faint orange: today\'s ring. Thick: the ring of 1968 (red on the land or a bank, black in the cut, violet on the levee, blue on the trestle, with the stub); circles: its junctions. Grey dashes: the edges of 1905 and 1950. Green: Ditch Walk and the villages.</text>' % (size + 120))
    out.append("</svg>")
    return "\n".join(out) + "\n"


def main():
    results = checks()
    for ok, what, got in results:
        print("%s  %s  %s" % ("ok  " if ok else "FAIL", what, got))
    failed = [r for r in results if not r[0]]
    if "--check" not in sys.argv and not failed:
        folder = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "art", "map")
        os.makedirs(folder, exist_ok=True)
        with open(os.path.join(folder, "layout.json"), "w", encoding="utf-8", newline="\n") as f:
            json.dump(layout(), f, indent=1)
            f.write("\n")
        with open(os.path.join(folder, "layout.svg"), "w", encoding="utf-8", newline="\n") as f:
            f.write(svg())
        with open(os.path.join(folder, "layout_city.svg"), "w", encoding="utf-8", newline="\n") as f:
            f.write(svg_city())
        print("wrote art/map/layout.json, art/map/layout.svg and art/map/layout_city.svg")
    print("LAYOUT: %s (%d checks, %d failed; the map is %.1f km by %.1f km, the ring %.1f km across)" % (
        "FAIL" if failed else "PASS", len(results), len(failed),
        (EDGE[2] - EDGE[0]) / 1000, (EDGE[3] - EDGE[1]) / 1000, RING["rx"] * 2 / 1000))
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
