"""Oxgate's Main Street west of the highway, a block at a time (docs/towns/oxgate_slice.md, piece C).

The first block, between Eleventh and Twelfth Streets (x -6600): sixteen shops, eight a side, wall to wall on Main's
pavement, each with its name over the door. Behind each row are an alley, 25 spaces for the homes behind and the homes,
which face the street behind: an apartment building on the south, five big old houses cut into flats on the north. The
two sides are not alike on purpose (walaby, 2026-12-22, on symmetry): how deep each shop is, what is in its yard, where
the homes stand and which spaces are taken are chosen here, one by one. What stands where is not written here. It is read from the plan
(tools/plan_oxgate_slice.py: the fronts, the models that keep twins apart, the trees, the kerb parking), so the block
and the drawing walaby agreed cannot drift apart.

    python tools/make_oxgate_main.py             writes the squares and checks them: OXGATE_MAIN: PASS or FAIL
    --break=gap | twin | door | alley | lamp | nosign | mirror   made faults, each must FAIL (nothing is written)

A square is 100 m; its kerbs are 43 m from its middle and its pavements 4 m wide. The shops' names are lettered by
art/oxgate_main_signs.py and Main's crosswalks and parking marks painted by art/oxgate_main_marks.py: both read this file.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
OUT = os.path.join(HERE, "..", "mods", "base", "blocks")
MODEL_DIR = os.path.join(HERE, "..", "mods", "base", "models")
BREAK = next((a.split("=", 1)[1] for a in sys.argv[1:] if a.startswith("--break=")), "")
# Main's squares built so far: name -> (square, the plan's block, side of Main).
SQUARES = {"oxgate_main_1n": ((-66, 79), -6600, "n"), "oxgate_main_1s": ((-66, 80), -6600, "s")}
LOOK = {"name": "main_street", "within": [-6600.0, 7950.0, 50.0]}     # the road's look along the blocks built: kerbs, the yellow line, crossings
CROSS = 41.0                                                # the crosswalks' middles, from the block's: in line with the side streets' pavements
KIT = "kit_shopfront_"
DEEP, LOT, KERB = 30.0, 39.0, 43.0
# How deep the shops are that are not the kit's 30 m (art/oxgate_shops_short.py builds them): number -> metres.
DEPTH = {1519: 25, 1551: 20, 1569: 25, 1510: 25, 1542: 20, 1550: 25, 1562: 20, 1580: 25}
# The homes behind, where the signed plan has flats: [(node, model, x, z, front, height)]. z and front are distances away from Main, from
# the square's middle and from the model's own.
HOMES = {"n": [("Home1", "kit_victorian_brick", -32.5, 29.6, 8.9, 12.6), ("Home2", "kit_victorian_frame", -17.6, 27.4, 8.4, 13.1), ("Home3", "kit_victorian_brick", 0.6, 29.9, 8.9, 12.6),
               ("Home4", "kit_victorian_frame", 14.2, 28.2, 8.4, 13.1), ("Home5", "kit_victorian_brick", 32.2, 25.8, 8.9, 12.6)],
         "s": [("Flats", "kit_garden_flats", 0.0, 27.0, 7.0, 13.3)]}
BAYS_Z = {"n": 1.95, "s": 14.7}                             # the homes' cars: straight off the alley on the north, in a lot of their own on the south
# What stands in the yards, in the block's metres: (model, x, z away from Main, the way it faces: in to Main or out).
YARDS = {"n": [("kit_alley_garage_2", 3.7, -13.0, "out"), ("kit_backyard_a", -33.0, 13.4, "out"), ("kit_shed", -12.5, 9.0, "in"), ("kit_raised_bed", -20.5, 11.0, "out"), ("kit_raised_bed", -17.4, 12.2, "out"),
               ("kit_backyard_wide_a", 12.0, 12.6, "out"), ("kit_alley_garage_1", 34.6, 9.6, "in")],
         "s": [("kit_shed", -5.3, -15.6, "out"), ("kit_alley_garage_1", 17.0, -13.2, "out"), ("kit_bike_rack", -37.0, 19.4, "out")]}
# Trees behind: (x, z away from Main, height).
BACK_TREES = {"n": [(-24.8, 15.0, 9.5), (6.9, 9.6, 6.0), (23.0, 22.5, 10.5), (22.0, 11.5, 5.0), (-8.4, 34.0, 8.0)], "s": [(6.0, -10.6, 6.5), (38.0, 9.0, 8.5), (-38.2, 9.5, 5.0), (12.0, 36.6, 7.0)]}
STREET_TREES = {"n": (7.4, 3.6, 5.6, 6.6), "s": (5.0, 7.8, 4.2)}                     # the heights of those on Main, west to east
# Which kerb bays are taken, west to east, with the car's kind and how far from the middle of its bay it stopped.
KERB_CARS = {"n": [(0, 1, .2), (1, 4, -.3), (4, 2, .1), (6, 3, -.2)], "s": [(1, 0, .3), (4, 5, -.1), (5, 3, .25)]}
LOT_CARS = {"n": (0, 2, 3, 9, 12, 20), "s": (1, 5, 6, 7, 14, 17, 21)}                 # which of the homes' 24 spaces, west to east
YARD_CARS = {"n": [(21.6, -10.2, "out", 1), (25.0, -9.9, "in", 5)], "s": [(-36.6, -10.4, "in", 4), (-30.6, -10.0, "out", 3), (35.4, -10.1, "in", 2)]}
ALLEY = (-6.8, -0.8) if BREAK != "lamp" else (-3.0, 3.0)     # 6 m wide, on Main's side of the street lamps: the city stands one at the middle of every side

ASPHALT, WALK, LINE = "Color(0.24, 0.24, 0.25, 1)", "Color(0.553, 0.553, 0.533, 1)", "Color(0.86, 0.86, 0.83, 1)"
BLUE, GRASS = "Color(0.16, 0.33, 0.6, 1)", "Color(0.36, 0.42, 0.27, 1)"
TREES = {"models": ["models/tree_oak.glb", "models/tree_poplar.glb"], "leaves": ["#5a8a4c", "#66944f", "#4f7e45"], "height": [5.0, 6.5]}
SHORT = sorted({(m, d) for m, d in (("kit_shopfront_wide_b", 25), ("kit_shopfront_narrow", 20), ("kit_shopfront_narrow_b", 25), ("kit_shopfront_narrow_b", 20), ("kit_shopfront_wide", 25))})
COLOURS = ["Color(0.75, 0.08, 0.1, 1)", "Color(0.15, 0.2, 0.38, 1)", "Color(0.88, 0.86, 0.8, 1)", "Color(0.55, 0.57, 0.6, 1)", "Color(0.2, 0.36, 0.22, 1)", "Color(0.62, 0.5, 0.3, 1)"]
CARS = ["base:sedan", "base:pickup", "base:sedan"]


def plan():
    """The plan's own rows: (every front dressed, {number: model}, the furniture, the kerb bays)."""
    argv, sys.argv = sys.argv, sys.argv[:1]                 # (the plan reads its own faults from the command line)
    try:
        import plan_oxgate_slice as S
    finally:
        sys.argv = argv
    rows = S.fronts(S.NORTH, "n")[0] + S.fronts(S.SOUTH, "s")[0]
    S.dress(rows)
    things = S.furniture(rows)
    return S, rows, things, S.parking(things)


def shops(mid=-6600):
    """{side: [shop]}, west to east. A shop: its number, name, model, x0 and x1 from the square's middle, trade."""
    S, rows, _, _ = plan()
    model = {n: m for n, _, m in S.pilot(rows, mid)}
    out = {}
    for f in sorted((f for f in rows if f["block"] == mid), key=lambda f: f["x0"]):
        out.setdefault(f["side"], []).append({"no": S.number(f), "name": f["name"], "model": KIT + model[S.number(f)], "x0": f["x0"] - mid, "x1": f["x1"] - mid, "trade": f["trade"],
                                              "deep": DEPTH.get(S.number(f), DEEP) if BREAK != "mirror" else DEEP})
    return out


def kerb_marks(mid=-6600):
    """{side: [x of each mark across the kerb parking, from the block's middle]}: the plan's bays and the last one's end."""
    out = {}
    for x, s in plan()[3]:
        if abs(x - mid) < 50:
            out.setdefault(s, []).append(round(x - mid, 2))
    return {s: sorted(v) + [max(v) + 6.7] for s, v in out.items()}


def square(nm):
    """Everything on one square, in its own metres (+x east, +z south): a dictionary of lists."""
    _, mid, side = SQUARES[nm]
    out = 1 if side == "s" else -1                          # away from Main
    S, rows, things, _ = plan()
    q = {"shops": shops(mid)[side], "paint": [], "bays": [], "cars": [], "trees": [], "things": [], "models": [], "marks": []}
    if BREAK == "gap":
        q["shops"][3]["x0"] += 1.5
        q["shops"][3]["x1"] += 1.5
    if BREAK == "twin":
        q["shops"][2]["model"] = q["shops"][1]["model"]
    face = lambda a, b: (min(a * out, b * out), max(a * out, b * out))
    lay = lambda n, x0, x1, a, b, c: q["paint"].append((n, x0, face(a, b)[0], x1, face(a, b)[1], c))
    lay("Yards", -LOT, LOT, -9.0, ALLEY[0], WALK)                                    # behind the shops, to the alley
    for s_ in q["shops"]:                                                            # and further in, behind a shorter one: tarmac to park on, or grass
        if s_["deep"] < DEEP:
            lay("Yard%d" % s_["no"], s_["x0"], s_["x1"], -LOT + s_["deep"], -9.0, WALK if s_["no"] in (1542, 1550) else ASPHALT)
    lay("Alley", -KERB, KERB, ALLEY[0], ALLEY[1], ASPHALT)                                # Eleventh to Twelfth, over both pavements
    q["homes"] = [(n, g, x, z * out, f, h) for n, g, x, z, f, h in HOMES["s" if BREAK == "mirror" else side]]
    bay = BAYS_Z["s" if BREAK == "mirror" else side]
    lay("Parking", -36.0, 36.0, ALLEY[1], bay + 2.8 + .5 * (bay > 9), ASPHALT)
    if len(q["homes"]) > 1:
        for n, _, x, z, f, _ in q["homes"]:
            lay("Path" + n[4:], x - .7, x + .7, abs(z) + f - .3, LOT, WALK)               # each house's front path
            lay("Back" + n[4:], x + 1.0, x + 2.2, bay + 2.7, abs(z) - 8.6, WALK)             # and its back one, to the cars
    else:
        for k, x in enumerate((-24.0, 0.0, 24.0)):
            lay("Path%d" % (k + 1), x - .9, x + .9, 34.0, LOT, WALK)              # the building's three halls to the pavement
            lay("Back%d" % (k + 1), x - .9, x + .9, 18.0, 20.0, WALK)             # and to their cars
    q["bays"] = [("kit_bay_row_single_12", x, bay * out) for x in (-19.8, 12.6)]         # 24 spaces, and the accessible one with its aisle
    lay("Accessible", 32.4, 35.4, bay - 2.5, bay + 2.5, BLUE)
    for k, x in enumerate((29.4, 30.4, 31.4)):
        lay("Aisle%d" % (k + 1), x, x + .3, bay - 2.7, bay + 2.7, LINE)
    kerb = kerb_marks(mid)[side][:-1]
    if side == "n":
        q["marks"] = [("Marks", "oxgate_main_marks_1", 0.0, 50.0)]      # Main's own paint, both sides of it
    faces = {"out": side, "in": "s" if side == "n" else "n"}
    if BREAK == "mirror":                                   # the south's kerb as the north's is, across the street
        kerb = kerb_marks(mid)["n"][:-1]
    for k, c, off in KERB_CARS["n" if BREAK == "mirror" else side]:
        q["cars"].append((kerb[k] + 3.35 + off, -44.3 * out, "e" if side == "s" else "w", c))
    for k, n in enumerate(LOT_CARS[side]):
        q["cars"].append((-36.0 + 2.7 * (n + .5) if n < 12 else -3.6 + 2.7 * (n - 12 + .5), bay * out, faces["in" if k in (1, 4) else "out"], (k * 5 + len(q["cars"])) % 6))
    q["cars"] += [(x, z * out, faces[f], c) for x, z, f, c in YARD_CARS[side]]
    q["yards"] = [("Yard%d_%s" % (k + 1, g[4:]), g, x, z * out, faces[f]) for k, (g, x, z, f) in enumerate(YARDS[side])]
    q["back_trees"] = [(x, z * out, h) for x, z, h in BACK_TREES[side]]
    for x, s, what in things:
        if s != side or not -KERB < x - mid < KERB:
            continue
        x, z = x - mid, -42.4 * out
        if what == "tree":
            q["trees"].append((x, z))
        elif what in ("hydrant", "bin"):
            q["things"].append(["base:" + what, x, z, 0 if side == "n" else 180])
        elif what == "bus stop":
            q["models"].append(("BusStop", "kit_bus_stop_post", x, z))
    if BREAK == "door":
        q["trees"].append(((q["shops"][4]["x0"] + q["shops"][4]["x1"]) / 2, -42.4 * out))
    if BREAK == "alley":
        q["cars"].append((10.0, sum(ALLEY) / 2 * out, "e", 1))
    if BREAK == "mirror":
        q["trees"] = [(t[0] - mid, -42.4 * out) for t in things if t[1] == "n" and t[2] == "tree" and -KERB < t[0] - mid < KERB]
    q["signs"] = nm.replace("oxgate_main_", "oxgate_main_signs_") if BREAK != "nosign" else "oxgate_main_signs_none"
    q["out"] = out
    return q


# What stands behind, across and from front to back (m), as its model measures.
SIZE = {"kit_victorian_brick": (12.0, 17.6), "kit_victorian_frame": (12.1, 17.6), "kit_garden_flats": (72.8, 14.0), "kit_alley_garage_1": (4.2, 7.0), "kit_alley_garage_2": (7.2, 7.0), "kit_shed": (3.6, 4.7),
        "kit_backyard_a": (8.4, 5.6), "kit_backyard_wide_a": (11.8, 8.4), "kit_raised_bed": (2.4, 1.2), "kit_bike_rack": (4.0, .8)}
FACES = {"s": "Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, %s, %s, %s)", "n": "Transform3D(-1, 0, 0, 0, 1, 0, 0, 0, -1, %s, %s, %s)",
         "e": "Transform3D(0, 0, 1, 0, 1, 0, -1, 0, 0, %s, %s, %s)", "w": "Transform3D(0, 0, -1, 0, 1, 0, 1, 0, 0, %s, %s, %s)"}
TALL = {"narrow": 8.8, "narrow_b": 11.0, "narrow_c": 9.2, "narrow_d": 5.4, "wide": 13.2, "wide_b": 14.1}
put = lambda f, x, z, y=0: "transform = " + FACES[f] % (round(x, 2), y, round(z, 2))


def model_of(s):
    """A shop's model: the kit's, or the shorter one."""
    return s["model"] if s["deep"] == DEEP else "%s_%d" % (s["model"], s["deep"])


def write(nm, q):
    _, _, side = SQUARES[nm]
    front = "s" if side == "n" else "n"                     # the way the shops look
    back = side
    glbs = sorted({model_of(s) for s in q["shops"]} | {b[0] for b in q["bays"]} | {m[1] for m in q["models"] + q["marks"]} | {h[1] for h in q["homes"]} | {y[1] for y in q["yards"]} | {q["signs"]})
    trees = [(x, z, STREET_TREES[side][k % len(STREET_TREES[side])]) for k, (x, z) in enumerate(sorted(q["trees"]))] + q["back_trees"]
    more = {"scatter": [dict(TREES, kind="tree", count=1, height=[h, h + .4], area=[round(x - .1, 2), round(z - .1, 2), round(x + .1, 2), round(z + .1, 2)], gap=.5, seed=70 + k + 40 * (side == "s"), clear=[], anywhere=True)
                        for k, (x, z, h) in enumerate(trees)], "street_things": q["things"], "street_mix": False}
    o = ['[gd_scene format=3]', ''] + ['[ext_resource type="Script" path="res://core/blocks/%s.gd" id="%s"]' % (s, s) for s in ("block", "paint", "spawn", "night_glass")]
    o += ['[ext_resource type="PackedScene" path="res://mods/base/models/%s.glb" id="%s"]' % (g, g) for g in glbs]
    o += ['', '[node name="%s" type="Node3D"]' % nm, 'script = ExtResource("block")', 'title = "Main Street, Oxgate, Eleventh to Twelfth"',
          'ground_color = %s' % GRASS, 'more = ' + json.dumps(more),
          'metadata/_about = "Half of a block of Oxgate\'s Main Street (docs/towns/oxgate_slice.md). Written by tools/make_oxgate_main.py from the plan: do not edit by hand."', '',
          '[node name="Paint" type="Node3D" parent="."]', '']
    for n, x0, z0, x1, z1, c in q["paint"]:
        o += ['[node name="%s" type="Node3D" parent="Paint"]' % n, put("s", (x0 + x1) / 2, (z0 + z1) / 2), 'script = ExtResource("paint")', 'size = Vector2(%s, %s)' % (round(x1 - x0, 2), round(z1 - z0, 2)), 'color = %s' % c, '']
    o += ['[node name="Buildings" type="Node3D" parent="."]', '']
    lit = lambda parent, role, share, glass, power, name="Lit": ['[node name="%s" type="Node3D" parent="Buildings/%s"]' % (name, parent), 'script = ExtResource("night_glass")', 'target = NodePath("..")',
                                                     'role = "%s"' % role, 'share = %s' % share, 'glass = %s' % glass, 'power = %s' % power, 'by_world = true', '']
    for s in q["shops"]:
        n = "Shop%d" % s["no"]
        o += ['[node name="%s" parent="Buildings" instance=ExtResource("%s")]' % (n, model_of(s)), put(front, (s["x0"] + s["x1"]) / 2, -(LOT - s["deep"] / 2) * q["out"]),
              'metadata/pad = "shops"', 'metadata/height = %s' % TALL[s["model"][len(KIT):]], 'metadata/walk_in = true', 'metadata/front = %s' % (s["deep"] / 2), 'metadata/about = "%s"' % s["name"], '']
        o += lit(n, "glass", 0.5, "Color(0.14, 0.2, 0.24, 1)", 1.0)
        o += lit(n, "plaster", 1.0, "Color(0.92, 0.9, 0.855, 1)", 0.32, "Room")             # the shop's own walls and ceiling: a lit room behind the open door
    o += ['[node name="Signs" parent="Buildings" instance=ExtResource("%s")]' % q["signs"], put(front, 0, -LOT * q["out"]), 'metadata/pad = false', '']
    o += lit("Signs", "face", 1.0, "Color(0.93, 0.9, 0.82, 1)", 0.8)
    o += lit("Signs", "glass", 0.5, "Color(0.14, 0.2, 0.24, 1)", 1.0, "Windows")                  # the end walls' own
    for n, g, x, z, f, h in q["homes"]:
        o += ['[node name="%s" parent="Buildings" instance=ExtResource("%s")]' % (n, g), put(back, x, z), 'metadata/pad = "flats"', 'metadata/height = %s' % h, 'metadata/walk_in = true', 'metadata/front = %s' % f, '']
        o += lit(n, "glass", 0.4, "Color(0.14, 0.2, 0.24, 1)", 1.0)
    for n, g, x, z, f in q["yards"]:
        o += ['[node name="%s" parent="Buildings" instance=ExtResource("%s")]' % (n, g), put(f, x, z), 'metadata/pad = false', '']
    for n, g, x, z in q["models"] + q["marks"]:
        o += ['[node name="%s" parent="Buildings" instance=ExtResource("%s")]' % (n, g), put(front, x, z), 'metadata/pad = false', '']
    o += ['[node name="Bays" type="Node3D" parent="."]', '']
    for k, (g, x, z) in enumerate(q["bays"]):
        o += ['[node name="Row%d" parent="Bays" instance=ExtResource("%s")]' % (k + 1, g), put(back, x, z), 'metadata/pad = false', '']
    o += ['[node name="Vehicles" type="Node3D" parent="."]', '']
    for k, (x, z, f, c) in enumerate(q["cars"]):
        o += ['[node name="Car%d" type="Node3D" parent="Vehicles"]' % (k + 1), put(f, x, z, 0.3), 'script = ExtResource("spawn")', 'thing = "%s"' % CARS[c % 3], 'use_color = true', 'color = %s' % COLOURS[c % 6], '']
    open(os.path.join(OUT, nm + ".tscn"), "w", encoding="utf-8", newline="\n").write("\n".join(o))


def cells():
    """The map's cells for Main's squares (tools/make_region.py)."""
    return [{"at": list(at), "block": "base:" + nm} for nm, (at, _, _) in SQUARES.items() if os.path.exists(os.path.join(OUT, nm + ".tscn"))]


def check():
    bad, made = [], []

    def ok(name, good, note):
        print("  %-46s %s  %s" % (name, "pass" if good else "FAIL", note))
        if not good:
            bad.append(name)
    for nm in SQUARES:
        q = square(nm)
        row, out = q["shops"], q["out"]
        print(nm)
        gaps = [round(b["x0"] - a["x1"], 2) for a, b in zip(row, row[1:]) if abs(b["x0"] - a["x1"]) > .01]
        ok("eight shops wall to wall, corner to corner", len(row) == 8 and not gaps and row[0]["x0"] == -LOT and row[-1]["x1"] == LOT, "%d shops, %s" % (len(row), "gaps %s" % gaps if gaps else "78 m"))
        twin = [b["name"] for a, b in zip(row, row[1:]) if a["model"] == b["model"]]
        ok("no two alike side by side", not twin, "%d models among them" % len({s["model"] for s in row}) if not twin else "twins at %s" % twin)
        doors = [(s["x0"] + s["x1"]) / 2 + (-1.65 if "narrow" in s["model"] else 0) * -out for s in row]      # (a narrow front's door is 1.65 m to its own left)
        stood = [x for x, _ in q["trees"]] + [t[1] for t in q["things"]] + [m[2] for m in q["models"]]
        boxes = [(s["name"], s["x0"], -LOT, s["x1"], -LOT + s["deep"]) for s in row]
        for n, g, x, z, w, d in [(h[0], h[1], h[2], abs(h[3]), 0, 0) for h in q["homes"]] + [(y[0], y[1], y[2], y[3] * out, 0, 0) for y in q["yards"]]:
            w, d = SIZE[g]
            boxes.append((n, x - w / 2, z - d / 2, x + w / 2, z + d / 2))
        boxes += [("a car", x - 1.0, z * out - 2.3, x + 1.0, z * out + 2.3) for x, z, _, _ in q["cars"] if abs(z) < 40]
        into = [(a[0], b[0]) for i, a in enumerate(boxes) for b in boxes[i + 1:] if min(a[3], b[3]) - max(a[1], b[1]) > .05 and min(a[4], b[4]) - max(a[2], b[2]) > .05]
        ok("nothing stands in anything else", not into, "%d buildings, sheds, gardens and cars" % len(boxes) if not into else "%s" % into[:3])
        near = min(abs(a - b) for a in doors for b in stood)
        ok("nothing stands before a door", near >= 1.0, "nearest %.1f m from a door's middle" % near)
        lanes = [(n, x0, z0, x1, z1) for n, x0, z0, x1, z1, _ in q["paint"] if n == "Alley"]
        shut = [c for c in q["cars"] for _, x0, z0, x1, z1 in lanes if x0 < c[0] < x1 and z0 - 2.4 < c[1] < z1 + 2.4]
        post = any(z0 - .3 < 0.0 < z1 + .3 for _, _, z0, _, z1 in lanes)          # (the city's street lamps stand at x +-42.6, z 0)
        ok("the alley is open end to end", len(lanes) == 1 and not shut and not post, "a street lamp in its mouth" if post else "6 m wide, %d cars parked off it" % len(q["cars"]) if not shut else "a car in it at %s" % (shut[0][:2],))
        need = {model_of(s) for s in row} | {h[1] for h in q["homes"]} | {y[1] for y in q["yards"]} | {q["signs"]} | {b[0] for b in q["bays"]} | {m[1] for m in q["models"] + q["marks"]}
        gone = sorted(g for g in need if not os.path.isfile(os.path.join(MODEL_DIR, g + ".glb")))
        ok("every model is made", not gone, "%d models" % len(need) if not gone else "missing %s" % gone)
        ok("no more than 40 painted rectangles", len(q["paint"]) <= 40, "%d" % len(q["paint"]))
        if not BREAK and not gone:
            made.append((nm, q))
    n, s = square("oxgate_main_1n"), square("oxgate_main_1s")
    print("the two sides")
    faced = lambda a, b, near: [round(x) for x in a if any(abs(x - y) < near for y in b)]
    trees = faced([t[0] for t in n["trees"]], [t[0] for t in s["trees"]], 3.0)
    cars = faced([c[0] for c in n["cars"] if abs(c[1]) > 40], [c[0] for c in s["cars"] if abs(c[1]) > 40], 3.0)
    deep = lambda q, x: next(p["deep"] for p in q["shops"] if p["x0"] <= x < p["x1"] or p is q["shops"][-1])
    same = sum(deep(n, x + .5) == deep(s, x + .5) for x in range(-39, 39)) / 78.0
    ok("trees and parked cars are not in facing pairs", not trees and not cars, "nearest pairs over 3 m apart" if not trees and not cars else "trees at %s, cars at %s" % (trees, cars))
    ok("the backs are not the same line", same < .5, "as deep as the shop across the street along %d%% of the block" % round(100 * same))
    ok("not the same homes behind both", [h[1] for h in n["homes"]] != [h[1] for h in s["homes"]], "%d buildings and %d" % (len(n["homes"]), len(s["homes"])))
    for nm, q in made:
        write(nm, q)
    print("OXGATE_MAIN: %s" % ("PASS (%d squares)" % len(SQUARES) if not bad else "FAIL (%s)" % "; ".join(sorted(set(bad)))))
    return not bad


if __name__ == "__main__":
    raise SystemExit(0 if check() else 1)
