"""The painted raised bed: today's `kit_raised_bed` (2.455 x 1.235 m, 0.60 m high, stakes to 1.34, frost cloth over the east half)
drawn the painted way: a painted box, faceted tomato bushes, lettuce, two hoops, and the cloth as its own part, `Cloth`,
still see-through (0.74). The planks, posts, brackets, soil and tomatoes are paint. No solid shape, as today.

Run with:  python3 art/build.py kit_raised_bed_painted
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import bpy
import numpy as np
import oc_build as oc
import oc_painter as op
from oc_painter import NIGHT, SOOT, STAIN, mix

ROOT = os.path.dirname(HERE)
NAME = "kit_raised_bed_painted"
X, Z, TOP = 1.2275, 0.6175, 0.60
TOMATOES = ((-0.86, -0.24), (-0.50, 0.22), (-0.18, -0.20))
CLOTH_AT = (0.58, 0.60, 0.0)


def planks(r, posts, seed_shade=True):
    """Three courses of cedar, the cap over them, posts and their steel corners."""
    r.fill("#9a7048")
    r.mottle(0.7, 0.12, 0.14)
    r.mottle(0.12, 0.05, 0.08)
    for y in (0.0, 0.19, 0.38):
        r.shade(r.box(0, y, r.mw, y + 0.016), NIGHT, 0.75)
        r.light(r.box(0, y + 0.172, r.mw, y + 0.188), "#ffe8c0", 0.25)
        for i, x in enumerate(posts):
            r.fill("#3a2a1c", r.oval(x, y + 0.10, 0.012, 0.012))
    r.fill("#aa8056", r.box(0, 0.555, r.mw, 0.60))
    r.shade(r.box(0, 0.54, r.mw, 0.556), NIGHT, 0.6)
    for x0, x1 in ((0, 0.05), (r.mw - 0.05, r.mw)):
        r.fill("#343b42", r.box(x0, 0, x1, 0.56))
    r.shade(1 - op.ramp(r.Y, 0.0, 0.16), SOOT, 0.55)
    r.shade(r.noise(0.5, 0.3, 2) ** 2, STAIN, 0.35)


def leaves(r, dark, light, fruit=0):
    r.fill(dark)
    for i in range(70):
        x, y = r.rng.uniform(0, r.mw), r.rng.uniform(0, r.mh)
        a = r.rng.uniform(0, np.pi)
        dx, dy = 0.05 * np.cos(a), 0.05 * np.sin(a)
        r.shade(r.line(x - dx, y - dy - 0.012, x + dx, y + dy - 0.012, 0.045), NIGHT, 0.45)
        r.fill(mix(dark, light, r.rng.uniform(0.2, 1.0)), r.line(x - dx, y - dy, x + dx, y + dy, 0.040))
    for i in range(fruit):
        x, y = r.rng.uniform(0.12, 0.88) * r.mw, r.rng.uniform(0.2, 0.75) * r.mh
        r.fill("#b83a2c", r.oval(x, y, 0.034, 0.034))
        r.light(r.oval(x - 0.01, y + 0.01, 0.012, 0.012), "#ffd0b0", 0.6)


def paint(png):
    s = op.Sheet(256, 512, seed=4303)
    p = {}
    r = p["front"] = s.place(232, 58, 2 * X, TOP, name="front")
    planks(r, (0.09, 1.23, 2.36))
    r = p["back"] = s.place(232, 58, 2 * X, TOP, name="back")
    planks(r, (0.09, 1.23, 2.36))
    r = p["end"] = s.place(116, 58, 2 * Z, TOP, name="end")
    planks(r, (0.09, 1.14))
    r = p["top"] = s.place(232, 116, 2 * X, 2 * Z, name="top")
    r.fill("#aa8056")
    r.mottle(0.6, 0.1, 0.14)
    for x in (0.10, r.mw - 0.10):
        r.shade(r.box(x, 0, x + 0.012, r.mh), NIGHT, 0.4)
    soil = r.box(0.10, 0.10, r.mw - 0.10, r.mh - 0.10)
    r.fill("#3d2b1d", soil)
    r.shade(soil * r.noise(0.09, 0.09, 2), NIGHT, 0.7)
    r.light(soil * op.ramp(r.noise(0.05, 0.05, 1), 0.62, 0.8), "#c9a878", 0.35)
    for y in (0.36, 0.88):
        r.light(soil * r.box(0, y - 0.05, r.mw, y + 0.05, 0.05), "#8a6440", 0.3)
    for i in range(12):                                                  # the greens under the cloth, and seedlings
        x, y = 1.45 + (i % 6) * 0.17, 0.33 if i < 6 else 0.88
        r.fill(("#2d5a38", "#558246")[i % 2], r.oval(x, y, 0.085, 0.085))
        r.light(r.oval(x - 0.02, y + 0.02, 0.035, 0.035), "#d0e890", 0.35)
    r.shade(1 - op.ramp(np.minimum(np.minimum(r.X - 0.10, r.mw - 0.10 - r.X), np.minimum(r.Y - 0.10, r.mh - 0.10 - r.Y)), 0.0, 0.10), NIGHT, 0.45 * soil.max())
    r = p["tomato"] = s.place(72, 72, 0.6, 0.6, name="tomato leaves")
    leaves(r, "#2a5232", "#679a48", fruit=6)
    r = p["lettuce"] = s.place(48, 48, 0.4, 0.4, name="lettuce leaves")
    leaves(r, "#47703a", "#93bd5c")
    r = p["stake"] = s.place(12, 56, 0.05, 0.8, name="stake")
    r.fill("#a17a50")
    r.mottle(0.05, 0.2, 0.2)
    r = p["hoop"] = s.place(12, 24, 0.05, 0.4, name="hoop")
    r.fill("#98a0a6")
    r.mottle(0.05, 0.08, 0.15)
    r = p["cloth"] = s.place(128, 72, 1.14, 0.66, name="frost cloth")
    r.fill("#ebeae2")
    r.mottle(0.25, 0.12, 0.07)
    for x in (0.06, 0.56, 1.08):                                         # the hoops under it, and its folds
        r.shade(r.box(x - 0.022, 0, x + 0.022, r.mh, 0.012), "#aab0b2", 0.7)
    for i in range(14):
        x = r.rng.uniform(0.05, 1.09)
        r.shade(r.line(x, 0, x + r.rng.uniform(-0.14, 0.14), r.mh, 0.035, 0.02), "#c4c2b6", 0.7)
    r = p["roll"] = s.place(64, 16, 0.6, 0.12, name="rolled edge")
    r.fill("#dddcd2")
    r.shade(r.noise(0.05, 0.03), "#9a988c", 0.6)
    r.shade(1 - op.ramp(r.Y, 0.0, 0.07), "#8c8a80", 0.6)
    s.save(png)
    return s, p


def quad4(k, pts, piece, **q):
    k.quad(pts, piece.uv(), **q)


def tri_fan(k, ring, tip, piece, up=True):
    """The sides of a pyramid on a four-cornered ring (seen anticlockwise from above), two triangles to a quad."""
    u0, v0, u1, v1 = piece.uv()
    um = (u0 + u1) / 2
    for i in range(0, 4, 1):
        a, b = ring[i], ring[(i + 1) % 4]
        if up:
            k.quad_uv([a, b, tip, tip], [(u0, v0), (u1, v0), (um, v1), (um, v1)])
        else:
            k.quad_uv([b, a, tip, tip], [(u0, v1), (u1, v1), (um, v0), (um, v0)])


def ring(cx, y, cz, r, turn):
    return [(cx + r * np.cos(turn + i * np.pi / 2), y, cz - r * np.sin(turn + i * np.pi / 2)) for i in range(4)]


def arch(x, half=0.54, base=0.59, peak=1.20):
    return [(x, base, -half), (x, base + (peak - base) * 0.68, -half * 0.72), (x, peak, 0.0),
            (x, base + (peak - base) * 0.68, half * 0.72), (x, base, half)]


def canopy(k, p, x0, x1, half, peak):
    """The cloth: four panels over the hoops, +z first from the ground."""
    pts = arch(0.0, half, 0.59, peak)[::-1]
    u0, v0, u1, v1 = p["cloth"].uv()
    for i in range(4):
        (_, ya, za), (_, yb, zb) = pts[i], pts[i + 1]
        va, vb = v0 + (v1 - v0) * i / 4, v0 + (v1 - v0) * (i + 1) / 4
        k.quad([(x0, ya, za), (x1, ya, za), (x1, yb, zb), (x0, yb, zb)], (u0, va, u1, vb))


def model(s, p, far):
    k = op.Skin(s)
    quad4(k, [(-X, 0, Z), (X, 0, Z), (X, TOP, Z), (-X, TOP, Z)], p["front"])
    quad4(k, [(X, 0, -Z), (-X, 0, -Z), (-X, TOP, -Z), (X, TOP, -Z)], p["back"])
    quad4(k, [(X, 0, Z), (X, 0, -Z), (X, TOP, -Z), (X, TOP, Z)], p["end"])
    quad4(k, [(-X, 0, -Z), (-X, 0, Z), (-X, TOP, Z), (-X, TOP, -Z)], p["end"])
    quad4(k, [(-X, TOP, Z), (X, TOP, Z), (X, TOP, -Z), (-X, TOP, -Z)], p["top"])
    for n, (tx, tz) in enumerate(TOMATOES):
        mid = ring(tx, TOP + 0.01 if far else 0.84, tz, (0.20, 0.23, 0.19)[n], 0.3 + n * 0.5)
        tri_fan(k, mid, (tx + 0.02, (1.18, 1.22, 1.14)[n], tz), p["tomato"])
        if far:
            continue
        tri_fan(k, mid, (tx, 0.58, tz), p["tomato"], up=False)
        st, w = p["stake"], 0.020
        quad4(k, [(tx - w, 1.05, tz), (tx + w, 1.05, tz), (tx + w, 1.34, tz), (tx - w, 1.34, tz)], st)
        quad4(k, [(tx + w, 1.05, tz), (tx - w, 1.05, tz), (tx - w, 1.34, tz), (tx + w, 1.34, tz)], st)
    if not far:
        for n, (lx, lz) in enumerate(((-0.88, 0.28), (-0.54, -0.28), (-0.22, 0.28), (0.30, -0.26), (0.66, 0.26), (0.95, -0.24))):
            tri_fan(k, ring(lx, TOP, lz, 0.17, 0.2 + n * 0.7), (lx, TOP + 0.13 + 0.03 * (n % 2), lz), p["lettuce"])
        for x in (0.06, 0.58):
            pts = arch(x)
            for i in range(4):
                (_, ya, za), (_, yb, zb) = pts[i], pts[i + 1]
                q = [(x + 0.018, ya, za), (x - 0.018, ya, za), (x - 0.018, yb, zb), (x + 0.018, yb, zb)]
                quad4(k, q, p["hoop"])
                quad4(k, [q[1], q[0], q[3], q[2]], p["hoop"])
    return k


def cloth_model(k, p, far):
    canopy(k, p, 0.02, 1.155, 0.565, 1.23)
    if far:
        return k
    end = arch(1.155, 0.565, 0.59, 1.23)
    u0, v0, u1, v1 = p["cloth"].uv()

    def uv(q):
        return (u0 + (u1 - u0) * (0.5 - q[2] / 1.14), v0 + (v1 - v0) * (q[1] - 0.59) / 0.64)
    for idx in ((4, 3, 2, 2), (4, 2, 1, 0)):                              # the closed east end
        pts = [end[i] for i in idx]
        k.quad_uv(pts, [uv(q) for q in pts])
    a, b = arch(0.02, 0.585, 0.59, 1.262)[::-1], arch(0.02, 0.535, 0.59, 1.19)[::-1]
    for i in range(4):                                                    # the gathered edge, rolled back
        k.quad([(-0.01, b[i][1], b[i][2]), (-0.01, a[i][1], a[i][2]), (-0.01, a[i + 1][1], a[i + 1][2]), (-0.01, b[i + 1][1], b[i + 1][2])],
               p["roll"].uv())
    return k


def trim(obj):
    """A pyramid's side is a quad with two corners on the tip: drop the empty half."""
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_area() < 1e-7], context="FACES")
    bm.to_mesh(obj.data)
    bm.free()


def build():
    oc.reset()
    png = os.path.join(HERE, "data", NAME + "_sheet.png")
    s, p = paint(png)
    k = model(s, p, False)
    k.bake(strength=0.45, ground=(0.88, 0.5))
    trim(k.make(NAME, png))
    c = cloth_model(op.Skin(s), p, False)
    c.colours = [[np.ones(3) * (0.82 if max(q[1] for q in quad[0]) < 1.0 else 1.0)] * 4 for quad in c.quads]
    c.quads = [(a, b, t, "frost_cloth") for a, b, t, _ in c.quads]          # its own material: see-through
    obj = c.make("Cloth", png)
    trim(obj)
    at = (CLOTH_AT[0], -CLOTH_AT[2], CLOTH_AT[1])
    for v in obj.data.vertices:
        v.co = [v.co[i] - at[i] for i in range(3)]
    obj.location = at
    m = obj.data.materials[0]
    m.node_tree.nodes.get("Principled BSDF").inputs["Alpha"].default_value = 0.74
    m.surface_render_method = "BLENDED"
    op.export_painted(NAME, ROOT, "The painted raised bed, two parts: the bed and `Cloth` (frost cloth, alpha 0.74). No solid shape, as "
                                  "kit_raised_bed.")
    oc.reset()
    small = png.replace("_sheet", "_far_sheet")
    s.save(small, shrink=4)
    k = model(s, p, True)
    cloth_model(k, p, True)
    k.bake(strength=0.35, ground=(0.88, 0.5))
    trim(k.make(NAME + "_far", small))
    op.export_painted(NAME + "_far", ROOT, "From far off: box, three bushes and the cloth, one surface.")


if __name__ == "__main__":
    build()
