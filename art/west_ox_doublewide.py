"""A double-wide with an aluminum skirt, porch steps and a strapped propane tank."""
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import west_ox_build as w
import oc_painter as op

import math

PLAN = w.Building(-4.05, 2.87, -7.57, 5.29, 0.60, 3.18, -1.25, 15.5, "#7e5136", "#d3c3a1", "trailer")


def paint(p):
    PLAN.walls(p, [(-3.04, 1.28), (0.57, 1.25), (1.93, 1.02)])
    r = p.add("roof", 7.22, 13.22, 34)
    op.tar(r)
    r.shade(r.box(3.54, 0, 3.68, 13.22), w.INK, 0.67)
    w.tarp(p.add("tarp", 3.95, 3.42, 66), "#4079ac")
    w.tin(p.add("skirt", 6.92, 0.45, 66), "#acaeaa", 0.38)
    r = p.add("propane", 2.35, 0.9, 86, "#ded5bb")
    r.fill(w.RUST, op.ramp(r.noise(0.14, 0.21), 0.55, 0.78), 0.85)
    r.fill("#5c4d40", (abs(r.X - 0.45) < 0.04) | (abs(r.X - 1.9) < 0.04))
    p.add("valve", 0.3, 0.2, 120, w.RUST)


def tank(m):
    if m.far:
        m.box("propane", 3.3, 4.2, 0.22, 1.12, 1.94, 4.6, sides="NSEWU")
        return
    for z in (2.53, 4.01):
        m.box("block", 3.44, 4.06, 0, 0.34, z - 0.12, z + 0.12)
    m.hit(3.3, 4.2, 0.22, 1.12, 1.94, 4.6)
    m.box("valve", 3.60, 3.9, 1.085, 1.25, 3.16, 3.39)
    rings = [(1.94, 0.025), (2.02, 0.31), (2.17, 0.45), (4.37, 0.45), (4.52, 0.31), (4.6, 0.025)]
    def point(section, i):
        z, r = section
        return (3.75 + r * math.cos(i * math.pi / 6), 0.67 + r * math.sin(i * math.pi / 6), z)
    for a, b in zip(rings, rings[1:]):
        for i in range(12):
            uv = m.p["propane"].uv((a[0] - 1.94) * 0.88, i * 0.075, (b[0] - 1.94) * 0.88, (i + 1) * 0.075)
            m.out.quad([point(a, i + 1), point(b, i + 1), point(b, i), point(a, i)], uv)


def model(m):
    PLAN.shell(m)
    PLAN.porch(m, -3.23, 1.36, 4, roof=False)
    m.box("skirt", -4.05, 2.87, 0, 0.45, -7.57, 5.29, sides="NSEW")
    PLAN.flat(m, 3.36)
    m.box("tarp", -1.19, 2.76, 3.36, 3.4 if m.far else 3.386, 1.73, 5.15, sides="U" if m.far else "NSEWU")
    if not m.far:
        for x in (-1.13, 2.7):
            m.box("timber", x - 0.035, x + 0.035, 3.38, 3.4, 1.8, 5.05, solid=False)
        for x in (-3.15, 1.27):
            for z in (5.42, 6.65):
                m.box("trim", x - 0.06, x + 0.06, 0.6, 1.48, z - 0.06, z + 0.06)
            m.box("timber", x - 0.075, x + 0.075, 1.47, 1.56, 5.31, 6.76)
    tank(m)


if __name__ == "__main__":
    w.build(__file__, 825, paint, model)
