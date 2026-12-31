#!/usr/bin/env python3
"""What the outer south-west makers share (docs/towns/sw_spec.md): a square held as data, written as a block scene,
and checked. tools/make_sw_site1.py, make_sw_site2.py and make_sw_rural.py each hold their own squares.

Block-local metres: x east, z south, from the square's middle; a square is 100 m, its lot ends 39 m out.
Square (i, j) runs x (i - 0.5) * 100 to (i + 0.5) * 100, and z the same with j.
"""
import json
import math
import os
import re
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
BLOCKS = os.path.join(ROOT, "mods", "base", "blocks")
MODELS = os.path.join(ROOT, "mods", "base", "models")
PROPS = os.path.join(ROOT, "mods", "base", "props")
MAP = os.path.join(ROOT, "mods", "base", "maps", "region.json")
LOT = 39.0
GRASS = (0.36, 0.45, 0.26)
GRAVEL = (0.62, 0.59, 0.53)
DIRT = (0.47, 0.42, 0.30)
ASPHALT = (0.24, 0.24, 0.25)
CONCRETE = (0.60, 0.59, 0.55)
STEEL = (0.45, 0.38, 0.33)          # rusted primer
YELLOW = (0.79, 0.62, 0.16)
# walaby's canon for the quadrant (docs/towns/sw_spec.md, 1.2). Words that may not appear in a name, a sign or a note.
BANNED = re.compile(r"\b(prison(ers?)?|jail|inmates?|guards?|warden|penitentiary|cows?|cattle|dairy|milk|cheese|creamery|metres?|"
                    r"kilometres?|colour|centre|harbour|petrol|storey|neighbour|lorry|lorries|car park)\b", re.I)


class Square:
    def __init__(self, prefix, i, j, title, ground=GRASS):
        self.i, self.j, self.title, self.ground = i, j, title, ground
        self.name = "%s_%d_%d" % (prefix, -i, j)
        self.models, self.paint, self.boxes, self.things, self.labels, self.scatter = [], [], [], [], [], []
        self.about = ""
        self.level = False                                  # one level pad: parts of one structure stay together
        self.more = {}                                      # block settings, e.g. {"roads": False}

    # a painted model; `pad` False lies on the ground as it is, a string levels it (shared by name)
    def model(self, node, g, x, z, yaw=0, pad=None, walk=False, y=0.0):
        self.models.append(dict(node=node, g=g, x=x, z=z, yaw=yaw, pad=pad or node.lower(), walk=walk, y=y))

    def rect(self, node, x0, z0, x1, z1, colour):
        self.paint.append((node, min(x0, x1), min(z0, z1), max(x0, x1), max(z0, z1), colour))

    # a box of the block's own: size (across, up, along), its middle at (x, y, z); pitch tips its +z end down
    def box(self, node, x, y, z, size, colour, yaw=0.0, pitch=0.0, solid=True, pad=False):
        self.boxes.append(dict(node=node, x=x, y=y, z=z, size=size, colour=colour, yaw=yaw, pitch=pitch, solid=solid, pad=pad))

    def thing(self, thing, x, z, yaw=0, y=None, colour=None, asleep=True):
        self.things.append(dict(thing=thing, x=x, z=z, yaw=yaw, y=y, colour=colour, asleep=asleep))

    def label(self, node, x, y, z, text, yaw=0, size=1.0):
        self.labels.append(dict(node=node, x=x, y=y, z=z, yaw=yaw, text=text, size=size))

    def trees(self, count, x0, z0, x1, z1, seed, clear=(), kind="mixed", height=(6.0, 10.0)):
        models = {"mixed": ["models/tree_oak.glb", "models/tree_oak.glb", "models/tree_poplar.glb"],
                  "oak": ["models/tree_oak.glb"], "pine": ["models/tree_pine.glb"]}[kind]
        leaves = ["#1e3c32", "#294835", "#31563e"] if kind == "pine" else ["#5a8a4c", "#66944f", "#4f7e45"]
        self.scatter.append({"models": models, "leaves": leaves, "height": list(height), "kind": "tree", "count": count,
                             "area": [x0, z0, x1, z1], "gap": 5.0, "seed": seed, "clear": [list(c) for c in clear]})


# ---- models -------------------------------------------------------------------------------------------------------------
_CACHE = {}


def glb(g):
    """(min xyz, max xyz, materials) of a model."""
    if g not in _CACHE:
        with open(os.path.join(MODELS, g + ".glb"), "rb") as f:
            d = f.read()
        n = struct.unpack("<I", d[12:16])[0]
        j = json.loads(d[20:20 + n])
        lo, hi = [1e9] * 3, [-1e9] * 3
        for me in j["meshes"]:
            for p in me["primitives"]:
                a = j["accessors"][p["attributes"]["POSITION"]]
                for k in range(3):
                    lo[k], hi[k] = min(lo[k], a["min"][k]), max(hi[k], a["max"][k])
        _CACHE[g] = (lo, hi, len(j.get("materials", [])))
    return _CACHE[g]


def turned(x0, z0, x1, z1, yaw):
    """A footprint about its own origin, turned by yaw degrees (Godot: +yaw takes +z towards +x)."""
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    pts = [(x * c + z * s, -x * s + z * c) for x in (x0, x1) for z in (z0, z1)]
    return (min(p[0] for p in pts), min(p[1] for p in pts), max(p[0] for p in pts), max(p[1] for p in pts))


def footprint_model(m):
    lo, hi, _ = glb(m["g"])
    b = turned(lo[0], lo[2], hi[0], hi[2], m["yaw"])
    return (b[0] + m["x"], b[1] + m["z"], b[2] + m["x"], b[3] + m["z"])


def footprint_box(b):
    sx, sy, sz = b["size"]
    half_z = sz / 2 * abs(math.cos(math.radians(b["pitch"]))) + sy / 2 * abs(math.sin(math.radians(b["pitch"])))
    r = turned(-sx / 2, -half_z, sx / 2, half_z, b["yaw"])
    return (r[0] + b["x"], r[1] + b["z"], r[2] + b["x"], r[3] + b["z"])


def prop(thing):
    name = thing.split(":", 1)[1]
    for folder in ("props", "vehicles"):
        p = os.path.join(ROOT, "mods", "base", folder, name + ".json")
        if os.path.exists(p):
            with open(p, encoding="utf-8") as f:
                d = json.load(f)
            if d.get("like") and not d.get("size") and not d.get("radius"):
                return prop("base:" + d["like"])
            return dict(d, _folder=folder)
    return None


def footprint_thing(t):
    d = prop(t["thing"])
    if d["_folder"] == "vehicles":
        w, h, l = 2.0, 1.4, 4.6
    elif "size" in d:
        w, h, l = d["size"]
    else:
        r = d.get("radius", 0.3)
        w, h, l = 2 * r, d.get("height", 2 * r), 2 * r
    r = turned(-w / 2, -l / 2, w / 2, l / 2, t["yaw"])
    return (r[0] + t["x"], r[1] + t["z"], r[2] + t["x"], r[3] + t["z"])


def thing_height(t):
    d = prop(t["thing"])
    if d["_folder"] == "vehicles":
        return 0.3
    if "size" in d:
        return d["size"][1] / 2 + 0.03
    return d.get("height", 2 * d.get("radius", 0.3)) / 2 + 0.03


# ---- the scene ----------------------------------------------------------------------------------------------------------
def num(v):
    s = "%.4f" % v
    s = s.rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def xform(x, y, z, yaw=0.0, pitch=0.0):
    a, b = math.radians(yaw), math.radians(pitch)
    ry = ((math.cos(a), 0, math.sin(a)), (0, 1, 0), (-math.sin(a), 0, math.cos(a)))
    rx = ((1, 0, 0), (0, math.cos(b), -math.sin(b)), (0, math.sin(b), math.cos(b)))
    m = [sum(ry[i][k] * rx[k][j] for k in range(3)) for i in range(3) for j in range(3)]
    return "Transform3D(%s)" % ", ".join(num(v) for v in m + [x, y, z])


def colour(c, a=1):
    return "Color(%s, %s, %s, %s)" % (num(c[0]), num(c[1]), num(c[2]), num(a))


def scene(sq, script):
    models = sorted({m["g"] for m in sq.models})
    out = ['[gd_scene format=3]', '',
           '[ext_resource type="Script" path="res://core/blocks/block.gd" id="block"]',
           '[ext_resource type="Script" path="res://core/blocks/paint.gd" id="paint"]',
           '[ext_resource type="Script" path="res://core/blocks/spawn.gd" id="spawn"]']
    out += ['[ext_resource type="PackedScene" path="res://mods/base/models/%s.glb" id="%s"]' % (g, g) for g in models]
    mats, shapes = {}, {}
    for b in sq.boxes:
        key = colour(b["colour"])
        mats.setdefault(key, "m%d" % len(mats))
        shapes.setdefault(tuple(b["size"]), "s%d" % len(shapes))
    for key, mid in mats.items():
        out += ['', '[sub_resource type="StandardMaterial3D" id="%s"]' % mid, 'albedo_color = %s' % key, 'roughness = 0.9']
    used = {}
    for b in sq.boxes:
        used.setdefault((tuple(b["size"]), colour(b["colour"])), "b%d" % len(used))
    for (size, key), bid in used.items():
        out += ['', '[sub_resource type="BoxMesh" id="%s"]' % bid, 'material = SubResource("%s")' % mats[key],
                'size = Vector3(%s)' % ", ".join(num(v) for v in size)]
    for size, sid in shapes.items():
        out += ['', '[sub_resource type="BoxShape3D" id="%s"]' % sid, 'size = Vector3(%s)' % ", ".join(num(v) for v in size)]
    more = dict({"street_mix": False}, **sq.more)
    if sq.scatter:
        more["scatter"] = sq.scatter
    out += ['', '[node name="%s" type="Node3D"]' % sq.name, 'script = ExtResource("block")', 'title = "%s"' % sq.title,
            'ground_color = %s' % colour(sq.ground)] + (['level = true'] if sq.level else []) + ['more = %s' % json.dumps(more),
            'metadata/_about = "Outer south-west (docs/towns/sw_spec.md). Written by %s: do not edit by hand."' % script, '']
    if sq.paint:
        out += ['[node name="Paint" type="Node3D" parent="."]', '']
        for n, x0, z0, x1, z1, c in sq.paint:
            out += ['[node name="%s" type="Node3D" parent="Paint"]' % n,
                    'transform = ' + xform((x0 + x1) / 2, 0, (z0 + z1) / 2),
                    'script = ExtResource("paint")', 'size = Vector2(%s, %s)' % (num(x1 - x0), num(z1 - z0)),
                    'color = %s' % colour(c), '']
    if sq.models:
        out += ['[node name="Buildings" type="Node3D" parent="."]', '']
        for m in sq.models:
            lo, hi, _ = glb(m["g"])
            out += ['[node name="%s" parent="Buildings" instance=ExtResource("%s")]' % (m["node"], m["g"]),
                    'transform = ' + xform(m["x"], m["y"], m["z"], m["yaw"])]
            if m["pad"] is False or m["pad"] == "none":
                out.append('metadata/pad = false')
            else:
                out += ['metadata/pad = "%s"' % m["pad"], 'metadata/height = %s' % num(hi[1])]
            if m["walk"]:
                out.append('metadata/walk_in = true')
            out.append('')
    for b in sq.boxes:
        bid = used[(tuple(b["size"]), colour(b["colour"]))]
        at = xform(b["x"], b["y"], b["z"], b["yaw"], b["pitch"])
        out += ['[node name="%s" type="StaticBody3D" parent="."]' % b["node"], 'transform = ' + at]
        out.append('metadata/pad = %s' % ('"%s"' % b["pad"] if b["pad"] else "false"))
        out += ['', '[node name="Mesh" type="MeshInstance3D" parent="%s"]' % b["node"], 'mesh = SubResource("%s")' % bid, '']
        if b["solid"]:
            out += ['[node name="Shape" type="CollisionShape3D" parent="%s"]' % b["node"],
                    'shape = SubResource("%s")' % shapes[tuple(b["size"])], '']
    for l in sq.labels:
        out += ['[node name="%s" type="Label3D" parent="."]' % l["node"], 'transform = ' + xform(l["x"], l["y"], l["z"], l["yaw"]),
                'metadata/pad = false', 'pixel_size = %s' % num(0.012 * l["size"]), 'text = "%s"' % l["text"],
                'font_size = 64', 'outline_size = 12', '']
    if sq.things:
        out += ['[node name="Things" type="Node3D" parent="."]', '']
        for k, t in enumerate(sq.things):
            y = thing_height(t) if t["y"] is None else t["y"]
            out += ['[node name="Thing%d" type="Node3D" parent="Things"]' % (k + 1),
                    'transform = ' + xform(t["x"], y, t["z"], t["yaw"]), 'script = ExtResource("spawn")',
                    'thing = "%s"' % t["thing"]]
            if t["colour"]:
                out += ['use_color = true', 'color = %s' % colour(t["colour"])]
            if not t["asleep"]:
                out.append('asleep = false')
            out.append('')
    return "\n".join(out)


# ---- the checks ---------------------------------------------------------------------------------------------------------
def hit(a, b, by=0.05):
    return min(a[2], b[2]) - max(a[0], b[0]) > by and min(a[3], b[3]) - max(a[1], b[1]) > by


def checks(squares, box, roads, ok, plain=()):
    """The checks every SW site shares. box: (i0, j0, i1, j1) the site's locked footprint; plain: models that may
    stand unpainted (props only). ok(name, good, note)."""
    ok("squares are inside the locked footprint", all(box[0] <= s.i <= box[2] and box[1] <= s.j <= box[3] for s in squares),
       "%d squares" % len(squares))
    ok("no square listed twice", len({(s.i, s.j) for s in squares}) == len(squares), "")
    missing = sorted({m["g"] for s in squares for m in s.models if not os.path.exists(os.path.join(MODELS, m["g"] + ".glb"))})
    ok("every model exists", not missing, ", ".join(missing))
    if missing:
        return
    unpainted = sorted({m["g"] for s in squares for m in s.models if "_painted" not in m["g"] and m["g"] not in plain})
    ok("every building is a painted model", not unpainted, ", ".join(unpainted))
    mats = sorted({m["g"] for s in squares for m in s.models if "_painted" in m["g"] and glb(m["g"])[2] > 2})
    ok("painted models keep to one or two materials", not mats, ", ".join(mats))
    for s in squares:
        solid = [(m["node"], footprint_model(m)) for m in s.models if m["pad"] not in (False, "none") and "canopy" not in m["g"]]   # (a canopy is driven under)
        boxes = [(b["node"], footprint_box(b)) for b in s.boxes if b["solid"] and b["size"][1] > 0.6 and b["y"] - b["size"][1] / 2 < 2.0]
        things = [("%s %d" % (t["thing"], k), footprint_thing(t)) for k, t in enumerate(s.things)]
        flat = [(m["node"], footprint_model(m)) for m in s.models if m["pad"] is False]
        every = solid + boxes + flat
        out = [n for n, f in every + things if max(-f[0], -f[1], f[2], f[3]) > LOT + 0.4]
        ok("%s: all inside its lot" % s.name, not out, ", ".join(out[:4]))
        # boxes that are one structure (the same name before the last _) may meet one another
        kin = lambda n: n.rsplit("_", 1)[0]
        into = [(a[0], b[0]) for i, a in enumerate(solid + boxes) for b in (solid + boxes)[i + 1:] if hit(a[1], b[1]) and kin(a[0]) != kin(b[0])]
        ok("%s: nothing stands in anything else" % s.name, not into, str(into[:4]) if into else "")
        stuck = [(n, o) for n, f in things for o, g in solid + boxes if hit(f, g)]
        ok("%s: no prop or car stands inside a solid" % s.name, not stuck, str(stuck[:4]) if stuck else "")
        words = [s.title, s.about] + [l["text"] for l in s.labels]
        bad = [w for w in words if BANNED.search(w)]
        ok("%s: words keep the canon" % s.name, not bad, "; ".join(bad))
        unknown = [t["thing"] for t in s.things if prop(t["thing"]) is None]
        ok("%s: every prop and car exists" % s.name, not unknown, ", ".join(unknown))
        names = [p[0] for p in s.paint] + [b["node"] for b in s.boxes] + [m["node"] for m in s.models] + [l["node"] for l in s.labels]
        dup = sorted({n for n in names if names.count(n) > 1})
        ok("%s: every node named apart" % s.name, not dup, ", ".join(dup[:4]))


def run(tag, script, squares, box, roads, extra=None, plain=()):
    """Checks, then writes (all or nothing) and checks the map's cells. Returns the exit status."""
    argv = sys.argv[1:]
    brk = next((a.split("=", 1)[1] for a in argv if a.startswith("--break=")), "")
    only_check = "--check" in argv or bool(brk)
    bad = []

    def ok(name, good, note=""):
        if not good:
            bad.append(name)
            print("  %-48s FAIL  %s" % (name, note))
    if brk == "overlap":
        for n in ("Brokena_1", "Brokenb_1"):
            squares[0].box(n, 0.0, 1.0, 0.0, (4.0, 2.0, 4.0), STEEL)
    elif brk == "words":
        squares[0].label("Broken", 0, 2, 0, "Old Prison Jail")
    elif brk == "outside":
        squares[0].thing("base:crate", 60.0, 0.0)
    checks(squares, box, roads, ok, plain)
    if extra:
        extra(ok)
    texts = {} if bad else {s.name: scene(s, script) for s in squares}
    if not bad:
        if only_check:
            stale = [n for n, t in texts.items() if not os.path.exists(os.path.join(BLOCKS, n + ".tscn"))
                     or open(os.path.join(BLOCKS, n + ".tscn"), encoding="utf-8").read() != t]
            ok("the committed scenes are what this writes", not stale, ", ".join(stale[:4]))
        else:
            for n, t in texts.items():
                with open(os.path.join(BLOCKS, n + ".tscn"), "w", encoding="utf-8", newline="\n") as f:
                    f.write(t)
        with open(MAP, encoding="utf-8") as f:
            region = json.load(f)
        there = {tuple(c["at"]): c["block"] for c in region["cells"] if "at" in c}
        off = [s.name for s in squares if there.get((s.i, s.j)) != "base:" + s.name]
        if only_check:
            ok("the map has these squares", not off, "run tools/make_region.py: %s" % ", ".join(off[:4]))
            gone = [r for r in roads if r not in region["main_roads"]]
            ok("the map has these streets", not gone, "run tools/make_region.py")
        elif off:
            print("  note: %d squares are not on the map yet: run tools/make_region.py" % len(off))
    models = sum(len(s.models) for s in squares)
    print("%s: %s (%d squares, %d models, %d solid boxes, %d props and cars)%s" % (
        tag, "FAIL" if bad else "PASS", len(squares), models, sum(len(s.boxes) for s in squares),
        sum(len(s.things) for s in squares), "".join("\n  " + b for b in bad[:8])))
    return 1 if bad else 0
