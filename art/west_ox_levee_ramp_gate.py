"""Locked steel swing gate. Center on a 5.6 m path for 1.1 m bypasses."""
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import west_ox_levee_build as w


def paint(p):
    p.add("iron", 0.4, 0.4, 200, "#434845")
    p.add("shoe", 0.4, 0.4, 140, "#898477")
    p.add("brass", 0.14, 0.14, 320, "#ebab32")
    r = p.add("steel", 0.2, 1.2, 216, "#34655e")
    r.fill(w.RUST, (r.noise(0.06, 0.14) + (r.Y < 0.25) * 0.24) > 0.66)
    r.fill("#f4c264", (r.Y > 1.01) & (r.Y < 1.11))
    r.light(r.X < 0.022, w.BONE, 0.4)
    r = p.add("stripe", 3.08, 0.23, 150, "#eee2bd")
    r.fill("#b93827", (r.X + r.Y * 0.74) % 0.48 < 0.24)
    r.fill(w.RUST, r.noise(0.085, 0.04) > 0.71)
    r.shade(r.Y < 0.03, w.INK, 0.45)
    for x in (0.09, 1.54, 2.99):
        for y in (0.06, 0.17):
            r.fill(w.INK, r.oval(x, y, 0.022, 0.022))
            r.fill(w.BONE, r.oval(x, y, 0.012, 0.012))


def model(m):
    for x in (-1.5, 1.5):
        m.box("shoe", x - 0.2, x + 0.2, 0, 0.12, -0.2, 0.2, sides="NSEWU", solid=True)
        m.box("steel", x - 0.09, x + 0.09, 0.12, 1.2, -0.09, 0.09, sides="NSEWU", solid=True)
        if not m.far:
            m.box("iron", x - 0.105, x + 0.105, 1.15, 1.193, -0.105, 0.105, sides="NSEW")
            for y in (0.3, 0.85):
                m.box("iron", x - 0.11, x + 0.11, y, y + 0.095, -0.113, 0.113)
    m.box("iron", -1.56, 1.56, 0.78, 1.01, 0.113, 0.19, faces={"S": "stripe", "N": "stripe"}, solid=True)
    m.box("iron", -1.46, 1.46, 0.3, 0.39, -0.045, 0.045, sides="NSUD", solid=True)
    for s in (-1, 1):
        m.beam("iron", (s * 1.43, 0.35, 0), (0, 0.86, 0.15), 0.065, 0.075, solid=True)
    if not m.far:
        m.box("iron", 1.333, 1.385, 0.685, 0.886, 0.09, 0.2)
        m.box("brass", 1.3, 1.42, 0.64, 0.73, 0.123, 0.196)


if __name__ == "__main__":
    w.build(__file__, 833, paint, model, (512, 384))
