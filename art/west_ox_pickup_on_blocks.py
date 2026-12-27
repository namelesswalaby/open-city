"""A stripped blue-green pickup, facing broadside to the street. Bed tied down with a sagging tarp."""
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import west_ox_build as w
import oc_painter as op


PAINT = "#53837f"


def paint(p):
    p.common(PAINT)
    r = p.add("body", 4.8, 0.69, 100, PAINT)
    r.fill("#cdb88e", r.box(0, 0.39, 4.8, 0.49))
    r.fill(w.RUST, op.ramp(r.noise(0.26, 0.12) + 0.42 * (1 - op.ramp(r.Y, 0, 0.3)), 0.56, 0.78))
    r.shade(r.Y < 0.055, w.INK, 0.76)
    r.raised(2.13, 0.12, 3.47, 0.68, 0.022, sunk=True)
    r.fill(w.INK, r.box(2.21, 0.51, 2.47, 0.567))
    r.fill("#e16e46", r.box(0, 0.33, 0.13, 0.65))
    r.drip(2.29, 0.54, 0.32, 0.065, w.RUST)
    glass = p.add("cab", 1.38, 0.69, 145, PAINT)
    op.pane(glass, 0.085, 0.035, 1.295, 0.602, lights=False)
    glass.fill("#365150", glass.box(1.04, 0.02, 1.1, 0.63))
    r = p.add("windshield", 1.84, 0.68, 100, PAINT)
    op.pane(r, 0.066, 0.05, 1.774, 0.601, lights=False)
    for x, y in ((1.4, 0.27), (0.77, 0.51), (1.1, 0.05)):
        r.fill("#b9c5bd", r.line(1.16, 0.34, x, y, 0.012))
    r = p.add("grille", 1.92, 0.69, 120, PAINT)
    r.fill(w.INK, r.box(0.05, 0.1, 1.87, 0.55))
    r.fill("#aaaa9b", r.box(0.46, 0.15, 1.46, 0.52) * (r.Y % 0.072 < 0.028))
    for x in (0.25, 1.67):
        r.fill("#c6b498", r.oval(x, 0.33, 0.16, 0.16))
        r.fill("#625c4c" if x < 1 else "#e7d9ab", r.oval(x, 0.33, 0.125, 0.125))
    r = p.add("tailgate", 1.92, 0.69, 86, PAINT)
    r.raised(0.18, 0.12, 1.74, 0.62, 0.03, sunk=True)
    for x in (0.03, 1.77):
        r.fill("#9a3725", r.box(x, 0.14, x + 0.12, 0.59))
    op.weather(r)
    w.tarp(p.add("tarp", 2.04, 2, 101), "#67704d")


def model(m):
    k, p = m.out, m.p
    if m.far:
        m.box("body", -2.4, 2.4, 0.34, 1.03, -0.96, 0.96,
              faces={"E": "grille", "W": "tailgate", "U": "trim"})
    else:
        # Raise the lower edge at both empty wheel arches. Leave the hubs out.
        edges = [(-2.4, 0.34)]
        for x in (-1.49, 1.53):
            edges += [(x + u, y) for u, y in ((-0.49, 0.34), (-0.4, 0.66), (-0.27, 0.81),
                                             (0.27, 0.81), (0.4, 0.66), (0.49, 0.34))]
        edges.append((2.4, 0.34))
        for (a, y), (b, h) in zip(edges, edges[1:]):
            for side in (-1, 1):
                z = side * 0.96
                u, v, u1, v1 = p["body"].uv(2.4 + a, y - 0.34, 2.4 + b, 0.69)
                v2 = p["body"].uv(0, h - 0.34, 1, 0.69)[1]
                pts = [(a, y, z), (b, h, z), (b, 1.03, z), (a, 1.03, z)]
                k.quad_uv(pts[::side], [(u, v), (u1, v2), (u1, v1), (u, v1)][::side])
            k.quad([(a, y, -0.96), (b, h, -0.96), (b, h, 0.96), (a, y, 0.96)], p["iron"].uv())
            m.hit(a, b, min(y, h), 1.03, -0.96, 0.96)
        k.east(-0.96, 0.96, 0.34, 1.03, 2.4, p["grille"].uv())
        k.west(-0.96, 0.96, 0.34, 1.03, -2.4, p["tailgate"].uv())
        k.up(-2.4, 2.4, -0.96, 0.96, 1.03, p["trim"].uv())
        for x in (-1.49, 1.53):
            m.box("iron", x - 0.09, x + 0.09, 0.38, 0.54, -0.67, 0.67)
            for z in (-0.48, 0.48):
                m.box("iron", x - 0.063, x + 0.063, 0.52, 0.83, z - 0.05, z + 0.05)
    for x in (-0.76, 0.79):
        for z in (-0.63, 0.63):
            m.box("block", x - 0.22, x + 0.22, 0, 0.34, z - 0.14, z + 0.14, sides="NSEW")
    for a in (-2.5, 2.37):
        m.box("iron", a, a + 0.13, 0.31, 0.46, -0.985, 0.985, sides="NS" + ("W" if a < 0 else "E") + "UD" if m.far else "NSEWUD")
    for s in (-1, 1):
        pts = [(-0.34, 1.03, s * 0.94), (1.21, 1.03, s * 0.94),
               (0.81, 1.66, s * 0.81), (-0.24, 1.66, s * 0.81)]
        k.quad(pts[::s], p["cab"].uv())
    k.quad([(1.21, 1.03, 0.94), (1.21, 1.03, -0.94),
            (0.81, 1.66, -0.81), (0.81, 1.66, 0.81)], p["windshield"].uv())
    k.quad([(-0.34, 1.03, -0.94), (-0.34, 1.03, 0.94), (-0.24, 1.66, 0.81),
            (-0.24, 1.66, -0.81)], p["windshield"].uv())
    m.box("trim", -0.29, 0.86, 1.65, 1.7, -0.85, 0.85, sides="NSEWU")
    m.hit(-0.34, 1.14, 1.03, 1.65, -0.91, 0.91)
    for a, b in ((0.0, 1.0), (-1.0, 0.0)):
        ya, yb = 1.05 + 0.17 * abs(a), 1.05 + 0.17 * abs(b)
        k.quad([(-2.4, yb, b), (-0.36, yb, b), (-0.36, ya, a), (-2.4, ya, a)],
               p["tarp"].uv(0, 1 - b, 2.04, 1 - a))
        k.quad([(-2.4, 1.03, a), (-2.4, 1.03, b), (-2.4, yb, b), (-2.4, ya, a)], p["tarp"].uv())
        k.quad([(-0.36, 1.03, b), (-0.36, 1.03, a), (-0.36, ya, a), (-0.36, yb, b)], p["tarp"].uv())
    for z in (-1, 1):
        pts = [(-2.4, 0.91, z), (-0.36, 0.86, z), (-0.36, 1.22, z), (-2.4, 1.22, z)]
        k.quad(pts[::z], p["tarp"].uv(0, 0, 2.04, 0.36))
    m.hit(-2.4, -0.36, 1.03, 1.17, -1, 1)


if __name__ == "__main__":
    w.build(__file__, 830, paint, model, (768, 512))
