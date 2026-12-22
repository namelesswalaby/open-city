"""Oxgate's city hall, painted: limestone courses, windows, the marble foyer and the council chamber are pictures.

Run with:  python3 art/build.py oxgate_city_hall_painted
Today's shape and solid (art/oxgate_city_hall.py), on art/lib/oc_trade.py. The frieze stays blank for the game's words.
Council sat late: a mug is still on the speaker's desk, the gavel is out and somebody's coat hangs by the chamber door.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import oc_public as cv
import oc_painter as op
import oc_shape as sh
import oc_trade as ot

STONE, LIGHT, DARK, JOINT = "#c6bca4", "#ddd5c0", "#97907e", "#8f8672"
OAK, OAK_D, NAVY, BRASS, PLASTER = "#8a5c34", "#5a3a22", "#243456", "#c8a23f", "#e2dac4"
W, E, N, MS, PS, T = -27.0, 27.0, -27.0, 19.6, 23.8, 0.56
F1, F2, F3, COR, PAR, CEIL = 1.44, 6.44, 11.44, 16.0, 17.5, 6.08
FL = F1 + 0.03
DOORS = [(x, 2.8, F1, F1 + 3.4) for x in (-4.6, 0.0, 4.6)]
REAR = [(0.0, 2.4, F1, F1 + 2.8)]
XS = (-22.0, -17.0, -11.5, -4.6, 0.0, 4.6, 11.5, 17.0, 22.0)
NXS = (-22.0, -17.0, -11.5, -5.5, 5.5, 11.5, 17.0, 22.0)
ZS = (-21.0, -15.0, -9.0, -3.0, 3.0, 9.0, 14.5)
COLS = (-12.0, -7.2, -2.4, 2.4, 7.2, 12.0)


def facade(r, ground, upper, pilasters, st, front=False):
    """A whole side of the block, 0 to 16 m: rusticated plinth, three rows of windows, the belt courses."""
    cv.ashlar(r, STONE, JOINT, 1.4, 0.55, ("#beb39a", "#d2cab4"))
    plinth = r.box(0, 0, r.mw, F1)
    r.shade(plinth, "#8a8068", 0.75)
    for k in range(4):
        r.shade(r.box(0, 0.36 * k, r.mw, 0.36 * k + 0.05), "#3a3428", 0.55)
    for u in ground:
        cv.sash(r, u - 0.95, 2.5, u + 0.95, 5.1, "#4a3c24", LIGHT, bars=1, blind=float(st.rng.choice((0, 0, 0.3, 0.55))), seed=u)
    for u in upper:
        for y0, y1, head in ((7.5, 10.3, "flat"), (12.4, 14.8, "round")):
            cv.sash(r, u - 0.95, y0, u + 0.95, y1, "#4a3c24", LIGHT, head, 1, float(st.rng.choice((0, 0, 0.25, 0.5))),
                    lamp=0.55 if st.rng.random() < 0.08 else 0.0, seed=u + y0)
    for u in pilasters:
        r.fill(LIGHT, r.box(u - 0.77, F1, u + 0.77, COR))
        for d in (-0.35, 0.0, 0.35):
            r.shade(r.box(u + d - 0.07, F2 + 0.5, u + d + 0.07, COR - 1.0), "#7a7058", 0.4)
        r.shade(r.box(u + 0.77, F1, u + 0.95, COR), "#4a4030", 0.4)
    cv.band(r, F1 - 0.07, F1 + 0.09, LIGHT)
    cv.band(r, F2 - 0.16, F2 + 0.16, LIGHT)
    cv.band(r, F3 - 0.15, F3 + 0.15, LIGHT)
    r.shade(r.box(0, COR - 0.75, r.mw, COR - 0.28), "#3a3020", 0.4)
    cv.weather(r, 12, 0.35)


class Rng:
    def __init__(self, seed):
        import numpy as np
        self.rng = np.random.default_rng(seed)


def paint(s, st):
    p = {}
    dice = Rng(st["seed"] + 1)
    wide = E - W
    p["front"] = r = ot.block(s, "front", wide, COR, 18)
    facade(r, [x - W for x in (-22.0, -17.0, -11.5, 11.5, 17.0, 22.0)], [x - W for x in XS], (0.65, wide - 0.65), dice)
    for x in (-4.6, 0.0, 4.6):
        u = x - W
        r.fill(LIGHT, r.box(u - 1.65, F1, u + 1.65, F1 + 3.76))
        r.shade(r.box(u - 1.65, F1 + 3.4, u + 1.65, F1 + 3.46), "#4a4030", 0.6)
        r.fill(BRASS, r.oval(u, F1 + 4.25, 0.28, 0.28))
        r.fill("#2e2418", r.box(u - 1.4, F1, u + 1.4, F1 + 3.4))                    # cut away near; the far copy's door
    r.shade(r.box(13.0, F1, 41.0, F2), "#4a4030", 0.18)                            # under the portico
    p["rear"] = r = ot.block(s, "rear", wide, COR, 18)
    facade(r, [E - x for x in NXS], [E - x for x in XS], (0.65, wide - 0.65), dice)
    u = E
    r.fill(LIGHT, r.box(u - 1.45, F1, u + 1.45, F1 + 3.12))
    r.fill("#2e2418", r.box(u - 1.2, F1, u + 1.2, F1 + 2.8))
    r.fill("#3a4238", r.box(E - 24.4, 0.3, E - 23.2, 1.2))                          # a coal hatch nobody uses
    p["west"] = r = ot.block(s, "west", MS - N, COR, 18)
    facade(r, [z - N for z in ZS], [z - N for z in ZS], (0.65, MS - N - 0.65), dice)
    r.fill("#6a6e72", r.box(40.6, 0.25, 41.6, 1.2))
    p["east"] = r = ot.block(s, "east", MS - N, COR, 18)
    facade(r, [MS - z for z in ZS], [MS - z for z in ZS], (0.65, MS - N - 0.65), dice)
    r.fill("#4a5a4a", r.box(10.6, F1, 10.75, COR - 1.0))                            # a copper downpipe gone green

    p["cornice"] = r = ot.strip(s, "cornice", 6.0, 0.56, 36)
    r.fill(LIGHT)
    r.mottle(0.6, 0.3, 0.08)
    x = 0.05
    while x < 6.0:
        r.fill(STONE, r.box(x, 0.08, x + 0.22, 0.26))
        r.shade(r.box(x + 0.22, 0.08, x + 0.4, 0.26), "#3a3020", 0.55)
        x += 0.4
    r.shade(r.box(0, 0, 6, 0.08), "#3a3020", 0.5)
    r.light(r.box(0, 0.48, 6, 0.56), alpha=0.35)
    p["parapet"] = r = ot.strip(s, "parapet", 8.0, 1.46, 26)
    cv.ashlar(r, STONE, JOINT, 1.6, 0.6)
    x = 0.2
    while x < 6.4:
        r.shade((r.oval(x + 0.2, 0.55, 0.13, 0.3) + r.box(x + 0.13, 0.55, x + 0.27, 1.0)).clip(0, 1), "#3a3428", 0.55)
        x += 0.5
    r.fill(LIGHT, r.box(0, 1.2, 8, 1.46))
    r.shade(r.box(0, 1.12, 8, 1.2), "#3a3020", 0.45)
    p["cope"] = r = ot.flat(s, "coping", LIGHT, 0.12)
    p["roof"] = r = ot.block(s, "flat roof", 8.0, 8.0, 12)
    r.fill("#4a4c50")
    r.mottle(2.0, 2.0, 0.14)
    for k in range(1, 4):
        r.shade(r.box(0, 2.0 * k, 8, 2.0 * k + 0.07), "#14161a", 0.5)
    p["monitor"] = r = ot.strip(s, "lantern wall", 4.0, 2.7, 26)
    cv.ashlar(r, STONE, JOINT, 1.0, 0.45)
    r.fill(LIGHT, r.box(0.9, 1.1, 3.1, 2.3))
    r.fill("#26303a", r.box(1.05, 1.2, 2.95, 2.2))
    r.fill(LIGHT, r.box(1.96, 1.2, 2.04, 2.2))
    r.fill(LIGHT, r.box(0, 2.45, 4, 2.7))
    p["skylight"] = r = ot.block(s, "skylight", 12.0, 7.0, 24)
    r.fill("#5a8290")
    r.mottle(2.0, 1.5, 0.14, warm=False)
    for k in range(13):
        r.fill("#3c5a50", r.box(k * 1.0 - 0.05, 0, k * 1.0 + 0.05, 7))
    r.fill("#3c5a50", r.box(0, 3.4, 12, 3.55) + r.box(0, 0, 12, 0.2) + r.box(0, 6.8, 12, 7))
    r.light(r.line(1.0, 0, 5.0, 7, 0.8, 0.5), "#d8eef0", 0.3)
    r.fill("#8a9288", r.box(8.05, 0.2, 8.95, 3.4), 0.7)                              # one pane boarded

    p["shaft"] = r = ot.block(s, "column", 3.4, 12.1, 22)
    r.fill(LIGHT)
    r.mottle(0.6, 2.0, 0.07)
    x = 0.12
    while x < 3.4:
        r.shade(r.box(x - 0.05, 0.4, x + 0.05, 11.6), "#7a7058", 0.4)
        r.light(r.box(x + 0.05, 0.4, x + 0.1, 11.6), alpha=0.35)
        x += 0.28
    for y in (3.9, 7.8):
        r.shade(r.box(0, y, 3.4, y + 0.04), "#6a6050", 0.45)
    cv.weather(r, 4, 0.4)
    p["base"] = r = ot.flat(s, "bases", "#cfc7b2", 0.14)
    p["entab"] = r = ot.strip(s, "entablature", 6.0, 1.4, 30)
    r.fill(LIGHT)
    r.mottle(1.0, 0.6, 0.08)
    r.shade(r.box(0, 0.32, 6, 0.38) + r.box(0, 1.05, 6, 1.1), "#4a4030", 0.5)
    x = 0.1
    while x < 6.0:
        r.fill(STONE, r.box(x, 1.12, x + 0.24, 1.3))
        x += 0.42
    p["frieze"] = r = ot.block(s, "blank frieze", 18.4, 0.78, 40)
    r.fill("#e8e1cc")
    r.mottle(2.0, 0.6, 0.06)
    r.raised(0.08, 0.08, 18.32, 0.7, 0.07, sunk=True)
    for u in (0.45, 17.95):
        r.fill(BRASS, r.oval(u, 0.39, 0.13, 0.13))
    p["pediment"] = r = ot.block(s, "pediment", 29.2, 3.6, 30)
    cv.ashlar(r, STONE, JOINT, 1.2, 0.45)
    r.fill(LIGHT, r.oval(14.6, 1.35, 0.95, 0.95))                                    # a carved wreath round a key
    r.shade(r.oval(14.6, 1.35, 0.68, 0.68), "#5a5040", 0.5)
    r.fill(STONE, r.oval(14.6, 1.7, 0.22, 0.22) + r.box(14.54, 0.9, 14.66, 1.55) + r.box(14.66, 0.95, 14.86, 1.05) + r.box(14.66, 1.15, 14.8, 1.25))
    for d in (-1, 1):
        for k in range(1, 8):
            r.shade(r.oval(14.6 + d * (1.0 + 0.6 * k), 0.95 - 0.04 * k, 0.34, 0.2), "#5a5040", 0.38)
            r.light(r.oval(14.6 + d * (1.0 + 0.6 * k), 1.05 - 0.04 * k, 0.26, 0.1), alpha=0.35)
    r.shade(r.box(0, 0, 29.2, 0.14), "#3a3020", 0.5)
    for a, b in (((0, 0), (14.6, 3.6)), ((14.6, 3.6), (29.2, 0))):
        r.fill(LIGHT, r.line(a[0], a[1] - 0.12, b[0], b[1] - 0.12, 0.42))
    p["step"] = r = ot.strip(s, "tread", 6.0, 0.4, 36)
    r.fill("#cac2ae")
    r.mottle(0.4, 0.2, 0.12)
    for x in (0.0, 2.0, 4.0):
        r.shade(r.box(x, 0, x + 0.025, 0.4), "#4a4438", 0.6)
    p["riser"] = r = ot.strip(s, "riser", 6.0, 0.18, 44)
    r.fill("#b8b09c")
    r.mottle(0.4, 0.2, 0.12)
    r.light(r.box(0, 0.13, 6, 0.18), alpha=0.5)
    r.shade(r.box(0, 0, 6, 0.05), "#2a2620", 0.5)
    p["cheek"] = r = ot.strip(s, "cheek walls", 3.0, 1.84, 30)
    cv.ashlar(r, DARK, "#6a6454", 1.1, 0.46)
    cv.weather(r, 1, 0.5)
    p["bronze"] = ot.flat(s, "bronze", "#5a4c30", 0.2)
    p["lamp"] = r = ot.block(s, "lamp", 0.48, 0.48, 80)
    r.fill("#5a4c30")
    r.fill("#f4d488", r.box(0.07, 0.07, 0.41, 0.41))
    r.fill("#5a4c30", r.box(0.22, 0.0, 0.26, 0.48))
    op.glows(r, 0.07, 0.07, 0.41, 0.41)
    p["leaf"] = r = ot.block(s, "bronze leaf", 1.24, 3.3, 52)
    cv.door(r, 0.04, 0.0, 1.2, 3.24, "#6a5430", glass=False, pair=False)
    p["oak leaf"] = r = ot.block(s, "oak leaf", 1.06, 2.74, 52)
    cv.door(r, 0.04, 0.0, 1.02, 2.7, OAK_D, pair=False)

    # ---- indoors
    p["marble"] = r = ot.strip(s, "marble floor", 6.0, 6.0, 40)
    r.fill("#d6d0c2")
    r.mottle(0.9, 0.9, 0.1)
    for i in range(5):
        for j in range(5):
            if (i + j) % 2:
                r.fill("#8e8a80", r.box(1.2 * i, 1.2 * j, 1.2 * i + 1.2, 1.2 * j + 1.2), 0.75)
    for k in range(6):
        r.shade(r.line(float(r.rng.uniform(0.5, 5.5)), float(r.rng.uniform(0, 6)), float(r.rng.uniform(0.5, 5.5)), float(r.rng.uniform(0, 6)), 0.02), "#6a6458", 0.35)
    p["carpet"] = r = ot.block(s, "chamber carpet", 31.0, 23.0, 22)                  # v = 9.0 - z
    r.fill(NAVY)
    r.mottle(0.12, 0.12, 0.14)
    r.fill(BRASS, r.box(0.7, 0.7, 30.3, 22.3))
    r.fill(NAVY, r.box(0.95, 0.95, 30.05, 22.05))
    r.mottle(1.6, 1.6, 0.08)
    for i in range(15):
        for j in range(11):
            r.fill("#3a5080", r.oval(1.9 + 2.0 * i, 1.9 + 1.9 * j, 0.14, 0.14))
    r.shade(r.box(14.0, 0, 17.0, 12.8, 0.8), "#080c18", 0.3)                         # the aisle, worn
    p["ceiling"] = r = ot.strip(s, "coffers", 6.0, 5.0, 20)
    r.fill(PLASTER)
    r.mottle(1.4, 1.4, 0.06)
    for i in range(2):
        r.raised(0.4 + 3.0 * i, 0.5, 2.6 + 3.0 * i, 4.5, 0.22, sunk=True)
        r.fill("#fff0bc", r.oval(1.5 + 3.0 * i, 2.5, 0.42, 0.42))
        r.fill(BRASS, r.oval(1.5 + 3.0 * i, 2.5, 0.5, 0.5) * (1 - r.oval(1.5 + 3.0 * i, 2.5, 0.42, 0.42)))
    p["hall"] = r = ot.strip(s, "hall wall", 5.0, CEIL - F1, 40)
    cv.room(r, PLASTER, "#a8a296", 1.3, "#5a4a36")
    for x in (0.0, 2.5):
        r.shade(r.line(x + 0.3, 0.3, x + 1.8, 0.9, 0.03), "#5a564c", 0.5)
    r.fill(LIGHT, r.box(0, CEIL - F1 - 0.34, 5.0, CEIL - F1 - 0.16))
    p["oak"] = r = ot.strip(s, "oak panelling", 5.0, CEIL - F1, 40)
    r.fill(OAK)
    r.mottle(0.12, 1.6, 0.14)
    for i in range(4):
        for y0, y1 in ((0.3, 1.2), (1.45, 3.7)):
            r.raised(0.12 + 1.25 * i, y0, 1.13 + 1.25 * i, y1, 0.07, sunk=True)
    r.fill(OAK_D, r.box(0, 0, 5, 0.16) + r.box(0, 3.88, 5, 4.06))
    r.fill(PLASTER, r.box(0, 4.06, 5, CEIL - F1))
    ot.under(r, 0.45, 0.7)
    p["pane in"] = r = ot.block(s, "window from indoors", 2.3, 3.0, 36)
    r.fill(OAK_D)
    r.fill(LIGHT, r.box(0.1, 0.12, 2.2, 2.9))
    ot.glazing(r, 0.22, 0.28, 2.08, 2.78, panes=2, frame="#4a3c24", day=True)
    r.fill("#4a3c24", r.box(0.2, 1.5, 2.1, 1.57))
    for a, b in ((0.0, 0.4), (1.9, 2.3)):
        r.fill("#6a2a30", r.box(a, 0.05, b, 2.95))
        r.shade(r.box((a + b) / 2 - 0.03, 0.05, (a + b) / 2 + 0.03, 2.95), "#20080c", 0.6)
    p["seal"] = r = ot.block(s, "city seal and flags", 7.0, 3.6, 50)                  # hung behind the mayor
    r.fill(OAK_D)
    r.raised(0.1, 0.1, 6.9, 3.5, 0.1, sunk=True)
    r.fill(BRASS, r.oval(3.5, 1.9, 0.95, 0.95))
    r.fill("#2a5a7a", r.oval(3.5, 1.9, 0.74, 0.74))
    r.fill("#3a6a3a", r.box(2.8, 1.2, 4.2, 1.75) * r.oval(3.5, 1.9, 0.74, 0.74))
    r.fill("#5a6a78", r.box(3.0, 1.75, 4.0, 1.85))                                    # the river and the gate
    for d in (-0.34, 0.24):
        r.fill("#e8e0c8", r.box(3.5 + d, 1.75, 3.6 + d, 2.3))
    r.fill("#e8e0c8", r.box(3.16, 2.3, 3.84, 2.4))
    cv.flag(r, 0.6, 0.15, 1.3, 3.0)
    cv.flag(r, 5.2, 0.15, 1.3, 3.0)
    p["board"] = r = ot.block(s, "notices and clock", 4.0, 2.6, 50)
    r.fill("#5a3a22")
    r.fill("#2a2a28", r.box(0.1, 0.1, 2.5, 2.1))                                      # the directory, letters not yet in
    for k in range(7):
        r.fill("#8a887c", r.box(0.25, 0.3 + 0.24 * k, 1.5 + 0.3 * (k % 3), 0.36 + 0.24 * k), 0.8)
    r.fill("#b8945c", r.box(2.62, 0.1, 3.9, 1.6))
    for x, y, c in ((2.7, 0.3, "#f0eadc"), (3.3, 0.5, "#e8d870"), (2.8, 1.0, "#a8c8d8"), (3.35, 1.05, "#f0eadc")):
        r.fill(c, r.box(x, y, x + 0.42, y + 0.48))
        r.fill("#c03a30", r.oval(x + 0.21, y + 0.43, 0.035, 0.035))
    r.fill(BRASS, r.oval(3.25, 2.1, 0.38, 0.38))
    r.fill("#f0eadc", r.oval(3.25, 2.1, 0.3, 0.3))
    r.fill("#1c1c22", r.line(3.25, 2.1, 3.25, 2.34, 0.035) + r.line(3.25, 2.1, 3.42, 2.02, 0.05))
    p["coat"] = r = ot.block(s, "coat by the door", 1.2, 2.0, 60)
    r.fill(OAK)
    r.mottle(0.12, 1.0, 0.14)
    cv.figure_coat(r, 0.55, 0.55, "#4a4438", "#3a342c")
    r.fill("#2a2a30", r.box(0.2, 0.1, 0.36, 0.5))                                     # and an umbrella
    p["desk"] = r = ot.block(s, "council desk", 8.4, 1.06, 56)
    r.fill(OAK)
    r.mottle(0.1, 0.8, 0.12)
    for k in range(7):
        r.raised(0.15 + 1.18 * k, 0.14, 1.18 + 1.18 * k, 0.86, 0.05, sunk=True)
        r.fill(BRASS, r.box(0.45 + 1.18 * k, 0.55, 0.88 + 1.18 * k, 0.7))             # blank name plates
    r.fill(OAK_D, r.box(0, 0, 8.4, 0.1))
    p["desk top"] = r = ot.block(s, "desk top", 8.6, 1.08, 44)
    r.fill("#cfc8ba")
    r.mottle(0.5, 0.3, 0.14)
    for x in (1.0, 2.6, 4.3, 5.9, 7.4):
        r.fill("#f0ecdc", r.poly([(x, 0.25), (x + 0.45, 0.3), (x + 0.4, 0.75), (x - 0.04, 0.7)]))
        r.fill("#26262c", r.oval(x + 0.66, 0.75, 0.07, 0.07))
    r.fill("#5a3a22", r.box(4.85, 0.3, 5.3, 0.45) + r.box(5.05, 0.45, 5.1, 0.85))     # the gavel
    p["dais"] = r = ot.strip(s, "dais", 4.0, 0.36, 36)
    r.fill(OAK_D)
    r.mottle(0.6, 0.2, 0.14)
    r.fill(BRASS, r.box(0, 0.3, 4, 0.36))
    p["dais top"] = ot.flat(s, "dais boards", "#6a4428", 0.18, 64, 32)
    p["bench"] = r = ot.strip(s, "bench", 3.07, 0.5, 40)
    r.fill(OAK)
    r.mottle(0.6, 0.12, 0.14)
    r.fill(OAK_D, r.box(0, 0, 0.14, 0.5))
    r.shade(r.box(0, 0.42, 3.07, 0.5), "#20100a", 0.4)
    p["podium"] = r = ot.block(s, "speaker's desk", 0.86, 1.24, 64)
    r.fill(OAK_D)
    r.raised(0.1, 0.12, 0.76, 1.0, 0.06, sunk=True)
    r.fill(BRASS, r.oval(0.43, 0.62, 0.16, 0.16))
    p["podium top"] = r = ot.block(s, "speaker's notes", 0.86, 0.66, 80)
    r.fill(OAK)
    r.fill("#f0ecdc", r.box(0.18, 0.14, 0.58, 0.52))
    for k in range(5):
        r.shade(r.box(0.22, 0.2 + 0.06 * k, 0.52, 0.215 + 0.06 * k), "#202028", 0.6)
    r.fill("#c8483a", r.oval(0.72, 0.46, 0.08, 0.08))
    r.fill("#3a241a", r.oval(0.72, 0.46, 0.05, 0.05))
    p["pillar"] = r = ot.block(s, "foyer pillar", 0.72, CEIL - F1, 44)
    r.fill("#d8d2c4")
    r.mottle(0.3, 0.8, 0.14)
    for k in range(5):
        x, y = float(r.rng.uniform(0.1, 0.6)), float(r.rng.uniform(0.3, 4.0))
        r.shade(r.line(x, y, x + 0.18, y + 0.5, 0.018), "#5a5448", 0.45)
    r.fill(DARK, r.box(0, 0, 0.72, 0.35))
    r.fill(BRASS, r.box(0, CEIL - F1 - 0.45, 0.72, CEIL - F1 - 0.3))
    return p


def from_far(t, p):
    """Under 120 triangles: flat walls, the cornice line, the lantern, one post a column and the steps as slopes."""
    for way, at, lo, hi, r in (("south", MS, W, E, "front"), ("north", N, W, E, "rear"), ("west", W, N, MS, "west"), ("east", E, N, MS, "east")):
        t.face(way, lo, hi, 0, COR, at, p[r], whole=True)
    for way, at, lo, hi in (("south", MS, W, E), ("north", N, W, E), ("east", E, N, MS), ("west", W, N, MS)):
        t.face(way, lo, hi, COR - 0.28, PAR + 0.24, at, p["parapet"], whole=True, ground=False)
    t.flat_up(W, E, N, MS, COR + 0.49, p["roof"], whole=True)
    lantern(t, p, COR + 0.49)
    for x in COLS:
        t.face("south", x - 0.55, x + 0.55, F1, 14.55, PS - 0.2, p["shaft"], whole=True)
    for way, at, lo, hi in (("south", PS + 0.4, -14.3, 14.3), ("east", 14.3, MS, PS + 0.4), ("west", -14.3, MS, PS + 0.4)):
        t.face(way, lo, hi, 14.55, 16.28, at, p["entab"], whole=True, ground=False)
    pediment(t, p)
    for way, at, lo, hi in (("south", PS, -14.0, 14.0), ("east", 14.0, MS, PS), ("west", -14.0, MS, PS)):
        t.face(way, lo, hi, 0, F1, at, p["cheek"], whole=True)
    sh.shape(t, p["step"], [(-12, 0, PS + 3.2), (12, 0, PS + 3.2), (12, F1, PS), (-12, F1, PS)], [(0, 0), (6, 0), (6, 0.4), (0, 0.4)], 0.95)
    sh.shape(t, p["step"], [(1.9, 0, N - 2.72), (-1.9, 0, N - 2.72), (-1.9, F1, N), (1.9, F1, N)], [(0, 0), (3.8, 0), (3.8, 0.4), (0, 0.4)], 0.95)
    for x in (-12.75, 12.75):
        t.box((x, 1.0, PS + 1.6), (1.5, 2.0, 3.2), p["cheek"], sides="SEW")


def lantern(t, p, foot):
    """The glazed roof lantern over the middle of the building."""
    for way, at, lo, hi in (("south", 5.5, -11.0, 11.0), ("north", -12.5, -11.0, 11.0), ("east", 11.0, -12.5, 5.5), ("west", -11.0, -12.5, 5.5)):
        t.face(way, lo, hi, foot, COR + 1.85, at, p["monitor"], Y0=COR - 0.85, ground=False)
    lo = [(-11.2, 17.85, 5.7), (11.2, 17.85, 5.7), (11.2, 17.85, -12.7), (-11.2, 17.85, -12.7)]
    hi = [(-5.0, 20.1, -0.5), (5.0, 20.1, -0.5), (5.0, 20.1, -6.5), (-5.0, 20.1, -6.5)]
    for i in range(4):
        j = (i + 1) % 4
        sh.shape(t, p["skylight"], [lo[i], lo[j], hi[j], hi[i]], [(0, 0), (12, 0), (9, 7), (3, 7)])
    sh.shape(t, p["skylight"], hi, [(3, 1), (9, 1), (9, 6), (3, 6)])


def pediment(t, p):
    front, back, top = 24.25, 19.35, 19.88
    sh.shape(t, p["pediment"], [(-14.6, 16.28, front), (14.6, 16.28, front), (0, top, front)], [(0, 0), (29.2, 0), (14.6, 3.6)])
    sh.shape(t, p["pediment"], [(14.6, 16.28, back), (-14.6, 16.28, back), (0, top, back)], [(0, 0), (29.2, 0), (14.6, 3.6)])
    for x in (-14.6, 14.6):
        pts = [(x, 16.28, front), (x, 16.28, back), (0, top, back), (0, top, front)]
        if x < 0:
            pts = [pts[1], pts[0], pts[3], pts[2]]
        sh.shape(t, p["cope"], pts, [(0, 0), (1, 0), (1, 0.7), (0, 0.7)], 1.0 if x > 0 else 0.92)


def outside(t, p, far):
    if far:
        from_far(t, p)
        return
    t.wall("south", MS, W, E, 0, COR, p["front"], DOORS)
    t.wall("north", N, W, E, 0, COR, p["rear"], REAR)
    t.face("west", N, MS, 0, COR, W, p["west"], whole=True)
    t.face("east", N, MS, 0, COR, E, p["east"], whole=True)
    # the cornice, the parapet and the flat roof with its lantern
    a, b, c, d = W - 0.75, E + 0.75, N - 0.75, MS + 0.75
    for way, at, lo, hi in (("south", d, a, b), ("north", c, a, b), ("east", b, c, d), ("west", a, c, d)):
        t.face(way, lo, hi, COR - 0.28, COR + 0.28, at, p["cornice"], ground=False)
    for u0, u1, v0, v1 in ((a, b, c, N), (a, b, MS, d), (a, W, N, MS), (E, b, N, MS)):
        t.flat_up(u0, u1, v0, v1, COR - 0.28, p["cope"], down=True, whole=True)
        t.flat_up(u0, u1, v0, v1, COR + 0.28, p["cope"], whole=True)
    for way, at, lo, hi in (("south", MS, W - 0.1, E + 0.1), ("north", N, W - 0.1, E + 0.1), ("east", E, N, MS), ("west", W, N, MS)):
        t.face(way, lo, hi, COR + 0.28, PAR + 0.24, at, p["parapet"], ground=False)
    ia, ib, ic, idd = W + 0.72, E - 0.72, N + 0.72, MS - 0.72
    for way, at, lo, hi in (("south", ic, ia, ib), ("north", idd, ia, ib), ("east", ia, ic, idd), ("west", ib, ic, idd)):
        t.face(way, lo, hi, COR + 0.28, PAR + 0.24, at, p["parapet"], ground=False)
    for u0, u1, v0, v1 in ((W, E, N, ic), (W, E, idd, MS), (W, ia, ic, idd), (ib, E, ic, idd)):
        t.flat_up(u0, u1, v0, v1, PAR + 0.24, p["cope"], whole=True)
    t.flat_up(ia, ib, ic, idd, COR + 0.49, p["roof"], whole=True)
    lantern(t, p, COR + 0.49)
    # the portico: floor, columns, entablature, pediment
    for way, at, lo_, hi_ in (("south", PS, -14.0, 14.0), ("east", 14.0, MS, PS), ("west", -14.0, MS, PS)):
        t.face(way, lo_, hi_, 0, F1 + 0.02, at, p["cheek"])
    t.flat_up(-14.15, 14.15, MS, PS + 0.07, F1 + 0.02, p["step"])
    for x in COLS:
        cv.column(t, p["shaft"], p["base"], x, PS - 0.65, F1, 14.55)
    a, b, c, d = -14.3, 14.3, MS - 0.2, PS + 0.4
    for way, at, lo_, hi_ in (("south", d, a, b), ("east", b, c, d), ("west", a, c, d)):
        t.face(way, lo_, hi_, 14.55, 15.95, at, p["entab"], ground=False)
    t.flat_up(a, b, c, d, 14.55, p["base"], down=True, whole=True)
    t.face("south", -9.2, 9.2, 14.86, 15.64, d + 0.02, p["frieze"], whole=True, ground=False)
    for way, at, lo_, hi_ in (("south", d + 0.2, -14.9, 14.9), ("east", 14.9, c, d + 0.2), ("west", -14.9, c, d + 0.2)):
        t.face(way, lo_, hi_, 15.92, 16.28, at, p["cornice"], ground=False)
    t.flat_up(-14.9, 14.9, c, d + 0.2, 16.28, p["cope"], whole=True)
    pediment(t, p)
    # the front steps, their cheek walls and lamps; the rear steps
    cv.steps(t, p["step"], p["riser"], 0.0, 24.0, F1, PS, 0.4, 0.18, 8)
    for x in (-12.75, 12.75):
        t.box((x, 0.92, PS + 1.6), (1.5, 1.84, 3.2), p["cheek"], sides="SEW")
        t.box((x, 1.92, PS + 1.6), (1.7, 0.2, 3.4), p["base"], sides="SNEWU")
        t.box((x, 2.75, PS + 2.55), (0.22, 1.48, 0.22), p["bronze"], sides="SNEW")
        t.box((x, 3.68, PS + 2.55), (0.48, 0.48, 0.48), p["lamp"], sides="SNEWU")
    cv.steps(t, p["step"], p["riser"], 0.0, 3.8, F1, N, 0.34, 0.18, 8, way=-1, open_sides=True)
    for x, w, h, at0, at1 in [(x, 2.8, 3.4, MS - T, MS) for x in (-4.6, 0.0, 4.6)] + [(0.0, 2.4, 2.8, N, N + T)]:
        reveals(t, p["base"], "x", at0, at1, x, w, h)
    for x in (-4.6, 0.0, 4.6):
        for ds in (-1, 1):
            t.box((x + ds * 1.32, F1 + 1.66, MS - T - 0.66), (0.08, 3.3, 1.24), p["leaf"], sides="EW")
    for ds in (-1, 1):
        t.box((ds * 1.12, F1 + 1.38, N + T + 0.56), (0.08, 2.74, 1.06), p["oak leaf"], sides="EW")


def reveals(t, r, along, a0, a1, mid, wide, high):
    """The sides, head and sill of a doorway through a wall from a0 to a1."""
    x0, x1 = mid - wide / 2, mid + wide / 2
    if along == "x":
        t.face("east", a0, a1, F1, F1 + high, x0, r, whole=True)
        t.face("west", a0, a1, F1, F1 + high, x1, r, whole=True)
        t.flat_up(x0, x1, a0, a1, F1 + high, r, down=True, whole=True)
        t.flat_up(x0, x1, a0, a1, FL, r, whole=True)
    else:
        t.face("south", a0, a1, F1, F1 + high, x0, r, whole=True)
        t.face("north", a0, a1, F1, F1 + high, x1, r, whole=True)
        t.flat_up(a0, a1, x0, x1, F1 + high, r, down=True, whole=True)
        t.flat_up(a0, a1, x0, x1, FL, r, whole=True)


def inside(t, p):
    a, b, c, d = W + T, E - T, N + T, MS - T
    t.flat_up(a, b, c, d, FL, p["marble"])
    t.flat_up(-15.5, 15.5, -14.0, 9.0, FL + 0.02, p["carpet"], whole=True)
    t.flat_up(a, b, c, d, CEIL, p["ceiling"], down=True)
    # the outer walls from indoors, with their windows
    t.wall("north", d, a, b, F1, CEIL, p["hall"], DOORS)
    t.wall("south", c, a, b, F1, CEIL, p["hall"], REAR)
    t.face("east", c, d, F1, CEIL, a, p["hall"])
    t.face("west", c, d, F1, CEIL, b, p["hall"])
    for x in (-22.0, -17.0, -11.5, 11.5, 17.0, 22.0):
        t.face("north", x - 1.15, x + 1.15, 2.3, 5.3, d - 0.02, p["pane in"], whole=True, ground=False)
    for x in NXS:
        t.face("south", x - 1.15, x + 1.15, 2.3, 5.3, c + 0.02, p["pane in"], whole=True, ground=False)
    for z in ZS:
        t.face("east", z - 1.15, z + 1.15, 2.3, 5.3, a + 0.02, p["pane in"], whole=True, ground=False)
        t.face("west", z - 1.15, z + 1.15, 2.3, 5.3, b - 0.02, p["pane in"], whole=True, ground=False)
    # the partitions
    front = [(0.0, 5.2, F1, F1 + 3.4), (-19.0, 2.4, F1, F1 + 2.8), (19.0, 2.4, F1, F1 + 2.8)]
    rear = [(0.0, 4.2, F1, F1 + 3.0)]
    side = [(-2.5, 3.0, F1, F1 + 3.0)]
    t.wall("south", 9.69, a, b, F1, CEIL, p["hall"], front)
    t.wall("north", 9.31, -16.0, 16.0, F1, CEIL, p["oak"], front[:1])
    for x0, x1, hole in ((a, -16.0, front[1:2]), (16.0, b, front[2:])):
        t.wall("north", 9.31, x0, x1, F1, CEIL, p["hall"], hole)
    t.wall("south", -14.31, a, b, F1, CEIL, p["oak"], rear)
    t.wall("north", -14.69, a, b, F1, CEIL, p["hall"], rear)
    for x, inward, outward in ((-16.0, "east", "west"), (16.0, "west", "east")):
        s = 1 if x < 0 else -1
        t.wall(inward, x + s * 0.17, -14.31, 9.31, F1, CEIL, p["oak"], side)
        t.wall(outward, x - s * 0.17, -14.31, 9.31, F1, CEIL, p["hall"], side)
        reveals(t, p["dais"], "z", x - 0.17, x + 0.17, -2.5, 3.0, 3.0)
    for x, w, h in ((0.0, 5.2, 3.4), (-19.0, 2.4, 2.8), (19.0, 2.4, 2.8)):
        reveals(t, p["base"], "x", 9.31, 9.69, x, w, h)
    reveals(t, p["base"], "x", -14.69, -14.31, 0.0, 4.2, 3.0)
    # the foyer
    for x in (-7.2, 7.2):
        t.box((x, (F1 + CEIL) / 2, 14.5), (0.72, CEIL - F1, 0.72), p["pillar"], sides="SNEW")
    t.face("south", -12.6, -8.6, 2.5, 5.1, 9.71, p["board"], whole=True, ground=False)
    t.face("north", -14.0, -10.0, 1.9, 4.5, d - 0.04, p["board"], whole=True, ground=False)
    # the council chamber
    t.face("south", -3.5, 3.5, 2.3, 5.9, -14.29, p["seal"], whole=True, ground=False)
    t.face("north", 3.3, 4.5, F1, F1 + 2.0, 9.29, p["coat"], whole=True, ground=False)
    t.box((0, F1 + 0.18, -10.6), (14.6, 0.36, 4.4), p["dais"], sides="SNEWU", per={"U": p["dais top"]})
    t.box((0, F1 + 0.88, -9.2), (8.4, 1.06, 0.95), p["desk"], sides="SNEW")
    t.box((0, F1 + 1.44, -9.2), (8.6, 0.1, 1.08), p["desk top"], sides="SNEWU")
    for x in (-5.6, 5.6):
        t.box((x, F1 + 0.88, -8.3), (3.4, 1.06, 0.95), p["desk"], sides="SNEW")
        t.box((x, F1 + 1.44, -8.3), (3.56, 0.1, 1.08), p["desk top"], sides="SNEWU")
    t.box((0, F1 + 0.62, -4.2), (0.86, 1.24, 0.66), p["podium"], sides="SNEWU", per={"U": p["podium top"]})
    for z in (-0.4, 2.0, 4.4, 6.8):
        for x in (-6.8, 6.8):
            t.box((x, F1 + 0.24, z), (9.2, 0.48, 0.56), p["bench"], sides="SNEWU")
            t.box((x, F1 + 0.68, z + 0.24), (9.2, 0.5, 0.1), p["bench"], sides="SNEWU")


def model(t, p, st, far):
    outside(t, p, far)
    if far:
        return
    t.inside()
    inside(t, p)


ot.build(__file__, "oxgate_city_hall", {"": {"seed": 63}}, paint, model,
         "Oxgate City Hall, painted: limestone on a rusticated plinth, a six-column portico with a blank frieze and carved "
         "pediment, eight steps and lamps, a glazed roof lantern, three open bronze portals and the back door, the marble "
         "foyer and the walkable council chamber with its dais, flags, desks and gallery benches.")
