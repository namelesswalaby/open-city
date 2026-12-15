"""Oxgate's ragged edge: the squares just outside the built ones, where the town thins out.

walaby, 2026-12-15, of Oxgate from above beside Battle Creek and Terre Haute: "this thing is still kinda looking like
it was built by a robot on a grid" (NOW.md item 553, point 1: its outline was a ruler's rectangle, fields against the
kerb). The design is Gemini's, staging/gemini/oxgate_edge.md and its drawing: every side different, no two neighbours
the same depth, buildings turned off the grid on gravel and grass. walaby: "Yes, north side".

One side at a time. The north side (row 75, north of Rail Street), west to east:
  n1 (-66, 75)  a fencerow's trees slanting across pasture, unbuilt (the drawing's ditch is not dug: paint is not a ditch)
  n2 (-65, 75)  the farm implement dealer, turned 12 degrees, on gravel off the highway
  n3 (-64, 75)  the self-storage yard, turned 5 degrees
  n4 (-63, 75)  a farmhouse that never sold, its shed and its orchard
  (-62, 75) and (-61, 75) are left as they are: pasture, the edge drawn back in
  n5 (-60, 75), n6 (-60, 76)  a woodlot crowding the hospital quarter's north-east corner
The drawing stands the storage yard along a second railroad; the map has none there yet, so only its angle is kept.

A block here has no streets of its own ("roads": false): Rail Street and the highway are its neighbours'. Paint lies
square to the block (core/blocks/paint.gd), so a turned building stands on a square gravel yard a little larger
than it. Every model is levelled on its own pad.

    python tools/make_oxgate_edge.py            writes the scenes, checks them, prints OXGATE_EDGE: PASS or FAIL
"""
import json
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "mods", "base", "blocks")
CELL = 100.0
INSIDE = 48.5               # nothing stands farther from a square's middle than this, where its neighbour is open land
KERB = 43.0                 # ...than this on a side a street runs along (the kerb: core/blocks/block.gd)
WAY_CLEAR = 30.0            # ...than this on a side the highway runs along (20 m from its middle line)
PASTURE, WOODS_FLOOR = "Color(0.36, 0.42, 0.27, 1)", "Color(0.29, 0.36, 0.23, 1)"
GRAVEL = "Color(0.62, 0.59, 0.53, 1)"
OAKS = {"models": ["models/tree_oak.glb"], "leaves": ["#5a8a4c", "#66944f", "#4f7e45"]}
MIXED = {"models": ["models/tree_oak.glb", "models/tree_oak.glb", "models/tree_poplar.glb"], "leaves": ["#5a8a4c", "#66944f", "#4f7e45"]}
POPLARS = {"models": ["models/tree_poplar.glb", "models/tree_poplar.glb", "models/tree_oak.glb"], "leaves": ["#5a8a4c", "#66944f", "#6d9a52"]}
# A model: its file, across (x), deep (z), high, as its record in art/data/ gives them.
MODELS = {"dealer": ("oxgate_implement_dealer", 33.4, 25.4, 8.4), "storage": ("oxgate_self_storage", 73.1, 62.3, 4.4),
          "farmhouse": ("kit_farmhouse", 10.9, 14.6, 11.2), "shed": ("kit_shed", 3.6, 4.7, 3.7)}


def trees(kind, count, area, gap, seed, height, clear=()):
    return dict(kind, kind="tree", count=count, area=list(area), gap=gap, seed=seed, height=list(height), clear=[list(c) for c in clear])


# A square: where it is, its title, its ground, the highway's side if it runs along one ("e" or "w"), the sides a
# street runs along ("street": "s" is Rail Street or a strip pad's own street; the map says which), its models
# [(name, model, x, z, degrees turned)], its paint [(name, x, z, across, deep, colour)] and its trees.
EDGE = {
    "n1": {"at": (-66, 75), "title": "The ditch north of Rail Street, Oxgate", "ground": PASTURE, "models": [],
           "paint": [],
           # a fencerow's trees, slanting across the square: five patches stepping up from the south-west
           "trees": [trees(POPLARS, 5, (-48 + 19 * k, 22 - 13 * k, -26 + 19 * k, 36 - 13 * k), 4.0, 10 + k, (8, 13)) for k in range(5)]},
    "n2": {"at": (-65, 75), "title": "The implement dealer, Oxgate's north edge", "ground": PASTURE, "way": "e", "street": "s",
           "models": [("Dealer", "dealer", -4.0, 2.0, -12.0)],
           "paint": [("Yard", 9.0, 2.0, 66.0, 52.0, GRAVEL), ("Drive", 22.0, 39.0, 8.0, 22.0, GRAVEL)],
           "trees": [trees(MIXED, 4, (-46, -40, -30, 40), 8.0, 2, (7, 10))]},
    "n3": {"at": (-64, 75), "title": "Self storage, Oxgate's north edge", "ground": PASTURE, "way": "w", "street": "s",
           "models": [("Storage", "storage", 9.0, -3.0, -4.0)],       # (its gate faces south: about (20, 29) here)
           "paint": [("Yard", 9.0, -3.0, 80.0, 70.0, GRAVEL), ("Drive", 20.0, 41.0, 8.0, 18.0, GRAVEL)],
           "trees": []},
    "n4": {"at": (-63, 75), "title": "A farmhouse that never sold, Oxgate's north edge", "ground": PASTURE, "street": "s",
           "models": [("Farmhouse", "farmhouse", -18.0, 12.0, 0.0), ("Shed", "shed", 2.0, -6.0, 4.0)],
           "paint": [("Drive", -6.0, 30.0, 3.5, 28.0, GRAVEL)],
           "trees": [trees(OAKS, 22, (10, -40, 44, 36), 6.5, 3, (3.5, 5.0)),            # the orchard
                     trees(MIXED, 3, (-44, -12, -28, 40), 9.0, 4, (9, 12))]},            # shade by the house
    "n5": {"at": (-60, 75), "title": "The woodlot, Oxgate's north edge", "ground": WOODS_FLOOR, "models": [], "paint": [],
           "trees": [trees(MIXED, 95, (-48, -48, 48, 48), 3.6, 5, (8, 13), [(-48, -48, 34), (48, -18, 22), (-10, 48, 15)])]},
    "n6": {"at": (-60, 76), "title": "The woodlot behind the clinic, Oxgate", "ground": WOODS_FLOOR, "street": "sw", "models": [], "paint": [],
           "trees": [trees(MIXED, 80, (-36, -48, 48, 36), 3.6, 6, (8, 13), [(48, -48, 24), (10, 36, 14), (-36, 0, 12)])]},
}


def name_of(key):
    return "oxgate_edge_" + key


def box(model, x, z, deg):
    """A turned model's bounds square to the block: (x0, z0, x1, z1)."""
    _, w, d, _ = MODELS[model]
    c, s = abs(math.cos(math.radians(deg))), abs(math.sin(math.radians(deg)))
    hx, hz = (w * c + d * s) / 2, (w * s + d * c) / 2
    return x - hx, z - hz, x + hx, z + hz


def write(key):
    S = EDGE[key]
    nm = name_of(key)
    out = ['[gd_scene format=3]', '',
           '[ext_resource type="Script" path="res://core/blocks/block.gd" id="block"]',
           '[ext_resource type="Script" path="res://core/blocks/paint.gd" id="paint"]']
    out += ['[ext_resource type="PackedScene" path="res://mods/base/models/%s.glb" id="%s"]' % (f, f)
            for f in sorted(set(MODELS[m[1]][0] for m in S["models"]))]
    out += ['', '[node name="%s" type="Node3D"]' % nm, 'script = ExtResource("block")', 'title = "%s"' % S["title"],
            'ground_color = %s' % S["ground"], 'more = ' + json.dumps({"roads": False, "pavement_ring": False, "scatter": S["trees"]}),
            'metadata/_about = "A square of Oxgate\'s ragged edge (NOW.md item 553; the design is staging/gemini/oxgate_edge.md). '
            'Written by tools/make_oxgate_edge.py: do not edit by hand."', '']
    if S["paint"]:
        out += ['[node name="Paint" type="Node3D" parent="."]', '']
    for pname, x, z, w, d, colour in S["paint"]:
        out += ['[node name="%s" type="Node3D" parent="Paint"]' % pname, 'transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, %s, 0, %s)' % (x, z),
                'script = ExtResource("paint")', 'size = Vector2(%s, %s)' % (w, d), 'color = %s' % colour, '']
    if S["models"]:
        out += ['[node name="Buildings" type="Node3D" parent="."]', '']
    for label, model, x, z, deg in S["models"]:
        c, s = round(math.cos(math.radians(deg)), 5), round(math.sin(math.radians(deg)), 5)
        out += ['[node name="%s" parent="Buildings" instance=ExtResource("%s")]' % (label, MODELS[model][0]),
                'transform = Transform3D(%s, 0, %s, 0, 1, 0, %s, 0, %s, %s, 0, %s)' % (c, s, -s, c, x, z),   # (a basis is written by rows)
                'metadata/pad = "%s"' % label.lower(), 'metadata/height = %s' % MODELS[model][3], 'metadata/walk_in = true', '']
    open(os.path.join(OUT, nm + ".tscn"), "w", encoding="utf-8", newline="\n").write("\n".join(out))
    return nm


def cells():
    """The map's cells for the edge's squares (tools/make_region.py)."""
    return [{"at": list(S["at"]), "block": "base:" + name_of(k)} for k, S in EDGE.items()]


def check():
    """Every model inside its square and off the highway's side, none overlapping, each on its gravel where it has a
    yard; no two squares in one place; at most 40 painted rectangles; no side of town built to one depth."""
    ok = True
    hit = lambda a, b: a[0] < b[2] - 0.05 and b[0] < a[2] - 0.05 and a[1] < b[3] - 0.05 and b[1] < a[3] - 0.05
    places = [S["at"] for S in EDGE.values()]
    twice = sorted({p for p in places if places.count(p) > 1})
    for key, S in EDGE.items():
        boxes = [(m[0], box(m[1], m[2], m[3], m[4])) for m in S["models"]]
        lim = {side: WAY_CLEAR if S.get("way") == side else KERB if side in S.get("street", "") else INSIDE for side in "wens"}
        outside = [n for n, b in boxes if b[0] < -lim["w"] or b[2] > lim["e"] or b[1] < -lim["n"] or b[3] > lim["s"]]
        over = [(a[0], b[0]) for i, a in enumerate(boxes) for b in boxes[i + 1:] if hit(a[1], b[1])]
        yards = [(p[1] - p[3] / 2, p[2] - p[4] / 2, p[1] + p[3] / 2, p[2] + p[4] / 2) for p in S["paint"] if p[0] == "Yard"]
        off_yard = [n for n, b in boxes if yards and not any(y[0] <= b[0] and y[1] <= b[1] and b[2] <= y[2] and b[3] <= y[3] for y in yards)]
        in_trees = [n for n, b in boxes for t in S["trees"] if hit(b, t["area"])
                    and not any(len(c) == 4 and c[0] <= b[0] and c[1] <= b[1] and b[2] <= c[2] and b[3] <= c[3] for c in t["clear"])]
        good = not outside and not over and not off_yard and not in_trees and len(S["paint"]) <= 40
        write(key)
        print("  %s %s: %d models, %d painted, %d trees tried; outside or on the highway's side %s, overlapping %s, off its yard %s, in its trees %s"
              % (name_of(key), S["at"], len(boxes), len(S["paint"]), sum(t["count"] for t in S["trees"]),
                 outside or "none", over or "none", off_yard or "none", in_trees or "none"))
        ok = ok and good
    # ragged: along the north side, the built and the unbuilt alternate: not one unbroken row of buildings
    north = sorted(S["at"][0] for S in EDGE.values() if S["at"][1] == 75 and S["models"])
    ragged = len(north) < len([S for S in EDGE.values() if S["at"][1] == 75]) and len(north) >= 2
    print("  the north side: buildings in columns %s of %s: %s" % (north, sorted(S["at"][0] for S in EDGE.values() if S["at"][1] == 75),
                                                                    "broken up" if ragged else "ONE ROW"))
    ok = ok and ragged and not twice
    print("OXGATE_EDGE: %s (%d squares%s)" % ("PASS" if ok else "FAIL", len(EDGE), (", TWICE: %s" % twice) if twice else ""))
    return ok


if __name__ == "__main__":
    raise SystemExit(0 if check() else 1)
