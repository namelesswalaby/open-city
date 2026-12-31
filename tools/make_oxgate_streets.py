#!/usr/bin/env python3
"""Oxgate's streets of homes. A street is a line of data; this script makes its squares.

The data is in tools/oxgate_streets/: one file for each group of streets, so that several people can work at once.
    lots.json            every lot of the plan (tools/plan_oxgate_districts.py), kept once: --lots writes it again
    <group>.json         {"group", "about", "streets": [...]}, each street:
      "name"             its name in the plan: its lots, and its line, come from there
      "kind"             "street": straight, on the edges of the squares, with sidewalks and lamps
                         "lane": bent, or off those edges: a country road of its own, no sidewalk
                         "front": homes along a road the map has already (its name is the road's)
      "run"              for a street: its two ends, in metres. For a front: the part of the road that is built, if not all of it
      "stops"            why its last end may be on no other road, if it is not: it is paved there to turn round on
      "starts"           the same for its first end
      "reverse"          true: its line the other way round, so that the end that stops is the last
      "about"            who lives here, in a sentence. The rest gives it that look:
      "houses"           {model: how often}, over the kinds in HOUSES (a kind that is not named keeps its own mix)
      "folk"             {who: how often}, of FOLK below
      "trees"            [how many a square, "oak" | "poplar" | "mixed", smallest gap in metres]
      "lawn", "drive"    "kept" | "worn" | "long", "asphalt" | "gravel"
      "aprons"           [[name, "drive" | "walk" | "lawn", x0, z0, x1, z1]]: ground across the strip between this street and a place
                         another maker built beside it, in metres of the map (only in squares of ours; the place paves its own)
      "plots"            true: on a lane, each home has its lawn round it, laid in one to three steps along its lot
                         by how far the lot is turned; a lawn's name ("kept") instead of true: all of them that one. (A straight street's
                         homes have theirs already. Without it a home on a lane stands in whatever the field there grows.)
      "setback"          metres added to how far back the plan has each house (-3 to 6)
To add streets: write a file (or a line in yours), run this, then tools/make_region.py. Two groups may share a square: its
scene is made from all the files, so after a merge run both again and take what they write.

    python tools/make_oxgate_streets.py            writes the squares and checks them: OXGATE_STREETS: PASS or FAIL
    --break=air | overlap | twin | drive | road | dark | wet | post | carry | mouth | corner | walk | lawn     made faults, each must FAIL (nothing is written)
    godot --headless --path . tools/oxgate_streets.tscn -- --solo --map=base:region      the same streets in the game
"""
import glob
import json
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import oxgate_painted as P                                  # noqa: E402
from make_oxgate_east import marker_posts                   # noqa: E402

OUT = os.path.join(HERE, "..", "mods", "base", "blocks")
DATA = os.path.join(HERE, "oxgate_streets")
REGION = os.path.join(HERE, "..", "mods", "base", "maps", "region.json")
BREAK = next((a.split("=", 1)[1] for a in sys.argv[1:] if a.startswith("--break=")), "")
PRE, CELL, PAVE_IN, PAVE_OUT = "oxgate_st_", 100.0, 39.0, 43.0
CARS_MOST, PAINT_MOST, YARDS_MOST = 4, 40, 4                # in a square
# Squares held for another piece, though nothing of it is in the map yet: no lot, drive or sidewalk of ours goes on them. The
# highway's places keep (-64, 69) and (-64, 72) (the manager Emmett's default (E), 2026-12-23; walaby may strike it): the motor court
# and the bowling alley of tools/make_oxgate_highway.py. Sorrel Street and Dock Street still run on their edges from the highway:
# those two places stand at least 10 m and 40 m off the streets' middle lines, so nothing of theirs is on them. The streets are laid
# out as if these squares were free, and then what would stand on them is left out, so that no other square changes.
HELD = {(-64, 69): "held for the highway's motor court", (-64, 72): "held for the highway's bowling alley"}
ROAD_CLEAR = {"col_-4_2": 14.0, "row_5_1": 10.5}            # m from a road's middle where nothing stands; 9 for the rest
FRONT_AT = {"row_5_1": 12.0}                                # m from a road's middle to its lots (10 for the map's other roads, 7.5 for a street)
GRASS, ASPHALT, GRAVEL = "Color(0.36, 0.42, 0.27, 1)", "Color(0.24, 0.24, 0.25, 1)", "Color(0.56, 0.54, 0.48, 1)"
PAVEMENT, WALK = "Color(0.553, 0.553, 0.533, 1)", "Color(0.66, 0.65, 0.61, 1)"
LAWN = {"kept": "Color(0.35, 0.46, 0.25, 1)", "worn": "Color(0.45, 0.45, 0.29, 1)", "long": "Color(0.4, 0.45, 0.25, 1)"}
TREE = {"oak": ["models/tree_oak.glb"], "poplar": ["models/tree_poplar.glb"], "mixed": ["models/tree_oak.glb", "models/tree_oak.glb", "models/tree_poplar.glb"]}
COLOURS = ["0.75, 0.08, 0.1", "0.15, 0.2, 0.38", "0.88, 0.86, 0.8", "0.55, 0.57, 0.6", "0.2, 0.36, 0.22", "0.62, 0.5, 0.3", "0.3, 0.3, 0.33"]
# a model: the middles of its front doors, across it. All of them are painted, each in two or three ways, and have a far copy.
DOORS = {"kit_shotgun_house": [0.95], "kit_gable_cottage": [1.6], "kit_bungalow": [1.7], "kit_cape_cod": [0.0], "kit_ranch_house": [1.1], "kit_foursquare": [1.95],
         "kit_victorian_frame": [-1.1], "kit_farmhouse": [0.0], "mill_glebe_duplex": [-4.35, 4.35], "damhead_hillside_duplex": [-3.0, 3.0],
         "oxgate_fourplex": [-1.7], "oxgate_row_five": [-9.4, -3.6, -1.85, 4.15]}
ASIDE = {"oxgate_row_five": [(15.95, 4.7)]}                # a door that is reached from steps at the side: across it, and how far behind its front
HOUSES = {"house": {"kit_gable_cottage": 4, "kit_bungalow": 4, "kit_shotgun_house": 2, "kit_cape_cod": 3}, "big house": {"kit_foursquare": 3, "kit_victorian_frame": 2, "kit_ranch_house": 2},
          "duplex": {"mill_glebe_duplex": 3, "damhead_hillside_duplex": 2}, "country house": {"kit_farmhouse": 3, "kit_ranch_house": 3}, "farmhouse": {"kit_farmhouse": 1},
          "fourplex": {"oxgate_fourplex": 1}, "row": {"oxgate_row_five": 1}}
HOMES = {"mill_glebe_duplex": 2, "damhead_hillside_duplex": 2, "oxgate_fourplex": 4, "oxgate_row_five": 5}      # in one building
SPARE = {"house": ["kit_shotgun_house"], "duplex": ["kit_shotgun_house"], "big house": ["kit_cape_cod", "kit_bungalow"], "country house": ["kit_cape_cod", "kit_foursquare"], "farmhouse": ["kit_foursquare"]}     # what else a lot takes, when its own kinds would stand by their twins or do not fit
SHARED = {"fourplex": 4, "row": 5}                          # the bays in the yard behind, that its homes park in
# The plan has 33 lots of apartments, 48 to 63 m wide, twelve homes each. No painted building is short enough (the garden flats are
# 72 m), so each holds two fourplexes on one wide drive, eight homes. When there is one: a line in HOUSES, DOORS and HOMES, and
# "apartments" goes from here.
PAIRS = {"apartments": "fourplex"}
WAIT = {}                                                   # a kind of lot with no painted model at all, and why: it stays grass
# who lives there: cars, what stands behind (a garage is at the drive's end), the lawn if it is not the street's own
FOLK = {"old couple": (["base:sedan"], ["kit_garage", "kit_backyard_a"], "kept"), "young family": (["base:sedan"], ["kit_shed", "kit_backyard_c"], "worn"), "mall shift": (["base:sedan"], ["kit_backyard_b"], ""),
        "hospital shift": (["base:sedan"], ["kit_garage"], ""), "tenants": (["base:pickup"], [], "worn"), "widow": ([], ["kit_shed", "kit_backyard_a"], "long"), "mechanic": (["base:pickup", "base:sedan"], ["kit_garage", "kit_shed"], "worn"),
        "students": (["base:sedan"], ["kit_backyard_b"], "long"), "nobody since spring": ([], ["kit_shed"], "long")}
NO_WINDOWS = ("kit_shed", "kit_garage", "kit_backyard")


# ---- geometry ---------------------------------------------------------------------------------------------------------
def spun(x, z, deg):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return c * x + s * z, -s * x + c * z


_box = {}


def size(kit):
    """x0, z0, x1, z1, height of a model as painted."""
    if kit not in _box:
        (x0, _, z0), (x1, y1, z1) = P.model((P.paintings(kit) or [kit])[0])["box"]
        _box[kit] = (x0, z0, x1, z1, y1)
    return _box[kit]


def stand(kit, at, deg, by=0.0):
    x0, z0, x1, z1, _ = size(kit)
    return [(at[0] + a, at[1] + b) for a, b in (spun(*p, deg) for p in ((x0 - by, z0 - by), (x1 + by, z0 - by), (x1 + by, z1 + by), (x0 - by, z1 + by)))]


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


def strip(run, half):
    out = []
    for a, b in zip(run, run[1:]):
        L = math.dist(a[:2], b[:2]) or 1.0
        nx, nz = -(b[1] - a[1]) / L * half, (b[0] - a[0]) / L * half
        out.append([(a[0] + nx, a[1] + nz), (b[0] + nx, b[1] + nz), (b[0] - nx, b[1] - nz), (a[0] - nx, a[1] - nz)])
    return out


def box(x0, z0, x1, z1):
    return [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]


def square_of(x, z):
    return math.floor(x / CELL + 0.5), math.floor(z / CELL + 0.5)


class Ground:
    """What is taken, found by where it is."""
    def __init__(self):
        self.at = {}

    def keys(self, q):
        return [(i, j) for i in range(int(min(p[0] for p in q) // 50), int(max(p[0] for p in q) // 50) + 1) for j in range(int(min(p[1] for p in q) // 50), int(max(p[1] for p in q) // 50) + 1)]

    def add(self, q, what):
        for k in self.keys(q):
            self.at.setdefault(k, []).append((q, what))

    def hit(self, q, by=0.05, but=()):
        return next((w for k in self.keys(q) for s, w in self.at.get(k, ()) if w not in but and meet(q, s, by)), None)


# ---- the data ---------------------------------------------------------------------------------------------------------
def plan():
    return json.load(open(os.path.join(DATA, "lots.json"), encoding="utf-8"))


def streets():
    """Every street of every group: its line put in from the plan, where the file does not say."""
    lines, out = plan()["lines"], []
    for f in sorted(glob.glob(os.path.join(DATA, "*.json"))):
        d = json.load(open(f, encoding="utf-8"))
        for s in d.get("streets", []):
            s = dict({"kind": "street", "houses": {}, "folk": {}, "trees": [6, "mixed", 9.0], "lawn": "worn", "drive": "gravel", "setback": 0.0}, **s, group=d["group"])
            s["run"] = [tuple(p) for p in s.get("run") or lines[s["name"]]][::-1 if s.get("reverse") else 1]
            if s["name"] not in [o["name"] for o in out]:   # (two groups with one street: the first has it, and check() says so)
                out.append(s)
            else:
                TWICE.append("%s is in two groups' files, one of them %s" % (s["name"], d["group"]))
    meetings(out)
    return out


def region():
    """The map as it is without our own lanes in it, which make_region.py puts there."""
    R = json.load(open(REGION, encoding="utf-8"))
    R["ways"] = [w for w in R["ways"] if not w["name"].startswith("oxgate_lane_")]
    return R


def corners(run):
    """The map's corners along a straight street."""
    (x0, z0), (x1, z1) = run[0], run[-1]
    n = max(1, round(max(abs(x1 - x0), abs(z1 - z0)) / 100))
    return [(x0 + (x1 - x0) * t / n, z0 + (z1 - z0) * t / n) for t in range(n + 1)]


def meetings(all_):
    """Gives every two roads of ours that cross or meet one place in common, for the map to make a junction of: a lane is
    led through a street's corner, two lanes through one point, and a lane that ends short of another goes on to it."""
    def cross(a, b, e, f):
        r, s = (b[0] - a[0], b[1] - a[1]), (f[0] - e[0], f[1] - e[1])
        k = r[0] * s[1] - r[1] * s[0]
        if abs(k) < 1e-9:
            return None
        t, u = ((e[0] - a[0]) * s[1] - (e[1] - a[1]) * s[0]) / k, ((e[0] - a[0]) * r[1] - (e[1] - a[1]) * r[0]) / k
        return (a[0] + t * r[0], a[1] + t * r[1]) if -1e-6 <= t <= 1 + 1e-6 and -1e-6 <= u <= 1 + 1e-6 else None

    def lead(s, n, p):                                      # through p, between its places n and n + 1, with none so near that the lane would jerk
        run = s["run"]
        s["run"] = [q for q in run[:n + 1] if math.dist(q, p) > 9 or q == run[0] and math.dist(q, p) > 0.1] + [p] + [q for q in run[n + 1:] if math.dist(q, p) > 9 or q == run[-1] and math.dist(q, p) > 0.1]

    def once(s, o):
        for n, (a, b) in enumerate(zip(s["run"], s["run"][1:])):
            for m, (e, f) in enumerate(zip(o["run"], o["run"][1:])):
                p = cross(a, b, e, f)
                if p:
                    p = tuple(round((v - 50) / 100) * 100.0 + 50 for v in p) if o["kind"] == "street" else tuple(round(v, 1) for v in p)
                    if p not in s["run"]:
                        lead(s, n, p)
                    if o["kind"] == "lane" and p not in o["run"]:
                        lead(o, m, p)
                    return
    lanes = [s for s in all_ if s["kind"] == "lane"]
    for n, s in enumerate(lanes):
        for o in [q for q in all_ if q["kind"] == "street"] + lanes[n + 1:]:
            once(s, o)
        for end in (0, -1):
            p, near = s["run"][end], []
            for o in lanes:
                for m, (a, b) in enumerate(zip(o["run"], o["run"][1:])) if o is not s else ():
                    t = max(0.0, min(1.0, ((p[0] - a[0]) * (b[0] - a[0]) + (p[1] - a[1]) * (b[1] - a[1])) / (math.dist(a, b) ** 2 or 1)))
                    q = (round(a[0] + t * (b[0] - a[0]), 1), round(a[1] + t * (b[1] - a[1]), 1))
                    near.append((math.dist(p, q), o["name"], m, q))
            if near and 0.2 < min(near)[0] < 16:
                _, name, m, q = min(near)
                o = next(o for o in lanes if o["name"] == name)
                if q not in o["run"]:
                    lead(o, m, q)
                s["run"] = [q] + s["run"] if end == 0 else s["run"] + [q]
    for s in lanes:                                         # an end within 19 m of a corner that a road of the map has a place at comes out there
        for end in (0, -1):
            for q in {tuple(p[:2]) for w in region()["ways"] if w["name"][:3] in ("row", "col") for p in w["run"]}:
                p = s["run"][end]
                if 0.2 < math.dist(p, q) < 19 and all(abs((v - 50) % 100) < 0.1 for v in q) and (abs(p[0] - q[0]) < 0.1 or abs(p[1] - q[1]) < 0.1):
                    s["run"][end] = q
    held = {q for s in all_ if s["kind"] == "street" for q in corners(s["run"])}
    for s in lanes:                                         # the map's places are 20 to 150 m apart: the plan's line has them closer
        fixed = held | {q for o in lanes if o is not s for q in o["run"]} | {s["run"][0], s["run"][-1]}
        run = []
        for n, q in enumerate(s["run"]):
            if q in fixed:
                while run and run[-1] not in fixed and math.dist(run[-1], q) < 22:
                    run.pop()
                run.append(q)
            elif math.dist(run[-1], q) >= 22:
                run.append(q)
        bend = lambda n: abs(math.degrees(math.remainder(math.atan2(run[n + 1][1] - run[n][1], run[n + 1][0] - run[n][0]) - math.atan2(run[n][1] - run[n - 1][1], run[n][0] - run[n - 1][0]), math.tau)))
        for _ in range(60):                                 # no bend of more than 20 degrees at one place, by the map's rule: eased a little at a time
            sharp = [n for n in range(1, len(run) - 1) if bend(n) > 18.5]
            for n in sharp:                                 # (at a place it shares it cannot move, so its neighbours do)
                if run[n] in fixed:
                    by = [(run[n][i] - (run[n - 1][i] + run[n + 1][i]) / 2) * 0.4 for i in (0, 1)]
                    for m in (n - 1, n + 1):
                        if run[m] not in fixed:
                            run[m] = tuple(round(run[m][i] + by[i], 1) for i in (0, 1))
            for n in sorted({m for n in sharp for m in (n - 1, n, n + 1) if 0 < m < len(run) - 1 and run[m] not in fixed}):
                run[n] = tuple(round(run[n][i] * 0.8 + (run[n - 1][i] + run[n + 1][i]) * 0.1, 1) for i in (0, 1))
        s["thin"] = run
    for s in lanes:                                         # (all of them at once, or a place two share could go from one)
        run = s.pop("thin")
        out = run[:1]
        for a, b in zip(run, run[1:]):
            n = math.ceil(math.dist(a, b) / 120)
            out += [tuple(round(a[i] + (b[i] - a[i]) * t / n, 1) for i in (0, 1)) for t in range(1, n)] + [b]
        s["run"] = out


TWICE = []
NO_LAWN = {}                                                # square -> the lawns there was no room for
STREETS = streets() if os.path.exists(os.path.join(DATA, "lots.json")) else []
if BREAK == "corner":                       # a street written ten metres short
    s = next(s for s in STREETS if s["kind"] == "street")
    s["run"][-1] = tuple(v + (a > v) * 10 - (a < v) * 10 for v, a in zip(s["run"][-1], s["run"][0]))
if BREAK == "air":                          # a street that goes on past its end for no reason
    s = next(s for s in STREETS if s["kind"] == "street")
    s["run"][-1] = tuple(v + (v > a) * 100 - (v < a) * 100 for v, a in zip(s["run"][-1], s["run"][0]))
    s.pop("stops", None)


def name_of(k):
    return PRE + "%d_%d" % (-k[0], k[1])


def keep_lots():
    """--lots: the plan's east side as it stands with none of these squares built, written once for everybody."""
    import plan_oxgate_town as O
    c = O.G.MAP["cells"]
    c[:] = [q for q in c if not q["block"].startswith(("base:oxgate_east_", "base:" + PRE))]
    import plan_oxgate_districts as D
    rows = []
    for h in D.layout()[0]:
        if h["d"] != "east":
            continue
        a, b, c = h["lot"][:3]
        w, d = math.dist(a, b), math.dist(b, c)
        u, v = ((b[0] - a[0]) / w, (b[1] - a[1]) / w), ((c[0] - b[0]) / d, (c[1] - b[1]) / d)
        e = [((p[0] - a[0]) * u[0] + (p[1] - a[1]) * u[1], (p[0] - a[0]) * v[0] + (p[1] - a[1]) * v[1]) for p in h["house"]]
        rows.append([h["street"], h["kind"], round(a[0], 1), round(a[1], 1), round(math.degrees(math.atan2(u[1], u[0])), 2), 1 if u[0] * v[1] - u[1] * v[0] > 0 else -1, round(w, 1), round(d, 1), round(min(p[1] for p in e), 1), int(min(p[0] for p in e) < 2)])
    lines = {n: [[round(x, 1) for x in p[:2]] for p in q] for d, n, _, q in D.ROADS if d == "east"}
    lines.update({n: [list(p) for p in q] for n, q in D.MILES if n in {r[0] for r in rows}})
    keep = [[[round(x, 1) for x in p] for p in q] for _, q in O.PATHS]
    with open(os.path.join(DATA, "lots.json"), "w", encoding="utf-8", newline="\n") as f:
        f.write('{"_about": "The east side\'s lots, as tools/plan_oxgate_districts.py drew them (python tools/make_oxgate_streets.py --lots). A lot: its street, kind, the corner on the street it starts from (x, z), which way it goes on along the street (degrees), the side it lies on, how wide, how deep, how far back its house is, and whether the house keeps to the corner\'s side (the drive is on the other).",\n"lines": {\n')
        f.write(",\n".join('"%s": %s' % (n, json.dumps(q, separators=(",", ":"))) for n, q in sorted(lines.items())) + '},\n"paths": [\n' + ",\n".join(json.dumps(q, separators=(",", ":")) for q in keep) + '],\n"lots": [\n')
        f.write(",\n".join(json.dumps(r, separators=(",", ":")) for r in rows) + "]}\n")
    print("%d lots of %d streets kept" % (len(rows), len({r[0] for r in rows})))


# ---- what stands where ------------------------------------------------------------------------------------------------
def corridor(s):
    """What a street keeps clear of anything standing."""
    return {"street": 11.4, "lane": 7.5}.get(s["kind"]) or ROAD_CLEAR.get(s["name"], 9.0)


def posts():
    """The marker posts along the map's roads here and our lanes, as they will stand: no drive comes out on one."""
    theirs = [dict(w, run=[list(p) for p in w["run"]]) for w in WAYS if not w["name"].startswith("oxgate_lane_")]
    all_ = theirs + ways(theirs, True)
    lanes = [q for w in all_ if w["name"].startswith("oxgate_lane_") for q in (w["run"][0], w["run"][-1])]
    return [p for p in marker_posts(all_) if not any(math.dist(p, q[:2]) < 9 for q in lanes)]      # (none in the ground of the junction at a lane's end)


def build():
    """(homes, left: {why: how many}, taken, others: the squares somebody else built)"""
    data, R = plan(), region()
    others = {tuple(c["at"]): c["block"] for c in R["cells"] if not c["block"].startswith("base:" + PRE) and tuple(c["at"]) not in HELD}
    ground, homes, left, put = Ground(), [], {}, []         # put: (model, painting, where) of every house so far
    ours = {s["name"] for s in STREETS}
    for w in R["ways"]:
        if any(-6600 < p[0] < -3100 and 5800 < p[1] < 9900 for p in w["run"]):
            for q in strip([p[:2] for p in w["run"]], ROAD_CLEAR.get(w["name"], 9.0)):
                ground.add(q, "road " + w["name"])
    for n, q in data["lines"].items():                      # every street of the plan, built or not, keeps its ground
        for r in strip(q, next((corridor(s) for s in STREETS if s["name"] == n), 11.0)):
            ground.add(r, "road " + n)
    for q in data["paths"]:
        for r in strip(q, 5.0):
            ground.add(r, "the students' path")
    for k, b in others.items():
        if -66 < k[0] < -31 and 58 < k[1] < 99:
            ground.add(box(k[0] * CELL - 50, k[1] * CELL - 50, k[0] * CELL + 50, k[1] * CELL + 50), b)
    for s in STREETS:
        for _, _, *r in s.get("aprons", []):
            ground.add(box(r[0] - 1, r[1], r[2] + 1, r[3]), "an apron of " + s["name"])
    for x, z in posts():
        ground.add(box(x - 0.2, z - 0.2, x + 0.2, z + 0.2), "a marker post")
    waits = lambda why: left.__setitem__(why, left.get(why, 0) + 1)
    order = {s["name"]: n for n, s in enumerate(STREETS)}
    lots = sorted((r for r in data["lots"] if r[0] in ours), key=lambda r: (order[r[0]], r[5], r[2] * math.cos(math.radians(r[4])) + r[3] * math.sin(math.radians(r[4]))))
    halves = []
    for l in lots:
        if l[1] in PAIRS:                                   # two buildings, each at its own end of the lot, their drives together in the middle
            u = (math.cos(math.radians(l[4])) * l[6] / 2, math.sin(math.radians(l[4])) * l[6] / 2)
            halves += [[l[0], PAIRS[l[1]], l[2], l[3], *l[4:6], l[6] / 2, l[7], l[8], 1], [l[0], PAIRS[l[1]], l[2] + u[0], l[3] + u[1], *l[4:6], l[6] / 2, l[7], l[8], 0]]
        else:
            halves.append(l)
    for street, kind, ax, az, along, side, wide, deep, back, near_left in halves:
        s = STREETS[order[street]]
        if s["kind"] == "front" and not (min(p[0] for p in s["run"]) - 1 < ax < max(p[0] for p in s["run"]) + 1 and min(p[1] for p in s["run"]) - 40 < az < max(p[1] for p in s["run"]) + 40 or min(p[1] for p in s["run"]) - 1 < az < max(p[1] for p in s["run"]) + 1 and min(p[0] for p in s["run"]) - 40 < ax < max(p[0] for p in s["run"]) + 40):
            continue
        if kind in WAIT:
            waits(kind + ": " + WAIT[kind])
            continue
        rnd = random.Random("%s %.0f %.0f" % (street, ax, az))
        u = (math.cos(math.radians(along)), math.sin(math.radians(along)))
        v = (-u[1] * side, u[0] * side)
        at = lambda a, b: (ax + u[0] * a + v[0] * b, az + u[1] * a + v[1] * b)
        deg = math.degrees(math.atan2(-v[0], -v[1]))
        square = abs(math.sin(math.radians(2 * along))) < 0.02
        deg = round(deg) if square else deg
        hand = 1 if spun(1, 0, deg)[0] * u[0] + spun(1, 0, deg)[1] * u[1] > 0 else -1
        kerb = {"street": 7.3, "lane": 3.4}.get(s["kind"], 3.4) - {"street": 7.5, "lane": 7.5}.get(s["kind"], FRONT_AT.get(street, 10.0))      # where a drive starts, from the lot's front line
        folk = s["folk"] or {f: 1 for f in FOLK}
        last = next((h for h in reversed(homes) if h["row"] == (street, side)), {})
        names = [f for f in folk if f != last.get("who")] or list(folk)
        who = rnd.choices(names, [folk[f] for f in names])[0]
        cars, behind, lawn = FOLK[who]
        mix = {m: n for m, n in s["houses"].items() if m in HOUSES[kind]} or HOUSES[kind]
        tries = []
        for m in sorted(mix, key=lambda m: rnd.random() ** (1.0 / mix[m]), reverse=True) + [m for m in list(HOUSES[kind]) + SPARE.get(kind, []) if m not in mix]:
            for g in sorted(P.paintings(m), key=lambda g: rnd.random()):
                tries.append((m, g))
        done, why = None, "no room beside its neighbours"
        for far in (45.0, 25.0):                            # no twin in sight, or at least none next door or across the street
            for m, g in tries:
                x0, z0, x1, z1, _ = size(m)
                if x1 - x0 + (3.7 if kind == "row" else 4.4) > wide or m == last.get("model") and kind not in SHARED:
                    continue
                w0, w1 = (x0, x1) if hand > 0 else (-x1, -x0)
                spare = max(0.0, wide - (x1 - x0) - 4.4)
                a = 0.8 + rnd.uniform(0, min(spare, 2.0)) - w0 if near_left else wide - 0.8 - rnd.uniform(0, min(spare, 2.0)) - w1
                b0 = max(kerb + (7.0 if s["kind"] == "street" else 9.0), back + s["setback"] + rnd.uniform(-0.8, 0.8), 3.0)
                for b, da in [(b0 + db, da) for db in (0, 2, 4, 7, 11) for da in (0, 1.5, -1.5, 3, -3, 5, -5, 8, -8)]:
                    c = at(a + da, b + z1)
                    q = stand(m, c, deg, 0.4)
                    k = square_of(*c)
                    if k in others:
                        why = "on ground another tool built"
                        continue
                    if any(abs(p[0] - k[0] * CELL) > 49 or abs(p[1] - k[1] * CELL) > 49 for p in q) or b + z1 - z0 > deep + 4:
                        why = "over a square's edge"
                        continue
                    if any(math.dist(c, o[2]) < (far if o[1] == g else 0) for o in put) or any(o[0] == m and math.dist(c, o[2]) < 21 for o in put):
                        continue
                    d_mid = a + da + (w1 + 0.7 + 1.4 if near_left else w0 - 0.7 - 1.4)
                    way = [at(d_mid - 1.4, kerb), at(d_mid + 1.4, kerb), at(d_mid + 1.4, b + 6.5), at(d_mid - 1.4, b + 6.5)]
                    path = [at(a + da + w0, kerb + 1), at(a + da + w1, kerb + 1), at(a + da + w1, b), at(a + da + w0, b)]
                    walks = [strip([at(a + da + hand * d, kerb + 1), at(a + da + hand * d, kerb - 1.5)], 0.7)[0] for d in DOORS[m] + [q[0] for q in ASIDE.get(m, [])]]
                    own = ("road " + street,)
                    if ground.hit(q) or ground.hit([at(d_mid - 1.6, kerb - 1.5), at(d_mid + 1.6, kerb - 1.5)] + way[2:], but=own) or ground.hit(path, 0.3, but=own) or any(ground.hit(q, but=own) for q in walks) or any(square_of(*p) in others for p in way):
                        continue
                    done = (m, g, c, a + da, b, d_mid, way)
                    break
                if done:
                    break
            if done:
                break
        if not done:
            waits(why)
            continue
        m, g, c, a, b, d_mid, way = done
        if s["kind"] == "lane":                             # (at a bend a lane swings away from its lots: the drive goes on to it)
            while kerb > -20 and not any(meet([at(d_mid - 1.4, kerb), at(d_mid + 1.4, kerb), at(d_mid + 1.4, kerb + 0.3), at(d_mid - 1.4, kerb + 0.3)], q, 0.2) for q in strip(s["run"], 3.5)):
                kerb -= 0.3
        x0, z0, x1, z1, tall = size(m)
        if BREAK == "road" and len(homes) == 2:
            c = at(a, -9.0)
        if BREAK == "overlap" and len(homes) == 3:
            c = (homes[2]["at"][0] + 3, homes[2]["at"][1])
        if BREAK == "twin" and last:
            m, g = last["model"], last["glb"]
        h = {"who": who, "model": m, "glb": g, "at": c, "deg": deg, "row": (street, side), "street": street, "kind": kind, "yard": [], "cars": [], "square": square}
        put.append((m, g, c))
        q = stand(m, c, deg)
        ground.add(q, "a house of " + street)
        rear = b + z1 - z0
        run_in = lambda to: [at(d_mid - 1.8, b + 6.5), at(d_mid + 1.8, b + 6.5), at(d_mid + 1.8, to), at(d_mid - 1.8, to)]    # the drive beyond the front, with room at its sides
        end = b + (6.5 if ground.hit(run_in(b + 8.0)) else 8.0)
        h["court"], bays = None, SHARED.get(kind, 0)
        if bays:                                            # a yard behind that they all park in: the bays along its far side, room to turn before them
            in_ = -1 if near_left else 1
            e0, e1 = d_mid - 1.4 * in_, d_mid - 1.4 * in_ + in_ * 2.7 * bays
            court = [at(e0, rear + 0.6), at(e1, rear + 0.6), at(e1, rear + 11.4), at(e0, rear + 11.4)]
            if not ground.hit(court, 0.3) and not ground.hit(run_in(rear + 0.6)) and not any(square_of(*p) in others for p in court):
                h["court"], end = court, rear + 0.8
                ground.add(court, "a yard of " + street)
                behind, cars = [], []
                for t in sorted(rnd.sample(range(bays), bays - 2 + rnd.randrange(2))):
                    h["cars"].append((rnd.choice(("base:sedan", "base:sedan", "base:pickup")), at(e0 + in_ * (1.35 + 2.7 * t), rear + 8.8), deg + rnd.choice((0, 0, 180)) + rnd.uniform(-2, 2), COLOURS[rnd.randrange(len(COLOURS))]))
        for y in behind:
            yk = P.paintings(y) or [y]
            yg = yk[rnd.randrange(len(yk))]
            gx0, gz0, gx1, gz1, _ = size(y)
            if y == "kit_garage":
                spots = [(d_mid, rear + 1.5 + t + gz1, deg) for t in (0, 1.5, 3)]
            elif y == "kit_shed":
                spots = [(a + rnd.uniform(-3, 3), min(rear + 5 + t, deep - 1) + gz1, deg + rnd.uniform(-8, 8) * (0 if square else 1)) for t in (0, 3, 6)]
            else:
                spots = [(a + t, rear + 1.2 - gz0 + rnd.uniform(0, 1.5), deg + 180) for t in (0, 2, -2, 4, -4)]
            for sa, sb, sd in spots:
                sc = at(sa, sb)
                sq = stand(y, sc, sd, 0.2)
                k = square_of(*sc)
                if k in others or any(abs(p[0] - k[0] * CELL) > 49.5 or abs(p[1] - k[1] * CELL) > 49.5 for p in sq) or ground.hit(sq) or y != "kit_garage" and meet(sq, way):
                    continue
                if y == "kit_garage" and ground.hit(run_in(sb - gz1)):
                    continue
                h["yard"].append((yg, sc, sd))
                ground.add(sq, "a yard of " + street)
                end = sb - gz1 + 0.3 if y == "kit_garage" else end
                break
        h["drive"] = [at(d_mid - 1.4, kerb), at(d_mid + 1.4, kerb), at(d_mid + 1.4, end), at(d_mid - 1.4, end)]
        if BREAK == "drive" and len(homes) == 1:
            h["drive"] = [at(d_mid - 1.4, 6), at(d_mid + 1.4, 6), at(d_mid + 1.4, end), at(d_mid - 1.4, end)]
        ground.add(way[:2] + [at(d_mid + 1.4, end), at(d_mid - 1.4, end)], "a drive of " + street)
        h["mid"], h["ends"], h["nose"] = d_mid, (kerb, end), (at(d_mid, kerb + 1.0), at(d_mid, kerb - 3.4))
        h["steps"] = [at(d_mid, kerb), at(d_mid, end)]
        h["doors"] = [(at(a + hand * d, b), at(a + hand * d, kerb if s["kind"] == "street" else kerb + 0.4)) for d in DOORS[m]] + [(at(a + hand * d, b + e), at(a + hand * d, kerb if s["kind"] == "street" else kerb + 0.4)) for d, e in ASIDE.get(m, [])]
        h["lawn"] = (lawn or s["lawn"], [at(0.4, kerb + (4.0 if s["kind"] == "street" else 3.0)), at(wide - 0.4, min(deep, rear + 9))])
        h["plot"] = []
        if s.get("plots") and not square:                   # (the ground is painted square to the map, so a lot that is not is laid in steps)
            to = min(deep, rear + 9)
            turned = abs(math.degrees(math.asin(math.sin(math.radians(2 * along))))) / 2
            steps = 1 if turned < 3 else 2 if turned < 6 else 3       # (a square has room for PAINT_MOST pieces, and the lawns are the first to go)
            if s["plots"] in LAWN:
                h["lawn"] = (s["plots"], h["lawn"][1])
            for t in range(steps):
                b0, b1 = kerb + (to - kerb) * t / steps, kerb + (to - kerb) * (t + 1) / steps
                p, q, e, f = at(0.4, (b0 + b1) / 2), at(wide - 0.4, (b0 + b1) / 2), at(wide / 2, b0), at(wide / 2, b1)
                h["plot"].append([(p[0], e[1]), (q[0], f[1])] if abs(u[0]) > abs(u[1]) else [(e[0], p[1]), (f[0], q[1])])
        for n, t in enumerate(cars):
            cb = max(kerb + 3.4 + (3.9 if s["kind"] == "street" else 0), b + 3.0) if n == 0 else b - 3.4
            if n == 0 or cb > kerb + 7:
                h["cars"].append((t, at(d_mid, cb), deg + (180 if rnd.random() < 0.6 else 0), COLOURS[rnd.randrange(len(COLOURS))]))
        homes.append(h)
    return homes, left, others


def sides_of(k):
    """The sides of a square a straight street runs along: {"w": its name}."""
    x, z, out = k[0] * CELL, k[1] * CELL, {}
    for d, (dx, dz) in {"w": (-50, 0), "e": (50, 0), "n": (0, -50), "s": (0, 50)}.items():
        for s in STREETS:
            a, b = s["run"][0], s["run"][-1]
            if s["kind"] == "street" and min(a[0], b[0]) <= x + dx <= max(a[0], b[0]) and min(a[1], b[1]) <= z + dz <= max(a[1], b[1]):
                out[d] = s["name"]
    return out


def ends():
    """Every street's and lane's ends that are on no other road: [(name, x, z, why it may)]."""
    import make_oxgate_hospital
    on = lambda p, a, b: min(a[0], b[0]) - 0.1 <= p[0] <= max(a[0], b[0]) + 0.1 and min(a[1], b[1]) - 0.1 <= p[1] <= max(a[1], b[1]) + 0.1
    at = lambda c: ((c[0] - 0.5) * CELL, (c[1] - 0.5) * CELL)
    others = [(None, at(a), at(b)) for r in make_oxgate_hospital.roads() for a, b in zip(r, r[1:])]        # the town's streets on the squares' edges,
    others += [(s["name"], s["run"][0], s["run"][-1]) for s in STREETS if s["kind"] == "street"]           # ours,
    others += [(None, a, b) for w in WAYS if not w["name"].startswith("oxgate_lane_") for a, b in zip(w["run"], w["run"][1:]) if abs(a[0] - b[0]) < 0.1 or abs(a[1] - b[1]) < 0.1]      # the map's straight roads (ways() gives one a place there)
    lanes = [(s["name"], q) for s in STREETS if s["kind"] == "lane" for q in s["run"]]
    return [(s["name"], p[0], p[1], s.get("stops" if last else "starts", "")) for s in STREETS if s["kind"] != "front" for last, p in ((0, s["run"][0]), (1, s["run"][-1]))
            if not any(n != s["name"] and on(p, a, b) for n, a, b in others) and not any(n != s["name"] and math.dist(p, q) < 0.2 for n, q in lanes)]


def squares(homes, others):
    """Every square of ours: where a home or a yard stands, where a drive goes, both sides of every straight street."""
    out = {square_of(*p) for h in homes for p in [h["at"]] + [y[1] for y in h["yard"]] + h["drive"] + (h["court"] or [])}
    for s in STREETS:
        if s["kind"] == "street":
            (ax, az), (bx, bz) = s["run"][0], s["run"][-1]
            for n in range(int(math.dist((ax, az), (bx, bz)) / CELL)):
                x, z = (ax, min(az, bz) + 50 + n * CELL) if ax == bx else (min(ax, bx) + 50 + n * CELL, az)
                out |= {square_of(x - 40, z), square_of(x + 40, z)} if ax == bx else {square_of(x, z - 40), square_of(x, z + 40)}
        out |= {square_of((r[0] + r[2]) / 2, z) for _, _, *r in s.get("aprons", []) for z in (r[1] + 1, r[3] - 1)}
    return sorted(k for k in out if k not in others)


WIDE_ROAD, LANE_HALF = 44.5, 4.2                            # in a square, where a sidewalk ends at a road of the map (5.5 m from its middle); half a lane's mouth
on_line = lambda p, a, b: min(a[0], b[0]) - 1 <= p[0] <= max(a[0], b[0]) + 1 and min(a[1], b[1]) - 1 <= p[1] <= max(a[1], b[1]) + 1


def scene(k, homes, dead, coarse=False):
    ox, oz, rnd = k[0] * CELL, k[1] * CELL, random.Random(name_of(k))
    sides, mine = sides_of(k), lambda p: square_of(*p) == k
    paint, extra, clear, models, cars, yards = [], [], [], [], [], 0

    def lay(name, pts, colour, to=None):                    # the part of a painted rectangle that is in this square
        x0, x1, z0, z1 = max(min(p[0] for p in pts) - ox, -50), min(max(p[0] for p in pts) - ox, 50), max(min(p[1] for p in pts) - oz, -50), min(max(p[1] for p in pts) - oz, 50)
        if x1 - x0 > 0.05 and z1 - z0 > 0.05:
            (paint if to is None else to).append((name, (x0, z0, x1, z1), colour))
            return (x0, z0, x1, z1)
        return None

    for d in sides:                                         # its sidewalks, up to the kerb of a street that crosses
        e = ("n", "s") if d in "we" else ("w", "e")
        lo, hi = -PAVE_OUT if e[0] in sides else -50.0, PAVE_OUT if e[1] in sides else 50.0
        for n, far in ((0, -1), (1, 1)):                    # (a road of the map across its end: only as far as that road's own edge)
            p = {"w": (ox - 50, oz + far * 50), "e": (ox + 50, oz + far * 50), "n": (ox + far * 50, oz - 50), "s": (ox + far * 50, oz + 50)}[d]
            if e[n] not in sides and any(on_line(p, a, b) for w in WAYS if w["name"][:3] in ("row", "col") for a, b in zip(w["run"], w["run"][1:])) and BREAK != "mouth":
                lo, hi = (-WIDE_ROAD, hi) if n == 0 else (lo, WIDE_ROAD)
        r = {"w": (-PAVE_OUT, lo, -PAVE_IN, hi), "e": (PAVE_IN, lo, PAVE_OUT, hi), "n": (lo, -PAVE_OUT, hi, -PAVE_IN), "s": (lo, PAVE_IN, hi, PAVE_OUT)}[d]
        v = 1 if d in "we" else 0                           # which way it runs; it stops on both sides of a lane that comes out across it
        cuts = []
        for l in STREETS if BREAK != "mouth" else ():
            for a, b in zip(l["run"], l["run"][1:]) if l["kind"] == "lane" else ():
                m = math.ceil(math.dist(a, b) / 0.5)
                for t in range(m + 1):
                    p = (a[0] + (b[0] - a[0]) * t / m - ox, a[1] + (b[1] - a[1]) * t / m - oz)
                    if r[0] - LANE_HALF < p[0] < r[2] + LANE_HALF and r[1] - LANE_HALF < p[1] < r[3] + LANE_HALF:
                        cuts.append((p[v] - LANE_HALF, p[v] + LANE_HALF))
        at_ = lo
        for c0, c1 in sorted(cuts) + [(hi, hi)]:
            if c0 - at_ > 0.5:
                q = [r[0], r[1], r[2], r[3]]
                q[v], q[v + 2] = at_, c0
                lay("Sidewalk" + d.upper(), box(q[0] + ox, q[1] + oz, q[2] + ox, q[3] + oz), PAVEMENT)
            at_ = max(at_, c1)
    for n, x, z, _ in dead:
        r = lay("TurnRound", box(x - 9, z - 9, x + 9, z + 9), ASPHALT)
        if r:
            clear.append([round(v + d, 1) for v, d in zip(r, (-2, -2, 2, 2))])
    for s in STREETS:
        for name, kind, *a in s.get("aprons", []):
            r = lay("Apron" + name, box(*a), {"drive": ASPHALT, "walk": WALK, "lawn": LAWN["kept"]}[kind], extra if kind == "lawn" else None)
            if r and kind != "lawn":
                clear.append([round(v + d, 1) for v, d in zip(r, (-1, -1, 1, 1))])
    half = 2.3 if coarse else 1.5                           # a drive that is not square to the map is laid in tiles; larger ones where a square has too many

    def tiles(h):
        (x0, z0), (x1, z1) = h["steps"]
        far, step = math.dist(h["steps"][0], h["steps"][1]), half * 1.94
        return [(x0 + (x1 - x0) * t / far, z0 + (z1 - z0) * t / far) for t in [half * 0.8 + step * i for i in range(max(1, int((far - half * 1.2) / step) + 1))]]
    def strips(h):                                          # the same drive in long pieces, where it is so nearly square to the map that none steps aside by more than 0.7 m
        (x0, z0), (x1, z1) = h["steps"]
        aside, down = sorted((abs(x1 - x0), abs(z1 - z0)))
        m = math.ceil(aside / 0.7)
        if not h.get("plot") or aside > 0.18 * down:
            return [box(x - half, z - half, x + half, z + half) for x, z in tiles(h)]
        out, w = [], (1.5, 0.0) if abs(z1 - z0) > abs(x1 - x0) else (0.0, 1.5)
        for t in range(max(1, m)):
            a, b = [(x0 + (x1 - x0) * v / max(1, m), z0 + (z1 - z0) * v / max(1, m)) for v in (t, t + 1)]
            c = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
            out.append(box(c[0] - w[0], min(a[1], b[1]), c[0] + w[0], max(a[1], b[1])) if w[0] else box(min(a[0], b[0]), c[1] - w[1], max(a[0], b[0]), c[1] + w[1]))
        return out
    ways = []
    for n, h in enumerate(homes):
        if max(abs(h["at"][0] - ox), abs(h["at"][1] - oz)) > 130:
            continue
        s = next(s for s in STREETS if s["name"] == h["street"])
        colour = GRAVEL if s["drive"] == "gravel" and h["model"] != "kit_ranch_house" else ASPHALT
        for r in [h["drive"]] if h["square"] else strips(h):
            r = lay("Drive%d" % n, r, colour)
            if r:
                clear.append([round(v + d, 1) for v, d in zip(r, (-1, -1, 1, 1))])
        if h["court"]:
            m = [sum(p[i] for p in h["court"]) / 4 for i in (0, 1)]
            r = lay("Yard%d" % n, h["court"] if h["square"] else box(m[0] - 5.5, m[1] - 5.5, m[0] + 5.5, m[1] + 5.5), colour)
            if r:
                clear.append([round(v + d, 1) for v, d in zip(r, (-1, -1, 1, 1))])
        for d, (p, q) in enumerate(h["doors"]):
            if h["square"]:
                lay("Walk%d%s" % (n, "abcde"[d]), box(min(p[0], q[0]) - 0.6 * (abs(p[0] - q[0]) < 1), min(p[1], q[1]) - 0.6 * (abs(p[1] - q[1]) < 1), max(p[0], q[0]) + 0.6 * (abs(p[0] - q[0]) < 1), max(p[1], q[1]) + 0.6 * (abs(p[1] - q[1]) < 1)), WALK)
        if h["square"]:
            lay("Lawn%d" % n, h["lawn"][1], LAWN[h["lawn"][0]], extra)
        for t, q in enumerate(h["plot"]):
            lay("Lawn%d%s" % (n, "abc"[t]), q, LAWN[h["lawn"][0]], extra)
        if mine(h["at"]):
            models.append(("Home%d" % n, h["glb"], h["at"], h["deg"], h))
            ways.append(["Drive%d" % n] + [round(v - o, 1) for p in h["nose"] for v, o in zip(p, (ox, oz))])
        for m, (g, at, deg) in enumerate(h["yard"]):
            if mine(at) and not (g.startswith("kit_backyard") and yards >= YARDS_MOST):
                yards += g.startswith("kit_backyard")
                models.append(("Home%dYard%d" % (n, m + 1), g, at, deg, None))
        cars += [c for c in h["cars"] if mine(c[1]) and len(cars) < CARS_MOST][:max(0, CARS_MOST - len(cars))]
    if len(paint) <= PAINT_MOST or coarse:                  # the lawns a full square cannot take
        for name, _, _ in extra[max(0, PAINT_MOST - len(paint)):]:
            NO_LAWN.setdefault(name_of(k), set()).add(name)
    if len(paint) > PAINT_MOST and not coarse:
        return scene(k, homes, dead, True)
    paint = extra[:0 if BREAK == "lawn" else max(0, PAINT_MOST - len(paint))] + paint         # (the lawns first, so that the rest lies over them, and as many as there is room for)
    for _, g, at, deg, _ in models:
        b = stand(P.kit_of(g), at, deg, 2.0)
        clear.append([round(min(p[0] for p in b) - ox, 1), round(min(p[1] for p in b) - oz, 1), round(max(p[0] for p in b) - ox, 1), round(max(p[1] for p in b) - oz, 1)])
    for road, half in ROADS:                                # no tree on a road, nor on the students' path
        for q in strip(road, half):
            r = [max(min(p[0] for p in q) - ox, -50), max(min(p[1] for p in q) - oz, -50), min(max(p[0] for p in q) - ox, 50), min(max(p[1] for p in q) - oz, 50)]
            if r[2] - r[0] > 0.1 and r[3] - r[1] > 0.1:
                clear.append([round(v, 1) for v in r])
    lamps, drives = [], [r for n, r, _ in paint if n.startswith(("Drive", "Walk"))]
    for d in sorted(sides):                                 # a lamp or two a side, never in a drive or before a door, no two sides alike
        for p in (rnd.choice((-1, 1)) * rnd.uniform(30, 38), rnd.uniform(-20, 20)):
            for t in range(60):
                p = round((p + 41 + (1 if t else 0)) % 82 - 41, 1)
                x, z = {"w": (-42.4, p), "e": (42.4, p), "n": (p, -42.4), "s": (p, 42.4)}[d]
                if not any(r[0] - 1.2 < x < r[2] + 1.2 and r[1] - 1.2 < z < r[3] + 1.2 for r in drives) and all(math.dist((x, z), l[:2]) > 14 for l in lamps):
                    lamps.append([x, z, {"w": -90, "e": 90, "n": 180, "s": 0}[d]])
                    break
    m, feet = (PAVE_IN + PAVE_OUT) / 2, []
    at = {"w": [(-m, -m), (-m, m)], "s": [(-m, m), (m, m)], "e": [(m, m), (m, -m)], "n": [(m, -m), (-m, -m)]}
    turn = [d for d in "wsen" if d in sides]                # where people walk: along its sidewalks and back
    if len(turn) == 2 and set(turn) in ({"w", "e"}, {"n", "s"}):
        turn = turn[:1]
    while turn and len(turn) < 4 and "wsen"[("wsen".index(turn[0]) - 1) % 4] in turn:
        turn = turn[-1:] + turn[:-1]
    feet = [p for d in turn for p in at[d]]
    feet = [p for n, p in enumerate(feet) if n == 0 or p != feet[n - 1]]
    here = [h["street"] for h in homes if mine(h["at"])] or list(sides.values()) or [h["street"] for h in homes if any(mine(p) for p in h["drive"] + (h["court"] or []))] or [min(homes, key=lambda h: math.dist(h["at"], (ox, oz)))["street"]]
    st = next(s for s in STREETS if s["name"] == max(sorted(set(here)), key=here.count))
    count, kind, gap = st["trees"]
    more = {"roads": False, "pavement_ring": False, "land_ground": True, "paint_reach": 50,
            "scatter": [{"kind": "tree", "models": TREE[kind], "leaves": ["#5a8a4c", "#66944f", "#4f7e45"], "count": count, "area": [-48, -48, 48, 48], "gap": gap, "seed": abs(k[0]) * 100 + k[1], "height": [6, 11], "clear": clear}]}
    if lamps:
        more["lamps"] = lamps
    if feet:
        more["paths"] = {"pavement": [[p[0], 0, p[1]] for p in feet + feet[-2:0:-1]]}
    title = {"row_5_1": "Main Street East", "col_-3_2": "The mile road", "row_4_1": "The north mile road", "row_6_1": "Bottom Road", "col_-2_2": "The last mile road"}.get(st["name"], st["name"])
    out = ['[gd_scene format=3]', ''] + ['[ext_resource type="Script" path="res://core/blocks/%s.gd" id="%s"]' % (s, s) for s in ("block", "paint", "spawn")]
    out += ['[ext_resource type="PackedScene" path="res://mods/base/models/%s.glb" id="%s"]' % (g, g) for g in sorted({q[1] for q in models})]
    out += ['', '[node name="%s" type="Node3D"]' % name_of(k), 'script = ExtResource("block")', 'title = "%s, Oxgate"' % title, 'ground_color = %s' % GRASS, 'more = ' + json.dumps(more, separators=(",", ":")),
            'metadata/_about = "Written by tools/make_oxgate_streets.py from tools/oxgate_streets/: do not edit by hand."', 'metadata/ways_out = ' + json.dumps(ways, separators=(",", ":")), '', '[node name="Paint" type="Node3D" parent="."]', '']
    num = lambda v: "%g" % (round(v, 2) + 0.0)
    put = lambda x, y, z, deg: 'transform = Transform3D(%g, 0, %g, 0, 1, 0, %g, 0, %g, %s, %s, %s)' % (*(round(v, 5) + 0.0 for v in (math.cos(math.radians(deg)), math.sin(math.radians(deg)), -math.sin(math.radians(deg)), math.cos(math.radians(deg)))), num(x), num(y), num(z))
    for n, (name, r, colour) in enumerate(paint):
        out += ['[node name="%s_%d" type="Node3D" parent="Paint"]' % (name, n), put((r[0] + r[2]) / 2, 0, (r[1] + r[3]) / 2, 0), 'script = ExtResource("paint")', 'size = Vector2(%s, %s)' % (num(r[2] - r[0]), num(r[3] - r[1])), 'color = %s' % colour, '']
    out += ['[node name="Buildings" type="Node3D" parent="."]', '']
    for label, g, (x, z), deg, h in models:
        out += ['[node name="%s" parent="Buildings" instance=ExtResource("%s")]' % (label, g), put(x - ox, 0, z - oz, deg)]
        if h:
            out += ['metadata/pad = "%s"' % label.lower(), 'metadata/height = %s' % num(size(h["model"])[4]), 'metadata/walk_in = true', 'metadata/doors = %s' % json.dumps([[d, round(size(h["model"])[3] + 0.8, 2)] for d in DOORS[h["model"]]]), 'metadata/_who = "%s"' % h["who"], '']
        else:
            out += ['metadata/pad = false' if g.startswith("kit_backyard") else 'metadata/pad = "%s"' % label.lower(), '']
    if cars:
        out += ['[node name="Vehicles" type="Node3D" parent="."]', '']
    for n, (t, (x, z), deg, colour) in enumerate(cars):
        out += ['[node name="Car%d" type="Node3D" parent="Vehicles"]' % (n + 1), put(x - ox, 0.3, z - oz, deg), 'script = ExtResource("spawn")', 'thing = "%s"' % t, 'use_color = true', 'color = Color(%s, 1)' % colour, '']
    return "\n".join(out), {"models": models, "paint": paint, "cars": cars, "lamps": lamps, "homes": sum(1 for q in models if q[4])}


WAYS = [w for w in region()["ways"] if any(-6600 < p[0] < -3100 and 5800 < p[1] < 9900 for p in w["run"])] if STREETS else []
ROADS = [([p[:2] for p in w["run"]], 6.5) for w in WAYS] + [(s["run"], 11.0 if s["kind"] == "street" else 6.0) for s in STREETS if s["kind"] != "front"] + ([(q, 4.0) for q in plan()["paths"]] if STREETS else [])


def cells():
    """The map's cells for the squares written (tools/make_region.py)."""
    names = {os.path.basename(f)[:-5] for f in glob.glob(os.path.join(OUT, PRE + "*.tscn"))}
    return [{"at": [-int(n[len(PRE):].split("_")[0]), int(n.split("_")[-1])], "block": "base:" + n} for n in sorted(names)]


def roads():
    """The straight streets, in the map's corners."""
    return [[[round(p[0] / CELL + 0.5), round(p[1] / CELL + 0.5)] for p in (s["run"][0], s["run"][-1])] for s in STREETS if s["kind"] == "street"] if cells() else []


def ways(theirs, planned=False):
    """The lanes; each road of the map a lane or a street comes out on is given a place there."""
    if not cells() and not planned:
        return []
    for s in STREETS:
        for p in (s["run"][0], s["run"][-1]) if s["kind"] != "front" else ():
            for w in theirs:
                for n, (a, b) in enumerate(zip(w["run"], w["run"][1:])):
                    if w["name"][:3] in ("row", "col") and all(math.dist(p, q[:2]) > 0.5 for q in w["run"]) and min(a[0], b[0]) - 0.1 <= p[0] <= max(a[0], b[0]) + 0.1 and min(a[1], b[1]) - 0.1 <= p[1] <= max(a[1], b[1]) + 0.1:
                        w["run"].insert(n + 1, list(p))
                        break
    return [{"name": "oxgate_lane_" + s["name"].lower().replace(" ", "_"), "kind": "country", "run": [list(p) for p in s["run"]], "lanes": 2, "speed": 10, "rank": 1} for s in STREETS if s["kind"] == "lane"]


SECTIONS = os.path.join(HERE, "map_sections.json")


def carried(keys, others):
    """The squares a lane runs through, ours and other people's: they go on the carry_ways list in tools/map_sections.json."""
    out = set()
    for s in STREETS:
        for q in strip(s["run"], 4.0) if s["kind"] == "lane" else ():
            for k in {square_of(*p) for p in q} | {square_of((q[0][0] + q[2][0]) / 2, (q[0][1] + q[2][1]) / 2)}:
                if k in others or k in keys:
                    out.add(others.get(k) or "base:" + name_of(k))
    return sorted(out)


def carry(names):
    """Puts them on the list: ours are written afresh each time, other people's squares are added and kept."""
    text = open(SECTIONS, encoding="utf-8").read()
    i = text.index('"carry_ways": [') + len('"carry_ways": [')
    j = text.index("]", i)
    gap = ",\n" + " " * 17
    rows = [r for r in text[i:j].split(gap) if not r.startswith('"base:' + PRE)]       # (the other tools' lines stay as they are)
    more = [n for n in names if '"%s"' % n not in ",".join(rows)]
    new = text[:i] + gap.join(rows + [", ".join('"%s"' % n for n in q) for q in [[n for n in more if not n.startswith("base:" + PRE)]] if q]
                              + [", ".join('"%s"' % n for n in q) for q in [[n for n in more if n.startswith("base:" + PRE)][a:a + 6] for a in range(0, len(more), 6)] if q]) + text[j:]
    # Other districts can append rows after ours. Preserve their order when the
    # same blocks still carry lanes, including the count of each entry.
    if new != text and sorted(json.loads(new)["carry_ways"]) != sorted(json.loads(text)["carry_ways"]):
        open(SECTIONS, "w", encoding="utf-8", newline="\n").write(new)


def held(homes, left, others):
    """Leaves out the homes that stand, park or have a yard on a square held for another piece (HELD); the squares become others'.
    (The squares are still drawn from every home, so that each keeps its number and nothing else in them changes.)"""
    gone = [h for h in homes if any(square_of(*p) in HELD for p in [h["at"]] + [y[1] for y in h["yard"]] + h["drive"] + (h["court"] or []))]
    if gone:
        left["on a square held for another piece"] = len(gone)
    others.update({k: next((c["block"] for c in region()["cells"] if tuple(c["at"]) == k), why) for k, why in HELD.items()})
    return [h for h in homes if not any(h is g for g in gone)]


def check():
    everyone, left, others = build()
    homes = held(everyone, left, others)
    dead = ends()
    keys = squares(homes, others)
    made = {k: scene(k, everyone, dead) for k in keys}
    bad = list(TWICE) + ["%s stops in the air at (%d, %d)" % d[:3] for d in dead if not d[3]]
    lit = {g for g, m in json.load(open(os.path.join(HERE, "..", "mods", "base", "painted.json"), encoding="utf-8"))["models"].items() if m.get("lit", {}).get("windows")}
    if BREAK == "dark":
        lit.discard(homes[0]["glb"] + "_far")
    used = {q[1] for _, c in made.values() for q in c["models"]}
    for g in sorted(used):
        bad += ["%s has no far copy" % g] if not P.has(g + "_far") else []
        bad += [] if g.startswith(NO_WINDOWS) else ["%s has no lit windows in painted.json (python tools/make_painted_json.py --add)" % q for q in (g, g + "_far") if q not in lit]
    solid, stakes = Ground(), posts() + ([homes[0]["nose"][1]] if BREAK == "post" else [])
    things = [("the %s at (%d, %d) on %s" % (h["model"], *h["at"], h["street"]), stand(h["model"], h["at"], h["deg"]), h) for h in homes] + [("the %s at (%d, %d)" % (y[0], *y[1]), stand(P.kit_of(y[0]), y[1], y[2]), None) for h in homes for y in h["yard"]]
    road = Ground()
    for w in WAYS:
        for q in strip([p[:2] for p in w["run"]], 6.0):
            road.add(q, w["name"])
    for s in STREETS:
        if s["kind"] != "front":
            for q in strip(s["run"], 11.0 if s["kind"] == "street" else 5.0):
                road.add(q, s["name"])
    data = plan()
    for q in data["paths"]:
        for r in strip(q, 2.0):
            road.add(r, "the students' path")
    for what, q, h in things:
        o, r = solid.hit(q), road.hit(q)
        bad += ["%s and %s stand in one place" % (what, o)] if o else []
        bad += ["%s stands on %s" % (what, r)] if r else []
        solid.add(q, what)
    for h in homes:
        what = "the %s at (%d, %d) on %s" % (h["model"], *h["at"], h["street"])
        s = next(s for s in STREETS if s["name"] == h["street"])
        line = strip(s["run"] if s["kind"] != "front" else next(w["run"] for w in WAYS if w["name"] == s["name"]), 7.4 if s["kind"] == "street" else 3.6)
        if not any(meet(h["drive"], q, 0.0) for q in line):
            bad.append("%s: its drive does not reach the street" % what)
        bad += ["%s: a marker post stands in its drive at (%.1f, %.1f)" % (what, *p) for p in stakes if math.dist(p, h["at"]) < 60 and meet(strip(h["nose"], 1.6)[0], box(p[0] - 0.1, p[1] - 0.1, p[0] + 0.1, p[1] + 0.1), 0.0)]
        o = solid.hit(h["drive"], 0.35)
        bad += ["%s: %s stands on its drive" % (what, o)] if o else []
        o = h["court"] and solid.hit(h["court"], 0.2)
        bad += ["%s: %s stands in its yard" % (what, o)] if o else []
        for p, q in h["doors"]:
            n = math.dist(p, q) or 1
            far = (q[0] + (q[0] - p[0]) / n * 1.5, q[1] + (q[1] - p[1]) / n * 1.5)
            bad += ["%s: a marker post stands in its front walk at (%.1f, %.1f)" % (what, *o) for o in stakes + ([far] if BREAK == "walk" and h is homes[0] else []) if math.dist(o, h["at"]) < 60 and meet(strip([p, far], 0.6)[0], box(o[0] - 0.1, o[1] - 0.1, o[0] + 0.1, o[1] + 0.1), 0.0)]
        for p, q in h["doors"]:                             # from its door to the street, half a metre each side
            o = solid.hit([(p[0] - 0.5, p[1] - 0.5), (p[0] + 0.5, p[1] - 0.5), (q[0] + 0.5, q[1] + 0.5), (q[0] - 0.5, q[1] + 0.5)] if abs(p[0] - q[0]) < abs(p[1] - q[1]) and p[1] < q[1] else strip([p, q], 0.5)[0], 0.6, but=(what,))
            bad += ["%s: %s stands before its door" % (what, o)] if o else []
        bad += ["%s and its twin at (%d, %d)" % (what, *o["at"]) for o in homes if o is not h and (o["glb"] == h["glb"] and math.dist(o["at"], h["at"]) < 24.9 or o["model"] == h["model"] and math.dist(o["at"], h["at"]) < 20.9)]
    drawn = Ground()                                        # the roads as they are drawn
    for w in WAYS:
        for q in strip([p[:2] for p in w["run"]], 5.0) if w["name"][:3] in ("row", "col") else ():
            drawn.add(q, w["name"])
    for s in STREETS:
        for q in strip(s["run"], 6.8 if s["kind"] == "street" else 3.4) if s["kind"] != "front" else ():
            drawn.add(q, s["name"])
    for k, (_, c) in made.items():
        for n, p, _ in c["paint"]:
            o = n.startswith("Sidewalk") and drawn.hit(box(p[0] + k[0] * CELL, p[1] + k[1] * CELL, p[2] + k[0] * CELL, p[3] + k[1] * CELL), -0.05)
            bad += ["%s: a sidewalk lies on %s" % (name_of(k), o)] if o else []
    bad += ["%s: its end (%.0f, %.0f) is not on a corner of the map, which lays a street from corner to corner: write its run to one, or make it a lane" % (s["name"], *p)
            for s in STREETS if s["kind"] == "street" for p in (s["run"][0], s["run"][-1]) if any(abs((v - 50) % 100) > 0.1 for v in p)]
    for k, (t, c) in made.items():
        if len(c["paint"]) > PAINT_MOST or len(c["cars"]) > CARS_MOST:
            bad.append("%s: %d painted, %d cars" % (name_of(k), len(c["paint"]), len(c["cars"])))
    laid = {n.rstrip("abc") for _, c in made.values() for n, _, _ in c["paint"] if n.startswith("Lawn")}
    grass = {s["name"] for s in STREETS if s.get("plots")}
    bad += ["the %s at (%d, %d) on %s has no lawn: its square has no room for one" % (h["model"], *h["at"], h["street"]) for n, h in enumerate(everyone) if h in homes and h["street"] in grass and "Lawn%d" % n not in laid]
    print("lawns: %d pieces left out for want of room, in %d squares" % (sum(len(v) for v in NO_LAWN.values()), len(NO_LAWN)))
    bad += ["a square is built twice: %s" % (k,) for k in keys if k in others]
    if BREAK == "wet":
        keys = keys[:-1]                                    # a square left out
    want = {square_of(*p) for h in homes for p in h["drive"] + [h["at"]]}
    bad += ["nothing is written for %s, where a drive goes" % (k,) for k in want if k not in keys and k not in others]
    tris = surf = size_ = 0
    for t, c in made.values():
        a, b = P.cost(q[1] for q in c["models"])
        tris, surf, size_ = tris + a, surf + b, size_ + len(t.encode())
    for s in STREETS:
        mine = [h for h in homes if h["street"] == s["name"]]
        print("  %-20s %-6s %3d houses, %3d homes: %s" % (s["name"], s["kind"], len(mine), sum(HOMES.get(h["model"], 1) for h in mine), ", ".join("%d %s" % (sum(h["model"] == m for h in mine), m.replace("kit_", "")) for m in sorted({h["model"] for h in mine}))))
    print("lots left as grass: %s" % left)
    print("in all %d squares, %d houses, %d homes, %d cars parked, %d lamps; %d models, %d triangles in %d surfaces near; %.1f KB a square on disk" % (len(made), len(homes), sum(HOMES.get(h["model"], 1) for h in homes), sum(len(c["cars"]) for _, c in made.values()),
          sum(len(c["lamps"]) for _, c in made.values()), sum(len(c["models"]) for _, c in made.values()), tris, surf, size_ / 1024 / max(1, len(made))))
    lanes = carried(keys, others)
    if not bad and not BREAK:
        carry(lanes)
    listed = json.load(open(SECTIONS, encoding="utf-8"))["carry_ways"]
    if BREAK == "carry" and lanes:
        # The last entry can belong to a different district.
        listed = [name for name in listed if name != lanes[-1]]
    bad += ["%s carries a lane and is not on carry_ways in tools/map_sections.json" % n for n in lanes if n not in listed and not bad]
    if not bad and not BREAK:
        for k, (t, _) in made.items():
            open(os.path.join(OUT, name_of(k) + ".tscn"), "w", encoding="utf-8", newline="\n").write(t)
        old = {c["block"][5:] for c in cells()} - {name_of(k) for k in keys}
        if old:
            bad.append("squares of streets no file has any more, take them out: %s" % ", ".join(sorted(old)))
    print("OXGATE_STREETS: %s (%d streets, %d squares)%s" % ("FAIL" if bad else "PASS", len(STREETS), len(keys), "".join("\n  " + b for b in bad[:14])))
    return not bad


if __name__ == "__main__":
    if "--lots" in sys.argv:
        keep_lots()
        raise SystemExit(0)
    raise SystemExit(0 if check() else 1)
