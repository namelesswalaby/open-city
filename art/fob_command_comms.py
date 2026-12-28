"""Radio trailer on four screw jacks, telescoping antenna and tilted receiver dish."""
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fob_command_build as kit
import math
import oc_painter as op


def paint(p):
    kit.hardware(p)
    r = p.add("radio van", 5.1, 2.44, 106, "#c4b998")
    kit.siding(r, 0.51)
    r.fill(kit.SLATE, r.Y < 0.72)
    r.fill(kit.YELLOW, r.box(0, 0.74, 5.1, 0.82))
    kit.stencil(r, "SIGNALS", 1.73, 1.71, 2.89, 0.52, kit.SLATE)
    kit.vent(r, 0.27, 0.94, 1.32, 0.37)
    for x in (1.89, 2.39, 2.89):
        r.fill(kit.STEEL, r.box(x - 0.19, 0.93, x + 0.19, 1.29))
        r.fill(kit.DARK, r.oval(x, 1.11, 0.126, 0.126))
        r.fill(kit.YELLOW, r.oval(x, 1.11, 0.046, 0.046))
    op.door(r, 3.43, 0, 4.61, 2.21, kit.OLIVE, glass=False)
    op.window(r, 3.59, 1.36, 4.45, 1.94, blinds=(0.1,), frame=kit.DARK, lights=False)
    p.lit(r, "#f9c670", r.box(3.69, 1.47, 4.35, 1.77))
    r = p.add("rear", 2.36, 2.44, 89, kit.OLIVE)
    kit.siding(r)
    kit.vent(r, 0.24, 1.35, 1.88, 0.77)
    kit.hazard(r, 0.12, 0.09, 2.12, 0.21)
    kit.stencil(r, "R-02", 1.18, 0.81, 1.57, 0.51)
    r = p.add("hub", 1, 1, 156, kit.DARK)
    for radius, color in [(0.42, "#171e21"), (0.32, kit.STEEL), (0.27, kit.SLATE), (0.14, kit.SAND)]:
        r.fill(color, r.oval(0.5, 0.5, radius, radius))
    for i in range(6):
        a = math.pi * i / 3
        r.fill(kit.SAND, r.oval(0.5 + 0.2 * math.cos(a), 0.5 + 0.2 * math.sin(a), 0.028, 0.028))
    p.add("ceramic", 1, 1, 98, "#d8d6bf")
    r = p.add("beacon", 0.18, 0.18, 175, "#bd3925")
    p.lit(r, "#ff3017")


def dish(m):
    # A shallow bowl with a darker back. Its local vertical leans away from the front.
    n = 6 if m.far else 8
    for face in (1, -1):
        def point(i, r):
            a = math.tau * i / n
            h = math.sin(a) * r
            d = 0.29 * r + 0.032 * face
            return (1 + math.cos(a) * r, 4.06 + h * 0.8 + d * 0.6, -0.18 - h * 0.6 + d * 0.8)
        for i in range(n):
            pts = [point(i, 0.07), point(i, 0.8), point(i + 1, 0.8), point(i + 1, 0.07)]
            m.out.quad(pts[::face], m.p["ceramic" if face == 1 else "steel"].uv())
            if face == 1 and not m.far:
                a, b = pts[1:3]
                m.out.quad([a, (a[0], a[1] - 0.0384, a[2] - 0.0512),
                            (b[0], b[1] - 0.0384, b[2] - 0.0512), b], m.p["rail"].uv())
    m.box("steel", 0.87, 1.13, 3.2, 4.16, -0.34, -0.1, sides="NSEW")
    if not m.far:
        m.box("rail", 0.91, 1.09, 3.98, 4.18, -0.18, 0.26)
        m.hit(0.3, 1.7, 3.61, 4.73, -0.42, 0.38)


def model(m):
    m.box("rear", -3, 2.1, 0.65, 3.09, -1.18, 1.18, sides="NSEWD",
          faces={"S": "radio van", "N": "radio van", "U": "steel", "D": "rail"})
    m.box("rail", -3, 2.1, 3.09, 3.2, -1.25, 1.25, sides="NSEWU", faces={"U": "paint"})
    if not m.far:
        for a, b in [(-1.25, -1.18), (1.18, 1.25)]:
            m.out.down(-3, 2.1, a, b, 3.09, m.p["rail"].uv())
    m.box("steel", 2.1, 3, 0.52, 0.79, -0.14, 0.14, sides="SEUN" if m.far else "NSEWUD")
    for x in (-2.74, 1.86):
        for z in (-1, 1):
            m.box("steel", x - 0.083, x + 0.083, 0, 0.65, z - 0.083, z + 0.083,
                  sides="NS" if m.far else "NSEW")
            if not m.far:
                m.box("rail", x - 0.18, x + 0.18, 0, 0.09, z - 0.18, z + 0.18, sides="NSEWU")
    if m.far:
        m.box("rubber", -1.25, -0.35, 0.045, 0.75, -1.24, 1.24, sides="NSD")
    else:
        for a, b in [(-1.24, -0.87), (0.87, 1.24)]:
            kit.drum(m, -0.8, 0.5, [(a, 0.455), (b, 0.455)], "rubber", "hub", n=8)
        m.box("rail", -2.97, 2.09, 0.49, 0.65, -1, 1, sides="NSEWD")
        m.box("steel", -2.34, -2.06, 3.2, 4.66, -0.14, 0.14, sides="NSEWU")
        m.box("rail", -2.3, -2.1, 4.66, 5.87, -0.1, 0.1, sides="NSEWU")
    m.box("ceramic", -2.26, -2.14, 3.2 if m.far else 5.87, 6.82, -0.06, 0.06, sides="NSEW")
    m.box("beacon", -2.29, -2.11, 6.82, 7, -0.09, 0.09, sides="NSEWU")
    dish(m)


if __name__ == "__main__":
    kit.build(__file__, 452, paint, model, (768, 640))
