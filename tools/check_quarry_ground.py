"""Does every piece of Stanehollow's pit stand on its ground? (pool P40; DEVLOG Windows 115)

    python tools/check_quarry_ground.py [--map=mods/base/maps/region.json] [--break=lift|belt|water]
                                        [--list] [--blocks=DIR]

In the game each piece of a block scene is stood on the land at its own zero (core/city.gd,
_stand_pieces): its zero touches the ground and the rest of it goes where the model puts it. On
the Old Hole's benches and faces the ground under a piece is not level, so a piece near a face can
hang its far side in the air over the level below (floating) or push it into the face above
(buried). This reads each quarry block scene, finds every model's feet in its .glb (its vertices
within FEET m of its lowest, one a half-metre cell), and works out the land under each from the
map's earthwork record, the same way tools/check_earth.py does (the corner heights, then each
level's cut). A scene's basis is read by rows, as the scene file writes it.

  G1 floating: no piece's foot stands more than FLOAT m over the ground under it (a piece meant
     to hang out over a face, as the Leap's ledge, is in REACH);
  G2 buried:   no piece's foot is more than BURY m under the ground, unless it is a piece the
     game levels the ground for (3 m or more across, without "pad": false) or one in SPAN;
  G3 belts:    every rail a person grinds (a piece's "grind" lines) clears the ground by the depth
     of the truss hung under it (TRUSS m): a conveyor's belt does not run into a bench's lip;
  G4 water:    the Sump's water (the map's "waters" entry over the hole) covers every part of the
     pit's floor that is lower than the water: no dry hollow below the water's height, and no
     water drawn where the ground of a cell it covers lies lower than the water outside the pit.

Points within a ramp's width of a ramp's run are not judged (the ramp shapes the ground there, and
the slip and the drowned lorry sit on one on purpose). Ends QUARRY_GROUND: PASS or FAIL.
--break=lift raises the crusher 2 m off its zero (G1 must FAIL); --break=belt lowers every grind
line to the old conveyor's tail, 1.0 m up (G3 must FAIL); --break=water shrinks the water to two
cells (G4 must FAIL). --list prints every piece's numbers; --blocks=DIR reads the scenes from
another folder (an older version of them, to see what a change mended).
"""
import json
import math
import os
import re
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
sys.path.insert(0, HERE)
import check_earth as E

FLOAT = 0.6          # metres a footprint point may stand over the ground (a hand's breadth and a bit)
BURY = 1.5           # metres the ground may rise into a piece (a foot sinks into a scree bank)
REACH = {"Ledge"}    # pieces made to stand out over a face
PARTS = {"quarry_jib"}   # a machine's part placed beside its machine, not under it (the derrick's jib on its
                         # mast, Windows 121): carried, like a piece under another model
SPAN = {"ConveyorFoot"}   # pieces whose far end stands on a higher level, its legs drawn down to the zero's
                     # level and so into the ground there, unseen (the conveyor's transfer tower on the rim)
TRUSS = 1.7          # metres under a grind rail that its truss takes up (art/quarry_pit.py: rail 0.9 over
                     # the belt, chords 0.6 under it and 0.25 deep)
FEET = 0.3           # a model's feet: its vertices this close to its lowest


def glb_bounds(path, cache={}):
    """The model's box in its own metres: (min x, min y, min z, max x, max y, max z)."""
    if path in cache:
        return cache[path]
    with open(path, "rb") as f:
        data = f.read()
    n = struct.unpack_from("<I", data, 12)[0]
    g = json.loads(data[20:20 + n])
    lo, hi = [1e9] * 3, [-1e9] * 3

    def mat(node):
        if "matrix" in node:
            m = node["matrix"]
            return [[m[0], m[4], m[8], m[12]], [m[1], m[5], m[9], m[13]], [m[2], m[6], m[10], m[14]]]
        t = node.get("translation", [0, 0, 0])
        x, y, z, w = node.get("rotation", [0, 0, 0, 1])
        s = node.get("scale", [1, 1, 1])
        r = [[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
             [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
             [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]
        return [[r[i][0] * s[0], r[i][1] * s[1], r[i][2] * s[2], t[i]] for i in range(3)]

    def mul(a, b):
        return [[sum(a[i][k] * (b[k][j] if k < 3 else 0) for k in range(3)) + (a[i][3] if j == 3 else 0)
                 for j in range(4)] for i in range(3)]

    off = 20 + n
    blen, btype = struct.unpack_from("<II", data, off)
    bin_ = data[off + 8:off + 8 + blen] if btype == 0x004E4942 else b""
    verts = []

    def walk(i, parent):
        node = g["nodes"][i]
        m = mul(parent, mat(node))
        if "mesh" in node:
            for prim in g["meshes"][node["mesh"]]["primitives"]:
                acc = g["accessors"][prim["attributes"]["POSITION"]]
                bv = g["bufferViews"][acc["bufferView"]]
                start = bv.get("byteOffset", 0) + acc.get("byteOffset", 0)
                stride = bv.get("byteStride", 12)
                for q in range(acc["count"]):
                    cx, cy, cz = struct.unpack_from("<fff", bin_, start + q * stride)
                    p = [m[r][0] * cx + m[r][1] * cy + m[r][2] * cz + m[r][3] for r in range(3)]
                    verts.append(p)
                    for k in range(3):
                        lo[k] = min(lo[k], p[k])
                        hi[k] = max(hi[k], p[k])
        for c in node.get("children", []):
            walk(c, m)

    one = [[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0]]
    scene = g["scenes"][g.get("scene", 0)]
    for i in scene["nodes"]:
        walk(i, one)
    # the feet: every vertex within FEET m of the model's lowest, thinned to one a 0.5 m cell
    feet, seen = [], set()
    for p in verts:
        if p[1] <= lo[1] + FEET:
            key = (round(p[0] * 2), round(p[2] * 2))
            if key not in seen:
                seen.add(key)
                feet.append(p)
    cache[path] = ((lo[0], lo[1], lo[2], hi[0], hi[1], hi[2]), feet)
    return cache[path]


def compose(p, c):
    """The child's place in its parent's parent: both as a .tscn writes them (the basis by rows,
    then the origin), the parent's basis times the child's, the parent's basis on the child's origin."""
    m = [[sum(p[3 * r + k] * c[3 * k + col] for k in range(3)) for col in range(3)] for r in range(3)]
    o = [sum(p[3 * r + k] * c[9 + k] for k in range(3)) + p[9 + r] for r in range(3)]
    return m[0] + m[1] + m[2] + o


def scene_pieces(path):
    """Each model instance in a block scene: (name, glb path, basis rows and origin, pad, grind lines,
    carried: under another model, so standing on it and not on the land)."""
    text = open(path, encoding="utf-8").read()
    res = dict((m.group(2), m.group(1)) for m in re.finditer(
        r'\[ext_resource type="PackedScene" path="res://([^"]+\.glb)" id="([^"]+)"\]', text))
    out = []
    parents = {".": None}
    models = set()     # nodes that are a model: a piece under one is carried by it (P77)
    for block in re.split(r"\n(?=\[node )", text):
        h = re.match(r'\[node name="([^"]+)"(?: type="[^"]+")?(?: parent="([^"]+)")?(?: instance=ExtResource\("([^"]+)"\))?', block)
        if not h:
            continue
        name, parent, inst = h.group(1), h.group(2), h.group(3)
        t = re.search(r"transform = Transform3D\(([^)]+)\)", block)
        v = [float(x) for x in t.group(1).split(",")] if t else [1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0]
        if parent not in (None, ".") and parent in parents and parents[parent] is not None:
            # a moved parent (Windows 121 put the quarry's machines under one, P77): its move is put
            # on the child, so v is the piece's place in the block, as for a child of the root
            v = compose(parents[parent], v)
        key = name if parent in (None,) else (name if parent == "." else parent + "/" + name)
        parents[key] = v
        carried = parent in models or name in PARTS
        if inst or carried:
            models.add(key)
        if inst and inst in res:
            pad = "metadata/pad = false" not in block
            grind = []
            gm = re.search(r"metadata/grind = (\[.*\])", block)
            if gm:
                for line in re.findall(r"\[(Vector3\([^\]]+)\]", gm.group(1)[1:-1]):
                    grind.append([tuple(float(x) for x in q.split(",")) for q in re.findall(r"Vector3\(([^)]+)\)", line)])
            out.append((name, os.path.join(ROOT, res[inst]), v, pad, grind, carried))
    return out


def main():
    args = sys.argv[1:]
    mp = next((a.split("=", 1)[1] for a in args if a.startswith("--map=")), os.path.join(ROOT, "mods/base/maps/region.json"))
    brk = next((a.split("=", 1)[1] for a in args if a.startswith("--break=")), "")
    listing = "--list" in args
    blocks = next((a.split("=", 1)[1] for a in args if a.startswith("--blocks=")), os.path.join(ROOT, "mods/base/blocks"))
    m = json.load(open(mp))
    land = E.Land(m)
    cell = float(m.get("cell_size", 100))
    e = next(w for w in m["earthworks"] if w["name"] == "stanehollow_quarry")
    levels = len(e["levels"])
    ramps = e.get("ramps", [])

    def ground(p):
        return E.shaped(land, e, p, levels)

    def on_ramp(p):
        for r in ramps:
            run = r["run"]
            for a, b in zip(run, run[1:]):
                if E.seg_dist(p, (a[0], a[1]), (b[0], b[1])) < float(r.get("width", 10)) * 0.5 + 2.0:
                    return True
        return False

    faults = {"G1": [], "G2": [], "G3": [], "G4": []}
    parts = 0
    rails = 0
    least_rail = (1e9, "")
    worst = {"G1": (0.0, ""), "G2": (0.0, "")}
    count = 0
    for c in m["cells"]:
        blk = str(c.get("block", ""))
        if not blk.startswith("base:quarry_"):
            continue
        name = blk.split(":", 1)[1]
        k = c["at"]
        ox, oz = k[0] * cell, k[1] * cell
        for pname, glb, v, pad, grind, carried in scene_pieces(os.path.join(blocks, name + ".tscn")):
            if carried:     # a machine's part (a roller, a jib, a hook): it stands on its machine, not the land
                parts += 1
                continue
            (x0, y0, z0, x1, y1, z1), feet = glb_bounds(glb)
            px, py, pz = v[9], v[10], v[11]
            if brk == "lift" and name == "quarry_crusher" and pname == "Crusher":
                py += 2.0
            zero = (ox + px, oz + pz)
            if on_ramp(zero):
                continue
            base = ground(zero) + py
            across = max(x1 - x0, z1 - z0)
            levelled = pad and across >= 3.0
            hang, bury, at_h, at_b = 0.0, 0.0, None, None
            for lx, ly, lz in feet:
                # a scene file writes the basis by rows (tools/make_quarry_pit.py, yaw)
                wx = ox + px + v[0] * lx + v[1] * ly + v[2] * lz
                wy = base + v[3] * lx + v[4] * ly + v[5] * lz
                wz = oz + pz + v[6] * lx + v[7] * ly + v[8] * lz
                if on_ramp((wx, wz)):
                    continue
                g = ground((wx, wz))
                if wy - g > hang:
                    hang, at_h = wy - g, (wx, wz)
                if g - wy > bury:
                    bury, at_b = g - wy, (wx, wz)
            for line in grind:
                for a, b in zip(line, line[1:]):
                    steps = max(2, int(math.hypot(b[0] - a[0], b[2] - a[2]) / 0.5))
                    for q in range(steps + 1):
                        t = q / steps
                        lx, ly, lz = (a[r] + (b[r] - a[r]) * t for r in range(3))
                        if brk == "belt":           # the conveyor as it was: rail 1.9 m up at the tail, rising 9.2
                            ly = 1.9 + 9.2 * t
                        wx = ox + px + v[0] * lx + v[1] * ly + v[2] * lz
                        wy = base + v[3] * lx + v[4] * ly + v[5] * lz
                        wz = oz + pz + v[6] * lx + v[7] * ly + v[8] * lz
                        clear = wy - TRUSS - ground((wx, wz))
                        rails += 1
                        if clear < least_rail[0]:
                            least_rail = (clear, "%s/%s at (%.0f, %.0f)" % (name, pname, wx, wz))
            count += 1
            say = "%s/%s at (%.0f, %.0f), %.1f m across" % (name, pname, zero[0], zero[1], across)
            if listing:
                print("QUARRY_GROUND piece: %s: hangs %.2f m, buried %.2f m%s" % (say, hang, bury, ", levelled" if levelled else ""))
            if pname not in REACH and hang > FLOAT:
                faults["G1"].append("%s hangs %.1f m over the ground at (%.0f, %.0f)" % (say, hang, at_h[0], at_h[1]))
            if not levelled and pname not in SPAN and bury > BURY:
                faults["G2"].append("%s is %.1f m into the ground at (%.0f, %.0f)" % (say, bury, at_b[0], at_b[1]))
            for key, val in (("G1", hang if pname not in REACH else 0.0), ("G2", bury if not levelled and pname not in SPAN else 0.0)):
                if val > worst[key][0]:
                    worst[key] = (val, say)

    # G3: the Sump
    sump = next((w for w in m["waters"] if w.get("name") == "The Sump"), None)
    if sump is None:
        faults["G4"].append("the map has no water called The Sump")
    else:
        wl = float(sump["level"])
        cells = {tuple(c) for c in sump["cells"]}
        if brk == "water":
            cells = set(sorted(cells)[:2])
        rim = e["levels"][0]["line"]
        xs = [p[0] for p in rim]
        zs = [p[1] for p in rim]
        low_dry, low_out, wet = 0, 0, 0
        first_dry = first_out = None
        x = min(xs) - 20
        while x <= max(xs) + 20:
            z = min(zs) - 20
            while z <= max(zs) + 20:
                kk = (int(math.floor(x / cell + 0.5)), int(math.floor(z / cell + 0.5)))
                g = ground((x, z))
                under = kk in cells
                if g < wl - 0.05:
                    if under:
                        wet += 1
                    elif not on_ramp((x, z)):
                        low_dry += 1
                        first_dry = first_dry or (x, z, g)
                if under and not E.inside((x, z), rim) and g < wl:
                    low_out += 1
                    first_out = first_out or (x, z, g)
                z += 5.0
            x += 5.0
        if low_dry:
            faults["G4"].append("%d points (5 m apart) of the pit lie below the water's %.1f m with no water over them, the first at (%.0f, %.0f), ground %.1f" % ((low_dry, wl) + first_dry))
        if low_out:
            faults["G4"].append("%d points outside the rim lie below the water in a cell it covers, the first at (%.0f, %.0f), ground %.1f" % ((low_out,) + first_out))
        print("QUARRY_GROUND ok: water: %d points under The Sump's %.1f m are wet%s" % (wet, wl, "" if faults["G4"] else ", none dry, none spilt outside the rim"))

    if rails:
        print("QUARRY_GROUND ok: belts: %d points on grind rails; the least room under a truss %.2f m (%s)" % (rails, least_rail[0], least_rail[1]))
        if least_rail[0] < 0.0:
            faults["G3"].append("a truss runs %.2f m into the ground under its rail at %s" % (-least_rail[0], least_rail[1]))
    print("QUARRY_GROUND ok: %d pieces judged, %d machine parts carried by them not judged; the most hanging %.2f m (%s), the most buried %.2f m (%s)" % (
        count, parts, worst["G1"][0], worst["G1"][1] or "none", worst["G2"][0], worst["G2"][1] or "none"))
    bad = 0
    for key, label in (("G1", "floating"), ("G2", "buried"), ("G3", "belt"), ("G4", "water")):
        for f in faults[key]:
            print("QUARRY_GROUND fault: %s %s: %s" % (key, label, f))
            bad += 1
    print("QUARRY_GROUND: PASS" if not bad else "QUARRY_GROUND: FAIL (%d)" % bad)
    sys.exit(0 if not bad else 1)


if __name__ == "__main__":
    main()
