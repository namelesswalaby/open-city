"""The Sluice, a roadside block bar with a glowing spillway sign."""
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import west_ox_build as w
import oc_painter as op

import numpy as np

PLAN = w.Building(-5.85, 5.85, -4.07, 2.23, 0.16, 3.11, -1.45, 8.5, "#694036", "#897965", "bar")


def paint(p):
    PLAN.walls(p, [(-4.08, 1.87), (1.18, 1.66), (4.04, 1.66)])
    op.tar(p.add("roof", 12, 6.66, 31))
    w.tin(p.add("awning", 11.84, 2.02, 47), "#716d62", 0.86)
    r = p.add("neon", 6.72, 1.28, 128, "#252e32")
    r.raised(0.02, 0.02, 6.7, 1.26, 0.045)
    mask = w.signs.write(r, "THE SLUICE", "round", 3.36, 0.41, w.signs.fitted("THE SLUICE", "round", 6.0, 0.67))
    for x in (0.29, 3.66):
        wave = r.box(x, 0.12, x + 2.77, 0.34) * (abs(r.Y - 0.23 - 0.055 * np.sin(r.X * 12)) < 0.024)
        mask = np.maximum(mask, wave)
    haze = w.signs.fat(r, mask, 0.064)
    r.light(haze, "#ec5819", 0.46)
    r.fill("#ffb45c", mask)
    p.lit(r, "#ff812c", np.maximum(mask, haze * 0.38))
    r = p.add("steel frame", 0.15, 2.26, 112, "#71513c")
    r.fill("#b85b2e", r.noise(0.06, 0.13) > 0.52)
    r.light(r.X < 0.023, "#d9b887", 0.5)
    w.lettering(p["front"], "21 AND UP", "gothic", 5.74, 1.56, 0.98, 0.16)


def model(m):
    PLAN.shell(m)
    PLAN.flat(m, 3.27)
    m.box("block", -5.99, 5.99, 0, 0.16, 2.23, 4.25, sides="SEWU")
    m.slope("awning", -5.92, 5.92, 2.2, 4.23, 2.96, 2.55, 0.13, "iron")
    for x in (-5.64, 5.64):
        m.box("iron", x - 0.085, x + 0.085, 0.16, 2.51, 3.92, 4.09, sides="NSEW")
    m.box("iron", -3.36, 3.36, 2.92, 4.2, 2.33, 2.63, faces={"S": "neon"})
    if not m.far:
        for x in (-2.125, -0.775):
            m.box("steel frame", x - 0.075, x + 0.075, 0.16, 2.32, 2.225, 2.31)
        m.box("steel frame", -2.2, -0.7, 2.32, 2.44, 2.228, 2.31)
        m.box("iron", -5.94, 5.94, 2.36, 2.51, 3.93, 4.12)
        for x in (-2.85, 2.85):
            m.box("iron", x - 0.06, x + 0.06, 2.86, 4, 2.2, 2.34)


if __name__ == "__main__":
    w.build(__file__, 828, paint, model)
