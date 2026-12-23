"""Oxgate's north-door scrapyard, painted: corrugated fence, crushed cars, the yellow material handler and the trailer.

Run with:  python3 art/build.py oxgate_scrapyard_painted
Today's shape and solid (art/oxgate_scrapyard.py), the sliding gate still its own part `gate` (collider `gate-colonly`).
The yard is working: ruts to the baler, a price board chalked up inside the office, the coffee still on the desk.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np

import oc_build as oc
import oc_civic as cv
import oc_painter as op
import oc_shape as sh
import oc_trade as ot
import oc_works as ow
from oc_game import bl

FH, OX, OZ, OY0, OY1, OT = 2.4, 10.2, 14.5, 0.56, 3.06, 0.16
YEL, HYEL, CHAR, STEEL, BEIGE, TRIM = "#dfb128", "#d49a24", "#3b3e42", "#33383e", "#cfc6b0", "#5e4634"
PIVOT = (11.8, 1.22, 24.15)
CARS = {"red": "#9e3b35", "blue": "#3f5d78", "green": "#4a664e", "tan": "#9c8767", "silver": "#9ca2a8"}
BINS = ((4.0, "#3d596e", "rust"), (-4.5, "#58614c", "white"), (-13.0, "#784c3a", "iron"))
BALES = [(-22.4, 0.31, 1.2, 2.2, 0.62, 1.5, "red"), (-20.0, 0.31, 1.2, 2.2, 0.62, 1.5, "blue"), (-17.6, 0.31, 1.2, 2.2, 0.62, 1.5, "green"),
         (-15.3, 0.24, 1.2, 2.2, 0.48, 1.5, "silver"), (-22.4, 0.31, 2.8, 2.2, 0.62, 1.5, "tan"), (-20.0, 0.31, 2.8, 2.2, 0.62, 1.5, "silver"),
         (-17.6, 0.31, 2.8, 2.2, 0.62, 1.5, "red"), (-15.3, 0.24, 2.8, 2.2, 0.48, 1.5, "blue"), (-22.3, 0.93, 1.3, 2.1, 0.62, 1.45, "blue"),
         (-19.9, 0.93, 1.3, 2.1, 0.62, 1.45, "tan"), (-17.7, 0.88, 2.0, 2.1, 0.54, 2.6, "green"), (-22.3, 0.93, 2.8, 2.1, 0.62, 1.45, "red"),
         (-19.9, 0.93, 2.8, 2.1, 0.62, 1.45, "silver"), (-22.2, 1.55, 2.0, 2.1, 0.62, 2.75, "silver"), (-19.9, 1.5, 2.0, 2.1, 0.56, 2.75, "red"),
         (-22.0, 2.16, 2.0, 2.1, 0.6, 1.6, "green")]
HEAPS = [(4.5, -10.5, 9.4, 7.2, 2.15, "iron"), (-7.5, -11.0, 8.6, 6.4, 1.85, "rust"), (13.5, -8.5, 7.6, 5.8, 1.65, "galv")]
MHX, MHZ = -2.0, -3.5


def scraps(r, base, bits, n):
    r.fill(base)
    r.mottle(r.mw / 6, r.mh / 6, 0.25)
    for _ in range(n):
        x, y = float(r.rng.uniform(0, r.mw)), float(r.rng.uniform(0, r.mh))
        c = bits[int(r.rng.integers(len(bits)))]
        kind = int(r.rng.integers(3))
        if kind == 0:
            r.fill(c, r.line(x, y, x + float(r.rng.uniform(-1.2, 1.2)), y + float(r.rng.uniform(-0.5, 0.8)), 0.09))
        elif kind == 1:
            r.fill(c, r.box(x, y, x + float(r.rng.uniform(0.12, 0.5)), y + float(r.rng.uniform(0.08, 0.3))))
            r.shade(r.box(x, y - 0.08, x + 0.35, y), "#100c08", 0.5)
        else:
            r.fill("#24221f", r.oval(x, y, 0.14, 0.14))
            r.fill(c, r.oval(x, y, 0.06, 0.06))


def corrugated(r, rust):
    r.fill("#969ea4")
    for x in np.arange(0, r.mw, 0.3):
        r.shade(r.box(x, 0, x + 0.1, FH), "#3a4046", 0.4)
        r.light(r.box(x + 0.1, 0, x + 0.18, FH), alpha=0.3)
    for x in rust:
        r.fill("#7c6758", r.box(x, 0.05, x + 4.2, FH - 0.05), 0.85)
        for k in np.arange(x, x + 4.2, 0.3):
            r.shade(r.box(k, 0, k + 0.1, FH), "#2a1c12", 0.35)
    for x in np.arange(0, r.mw + 0.1, 6.0):
        r.fill(STEEL, r.box(x - 0.06, 0, x + 0.06, FH))
    r.shade(r.noise(1.5, 0.4) * r.box(0, 0, r.mw, 0.6), "#4a3a26", 0.8)
    for _ in range(int(r.mw / 2)):
        r.drip(float(r.rng.uniform(0, r.mw)), FH, float(r.rng.uniform(0.4, 1.8)), 0.14, ow.RUSTY, 0.55)


def bale(r, colour):
    r.fill(colour)
    for _ in range(26):
        x, y = float(r.rng.uniform(0, 2.2)), float(r.rng.uniform(0, 0.62))
        r.shade(r.line(x, y, x + float(r.rng.uniform(-0.5, 0.5)), y + float(r.rng.uniform(-0.15, 0.15)), 0.035), "#14100c", 0.6)
        r.light(r.line(x, y + 0.04, x + 0.3, y + 0.06, 0.025), "#fff4e0", 0.35)
    r.fill("#5b5552", r.box(0.08, 0.27, 2.12, 0.36), 0.8)
    r.fill("#2d3f49", r.poly([(0.5, 0.42), (0.95, 0.4), (0.85, 0.58), (0.55, 0.55)]))
    r.fill("#24221f", r.oval(1.65, 0.16, 0.16, 0.13))
    r.shade(r.noise(0.3, 0.2) ** 2, "#3a2414", 0.6)


def paint(s, st):
    p = {}
    p["ground"] = r = ot.block(s, "yard", 69.0, 49.0, wide=900)
    at = lambda x, z: (x + 34.5, 24.5 - z)
    r.fill("#6d604e")
    r.mottle(6.0, 6.0, 0.16)
    r.mottle(0.6, 0.6, 0.14)
    for x, z, w, d, c in ((16.5, 13.5, 10.0, 22.0, "#8d877b"), (-3.0, -4.5, 46.0, 14.0, "#8d877b"), (-20.0, 10.0, 12.5, 6.2, "#87847c"),
                          (29.5, -4.5, 5.0, 25.0, "#87847c")):
        a, b = at(x, z)
        r.fill(c, r.box(a - w / 2, b - d / 2, a + w / 2, b + d / 2))
    for d in (-1.0, 1.0):                                                        # ruts in from the gate to the baler
        r.shade(r.line(*at(16.5 + d, 24.5), *at(16.5 + d, 2.0), 0.55), "#3a3024", 0.4)
        r.shade(r.line(*at(16.5 + d, 2.0), *at(-17.0, 6.0 + d), 0.55), "#3a3024", 0.3)
    for _ in range(45):
        x, y = float(r.rng.uniform(2, 67)), float(r.rng.uniform(2, 47))
        r.shade(r.oval(x, y, float(r.rng.uniform(0.3, 1.6)), float(r.rng.uniform(0.3, 1.2)), 0.6), "#1c1610", 0.5)
    for _ in range(420):
        x, y = float(r.rng.uniform(0, 69)), float(r.rng.uniform(0, 49))
        r.fill(("#8e949a", "#864c34", "#b8b0a0", "#3a3632")[int(r.rng.integers(4))], r.oval(x, y, 0.14, 0.09))
    for name, long, rust in (("fence ns", 48.8, (8.0, 31.0)), ("fence n", 41.4, (14.0,)), ("fence sw", 46.4, (7.0, 19.0, 31.0)), ("fence se", 13.4, (1.0,))):
        p[name] = r = ot.block(s, name, long, FH, wide=min(1000, int(long * 24)))
        corrugated(r, rust)
    p["dark"] = ot.flat(s, "dark steel", STEEL, 0.18)
    p["yellow"] = r = ot.strip(s, "safety yellow", 4.0, 0.6, 50)
    r.fill(YEL)
    r.fill("#24282c", r.box(0, 0, 4, 0.6) * (((r.Y + r.X) % 0.8) < 0.3))
    r.shade(r.noise(0.5, 0.3) ** 2, "#3a2c14", 0.6)
    p["sign"] = r = ot.block(s, "yard sign", 6.4, 1.1, 80)
    ow.signboard(r)
    p["gate"] = r = ot.block(s, "sliding gate", 9.06, 2.3, 56)
    corrugated(r, (2.4,))
    for y in (0.05, 1.1, 2.18):
        r.fill(STEEL, r.box(0, y, 9.06, y + 0.12))
    for x in (0.0, 3.0, 6.0, 8.97):
        r.fill(STEEL, r.box(x, 0, x + 0.09, 2.3))
    for name, w, door in (("trailer s", 3.2, True), ("trailer n", 3.2, False), ("trailer w", 9.0, False), ("trailer e", 9.0, False)):
        p[name] = r = ot.block(s, name, w, OY1 - OY0, 56)
        r.fill(BEIGE)
        for x in np.arange(0, w, 0.4):
            r.shade(r.box(x, 0, x + 0.03, 2.5), "#6a6250", 0.45)
        if door:
            for a in (0.0, 2.13):
                r.fill(TRIM, r.box(a, 0.05, a + 1.07, 0.27))
            r.fill("#efeae0", r.box(0.5, 2.08, 2.7, 2.44))
            r.fill(TRIM, r.box(0.94, 0, 1.0, 2.1))
            r.fill(TRIM, r.box(2.2, 0, 2.26, 2.1))
        else:
            r.fill(TRIM, r.box(0, 0.05, w, 0.27))
        if name in ("trailer n", "trailer w", "trailer e"):
            ww = {"trailer n": 1.2, "trailer w": 1.6, "trailer e": 1.8}[name]
            a = w / 2 - ww / 2
            r.fill(TRIM, r.box(a - 0.08, 0.77, a + ww + 0.08, 1.87))
            op.pane(r, a, 0.85, a + ww, 1.75, seed_x=w)
            r.fill(TRIM, r.box(w / 2 - 0.03, 0.85, w / 2 + 0.03, 1.75))
        for _ in range(int(w)):
            r.drip(float(r.rng.uniform(0, w)), 2.5, float(r.rng.uniform(0.3, 1.6)), 0.12, ow.RUSTY, 0.4)
        ot.foot(r, 0.3)
    p["roof"] = r = ot.block(s, "trailer roof", 3.36, 9.16, 30)
    r.fill("#969ea4")
    for y in np.arange(0, 9.2, 0.5):
        r.shade(r.box(0, y, 3.36, y + 0.12), "#3a4046", 0.35)
    r.fill("#c8ccce", r.box(1.0, 2.0, 2.2, 3.4))
    r.mottle(0.8, 0.8, 0.14)
    for name, w in (("in end", 3.2 - 2 * OT), ("in side", 9.0 - 2 * OT)):
        p[name] = r = ot.block(s, name, w, OY1 - 0.16 - OY0, 48)
        r.fill("#a8875c")                                                        # cheap panelling
        for x in np.arange(0, w, 0.3):
            r.shade(r.box(x, 0, x + 0.02, 2.4), "#3a2414", 0.55)
        r.shade(op.ramp(r.Y, 1.6, 2.4), "#1c140c", 0.3)
        if w > 4:
            r.fill("#23282a", r.box(0.8, 1.2, 2.8, 2.0))                          # today's prices, in chalk
            for j in range(4):
                r.fill("#e4dcc0", r.box(1.0, 1.32 + 0.16 * j, 1.9 + 0.2 * (j % 2), 1.37 + 0.16 * j), 0.8)
                r.fill("#e8c060", r.box(2.3, 1.32 + 0.16 * j, 2.6, 1.37 + 0.16 * j), 0.8)
            r.fill("#e8e4d8", r.box(6.6, 1.1, 7.2, 1.9))
            r.fill("#b8322c", r.box(6.6, 1.72, 7.2, 1.9))
    p["floor"] = r = ot.block(s, "trailer floor", 3.2, 9.0, 40)
    r.fill("#82807a")
    r.mottle(0.6, 0.6, 0.18)
    r.shade(r.line(1.6, 0, 1.6, 5.0, 0.9, 0.6), "#3a3024", 0.45)
    p["glass"] = r = ot.block(s, "glazing", 1.3, 1.2, 60)
    op.pane(r, 0.0, 0.0, 1.3, 1.2, lights=False)
    p["wood"] = r = ot.strip(s, "trim wood", 4.0, 0.9, 48)
    r.fill(TRIM)
    r.mottle(0.6, 0.2, 0.2)
    for x in np.arange(0.2, 4, 0.45):
        r.shade(r.box(x, 0, x + 0.02, 0.9), "#140a02", 0.6)
    p["desk"] = r = ot.block(s, "desk top", 0.72, 2.6, 60)
    r.fill("#7d5e3e")
    r.fill("#eee6cc", r.box(0.15, 0.3, 0.55, 0.85))
    r.fill("#e8e4d8", r.oval(0.35, 1.9, 0.08, 0.08))
    r.fill("#4a3020", r.oval(0.35, 1.9, 0.05, 0.05))
    p["pier"] = r = ot.block(s, "cinder block", 0.44, 0.44, 60)
    r.fill("#87847c")
    r.fill("#3a3832", r.box(0.07, 0.1, 0.2, 0.3))
    r.fill("#3a3832", r.box(0.25, 0.1, 0.37, 0.3))
    p["concrete"] = r = ot.strip(s, "concrete", 8.0, 3.1, 30)
    r.fill("#b0ada5")
    r.mottle(1.5, 1.0, 0.16)
    r.mottle(0.3, 0.3, 0.1)
    for x in np.arange(2.7, 8, 2.7):
        r.shade(r.box(x, 0, x + 0.04, 3.1), "#3a362c", 0.6)
    r.shade(1 - op.ramp(r.Y, 0, 0.7), "#4a3c28", 0.5)
    r.drip(1.4, 3.1, 2.2, 0.4, ow.RUSTY, 0.45)
    r.drip(6.2, 3.1, 1.6, 0.3, "#2c241c", 0.45)
    p["deck"] = r = ot.block(s, "deck top", 27.2, 6.8, wide=500)
    r.fill("#a8a49b")
    r.mottle(2.0, 2.0, 0.16)
    for x in np.arange(3.0, 27, 3.4):
        r.shade(r.box(x, 0, x + 0.06, 6.8), "#3a362c", 0.6)
    r.shade(r.noise(1.2, 1.0) ** 3, ow.RUSTY, 0.8)
    for y in (2.2, 4.4):
        r.shade(r.box(0, y, 27.2, y + 0.6), "#3a3028", 0.3)
    p["ramp"] = r = ot.block(s, "ramp", 24.2, 6.2, wide=480)
    r.fill("#87847c")
    r.mottle(2.0, 2.0, 0.16)
    for x in np.arange(0.5, 24, 0.9):
        r.shade(r.box(x, 0, x + 0.08, 6.2), "#2a261e", 0.3)
    for y in (1.3, 4.3):
        r.shade(r.box(0, y, 24.2, y + 0.6), "#1c1812", 0.45)
    p["earth"] = r = ot.strip(s, "earth", 8.0, 2.4, 30)
    r.fill("#6d604e")
    r.mottle(1.0, 0.6, 0.25)
    r.fill("#6e7248", r.noise(0.6, 0.5) ** 4, 0.7)
    for name, colour in CARS.items():
        p["bale " + name] = r = ot.block(s, "bale " + name, 2.2, 0.62, 56)
        bale(r, colour)
        p["car " + name] = r = ot.block(s, "car " + name, 4.2, 0.68, 40)          # a dead one's flank
        r.fill(colour)
        for x in (1.55, 2.6):
            r.shade(r.box(x, 0.06, x + 0.025, 0.66), "#14100c", 0.7)
        r.light(r.box(0, 0.5, 4.2, 0.56), alpha=0.4)
        for x in (0.8, 3.4):
            r.fill("#17140f", r.oval(x, 0.0, 0.44, 0.44))
        r.fill("#e8e4d8", r.box(0.06, 0.34, 0.24, 0.48))
        r.fill("#8c2a22", r.box(3.98, 0.34, 4.14, 0.5))
        r.shade(r.noise(0.5, 0.25) ** 3, "#5a2e14", 0.85)
        p["cabin " + name] = r = ot.block(s, "cabin " + name, 2.1, 0.48, 48)
        r.fill(colour)
        op.pane(r, 0.12, 0.05, 1.98, 0.42, lights=False)
        r.fill(colour, r.box(1.0, 0, 1.1, 0.48))
        r.light(r.line(0.3, 0.1, 0.7, 0.38, 0.02), "#ffffff", 0.7)
        r.light(r.line(0.5, 0.3, 0.9, 0.12, 0.02), "#ffffff", 0.6)
        p["hood " + name] = ot.flat(s, "hood " + name, colour, 0.3)
    p["wheel"] = r = ot.block(s, "wheel", 0.56, 0.56, 70)
    r.fill("#1b1c1e")
    r.fill("#6a7076", r.oval(0.28, 0.28, 0.13, 0.13))
    r.fill("#8a5030", r.oval(0.28, 0.28, 0.06, 0.06))
    p["track"] = r = ot.block(s, "crawler track", 5.14, 1.04, 56)
    r.fill("#2b2d30")
    for x in np.arange(0, 5.14, 0.24):
        r.fill("#4a4e54", r.box(x, 0.88, x + 0.15, 1.04))
        r.fill("#4a4e54", r.box(x, 0, x + 0.15, 0.14))
    for x in (0.52, 4.62):
        r.fill("#565b61", r.oval(x, 0.52, 0.4, 0.4))
        r.fill("#24262a", r.oval(x, 0.52, 0.16, 0.16))
    for x in (1.5, 2.57, 3.64):
        r.fill("#565b61", r.oval(x, 0.3, 0.2, 0.2))
    r.shade(r.noise(0.4, 0.3) ** 2, "#6a5034", 0.6)
    p["house"] = r = ot.block(s, "machine house", 4.4, 1.6, 64)
    r.fill(HYEL)
    r.fill(CHAR, r.box(0, 0, 4.4, 0.18))
    r.raised(0.3, 0.35, 1.7, 1.35, 0.05, sunk=True)
    for x in np.arange(2.3, 3.9, 0.16):
        r.fill("#3a2c10", r.box(x, 0.55, x + 0.07, 1.25))
    r.shade(r.noise(0.5, 0.4) ** 3, "#6a3814", 0.7)
    r.drip(2.0, 1.6, 1.3, 0.14, "#4a3010", 0.6)
    p["arm"] = r = ot.strip(s, "boom", 8.0, 0.62, 60)
    r.fill(HYEL)
    r.light(r.box(0, 0.5, 8, 0.56), alpha=0.45)
    r.shade(r.box(0, 0, 8, 0.1), "#3a2808", 0.5)
    r.shade(r.noise(0.8, 0.2) ** 3, "#5a3010", 0.7)
    for x in np.arange(0.5, 8, 2.5):
        r.fill(CHAR, r.oval(x, 0.31, 0.1, 0.1))
    p["cab"] = r = ot.block(s, "cab glass", 1.7, 1.24, 64)
    op.pane(r, 0.0, 0.0, 1.7, 1.24)
    r.fill(CHAR, r.box(0, 0, 1.7, 0.12))
    for x in np.arange(0.28, 1.7, 0.36):
        r.fill("#4a4e54", r.box(x, 0, x + 0.035, 1.24), 0.85)                      # the guard bars
    p["magnet"] = r = ot.strip(s, "magnet", 5.3, 0.34, 60)
    r.fill("#b8332a")
    r.fill("#1f2023", r.box(0, 0, 5.3, 0.09))
    r.mottle(0.5, 0.2, 0.25)
    p["magnet top"] = r = ot.block(s, "magnet top", 1.7, 1.7, 40)
    r.fill("#b8332a")
    r.fill("#1f2023", r.oval(0.85, 0.85, 0.45, 0.45))
    r.mottle(0.3, 0.3, 0.2)
    p["baler"] = r = ot.block(s, "baler wall", 9.2, 1.6, 56)
    r.fill("#c45c26")
    for x in (-3.6, -2.0, -0.4, 1.2, 2.8):
        a = x + 4.6
        r.fill("#3d4248", r.box(a - 0.08, 0.02, a + 0.08, 1.58))
        r.shade(r.box(a + 0.08, 0, a + 0.22, 1.6), "#2a1408", 0.5)
    r.fill("#3d4248", r.box(0, 1.46, 9.2, 1.6))
    r.shade(r.noise(0.8, 0.5) ** 2, "#4a2410", 0.7)
    for x in np.arange(0.7, 9, 1.7):
        r.light(r.line(x, 0.3, x + 0.7, 0.8, 0.03), "#d8d8d0", 0.5)
    p["ram"] = r = ot.block(s, "baler dark", 3.2, 1.8, 48)
    r.fill("#3d4248")
    r.raised(0.2, 0.2, 2.0, 1.6, 0.06)
    r.fill(YEL, r.box(2.3, 1.1, 2.9, 1.5))
    r.fill("#b8332a", r.oval(2.6, 0.8, 0.13, 0.13))
    r.shade(r.noise(0.5, 0.4) ** 3, ow.RUSTY, 0.8)
    for name, base, bits in (("iron", "#5b5552", ("#2e2b29", "#7a726c", "#864c34", "#8e949a")),
                             ("rust", "#864c34", ("#4a2a1c", "#a86040", "#5b5552", "#c45c26")),
                             ("galv", "#8e949a", ("#50565c", "#c2c8cc", "#864c34", "#e2dfd6")),
                             ("white", "#c9c5bc", ("#e2dfd6", "#8e949a", "#864c34", "#3f5d78"))):
        p[name] = r = ot.block(s, "scrap " + name, 6.0, 3.0, 48)
        scraps(r, base, bits, 260)
    p["fridge"] = r = ot.block(s, "fridge", 1.56, 0.76, 60)
    r.fill("#e2dfd6")
    r.fill("#33383e", r.box(1.0, 0, 1.04, 0.76))
    r.fill("#8e949a", r.box(0.88, 0.2, 0.94, 0.56))
    r.shade(r.noise(0.25, 0.2) ** 3, ow.RUSTY, 0.9)
    for k, (_, colour, _f) in enumerate(BINS):
        p["bin %d" % k] = r = ot.block(s, "bin %d" % k, 6.5, 1.74, 44)
        r.fill(colour)
        for x in np.arange(0.2, 6.5, 0.9):
            r.fill(colour, r.box(x, 0, x + 0.16, 1.74))
            r.light(r.box(x, 0, x + 0.05, 1.74), alpha=0.35)
            r.shade(r.box(x + 0.16, 0, x + 0.28, 1.74), "#100c08", 0.5)
        r.fill(STEEL, r.box(0, 1.62, 6.5, 1.74))
        r.shade(r.noise(0.6, 0.5) ** 2, "#5a2e14", 0.6)
    return p


def fences(t, p, far):
    runs = (("fence ns", "z", -34.4, -24.4, 24.4), ("fence ns", "z", 34.4, -24.4, 24.4), ("fence n", "x", -24.4, -7.0, 34.4),
            ("fence sw", "x", 24.4, -34.4, 12.0), ("fence se", "x", 24.4, 21.0, 34.4))
    for name, along, at, a, b in runs:
        d = 0.0 if far else 0.07
        for way, k in ((("south", d), ("north", -d)) if along == "x" else (("east", d), ("west", -d))):
            t.face(way, a, b, 0, FH, at + k, p[name], whole=True, ground=False)
        if far:
            continue
        if along == "x":
            t.flat_up(a, b, at - 0.07, at + 0.07, FH, p["dark"], whole=True)
        else:
            t.flat_up(at - 0.07, at + 0.07, a, b, FH, p["dark"], whole=True)
    for x in (11.9, 21.1):
        t.box((x, 1.38, 24.4), (0.24, 2.76, 0.24), p["yellow"], sides="SN" + ("" if far else "EWU"))
    t.face("south", 24.5, 30.9, 1.3, 2.4, 24.64, p["sign"], whole=True, ground=False)
    if not far:
        t.box((11.8, 2.58, 24.18), (18.8, 0.14, 0.16), p["dark"], sides="SNUD")


def gate_leaf(t, p, origin=(0.0, 0.0, 0.0)):
    ox, oy, oz = origin
    x0, x1, z = 2.77 - ox, 11.83 - ox, 24.15 - oz
    for way, k in (("south", 0.06), ("north", -0.06)):
        t.face(way, x0, x1, 0.09 - oy, 2.4 - oy, z + k, p["gate"], whole=True, ground=False)
    t.flat_up(x0, x1, z - 0.06, z + 0.06, 2.4 - oy, p["dark"], whole=True)


def trailer(t, p, far):
    a, b, c, d = OX - 1.6, OX + 1.6, OZ - 4.5, OZ + 4.5
    door = [] if far else [(OX, 1.06, OY0, OY0 + 2.1)]
    t.wall("south", d, a, b, OY0, OY1, p["trailer s"], door, Y0=OY0)
    t.face("north", a, b, OY0, OY1, c, p["trailer n"], whole=True)
    t.face("west", c, d, OY0, OY1, a, p["trailer w"], whole=True)
    pay = [] if far else [(OZ + 0.45, 0.9, 1.4, 2.3)]
    t.wall("east", b, c, d, OY0, OY1, p["trailer e"], pay, Y0=OY0)
    t.box((OX, OY1, OZ), (3.36, 0.16, 9.16), p["wood"], sides="SNEW", per={s: p["dark"] for s in "SNEW"})
    t.flat_up(a - 0.08, b + 0.08, c - 0.08, d + 0.08, OY1 + 0.08, p["roof"], whole=True)
    if far:
        t.face("south", a + 0.1, b - 0.1, 0.0, OY0, d - 0.3, p["dark"])
        t.face("east", c, d, 0.0, OY0, b - 0.2, p["dark"])
        return
    for x in (OX - 1.15, OX + 1.15):
        for z in (OZ - 3.6, OZ, OZ + 3.6):
            t.box((x, 0.22, z), (0.44, 0.44, 0.44), p["pier"], sides="SNEW")
    t.box((OX, 0.48, OZ), (3.1, 0.16, 8.9), p["dark"], sides="SNEWD")
    t.box((OX, OY1 - 0.12, d + 0.55), (1.8, 0.1, 1.1), p["wood"], sides="SEWUD")
    t.box((OX - 0.56, OY0 + 1.04, d - 0.56), (0.06, 2.04, 0.92), p["wood"], sides="EWN")
    cv.reveals(t, "south", d, OT, door, p["wood"])
    cv.reveals(t, "east", b, OT, pay, p["wood"])
    t.box((b + 0.12, 1.38, OZ), (0.28, 0.06, 1.9), p["dark"], sides="SNEUD")
    t.flat_up(OX - 0.53, OX + 0.53, d - OT, d, OY0 + 0.04, p["dark"], whole=True)   # the threshold
    # the steps up and their rails
    for x, w, h, z, deep in ((OX, 1.56, 0.54, 19.5, 1.0), (OX, 1.56, 0.36, 20.16, 0.32), (OX, 1.56, 0.18, 20.48, 0.32)):
        t.box((x, h / 2, z), (w, h, deep), p["wood"], sides="SEWU")
    for s in (-0.74, 0.74):
        x = OX + s
        for z, y, h in ((19.06, 0.98, 0.92), (19.96, 0.98, 0.92), (20.6, 0.58, 0.96)):
            t.box((x, y, z), (0.05, h, 0.05), p["dark"], sides="SNEW")
        sh.beam(t, p["dark"], (x, 1.44, 19.04), (x, 1.44, 19.96), 0.05, 0.05)
        sh.beam(t, p["dark"], (x, 1.44, 19.96), (x, 1.04, 20.62), 0.05, 0.05)


def scale(t, p, far):
    t.flat_up(14.75, 18.25, 9.9, 19.1, 0.052, p["concrete"], whole=True)
    t.flat_up(14.92, 18.08, 10.25, 18.75, 0.06, p["dark"], whole=True)
    if far:
        return
    for s in (-1, 1):
        t.box((16.5 + s * 1.66, 0.11, 14.5), (0.14, 0.14, 8.5), p["yellow"], sides="SNEWU")


def handler(t, p, far):
    X, Z = MHX, MHZ
    for s in (-1.3, 1.3):
        t.box((X + s, 0.52, Z), (0.76, 1.04, 4.8), p["track"], sides="EW" + ("U" if far else "SNU"),
              per={q: p["dark"] for q in "SNU"})
    if not far:
        t.box((X, 0.72, Z), (2.2, 0.56, 2.6), p["dark"], sides="SN")
    t.box((X, 1.92, Z + 0.45), (3.1, 1.6, 4.4), p["house"], sides="SNEWU" + ("" if far else "D"))
    t.box((X, 1.88, Z + 2.55), (3.16, 1.52, 0.9), p["dark"], sides="SEWU")
    cx, cz = X - 0.95, Z - 1.5
    t.box((cx, 3.84, cz), (1.28, 1.24, 1.7), p["cab"], sides="SNEW")
    t.box((cx, 4.52, cz), (1.42, 0.16, 1.92), p["arm"], sides="SNEWU" + ("" if far else "D"))
    a, k, tip = (X + 0.45, 2.35, Z - 0.4), (X + 3.1, 9.35, Z - 4.1), (X + 5.8, 7.6, Z - 6.8)
    sh.beam(t, p["arm"], a, k, 0.46, 0.62, ends=not far)
    sh.beam(t, p["arm"], k, tip, 0.34, 0.44, ends=not far)
    mx, mz = tip[0], tip[2]
    sides = 6 if far else 12
    sh.round_wall(t, p["magnet"], mx, mz, 0.84, 4.48, 4.82, sides)
    sh.cap(t, p["magnet top"], mx, mz, 0.84, 4.82, sides)
    cv.thin(t, p["dark"], [(mx - 0.05, 5.8, mz), (mx + 0.05, 5.8, mz), (mx + 0.05, 7.6, mz), (mx - 0.05, 7.6, mz)], [(0, 0), (0.1, 0), (0.1, 0.6), (0, 0.6)])
    if far:
        return
    for dx, dz in ((-0.55, 0.0), (0.28, -0.48), (0.28, 0.48)):
        sh.beam(t, p["dark"], (mx, 5.8, mz), (mx + dx, 4.85, mz + dz), 0.055, 0.055)
    t.box((X + 0.9, 2.95, Z + 1.4), (0.2, 0.65, 0.2), p["dark"], sides="SNEWU")
    for az in (-0.85, -1.35):
        sh.beam(t, p["dark"], (X - 0.85, 1.8, Z + az + 0.7), (X - 0.95, 3.05, Z + az - 0.35), 0.18, 0.22)
    t.box((cx, 3.12, cz), (1.36, 0.24, 1.8), p["dark"], sides="SNEWD")
    for dx in (-0.62, 0.62):
        for dz in (-0.82, 0.82):
            t.box((cx + dx, 3.84, cz + dz), (0.09, 1.32, 0.09), p["dark"], sides="SNEW")
    sh.beam(t, p["dark"], (X + 0.45, 1.95, Z - 1.55), (X + 1.85, 5.7, Z - 2.4), 0.18, 0.18)
    sh.beam(t, p["dark"], (X + 1.8, 7.2, Z - 2.45), (X + 4.3, 8.95, Z - 5.2), 0.14, 0.14)


def baler(t, p, far):
    X, Z = -20.0, 10.0
    t.box((X, 0.3, Z), (9.2, 0.6, 3.2), p["ram"], sides="SNEW")
    if far:
        t.box((X, 1.38, Z), (9.2, 1.6, 3.2), p["baler"], sides="SNEWU", per={"U": p["iron"]})
    else:
        for dz in (1.44, -1.44):
            t.box((X, 1.38, Z + dz), (9.2, 1.6, 0.32), p["baler"], sides="SNEWU", per={"E": p["dark"], "W": p["dark"], "U": p["dark"]})
        t.box((X - 4.42, 1.38, Z), (0.36, 1.6, 2.56), p["baler"], sides="EWU", per={"U": p["dark"]})
        t.flat_up(X - 4.6, X + 2.5, Z - 1.3, Z + 1.3, 0.61, p["iron"], whole=True)
        t.box((X + 3.6, 1.48, Z), (2.2, 1.8, 2.7), p["ram"], sides="SNEWU")
        t.box((X - 5.2, 1.1, Z + 0.8), (0.76, 1.16, 0.72), p["ram"], sides="SNEWU")
    sh.beam(t, p["baler"], (X - 1.1, 2.18, Z - 1.45), (X - 1.1, 4.1, Z - 2.85), 6.6, 0.24, ends=True)


def heap_of_scrap(t, p, far):
    for x, z, w, d, h, kind in HEAPS:
        sh.frustum(t, p[kind], x, z, w, d, 0.04, w * 0.36, d * 0.34, h, dx=0.4, dz=0.2)
    if far:
        t.box((-19.7, 0.9, 2.0), (7.0, 1.8, 3.0), p["bale red"], sides="SNEWU", per={"U": p["iron"]})
        return
    for x, y, z in ((3.2, 1.45, -8.6), (5.8, 1.15, -11.8), (12.4, 1.05, -7.2)):
        t.box((x, y, z), (0.82, 0.76, 1.56), p["fridge"], sides="SNEWU")
    for x, y, z, w, h, d, c in BALES:
        t.box((x, y, z), (w, h, d), p["bale " + c], sides="SNEWU")


def cars(t, p, far):
    for i, c in enumerate(("red", "blue", "green", "tan", "silver")):
        x, z = -28.0 + i * 5.6, 19.8
        t.box((x, 0.56, z), (4.2, 0.68, 1.76), p["car " + c], sides="SN" if far else "SNEWU",
              per={"E": p["hood " + c], "W": p["hood " + c], "U": p["hood " + c]})
        if far:
            t.face("south", x - 1.2, x + 0.9, 0.9, 1.36, z + 0.78, p["cabin " + c], whole=True)
            continue
        t.box((x - 0.15, 1.12, z), (2.1, 0.48, 1.56), p["cabin " + c], sides="SNEWU", per={"U": p["hood " + c]})
        for wx in (-1.3, 1.3):
            for way, k in (("S", 0.93), ("N", -0.93)):
                sh.disc(t, p["wheel"], x + wx, 0.28, z + k, 0.29, way, 8)


def bins(t, p, far):
    for i, (z, _, fill) in enumerate(BINS):
        x = 29.5
        t.face("west", z - 3.25, z + 3.25, 0.12, 1.8, x - 1.2, p["bin %d" % i], whole=True)
        t.face("east", z - 3.25, z + 3.25, 0.12, 1.8, x + 1.2, p["bin %d" % i], whole=True)
        for way, at in (("south", z + 3.25), ("north", z - 3.25)):
            t.face(way, x - 1.2, x + 1.2, 0.12, 1.8, at, p["bin %d" % i], whole=True)
        sh.frustum(t, p[fill if fill != "white" else "white"], x, z, 2.2, 6.3, 0.9 if far else 0.24, 1.0, 3.8, 1.5 if far else 1.38)
        if far:
            continue
        t.face("east", z - 3.15, z + 3.15, 0.24, 1.8, x - 1.1, p["bin %d" % i], whole=True)
        t.face("west", z - 3.15, z + 3.15, 0.24, 1.8, x + 1.1, p["bin %d" % i], whole=True)
        t.face("south", x - 1.1, x + 1.1, 0.24, 1.8, z - 3.15, p["bin %d" % i], whole=True)
        t.face("north", x - 1.1, x + 1.1, 0.24, 1.8, z + 3.15, p["bin %d" % i], whole=True)
        for dx in (-1.15, 1.15):
            t.flat_up(x + dx - 0.07, x + dx + 0.07, z - 3.3, z + 3.3, 1.81, p["dark"], whole=True)
        for dz in (-3.2, 3.2):
            t.flat_up(x - 1.08, x + 1.08, z + dz - 0.07, z + dz + 0.07, 1.81, p["dark"], whole=True)


def deck(t, p, far):
    y = 3.1
    t.wall("north", -24.4, -34.2, -7.0, 0, y, p["concrete"], Y0=0)
    t.face("west", -24.4, -17.6, 0, y, -34.2, p["concrete"])
    t.flat_up(-34.2, -7.0, -24.4, -17.6, y, p["deck"], whole=True)
    t.face("south", -34.2, -7.0, 0, y, -17.6, p["concrete"])
    t.box((-20.6, y + 0.14, -24.22), (27.2, 0.28, 0.34), p["yellow"], sides="SNEWU")
    sh.shape(t, p["ramp"], [(-7.0, y, -17.6), (17.0, 0.03, -17.6), (17.0, 0.03, -23.8), (-7.0, y, -23.8)], [(0, 0), (24, 0), (24, 6.2), (0, 6.2)])
    sh.shape(t, p["concrete"], [(17.0, 0.0, -23.8), (-7.0, 0.0, -23.8), (-7.0, y, -23.8), (17.0, 0.03, -23.8)], [(0, 0), (8, 0), (8, 3.1), (0, 0.03)])
    # the earth shoulder along its south side
    sh.shape(t, p["earth"], [(-34.2, 0.03, -15.4), (17.0, 0.03, -15.4), (17.0, 0.03, -17.6), (-34.2, y - 0.08, -17.6)],
             [(0, 0), (8, 0), (8, 2.4), (0, 2.4)])
    sh.shape(t, p["earth"], [(-34.2, 0.0, -17.6), (-34.2, 0.0, -15.4), (-34.2, 0.03, -15.4), (-34.2, y - 0.08, -17.6)],
             [(0, 0), (2.2, 0), (2.2, 0.03), (0, 2.4)])


def far_model(t, p):
    """A hundred-odd triangles: the fence, the office, the handler and its arm, the bales, two heaps, the deck."""
    t.flat_up(-34.5, 34.5, -24.5, 24.5, 0.04, p["ground"], whole=True)
    for name, way, at, a, b in (("fence ns", "west", -34.4, -24.4, 24.4), ("fence ns", "east", 34.4, -24.4, 24.4),
                                ("fence n", "north", -24.4, -7.0, 34.4), ("fence sw", "south", 24.4, -34.4, 12.0), ("fence se", "south", 24.4, 21.0, 34.4)):
        t.face(way, a, b, 0, FH, at, p[name], whole=True, ground=False)
    t.box((OX, 1.6, OZ), (3.2, 3.0, 9.0), p["trailer e"], sides="SNEWU", per={"S": p["trailer s"], "N": p["trailer n"], "U": p["roof"]})
    for z in (-4.8, -2.2):
        t.face("south" if z > MHZ else "north", MHX - 1.7, MHX + 1.7, 0, 1.04, z, p["track"], whole=True)
    t.box((MHX, 1.92, MHZ + 0.45), (3.1, 1.6, 4.4), p["house"], sides="SEWU")
    t.box((MHX - 0.95, 3.8, MHZ - 1.5), (1.34, 1.5, 1.8), p["cab"], sides="SNEW")
    a, k, tip = (MHX + 0.45, 2.35, MHZ - 0.4), (MHX + 3.1, 9.35, MHZ - 4.1), (MHX + 5.8, 7.6, MHZ - 6.8)
    sh.beam(t, p["arm"], a, k, 0.46, 0.62)
    sh.beam(t, p["arm"], k, tip, 0.34, 0.44)
    t.box((tip[0], 4.65, tip[2]), (1.5, 0.34, 1.5), p["magnet"], sides="SU")
    t.box((-20.0, 1.2, 10.0), (9.2, 2.4, 3.2), p["baler"], sides="SNEWU", per={"U": p["iron"]})
    t.box((-19.7, 0.9, 2.0), (7.0, 1.8, 3.0), p["bale red"], sides="SNEWU", per={"U": p["iron"]})
    for i, c in enumerate(("red", "blue", "green", "tan", "silver")):
        t.face("south", -30.1 + i * 5.6, -25.9 + i * 5.6, 0.22, 1.36, 19.8, p["car " + c], whole=True)
    for x, z, w, d, h, kind in HEAPS[:1]:
        sh.frustum(t, p[kind], x, z, w, d, 0.04, w * 0.36, d * 0.34, h, dx=0.4, dz=0.2)
    t.box((29.5, 0.96, -4.5), (2.4, 1.68, 23.5), p["bin 0"], sides="SWU")
    t.face("south", -34.2, -7.0, 0, 3.1, -17.6, p["concrete"], whole=True)
    t.flat_up(-34.2, -7.0, -24.4, -17.6, 3.1, p["deck"], whole=True)
    sh.shape(t, p["ramp"], [(-7.0, 3.1, -17.6), (17.0, 0.03, -17.6), (17.0, 0.03, -23.8), (-7.0, 3.1, -23.8)], [(0, 0), (24, 0), (24, 6.2), (0, 6.2)])
    gate_leaf(t, p)


def model(t, p, st, far):
    t.stretch = True
    if far:
        far_model(t, p)
        return
    t.flat_up(-34.5, 34.5, -24.5, 24.5, 0.04, p["ground"], whole=True)
    fences(t, p, far)
    trailer(t, p, far)
    scale(t, p, far)
    handler(t, p, far)
    baler(t, p, far)
    heap_of_scrap(t, p, far)
    cars(t, p, far)
    bins(t, p, far)
    deck(t, p, far)
    t.inside()
    a, b, c, d = OX - 1.6 + OT, OX + 1.6 - OT, OZ - 4.5 + OT, OZ + 4.5 - OT
    y0, y1 = OY0 + 0.04, OY1 - 0.08
    t.flat_up(a, b, c, d, y0 + 0.002, p["floor"], whole=True)
    t.wall("north", d, a, b, y0, y1, p["in end"], [(OX, 1.06, y0, OY0 + 2.1)], Y0=y0)
    t.face("south", a, b, y0, y1, c, p["in end"], whole=True)
    t.face("east", c, d, y0, y1, a, p["in side"], whole=True)
    t.wall("west", b, c, d, y0, y1, p["in side"], [(OZ + 0.45, 0.9, 1.4, 2.3)], Y0=y0)
    t.flat_up(a, b, c, d, y1, p["roof"], down=True, whole=True)
    t.face("east", OZ - 0.8, OZ + 0.8, 1.45, 2.35, a + 0.02, p["glass"], whole=True, ground=False)
    t.face("south", OX - 0.58, OX + 0.58, 1.45, 2.35, c + 0.02, p["glass"], whole=True, ground=False)
    t.box((OX + 1.0, OY0 + 0.46, OZ), (0.72, 0.88, 2.6), p["wood"], sides="SNWU", per={"U": p["desk"]})
    t.box((OX + 0.96, OY0 + 1.04, OZ - 0.4), (0.32, 0.3, 0.36), p["dark"], sides="SNEWU")


def gate(name, png, s, p):
    """The sliding gate as a part of its own, so the game can run it shut; its collider rides under it."""
    k = ot.T(s, False)
    gate_leaf(k, p, PIVOT)
    obj = k.k.make("gate", png)
    obj.location = bl(PIVOT)
    col = oc.Part("gate-colonly", origin=bl(PIVOT))
    col.box(bl((7.3, 1.24, 24.15)), (9.0, 0.16, 2.36), oc.mat("own_solid", "#808080"))
    col.finish()
    col.obj.data.materials.clear()
    col.obj.parent = obj
    col.obj.location = (0, 0, 0)


ot.build(__file__, "oxgate_scrapyard", {"": {"seed": 1968}}, paint, model,
         "Oxgate's north-door scrapyard, painted: the corrugated fence and sliding gate (part `gate`, child "
         "`gate-colonly`), the walk-in trailer office, the pickup scale, the material handler with its magnet, the baler "
         "and its bales, scrap heaps, dead cars, roll-off bins and the loading deck with its ramp.", parts=gate)
