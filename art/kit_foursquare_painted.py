"""The painted foursquare: today's `kit_foursquare` (10.5 x 15.7 m, eaves 6.45 m, peak 9.55 m) drawn the painted way, in
three paintings, each with somebody else living in it.

    kit_foursquare_painted      a piano teacher: the porch rail is a keyboard, the beam over it a tune
    kit_foursquare_painted_b    somebody who mends things: wireless sets, clocks, mowers, no two balusters alike, an aerial
    kit_foursquare_painted_c    a new baby and a night shift: half the front painted, a ladder left where it was, foil on
                                one bedroom's glass

Same outside, porch, floor and rooms, and the same solid shape as today's model, which is not changed, with a door leaf
folded back at each doorway. Shapes carry the outline and what sticks out or is touched: roofs, dormer, bay, porch,
piers, rails, steps, chimney. Siding, windows, trim, footings and shingles are painted into one 1024 x 640 image a
painting. Each keeps its own wall colour, near and far, and takes no tint from a block. The rooms are a part of their own
(`inside`), with a little furniture downstairs (nothing upstairs), and each has a far copy, <name>_far. Both have one surface outside.

Run with:  python3 art/build.py kit_foursquare_painted
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import numpy as np
import oc_house as oh
import oc_main_homes as mh
import oc_painter as op
from oc_painter import BRASS, NIGHT, SOOT, STAIN, Sheet, Skin, flip, mix, pane, ramp

NAME = "kit_foursquare_painted"
STYLES = {
    "": dict(who="piano", seed=1915, wall="#aec8d8", trim="#f2ecdc", accent="#2b3a4a", sash="#2f3f50", door="#8c3f34", roof="#585d64", stone="#b2ac9d",
             paper="#dfe3d8", paper2="#b9c6c4", floor="#886643"),
    "_b": dict(who="mender", seed=1912, wall="#c0ba80", trim="#dccfa8", accent="#7a4a2c", sash="#5a3a26", door="#3f6a70", roof="#6e5242", stone="#a59a86",
               paper="#dcc99a", paper2="#c4a86c", floor="#7a5838"),
    "_c": dict(who="baby", seed=1919, wall="#fbe6a0", trim="#f6f2e8", accent="#d8806a", sash="#8a9aa0", door="#4f9a98", roof="#686a66", stone="#b8b0a2",
               paper="#f0e6d0", paper2="#a8cdc4", floor="#94704a", old="#939d96"),
}

# the house, as in kit_foursquare.py
A, T, FLOOR, CEIL, EAVE = 4.60, 0.24, 0.70, 3.40, 6.45
DOOR, BACK = (1.95, 0.575, 2.95), (-2.20, 0.525, 2.85)              # middle, half width, head
PZ, PX = 7.12, 4.67                                                 # the porch's front and side edges
PIERS = (-4.42, -1.75, 0.92, 2.98, 4.42)
RISE = 0.16                                                         # one board


# ------------------------------------------------------------------ painting
def note(r, x, y, s, colour, up=True, flag=False):
    r.fill(colour, r.oval(x, y, s * 0.62, s * 0.45))
    a, d = x + (s * 0.55 if up else -s * 0.55), s * 2.6 * (1 if up else -1)
    r.fill(colour, r.line(a, y, a, y + d, s * 0.20))
    if flag:
        r.fill(colour, r.line(a, y + d, a + s * 0.8, y + d * 0.62, s * 0.28))


def wireless(r, x, y, w, h, wood="#8a5630", dial="#f0c868"):
    """A valve radio, w x h, standing at y."""
    r.fill(mix(wood, "#000000", 0.3), r.box(x, y, x + w, y + h))
    r.fill(wood, r.box(x + 0.012, y + 0.015, x + w - 0.02, y + h - 0.01))
    r.fill("#c8a870", r.box(x + w * 0.10, y + h * 0.22, x + w * 0.56, y + h * 0.84))
    r.shade(r.box(x + w * 0.10, y + h * 0.22, x + w * 0.56, y + h * 0.84) * ((r.X / 0.028) % 1 < 0.45), "#3a2010", 0.7)
    r.fill(dial, r.oval(x + w * 0.77, y + h * 0.62, w * 0.14, h * 0.20))
    for q in (0.68, 0.86):
        r.fill("#2a1a10", r.oval(x + w * q, y + h * 0.24, 0.022, 0.022))


def clock(r, x, y, s, face="#f4ecd4", rim="#6b4529", at=(10, 2)):
    r.fill(rim, r.oval(x, y, s, s))
    r.fill(face, r.oval(x, y, s * 0.80, s * 0.80))
    for h, l in zip(at, (0.45, 0.65)):
        a = math.pi / 2 - h * math.pi / 6
        r.fill("#26231f", r.line(x, y, x + math.cos(a) * s * l, y + math.sin(a) * s * l, max(0.016, s * 0.10)))


def teddy(r, x, y, s, fur="#b07a42"):
    for a, b, q in ((0, 0.30, 0.27), (0, 0.72, 0.21), (-0.17, 0.90, 0.08), (0.17, 0.90, 0.08), (-0.27, 0.38, 0.10), (0.27, 0.38, 0.10), (-0.18, 0.08, 0.11), (0.18, 0.08, 0.11)):
        r.fill(fur, r.oval(x + a * s, y + b * s, q * s, q * s))
    r.fill(mix(fur, "#ffffff", 0.5), r.oval(x, y + 0.28 * s, 0.15 * s, 0.17 * s) + r.oval(x, y + 0.66 * s, 0.10 * s, 0.07 * s))
    for q in (-0.07, 0.07):
        r.fill("#1c1612", r.oval(x + q * s, y + 0.77 * s, 0.028 * s, 0.028 * s))


def mower(r, x, y, s=0.6, colour="#b8402f", k=lambda c: c):
    r.fill(k("#3a3836"), r.line(x - s * 0.15, y + s * 0.30, x - s * 0.95, y + s * 1.05, 0.035))
    r.fill(k("#26231f"), r.line(x - s * 0.88, y + s * 1.05, x - s * 1.04, y + s * 1.05, 0.05))
    r.fill(k(colour), r.poly([(x - s * 0.35, y + s * 0.14), (x + s * 0.45, y + s * 0.14), (x + s * 0.40, y + s * 0.36), (x - s * 0.28, y + s * 0.36)]))
    r.fill(k("#5a5a58"), r.box(x - s * 0.08, y + s * 0.36, x + s * 0.20, y + s * 0.56))
    for q in (-0.30, 0.38):
        r.fill(k("#1e1c1a"), r.oval(x + q * s, y + s * 0.13, s * 0.14, s * 0.14))
        r.fill(k("#b8b4a8"), r.oval(x + q * s, y + s * 0.13, s * 0.06, s * 0.06))


def mobile(r, x, y1, s):
    """Stars and a moon on strings, over a cot."""
    r.fill("#6b5a48", r.line(x - s, y1 - 0.16, x + s, y1 - 0.12, 0.022) + r.line(x, y1, x, y1 - 0.14, 0.014))
    for q, l, c in ((-0.95, 0.30, "#e8b83a"), (-0.35, 0.46, "#d8806a"), (0.30, 0.34, "#6fb0a8"), (0.92, 0.42, "#e8b83a")):
        r.fill("#6b5a48", r.line(x + q * s, y1 - 0.14, x + q * s, y1 - l, 0.012))
        for j in range(3):
            t = j * math.pi / 3
            r.fill(c, r.line(x + q * s - math.cos(t) * 0.075, y1 - l - 0.06 - math.sin(t) * 0.075, x + q * s + math.cos(t) * 0.075, y1 - l - 0.06 + math.sin(t) * 0.075, 0.042))


def blind(r, a, b0, b, b1, cloth, down):
    y = b1 - (b1 - b0) * down
    r.fill(cloth, r.box(a, y, b, b1))
    r.shade(r.box(a, y, b, b1) * (0.5 + 0.5 * np.sin(r.X * 34)), SOOT, 0.14)
    r.fill(mix(cloth, "#6b4a1c", 0.45), r.box(a, y, b, y + 0.045))
    r.fill("#f0e0b0", r.oval((a + b) / 2, y - 0.05, 0.02, 0.03))


def dressed(st, n):
    """What hangs and stands behind window n's glass: 0 to 6 small ones, "parlour" and "bay"."""
    who = st["who"]

    def dress(r, i, a, b0, b, b1):
        x, w = (a + b) / 2, b - a
        warm = {"piano": {"parlour": 0.75, 3: 0.7, "bay": 0.4}, "mender": {"parlour": 0.4, 2: 0.8, "bay": 0.6}, "baby": {2: 0.8, "parlour": 0.5, "bay": 0.2}}[who].get(n, 0.0)
        pane(r, a, b0, b, b1, seed_x=i * 1.9 + (n if isinstance(n, int) else 9) * 2.3, warm=warm, lights=not (who == "baby" and n in (0, 1)))
        if who == "piano":
            lace = dict(sheer=True)
            if n == "parlour":
                r.fill("#2a1a14", r.box(a if i else a + 0.22, b0, b - 0.22 if i else b, b0 + 0.62))    # an upright, across both lights
                r.fill("#54301e", r.box(a if i else a + 0.22, b0 + 0.52, b - 0.22 if i else b, b0 + 0.62))
                r.fill("#f6f0e0", r.box(a if i else a + 0.30, b0 + 0.18, b - 0.30 if i else b, b0 + 0.27))
                r.fill("#1c1614", r.box(a if i else a + 0.30, b0 + 0.22, b - 0.30 if i else b, b0 + 0.27) * ((r.X / 0.075) % 1 < 0.45))
                if i:
                    mh.lamp(r, a + w * 0.45, b0 + 0.62, 0.46)
                else:
                    r.fill("#f6f0e0", r.poly([(x - 0.02, b0 + 0.62), (x + 0.36, b0 + 0.62), (x + 0.34, b0 + 0.92), (x + 0.02, b0 + 0.92)]))
                    for j in range(3):
                        r.fill("#26231f", r.box(x + 0.05, b0 + 0.68 + j * 0.075, x + 0.31, b0 + 0.695 + j * 0.075))
                    r.fill("#8a5630", r.poly([(a + 0.30, b0 + 0.62), (a + 0.48, b0 + 0.62), (a + 0.42, b0 + 0.95), (a + 0.36, b0 + 0.95)]))      # the metronome
                    r.fill("#e8c25e", r.line(a + 0.39, b0 + 0.66, a + 0.46, b0 + 0.98, 0.018))
                m0, m1 = (a, a + w * 0.24) if i == 0 else (b - w * 0.24, b)
                m = r.box(m0, b0, m1, b1)
                r.fill("#8c3f34", m, 0.95)
                r.shade(m * (0.5 + 0.5 * np.sin(r.X * 40)), "#2a0e0a", 0.4)
                r.fill("#8c3f34", r.box(a, b1 - 0.16, b, b1))
                r.shade(r.box(a, b1 - 0.19, b, b1 - 0.16), NIGHT, 0.5)
            elif n == "bay":
                if i == 1:                                                      # a gramophone's horn
                    r.fill("#6b4529", r.box(x - 0.17, b0, x + 0.17, b0 + 0.22))
                    r.fill(BRASS, r.line(x + 0.08, b0 + 0.22, x - 0.02, b0 + 0.52, 0.05))
                    r.fill(BRASS, r.oval(x - 0.04, b0 + 0.68, 0.24, 0.23))
                    r.fill("#6b4a1c", r.oval(x - 0.05, b0 + 0.69, 0.13, 0.13))
                    r.fill("#f0d690", r.oval(x - 0.13, b0 + 0.78, 0.05, 0.04))
                else:
                    mh.pot(r, x, b0, 0.26, clay="#4f7f86", leaf="#4f8a48", seed=i)
                r.fill("#fffaf0", r.box(a, b1 - 0.24, b, b1), 0.8)
                r.shade(r.box(a, b1 - 0.24, b, b1) * (0.5 + 0.5 * np.sin(r.X * 42)), "#7d7466", 0.3)
            elif n == 4:                                                        # last week's pieces taped up, for the neighbours
                for j, (q, h) in enumerate(((0.10, 0.12), (0.50, 0.30), (0.16, 0.74), (0.54, 0.84))):
                    r.fill("#f4eedc", r.box(a + q * w, b0 + h, a + q * w + 0.32, b0 + h + 0.42))
                    for l in range(4):
                        r.fill("#4a4640", r.box(a + q * w + 0.03, b0 + h + 0.07 + l * 0.085, a + q * w + 0.29, b0 + h + 0.08 + l * 0.085))
                    r.fill("#26231f", r.oval(a + q * w + 0.10, b0 + h + 0.18, 0.026, 0.020) + r.oval(a + q * w + 0.21, b0 + h + 0.27, 0.026, 0.020))
            elif n == 2:                                                        # a fiddle hung in the window
                mh.drapes(r, a, b0, b, b1, "#f4ecdc", back=0.16, **lace)
                r.fill("#a8582a", r.oval(x, b0 + 0.36, 0.15, 0.14) + r.oval(x, b0 + 0.60, 0.12, 0.12))
                r.fill("#a8582a", r.box(x - 0.09, b0 + 0.36, x + 0.09, b0 + 0.6))
                r.fill("#26180f", r.box(x - 0.020, b0 + 0.42, x + 0.020, b0 + 1.06))
                r.fill("#e8d8b0", r.line(x + 0.24, b0 + 0.18, x + 0.30, b0 + 1.02, 0.018))
            else:
                mh.drapes(r, a, b0, b, b1, "#f4ecdc" if n in (0, 3, 6) else "#8c3f34", back=(0.18, 0.24, 0, 0.26, 0, 0.32, 0.22)[n], sheer=n in (0, 3, 6))
                if n == 0:
                    mh.cat(r, x + 0.06, b0, 0.46, fur="#3a3634")
                elif n == 1:                                                    # somebody great, in plaster
                    r.fill("#e8e4da", r.box(x - 0.13, b0, x + 0.13, b0 + 0.10) + r.poly([(x - 0.20, b0 + 0.10), (x + 0.20, b0 + 0.10), (x + 0.09, b0 + 0.30), (x - 0.09, b0 + 0.30)]))
                    r.fill("#e8e4da", r.oval(x, b0 + 0.42, 0.11, 0.15) + r.oval(x - 0.10, b0 + 0.46, 0.07, 0.10) + r.oval(x + 0.10, b0 + 0.46, 0.07, 0.10) + r.oval(x, b0 + 0.55, 0.12, 0.07))
                    r.shade(r.box(x + 0.03, b0, x + 0.25, b0 + 0.62) * r.oval(x, b0 + 0.32, 0.2, 0.32), "#6a6a70", 0.45)
                elif n == 3:
                    mh.lamp(r, x, b0, 0.56)
                elif n == 6:
                    mh.pot(r, x, b0, 0.24, bloom="#e87a9a", seed=6)
        elif who == "mender":
            if n == "parlour":                                                  # the window is the shop
                for y in (b0, b0 + 0.46, b0 + 0.92):
                    r.fill("#6a4a2c", r.box(a, y - 0.025, b, y + 0.02))
                k = i * 5
                for j, y in enumerate((b0 + 0.02, b0 + 0.48, b0 + 0.94)):
                    for q in range(3):
                        c, z = a + 0.05 + q * w / 3.05, (k + j * 3 + q) % 7
                        if z in (0, 3, 6):
                            wireless(r, c, y, 0.27, 0.25 + 0.05 * (z == 3), ("#8a5630", "#a8402f", "#e0d8c0")[z // 3])
                        elif z in (1, 5):
                            clock(r, c + 0.13, y + 0.15, 0.13, rim=("#6b4529", "#3f6a70")[z == 5], at=((10, 2), (4, 7))[z == 5])
                        elif z == 2:                                            # a television, going
                            r.fill("#4a3a2c", r.box(c, y, c + 0.29, y + 0.29))
                            r.fill("#a8dce8", r.box(c + 0.03, y + 0.05, c + 0.22, y + 0.25))
                            r.fill("#5a7a88", r.poly([(c + 0.03, y + 0.05), (c + 0.22, y + 0.05), (c + 0.12, y + 0.17)]))
                        else:                                                   # a toaster
                            r.fill("#c4c8c8", r.box(c + 0.02, y, c + 0.25, y + 0.17))
                            r.fill("#b88a4a", r.box(c + 0.07, y + 0.15, c + 0.19, y + 0.22))
                            r.light(r.box(c + 0.04, y + 0.11, c + 0.23, y + 0.14), "#ffffff", 0.8)
            elif n == "bay" or n == 0:
                k = i if n == "bay" else 4
                for j in range(6):                                              # clocks, none of them agreeing
                    clock(r, a + w * (0.28 + 0.46 * (j % 2)), b0 + 0.18 + j * 0.205, 0.125 + 0.03 * ((j + k) % 3), rim=("#6b4529", "#3f6a70", BRASS, "#a8402f")[(j + k) % 4], at=((j * 5 + k * 3) % 12, (j * 7 + k) % 12))
            elif n == 1:                                                        # jars of screws, sorted
                for y in (b0, b0 + 0.36, b0 + 0.72):
                    r.fill("#6a4a2c", r.box(a, y - 0.02, b, y + 0.02))
                    for j in range(5):
                        c = a + 0.12 + j * w * 0.205
                        r.fill("#b8c8c4", r.box(c - 0.065, y + 0.02, c + 0.065, y + 0.20))
                        r.fill(("#8a8a84", "#b8863c", "#6a4a34", "#a8a8a0", "#a86a3a")[(j + int(y * 9)) % 5], r.box(c - 0.055, y + 0.03, c + 0.055, y + 0.12 + 0.04 * (j % 2)))
                        r.fill("#a8402f", r.box(c - 0.065, y + 0.19, c + 0.065, y + 0.23))
            elif n == 2:                                                        # the bench lamp, still on
                r.fill("#3a3a3c", r.line(x + 0.26, b0, x + 0.18, b0 + 0.56, 0.03) + r.line(x + 0.18, b0 + 0.56, x - 0.10, b0 + 0.80, 0.03))
                r.fill("#ffe6a0", r.poly([(x - 0.12, b0 + 0.72), (x - 0.42, b0), (x + 0.22, b0)]), 0.5)
                r.fill("#3f6a70", r.poly([(x - 0.25, b0 + 0.68), (x - 0.02, b0 + 0.64), (x - 0.02, b0 + 0.82), (x - 0.12, b0 + 0.88)]))
                wireless(r, x - 0.36, b0, 0.40, 0.26, "#a8402f")
            elif n == 3:                                                        # two fans
                for q, y, s in ((-0.16, b0 + 0.30, 0.24), (0.20, b0 + 0.84, 0.20)):
                    r.fill("#5a6a6c", r.box(x + q - 0.03, b0 if q < 0 else y - 0.34, x + q + 0.03, y))
                    r.fill("#b8c0c0", r.oval(x + q, y, s, s))
                    r.fill("#23282c", r.oval(x + q, y, s * 0.88, s * 0.88))
                    for t in range(3):
                        t = t * 2.1 + q
                        r.fill("#9ab0b0", r.line(x + q, y, x + q + math.cos(t) * s * 0.7, y + math.sin(t) * s * 0.7, s * 0.42))
                    r.fill("#c4a040", r.oval(x + q, y, s * 0.2, s * 0.2))
            else:
                blind(r, a, b0, b, b1, "#d2b87a", (0.35, 0.62, 0.45)[n - 4])
                if n == 6:
                    op.cooler(r, a + 0.12, b0 - 0.03, 0.60, 0.34)
        else:
            if n == "parlour":                                                  # balloons, a week old
                mh.drapes(r, a, b0, b, b1, "#8fc4bc", back=0.17, tie=False)
                for j in range(3):
                    c, (q, y) = ("#e8b83a", "#d8806a", "#f0ece0", "#6fb0c8", "#e8b83a", "#d8806a")[j + i * 3], ((-0.22, 0.95), (0.05, 1.10), (0.24, 0.86))[j]
                    r.fill("#d8d0c0", r.line(x + q, b0 + y - 0.12, x + 0.02, b0 + 0.10, 0.010))
                    r.fill(c, r.oval(x + q, b0 + y, 0.115, 0.15))
                    r.light(r.oval(x + q - 0.035, b0 + y + 0.05, 0.03, 0.045), "#ffffff", 0.7)
                if i == 0:
                    teddy(r, x - 0.04, b0, 0.52)
                else:                                                           # nappies, a tower of them
                    for j in range(5):
                        r.fill(("#f4f2ea", "#dfe8e6")[j % 2], r.box(x - 0.18 + 0.012 * (j % 3), b0 + j * 0.085, x + 0.20 + 0.012 * (j % 3), b0 + j * 0.085 + 0.078))
            elif n == "bay":
                r.fill("#8fc4bc", r.box(a, b0, b, b0 + 0.55), 0.92)              # half curtains, and a stripe of ducks
                r.shade(r.box(a, b0, b, b0 + 0.55) * (0.5 + 0.5 * np.sin(r.X * 36)), "#2a5a54", 0.35)
                for j in range(3):
                    c, y = a + w * (0.2 + 0.3 * j), b0 + 0.60
                    r.fill("#e8b83a", r.oval(c, y + 0.06, 0.085, 0.055) + r.oval(c + 0.06, y + 0.15, 0.045, 0.045))
                    r.fill("#d8643a", r.box(c + 0.095, y + 0.135, c + 0.135, y + 0.155))
            elif n in (0, 1):
                mh.foil(r, a, b0, b, b1)
                if n == 0:
                    mh.card(r, a + 0.08, b0 + 0.12, b - 0.08, b0 + 0.56, "DAY/SLEEPER", paper="#f6efdc", ink="#b03024", lines=0.66)
            elif n == 2:
                mh.drapes(r, a, b0, b, b1, "#8fb0cc", back=0.15, tie=False)
                mobile(r, x, b1, 0.26)
                r.fill("#f0ece0", r.box(x - 0.30, b0, x + 0.30, b0 + 0.34))       # the cot
                r.shade(r.box(x - 0.27, b0, x + 0.27, b0 + 0.30) * ((r.X / 0.075) % 1 < 0.5), "#5a5a60", 0.6)
            elif n == 3:
                mh.drapes(r, a, b0, b, b1, "#f4ecdc", back=0.2, sheer=True)
                teddy(r, x, b0, 0.60, "#c8a070")
            elif n == 4:                                                        # moons on the curtain
                r.fill("#3f5a86", r.box(a, b0 + 0.10, b, b1), 0.95)
                r.shade(r.box(a, b0 + 0.10, b, b1) * (0.5 + 0.5 * np.sin(r.X * 30)), "#101a30", 0.4)
                for j in range(8):
                    c, y = a + w * (0.2 + 0.3 * (j % 3)), b0 + 0.28 + 0.30 * (j // 3) + 0.10 * (j % 2)
                    r.fill("#f0dc90", r.oval(c, y, 0.052, 0.058))
                    r.fill("#3f5a86", r.oval(c + 0.03, y + 0.01, 0.044, 0.050))
            elif n == 5:
                blind(r, a, b0, b, b1, "#e8dcc0", 0.58)
            else:                                                               # bottles, drying
                mh.drapes(r, a, b0, b, b1, "#8fc4bc", back=0.16)
                for j in range(5):
                    c = a + w * (0.2 + 0.15 * j)
                    r.fill("#e4ecec", r.box(c - 0.045, b0, c + 0.045, b0 + 0.20))
                    r.fill(("#d8806a", "#6fb0a8")[j % 2], r.box(c - 0.045, b0 + 0.20, c + 0.045, b0 + 0.24) + r.oval(c, b0 + 0.26, 0.024, 0.04))
    return dress


def window(r, st, n, lights=1):
    """A window with its flat board trim, out to the edges: sill 0.11, jambs 0.12, head 0.15."""
    r.fill(st["trim"])
    r.mottle(0.4, 0.8, 0.04)
    x1, y1 = r.mw - 0.12, r.mh - 0.15
    mh.sashes(r, st, 0.12, 0.11, x1, y1, lights, dressed(st, n))
    for a, b in ((0, 0.12), (x1, r.mw)):
        r.raised(a, 0.11, b, y1, 0.018, dark="#7a6a52")
    r.raised(0, y1, r.mw, r.mh, 0.022, dark="#7a6a52")
    r.shade(r.box(0, y1 - 0.02, r.mw, y1), NIGHT, 0.4)
    r.light(r.box(0, 0.085, r.mw, 0.11), "#fffdf0", 0.6)
    r.shade(r.box(0, 0, r.mw, 0.035), SOOT, 0.6)
    r.shade(ramp(r.noise(0.16, 0.5, 2), 0.6, 0.85) * r.box(0, 0, r.mw, 0.5), STAIN, 0.2)


def footing(r, st, where):
    """Limestone under the house and the porch, 0.74 high, and what is up against it."""
    op.stone(r, st["stone"], h=0.22, w=0.50, vary=0.05, chance=0.6)
    r.shade(1 - ramp(r.Y, 0.0, 0.42), "#5a5638", 0.5)
    if where == "side":
        r.fill(st["trim"], r.box(1.75, 0.18, 2.77, 0.60))                       # a cellar window
        r.fill("#22303a", r.box(1.83, 0.24, 2.69, 0.54))
        r.light(r.line(1.95, 0.24, 2.20, 0.54, 0.06), "#cfe6e6", 0.4)
        r.fill(st["trim"], r.box(2.24, 0.24, 2.28, 0.54))
    elif st["who"] == "piano":                                                  # hydrangeas
        for i in range(int(r.mw / 0.62)):
            mh.bush(r, 0.36 + i * 0.62, 0.25, 0.32, 0.26, "#5d8a45", bloom=("#7a9ad8", "#c08ad0", "#e8e4f4")[i % 3], seed=i)
    elif st["who"] == "mender":                                                 # the ones waiting to be fetched
        cs = ("#b8402f", "#3f7a4a", "#d8a030", "#3f6a90")
        for i in range(max(1, int(r.mw / 1.25))):
            mower(r, 0.95 + i * 1.25, 0.02, 0.60, cs[i % 4])
    else:                                                                       # tins of paint, a roller tray, the cloth
        r.fill("#ddd6c4", r.poly([(0, 0), (r.mw, 0), (r.mw, 0.05), (r.mw * 0.6, 0.09), (r.mw * 0.3, 0.05), (0, 0.10)]))
        for i in range(max(2, int(r.mw / 1.1))):
            x, c = 0.35 + i * 0.95 + 0.12 * (i % 2), (st["wall"], "#d8806a", st["wall"], "#6fb0a8")[i % 4]
            for j in range(1 + (i % 3 == 1)):
                y = 0.03 + j * 0.27
                r.fill("#b8b8b4", r.box(x, y, x + 0.25, y + 0.26))
                r.fill(c, r.box(x, y + 0.06, x + 0.25, y + 0.18))
                r.fill(c, r.oval(x + 0.125, y + 0.255, 0.125, 0.025))
                r.drip(x + 0.17, y + 0.25, 0.16, 0.05, c, 0.9)
                r.shade(r.box(x + 0.18, y, x + 0.25, y + 0.26), SOOT, 0.5)
        if r.mw > 3:
            r.fill("#a8a49a", r.line(3.05, 0.05, 3.85, 0.58, 0.035))
            r.fill(st["wall"], r.line(3.80, 0.42, 3.98, 0.70, 0.11))
    r.fill(mix(st["stone"], "#ffffff", 0.2) if where == "side" else "#8a7f70", r.box(0, 0.63, r.mw, r.mh))
    r.shade(r.box(0, 0.58, r.mw, 0.63), NIGHT, 0.5)


def rail(r, st):
    """The porch railing, 2.67 x 0.92: hand rail, foot rail, and between them whatever this house has."""
    trim, dark = st["trim"], "#2e2a26"
    r.fill(trim)
    if st["who"] == "piano":                                                    # fifty-two white keys, painted one wet weekend
        r.fill("#f8f4e6", r.box(0, 0.16, r.mw, 0.80))
        n = 21
        for i in range(n + 1):
            r.fill("#3a3836", r.box(i * r.mw / n - 0.007, 0.16, i * r.mw / n + 0.007, 0.80))
            if i % 7 not in (0, 3):
                r.fill("#1c1a1c", r.box(i * r.mw / n - 0.034, 0.40, i * r.mw / n + 0.034, 0.80))
                r.light(r.box(i * r.mw / n - 0.026, 0.43, i * r.mw / n - 0.012, 0.78), "#ffffff", 0.35)
        r.shade(r.box(0, 0.16, r.mw, 0.20), SOOT, 0.4)
    else:
        r.fill(dark, r.box(0, 0.16, r.mw, 0.80))
        r.fill("#4d4a3c", r.box(0, 0.16, r.mw, 0.40) * r.noise(0.3, 0.15), 0.6)
        n = 13
        for i in range(n):
            c, half, col = (i + 0.5) * r.mw / n, 0.036, trim
            if st["who"] == "mender":                                           # each one replaced as it went, with what there was
                kind = (i * 5) % 7
                col = (trim, "#a8743f", trim, "#3f6a70", "#b8b4a8", trim, "#a8402f")[kind]
                if kind == 1:
                    half = 0.030 + 0.028 * np.abs(np.sin((r.Y - 0.16) / 0.64 * math.pi * 3))
                elif kind == 4:
                    half = 0.020                                                # a length of pipe
                elif kind == 6:
                    half = 0.030 + 0.05 * (np.abs(r.Y - 0.66) < 0.06)            # a spade
            m = r.box(0, 0.16, r.mw, 0.80) * (np.abs(r.X - c) < half)
            r.fill(col, m)
            r.shade(m * (r.X > c + 0.012), STAIN, 0.4)
    r.shade(r.box(0, 0.74, r.mw, 0.80), NIGHT, 0.4)
    r.light(r.box(0, 0.88, r.mw, 0.92), "#fffdf0", 0.5)
    r.shade(r.box(0, 0, r.mw, 0.05), SOOT, 0.6)
    r.fill("#a3937c", ramp(r.noise(0.16, 0.15, 2), 0.74, 0.9) * r.box(0, 0.80, r.mw, 0.92), 0.4)
    if st["who"] == "baby":                                                     # very small washing
        for x, c, kind in ((0.30, "#f4f0e6", 0), (0.72, "#8fc4bc", 1), (1.10, "#e8b83a", 0), (1.62, "#f4f0e6", 2), (2.05, "#d8806a", 1), (2.40, "#8fb0cc", 0)):
            if kind == 0:                                                       # a vest
                m = r.poly([(x - 0.11, 0.90), (x + 0.11, 0.90), (x + 0.11, 0.56), (x + 0.04, 0.50), (x - 0.04, 0.50), (x - 0.11, 0.56)])
            elif kind == 1:                                                     # a romper: two legs
                m = r.box(x - 0.10, 0.60, x + 0.10, 0.90) + r.box(x - 0.10, 0.42, x - 0.02, 0.62) + r.box(x + 0.02, 0.42, x + 0.10, 0.62)
            else:                                                               # a blanket
                m = r.box(x - 0.20, 0.36, x + 0.17, 0.92)
            m = np.clip(m, 0, 1)
            r.shade(np.roll(m, 3, 1), NIGHT, 0.5)
            r.fill(c, m)
            r.shade(m * (0.5 + 0.5 * np.sin(r.X * 60)), SOOT, 0.2)
            if kind == 2:
                r.fill("#d8806a", m * (((r.X / 0.09) % 1 < 0.35) | ((r.Y / 0.09) % 1 < 0.35)), 0.6)


def beam(r, st):
    """The board over the porch, its whole front, 9.32 x 0.30."""
    r.fill(st["trim"])
    if st["who"] == "piano":                                                    # five lines and a tune anyone here can hum
        for j in range(5):
            r.fill("#4a4640", r.box(0.1, 0.05 + j * 0.046, 9.22, 0.062 + j * 0.046))
        tune = (0, 0, 4, 4, 5, 5, 4, None, 3, 3, 2, 2, 1, 1, 0, None, 4, 4, 3, 3, 2, 2, 1, None)
        for i in range(24):
            if tune[i] is None:
                r.fill("#4a4640", r.box(0.80 + i * 0.35, 0.05, 0.815 + i * 0.35, 0.245))
                continue
            y = 0.05 + tune[i] * 0.026 + (0.0 if tune[i] < 3 else 0.012)
            note(r, 0.80 + i * 0.35, y + 0.012, 0.064, "#1c1a1c", up=tune[i] < 4, flag=i % 5 == 3)
        r.fill("#1c1a1c", r.oval(0.32, 0.12, 0.065, 0.055) - r.oval(0.32, 0.12, 0.035, 0.028))
        r.fill("#1c1a1c", r.line(0.34, 0.01, 0.31, 0.28, 0.022) + r.line(0.31, 0.28, 0.38, 0.22, 0.022) + r.line(0.38, 0.22, 0.27, 0.12, 0.022))
    elif st["who"] == "mender":
        r.fill(st["accent"], r.box(0.05, 0.03, 9.27, 0.27))
        r.mottle(0.8, 0.2, 0.10)
        r.letters("IF ITS BROKE BRING IT IN", 4.66, 0.075, 0.15, "#f2e2b4", thick=0.25, thin=0.15, gap=0.55, squeeze=1.45, serif=False, wobble=0.03, shade="#3a2010", shade_off=(0.08, -0.08))
    else:                                                                       # bunting
        for i in range(31):
            x = 0.16 + i * 0.30
            y = 0.28 - 0.03 * math.sin((i % 6) / 6 * math.pi)
            r.shade(r.poly([(x - 0.10, y - 0.01), (x + 0.13, y - 0.01), (x + 0.015, y - 0.25)]), NIGHT, 0.3)
            r.fill(("#d8806a", "#8fc4bc", "#e8b83a", "#8fb0cc")[i % 4], r.poly([(x - 0.115, y), (x + 0.115, y), (x, y - 0.235)]))
        r.fill("#f8f4ea", r.box(0, 0.268, r.mw, 0.282))
    r.light(r.box(0, 0.285, r.mw, 0.30), "#fffdf0", 0.5)
    r.shade(r.box(0, 0, r.mw, 0.02), NIGHT, 0.5)


def pier(r, st):
    """A square porch pier, wider at the foot, any side: 0.32 x 2.35."""
    r.fill(st["trim"])
    r.raised(0.035, 0.06, r.mw - 0.035, 0.76, 0.02, sunk=True)
    r.fill(mix(st["trim"], "#ffffff", 0.25), r.box(0, 0.80, r.mw, 0.87))
    r.shade(r.box(0, 0.77, r.mw, 0.80) + r.box(0, 0.87, r.mw, 0.885), NIGHT, 0.45)
    r.raised(0.07, 0.96, r.mw - 0.07, 2.06, 0.016, sunk=True)
    r.fill(st["accent"], r.box(0, 2.15, r.mw, 2.19))
    r.shade(r.box(0, 2.11, r.mw, 2.15), NIGHT, 0.45)
    r.shade(r.box(r.mw * 0.86, 0, r.mw, r.mh), STAIN, 0.35)
    r.shade(r.box(0, 0, r.mw, 0.12), SOOT, 0.55)


def porch_wall(r, st):
    """The wall right of the door, 1.80 x 2.24, over the rail's height: its boards are the wall's own."""
    op.siding(r, "wall", board=RISE, worn=0.45)
    r.wash(st["wall"])
    k = lambda c: c
    if st["who"] == "piano":                                                    # hooks, and what was left on them
        r.fill(k("#4a3426"), r.box(0.10, 1.84, 1.70, 1.92))
        r.shade(r.box(0.10, 1.80, 1.70, 1.84), NIGHT, 0.4)
        r.fill(k("#26201e"), r.oval(0.40, 1.10, 0.17, 0.20) + r.oval(0.40, 1.38, 0.13, 0.16) + r.box(0.34, 1.40, 0.46, 1.82))         # a fiddle's case
        r.fill(k("#6a4a34"), r.oval(0.40, 1.10, 0.13, 0.16))
        r.fill(k("#26201e"), r.oval(0.40, 1.10, 0.115, 0.145))
        r.fill(k("#5a2a28"), r.poly([(0.72, 0.98), (1.08, 0.98), (1.02, 1.62), (0.78, 1.62)]))                                        # a satchel
        r.fill(k("#7a3a34"), r.box(0.74, 1.34, 1.06, 1.60))
        r.fill(k("#3a2018"), r.line(0.80, 1.60, 0.90, 1.84, 0.025) + r.line(1.00, 1.60, 0.90, 1.84, 0.025))
        r.fill(k("#2f4038"), r.poly([(1.30, 1.84), (1.44, 1.84), (1.60, 0.96), (1.18, 0.96)]))                                       # a small coat
    elif st["who"] == "mender":                                                 # pegs, and an outline for each tool
        r.fill(k("#8a6a40"), r.box(0.10, 0.98, 1.70, 2.02))
        r.shade(r.box(0.10, 0.94, 1.70, 0.98) + r.box(1.66, 0.98, 1.70, 2.02), NIGHT, 0.4)
        r.fill(k("#6a4c2c"), r.box(0.12, 1.00, 1.66, 2.00) * ((r.X / 0.08) % 1 < 0.2) * ((r.Y / 0.08) % 1 < 0.2))
        d, w = k("#3a3836"), k("#a8402f")
        for x, l in ((0.25, 0.44), (0.38, 0.38), (0.50, 0.32), (0.61, 0.26)):       # spanners by size
            r.fill(d, r.line(x, 1.92 - l, x, 1.90, 0.030) + r.oval(x, 1.91, 0.038, 0.038) + r.oval(x, 1.91 - l, 0.038, 0.038))
        r.fill(w, r.line(0.86, 1.32, 0.86, 1.72, 0.045))
        r.fill(d, r.box(0.74, 1.72, 0.98, 1.82))
        r.fill(d, r.poly([(1.10, 1.86), (1.58, 1.80), (1.58, 1.74), (1.10, 1.68)]))                                                  # a saw
        r.fill(w, r.oval(1.13, 1.77, 0.07, 0.09))
        for i in range(4):
            r.fill(w, r.line(1.14 + i * 0.14, 1.46, 1.14 + i * 0.14, 1.58, 0.045))
            r.fill(d, r.line(1.14 + i * 0.14, 1.20, 1.14 + i * 0.14, 1.46, 0.020))
        r.fill(k("#6a4a2c"), r.box(0.16, 1.12, 0.70, 1.18))                                                                          # tins on a shelf
        for i in range(4):
            r.fill(k(("#7a4a2c", "#3f5a58", "#8a8240", "#6a3a30")[i]), r.box(0.19 + i * 0.125, 1.18, 0.29 + i * 0.125, 1.31))
    else:                                                                       # a pram, and the bicycle nobody has had time for
        n = k("#2a3a58")
        r.fill(n, r.poly([(0.52, 0.72), (1.30, 0.72), (1.18, 0.42), (0.66, 0.42)]))
        r.fill(n, r.oval(0.78, 0.74, 0.36, 0.40) * (r.Y > 0.72) * (r.X < 0.92))
        r.fill(k("#5a6a80"), r.line(0.62, 0.74, 0.78, 1.12, 0.018) + r.line(0.50, 0.74, 0.46, 0.92, 0.018))
        r.fill(k("#6a6a68"), r.line(1.28, 0.70, 1.52, 1.02, 0.03))
        for x in (0.70, 1.16):
            r.fill(k("#26231f"), r.oval(x, 0.20, 0.20, 0.20) - r.oval(x, 0.20, 0.165, 0.165))
            for t in range(4):
                r.fill(k("#5a5854"), r.line(x - 0.17 * math.cos(t * 0.8), 0.20 - 0.17 * math.sin(t * 0.8), x + 0.17 * math.cos(t * 0.8), 0.20 + 0.17 * math.sin(t * 0.8), 0.012))
        r.fill(k("#6a5236"), r.line(0.66, 0.42, 0.80, 0.28, 0.02) + r.line(1.18, 0.42, 1.04, 0.28, 0.02))


def notice(r, st):
    """By the door: 0.62 x 0.44, or a row of trial squares of paint."""
    if st["who"] == "piano":
        mh.card(r, 0, 0, r.mw, r.mh, "PIANO/LESSONS", paper="#1f2a36", ink="#f0dfae", lines=0.62, serif=True)
        r.fill("#dfb565", np.maximum(r.box(0.015, 0.015, r.mw - 0.015, r.mh - 0.015) - r.box(0.027, 0.027, r.mw - 0.027, r.mh - 0.027), 0))
    elif st["who"] == "mender":
        mh.card(r, 0, 0, r.mw, r.mh, "KNOCK/LOUDER", paper="#e8d9a8", ink="#7a2a1c", lines=0.60, wobble=0.04)
    else:
        mh.card(r, 0, 0, r.mw, r.mh, "SHH/BABY", paper="#fbf5e6", ink="#c0583f", lines=0.62, wobble=0.04)


def way_in(r, st):
    """The board over the front door, 1.49 x 0.24."""
    r.fill(st["trim"])
    r.raised(0, 0, r.mw, r.mh, 0.025, dark="#7a6a52")
    r.letters({"piano": "72", "mender": "118", "baby": "45"}[st["who"]], r.mw / 2, 0.05, 0.13, st["accent"], thick=0.22, thin=0.14, serif=False)


def dormer(r, st):
    """The attic dormer's front, 2.65 x 0.68."""
    r.fill(st["trim"])
    for i, x in enumerate((0.18, 1.41)):
        r.fill(st["sash"], r.box(x, 0.10, x + 1.06, 0.60))
        for j in range(2):
            a = x + 0.05 + j * 0.51
            pane(r, a, 0.14, a + 0.45, 0.56, seed_x=i * 3 + j, warm=0.6 if st["who"] == "mender" and i else 0)
            if st["who"] == "baby":
                r.fill("#8fb0cc", r.box(a, 0.14, a + 0.14, 0.56) + r.box(a + 0.31, 0.14, a + 0.45, 0.56), 0.9)
        r.shade(r.box(x, 0.46, x + 1.06, 0.60), NIGHT, 0.55)
    r.shade(r.box(0, 0.62, r.mw, 0.68), NIGHT, 0.5)


def soffit(r, st):
    """Under the eaves, 4.6 x 0.62: rafter tails and the boards between."""
    r.fill(mix(st["trim"], "#8a8272", 0.25))
    for y in np.arange(0.10, 0.62, 0.10):
        r.shade(r.box(0, y - 0.008, r.mw, y + 0.004), SOOT, 0.6)
    for i in range(8):
        x = 0.2875 + i * 0.575
        r.shade(r.box(x + 0.04, 0, x + 0.12, r.mh), NIGHT, 0.45)
        r.fill(st["trim"], r.box(x - 0.045, 0, x + 0.045, r.mh))
        r.fill(st["accent"], r.box(x - 0.045, r.mh - 0.06, x + 0.045, r.mh))
    r.shade(1 - ramp(r.Y, 0.0, 0.5), NIGHT, 0.5)


def board(r, st):
    """A plain trim board, 4.6 x 0.20: eaves, frieze, storey band."""
    r.fill(st["trim"])
    r.light(r.box(0, 0.165, r.mw, 0.20), "#fffdf0", 0.6)
    r.shade(r.box(0, 0, r.mw, 0.035), SOOT, 0.6)
    r.shade(ramp(r.noise(0.12, 0.4, 2), 0.62, 0.85), STAIN, 0.28)


def ladder(r, st):
    """Where the new paint stops, 1.12 x 2.40: boards of the old colour, wet edges of the new, and the ladder."""
    op.siding(r, "wall", board=RISE, worn=0.45)
    r.wash(st["wall"])
    k = lambda c: c
    old = np.zeros((r.ny, r.nx), np.float32)
    for i in range(int(r.mh / RISE) + 1):                                         # each board painted as far as an arm goes
        edge = 0.46 + 0.32 * math.sin(i * 2.3) + 0.10 * math.sin(i * 5.1) + (0.4 if i > 11 else 0)
        old += r.box(edge, i * RISE, r.mw, (i + 1) * RISE) * (r.X + 0.05 * np.sin(r.Y * 190 + i) > edge)
    r.px[:] = r.px * (1 - old[..., None]) + r.px * op.rgb(mh.untint(st["old"], st["wall"])) * old[..., None]
    w, d = k("#a8743a"), k("#5a3a1c")
    for x in (0.36, 0.78):
        r.shade(r.box(x + 0.04, 0, x + 0.10, r.mh), NIGHT, 0.45)
        r.fill(w, r.box(x - 0.028, 0, x + 0.028, r.mh))
        r.fill(d, r.box(x + 0.012, 0, x + 0.028, r.mh))
    for y in np.arange(0.18, r.mh, 0.29):
        r.shade(r.box(0.36, y - 0.055, 0.78, y - 0.02), NIGHT, 0.4)
        r.fill(w, r.box(0.36, y - 0.02, 0.78, y + 0.02))
    r.fill(k("#6a6c6c"), r.box(0.46, 1.36, 0.66, 1.56))                          # the tin, hung on a rung
    r.fill(k("#3a3a3a"), r.line(0.46, 1.54, 0.56, 1.66, 0.012) + r.line(0.66, 1.54, 0.56, 1.66, 0.012))


def planks(r, colour, wide, worn=0.4):
    r.blocks(colour, 1.7, wide, 0.012, mix(colour, "#000000", 0.6), vary=0.05, offset=0.41)
    r.mottle(0.9, 0.5, 0.08)
    r.fill(mix(colour, "#cbb892", 0.6), ramp(r.noise(0.7, 0.16, 2), 0.64 - 0.05 * worn, 0.86 - 0.05 * worn), 0.4)


def room(r, st, which):
    """A stretch of wall indoors, 3.0 x 2.67."""
    who, a, b = st["who"], st["paper"], st["paper2"]
    wood = mh.hexed(mix(st["floor"], "#3a2010", 0.30))
    r.fill(a)
    if which == "kitchen":
        r.fill("#e8e6d8", r.box(0, 0, r.mw, 1.35))
        r.shade(r.box(0, 0, r.mw, 1.35) * (((r.X / 0.15) % 1 < 0.08) | ((r.Y / 0.15) % 1 < 0.08)), "#8a8a78", 0.6)
        r.fill(st["accent"], r.box(0, 1.31, r.mw, 1.38))
        c = {"piano": "#8aa4a0", "mender": "#a8743f", "baby": "#f0ece0"}[who]
        r.fill(c, r.box(0.20, 0, 2.80, 0.88))
        for i in range(4):
            r.raised(0.24 + i * 0.64, 0.10, 0.82 + i * 0.64, 0.78, 0.03, sunk=True)
        r.fill("#d8d2c0", r.box(0.16, 0.86, 2.84, 0.93))
        r.fill(wood, r.box(0.40, 1.85, 2.60, 1.91))
        r.shade(r.box(0.40, 1.72, 2.60, 1.85), NIGHT, 0.35)
        for i in range(7):
            if who == "mender" and i % 2 == 0:
                wireless(r, 0.46 + i * 0.29, 1.91, 0.30, 0.24, ("#8a5630", "#a8402f")[i % 4 == 0])
            elif who == "baby":
                r.fill("#e4ecec", r.box(0.50 + i * 0.29, 1.91, 0.61 + i * 0.29, 2.13))
                r.fill(("#d8806a", "#6fb0a8")[i % 2], r.box(0.50 + i * 0.29, 2.13, 0.61 + i * 0.29, 2.19))
            else:
                r.fill(("#a8472f", "#d9c27a", "#5c7f86", "#efe6d2")[(i * 3) % 4], r.box(0.50 + i * 0.29, 1.91, 0.67 + i * 0.29, 2.09 + 0.07 * (i % 3)))
    else:
        if who == "piano":
            r.fill(b, ((r.X / 0.30) % 1 < 0.10) | ((r.X / 0.30) % 1 > 0.94), 0.8)
        elif who == "mender":
            r.fill(b, (((r.X + r.Y) / 0.34) % 1 < 0.08) | (((r.X - r.Y) / 0.34) % 1 < 0.08), 0.6)
        else:                                                                   # clouds
            r.fill(b)
            for i in range(9):
                x, y = 0.2 + (i * 0.67) % 2.8, 1.10 + (i * 0.41) % 1.3
                r.fill("#f4f0e4", r.oval(x, y, 0.17, 0.07) + r.oval(x + 0.05, y + 0.06, 0.09, 0.07), 0.9)
        r.mottle(1.2, 1.2, 0.05)
        r.fill(wood if who != "baby" else "#f0ece0", r.box(0, 0, r.mw, 0.24))
        r.shade(r.box(0, 0.22, r.mw, 0.24), NIGHT, 0.4)
        if who == "piano" and which == "parlour":                               # the other piano, for duets
            r.fill("#3a2218", r.box(0.55, 0, 2.05, 1.22))
            r.fill("#54301e", r.box(0.60, 0.80, 2.00, 1.17))
            r.fill("#f6f0e0", r.box(0.62, 0.62, 1.98, 0.74))
            r.fill("#1c1614", r.box(0.62, 0.67, 1.98, 0.74) * ((r.X / 0.085) % 1 < 0.45))
            r.fill("#2a1810", r.box(0.52, 0.56, 2.08, 0.62))
            r.fill("#1c1210", r.box(0.62, 0.02, 1.98, 0.50), 0.6)
            r.fill("#f6f0e0", r.box(1.12, 0.84, 1.50, 1.12))
            for x, y, s in ((0.85, 1.72, 0.30), (1.62, 1.80, 0.38)):               # certificates
                r.fill(BRASS, r.box(x, y, x + s, y + s * 1.2))
                r.fill("#f4ecd6", r.box(x + 0.03, y + 0.03, x + s - 0.03, y + s * 1.2 - 0.03))
                r.fill("#6a5a4a", r.box(x + 0.07, y + s * 0.7, x + s - 0.07, y + s * 0.76) + r.box(x + 0.10, y + s * 0.5, x + s - 0.10, y + s * 0.54))
            r.fill("#a8582a", r.oval(2.52, 0.42, 0.26, 0.26) + r.oval(2.52, 0.80, 0.20, 0.20))      # and a cello in the corner
            r.fill("#26180f", r.box(2.49, 0.45, 2.55, 1.62) + r.box(2.515, 0.03, 2.525, 0.2))
            r.fill("#a8582a", r.oval(2.52, 1.62, 0.05, 0.07))
        elif who == "mender" and which == "parlour":                            # a bench, all of it in pieces
            r.fill("#6a4a2c", r.box(0.52, 0.78, 2.04, 0.88) + r.box(0.58, 0, 0.67, 0.78) + r.box(1.89, 0, 1.98, 0.78))
            for i in range(3):
                wireless(r, 0.60 + i * 0.47, 0.88, 0.38, 0.30, ("#8a5630", "#a8402f", "#e0d8c0")[i])
            for i in range(4):                                                  # and the ones that beat everybody
                wireless(r, 2.28 + 0.03 * (i % 2), i * 0.30, 0.42, 0.29, ("#8a5630", "#3f6a70", "#a8402f", "#e0d8c0")[i])
            for i in range(3):
                clock(r, 0.75 + i * 0.52, 1.90 + 0.10 * (i % 2), 0.17, rim=("#6b4529", "#3f6a70", BRASS, "#a8402f")[i], at=(i * 4 % 12, i * 5 % 12))
        elif who == "baby" and which == "parlour":                              # half a cot, the instructions
            r.fill("#e8d8b8", r.box(0.50, 0.10, 1.90, 0.18) + r.box(0.50, 0.92, 1.90, 1.00) + r.box(0.50, 0.10, 0.57, 1.10) + r.box(1.83, 0.10, 1.90, 0.60))
            for i in range(6):
                r.fill("#e8d8b8", r.box(0.66 + i * 0.13, 0.18, 0.70 + i * 0.13, 0.92))
            r.fill("#ffffff", r.poly([(2.10, 0.02), (2.50, 0.02), (2.56, 0.30), (2.16, 0.30)]))
            teddy(r, 2.55, 0.24, 0.50)
            r.fill("#e8b83a", r.oval(1.20, 1.95, 0.20, 0.20))
            r.fill(b, r.oval(1.29, 1.99, 0.17, 0.17))
        elif which == "hall":                                                   # hooks and a mirror
            r.fill(wood, r.box(0.30, 1.55, 1.90, 1.65))
            for i, c in enumerate({"piano": ("#2f4038", "#8c3f34"), "mender": ("#3a5a8a", "#6a5a3c", "#8a7a5a"), "baby": ("#3f5a86", "#d8806a", "#e8b83a", "#6a7a6a")}[who]):
                x = 0.50 + i * 0.38
                r.fill(c, r.poly([(x - 0.05, 1.58), (x + 0.05, 1.58), (x + 0.15, 0.80), (x - 0.15, 0.80)]))
                r.shade(r.line(x + 0.05, 0.82, x + 0.02, 1.54, 0.05), NIGHT, 0.4)
            r.fill(BRASS, r.oval(2.40, 1.65, 0.24, 0.32))
            r.fill("#a8bcbc", r.oval(2.40, 1.65, 0.20, 0.28))
            r.light(r.line(2.30, 1.45, 2.48, 1.86, 0.07, 0.03), "#ffffff", 0.5)
    r.fill(st["trim"], r.box(0, r.mh - 0.14, r.mw, r.mh))
    r.shade(r.box(0, r.mh - 0.18, r.mw, r.mh - 0.14), STAIN, 0.5)
    r.shade(r.box(0, 0, r.mw, 0.05), NIGHT, 0.5)


def hearth(r, st):
    """The chimney breast, 1.65 x 2.60."""
    op.brick(r, "#8d4938")
    r.fill("#1b1613", r.box(0.37, 0.08, 1.28, 0.96))
    if st["who"] == "piano":
        r.fill("#e8662a", r.oval(0.82, 0.24, 0.28, 0.22, 0.3))
        r.fill("#ffc84a", r.oval(0.82, 0.20, 0.16, 0.16, 0.4))
    for i in range(3):
        r.fill("#6b4a30", r.line(0.52 + i * 0.08, 0.13 + i * 0.05, 1.14 - i * 0.05, 0.17 + i * 0.05, 0.09))
    r.shade(r.box(0, 0.98, r.mw, 1.06), NIGHT, 0.5)
    r.fill(st["door"], r.box(0, 1.06, r.mw, 1.18))
    if st["who"] == "mender":
        for i in range(5):
            clock(r, 0.20 + i * 0.31, 1.32, 0.13, at=(i * 5 % 12, i * 7 % 12))
        clock(r, 0.82, 1.92, 0.34, at=(8, 3))
    elif st["who"] == "piano":
        r.fill("#8a5d38", r.box(0.35, 1.45, 1.30, 2.30))
        r.fill("#8fa6a6", r.box(0.42, 1.52, 1.23, 2.23))
        r.light(r.line(0.5, 1.55, 1.0, 2.2, 0.14, 0.05), "#ffffff", 0.35)
        r.fill("#e8e4da", r.box(0.10, 1.18, 0.22, 1.24) + r.oval(0.16, 1.34, 0.055, 0.10))
    else:
        for i, c in enumerate(("#f4f0e6", "#8fc4bc", "#f0d8d0", "#f4ecc8", "#dfe8f0")):    # cards, all of them with storks
            r.fill(c, r.box(0.10 + i * 0.31, 1.18, 0.33 + i * 0.31, 1.48))
            r.fill("#d8806a", r.oval(0.215 + i * 0.31, 1.34, 0.05, 0.05))


def daylight(r, st):
    """A window from inside, 1.34 x 1.76."""
    r.fill(st["trim"])
    r.fill("#cfdcd8", r.box(0.10, 0.10, r.mw - 0.10, r.mh - 0.12))
    r.fill("#93a878", r.box(0.10, 0.10, r.mw - 0.10, 0.55) * (0.7 + 0.3 * r.noise(0.2, 0.2)))
    c = {"piano": "#f4ecdc", "mender": "#d2b87a", "baby": "#8fc4bc"}[st["who"]]
    for m in (r.box(0.10, 0.10, 0.34, r.mh - 0.12), r.box(r.mw - 0.34, 0.10, r.mw - 0.10, r.mh - 0.12)):
        r.fill(c, m, 0.9)
        r.shade(m * (0.5 + 0.5 * np.sin(r.X * 40)), SOOT, 0.35)
    r.fill(st["trim"], r.box(0.10, r.mh * 0.5 - 0.03, r.mw - 0.10, r.mh * 0.5 + 0.03))
    r.raised(0, 0, r.mw, r.mh, 0.03)


def paint(st, png):
    s = Sheet(1024, 640, ss=4, seed=st["seed"])
    p = {}

    def put(key, w, h, mw, mh_, name, f, *a, **k):
        p[key] = s.place(w, h, mw, mh_, name=name)
        f(p[key], *a, **k)
    p["siding"] = s.place(1024, 128, 25.6, 3.2, wrap=True, name="walls boards")
    op.siding(p["siding"], "wall", board=RISE, worn=0.45)
    p["siding"].wash(st["wall"])
    p["roof"] = s.place(1024, 96, 38.4, 4.0, wrap=True, name="roof")
    op.shingles(p["roof"], st["roof"], row=0.25, tab=0.40)
    names = {"piano": ("cat", "plaster bust", "fiddle", "lamp", "sheet music", "heavy curtains", "pink plant"),
             "mender": ("clocks", "jars of screws", "bench lamp", "fans", "blind", "blind lower", "cooler"),
             "baby": ("foil and day sleeper card", "foil", "nursery", "teddy", "moon curtain", "blind", "bottles")}[st["who"]]
    for n in range(7):
        put("w%d" % n, 72, 94, 1.34, 1.76, "window " + names[n], window, st, n)
    put("parlour", 134, 94, 2.44, 1.78, "parlour window", window, st, "parlour", 2)
    put("bay", 134, 94, 2.50, 1.78, "bay window", window, st, "bay", 3)
    put("bed0", 232, 32, 5.60, 0.74, "porch footing left of the steps", footing, st, "front")
    put("bed1", 72, 32, 1.70, 0.74, "porch footing right of the steps", footing, st, "front")
    put("foot", 180, 32, 4.68, 0.74, "side footing", footing, st, "side")
    put("rail", 140, 46, 2.67, 0.92, "porch rail", rail, st)
    put("beam", 400, 15, 9.32, 0.30, "board over the porch", beam, st)
    put("pier", 18, 118, 0.32, 2.35, "porch pier", pier, st)
    put("things", 92, 112, 1.80, 2.24, "wall right of the door", porch_wall, st)
    put("notice", 60, 42, 0.62, 0.44, "notice by the door", notice, st)
    put("over", 66, 12, 1.49, 0.24, "board over the door", way_in, st)
    put("dormer", 122, 32, 2.65, 0.68, "dormer front", dormer, st)
    put("soffit", 180, 24, 4.6, 0.62, "under the eaves", soffit, st)
    put("board", 180, 10, 4.6, 0.20, "trim board", board, st)
    put("leaf", 56, 112, 1.10, 2.22, "front door", lambda r: op.door(r, 0, 0, r.mw, r.mh, st["door"], lights=False))
    put("chimney", 38, 88, 0.90, 2.2, "chimney", lambda r: (op.brick(r, "#8d4938"), r.shade(ramp(r.Y, 1.4, 2.2), NIGHT, 0.55)))
    put("in plain", 78, 106, 2.0, 2.67, "wall indoors, nothing on it", room, st, "plain")
    for w in ("parlour", "hall", "kitchen"):
        put("in " + w, 118, 106, 3.0, 2.67, w + " wall indoors", room, st, w)
    put("hearth", 66, 104, 1.65, 2.60, "fireplace", hearth, st)
    put("lit", 50, 66, 1.34, 1.76, "window seen from indoors", daylight, st)
    put("floor", 72, 72, 2.4, 2.4, "floor indoors", planks, st["floor"], 0.12)
    put("deck", 80, 62, 2.4, 1.9, "porch floor", planks, "#8a8274", 0.14, worn=0.9)
    put("ceiling", 80, 62, 2.4, 1.9, "porch ceiling", planks, mh.hexed(mix(st["trim"], "#a9c0bc", 0.6)), 0.10, worn=0)
    if st["who"] == "baby":
        put("ladder", 56, 120, 1.12, 2.40, "ladder where the paint stops", ladder, st)

    def step(r):
        r.fill("#7f776a")
        r.light(r.box(0, 0.13, 2.02, 0.175), "#f0e2c4", 0.35)
        r.shade(r.box(0, 0, 2.02, 0.045), NIGHT, 0.5)
        r.mottle(0.3, 0.1, 0.12)
    put("step", 88, 11, 2.02, 0.175, "step", step)
    for n, c in (("trim", st["trim"]), ("stone", mix(st["stone"], "#ffffff", 0.12)), ("dark", "#2e2a26"), ("mantel", st["door"]), ("metal", "#8a9094")):
        put(n, 14, 14, 0.5, 0.5, "plain " + n, lambda r: (r.fill(c), r.mottle(0.2, 0.2, 0.05)))
    furnish_paint(s, p, st)
    s.save(png)
    return s, p


# ------------------------------------------------------------------ shape
def shell(k, p, st):
    sid = p["siding"]
    old = {"role": "wall"}
    if "old" in st:                                                             # the back and the east side have still to be done
        old["tint"] = tuple(mh.untint(st["old"], st["wall"]))

    def wall(way, a0, a1, y0, y1, start, **c):
        pts = {"south": [(a0, y0, A), (a1, y0, A), (a1, y1, A), (a0, y1, A)], "north": [(a1, y0, -A), (a0, y0, -A), (a0, y1, -A), (a1, y1, -A)],
               "east": [(A, y0, a1), (A, y0, a0), (A, y1, a0), (A, y1, a1)], "west": [(-A, y0, a0), (-A, y0, a1), (-A, y1, a1), (-A, y1, a0)]}[way]
        k.strip(pts, sid, slide=5.3, start=start, v0=(y0 - FLOOR) % 3.2, **c)
    dx, dw, dh = DOOR
    wall("south", -A, dx - dw, FLOOR, 3.90, 0)
    wall("south", dx + dw, A, FLOOR, 3.90, 6.9)
    wall("south", dx - dw, dx + dw, dh, 3.90, 5.8)
    wall("south", -A, 0.72, 3.90, 6.36, 3)
    wall("south", 0.72, A, 3.90, 6.36, 8, **old)
    bx, bw, bh = BACK
    wall("north", bx + bw, A, FLOOR, 6.36, 9, **old)
    wall("north", bx - bw, bx + bw, bh, 6.36, 15, **old)
    wall("north", -A, bx - bw, FLOOR, 6.36, 16, **old)
    wall("east", -A, A, FLOOR, 6.36, 12, **old)
    wall("west", -A, A, FLOOR, 6.36, 2)
    # windows, flat on the boards
    up, dn = (4.32 - 0.11, 5.75 + 0.15), (1.48 - 0.11, 3.00 + 0.15)

    def win(way, mid, n, y, half=0.67):
        at = {"south": A, "north": -A, "east": A, "west": -A}[way]
        k.plate(way, mid - half, mid + half, *y, at, p[n if isinstance(n, str) else "w%d" % n].uv())
    who = {"piano": (2, 0, 3), "mender": (2, 5, 6), "baby": (2, 4, 0)}[st["who"]]
    for x, n in zip((-2.55, 0.0, 2.55), who):
        win("south", x, n, up)
    win("south", -1.80, "parlour", dn, 1.22)
    win("west", 2.05, 1 if st["who"] != "baby" else 3, dn)
    win("west", -2.05, 6, dn)
    win("west", 2.05, 5, up)
    win("west", -2.05, 4, up)
    win("east", -1.80, 5 if st["who"] == "baby" else 3, dn)
    win("east", 1.95, {"piano": 4, "mender": 0, "baby": 1}[st["who"]], up)
    win("east", -1.95, 5, up)
    win("north", 1.40, 6, (1.52, 3.15), 1.04)
    win("north", -2.30, {"piano": 5, "mender": 4, "baby": 5}[st["who"]], up)
    win("north", 2.10, {"piano": 1, "mender": 1, "baby": 3}[st["who"]], up)
    if st["who"] == "baby":
        k.plate("south", 0.70, 1.82, 3.90, 6.30, A, p["ladder"].uv(), proud=0.02)
    # corner boards, frieze under the eaves, the band between storeys
    t, bd = p["trim"].uv(), p["board"].uv()
    for way, wall_ in (("south", A), ("north", -A), ("east", A), ("west", -A)):
        for a, b in ((-A - 0.02, -A + 0.16), (A - 0.16, A + 0.02)):
            k.plate(way, a, b, FLOOR, 6.20, wall_, t, proud=0.028)
        k.plate(way, -A, A, 6.16, 6.36, wall_, bd, proud=0.045)
        if way != "south":
            k.plate(way, -A, A, 3.42, 3.60, wall_, bd, proud=0.036)
    # the dining bay
    x0, x1, z0, z1 = A, A + 0.66, 0.35, 2.85
    c = dict(old)
    k.east(z0, z1, 0.62, 1.40, x1, sid.uv(12, 0.0, 14.5, 0.78), **c)
    k.plate("east", z0, z1, 1.37, 3.15, x1, p["bay"].uv(), proud=0.0)
    k.south(x0, x1, 0.62, 3.40, z1, sid.uv(5, 0, 5.66, 2.78), **c)
    k.north(x0, x1, 0.62, 3.40, z0, sid.uv(7, 0, 7.66, 2.78), **c)
    k.down(x0, x1, z0, z1, 0.62, t)
    k.strip([(x1 + 0.14, 3.10, z1 + 0.15), (x1 + 0.14, 3.10, z0 - 0.15), (x0, 3.48, z0 - 0.15), (x0, 3.48, z1 + 0.15)], p["roof"], "painted", start=4)
    k.east(z0 - 0.15, z1 + 0.15, 3.00, 3.10, x1 + 0.14, bd)
    k.quad([(x0, 3.00, z1 + 0.15), (x1 + 0.14, 3.00, z1 + 0.15), (x1 + 0.14, 3.10, z1 + 0.15), (x0, 3.48, z1 + 0.15)], t)
    k.quad([(x1 + 0.14, 3.00, z0 - 0.15), (x0, 3.00, z0 - 0.15), (x0, 3.48, z0 - 0.15), (x1 + 0.14, 3.10, z0 - 0.15)], t)
    k.down(x0, x1 + 0.14, z0 - 0.15, z1 + 0.15, 3.00, t)
    for z in (0.65, 1.60, 2.55):                                                # what holds it up
        q = [(x0, 0.28, z), (x1 - 0.06, 0.62, z), (x0, 0.62, z)]
        k.quad([q[0], q[1], q[2], q[2]], t)
        k.quad([q[1], q[0], q[2], q[2]], t)


def roofs(k, p, st):
    rf, bd, t = p["roof"], p["board"].uv(), p["trim"].uv()
    X, Y0, Y1 = 5.23, 6.34, 6.52
    so = p["soffit"]
    for i, (s, c) in enumerate(((0, 1), (1, 0), (0, -1), (-1, 0))):               # south, east, north, west: (outward x, outward z)
        P = lambda along, out, y: (s * out + c * along, y, c * out - s * along)      # along runs to the right as seen from outside
        rt = [P(-X, X, Y1), P(X, X, Y1), P(0.17, 0.17, 9.55), P(-0.17, 0.17, 9.55)]
        k.strip(rt, rf, "painted", slide=7.2, start=i * 8.7)
        k.quad([P(-X, X, Y0), P(X, X, Y0), P(X, X, Y1), P(-X, X, Y1)], bd)
        for a0, a1, b0, b1 in ((-A, 0, -X, 0), (0, A, 0, X)):                     # rafters under the eaves, mitred
            k.quad([P(a0, A, Y0 + 0.02), P(a1, A, Y0 + 0.02), P(b1, X, Y0), P(b0, X, Y0)], so.uv())
    k.box(-0.22, 0.22, 9.49, 9.66, -0.22, 0.22, p["dark"].uv(), "NSEWU")
    # the dormer
    dw, zf = 1.325, 2.95
    k.south(-dw, dw, 7.82, 8.50, zf, p["dormer"].uv())
    for s in (-1, 1):
        old = tuple(mh.untint(st["old"], st["wall"])) if "old" in st else 1.0
        (k.east if s > 0 else k.west)(0.90, zf, 7.60, 8.50, s * dw, p["siding"].uv(3, 0.2, 5.05, 1.1), role="wall", tint=old)
    a, z0, z1 = 1.62, 0.52, 3.37
    k.box(-a, a, 8.46, 8.58, z0, z1, bd, "SEW")
    k.down(-a, a, z0, z1, 8.46, t)
    for i, (l, r_, tr, tl) in enumerate((((-a, z1), (a, z1), (0.12, 1.75), (-0.12, 1.75)), ((a, z1), (a, z0), (0.12, 1.50), (0.12, 1.75)), ((-a, z0), (-a, z1), (-0.12, 1.75), (-0.12, 1.50)),
                                         ((a, z0), (-a, z0), (-0.12, 1.50), (0.12, 1.50)))):
        k.strip([(l[0], 8.58, l[1]), (r_[0], 8.58, r_[1]), (tr[0], 9.30, tr[1]), (tl[0], 9.30, tl[1])], rf, "painted", start=i * 4.1 + 2)
    c = p["chimney"]
    k.box(-2.66, -1.84, 7.9, 9.98, -2.06, -1.24, c.uv(), "NSEW")
    k.box(-2.72, -1.78, 9.98, 10.10, -2.12, -1.18, p["stone"].uv(), "NSEWUD")
    if st["who"] == "mender":                                                   # an aerial strapped to the chimney
        m = p["metal"].uv()
        both = lambda q: (k.quad(q, m), k.quad([q[1], q[0], q[3], q[2]], m))
        x, z = -2.25, -1.24
        both([(x - 0.025, 9.0, z + 0.04), (x + 0.025, 9.0, z + 0.04), (x + 0.025, 12.0, z + 0.04), (x - 0.025, 12.0, z + 0.04)])
        both([(x - 0.75, 11.78, z + 0.05), (x + 0.75, 11.78, z + 0.05), (x + 0.75, 11.83, z + 0.05), (x - 0.75, 11.83, z + 0.05)])
        for i in range(5):
            q, h = x - 0.70 + i * 0.35, 0.62 - i * 0.09
            both([(q - 0.02, 11.80, z + 0.05 + h), (q + 0.02, 11.80, z + 0.05 + h), (q + 0.02, 11.82, z + 0.05 - h), (q - 0.02, 11.82, z + 0.05 - h)])


def porch(k, p, st):
    t, sn, ft, dk, stp, bd = p["trim"].uv(), p["stone"].uv(), p["foot"], p["deck"], p["step"], p["board"].uv()
    F = A + 0.09
    for a0, a1, u in ((-F, 0, ft), (0, F, ft)):                                   # what the house stands on
        k.north(a0, a1, 0, 0.74, -F, u.uv())
        k.east(a0, a1, 0, 0.74, F, u.uv())
        k.west(a0, a1, 0, 0.74, -F, u.uv())
    k.up(-F, F, -F, -A, 0.74, sn)
    k.up(A, F, -A, A, 0.74, sn)
    k.up(-F, -A, -A, A, 0.74, sn)
    k.south(-PX, 0.94, 0, 0.73, PZ, p["bed0"].uv())
    k.south(2.96, PX, 0, 0.73, PZ, p["bed1"].uv())
    k.east(A, PZ, 0, 0.73, PX, ft.uv(0, 0, 1.70, 0.74))
    k.west(A, PZ, 0, 0.73, -PX, ft.uv(0, 0, 1.70, 0.74))
    for i in range(4):
        a, b, u = -PX + PX / 2 * i, -PX + PX / 2 * (i + 1), dk.uv()
        k.up(a, b, A, PZ, 0.73, flip(u) if i % 2 else u)
    k.south(0.94, 2.96, 0.555, 0.73, PZ, stp.uv())
    for i in range(4):
        y, z = 0.555 - 0.175 * i, PZ + 0.35 * i
        k.up(0.94, 2.96, z, z + 0.35, y, stp.uv(0, 0.05, 2.02, 0.165))
        if i < 3:
            k.south(0.94, 2.96, y - 0.175, y, z + 0.35, stp.uv())
            k.east(z, z + 0.35, 0, y, 2.96, sn)
            k.west(z, z + 0.35, 0, y, 0.94, sn)
    # piers, tapering; rails; the beam
    pu, z = p["pier"].uv(), 6.94
    for x in PIERS:
        for s, c in ((0, 1), (1, 0), (0, -1), (-1, 0)):
            P = lambda along, out, y: (x + s * out + c * along, y, z + c * out - s * along)
            k.quad([P(-0.18, 0.18, 0.73), P(0.18, 0.18, 0.73), P(0.14, 0.14, 3.06), P(-0.14, 0.14, 3.06)], pu)
    rl = p["rail"]
    for a, b in ((-4.26, -1.91), (-1.59, 0.76), (3.14, 4.26)):
        uv = rl.uv(0, 0, min(2.67, b - a), 0.92)
        k.south(a, b, 0.73, 1.60, z + 0.05, uv)
        k.north(a, b, 0.73, 1.60, z - 0.05, uv)
        k.up(a, b, z - 0.05, z + 0.05, 1.60, t)
    for x in (-4.42, 4.42):
        uv = rl.uv(0, 0, 2.18, 0.92)
        k.east(A, 6.78, 0.73, 1.60, x + 0.05, uv)
        k.west(A, 6.78, 0.73, 1.60, x - 0.05, uv)
        k.up(x - 0.05, x + 0.05, A, 6.78, 1.60, t)
    k.south(-4.66, 4.66, 3.03, 3.33, 7.07, p["beam"].uv())
    k.north(-4.66, 4.66, 3.03, 3.33, 6.81, bd)
    k.down(-4.66, 4.66, 6.81, 7.07, 3.03, t)
    for x in (-4.66, 4.66):
        (k.east if x > 0 else k.west)(6.81, 7.07, 3.03, 3.33, x, t)
    # its roof
    X, zf, y0, y1, rf = 4.94, 7.50, 3.26, 3.38, p["roof"]
    k.strip([(-X, y1, zf), (X, y1, zf), (3.80, 3.90, 4.90), (-3.80, 3.90, 4.90)], rf, "painted", start=1)
    k.strip([(X, y1, zf), (X, y1, A), (3.80, 3.90, A), (3.80, 3.90, 4.90)], rf, "painted", start=11)
    k.strip([(-X, y1, A), (-X, y1, zf), (-3.80, 3.90, 4.90), (-3.80, 3.90, A)], rf, "painted", start=17)
    k.up(-3.80, 3.80, A, 4.90, 3.90, rf.uv(0, 0, 7.6, 0.3))
    k.south(-X, X, y0, y1, zf, bd)
    k.east(A, zf, y0, y1, X, bd)
    k.west(A, zf, y0, y1, -X, bd)
    ce = p["ceiling"].uv()
    for i in range(4):
        a, b = -X + X / 2 * i, -X + X / 2 * (i + 1)
        k.down(a, b, A, zf, y0, flip(ce) if i % 2 else ce)
    # who lives here
    k.plate("south", 2.70, 4.42, FLOOR, FLOOR + 2.24, A, p["things"].uv(0, 0, 1.72, 2.24), proud=0.012)
    x = -0.26
    k.plate("south", x, x + 0.72, 1.92, 2.44, A, p["notice"].uv())
    # the two ways in
    for way, (m, w, h), at, over in (("south", DOOR, A, p["over"].uv()), ("north", BACK, -A, t)):
        for a, b in ((m - w - 0.14, m - w), (m + w, m + w + 0.14)):
            k.plate(way, a, b, FLOOR, h, at, t, proud=0.05)
        k.plate(way, m - w - 0.17, m + w + 0.17, h, h + 0.20, at, over, proud=0.055)
        z0, z1 = (A - T, A + 0.05) if way == "south" else (-A - 0.05, -A + T)
        k.east(z0, z1, FLOOR, h, m - w, t)
        k.west(z0, z1, FLOOR, h, m + w, t)
        k.down(m - w, m + w, z0, z1, h, t)
        k.up(m - w, m + w, z0, z1, 0.735, stp.uv())
    lf = p["leaf"]
    for x0, x1, z0, z1, h in LEAVES:
        k.east(z0, z1, 0.735, h, x1, lf.uv())
        k.west(z0, z1, 0.735, h, x0, flip(lf.uv()))
        (k.north if z0 > 0 else k.south)(x0, x1, 0.735, h, z0 if z0 > 0 else z1, lf.uv(0, 0.3, 0.05, 1.0))
    # the back stoop, its steps and its hood
    x0, x1, z = -3.14, -1.26, -A - 1.43
    k.north(x0, x1, 0, 0.72, z, ft.uv(0, 0, 1.70, 0.74))
    k.east(z, -A, 0, 0.72, x1, ft.uv(0, 0, 1.4, 0.74))
    k.west(z, -A, 0, 0.72, x0, ft.uv(0, 0, 1.4, 0.74))
    k.up(x0, x1, z, -A, 0.72, dk.uv())
    for i in range(3):
        y, zz = 0.555 - 0.175 * i, z - 0.31 * i
        k.up(-2.95, -1.45, zz - 0.31, zz, y, stp.uv(0, 0.05, 1.5, 0.165))
        k.north(-2.95, -1.45, y - 0.175 if i < 2 else 0, y, zz - 0.31, stp.uv(0, 0, 1.5, 0.175))
        k.east(zz - 0.31, zz, 0, y, -1.45, sn)
        k.west(zz - 0.31, zz, 0, y, -2.95, sn)
    zf = -A - 1.35
    k.strip([(-1.20, 3.18, zf), (-3.20, 3.18, zf), (-3.20, 3.56, -A), (-1.20, 3.56, -A)], rf, "painted", start=6)
    k.north(-3.20, -1.20, 3.06, 3.18, zf, t)
    k.quad([(-1.20, 3.36, -A), (-1.20, 3.06, zf), (-1.20, 3.18, zf), (-1.20, 3.56, -A)], t)
    k.quad([(-3.20, 3.06, zf), (-3.20, 3.36, -A), (-3.20, 3.56, -A), (-3.20, 3.18, zf)], t)
    k.quad([(-3.20, 3.06, zf), (-1.20, 3.06, zf), (-1.20, 3.36, -A), (-3.20, 3.36, -A)], ce)
    for x in (-3.02, -1.38):
        q = [(x, 2.44, -A), (x, 3.06, -A - 1.05), (x, 3.13, -A - 1.05), (x, 2.60, -A)]
        k.quad(q, t)
        k.quad(q[::-1], t)


LEAVES = ((1.29, 1.35, 3.25, 4.35, 2.93), (-1.65, -1.59, -4.35, -3.33, 2.83))          # the doors, folded back inside: x, x, z, z, head


# ------------------------------------------------------------------ furniture, on the ground floor only
def furniture_solid(who):
    """Boxes (x0, x1, y0, y1, z0, z1) of what would be bumped into: clear of every doorway and arch."""
    X, y = A - T, 0.735
    own = {"piano": [(-1.15, 0.33, y, y + 1.22, -0.12, 0.45), (-0.73, -0.09, y, y + 0.50, 0.85, 1.20)],
           "mender": [(-1.15, 0.33, y, y + 1.18, -0.12, 0.52)],
           "baby": [(-1.12, 0.30, y, y + 1.00, -0.12, 0.62)]}[who]
    return own + [(-2.675, -0.925, y, y + 0.60, X - 0.80, X), (-X, -2.80, y, y + 0.93, -X, -X + 0.60),
                  (2.40, 3.70, y, y + 0.78, -3.45, -2.55), (X - 0.36, X, y, y + 1.80, 3.05, 4.05)]


def furnish_paint(s, p, st):
    who = st["who"]
    r = p["couch"] = s.place(40, 32, 1.4, 0.8, name="couch cloth")
    r.fill({"piano": "#7a4a58", "mender": "#6a7248", "baby": "#8ab4ac"}[who])
    r.mottle(0.2, 0.2, 0.2)
    r.shade(r.box(0.68, 0, 0.72, 0.8) + r.box(0, 0.38, 1.4, 0.42), NIGHT, 0.45)
    r = p["books"] = s.place(40, 72, 1.0, 1.80, name="bookshelf")
    r.fill("#5a3a24")
    for j in range(4):
        y, x = 0.08 + j * 0.43, 0.06
        r.fill("#24160e", r.box(0.05, y, 0.95, y + 0.37))
        i = j * 3
        while x < 0.86:
            w = 0.055 + 0.03 * ((i * 7) % 3) / 2
            r.fill(("#a8472f", "#d9c27a", "#5c7f86", "#efe6d2", "#7c9a58", "#35546c")[i % 6], r.box(x, y, x + w, y + 0.22 + 0.04 * ((i * 5) % 4)))
            x, i = x + w + 0.008, i + 1
    r = p["wood"] = s.place(24, 24, 0.6, 0.6, name="furniture wood")
    planks(r, {"piano": "#4a2c1c", "mender": "#8a6038", "baby": "#e8dcc0"}[who], 0.15, worn=0.2)
    if who == "mender":
        r = p["set"] = s.place(36, 26, 0.50, 0.36, name="wireless on the bench")
        r.fill("#3a2416")
        wireless(r, 0.01, 0.01, 0.47, 0.33)
    elif who == "baby":
        r = p["slats"] = s.place(72, 50, 1.42, 1.00, name="cot side")
        r.fill("#5a4a40")
        r.fill("#f0d8d0", r.box(0, 0.32, 1.42, 0.55))
        for i in range(12):
            r.fill("#f4ead2", r.box(0.02 + i * 0.12, 0, 0.07 + i * 0.12, 1.0))
        r.fill("#f4ead2", r.box(0, 0.88, 1.42, 1.0) + r.box(0, 0.22, 1.42, 0.32))


def furnish(k, p, st):
    X, y, who = A - T, 0.735, st["who"]
    wd = p["wood"].uv()
    oh.couch(k, p["couch"], "north", -1.80, X, y)
    # the counter, in front of the one already painted on the kitchen wall
    cup = p["in kitchen"].uv(0.20, 0, 2.80, 0.93)
    k.box(-X, -2.80, y, y + 0.88, -X, -X + 0.60, cup, "SE", uvs={"E": p["in kitchen"].uv(0.20, 0, 0.84, 0.93)})
    k.box(-X, -2.78, y + 0.88, y + 0.93, -X, -X + 0.62, p["stone"].uv(), "SEU")
    # the table
    k.box(2.40, 3.70, y + 0.72, y + 0.78, -3.45, -2.55, wd, "NSEWUD")
    for x in (2.52, 3.52):
        k.box(x, x + 0.06, y, y + 0.72, -3.35, -2.65, wd, "NSEW")
    # the books
    k.box(X - 0.36, X, y, y + 1.80, 3.05, 4.05, p["books"].uv(), "NSWU", uvs={"N": wd, "S": wd, "U": wd})
    # and the thing that is theirs
    if who == "piano":
        art = p["in parlour"]
        k.box(-1.15, 0.33, y, y + 1.22, -0.12, 0.28, art.uv(0.55, 0, 2.05, 1.22), "SEWU", uvs={"E": wd, "W": wd, "U": wd})
        k.box(-1.08, 0.26, y + 0.62, y + 0.74, 0.28, 0.45, wd, "SEWUD", uvs={"U": art.uv(0.62, 0.62, 1.98, 0.74)})
        k.box(-0.73, -0.09, y + 0.42, y + 0.50, 0.85, 1.20, wd, "NSEWUD")
        for x in (-0.69, -0.19):
            k.box(x, x + 0.06, y, y + 0.42, 0.90, 1.15, wd, "NSEW")
    elif who == "mender":
        k.box(-1.15, 0.33, y + 0.80, y + 0.88, -0.12, 0.52, wd, "SEWUD")
        for x in (-1.10, 0.20):
            k.box(x, x + 0.08, y, y + 0.80, -0.06, 0.46, wd, "NSEW")
        for x, z in ((-1.02, 0.10), (-0.42, 0.02)):
            k.box(x, x + 0.46, y + 0.88, y + 1.18, z, z + 0.24, p["set"].uv(), "SEWU", uvs={"E": wd, "W": wd, "U": wd})
    else:
        side = p["slats"].uv()
        k.box(-1.12, 0.30, y + 0.12, y + 1.00, 0.58, 0.62, side, "NS")
        k.box(-1.12, 0.30, y + 0.12, y + 1.00, -0.12, -0.08, side, "S")
        for x in (-1.12, 0.26):
            k.box(x, x + 0.04, y, y + 1.00, -0.08, 0.58, p["slats"].uv(0, 0, 0.66, 1.0), "EW")
        k.up(-1.08, 0.26, -0.08, 0.58, y + 0.45, p["trim"].uv())


def inside(k, p, st):
    """Four rooms round a cross of walls, as wide and as high as today's."""
    k.start_inside()
    X, y0, px, pz, h = A - T, 0.735, 0.45, -0.20, 0.08

    def paper(way, a0, a1, at, which, lo=y0, s=None):
        """s: how far along the piece this wall starts, for one with something standing at it."""
        r, wide = p["in " + which], 2.0 if which == "plain" else 3.0
        n = max(1, round((a1 - a0) / (wide + 0.1)))
        for i in range(n):
            a, b = a0 + (a1 - a0) * i / n, a0 + (a1 - a0) * (i + 1) / n
            w = min(wide, b - a)
            s = (wide - w) / 2 if s is None else s
            getattr(k, way)(a, b, lo, CEIL, at, r.uv(s, lo - y0, s + w, 2.67))
    dx, dw, dh = DOOR
    bx, bw, bh = BACK
    FL, FR, BL, BR = "plain", "plain", "kitchen", "plain"
    paper("north", -X, px - h, X, FL)                                             # outer walls
    paper("north", px + h, dx - dw, X, FR)
    paper("north", dx + dw, X, X, "hall", s=0.2)
    paper("north", dx - dw, dx + dw, X, FR, dh)
    paper("south", bx + bw, px - h, -X, BL)
    paper("south", -X, bx - bw, -X, BL)
    paper("south", bx - bw, bx + bw, -X, BL, bh)
    paper("south", px + h, X, -X, BR)
    paper("east", pz + h, X, -X, FL)
    paper("east", -X, pz - h, -X, BL)
    paper("west", pz + h, X, X, FR)
    paper("west", -X, pz - h, X, BR)
    tr = p["trim"].uv()
    for rooms, z0, z1, g0, g1 in (((FL, FR), pz + h, X, 1.275, 3.125), ((BL, BR), -X, pz - h, -2.90, -1.50)):      # the wall running back
        for way, at, w in (("west", px - h, rooms[0]), ("east", px + h, rooms[1])):
            paper(way, z0, g0, at, w)
            paper(way, g1, z1, at, w)
            paper(way, g0, g1, at, w, 2.95)
        k.south(px - h, px + h, y0, 2.95, g0, tr)
        k.north(px - h, px + h, y0, 2.95, g1, tr)
        k.down(px - h, px + h, g0, g1, 2.95, tr)
    for rooms, x0, x1, g0, g1 in (((FL, BL), -X, px - h, -3.00, -1.20), ((FR, BR), px + h, X, 1.50, 2.90)):         # the wall across
        for way, at, w in (("south", pz + h, rooms[0]), ("north", pz - h, rooms[1])):
            left, right = {("south", -X): (w, ("parlour", 0.50)), ("south", px + h): (("parlour", 2.03), w)}.get((way, x0), (w, w))
            for a, b, q in ((x0, g0, left), (g1, x1, right)):
                paper(way, a, b, at, *([q] if isinstance(q, str) else [q[0], y0, q[1]]))
            paper(way, g0, g1, at, w, 2.95)
        k.east(pz - h, pz + h, y0, 2.95, g0, tr)
        k.west(pz - h, pz + h, y0, 2.95, g1, tr)
        k.down(g0, g1, pz - h, pz + h, 2.95, tr)
    fl = p["floor"].uv()
    for i in range(3):
        for j in range(3):
            a, b, c, d = -X + 2 * X * i / 3, -X + 2 * X * (i + 1) / 3, -X + 2 * X * j / 3, -X + 2 * X * (j + 1) / 3
            k.up(a, b, c, d, y0, flip(fl) if (i + j) % 2 else fl)
    for a, b in ((-X, px), (px, X)):
        for c, d in ((-X, pz), (pz, X)):
            k.down(a, b, c, d, CEIL, tr)
    he = p["hearth"]
    k.box(-X, -X + 0.48, y0, 3.30, -0.825, 0.825, he.uv(0, 0, 0.4, 2.6), "ENS", uvs={"E": he.uv()})
    k.box(-X, -X + 0.60, 1.76, 1.88, -0.89, 0.89, p["mantel"].uv(), "ENSUD")
    lit = p["lit"].uv()
    for way, m, w, at in (("north", -1.80, 1.16, X), ("south", 1.40, 0.98, -X), ("east", -2.05, 0.62, -X), ("east", 2.05, 0.62, -X), ("west", -1.80, 0.62, X), ("west", 1.60, 1.16, X)):
        if w > 0.9:
            k.plate(way, m - w, m, 1.42, 3.06, at, lit)
            k.plate(way, m, m + w, 1.42, 3.06, at, flip(lit))
        else:
            k.plate(way, m - w, m + w, 1.42, 3.06, at, lit)
    furnish(k, p, st)


def indoors(q):
    x, y, z = q
    if FLOOR < y < 3.5 and abs(x) < A - 0.22 and abs(z) < A - 0.22:
        return 1.10 + 0.12 * float(ramp(np.float32(z), 1.5, 4.3)) + 0.06 * float(ramp(np.float32(-z), 2.0, 4.3))
    return None


def weather(q, n):
    """Paler toward the south and the top, a green tinge low on the north side."""
    x, y, z = q
    if n[2] < -0.7 and y < 2.2:
        return (0.94, 0.98, 0.92)
    a = 0.96 + 0.04 * float(np.sin(x * 0.7 + z * 0.5 + y * 0.4))
    return (a, a, a * 0.99)


def far_shapes(st):
    """The far copy: walls, roof, dormer, chimney, bay, porch."""
    f, X = [], 5.23
    trim, stone, roof = mh.hexed(mix(st["trim"], "#6a6458", 0.28)), mh.hexed(mix(st["stone"], "#4a463c", 0.45)), mh.hexed(mix(st["roof"], "#30302e", 0.22))

    def box(x0, x1, y0, y1, z0, z1, ways, out=0.3, kind=""):
        g = Skin(None)
        g.box(x0, x1, y0, y1, z0, z1, (0, 0, 0, 0), ways)
        f.extend((q[0], out, kind) for q in g.quads)
    box(-A, A, 0.0, 6.36, -A, A, "NSEW", 0.20)
    for s, c in ((0, 1), (1, 0), (0, -1), (-1, 0)):
        P = lambda along, out, y: (s * out + c * along, y, c * out - s * along)
        f.append(([P(-X, X, 6.52), P(X, X, 6.52), P(0.12, 0.12, 9.58), P(-0.12, 0.12, 9.58)], 0.06, ""))
        f.append(([P(-X, X, 6.34), P(X, X, 6.34), P(X, X, 6.52), P(-X, X, 6.52)], 0, trim))
        f.append(([P(-A, A, 6.34), P(A, A, 6.34), P(X, X, 6.34), P(-X, X, 6.34)], 0, trim))
    box(-1.325, 1.325, 7.82, 8.50, 0.9, 2.95, "S", 0.1)
    box(-1.325, 1.325, 7.60, 8.50, 0.9, 2.95, "EW", 0.1)
    a, z0, z1 = 1.62, 0.52, 3.37
    for l, r in (((-a, z1), (a, z1)), ((a, z1), (a, z0)), ((-a, z0), (-a, z1))):
        f.append(([(l[0], 8.50, l[1]), (r[0], 8.50, r[1]), (0, 9.30, 1.62), (0, 9.30, 1.62)], 0, roof))
    box(-2.70, -1.80, 7.9, 10.10, -2.10, -1.20, "NSEW", kind="#6e3a2e")
    box(A, A + 0.66, 0.62, 3.10, 0.35, 2.85, "E", 0.05)
    box(A, A + 0.66, 0.62, 3.10, 0.35, 2.85, "NS", 0.05)
    f.append(([(A + 0.8, 3.05, 3.0), (A + 0.8, 3.05, 0.2), (A, 3.48, 0.2), (A, 3.48, 3.0)], 0, roof))
    zf, Xp = 7.50, 4.94
    f.append(([(-Xp, 3.38, zf), (Xp, 3.38, zf), (3.80, 3.90, A), (-3.80, 3.90, A)], 0.06, ""))
    f.append(([(Xp, 3.38, zf), (Xp, 3.38, A), (3.80, 3.90, A), (3.80, 3.90, A)], 0, roof))
    f.append(([(-Xp, 3.38, A), (-Xp, 3.38, zf), (-3.80, 3.90, A), (-3.80, 3.90, A)], 0, roof))
    box(-4.66, 4.66, 3.03, 3.38, 6.8, 7.07, "S", 0.02)
    box(-PX, PX, 0, 0.73, A, PZ, "S", 1.2)
    box(-PX, PX, 0, 0.73, A, PZ, "EWU", kind=stone)
    for x in PIERS:
        box(x - 0.17, x + 0.17, 0.73, 3.06, 6.76, 7.10, "S" if abs(x) < 4 else "SE" if x > 0 else "SW", kind=trim)
    for a, b in ((-4.26, 0.76), (3.14, 4.26)):
        box(a, b, 0.73, 1.60, 6.9, 6.99, "S", 0.02)
    return f


def build(only=None):
    import kit_foursquare as today
    import oc_build as oc
    root = os.path.dirname(HERE)
    for tail, st in STYLES.items():
        if only is not None and tail not in only:
            continue
        name = NAME + tail
        png = os.path.join(HERE, "data", name + "_sheet.png")
        solid = op.borrow_solid(today, name)
        mh.add_solid(solid, [(x0, x1, FLOOR, h, z0, z1) for x0, x1, z0, z1, h in LEAVES] + furniture_solid(st["who"]))
        s, p = paint(st, png)
        k = Skin(s)
        shell(k, p, st)
        roofs(k, p, st)
        porch(k, p, st)
        inside(k, p, st)
        mh.one_role(k).bake(strength=0.62, inside=indoors, tint_at=weather, inset=0.7)
        k.make(name, png, part="outside")
        k.make("inside", png, part="inside")
        solid.name = "solid-colonly"
        print("OC_BUILD   of which outside %d, inside %d" % (2 * k.inner, 2 * (len(k.quads) - k.inner)))
        op.export_painted(name, root, "The painted foursquare, " + {"piano": "a piano teacher's", "mender": "a mender's", "baby": "with a new baby and half its paint"}[st["who"]] +
                          ". One role, `painted`, on one 1024 x 640 image, its walls in their own colour, so a block does not tint it; the rooms are a part of their own, `inside`. "
                          "Same solid shape as kit_foursquare, its two doors, and the furniture downstairs.")
        mh.far_copy(k, name + "_far", png.replace("_sheet", "_far_sheet"), far_shapes(st))
        op.export_painted(name + "_far", root, "The painted foursquare from far off: one surface, its own colours in the picture. No solid shape.")
        oc.reset()


if __name__ == "__main__":
    build(os.environ["OC_ONLY"].split(",") if "OC_ONLY" in os.environ else None)
