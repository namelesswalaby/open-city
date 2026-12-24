"""Main Street's shop front kit, painted: `kit_shopfront_corner_b`, the old bank (15 m wide, three tall storeys, 14.90 m,
its dome 17.35 m), and `kit_shopfront_corner_b_k`, whose side street is on its left.

1905: cut stone, flat columns with leaves on their heads, a round corner under a copper dome and the way in beneath it,
between two stone columns. Each of the two has a painting of its own:
  corner_b    pale limestone; the dome has gone green, and a hundred years of its rain has run green down the drum.
  corner_b_k  brown sandstone, black with soot; somebody began to clean it from the corner, got a few windows down each
              street and stopped. The dome is still brown.

Run with:  python3 art/build.py kit_shopfront_corner_b_painted
Writes kit_shopfront_corner_b_painted and kit_shopfront_corner_b_k_painted, each also with see-through banking-hall
windows (..._painted_glass), a _far of each, their records, an image each (1024) and pictures. With real glass what hung in
a tall window (blind, curtain, lamp, plant) stands behind it as a flat card. Brushes and shared shape:
art/lib/oc_painter_main.py.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import numpy as np
import oc_painter_main as M
from oc_painter_main import FL, INK, STAIN, flip, mix, ramp

BASE = "kit_shopfront_corner_b"
CX0, CZ0 = 3.70, 11.20                                       # where the cut corner begins on each street
XS, ZS = (-5.20, -1.75, 1.65), (9.0, 4.6, -0.6, -5.8, -11.0)
PX, PZ = (-6.85, -3.45, -0.05, 3.35), (10.9, 7.0, 2.0, -3.2, -8.4, -13.6)
UPS = ((6.325, 8.575), (10.025, 12.275))
R, HALF = 2.65, 69.7                                         # the drum, and how far round it shows from the street
ARC = [45 - HALF + 2 * HALF * i / 7 for i in range(8)]


class Look:
    def __init__(self, k):
        self.k = k
        self.wall = "#a5876a" if k else "#c9c0a8"
        self.trim, self.lit, self.dark = ("#4a3324", "#b98c5a", "#1e130c") if k else ("#3d4a44", "#9fae9f", "#161c19")
        self.gold = "#c79a4a"
        self.door, self.dl, self.dd = "#5c4224", "#c79a5c", "#20150a"
        self.copper = "#6b4a36" if k else "#5f8f7c"


def soot(r, look, mids, side, depth):
    """How dirty the stone is; on the one that was half cleaned, black past where they stopped."""
    if look.k:
        stop = (4.1 if side else 2.6) + 0.12 * np.sign(np.sin(r.Y * 2.1)) + 0.25 * (r.noise(0.5, 0.5, 2) - 0.5)
        far = r.X if side else (r.mw - r.X)                  # from the corner
        black = ramp(far, stop, stop + 0.12)
        r.shade(black * (0.72 + 0.28 * r.noise(1.2, 1.6, 3)), "#5a4d44", 0.68)
        r.fill("#fff6e6", (1 - black), 0.12)
    else:
        r.shade(r.noise(1.0, 2.4, 3) ** 2, "#7d7463", 0.45)


def ground(r, mids, side, look):
    """The banking hall's wall, 5.32 m high: deep-cut blocks on a grey plinth, wedge stones over each window."""
    r.blocks("#e6e2d8", 0.92, 0.44, 0.045, "#8c8474", vary=0.035, tints=("#dcd7ca", "#f0ece2", "#d8d2c4"), chance=0.4, lip=0.05)
    r.mottle(1.2, 0.9, 0.08, warm=False)
    for x in mids:
        a, b, y0, y1 = x - 1.10, x + 1.10, 0.97, 4.22
        q = r.box(a - 0.22, y0 - 0.24, b + 0.22, y1 + 0.20)
        r.fill("#efebe0", q)
        r.raised(a - 0.22, y0 - 0.24, b + 0.22, y1 + 0.20, 0.03, a=0.55)
        r.shade(r.box(a - 0.05, y0, a, y1) + r.box(b, y0, b + 0.05, y1), "#6d6454", 0.6)
        for k in range(-4, 5):                               # wedges
            c = x + k * 0.27
            r.shade(r.line(c + 0.135 + k * 0.01, y1, c + 0.135 + k * 0.045, y1 + 0.62, 0.028) * (np.abs(r.X - x) < 1.32), "#7a705f", 0.7)
        r.fill("#f7f3e8", r.poly([(x - 0.20, y1 - 0.02), (x + 0.20, y1 - 0.02), (x + 0.27, y1 + 0.70), (x - 0.27, y1 + 0.70)]))
        r.shade(r.line(x - 0.27, y1 + 0.70, x - 0.20, y1, 0.04) + r.line(x + 0.27, y1 + 0.70, x + 0.20, y1, 0.05), "#6d6454", 0.7)
        M.run_off(r, a - 0.1, b + 0.1, y0 - 0.24, n=7, long=(0.2, 0.6), a=(0.3, 0.6))
    q = r.box(0, 0, r.mw, 0.52)
    r.fill("#a7a49b", q)
    r.shade(q * (r.noise(0.05, 0.05, 1) > 0.62), "#5f5d57", 0.45)
    r.shade(q * ((r.X % 1.6) < 0.03), "#4a4844", 0.7)
    r.light(r.box(0, 0.47, r.mw, 0.53), "#ffffff", 0.45)
    r.shade(r.box(0, 0.42, r.mw, 0.47), "#4a4844", 0.35)
    r.shade(ramp(r.Y, 4.4, 5.3), "#6d6454", 0.35)
    r.splash(0.5, a=0.45)
    soot(r, look, mids, side, 1)


def upper(r, mids, side, look):
    """Two floors of smooth blocks, 8.2 m high from 5.40: a moulded frame round each window, a wreath between."""
    r.blocks("#ebe7dc", 0.86, 0.41, 0.022, "#a79f8d", vary=0.025, tints=("#e2ddd0", "#f3efe5"), chance=0.35, lip=0.02)
    r.mottle(1.6, 1.4, 0.07, warm=False)
    r.at(0, 5.40)
    for x in mids:
        for f, (y0, y1) in enumerate(UPS):
            a, b = x - 0.875, x + 0.875
            r.fill("#f3efe4", r.box(a - 0.17, y0 - 0.10, b + 0.17, y1 + 0.30))
            r.raised(a - 0.17, y0 - 0.10, b + 0.17, y1 + 0.30, 0.03, a=0.55)
            r.raised(a - 0.08, y0, b + 0.08, y1 + 0.09, 0.025, a=0.45, sunk=True)
            r.shade(r.box(a - 0.24, y1 + 0.24, b + 0.24, y1 + 0.30), "#6d6454", 0.5)
            M.run_off(r, a - 0.1, b + 0.1, y0 - 0.18, n=6, long=(0.5, 1.2), a=(0.25, 0.55), colour="#7d7463")
        c = (UPS[0][1] + UPS[1][0]) / 2 + 0.05
        r.fill("#f3efe4", r.box(x - 0.80, c - 0.42, x + 0.80, c + 0.36))
        r.raised(x - 0.80, c - 0.42, x + 0.80, c + 0.36, 0.035, sunk=True, a=0.55)
        d = np.sqrt((r.X - x) ** 2 + (r.Y - c + 0.03) ** 2)
        w = (np.abs(d - 0.21) < 0.07) * (0.55 + 0.45 * np.sin(np.arctan2(r.Y - c + 0.03, r.X - x) * 18))
        r.shade(np.clip(w, 0, 1), "#7a705f", 0.7)
        r.light((np.abs(d - 0.24) < 0.025) * (r.Y > c), "#ffffff", 0.5)
        for s in (-1, 1):
            r.shade(r.line(x + s * 0.24, c + 0.06, x + s * 0.66, c + 0.18, 0.05) + r.line(x + s * 0.66, c + 0.18, x + s * 0.68, c - 0.12, 0.05), "#7a705f", 0.55)
    r.shade(ramp(r.Y, 12.6, 13.6), "#6d6454", 0.5)
    r.shade(1 - ramp(r.Y, 5.9, 6.3), "#6d6454", 0.3)
    soot(r, look, mids, side, 2)


def pilaster(r, look, dirty=0.0):
    """One flat column, 0.70 x 8.2 m: base, flutes, a head of leaves."""
    r.fill("#f1ede2")
    r.mottle(0.4, 1.4, 0.05, warm=False)
    for k in range(5):
        x = 0.13 + 0.11 * k
        r.shade(r.box(x - 0.025, 0.62, x + 0.025, 7.25), "#6d6454", 0.62)
        r.light(r.box(x + 0.027, 0.62, x + 0.045, 7.25), "#ffffff", 0.5)
    for y in (0.0, 0.30, 0.48, 7.32, 8.00):
        r.fill("#f7f3e8", r.box(0, y, 0.7, y + 0.13))
        r.shade(r.box(0, y - 0.03, 0.7, y + 0.01), "#5a5142", 0.65)
    for row, n in ((7.50, 4), (7.72, 3)):
        for k in range(n):
            x = 0.7 * (k + 0.5) / n
            r.fill("#fbf7ec", r.oval(x, row + 0.10, 0.085, 0.15))
            r.shade(r.line(x, row - 0.02, x, row + 0.20, 0.016) + r.oval(x + 0.07, row + 0.02, 0.03, 0.08), "#6d6454", 0.6)
    r.shade(r.noise(0.4, 2.6, 3) ** 2, "#7d7463", 0.40)
    if dirty:
        r.shade(0.72 + 0.28 * r.noise(0.5, 1.6, 3), "#5a4d44", 0.68 * dirty)


def drum(r, look):
    """One face of the round corner, 0.92 x 8.2 m, with what has run down it from the dome."""
    r.blocks("#eeeadf", 0.92, 0.41, 0.022, "#a79f8d", vary=0.03, offset=0.0, lip=0.02)
    r.mottle(0.5, 1.6, 0.06, warm=False)
    for x in (0.10, 0.82):
        r.shade(r.box(x - 0.02, 0.5, x + 0.02, 7.6), "#6d6454", 0.55)
        r.light(r.box(x + 0.02, 0.5, x + 0.04, 7.6), "#ffffff", 0.45)
    r.shade(ramp(r.Y, 7.4, 8.2), "#6d6454", 0.45)
    col = "#7a4a34" if look.k else "#5f9a84"
    for _ in range(9):
        r.drip(r.rng.uniform(0.04, 0.88), 8.2, r.rng.uniform(1.5, 6.5), r.rng.uniform(0.06, 0.16), col, r.rng.uniform(0.35, 0.75))


def cornice(r, look):
    """Stone cornice, 7.5 x 0.60 m: teeth under a deep lip."""
    r.fill("#efebe0")
    r.mottle(0.9, 0.2, 0.05, warm=False)
    r.shade(r.box(0, 0.0, 7.5, 0.24), "#6d6454", 0.45)
    for k in range(34):
        x = 7.5 * k / 34
        r.fill("#f7f3e8", r.box(x, 0.05, x + 0.13, 0.22))
        r.shade(r.box(x + 0.13, 0.05, x + 0.17, 0.22), "#3f382d", 0.6)
    r.shade(r.box(0, 0.24, 7.5, 0.29), "#4a4236", 0.75)
    r.light(r.box(0, 0.50, 7.5, 0.60), "#ffffff", 0.45)
    r.shade(r.box(0, 0.40, 7.5, 0.43), "#6d6454", 0.5)
    r.shade(r.noise(0.6, 0.4, 3) ** 2, "#6d6454", 0.6)
    for _ in range(16):
        r.drip(r.rng.uniform(0, 7.5), 0.5, r.rng.uniform(0.2, 0.5), r.rng.uniform(0.05, 0.1), "#5a5142", r.rng.uniform(0.3, 0.6))


def rail(r, look):
    """The stone rail along the roof, 5 x 0.85 m, its turned posts cut in shade."""
    r.fill("#ebe7dc")
    r.mottle(0.9, 0.4, 0.06, warm=False)
    r.shade(r.box(0.55, 0.16, 5.0, 0.64), "#4a4236", 0.85)
    for k in range(17):
        x = 0.70 + 0.26 * k
        r.fill("#efebe0", r.oval(x, 0.33, 0.085, 0.15))
        r.fill("#efebe0", r.box(x - 0.045, 0.16, x + 0.045, 0.64))
        r.fill("#f7f3e8", r.box(x - 0.08, 0.57, x + 0.08, 0.64))
        r.shade(r.box(x + 0.03, 0.16, x + 0.05, 0.64), "#6d6454", 0.6)
    r.light(r.box(0, 0.74, 5.0, 0.85), "#ffffff", 0.45)
    r.shade(r.box(0, 0.64, 5.0, 0.68), "#4a4236", 0.4)
    r.raised(0.05, 0.12, 0.50, 0.66, 0.03, sunk=True, a=0.5)
    r.shade(r.noise(0.5, 0.7, 3) ** 2, "#6d6454", 0.55)


def portal(r, look):
    """The great stone over the way in, 5.40 x 1.95 m: a blank shield with ropes of leaves, no name and no date."""
    r.fill("#f1ede2")
    r.mottle(1.0, 0.7, 0.06, warm=False)
    r.raised(0, 0, 5.4, 1.95, 0.05, a=0.5)
    r.raised(0.35, 0.30, 5.05, 1.50, 0.05, sunk=True, a=0.6)
    c = 2.70
    for s in (-1, 1):
        for u in np.linspace(0, 1, 34):
            x, y = c + s * (0.62 + 1.50 * u), 1.18 - 1.7 * (u - u * u)
            r.fill("#dcd6c6" if int(u * 33) % 2 else "#fbf7ec", r.oval(x, y, 0.085, 0.075))
            r.shade(r.oval(x + 0.03, y - 0.05, 0.05, 0.035), "#6d6454", 0.6)
        r.fill("#fbf7ec", r.oval(c + s * 2.16, 1.16, 0.12, 0.12))
        r.shade(r.oval(c + s * 2.16, 1.16, 0.05, 0.05), "#6d6454", 0.7)
    r.shade(r.oval(c + 0.04, 0.86, 0.50, 0.60), "#6d6454", 0.7)
    r.fill("#fbf7ec", r.oval(c, 0.90, 0.48, 0.58))
    r.shade(r.oval(c, 0.90, 0.38, 0.47), "#8c8474", 0.45)
    r.fill("#efebe0", r.oval(c, 0.90, 0.35, 0.44))
    r.shade(ramp(r.Y, 1.55, 1.95), "#6d6454", 0.4)
    r.shade(r.noise(0.7, 0.9, 3) ** 2, "#7d7463", 0.40)
    M.run_off(r, 0.3, 5.1, 1.93, n=14, long=(0.4, 1.3), a=(0.25, 0.5), colour="#7d7463")


def shaft(r):
    """One face of a round stone column, 0.31 x 3.4 m."""
    r.fill("#f1ede2")
    r.shade(r.box(0.0, 0.42, 0.045, 2.95) + r.box(0.265, 0.42, 0.31, 2.95), "#6d6454", 0.5)
    r.light(r.box(0.10, 0.42, 0.20, 2.95), "#ffffff", 0.35)
    for y in (0.0, 0.18, 0.34, 2.96, 3.24):
        r.shade(r.box(0, y - 0.02, 0.31, y + 0.02), "#5a5142", 0.7)
    r.fill("#fbf7ec", r.oval(0.155, 3.10, 0.12, 0.14))
    r.shade(r.line(0.155, 2.98, 0.155, 3.22, 0.018), "#6d6454", 0.6)
    r.shade(r.noise(0.3, 1.4, 3) ** 2, "#7d7463", 0.4)


def copper(r, look):
    """The dome's copper, all the way round by 3 m up: standing seams, and the weather on it."""
    r.fill(look.copper)
    if look.k:
        r.fill("#7f9a80", (r.noise(1.1, 0.6, 3) > 0.62), 0.45)
        r.shade(r.noise(0.8, 1.2, 3) ** 2, "#2a1a12", 0.55)
    else:
        r.fill("#8fb8a2", r.noise(0.9, 0.9, 3) ** 1.5, 0.55)
        r.fill("#4a5a48", (r.noise(0.7, 1.4, 3) > 0.64), 0.5)
    n = 18
    for k in range(n + 1):
        x = r.mw * k / n
        r.shade(r.box(x - 0.05, 0, x + 0.02, r.mh), "#1c2a24" if not look.k else "#1a100a", 0.6)
        r.light(r.box(x + 0.02, 0, x + 0.07, r.mh), "#ffffff", 0.35)
    for y in (1.30, 2.55):
        r.shade(r.box(0, y - 0.04, r.mw, y), INK, 0.45)
        r.light(r.box(0, y, r.mw, y + 0.04), "#ffffff", 0.3)


def hall(r, look):
    """The banking hall's wall, 5.88 x 5.28 m: marble below, flat columns, a painted frieze. No name."""
    r.fill("#d9d0b4" if not look.k else "#cdbf9f")
    r.mottle(1.2, 0.9, 0.05)
    q = r.box(0, 0, 5.88, 1.30)
    r.fill("#8f9a8c" if not look.k else "#9a7f68", q)
    v = np.abs(np.sin(r.X * 2.3 + 4.0 * r.noise(0.8, 0.5, 3) + r.Y * 1.7))
    r.fill("#dfe0d2", q * (v < 0.05), 0.6)
    r.shade(q * ((r.X % 1.176) < 0.025), INK, 0.5)
    r.fill("#5a5a4e", r.box(0, 0, 5.88, 0.18))
    r.fill("#efe8d2", r.box(0, 1.28, 5.88, 1.38))
    r.shade(r.box(0, 1.22, 5.88, 1.28), INK, 0.4)
    for x in (0.0, 2.94):
        r.fill("#efe8d2", r.box(x + 0.02, 1.38, x + 0.42, 4.35))
        for k in range(3):
            r.shade(r.box(x + 0.10 + 0.10 * k, 1.60, x + 0.13 + 0.10 * k, 4.0), "#8c7f62", 0.5)
        r.fill(look.gold, r.box(x, 4.08, x + 0.44, 4.35))
        r.shade(r.box(x, 4.02, x + 0.44, 4.08), INK, 0.4)
        r.raised(x + 0.72, 1.75, x + 2.62, 3.95, 0.035, sunk=True, a=0.4)
    for x in (1.67, 4.61):                                   # a lamp on a bracket in each panel
        r.light(r.oval(x, 3.0, 0.95, 0.95, 0.95), "#ffcf80", 0.45)
        r.fill(look.gold, r.box(x - 0.02, 2.55, x + 0.02, 2.95))
        r.fill("#fff0c4", r.oval(x, 3.05, 0.14, 0.14))
    r.fill("#8a5a44" if not look.k else "#4a5f58", r.box(0, 4.40, 5.88, 4.86))
    for k in range(12):                                      # a key pattern
        x = 0.49 * k
        for a, b, c, d in ((0.06, 4.50, 0.10, 4.76), (0.06, 4.72, 0.40, 4.76), (0.36, 4.58, 0.40, 4.76), (0.20, 4.58, 0.40, 4.62), (0.06, 4.50, 0.49, 4.54)):
            r.fill(look.gold, r.box(x + a, b, x + c, d))
    r.fill("#efe8d2", r.box(0, 4.86, 5.88, 5.02))
    r.shade(r.box(0, 4.82, 5.88, 4.86), INK, 0.5)
    r.fill("#f1ebd8", r.box(0, 5.02, 5.88, 5.28))
    r.shade(1 - ramp(r.Y, 0, 0.35), INK, 0.35)


def marble(r):
    """The floor, 3 x 3 m: big pale squares with a small dark one at each corner."""
    r.blocks("#d8d1bf", 0.75, 0.75, 0.016, "#8d8571", vary=0.03, offset=0.0, tints=("#cfc7b3", "#e2dccb"), chance=0.4)
    v = np.abs(np.sin(r.X * 3.1 + 5.0 * r.noise(0.7, 0.6, 3) - r.Y * 2.0))
    r.fill("#f1ecdf", v < 0.05, 0.6)
    d = np.abs((r.X + 0.375) % 0.75 - 0.375) + np.abs((r.Y + 0.375) % 0.75 - 0.375)
    r.fill("#46524c", d < 0.13)
    r.shade(r.noise(0.9, 0.9, 3) ** 2, STAIN, 0.22)


def coffer(r):
    """The plaster ceiling, 2.4 x 2.4 m: four sunk squares, a gilt flower in each."""
    r.fill("#e6dec8")
    for i in range(2):
        for j in range(2):
            x, y = 1.2 * i, 1.2 * j
            r.raised(x + 0.12, y + 0.12, x + 1.08, y + 1.08, 0.05, sunk=True, a=0.6)
            r.fill("#d3c9ae", r.box(x + 0.22, y + 0.22, x + 0.98, y + 0.98))
            r.raised(x + 0.22, y + 0.22, x + 0.98, y + 0.98, 0.03, sunk=True, a=0.5)
            for k in range(8):
                a = k * np.pi / 4
                r.fill("#c79a4a", r.oval(x + 0.6 + 0.11 * np.cos(a), y + 0.6 + 0.11 * np.sin(a), 0.055, 0.055))
            r.fill("#7a5a24", r.oval(x + 0.6, y + 0.6, 0.05, 0.05))
    r.mottle(0.6, 0.6, 0.05)


def vault(r):
    """The strongroom's round door, 2.2 x 2.2 m: brushed steel, bolts, a wheel."""
    r.fill("#6d7274")
    r.mottle(0.5, 0.1, 0.06, warm=False)
    r.raised(0, 0, 2.2, 2.2, 0.05, a=0.6)
    d, a = np.sqrt((r.X - 1.1) ** 2 + (r.Y - 1.1) ** 2), np.arctan2(r.Y - 1.1, r.X - 1.1)
    r.fill("#2a2e30", d < 1.02)
    r.fill("#9aa0a0", d < 0.97)
    r.shade((d < 0.97) * (0.5 + 0.5 * np.cos(2 * a - 1.6)), "#3a4042", 0.55)
    r.light((np.abs(d - 0.93) < 0.02) * (r.Y > r.X - 0.4), "#ffffff", 0.6)
    r.fill("#b9923e", np.abs(d - 0.76) < 0.035)
    for k in range(16):
        t = k * np.pi / 8
        x, y = 1.1 + 0.86 * np.cos(t), 1.1 + 0.86 * np.sin(t)
        r.shade(r.oval(x + 0.015, y - 0.015, 0.05, 0.05), INK, 0.6)
        r.fill("#c9cdca", r.oval(x, y, 0.038, 0.038))
    for k in range(5):
        t = k * 2 * np.pi / 5 + 0.3
        r.fill("#c79a4a", r.line(1.1, 1.1, 1.1 + 0.42 * np.cos(t), 1.1 + 0.42 * np.sin(t), 0.05))
    r.fill("#c79a4a", np.abs(d - 0.36) < 0.03)
    r.fill("#8a6a2a", d < 0.09)


def grille(r):
    """The tellers' brass bars, 2.4 x 0.48 m, an opening every so often."""
    r.fill("#3a2a18")
    for k in range(40):
        x = 0.06 * k
        r.fill("#c79a4a", r.box(x, 0, x + 0.022, 0.48))
    r.fill("#1e150c", r.box(0.85, 0.0, 1.55, 0.30))
    r.frame(0.83, -0.05, 1.57, 0.32, 0.035, "#dcb765")
    for y in (0.0, 0.42):
        r.fill("#dcb765", r.box(0, y, 2.4, y + 0.05))
        r.shade(r.box(0, y - 0.02, 2.4, y), INK, 0.6)


BANK = (2.20, 3.25)                                          # a banking-hall window, wide and high
GLASS = (0.10, BANK[0] - 0.10, 0.09, BANK[1] - 0.07)         # its glass inside the frame (M.sash's own numbers)
MEET = 0.09 + (GLASS[3] - GLASS[2]) * 0.62


def bank(r, t, l, d, w, seed):
    """A tall window of the hall: with real glass, `opening` is what is cut out, and it glows only while painted."""
    lamps = getattr(r.sheet, "lamps", [])
    had = len(lamps)
    M.sash(r, t, l, d, lites=(3, 3), dress=w, seed=seed, warm=0.45, meet=0.62, side=0.10)
    r.opening = GLASS
    r.bars = [GLASS[0] + (GLASS[1] - GLASS[0]) * q / 3 for q in (1, 2)]
    r.rails = [MEET]
    r.sheet.shop = getattr(r.sheet, "shop", []) + list(r.sheet.lamps[had:])


def cards(reg, words):
    """What hangs in a window, as flat pieces of its own painting: (left foot, right foot, right head, left head) each, in
    the piece's metres."""
    x0, x1, y0, y1 = GLASS
    w, h, out = x1 - x0, y1 - y0, []

    def box(a, b, c, d):
        out.append(((a, c), (b, c), (b, d), (a, d)))
    for word in words.split("+"):
        if word.startswith("roller"):
            box(x0, x1, y1 - h * int(word[6:]) / 100.0 - 0.02, y1)
        elif word == "slats":                                # one end let down
            out.append(((x0, y1 - h * 0.62), (x1, y1 - h * 0.62 + w * 0.16), (x1, y1), (x0, y1)))
        elif word in ("curtain", "drapes"):
            box(x0, x0 + w * 0.24, y0, y1)
            box(x1 - w * 0.24, x1, y0, y1)
        elif word == "lamp":
            box(x0 + w * 0.62 - 0.19, x0 + w * 0.62 + 0.19, y0, y0 + (MEET - y0) * 0.30 + 0.24)
        elif word == "plant":
            box(x0 + w * 0.40 - 0.30, x0 + w * 0.40 + 0.30, y0, y0 + 0.66)
    return out


def bronze(r, look):
    """A heavy bronze leaf, 1.15 x 2.85 m: six sunk panels with a stud in each."""
    r.fill(look.door)
    r.mottle(0.3, 0.6, 0.12)
    r.fill("#5f8f7c", (r.noise(0.2, 0.3, 3) > 0.70), 0.45)
    for i in range(2):
        for j in range(3):
            x, y = 0.10 + 0.50 * i, 0.12 + 0.90 * j
            r.raised(x, y, x + 0.45, y + 0.80, 0.045, sunk=True, lit=look.dl, dark=look.dd, a=0.75)
            r.fill(look.dl, r.oval(x + 0.225, y + 0.40, 0.07, 0.07))
            r.shade(r.oval(x + 0.245, y + 0.38, 0.04, 0.04), look.dd, 0.6)
    r.raised(0, 0, 1.15, 2.85, 0.03, lit=look.dl, dark=look.dd, a=0.7)


def painter(k):
    look = Look(k)

    def paint():
        t, l, d = look.trim, look.lit, look.dark
        a = M.Atlas(1024, seed=1906 if k else 1905)
        grey = dict(tone="#8f7a68" if k else "#8c8576", joint="#a89a88", tints=("#7f6b5b", "#9c8673") if k else ("#7d7768", "#9b9484"), vary=0.05)
        a.add("brick", (1024, 88), (25.6, 2.4), lambda r: M.side_wall(r, **grey), wrap=True)
        a.add("gs", (380, 180), (11.2, 5.32), lambda r: ground(r, [x + 7.5 for x in XS], False, look))
        a.add("ge", (890, 180), (26.2, 5.32), lambda r: ground(r, [CZ0 - z for z in ZS], True, look))
        a.add("us", (280, 205), (11.2, 8.2), lambda r: upper(r, [x + 7.5 for x in XS], False, look))
        a.add("ue", (655, 205), (26.2, 8.2), lambda r: upper(r, [CZ0 - z for z in ZS], True, look))
        a.add("pil", (22, 205), (0.70, 8.2), lambda r: pilaster(r, look))
        a.add("pil2", (22, 205), (0.70, 8.2), lambda r: pilaster(r, look, 1.0 if k else 0.0))
        a.add("drum", (32, 205), (0.92, 8.2), lambda r: drum(r, look))
        a.add("cornice", (225, 18), (7.5, 0.60), lambda r: cornice(r, look))
        a.add("rail", (150, 26), (5.0, 0.85), lambda r: rail(r, look))
        a.add("portal", (180, 66), (5.40, 1.95), lambda r: portal(r, look))
        a.add("shaft", (12, 112), (0.31, 3.4), shaft)
        a.add("copper", (256, 52), (15.8, 2.95), lambda r: copper(r, look))
        dress = (("slats",), ("curtain+lamp",), ("roller28+plant",)) if not k else (("drapes+lamp",), ("roller44",), ("slats+plant",))
        for i, w in enumerate(dress):
            a.add("bank%d" % (i + 1), (80, 118), BANK, lambda r, w=w, i=i: bank(r, t, l, d, w, 1.1 * i + 2 * k))
        dress = (("roller40",), ("curtain",), ("slats+boxes",), ("roller20+plant",)) if not k else (("slats",), ("roller55",), ("drapes+lamp",), ("roller24+cooler",))
        for i, w in enumerate(dress):
            a.add("up%d" % (i + 1), (58, 74), (1.75, 2.25), lambda r, w=w, i=i: M.sash(r, t, l, d, lites=(2, 2), dress=w, seed=0.8 * i + 3 * k, warm=0.2 if "lamp" in w[0] else 0.0))
        a.add("dw", (32, 74), (0.92, 2.25), lambda r: (M.sash(r, t, l, d, lites=(1, 1), dress=("curtain",), seed=2.2, side=0.16)))
        a.add("sign", (240, 26), (9.6, 0.95), lambda r: (M.stone(r, "#e4dcc4" if not k else "#a8896c"), r.raised(0, 0, 9.6, 0.95, 0.05, a=0.55), r.raised(0.14, 0.14, 9.46, 0.81, 0.03, sunk=True, a=0.4), M.run_off(r, 0.2, 9.4, 0.93, n=16, long=(0.2, 0.6), a=(0.2, 0.45))))
        a.add("hall", (156, 140), (5.88, 5.28), lambda r: hall(r, look))
        a.add("marble", (90, 90), (3.0, 3.0), marble)
        a.add("tin", (72, 72), (2.4, 2.4), coffer)
        a.add("lamps", (56, 56), (2.4, 2.4), lambda r: (coffer(r), r.light(r.oval(1.2, 1.2, 1.2, 1.2, 0.95), "#ffffff", 0.9), r.fill("#ffffff", r.oval(1.2, 1.2, 0.34, 0.34, 0.12))), label="ceiling with a light")
        a.add("glow", (70, 104), (2.20, 3.25), lambda r: M.street_glass(r, t))
        a.add("counter", (72, 38), (2.1, 1.16), lambda r: M.counter(r, wood="#5e3f24", top="#d9d0b8"))
        a.add("grille", (84, 18), (2.4, 0.48), grille)
        a.add("vault", (100, 100), (2.2, 2.2), vault)
        a.add("bronze", (44, 104), (1.15, 2.85), lambda r: bronze(r, look))
        a.add("leaf", (44, 104), (0.96, 2.38), lambda r: M.leaf(r, look.door, lit=look.dl, dark=look.dd))
        a.add("rear", (52, 66), (1.30, 1.80), lambda r: M.rear_window(r))
        a.add("roof", (84, 84), (6.0, 6.0), M.roof)
        a.add("step", (64, 40), (2.0, 1.25), lambda r: M.step(r, "#98958c"))
        a.add("cream", (48, 48), (1.0, 1.0), lambda r: M.stone(r, "#cfc6b0" if not k else "#9c7f64"))
        a.add("pale", (48, 48), (1.0, 1.0), lambda r: M.stone(r, "#efebe0", stains=0.25))
        a.add("wood", (28, 28), (0.7, 0.7), M.swatch("#5e3f24"))
        p = a.paint()
        p["room"], p["floor"] = p["hall"], p["marble"]      # their names for the night: the hall lights as a shop's room does
        return p, a.sheet
    return paint


def shape(sheet, p, name, deep, turn):
    kk = "_k" in name
    k = M.Front(sheet, p, name, deep, 15.0)
    k.brick_role = "painted"
    W, E, N, S = k.W, k.E, k.N, k.S
    cream, pale, wood, step = p["cream"].uv(), p["pale"].uv(), p["wood"].uv(), p["step"].uv()
    cx, cz = E - 2.55, S - 2.55
    side = p["gs"].uv(0.05, 1.0, 0.35, 3.6)
    n = 0.36 / math.sqrt(2)                                  # the lintel's half thickness, along x and along z
    # --- the hall's wall on both streets, its tall windows
    k.on("wall").facade(p["gs"], W, CX0, 0.08, 5.40, S, [(x, 2.20, 1.05, 4.30) for x in XS])
    k.side_facade(p["ge"], N, CZ0, 0.08, 5.40, E, [(z, 2.20, 1.05, 4.30) for z in ZS])
    dress = (("drapes+lamp", "roller44", "slats+plant") if kk else ("slats", "curtain+lamp", "roller28+plant"))
    for way, mids, at in (("S", XS, S), ("E", ZS, E)):
        for i, c in enumerate(mids):
            pick = (i + 1) % 3 if way == "S" else (i * 2) % 3
            reg, turned = p["bank%d" % (pick + 1)], way == "E" and i % 2 == 1
            k.bay(way, flip(reg.uv()) if turned else reg.uv(), c, BANK[0], 1.05, 4.30, at, back=0.20, reveal=side)
            if not k.glass:
                continue
            for q in cards(reg, dress[pick]):
                pic = [(reg.uv(x, y, x, y)[0], reg.uv(x, y, x, y)[1]) for x, y in q]
                if turned:
                    q = [(BANK[0] - x, y) for x, y in q]
                    q, pic = [q[1], q[0], q[3], q[2]], [pic[1], pic[0], pic[3], pic[2]]
                deep = at - 0.27
                pts = [(c - BANK[0] / 2 + x, 1.05 + y, deep) if way == "S" else (deep, 1.05 + y, c + BANK[0] / 2 - x) for x, y in q]
                k.on("painted").shape4(pts, pic, 0.9)
    k.on("wall").small = True
    for x in XS:
        k.box(x - 1.24, x + 1.24, 0.88, 1.05, S, S + 0.17, pale, "SUEW")
    for z in ZS:
        k.box(E, E + 0.17, 0.88, 1.05, z - 1.24, z + 1.24, pale, "EUSN")
    k.small = False
    # --- two floors over it
    k.on("wall").facade(p["us"], W, CX0, 5.40, 13.60, S, [(x, 1.75, a, b) for a, b in UPS for x in XS], cut_y=(9.3, 12.6))
    k.side_facade(p["ue"], N, CZ0, 5.40, 13.60, E, [(z, 1.75, a, b) for a, b in UPS for z in ZS], cut_y=(9.3, 12.6))
    for f, (y0, y1) in enumerate(UPS):
        for way, mids, at in (("S", XS, S), ("E", ZS, E)):
            for i, c in enumerate(mids):
                q = i * 3 + f * 2 + (way == "E") * 5 + i * i
                uv = p["up%d" % (q % 4 + 1)].uv()
                k.bay(way, flip(uv) if q % 3 == 1 else uv, c, 1.75, y0, y1, at, back=0.16, reveal=side)
                k.on("wall").small = True
                if way == "S":
                    k.box(c - 1.0, c + 1.0, y0 - 0.16, y0, S, S + 0.17, pale, "SUD")
                else:
                    k.box(E, E + 0.17, y0 - 0.16, y0, c - 1.0, c + 1.0, pale, "EUD")
                k.small = False
    k.on("wall").thin = True
    pe = p["pil"].uv(0, 0, 0.24, 8.2)
    for x in PX:
        pl = p["pil" if x > 2 or not kk else "pil2"].uv()
        k.box(x - 0.35, x + 0.35, 5.40, 13.60, S, S + 0.24, pl, "SEW", uvs={"E": pe, "W": pe})
    for z in PZ:
        pl = p["pil" if z > 6.5 or not kk else "pil2"].uv()
        k.box(E, E + 0.24, 5.40, 13.60, z - 0.35, z + 0.35, pl, "ESN", uvs={"S": pe, "N": pe})
    k.thin = False
    # --- the blank boards of stone, the cornice, the rail
    sg = p["sign"].uv()
    k.on("painted").box(-6.55, 3.05, 4.975, 5.925, S, S + 0.30, sg, "SUDEW", uvs={q: cream for q in "UDEW"})
    k.box(E, E + 0.30, 4.975, 5.925, -6.40, 5.20, sg, "EUDSN", uvs={q: cream for q in "UDSN"})
    c, ra = p["cornice"], p["rail"]
    k.on("wall")
    k.south(W, -1.65, 13.505, 14.055, S + 0.55, c.uv(0, 0, 5.85, 0.6))
    k.south(-1.65, 4.15, 13.505, 14.055, S + 0.55, c.uv(0, 0, 5.80, 0.6))
    k.west(S, S + 0.55, 13.505, 14.055, W, c.uv(0, 0, 0.55, 0.6))
    for i in range(4):
        a, b = N + (CZ0 + 0.45 - N) * i / 4, N + (CZ0 + 0.45 - N) * (i + 1) / 4
        k.east(a, b, 13.505, 14.055, E + 0.55, c.uv(0, 0, b - a, 0.6))
    k.north(E, E + 0.55, 13.505, 14.055, N, c.uv(0, 0, 0.55, 0.6))
    k.down(W, 4.15, S, S + 0.55, 13.505, pale, tint=0.7)
    k.down(E, E + 0.55, N, CZ0 + 0.45, 13.505, pale, tint=0.7)
    k.up(W, 4.15, S, S + 0.55, 14.055, pale)
    k.up(E, E + 0.55, N, CZ0 + 0.45, 14.055, pale)
    for i in range(2):
        a, b = W + (CX0 - W) * i / 2, W + (CX0 - W) * (i + 1) / 2
        k.south(a, b, 14.05, 14.90, S, ra.uv())
        k.north(a, b, 14.05, 14.90, S - 0.56, ra.uv(), tint=0.85)
    for i in range(5):
        a, b = N + (CZ0 - N) * i / 5, N + (CZ0 - N) * (i + 1) / 5
        k.east(a, b, 14.05, 14.90, E, ra.uv())
        k.west(a, b, 14.05, 14.90, E - 0.56, ra.uv(), tint=0.85)
    k.up(W, CX0, S - 0.56, S, 14.90, pale)
    k.up(E - 0.56, E, N, CZ0, 14.90, pale)
    k.west(S - 0.56, S, 14.05, 14.90, W, ra.uv(0, 0, 0.5, 0.85))
    k.north(E - 0.56, E, 14.05, 14.90, N, ra.uv(0, 0, 0.5, 0.85))
    # --- the round corner
    dr, us = p["drum"], p["us"]
    for i in range(7):
        two = [ARC[i], ARC[i + 1]]
        if i % 2:
            for (a, b), glass in (((5.40, 6.325), 0), ((6.325, 8.575), 1), ((8.575, 10.025), 0), ((10.025, 12.275), 1), ((12.275, 13.60), 0)):
                k.on("painted" if glass else "wall")
                M.ring(k, cx, cz, ((R, a), (R, b)), two, p["dw"].uv() if glass else dr.uv(0, a - 5.40, 0.92, b - 5.40))
        else:
            k.on("wall")
            for a, b in ((5.40, 8.575), (8.575, 12.275), (12.275, 13.60)):
                M.ring(k, cx, cz, ((R, a), (R, b)), two, dr.uv(0, a - 5.40, 0.92, b - 5.40))
    k.on("wall")
    M.ring(k, cx, cz, ((R, 5.38), (R + 0.12, 5.42), (R + 0.12, 5.64), (R, 5.70)), ARC, p["cornice"].uv(0, 0.28, 6.4, 0.60))
    bits = us.uv(0.02, 0.3, 0.18, 7.9)                       # the slivers of wall between the streets and the round
    k.shape4([(CX0, 5.40, S), (3.86, 5.40, S - 0.16), (3.86, 13.6, S - 0.16), (CX0, 13.6, S)], [(bits[0], bits[1]), (bits[2], bits[1]), (bits[2], bits[3]), (bits[0], bits[3])])
    k.shape4([(E - 0.16, 5.40, CZ0 + 0.16), (E, 5.40, CZ0), (E, 13.6, CZ0), (E - 0.16, 13.6, CZ0 + 0.16)], [(bits[0], bits[1]), (bits[2], bits[1]), (bits[2], bits[3]), (bits[0], bits[3])])
    full = [45 + 30 * i for i in range(13)]
    M.ring(k, cx, cz, ((R, 13.45), (2.95, 13.62), (2.95, 14.10)), full, c.uv(0, 0, 7.5, 0.6), turn=False)
    M.ring(k, cx, cz, ((2.95, 14.10), (2.72, 14.20), (2.72, 14.90), (2.50, 14.92)), full, ra.uv(0.56, 0.0, 1.60, 0.85), turn=True)
    k.on("painted")
    M.ring(k, cx, cz, ((2.52, 14.90), (2.05, 15.95), (0.95, 16.88), (0.06, 17.35)), full, p["copper"].uv())
    # --- the way in: two columns, the great stone, the step
    k.on("wall")
    for x, z in ((CX0 + 0.35, S - 0.35), (E - 0.35, CZ0 + 0.35)):
        M.ring(k, x, z, ((0.46, 0.08), (0.40, 0.40), (0.37, 3.05), (0.52, 3.45)), [45 * i for i in range(9)], p["shaft"].uv(), turn=True)
    k.east(S - 0.43, S, 0.08, 3.445, CX0, side, tint=0.85)
    k.south(E - 0.43, E, 0.08, 3.445, CZ0, side, tint=0.85)
    pt = p["portal"].uv()

    def corners(uv):
        return [(uv[0], uv[1]), (uv[2], uv[1]), (uv[2], uv[3]), (uv[0], uv[3])]
    a, b = (CX0, S), (E, CZ0)
    y0, y1 = 3.445, 5.395
    k.shape4([(a[0] + n, y0, a[1] + n), (b[0] + n, y0, b[1] + n), (b[0] + n, y1, b[1] + n), (a[0] + n, y1, a[1] + n)], corners(pt))
    k.shape4([(b[0] - n, y0, b[1] - n), (a[0] - n, y0, a[1] - n), (a[0] - n, y1, a[1] - n), (b[0] - n, y1, b[1] - n)], corners(pale), 0.95)
    k.shape4([(a[0] - n, y0, a[1] - n), (b[0] - n, y0, b[1] - n), (b[0] + n, y0, b[1] + n), (a[0] + n, y0, a[1] + n)], corners(pale), 0.7)
    k.shape4([(a[0] - n, y0, a[1] - n), (a[0] + n, y0, a[1] + n), (a[0] + n, y1, a[1] + n), (a[0] - n, y1, a[1] - n)], corners(pale), 0.85)
    k.shape4([(b[0] + n, y0, b[1] + n), (b[0] - n, y0, b[1] - n), (b[0] - n, y1, b[1] - n), (b[0] + n, y1, b[1] + n)], corners(pale), 0.85)

    def fan(rad, y, uv, up, tint, role):
        k.on(role)
        for i in range(7):
            q = []
            for t in (ARC[i + 1], ARC[i]):
                x, z = cx + rad * math.cos(math.radians(t)), cz + rad * math.sin(math.radians(t))
                m = (x + z - (CX0 + S)) / 2 + 0.12               # a little past the line, under the sill
                q.append(((x, y, z), (x - m, y, z - m)))
            pts = [q[0][0], q[1][0], q[1][1], q[0][1]]
            k.shape4(pts if up else [pts[1], pts[0], pts[3], pts[2]], corners(uv), tint)
    fan(R + 0.10, 5.395, pale, False, 0.75, "wall")
    fan(2.75, 0.08, step, True, 1.0, "painted")
    M.ring(k, cx, cz, ((2.75, -0.20), (2.75, 0.08)), ARC, p["step"].uv(0, 0, 2.0, 0.28))
    # --- the slab's edge, the blank side, the alley
    u = p["step"]
    k.on("painted").south(W, CX0, -0.45, 0.08, S, u.uv(0, 0, 2.0, 0.3))
    k.east(N, CZ0, -0.45, 0.08, E, u.uv(0, 0, 2.0, 0.3))
    k.party(14.15, 14.15, sides="W", thick=0.42, coping="cream")
    k.alley(14.05, (-1.80, 1.60, 2.38), low=[(3.20, 1.80, 1.40, 3.20, "rear")], floor2=5.4, thick=0.42,
            up=[(x, 1.30, y, y + 1.85, "rear") for y in (6.50, 10.20) for x in (-4.40, 0.0, 4.40)])
    k.on("painted").door_leaf(-1.08, N + 0.45, N + 1.70, 0.10, 2.36, p["leaf"].uv(), edge=wood)
    k.box(-2.85, -0.75, 0.0, 0.08, N - 0.96, N, step, "NUEW")
    k.up(-2.60, -1.0, N, N + 0.42, FL, step)
    # --- the roof, short of the round corner
    rf = p["roof"]
    for i in range(3):
        for j in range(5):
            xs = [W + 0.42 + (CX0 - W - 0.42) * q / 3 for q in (i, i + 1)]
            zs = [N + (S - 0.56 - N) * q / 5 for q in (j, j + 1)]
            uv = rf.uv()
            k.up(xs[0], xs[1], zs[0], zs[1], 14.05, (uv[2] if i % 2 else uv[0], uv[3] if j % 2 else uv[1], uv[0] if i % 2 else uv[2], uv[1] if j % 2 else uv[3]))
    for j in range(5):
        k.up(CX0, E - 0.56, N + (CZ0 - N) * j / 5, N + (CZ0 - N) * (j + 1) / 5, 14.05, rf.uv(0, 0, 3.3, 5.2) if j % 2 else flip(rf.uv(2.7, 0, 6, 5.2)))
    k.up(CX0, 6.1, CZ0, 13.6, 14.05, rf.uv(0, 0, 2.4, 2.4))
    # --- the hall
    x0, x1, top, z0, z1 = W + 0.43, E - 0.43, 5.36, N + 0.43, S - 0.43
    k.on("room")
    k.room_box = (x0, x1, 0.0, top, z0, z1)
    h, mb, tn = p["hall"], p["marble"].uv(), p["tin"].uv()
    for j in range(5):
        a_, b_ = z0 + (z1 - z0) * j / 5, z0 + (z1 - z0) * (j + 1) / 5
        k.east(a_, b_, FL, top, x0, h.uv())
    holes = lambda mids: [(c, BANK[0] - 0.2, 1.14, 4.23) for c in mids] if k.glass else []
    for i in range(2):                                       # the street walls: the same paint, daylight where the windows are
        a_, b_ = x0 + (CX0 - x0) * i / 2, x0 + (CX0 - x0) * (i + 1) / 2
        for q0, q1, c_, d_ in M.wall_pieces(a_, b_, FL, top, holes(XS)):
            k.north(q0, q1, c_, d_, z1, h.uv(b_ - q1, c_ - FL, b_ - q0, d_ - FL))
    for q0, q1, c_, d_ in M.wall_pieces(z0, CZ0, FL, top, holes(ZS)):
        for j in range(5):
            a_, b_ = max(q0, z0 + (CZ0 - z0) * j / 5), min(q1, z0 + (CZ0 - z0) * (j + 1) / 5)
            if b_ - a_ > 0.01:
                u = a_ - (z0 + (CZ0 - z0) * j / 5)
                k.west(a_, b_, c_, d_, x1, h.uv(u, c_ - FL, u + b_ - a_, d_ - FL))
    gl = p["glow"].uv()
    k.sill = 0.0                                             # a tall window's foot is the wall's own: no shelf behind it
    k.plaster = lambda: h.uv(0.9, 2.0, 1.2, 3.4)
    k.thin = True
    for x in XS:
        k.north(x - 1.10, x + 1.10, 1.05, 4.30, z1 - 0.015, gl)
    for z in ZS:
        k.west(z - 1.10, z + 1.10, 1.05, 4.30, x1 - 0.015, gl)
    k.thin = False
    for gx, gz, xa, xb, za, zb in ((3, 6, x0, CX0, z0, z1), (1, 5, CX0, x1, z0, CZ0)):
        for i in range(gx):
            for j in range(gz):
                q = (xa + (xb - xa) * i / gx, xa + (xb - xa) * (i + 1) / gx, za + (zb - za) * j / gz, za + (zb - za) * (j + 1) / gz)
                k.up(*q, FL, flip(mb) if (i + j) % 2 else mb)
                k.down(*q, top, p["lamps"].uv() if (i % 2, j % 2) == (1, 1) else tn)
    mid = (CX0 + (S - CZ0) / 2, S - (S - CZ0) / 2)
    for quad in ([(CX0, z1), (CX0 + S - z1, z1), mid, (CX0, CZ0)], [(CX0, CZ0), mid, (x1, CX0 + S - x1), (x1, CZ0)]):
        k.shape4([(x, FL, z) for x, z in quad], corners(mb))
        k.shape4([(x, top, z) for x, z in quad[::-1]], corners(tn))
    for a_, b_, c_, d_ in ((x0, -2.60, FL, top), (-1.0, 2.30, FL, top), (4.10, x1, FL, top), (-2.60, -1.0, 2.38, top), (2.30, 4.10, FL, 1.40), (2.30, 4.10, 3.20, top)):
        k.south(a_, b_, c_, d_, z0, h.uv(0.45, c_ - FL, min(5.88, 0.45 + b_ - a_), d_ - FL))
    k.south(2.30, 4.10, 1.40, 3.20, z0 - 0.02, p["rear"].uv())
    ct, gr = p["counter"], p["grille"]
    k.island(-6.0, 1.60, 1.24, -2.025, -0.975, ct.uv(), ct.uv(0, 0, 1.0, 1.16), ct.uv(0, 1.06, 2.1, 1.15))
    for i in range(3):
        a_, b_ = -5.90 + 7.4 * i / 3, -5.90 + 7.4 * (i + 1) / 3
        k.south(a_, b_, 1.24, 1.70, -0.96, gr.uv())
        k.north(a_, b_, 1.24, 1.70, -1.04, gr.uv())
    k.up(-5.90, 1.50, -1.04, -0.96, 1.70, gr.uv(0, 0.42, 2.4, 0.47))
    zv = N + 1.50
    k.box(-6.0, -2.80, 0.08, 2.98, z0, zv, h.uv(0.5, 0, 2.8, 1.25), "SEWU")
    k.box(-5.50, -3.30, 0.36, 2.56, zv, zv + 0.18, p["vault"].uv(), "SEWU", uvs={q: p["vault"].uv(0, 0, 0.2, 2.2) for q in "EWU"})
    br = p["bronze"].uv()
    k.box(2.475, 3.625, 0.105, 2.955, S - 0.545, S - 0.455, br, "NEWU", uvs={q: wood for q in "EWU"})
    k.box(E - 0.545, E - 0.455, 0.105, 2.955, 9.975, 11.125, br, "WNSU", uvs={q: wood for q in "NSU"})
    return k


if __name__ == "__main__":
    for kk in (False, True):
        look = Look(kk)
        n = M.build_set(BASE, (30,), painter(kk), shape, look.wall, ("pil", "drum") if kk else ("gs", "ge", "us", "ue"), 14.05, 14.90,
                        "Main Street kit, painted: the old bank of 1905%s. `wall`, its cut stone, takes the game's tint; outside 2 surfaces, its hall 1 "
                        "in a part of its own (`inside`), one image painted by its script." % (", its side street on its left, with a painting of its own" if kk else ""),
                        tail="_k" if kk else "", mirror=kk,
                        far={"jut": 0.5, "lip": 0.3, "faces": 2, "size": (512, 256), "dome": (4.95, -2.55, look.copper, ((2.8, 14.0), (2.5, 14.95), (1.85, 16.1), (0.06, 17.35)))})
        M.pictures(n, 30, 16.0, 15.0, ("front", "back", "in", -5.0 if kk else 5.0), side=-1 if kk else 1)
