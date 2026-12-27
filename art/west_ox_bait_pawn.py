"""River Bend Bait & Pawn, a minnow tank and a sign salvaged from a bait dock."""
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import west_ox_build as w
import oc_painter as op

PLAN = w.Building(-5.35, 5.35, -4.07, 2.18, 0.16, 3.16, 0.55, 8.5, "#32635c", "#c2995e", "bait")


def paint(p):
    PLAN.walls(p, [(-3.44, 2.72), (-1.13, 1.31), (3.22, 2.9)])
    op.tar(p.add("roof", 11, 6.61, 32))
    w.tin(p.add("awning", 11, 2.15, 41), "#8b9384", 0.87)
    r = p.add("board", 8.76, 1.4, 98, "#235554")
    r.blocks("#255451", 8.76, 0.28, 0.016, w.INK)
    r.raised(0.035, 0.035, 8.725, 1.365, 0.043, lit="#ffc87a")
    w.lettering(r, "RIVER BEND", "slab", 2.96, 0.72, 4.31, 0.86, "#f9da9b")
    w.lettering(r, "BAIT & PAWN", "casual", 6.96, 0.73, 3.04, 0.54, "#ffbb67")
    # An ochre bobber painted over the original boards.
    r.fill(w.BONE, r.oval(0.41, 0.74, 0.23, 0.28))
    r.fill("#e25e32", r.oval(0.41, 0.74, 0.23, 0.28) * (r.Y < 0.76))
    r.fill(w.BONE, r.box(0.38, 0.29, 0.44, 1.18))
    r.mottle(0.19, 0.06, 0.16)
    op.weather(r, 0.14, 0.2, 4)
    r = p.add("tank", 1.92, 0.83, 105, "#94b6ae")
    r.raised(0.05, 0.06, 1.87, 0.76, 0.03)
    w.lettering(r, "MINNOWS", "gothic", 0.96, 0.43, 1.6, 0.31, "#244341")
    op.weather(r, 0.17, 0.45, 5)
    p.add("water", 1.8, 0.6, 76, "#2a4545")
    r = p.add("window sign", 1.24, 0.39, 180, "#2d2822")
    mask = w.lettering(r, "OPEN", "round", 0.62, 0.19, 1, 0.26, "#ffc651")
    p.lit(r, w.AMBER, mask)


def model(m):
    PLAN.shell(m)
    PLAN.porch(m, -5.5, 5.5, 1)
    PLAN.flat(m, 3.34)
    m.box("timber", -4.38, 4.38, 3.2, 4.6, 2.27, 2.42, faces={"S": "board"})
    m.box("iron", -4.05, -2.13, 0.16, 0.99, 2.53, 3.25, faces={"S": "tank", "U": "water"})
    if not m.far:
        for x in (-3.8, 0, 3.8):
            m.box("timber", x - 0.07, x + 0.07, 2.67, 4.46, 2.15, 2.28)
        for x in (-1.65, 2.35):
            m.box("timber", x - 0.066, x + 0.066, 0.16, 2.36, 4.01, 4.16)
        for z in (2.52, 3.23):
            m.box("trim", -4.09, -2.09, 0.96, 1.05, z, z + 0.049)
        m.box("iron", 2.53, 3.77, 1.33, 1.72, 2.18, 2.24, faces={"S": "window sign"}, solid=False)


if __name__ == "__main__":
    w.build(__file__, 826, paint, model)
