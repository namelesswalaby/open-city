"""Command post. Level aisle through the sandbag returns, map desk left, duty counter right."""
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fob_command_build as kit
import oc_painter as op
import numpy as np


def paint(p):
    kit.hardware(p)
    r = p.add("front", 11.6, 3.4, 68, kit.SAND)
    kit.siding(r, 0.58)
    r.fill(kit.OLIVE, r.Y < 1.1, 0.86)
    r.fill(kit.SLATE, r.box(4.83, 0, 6.77, 2.63))
    r.fill("#211f1b", r.box(5, 0, 6.6, 2.4))
    for x in (0.6, 7.8):
        op.window(r, x, 1.24, x + 3.2, 2.33, blinds=(0.28, 0.41, 0.23, 0.14),
                  frame=kit.DARK, trim=kit.SLATE, sash=False, lights=False)
        kit.vent(r, x, 2.8, 0.94, 0.37)
    panes = ((r.X > 0.75) & (r.X < 3.65)) | ((r.X > 7.95) & (r.X < 10.85))
    p.lit(r, "#e4aa58", panes * (r.Y > 1.4) * (r.Y < 1.91) * ((r.X - 0.6) % 0.8 > 0.09))
    r = p.add("end", 6.4, 3.4, 50, kit.OLIVE)
    kit.siding(r, 0.64)
    r.fill(kit.SLATE, r.box(0, 0.96, 6.4, 2.46), 0.93)
    r.fill(kit.YELLOW, r.box(0, 0.78, 6.4, 0.88))
    kit.stencil(r, "TOADHOP", 3.2, 1.72, 4.55, 0.76)
    r = p.add("roof", 12, 6.8, 29, "#73817d")
    kit.siding(r, 0.48)
    r.shade(r.Y % 3.4 < 0.08, kit.DARK, 0.8)
    r = p.add("sign", 4.6, 0.74, 118, kit.SLATE)
    r.raised(0, 0, 4.6, 0.74, 0.036)
    kit.stencil(r, "COMMAND", 1.92, 0.37, 3.34, 0.44)
    r.fill(kit.YELLOW, r.box(3.74, 0.06, 4.53, 0.68))
    kit.stencil(r, "01", 4.13, 0.37, 0.65, 0.39, kit.DARK)
    r = p.add("air handler", 2.1, 0.7, 87, "#a6a892")
    kit.vent(r, 0.09, 0.09, 1.54, 0.52)
    r = p.add("burlap", 1.34, 0.3, 146, "#c2ad7d")
    u, v = r.X % 0.67, r.Y
    r.shade(1 - np.sin(u * np.pi / 0.67) * np.sin(v * np.pi / 0.3), "#463b24", 0.69)
    r.shade((u < 0.02) | (v < 0.02), kit.DARK, 0.56)
    r.fill("#dfcd98", (v > 0.245) & (v < 0.258) & (u % 0.044 < 0.028))
    r.mottle(0.012, 0.014, 0.19)
    r = p.add("floor", 4, 3, 46, "#888978")
    r.shade((r.X % 0.5 < 0.016) | (r.Y % 0.5 < 0.016), kit.DARK, 0.56)
    r = p.add("room", 5.6, 3.4, 37, "#d2c9a9")
    kit.siding(r, 0.8)
    r.fill("#536453", r.Y < 1, 0.88)
    r = p.add("map", 2.8, 1.8, 112, "#dacfac")
    r.fill("#809868", r.noise(0.42, 0.28) > 0.5, 0.8)
    r.fill("#426f76", abs(r.X - 1.56 - 0.22 * np.sin(4 * r.Y)) < 0.09)
    r.fill(kit.STEEL, (r.X % 0.2 < 0.009) | (r.Y % 0.2 < 0.009), 0.6)
    for x, y, a, b in [(0.23, 0.61, 1.73, 1.23), (1.73, 1.23, 2.42, 0.8), (1, 0.95, 0.76, 1.62)]:
        r.fill("#a53d24", r.line(x, y, a, b, 0.025))
        r.fill("#a53d24", r.oval(a, b, 0.064, 0.064))
    r.raised(0, 0, 2.8, 1.8, 0.05, sunk=True)
    r = p.add("counter", 3, 1, 64, kit.OLIVE)
    kit.siding(r, 0.5)
    r.fill(kit.SLATE, r.box(0.56, 0.22, 2.44, 0.78))
    kit.stencil(r, "DUTY DESK", 1.5, 0.5, 1.67, 0.29)


def model(m):
    p, k = m.p, m.out
    m.box("rail", -5.8, 5.8, 0, 0.06, -3.8, 2.6, faces={"U": "floor"})
    m.box("end", -5.8, 5.8, 0.06, 3.46, -3.8, 2.6, sides="EW", solid=False)
    k.north(-5.8, 5.8, 0.06, 3.46, -3.8, p["end"].uv(), us=(0.5,))
    m.box("rail", -6, 6, 3.46, 3.7, -4, 2.8, faces={"U": "roof"})
    m.box("steel", 2.2, 4.3, 3.7, 4.4, -2.2, -0.8, sides="NSEWU",
          faces={"S": "air handler", "E": "air handler"})
    m.box("rail", -1.7, 1.7, 2.61, 2.76, 2.6, 4, sides="SEWUD", faces={"D": "lamp"})
    m.box("rail", -2.3, 2.3, 2.76, 3.5, 3.81, 4, sides="NSEWU", faces={"S": "sign"})
    for x in (-1.58, 1.58):
        if m.far:
            m.box("burlap", x - 0.68, x + 0.68, 0, 1.2, 2.6, 4, sides="SEWU")
            continue
        m.hit(x - 0.68, x + 0.68, 0, 1.2, 2.6, 4)
        for i in range(4):
            a = x + (0.038 if i % 2 else -0.038)
            # Pinched seams, rounded shoulders and a small stagger between lifts.
            def course(y, inset):
                w, d = 0.67 - inset, 0.7 - inset
                return [(a + u, i * 0.3 + y, 3.3 + v) for u, v in
                        [(-w, d - 0.1), (-w + 0.1, d), (w - 0.1, d), (w, d - 0.1),
                         (w, -d + 0.1), (w - 0.1, -d), (-w + 0.1, -d), (-w, -d + 0.1)]]
            seam, bulge, top = course(0, 0.052), course(0.145, 0), course(0.3, 0.052)
            cloth = p["burlap"]
            for lower, upper, v in [(seam, bulge, 0), (bulge, top, 0.15)]:
                for j in range(8):
                    n = (j + 1) % 8
                    uv = cloth.uv(0, v, 1.34 if j % 2 else 0.14, v + 0.15)
                    k.quad([lower[j], lower[n], upper[n], upper[j]], uv)
            k.quad([top[j] for j in [0, 3, 4, 7]], cloth.uv())
            for indices in ([1, 2, 3, 0], [7, 4, 5, 6]):
                k.quad([top[j] for j in indices], cloth.uv(0, 0, 1.34, 0.05))
    if m.far:
        k.south(-5.8, 5.8, 0.06, 3.46, 2.6, p["front"].uv())
        return
    for x in (-5.78, -1.42, 1.42, 5.78):
        m.box("rail", x - 0.07, x + 0.07, 0, 3.46, 2.58, 2.71, sides="SEW")
    for x in (-1.36, 1.36):
        m.box("steel", x - 0.05, x + 0.05, 1.2, 2.61, 3.78, 3.88, sides="NSEW")
    for x in (-3.6, 3.6):
        m.box("rail", x - 1.74, x + 1.74, 2.42, 2.51, 2.6, 3.08, sides="SEWUD")
    for a, b, low in [(-5.8, -0.8, 0.06), (0.8, 5.8, 0.06), (-0.8, 0.8, 2.46)]:
        k.south(a, b, low, 3.46, 2.6, p["front"].uv(a + 5.8, low - 0.06, b + 5.8, 3.4))
        m.hit(a, b, low, 3.46, 2.44, 2.6)
        m.room.north(a, b, low, 3.46, 2.44, p["room"].uv())
    k.down(-0.8, 0.8, 2.44, 2.6, 2.46, p["rail"].uv())
    for x, face in [(-0.8, k.east), (0.8, k.west)]:
        face(2.44, 2.6, 0.06, 2.46, x, p["rail"].uv())
    m.hit(-5.8, 5.8, 0.06, 3.46, -3.8, -3.64)
    m.room.south(-5.64, 5.64, 0.06, 3.46, -3.64, p["room"].uv())
    for x, edge, face in [(-5.64, -5.8, m.room.east), (5.64, 5.8, m.room.west)]:
        m.hit(min(x, edge), max(x, edge), 0.06, 3.46, -3.8, 2.6)
        face(-3.64, 2.44, 0.06, 3.46, x, p["room"].uv())
    for x in (-2.4, 2.9):
        m.box("rail", x - 1, x + 1, 3.36, 3.46, -1.1, -0.78, faces={"D": "lamp"}, room=True)
    m.box("rail", -3.8, -1, 0.82, 0.94, -1.4, 0.4, faces={"U": "map"}, room=True)
    for x in (-3.6, -1.2):
        m.box("paint", x - 0.08, x + 0.08, 0.06, 0.82, -1.27, 0.27, room=True)
    m.box("paint", 1.4, 4.4, 0.06, 1, -1.45, -0.65, faces={"S": "counter"}, room=True)
    m.box("steel", 1.33, 4.47, 1, 1.1, -1.51, -0.59, room=True)
    m.box("rail", -2, 2, 0.94, 3.05, -3.64, -3.55, faces={"S": "map"}, room=True)


if __name__ == "__main__":
    kit.build(__file__, 451, paint, model)
