"""Sixteen timber treads. From yard at +Z to the full 3 m rise at -Z."""
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import west_ox_levee_build as w


def paint(p):
    w.timber(p)
    r = p.add("step", 2, 0.375, 210, "#b49572")
    r.mottle(0.48, 0.013, 0.28)
    r.shade(abs(r.Y - 0.188) < 0.008, w.INK, 0.91)
    r.light(abs(r.X - 1) < 0.44 + 0.14 * r.noise(0.14, 0.06), w.BONE, 0.23)
    for x in (0.125, 1, 1.875):
        for y in (0.09, 0.275):
            r.fill(w.INK, r.oval(x, y, 0.017, 0.017))
    r.fill("#e3b34e", (r.Y < 0.045) & (r.noise(0.07, 0.02) > 0.29))
    r = p.add("flight", 2, 6, 57, "#b99b77")
    r.shade(r.Y % 0.375 < 0.075, w.INK, 0.82)
    r.light(r.Y % 0.375 > 0.33, w.BONE, 0.65)


def model(m):
    for x in (-0.875, 0.875):
        for z in (-2.83, -0.04):
            top = (3 - z) / 2 - 0.12
            m.box("pile", x - 0.09, x + 0.09, 0, top, z - 0.09, z + 0.09, sides="NSEW", solid=True)
        if not m.far:
            m.beam("beam", (x, 1.44, -2.81), (x, 2.11, -1.58), 0.125, 0.14, solid=True)
    for x in (-0.875, 0.875) if m.far else (-0.875, 0, 0.875):
        m.beam("beam", (x, 0.101, 2.55), (x, 2.845, -2.95), 0.15, 0.21, caps=True, solid=True)
    if m.far:
        m.out.quad([(-1, 0.095, 3), (1, 0.095, 3), (1, 3, -3), (-1, 3, -3)], m.p["flight"].uv())
        m.out.quad([(-1, 2.91, -3), (1, 2.91, -3), (1, 0.005, 3), (-1, 0.005, 3)], m.p["beam"].uv())
        for x in (-1, 1):
            pts = [(x, 0.005, 3), (x, 2.91, -3), (x, 3, -3), (x, 0.095, 3)]
            m.out.quad(pts[::x], m.p["beam"].uv())
        m.out.south(-1, 1, 0.005, 0.095, 3, m.p["rail"].uv())
        m.out.north(-1, 1, 2.91, 3, -3, m.p["beam"].uv())
    else:
        for i in range(16):
            y, z = (i + 1) * 3 / 16, 3 - i * 0.375
            m.box("worn" if i in (3, 11) else "beam", -1, 1, y - 0.095, y, z - 0.375, z,
                  faces={"U": "step"})
        # The capsule catches the second nosing on individual step boxes.
        # A sloped slab through the tread centers leaves the underside open.
        top = [(-1, 0.09375, 3), (1, 0.09375, 3), (1, 3, -2.8125), (-1, 3, -2.8125)]
        base = [(x, y - 0.09375, z) for x, y, z in top]
        uv = m.p["beam"].uv()
        m.solid.quad(top, uv)
        m.solid.quad(base[::-1], uv)
        for i in range(4):
            j = (i + 1) % 4
            m.solid.quad([base[i], base[j], top[j], top[i]], uv)
        m.hit(-1, 1, 2.90625, 3, -3, -2.8125)
        m.box("beam", -0.965, 0.965, 0, 0.0925, 2.48, 2.92, solid=True)


if __name__ == "__main__":
    w.build(__file__, 832, paint, model)
