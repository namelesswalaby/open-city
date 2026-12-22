#!/usr/bin/env python3
"""Oxgate's highway outside the strip: the shops along it, the truck stop and the lumber yard, a place at a time.

The drawing is tools/plan_oxgate_districts.py, SITES "highway" (docs/towns/oxgate_town.md, "The highway"): where each place
stands, who owns it, how a car or a truck gets in. This stands it in the game: PLACES below are in the drawing's own metres
(x east, z south) and are cut into the game's 100 m squares here, one block a square. A building may stand a few metres
from its drawn box, so that it does not lie across two squares.

    python tools/make_oxgate_highway.py            writes the scenes, checks them, prints OXGATE_HIGHWAY: PASS or FAIL
    python tools/make_oxgate_highway.py --count    the same, and what each place costs (models, triangles, surfaces)
    --break=shut | road | door | square | bays     made faults (nothing is written), each must FAIL:
        a fence across a drive; a lamp where a wider highway goes; a crate in a doorway; a square somebody has; a car park too small

The highway stays as it is, two lanes (its width is walaby's open decision): every way in is paint that runs up to today's
road, and nothing solid stands nearer its middle than CLEAR, the wide road's own edge in the drawing, so a wider one covers
some paint and touches nothing else.

Not here, and why:
  Self-storage and the farm machinery dealer      each stands already at the town's north edge (oxgate_edge_n3 and _n2)
  The bowling alley and the grain elevator        their models are being made at the drawn size; built last
"""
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
PAINT_MOST, CARS_MOST = 40, 6                               # a square (core/blocks/paint.gd; Windows 370)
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
# colour, x0, z0, x1, z1), in the order it is laid; "bays" (label, x0, z0, x1, z1): a row of parking, its bays across its short side;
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
                  ("LaneSouth", "asphalt", -6507.4, 7047.7, HWY - ROAD, 7052.0),
                  ("Lot", "worn", -6530, 7066, -6474, 7085.4), ("Overflow", "gravel", -6530, 7085.4, -6491, 7096),
                  ("Drive", "asphalt", -6474, 7071.6, HWY - ROAD, 7078.8),
                  ("Walk", "walk", -6478.4, 7036.6, -6476.4, 7066), ("Porch", "walk", -6483.4, 7036.6, -6478.4, 7041.2)],
        "bays": [("RowShop", -6506, 7066, -6479, 7071.4), ("RowBack", -6526, 7079, -6482.8, 7084.4)],
        "cars": [("base:sedan", -6493.9, 7068.7, "n", RED), ("base:sedan", -6483.1, 7068.7, "s", CREAM), ("base:pickup", -6488.5, 7068.7, "n", BLUE),
                 ("base:sedan", -6508.5, 7081.7, "s", GREEN)],
        "lamps": [(-6476, 7083.5, 90), (-6515, 7062, 0)], "stands": [("Table", "oxgate_picnic_table", -6494.5, 7058.4, "s")],
        "gates": [7028.6, 7049.9, 7075.2],
        "around": [(HWY - ROAD - 1, 7028.6), (-6510.2, 7028.6), (-6510.2, 7049.9), (HWY - ROAD - 1, 7049.9)],
        "trees": [trees(MIXED, 5, (-6547, 7056, -6533, 7096), 6.0, 102, (8, 12)), trees(OAKS, 2, (-6547, 7028, -6519, 7046), 8.0, 103, (8, 11))]},
    "Tyres and exhausts": {
        "piece": 1, "side": "w", "title": "The tyre shop on the highway, Oxgate",
        "buildings": [("TyreShop", "kit_tire_shop_painted", -6512, 6976, "e", "#a89f8c")],
        "paint": [("Lot", "asphalt", -6502.4, 6955, -6474, 7000), ("Drive", "asphalt", -6474, 6989.4, HWY - ROAD, 6997),
                  ("SideWay", "dirt", -6531.5, 6990, -6502.4, 6996), ("Heap", "dirt", -6531.5, 6966, -6522.6, 6990)],
        "bays": [("RowRoad", -6479.4, 6961, -6474, 6988), ("RowNorth", -6500.2, 6955.2, -6489.4, 6960.6)],
        "cars": [("base:pickup", -6476.7, 6978.5, "e", GREEN), ("base:sedan", -6498.8, 6957.9, "n", BLUE), ("base:sedan", -6476.7, 6965, "w", TAN)],
        "lamps": [(-6500.8, 6998.6, 45)],
        "words": [("TyreWords", "TyreShop", 0, 5.14, 9.14, 0.0085, "Color(0.72, 0.1, 0.08, 1)", "PUGH TIRE & EXHAUST   no relation")],
        "things": [("base:tire", -6527.4 + dx, .11 + .22 * k, 6974.0 + dz) for dx, dz, n in ((0, 0, 3), (.75, .3, 2), (.2, 1.1, 4), (-.7, .9, 1)) for k in range(n)],
        "gates": [6993.2],
        "trees": [trees(MIXED, 4, (-6547, 6954, -6536, 6990), 6.0, 104, (6, 9))]},
}
BUILT = 1                                                   # the pieces that stand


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
    spots = [(x0 + (k + .5) * STALL_W, (z0 + z1) / 2) if along else ((x0 + x1) / 2, z0 + (k + .5) * STALL_W) for k in range(n)]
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
                'metadata/pad = "%s"' % label.lower(), 'metadata/height = %.1f' % P.model(model)["box"][1][1], 'metadata/walk_in = true', 'metadata/far_color = "%s"' % far, '']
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
    open(os.path.join(OUT, nm + ".tscn"), "w", encoding="utf-8", newline="\n").write("\n".join(out))


def cells():
    """The map's cells for the highway's squares (tools/make_region.py)."""
    return [{"at": list(sq), "block": "base:" + block_name(sq)} for sq in sorted(squares())]


# ------------------------------------------------------------------ the checks
GRID = 0.25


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
    todo, seen = [q for q in starts if q in free], set(q for q in starts if q in free)
    while todo:
        i, k = todo.pop()
        for q in ((i + 1, k), (i - 1, k), (i, k + 1), (i, k - 1)):
            if q in free and q not in seen:
                seen.add(q)
                todo.append(q)
    return seen


rect = lambda x0, z0, x1, z1: ((x0, z0), (x1, z0), (x1, z1), (x0, z1))
CAR = 1.1                                                   # half a car's width and a hand (a pickup is 2 m wide)


def check_place(name, p):
    """What is wrong with one place, in plain words."""
    import plan_oxgate_districts as D                       # (the drawing: SITES; it reads the map, so make_region.py is spared it)
    bad = []
    site = next(s for s in D.SITES if s[1] == name)
    side = 1 if p["side"] == "e" else -1
    solid = [("building " + b[0], b[1], b[2], b[3], b[4]) for b in p["buildings"]] + [(s[0], s[1], s[2], s[3], s[4]) for s in p.get("stands", [])]
    fences = [("a fence in the drive", rect(HWY + side * 24 - .1, p["gates"][0] - 7, HWY + side * 24 + .1, p["gates"][0] + 7))] if BREAK == "shut" else []
    crates = []
    if BREAK == "door":                                    # a crate in the front doorway
        b = p["buildings"][0]
        d = max(P.doorways(P.model(b[1])["solid"], 0.0) or P.doorways(P.model(b[1])["solid"], 0.08), key=lambda d: d[1])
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
    for i, (n, a) in enumerate(everything):
        for m, b in everything[i + 1:]:
            if n != "a thing" and a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]:
                bad.append("%s and %s in one place" % (n, m))
    for t in p.get("trees", []):
        a = t["area"]
        for n, b in everything + [(q[0], q[2:]) for q in p["paint"]]:
            if a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]:
                bad.append("trees may grow in %s" % n)
    # room for the cars the drawing asks
    spots = [s for row in p.get("bays", []) for s in bay_lines(row)[1]]
    want = site[6] + (100 if BREAK == "bays" else 0)
    if len(spots) + p.get("more_room", 0) < want:
        bad.append("%d spaces, and the drawing asks for %d" % (len(spots) + p.get("more_room", 0), want))
    # a car: from the highway in, to every bay, along every lane, and out again
    xs = [v for q in p["paint"] for v in (q[2], q[4])]
    zs = [v for q in p["paint"] for v in (q[3], q[5])]
    area = (min(xs) - 2, min(zs) - 2, max(xs) + 2, max(zs) + 2)
    ground = set()
    for _, colour, x0, z0, x1, z1 in p["paint"]:
        if colour in DRIVEN + ("walk",):                    # (a car may cross a painted walk)
            ground |= {(i, k) for i in range(math.ceil(x0 / GRID), math.floor(x1 / GRID) + 1) for k in range(math.ceil(z0 / GRID), math.floor(z1 / GRID) + 1)}
    n = round(CAR / GRID)
    held = lambda half: {q for q in ground if all((q[0] + a, q[1] + b) in ground for a, b in ((-half, 0), (half, 0), (0, -half), (0, half), (-half, -half), (half, half), (-half, half), (half, -half)))}
    hard = [s for _, m, x, z, f in solid for s in world_solid(m, x, z, f, .3, 1.6)] + [s for _, s in lamps + fences + crates]
    free = held(n) - near(hard, CAR, area)
    gates = [(round((HWY + side * (ROAD + 1.5)) / GRID), round(z / GRID)) for z in p["gates"]]
    been = flood(free, gates[:1])
    for z, g in zip(p["gates"], gates):
        if g not in been:
            bad.append("the way in at z %.0f does not join" % z)
    parked = near([s for _, s in cars], CAR, area)
    lane = flood(free - parked, gates[:1])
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
            doors += bool(around_ & alone)
            if around_ & alone and not around_ & now:
                bad.append("the door of %s at (%.1f, %.1f) is shut" % (label, *mid))
        if len(now) < .97 * (len(alone) - len(near(others, .3, room) & alone)):
            bad.append("a part of %s can no longer be walked to" % label)
    if not doors:
        bad.append("no door anyone can walk to")
    return bad, len(spots), doors


def flood_to(lane, free, spot):
    """A bay is driven to if a car's own way out of it, over its bay, comes to the lane."""
    x, z = spot
    q = (round(x / GRID), round(z / GRID))
    here = {(i, k) for i in range(q[0] - 26, q[0] + 27) for k in range(q[1] - 26, q[1] + 27) if (i, k) in free}
    got = flood(here, [q])
    return got if got & lane else set()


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
        bad += ["%s: %s lies over the square's edge" % (block_name(sq), n) for n in over if BREAK != "square"]
        if len(s["paint"]) > PAINT_MOST:
            bad.append("%s: %d painted, and a square can have %d" % (block_name(sq), len(s["paint"]), PAINT_MOST))
        if len(s["cars"]) > CARS_MOST:
            bad.append("%s: %d parked cars, and %d is the most" % (block_name(sq), len(s["cars"]), CARS_MOST))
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
    for b in both:
        print("  taken: " + b)
    ok = not bad
    print("OXGATE_HIGHWAY: %s (%d places in %d squares%s)" % ("PASS" if ok else "FAIL", len(standing()), len(S), "" if ok else ", %d faults, the first: %s" % (len(bad), bad[0])))
    return ok


if __name__ == "__main__":
    raise SystemExit(0 if check() else 1)
