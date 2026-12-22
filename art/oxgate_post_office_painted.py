"""Oxgate's main post office, painted: limestone, tall windows, the sorting wing and the hall of counters are pictures.

Run with:  python3 art/build.py oxgate_post_office_painted
Today's shape and solid (art/oxgate_post_office.py), on art/lib/oc_trade.py. The frieze stays blank for the game's words.
A clerk's cardigan hangs behind the grilles, a parcel tied with string waits on a desk and one box door is left open.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np

import oc_public as cv
import oc_painter as op
import oc_shape as sh
import oc_trade as ot

STONE, LIGHT, DARK, GRANITE, BRONZE = "#c8c0aa", "#dcd6c4", "#948e7e", "#6e6c6a", "#5a4828"
BRASS, MAHOG, PLASTER, BLUE, MARBLE = "#c8a23f", "#5a2e1e", "#e0dac8", "#1e4a8a", "#d8d2c6"
W, E, N, FS, MN, T = -27.0, 27.0, -27.0, 22.5, -5.5, 0.5
SW, SE, F1, COR, PAR, SR = -25.0, 25.0, 1.44, 11.64, 13.0, 6.8
CEIL, FL = 6.28, 1.47
DOORS = [(x, 2.6, F1, F1 + 3.2) for x in (-6.0, 0.0, 6.0)]
WINGS = (-22.0, -17.0, -11.5, 11.5, 17.0, 22.0)
UP = (-22.0, -17.0, -11.8, -6.0, 0.0, 6.0, 11.8, 17.0, 22.0)
ZS = (-1.5, 3.8, 9.2, 14.5, 19.2)
PIERS = (-14.4, -9.2, -3.0, 3.0, 9.2, 14.4)
DOCKS = (-12.0, -4.0, 4.0, 12.0)


def stonework(r, w=1.5, h=0.6):
    cv.ashlar(r, STONE, "#8f8874", w, h, ("#c0b8a0", "#d2cbb6"))


def facade(r, ground, upper, dice):
    """A side of the public block, 0 to 13 m: granite base, the two rows of windows and the attic."""
    stonework(r)
    base = r.box(0, 0, r.mw, F1)
    r.fill(GRANITE, base)
    for k in range(3):
        r.shade(r.box(0, 0.48 * k, r.mw, 0.48 * k + 0.05), "#222224", 0.6)
    r.light(r.box(0, F1 - 0.1, r.mw, F1), alpha=0.3)
    for u in ground:
        cv.sash(r, u - 1.05, 2.45, u + 1.05, 5.45, BRONZE, LIGHT, bars=2, blind=float(dice.choice((0, 0, 0.3, 0.5))), seed=u)
        r.fill(BRONZE, r.box(u - 1.05, 4.5, u + 1.05, 4.6))
    for u in upper:
        r.fill(DARK, r.box(u - 1.05, 6.0, u + 1.05, 7.2), 0.6)                       # a carved spandrel
        r.raised(u - 0.9, 6.1, u + 0.9, 7.1, 0.09, sunk=True)
        cv.sash(r, u - 1.05, 7.6, u + 1.05, 10.45, BRONZE, LIGHT, bars=2, blind=float(dice.choice((0, 0, 0.25, 0.6))),
                lamp=0.55 if dice.random() < 0.08 else 0.0, seed=u + 9)
    r.fill(LIGHT, r.box(0, COR - 0.55, r.mw, COR + 0.25))
    x = 0.15
    while x < r.mw:
        r.shade(r.box(x, COR - 0.45, x + 0.18, COR - 0.15), "#4a4434", 0.55)
        x += 0.55
    r.shade(r.box(0, COR - 0.8, r.mw, COR - 0.55), "#3a3428", 0.45)
    r.shade(r.box(0, COR + 0.25, r.mw, COR + 0.32), "#3a3428", 0.4)
    cv.band(r, PAR - 0.14, PAR, LIGHT)
    cv.weather(r, 14, 0.35)


def paint(s, st):
    p = {}
    dice = np.random.default_rng(st["seed"] + 1)
    wide = E - W
    p["front"] = r = ot.block(s, "front", wide, PAR, 18)
    facade(r, [x - W for x in WINGS], [x - W for x in UP], dice)
    for x in (-6.0, 0.0, 6.0):
        u = x - W
        r.fill(BRONZE, r.box(u - 1.55, F1, u + 1.55, F1 + 3.56))
        r.fill("#2a2016", r.box(u - 1.3, F1, u + 1.3, F1 + 3.2))                    # cut away near; the far copy's door
        r.fill(BRONZE, r.box(u - 1.45, F1 + 3.55, u + 1.45, F1 + 4.85))
        op.pane(r, u - 1.3, F1 + 3.6, u + 1.3, F1 + 4.72, warm=0.6, seed_x=x)
        for k in (-0.65, 0.0, 0.65):
            r.fill(BRONZE, r.box(u + k - 0.04, F1 + 3.6, u + k + 0.04, F1 + 4.72))
    p["rear"] = r = ot.block(s, "block back", wide, PAR, 14)                        # u = 27 - x
    facade(r, [], [E - x for x in UP], dice)
    for name, u in (("west", lambda z: z - MN), ("east", lambda z: FS - z)):
        p[name] = r = ot.block(s, name, FS - MN, PAR, 18)
        facade(r, [u(z) for z in ZS], [u(z) for z in ZS], dice)
    p["east"].fill("#4a5a4a", p["east"].box(2.4, F1, 2.55, COR - 1.0))

    p["sort rear"] = r = ot.block(s, "loading dock", SE - SW, SR, 18)               # u = 25 - x
    stonework(r)
    r.fill(GRANITE, r.box(0, 0, 50, F1))
    for k, x in enumerate(DOCKS):
        u = SE - x
        r.fill(LIGHT, r.box(u - 1.85, F1, u + 1.85, F1 + 3.51))
        r.fill("#6a7278", r.box(u - 1.7, F1, u + 1.7, F1 + 3.3))
        top = F1 + 3.3
        for j in range(11):
            r.shade(r.box(u - 1.7, F1 + 0.3 * j, u + 1.7, F1 + 0.3 * j + 0.06), "#1c2024", 0.55)
        r.fill("#e8c030", r.box(u - 1.7, F1, u + 1.7, F1 + 0.14))
        r.fill("#222226", r.box(u - 1.5, 0.5, u - 1.2, 1.3) + r.box(u + 1.2, 0.5, u + 1.5, 1.3))     # bumpers
        r.fill("#e8e4d8", r.oval(u, top - 0.35, 0.22, 0.22))
        r.fill(BLUE, r.box(u - 0.03, top - 0.48, u + 0.03, top - 0.22))
        if k == 2:                                                                  # one left part open
            r.fill("#181410", r.box(u - 1.7, F1, u + 1.7, F1 + 0.9))
            for j, c in enumerate(("#b8945c", "#a8844c", "#c8a46c")):
                r.fill(c, r.box(u - 1.3 + 0.8 * j, F1, u - 0.6 + 0.8 * j, F1 + 0.4 + 0.15 * (j % 2)))
    r.shade(r.box(8.0, 3.4, 42.0, 4.95), "#2a241c", 0.45)                            # the canopy's shade
    cv.weather(r, 14, 0.5)
    p["sort side"] = r = ot.block(s, "sorting side", MN - N, SR, 18)
    stonework(r)
    r.fill(GRANITE, r.box(0, 0, 21.5, F1))
    for u in (5.0, 10.5, 16.0):
        cv.sash(r, u - 1.6, 3.2, u + 1.6, 5.6, BRONZE, LIGHT, bars=3, seed=u)
    cv.band(r, SR - 0.3, SR, LIGHT)
    cv.weather(r, 7, 0.4)

    p["pier"] = r = ot.block(s, "fluted pier", 1.35, COR - 0.6 - F1, 34)
    r.fill(LIGHT)
    r.mottle(0.6, 2.0, 0.07)
    for x in (0.28, 0.54, 0.81, 1.07):
        r.shade(r.box(x - 0.06, 0.6, x + 0.06, 8.6), "#7a725c", 0.45)
        r.light(r.box(x + 0.06, 0.6, x + 0.11, 8.6), alpha=0.35)
    r.fill(GRANITE, r.box(0, 0, 1.35, 0.4))
    r.fill(STONE, r.box(0, 8.85, 1.35, 9.6))
    r.fill(BRONZE, r.oval(0.675, 9.2, 0.24, 0.24))
    cv.weather(r, 1, 0.35)
    p["cope"] = r = ot.flat(s, "coping", LIGHT, 0.12)
    p["corn"] = r = ot.strip(s, "cornice", 6.0, 0.8, 30)
    r.fill(LIGHT)
    r.mottle(0.6, 0.3, 0.08)
    r.shade(r.box(0, 0.22, 6, 0.3), "#3a3428", 0.45)
    x = 0.05
    while x < 6.0:
        r.shade(r.box(x, 0.3, x + 0.18, 0.5), "#3a3428", 0.5)
        x += 0.4
    r.light(r.box(0, 0.7, 6, 0.8), alpha=0.35)
    p["frieze"] = r = ot.block(s, "blank frieze", 26.0, 0.72, 34)
    r.fill("#e8e2d0")
    r.mottle(2.0, 0.6, 0.06)
    r.raised(0.1, 0.08, 25.9, 0.64, 0.07, sunk=True)
    for u in (0.55, 25.45):
        r.fill(BRONZE, r.oval(u, 0.36, 0.17, 0.17))
    p["attic"] = r = ot.block(s, "attic tablet", 24.0, 0.9, 34)
    r.fill(LIGHT)
    r.mottle(1.0, 0.5, 0.08)
    r.raised(0.5, 0.14, 23.5, 0.76, 0.08, sunk=True)
    r.fill(STONE, r.oval(12.0, 0.45, 0.4, 0.4))                                      # a carved eagle, wings out
    for d in (-1, 1):
        r.fill(DARK, r.poly([(12.0, 0.55), (12.0 + d * 2.4, 0.74), (12.0 + d * 1.9, 0.42), (12.0, 0.32)]))
    r.fill(DARK, r.oval(12.0, 0.45, 0.17, 0.27) + r.oval(12.06, 0.73, 0.09, 0.08))
    p["roof"] = r = ot.block(s, "roof", 12.0, 8.0, 12)
    r.fill("#4c4e52")
    r.mottle(2.0, 2.0, 0.14)
    for k in range(1, 6):
        r.shade(r.box(2.0 * k, 0, 2.0 * k + 0.08, 8), "#14161a", 0.5)
    p["monitor"] = r = ot.block(s, "monitor wall", 30.0, 1.85, 24)
    cv.ashlar(r, DARK, "#6a6454", 1.5, 0.45)
    cv.weather(r, 8, 0.4)
    p["skylight"] = r = ot.block(s, "clerestory", 28.0, 1.05, 34)
    r.fill("#5a8290")
    r.mottle(2.0, 0.8, 0.14, warm=False)
    for k in range(29):
        r.fill("#34483e", r.box(k - 0.05, 0, k + 0.05, 1.05))
    r.fill("#34483e", r.box(0, 0, 28, 0.08) + r.box(0, 0.97, 28, 1.05))
    r.light(r.line(3.0, 0, 3.8, 1.05, 0.4, 0.3) + r.line(19.0, 0, 19.8, 1.05, 0.5, 0.3), "#d8eef0", 0.35)
    r.fill("#8a8a80", r.box(22.05, 0.1, 22.95, 0.95), 0.75)
    op.glows(r, 0.1, 0.1, 9.0, 0.95)
    p["pitch"] = r = ot.block(s, "monitor roof", 30.4, 4.3, 14)
    r.fill("#45474c")
    r.mottle(1.6, 1.0, 0.12)
    k = 0.0
    while k < 30.4:
        r.shade(r.box(k, 0, k + 0.09, 4.3), "#14161a", 0.5)
        k += 1.2
    p["canopy"] = r = ot.strip(s, "dock canopy", 6.0, 0.6, 30)
    r.fill(GRANITE)
    r.mottle(0.5, 0.3, 0.16)
    r.fill("#e8c030", r.box(0, 0, 6, 0.1))
    r.drip(2.0, 0.6, 0.5, 0.2, "#7a4a28", 0.6)
    p["step"] = r = ot.strip(s, "tread", 6.0, 0.4, 36)
    r.fill("#cac4b2")
    r.mottle(0.4, 0.2, 0.14)
    for x in (0.0, 2.0, 4.0):
        r.shade(r.box(x, 0, x + 0.025, 0.4), "#4a4438", 0.6)
    p["riser"] = r = ot.strip(s, "riser", 6.0, 0.18, 44)
    r.fill("#b4ae9c")
    r.mottle(0.4, 0.2, 0.12)
    r.light(r.box(0, 0.13, 6, 0.18), alpha=0.5)
    r.shade(r.box(0, 0, 6, 0.05), "#2a2620", 0.5)
    p["cheek"] = r = ot.strip(s, "granite", 3.0, 1.8, 30)
    cv.ashlar(r, GRANITE, "#3a3a3c", 1.4, 0.6)
    r.mottle(0.1, 0.1, 0.14)
    cv.weather(r, 1, 0.45)
    p["bronze"] = ot.flat(s, "bronze", BRONZE, 0.2, 32, 24)
    p["lamp"] = r = ot.block(s, "lamp", 0.48, 0.48, 80)
    r.fill(BRONZE)
    r.fill("#f4d488", r.box(0.07, 0.07, 0.41, 0.41))
    r.fill(BRONZE, r.box(0.22, 0.0, 0.26, 0.48))
    op.glows(r, 0.07, 0.07, 0.41, 0.41)
    p["mailbox"] = r = ot.block(s, "mailbox", 0.64, 1.46, 80)
    r.fill(BLUE)
    r.mottle(0.3, 0.5, 0.1)
    r.fill("#10203c", r.box(0.09, 0.94, 0.55, 1.1))
    r.fill("#e8e4d8", r.box(0.16, 0.52, 0.48, 0.74))
    r.shade(r.box(0, 1.24, 0.64, 1.28), "#081024", 0.7)
    r.shade(1 - op.ramp(r.Y, 0, 0.3), "#1a1408", 0.6)
    r.light(r.box(0.04, 0.1, 0.09, 1.4), alpha=0.25)
    p["leaf"] = r = ot.block(s, "bronze leaf", 1.16, 3.1, 52)
    cv.door(r, 0.03, 0.0, 1.13, 3.06, "#6a5430", pair=False)

    # ---- the hall of counters
    p["floor"] = r = ot.block(s, "hall floor", 53.0, 12.0, 19)                        # v = 22.0 - z
    r.fill(MARBLE)
    r.mottle(0.9, 0.9, 0.1)
    for k in range(34):
        r.shade(r.box(1.6 * k, 0, 1.6 * k + 0.04, 12), "#6a6458", 0.45)
    r.fill("#6e6a66", r.box(4.5, 1.7, 48.5, 9.3))
    r.fill(MARBLE, r.box(5.1, 2.3, 47.9, 8.7))
    r.mottle(0.5, 0.5, 0.07)
    for u in (16.0, 26.5, 37.0):
        r.fill("#6e6a66", r.poly([(u, 3.4), (u + 2.6, 5.5), (u, 7.6), (u - 2.6, 5.5)]))
        r.fill(BRASS, r.oval(u, 5.5, 0.7, 0.7))
    for u in (20.5, 26.5, 32.5):
        r.shade(r.oval(u, 1.4, 1.2, 1.3, 0.9), "#3a3020", 0.25)
    p["ceiling"] = r = ot.strip(s, "hall coffers", 6.0, 6.0, 20)
    r.fill(PLASTER)
    r.mottle(1.4, 1.4, 0.06)
    for i in range(2):
        for j in range(2):
            r.raised(0.3 + 3.0 * i, 0.3 + 3.0 * j, 2.7 + 3.0 * i, 2.7 + 3.0 * j, 0.18, sunk=True)
    r.fill("#fff0bc", r.oval(1.5, 1.5, 0.45, 0.45) + r.oval(4.5, 4.5, 0.45, 0.45))
    p["wall"] = r = ot.strip(s, "hall wall", 5.3, CEIL - F1, 40)
    cv.room(r, PLASTER, "#a09a8a", 1.35, BRONZE)
    r.fill(LIGHT, r.box(0, 4.05, 5.3, 4.28))
    r.fill(BRONZE, r.box(0, 4.02, 5.3, 4.05))
    p["counter wall"] = r = ot.block(s, "behind the grilles", 53.0, CEIL - F1, 19)   # u = x + 26.5
    cv.room(r, PLASTER, "#a09a8a", 1.35, BRONZE)
    for k in range(10):
        u = 9.5 + 3.4 * k
        r.fill(MAHOG, r.box(u + 0.2, 1.1, u + 3.2, 3.0))                             # pigeonholes
        for i in range(8):
            for j in range(4):
                a, b = u + 0.3 + 0.355 * i, 1.2 + 0.44 * j
                r.fill("#1e0e08", r.box(a, b, a + 0.3, b + 0.36))
                if (i * 5 + j * 3 + k) % 7 < 3:
                    r.fill(("#f0ecdc", "#d8c49a", "#e8d8b0")[(i + j + k) % 3], r.box(a + 0.03, b, a + 0.27, b + 0.1 + 0.07 * ((i + k) % 3)))
    cv.figure_coat(r, 2.6, 1.4, "#6a5a3a", "#2a3a52")
    r.fill("#f0eadc", r.oval(26.5, 3.85, 0.42, 0.42))
    r.fill("#1c1c22", r.line(26.5, 3.85, 26.5, 4.15, 0.05) + r.line(26.5, 3.85, 26.72, 3.72, 0.06))
    cv.flag(r, 6.0, 0.15, 1.4, 3.2)
    p["pane in"] = r = ot.block(s, "window from indoors", 2.5, 3.4, 36)
    r.fill(BRONZE)
    r.fill(LIGHT, r.box(0.08, 0.1, 2.42, 3.32))
    ot.glazing(r, 0.2, 0.2, 2.3, 3.2, panes=3, frame=BRONZE, day=True)
    r.fill(BRONZE, r.box(0.2, 2.2, 2.3, 2.3))
    p["boxes"] = r = ot.block(s, "post office boxes", 9.6, 2.5, 60)
    r.fill(MAHOG)
    r.fill(BRASS, r.box(0.4, 0.35, 9.2, 2.25))
    for i in range(32):
        for j in range(7):
            a, b = 0.45 + 0.273 * i, 0.4 + 0.262 * j
            r.raised(a, b, a + 0.24, b + 0.23, 0.025, a=0.7)
            r.fill("#3a2a08", r.oval(a + 0.12, b + 0.08, 0.03, 0.03))
            r.fill("#e8dcb0", r.box(a + 0.07, b + 0.14, a + 0.17, b + 0.18))
    r.fill("#1e140a", r.box(0.45 + 0.273 * 21, 0.4 + 0.262 * 3, 0.69 + 0.273 * 21, 0.63 + 0.262 * 3))   # one left open
    r.fill("#f0ecdc", r.box(0.5 + 0.273 * 21, 0.4 + 0.262 * 3, 0.65 + 0.273 * 21, 0.5 + 0.262 * 3))
    r.shade(r.box(0, 0, 9.6, 0.18), "#140a06", 0.6)
    p["mahogany"] = r = ot.flat(s, "mahogany", MAHOG, 0.16, 48, 32)
    p["counter"] = r = ot.strip(s, "service counter", 3.4, 1.12, 60)
    r.fill("#6e6a66")
    r.mottle(0.4, 0.3, 0.2)
    r.raised(0.2, 0.18, 3.2, 0.9, 0.06, sunk=True)
    for x in (0.9, 2.3):
        r.shade(r.line(x, 0.25, x + 0.5, 0.85, 0.02), "#e8e4dc", 0.0)
        r.light(r.line(x, 0.25, x + 0.5, 0.85, 0.025), alpha=0.35)
    r.fill(MARBLE, r.box(0, 1.02, 3.4, 1.12))
    p["marble"] = r = ot.strip(s, "counter top", 3.4, 1.44, 40)
    r.fill(MARBLE)
    r.mottle(0.3, 0.3, 0.14)
    r.fill("#f0ecdc", r.box(1.4, 0.4, 1.9, 0.75))
    r.fill("#26262c", r.oval(2.2, 0.55, 0.1, 0.1))
    r.fill("#b8945c", r.box(0.4, 0.35, 0.9, 0.8))
    r.shade(r.box(0.63, 0.35, 0.67, 0.8) + r.box(0.4, 0.56, 0.9, 0.59), "#4a3418", 0.8)
    p["grille"] = r = ot.block(s, "teller grille", 3.4, 1.3, 56)
    r.fill("#2c3438")
    r.mottle(0.8, 0.5, 0.08)
    r.light(r.line(0.4, 0, 1.4, 1.3, 0.3, 0.2), "#d8f0f0", 0.22)
    for k in range(18):
        r.fill(BRASS, r.box(0.1 + 0.19 * k, 0, 0.13 + 0.19 * k, 1.3))
    r.fill(BRASS, r.box(0, 1.2, 3.4, 1.3) + r.box(0, 0.55, 3.4, 0.6) + r.box(0, 0, 0.14, 1.3))
    r.fill("#161008", r.oval(1.7, 0.0, 0.5, 0.45))                                    # the wicket
    r.fill(BRASS, r.oval(1.7, 0.92, 0.17, 0.17))
    p["desk"] = r = ot.strip(s, "writing desk", 3.4, 1.08, 56)
    r.fill(MAHOG)
    r.mottle(0.1, 0.7, 0.14)
    r.raised(0.15, 0.15, 3.25, 0.9, 0.06, sunk=True)
    p["desk top"] = r = ot.block(s, "desk top", 3.58, 1.24, 50)
    r.fill(MARBLE)
    r.mottle(0.3, 0.3, 0.14)
    r.fill("#b8945c", r.box(0.4, 0.25, 1.15, 0.85))
    r.shade(r.box(0.75, 0.25, 0.8, 0.85) + r.box(0.4, 0.52, 1.15, 0.57), "#4a3418", 0.8)
    for x in (2.0, 2.7):
        r.fill("#f8f4e8", r.box(x, 0.2, x + 0.36, 0.45))
        r.fill("#26282c", r.line(x, 0.95, x + 0.4, 0.85, 0.03))
    p["rack"] = r = ot.block(s, "form rack", 2.8, 0.3, 80)
    r.fill(BRASS)
    for k in range(9):
        r.fill(("#f0ecdc", "#e8d870", "#a8c8d8")[k % 3], r.box(0.12 + 0.29 * k, 0.05, 0.36 + 0.29 * k, 0.26))
    return p


def lantern(t, p, far):
    """The sorting room's raised clerestory with its pitched roof."""
    y0, y1, z0, z1 = SR, SR + 1.85, -20.0, -12.4
    for way, at, a0, a1 in (("south", z1, -15.0, 15.0), ("north", z0, -15.0, 15.0), ("east", 15.0, z0, z1), ("west", -15.0, z0, z1)):
        t.face(way, a0, a1, y0, y1, at, p["monitor"], whole=True, ground=False)
    if not far:
        t.face("south", -14.0, 14.0, SR + 0.6, SR + 1.65, z1 + 0.03, p["skylight"], whole=True, ground=False)
        t.face("north", -14.0, 14.0, SR + 0.6, SR + 1.65, z0 - 0.03, p["skylight"], whole=True, ground=False)
    a, b, zm, top = -15.2, 15.2, -16.2, y1 + 1.3
    for pts in ([(a, y1, -12.1), (b, y1, -12.1), (b, top, zm), (a, top, zm)], [(b, y1, -20.3), (a, y1, -20.3), (a, top, zm), (b, top, zm)]):
        sh.shape(t, p["pitch"], pts, [(0, 0), (30.4, 0), (30.4, 4.3), (0, 4.3)])
    for x, order in ((15.0, 1), (-15.0, -1)):
        pts = [(x, y1, zm + 4.1 * order), (x, y1, zm - 4.1 * order), (x, top, zm)]
        sh.shape(t, p["monitor"], pts, [(0, 0), (8, 0), (4, 1.3)])


def outside(t, p, far):
    t.wall("south", FS, W, E, 0, PAR, p["front"], [] if far else DOORS)
    t.face("north", W, E, 0, PAR, MN, p["rear"], whole=True)
    t.face("west", MN, FS, 0, PAR, W, p["west"], whole=True)
    t.face("east", MN, FS, 0, PAR, E, p["east"], whole=True)
    # the public block's cornice, the blank frieze and the attic
    a, b, c, d = W - 0.55, E + 0.55, MN - 0.55, FS + 0.55
    if not far:
        for way, at, lo, hi in (("south", d, a, b), ("north", c, a, b), ("east", b, c, d), ("west", a, c, d)):
            t.face(way, lo, hi, COR - 0.55, COR + 0.25, at, p["corn"], ground=False)
        for u0, u1, v0, v1 in ((a, b, c, MN), (a, b, FS, d), (a, W, MN, FS), (E, b, MN, FS)):
            t.flat_up(u0, u1, v0, v1, COR - 0.55, p["cope"], down=True, whole=True)
            t.flat_up(u0, u1, v0, v1, COR + 0.25, p["cope"], whole=True)
    t.face("south", -13.0, 13.0, COR - 0.46, COR + 0.26, FS + 0.65, p["frieze"], whole=True, ground=False)
    t.box((0, PAR + 0.52, FS - 0.34), (24.0, 0.9, 0.72), p["attic"], sides="SN" if far else "SNEWU", per={"E": p["cope"], "W": p["cope"], "U": p["cope"]})
    ix0, ix1, iz0, iz1 = W + 0.68, E - 0.68, MN + 0.68, FS - 0.68
    if not far:
        for way, at, lo, hi in (("south", iz0, ix0, ix1), ("north", iz1, ix0, ix1), ("east", ix0, iz0, iz1), ("west", ix1, iz0, iz1)):
            t.face(way, lo, hi, COR + 0.25, PAR + 0.2, at, p["cope"], ground=False)
        for way, at, lo, hi in (("south", FS, W, E), ("north", MN, W, E), ("east", E, MN, FS), ("west", W, MN, FS)):
            t.face(way, lo, hi, PAR, PAR + 0.2, at, p["cope"], ground=False)
        for u0, u1, v0, v1 in ((W, E, MN, iz0), (W, E, iz1, FS), (W, ix0, iz0, iz1), (ix1, E, iz0, iz1)):
            t.flat_up(u0, u1, v0, v1, PAR + 0.2, p["cope"], whole=True)
    t.flat_up(ix0, ix1, iz0, iz1, COR + 0.47, p["roof"], whole=True)
    for x in PIERS:
        t.box((x, (F1 + COR - 0.6) / 2, FS + 0.36), (1.35, COR - 0.6 - F1, 0.88), p["pier"], sides="S" if far else "SEW")
    # the sorting wing: walls, flat roof, clerestory and the dock canopy
    t.face("north", SW, SE, 0, SR, N, p["sort rear"], whole=True)
    t.face("west", N, MN, 0, SR, SW, p["sort side"], whole=True)
    t.face("east", N, MN, 0, SR, SE, p["sort side"], whole=True)
    t.flat_up(SW, SE, N, MN, SR, p["roof"], whole=True)
    lantern(t, p, far)
    t.box((0, 5.1, N - 1.4), (34.0, 0.26, 2.8), p["canopy"], sides="NU" if far else "NEWUD", per={"U": p["roof"]})
    # the terrace, the broad steps, cheek walls, lamps and mailboxes
    for way, at, lo, hi in (("south", 23.8, -19.35, 19.35), ("east", 19.35, FS, 23.8), ("west", -19.35, FS, 23.8)):
        t.face(way, lo, hi, 0, F1 + 0.01, at, p["cheek"], whole=far)
    t.flat_up(-19.35, 19.35, FS, 23.85, F1 + 0.01, p["step"], whole=far)
    if far:
        sh.shape(t, p["step"], [(-18, 0, 27.0), (18, 0, 27.0), (18, F1, 23.8), (-18, F1, 23.8)], [(0, 0), (6, 0), (6, 0.4), (0, 0.4)], 0.95)
    else:
        cv.steps(t, p["step"], p["riser"], 0.0, 36.0, F1, 23.8, 0.4, 0.18, 8)
    for x in (-18.9, 18.9):
        t.box((x, 0.9, 25.4), (1.8, 1.8, 3.2), p["cheek"], sides="SEW" if far else "SNEW")
        t.box((x, 1.88, 25.4), (1.96, 0.18, 3.36), p["cope"], sides="SU" if far else "SNEWU")
        if not far:
            t.box((x, 2.7, 26.25), (0.22, 1.44, 0.22), p["bronze"], sides="SNEW")
            t.box((x, 3.58, 26.25), (0.48, 0.48, 0.48), p["lamp"], sides="SNEWU")
    for x in (20.9, 22.05):
        t.box((x, 0.73, 26.1), (0.64, 1.46, 0.64), p["mailbox"], sides="SEW" if far else "SNEWU")
    if far:
        return
    for x in (-6.0, 0.0, 6.0):
        cv.reveals(t, p["bronze"], "x", FS - T, FS, x, 2.6, F1, 3.2)
        for ds in (-1, 1):
            t.box((x + ds * 1.22, F1 + 1.56, FS - T - 0.62), (0.08, 3.1, 1.16), p["leaf"], sides="EW")


def inside(t, p):
    a, b, c, d = W + T, E - T, 10.0, FS - T
    t.flat_up(a, b, c, d, FL, p["floor"], whole=True)
    t.flat_up(a, b, c, d, CEIL, p["ceiling"], down=True)
    t.wall("north", d, a, b, F1, CEIL, p["wall"], DOORS)
    t.face("south", a, b, F1, CEIL, c, p["counter wall"], whole=True)
    t.face("east", c, d, F1, CEIL, a, p["wall"])
    t.face("west", c, d, F1, CEIL, b, p["wall"])
    for x in WINGS:
        t.face("north", x - 1.25, x + 1.25, 2.3, 5.7, d - 0.02, p["pane in"], whole=True, ground=False)
    for z in (14.5, 19.2):
        t.face("east", z - 1.25, z + 1.25, 2.3, 5.7, a + 0.02, p["pane in"], whole=True, ground=False)
        t.face("west", z - 1.25, z + 1.25, 2.3, 5.7, b - 0.02, p["pane in"], whole=True, ground=False)
    # the service counter and its ten brass wickets
    t.box((0, F1 + 0.56, 11.6), (34.0, 1.12, 1.25), p["counter"], sides="SNEW")
    t.box((0, F1 + 1.16, 11.6), (34.4, 0.1, 1.44), p["marble"], sides="SNEWU")
    for k in range(10):
        x = -17.0 + 3.4 * k
        t.face("south", x, x + 3.4, F1 + 1.21, F1 + 2.45, 12.16, p["grille"], whole=True, ground=False)
    t.box((0, F1 + 2.45, 12.16), (34.14, 0.22, 0.16), p["bronze"], sides="SNEWUD")
    # the brass boxes at both ends
    for s, way, side in ((-1, "east", "E"), (1, "west", "W")):
        t.box((s * 25.8, F1 + 1.25, 15.8), (0.44, 2.5, 9.6), p["mahogany"], sides="SNU" + side, per={side: p["boxes"]})
    for x in (-10.5, 0.0, 10.5):
        t.box((x, F1 + 0.54, 16.8), (3.4, 1.08, 1.1), p["desk"], sides="SNEW")
        t.box((x, F1 + 1.12, 16.8), (3.58, 0.1, 1.24), p["desk top"], sides="SNEWU")
        t.box((x, F1 + 1.32, 16.8), (2.8, 0.3, 0.14), p["rack"], sides="SNEWU", per={"E": p["bronze"], "W": p["bronze"], "U": p["bronze"]})


def model(t, p, st, far):
    outside(t, p, far)
    if far:
        return
    t.inside()
    inside(t, p)


ot.build(__file__, "oxgate_post_office", {"": {"seed": 88}}, paint, model,
         "Oxgate's main post office, painted: stripped-classical limestone with six fluted piers, a blank frieze and carved "
         "eagle, broad granite steps with lamps and two blue mailboxes, the sorting wing with its clerestory and truck "
         "docks, three open bronze portals and the walkable hall of counters with brass boxes and writing desks.")
