"""Tin shelter with a low middle rafter and a torn olive side curtain."""
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import west_ox_build as w
import oc_painter as op


def paint(p):
    p.common("#725039")
    w.tin(p.add("tin", 4.2, 5.5, 66), "#898577", 0.97)
    w.tarp(p.add("curtain", 4.97, 1.92, 52), "#66714a")
    r = p["curtain"]
    r.fill("#b6a570", r.box(1.12, 0.51, 1.77, 1.08), 0.78)
    r.raised(1.12, 0.51, 1.77, 1.08, 0.018)
    op.weather(r)


def model(m):
    profile = [(-2.75, 2.5), (-0.22, 2.31), (2.75, 2.6)]
    for i, ((z, a), (end, b)) in enumerate(zip(profile, profile[1:])):
        m.slope("tin", -2.1, 2.1, z, end, a, b, 0.095, "iron")
    for z, y in ((-2.45, 2.41), (-0.22, 2.23), (2.45, 2.5)):
        for x in (-1.86, 1.86):
            if m.far and z == -0.22:
                continue
            m.box("timber", x - 0.083, x + 0.083, 0, y, z - 0.085, z + 0.085, sides="NSEW")
            if not m.far:
                m.box("block", x - 0.14, x + 0.14, 0, 0.18, z - 0.14, z + 0.14)
        if not m.far:
            m.box("trim", -2.02, 2.02, y - 0.15, y, z - 0.07, z + 0.07)
    line = [(-2.46, 2.32, 0.44), (-1.3, 2.15, 0.32), (-0.22, 2.19, 0.41),
            (0.97, 2.1, 0.23), (2.46, 2.35, 0.79)]
    for i, ((a, top, base), (b, h, low)) in enumerate(zip(line, line[1:])):
        x = 1.75 - 0.09 * (i % 2)
        y = 1.75 - 0.09 * ((i + 1) % 2)
        pts = [(x, base, a), (y, low, b), (1.76, h, b), (1.76, top, a)]
        uv = m.p["curtain"].uv(a + 2.46, 0, b + 2.46, 1.92)
        m.out.quad(pts, uv)
        m.out.quad(pts[::-1], uv)
        m.hit(1.66, 1.78, min(base, low), max(top, h), a, b)


if __name__ == "__main__":
    w.build(__file__, 829, paint, model, (512, 640))
