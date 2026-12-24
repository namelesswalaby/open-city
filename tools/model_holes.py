"""Models with no holes (item 299, part 5): a check over every model `art/` builds.

A port once shipped cars you could see the road through: faces turned inside out, culled from
the wrong side. This reads every `mods/*/models/*.glb` (the files `art/build.py` writes; plain
Python, no Blender, no Godot) and fails on any of these, in any part:

  inside-out   a closed shell (every edge shared by two faces, one each way) whose volume comes
               out negative: all its faces point inwards, so from outside you see through it.
               A strip of wire drawn flat on both sides holds nothing, so it has no wrong way out.
  flipped      two faces that share an edge in the same direction: one of them is turned the
               other way from its neighbour, so it is culled from the side you look at.
  turned in    a face of a closed shell whose outside, by a ray cast from it, is the shell's
               inside: what is left of a shape that crosses itself (a roof whose top dips below
               its underside) after Blender has turned its faces the way most of them point.
  normals      a face whose stored normals point against its winding: lit from behind, and
               culled from the side its shading says is the front.

Every material the exporter writes today is double-sided, so none of these is a hole in the game
yet; the shapes are checked as if they were not, so that a material can be made single-sided
(half the faces drawn) without opening one. Positions
are welded to 0.1 mm first, since the exporter splits a vertex wherever its normal changes.

    python tools/model_holes.py              every model; ends MODEL_HOLES: PASS or FAIL
    python tools/model_holes.py sedan bus    just these
    python tools/model_holes.py --break      turns one face of the first model over first, to
                                             show the check can fail (also OC_MODEL_HOLES_BREAK=1)
"""
import glob
import random
import json
import math
import os
import struct
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WELD = 1e-4
COMP = {5120: "b", 5121: "B", 5122: "h", 5123: "H", 5125: "I", 5126: "f"}
WIDTH = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}


def read_glb(path):
    with open(path, "rb") as f:
        data = f.read()
    magic, _version, _length = struct.unpack_from("<4sII", data, 0)
    if magic != b"glTF":
        raise ValueError("not a GLB")
    at, doc, binary = 12, None, b""
    while at < len(data):
        size, kind = struct.unpack_from("<I4s", data, at)
        chunk = data[at + 8:at + 8 + size]
        if kind == b"JSON":
            doc = json.loads(chunk.decode("utf-8"))
        elif kind == b"BIN\x00":
            binary = chunk
        at += 8 + size
    return doc, binary


def accessor(doc, binary, index):
    acc = doc["accessors"][index]
    view = doc["bufferViews"][acc["bufferView"]]
    fmt = COMP[acc["componentType"]]
    width = WIDTH[acc["type"]]
    step = view.get("byteStride") or struct.calcsize(fmt) * width
    start = view.get("byteOffset", 0) + acc.get("byteOffset", 0)
    unpack = struct.Struct("<" + fmt * width).unpack_from
    out = [unpack(binary, start + i * step) for i in range(acc["count"])]
    return [o[0] for o in out] if width == 1 else out


def mat_mul(a, b):
    return [[sum(a[i][k] * b[k][j] for k in range(4)) for j in range(4)] for i in range(4)]


def node_matrix(node):
    if "matrix" in node:
        m = node["matrix"]
        return [[m[c * 4 + r] for c in range(4)] for r in range(4)]
    tx, ty, tz = node.get("translation", (0, 0, 0))
    x, y, z, w = node.get("rotation", (0, 0, 0, 1))
    sx, sy, sz = node.get("scale", (1, 1, 1))
    r = [[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
         [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
         [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]
    s = (sx, sy, sz)
    return [[r[i][0] * s[0], r[i][1] * s[1], r[i][2] * s[2], (tx, ty, tz)[i]] for i in range(3)] + [[0, 0, 0, 1]]


def det3(m):
    return (m[0][0] * (m[1][1] * m[2][2] - m[1][2] * m[2][1])
            - m[0][1] * (m[1][0] * m[2][2] - m[1][2] * m[2][0])
            + m[0][2] * (m[1][0] * m[2][1] - m[1][1] * m[2][0]))


def mesh_nodes(doc):
    """(node name, mesh index, sign of the world matrix's determinant) for each placed mesh."""
    out = []
    ident = [[1 if i == j else 0 for j in range(4)] for i in range(4)]

    def walk(i, parent):
        node = doc["nodes"][i]
        world = mat_mul(parent, node_matrix(node))
        if "mesh" in node:
            out.append((node.get("name", "node%d" % i), node["mesh"], 1 if det3(world) >= 0 else -1))
        for c in node.get("children", []):
            walk(c, world)

    scenes = doc.get("scenes") or [{"nodes": list(range(len(doc.get("nodes", []))))}]
    for root in scenes[doc.get("scene", 0)].get("nodes", []):
        walk(root, ident)
    return out


def sub(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def check_mesh(doc, binary, mesh_index, sign, broken=False):
    """The faults in one placed mesh: a list of (kind, how many) with how many > 0."""
    tris = []            # (welded a, b, c, positions a, b, c)
    bad_normals = 0
    weld = {}
    for prim in doc["meshes"][mesh_index]["primitives"]:
        if prim.get("mode", 4) != 4:
            continue
        pos = accessor(doc, binary, prim["attributes"]["POSITION"])
        nor = accessor(doc, binary, prim["attributes"]["NORMAL"]) if "NORMAL" in prim["attributes"] else None
        idx = accessor(doc, binary, prim["indices"]) if "indices" in prim else list(range(len(pos)))
        key = [weld.setdefault((round(p[0] / WELD), round(p[1] / WELD), round(p[2] / WELD)), len(weld)) for p in pos]
        for t in range(0, len(idx) - 2, 3):
            a, b, c = idx[t], idx[t + 1], idx[t + 2]
            if broken and t == 0:
                b, c = c, b
            pa, pb, pc = pos[a], pos[b], pos[c]
            g = cross(sub(pb, pa), sub(pc, pa))
            if dot(g, g) < 1e-14:
                continue                                        # a sliver: no side to be on
            if key[a] in (key[b], key[c]) or key[b] == key[c]:
                continue
            if nor is not None:
                n = (nor[a][0] + nor[b][0] + nor[c][0], nor[a][1] + nor[b][1] + nor[c][1], nor[a][2] + nor[b][2] + nor[c][2])
                ln = math.sqrt(dot(n, n)) * math.sqrt(dot(g, g))
                if ln > 0 and dot(n, g) / ln < -0.5:            # clearly against it, not a smoothed edge
                    bad_normals += 1
            tris.append((key[a], key[b], key[c], pa, pb, pc))
    # Edges, each way.
    directed = {}
    for i, (a, b, c, *_rest) in enumerate(tris):
        for e in ((a, b), (b, c), (c, a)):
            directed.setdefault(e, []).append(i)
    flipped = 0
    for (a, b), faces in directed.items():
        if len(faces) >= 2 and (b, a) not in directed:
            flipped += 1
    # Shells: faces joined by edges.
    parent = list(range(len(tris)))

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    for (a, b), faces in directed.items():
        back = directed.get((b, a), [])
        for f in faces[1:] + back:
            ra, rb = find(faces[0]), find(f)
            if ra != rb:
                parent[ra] = rb
    shells = {}
    for i in range(len(tris)):
        shells.setdefault(find(i), []).append(i)
    inside_out = 0
    turned_in = 0
    for faces in shells.values():
        edges = {}
        vol = area = 0.0
        for i in faces:
            a, b, c, pa, pb, pc = tris[i]
            for e in ((a, b), (b, c), (c, a)):
                edges[e] = edges.get(e, 0) + 1
            vol += dot(pa, cross(pb, pc)) / 6.0
            area += math.sqrt(dot(*[cross(sub(pb, pa), sub(pc, pa))] * 2)) / 2
        closed = all(edges.get((b, a), 0) == n for (a, b), n in edges.items())
        if closed and vol * sign < -1e-9 - area * WELD / 2:      # (thinner than the weld: a strip drawn on both sides, which has no inside)
            inside_out += 1
        elif closed and len(faces) >= 4 and all(n == 1 for n in edges.values()):    # a clean shell: two faces an edge
            turned_in += rays_inward([tris[i][3:] for i in faces])
    return [(k, n) for k, n in (("inside-out", inside_out), ("flipped", flipped), ("turned in", turned_in),
                                ("normals", bad_normals)) if n]


SAMPLE = 400


def rays_inward(tri):
    """How many faces of one closed shell look into it: from a little off each face's middle,
    along its normal (turned a hair so as not to run down an edge), a ray that crosses the shell
    an odd number of times started inside. A shell bigger than SAMPLE faces is sampled."""
    rng = random.Random(len(tri))
    picks = range(len(tri)) if len(tri) <= SAMPLE else rng.sample(range(len(tri)), SAMPLE)
    edges = [(a, sub(b, a), sub(c, a)) for a, b, c in tri]
    inward = 0
    for i in picks:
        a, e1, e2 = edges[i]
        n = cross(e1, e2)
        ln = math.sqrt(dot(n, n))
        if ln < 1e-12:
            continue
        d = (n[0] / ln + 0.0123, n[1] / ln + 0.0071, n[2] / ln + 0.0037)
        o = tuple(a[k] + (e1[k] + e2[k]) / 3.0 + n[k] / ln * 2 * WELD for k in range(3))     # off by more than the weld
        hits = 0
        for j, (b0, f1, f2) in enumerate(edges):
            if j == i:
                continue
            h = cross(d, f2)
            det = dot(f1, h)
            if abs(det) < 1e-14:
                continue
            inv = 1.0 / det
            s = sub(o, b0)
            u = dot(s, h) * inv
            if u < 0.0 or u > 1.0:
                continue
            q = cross(s, f1)
            v = dot(d, q) * inv
            if v < 0.0 or u + v > 1.0:
                continue
            if dot(f2, q) * inv > 1e-9:
                hits += 1
        if hits % 2:
            inward += 1
    return inward


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    broken = "--break" in sys.argv or os.environ.get("OC_MODEL_HOLES_BREAK") == "1"
    files = sorted(glob.glob(os.path.join(ROOT, "mods", "*", "models", "*.glb")))
    if args:
        files = [f for f in files if os.path.basename(f)[:-4] in args]
    if not files:
        print("MODEL_HOLES: FAIL (no models found)")
        return 1
    bad = 0
    parts_seen = 0
    for n, path in enumerate(files):
        name = os.path.relpath(path, ROOT).replace("\\", "/")
        try:
            doc, binary = read_glb(path)
        except Exception as e:                                          # noqa: BLE001
            print("MODEL_HOLES: %s cannot be read (%s)" % (name, e))
            bad += 1
            continue
        found = []
        for i, (node, mesh, sign) in enumerate(mesh_nodes(doc)):
            parts_seen += 1
            faults = check_mesh(doc, binary, mesh, sign, broken and n == 0 and i == 0)
            if faults:
                found.append("%s (%s)" % (node, ", ".join("%s %d" % f for f in faults)))
        if found:
            bad += 1
            print("MODEL_HOLES: %s: %s" % (name, "; ".join(found)))
    if bad:
        print("MODEL_HOLES: FAIL (%d of %d models have faces that point the wrong way)" % (bad, len(files)))
        return 1
    print("MODEL_HOLES: PASS (%d models, %d parts: no inside-out shells, flipped or turned-in faces, or backwards normals)" % (len(files), parts_seen))
    return 0


if __name__ == "__main__":
    sys.exit(main())
