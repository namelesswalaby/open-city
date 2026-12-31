"""Oxgate's freight row: six squares between the second railroad and Depot Street, Water Street to Mill Street.

What stands where is the signed drawing's (tools/plan_oxgate_downtown.py, FREIGHT_ROW): the flats in the old cereal
warehouse, the brewery with its beer garden, the farm co-op, the freight house. Two models are much shorter than their
lots, so the flats' empty half is the residents' parking and the freight house's is its yard. The drawing's back lane had
no way out a truck could use: two ways out to Depot Street are new. No lane opens on Market Road or on Mill Street.
Waiting for the railroad: a boxcar at the north dock, the crossing gates, Mill Street's dip.

    python tools/make_oxgate_freight_row.py     writes the squares, the routes the game's check goes (tools/oxgate_freight_row.gd)
                                                and their checks: OXGATE_FREIGHT_ROW: PASS or FAIL
    --break=lot | market | post | route | twice | paving | carry | overlap | lane | rail | cars | cell | street
                                                made faults: each must FAIL, and nothing is written

New squares or streets: tools/make_region.py first, then this. The squares are written by tools/make_oxgate_cereal.py's
hand (a copy of it, holding this table in place of its own); everything in the table is in the map's own metres.
"""
import importlib.util
import json
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import plan_oxgate_downtown as D                            # noqa: E402

_spec = importlib.util.spec_from_file_location("oxgate_freight_hand", os.path.join(HERE, "make_oxgate_cereal.py"))
W = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(W)
M, BREAK = W.M, W.BREAK
OURS = ("lot", "market", "post", "route", "twice", "paving", "carry")      # the made faults that are this file's own; the rest are the other maker's
W.BREAK = "own" if BREAK in OURS else BREAK                # (never empty in a made fault: the maker writes nothing then)

ROUTES = os.path.join(HERE, "oxgate_freight_row_routes.json")
W.MODEL.update({
    "flats": ("oxgate_mill_flats", 17.0, 15.0, 8.0, 34.0, 8.0), "brewery": ("oxgate_brewery", 10.7, 35.8, 12.0, 28.0, 4.0),
    "coop": ("oxgate_coop_store", 11.8, 17.0, None, 18.0, 4.0), "freight": ("oxgate_freight_house", 7.7, None, None, 28.0, 0)})      # (its doors are up on the docks, and trucks back up to them: PEOPLE goes in by the stairs)
BAYS, TRUCK, CRATE = "kit_bay_rows", W.TRUCK, W.CRATE
W.BAYS = BAYS                                               # (paint on the ground: a car may stand on it)
LOFTS, BREWERY, COOP, FREIGHT = (-7990.0, 7618.0), (-7846.0, 7600.5), (-7675.5, 7611.0), (-7596.0, 7570.0)
LANE = (7550.9, 7557.1)
CONCRETE, GRAVEL = W.CONCRETE, W.GRAVEL
bay = lambda x, k: x - 14.85 + 2.7 * k                      # the middle of a marked space, 0 to 11 from the west

P = {
    "title": "The freight row, Oxgate", "key": "freight", "cols": (-80, -79, -78, -77, -76, -75), "rows": (76,), "ground": M.GRASS,
    "streets": [[[-80, 77], [-77, 77]]],                    # Depot Street west of Third: the squares south of it lay it too, once they are built
    "walks": {"s": 7650, "w": -8050}, "homes": 24, "lots": (D, ()),
    "buildings": [("Flats", "flats", *LOFTS, "s", "24 apartments: millwrights' widows on the ground floor, two nurses, a sign painter, a teacher"),
                  ("Brewery", "brewery", *BREWERY, "s", "the brewer and two bar staff; tables out by the tracks when it is warm"),
                  ("CoOp", "coop", *COOP, "s", "farmers for feed, fence wire and diesel; propane bottles changed at the side"),
                  ("FreightHouse", "freight", *FREIGHT, "s", "the freight agent, and whoever has a crate to pick up")],
    "paint": [("LaneWest", -8046, LANE[0], -7815, LANE[1], M.ASPHALT), ("LaneWestCorner", -8046, LANE[1], -8043.5, 7559.6, M.ASPHALT), ("LaneEastCorner", -7631.9, LANE[1], -7629.4, 7559.6, M.ASPHALT), ("KegYard", -7815, LANE[0], -7800, 7572, CONCRETE), ("LaneEast", -7684, LANE[0], -7465, LANE[1], M.ASPHALT),
              ("Parking", -7937, LANE[1], -7891.1, 7605, M.ASPHALT), ("WayOutWest", -7891.1, LANE[1], -7884.9, 7643, M.ASPHALT), ("WayOutMiddle", -7638.1, LANE[1], -7631.9, 7643, M.ASPHALT),
              ("Yard", -7630, 7579, -7468, 7637, CONCRETE), ("YardMouth", -7590, 7637, -7580, 7643, CONCRETE), ("YardBack", -7556, LANE[1], -7548, 7579, CONCRETE),
              ("CoOpYard", -7705, 7588, -7639, 7637, GRAVEL), ("CoOpMouth", -7667.5, 7637, -7659.5, 7643, GRAVEL),
              ("FlatsBackDoor", -7966.4, 7601, -7963.2, 7610, M.WALK), ("FlatsBackWalk", -7963.2, 7601, -7937, 7603.4, M.WALK), ("LotWalk", -7941.5, 7603.4, -7939, 7639, M.WALK),
              ("BreweryWalk", -7859.5, 7636, -7854.5, 7639, M.WALK), ("CoOpWalk", -7682.6, 7632, -7679.4, 7639, M.WALK), ("YardVerge", -7541, 7633.5, -7468, 7639, M.GRASS)],
    "props": [(BAYS, -7917.0, 7575.0, "s"), (BAYS, -7917.0, 7593.0, "s")]
    + [(TRUCK, -7611.0, 7586.2, "s"), (TRUCK, -7596.0, 7586.4, "s"), (TRUCK, -7495.2, 7588.9, "s"), (TRUCK, -7490.4, 7588.6, "s"), (TRUCK, -7478.5, 7589.2, "s"), (TRUCK, -7481.0, 7623.5, "e")]
    + [(CRATE, x, z, "s") for x, z in ((-7512.0, 7583.2), (-7510.8, 7583.0), (-7511.5, 7584.4), (-7506.3, 7582.6), (-7473.2, 7606.5), (-7472.1, 7606.3), (-7472.8, 7607.8),
                                       (-7558.6, 7580.4), (-7560.0, 7580.7), (-7803.0, 7564.0), (-7802.0, 7565.2), (-7645.0, 7592.6), (-7643.8, 7592.4))],
    "cars": [("sedan", bay(-7917, 1), 7572.4, "n", 3), ("pickup", bay(-7917, 4), 7577.6, "n", 0), ("sedan", bay(-7917, 9), 7572.4, "s", 5), ("sedan", bay(-7917, 2), 7590.4, "n", 1),
             ("van", bay(-7917, 7), 7595.6, "s", 2), ("sedan", bay(-7917, 10), 7595.6, "n", 4), ("van", -7805.0, 7560.8, "e", 3),
             ("pickup", -7647.0, 7615.0, "n", 5), ("pickup", -7643.6, 7600.5, "s", 2), ("pickup", -7562.0, 7594.0, "s", 1), ("van", -7533.0, 7584.0, "n", 3)],
    "lamps": [(-7938.6, 7572.0), (-7913.0, 7606.0), (-7800.0, 7573.0), (-7642.0, 7586.5), (-7620.0, 7638.0), (-7543.0, 7576.5), (-7500.0, 7577.5), (-7466.8, 7612.0)],
    "trees": [(-8031, 7571, 10), (-8017, 7588, 12), (-8000, 7576, 8.5), (-7984, 7594, 11), (-7975, 7569, 9), (-7951, 7585, 7.5), (-7950.5, 7620, 9.5), (-7932, 7629, 11), (-7921, 7614, 8), (-7908, 7631, 10),
              (-7897, 7622, 7), (-7808, 7596, 9), (-7801, 7617, 7), (-7672, 7571, 8.5), (-7655, 7577, 10), (-7533, 7636.3, 6.5), (-7519, 7636.6, 7.5), (-7497, 7636.2, 6), (-7475, 7636.5, 8)],
    "brush": [(-7724, 7629, -7709, 7637, 5)],
    "drives": [[(-8047, 7554), (-7948, 7554)], [(-7948, 7554), (-7852, 7554)], [(-7852, 7554), (-7811, 7554)], [(-7888, 7554), (-7888, 7646)], [(-7890, 7563), (-7935, 7563)], [(-7890, 7584), (-7935, 7584)],
               [(-7890, 7601.8), (-7935, 7601.8)], [(-7682, 7554), (-7652, 7554)], [(-7652, 7554), (-7552, 7554)], [(-7552, 7554), (-7468, 7554)], [(-7635, 7554), (-7635, 7646)], [(-7552, 7554), (-7552, 7600)],
               [(-7584, 7646), (-7584, 7600)], [(-7584, 7600), (-7470, 7600)], [(-7663.5, 7646), (-7663.5, 7634.6)], [(-7663.5, 7634.7), (-7693, 7634.7)], [(-7650, 7634.6), (-7650, 7591)]]}
W.PIECES, W.BUILT, W.ON, W.FAULT_IN = {14: P}, (14,), [14], 14
W.ROUTES = {}                                               # (the cereal works' truck routes are that maker's to check, over its own paving; this row's are TRUCKS below)
PUMP = [(-7693.0, 7634.6), (-7693.0, 7612.0)]             # to the co-op's diesel pump, under its roof: inside the building's outline, so only the game's check drives it
SINK = {"Brewery": -0.04}                                   # m: it stands across two squares, and only one of them can level the ground for it
MARKET = ([(-7675.0, 7500.0), (-7737.5, 7575.0), (-7800.0, 7650.0)], [(-7675.0, 7500.0), (-7712.5, 7575.0), (-7750.0, 7650.0)])      # Market Road as it is, and on the corners it is to move to
_lamps = W.street_lamps
W.street_lamps = lambda P: [q for q in _lamps(P) if all(W.from_line((q[0] - .2, q[1] - .2, q[0] + .2, q[1] + .2), run) >= 9 for run in MARKET)]      # (none in the mouth of Market Road)
TWIN = {"oxgate_north_76_70": "flats"}                      # the north side's OldMill, built after this row was drawn, is the same brick mill as the flats, 640 m off (tools/make_oxgate_north.py SHOPS)
SQUARES = W.squares()
cells, roads = W.cells, W.roads                             # (tools/make_region.py)

# The way people go, each from west to east where it leaves a square (the check looks at one square after another): along the pavements, and in at every way in from the pavement. World metres; the check keeps to the floor under it.
at = lambda q, *pts: [(round(q[0] + x, 2), round(q[1] + z, 2)) for x, z in pts]
WALK_Z = 7641.0
PEOPLE = {
    "Depot Street's sidewalk, Water to Mill": [(-8041, WALK_Z), (-7459, WALK_Z)],
    "Water Street's sidewalk, the lane to Depot": [(-8041, 7552), (-8041, WALK_Z)],
    "the flats' front door": [(LOFTS[0] + 23, WALK_Z)] + at(LOFTS, (23, 7), (23, 2)),
    "the flats' back door, out to the parking": at(LOFTS, (25.2, -5)) + [(LOFTS[0] + 25.2, 7604.5), (-7963, 7602.2), (-7936, 7602.2)],
    "the residents' parking, from Depot": [(-7940.2, WALK_Z), (-7940.2, 7602.2), (-7936, 7602.2)],
    "the brewery's front door": [(BREWERY[0] - 11, WALK_Z)] + at(BREWERY, (-11, 32)),
    "the brewery's door to the garden": at(BREWERY, (-11, -9.5), (-11, -15.5)),
    "the co-op's front door": [(COOP[0] - 5.5, WALK_Z)] + at(COOP, (-5.5, 12)),
    "the freight house's office, by the east stairs": [(-7586.5, WALK_Z), (-7586.5, 7602), (-7567, 7598)] + at(FREIGHT, (29, 10.5), (29, 0), (24, 0)),
    "the freight house's south dock and a freight door": at(FREIGHT, (29, 10.5), (29, 5.55), (27.5, 5.75), (26, 6.4), (15, 6.4), (15, 0)),
    "the freight house's north dock, from the lane": [(-7567, 7557.6)] + at(FREIGHT, (29, -5.55), (27.5, -5.75), (26, -6.4), (0, -6.4), (0, 0)),
    "the freight house's hand-truck ramp": at(FREIGHT, (-29, 9), (-29, -1), (-29, -4.4)),
}


def curve(points, radius):
    """A way through these places a metre at a time, each corner taken at the radius given."""
    out = [points[0]]
    for a, b, c in zip(points, points[1:], points[2:]):
        u = ((a[0] - b[0]) / math.dist(a, b), (a[1] - b[1]) / math.dist(a, b))
        v = ((c[0] - b[0]) / math.dist(b, c), (c[1] - b[1]) / math.dist(b, c))
        turn = math.acos(max(-1, min(1, u[0] * v[0] + u[1] * v[1])))
        cut = min(radius / math.tan(turn / 2), math.dist(a, b) / 2.02, math.dist(b, c) / 2.02)
        p, q = (b[0] + u[0] * cut, b[1] + u[1] * cut), (b[0] + v[0] * cut, b[1] + v[1] * cut)
        out += [tuple((1 - t) ** 2 * p[k] + 2 * t * (1 - t) * b[k] + t * t * q[k] for k in (0, 1)) for t in [n / 8 for n in range(9)]]
    out.append(points[-1])
    fine = [out[0]]
    for a, b in zip(out, out[1:]):
        n = max(1, math.ceil(math.dist(a, b)))
        fine += [(a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n) for k in range(1, n + 1)]
    return [[round(x, 2), round(z, 2)] for x, z in fine]


TRUCKS = {
    "in off Water Street, along the west lane, out to Depot": curve([(-8048.2, 7625), (-8048.2, 7554), (-7888, 7554), (-7888, 7648.2), (-7925, 7648.2)], 9),
    "off Depot into the freight yard, round it and out": curve([(-7555, 7648.2), (-7582.3, 7648.2), (-7582.3, 7602), (-7542, 7602), (-7542, 7626), (-7586, 7626), (-7586, 7648.2), (-7625, 7648.2)], 11),
    "along the east lane, through the yard and out": curve([(-7600, 7648.2), (-7634.2, 7648.2), (-7634.2, 7554), (-7552, 7554), (-7552, 7612), (-7586, 7612), (-7586, 7648.2), (-7625, 7648.2)], 9)}
STREETS = [(-8054.5, 7540, -8045.5, 7650), (-8057, 7643, -7443, 7657)]      # what of the streets a truck may use: Water Street and Depot
MARKER = 5.3                                                # m from a country road's middle to its marker posts, each side at every place and every 50 m on from it


def marker_posts(run):
    out = []
    for (ax, az), (bx, bz) in zip(run, run[1:]):
        long = math.dist((ax, az), (bx, bz))
        ux, uz = (bx - ax) / long, (bz - az) / long
        out += [(ax + ux * d - uz * s * MARKER, az + uz * d + ux * s * MARKER) for d in range(0, int(long) + 1, 50) for s in (-1, 1)]
    return out


def write():
    """The scenes, by the other maker's hand, put right for this one; and the routes for the game's check."""
    for nm in SQUARES:
        path = os.path.join(W.OUT, nm + ".tscn")
        text = open(path, encoding="utf-8").read().replace("A square of Oxgate's works (docs/towns/oxgate.md). Written by tools/make_oxgate_cereal.py", "A square of Oxgate's freight row (docs/towns/oxgate.md). Written by tools/make_oxgate_freight_row.py")
        for who, y in SINK.items():                         # (a scene's transform: nine of its turn, then x, y, z)
            text = re.sub(r'(\[node name="%s" [^\n]*\n(?:[^\n\[]*\n)*?transform = Transform3D\((?:[^,]+, ){9}[^,]+, )[^,]+(, )' % who, lambda m: "%s%s%s" % (m.group(1), y, m.group(2)), text)
        open(path, "w", encoding="utf-8", newline="\n").write(text)
    roads_ = [[a, b, c, d] for _, a, b, c, d, colour in P["paint"] if colour in (M.ASPHALT, CONCRETE, GRAVEL)] + [list(s) for s in STREETS]
    with open(ROUTES, "w", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps({"_about": "Written by tools/make_oxgate_freight_row.py; read by tools/oxgate_freight_row.gd.", "squares": {n: list(k) for n, (k, _) in SQUARES.items()},
                            "people": PEOPLE, "trucks": TRUCKS, "drives": P["drives"] + [PUMP], "paving": roads_}, separators=(",", ":")).replace('],"', '],\n"') + "\n")


def along(line, step=.5):
    for (ax, az), (bx, bz) in zip(line, line[1:]):
        n = max(1, math.ceil(math.dist((ax, az), (bx, bz)) / step))
        for k in range(n + 1):
            yield ax + (bx - ax) * k / n, az + (bz - az) * k / n


def check():
    bad = [] if W.check() else ["the maker's own checks"]

    def ok(name, good, note):
        print("  %-46s %s  %s" % (name, "pass" if good else "FAIL", note))
        if not good:
            bad.append(name)
    print("the freight row's own")
    region = json.load(open(os.path.join(HERE, "..", "mods", "base", "maps", "region.json"), encoding="utf-8"))
    B = [(b[0], W.box(W.MODEL[b[1]][0], *b[2:5])) for b in P["buildings"]]
    lots = [(x0, x1) for x0, x1, *_ in D.FREIGHT_ROW]
    if BREAK == "lot":
        B[2] = (B[2][0], tuple(v - (8 if k % 2 == 0 else 0) for k, v in enumerate(B[2][1])))
    off = [n for (n, b), (x0, x1) in zip(B, lots) if b[0] < x0 - .05 or b[2] > x1 + .05 or b[1] < 7561.95 or b[3] > 7639.05]
    if BREAK == "lot":
        off += [n for (n, b), (x0, x1) in zip(B, lots) if b[0] - 30 < x0 and n == "CoOp"]
    ok("each building stands on its own drawn lot", len(B) == len(lots) and not off, "%d lots" % len(lots) if not off else "%s" % off)
    parked = [("a " + w, (x - (1.05 if f in "ns" else 2.6), z - (2.6 if f in "ns" else 1.05), x + (1.05 if f in "ns" else 2.6), z + (2.6 if f in "ns" else 1.05))) for w, x, z, f, _ in P["cars"]]
    stood = [("a " + g, W.box(g, x, z, f)) for g, x, z, f in P["props"] if g != BAYS]
    posts = [("a tree", (x - .3, z - .3, x + .3, z + .3)) for x, z, _ in P["trees"]] + [("a lamp", (x - .2, z - .2, x + .2, z + .2)) for x, z in P["lamps"] + [q[:2] for q in W.street_lamps(P)]]
    things = parked + stood + posts
    if BREAK == "market":
        things.append(("a made crate", (-7763, 7599, -7762, 7600)))
    paved = [(n, (a, b, c, d)) for n, a, b, c, d, colour in P["paint"] if colour in (M.ASPHALT, CONCRETE, GRAVEL)]
    near = sorted({a for a, b in B + things + paved for run in MARKET if W.from_line(b, run) < 9})
    ok("clear of Market Road, as it is and as it will be", not near, "9 m from its middle, or more" if not near else "%s" % near[:4])
    run = next(w["run"] for w in region["ways"] if w["name"] == "col_-5_1")
    water = [tuple(p[:2]) for p in run if 7300 < p[1] < 7800]
    lane = (LANE[0], LANE[1]) if BREAK != "post" else (LANE[0] - 2, LANE[1] - 2)
    mouths = [(-8046, lane[0], -8039, lane[1])] + [(q[1], 7636, q[3], 7644) for q in P["paint"] if q[4] == 7643]
    stands = [(round(x, 1), round(z, 1)) for x, z in marker_posts(water) + marker_posts(MARKET[0]) + marker_posts(MARKET[1]) + [q[:2] for q in W.street_lamps(P)] for m in mouths if m[0] - .5 < x < m[2] + .5 and m[1] - .4 < z < m[3] + .4]
    ok("no post or lamp in a mouth", not stands and len(mouths) == 5, "%d mouths" % len(mouths) if not stands else "at %s" % stands)
    if BREAK == "route":
        things.append(("a made post", (-7967.1, 7640, -7966.9, 7640.2)))
    met = {}
    for name, line in PEOPLE.items():
        for x, z in along(line):
            for a, b in things:
                if W.from_line(b, [(x, z), (x, z)]) < .5:
                    met.setdefault(name, set()).add(a)
    for name, line in TRUCKS.items():
        for x, z in line:
            for a, b in things + B:
                if W.from_line(b, [(x, z), (x, z)]) < 1.6:
                    met.setdefault(name, set()).add(a)
    ok("the people's ways and the trucks' are clear", not met, "%d and %d" % (len(PEOPLE), len(TRUCKS)) if not met else "%s" % met)
    ground = [b for n, b in paved if BREAK != "paving" or n != "YardMouth"] + STREETS
    bare = [(name, (x, z)) for name, line in TRUCKS.items() for x, z in line if not any(a - .01 <= x <= c + .01 and b - .01 <= z <= d + .01 for a, b, c, d in ground)]
    ok("the trucks' ways are paved all along", not bare, "yes" if not bare else "%s" % bare[:3])
    blocks = os.path.join(HERE, "..", "mods", "base", "blocks")
    on_map = {str(c.get("block", ""))[5:] for c in region["cells"]} - set(SQUARES)
    again = [n for n in sorted(on_map) if os.path.isfile(os.path.join(blocks, n + ".tscn")) and any(W.MODEL[k][0] in open(os.path.join(blocks, n + ".tscn"), encoding="utf-8").read() for k in ("flats", "brewery", "coop", "freight") if TWIN.get(n) != k)]
    again += ["a made one"] if BREAK == "twice" else []
    ok("none of the four stands anywhere else", not again, "once each, but for the flats' twin on the north side" if not again else "%s" % again)
    listed = json.load(open(os.path.join(HERE, "map_sections.json"), encoding="utf-8"))["carry_ways"]
    lost = [n for n in ("oxgate_freight_78_76", "oxgate_freight_77_76") if "base:" + n not in listed or BREAK == "carry"]
    ok("the squares Market Road crosses are listed for it", not lost, "tools/map_sections.json, carry_ways" if not lost else "%s" % lost)
    # The land under each building, where its square cannot level it: the floor stays over it, the foot of the wall in it.
    (oi, oj), rows = region["heights"]["origin"], region["heights"]["rows"]

    def land(x, z):
        i, j = math.floor((x + 50) / 100), math.floor((z + 50) / 100)
        u, v = (x + 50) / 100 - i, (z + 50) / 100 - j
        h = lambda a, b: rows[b - oj][a - oi]
        return (h(i, j) * (1 - u) + h(i + 1, j) * u) * (1 - v) + (h(i, j + 1) * (1 - u) + h(i + 1, j + 1) * u) * v
    floor = land(*BREWERY) + SINK["Brewery"]
    under = [land(x, z) - floor for x in range(-7874, -7850, 4) for z in range(7589, 7637, 4)]
    ok("the brewery's floor clears the land west of its square", max(under) < .08 and min(under) > -.1, "the land lies %.2f to %.2f m over its foot, its floor 0.08" % (min(under), max(under)))
    if not bad and not BREAK:
        write()
    print("OXGATE_FREIGHT_ROW: %s" % ("PASS (%d squares)" % len(SQUARES) if not bad else "FAIL (%s)" % "; ".join(sorted(set(bad)))))
    return not bad


if __name__ == "__main__":
    raise SystemExit(0 if check() else 1)
