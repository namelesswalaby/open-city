"""Closed shower and toilet container. Shared nonslip step, rain caps and vent stacks."""
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fob_command_build as kit
import oc_painter as op


def paint(p):
    kit.hardware(p)
    r = p.add("front", 5.88, 2.52, 115, "#b7bca6")
    kit.siding(r, 0.28)
    r.fill("#3d6966", r.Y < 0.66, 0.91)
    for x, text in [(1.46, "SHOWER"), (4.42, "TOILET")]:
        op.door(r, x - 0.58, 0, x + 0.58, 2.1, "#416667", glass=False)
        r.fill(kit.SLATE, r.box(x - 0.53, 1.36, x + 0.53, 1.79))
        kit.stencil(r, text, x, 1.58, 0.95, 0.205)
        kit.vent(r, x - 0.37, 0.32, 0.74, 0.31)
        kit.vent(r, x - 1.22, 1.79, 0.43, 0.44)
        r.fill("#b94528", r.box(x + 0.43, 1.13, x + 0.51, 1.22))
    r = p.add("panels", 2.12, 2.52, 86, "#9fa899")
    kit.siding(r, 0.19)
    r.fill("#365756", r.Y < 0.66, 0.92)
    kit.vent(r, 0.38, 1.7, 1.36, 0.49)
    kit.stencil(r, "W-03", 1.06, 1.12, 1.57, 0.42, kit.SLATE)
    r = p.add("rear", 5.88, 2.52, 50, "#8a998c")
    kit.siding(r, 0.19)
    r = p.add("step", 4.74, 0.48, 81, kit.STEEL)
    r.fill(kit.DARK, (r.X % 0.072 < 0.027) & (r.Y % 0.096 < 0.059))
    r.fill(kit.YELLOW, r.Y < 0.073)
    r = p.add("roof", 6, 2.2, 45, "#71837d")
    kit.siding(r, 0.29)


def model(m):
    m.box("rail", -2.94, 2.94, 0, 0.31, -1.26, 0.82, sides="NSEWD")
    m.box("panels", -2.94, 2.94, 0.31, 2.83, -1.26, 0.82, sides="NSEW",
          faces={"S": "front", "N": "rear"})
    m.box("rail", -3, 3, 2.83, 3, -1.3, 0.9, faces={"U": "roof"})
    m.box("rail", -2.37, 2.37, 0, 0.18, 0.82, 1.3, sides="SEWU", faces={"U": "step"})
    for x in (-1.48, 1.48):
        m.box("rail", x - 0.76, x + 0.76, 2.59, 2.71, 0.82, 1.16, sides="SEWUD", faces={"S": "lamp"})
        if not m.far:
            m.box("steel", x + 0.34, x + 0.53, 1.39, 1.435, 0.82, 0.89)
            for y in (0.6, 2.13):
                m.box("steel", x - 0.61, x - 0.49, y, y + 0.15, 0.82, 0.86)
    if not m.far:
        for x in (-2.92, 2.92):
            for z in (-1.24, 0.8):
                m.box("rail", x - 0.08, x + 0.08, 0, 2.83, z - 0.06, z + 0.06, sides="NSEW")
        for x in (-0.18, 0.18):
            m.box("steel", x - 0.044, x + 0.044, 0.2, 2.83, -1.3, -1.21, sides="NSEWD")


if __name__ == "__main__":
    kit.build(__file__, 455, paint, model, (1024, 640))
