"""Eastfield Row: one old shops square of the city ([9, -3], beside the Mega Mart) rebuilt with the painted buildings, as a sample.

The old square is mods/base/blocks/shops.json: twelve boxes in flat colours round a car park, the same on 85 squares. This one has
fronts on both its streets, a car court behind them with two ways in, and no two buildings alike. Nothing else on the map changes.

    python tools/make_eastfield_row.py               writes mods/base/blocks/eastfield_row.tscn, then checks it: EASTFIELD_ROW: PASS or FAIL
    --break=overlap | plain | twin | closed | lamp        made faults, each must FAIL (nothing is written)

The names over the shops are lettered by art/eastfield_row_signs.py, which reads this file. South is +z; the lot is 39 m each way.
"""
import json
import math
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "mods", "base", "blocks")
MODELS = os.path.join(HERE, "..", "mods", "base", "models")
ARG = lambda n, d="": next((a.split("=", 1)[1] for a in sys.argv[1:] if a.startswith("--%s=" % n)), d)
BREAK = ARG("break")
NAME, AT, LOT, KERB = "eastfield_row", (9, -3), 39.0, 43.0
KIT = "kit_shopfront_"
ASPHALT, WALK, LINE, GREEN = "Color(0.2, 0.2, 0.21, 1)", "Color(0.53, 0.52, 0.49, 1)", "Color(0.8, 0.79, 0.74, 1)", "Color(0.34, 0.4, 0.25, 1)"
GATES = {"s": (10.5, 17.5), "n": (15.5, 22.5)}              # the two ways in for cars, along x
TALL = {"narrow": 8.8, "narrow_b": 11.0, "narrow_c": 9.2, "narrow_d": 5.4, "narrow_e": 12.0, "narrow_f": 8.5, "wide": 13.2, "wide_b": 14.1, "wide_c": 9.1, "wide_d": 9.5, "wide_e": 12.5,
        "corner": 17.3, "corner_b": 17.4, "corner_b_k": 17.4, "corner_w": 15.6}
# side of the block, kit, how deep, its west wall, its east wall, name | style | line of trade | picture | board over the walk | name before it
SHOPS = [
    ("s", "corner_b_k", 30, -39.0, -24.0, "Eastfield Hardware", "painted:slab | One of each, somewhere | wrench"),
    ("s", "narrow_c", 20, -24.0, -16.5, "Platform Shoes", "script || shoe | -"),
    ("s", "wide", 25, -16.5, -4.5, "Lost Property", "painted:casual | If it is yours, it is half price | hat"),
    ("s", "narrow_b", 20, -4.5, 3.0, "Timetable Books", "gilt | Nothing is on time | book | Books"),
    ("s", "narrow_d", 20, 3.0, 10.5, "Last Train Pizza", "box | Till it has gone | slice"),
    ("s", "wide_b", 25, 17.5, 29.5, "Junction Furniture", "raised:slab | Change here for sofas | chair"),
    ("s", "narrow", 20, 29.5, 37.0, "Buffer Stop Barbers", "gilt:slab || scissors | -"),
    ("n", "corner_w", 30, 24.0, 39.0, "The Signal Box", "deco | Bar. Green means go | mug | Bar"),
    ("n", "wide_d", 30, 3.0, 15.0, "Sleeper Mattress", "painted:poster | Tested daily by staff | clock"),
    ("n", "narrow_f", 30, -4.5, 3.0, "Whistle Stop Lunch", "deco | Eggs all day | cup | Eat"),
    ("n", "wide_e", 30, -16.5, -4.5, "Left Luggage", "gilt:roman | Left since 1911 | key"),
    ("n", "narrow_e", 30, -24.0, -16.5, "Conductor Uniforms", "painted:gothic || button"),
    ("n", "corner", 30, -39.0, -24.0, "Eastfield Pharmacy", "raised | Prescriptions | mortar | -"),
]
TREE_KINDS = ("tree_street_painted", "tree_street_painted_b")     # the tall one, and the lopsided one where h is under 6.7
TREES = [(-20.2, 42.2, 6.4), (-2.0, 42.2, 7.0), (22.0, 42.2, 5.6), (-9.0, -42.2, 6.8), (8.0, -42.2, 5.8), (42.2, -2.0, 7.2), (42.2, 20.0, 6.0), (-42.2, 1.5, 7.4), (-34.6, 0.4, 9.0), (36.0, 1.0, 8.4)]
CORNER_DOORS = {"corner_b_k", "corner_w"}                 # the kits whose door is cut across the corner: a street lamp there stands in its way
DARK = ["sw", "ne"]                                       # the street lamps left out, by corner of the block
CARS = [("base:sedan", -14.0, 15.6, "n", "Color(0.33, 0.13, 0.12, 1)"), ("base:pickup", -2.9, 15.4, "s", "Color(0.62, 0.58, 0.48, 1)"), ("base:sedan", 21.9, -4.2, "s", "Color(0.16, 0.24, 0.34, 1)"), ("base:van", 33.0, 15.0, "n", "Color(0.75, 0.73, 0.68, 1)")]
FACES = {"s": "Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, %s, %s, %s)", "n": "Transform3D(-1, 0, 0, 0, 1, 0, 0, 0, -1, %s, %s, %s)", "e": "Transform3D(0, 0, 1, 0, 1, 0, -1, 0, 0, %s, %s, %s)", "w": "Transform3D(0, 0, -1, 0, 1, 0, 1, 0, 0, %s, %s, %s)"}
put = lambda f, x, z, y=0: "transform = " + FACES[f] % (round(x, 2), y, round(z, 2))


def model_of(kit, deep):
    return KIT + kit + ("_%d" % deep if deep != 30 else "") + "_painted_glass"


def rows():
    """The shops, a side at a time, as art/oxgate_main_signs.py wants them (west to east)."""
    for side in "sn":
        yield "eastfield_row_signs_" + side, [{"no": 9000 + k, "model": KIT + kit, "deep": deep, "x0": a, "x1": b, "name": name, "sign": sign, "trade": "shop"}
                                             for k, (s, kit, deep, a, b, name, sign) in enumerate(SHOPS) if s == side], side == "n"


def document(path):
    with open(path, "rb") as f:
        head = f.read(20)
        return json.loads(f.read(struct.unpack("<I", head[12:16])[0]))


def paint():
    """The ground: the court, its bays, the ways in and the walks between. [(name, x0, z0, x1, z1, colour, stripes)]"""
    (a, b), (c, d) = GATES["s"], GATES["n"]
    return [("Court", -38.5, -8.6, 38.5, 8.6, ASPHALT, None), ("CourtSouth", -23.6, 8.6, 38.5, 18.6, ASPHALT, None),
            ("WayInSouth", a, 8.6, b, KERB, ASPHALT, None), ("WayInNorth", c, -KERB, d, -8.6, ASPHALT, None),
            ("BaysWest", -23.0, 13.0, -4.6, 18.2, LINE, (2.6, 0.11)), ("BaysEast", 18.6, 13.0, 36.8, 18.2, LINE, (2.6, 0.11)),
            ("GreenWest", -38.6, -3.4, -31.5, 4.2, GREEN, None), ("GreenEast", 32.6, -3.2, 38.6, 5.2, GREEN, None)]


def write():
    glbs = sorted({model_of(k, d) for _, k, d, *_ in SHOPS} | {"eastfield_row_signs_s", "eastfield_row_signs_n", "kit_dumpster_pen_painted", *TREE_KINDS})
    more = {"street_things": [["base:bench", -11.0, 41.6, 180], ["base:bin", -13.0, 41.8, 0], ["base:bench", -12.0, -41.6, 0], ["base:bin", 24.2, 41.8, 0], ["base:hydrant", 19.2, 42.3, 0]], "street_mix": False, "lamps_out": DARK}
    o = ["[gd_scene format=3]", ""] + ['[ext_resource type="Script" path="res://core/blocks/%s.gd" id="%s"]' % (s, s) for s in ("block", "paint", "spawn", "lamp")]
    o += ['[ext_resource type="PackedScene" path="res://mods/base/models/%s.glb" id="%s"]' % (g, g) for g in glbs]
    o += ["", '[node name="%s" type="Node3D"]' % NAME, 'script = ExtResource("block")', 'title = "Eastfield Row"', "ground_color = Color(0.42, 0.41, 0.39, 1)", "more = " + json.dumps(more),
          'metadata/_about = "Written by tools/make_eastfield_row.py: do not edit by hand."', "", '[node name="Paint" type="Node3D" parent="."]', ""]
    for n, x0, z0, x1, z1, c, st in paint():
        o += ['[node name="%s" type="Node3D" parent="Paint"]' % n, put("s", (x0 + x1) / 2, (z0 + z1) / 2), 'script = ExtResource("paint")', "size = Vector2(%s, %s)" % (round(x1 - x0, 2), round(z1 - z0, 2)), "color = " + c] + (["stripes = %s" % st[0], "stripe_width = %s" % st[1]] if st else []) + [""]
    o += ['[node name="Buildings" type="Node3D" parent="."]', ""]
    for k, (side, kit, deep, a, b, name, _) in enumerate(SHOPS):
        o += ['[node name="Shop%d" parent="Buildings" instance=ExtResource("%s")]' % (k + 1, model_of(kit, deep)), put(side, (a + b) / 2, (LOT - deep / 2) * (1 if side == "s" else -1)),
              'metadata/pad = "shops"', "metadata/height = %s" % TALL[kit], "metadata/walk_in = true", "metadata/front = %s" % (deep / 2), "metadata/about = %s" % json.dumps(name), ""]
    for side, z in (("s", LOT), ("n", -LOT)):
        o += ['[node name="Signs%s" parent="Buildings" instance=ExtResource("eastfield_row_signs_%s")]' % (side.upper(), side), put(side, 0, z), "metadata/pad = false", ""]
    for k, (x, z, f) in enumerate([(-7.6, -6.6, "s"), (6.8, 11.0, "n")]):
        o += ['[node name="Bins%d" parent="Buildings" instance=ExtResource("kit_dumpster_pen_painted")]' % (k + 1), put(f, x, z), "metadata/pad = false", ""]
    for k, (x, z, h) in enumerate(TREES):                    # (no two turned alike)
        turn = math.radians(47 * k + 11)
        c, n = round(math.cos(turn), 4), round(math.sin(turn), 4)
        o += ['[node name="Tree%d" parent="Buildings" instance=ExtResource("%s")]' % (k + 1, TREE_KINDS[h < 6.7]),
              "transform = Transform3D(%s, 0, %s, 0, 1, 0, %s, 0, %s, %s, 0, %s)" % (c, n, -n, c, x, z), "metadata/pad = false", ""]
    o += ['[node name="Lamps" type="Node3D" parent="."]', ""]
    for k, (x, z, f) in enumerate([(-27.0, 6.9, "n"), (2.0, 7.4, "n"), (28.0, -6.9, "s")]):
        o += ['[node name="Lamp%d" type="Node3D" parent="Lamps"]' % (k + 1), put(f, x, z), 'script = ExtResource("lamp")', ""]
    o += ['[node name="Vehicles" type="Node3D" parent="."]', ""]
    for k, (thing, x, z, f, c) in enumerate(CARS):
        o += ['[node name="Car%d" type="Node3D" parent="Vehicles"]' % (k + 1), put(f, x, z, 0.3), 'script = ExtResource("spawn")', 'thing = "%s"' % thing, "use_color = true", "color = " + c, ""]
    with open(os.path.join(OUT, NAME + ".tscn"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(o))


def check():
    bad = []

    def ok(name, good, note=""):
        print("  %-52s %s  %s" % (name, "pass" if good else "FAIL", note))
        if not good:
            bad.append(name)
    boxes = [(n, a, LOT - d, b, LOT) if s == "s" else (n, a, -LOT, b, -LOT + d) for s, _, d, a, b, n, _ in SHOPS]
    if BREAK == "overlap":
        boxes[1] = (boxes[1][0], boxes[1][1] - 2, *boxes[1][2:])
    meet = [(p[0], q[0]) for i, p in enumerate(boxes) for q in boxes[i + 1:] if min(p[3], q[3]) - max(p[1], q[1]) > .05 and min(p[4], q[4]) - max(p[2], q[2]) > .05]
    ok("no two shops stand in one place", not meet, str(meet or len(boxes)))
    images = {g: len(document(os.path.join(MODELS, g + ".glb")).get("images", [])) for g in {model_of(k, d) for _, k, d, *_ in SHOPS} | {"eastfield_row_signs_s", "eastfield_row_signs_n"}}
    if BREAK == "plain":
        images["kit_shopfront_wide"] = 0
    ok("every building is a painted one", all(images.values()), ", ".join(g for g, n in images.items() if not n) or "%d models" % len(images))
    kits = [k for _, k, *_ in SHOPS] + (["wide"] if BREAK == "twin" else [])
    ok("no two shops alike", len(set(kits)) == len(kits), "%d kinds" % len(set(kits)))
    doors = {s + ("w" if a == -LOT else "e") for s, k, _, a, _, _, _ in SHOPS if k in CORNER_DOORS}
    lit = doors - set([] if BREAK == "lamp" else DARK)
    ok("no street lamp in front of a corner door", len(doors) == 2 and not lit, ", ".join(sorted(lit)) or "%d corner doors" % len(doors))
    gates = dict(GATES, s=(10.5, 11.0)) if BREAK == "closed" else GATES
    for s, (a, b) in gates.items():
        free = [n for n, x0, z0, x1, z1 in boxes if (z0 > 0) == (s == "s") and min(b, x1) - max(a, x0) > .05]
        stood = [x for x, z, _ in TREES if (z > 0) == (s == "s") and abs(z) > 40 and a - 1 < x < b + 1]
        ok("a car can drive in from the %s" % {"s": "south", "n": "north"}[s], b - a >= 6.0 and not free and not stood, "%.1f m wide %s" % (b - a, free + stood or ""))
    return bad


if __name__ == "__main__":
    wrong = check()
    if not wrong and not BREAK:
        write()
    print("EASTFIELD_ROW: " + ("FAIL" if wrong else "PASS"))
    sys.exit(1 if wrong else 0)
