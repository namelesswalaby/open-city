"""Oxgate's Main Street west of the highway, a block at a time (docs/towns/oxgate_slice.md, piece C).

A block is the two squares either side of Main between two side streets. What the plan says about it is read from the plan
(tools/plan_oxgate_slice.py: the fronts, the trees, the kerb parking), so the street and the drawing walaby agreed cannot
drift apart. What the plan leaves open is in the block's own file, tools/oxgate_blocks/b<n>.py: how deep its shops are, who
lives behind and in what, where they park, what is in the yards. No two blocks are the same and the two sides of one are not
alike, on purpose (walaby, 2026-12-22, on symmetry). Block 1 is by the highway; they count west, a hundred metres each.

    python tools/make_oxgate_main.py             writes the squares and checks them: OXGATE_MAIN: PASS or FAIL
    --break=gap | twin | door | alley | lamp | nosign | mirror   made faults in block 1, each must FAIL (nothing is written)

A square is 100 m; its kerbs are 43 m from its middle and its pavements 4 m wide. The shops' names are lettered by
art/oxgate_main_signs.py, Main's crosswalks and parking marks painted by art/oxgate_main_marks.py, and the shops that are
not the kit's 30 m deep built by art/oxgate_shops_short.py: all three read this file.
"""
import functools
import glob
import itertools
import json
import os
import random
import runpy
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
OUT = os.path.join(HERE, "..", "mods", "base", "blocks")
MODEL_DIR = os.path.join(HERE, "..", "mods", "base", "models")
BREAK = next((a.split("=", 1)[1] for a in sys.argv[1:] if a.startswith("--break=")), "")
# The blocks built so far: number -> its file's names. Main's squares: name -> (square, the plan's block, side of Main).
BLOCKS = {int(os.path.basename(f)[1:-3]): runpy.run_path(f) for f in sorted(glob.glob(os.path.join(HERE, "oxgate_blocks", "b*.py")))}
SQUARES = {"oxgate_main_%d%s" % (n, s): ((b["MID"] // 100, 79 if s == "n" else 80), b["MID"], s) for n, b in sorted(BLOCKS.items()) for s in "ns"}
OF = {b["MID"]: n for n, b in BLOCKS.items()}
WEST, EAST = min(OF) - 50.0, max(OF) + 50.0
LOOK = {"name": "main_street", "within": [(WEST + EAST) / 2, 7950.0, (EAST - WEST) / 2]}     # the road's look along the blocks built: kerbs, the yellow line, crossings
CROSS = 41.0                                                # the crosswalks' middles, from the block's: in line with the side streets' pavements
KIT = "kit_shopfront_"
DEEP, LOT, KERB = 30.0, 39.0, 43.0
DEPTH = {no: d for b in BLOCKS.values() for no, d in b.get("DEEP", {}).items()}      # the shops that are not the kit's 30 m deep: number -> metres
# A home's model: (from its middle to its front wall or porch, its height).
HOME = {"kit_victorian_brick": (8.9, 12.6), "kit_victorian_frame": (8.4, 13.1), "kit_garden_flats": (7.0, 13.3), "kit_garden_flats_b": (7.1, 11.9), "kit_foursquare": (8.5, 10.1), "mill_glebe_duplex": (5.2, 6.9),
        "damhead_hillside_duplex": (5.4, 7.7), "kit_bungalow": (7.0, 7.7), "kit_cape_cod": (5.6, 8.1), "kit_gable_cottage": (8.1, 8.1), "kit_ranch_house": (5.9, 5.9), "kit_shotgun_house": (9.1, 6.2), "oxgate_fourplex": (7.0, 9.0)}
LONG = ("kit_garden_flats", "kit_garden_flats_b")                  # an apartment building fills the block: three halls, no yards
ALLEY = (-6.8, -0.8) if BREAK != "lamp" else (-3.0, 3.0)     # 6 m wide, on Main's side of the street lamps: the city stands one at the middle of every side

ASPHALT, WALK, LINE = "Color(0.24, 0.24, 0.25, 1)", "Color(0.553, 0.553, 0.533, 1)", "Color(0.86, 0.86, 0.83, 1)"
BLUE, GRASS = "Color(0.16, 0.33, 0.6, 1)", "Color(0.36, 0.42, 0.27, 1)"
TREES = {"models": ["models/tree_oak.glb", "models/tree_poplar.glb"], "leaves": ["#5a8a4c", "#66944f", "#4f7e45"], "height": [5.0, 6.5]}
COLOURS = ["Color(0.75, 0.08, 0.1, 1)", "Color(0.15, 0.2, 0.38, 1)", "Color(0.88, 0.86, 0.8, 1)", "Color(0.55, 0.57, 0.6, 1)", "Color(0.2, 0.36, 0.22, 1)", "Color(0.62, 0.5, 0.3, 1)"]
CARS = ["base:sedan", "base:pickup", "base:sedan"]


@functools.lru_cache(1)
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


def models(rows, S, mid):
    """{number: model} for a block's shops, of the fronts that are made: no two alike side by side or facing, as few as can be two doors apart."""
    if mid == -6600:
        return {n: m for n, _, m in S.pilot(rows, mid)}
    mine = sorted((f for f in rows if f["block"] == mid and f["kind"] in "WNC"), key=lambda f: (f["side"], f["x0"]))
    stock = {k: [m for m in v if not m.endswith("*")] for k, v in S.MODELS.items()}
    stock["empty"] = ["vacant"]
    out, facing = {}, []
    for side in "ns":
        row = [f for f in mine if f["side"] == side]
        pools = [stock["empty"] if f["kind"] == "N" and f["trade"] == "empty" else [m + ("_k" if f["kind"] == "C" and (f["x0"] < mid) == (side == "n") else "") for m in stock[f["kind"]]] for f in row]
        best = None
        for pick in itertools.product(*pools):
            cost = 100 * sum(a == b for a, b in zip(pick, pick[1:])) + 3 * sum(a == b for a, b in zip(pick, pick[2:])) + sum(pick.count(m) ** 2 for m in set(pick))
            cost += 20 * sum(m == g[2] and f["x0"] < g[1] and g[0] < f["x1"] for f, m in zip(row, pick) for g in facing)
            key = (cost, random.Random("%d%s" % (mid, pick)).random())
            if best is None or key < best[0]:
                best = (key, pick)
        out.update({S.number(f): m for f, m in zip(row, best[1])} if row else {})
        facing = [(f["x0"], f["x1"], m) for f, m in zip(row, best[1])] if row else []
    return out


def shops(mid=-6600):
    """{side: [shop]}, west to east. A shop: its number, name, model, x0 and x1 from the square's middle, trade."""
    S, rows, _, _ = plan()
    model = models(rows, S, mid)
    out = {}
    for f in sorted((f for f in rows if f["block"] == mid and f["kind"] in "WNC"), key=lambda f: f["x0"]):
        out.setdefault(f["side"], []).append({"no": S.number(f), "name": f["name"], "model": KIT + model[S.number(f)], "x0": f["x0"] - mid, "x1": f["x1"] - mid, "trade": f["trade"],
                                              "front": f["kind"], "deep": DEPTH.get(S.number(f), DEEP) if BREAK != "mirror" else DEEP})
    return out


def kerb_marks(mid=-6600):
    """{side: [x of each mark across the kerb parking, from the block's middle]}: the plan's bays and the last one's end."""
    out = {}
    for x, s in plan()[3]:
        if abs(x - mid) < 50:
            out.setdefault(s, []).append(round(x - mid, 2))
    return {s: sorted(v) + [max(v) + 6.7] for s, v in out.items()}


def lot(q, lay, out, cars):
    """A car park over the whole back half of a square, in by both side streets: 2 rows, 2 back to back, 2 more."""
    lay("Lot", -LOT, LOT, 2.2, LOT, ASPHALT)
    lay("LotIn", LOT, KERB, 8.6, 14.8, ASPHALT)
    lay("LotOut", -KERB, -LOT, 26.2, 32.4, ASPHALT)
    q["bays"] += [("kit_bay_row_single_12", x, v * out) for x in (-16.2, 16.2) for v in (5.7, 35.3)] + [("kit_bay_rows", x, 20.5 * out) for x in (-16.2, 16.2)]
    lay("LotAccessible", 27.0, 32.4, 2.7, 8.4, BLUE)
    for k, x in enumerate((28.4, 29.4, 30.4)):
        lay("LotAisle%d" % (k + 1), x, x + .3, 2.8, 8.3, LINE)
    rows = (5.7, 17.8, 23.2, 35.3)
    q["lamps"] += [(-35.6, 20.5 * out, 90), (0.0, 3.2 * out, 0 if out > 0 else 180), (35.6, 36.8 * out, -90)]
    q["back_trees"] += [(-36.4, 6.0 * out, 6.0), (36.2, 21.0 * out, 7.5), (-35.0, 36.4 * out, 5.0)]
    for r, n, c, turned in cars:
        q["cars"].append((-32.4 + 2.7 * (n + .5), rows[r] * out, "ns"[turned], c))


def square(nm):
    """Everything on one square, in its own metres (+x east, +z south): a dictionary of lists."""
    _, mid, side = SQUARES[nm]
    fault = BREAK if mid == -6600 else ""
    own = BLOCKS[OF[mid]]["S" if side == "s" or fault == "mirror" else "N"]
    out = 1 if side == "s" else -1                          # away from Main
    S, rows, things, _ = plan()
    q = {"shops": shops(mid).get(side, []), "paint": [], "bays": [], "cars": [], "trees": [], "things": [], "models": [], "marks": [], "lamps": [], "back_trees": []}
    if fault == "gap":
        q["shops"][3]["x0"] += 1.5
        q["shops"][3]["x1"] += 1.5
    if fault == "twin":
        q["shops"][2]["model"] = q["shops"][1]["model"]
    face = lambda a, b: (min(a * out, b * out), max(a * out, b * out))
    lay = lambda n, x0, x1, a, b, c: q["paint"].append((n, x0, face(a, b)[0], x1, face(a, b)[1], c))
    if q["shops"]:
        lay("Yards", -LOT, LOT, -9.0, ALLEY[0], WALK)                                # behind the shops, to the alley
    for s_ in q["shops"]:                                                            # and further in, behind a shorter one: tarmac to park on, or grass
        if s_["deep"] < DEEP:
            lay("Yard%d" % s_["no"], s_["x0"], s_["x1"], -LOT + s_["deep"], -9.0, WALK if s_["no"] in BLOCKS[OF[mid]].get("PAVED", ()) else ASPHALT)
    lay("Alley", -KERB, KERB, ALLEY[0], ALLEY[1], ASPHALT)                                # Eleventh to Twelfth, over both pavements
    q["homes"] = [(h[0], h[1], h[2], h[3] * out) + HOME[h[1]] + ("out",) for h in own.get("homes", [])]
    bay = own.get("bays_z")
    if bay is not None:                                     # the homes' cars, off the alley or in a lot of their own
        near = ALLEY[1] if bay > ALLEY[1] else ALLEY[0]
        lay("Parking", -36.0, 36.0, near, bay + (2.8 + .5 * (bay > 9)) * (1 if bay > near else -1), ASPHALT)
    if len(q["homes"]) == 1 and q["homes"][0][1] in LONG:
        for k, x in enumerate((-24.0, 0.0, 24.0)):
            lay("Path%d" % (k + 1), x - .9, x + .9, 34.0, LOT, WALK)              # the building's three halls to the pavement
            lay("Back%d" % (k + 1), x - .9, x + .9, 18.0, 20.0, WALK)             # and to their cars
    else:
        for n, _, x, z, f, _, _ in q["homes"]:
            lay("Path" + n[4:], x - .7, x + .7, abs(z) + f - .3, LOT, WALK)               # each house's front path
            if bay is not None:
                lay("Back" + n[4:], x + 1.0, x + 2.2, max(bay, ALLEY[1] - 2.7) + 2.7, abs(z) - 8.6, WALK)             # and its back one, to the cars
    for n, g, x, z in own.get("fronts", []):                # homes on Main itself, where the plan has them: their paths, to the pavement and to the alley
        f, h = HOME[g]
        q["homes"].append((n, g, x, z * out, f, h, "in"))
        for k, dx in enumerate((-24.0, 0.0, 24.0) if g in LONG else (0.0,)):
            lay("Path%s%d" % (n, k), x + dx - .8, x + dx + .8, -LOT, z - f + .3, WALK)
            lay("Back%s%d" % (n, k), x + dx - .6, x + dx + .6, z + 6.6, (bay - 2.7) if bay is not None and bay < 0 else ALLEY[0], WALK)
    if bay is not None:
        q["bays"] = [("kit_bay_row_single_12", x, bay * out) for x in (-19.8, 12.6)]         # 24 spaces, and the accessible one with its aisle
        lay("Accessible", 32.4, 35.4, bay - 2.5, bay + 2.5, BLUE)
        for k, x in enumerate((29.4, 30.4, 31.4)):
            lay("Aisle%d" % (k + 1), x, x + .3, bay - 2.7, bay + 2.7, LINE)
    kerb = kerb_marks(mid)[side][:-1]
    if side == "n":
        q["marks"] = [("Marks", "oxgate_main_marks_%d" % OF[mid], 0.0, 50.0)]      # Main's own paint, both sides of it
    faces = {"out": side, "in": "s" if side == "n" else "n", "e": "e", "w": "w"}
    at_kerb = own["kerb_cars"]
    if fault == "mirror":                                   # the south's kerb as the north's is, across the street
        kerb, at_kerb = kerb_marks(mid)["n"][:-1], BLOCKS[OF[mid]]["N"]["kerb_cars"]
    for k, c, off in at_kerb:
        q["cars"].append((kerb[k] + 3.35 + off, -44.3 * out, "e" if side == "s" else "w", c))
    for k, n in enumerate(own.get("lot_cars", ())):
        q["cars"].append((-36.0 + 2.7 * (n + .5) if n < 12 else -3.6 + 2.7 * (n - 12 + .5), bay * out, faces["in" if k in (1, 4) else "out"], (k * 5 + len(q["cars"])) % 6))
    q["cars"] += [(x, z * out, faces[f], c) for x, z, f, c in own.get("yard_cars", [])]
    q["yards"] = [("Yard%d_%s" % (k + 1, g[4:]), g, x, z * out, faces[f]) for k, (g, x, z, f) in enumerate(own.get("yards", []))]
    q["back_trees"] = [(x, z * out, h) for x, z, h in own.get("back_trees", [])]
    for w in own.get("walks", []):                          # any other paint: (name, x0, x1, from, to, WALK or ASPHALT)
        lay(w[0], w[1], w[2], w[3], w[4], {"walk": WALK, "asphalt": ASPHALT}[w[5]])
    if "lot" in own:
        lot(q, lay, out, own["lot"])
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
    if fault == "door":
        q["trees"].append(((q["shops"][4]["x0"] + q["shops"][4]["x1"]) / 2, -42.4 * out))
    if fault == "alley":
        q["cars"].append((10.0, sum(ALLEY) / 2 * out, "e", 1))
    if fault == "mirror":
        q["trees"] = [(t[0] - mid, -42.4 * out) for t in things if t[1] == "n" and t[2] == "tree" and -KERB < t[0] - mid < KERB]
    q["signs"] = (nm.replace("oxgate_main_", "oxgate_main_signs_") if fault != "nosign" else "oxgate_main_signs_none") if q["shops"] else None
    q["out"], q["street_trees"] = out, own["street_trees"]
    return q


# What stands behind, across and from front to back (m), as its model measures.
SIZE = {"kit_victorian_brick": (12.0, 17.6), "kit_victorian_frame": (12.1, 17.6), "kit_garden_flats": (72.8, 14.0), "kit_alley_garage_1": (4.2, 7.0), "kit_alley_garage_2": (7.2, 7.0), "kit_shed": (3.6, 4.7),
        "kit_backyard_a": (8.4, 5.6), "kit_backyard_wide_a": (11.8, 8.4), "kit_raised_bed": (2.4, 1.2), "kit_bike_rack": (4.0, .8)}
FACES = {"s": "Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, %s, %s, %s)", "n": "Transform3D(-1, 0, 0, 0, 1, 0, 0, 0, -1, %s, %s, %s)",
         "e": "Transform3D(0, 0, 1, 0, 1, 0, -1, 0, 0, %s, %s, %s)", "w": "Transform3D(0, 0, -1, 0, 1, 0, 1, 0, 0, %s, %s, %s)"}
TALL = {"narrow": 8.8, "narrow_b": 11.0, "narrow_c": 9.2, "narrow_d": 5.4, "wide": 13.2, "wide_b": 14.1, "vacant": 8.8, "corner": 17.3, "corner_b": 17.4, "corner_k": 17.3, "corner_b_k": 17.4}


def size(g):
    """A model's width and depth (m), from its own file where the table above does not say."""
    if g not in SIZE:
        raw = open(os.path.join(MODEL_DIR, g + ".glb"), "rb").read()
        doc = json.loads(raw[20:20 + struct.unpack("<I", raw[12:16])[0]])
        box = [doc["accessors"][p["attributes"]["POSITION"]] for m in doc["meshes"] for p in m["primitives"]]
        SIZE[g] = tuple(max(b["max"][i] for b in box) - min(b["min"][i] for b in box) for i in (0, 2))
    return SIZE[g]


put = lambda f, x, z, y=0: "transform = " + FACES[f] % (round(x, 2), y, round(z, 2))


def model_of(s):
    """A shop's model: the kit's, or the shorter one."""
    return s["model"] if s["deep"] == DEEP else "%s_%d" % (s["model"], s["deep"])                  # (a corner the other way round is "_k")


def write(nm, q):
    _, mid, side = SQUARES[nm]
    streets = [plan()[0].STREETS[mid + e].replace(" Street", "").replace(" Avenue", "") for e in (-50, 50)]
    front = "s" if side == "n" else "n"                     # the way the shops look
    back = side
    glbs = sorted({model_of(s) for s in q["shops"]} | {b[0] for b in q["bays"]} | {m[1] for m in q["models"] + q["marks"]} | {h[1] for h in q["homes"]} | {y[1] for y in q["yards"]} | ({q["signs"]} if q["signs"] else set()))
    trees = [(x, z, q["street_trees"][k % len(q["street_trees"])]) for k, (x, z) in enumerate(sorted(q["trees"]))] + q["back_trees"]
    more = {"scatter": [dict(TREES, kind="tree", count=1, height=[h, h + .4], area=[round(x - .1, 2), round(z - .1, 2), round(x + .1, 2), round(z + .1, 2)], gap=.5, seed=70 + k + 40 * (side == "s") + 100 * (OF[mid] - 1), clear=[], anywhere=True)
                        for k, (x, z, h) in enumerate(trees)], "street_things": q["things"], "street_mix": False}
    o = ['[gd_scene format=3]', ''] + ['[ext_resource type="Script" path="res://core/blocks/%s.gd" id="%s"]' % (s, s) for s in ("block", "paint", "spawn", "night_glass") + (("lamp",) if q["lamps"] else ())]
    o += ['[ext_resource type="PackedScene" path="res://mods/base/models/%s.glb" id="%s"]' % (g, g) for g in glbs]
    o += ['', '[node name="%s" type="Node3D"]' % nm, 'script = ExtResource("block")', 'title = "Main Street, Oxgate, %s to %s"' % tuple(streets),
          'ground_color = %s' % GRASS, 'more = ' + json.dumps(more),
          'metadata/_about = "Half of a block of Oxgate\'s Main Street (docs/towns/oxgate_slice.md). Written by tools/make_oxgate_main.py from the plan: do not edit by hand."', '',
          '[node name="Paint" type="Node3D" parent="."]', '']
    for n, x0, z0, x1, z1, c in q["paint"]:
        o += ['[node name="%s" type="Node3D" parent="Paint"]' % n, put("s", (x0 + x1) / 2, (z0 + z1) / 2), 'script = ExtResource("paint")', 'size = Vector2(%s, %s)' % (round(x1 - x0, 2), round(z1 - z0, 2)), 'color = %s' % c, '']
    o += ['[node name="Buildings" type="Node3D" parent="."]', '']
    lit = lambda parent, role, share, glass, power, name="Lit": ['[node name="%s" type="Node3D" parent="Buildings/%s"]' % (name, parent), 'script = ExtResource("night_glass")', 'target = NodePath("..")',
                                                     'role = "%s"' % role, 'share = %s' % share, 'glass = %s' % glass, 'power = %s' % power, 'by_world = true', '']
    for s in q["shops"]:
        n, shut = "Shop%d" % s["no"], s["trade"] == "empty"
        o += ['[node name="%s" parent="Buildings" instance=ExtResource("%s")]' % (n, model_of(s)), put(front, (s["x0"] + s["x1"]) / 2, -(LOT - s["deep"] / 2) * q["out"]),
              'metadata/pad = "shops"', 'metadata/height = %s' % TALL[s["model"][len(KIT):]], 'metadata/walk_in = %s' % str(not shut).lower(), 'metadata/front = %s' % (s["deep"] / 2), 'metadata/about = "%s"' % (s["name"] or "To let"), '']
        if shut:                                                                            # to let: nobody in, so dark
            continue
        o += lit(n, "glass", 0.5, "Color(0.14, 0.2, 0.24, 1)", 1.0)
        o += lit(n, "plaster", 1.0, "Color(0.92, 0.9, 0.855, 1)", 0.32, "Room")             # the shop's own walls and ceiling: a lit room behind the open door
    if q["signs"]:
        o += ['[node name="Signs" parent="Buildings" instance=ExtResource("%s")]' % q["signs"], put(front, 0, -LOT * q["out"]), 'metadata/pad = false', '']
        o += lit("Signs", "face", 1.0, "Color(0.93, 0.9, 0.82, 1)", 0.8)
        o += lit("Signs", "glass", 0.5, "Color(0.14, 0.2, 0.24, 1)", 1.0, "Windows")                  # the end walls' own
    for n, g, x, z, f, h, way in q["homes"]:
        o += ['[node name="%s" parent="Buildings" instance=ExtResource("%s")]' % (n, g), put(back if way == "out" else front, x, z), 'metadata/pad = "flats"', 'metadata/height = %s' % h, 'metadata/walk_in = true', 'metadata/front = %s' % f, '']
        o += lit(n, "glass", 0.4, "Color(0.14, 0.2, 0.24, 1)", 1.0)
    for n, g, x, z, f in q["yards"]:
        o += ['[node name="%s" parent="Buildings" instance=ExtResource("%s")]' % (n, g), put(f, x, z), 'metadata/pad = false', '']
    for n, g, x, z in q["models"] + q["marks"]:
        o += ['[node name="%s" parent="Buildings" instance=ExtResource("%s")]' % (n, g), put(front, x, z), 'metadata/pad = false', '']
    o += ['[node name="Bays" type="Node3D" parent="."]', '']
    for k, (g, x, z) in enumerate(q["bays"]):
        o += ['[node name="Row%d" parent="Bays" instance=ExtResource("%s")]' % (k + 1, g), put(back, x, z), 'metadata/pad = false', '']
    if q["lamps"]:
        o += ['[node name="Lamps" type="Node3D" parent="."]', '']
        for k, (x, z, turn) in enumerate(q["lamps"]):
            o += ['[node name="Lamp%d" type="Node3D" parent="Lamps"]' % (k + 1), put({0: "s", 180: "n", 90: "e", -90: "w"}[turn], x, z), 'script = ExtResource("lamp")', '']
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
        want = [f for f in plan()[1] if f["block"] == SQUARES[nm][1] and f["side"] == SQUARES[nm][2]]
        gaps = [round(b["x0"] - a["x1"], 2) for a, b in zip(row, row[1:]) if abs(b["x0"] - a["x1"]) > .01]
        if want:
            ok("its shops wall to wall, corner to corner", len(row) == len(want) and not gaps and row[0]["x0"] == -LOT and row[-1]["x1"] == LOT, "%d shops of %d, %s" % (len(row), len(want), "gaps %s" % gaps if gaps else "78 m"))
        twin = [b["name"] for a, b in zip(row, row[1:]) if a["model"] == b["model"]]
        ok("no two alike side by side", not twin, "%d models among them" % len({s["model"] for s in row}) if not twin else "twins at %s" % twin)
        aside = lambda s: (-1.65 if s["front"] == "N" else 6.1 * (-1 if s["model"].endswith("_k") else 1) if "corner" in s["model"] else 0) * -out      # (a narrow front's door is 1.65 m to its own left, a corner's 6.1 m to its street side)
        doors = [(s["x0"] + s["x1"]) / 2 + aside(s) for s in row] + [h[2] + dx for h in q["homes"] if h[6] == "in" for dx in ((-24, 0, 24) if h[1] in LONG else (0,))]
        stood = [x for x, _ in q["trees"]] + [t[1] for t in q["things"]] + [m[2] for m in q["models"]]
        boxes = [(s["name"], s["x0"], -LOT, s["x1"], -LOT + s["deep"]) for s in row]
        for n, g, x, z, w, d in [(h[0], h[1], h[2], h[3] * out, 0, 0) for h in q["homes"]] + [(y[0], y[1], y[2], y[3] * out, 0, 0) for y in q["yards"]]:
            w, d = size(g)
            boxes.append((n, x - w / 2, z - d / 2, x + w / 2, z + d / 2))
        boxes += [("a car", x - 1.0, z * out - 2.3, x + 1.0, z * out + 2.3) for x, z, _, _ in q["cars"] if abs(z) < 40]
        into = [(a[0], b[0]) for i, a in enumerate(boxes) for b in boxes[i + 1:] if min(a[3], b[3]) - max(a[1], b[1]) > .05 and min(a[4], b[4]) - max(a[2], b[2]) > .05]
        ok("nothing stands in anything else", not into, "%d buildings, sheds, gardens and cars" % len(boxes) if not into else "%s" % into[:3])
        near = min([abs(a - b) for a in doors for b in stood] or [99.0])
        ok("nothing stands before a door", near >= 1.0, "nearest %.1f m from a door's middle" % near)
        lanes = [(n, x0, z0, x1, z1) for n, x0, z0, x1, z1, _ in q["paint"] if n == "Alley"]
        shut = [c for c in q["cars"] for _, x0, z0, x1, z1 in lanes if x0 < c[0] < x1 and z0 - 2.4 < c[1] < z1 + 2.4]
        post = any(z0 - .3 < 0.0 < z1 + .3 for _, _, z0, _, z1 in lanes)          # (the city's street lamps stand at x +-42.6, z 0)
        ok("the alley is open end to end", len(lanes) == 1 and not shut and not post, "a street lamp in its mouth" if post else "6 m wide, %d cars parked off it" % len(q["cars"]) if not shut else "a car in it at %s" % (shut[0][:2],))
        need = {model_of(s) for s in row} | {h[1] for h in q["homes"]} | {y[1] for y in q["yards"]} | ({q["signs"]} if q["signs"] else set()) | {b[0] for b in q["bays"]} | {m[1] for m in q["models"] + q["marks"]}
        gone = sorted(g for g in need if not os.path.isfile(os.path.join(MODEL_DIR, g + ".glb")))
        ok("every model is made", not gone, "%d models" % len(need) if not gone else "missing %s" % gone)
        names = [p[0] for p in q["paint"]]
        ok("no two painted rectangles share a name", len(set(names)) == len(names), "%s" % sorted({n for n in names if names.count(n) > 1}) if len(set(names)) < len(names) else "%d" % len(names))
        ok("no more than 40 painted rectangles", len(q["paint"]) <= 40, "%d" % len(q["paint"]))
        if not BREAK and not gone:
            made.append((nm, q))
    for k, b in sorted(BLOCKS.items()):
        n, s = square("oxgate_main_%dn" % k), square("oxgate_main_%ds" % k)
        print("block %d, the two sides" % k)
        faced = lambda a, b, near: [round(x) for x in a if any(abs(x - y) < near for y in b)]
        trees = faced([t[0] for t in n["trees"]], [t[0] for t in s["trees"]], 3.0)
        cars = faced([c[0] for c in n["cars"] if abs(c[1]) > 40], [c[0] for c in s["cars"] if abs(c[1]) > 40], 3.0)
        ok("trees and parked cars are not in facing pairs", not trees and not cars, "nearest pairs over 3 m apart" if not trees and not cars else "trees at %s, cars at %s" % (trees, cars))
        if n["shops"] and s["shops"]:
            deep = lambda q, x: next(p["deep"] for p in q["shops"] if p["x0"] <= x < p["x1"] or p is q["shops"][-1])
            same = sum(deep(n, x + .5) == deep(s, x + .5) for x in range(-39, 39)) / 78.0
            ok("the backs are not the same line", same < .5, "as deep as the shop across the street along %d%% of the block" % round(100 * same))
        ok("not the same homes on both", [h[1] for h in n["homes"]] != [h[1] for h in s["homes"]], "%d buildings and %d" % (len(n["homes"]), len(s["homes"])))
    for nm, q in made if not bad else []:
        write(nm, q)
    print("OXGATE_MAIN: %s" % ("PASS (%d squares)" % len(SQUARES) if not bad else "FAIL (%s)" % "; ".join(sorted(set(bad)))))
    return not bad


def short():
    """The shops the kit has to build at another depth, or the other way round: [(model, metres)]."""
    return sorted({(s["model"], s["deep"]) for b in BLOCKS.values() for row in shops(b["MID"]).values() for s in row if s["deep"] != DEEP or s["model"].endswith("_k")})


if __name__ == "__main__":
    raise SystemExit(0 if check() else 1)
