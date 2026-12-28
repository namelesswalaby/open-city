"""Twin inspection bays. Four outboard shoes leave 7.1 m between them."""
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fob_bridgehead_build as kit
from fob_bridgehead_build import BONE, GOLD, INK, SLATE, STEEL, stamp


def paint(p):
    p.lens()
    r = p.add("apron", 8, 0.6, 78, SLATE)
    r.shade(r.X % 1 < 0.026, INK, 0.75)
    r.fill(GOLD, r.Y < 0.055)
    for x, code in ((2.25, "01"), (5.75, "02")):
        r.fill(GOLD, r.box(x - 0.51, 0, x + 0.51, 0.6))
        stamp(r, code, x, 0.3, 0.76, 0.41, INK)
        for side in (-1, 1):
            t = (r.X - x) * side
            r.fill(BONE, (t > 0.69) & (t < 1.25) & (abs(r.Y - 0.32 - 0.56 * (abs(t - 0.97) - 0.14)) < 0.055))
    kit.bolts(r, 0.11, 0.043)
    r = p.add("deck", 8, 10, 31, "#818d8e")
    rib = r.X % 0.32
    r.shade(rib < 0.06, INK, 0.65)
    r.light((rib >= 0.06) & (rib < 0.1), BONE, 0.5)
    r.shade(r.Y % 2.5 < 0.055, INK, 0.62)
    r = p.add("column", 0.32, 4.36, 84, STEEL)
    r.shade(abs(r.X - 0.16) < 0.1, INK, 0.48)
    kit.stripes(r, 0.2, 1.02, 0.32)
    kit.bolts(r, 0.08, 0.035)
    r = p.concrete("shoe", 0.78, 0.64, 131)
    r.fill(GOLD, r.box(0, 0.38, 0.78, 0.49))
    kit.bolts(r)


def model(m):
    b = m.box
    b("slate", -4, 4, 5, 5.6, -5, 5, faces={"N": "apron", "S": "apron", "U": "deck", "D": "deck"})
    for z in (-3.75, 3.75):
        for x in (-3.75, 3.75):
            if m.far:
                b("column", x - 0.19, x + 0.19, 0, 5, z - 0.23, z + 0.23, sides="NSEW")
                continue
            b("shoe", x - 0.2, x + 0.2, 0, 0.64, z - 0.39, z + 0.39, sides="NSEWU")
            b("rim", x - 0.185, x + 0.185, 0.64, 0.75, z - 0.28, z + 0.28, sides="NSEWU")
            b("column", x - 0.16, x + 0.16, 0.75, 5, z - 0.2, z + 0.2, sides="NSEW")
        if not m.far:
            b("steel", -3.59, 3.59, 4.76, 5, z - 0.13, z + 0.13, sides="NSD")
            b("rim", -3.59, 3.59, 4.7, 4.76, z - 0.18, z + 0.18, sides="NSUD")
    for x in (-2.72, -0.78, 0.78, 2.72):
        # Long strips run down the sides of each lane, between crossbeams.
        if m.far:
            m.out.down(x - 0.12, x + 0.12, -3.4, 3.4, 4.86, m.p["light"].uv())
        else:
            b("rim", x - 0.17, x + 0.17, 4.88, 5, -3.49, 3.49, sides="NSEWD")
            b("steel", x - 0.125, x + 0.125, 4.81, 4.88, -3.4, 3.4, sides="NSEWD",
              faces={"D": "light", "E": "light", "W": "light"})
    if not m.far:
        for x in (-3.75, 3.75):
            b("rim", x - 0.18, x + 0.18, 4.82, 5, -3.55, 3.55, sides="EWD")
        for z in (-4.94, 4.94):
            b("steel", -4, 4, 4.93, 5, z - 0.06, z + 0.06, sides="NSEWD")


if __name__ == "__main__":
    kit.build(__file__, 902, paint, model, (768, 512))
