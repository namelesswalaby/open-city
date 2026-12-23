"""The painted compost bins: today's `kit_compost_bins` (three cedar bays, 3.84 x 1.105 x 1.235 m) drawn the painted way:
each slatted wall is one thin slab, its slats and the gaps between them painted; the heaps are a few faces. Solid as today's:
the back board and the four walls, the bays open. The far copy is <name>_far.

Run with:  python3 art/build.py kit_compost_bins_painted
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import numpy as np
import kit_compost_bins
import oc_build as oc
import oc_painter as op
from oc_painter import NIGHT, SOOT, STAIN, mix

ROOT = os.path.dirname(HERE)
NAME = "kit_compost_bins_painted"
POSTS = (-1.78, -0.59, 0.59, 1.78)
BAYS = (-1.185, 0.0, 1.185)
FRONT = (0.545, 0.725, 0.185)             # how high the drop-in slats are seated, bay by bay
WALL = 0.905                              # the top of the walls


def slats(r, colour, high, posts=()):
    """Slats of 13 cm with 5 cm of shade between, and posts over their ends."""
    r.fill("#3b2a1b")
    for y in (0.055, 0.235, 0.415, 0.595, 0.775):
        if y + 0.13 > high + 0.01:
            break
        m = r.box(0, y, r.mw, y + 0.13)
        r.fill(colour, m)
        r.light(r.box(0, y + 0.11, r.mw, y + 0.13), "#ffe8c0", 0.3)
        r.shade(r.box(0, y, r.mw, y + 0.022), NIGHT, 0.5)
    r.mottle(0.5, 0.06, 0.16)
    r.shade(r.noise(0.3, 0.2, 2) ** 2, STAIN, 0.4)
    for x in posts:
        r.fill("#6c4b30", r.box(x - 0.045, 0, x + 0.045, r.mh))
        r.shade(r.box(x + 0.02, 0, x + 0.045, r.mh), NIGHT, 0.45)
        for y in (0.12, 0.30, 0.48, 0.66, 0.84):
            r.fill("#2a2c2f", r.oval(x, y, 0.014, 0.014))
    r.shade(1 - op.ramp(r.Y, 0.0, 0.14), SOOT, 0.5)


def paint(png):
    s = op.Sheet(512, 512, seed=4401)
    p = {}
    r = p["rear"] = s.place(360, 100, 3.62, 1.04, name="rear wall")
    slats(r, "#8a6240", WALL, (0.04, 1.215, 2.395, 3.58))
    r = p["side"] = s.place(96, 100, 0.99, 1.0, name="side wall")
    slats(r, "#8a6240", WALL, (0.02, 0.97))
    r = p["drop"] = s.place(110, 72, 1.12, 0.73, name="front slats")
    slats(r, "#9a7449", 0.73)
    r = p["rail"] = s.place(360, 16, 3.68, 0.12, name="top rail")
    r.fill("#916b47")
    r.mottle(0.6, 0.05, 0.18)
    r = p["plaque"] = s.place(32, 20, 0.30, 0.17, name="bay marker")
    r.fill("#7a5637")
    r.fill("#f2ece0", r.box(0.03, 0.025, 0.27, 0.145))
    r.shade(r.noise(0.08, 0.06), STAIN, 0.35)
    r = p["post"] = s.place(12, 100, 0.09, 1.04, name="post")
    r.fill("#6c4b30")
    r.mottle(0.05, 0.3, 0.16)
    r = p["spare"] = s.place(96, 16, 0.91, 0.14, name="spare slat")
    r.fill("#916b47")
    r.mottle(0.4, 0.04, 0.18)
    r.shade(r.box(0, 0, r.mw, 0.025), NIGHT, 0.45)
    for name, bits in (("heap", ("#69512f", "#8a7038", "#486b3a", "#7ea04c", "#c9a860")), ("earth", ("#3a2718", "#4d3520", "#22150b"))):
        r = p[name] = s.place(96, 96, 1.1, 1.1, name=name)
        r.fill("#3a2a1a" if name == "heap" else "#2e1f13")
        for i in range(330 if name == "heap" else 200):
            x, y = r.rng.uniform(0, 1.1), r.rng.uniform(0, 1.1)
            a = r.rng.uniform(0, np.pi)
            dx, dy = 0.035 * np.cos(a), 0.035 * np.sin(a)
            r.fill(bits[r.rng.integers(len(bits))], r.line(x - dx, y - dy, x + dx, y + dy, 0.026))
        r.shade(r.noise(0.25, 0.25, 2) ** 2, NIGHT, 0.55)
    s.save(png)
    return s, p


def panel(k, p0, p1, piece, uv=None):
    """A wall face from p0 to p1 (x, z) as seen from outside, up to y1."""
    (x0, z0, y0), (x1, z1, y1) = p0, p1
    k.quad([(x0, y0, z0), (x1, y0, z1), (x1, y1, z1), (x0, y1, z0)], uv or piece.uv())


def walls(k, p):
    r = p["rear"]
    u = r.uv(0, 0, r.mw, WALL)
    panel(k, (-1.81, -0.485, 0), (1.81, -0.485, WALL), r, u)                   # inside the bays
    panel(k, (1.81, -0.545, 0), (-1.81, -0.545, WALL), r, u)                   # from behind
    t = p["rail"].uv(0, 0, 3.6, 0.04)
    e = p["post"].uv(0, 0.1, 0.06, 0.95)
    panel(k, (1.81, -0.485, 0), (1.81, -0.545, WALL), p["post"], e)            # the slab's two ends
    panel(k, (-1.81, -0.545, 0), (-1.81, -0.485, WALL), p["post"], e)
    for x in POSTS:                                                            # the rear posts, standing up to the rail
        a, b = max(x - 0.045, -1.81), min(x + 0.045, 1.81)
        u = p["post"].uv(0, 0.9, 0.09, 1.04)
        panel(k, (a, -0.49, WALL), (b, -0.49, 1.036), p["post"], u)
        panel(k, (b, -0.54, WALL), (a, -0.54, 1.036), p["post"], u)
    k.up(-1.81, 1.81, -0.545, -0.485, WALL, t)
    s = p["side"]
    v = s.uv(0, 0, s.mw, WALL)
    for x in POSTS:
        panel(k, (x + 0.03, 0.545, 0), (x + 0.03, -0.485, WALL), s, v)          # east face
        panel(k, (x - 0.03, -0.485, 0), (x - 0.03, 0.545, WALL), s, op.flip(v))  # west face
        k.up(x - 0.03, x + 0.03, -0.485, 0.545, WALL, t)
        panel(k, (x - 0.045, 0.545, 0), (x + 0.045, 0.545, 0.98), p["post"])    # the front post's face
        panel(k, (x + 0.045, 0.53, WALL), (x - 0.045, 0.53, 0.98), p["post"], p["post"].uv(0, 0.9, 0.09, 0.98))


def heap(k, p, cx, cz, rx, rz, base, top, piece, round_=False):
    """A mound: a six-sided ring at the slats and a point, with a shoulder ring between if it stands high."""
    u0, v0, u1, v1 = piece.uv()
    pts, uvs = [], []
    for i in range(6):
        a = 0.3 + i * np.pi / 3
        jog = (1.0, 0.88, 1.06, 0.94, 1.0, 0.86)[i]
        pts.append((cx + rx * jog * np.cos(a), base, cz - rz * jog * np.sin(a)))
        uvs.append(((u0 + u1) / 2 + 0.48 * (u1 - u0) * np.cos(a), (v0 + v1) / 2 + 0.48 * (v1 - v0) * np.sin(a)))
    tip, mid = (cx + 0.05, top, cz + 0.06), ((u0 + u1) / 2, (v0 + v1) / 2)
    ring, ruv = pts, uvs
    if round_:
        ring = [(cx + (q[0] - cx) * 0.62, base + (top - base) * 0.72, cz + (q[2] - cz) * 0.62) for q in pts]
        ruv = [(mid[0] + (u - mid[0]) * 0.6, mid[1] + (v - mid[1]) * 0.6) for u, v in uvs]
    for i in range(6):
        j = (i + 1) % 6
        if round_:
            k.quad_uv([pts[i], pts[j], ring[j], ring[i]], [uvs[i], uvs[j], ruv[j], ruv[i]])
        k.quad_uv([ring[i], ring[j], tip, tip], [ruv[i], ruv[j], mid, mid])


def model(s, p, far):
    k = op.Skin(s)
    walls(k, p)
    for bx, high in zip(BAYS, FRONT):
        d = p["drop"]
        u = d.uv(0, 0, d.mw, high)
        panel(k, (bx - 0.56, 0.502, 0), (bx + 0.56, 0.502, high), d, u)
        if not far:
            panel(k, (bx + 0.56, 0.468, 0), (bx - 0.56, 0.468, high), d, u)
            k.up(bx - 0.56, bx + 0.56, 0.468, 0.502, high, p["spare"].uv())
    # the top rail and the three blank bay markers
    k.box(-1.84, 1.84, 1.034, 1.076, -0.56, -0.44, p["rail"].uv(), "SN" if far else "SNEWU")
    for bx in BAYS:
        if far:
            panel(k, (bx - 0.15, -0.482, 1.075), (bx + 0.15, -0.482, 1.235), p["plaque"])
            continue
        panel(k, (bx - 0.15, -0.482, 1.065), (bx + 0.15, -0.482, 1.235), p["plaque"])
        panel(k, (bx + 0.15, -0.518, 1.065), (bx - 0.15, -0.518, 1.235), p["plaque"])
    heap(k, p, BAYS[0], 0.0, 0.53, 0.44, 0.34, 0.88, p["heap"], not far)
    heap(k, p, BAYS[1], 0.0, 0.54, 0.45, 0.26, 0.45, p["earth"])
    if not far:                                                             # two spare slats leaning on the right wall
        uv = p["spare"].uv()
        for z, x0, x1, y1 in ((-0.14, 1.96, 1.82, 0.92), (0.08, 1.98, 1.83, 0.90)):
            out = [(x0 + 0.017, 0.02, z + 0.07), (x0 + 0.017, 0.02, z - 0.07), (x1 + 0.017, y1, z - 0.07), (x1 + 0.017, y1, z + 0.07)]
            back = [(q[0] - 0.034, q[1], q[2]) for q in out]
            u0, v0, u1, v1 = uv
            along = [(u0, v0), (u0, v1), (u1, v1), (u1, v0)]
            k.quad_uv(out, along)
            k.quad_uv([back[1], back[0], back[3], back[2]], along)
            k.quad_uv([out[3], out[2], back[2], back[3]], along)
    return k


def trim(obj):
    """A mound's side is a quad with two corners on the tip: drop the empty half."""
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_area() < 1e-7], context="FACES")
    bm.to_mesh(obj.data)
    bm.free()


def build():
    oc.reset()
    solid = op.borrow_solid(kit_compost_bins, NAME)
    png = os.path.join(HERE, "data", NAME + "_sheet.png")
    s, p = paint(png)
    k = model(s, p, False)
    k.bake(strength=0.45, ground=(0.85, 0.5))
    trim(k.make(NAME, png))
    solid.name = "solid-colonly"
    op.export_painted(NAME, ROOT, "The painted compost bins: three slatted bays, the slats and gaps painted. Same solid shape "
                                  "as kit_compost_bins.")
    oc.reset()
    small = png.replace("_sheet", "_far_sheet")
    s.save(small, shrink=4)
    k = model(s, p, True)
    k.bake(strength=0.35, ground=(0.85, 0.5))
    trim(k.make(NAME + "_far", small))
    op.export_painted(NAME + "_far", ROOT, "From far off: the same picture a quarter the size.")


if __name__ == "__main__":
    build()
