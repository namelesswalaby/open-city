"""Checks the metro car's model against the car's data file (DEVLOG, Windows entry for metro P4).

    python tools/check_metro_car.py               # ends METROCAR: PASS or FAIL
    python tools/check_metro_car.py --break=leaf  # expects every leaf 0.1 m off: must FAIL
    python tools/check_metro_car.py --break=floor # expects the floor 0.1 m higher: must FAIL

Reads mods/base/trains/metro_car.json and the .glb it names (no Blender, no Godot). Verdicts:
  parts    every part the file names (body, bogies, leaves, panes) is in the model
  leaves   each leaf's origin is where core/trains.gd puts its stand-in leaf (1 cm), and it is no
           wider than half its doorway and inside the wall's thickness (so an open leaf hides there)
  floor    the floor's top is `floor` over the rail (1 cm): the platform's height
  size     the shell within `width` and `height`, its length `length` (5 cm) at the walls, and
           nothing past half the `gap` at either end (two cars' couplers never meet)
  glass    every pane is of role "glass" alone
  inside   seats and poles are in the body; no corner of anything but a pole stands in the
           aisle (0.8 m wide, floor to 2 m) or in a doorway's opening
"""
import json
import math
import os
import struct
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BREAK = ""
for a in sys.argv[1:]:
    if a.startswith("--break="):
        BREAK = a.split("=", 1)[1]


def load_glb(path):
    with open(path, "rb") as f:
        data = f.read()
    magic, _ver, _len = struct.unpack_from("<III", data, 0)
    assert magic == 0x46546C67, "not a glb"
    off, gltf, binc = 12, None, b""
    while off < len(data):
        ln, kind = struct.unpack_from("<II", data, off)
        chunk = data[off + 8: off + 8 + ln]
        if kind == 0x4E4F534A:
            gltf = json.loads(chunk)
        elif kind == 0x004E4942:
            binc = chunk
        off += 8 + ln
    return gltf, binc


def accessor(gltf, binc, i):
    acc = gltf["accessors"][i]
    view = gltf["bufferViews"][acc["bufferView"]]
    comps = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}[acc["type"]]
    fmt = {5126: "f", 5123: "H", 5125: "I", 5121: "B"}[acc["componentType"]]
    size = struct.calcsize(fmt)
    stride = view.get("byteStride", size * comps)
    base = view.get("byteOffset", 0) + acc.get("byteOffset", 0)
    return [struct.unpack_from("<" + fmt * comps, binc, base + k * stride) for k in range(acc["count"])]


def qrot(q, v):
    x, y, z, w = q
    vx, vy, vz = v
    tx, ty, tz = 2 * (y * vz - z * vy), 2 * (z * vx - x * vz), 2 * (x * vy - y * vx)
    return (vx + w * tx + (y * tz - z * ty), vy + w * ty + (z * tx - x * tz), vz + w * tz + (x * ty - y * tx))


def main():
    car = json.load(open(os.path.join(ROOT, "mods", "base", "trains", "metro_car.json"), encoding="utf-8"))
    L, W, H = float(car["length"]), float(car["width"]), float(car["height"])
    FL, WALL, DW, DH = float(car["floor"]), float(car["wall"]), float(car["door_width"]), float(car["door_height"])
    doors, gap = int(car["doors"]), float(car["gap"])
    path = os.path.join(ROOT, "mods", "base", car["model"])
    gltf, binc = load_glb(path)
    nodes = gltf["nodes"]
    mats = [m.get("name", "") for m in gltf.get("materials", [])]

    # World transforms (translation and rotation only: the builder scales nothing).
    parent = {}
    for i, n in enumerate(nodes):
        for c in n.get("children", []):
            parent[c] = i

    def world(i):
        chain = []
        while i is not None:
            chain.append(i)
            i = parent.get(i)
        pos, rot = (0.0, 0.0, 0.0), (0.0, 0.0, 0.0, 1.0)
        for j in reversed(chain):
            n = nodes[j]
            t = n.get("translation", [0, 0, 0])
            r = n.get("rotation", [0, 0, 0, 1])
            p = qrot(rot, t)
            pos = (pos[0] + p[0], pos[1] + p[1], pos[2] + p[2])
            x1, y1, z1, w1 = rot
            x2, y2, z2, w2 = r
            rot = (w1 * x2 + x1 * w2 + y1 * z2 - z1 * y2, w1 * y2 - x1 * z2 + y1 * w2 + z1 * x2,
                   w1 * z2 + x1 * y2 - y1 * x2 + z1 * w2, w1 * w2 - x1 * x2 - y1 * y2 - z1 * z2)
        return pos, rot

    by_name = {n.get("name"): i for i, n in enumerate(nodes)}

    def verts(i):
        """[(material name, [world points])] for node i's mesh."""
        n = nodes[i]
        if "mesh" not in n:
            return []
        pos, rot = world(i)
        out = []
        for prim in gltf["meshes"][n["mesh"]]["primitives"]:
            pts = [qrot(rot, p) for p in accessor(gltf, binc, prim["attributes"]["POSITION"])]
            pts = [(p[0] + pos[0], p[1] + pos[1], p[2] + pos[2]) for p in pts]
            out.append((mats[prim["material"]] if "material" in prim else "", pts))
        return out

    tris = 0
    for m in gltf["meshes"]:
        for prim in m["primitives"]:
            tris += (gltf["accessors"][prim["indices"]]["count"] if "indices" in prim else
                     gltf["accessors"][prim["attributes"]["POSITION"]]["count"]) // 3
    verdicts = []

    def say(name, ok, detail):
        verdicts.append(ok)
        print("METROCAR %s: %s (%s)" % (name, "pass" if ok else "FAIL", detail))

    # parts
    want = ([car["model_body"]] + list(car["model_bogies"]) + [l["part"] for l in car["model_leaves"]] + list(car["model_glass"])
            + list(car.get("model_gangways", [])))
    missing = [n for n in want if n not in by_name]
    say("parts", not missing and len(car["model_leaves"]) == doors * 4,
        "%d named, %d missing%s; %d leaves for %d doorways" % (len(want), len(missing), (": " + ", ".join(missing[:4])) if missing else "",
                                                            len(car["model_leaves"]), doors))
    if missing:
        print("METROCAR: FAIL")
        return 1

    # leaves
    worst, bad = 0.0, []
    xw = (W - WALL) / 2
    for lf in car["model_leaves"]:
        z = L * (lf["door"] + 0.5) / doors - L / 2 + lf["sign"] * DW / 4 + (0.1 if BREAK == "leaf" else 0.0)
        want_p = (lf["side"] * xw, FL + DH / 2, z)
        got, _ = world(by_name[lf["part"]])
        d = math.dist(got, want_p)
        worst = max(worst, d)
        pts = [p for _m, ps in verts(by_name[lf["part"]]) for p in ps]
        span_z = max(p[2] for p in pts) - min(p[2] for p in pts)
        out_x = max(abs(abs(p[0]) - xw) for p in pts)
        if d > 0.01 or span_z > DW / 2 + 0.01 or out_x > WALL / 2 + 0.005:
            bad.append(lf["part"])
    say("leaves", not bad, "worst origin %.3f m off; %d of %d wrong%s" % (worst, len(bad), len(car["model_leaves"]),
                                                                       (": " + ", ".join(bad[:3])) if bad else ""))

    body = verts(by_name[car["model_body"]])
    floor_top = max((p[1] for m, ps in body if m == "floor" for p in ps), default=-1.0)
    want_floor = FL + (0.1 if BREAK == "floor" else 0.0)
    say("floor", abs(floor_top - want_floor) <= 0.01, "the floor's top %.3f m over the rail, want %.3f" % (floor_top, want_floor))

    # size: every part together
    allp = [p for i in range(len(nodes)) for _m, ps in verts(i) for p in ps]
    xmax = max(abs(p[0]) for p in allp)
    ymax = max(p[1] for p in allp)
    zmax = max(abs(p[2]) for p in allp)
    walls = [p for m, ps in body if m in ("paint", "lining") for p in ps]
    wall_len = max(p[2] for p in walls) - min(p[2] for p in walls)
    ok = xmax <= W / 2 + 0.015 and ymax <= H + 0.001 and abs(wall_len - L) <= 0.05 and zmax <= L / 2 + gap / 2 - 0.02
    say("size", ok, "half width %.3f (<= %.3f), top %.3f (<= %.3f), shell %.3f long (%.2f), reach %.3f from the middle (< %.3f); %d triangles"
        % (xmax, W / 2 + 0.015, ymax, H, wall_len, L, zmax, L / 2 + gap / 2 - 0.02, tris))

    # glass
    wrong = [g for g in car["model_glass"] if {m for m, _ps in verts(by_name[g])} != {"glass"}]
    say("glass", not wrong, "%d panes, %d not glass alone" % (len(car["model_glass"]), len(wrong)))

    # inside
    roles = {m for m, _ps in body}
    xi = W / 2 - WALL
    in_aisle, in_door = 0, 0
    door_z = [L * (k + 0.5) / doors - L / 2 for k in range(doors)]
    for m, ps in body:
        for x, y, z in ps:
            if m != "pole" and abs(x) < 0.4 and FL + 0.05 < y < FL + 2.0 and abs(z) < L / 2 - WALL:
                in_aisle += 1
            for dz in door_z:
                if abs(z - dz) < DW / 2 - 0.01 and FL + 0.01 < y < FL + DH - 0.01 and xi + 0.005 < abs(x) < W / 2 - 0.005:
                    in_door += 1
    ok = {"seat", "pole"} <= roles and in_aisle == 0 and in_door == 0
    say("inside", ok, "seats %s, poles %s; %d corners in the aisle, %d in a doorway"
        % ("yes" if "seat" in roles else "NO", "yes" if "pole" in roles else "NO", in_aisle, in_door))

    good = all(verdicts)
    print("METROCAR: %s (%d of %d)" % ("PASS" if good else "FAIL", sum(verdicts), len(verdicts)))
    return 0 if good else 1


sys.exit(main())
