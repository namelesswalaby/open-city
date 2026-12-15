#!/usr/bin/env python3
"""Oxgate's downtown (item 6 of docs/towns/oxgate.md), the first detail drawing: its streets, blocks and buildings.

    python tools/plan_oxgate_downtown.py         runs the checks on the drawing's own numbers (PLAN_DOWNTOWN: PASS / FAIL)
    python tools/make_town_plan.py oxgate_downtown   draws it, to art/map/plan_oxgate_downtown.svg

The layout is data below; layout() turns it into street centre lines with their widths, lots and buildings as
polygons, and the numbered items the plan's text refers to. Nothing here changes the game.

The grid is the map's own: streets on the edges of its 100 m squares (Water Street, x -8050, and Main, the
national road at z 7950, are mile roads already in region.json), so every block is one square, an alley down
its middle, and its lots front the streets either side. Market Road, the diagonal from the old village to the
corner of Water and Main, is already on the map too (farm_town_link) and stays: the blocks it cuts get
wedge-shaped corner buildings. x is east, z is south.
"""
import json
import math
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import plan_junctions as J                                  # noqa: E402  (who gives way, crossings, railroad gates)
BOX = [-8360, 7440, -7180, 8340]

# Right-of-way widths, metres (kerb line to kerb line plus the pavements).
W_MAIN, W_WATER, W_STREET, W_ALLEY, W_MARKET = 22, 22, 22, 6.2, 18    # an alley is a fire lane: 20 ft at least (IFC 503.2.1)
# Main and Water at 22 m, lot to lot, as the game builds them today (item 516; staging/chatgpt/oxgate_mile_roads.md): two
# lanes of a country way, 14 m of asphalt between two blocks and a 4 m walk each side. Every lot that fronts them
# takes its edge from these three, never a number of its own.
WATER_EAST = -8050 + W_WATER / 2    # x -8039: the first lot east of Water Street
MAIN_N, MAIN_S = 7950 - W_MAIN / 2, 7950 + W_MAIN / 2      # z 7939 and 7961: Main's two frontages
HS = W_STREET / 2                    # a street's half: the game's own street between two blocks is 22 m from lot to lot
#                                    (core/square.gd: a 14 m roadway, a 4 m pavement each side), so a block's lots are 78 m across
RAIL_HALF = 8                        # the railroad's own land either side of the track's centre
RAIL_CLEAR = 20                      # no building nearer a track's centre than this (draft 6's rule)
RIVER_X, RIVER_W = -8230, 180        # the river's centre line through downtown, and its width
BANK = RIVER_X + RIVER_W / 2         # the east bank, x -8140
BANK_CLEAR = 20

XS = [-8050, -7950, -7850, -7750, -7650, -7550, -7450]     # north-south streets: Water, First .. Fifth, Mill
XNAMES = ["Water Street", "First Street", "Second Street", "Third Street", "Fourth Street", "Fifth Street", "Mill Street"]
ZS = [7650, 7750, 7850, 7950, 8050, 8150, 8250]            # east-west streets
ZNAMES = ["Depot Street", "Elm Street", "Cherry Street", "Main Street", "Court Street", "Walnut Street", "Poplar Street"]

RAIL1 = [[-7270, 7540], [-7300, 7700], [-7358, 7950], [-7450, 8300]]           # the first railroad (draft 6, item 14)
RAIL2 = [[-8500, 7450], [-8230, 7500], [-7780, 7540], [-7270, 7540], [-6700, 7500]]   # the second (item 15)
MARKET = [[-7425, 7200], [-7737.5, 7575], [-8050, 7950]]  # farm_town_link's last stretch, as it is on the map


# A street's cross-section by its width, building line to building line: (roadway, pavement each side, verge each
# side), metres. The roadway holds the lanes and the parked cars; the verge is the tree lawn or, on Main, the
# pavement's furnishing strip. WALK_MIN is the least clear pavement: 1.5 m (5 ft), room for two wheelchairs to pass.
SECTIONS = {40: (27.0, 2.5, 4.0),       # the highway: four 3.5 m lanes, a 5 m median, two 4 m shoulders
            22: (14.0, 4.0, 0.0),       # every street, Main and Water too (item 516), as the game builds it: a 14 m roadway, a 4 m pavement each side
            18: (11.0, 2.0, 1.5)}       # Market Road, a country road through town
WALK_MIN = 1.5


def dress(streets):
    """Give every public street its roadway width, for the drawing."""
    for s in streets:
        if s["kind"] in ("street", "existing") and s["w"] in SECTIONS:
            s["carriage"] = SECTIONS[s["w"]][0]
    return streets


def sidewalk_check(streets):
    """(good, why): every public street has a cross-section that fills its width, with a pavement on both sides."""
    public = [s for s in streets if s["kind"] in ("street", "existing")]
    none = sorted(set(s["name"] or "unnamed" for s in public if s["w"] not in SECTIONS))
    wrong = [w for w, (road, walk, verge) in SECTIONS.items() if abs(road + 2 * walk + 2 * verge - w) > 0.01 or walk < WALK_MIN]
    least = min(SECTIONS[s["w"]][1] for s in public if s["w"] in SECTIONS) if public else 0
    return (not none and not wrong and bool(public),
            "%d public streets, the narrowest pavement %.1f m%s" % (len(public), least, (": no section for %s" % none[:3]) if none else ""))


# Street classes for junction control (tools/plan_junctions.py): A the mile roads; B the streets that carry traffic
# through downtown (to the flats, the fire house, the north side, the university, the market); the rest are local.
CLASSES = {"Main Street": "A", "Water Street": "A", "Second Street": "B", "Fourth Street": "B", "Mill Street": "B",
           "Elm Street": "B", "Market Road": "B"}


def street_list():
    """Every street, alley and road as {name, line, w, kind}."""
    s = [{"name": "Water Street", "line": [[-8050, 7300], [-8050, 8340]], "w": W_WATER, "kind": "existing"},
         {"name": "Main Street", "line": [[-8360, 7950], [-7180, 7950]], "w": W_MAIN, "kind": "existing"},
         {"name": "Market Road", "line": MARKET, "w": W_MARKET, "kind": "existing"}]
    for x, nm in zip(XS[1:6], XNAMES[1:6]):                 # First to Fifth: from Depot Street to the glass works' fence
        s.append({"name": nm, "line": [[x, 7650], [x, 8318]], "w": W_STREET, "kind": "street"})
    s.append({"name": "Mill Street", "line": [[-7450, 7300], [-7450, 8150]], "w": W_STREET, "kind": "street"})
    ends = {7650: -7330, 7750: -7180, 7850: -7450, 8050: -7450, 8150: -7450, 8250: -7550}   # Depot to the station; Elm over the tracks
    for z, nm in zip(ZS, ZNAMES):
        if z == 7950:
            continue
        s.append({"name": nm, "line": [[-8050, z], [ends[z], z]], "w": W_STREET, "kind": "street"})
    for zi in range(len(ZS) - 1):                           # an alley down the middle of every block, east to west
        zc = (ZS[zi] + ZS[zi + 1]) / 2
        for xi in range(len(XS) - 1):
            if (xi, zi + 1) in NO_ALLEY:
                continue
            s.append({"name": "", "line": [[XS[xi] + HS, zc], [XS[xi + 1] - HS, zc]], "w": W_ALLEY, "kind": "alley"})
    # The team-track lane behind the freight row, along the second railroad's own land: the row's back doors and loading.
    # It stops either side of Market Road (bollards): nothing may join a street within 30 m of a railroad crossing.
    s.append({"name": "", "line": [[WATER_EAST, 7552], [-7734, 7552]], "w": W_ALLEY, "kind": "alley"})
    s.append({"name": "", "line": [[-7702, 7552], [-7461, 7552]], "w": W_ALLEY, "kind": "alley"})
    return s


# Blocks are named by (column, row): column 0 lies between Water and First, 5 between Fifth and Mill, 6 east of Mill;
# row 0 is the freight row between the second railroad and Depot Street, row 1 Depot to Elm, .. row 6 Walnut to Poplar.
# Each half-block is "shops" (the default: shops with flats above), "parking", or a list of explicit lots
# (width, use, storeys, label) laid from the west, the rest filled with shops. Uses colour the drawing.
GREEN = (4, 4)                                              # the courthouse square
NO_ALLEY = {GREEN, (5, 2), (3, 2), (6, 1), (6, 2), (5, 5)}         # the square, and whole blocks one building holds
HALF = {
    # row 1, Depot to Elm: the river warehouses on Water Street, a farm supply off Market Road, the hotel by the station
    (0, 1, "N"): [(40, "works", 4, "river"), (42, "works", 3, "")],
    (0, 1, "S"): [(25, "church", 2, "church")],
    (2, 1, "N"): [(30, "works", 1, "feed")],
    (4, 1, "N"): "parking", (4, 1, "S"): "parking",
    (6, 1, "*"): [(70, "hotel", 8, "hotel"), (999, "parking", 0, "")],
    # row 2, Elm to Cherry: city hall, the post office, the library, the newspaper
    (1, 2, "S"): [(30, "civic", 2, "library")],
    (2, 2, "N"): "parking",
    (3, 2, "*"): [(82, "civic", 3, "cityhall")],
    (5, 2, "*"): [(82, "civic", 2, "postoffice")],
    (6, 2, "*"): [(40, "office", 3, "paper"), (999, "parking", 0, "")],
    # row 3, Cherry to Main: Main's north side; the back halves on Cherry are where the parking is
    (1, 3, "N"): "parking",
    (2, 3, "S"): [(10, "shops", 3, ""), (32, "theatre", 4, "theatre")],
    (3, 3, "S"): [(12, "shops", 2, ""), (9, "shops", 3, ""), (15, "shops", 3, ""), (10, "shops", 2, ""), (12, "shops", 3, ""), (24, "office", 10, "bank")],
    (4, 3, "N"): "parking",
    (5, 3, "S"): [(42, "office", 5, "beepis")],
    (6, 3, "N"): "parking",
    # row 4, Main to Court: Main's south side, and the shops round the green with their doors on it
    (1, 4, "S"): "parking",
    (5, 4, "S"): [(30, "church", 2, "church")],
    (6, 4, "S"): "parking",                                # Court Street stops at Mill: nothing to front
    # row 5, Court to Walnut: the county's building and jail behind the courthouse, the fire house
    (1, 5, "N"): "parking", (1, 5, "S"): "parking",
    (3, 5, "S"): [(30, "shops", 2, ""), (22, "church", 2, ""), (30, "fire", 2, "fire")],
    (4, 5, "N"): [(82, "civic", 3, "county")],
    (4, 5, "S"): "parking",
    (5, 5, "*"): [(82, "police", 2, "police")],             # the city police: mods/base/blocks/police_station.tscn, one square
    # row 6, Walnut to Poplar: the edge of downtown, older and lower
    (0, 6, "N"): [(28, "church", 2, "church")],
    (2, 6, "N"): "parking", (2, 6, "S"): "parking",
    (5, 6, "N"): "parking", (5, 6, "S"): "parking",
}
CORNER = {(3, 4): "E", (5, 4): "W"}                         # lots turned to face the green across Fourth and Fifth
FREIGHT_ROW = [(WATER_EAST, -7885, "works", 4, "lofts"), (-7880, -7812, "works", 2, "brewery"),
               (-7735, -7640, "works", 1, "coop"), (-7630, -7462, "works", 1, "freight")]
STATION = [[-7420, 7601], [-7335, 7601], [-7335, 7639], [-7420, 7639]]   # its door on Depot Street, the tracks behind

# The numbered items. "label" names the building(s) a number sits on; the plan's text uses these numbers.
ITEMS = [
    (1, "civic", "The courthouse on its green: the county's seat, its lawn and old trees, Main on its north side", "courthouse"),
    (2, "retail", "Main Street, the national road (plan item 8): two to four storeys of brick, shops below and flats above, an "
                  "unbroken wall of fronts from Water Street to the tracks, every door on the pavement", None),
    (3, "retail", "The shops round the green, their doors on it across Fourth and Fifth Streets and Court Street", None),
    (4, "road", "Water Street, the mile road on the bank (35), and the old bridge (38) carrying Main over the river", None),
    (5, "park", "The riverside park (7): the levee walk the length of downtown, the bandshell, the boat ramp; the canal trail "
                "(9) comes in from the north", None),
    (6, "road", "Market Road, already on the map: the farmers' road from the landing to the market (39), older than the "
                "grid, so it cuts the blocks on a slant and their corners are wedge-shaped buildings", None),
    (7, "civic", "Beepis's head offices and free museum on Main, facing the green (13)", "beepis"),
    (8, "civic", "The bank: ten storeys on the green's north-west corner, the tallest thing downtown, half empty above the "
                 "fourth floor", "bank"),
    (9, "civic", "City hall, on its own block with a lawn to Elm Street", "cityhall"),
    (10, "civic", "The post office and federal building, a whole block, its steps on Cherry Street", "postoffice"),
    (11, "civic", "The library, a corner of the Market Road block", "library"),
    (12, "civic", "The county building and jail, across Court Street from the courthouse", "county"),
    (13, "road", "The fire house (37), on Walnut at Fourth: south and west by street, east under no train to reach Main", "fire"),
    (14, "civic", "The movie palace on Main, its marquee still lit: a concert hall now, run by volunteers", "theatre"),
    (15, "retail", "The hotel by the station, eight storeys, its door on Depot Street facing the station's", "hotel"),
    (16, "works", "The freight row along the second railroad: the old cereal warehouse (flats now), a brewery in a "
                  "warehouse, the farm co-op's store off Market Road, the freight house", None),
    (17, "rail", "The union station (16) where the two lines cross, its forecourt at the end of Depot Street", "station"),
    (18, "road", "Mill Street (36), moved 50 m west to the square's edge so it is a downtown street: from the works under "
                 "the second railroad by the subway (17) to Walnut", None),
    (19, "dark", "Parking: whole blocks and back halves on Elm, Cherry, Court and Walnut, about one block in four; none on "
                 "Main and none facing the green", None),
    (20, "civic", "Churches, on corners of the back streets", "church"),
    (21, "works", "The river warehouses on Water Street, from the steamboat days, one still a boat yard's store", "river"),
    (22, "rail", "The first railroad (14) at street level, crossing Main and Elm (red ticks), every building 20 m clear; "
                 "the second (15) along the north edge, crossed by Water Street, Market Road and, under it, Mill Street", None),
    (23, "civic", "The newspaper, its press hall behind", "paper"),
    (24, "dark", "Alleys down every block, for deliveries, bins and back stairs to the flats; no front door opens on one", None),
    (25, "road", "The police station: the city's, a whole block on Court Street a block from the green, its yard of patrol "
                 "cars behind; the block the game already has built (police_station)", "police"),
]
ITEM_AT = {2: [-7860, 7950], 3: [-7650, 8030], 4: [-8185, 7950], 5: [-8090, 7700], 6: [-7860, 7725], 16: [-8010, 7600],
           18: [-7450, 7480], 19: [-7600, 7700], 22: [-7340, 7850], 24: [-7800, 8100]}


# ---- geometry (convex polygons, enough for a plan) ----

def area(p):
    return abs(sum(p[i][0] * p[i - 1][1] - p[i - 1][0] * p[i][1] for i in range(len(p)))) / 2


def centroid(p):
    return [sum(q[0] for q in p) / len(p), sum(q[1] for q in p) / len(p)]


def clip(poly, a, b, c):
    """Keep the part of a convex polygon where a*x + b*z <= c."""
    out = []
    for i in range(len(poly)):
        P, Q = poly[i - 1], poly[i]
        fp, fq = a * P[0] + b * P[1] - c, a * Q[0] + b * Q[1] - c
        if fp <= 0:
            out.append(P)
        if (fp < 0) != (fq < 0) and fp != fq:
            t = fp / (fp - fq)
            out.append([P[0] + (Q[0] - P[0]) * t, P[1] + (Q[1] - P[1]) * t])
    # the loop appends in order P then crossing: rotate so it reads as a ring (order is all that matters)
    return out


def side_clip(poly, A, B, off, keep_pt):
    """Clip poly to the side of line AB that keep_pt is on, `off` metres back from the line."""
    dx, dz = B[0] - A[0], B[1] - A[1]
    L = math.hypot(dx, dz)
    a, b = -dz / L, dx / L                                 # unit normal
    c = a * A[0] + b * A[1]
    if a * keep_pt[0] + b * keep_pt[1] > c:
        a, b, c = -a, -b, -c
    return clip(poly, a, b, c - off)


def seg_dist(P, Q, A, B):
    def pd(p, a, b):
        dx, dz = b[0] - a[0], b[1] - a[1]
        L2 = dx * dx + dz * dz or 1e-9
        t = max(0, min(1, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dz) / L2))
        return math.hypot(p[0] - a[0] - t * dx, p[1] - a[1] - t * dz)

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    d1, d2, d3, d4 = cross(A, B, P), cross(A, B, Q), cross(P, Q, A), cross(P, Q, B)
    if ((d1 > 0) != (d2 > 0)) and ((d3 > 0) != (d4 > 0)):
        return 0.0
    return min(pd(P, A, B), pd(Q, A, B), pd(A, P, Q), pd(B, P, Q))


def inside(pt, poly):
    n, s = len(poly), 0
    for i in range(n):
        a, b = poly[i - 1], poly[i]
        if (a[1] > pt[1]) != (b[1] > pt[1]) and pt[0] < a[0] + (pt[1] - a[1]) * (b[0] - a[0]) / (b[1] - a[1]):
            s ^= 1
    return bool(s)


def poly_line_dist(poly, line):
    """Least distance from a polygon to a polyline (0 if it crosses or lies inside)."""
    if any(inside(q, poly) for q in line):
        return 0.0
    return min(seg_dist(poly[i - 1], poly[i], line[j], line[j + 1]) for i in range(len(poly)) for j in range(len(line) - 1))


def overlap(p, q, eps=0.05):
    """Do two convex polygons overlap by more than eps (separating axis)."""
    for poly in (p, q):
        for i in range(len(poly)):
            ex, ez = poly[i][0] - poly[i - 1][0], poly[i][1] - poly[i - 1][1]
            ax, az = -ez, ex
            L = math.hypot(ax, az) or 1
            ax, az = ax / L, az / L
            pa = [v[0] * ax + v[1] * az for v in p]
            qa = [v[0] * ax + v[1] * az for v in q]
            if min(max(pa), max(qa)) - max(min(pa), min(qa)) <= eps:
                return False
    return True


def rect(x0, z0, x1, z1):
    return [[x0, z0], [x1, z0], [x1, z1], [x0, z1]]


# ---- the layout ----

def rng(*k):
    h = 2166136261
    for v in k:
        h = ((h ^ (int(v) & 0xffffffff)) * 16777619) & 0xffffffff
    return h


def half_w(x):
    return (W_WATER if x == -8050 else W_STREET) / 2


def half_wz(z):
    return (W_MAIN if z == 7950 else W_STREET) / 2


def trim(poly):
    """Cut a lot back from Market Road and the first railroad; None if too little is left."""
    A, B = MARKET[0], MARKET[-1]                            # Market Road is one straight line here
    if poly_line_dist(poly, [A, B]) < W_MARKET / 2 + 1:
        cand = [side_clip(poly, A, B, W_MARKET / 2 + 1, k) for k in poly]
        cand = [c for c in cand if len(c) >= 3]
        if not cand:
            return None
        poly = max(cand, key=area)
    for i in range(len(RAIL1) - 1):                          # west of the track: the land there is convex
        poly = side_clip(poly, RAIL1[i], RAIL1[i + 1], RAIL_CLEAR + 1, [-8000, 7950])
        if len(poly) < 3:
            return None
    return poly if area(poly) >= 120 else None


def layout():
    buildings, lots = [], []

    def put(poly, use, storeys, label="", front=None):
        poly = trim(poly)
        if poly is None:
            return
        rec = {"poly": [[round(a, 1), round(b, 1)] for a, b in poly], "use": use, "storeys": storeys, "label": label}
        (lots if use == "parking" else buildings).append(rec)

    def fill_row(x0, x1, z0, z1, front, spec, key, deep):
        """Lay lots along a half-block from x0 to x1 (front 'N' or 'S'); a lot's building leaves a yard on the alley."""
        if spec == "parking":
            put(rect(x0, z0, x1, z1), "parking", 0)
            return
        segs = list(spec) if isinstance(spec, list) else []
        x, i = x0, 0
        main = (front == "N" and z0 == 7950 + W_MAIN / 2) or (front == "S" and z1 == 7950 - W_MAIN / 2)
        while x < x1 - 1:
            if segs:
                w, use, st, lab = segs.pop(0)
            else:
                h = rng(key[0], key[1], ord(front), i)
                w = [7.5, 9, 10, 12, 15, 18, 9, 12][h % 8]
                use, lab = "shops", ""
                st = ([2, 3, 3, 4] if main else [1, 2, 2, 3])[(h >> 4) % 4]
            w = min(w, x1 - x)
            if x1 - (x + w) < 6:                             # no sliver at the end of the row
                w = x1 - x
            yard = 0 if (deep or use in ("civic", "hotel", "office", "theatre") or main) else 8
            if use == "parking":
                put(rect(x, z0, x + w, z1), "parking", 0)
            elif deep and use == "civic":                    # a civic building on its own block stands back on a lawn
                put(rect(x + 12, z0 + 12, x + w - 12, z1 - 12), use, st, lab, front)
            elif front == "N":
                put(rect(x, z0, x + w, z1 - yard), use, st, lab, front)
            else:
                put(rect(x, z0 + yard, x + w, z1), use, st, lab, front)
            x += w
            i += 1

    for zi in range(len(ZS) - 1):
        row = zi + 1
        zn, zs = ZS[zi], ZS[zi + 1]
        zc = (zn + zs) / 2
        for col in range(7):
            xa = XS[col]
            xb = XS[col + 1] if col < 6 else -7180
            if col == 6 and row > 4:
                continue                                    # railroad land east of Mill, south of Court
            x0, x1 = xa + half_w(xa), xb - (half_w(xb) if col < 6 else 0)
            if (col, row) == GREEN:
                continue
            whole = HALF.get((col, row, "*"))
            if whole:
                fill_row(x0, x1, zn + half_wz(zn), zs - half_wz(zs), "N", whole, (col, row), True)
                continue
            n_z0, n_z1 = zn + half_wz(zn), zc - W_ALLEY / 2
            s_z0, s_z1 = zc + W_ALLEY / 2, zs - half_wz(zs)
            cside = CORNER.get((col, row))
            cx0, cx1 = x0, x1
            if cside == "E":
                cx1 = x1 - 30
            elif cside == "W":
                cx0 = x0 + 30
            fill_row(cx0, cx1, n_z0, n_z1, "N", HALF.get((col, row, "N"), "shops"), (col, row), False)
            fill_row(cx0, cx1, s_z0, s_z1, "S", HALF.get((col, row, "S"), "shops"), (col, row), False)
            if cside:                                       # 30 m deep lots, doors on the green's street
                ex0, ex1 = (x1 - 30, x1) if cside == "E" else (x0, x0 + 30)
                z, k = n_z0, 0
                while z < s_z1 - 1:
                    w = [8, 10, 12, 9][rng(col, row, k) % 4]
                    if z < n_z1:
                        w = min(w, n_z1 - z)
                        if n_z1 - (z + w) < 6:
                            w = n_z1 - z
                    if s_z1 - (z + w) < 6:
                        w = s_z1 - z
                    put(rect(ex0, z, ex1, z + w), "shops", [2, 3, 3][rng(row, col, k) % 3], "")
                    z += w
                    k += 1
                    if n_z1 <= z < s_z0:                    # the alley's mouth
                        z = s_z0
    # Row 0, the freight row: between the second railroad's clearance and Depot Street.
    for (x0, x1, use, st, lab) in FREIGHT_ROW:
        put(rect(x0, 7562, x1, 7650 - W_STREET / 2), use, st, lab)
    buildings.append({"poly": STATION, "use": "station", "storeys": 2, "label": "station"})
    # The courthouse, its green and the riverside park.
    g = GREEN
    green = rect(XS[g[0]] + HS, ZS[g[1] - 1] + W_MAIN / 2, XS[g[0] + 1] - HS, ZS[g[1]] - W_STREET / 2)
    buildings.append({"poly": rect(-7625, 7982, -7575, 8022), "use": "civic", "storeys": 3, "label": "courthouse"})
    park = rect(BANK + BANK_CLEAR, 7560, -8050 - W_WATER / 2, 8320)
    streets = street_list()
    junctions = J.find(streets, CLASSES)
    xings = J.crossings(level_crossings(), streets, junctions)
    return {"streets": streets, "buildings": buildings, "lots": lots, "green": green, "park": park,
            "junctions": junctions, "xings": xings}


# ---- the checks ----

def check(svg_path=None):
    L = layout()
    m = json.load(open(os.path.join(ROOT, "mods", "base", "maps", "region.json"), encoding="utf-8"))
    ok = True

    def res(name, good, why):
        nonlocal ok
        ok = ok and good
        print("  %-34s %s  %s" % (name, "pass" if good else "FAIL", why))

    B, P, S = L["buildings"], L["lots"], L["streets"]
    things = B + P
    # 1. The map's own roads are where region.json has them.
    ways = {w["name"]: w["run"] for w in m["ways"]}
    wat = all(abs(p[0] + 8050) < 0.1 for p in ways["col_-5_1"] if 7300 <= p[1] <= 8340)
    mai = all(abs(p[1] - 7950) < 0.1 for p in ways["row_5_1"] if -8360 <= p[0] <= -7180)
    ftl = ways["farm_town_link"]
    mk = all(min(math.hypot(q[0] - p[0], q[1] - p[1]) for p in ftl) < 0.1 for q in MARKET) and ftl[-1] == [-8050.0, 7950.0]
    res("mile roads as on the map", wat and mai and mk, "Water x -8050, Main z 7950, Market Road on farm_town_link's points")
    # 2. Nothing stands on a block the map already has.
    cells = [c for c in m["cells"] if isinstance(c, dict) and "at" in c and BOX[0] <= c["at"][0] * 100 <= BOX[2] and BOX[1] <= c["at"][1] * 100 <= BOX[3]]
    res("no block standing there today", not cells, "%d of the map's blocks inside the drawing" % len(cells))
    # 3. No building or lot in a street, an alley or the road; none on another.
    bad = []
    for t in things:
        for s in S:
            ln = s["line"]
            for j in range(len(ln) - 1):
                if poly_line_dist(t["poly"], [ln[j], ln[j + 1]]) < s["w"] / 2 - 0.05:
                    bad.append((t["label"] or t["use"], s["name"] or "alley", centroid(t["poly"])))
    res("clear of every street and alley", not bad, "%d in the way%s" % (len(bad), (": %s" % bad[:3]) if bad else ""))
    clash = [(a["label"] or a["use"], b["label"] or b["use"]) for i, a in enumerate(things) for b in things[i + 1:] if overlap(a["poly"], b["poly"])]
    res("no two on the same ground", not clash, "%d overlaps%s" % (len(clash), (": %s" % clash[:3]) if clash else ""))
    # 4. Every building 20 m clear of both railroads; lots off the railroad's own land.
    near = [(b["label"] or b["use"], round(min(poly_line_dist(b["poly"], RAIL1), poly_line_dist(b["poly"], RAIL2)), 1)) for b in B
            if min(poly_line_dist(b["poly"], RAIL1), poly_line_dist(b["poly"], RAIL2)) < 20]
    lnear = [l for l in P if min(poly_line_dist(l["poly"], RAIL1), poly_line_dist(l["poly"], RAIL2)) < RAIL_HALF]
    res("20 m clear of the railroads", not near and not lnear, "%d buildings, %d lots too near%s" % (len(near), len(lnear), (": %s" % near[:3]) if near else ""))
    # 5. Dry land: 20 m back from the bank (the park and the buildings).
    wet = [t for t in things + [{"poly": L["park"], "label": "park", "use": "park"}] if min(q[0] for q in t["poly"]) < BANK + 20 - 0.05]     # the rule, not the layout's own constant
    res("20 m back from the river's bank", not wet, "bank at x %d; %d nearer" % (BANK, len(wet)))
    # 6. Every building fronts a street (not an alley), and fire engines reach every wall: IFC 503.1.1, 150 ft (45.7 m).
    roads = [s for s in S if s["kind"] != "alley"]
    blind = [(b["label"] or b["use"], centroid(b["poly"])) for b in B if b["use"] != "station" and
             min(poly_line_dist(b["poly"], s["line"]) - s["w"] / 2 for s in roads) > (16 if b["use"] in ("civic", "hotel", "office") else 1.0)]
    res("every door on a street", not blind, "%d with no street front%s" % (len(blind), (": %s" % blind[:3]) if blind else ""))
    far = []
    for b in B:
        for q in b["poly"]:
            d = min(poly_line_dist([q, q, q], s["line"]) - s["w"] / 2 for s in S)     # to the kerb, where the engine stands
            if d > 45.7:
                far.append((b["label"] or b["use"], round(d)))
    res("fire access within 45.7 m", not far, "%d corners further from a street or alley%s" % (len(far), (": %s" % far[:3]) if far else ""))
    # 7. Parking: about one block in four, none on Main or facing the green.
    land = sum(area(t["poly"]) for t in things) + area(L["green"])
    park = sum(area(l["poly"]) for l in P)
    share = park / land
    res("parking near one block in four", 0.2 <= share <= 0.3, "%.0f%% of the built land" % (100 * share))
    g = L["green"]
    facing = [l for l in P if poly_line_dist(l["poly"], [[-8360, 7950], [-7180, 7950]]) < W_MAIN / 2 + 1 or
              poly_line_dist(l["poly"], g + [g[0]]) < W_MAIN + 1]
    res("no parking on Main or the green", not facing, "%d lots there" % len(facing))
    # 8. A level crossing marked wherever a street crosses a railroad at grade; Mill Street goes under.
    marks = level_crossings()
    want = []
    for s in S:
        if s["kind"] == "alley":
            continue
        for rail in (RAIL1, RAIL2):
            for j in range(len(s["line"]) - 1):
                for k in range(len(rail) - 1):
                    if seg_dist(s["line"][j], s["line"][j + 1], rail[k], rail[k + 1]) == 0:
                        want.append(s["name"])
    unmarked = [n for n in want if n != "Mill Street" and not any(n == mk_[2] for mk_ in marks)]
    drawn = town()["marks"]
    unmarked += [mk_[2] for mk_ in marks if not any(abs(mk_[0] - d[0]) < 1 and abs(mk_[1] - d[1]) < 1 for d in drawn)]
    res("every level crossing marked", not unmarked, "%d crossings at grade (%s), Mill Street under%s"
        % (len(marks), ", ".join(sorted(set(want) - {"Mill Street"})), (": unmarked %s" % unmarked) if unmarked else ""))
    draft6 = [[-7358, 7950], [-8050, 7516]]
    new = [mk_[2] for mk_ in marks if not any(abs(mk_[0] - d[0]) < 2 and abs(mk_[1] - d[1]) < 2 for d in draft6)]
    print("  (crossings not in draft 6: %s)" % (", ".join(new) or "none"))
    # 9. The drawing: every number on the map and in the legend, in order.
    res("a pavement on both sides", *sidewalk_check(S))
    J.check(res, L["junctions"], L["xings"], CLASSES)
    pol = [b for b in B if b["use"] == "police"]
    sig = min((math.hypot(centroid(pol[0]["poly"])[0] - j["at"][0], centroid(pol[0]["poly"])[1] - j["at"][1]) for j in L["junctions"] if j["control"] == "signal"), default=1e9) if pol else 1e9
    square = pol and max(q[0] for q in pol[0]["poly"]) - min(q[0] for q in pol[0]["poly"]) <= 82.1 and max(q[1] for q in pol[0]["poly"]) - min(q[1] for q in pol[0]["poly"]) <= 82.1
    res("one police station", len(pol) == 1 and square and sig <= 200 and os.path.exists(os.path.join(ROOT, "mods", "base", "blocks", "police_station.tscn")),
        "%d, inside one of the map's squares, %d m from a signal on Main; the block scene exists" % (len(pol), sig))
    if svg_path and os.path.exists(svg_path):
        import re
        txt = open(svg_path, encoding="utf-8").read()
        nums = [int(n) for n in re.findall(r'font-weight="bold">(\d+)</text>', txt)]
        want_n = list(range(1, len(ITEMS) + 1))
        res("numbers on the map and the legend", sorted(nums) == sorted(want_n * 2) and nums[-len(want_n):] == want_n,
            "%d numbers, legend in order" % len(want_n))
    n_shop = sum(1 for b in B if b["use"] == "shops")
    print("  (%d buildings, %d of them shop fronts; %d parking lots; %d streets and %d alleys)"
          % (len(B), n_shop, len(P), sum(1 for s in S if s["kind"] != "alley"), sum(1 for s in S if s["kind"] == "alley")))
    print("PLAN_DOWNTOWN: %s" % ("PASS" if ok else "FAIL"))
    return ok


def level_crossings():
    """[x, z, street]: every street that crosses a railroad at grade."""
    out = []
    for s in street_list():
        if s["kind"] == "alley" or s["name"] == "Mill Street":
            continue
        for rail in (RAIL1, RAIL2):
            for j in range(len(s["line"]) - 1):
                for k in range(len(rail) - 1):
                    A, Bq, C, D = s["line"][j], s["line"][j + 1], rail[k], rail[k + 1]
                    if seg_dist(A, Bq, C, D) == 0:
                        d = (Bq[0] - A[0]) * (D[1] - C[1]) - (Bq[1] - A[1]) * (D[0] - C[0])
                        t = ((C[0] - A[0]) * (D[1] - C[1]) - (C[1] - A[1]) * (D[0] - C[0])) / d
                        q = [round(A[0] + t * (Bq[0] - A[0]), 1), round(A[1] + t * (Bq[1] - A[1]), 1), s["name"]]
                        if not any(abs(q[0] - o[0]) < 1 and abs(q[1] - o[1]) < 1 for o in out):   # a crossing at a bend counts once
                            out.append(q)
    return out


def town():
    """The drawing's entry for tools/make_town_plan.py."""
    L = layout()
    dress(L["streets"])
    by_label = {}
    for b in L["buildings"]:
        if b["label"]:
            by_label.setdefault(b["label"], []).append(b["poly"])
    proposed = []
    for n, kind, what, lab in ITEMS:
        p = {"n": n, "kind": kind, "what": what}
        if lab and lab in by_label:
            p["label"] = centroid(by_label[lab][0])
        else:
            p["label"] = ITEM_AT.get(n, [BOX[0] + 30, BOX[1] + 30])     # a numbered building that is missing: its check will say so
        proposed.append(p)
    return {
        "title": "Oxgate downtown, detail drawing 1 (signed off by walaby, 2026-12-14): the 1816 grid from Water Street to the first railroad",
        "box": BOX, "scale": 1.0, "lake": None, "plain": True,
        "new_river": {"w": RIVER_W, "run": [[-8230, 7300], [-8230, 8340]]},
        "detail": L, "proposed": proposed,
        "rails": [RAIL1, RAIL2],
        "marks": [[x, z] for x, z, _ in level_crossings()],
        "subway": [-7450, 7540],
        "names": [[x, 7700 if x != -8050 else 8300, nm] for x, nm in zip(XS, XNAMES)] +
                 [[-8040 if z != 7650 else -7600, z, nm] for z, nm in zip(ZS, ZNAMES)],
        "uses": [("shops", "shops with flats above (darker: taller)"), ("office", "offices, the bank"), ("civic", "civic"),
                 ("church", "church"), ("hotel", "hotel"), ("theatre", "theatre"), ("works", "warehouses and works"),
                 ("fire", "fire house"), ("police", "police station"), ("station", "station"), ("parking", "parking lot")],
    }


if __name__ == "__main__":
    svg = os.path.join(ROOT, "art", "map", "plan_oxgate_downtown.svg")
    sys.exit(0 if check(svg_path=svg) else 1)
