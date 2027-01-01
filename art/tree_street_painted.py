"""The street tree, painted: a real trunk and boughs, and a crown of leaf sprays instead of a faceted ball.

Run with:  python3 art/tree_street_painted.py
Two trees, `tree_street_painted` (7.4 m) and `_b` (6.1 m, lopsided, a bough gone). Sprays are see-through painted faces
(art/lib/oc_cutout.py), two drawings of them, turned outward round three or four clumps. After the export every spray's
corners are lit as if they lay on the clump's ball, so the crown shades as one round thing and not as a pile of cards.
"""
import json
import math
import os
import struct
import sys

import bpy  # noqa: F401  (first: it brings bmesh when run outside Blender)
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.path.insert(0, HERE)
import oc_shape as sh
import oc_trade as ot
import oc_bits as bits
import oc_cutout

NAME = "tree_street_painted"
GREENS = ["#4a6130", "#587237", "#67833f", "#789448", "#8fa354"]      # in the dark under the spray, to the sun on top
# a clump: middle (x, y, z), half sizes, sprays
TREES = {"": {"seed": 31, "top": 7.4, "trunk": [(0, 0, 0.21), (0.06, 2.3, 0.15), (0.0, 4.9, 0.08)],
              "clumps": [((0.0, 5.5, 0.1), (1.75, 1.6, 1.7), 20), ((-1.25, 4.5, 0.5), (1.3, 1.05, 1.2), 12), ((1.25, 4.7, -0.45), (1.25, 1.1, 1.25), 12)]},
         "_b": {"seed": 77, "top": 6.1, "trunk": [(0, 0, 0.18), (-0.14, 2.0, 0.13), (0.15, 4.1, 0.07)],
                "clumps": [((0.25, 4.6, 0.0), (1.45, 1.35, 1.35), 17), ((1.05, 3.75, 0.55), (1.05, 0.85, 1.0), 10)]}}


def spray(r, cx, cy, rad, rng):
    """One spray of leaves about (cx, cy): twigs first, then leaves from the dark ones behind to the lit ones in front."""
    mask = r.box(0, 0, 0.001, 0.001) * 0
    for i in range(9):
        a = i / 9 * 6.283 + rng.uniform(-.3, .3)
        tw = r.line(cx, cy, cx + math.cos(a) * rad * .8, cy + math.sin(a) * rad * .8, 0.022)
        r.fill("#4b3c2a", tw)
        mask = np.maximum(mask, tw)
    for layer, green in enumerate(GREENS):
        for _ in range((150, 140, 110, 76, 36)[layer]):
            a, d = rng.uniform(0, 6.283), rad * (.97 - .05 * layer) * math.sqrt(rng.uniform(.02, 1)) * (1 + .1 * math.sin(3 * layer + 2))
            d = min(d, rad * (.84 + .13 * math.sin(a * 5 + cx)))                    # a ragged edge, not a round one
            x, y = cx + math.cos(a) * d, cy + math.sin(a) * d + .03 * layer
            way, long, wide = a + rng.uniform(-.9, .9), rng.uniform(.115, .18), rng.uniform(.032, .052)
            c, s = math.cos(way), math.sin(way)
            pts = [(x + c * u * long - s * v * wide, y + s * u * long + c * v * wide) for u, v in ((-.5, 0), (-.2, .9), (.15, .8), (.5, 0), (.15, -.8), (-.2, -.9))]
            leaf = r.poly(pts)
            r.fill(green, leaf)
            r.light(r.line(pts[0][0], pts[0][1], pts[3][0], pts[3][1], 0.008) * leaf, "#a9b56a", .35)
            mask = np.maximum(mask, leaf)
    return mask


def paint(s, st):
    p = {"bark": ot.block(s, "bark", 1.0, 3.0, 128)}
    r = p["bark"]
    r.fill("#6b6153")
    r.mottle(0.05, 0.5, 0.34)
    r.fill("#3e372e", r.noise(0.035, 0.45) > 0.62, 0.7)                             # the furrows run up the trunk
    r.fill("#8d8a72", r.noise(0.16, 0.2) > 0.7, 0.5)                                # lichen
    r.fill("#4a4637", 1 - np.clip(r.Y / 0.5, 0, 1), 0.5)
    return p


def model(t, p, st, far):
    rng = np.random.default_rng(st["seed"])
    ((x0, y0, r0), (x1, y1, r1), (x2, y2, r2)) = st["trunk"]
    bark = p["bark"]
    sh.frustum(t, bark, x0, 0, r0 * 2.45, r0 * 2.45, -0.1, r0 * 1.75, r0 * 1.75, 0.3, top=False)
    sh.frustum(t, bark, x0, 0, r0 * 1.75, r0 * 1.75, 0.3, r1 * 2, r1 * 2, y1, dx=x1 - x0, top=False)
    sh.frustum(t, bark, x1, 0, r1 * 2, r1 * 2, y1, r2 * 2, r2 * 2, y2, dx=x2 - x1, top=False)
    for (cx, cy, cz), _, _ in st["clumps"][1:]:
        bits.beam(t, bark, (x1, y1 - .15, 0), (cx * .8, cy, cz * .8), r1 * 1.1)
    st["balls"] = []
    low = min(c[1] - h[1] for c, h, _ in st["clumps"])
    for (c, h, n) in st["clumps"]:
        for i in range(n):
            up = 1 - 2 * (i + .5) / n                                               # evenly round the clump, a golden turn apart
            a = i * 2.39996 + rng.uniform(-.25, .25)
            flat = math.sqrt(1 - up * up)
            out = np.array([math.cos(a) * flat, up, math.sin(a) * flat])
            mid = np.array(c) + out * np.array(h) * rng.uniform(.52, .74)
            face = out + rng.normal(0, .33, 3) + np.array([0, .15, 0])
            face /= np.linalg.norm(face)
            side = np.cross([0, 1, 0], face)
            side = side / np.linalg.norm(side) if np.linalg.norm(side) > .05 else np.array([1.0, 0, 0])
            rise = np.cross(face, side)
            turn = rng.uniform(-.7, .7)
            side, rise = side * math.cos(turn) + rise * math.sin(turn), rise * math.cos(turn) - side * math.sin(turn)
            s = rng.uniform(.82, 1.08) * (1.0 if h[0] > 1.28 else .86)
            pts = [mid - side * s - rise * s, mid + side * s - rise * s, mid + side * s + rise * s, mid - side * s + rise * s]
            u = 2.4 * (i % 2)
            cut.quad(t, [tuple(q) for q in pts], [(u, 0), (u + 2.4, 0), (u + 2.4, 2.4), (u, 2.4)])
            t.k.colours[-1] = [np.clip(np.array([1.0, 1.0, .96]) * (.62 + .38 * min(1, max(0, (q[1] - low) / (st["top"] - low)) ** .8 + .12 * max(0, out[1]))), 0, 1) for q in pts]


def round_light(name, st):
    """Rewrite the sprays' normals in the .glb: each corner looks out from its nearest clump's middle, and a little up."""
    path = os.path.join(HERE, "..", "mods", "base", "models", name + ".glb")
    data = bytearray(open(path, "rb").read())
    size = struct.unpack("<I", data[12:16])[0]
    doc = json.loads(data[20:20 + size])
    start = 28 + size
    done = 0
    for mesh in doc["meshes"]:
        for prim in mesh["primitives"]:
            if "material" not in prim or doc["materials"][prim["material"]]["name"] != oc_cutout.ROLE:
                continue
            at = {}
            for key in ("POSITION", "NORMAL"):
                a = doc["accessors"][prim["attributes"][key]]
                v = doc["bufferViews"][a["bufferView"]]
                assert a["componentType"] == 5126 and "byteStride" not in v
                at[key] = (start + v.get("byteOffset", 0) + a.get("byteOffset", 0), a["count"])
            o, n = at["POSITION"]
            pos = np.frombuffer(bytes(data[o:o + n * 12]), "<f4").reshape(-1, 3)
            mids = np.array([c for c, _, _ in st["clumps"]])
            near = mids[np.argmin(((pos[:, None] - mids[None]) ** 2).sum(-1), axis=1)]
            out = pos - near
            out[:, 1] += .5
            out /= np.linalg.norm(out, axis=1)[:, None]
            o, n = at["NORMAL"]
            data[o:o + n * 12] = out.astype("<f4").tobytes()
            done += n
    assert done, "no sprays found in " + name
    open(path, "wb").write(data)
    print("TREE: %s, %d corners lit round" % (name, done))


if __name__ == "__main__":
    def draw(r):
        rng = np.random.default_rng(5)
        r.fill("#3f5528")
        return np.maximum(spray(r, 1.2, 1.2, 1.16, rng), spray(r, 3.6, 1.2, 1.16, rng))
    cut = oc_cutout.Cutout(os.path.join(HERE, "data", NAME + "_cutout.png"), 4.8, 2.4, 213.34, draw, base=GREENS[0])
    for tail, st in TREES.items():
        sys.modules["street_tree_solid" + tail] = sh.own_solid(NAME + tail, [(-.2, .2, 0.0, st["trunk"][1][1], -.2, .2)])
        ot.build(__file__, "street_tree_solid" + tail, {tail: st}, paint, model, "Street tree, painted: trunk, boughs and a crown of leaf sprays; only the trunk is solid.")
        round_light(NAME + tail, st)
        bits.drop_far(os.path.join(HERE, NAME + tail + ".py"))
