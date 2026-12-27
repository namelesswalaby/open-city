"""Clapboard shotgun on block piers, with a patched ridge and a tin porch."""
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import west_ox_build as w
import oc_painter as op

import oc_house as house

PLAN = w.Building(-2.4, 2.4, -5.58, 3.54, 0.48, 3.16, -1.04, 11.5, "#44625b", "#cfbb8b", "house")


def paint(p):
    PLAN.walls(p, [(0.97, 1.44)])
    house.roofing(p.add("roof", 9.46, 2.8, 48), "#695447", mend=4, moss=0.65)
    w.tin(p.add("awning", 5.2, 1.61, 58), "#978f80", 0.85)
    gable = p.add("gable", 4.8, 1.0, 66)
    op.siding(gable, "#b7a575", worn=0.9)
    gable.fill(w.INK, gable.box(2.11, 0.22, 2.69, 0.57))
    gable.fill(w.BONE, gable.box(2.11, 0.22, 2.69, 0.57) * (gable.Y % 0.075 < 0.031))
    r = p.add("cooler", 0.94, 0.46, 138, "#b9b7a3")
    r.fill(w.INK, r.box(0.05, 0.06, 0.88, 0.4))
    r.fill("#999a91", r.box(0.05, 0.06, 0.88, 0.4) * (r.Y % 0.05 < 0.024))
    r.fill(w.RUST, r.noise(0.12, 0.11) > 0.65, 0.8)
    p["front"].drip(3.02, 0.86, 0.59, 0.11, w.RUST)
    w.lettering(p["front"], "619", "slab", 2.25, 1.69, 0.38, 0.18, w.INK)


def model(m):
    PLAN.shell(m)
    PLAN.porch(m, -2.6, 2.6, 3)
    house.gable_roof(m.out, m.p["roof"], m.p["trim"], "z", 0, -5.75, 3.71, 2.6, 3.23, 4.2, far=m.far)
    for sign, z in ((1, 3.54), (-1, -5.58)):
        x = 2.4 * sign
        u0, v0, u1, v1 = m.p["gable"].uv()
        mid = (u0 + u1) / 2
        m.out.quad_uv([(-x, 3.16, z), (x, 3.16, z), (0.08 * sign, 4.1, z), (-0.08 * sign, 4.1, z)],
                      [(u0, v0), (u1, v0), (mid + 5, v1), (mid - 5, v1)])
    for side in (-1, 1):
        a, b = sorted((0, side * 2.6))
        # Slopes are oriented along Z. Rotate the collision slab into the same ridge.
        ends = [(a, 4.2 - abs(a) * 0.97 / 2.6), (b, 4.2 - abs(b) * 0.97 / 2.6)]
        top = [(x, y, 3.71) for x, y in ends] + [(x, y, -5.75) for x, y in ends[::-1]]
        m.solid.quad(top, (0, 0, 1, 1))
    if m.far:
        m.box("block", -2.25, 2.25, 0, 0.33, -5.45, 3.42, sides="NSEW")
    else:
        for x in (-2.17, 0, 2.17):
            for z in (-5.36, -2.48, 0.4, 3.32):
                m.box("block", x - 0.21, x + 0.21, 0, 0.33, z - 0.19, z + 0.19, sides="NSEW")
        m.box("iron", 0.5, 1.44, 1.28, 1.74, 3.54, 3.98, faces={"S": "cooler"})
        for x in (0.54, 1.35):
            m.box("trim", x, x + 0.05, 1.23, 1.28, 3.54, 4.0)


if __name__ == "__main__":
    w.build(__file__, 824, paint, model, (1024, 768))
