"""Bridge approach instructions on a twin-post enamel board with a rolled steel rim."""
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fob_bridgehead_build as kit
from fob_bridgehead_build import BONE, GOLD, INK, SLATE, STEEL, stamp


def paint(p):
    r = p.add("instructions", 3, 1.92, 224, INK)
    r.fill(BONE, r.box(0.035, 0.035, 2.965, 1.885))
    r.fill(INK, r.box(0.066, 0.066, 2.934, 1.854))
    r.fill("#b3382d", r.box(0.09, 1.15, 2.91, 1.83))
    stamp(r, "STOP HERE", 1.5, 1.49, 2.51, 0.49)
    stamp(r, "ENGINE OFF", 1.5, 0.86, 2.38, 0.34, GOLD)
    stamp(r, "LIGHTS ON INSIDE", 1.5, 0.35, 2.62, 0.31)
    r.fill(STEEL, r.box(0.23, 0.589, 2.77, 0.601))
    kit.bolts(r, 0.125, 0.029)
    r.fill("#a7a292", r.noise(0.032, 0.028) > 0.79, 0.57)
    for x in (0.125, 2.875):
        r.drip(x, 1.79, 0.22, 0.034)
    r = p.add("back", 3, 1.92, 62, STEEL)
    r.shade(r.X % 0.75 < 0.026, INK, 0.65)
    r = p.add("post", 0.11, 3, 95, SLATE)
    r.fill(INK, (abs(r.X - 0.055) < 0.018) & (r.Y % 0.11 < 0.043))
    kit.stripes(r, 0.24, 0.7, 0.24)


def model(m):
    b = m.box
    b("rim", -1.5, 1.5, 1.28, 3.2, 0.035, 0.15, faces={"S": "instructions", "N": "back"})
    for x in (-1.05, 1.05):
        b("post", x - 0.055, x + 0.055, 0, 3.14, -0.095, 0.035, sides="NSEWU")
        b("steel", x - 0.11, x + 0.11, 0, 0.1, -0.15, 0.105, sides="NSEWU")
    if not m.far:
        for y in (1.53, 2.86):
            b("steel", -1.38, 1.38, y, y + 0.09, -0.15, -0.095)


if __name__ == "__main__":
    kit.build(__file__, 905, paint, model, (768, 640))
