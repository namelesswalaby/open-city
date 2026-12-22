"""The painted brick Victorian: today's `kit_victorian_brick` (12.0 x 17.6 m, eaves 8.10 m, belvedere 12.60 m) drawn the
painted way, in three paintings, each with somebody else living in it.

    kit_victorian_brick_painted      a dentist: a signboard with a tooth, frosted panes, slatted blinds, a brass plate
    kit_victorian_brick_painted_b    students: bedsheets nailed up for curtains, bikes, a sofa on the porch roof
    kit_victorian_brick_painted_c    a widow: geraniums, ivy, a cat, two rocking chairs and his hat still on the hook

Same outside, porch, doors, floor and rooms, and the same solid shape as today's model, which is not changed; what
stands on the porch roof is solid too. Shapes carry the outline and what sticks out or is touched: stone hoods, cornice,
belvedere, chimneys, porch, steps. Brick, sashes, sills, quoins, brackets and slates are painted into one 1024 x 640
image a painting. Each keeps its own wall colour, near and far, and takes no tint from a block. The rooms are a part of
their own (`inside`), and each has a far copy, <name>_far. Both have one surface outside.

Run with:  python3 art/build.py kit_victorian_brick_painted
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import numpy as np
import oc_main_homes as mh
import oc_painter as op
from oc_painter import BRASS, BRASS_LIT, NIGHT, SOOT, STAIN, Sheet, Skin, flip, mix, pane, ramp

NAME = "kit_victorian_brick_painted"
STYLES = {
    "": dict(who="dentist", seed=1871, wall="#b0604a", trim="#eee3c8", accent="#2f5a4c", sash="#2c4a40", door="#2d5245", roof="#5c6066", stone="#cbc0a8",
             paper="#cfd8bd", paper2="#a9bb98", floor="#7c5a3c"),
    "_b": dict(who="students", seed=1874, wall="#cfa468", trim="#d5cfba", accent="#3d7f86", sash="#4a5a5c", door="#b84a2c", roof="#6a5648", stone="#b7ab95",
               paper="#e0cf9c", paper2="#d3bd84", floor="#91704c"),
    "_c": dict(who="widow", seed=1869, wall="#8f5650", trim="#ece4d8", accent="#74506e", sash="#5a3a4e", door="#6e4468", roof="#58665a", stone="#d2c9b8",
               paper="#ecd9cc", paper2="#c98a86", floor="#6d4a34"),
}

# the house, as in kit_victorian_brick.py
BW, BE, BN, BS = -5.30, 5.30, -6.70, 6.70
T, FLOOR, CEIL, EAVE = 0.30, 0.80, 4.12, 8.10
OUT, FOOT, TOP = 0.62, 7.58, 8.24                                   # the cornice: how far out, its foot, the roof's edge
RIDGE = 10.35
PS, CAN, CZ = 7.90, 4.15, 8.16                                      # the porch's edge, its canopy's underside and front
FRONT = (-3.65, -2.45, 2.45, 3.65)
SIDES = (-4.40, -1.50, 1.50, 4.40)


# ------------------------------------------------------------------ painting
def tooth(r, x, y, s, k=lambda c: c, colour="#fbf6e6"):
    """A molar, s high."""
    m = np.maximum.reduce([r.oval(x - 0.20 * s, y + 0.68 * s, 0.24 * s, 0.30 * s), r.oval(x + 0.20 * s, y + 0.68 * s, 0.24 * s, 0.30 * s), r.box(x - 0.36 * s, y + 0.42 * s, x + 0.36 * s, y + 0.70 * s),
                           r.poly([(x - 0.40 * s, y + 0.62 * s), (x - 0.02 * s, y + 0.50 * s), (x - 0.18 * s, y), (x - 0.30 * s, y + 0.05 * s)]),
                           r.poly([(x + 0.40 * s, y + 0.62 * s), (x + 0.02 * s, y + 0.50 * s), (x + 0.18 * s, y), (x + 0.30 * s, y + 0.05 * s)])])
    r.fill(k(colour), m)
    r.shade(m * ramp(r.X, x + 0.05 * s, x + 0.42 * s), "#8a9aa0", 0.5)
    r.light(r.oval(x - 0.20 * s, y + 0.76 * s, 0.09 * s, 0.10 * s, 0.4), "#ffffff", 0.8)


def frost(r, a, b0, b, b1):
    """The lower sash of a surgery: ground glass with a gilt tooth on it."""
    mid = (b0 + b1) / 2
    r.fill("#c4d0cc", r.box(a, b0, b, mid), 0.93)
    r.shade(r.box(a, b0, b, mid) * r.noise(0.3, 0.6), "#7d8f90", 0.35)
    tooth(r, (a + b) / 2, b0 + 0.28, 0.46, colour="#c79a3a")


def dressed(st, n):
    """What hangs and stands behind the glass of window n in this house."""
    who = st["who"]

    def dress(r, i, a, b0, b, b1):
        x, w = (a + b) / 2, b - a
        glow = {"dentist": (0, 0, 0.5, 0.6, 0.6, 0, 0, 0.2), "students": (0, 0, 0.3, 0.6, 0, 0.5, 0, 0.9), "widow": (0, 0, 0.2, 0.5, 0.9, 0, 0, 0)}[who][n]
        pane(r, a, b0, b, b1, seed_x=n * 2.3, warm=glow)
        if who == "dentist":
            if n in (0, 1):
                mh.venetian(r, a, b0, b, b1, tilt=0.6 - 0.3 * n)
                frost(r, a, b0, b, b1)
            elif n == 2:
                mh.venetian(r, a, b0, b, b1, down=0.42, tilt=0.8)
                mh.lamp(r, a + w * 0.3, b0, 0.55)
                mh.pot(r, a + w * 0.74, b0, 0.17, clay="#4f7f86", seed=n)
            elif n == 3:
                mh.venetian(r, a, b0, b, b1, tilt=0.35, crooked=True)
            elif n == 6:
                mh.venetian(r, a, b0, b, b1, down=0.6, tilt=0.9)
                op.cooler(r, a + 0.10, b0 - 0.03, 0.56, 0.34)
            else:
                mh.drapes(r, a, b0, b, b1, "#8c3f34", back=(0.18, 0.30, 0.24, 0.24)[n - 4])
                if n == 4:
                    mh.lamp(r, x, b0, 0.6)
                if n == 7:                                                      # upstairs, brushes in a glass
                    r.fill("#a9ccd0", r.box(x - 0.08, b0, x + 0.08, b0 + 0.20))
                    for q, c in ((-0.03, "#d9482f"), (0.02, "#3f86a0"), (0.05, "#e8b83a")):
                        r.fill(c, r.line(x + q, b0 + 0.05, x + q * 2.4, b0 + 0.38, 0.028))
                        r.fill("#ffffff", r.line(x + q * 2.2, b0 + 0.33, x + q * 2.7, b0 + 0.41, 0.045))
        elif who == "students":
            if n in (0, 1, 2, 4):
                mh.sheet_curtain(r, a, b0, b, b1, {0: 0, 1: 1, 2: 2, 4: 3}[n])
            if n == 2:                                                          # a row of bottles, kept for some reason
                for j in range(6):
                    q, c = a + 0.09 + j * 0.13, ("#5f8a4a", "#8a5a2c", "#3f6a50")[j % 3]
                    r.fill(c, r.box(q - 0.035, b0, q + 0.035, b0 + 0.19) + r.box(q - 0.014, b0 + 0.19, q + 0.014, b0 + 0.29))
                    r.light(r.box(q - 0.022, b0 + 0.03, q - 0.010, b0 + 0.18), "#ffffff", 0.5)
            if n == 3:                                                          # a guitar in the window, and the lights
                r.fill("#c07a34", r.oval(x, b0 + 0.30, 0.20, 0.21))
                r.fill("#c07a34", r.oval(x, b0 + 0.60, 0.15, 0.16))
                r.fill("#2a1a12", r.oval(x, b0 + 0.50, 0.055, 0.055))
                r.fill("#3a2418", r.box(x - 0.022, b0 + 0.55, x + 0.022, b0 + 1.35))
                r.fill("#3a2418", r.box(x - 0.045, b0 + 1.33, x + 0.045, b0 + 1.48))
                mh.bulbs(r, a, b, b1 - 0.22, sag=0.16, n=7)
            if n == 5:                                                          # cans, stacked with care
                for j in range(5):
                    for q in range(5 - j):
                        c = ("#c8402f", "#d8d4c8", "#3f7f9a")[(j + q) % 3]
                        r.fill(c, r.box(x - 0.31 + j * 0.062 + q * 0.125, b0 + j * 0.15, x - 0.20 + j * 0.062 + q * 0.125, b0 + j * 0.15 + 0.14))
                r.fill("#e9e4d6", r.box(a, b1 - 0.5, b, b1), 0.95)
                r.shade(r.box(a, b1 - 0.5, b, b1) * (0.5 + 0.5 * np.sin(r.X * 30)), SOOT, 0.35)
            if n == 6:
                mh.sheet_curtain(r, a, b0 + 0.35, b, b1, 0)
                r.fill("#d6d2c4", r.box(a + 0.08, b0, b - 0.08, b0 + 0.62))       # a box fan
                r.fill("#23282c", r.oval(x, b0 + 0.31, 0.26, 0.26))
                for q in range(4):
                    t = q * math.pi / 2 + 0.5
                    r.fill("#8fa0a4", r.line(x, b0 + 0.31, x + math.cos(t) * 0.21, b0 + 0.31 + math.sin(t) * 0.21, 0.09))
                r.fill("#d6d2c4", r.oval(x, b0 + 0.31, 0.05, 0.05))
            if n == 7:                                                          # a poster facing out
                r.fill("#d8482f", r.box(a, b1 - 0.35, b, b1), 0.55)
                r.fill("#efe2bd", r.box(a + 0.10, b0 + 0.40, b - 0.10, b0 + 1.30))
                r.fill("#c8402f", r.oval(x, b0 + 0.92, 0.22, 0.24))
                r.fill("#1f2a30", r.poly([(a + 0.10, b0 + 0.40), (b - 0.10, b0 + 0.40), (b - 0.10, b0 + 0.72), (x, b0 + 0.95), (a + 0.10, b0 + 0.62)]))
        else:
            if n == 7:                                                          # his room, kept shut
                mh.drapes(r, a, b0, b, b1, "#7a5a68", back=0.49, tie=False)
                return
            mh.drapes(r, a, b0, b, b1, "#f4ecdc", back=(0.20, 0.26, 0.14, 0.22, 0.24, 0.32, 0.18)[n], sheer=True)
            if n == 0 or n == 6:
                for j in range(3):
                    mh.pot(r, a + w * (0.18 + 0.32 * j), b0, 0.18, bloom=("#d8343a", "#e87a8a", "#d8343a")[j], seed=j + n)
            elif n == 1:
                mh.pot(r, a + 0.15, b0, 0.17, bloom="#e8d05a", seed=4)
                mh.cat(r, x + 0.12, b0, 0.44)
            elif n == 2:                                                        # African violets on a glass shelf
                for y in (b0, b0 + 0.62):
                    r.fill("#cfe0dc", r.box(a, y - 0.02, b, y + 0.015))
                    for j in range(3):
                        mh.pot(r, a + w * (0.18 + 0.32 * j), y, 0.15, clay="#e4dccc", leaf="#4c7a4a", bloom=("#7a52b0", "#c06ab0", "#5a62c0")[j], seed=j + int(y * 9))
            elif n == 3:
                r.fill("#c8b48a", r.line(x, b1, x, b0 + 1.55, 0.015))
                mh.bush(r, x, b0 + 1.35, 0.30, 0.26, "#6f9a48", seed=8)
                mh.lamp(r, x, b0, 0.55)
            elif n == 4:                                                        # the lamp that is never put out
                mh.lamp(r, x, b0, 0.62, shade="#ffe6a0")
                r.fill("#f8f0dc", r.box(x + 0.16, b0, x + 0.32, b0 + 0.22))
                r.fill("#6a5a52", r.oval(x + 0.24, b0 + 0.12, 0.045, 0.06))
    return dress


def tall(r, st, n):
    """One tall window, 1.10 x 2.55: the brick mould, the sashes, the stone sill (0.15) at the bottom."""
    r.fill(st["trim"])
    mh.sashes(r, st, 0.08, 0.15, r.mw - 0.08, r.mh, 1, dressed(st, n), bars=2)
    r.shade(r.box(0, 0.15, 0.025, r.mh), SOOT, 0.55)
    r.shade(r.box(r.mw - 0.025, 0.15, r.mw, r.mh), SOOT, 0.55)
    r.fill(mix(st["stone"], "#ffffff", 0.18), r.box(0, 0, r.mw, 0.15))
    r.light(r.box(0, 0.115, r.mw, 0.15), "#fffdf0", 0.5)
    r.shade(r.box(0, 0, r.mw, 0.045), SOOT, 0.6)
    r.shade(ramp(r.noise(0.15, 0.3, 2), 0.55, 0.8) * r.box(0, 0, r.mw, 0.12), STAIN, 0.3)


def hood(r, st):
    """A cut-stone hood, 1.24 x 0.34, seen square on: an arch with its keystone. The model cuts its shoulders off."""
    c = st["stone"]
    r.fill(mix(c, "#ffffff", 0.12))
    r.mottle(0.3, 0.2, 0.06)
    for x in (0.16, 0.40, 0.84, 1.08):
        r.shade(r.line(x, 0, x + (0.62 - x) * 0.25, 0.34, 0.014), SOOT, 0.5)
    r.shade(r.box(0, 0, r.mw, 0.05), SOOT, 0.45)
    r.shade(r.box(0, 0.19, r.mw, 0.21), SOOT, 0.35)
    key = r.poly([(0.52, 0), (0.72, 0), (0.77, 0.34), (0.47, 0.34)])
    r.fill(mix(c, "#ffffff", 0.35), key)
    r.shade(r.line(0.72, 0, 0.77, 0.34, 0.03), SOOT, 0.55)
    r.shade(r.line(0.52, 0, 0.47, 0.34, 0.016), SOOT, 0.4)
    r.light(r.box(0, 0.30, r.mw, 0.34), "#fffdf0", 0.4)


def lintel(r, st):
    """The flat arch over an upper window, 1.24 x 0.25: wedges leaning out from a keystone. Pale, because it lives in the
    cornice's shade."""
    c = mix(mix(st["stone"], "#ffe9c4", 0.45), "#ffffff", 0.45)
    r.fill(c)
    r.mottle(0.3, 0.2, 0.05)
    for x in (-0.46, -0.31, -0.17, 0.17, 0.31, 0.46):
        r.shade(r.line(0.62 + x * 0.90, 0, 0.62 + x * 1.06, 0.25, 0.014), "#6b5238", 0.6)
    r.fill(mix(c, "#ffffff", 0.5), r.poly([(0.55, 0), (0.69, 0), (0.72, 0.25), (0.52, 0.25)]))
    r.shade(r.line(0.69, 0, 0.72, 0.25, 0.018) + r.line(0.55, 0, 0.52, 0.25, 0.012), "#6b5238", 0.6)
    r.shade(r.box(0, 0, r.mw, 0.025), "#6b5238", 0.5)


def cornice(r, st):
    """The cove under the eaves, 3.6 x 0.74 up its slope: a frieze board with panels, then brackets in pairs."""
    trim, accent = st["trim"], st["accent"]
    r.fill(trim)
    for i in range(3):
        c = 0.6 + i * 1.2
        r.fill(mix(accent, trim, 0.12), r.box(c + 0.26, 0.10, c + 0.94, 0.26) + r.box(c + 0.26 - 3.6, 0.10, c + 0.94 - 3.6, 0.26))
        r.shade(r.box(c + 0.26, 0.235, c + 0.94, 0.26) + r.box(c + 0.26 - 3.6, 0.235, c + 0.94 - 3.6, 0.26), NIGHT, 0.4)
    r.shade(ramp(r.Y, 0.30, 0.74), NIGHT, 0.58)
    r.fill(mix(trim, "#ffffff", 0.2), r.box(0, 0.29, 3.6, 0.33))
    r.shade(r.box(0, 0.33, 3.6, 0.37), NIGHT, 0.5)
    for i in range(3):
        for q in (-0.14, 0.14):
            c = 0.6 + i * 1.2 + q
            r.shade(r.box(c + 0.05, 0.05, c + 0.12, 0.72), NIGHT, 0.5)
            r.fill(trim, r.poly([(c - 0.055, 0.06), (c + 0.055, 0.06), (c + 0.065, 0.74), (c - 0.065, 0.74)]))
            r.fill(accent, r.oval(c, 0.13, 0.034, 0.045))
            r.fill(accent, r.box(c - 0.022, 0.24, c + 0.022, 0.62), 0.85)
            r.shade(r.box(c + 0.035, 0.06, c + 0.06, 0.74), STAIN, 0.6)
            r.light(r.box(c - 0.06, 0.06, c - 0.042, 0.74), "#fffdf0", 0.6)
    r.shade(r.box(0, 0, 3.6, 0.03), NIGHT, 0.45)


def crown_edge(r, st):
    """The gutter board at the eaves, 3.6 x 0.30."""
    r.fill(st["trim"])
    r.light(r.box(0, 0.24, r.mw, 0.30), "#fffdf0", 0.6)
    r.fill(st["accent"], r.box(0, 0.10, r.mw, 0.15))
    r.shade(r.box(0, 0, r.mw, 0.05), SOOT, 0.55)
    r.shade(ramp(r.noise(0.1, 0.5, 2), 0.62, 0.85), STAIN, 0.3)


def quoins(r, st):
    """Corner stones, 0.36 x 3.25: ten to a corner, long and short by their joints."""
    r.fill(mix(st["stone"], "#ffffff", 0.08))
    for i in range(10):
        y = i * 0.325
        r.fill(mix(st["stone"], ("#ffffff", "#8a7a60")[i % 2], 0.16), r.box(0, y, r.mw, y + 0.31))
        r.raised(0, y + 0.008, r.mw, y + 0.312, 0.025, dark="#6a5c48")
        r.shade(r.box(0, y - 0.012, r.mw, y + 0.012), SOOT, 0.8)
    r.mottle(0.2, 0.4, 0.07)


def footing(r, st, what):
    """What the house stands on, as high as the floor (0.86 with its ledge): limestone blocks, and what is up against them."""
    op.stone(r, st["stone"], h=0.25, w=0.56, vary=0.05, chance=0.6)
    r.shade(1 - ramp(r.Y, 0.0, 0.45), "#5a5638", 0.5)
    r.fill(mix(st["stone"], "#ffffff", 0.22), r.box(0, 0.74, r.mw, r.mh))
    r.shade(r.box(0, 0.68, r.mw, 0.74), NIGHT, 0.45)
    if what == "vent":
        r.fill("#24272a", r.box(1.25, 0.28, 2.05, 0.60))
        for i in range(7):
            r.fill("#7a7468", r.box(1.31 + i * 0.105, 0.28, 1.335 + i * 0.105, 0.60))
        r.raised(1.22, 0.25, 2.08, 0.63, 0.03, sunk=True)
        return
    left = what == "left"
    if st["who"] == "dentist":                                                  # clipped box, and the coal hatch
        for i in range(5):
            x = 0.36 + i * 0.68
            mh.bush(r, x, 0.24, 0.31, 0.27, "#4f7a44", seed=i)
        if left:
            r.fill("#8a4a26", r.box(1.40, 0.52, 1.64, 0.70))
        else:                                                                   # a dog's lead tied to the boot scraper: somebody's inside
            mh.cat(r, 2.40, 0.0, 0.30, fur="#6a5a4a")
    elif st["who"] == "students":
        if left:
            mh.bike(r, 0.45, 0.02, 0.60, "#c8402f", 1)
            mh.bike(r, 1.95, 0.02, 0.60, "#3f8a9a", 1)
        else:
            mh.bike(r, 1.55, 0.02, 0.60, "#e0a030", -1)
            r.fill("#c8402f", r.poly([(1.98, 0.02), (2.42, 0.02), (2.50, 0.44), (1.90, 0.44)]))    # a party cup the size of a bin, a bin
            r.fill("#efe9da", r.box(1.88, 0.41, 2.52, 0.47))
            for j, c in enumerate(("#d8c8a0", "#cbb88a", "#d8c8a0")):               # pizza boxes
                r.fill(c, r.box(2.66, 0.02 + j * 0.07, 3.16, 0.08 + j * 0.07))
                r.shade(r.box(2.66, 0.02 + j * 0.07, 3.16, 0.035 + j * 0.07), SOOT, 0.6)
    else:
        for i in range(6):                                                      # a border that has been kept up
            x = 0.30 + i * 0.56 + (0.1 if left else 0)
            mh.bush(r, x, 0.20 + 0.05 * (i % 2), 0.27, 0.24 + 0.05 * (i % 2), ("#5d8a45", "#6f9a54")[i % 2], bloom=("#d8343a", "#f0e4ee", "#c05ab0", "#e8b83a")[(i + (1 if left else 0)) % 4], seed=i + (9 if left else 0))
        r.fill("#c9b48a", r.box(0, 0, r.mw, 0.05))


def porch_wall(r, st, left):
    """The brick beside the door, 0.96 x 2.6, with what stands against it. Its brick is the wall's own."""
    op.brick(r, "wall")
    r.wash(st["wall"])
    k = lambda c: c
    if st["who"] == "dentist":
        if left:                                                                # an umbrella stand
            r.shade(r.box(0.30, 0, 0.72, 0.6), NIGHT, 0.3)
            for q, c in ((0.42, "#1f2024"), (0.52, "#4a1f1a"), (0.60, "#1f3a34")):
                r.fill(k(c), r.poly([(q - 0.035, 0.10), (q + 0.035, 0.10), (q + 0.02, 0.92), (q - 0.02, 0.92)]))
                r.fill(k("#5a3a20"), r.line(q, 0.92, q + 0.02, 1.02, 0.03))
            r.fill(k("#4a3a22"), r.box(0.34, 0, 0.68, 0.48))
            r.fill(k("#8a6a2c"), r.box(0.34, 0.40, 0.68, 0.45))
        else:                                                                   # the bell pull, polished
            r.fill(k("#5a3a18"), r.oval(0.20, 0.62, 0.07, 0.07))
            r.fill(k("#a07830"), r.oval(0.20, 0.62, 0.04, 0.04))
    elif st["who"] == "students":
        if left:                                                                # a dartboard, and where they missed
            r.fill(k("#1f1c1a"), r.oval(0.48, 1.58, 0.25, 0.25))
            for R, c in ((0.20, "#c9b88a"), (0.13, "#2f5a3c"), (0.09, "#c9b88a"), (0.05, "#a8302a")):
                r.fill(k(c), r.oval(0.48, 1.58, R, R))
            for j in range(9):
                r.fill(k("#5a4326"), r.oval(0.48 + 0.40 * math.sin(j * 2.4), 1.58 + 0.36 * math.cos(j * 1.7), 0.012, 0.012))
            for j, c in enumerate(("#3f6a80", "#a8302a", "#3a3a3c")):             # somebody's shoes, not in a row
                r.fill(k(c), r.line(0.16 + j * 0.27, 0.05, 0.32 + j * 0.27, 0.04 + 0.03 * (j % 2), 0.08))
        else:                                                                   # a skateboard on end, a mop
            r.fill(k("#7a5530"), r.line(0.30, 0.10, 0.36, 0.88, 0.19))
            r.fill(k("#1f1c1a"), r.box(0.22, 0.18, 0.42, 0.23) + r.box(0.26, 0.74, 0.44, 0.79))
            r.fill(k("#6a4a2a"), r.line(0.74, 0.25, 0.70, 1.55, 0.03))
            r.fill(k("#a8a08c"), r.poly([(0.62, 0.0), (0.88, 0.0), (0.77, 0.30), (0.71, 0.30)]))
    else:
        mh.chair(r, 0.48, 0.0, 0.66, 1.08, wood="#6a452c", cloth="#4a6a72" if left else "#8a3a34", k=k)
        if not left:                                                            # his coat and hat, where he left them
            r.fill(k("#4a3a2a"), r.box(0.22, 1.86, 0.76, 1.92))
            r.fill(k("#2f3840"), r.poly([(0.42, 1.88), (0.60, 1.88), (0.70, 1.14), (0.34, 1.14)]))
            r.shade(r.line(0.52, 1.16, 0.51, 1.80, 0.014), NIGHT, 0.6)
            r.fill(k("#5a4030"), r.oval(0.28, 1.93, 0.15, 0.035))
            r.fill(k("#5a4030"), r.oval(0.28, 1.97, 0.085, 0.075))


def notice(r, st):
    """The card or plate by the door, 0.56 x 0.42."""
    if st["who"] == "dentist":
        mh.card(r, 0, 0, r.mw, r.mh, "DENTIST/RING TWICE", paper=BRASS, ink="#3a260c", lines=0.5)
        r.raised(0, 0, r.mw, r.mh, 0.02, lit=BRASS_LIT, dark="#6b4a1c")
    elif st["who"] == "students":
        mh.card(r, 0, 0, r.mw, r.mh, "RENT IS/DUE KEV", paper="#f0e4c0", ink="#b03024", lines=0.55, wobble=0.05)
    else:
        mh.card(r, 0, 0, r.mw, r.mh, "BELL/IS LOUD", paper="#f2ead8", ink="#5a3a4e", lines=0.5)


def canopy(r, st):
    """The front of the porch roof, 4.0 x 0.36."""
    r.fill(st["trim"])
    r.light(r.box(0, 0.31, r.mw, 0.36), "#fffdf0", 0.6)
    r.fill(st["accent"], r.box(0, 0.235, r.mw, 0.275))
    r.shade(r.box(0, 0.275, r.mw, 0.30), STAIN, 0.5)
    r.shade(r.box(0, 0, r.mw, 0.03), NIGHT, 0.5)
    if st["who"] == "students":
        r.mottle(0.3, 0.2, 0.12)
        r.fill("#8c8272", ramp(r.noise(0.14, 0.1, 2), 0.62, 0.74), 0.6)
        mh.bulbs(r, 0.05, 2.0, 0.23, sag=0.09, n=11)
        mh.bulbs(r, 2.0, 3.95, 0.23, sag=0.09, n=11)
    elif st["who"] == "dentist":                                                # dentils, what else
        for a in np.arange(0.06, 3.96, 0.16):
            r.fill(mix(st["trim"], "#ffffff", 0.35), r.box(a, 0.07, a + 0.09, 0.21))
            r.shade(r.box(a + 0.09, 0.07, a + 0.13, 0.21), NIGHT, 0.6)
    else:
        for i in range(10):
            r.fill(st["accent"], r.oval(0.2 + i * 0.4, 0.13, 0.10, 0.055))
            r.fill(st["trim"], r.oval(0.2 + i * 0.4, 0.13, 0.05, 0.026))
            r.fill(mix(st["accent"], "#ffffff", 0.3), r.oval(0.4 + i * 0.4, 0.13, 0.03, 0.03))


def topper(r, st):
    """What stands on the porch roof."""
    if st["who"] == "dentist":                                                  # 2.6 x 0.56
        r.fill(st["accent"])
        r.mottle(0.6, 0.2, 0.08)
        r.fill("#dfb565", np.maximum(r.box(0.035, 0.035, r.mw - 0.035, r.mh - 0.035) - r.box(0.06, 0.06, r.mw - 0.06, r.mh - 0.06), 0))
        r.letters("DENTIST", r.mw / 2, 0.15, 0.27, "#f7ecc8", thick=0.24, thin=0.12, gap=0.26, shade="#163028", shade_off=(0.08, -0.08))
        for x in (0.29, r.mw - 0.29):
            tooth(r, x, 0.10, 0.36)
    elif st["who"] == "students":                                               # 1.9 x 0.86: a sofa, seen from the road
        r.fill("#7f8f56")
        r.mottle(0.25, 0.25, 0.16)
        for y in (0.0, 0.42):
            r.shade(r.box(0, y, r.mw, y + 0.05), NIGHT, 0.5)
        r.shade(r.box(0.94, 0.42, 0.965, r.mh), NIGHT, 0.6)
        r.light(r.box(0, r.mh - 0.05, r.mw, r.mh), "#ffe8c0", 0.35)
        r.mottle(0.3, 0.3, 0.15)
        r.fill("#d8d0b8", r.poly([(1.20, 0.50), (1.52, 0.44), (1.58, 0.66), (1.28, 0.74)]))   # a pillow off somebody's bed
        r.shade(r.line(1.22, 0.49, 1.52, 0.44, 0.03), SOOT, 0.6)
    else:                                                                       # 3.6 x 0.5: a box of flowers its whole length
        r.fill("#33502c")
        for i in range(11):
            mh.bush(r, 0.16 + i * 0.33, 0.34, 0.19, 0.17, ("#5d8a45", "#76a352")[i % 2], bloom=("#d8343a", "#f2e6ee", "#e87a9a")[i % 3], seed=i + 30)
        r.fill(st["trim"], r.box(0, 0, r.mw, 0.17))
        r.raised(0, 0, r.mw, 0.17, 0.025)
        for i in range(9):
            mh.bush(r, 0.2 + i * 0.41, 0.17, 0.10, 0.05 + 0.03 * (i % 3), "#6f9a48", n=26, seed=i + 60)


def way_in(r, st):
    """Round the glass over the door, 1.72 x 0.88: a stone lintel, the light, the board under it."""
    r.fill(st["trim"])
    r.fill(mix(st["stone"], "#ffffff", 0.25), r.box(0, 0.78, r.mw, 0.88))
    r.shade(r.box(0, 0.755, r.mw, 0.78), NIGHT, 0.5)
    r.fill(st["sash"], r.box(0.18, 0.18, 1.54, 0.76))
    if st["who"] == "widow":                                                    # coloured glass, a rose in the middle
        for i in range(6):
            r.fill(("#c98d35", "#7c9a58", "#b05a5a", "#d9c27a", "#6a86a0", "#c98d35")[i], r.box(0.21 + i * 0.218, 0.21, 0.40 + i * 0.218, 0.73))
        r.fill("#ecd9a0", r.oval(0.86, 0.47, 0.25, 0.22))
        r.fill("#b8344a", r.oval(0.86, 0.48, 0.13, 0.12))
        r.fill("#e0708a", r.oval(0.85, 0.50, 0.06, 0.05))
    else:
        pane(r, 0.21, 0.21, 1.51, 0.73, warm=0.7)
        if st["who"] == "dentist":
            r.letters("PAINLESS", 0.86, 0.38, 0.17, "#e8c25e", thick=0.22, thin=0.13, gap=0.24)
        else:                                                                   # one pane is a pizza lid
            r.fill("#cbb88a", r.box(1.06, 0.21, 1.51, 0.73))
            r.fill("#b8402f", r.oval(1.28, 0.47, 0.13, 0.13))
            r.fill(st["sash"], r.box(1.04, 0.21, 1.07, 0.73))
    r.raised(0.18, 0.18, 1.54, 0.76, 0.02, sunk=True)
    r.shade(r.box(0, 0, r.mw, 0.03), NIGHT, 0.6)


def post(r, st):
    """A chamfered porch post, any side."""
    r.fill(st["trim"])
    x = (r.X / r.mw - 0.5) * 2
    r.shade(r.box(0, 0.44, r.mw, r.mh - 0.42) * (np.abs(x) > 0.55), SOOT, 0.32)
    r.raised(0, 0, r.mw, 0.42, 0.02)
    if st["who"] == "widow":
        for i in range(24):                                                     # a rose up it
            y = 0.10 + i * 0.105
            q = r.mw * (0.5 + 0.34 * math.sin(i * 0.9))
            r.fill(("#4c7a3c", "#6f9a48")[i % 2], r.oval(q, y, 0.055, 0.045))
            if i % 3 == 0:
                r.fill("#e0607a", r.oval(q + 0.01, y + 0.02, 0.03, 0.03))
    else:
        r.fill(st["accent"], r.box(r.mw * 0.36, 0.62, r.mw * 0.64, r.mh - 0.60))
    for y in (0.42, r.mh - 0.42, r.mh - 0.14):
        r.fill(st["accent"], r.box(0, y, r.mw, y + 0.05))
        r.shade(r.box(0, y - 0.03, r.mw, y), NIGHT, 0.5)
    r.shade(r.box(0, 0, r.mw, 0.10), SOOT, 0.5)


def lookout(r, st):
    """One side of the belvedere, 3.10 x 1.50."""
    r.fill(st["trim"])
    r.mottle(0.5, 0.4, 0.05)
    for n, x in enumerate((0.44, 1.74)):
        x1 = x + 0.92
        r.fill(st["accent"], r.box(x - 0.08, 0.22, x1 + 0.08, 1.30))
        r.fill(st["sash"], r.box(x, 0.28, x1, 1.24))
        for i in range(2):
            a = x + 0.05 + i * 0.44
            pane(r, a, 0.33, a + 0.38, 1.19, seed_x=n + i, warm=0.8 if st["who"] == "widow" else 0.0)
        if st["who"] == "students" and n:                                       # somebody lives up there too
            mh.sheet_curtain(r, x + 0.05, 0.33, x1 - 0.05, 1.19, 1)
        r.shade(r.box(x, 1.02, x1, 1.24) * ramp(r.Y, 0.98, 1.24), NIGHT, 0.6)
    for x in (0, 1.47, 2.98):
        r.raised(x, 0.10, x + 0.12 + 0.04 * (x == 1.47), 1.42, 0.02)
    r.shade(r.box(0, 1.38, r.mw, 1.50), NIGHT, 0.45)
    r.shade(r.box(0, 0, r.mw, 0.10), SOOT, 0.6)


def planks(r, colour, wide, worn=0.4):
    r.blocks(colour, 1.7, wide, 0.012, mix(colour, "#000000", 0.6), vary=0.05, offset=0.41)
    r.mottle(0.9, 0.5, 0.08)
    r.fill(mix(colour, "#cbb892", 0.6), ramp(r.noise(0.7, 0.16, 2), 0.64 - 0.05 * worn, 0.86 - 0.05 * worn), 0.4)


def room(r, st, which):
    """A stretch of wall indoors, 3.2 x 3.29."""
    who, a, b = st["who"], st["paper"], st["paper2"]
    wood = mix(st["floor"], "#3a2010", 0.25)
    r.fill(a)
    if which == "kitchen":
        tile = r.box(0, 0, r.mw, 1.45)
        r.fill("#e6e6da", tile)
        r.shade(tile * (((r.X / 0.16) % 1 < 0.08) | ((r.Y / 0.16) % 1 < 0.08)), "#8a8a78", 0.6)
        r.fill(st["accent"], r.box(0, 1.41, r.mw, 1.49))
        r.fill(wood, r.box(0.30, 0, 2.90, 0.90))                                  # cupboards and a sink
        for i in range(4):
            r.raised(0.34 + i * 0.64, 0.10, 0.92 + i * 0.64, 0.80, 0.03, lit="#c89a6a", dark="#2c1a10", sunk=True)
        r.fill("#d8d2c0", r.box(0.26, 0.88, 2.94, 0.95))
        r.fill(wood, r.box(0.40, 2.05, 2.80, 2.11))
        r.shade(r.box(0.40, 1.90, 2.80, 2.05), NIGHT, 0.35)
        for i in range(8):
            c = ("#a8472f", "#d9c27a", "#5c7f86", "#efe6d2", "#7c9a58", "#c98d35")[(i * 5 + len(who)) % 6]
            r.fill(c, r.box(0.50 + i * 0.28, 2.11, 0.68 + i * 0.28, 2.31 + 0.08 * (i % 3)))
            r.shade(r.box(0.62 + i * 0.28, 2.11, 0.68 + i * 0.28, 2.31 + 0.08 * (i % 3)), NIGHT, 0.4)
        if who == "students":                                                   # the washing up, in its third week
            for j in range(9):
                r.fill(("#efe9da", "#c9d8d8", "#e8b83a")[j % 3], r.oval(1.35 + 0.05 * math.sin(j * 2.2), 0.99 + j * 0.055, 0.17, 0.035))
                r.shade(r.oval(1.35 + 0.05 * math.sin(j * 2.2), 0.975 + j * 0.055, 0.15, 0.016), NIGHT, 0.4)
        elif who == "widow":
            for j in range(3):
                mh.pot(r, 0.62 + j * 0.8, 0.95, 0.2, bloom=("#d8343a", None, "#e8d05a")[j], seed=j + 40)
        else:
            r.fill("#c8402f", r.box(1.30, 0.95, 1.62, 1.18))
    else:
        if who == "dentist":
            r.fill(b, ((r.X / 0.32) % 1 < 0.42), 0.7)
        elif who == "widow":
            for i in range(10):
                for j in range(8):
                    x, y = 0.16 + i * 0.32, 1.12 + j * 0.28
                    q = x + 0.16 * (j % 2)
                    r.fill("#7f9a6a", r.oval(q + 0.04, y - 0.03, 0.045, 0.02))
                    r.fill(b, r.oval(q, y, 0.042, 0.042))
        else:
            r.fill(b, r.noise(0.9, 0.6) ** 2, 0.8)
        r.mottle(1.2, 1.2, 0.05)
        r.fill(wood, r.box(0, 0, r.mw, 0.98))
        for i in range(5):
            r.raised(0.05 + i * 0.64, 0.20, 0.59 + i * 0.64, 0.86, 0.03, lit="#b9855a", dark="#2c1a10", sunk=True)
        r.fill(mix(wood, "#ffffff", 0.15), r.box(0, 0.93, r.mw, 1.0))
        if which == "hall":
            r.fill(wood, r.box(0.5, 1.72, 2.7, 1.84))                           # hooks
            for i in range(6):
                x = 0.70 + i * 0.36
                r.fill(BRASS, r.oval(x, 1.76, 0.03, 0.04))
                n = {"dentist": (0, 2, 3), "students": (0, 1, 2, 3, 4, 5), "widow": (1,)}[who]
                if i in n:
                    c = ("#3a4048", "#7a5a38", "#8c3f34", "#4a6a5c", "#c08a34", "#5a4a70")[i]
                    r.fill(c, r.poly([(x - 0.06, 1.74), (x + 0.06, 1.74), (x + 0.15, 0.92), (x - 0.15, 0.92)]))
                    r.shade(r.line(x + 0.05, 0.94, x + 0.02, 1.70, 0.05), NIGHT, 0.4)
        elif who == "dentist":                                                  # the waiting room
            for i in range(4):
                x = 0.45 + i * 0.77
                r.shade(r.box(x - 0.18, 0, x + 0.30, 0.9), NIGHT, 0.3)
                r.fill("#c8a468", r.box(x - 0.22, 0.44, x + 0.22, 0.50) + r.box(x - 0.20, 0, x - 0.16, 0.95) + r.box(x + 0.16, 0, x + 0.20, 0.95) + r.box(x - 0.20, 0.72, x + 0.20, 0.95))
                r.fill(st["accent"], r.box(x - 0.20, 0.49, x + 0.20, 0.55))
            r.fill("#f4efe0", r.box(1.05, 1.38, 2.15, 2.42))
            tooth(r, 1.60, 1.58, 0.70, colour="#f0dfc0")
            r.fill("#d05a48", r.box(1.15, 1.46, 2.05, 1.60))
            r.raised(1.05, 1.38, 2.15, 2.42, 0.03)
        elif who == "students":
            for x, y, w, h, c, d in ((0.25, 1.40, 0.62, 0.90, "#c8402f", "#f0d9a0"), (1.05, 1.62, 0.80, 0.60, "#2f4a70", "#e8b83a"), (2.10, 1.30, 0.70, 1.00, "#3a3a3c", "#d8643a")):
                r.fill(c, r.box(x, y, x + w, y + h))
                r.fill(d, r.oval(x + w * 0.5, y + h * 0.58, w * 0.28, w * 0.28))
                r.fill(d, r.box(x + w * 0.15, y + h * 0.10, x + w * 0.85, y + h * 0.16))
                r.light(r.line(x + 0.1, y, x + 0.4, y + h, 0.10, 0.04) * r.box(x, y, x + w, y + h), "#ffffff", 0.2)
            r.fill("#23211f", r.box(1.10, 0, 1.85, 0.80))                          # an amplifier
            r.fill("#4a4a4c", r.box(1.15, 0.05, 1.80, 0.62))
            r.fill("#23211f", r.oval(1.47, 0.33, 0.25, 0.25))
        else:                                                                   # the wedding photograph, plates on the rail
            r.fill("#c4963f", r.box(1.22, 1.42, 1.98, 2.36))
            r.fill("#d8ccb4", r.box(1.29, 1.49, 1.91, 2.29))
            r.fill("#33302e", r.poly([(1.40, 1.49), (1.62, 1.49), (1.59, 2.00), (1.43, 2.00)]))
            r.fill("#f6f0e4", r.poly([(1.58, 1.49), (1.86, 1.49), (1.75, 1.95), (1.64, 1.95)]))
            for x, c in ((1.51, "#d0a888"), (1.695, "#e0b898")):
                r.fill(c, r.oval(x, 2.09, 0.06, 0.08))
            for i in (0, 1, 4, 5):
                x = 0.40 + i * 0.48
                r.fill("#efe9e0", r.oval(x, 2.45, 0.15, 0.15))
                r.fill("#5a78a8", r.oval(x, 2.45, 0.115, 0.115) - r.oval(x, 2.45, 0.09, 0.09))
                r.fill("#5a78a8", r.oval(x, 2.45, 0.035, 0.035))
    r.fill(st["trim"], r.box(0, r.mh - 0.20, r.mw, r.mh))
    r.shade(r.box(0, r.mh - 0.25, r.mw, r.mh - 0.20), STAIN, 0.5)
    r.shade(r.box(0, 0, r.mw, 0.06), NIGHT, 0.5)


def hearth(r, st):
    """The fireplace, 1.90 x 2.10."""
    op.brick(r, "#8a4a3a")
    r.fill("#1b1613", r.box(0.45, 0.05, 1.45, 1.05))
    r.fill(BRASS, r.box(0.45, 1.05, 1.45, 1.09))
    if st["who"] == "widow":                                                    # a fire lit
        r.fill("#e8662a", r.oval(0.95, 0.22, 0.32, 0.24, 0.3))
        r.fill("#ffc84a", r.oval(0.95, 0.18, 0.18, 0.18, 0.4))
    elif st["who"] == "students":                                               # a television in it
        r.fill("#4a4a4c", r.box(0.58, 0.05, 1.32, 0.70))
        r.fill("#6fa6b8", r.box(0.65, 0.16, 1.16, 0.62))
    for i in range(3):
        r.fill("#6b4a30", r.line(0.60 + i * 0.08, 0.10 + i * 0.05, 1.30 - i * 0.05, 0.14 + i * 0.05, 0.09))
    r.fill("#5e3e25", r.box(0, 1.50, 1.9, 1.64))
    r.shade(r.box(0, 1.38, 1.9, 1.50), NIGHT, 0.55)
    r.fill("#f0e6cc", r.oval(0.95, 1.83, 0.13, 0.13))
    r.fill("#4a2c18", r.box(0.80, 1.64, 1.10, 1.70))
    r.fill("#26231f", r.line(0.95, 1.83, 0.95, 1.92, 0.02) + r.line(0.95, 1.83, 1.02, 1.80, 0.02))


def daylight(r, st):
    """A window from inside, 1.10 x 2.50."""
    r.fill(st["trim"])
    r.fill("#cfdcd8", r.box(0.10, 0.10, r.mw - 0.10, r.mh - 0.12))
    r.fill("#93a878", r.box(0.10, 0.10, r.mw - 0.10, 0.70) * (0.7 + 0.3 * r.noise(0.2, 0.2)))
    if st["who"] == "students":
        r.fill("#c8a8b0", r.box(0.10, 0.60, r.mw - 0.10, r.mh - 0.12), 0.8)
    elif st["who"] == "dentist":
        r.fill("#efe8d4", r.box(0.10, 0.90, r.mw - 0.10, r.mh - 0.12) * ((r.Y / 0.08) % 1 < 0.6))
    for s in (0, 1):
        m = r.box(0.10, 0.10, 0.30, r.mh - 0.12) if s == 0 else r.box(r.mw - 0.30, 0.10, r.mw - 0.10, r.mh - 0.12)
        r.fill({"dentist": "#8c3f34", "students": "#c8a8b0", "widow": "#f4ecdc"}[st["who"]], m, 0.9)
        r.shade(m * (0.5 + 0.5 * np.sin(r.X * 40)), SOOT, 0.35)
    r.fill(st["trim"], r.box(0.10, r.mh * 0.5 - 0.03, r.mw - 0.10, r.mh * 0.5 + 0.03))
    r.raised(0, 0, r.mw, r.mh, 0.03)


def paint(st, png):
    s = Sheet(1024, 640, ss=4, seed=st["seed"])
    p = {}

    def put(key, w, h, mw, mh_, name, f, *a, **k):
        p[key] = s.place(w, h, mw, mh_, name=name)
        f(p[key], *a, **k)
    p["brick"] = s.place(1024, 128, 25.6, 3.2, wrap=True, name="walls brick")
    op.brick(p["brick"], "wall")
    if st["who"] == "students":                                                 # painted once, and coming off
        p["brick"].fill("#f2ecdc", ramp(p["brick"].noise(1.4, 0.5, 3), 0.60, 0.66), 0.55)
    p["brick"].wash(st["wall"])
    p["roof"] = s.place(1024, 96, 38.4, 4.0, wrap=True, name="roof")
    op.shingles(p["roof"], st["roof"], row=0.25, tab=0.40)
    who = {"dentist": ("surgery window", "surgery window", "waiting room window", "window with somebody looking out", "upstairs lamp", "upstairs curtains", "upstairs cooler", "upstairs toothbrushes"),
           "students": ("striped bedsheet", "tie-dye bedsheet", "planets bedsheet and bottles", "guitar", "checked bedsheet", "stack of cans", "box fan", "poster"),
           "widow": ("geraniums", "cat", "violets", "fern and lamp", "lamp kept lit", "lace", "geraniums upstairs", "shut curtains")}[st["who"]]
    for n in range(8):
        put("w%d" % n, 54, 124, 1.10, 2.55, who[n], tall, st, n)
    put("lintel", 62, 13, 1.24, 0.25, "flat arch over an upper window", lintel, st)
    put("hood", 62, 17, 1.24, 0.34, "stone window hood", hood, st)
    put("cornice", 172, 36, 3.6, 0.74, "cornice brackets", cornice, st)
    put("edge", 172, 14, 3.6, 0.30, "gutter board", crown_edge, st)
    put("quoin", 18, 150, 0.36, 3.25, "corner stones", quoins, st)
    put("bed0", 164, 42, 3.5, 0.86, "front footing left of the steps", footing, st, "left")
    put("bed1", 164, 42, 3.5, 0.86, "front footing right of the steps", footing, st, "right")
    put("foot", 144, 38, 3.36, 0.86, "side footing", footing, st, "vent")
    put("wall0", 48, 130, 0.96, 2.6, "brick left of the door", porch_wall, st, True)
    put("wall1", 48, 130, 0.96, 2.6, "brick right of the door", porch_wall, st, False)
    put("notice", 56, 42, 0.56, 0.42, "notice by the door", notice, st)
    put("canopy", 196, 18, 4.0, 0.36, "porch roof front", canopy, st)
    size = {"dentist": (150, 32, 2.6, 0.56, "signboard on the porch"), "students": (92, 42, 1.9, 0.86, "sofa on the porch roof"), "widow": (172, 26, 3.6, 0.50, "flower box on the porch roof")}[st["who"]]
    put("topper", *size, topper, st)
    put("over", 84, 44, 1.72, 0.88, "light over the door", way_in, st)
    put("leaf", 32, 122, 0.62, 2.42, "front door leaf", lambda r: op.door(r, 0, 0, r.mw, r.mh, st["door"], lights=False))
    put("back", 48, 108, 1.0, 2.20, "back door", lambda r: op.door(r, 0, 0, r.mw, r.mh, mh.hexed(mix(st["door"], "#8a7a6a", 0.35)), lights=False))
    put("post", 12, 140, 0.18, 3.31, "porch post", post, st)
    put("lookout", 144, 70, 3.10, 1.50, "belvedere side", lookout, st)
    put("chimney", 40, 100, 1.0, 2.6, "chimney", lambda r: (op.brick(r, mh.hexed(mix(st["wall"], "#5a2a20", 0.35))), r.shade(ramp(r.Y, 1.7, 2.6), NIGHT, 0.55)))
    for w in ("parlour", "hall", "kitchen"):
        put(w, 112, 116, 3.2, 3.29, w + " wall", room, st, w)
    put("hearth", 76, 84, 1.90, 2.10, "fireplace", hearth, st)
    put("lit", 40, 92, 1.10, 2.50, "window seen from indoors", daylight, st)
    put("floor", 72, 72, 2.4, 2.4, "floor indoors", planks, st["floor"], 0.12)
    put("deck", 76, 34, 2.4, 1.1, "porch floor", planks, "#8c8274", 0.14, worn=0.9)
    put("ceiling", 60, 26, 2.4, 1.0, "porch ceiling", planks, mix(st["trim"], "#a9c0bc", 0.6), 0.10, worn=0)
    if st["who"] == "students":
        put("banner", 104, 32, 2.30, 0.70, "bedsheet banner", banner, st)
    elif st["who"] == "widow":
        put("ivy", 52, 220, 1.10, 5.2, "ivy", creeper, st)

    def step(r):
        r.fill(mix(st["stone"], "#8a8070", 0.25))
        r.light(r.box(0, 0.15, 2.2, 0.20), "#fff4dc", 0.4)
        r.shade(r.box(0, 0, 2.2, 0.05), NIGHT, 0.5)
        r.mottle(0.3, 0.1, 0.12)
    put("step", 96, 12, 2.2, 0.20, "step", step)
    for n, c in (("trim", st["trim"]), ("stone", mix(st["stone"], "#ffffff", 0.12)), ("dark", "#2e2a26"), ("mantel", "#5e3e25"), ("cloth", "#6a7848")):
        put(n, 14, 14, 0.5, 0.5, "plain " + n, lambda r: (r.fill(c), r.mottle(0.2, 0.2, 0.05)))
    s.save(png)
    return s, p


def banner(r, st):
    """A bedsheet, a tin of red paint and a hill of a street."""
    r.fill("#ece6d6")
    r.shade((0.5 + 0.5 * np.sin(r.X * 9 + np.sin(r.Y * 5))) * 0.5, SOOT, 0.35)
    r.letters("WE PASSED", r.mw / 2, 0.29, 0.26, "#b8302a", thick=0.2, thin=0.17, gap=0.24, serif=False, wobble=0.09)
    r.letters("MOSTLY", r.mw / 2 + 0.42, 0.07, 0.15, "#33507a", thick=0.2, thin=0.17, gap=0.24, serif=False, wobble=0.09)
    r.shade(r.box(0, 0, r.mw, 0.03), SOOT, 0.6)


def creeper(r, st):
    r.fill("#33502c")
    r.shade(r.noise(0.3, 0.3), "#101a0c", 0.5)
    for i in range(1500):
        x, y, q = r.rng.uniform(0, r.mw), r.rng.uniform(0, r.mh), r.rng.uniform(0.045, 0.075)
        c = mix("#a8643a" if i % 23 == 0 else ("#5d8a45", "#486f38", "#7da657")[i % 3], "#142010", 0.35 * (1 - i / 1500))
        r.fill(c, r.oval(x, y, q, q * 0.75))
        r.light(r.oval(x - 0.01, y + 0.015, q * 0.6, q * 0.35), "#e8f0b0", 0.12)


# ------------------------------------------------------------------ shape
def windows():
    """(way, middle, bottom, top, which face, picture) of all thirty."""
    out = [("south", x, 1.40, 3.80, BS, n) for x, n in zip(FRONT, (0, 1, 2, 3))]
    out += [("south", x, 5.05, 7.25, BS, n) for x, n in zip((-3.65, -2.45, 0.0, 2.45, 3.65), (4, 5, 7, 6, 5))]
    out += [("west", z, 1.40, 3.75, BW, n) for z, n in zip(SIDES, (3, 1, 0, 2))] + [("west", z, 5.05, 7.25, BW, n) for z, n in zip(SIDES, (5, 6, 5, 4))]
    out += [("east", z, 1.40, 3.75, BE, n) for z, n in zip(SIDES, (0, 2, 1, 3))] + [("east", z, 5.05, 7.25, BE, n) for z, n in zip(SIDES, (6, 5, 4, 5))]
    out += [("north", x, 1.55, 3.65, BN, n) for x, n in ((-3.10, 2), (3.10, 0))] + [("north", x, 5.05, 7.20, BN, n) for x, n in ((-3.10, 5), (0.0, 6), (3.10, 4))]
    return out


def at_wall(way, a, y, wall, out):
    """A point on a wall: metres along it (x or z), height, and how far out."""
    return {"south": (a, y, wall + out), "north": (a, y, wall - out), "east": (wall + out, y, a), "west": (wall - out, y, a)}[way]


def shell(k, p, st):
    br, ql = p["brick"], p["quoin"]
    for x0, x1, y0 in ((BW, -0.68, FLOOR), (-0.68, 0.68, 4.04), (0.68, BE, FLOOR)):                 # brick, uncut but for the doors
        k.strip([(x0, y0, BS), (x1, y0, BS), (x1, 7.62, BS), (x0, 7.62, BS)], br, slide=6.4, start=x0 + 1.96, v0=0.0 if y0 < 1 else 0.04)
    for x0, x1, y0 in ((0.56, BE, FLOOR), (-0.56, 0.56, 3.05), (BW, -0.56, FLOOR)):
        k.strip([(x1, y0, BN), (x0, y0, BN), (x0, 7.62, BN), (x1, 7.62, BN)], br, slide=6.4, start=9.6 + BE - x1, v0=y0 - FLOOR)
    k.strip([(BE, FLOOR, BS), (BE, FLOOR, BN), (BE, 7.62, BN), (BE, 7.62, BS)], br, slide=6.4, start=3.2)
    k.strip([(BW, FLOOR, BN), (BW, FLOOR, BS), (BW, 7.62, BS), (BW, 7.62, BN)], br, slide=6.4, start=12.8)
    for x, z in ((BW, BS), (BE, BS), (BW, BN), (BE, BN)):                                         # corner stones
        for y in (0.86, 4.14):
            a = (x, x + 0.34) if x < 0 else (x - 0.34, x)
            k.plate("south" if z > 0 else "north", *a, y, y + 3.28, z, ql.uv(), proud=0.025)
            b = (z, z + 0.34) if z < 0 else (z - 0.34, z)
            k.plate("east" if x > 0 else "west", *b, y, y + 3.28, x, ql.uv(), proud=0.025)
    hd, k.upper, k.lower = p["hood"], [], 0
    for way, mid, y0, y1, wall, n in windows():
        k.plate(way, mid - 0.55, mid + 0.55, y0 - 0.15, y1, wall, p["w%d" % n].uv())
        s = 1 if way in ("south", "west") else -1                                              # the stone hood: front, underside and three tops
        A = lambda along, y, out: at_wall(way, mid + s * along, y, wall, out)
        lo, hi, w, t, o = y1 + 0.01, y1 + 0.31, 0.62, 0.33, 0.15
        u0, v0, u1, v1 = hd.uv()
        um = (u0 + u1) / 2
        if y0 > 5:                                                                             # no room under the cornice: a flat arch, lit like the hoods below
            k.thin.add(len(k.quads))
            k.upper.append(len(k.quads))
            a0, b0, a1, b1 = p["lintel"].uv()
            k.quad_uv([A(-0.56, y1, 0.03), A(0.56, y1, 0.03), A(0.62, y1 + 0.25, 0.03), A(-0.62, y1 + 0.25, 0.03)],
                      [(a0 + (a1 - a0) * 0.05, b0), (a1 - (a1 - a0) * 0.05, b0), (a1, b1), (a0, b1)])
            continue
        if way == "south":
            k.lower = len(k.quads)
        k.quad_uv([A(-w, lo, o), A(w, lo, o), A(t, hi, o), A(-t, hi, o)], [(u0, v0), (u1, v0), (um + (u1 - um) * t / w, v1), (um - (um - u0) * t / w, v1)])
        under, top = hd.uv(0, 0.0, 1.24, 0.05), hd.uv(0.05, 0.26, 0.4, 0.33)
        k.quad([A(-w, lo, 0), A(w, lo, 0), A(w, lo, o), A(-w, lo, o)], under)
        k.quad([A(-w, lo, o), A(-t, hi, o), A(-t, hi, 0), A(-w, lo, 0)], top)
        k.quad([A(t, hi, o), A(w, lo, o), A(w, lo, 0), A(t, hi, 0)], top)
        k.quad([A(-t, hi, o), A(t, hi, o), A(t, hi, 0), A(-t, hi, 0)], top)
    if st["who"] == "students":
        k.plate("south", 2.20, 4.50, 4.13, 4.83, BS, p["banner"].uv(), proud=0.17)
    if st["who"] == "widow":                                                                   # ivy round the south-west corner
        iv = p["ivy"]
        for pts in ([(BW - 0.05, 0, BS + 0.12), (-4.62, 0, BS + 0.12), (-4.24, 3.9, BS + 0.08), (BW - 0.05, 4.1, BS + 0.08)],
                    [(BW - 0.05, 4.1, BS + 0.08), (-4.24, 3.9, BS + 0.08), (-4.52, 6.0, BS + 0.05), (BW - 0.05, 6.6, BS + 0.05)],
                    [(BW - 0.12, 0, 5.60), (BW - 0.12, 0, BS + 0.05), (BW - 0.08, 4.1, BS + 0.05), (BW - 0.08, 4.4, 5.00)],
                    [(BW - 0.08, 4.4, 5.00), (BW - 0.08, 4.1, BS + 0.05), (BW - 0.05, 6.6, BS + 0.05), (BW - 0.05, 5.7, 5.85)]):
            e = np.array(pts)
            j = 2 if abs(e[0][0] - e[1][0]) < 0.01 else 0
            lo = e[:, j].min()
            f = [iv.uv(max(0, min(1.1, q[j] - lo)) * (0.65 if j else 1), (q[1] % 6.8) * 0.75, None, None)[:2] for q in e]
            k.thin.add(len(k.quads))
            k.quad_uv(pts, f)


def footings(k, p):
    b0, b1, ft = p["bed0"], p["bed1"], p["foot"]
    z = BS + 0.08
    k.south(BW - 0.08, -1.80, 0, 0.86, z, b0.uv())
    k.south(1.80, BE + 0.08, 0, 0.86, z, b1.uv())
    for i in range(4):
        a, b = BN - 0.08 + 3.39 * i, BN - 0.08 + 3.39 * (i + 1)
        k.east(a, b, 0, 0.86, BE + 0.08, ft.uv())
        k.west(a, b, 0, 0.86, BW - 0.08, ft.uv())
    k.north(BW - 0.08, -1.10, 0, 0.86, BN - 0.08, ft.uv())
    k.north(1.10, BE + 0.08, 0, 0.86, BN - 0.08, ft.uv())
    st = p["stone"].uv()                                                                       # the ledge
    k.up(BW - 0.08, -1.80, BS, z, 0.86, st)
    k.up(1.80, BE + 0.08, BS, z, 0.86, st)
    k.up(BE, BE + 0.08, BN, BS, 0.86, st)
    k.up(BW - 0.08, BW, BN, BS, 0.86, st)
    k.up(BW - 0.08, BE + 0.08, BN - 0.08, BN, 0.86, st)


def top(k, p):
    co, ed, rf = p["cornice"], p["edge"], p["roof"]
    fy, ty = FOOT, 7.95
    for way, a0, a1, wall, n in (("south", BW, BE, BS, 3), ("north", BW, BE, BN, 3), ("east", BN, BS, BE, 4), ("west", BN, BS, BW, 4)):
        s = 1 if way in ("south", "west") else -1
        lo, hi = (a0, a1) if s > 0 else (a1, a0)
        for i in range(n):                                                                     # the cove, wider at the top: mitred at the corners
            b0, b1 = lo + (hi - lo) * i / n, lo + (hi - lo) * (i + 1) / n
            c0, c1 = b0 - s * (OUT if i == 0 else 0), b1 + s * (OUT if i == n - 1 else 0)
            uv = co.uv()
            k.quad([at_wall(way, b0, fy, wall, 0.04), at_wall(way, b1, fy, wall, 0.04), at_wall(way, c1, ty, wall, OUT), at_wall(way, c0, ty, wall, OUT)], uv)
        for i in range(2):
            b0, b1 = (a0 - OUT) + (a1 - a0 + 2 * OUT) * i / 2, (a0 - OUT) + (a1 - a0 + 2 * OUT) * (i + 1) / 2
            getattr(k, way)(b0, b1, ty, TOP, wall + (OUT if way in ("south", "east") else -OUT), ed.uv())
    X, Z, a, b = BE + OUT, BS + OUT, 1.80, 2.20
    for i, (l, r, tr, tl) in enumerate((((-X, Z), (X, Z), (a, b), (-a, b)), ((X, -Z), (-X, -Z), (-a, -b), (a, -b)), ((X, Z), (X, -Z), (a, -b), (a, b)), ((-X, -Z), (-X, Z), (-a, b), (-a, -b)))):
        k.strip([(l[0], TOP, l[1]), (r[0], TOP, r[1]), (tr[0], RIDGE, tr[1]), (tl[0], RIDGE, tl[1])], rf, "painted", slide=7.2, start=i * 9.1)
    k.up(-a, a, -b, b, RIDGE, rf.uv(0, 0, 3.6, 3.9))
    # the belvedere
    lk, tr = p["lookout"].uv(), p["trim"].uv()
    k.box(-1.55, 1.55, 10.20, 11.66, 0.40 - 1.55, 0.40 + 1.55, lk, "NSEW")
    h = 1.82
    k.down(-h, h, 0.40 - h, 0.40 + h, 11.65, tr)
    k.box(-h, h, 11.65, 11.83, 0.40 - h, 0.40 + h, ed.uv(0, 0, 3.6, 0.30), "NSEW")
    for i, (l, r) in enumerate((((-h, h), (h, h)), ((h, -h), (-h, -h)), ((h, h), (h, -h)), ((-h, -h), (-h, h)))):
        t = lambda q: (q[0] * 0.05, 12.60, 0.40 + q[1] * 0.05)
        k.strip([(l[0], 11.83, 0.40 + l[1]), (r[0], 11.83, 0.40 + r[1]), t(r), t(l)], rf, "painted", start=i * 5.3)
    c = p["chimney"]
    for x in (-3.60, 3.60):
        k.box(x - 0.46, x + 0.46, 8.9, 11.44, -2.06, -1.14, c.uv(), "NSEW")
        k.box(x - 0.55, x + 0.55, 11.44, 11.75, -2.15, -1.05, c.uv(0, 1.9, 1.0, 2.2), "NSEWD")
        k.up(x - 0.55, x + 0.55, -2.15, -1.05, 11.75, p["dark"].uv())


def porch(k, p, st):
    ft, tr, sn, stp, po = p["foot"], p["trim"].uv(), p["stone"].uv(), p["step"], p["post"].uv()
    # floor, steps and the walls beside them
    for a, b in ((-1.86, -1.11), (1.11, 1.86)):
        k.south(a, b, 0, 0.84, PS + 0.05, ft.uv(0.1, 0, 0.85, 0.86))
    k.east(BS, PS + 0.05, 0, 0.84, 1.86, ft.uv(0, 0, 1.2, 0.86))
    k.west(BS, PS + 0.05, 0, 0.84, -1.86, ft.uv(0, 0, 1.2, 0.86))
    dk = p["deck"]
    k.up(-1.86, 0, BS - 0.04, PS + 0.05, 0.84, dk.uv(0, 0, 1.86, 1.1))
    k.up(0, 1.86, BS - 0.04, PS + 0.05, 0.84, flip(dk.uv(0, 0, 1.86, 1.1)))
    for i in range(4):
        y, z = FLOOR - 0.20 * i, PS + 0.24 * i
        if i:
            k.up(-1.11, 1.11, z, z + 0.24, y, stp.uv(0, 0.06, 2.2, 0.19))
        else:
            k.up(-1.11, 1.11, z + 0.05, z + 0.24, y, stp.uv(0, 0.06, 2.2, 0.19))
        k.south(-1.11, 1.11, y - 0.20, y, z + 0.24, stp.uv())
    for s in (-1, 1):
        x0, x1 = sorted((s * 1.08, s * 1.44))
        k.box(x0, x1, 0, 1.01, PS + 0.05, 9.00 - 0.10, ft.uv(0.2, 0, 1.0, 0.86), "SEW")
        k.up(x0, x1, PS + 0.05, 8.90, 1.01, sn)
    for x in (-1.62, -1.26, 1.26, 1.62):
        k.box(x - 0.09, x + 0.09, 0.84, CAN, PS - 0.25, PS - 0.07, po, "NSEW")
    cn = p["canopy"]
    k.south(-2.0, 2.0, CAN, 4.51, CZ, cn.uv())
    k.east(BS, CZ, CAN, 4.51, 2.0, cn.uv(0, 0, 1.46, 0.36))
    k.west(BS, CZ, CAN, 4.51, -2.0, cn.uv(0, 0, 1.46, 0.36))
    k.down(-2.0, 2.0, BS, CZ, CAN, p["ceiling"].uv())
    k.strip([(-2.0, 4.51, CZ), (2.0, 4.51, CZ), (2.0, 4.61, BS), (-2.0, 4.61, BS)], p["roof"], "painted", start=3)
    k.quad([(2.0, 4.51, CZ), (2.0, 4.51, BS), (2.0, 4.61, BS), (2.0, 4.51, CZ)][:2] + [(2.0, 4.61, BS), (2.0, 4.515, CZ)], tr)
    k.quad([(-2.0, 4.51, BS), (-2.0, 4.51, CZ), (-2.0, 4.515, CZ), (-2.0, 4.61, BS)], tr)
    # who lives here
    k.plate("south", -1.96, -1.00, FLOOR, FLOOR + 2.6, BS, p["wall0"].uv(), proud=0.012)
    k.plate("south", 0.92, 1.88, FLOOR, FLOOR + 2.6, BS, p["wall1"].uv(), proud=0.012)
    x = {"dentist": 1.12, "students": 1.12, "widow": -1.76}[st["who"]]
    k.plate("south", x, x + 0.56, 2.28, 2.70, BS, p["notice"].uv(), proud=0.03)
    tp = p["topper"]
    if st["who"] == "dentist":
        k.box(-1.30, 1.30, 4.53, 5.09, CZ - 0.16, CZ - 0.08, tr, "SNEWU", uvs={"S": tp.uv()})
    elif st["who"] == "students":
        cl = p["cloth"].uv()
        k.box(-0.95 - 0.45, 0.95 - 0.45, 4.53, 5.36, 7.27, 7.51, cl, "NEWU")
        k.south(-1.40, 0.50, 4.95, 5.36, 7.51, tp.uv(0, 0.42, 1.9, 0.86))
        k.up(-1.40, 0.50, 7.51, 8.07, 4.95, tp.uv(0, 0.10, 1.9, 0.40))
        k.south(-1.40, 0.50, 4.53, 4.95, 8.07, tp.uv(0, 0, 1.9, 0.42))
        for x in (-1.40, 0.28):
            k.box(x, x + 0.22, 4.53, 5.14, 7.40, 8.11, tp.uv(0.2, 0.0, 0.5, 0.40), "SEWU")
    else:
        k.box(-1.80, 1.80, 4.53, 5.03, CZ - 0.34, CZ - 0.06, tp.uv(0, 0, 0.3, 0.5), "SNEWU", uvs={"S": tp.uv(), "N": tp.uv(), "U": tp.uv(0, 0.25, 3.6, 0.48)})
    # the way in: casing, light over the door, jambs, leaves folded back
    k.plate("south", -0.86, 0.86, 3.26, 4.14, BS, p["over"].uv(), proud=0.05)
    for a, b in ((-0.86, -0.68), (0.68, 0.86)):
        k.plate("south", a, b, 0.84, 3.26, BS, po, proud=0.05)
    for x0, x1, z0, z1, h in ((-0.68, 0.68, BS - T, BS + 0.05, 3.26), (-0.56, 0.56, BN - 0.05, BN + T, 3.05)):
        k.east(z0, z1, 0.83, h, x0, tr)
        k.west(z0, z1, 0.83, h, x1, tr)
        k.down(x0, x1, z0, z1, h, tr)
        k.up(x0, x1, z0, z1, 0.836, stp.uv())
    lf, bk = p["leaf"], p["back"]
    for x in (-0.62, 0.62):
        k.east(5.75, 6.37, 0.83, 3.22, x + 0.03, lf.uv())
        k.west(5.75, 6.37, 0.83, 3.22, x - 0.03, flip(lf.uv()))
        k.north(x - 0.03, x + 0.03, 0.83, 3.22, 5.75, lf.uv(0, 0.3, 0.05, 1.0))
    k.east(-6.38, -5.38, 0.83, 3.01, 0.53, bk.uv())
    k.west(-6.38, -5.38, 0.83, 3.01, 0.47, flip(bk.uv()))
    k.south(0.47, 0.53, 0.83, 3.01, -5.38, bk.uv(0, 0.3, 0.05, 1.0))
    # the back stoop and its hood
    z = BN - 1.10
    k.north(-1.10, 1.10, 0, FLOOR, z, ft.uv(0, 0, 1.1, 0.80))
    k.east(z, BN, 0, FLOOR, 1.10, ft.uv(0, 0, 1.1, 0.80))
    k.west(z, BN, 0, FLOOR, -1.10, ft.uv(0, 0, 1.1, 0.80))
    k.up(-1.10, 1.10, z, BN + 0.02, FLOOR, dk.uv(0, 0, 2.2, 1.1))
    for i in range(4):
        y, zz = FLOOR - 0.20 * i, z - 0.22 * i
        k.up(-0.75, 0.75, zz - 0.22, zz, y - (0.004 if i == 0 else 0), stp.uv(0, 0.06, 1.5, 0.19))
        k.north(-0.75, 0.75, y - 0.20, y, zz - 0.22, stp.uv(0, 0, 1.5, 0.2))
        k.east(zz - 0.22, zz, 0, y, 0.75, sn)
        k.west(zz - 0.22, zz, 0, y, -0.75, sn)
    for a, b in ((-0.70, -0.56), (0.56, 0.70)):
        k.plate("north", a, b, FLOOR, 3.05, BN, tr, proud=0.05)
    k.plate("north", -0.70, 0.70, 3.05, 3.25, BN, tr, proud=0.05)
    zf = BN - 1.16
    k.strip([(1.15, 3.44, zf), (-1.15, 3.44, zf), (-1.15, 3.62, BN), (1.15, 3.62, BN)], p["roof"], "painted", start=6)
    k.north(-1.15, 1.15, 3.36, 3.44, zf, tr)
    k.quad([(1.15, 3.36, BN), (1.15, 3.36, zf), (1.15, 3.44, zf), (1.15, 3.62, BN)], tr)
    k.quad([(-1.15, 3.36, zf), (-1.15, 3.36, BN), (-1.15, 3.62, BN), (-1.15, 3.44, zf)], tr)
    k.down(-1.15, 1.15, zf, BN, 3.36, p["ceiling"].uv())
    for x in (-0.95, 0.95):                                                                    # its brackets, both sides of each
        q = [(x, 2.70, BN), (x, 3.28, BN - 0.98), (x, 3.36, BN - 0.98), (x, 2.86, BN)]
        k.quad(q[::-1], tr)
        k.quad(q, tr)


def inside(k, p):
    """The hall between two long rooms, as wide and as high as today's."""
    k.start_inside()
    X0, X1, Z0, Z1, y0 = BW + T, BE - T, BN + T, BS - T, 0.83

    def paper(way, a0, a1, at, which, lo=y0):
        r = p[which]
        n = max(1, round((a1 - a0) / 3.2))
        for i in range(n):
            a, b = a0 + (a1 - a0) * i / n, a0 + (a1 - a0) * (i + 1) / n
            w = min(3.2, b - a)
            s = 0 if n > 1 or w > 2 else 1.6 - w / 2                              # a short piece shows the middle of the picture
            getattr(k, way)(a, b, lo, CEIL, at, r.uv(s, lo - y0, s + w, 3.29))
    gaps = ((1.90, 4.10, 3.30), (-3.80, -1.80, 3.20))
    for s in (-1, 1):
        far, near = s * 1.79, s * 1.61
        rooms = ("parlour", "parlour") if s < 0 else ("parlour", "kitchen")
        a, b = sorted((s * 1.79, s * 5.0))
        paper("north", a, b, Z1, rooms[0])
        paper("south", a, b, Z0, rooms[1])
        for z0, z1, w in ((-0.15, Z1, rooms[0]), (Z0, -0.15, rooms[1])):
            paper("east" if s < 0 else "west", z0, z1, s * 5.0, w)
        for z0, z1, lo in ((4.10, Z1, y0), (1.90, 4.10, 3.30), (-1.80, 1.90, y0), (-3.80, -1.80, 3.20), (Z0, -3.80, y0)):
            paper("west" if s < 0 else "east", z0, z1, far, rooms[0] if z1 > 1.9 else rooms[1], lo)
            paper("east" if s < 0 else "west", z0, z1, near, "hall", lo)
        tr, (x0, x1) = p["trim"].uv(), sorted((far, near))
        for z0, z1, h in gaps:
            k.south(x0, x1, y0, h, z0, tr)
            k.north(x0, x1, y0, h, z1, tr)
            k.down(x0, x1, z0, z1, h, tr)
    for way, z, half, h in (("north", Z1, 0.68, 3.26), ("south", Z0, 0.56, 3.05)):
        paper(way, -1.61, -half, z, "hall")
        paper(way, half, 1.61, z, "hall")
        paper(way, -half, half, z, "hall", h)
    fl = p["floor"].uv()
    for x0, x1 in ((X0, -1.70), (-1.70, 1.70), (1.70, X1)):
        for i in range(3):
            a, b = Z0 + (Z1 - Z0) * i / 3, Z0 + (Z1 - Z0) * (i + 1) / 3
            k.up(x0, x1, a, b, y0, flip(fl) if i % 2 else fl)
        k.down(x0, x1, Z0, Z1, CEIL, p["trim"].uv())
    h = p["hearth"]
    k.box(X0, X0 + 0.56, y0, 2.90, -0.95, 0.95, h.uv(0, 0, 0.42, 2.10), "ENSU", uvs={"E": h.uv()})
    k.box(X0, X0 + 0.70, 2.30, 2.42, -1.07, 1.07, p["mantel"].uv(), "ENSUD")
    lit = p["lit"].uv()
    for x in FRONT:
        k.plate("north", x - 0.55, x + 0.55, 1.33, 3.85, Z1, lit)
    for x in (-3.10, 3.10):
        k.plate("south", x - 0.55, x + 0.55, 1.45, 3.75, Z0, lit)
    for z in SIDES:
        k.plate("east", z - 0.55, z + 0.55, 1.33, 3.82, X0, lit)
        k.plate("west", z - 0.55, z + 0.55, 1.33, 3.82, X1, lit)


def indoors(q):
    x, y, z = q
    if FLOOR < y < 4.2 and BW + 0.28 < x < BE - 0.28 and BN + 0.28 < z < BS - 0.28:
        return 1.10 + 0.12 * float(ramp(np.float32(z), 3.0, 6.0)) + 0.08 * float(ramp(np.float32(-z), 4.0, 6.4))
    return None


def weather(q, n):
    """Paler toward the south and the top, a green tinge low on the north side."""
    x, y, z = q
    if n[2] < -0.7 and y < 2.2:
        return (0.94, 0.98, 0.92)
    a = 0.96 + 0.04 * float(np.sin(x * 0.7 + z * 0.5 + y * 0.4))
    return (a, a, a * 0.99)


def far_shapes(st):
    """The far copy: walls, cornice, roof, belvedere, chimneys, porch; what is on the porch roof."""
    f, X, Z = [], BE + OUT, BS + OUT
    trim, stone = mix(st["trim"], "#6a6458", 0.30), mix(st["stone"], "#4a463c", 0.48)
    hx = mh.hexed
    trim, stone, roof = hx(trim), hx(stone), hx(mix(st["roof"], "#30302e", 0.22))

    def ring(x0, z0, y0, x1, z1, y1, out, kind="", cz=0.0, ways="SNEW"):
        c = {"S": ((-x0, z0), (x0, z0), (x1, z1), (-x1, z1)), "N": ((x0, -z0), (-x0, -z0), (-x1, -z1), (x1, -z1)),
             "E": ((x0, z0), (x0, -z0), (x1, -z1), (x1, z1)), "W": ((-x0, -z0), (-x0, z0), (-x1, z1), (-x1, -z1))}
        for w in ways:
            a, b, c1, d = c[w]
            f.append(([(a[0], y0, cz + a[1]), (b[0], y0, cz + b[1]), (c1[0], y1, cz + c1[1]), (d[0], y1, cz + d[1])], out, kind))

    def box(x0, x1, y0, y1, z0, z1, ways, out=0.3, kind=""):
        g = Skin(None)
        g.box(x0, x1, y0, y1, z0, z1, (0, 0, 0, 0), ways)
        f.extend((q[0], out, kind) for q in g.quads)
    ring(BE, BS, 0, BE, BS, FOOT, 0.40)
    ring(BE, BS, FOOT, X, Z, 7.95, 0.10)
    ring(X, Z, 7.95, X, Z, TOP, 0.10, trim)
    ring(X, Z, TOP, 1.80, 2.20, RIDGE, 0.10)
    ring(1.55, 1.55, 10.20, 1.55, 1.55, 11.66, 0.10, cz=0.40)
    ring(1.82, 1.82, 11.66, 0.09, 0.09, 12.60, 0.2, cz=0.40)
    for x in (-3.6, 3.6):
        box(x - 0.5, x + 0.5, 9.0, 11.75, -2.10, -1.10, "SNEW", kind=hx(mix(st["wall"], "#4a221c", 0.5)))
    box(-2.0, 2.0, CAN, 4.51, BS, CZ, "SEW", 0.03)
    box(-2.0, 2.0, CAN, 4.56, BS, CZ, "U", kind=roof)
    box(-1.86, 1.86, 0, 0.84, BS, PS + 0.05, "EWU", kind=stone)
    box(-1.86, 1.86, 0, 0.84, BS, PS + 0.05, "S", 1.2)
    for x in (-1.44, 1.44):
        box(x - 0.20, x + 0.20, 0.84, CAN, PS - 0.25, PS - 0.07, "SEW", kind=trim)
    if st["who"] == "dentist":
        box(-1.30, 1.30, 4.53, 5.09, 8.0, 8.08, "S", 0.03)
    elif st["who"] == "students":
        box(-1.40, 0.50, 4.53, 5.30, 7.27, 8.07, "SU", kind="#6a7848")
    else:
        box(-1.80, 1.80, 4.53, 5.03, 7.82, 8.10, "S", 0.03)
    return f


def build(only=None):
    import kit_victorian_brick as today
    import oc_build as oc
    root = os.path.dirname(HERE)
    for tail, st in STYLES.items():
        if only is not None and tail not in only:
            continue
        name = NAME + tail
        png = os.path.join(HERE, "data", name + "_sheet.png")
        solid = op.borrow_solid(today, name)
        mh.add_solid(solid, {"dentist": [(-1.30, 1.30, 4.50, 5.09, 8.00, 8.08)], "students": [(-1.40, 0.50, 4.50, 4.95, 7.27, 8.09), (-1.40, 0.50, 4.95, 5.36, 7.27, 7.51)],
                             "widow": [(-1.80, 1.80, 4.50, 4.95, 7.82, 8.10)]}[st["who"]])
        s, p = paint(st, png)
        k = Skin(s)
        shell(k, p, st)
        footings(k, p)
        top(k, p)
        porch(k, p, st)
        inside(k, p)
        mh.one_role(k).bake(strength=0.62, inside=indoors, tint_at=weather, inset=0.7)
        for n in k.upper:
            k.colours[n] = k.colours[k.lower]
        k.make(name, png, part="outside")
        k.make("inside", png, part="inside")
        solid.name = "solid-colonly"
        print("OC_BUILD   of which outside %d, inside %d" % (2 * k.inner, 2 * (len(k.quads) - k.inner)))
        op.export_painted(name, root, "The painted brick Victorian, " + {"dentist": "a dentist's", "students": "let to students", "widow": "a widow's"}[st["who"]] +
                          ". One role, `painted`, on one 1024 x 640 image, its walls in their own colour, so a block does not tint it; the rooms are a part of their own, `inside`. "
                          "Same solid shape as kit_victorian_brick, and what stands on the porch roof.")
        mh.far_copy(k, name + "_far", png.replace("_sheet", "_far_sheet"), far_shapes(st))
        op.export_painted(name + "_far", root, "The painted brick Victorian from far off: one surface, its own colours in the picture. No solid shape.")
        oc.reset()


if __name__ == "__main__":
    build(os.environ["OC_ONLY"].split(",") if "OC_ONLY" in os.environ else None)
