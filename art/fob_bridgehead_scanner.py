"""One-lane reader. Shielded red and green lenses above two inward-facing sensor banks."""
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fob_bridgehead_build as kit
from fob_bridgehead_build import BONE, GOLD, INK, SLATE, STEEL, stamp


def paint(p):
    r = p.add("header", 4.6, 0.48, 104, SLATE)
    stamp(r, "SCAN", 2.3, 0.24, 1.62, 0.3)
    kit.stripes(r, 0, 0.07, 0.23)
    for x in (0.26, 4.34):
        r.fill(GOLD, r.box(x - 0.19, 0.08, x + 0.19, 0.48))
    r = p.add("reader", 0.4, 4.52, 83, STEEL)
    r.fill(INK, r.box(0.04, 0.35, 0.36, 4.33))
    r.fill("#7ba0af", r.box(0.08, 0.5, 0.32, 4.21) * (r.Y % 0.22 < 0.06))
    r.fill(BONE, r.box(0.08, 0.5, 0.11, 4.21) * (r.Y % 0.22 < 0.06))
    r = p.add("pillar", 0.4, 4.52, 85, "#9da99f")
    r.raised(0.03, 1.25, 0.37, 3.33, 0.025, sunk=True)
    r.fill(INK, r.box(0.09, 2.78, 0.31, 3.2) * (r.Y % 0.065 < 0.03))
    kit.stripes(r, 0.2, 1.17)
    kit.bolts(r, 0.1, 0.036)
    for name, color in (("stop", "#ff2515"), ("go", "#12ee36")):
        r = p.add(name, 0.38, 0.38, 244, INK)
        r.fill(STEEL, r.oval(0.19, 0.19, 0.172, 0.172))
        r.fill(INK, r.oval(0.19, 0.19, 0.156, 0.156))
        r.fill(color, r.oval(0.19, 0.19, 0.138, 0.138))
        r.shade(r.Y % 0.026 < 0.009, INK, 0.36)
        r.light(r.oval(0.155, 0.25, 0.06, 0.023), BONE, 0.7)
        p.night[r] = lambda x, y, c=color: (((x - 0.19)**2 + (y - 0.19)**2 < 0.135**2)[:, :, None] * kit.op.rgb(c))


def model(m):
    b = m.box
    b("slate", -2.3, 2.3, 4.52, 5, -0.38, 0.38, faces={"S": "header", "N": "header"})
    for side in (-1, 1):
        x = side * 2.05
        b("rim", x - 0.25, x + 0.25, 0, 0.46, -0.6, 0.6, sides="NSEWU", faces={"U": "steel"})
        inner = "E" if side < 0 else "W"
        b("slate", x - 0.2, x + 0.2, 0.46, 4.52, -0.32, 0.32, sides="NSEW",
          faces={"N": "pillar", "S": "pillar", inner: "reader"})
        if not m.far:
            b("steel", x - 0.23, x + 0.23, 0.46, 0.56, -0.44, 0.44, sides="NSEWU")
            b("slate", x - 0.25, x + 0.25, 3.91, 4.52, -0.37, 0.37, sides="NSEWD")
            for y in (1.58, 3.42):
                b("gold", x - 0.22, x + 0.22, y, y + 0.085, -0.36, 0.36, hit=False)
        x = side * 1.36
        b("rim", x - 0.19, x + 0.19, 4.59, 4.97, 0.38, 0.5,
          faces={"S": "stop" if side < 0 else "go"}, sides="SEWUD")
        if not m.far:
            b("rim", x - 0.22, x + 0.22, 4.97, 5, 0.38, 0.6, sides="SEWUD")
    if not m.far:
        b("rim", -1.8, 1.8, 4.5, 4.52, -0.2, 0.2, sides="NSD", faces={"D": "reader"})


if __name__ == "__main__":
    kit.build(__file__, 903, paint, model)
