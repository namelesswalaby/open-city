"""Open burn drum. Embers show through staggered punched vents in the rusted steel."""
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import west_ox_levee_build as w
import numpy as np


def paint(p):
    p.add("iron", 0.3, 0.12, 254, "#47342b")
    p.add("rim", 0.35, 0.09, 250, "#8b5136")
    p.add("soot", 0.4, 0.28, 260, "#241f20")
    r = p.add("vents", 2.1, 0.94, 224, "#7c4231")
    oxide = r.noise(0.22, 0.15)
    r.fill("#446062", w.op.ramp(oxide, 0.46, 0.58))
    r.fill("#c76b37", (oxide < 0.42) & (r.noise(0.065, 0.031) > 0.51))
    r.mottle(0.029, 0.18, 0.34)
    r.shade(w.op.ramp(r.Y + 0.21 * oxide, 0.83, 1.06), "#16171a", 0.97)
    for y in (0.265, 0.65):
        r.shade(abs(r.Y - y) < 0.036, w.INK, 0.9)
        r.light(abs(r.Y - y - 0.014) < 0.008, "#da8650", 0.55)
    glow = np.zeros_like(oxide)
    for row, y in enumerate((0.122, 0.385, 0.54, 0.781)):
        for i in range(12):
            x = (i + (0.28 if row % 2 else 0.73)) * 2.1 / 12
            h = y + 0.011 * np.sin(i * 13 + row * 4)
            r.drip(x, h, 0.085, 0.018, "#261c18")
            r.fill("#c37943", r.oval(x, h - 0.006, 0.037, 0.038))
            hole = r.oval(x, h, 0.031, 0.034)
            r.fill("#1b1414", hole)
            glow += hole * (0.74 + 0.25 * np.cos(i + row)) + 0.2 * r.oval(x, h, 0.046, 0.05, 0.4)
    p.lit(r, "#ff7922", np.minimum(1, glow))
    r = p.add("coals", 0.22, 0.24, 435, "#302626")
    cracks = w.op.ramp(r.noise(0.044, 0.056), 0.52, 0.74)
    r.fill("#96502b", cracks)
    p.lit(r, "#ff6019", cracks)


def model(m):
    n = 8 if m.far else 16
    m.turn(0, 0, n, [(0, 0.35), (0.03, 0.337, "rim"), (0.97, 0.337, "vents"),
                     (1, 0.35, "rim"), (1, 0.307, "rim")] if not m.far else
                    [(0, 0.35), (0.965, 0.35, "vents"), (1, 0.35, "rim"), (1, 0.307, "rim")])
    m.turn(0, 0, n, [(1, 0.307), (0.79, 0.307, "soot")])
    m.disk("coals", 0, 0.79, 0, 0.307, n)
    if not m.far:
        for y in (0.295, 0.68):
            m.turn(0, 0, n, [(y - 0.031, 0.336), (y - 0.012, 0.35, "iron"),
                             (y + 0.014, 0.35, "rim"), (y + 0.032, 0.336, "iron")])
        for a, b in ((-0.14, 0.1), (0.06, -0.16)):
            m.beam("soot", (-0.19, 0.81, a), (0.17, 0.866, b), 0.078, 0.08, caps=True)
    m.drum_hit(0, 0, 0.34, 1)


if __name__ == "__main__":
    w.build(__file__, 837, paint, model, (512, 384))
