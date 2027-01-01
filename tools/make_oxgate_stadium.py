"""Oxgate University north of Station Street: five squares between the second railroad and Station Street, Sixth Street
to Tenth Street. The heating plant and its coal yard, the fieldhouse and its back court, the football field with the
grandstand along the street, and the stadium's parking lot.

What stands where is the signed drawing's (tools/plan_oxgate_university.py, detail drawing 5): the three buildings, the
coal yard, the field and the lot are on its rectangles, and the check holds them to it. What the drawing leaves open is
here: the yard's coal, the drive in, the walks from Station Street, the goalposts, the sprint straight, the trees.

    python tools/make_oxgate_stadium.py         writes the squares, the routes the game's check goes (tools/oxgate_stadium.gd)
                                                and their checks: OXGATE_STADIUM: PASS or FAIL
    --break=goals | lamps | ground | knot | lot | rail | post | route | twice | paving | overlap | lane | cars | cell      made faults: each must FAIL, and nothing is written

New squares: tools/make_region.py first, then this. The squares are written by tools/make_oxgate_cereal.py's hand (a
copy of it, holding this table in place of its own); everything in the table is in the map's own metres.
"""
import importlib.util
import json
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import plan_oxgate_university as U                            # noqa: E402

_spec = importlib.util.spec_from_file_location("oxgate_stadium_hand", os.path.join(HERE, "make_oxgate_cereal.py"))
W = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(W)
M, BREAK = W.M, W.BREAK
OURS = ("goals", "lamps", "lot", "rail", "post", "route", "twice", "paving", "ground", "knot")    # the made faults that are this file's own; the rest are the other maker's
W.BREAK = "own" if BREAK in OURS else BREAK                   # (never empty in a made fault: the maker writes nothing then)

ROUTES = os.path.join(HERE, "oxgate_stadium_routes.json")
W.MODEL.update({                                              # file, far height, front, back door (None: none), half width, how deep to walk in
    "heating": ("oxgate_heating_plant", 14.0, 19.6, 19.6, 29.5, 6.0), "fieldhouse": ("oxgate_fieldhouse", 17.0, 19.6, 19.6, 45.0, 6.0),
    "grandstand": ("oxgate_grandstand", 11.0, 5.5, None, 89.5, 3.0)})
W.DOOR_X.update({"fieldhouse": (-6.0, 0.0), "grandstand": (-61.5, None)})


class Lit:
    """The other maker's check asks every painting it places to light windows at night. Bleachers and a bicycle rack have none."""
    def __init__(self, real):
        self.real = real

    def __getattr__(self, name):
        return getattr(self.real, name)

    def buildings(self, text):
        return [b for b in self.real.buildings(text) if not any(n in b[1] for n in ("ballfield_bleachers", "bike_rack"))]


W.oxgate_painted = Lit(W.oxgate_painted)

PLANT, FIELDHOUSE, STAND = (-7209.3, 7619.0), (-7104.5, 7619.0), (-6949.5, 7633.3)
CONCRETE, GRAVEL = W.CONCRETE, W.GRAVEL
KERBSTONE = "Color(0.675, 0.675, 0.65, 1)"                   # (the light edge the campus has across the street: tools/make_oxgate_quad.py)
CINDERS, COURT = "Color(0.23, 0.22, 0.21, 1)", "Color(0.24, 0.34, 0.3, 1)"
TURF, TURF_END, TRACK, WHITE = "Color(0.25, 0.43, 0.18, 1)", "Color(0.45, 0.14, 0.14, 1)", "Color(0.55, 0.3, 0.22, 1)", "Color(0.86, 0.86, 0.82, 1)"
RACK, TABLE, BAYS = "kit_bike_rack_painted", "oxgate_picnic_table", "kit_bay_row_single_12"
GOALPOST, COAL, BLEACHERS, BOARD = "oxgate_goalpost", "oxgate_coal_pile", "oxgate_ballfield_bleachers_painted", "oxgate_ballfield_scoreboard_painted"
FIELD_Z = 7588.4                                              # the middle of the field
GOAL = (-6995.7, -6904.3)                                     # the goal lines, 100 yards apart
GOALS = ((-7004.85, "e"), (-6895.15, "w")) if BREAK != "goals" else ((-7004.85, "w"), (-6895.15, "e"))       # each crossbar over its end line, and the way it faces: its post stands behind, off the field
bay = lambda x, k: round(x - 14.85 + 2.7 * k, 2)              # the middle of a marked space, 0 to 11 from the west
WEST_LOT, EAST_LOT = -6820.0 + 3, -6780.0 - 3                 # (the rows of spaces: one long block down the lot's middle, aisles each side)


def line(name, x0, z0, x1, z1, c=WHITE):
    return (name, x0, z0, x1, z1, c)


PAINT = [
    # the sidewalk's edge along the street, under every way in; and the walk round the plant's west corner to the yard's own gate
    ("Kerb", -7243, 7642.7, -6757, 7643, KERBSTONE), ("ShiftWalk", -7243, 7594, -7239, 7639, M.WALK),
    # the heating plant: coal yard behind it, the drive in from Station Street down its east side
    ("CoalYard", -7239.0, 7556, -7173.5, 7600, CINDERS), ("CoalGate", -7173.5, 7556, -7164.5, 7600, CINDERS), ("CoalDrive", -7173.5, 7600, -7164.5, 7643, M.ASPHALT), ("CoalMouth", -7178, 7639, -7160, 7643, M.ASPHALT),
    ("PlantStep", -7212, 7638.6, -7188, 7639, M.WALK),
    # the fieldhouse: its court behind, a back walk, and the walk to the field between it and the grandstand
    ("Court", -7140, 7562, -7112, 7588, COURT), ("CourtTop", -7138, 7564, -7114, 7564.2, WHITE), ("CourtFoot", -7138, 7585.8, -7114, 7586, WHITE),
    ("CourtLeft", -7138, 7564, -7137.8, 7586, WHITE), ("CourtRight", -7114.2, 7564, -7114, 7586, WHITE), ("CourtHalf", -7126.1, 7564, -7125.9, 7586, WHITE),
    ("KeyLeft", -7137.8, 7572, -7132, 7578, TURF_END), ("KeyRight", -7120, 7572, -7114.2, 7578, TURF_END),
    ("BackWalk", -7140, 7592, -7052, 7595, M.WALK), ("CourtWalk", -7127, 7588, -7123, 7592, M.WALK), ("NorthStep", -7106, 7595, -7103, 7599.4, M.WALK),
    ("FieldWalk", -7052, 7592, -7044, 7639, M.WALK), ("EastDoorWalk", -7059.2, 7617.5, -7052, 7620.7, M.WALK),
    # the field: turf, two end zones, a yard line every ten yards, the lines round it, and the sprint straight under the stand
    ("Turf", -7004.85, 7564.0, -6895.15, 7612.8, TURF), ("EndZoneWest", -7004.85, 7564.0, GOAL[0], 7612.8, TURF_END), ("EndZoneEast", GOAL[1], 7564.0, -6895.15, 7612.8, TURF_END)]
PAINT += [line("Yard%d" % (k * 10), round(GOAL[0] + 9.14 * k - .12, 2), 7564.0, round(GOAL[0] + 9.14 * k + .12, 2), 7612.8) for k in range(11)]
PAINT += [line("SideNorth", -7004.85, 7563.7, -6895.15, 7564.0), line("SideSouth", -7004.85, 7612.8, -6895.15, 7613.1),
          line("EndWest", -7005.15, 7563.7, -7004.85, 7613.1), line("EndEast", -6895.15, 7563.7, -6894.85, 7613.1),
          ("Straight", -7036, 7618, -6864, 7624, TRACK), line("Lane1", -7036, 7619.45, -6864, 7619.55), line("Lane2", -7036, 7620.95, -6864, 7621.05),
          line("Lane3", -7036, 7622.45, -6864, 7622.55), line("Finish", -6872, 7618, -6871.7, 7624),
          ("EastWalk", -6854, 7592, -6846, 7639, M.WALK),
          # the stadium's lot
          ("Lot", -6839, 7556, -6761, 7639, M.ASPHALT), ("LotMouthWest", -6841, 7639, -6821, 7643, M.ASPHALT), ("LotMouthEast", -6779, 7639, -6759, 7643, M.ASPHALT)]

ROWS = (7580.0, 7585.4, 7603.0, 7608.4, 7626.0)               # the lot's rows of spaces (two pairs back to back, and one by the street)
PROPS = (W.fence(-7238.9, 7553, -6846, 7553) + W.fence(-7238.9, 7553, -7238.9, 7593)
         + [(COAL, -7232.5, 7565.0, "s"), (COAL, -7232.5, 7586.0, "n"), (COAL, -7208.0, 7579.0, "n"), (COAL, -7192.0, 7579.0, "s")]
         + [(RACK, -7090.0, 7596.5, "s"), (RACK, -7084.0, 7596.5, "s"), (RACK, -7078.0, 7596.5, "s"), (TABLE, -7092.0, 7580.0, "s"), (TABLE, -7080.0, 7574.0, "e"), (TABLE, -7069.0, 7582.0, "s")]
         + [(GOALPOST, GOALS[0][0], FIELD_Z, GOALS[0][1]), (GOALPOST, GOALS[1][0], FIELD_Z, GOALS[1][1]), (BOARD, -6876.0, 7574.0, "w")]
         + [(BLEACHERS, x, 7559.0, "s") for x in (-6974.0, -6950.0, -6926.0)]
         + [(BAYS, x, z, "s") for x in (-6800.0,) for z in ROWS])
CARS = [("van", bay(-6800, 1), 7580.0, "n", 2), ("sedan", bay(-6800, 5), 7580.0, "s", 0), ("pickup", bay(-6800, 9), 7585.4, "n", 5), ("sedan", bay(-6800, 3), 7603.0, "s", 3),
        ("van", bay(-6800, 8), 7608.4, "n", 1), ("pickup", bay(-6800, 2), 7626.0, "s", 4)]
LAMPS = [(-7236.0, 7599.0), (-7176.5, 7557.5), (-7145.0, 7590.0), (-7065.0, 7590.0), (-7141.5, 7560.0),
         (-7014.0, 7561.0), (-6988.0, 7561.0), (-6912.0, 7561.0), (-6886.0, 7561.0), (-7020.0, 7626.0), (-6977.0, 7626.0), (-6922.0, 7626.0), (-6879.0, 7626.0),
         (-6842.5, 7570.0), (-6762.5, 7570.0), (-6842.5, 7615.0), (-6762.5, 7615.0)]
TREES = [(-7154, 7562, 9), (-7153, 7578, 10), (-7062, 7561, 11), (-7055.5, 7606, 7), (-7040.5, 7610, 7), (-7018, 7570, 10), (-7024, 7590, 12), (-7020, 7608, 9), (-7036, 7558, 11),
         (-6856.5, 7610, 7), (-6857, 7568, 11), (-6867, 7590, 9), (-6868, 7606, 10), (-6843, 7560, 8), (-6762.5, 7592, 9), (-7096, 7560, 9), (-7078, 7559, 10)]
DRIVES = [[(-7175, 7568), (-7219, 7568)], [(-7169, 7646), (-7169, 7589)], [(-7175, 7589), (-7219, 7589)],      # (the first runs west: the other maker's lane fault stands a van along it)
         
          [(-6831, 7646), (-6831, 7570)], [(-6826, 7567), (-6774, 7567)], [(-6769, 7570), (-6769, 7646)]]

P = {
    "title": "The university's stadium, Oxgate", "key": "stadium", "cols": (-72, -71, -70, -69, -68), "rows": (76,), "ground": M.GRASS,
    "streets": [], "walks": {"s": 7650}, "lots": (U, ()),
    "buildings": [("HeatingPlant", "heating", *PLANT, "s", "the night stoker and two fitters; steam to every hall on the campus"),
                  ("Fieldhouse", "fieldhouse", *FIELDHOUSE, "s", "the basketball team, the rowing machines, and whoever wants the showers"),
                  ("Grandstand", "grandstand", *STAND, "s", "the marching band practises on the top row; the groundsman keeps his roller under it")],
    "paint": PAINT, "props": PROPS, "cars": CARS, "lamps": LAMPS, "trees": TREES, "brush": [], "drives": DRIVES}
W.PIECES, W.BUILT, W.ON, W.FAULT_IN = {14: P}, (14,), [14], 14
W.ROUTES = {}                                                 # (the cereal works' truck routes are that maker's to check; this one's are TRUCKS below)
RAISE = {"Grandstand": 0.04}                                  # m: it stands across two squares, and only one of them can level the ground for it
LEVEL = {(-70, 76): 30.8, (-70, 77): 30.9}                     # the map's two corners at the grandstand's west end, as high as the two at its middle
BALLS = [("Football", -6948.6, FIELD_Z), ("Basketball", -7123.0, 7570.0)]
# The drawing's rectangle each thing stands on, and ours: a building by its model's box, a yard or a lot by its paint.
DRAWN = {"heating": "HeatingPlant", "fieldhouse": "Fieldhouse", "grandstand": "Grandstand", "coal": "CoalYard", "parking": "Lot"}
# Where people walk, a round for each square from the west, in world metres, walked out and back. Along the street alone, everybody on
# this side of it went in one long file; now they also go round to the yard, the court, the field and the lot.
# Each side of a round gets as many people as any other side, however short (mods/base/scripts/ambient.gd _put_walker): an 8 m end had
# twenty of them on it, so no side is under SIDE_LEAST. A round that ends where it began is walked round and round.
SIDE_LEAST = 30.0
FOOT = {-72: [(-7166, 7641), (-7241, 7641), (-7241, 7596), (-7166, 7596), (-7166, 7641)], -71: [(-7149, 7641), (-7051, 7641), (-7051, 7593.5), (-7125, 7593.5)],
        -70: [(-6951, 7641), (-7048, 7641), (-7048, 7600), (-7012, 7600)], -69: [(-6949, 7641), (-6852, 7641), (-6852, 7599), (-6886, 7599)],
        -68: [(-6761, 7641), (-6848, 7641), (-6848, 7594)]}

if BREAK == "knot":                                           # (the round as it was, turning back on its 8 m end)
    FOOT[-72] = [(-7151, 7641), (-7241, 7641), (-7241, 7596), (-7233, 7596)]


def walk(P, i, j):
    line = [(round(x - i * 100, 2), round(z - j * 100, 2)) for x, z in FOOT[i]]
    return [[x, 0, z] for x, z in (line[:-1] if line[0] == line[-1] else line + line[-2:0:-1])]


W.walk = walk
SQUARES = W.squares()
cells, roads = W.cells, W.roads                               # (tools/make_region.py)

# The ways people go, each from west to east where it leaves a square (the check looks at one square after another). World metres.
WALK_Z = 7641.0
AISLES = (-83.91, -61.53, -39.16, -16.78, 16.78, 39.16, 61.53, 83.91)      # the grandstand's stair aisles, each with a way in from Station Street under it
PEOPLE = {
    "Station Street's sidewalk, Sixth to Tenth": [(-7241, WALK_Z), (-6759, WALK_Z)],
    "the heating plant, in at Station Street and through to the coal yard": [(PLANT[0], WALK_Z), (PLANT[0], 7592)],
    "round the heating plant's west corner to the coal yard": [(-7241, WALK_Z), (-7241, 7596), (-7234, 7596)],
    "the heating plant's equipment bay": [(PLANT[0] + 18, WALK_Z), (PLANT[0] + 18, 7630)],
    "the plant's west coal bay, from the yard": [(PLANT[0] - 12, 7592), (PLANT[0] - 12, 7608)],
    "the plant's east coal bay, from the yard": [(PLANT[0] + 12, 7592), (PLANT[0] + 12, 7608)],
    "the fieldhouse's west front door": [(FIELDHOUSE[0] - 6, WALK_Z), (FIELDHOUSE[0] - 6, 7625)],
    "the fieldhouse's east front door, across the court and out to the field": [(FIELDHOUSE[0] + 6, WALK_Z), (FIELDHOUSE[0] + 6, 7625), (-7076, 7625), (-7076, 7619), (-7046, 7619)],
    "the fieldhouse's north door": [(FIELDHOUSE[0], 7593.5), (FIELDHOUSE[0], 7612)],
    "the fieldhouse's changing room": [(-7130, 7619), (-7141, 7619)],
    "the back walk, court to field": [(-7139, 7593.5), (-7046, 7593.5)],
    "the field, from Station Street, west of the stand": [(-7048, WALK_Z), (-7048, 7600), (-7000, 7600), (-6950, 7590)],
    "the field, from Station Street, east of the stand": [(-6900, 7600), (-6850, 7600), (-6850, WALK_Z)],
    "the stadium's lot, from Station Street": [(-6815, WALK_Z), (-6815, 7594)],
}
for _k, _x in enumerate(AISLES):
    PEOPLE["under the grandstand, way %d from the west" % (_k + 1)] = [(round(STAND[0] + _x, 2), WALK_Z), (round(STAND[0] + _x, 2), 7636.5)]


def curve(points, radius):
    """A way through these places a metre at a time, each corner taken at the radius given."""
    out = [points[0]]
    for a, b, c in zip(points, points[1:], points[2:]):
        u = ((a[0] - b[0]) / math.dist(a, b), (a[1] - b[1]) / math.dist(a, b))
        v = ((c[0] - b[0]) / math.dist(b, c), (c[1] - b[1]) / math.dist(b, c))
        turn = math.acos(max(-1, min(1, u[0] * v[0] + u[1] * v[1])))
        if turn > math.pi - .01:
            out.append(b)
            continue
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
    "off Station Street into the coal yard, round the heap and out": curve([(-7140, 7648.2), (-7169, 7648.2), (-7169, 7568), (-7222, 7568), (-7222, 7589), (-7169, 7589), (-7169, 7648.2), (-7200, 7648.2)], 10),
    "off Station Street through the stadium's lot and out": curve([(-6805, 7648.2), (-6831, 7648.2), (-6831, 7567), (-6769, 7567), (-6769, 7648.2), (-6795, 7648.2)], 10),
}
STREETS = [(-7257, 7643, -6643, 7657)]                        # what of the streets a truck may use: Station Street


def lower(H):
    """The map's corners under the grandstand's west half (tools/make_region.py, once the roads are laid)."""
    for c, y in LEVEL.items():
        H[c] = y
    return H


def write():
    """The scenes, by the other maker's hand, put right for this one; and the routes for the game's check."""
    for nm, (at, _) in SQUARES.items():
        path = os.path.join(W.OUT, nm + ".tscn")
        text = open(path, encoding="utf-8").read().replace("A square of Oxgate's works (docs/towns/oxgate.md). Written by tools/make_oxgate_cereal.py", "A square of Oxgate University (tools/plan_oxgate_university.py). Written by tools/make_oxgate_stadium.py")
        for who, y in RAISE.items():                          # (a scene's transform: nine of its turn, then x, y, z)
            text = re.sub(r'(\[node name="%s" [^\n]*\n(?:[^\n\[]*\n)*?transform = Transform3D\((?:[^,]+, ){9}[^,]+, )[^,]+(, )' % who, lambda m: "%s%s%s" % (m.group(1), y, m.group(2)), text)
        here = [(n, x - at[0] * 100, z - at[1] * 100) for n, x, z in BALLS if math.floor((x + 50) / 100) == at[0] and math.floor((z + 50) / 100) == at[1]]
        if here:
            if 'path="res://core/blocks/spawn.gd"' not in text or '[node name="Vehicles"' not in text:
                text += '\n[node name="Vehicles" type="Node3D" parent="."]\n'
            for n, x, z in here:
                text = text.rstrip("\n") + '\n\n[node name="%s" type="Node3D" parent="Vehicles"]\n%s\nscript = ExtResource("spawn")\nthing = "base:ball"\n' % (n, M.put("s", round(x, 2), round(z, 2), 0.5))
        open(path, "w", encoding="utf-8", newline="\n").write(text)
    hard = [[a, b, c, d] for _, a, b, c, d, colour in PAINT if colour in (M.ASPHALT, CONCRETE, GRAVEL, CINDERS)] + [list(s) for s in STREETS]
    with open(ROUTES, "w", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps({"_about": "Written by tools/make_oxgate_stadium.py; read by tools/oxgate_stadium.gd.", "squares": {n: list(k) for n, (k, _) in SQUARES.items()},
                            "people": PEOPLE, "trucks": TRUCKS, "drives": DRIVES, "paving": hard}, separators=(",", ":")).replace('],"', '],\n"') + "\n")


def along(way, step=.5):
    for (ax, az), (bx, bz) in zip(way, way[1:]):
        n = max(1, math.ceil(math.dist((ax, az), (bx, bz)) / step))
        for k in range(n + 1):
            yield ax + (bx - ax) * k / n, az + (bz - az) * k / n


def check():
    bad = [] if W.check() else ["the maker's own checks"]

    def ok(name, good, note):
        print("  %-46s %s  %s" % (name, "pass" if good else "FAIL", note))
        if not good:
            bad.append(name)
    print("the stadium's own")
    region = json.load(open(os.path.join(HERE, "..", "mods", "base", "maps", "region.json"), encoding="utf-8"))
    B = {b[0]: W.box(W.MODEL[b[1]][0], *b[2:5]) for b in P["buildings"]}
    rect = {p[0]: p[1:5] for p in PAINT}
    drawn = {r["label"]: r["poly"] for k in ("buildings", "lots") for r in U.layout()[k] if r["label"] in DRAWN}
    drawn["field"] = next(p for p in U.layout()["parks"] if min(q[1] for q in p) < 7600)
    got = dict({k: B.get(v, rect.get(v)) for k, v in DRAWN.items()}, field=(rect["Straight"][0], rect["Turf"][1], rect["Straight"][2], rect["Straight"][3]))   # (the drawn field is the whole ground: the turf and the straight)
    if BREAK == "lot":
        got["fieldhouse"] = (got["fieldhouse"][0] + 8, got["fieldhouse"][1], got["fieldhouse"][2] + 8, got["fieldhouse"][3])
    off = []
    for k, q in got.items():
        x0, x1, z0, z1 = min(p[0] for p in drawn[k]), max(p[0] for p in drawn[k]), min(p[1] for p in drawn[k]), max(p[1] for p in drawn[k])
        slack = 8.0 if k in ("coal", "parking") else 1.5      # (a yard and a lot are paint: they take in their fence and drive)
        inside = q[0] >= x0 - slack and q[2] <= x1 + slack and q[1] >= z0 - slack and q[3] <= z1 + slack
        filled = (min(q[2], x1) - max(q[0], x0)) * (min(q[3], z1) - max(q[1], z0)) >= .5 * (x1 - x0) * (z1 - z0)
        if not (inside and filled):
            off.append(k)
    ok("everything stands on its drawn rectangle", not off and len(got) == 6, "%d of them" % len(got) if not off else "%s" % off)
    stood = [("a " + g, W.box(g, x, z, f)) for g, x, z, f in PROPS if g != BAYS]
    parked = [("a " + w, (x - (1.05 if f in "ns" else 2.6), z - (2.6 if f in "ns" else 1.05), x + (1.05 if f in "ns" else 2.6), z + (2.6 if f in "ns" else 1.05))) for w, x, z, f, _ in CARS]
    posts = [("a tree", (x - .3, z - .3, x + .3, z + .3)) for x, z, _ in TREES] + [("a lamp", (x - .2, z - .2, x + .2, z + .2)) for x, z in LAMPS + [q[:2] for q in W.street_lamps(P)]]
    things = stood + parked + posts
    rails = list(things) + list(B.items())
    if BREAK == "rail":
        rails.append(("a made shed", (-6820, 7514, -6810, 7520)))
    near = [n for n, b in rails if W.from_line(b, U.RAIL2) < (20 if n in B else 8) or W.from_line(b, U.RAIL1) < (20 if n in B else 8)]
    ok("clear of both railroads to come", not near, "20 m for a building, 8 m for the rest" if not near else "%s" % near[:4])
    mouths = [rect[n] for n in ("CoalMouth", "LotMouthWest", "LotMouthEast")]
    lamps = [q[:2] for q in W.street_lamps(P)] + ([(-7169, 7642)] if BREAK == "post" else [])
    in_mouth = [(x, z) for x, z in lamps for m in mouths if m[0] - .5 < x < m[2] + .5 and m[1] - .4 < z < m[3] + .4]
    ok("no street lamp in a way in off Station Street", not in_mouth, "%d lamps, %d mouths" % (len(lamps), len(mouths)) if not in_mouth else "%s" % in_mouth)
    lit = [x for x, z in lamps if z > 7640] if BREAK != "lamps" else []
    dark = [x for x in range(-7235, -6764, 5) if min([abs(x - q) for q in lit] or [999]) > 45]
    ok("Station Street has its lamps", not dark, "%d, none farther than 45 m" % len(lit) if not dark else "%d of its places dark" % len(dark))
    turned = [x for x, f in GOALS if (x < (GOAL[0] + GOAL[1]) / 2) != (f == "e")]                       # (the post stands behind the way it faces: art/oxgate_goalpost.py)
    ok("both goalposts stand off the field", not turned, "yes" if not turned else "turned round at %s" % turned)
    if BREAK == "route":
        things.append(("a made post", (PLANT[0] - .1, 7596, PLANT[0] + .1, 7596.2)))
    met = {}
    for name, way in list(PEOPLE.items()) + [("the round of square %d" % i, way) for i, way in FOOT.items()]:
        for x, z in along(way):
            for a, b in things:
                if W.from_line(b, [(x, z), (x, z)]) < .5:
                    met.setdefault(name, set()).add(a)
    for name, way in TRUCKS.items():
        for x, z in way:
            for a, b in things + list(B.items()):
                if W.from_line(b, [(x, z), (x, z)]) < 1.6:
                    met.setdefault(name, set()).add(a)
    ok("the people's ways and the trucks' are clear", not met, "%d and %d" % (len(PEOPLE), len(TRUCKS)) if not met else "%s" % met)
    ground = [rect[n] for n in ("CoalYard", "CoalGate", "CoalDrive", "CoalMouth", "Lot", "LotMouthWest", "LotMouthEast") if BREAK != "paving" or n != "CoalDrive"] + STREETS
    bare = [(name, (x, z)) for name, way in TRUCKS.items() for x, z in way if not any(a - .01 <= x <= c + .01 and b - .01 <= z <= d + .01 for a, b, c, d in ground)]
    ok("the trucks' ways are paved all along", not bare, "yes" if not bare else "%s" % bare[:3])
    # What the first pictures showed (2027-01-01): a bite out of the yard, grass before the big doors, no kerb, a walk that just stopped.
    lies = [p for p in W.paint_of(P) if BREAK != "ground" or p[0] not in ("Kerb", "ShiftWalk")]
    top = lambda x, z: next((p[5] for p in reversed(lies) if p[1] <= x <= p[3] and p[2] <= z <= p[4]), None)
    plant = B["HeatingPlant"]
    wrong = ["no kerb at %d" % x for x in range(-7242, -6757, 2) if top(x, 7642.85) not in (KERBSTONE, M.ASPHALT)]
    wrong += ["grass at the plant's doors, %d" % x for x in range(int(plant[0]) + 1, int(plant[2])) if top(x, plant[1] - (.3 if BREAK != "ground" else -40)) != CINDERS]
    wrong += ["a bite out of the yard at %d, %d" % (x, z) for x in range(-7238, -7164, 2) for z in range(7557, 7599, 2) if top(x, z) != CINDERS]
    wrong += ["the sidewalk stops at the plant's corner"] if top(-7241, 7637) != M.WALK else []
    wrong += ["a walker's round off the pavement at %s, %s" % (x, z) for way in FOOT.values() for x, z in way if top(x, z) is None and not rect["Turf"][1] < z < rect["Turf"][3]]
    short = [(i, round(math.dist(a, b), 1)) for i, way in FOOT.items() for a, b in zip(way, way[1:]) if 0 < math.dist(a, b) < SIDE_LEAST]
    ok("no short end for walkers to pack on", not short, "every side %.0f m or more" % SIDE_LEAST if not short else "%s" % short)
    ok("kerb, yard and walks join up", not wrong, "yes" if not wrong else "%d: %s" % (len(wrong), wrong[:3]))
    blocks = os.path.join(HERE, "..", "mods", "base", "blocks")
    on_map = {str(c.get("block", ""))[5:] for c in region["cells"]} - set(SQUARES)
    again = [n for n in sorted(on_map) if os.path.isfile(os.path.join(blocks, n + ".tscn")) and re.search(r"models/oxgate_(heating_plant|fieldhouse|grandstand)(_painted)?\.glb", open(os.path.join(blocks, n + ".tscn"), encoding="utf-8").read())]
    again += ["a made one"] if BREAK == "twice" else []
    ok("none of the three stands anywhere else", not again, "once each" if not again else "%s" % again)
    if not bad and not BREAK:
        write()
    print("OXGATE_STADIUM: %s" % ("PASS (%d squares)" % len(SQUARES) if not bad else "FAIL (%s)" % "; ".join(sorted(set(bad)))))
    return not bad


if __name__ == "__main__":
    raise SystemExit(0 if check() else 1)
