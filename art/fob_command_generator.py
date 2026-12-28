"""Skid-mounted power set with a status panel, exhaust and a wooden cable reel."""
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fob_command_build as kit
import math
import numpy as np


def paint(p):
    kit.hardware(p)
    r = p.add("enclosure", 2.91, 1.78, 160, "#c49a46")
    kit.siding(r, 0.97)
    for x in (0.05, 1.01):
        kit.vent(r, x, 0.41, 0.87, 1.16)
        r.fill(kit.SLATE, r.box(x + 0.24, 0.21, x + 0.62, 0.29))
    kit.stencil(r, "POWER", 2.39, 1.51, 0.77, 0.21, kit.DARK)
    r.fill(kit.SLATE, r.box(2.02, 0.24, 2.78, 1.32))
    r.raised(2.02, 0.24, 2.78, 1.32, 0.024, sunk=True)
    for x in (2.23, 2.56):
        r.fill(kit.WHITE, r.oval(x, 1.1, 0.126, 0.126))
        r.fill(kit.RUST, r.line(x, 1.1, x + 0.05, 1.18, 0.016))
        r.fill(kit.DARK, r.oval(x, 0.45, 0.13, 0.13))
    r.fill("#ab3521", r.oval(2.57, 0.78, 0.085, 0.085))
    lamp = r.oval(2.23, 0.78, 0.095, 0.095)
    r.fill("#9bff74", lamp)
    p.lit(r, "#74ff49", lamp)
    r = p.add("grille", 1.9, 1.78, 94, "#b48c40")
    kit.vent(r, 0.18, 0.34, 1.54, 1.24)
    kit.hazard(r, 0.08, 0.07, 1.74, 0.17)
    r = p.add("coil", 0.72, 2.3, 116, kit.DARK)
    r.light((r.X % 0.045 < 0.013), "#a7afb1", 0.42)
    r.fill("#d49231", abs(r.X - 0.38) < 0.047)
    r = p.add("flange", 1, 1, 180, "#ab7644")
    r.mottle(0.17, 0.012, 0.24)
    r.shade(r.Y % 0.167 < 0.013, kit.DARK, 0.8)
    r.fill(kit.DARK, r.oval(0.5, 0.5, 0.113, 0.113))
    for a in np.arange(0, 2 * math.pi, math.pi / 3):
        r.fill(kit.SLATE, r.oval(0.5 + 0.26 * math.cos(a), 0.5 + 0.26 * math.sin(a), 0.028, 0.028))
    kit.stencil(r, "C-08", 0.5, 0.83, 0.41, 0.11, kit.DARK)


def model(m):
    for z in (-0.74, 0.74):
        m.box("rail", -2, 0.99, 0, 0.21, z - 0.11, z + 0.11, sides="NSEWU")
    m.box("grille", -1.96, 0.95, 0.21, 1.99, -0.95, 0.95,
          faces={"S": "enclosure", "N": "enclosure", "D": "rail", "U": "steel"})
    m.box("rail", -2, 0.99, 1.99, 2.1, -1, 1, sides="NSEWU", faces={"U": "steel"})
    m.box("rubber", -1.7, -1.35, 2.1, 2.4, -0.7, -0.37, sides="NSEWU")
    if m.far:
        kit.drum(m, 1.5, 0.5, [(-0.42, 0.5), (0.42, 0.5)], "coil", "flange")
        return
    m.box("rail", -1.76, -1.29, 2.33, 2.4, -0.76, -0.31, sides="NSEW", solid=False)
    for a, b, c, d in [(-1.76, -1.29, -0.76, -0.7), (-1.76, -1.29, -0.37, -0.31),
                       (-1.76, -1.7, -0.7, -0.37), (-1.35, -1.29, -0.7, -0.37)]:
        m.out.up(a, b, c, d, 2.4, m.p["rail"].uv())
    for x in (-1.94, 0.92):
        for z in (-0.93, 0.93):
            m.box("rail", x - 0.048, x + 0.048, 0.21, 1.99, z - 0.05, z + 0.05, sides="NSEW")
    for x in (-1.67, 0.63):
        m.box("steel", x - 0.16, x + 0.16, 2.1, 2.2, 0.65, 0.77)
    kit.drum(m, 1.5, 0.5, [(-0.42, 0.5), (-0.34, 0.5), (-0.34, 0.362),
                             (0.34, 0.362), (0.34, 0.5), (0.42, 0.5)], "coil", "flange", n=12)


if __name__ == "__main__":
    kit.build(__file__, 453, paint, model, (768, 640))
