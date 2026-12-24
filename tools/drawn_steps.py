"""Where a player can stand on a model's solid shape near the ground, is something drawn there? (Windows WNUM, Codex's review of
Iteration 964: the row of five's front steps were solid 0.25 m further out than they were drawn, and each doorway's sill was
solid and not drawn, so a player stood on nothing that could be seen.)

For each model named (default: the painted row of five), every 5 cm across its solid shape, looking down: a standing place is
the top of a solid face that looks up, from LOW to HIGH m, with no solid over it for 1.7 m. It is drawn when a drawn face that
looks up lies within 3 cm of it. Undrawn standing places that touch are counted as one patch; a patch over 0.02 m2 and 0.15 m across or more is a fault
(a narrower one is a sill or the edge of a box, not a place a foot is put).

It asks the other way too (Codex's review of 261bdcc91: a whole tread could lose its solid, or be drawn 30 cm past it, and
it passed): a drawn face that looks up, from STAND to HIGH m, with no drawn face over it, has a solid's top within 3 cm.

    python tools/drawn_steps.py [model ...]          PASS or FAIL, one line a model, then DRAWN_STEPS: PASS or FAIL
    python tools/drawn_steps.py --break=step         the row of five with its lowest tread taken out of the picture: must FAIL
    python tools/drawn_steps.py --break=nosolid      ...with its lowest treads not solid: must FAIL
    python tools/drawn_steps.py --break=longer       ...with one home's lowest tread drawn 30 cm further out: must FAIL
"""
import json
import os
import struct
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODELS = os.path.join(ROOT, "mods", "base", "models")
CELL, NEAR, HEAD, PATCH = 0.05, 0.03, 1.8, 0.02     # HEAD: the room a player needs over a place to stand there, the player's capsule (core/player.gd: height 1.8; was 1.7)
STAND = 0.05                              # the other way: under this it is the ground's own, which the map makes solid
LOW, HIGH = -0.2, 1.0                     # on foot at the doors: the ground, steps, porches and sills, not roofs
DEFAULT = ["oxgate_row_five_painted"]
BREAK = next((a.split("=", 1)[1] for a in sys.argv[1:] if a.startswith("--break=")), "")


def triangles(name):
    """(drawn, solid): arrays of triangles (n, 3, 3) in the model's own axes, from its .glb."""
    raw = open(os.path.join(MODELS, name + ".glb"), "rb").read()
    n = struct.unpack("<I", raw[12:16])[0]
    doc, data = json.loads(raw[20:20 + n]), raw[28 + n:]
    kind = {5121: "B", 5123: "H", 5125: "I", 5126: "f"}

    def values(i):
        a = doc["accessors"][i]
        v = doc["bufferViews"][a["bufferView"]]
        width = {"SCALAR": 1, "VEC3": 3}[a["type"]]
        form = "<%d%s" % (width, kind[a["componentType"]])
        at, step = v.get("byteOffset", 0) + a.get("byteOffset", 0), v.get("byteStride") or struct.calcsize(form)
        return np.array([struct.unpack_from(form, data, at + k * step) for k in range(a["count"])], dtype=np.float64)

    drawn, solid = [], []
    for node in doc["nodes"]:
        if "mesh" not in node:
            continue
        assert "rotation" not in node and "scale" not in node and "matrix" not in node, "%s: a turned or scaled part" % name
        off = np.array(node.get("translation", (0, 0, 0)))
        for p in doc["meshes"][node["mesh"]]["primitives"]:
            v = values(p["attributes"]["POSITION"]) + off
            k = values(p["indices"]).astype(int).reshape(-1)
            (solid if "colonly" in node.get("name", "") else drawn).append(v[k].reshape(-1, 3, 3))
    return np.concatenate(drawn), np.concatenate(solid)


def hits(tris, x0, z0, nx, nz, ymax):
    """Every triangle's height and facing (+1 up, -1 down) at the middle of each cell it covers: {cell: [(y, facing)]}."""
    out = {}
    for t in tris:
        if t[:, 1].min() > ymax:
            continue
        (ax, ay, az), (bx, by, bz), (cx, cy, cz) = t
        d = (bz - cz) * (ax - cx) + (cx - bx) * (az - cz)
        if abs(d) < 1e-9:
            continue                                         # stands on edge: not seen from above
        ny = (bx - ax) * (cz - az) - (bz - az) * (cx - ax)   # y of the normal (glTF: counter-clockwise is the front)
        face = 1 if ny < 0 else -1
        i0 = max(0, int((t[:, 0].min() - x0) / CELL)); i1 = min(nx - 1, int((t[:, 0].max() - x0) / CELL) + 1)
        j0 = max(0, int((t[:, 2].min() - z0) / CELL)); j1 = min(nz - 1, int((t[:, 2].max() - z0) / CELL) + 1)
        I, J = np.meshgrid(np.arange(i0, i1 + 1), np.arange(j0, j1 + 1), indexing="ij")
        px, pz = x0 + (I + 0.5) * CELL, z0 + (J + 0.5) * CELL
        w1 = ((bz - cz) * (px - cx) + (cx - bx) * (pz - cz)) / d
        w2 = ((cz - az) * (px - cx) + (ax - cx) * (pz - cz)) / d
        w3 = 1 - w1 - w2
        inside = (w1 >= -1e-9) & (w2 >= -1e-9) & (w3 >= -1e-9)
        y = w1 * ay + w2 * by + w3 * cy
        for i, j, yy in zip(I[inside], J[inside], y[inside]):
            out.setdefault((int(i), int(j)), []).append((float(yy), face))
    return out


def undrawn(name):
    drawn, solid = triangles(name)
    if BREAK == "step":
        # take the lowest tread out of the picture: every drawn face that looks up between 0.10 and 0.20 m
        keep = ~((drawn[:, :, 1].min(1) > 0.10) & (drawn[:, :, 1].max(1) < 0.20))
        drawn = drawn[keep]
    low_tread = lambda t: (t[:, :, 1].min(1) > 0.10) & (t[:, :, 1].max(1) < 0.20)
    if BREAK == "nosolid":
        solid = solid[~low_tread(solid)]
    if BREAK == "longer":
        first = drawn[low_tread(drawn) & (drawn[:, :, 2].min(1) > 4.0) & (drawn[:, :, 0].max(1) < -8.4)]
        assert len(first), "no first home's lowest tread to draw longer"
        drawn = np.concatenate([drawn, first + np.array((0.0, 0.0, 0.30))])
    both = np.concatenate([drawn.reshape(-1, 3), solid.reshape(-1, 3)])
    lo, hi = both.min(0) - CELL, both.max(0) + CELL
    x0, z0 = lo[0], lo[2]
    nx, nz = int((hi[0] - x0) / CELL) + 1, int((hi[2] - z0) / CELL) + 1
    s = hits(solid, x0, z0, nx, nz, HIGH + HEAD)
    d = hits(drawn, x0, z0, nx, nz, HIGH + HEAD)
    bare = set()
    for c, hs in s.items():
        for y, face in hs:
            if face < 0 or not LOW <= y <= HIGH:
                continue
            if any(f < 0 and y - 0.02 <= yy <= y + HEAD for yy, f in hs):
                continue                                     # something solid sits on it: not a place to stand
            if any(f > 0 and yy > y + 0.02 and yy <= y + HEAD for yy, f in hs):
                continue                                     # the top of a lower part inside a taller one
            if not any(f > 0 and abs(yy - y) <= NEAR for yy, f in d.get(c, [])):
                bare.add(c)
                break
    unheld = set()
    for c, hs in d.items():
        for y, face in hs:
            if face < 0 or not STAND <= y <= HIGH:
                continue
            if any(y + 0.02 < yy <= y + HEAD for yy, _ in hs):
                continue                                     # something is drawn over it: not seen from above
            if not any(f > 0 and abs(yy - y) <= NEAR for yy, f in s.get(c, [])):
                unheld.add(c)
                break
    return (patches_of(bare, s, x0, z0, LOW, "solid and not drawn") + patches_of(unheld, d, x0, z0, STAND, "drawn and not solid"))


def patches_of(bare, s, x0, z0, low, what):
    patches, seen = [], set()
    for c in bare:
        if c in seen:
            continue
        todo, lot = [c], []
        seen.add(c)
        while todo:
            i, j = todo.pop()
            lot.append((i, j))
            for q in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)):
                if q in bare and q not in seen:
                    seen.add(q)
                    todo.append(q)
        area = len(lot) * CELL * CELL
        xs = [x0 + (i + 0.5) * CELL for i, _ in lot]
        zs = [z0 + (j + 0.5) * CELL for _, j in lot]
        if area > PATCH and min(max(xs) - min(xs), max(zs) - min(zs)) > 1.5 * CELL:   # under 0.15 m across is a ledge, not a place to stand
            hy = [y for q in lot for y, f in s[q] if f > 0 and low <= y <= HIGH]
            patches.append((area, min(xs), max(xs), min(zs), max(zs), min(hy), max(hy), what))
    return sorted(patches, reverse=True)


def main():
    names = [a for a in sys.argv[1:] if not a.startswith("--")] or DEFAULT
    bad = 0
    for name in names:
        p = undrawn(name)
        bad += bool(p)
        total = sum(q[0] for q in p)
        print("%s: %s, %d patches, %.2f m2" % (name, "FAIL" if p else "PASS", len(p), total))
        for area, xa, xb, za, zb, ya, yb, what in p[:30]:
            print("  %.3f m2  x %.2f..%.2f  z %.2f..%.2f  top %.2f..%.2f m  %s" % (area, xa, xb, za, zb, ya, yb, what))
    print("DRAWN_STEPS: %s" % ("FAIL" if bad else "PASS"))
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
