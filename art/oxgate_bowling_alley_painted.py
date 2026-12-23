"""Oxgate's bowling alley, painted, at the size the town's plot wants: a low long hall of the 1960s, about 48 x 36 m.

Run with:  python3 art/build.py oxgate_bowling_alley_painted
Beepis's old sports club owns it: lanes at the back, a bar at the front. New and larger than art/oxgate_bowling_alley.py
(which stays), so it has its own solid shape. Fourteen lanes under a bowed roof, a flat-roofed bar wing to the east, an
upswept canopy over the doors, a blank painted sign and a big pin on the roof. Walk in at the front or by the back door.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_painter as op
import oc_shape as sh
import oc_trade as ot

TAN, CREAM, TEAL, CORAL, ROOF, DARK = "#c6a67e", "#ece4cf", "#35828a", "#bf4a38", "#62666a", "#2b2a2c"
MAPLE, TERRAZZO, PLASTER = "#c49a62", "#bdb5a6", "#e2dac8"
FLOOR, EAVE, CEIL, BARCEIL = 0.06, 4.6, 4.3, 3.4
HX0, HX1, ZB, ZF = -24.0, 12.0, -19.0, 17.0              # the lane hall
AX1, AZ0, AH = 24.0, -9.0, 4.0                           # the bar wing: x HX1..AX1, z AZ0..ZF
RISE, SEG = 2.6, 8
PAIR, PAIRS, LX0 = 3.8, 7, -23.2                         # seven pairs of lanes
FOUL, PIT = 3.0, -14.6
DOOR = (5.2, 2.8, 0.0, FLOOR + 2.5)                      # front double door
BARDOOR = (20.6, 1.3, 0.0, FLOOR + 2.35)
BACK = (8.0, 1.3, 0.0, FLOOR + 2.3)
T = 0.3


def arch(x):
    """The bowed roof's height at x."""
    u = (x - (HX0 + HX1) / 2) / ((HX1 - HX0) / 2)
    return EAVE + RISE * max(0.0, 1 - u * u)


ARC = [HX0 + (HX1 - HX0) * i / SEG for i in range(SEG + 1)]


# ---------------------------------------------------------------- paint
def bricks(r, seedless=False):
    r.blocks(TAN, 0.9, 0.2, 0.03, "#a98d6b", vary=0.035, tints=("#bb9970", "#d0b48c"), chance=0.22)
    r.mottle(2.6, 1.6, 0.07)


def skirt(r):
    r.fill("#7a6a58", r.box(0, 0, r.mw, 0.45))
    r.shade(r.box(0, 0.43, r.mw, 0.48), "#3a2a20", 0.6)


def paint(s, st):
    p = {}
    # the front of the lane hall, x -24..12, one piece
    W = HX1 - HX0
    p["front"] = r = ot.block(s, "front", W, EAVE, 28)
    bricks(r)
    skirt(r)
    r.fill(TEAL, r.box(0, 3.35, W, 4.2))
    r.mottle(1.8, 0.9, 0.04)
    r.fill(CREAM, r.box(0, 4.2, W, 4.34))
    r.shade(r.box(0, 3.22, W, 3.35), "#6a4a3a", 0.5)

    def X(x):
        return x - HX0
    for i, (a, b) in enumerate(((-22.6, -17.4), (-15.6, -10.4), (-8.6, -3.4))):
        r.fill(CREAM, r.box(X(a) - 0.12, 2.0, X(b) + 0.12, 3.08))
        for k in range(4):
            u = X(a) + k * (b - a) / 4
            op.pane(r, u + 0.05, 2.1, u + (b - a) / 4 - 0.05, 2.98, seed_x=k + 5 * i, blind=0.45 if (i, k) == (1, 2) else 0.0)
        r.shade(r.box(X(a), 1.82, X(b), 2.0), "#4a3020", 0.45)
    for x in (-23.7, -16.5, -9.5, -2.2, 10.6):                                   # coral fins, not evenly spaced
        r.fill(CORAL, r.box(X(x), 0.45, X(x) + 0.34, 4.55))
        r.light(r.box(X(x), 0.45, X(x) + 0.09, 4.55), alpha=0.25)
        r.shade(r.box(X(x) + 0.34, 0.45, X(x) + 0.52, 4.4), "#5a3a28", 0.45)
    # the lobby round the doors: teal tile and tall glass
    r.fill(TEAL, r.box(X(0.6), 0.0, X(10.2), 3.35))
    for k in range(17):
        r.shade(r.box(X(0.6) + 0.56 * k, 0, X(0.6) + 0.56 * k + 0.03, 3.35), "#1a3a40", 0.45)
    for a, b in ((1.0, 3.55), (6.85, 9.8)):
        ot.glazing(r, X(a), 0.6, X(b), 2.6, panes=3, frame="#c9c6b8")
    r.fill("#c9c6b8", r.box(X(3.68), 0, X(6.72), 2.66))
    for k, (x, c) in enumerate(((-2.9, "#d8b23a"), (10.9, CREAM))):              # a league poster and a notice
        r.fill(c, r.box(X(x), 1.05, X(x) + 0.8, 2.05))
        r.fill(CORAL if k == 0 else TEAL, r.oval(X(x) + 0.4, 1.7, 0.2, 0.2))
        for j in range(3):
            r.fill(DARK, r.box(X(x) + 0.12, 1.15 + 0.12 * j, X(x) + 0.68, 1.2 + 0.12 * j), 0.6)
    op.weather(r, top=0.25, foot=0.45, runs=9)

    # plain brick in strips: the long sides, the back, the bar wing's back
    p["wall"] = r = ot.strip(s, "brick", 12.0, EAVE, 24)
    bricks(r)
    skirt(r)
    r.fill(CREAM, r.box(0, 4.3, 12, 4.44))
    r.fill(CORAL, r.box(5.8, 0.45, 6.14, 4.3))
    r.shade(r.box(6.14, 0.45, 6.34, 4.2), "#5a3a28", 0.45)
    r.fill("#8d9096", r.box(9.6, 2.5, 10.7, 3.2))
    for k in range(5):
        r.shade(r.box(9.66, 2.58 + 0.12 * k, 10.64, 2.63 + 0.12 * k), "#2a2a30", 0.6)
    r.drip(10.15, 2.5, 1.9, 0.3, alpha=0.5)
    op.weather(r, top=0.3, foot=0.55, runs=6)
    # the arched ends, front and back
    p["gable"] = r = ot.block(s, "arched end", W, RISE + 0.9, 24)
    r.fill(CREAM)
    r.mottle(2.0, 1.2, 0.05)
    base = EAVE - 0.5
    for k in range(1, 24):
        r.shade(r.box(k * 1.5, 0, k * 1.5 + 0.05, r.mh), "#8a7a68", 0.3)
    pts = [(x - HX0, arch(x) - base) for x in ARC]
    for (a, b), (c, d) in zip(pts, pts[1:]):
        r.fill(CORAL, r.line(a, b - 0.2, c, d - 0.2, 0.34))
    r.fill(TEAL, r.box(0, 0, W, 0.55))
    for k, x in enumerate((13.5, 17.0, 20.5)):                                   # three atom-age stars
        for ang in range(4):
            dx, dy = math.cos(ang * 0.785) * (0.55 - 0.1 * k), math.sin(ang * 0.785) * (0.55 - 0.1 * k)
            r.fill(TEAL, r.line(x - dx, 1.7 - dy, x + dx, 1.7 + dy, 0.09))
        r.fill(CORAL, r.oval(x, 1.7, 0.16, 0.16))
    op.weather(r, top=0.2, foot=0.2, runs=5)

    p["roof"] = r = ot.strip(s, "bowed roof", 12.0, 6.0, 16)
    r.fill(ROOF)
    r.mottle(2.5, 2.0, 0.05, warm=False)
    for k in range(5):
        r.shade(r.box(0, 1.2 * k, 12, 1.2 * k + 0.07), "#33363a", 0.5)
    r.shade(r.oval(3.0, 2.2, 1.4, 0.9, 0.7), "#4a3424", 0.18)
    r.fill("#8a8c88", r.box(7.2, 3.7, 8.9, 5.0), 0.3)                           # a patch of newer felt
    p["flat"] = r = ot.strip(s, "flat roof", 12.0, 9.0, 14)
    r.fill("#77716a")
    r.mottle(1.6, 1.4, 0.12)
    p["edge"] = r = ot.strip(s, "eave band", 12.0, 0.5, 30)
    r.fill(CREAM)
    r.fill(TEAL, r.box(0, 0, 12, 0.16))
    r.mottle(1.0, 0.3, 0.07)
    r.shade(r.box(0, 0, 12, 0.05), "#4a3a2a", 0.6)

    # the bar wing's front
    p["bar front"] = r = ot.block(s, "bar front", AX1 - HX1, AH, 32)
    bricks(r)
    skirt(r)
    r.fill("#5a2e28", r.box(0.4, 0.45, 11.6, 2.95))
    for k in range(20):
        r.shade(r.box(0.4 + 0.56 * k, 0.45, 0.44 + 0.56 * k, 2.95), "#2a1410", 0.5)
    for i, a in enumerate((1.2, 4.3)):
        r.fill("#8d8a82", r.box(a - 0.1, 1.2, a + 2.4, 2.5))
        op.pane(r, a, 1.3, a + 1.1, 2.4, warm=0.8, seed_x=i)
        op.pane(r, a + 1.2, 1.3, a + 2.3, 2.4, warm=0.55, seed_x=i + 2)
    # a cocktail glass in tube light
    r.fill("#ff6aa0", r.line(1.6, 2.2, 1.95, 1.8, 0.05))
    r.fill("#ff6aa0", r.line(2.3, 2.2, 1.95, 1.8, 0.05))
    r.fill("#ff6aa0", r.line(1.95, 1.8, 1.95, 1.5, 0.05))
    r.fill("#6ad8d0", r.line(1.7, 1.5, 2.2, 1.5, 0.05))
    r.fill("#6ad8d0", r.line(1.6, 2.2, 2.3, 2.2, 0.05))
    r.fill("#c9c6b8", r.box(7.9, 0, 9.4, 2.5))
    r.fill(CREAM, r.box(10.0, 1.3, 10.9, 2.3))                                   # the darts night board
    r.fill(DARK, r.oval(10.45, 1.9, 0.26, 0.26))
    r.fill(CORAL, r.oval(10.45, 1.9, 0.09, 0.09))
    r.fill(CREAM, r.box(0, 3.55, 12, 3.7))
    op.weather(r, top=0.3, foot=0.45, runs=5)

    p["sign"] = r = ot.block(s, "roof sign", 11.0, 2.6, 36)
    r.fill(TEAL)
    r.fill(CREAM, r.box(0.18, 0.18, 10.82, 2.42))
    r.mottle(1.2, 0.8, 0.05)
    r.raised(0.34, 0.34, 10.66, 2.26, 0.07, sunk=True)
    for ang in range(6):
        dx, dy = math.cos(ang * 0.524) * 0.75, math.sin(ang * 0.524) * 0.75
        r.fill(CORAL, r.line(1.35 - dx, 1.3 - dy, 1.35 + dx, 1.3 + dy, 0.07))
    r.fill(DARK, r.oval(9.5, 1.15, 0.6, 0.6))
    for dx, dy in ((-0.15, 0.2), (0.1, 0.25), (-0.02, 0.0)):
        r.fill(CREAM, r.oval(9.5 + dx, 1.15 + dy, 0.07, 0.07))
    for k in range(3):
        r.light(r.oval(8.6 - 0.35 * k, 1.15 - 0.12 * k, 0.3, 0.05), "#8ab8c0", 0.9)
    r.shade(r.box(0, 0, 11, 2.6) * op.ramp(r.noise(1.0, 0.6), 0.6, 0.9), "#7a5a3a", 0.25)
    r.drip(6.0, 2.3, 1.6, 0.18, alpha=0.4)
    p["pin"] = r = ot.block(s, "giant pin", 4.0, 3.2, 24)
    r.fill("#f0ebdd")
    r.fill(CORAL, r.box(0, 2.05, 4, 2.22))
    r.fill(CORAL, r.box(0, 2.34, 4, 2.46))
    r.mottle(0.6, 0.6, 0.07)
    r.shade(1 - op.ramp(r.Y, 0.0, 1.2), "#8a7060", 0.5)
    p["steel"] = ot.flat(s, "steel", "#8a9096", 0.1)
    p["teal"] = ot.flat(s, "teal", TEAL, 0.08)
    p["cream"] = ot.flat(s, "cream", CREAM, 0.06)
    p["coral"] = ot.flat(s, "coral", CORAL, 0.1)
    p["dark"] = ot.flat(s, "dark", DARK, 0.08)
    p["unit"] = r = ot.block(s, "roof unit", 2.4, 1.2, 30)
    r.fill("#9aa0a2")
    r.mottle(0.6, 0.4, 0.1)
    for k in range(6):
        r.shade(r.box(0.2, 0.2 + 0.13 * k, 1.3, 0.25 + 0.13 * k), "#2a2e32", 0.7)
    r.shade(r.oval(1.85, 0.6, 0.4, 0.4), "#2a2e32", 0.65)
    r.drip(1.0, 0.2, 0.2, 0.2, "#6a3a1a", 0.6)

    # ---------------- inside
    p["lanes"] = r = ot.block(s, "lane pair", PAIR, FOUL - PIT, 36)
    r.fill(MAPLE)
    r.mottle(0.12, 5.0, 0.11)
    for k in range(int(PAIR / 0.13)):
        r.shade(r.box(0.13 * k, 0, 0.13 * k + 0.012, r.mh), "#7a5430", 0.3)
    top = r.mh                                                                   # its top edge is the pit end
    for a in (0.08, 1.42, 2.06, 3.40):
        r.fill("#33302e", r.box(a, 0, a + 0.22, top))
        r.light(r.box(a + 0.02, 0, a + 0.07, top), alpha=0.2)
    r.fill("#8a6a48", r.box(1.70, 0, 2.06, top))                                 # the ball return's cap strip
    r.fill("#8a6a48", r.box(0, 0, 0.08, top))
    for c in (0.86, 2.84):
        for k in range(-2, 3):
            x, y = c + 0.18 * k, 4.6 + (2 - abs(k)) * 0.35
            r.fill("#5a2a1c", r.poly([(x - 0.05, y), (x + 0.05, y), (x, y + 0.3)]))
        for k in (-2, -1, 0, 1, 2):
            r.fill("#5a2a1c", r.oval(c + 0.19 * k, 1.9, 0.03, 0.05))
        r.light(r.oval(c, 8.0, 0.35, 6.0, 0.9), alpha=0.22)                      # the gleam of oil
        r.fill("#3a2a20", r.box(c - 0.55, top - 0.75, c + 0.55, top), 0.35)
    r.fill(DARK, r.box(0, -0.0, PAIR, 0.09))
    p["pit"] = r = ot.block(s, "pit", PAIR, 1.1, 44)
    r.fill("#1d1b1e")
    for c in (0.86, 2.84):
        r.light(r.oval(c, 0.2, 0.8, 0.6, 0.9), "#8a7050", 0.35)
    r.fill(CORAL, r.box(0, 0.98, PAIR, 1.1))
    for x in (0, 1.9, PAIR):
        r.fill("#565058", r.box(x - 0.07, 0, x + 0.07, 1.0))
    p["mask"] = r = ot.block(s, "masking panel", PAIR, 1.9, 36)
    r.fill(TEAL)
    r.mottle(1.0, 0.6, 0.06)
    for c, col in ((0.86, CORAL), (2.84, "#d8a834")):
        r.fill(CREAM, r.poly([(c - 0.7, 0.2), (c + 0.7, 0.2), (c, 1.5)]))
        r.fill(col, r.oval(c, 1.5, 0.22, 0.22))
        r.fill(col, r.line(c - 0.8, 0.45, c + 0.8, 0.95, 0.06))
    r.fill(CREAM, r.box(0, 1.76, PAIR, 1.9))
    r.fill(DARK, r.box(1.82, 0, 1.98, 1.76), 0.6)
    p["pinp"] = r = ot.block(s, "pin", 0.5, 0.42, 96)
    r.fill("#f2eee2")
    r.fill(CORAL, r.box(0, 0.27, 0.5, 0.31))
    r.shade(1 - op.ramp(r.Y, 0.0, 0.15), "#8a7060", 0.45)
    p["floor"] = r = ot.strip(s, "carpet", 12.0, 14.0, 22)
    r.fill("#3d3550")
    r.mottle(1.5, 1.5, 0.1, warm=False)
    for _ in range(230):
        x, y = r.rng.uniform(0.4, 11.6), r.rng.uniform(0.3, 13.7)
        c = (CORAL, "#d8a834", TEAL)[int(r.rng.integers(3))]
        a = r.rng.uniform(0, 3.14)
        r.fill(c, r.line(x, y, x + 0.34 * math.cos(a), y + 0.34 * math.sin(a), 0.09), 0.75)
    r.shade(r.oval(6, 7, 3.0, 5.0, 0.9), "#6a5a58", 0.3)
    p["terrazzo"] = r = ot.strip(s, "terrazzo", 12.0, 6.0, 24)
    r.fill(TERRAZZO)
    r.mottle(0.12, 0.12, 0.1)
    r.mottle(3, 2, 0.05)
    for k in range(9):
        r.shade(r.box(1.5 * k, 0, 1.5 * k + 0.03, 6), "#6a5a48", 0.45)
    p["inwall"] = r = ot.strip(s, "inner wall", 12.0, CEIL, 24)
    r.fill(PLASTER)
    r.mottle(1.6, 1.0, 0.05)
    r.fill("#8c603c", r.box(0, 0, 12, 1.1))
    for k in range(24):
        r.shade(r.box(0.5 * k, 0, 0.5 * k + 0.03, 1.1), "#3a2416", 0.55)
    r.fill(CORAL, r.box(0, 1.1, 12, 1.24))
    r.fill(TEAL, r.line(0, 2.55, 6, 2.95, 0.22))
    r.fill(TEAL, r.line(6, 2.95, 12, 2.55, 0.22))
    for x, c in ((1.4, "#d8b23a"), (7.6, CREAM), (9.0, "#c97a5a")):              # pennants and photographs
        r.fill("#4a3428", r.box(x, 1.55, x + 0.9, 2.25))
        r.fill(c, r.box(x + 0.07, 1.62, x + 0.83, 2.18))
        r.shade(r.oval(x + 0.45, 1.85, 0.2, 0.25), "#4a3a30", 0.6)
    r.shade(r.box(0, CEIL - 0.7, 12, CEIL) * op.ramp(r.Y, CEIL - 0.7, CEIL), "#6a5a50", 0.6)
    ot.foot(r, 0.35)
    p["ceil"] = r = ot.strip(s, "ceiling", 12.0, 12.0, 14)
    r.fill("#cfc6b4")
    r.mottle(2.0, 2.0, 0.05)
    for k in range(10):
        r.shade(r.box(1.2 * k, 0, 1.2 * k + 0.05, 12), "#6a5a48", 0.3)
    for x, y in ((1.6, 2.0), (7.6, 2.0), (4.6, 8.0), (10.6, 8.0)):
        r.light(r.oval(x, y, 1.2, 1.2, 0.9), "#fff0c8", 0.6)
        r.fill("#fff6d8", r.box(x - 0.5, y - 0.14, x + 0.5, y + 0.14))
    p["shoes"] = r = ot.block(s, "shoe shelves", 6.0, 2.6, 48)
    r.fill("#5a3c28")
    for row in range(5):
        y = 0.25 + 0.45 * row
        r.fill("#8c603c", r.box(0, y - 0.08, 6, y))
        for k in range(14):
            x = 0.12 + 0.42 * k
            if r.rng.random() < 0.82:
                c = (CORAL, TEAL, CREAM, "#7a5a3a")[int(r.rng.integers(4))]
                r.fill(c, r.oval(x + 0.14, y + 0.09, 0.16, 0.1))
                r.fill(c, r.box(x, y, x + 0.2, y + 0.18))
                r.fill(CREAM, r.box(x, y, x + 0.31, y + 0.035))
    p["bottles"] = r = ot.block(s, "back bar", 8.0, 2.6, 40)
    r.fill("#3a2418")
    r.fill("#9ab0b0", r.box(0.3, 1.0, 7.7, 2.35))
    r.light(r.box(0.3, 1.0, 7.7, 2.35), "#fff0c8", 0.2)
    for y in (1.0, 1.65):
        r.fill("#6a4028", r.box(0.2, y - 0.07, 7.8, y))
        for k in range(34):
            x = 0.34 + 0.215 * k
            h = r.rng.uniform(0.24, 0.46)
            c = ("#3a6a4a", "#8a4a1c", "#d8d4c0", "#2a2a3a", "#a8382c", "#c99a3a")[int(r.rng.integers(6))]
            r.fill(c, r.box(x, y, x + 0.13, y + h))
            r.fill(c, r.box(x + 0.04, y + h, x + 0.09, y + h + 0.12))
            r.fill(CREAM, r.box(x + 0.02, y + 0.07, x + 0.11, y + 0.16), 0.8)
    r.fill("#ff6aa0", r.line(3.2, 2.45, 4.8, 2.45, 0.06))
    p["counter"] = r = ot.block(s, "counter", 6.0, 1.1, 40)
    r.fill("#8c603c")
    r.mottle(0.9, 0.2, 0.1)
    for i in range(8):
        r.raised(0.1 + 0.74 * i, 0.16, 0.74 * i + 0.74, 0.86, 0.05, sunk=True)
    r.fill("#4a2c1a", r.box(0, 0.98, 6, 1.1))
    r.fill("#b8b4a8", r.box(0, 0.06, 6, 0.11))
    p["top"] = ot.flat(s, "counter top", "#6a3c24", 0.08)
    p["vinyl"] = r = ot.block(s, "vinyl", 3.0, 0.6, 30)
    r.fill(CORAL)
    r.mottle(0.6, 0.3, 0.08)
    for k in range(8):
        r.shade(r.box(0.38 * k, 0, 0.38 * k + 0.04, 0.6), "#5a1a10", 0.5)
    p["balls"] = r = ot.block(s, "ball rack", 0.6, 1.8, 48)
    r.fill(TEAL)
    r.fill(DARK, r.box(0.08, 0.1, 0.52, 1.7))
    for k in range(5):
        c = ("#275c94", "#b52d28", "#e0ae36", "#222529", "#3a7a4a")[k]
        r.fill(c, r.oval(0.3, 0.3 + 0.3 * k, 0.14, 0.14))
        r.light(r.oval(0.26, 0.35 + 0.3 * k, 0.045, 0.045), alpha=0.6)
    p["score"] = r = ot.block(s, "score table", 0.9, 0.6, 48)
    r.fill(CREAM)
    r.fill("#f8f6ee", r.box(0.15, 0.1, 0.75, 0.52))
    for k in range(5):
        r.fill(DARK, r.box(0.18, 0.15 + 0.07 * k, 0.72, 0.17 + 0.07 * k), 0.6)
    r.fill(CORAL, r.oval(0.82, 0.2, 0.05, 0.05))
    p["juke"] = r = ot.block(s, "jukebox", 1.1, 1.5, 48)
    r.fill("#7a3a20")
    r.fill("#d8a834", r.oval(0.55, 1.05, 0.48, 0.42))
    r.fill("#f8e8b0", r.oval(0.55, 1.03, 0.34, 0.28))
    for k in range(6):
        r.fill(CORAL, r.box(0.3, 0.9 + 0.055 * k, 0.8, 0.92 + 0.055 * k))
    r.fill("#c9c6b8", r.box(0.18, 0.12, 0.92, 0.55))
    for k in range(8):
        r.shade(r.box(0.2 + 0.09 * k, 0.14, 0.24 + 0.09 * k, 0.53), DARK, 0.8)
    p["door"] = r = ot.block(s, "door leaf", 1.3, 2.4, 44)
    op.door(r, 0.04, 0.02, 1.26, 2.38, colour="#2c646a", lights=False)
    return p


# ---------------------------------------------------------------- shapes
def canopy(t, p, far):
    """An upswept roof over the doors, one end wider than the other."""
    a, b = -1.0, 11.4
    z0, z1 = ZF, 20.2
    y0, y1 = 3.15, 3.95
    r = p["cream"]
    sh.shape(t, r, [(a, y0 + 0.25, z0), (b, y0 + 0.25, z0), (b, y1 + 0.25, z1), (a, y1 + 0.25, z1)][::-1], [(0, 0), (1, 0), (1, 0.7), (0, 0.7)], 1.0)
    sh.shape(t, p["teal"], [(a, y0, z0), (b, y0, z0), (b, y1, z1), (a, y1, z1)], [(0, 0), (1, 0), (1, 0.7), (0, 0.7)], 0.7)
    sh.shape(t, p["edge"], [(a, y1, z1), (b, y1, z1), (b, y1 + 0.25, z1), (a, y1 + 0.25, z1)], [(0, 0), (12, 0), (12, 0.5), (0, 0.5)], 1.0)
    for x, way in ((a, -1), (b, 1)):
        pts = [(x, y0, z0), (x, y1, z1), (x, y1 + 0.25, z1), (x, y0 + 0.25, z0)]
        if way < 0:
            pts = [pts[1], pts[0], pts[3], pts[2]]
        sh.shape(t, p["coral"], pts, [(0, 0), (1, 0), (1, 0.7), (0, 0.7)])
    if far:
        return
    for x in (0.0, 9.6):                                                         # V struts
        for lean in (-0.55, 0.55):
            sh.shape(t, p["steel"], [(x - 0.07, 0, 19.3), (x + 0.07, 0, 19.3), (x + lean + 0.07, 3.72, 19.5), (x + lean - 0.07, 3.72, 19.5)],
                     [(0, 0), (0.1, 0), (0.1, 0.7), (0, 0.7)])
            sh.shape(t, p["steel"], [(x + 0.07, 0, 19.25), (x - 0.07, 0, 19.25), (x + lean - 0.07, 3.72, 19.45), (x + lean + 0.07, 3.72, 19.45)],
                     [(0, 0), (0.1, 0), (0.1, 0.7), (0, 0.7)])


def bowed(t, p, far):
    seg = ARC if not far else ARC[::2]
    for i, (a, b) in enumerate(zip(seg, seg[1:])):
        ya, yb = arch(a), arch(b)
        u = (i % 2) * 6.0
        sh.shape(t, p["roof"], [(a, ya, ZF + 0.35), (b, yb, ZF + 0.35), (b, yb, ZB - 0.35), (a, ya, ZB - 0.35)],
                 [(u, 0), (u + 4.6, 0), (u + 4.6, 6), (u, 6)])
        g = lambda x, y: (x - HX0, y - (EAVE - 0.5))
        for z, flip in ((ZF, False), (ZB, True)):
            pts = [(a, EAVE - 0.5, z), (b, EAVE - 0.5, z), (b, yb, z), (a, ya, z)]
            at = [g(a, EAVE - 0.5), g(b, EAVE - 0.5), g(b, yb), g(a, ya)]
            if flip:
                pts, at = [pts[1], pts[0], pts[3], pts[2]], [at[1], at[0], at[3], at[2]]
            sh.shape(t, p["gable"], pts, at)
            if not far:                                                          # the edge of the roof over the end
                zo = z + (0.35 if not flip else -0.35)
                pts = [(a, ya - 0.3, zo), (b, yb - 0.3, zo), (b, yb, zo), (a, ya, zo)]
                if flip:
                    pts = [pts[1], pts[0], pts[3], pts[2]]
                sh.shape(t, p["edge"], pts, [(0, 0), (4.6, 0), (4.6, 0.5), (0, 0.5)])


def pin_shape(t, p, x, z, y0, far=False):
    """The big pin on the roof, eight sides (four from far off)."""
    rings = ((0.0, 0.55), (1.1, 0.95), (2.15, 0.36), (2.9, 0.55), (3.3, 0.02))
    n = 4 if far else 8
    r = p["pin"]
    for (ya, ra), (yb, rb) in zip(rings, rings[1:]):
        for i in range(n):
            a, b = i * 2 * math.pi / n, (i + 1) * 2 * math.pi / n
            pt = lambda ang, rad, y: (x + 1.35 * rad * math.sin(ang), y0 + 1.35 * y, z + 1.35 * rad * math.cos(ang))
            sh.shape(t, r, [pt(a, ra, ya), pt(b, ra, ya), pt(b, rb, yb), pt(a, rb, yb)],
                     [(i * 4 / n, ya * 0.95), ((i + 1) * 4 / n, ya * 0.95), ((i + 1) * 4 / n, yb * 0.95), (i * 4 / n, yb * 0.95)],
                     0.92 + 0.08 * math.cos((a + b) / 2 - 0.5))


def outside(t, p, far):
    holes = [] if far else [DOOR]
    t.wall("south", ZF, HX0, HX1, 0, EAVE, p["front"], holes)
    t.wall("north", ZB, HX0, HX1, 0, EAVE, p["wall"], [] if far else [BACK])
    t.face("west", ZB, ZF, 0, EAVE, HX0, p["wall"])
    t.face("east", ZB, AZ0, 0, EAVE, HX1, p["wall"])
    t.face("east", AZ0, ZF, AH, EAVE, HX1, p["wall"], A1=ZF, Y0=0.0)
    for x, way in ((HX0 - 0.35, "west"), (HX1 + 0.35, "east")):
        t.face(way, ZB - 0.35, ZF + 0.35, EAVE - 0.3, EAVE + 0.04, x, p["edge"], Y0=EAVE - 0.3, ground=False)
    bowed(t, p, far)
    # the bar wing
    t.wall("south", ZF, HX1, AX1, 0, AH, p["bar front"], [] if far else [BARDOOR])
    t.face("east", AZ0, ZF, 0, AH, AX1, p["wall"])
    t.face("north", HX1, AX1, 0, AH, AZ0, p["wall"])
    t.flat_up(HX1, AX1, AZ0, ZF, AH - 0.25, p["flat"], whole=True)
    for way, at, a, b in (("south", ZF + 0.12, HX1, AX1 + 0.12), ("east", AX1 + 0.12, AZ0 - 0.12, ZF + 0.12), ("north", AZ0 - 0.12, HX1, AX1 + 0.12)):
        t.face(way, a, b, AH - 0.3, AH + 0.14, at, p["edge"], Y0=AH - 0.3, ground=False)
    if not far:
        for way, at, a, b in (("north", ZF, HX1, AX1), ("west", AX1, AZ0, ZF), ("south", AZ0, HX1, AX1)):
            t.face(way, a, b, AH - 0.25, AH + 0.14, at, p["edge"], ground=False)
    canopy(t, p, far)
    # the sign on the roof, stood on two legs, and the pin beside it
    t.box((-13.0, 8.3, 16.2), (11.0, 2.6, 0.3), p["sign"], sides="SN" if far else "SNEWU", per={"E": p["teal"], "W": p["teal"], "U": p["teal"]})
    for x in (-17.4, -8.6):
        t.box((x, 6.05 if x < -12 else 6.45, 16.2), (0.22, 1.9 if x < -12 else 1.2, 0.2), p["steel"], sides="SNEW")
    pin_shape(t, p, 1.4, 16.0, arch(1.4) - 0.3, far)
    if far:
        return
    t.box((17.5, AH + 0.35, -3.0), (2.4, 1.2, 1.8), p["unit"], sides="SNEWU")
    t.box((20.8, AH + 0.1, 4.0), (1.4, 0.7, 1.4), p["unit"], sides="SNEWU")
    t.box((-16.0, arch(-16.0) + 0.2, -6.0), (2.4, 1.0, 1.8), p["unit"], sides="SNEWU")
    t.box((-0.5, arch(-0.5) + 0.15, 4.0), (1.8, 0.9, 1.4), p["unit"], sides="SNEWU")
    # behind the bar wing: bins and crates
    t.box((14.0, 0.75, -11.0), (2.0, 1.5, 1.4), p["teal"], sides="SNEWU")
    t.box((16.8, 0.6, -10.6), (1.6, 1.2, 1.2), p["dark"], sides="SNEWU")
    t.box((20.0, 0.3, -10.0), (0.7, 0.6, 0.7), p["coral"], sides="SNEWU")
    t.box((20.2, 0.9, -10.0), (0.7, 0.6, 0.7), p["coral"], sides="SNEWU")
    # planters and a bench by the doors
    t.box((-3.2, 0.3, 17.7), (3.0, 0.6, 0.8), p["unit"], sides="SNEWU")
    t.box((13.6, 0.45, 17.6), (2.0, 0.1, 0.5), p["coral"], sides="SNEWUD")
    for x in (12.8, 14.4):
        t.box((x, 0.2, 17.6), (0.1, 0.4, 0.45), p["steel"], sides="SNEW")
    # the front slab
    t.flat_up(-1.0, 11.4, ZF, 20.2, 0.03, p["terrazzo"], whole=True)
    for x, mid, w, z, head in ((0, DOOR[0], DOOR[1], ZF, DOOR[3]), (0, BARDOOR[0], BARDOOR[1], ZF, BARDOOR[3])):
        jambs(t, p["cream"], mid - w / 2, mid + w / 2, head, z - T, z)
    jambs(t, p["dark"], BACK[0] - 0.65, BACK[0] + 0.65, BACK[3], ZB, ZB + T)


def jambs(t, r, x0, x1, head, z0, z1):
    t.face("east", z0, z1, 0, head, x0, r, whole=True)
    t.face("west", z0, z1, 0, head, x1, r, whole=True)
    t.flat_up(x0, x1, z0, z1, head, r, down=True, whole=True)


def stool(t, p, x, z):
    t.box((x, FLOOR + 0.35, z), (0.08, 0.7, 0.08), p["steel"], sides="SNEW")
    t.box((x, FLOOR + 0.75, z), (0.4, 0.1, 0.4), p["coral"], sides="SNEWU")


def inside(t, p):
    a, b, c, d = HX0 + T, HX1 - 0.15, ZB + T, ZF - T
    # floors
    t.flat_up(a, LX0, c, d, FLOOR, p["floor"])
    lane_end = LX0 + PAIR * PAIRS
    for i in range(PAIRS):
        x = LX0 + PAIR * i
        t.flat_up(x, x + PAIR, PIT, FOUL, FLOOR, p["lanes"], whole=True)
    t.flat_up(lane_end, b, c, FOUL, FLOOR, p["terrazzo"])
    t.flat_up(LX0, lane_end, c, PIT, FLOOR, p["terrazzo"])
    t.flat_up(LX0, lane_end, FOUL, 8.2, FLOOR, p["terrazzo"])
    t.flat_up(LX0, lane_end, 8.2, d, FLOOR, p["floor"])
    t.flat_up(lane_end, b, FOUL, d, FLOOR, p["floor"])
    t.flat_up(HX1 - 0.15, AX1 - T, AZ0 + T, d, FLOOR, p["floor"])
    for mid, w, z0 in ((DOOR[0], DOOR[1], ZF - T), (BARDOOR[0], BARDOOR[1], ZF - T), (BACK[0], BACK[1], ZB)):
        t.flat_up(mid - w / 2, mid + w / 2, z0, z0 + T, FLOOR, p["terrazzo"], whole=True)
    # walls and ceilings
    t.wall("north", d, a, b, FLOOR, CEIL, p["inwall"], [DOOR])
    t.wall("south", c, a, b, FLOOR, CEIL, p["inwall"], [BACK])
    t.face("east", c, d, FLOOR, CEIL, a, p["inwall"])
    opening = (9.5, 9.0, 0.0, 3.2)                                               # hall to bar, z 5..14
    for way, x in (("west", HX1 - 0.15), ("east", HX1 + 0.15)):
        top = CEIL if way == "west" else BARCEIL
        t.wall(way, x, c if way == "west" else AZ0 + T, d, FLOOR, top, p["inwall"], [opening])
    for z, way in ((5.0, "south"), (14.0, "north")):
        t.face(way, HX1 - 0.15, HX1 + 0.15, FLOOR, 3.2, z, p["inwall"])
    t.flat_up(HX1 - 0.15, HX1 + 0.15, 5.0, 14.0, 3.2, p["cream"], down=True, whole=True)
    t.flat_up(a, b, c, d, CEIL, p["ceil"], down=True)
    t.wall("north", d, HX1 + 0.15, AX1 - T, FLOOR, BARCEIL, p["inwall"], [BARDOOR])
    t.face("south", HX1 + 0.15, AX1 - T, FLOOR, BARCEIL, AZ0 + T, p["inwall"])
    t.face("west", AZ0 + T, d, FLOOR, BARCEIL, AX1 - T, p["inwall"])
    t.flat_up(HX1 + 0.15, AX1 - T, AZ0 + T, d, BARCEIL, p["ceil"], down=True)

    # the lanes' far end: the dark pit, the masking wall over it, pins
    for i in range(PAIRS):
        x = LX0 + PAIR * i
        t.face("south", x, x + PAIR, FLOOR, FLOOR + 1.1, PIT - 0.5, p["pit"], whole=True)
        t.face("south", x, x + PAIR, 1.16, 3.06, PIT + 0.1, p["mask"], whole=True)
        t.face("north", x, x + PAIR, 1.16, 3.06, PIT - 0.05, p["teal"], whole=True)
        t.flat_up(x, x + PAIR, PIT - 0.05, PIT + 0.1, 1.16, p["dark"], down=True, whole=True)
        for cx in (x + 0.86, x + 2.84):
            for row in range(4):
                for k in range(row + 1):
                    px, pz = cx + 0.3 * (k - row / 2), PIT + 0.95 - 0.26 * row
                    base = [(px - 0.085, pz + 0.085), (px + 0.085, pz + 0.085), (px + 0.085, pz - 0.085), (px - 0.085, pz - 0.085)]
                    for j in (0, 1, 3):                                          # the back is never seen
                        (x0, z0), (x1, z1) = base[j], base[(j + 1) % 4]
                        sh.shape(t, p["pinp"], [(x0, FLOOR, z0), (x1, FLOOR, z1), (px, FLOOR + 0.42, pz)], [(0.1, 0), (0.4, 0), (0.25, 0.42)])
        # the players' end: ball return, score table and a curved-back seat
        t.box((x + 1.88, FLOOR + 0.3, 3.9), (0.6, 0.6, 1.8), p["balls"], sides="EWSU",
              per={"E": p["teal"], "W": p["teal"], "S": p["teal"]})
        t.box((x + 1.88, FLOOR + 0.78, 5.5), (0.9, 0.08, 0.6), p["score"], sides="SNEWU")
        t.box((x + 1.88, FLOOR + 0.37, 5.5), (0.1, 0.74, 0.1), p["steel"], sides="SNEW")
        t.box((x + 1.9, FLOOR + 0.24, 6.8), (2.9, 0.42, 0.55), p["vinyl"], sides="SNEWU")
        t.box((x + 1.9, FLOOR + 0.66, 7.14), (2.9, 0.45, 0.14), p["vinyl"], sides="SNEWU")
    t.face("south", LX0, lane_end, 3.06, CEIL, PIT + 0.1, p["coral"], whole=True)
    t.face("north", LX0, lane_end, 3.06, CEIL, PIT - 0.05, p["coral"], whole=True)

    # shoe counter, its shelves on the partition behind
    t.box((9.1, FLOOR + 0.55, -0.5), (0.8, 1.1, 6.0), p["counter"], sides="EWSNU",
          per={"U": p["top"], "S": p["top"], "N": p["top"]})
    t.face("west", -3.6, 2.6, FLOOR + 0.2, FLOOR + 2.8, HX1 - 0.19, p["shoes"], whole=True)
    t.box((9.1, FLOOR + 1.25, 1.6), (0.4, 0.3, 0.4), p["dark"], sides="SNEWU")   # the till

    # the bar
    t.box((20.6, FLOOR + 0.55, 2.0), (0.8, 1.1, 10.0), p["counter"], sides="EWSNU", per={"U": p["top"], "S": p["top"], "N": p["top"]})
    t.face("west", -2.0, 6.0, FLOOR + 0.1, FLOOR + 2.7, AX1 - T - 0.04, p["bottles"], whole=True)
    for k in range(6):
        stool(t, p, 19.7, -2.2 + 1.5 * k)
    for x, z in ((14.6, -5.5), (15.4, -0.5), (14.4, 4.0)):                        # booths, not in a straight line
        t.box((x, FLOOR + 0.74, z), (1.4, 0.08, 0.8), p["top"], sides="SNEWUD")
        t.box((x, FLOOR + 0.36, z), (0.14, 0.72, 0.14), p["steel"], sides="SNEW")
        for dz in (-0.85, 0.85):
            t.box((x, FLOOR + 0.25, z + dz), (1.5, 0.45, 0.5), p["vinyl"], sides="SNEWU")
            t.box((x, FLOOR + 0.75, z + dz * 1.3), (1.5, 0.55, 0.12), p["vinyl"], sides="SNEWU")
    t.box((16.0, FLOOR + 0.75, AZ0 + T + 0.35), (1.1, 1.5, 0.7), p["juke"], sides="SEWU", per={"E": p["coral"], "W": p["coral"], "U": p["coral"]})
    # the doors stand open
    for x, z in ((DOOR[0] - 1.4, ZF - T - 0.65), (DOOR[0] + 1.4, ZF - T - 0.65), (BARDOOR[0] + 0.65, ZF - T - 0.65)):
        t.box((x, FLOOR + 1.22, z), (0.06, 2.42, 1.3), p["door"], sides="EWSNU", per={"S": p["teal"], "N": p["teal"], "U": p["teal"]})


def model(t, p, st, far):
    outside(t, p, far)
    if far:
        return
    t.inside()
    inside(t, p)


def walls():
    """(x0, x1, y0, y1, z0, z1) boxes that are solid."""
    out = []

    def wall(z0, z1, x0, x1, top, holes):
        from oc_game import wall_pieces
        for p0, p1, y0, y1 in wall_pieces(x0, x1, 0, top, holes):
            out.append((p0, p1, y0, y1, z0, z1))
    wall(ZF - T, ZF, HX0, HX1, EAVE, [DOOR])
    wall(ZB, ZB + T, HX0, HX1, EAVE, [BACK])
    wall(ZF - T, ZF, HX1, AX1, AH, [BARDOOR])
    wall(AZ0, AZ0 + T, HX1, AX1, AH, [])
    out += [(HX0, HX0 + T, 0, EAVE, ZB, ZF), (AX1 - T, AX1, 0, AH, AZ0, ZF),
            (HX1 - 0.15, HX1 + 0.15, 0, EAVE, ZB, 5.0), (HX1 - 0.15, HX1 + 0.15, 0, EAVE, 14.0, ZF), (HX1 - 0.15, HX1 + 0.15, 3.2, EAVE, 5.0, 14.0),
            (HX0, HX1, -0.3, FLOOR, ZB, ZF), (HX1, AX1, -0.3, FLOOR, AZ0, ZF),
            (HX1, AX1, AH - 0.4, AH - 0.2, AZ0, ZF)]
    for i in range(PAIRS):
        x = LX0 + PAIR * i
        out += [(x, x + PAIR, 1.16, 3.06, PIT - 0.05, PIT + 0.1), (x, x + PAIR, 0, 1.1, PIT - 0.6, PIT - 0.5),
                (x + 1.58, x + 2.18, 0, 0.66, 3.0, 4.8), (x + 1.45, x + 2.35, 0, 0.88, 5.2, 5.8), (x + 0.45, x + 3.35, 0, 0.95, 6.52, 7.22)]
    out += [(8.7, 9.5, 0, 1.16, -3.5, 2.5), (20.2, 21.0, 0, 1.16, -3.0, 7.0), (15.45, 16.55, 0, 1.56, AZ0 + T, AZ0 + T + 0.7),
            (13.9, 15.3, 0, 1.0, -6.7, -4.3), (14.7, 16.1, 0, 1.0, -1.7, 0.7), (13.7, 15.1, 0, 1.0, 2.8, 5.2),
            (-18.5, -7.5, 7.0, 9.6, 16.05, 16.35), (-4.7, -1.7, 0, 0.6, 17.3, 18.1), (13.0, 15.0, 0, 1.5, -11.7, -10.3), (16.0, 17.6, 0, 1.2, -11.2, -10.0)]
    for x in (0.0, 9.6):
        out.append((x - 0.2, x + 0.2, 0, 3.3, 19.1, 19.5))
    return out


def bowed_solid(b):
    """The bowed roof as it is drawn, slope by slope (until 2026-12-23 flat steps stood in for it, up to 50 cm off)."""
    for x0, x1 in zip(ARC, ARC[1:]):
        b.slab([(x1, ZB - 0.35), (x0, ZB - 0.35), (x0, ZF + 0.35), (x1, ZF + 0.35)], 0, 0, b.first, solid=True, seen=False,
               top_y=[arch(x1), arch(x0), arch(x0), arch(x1)], bottom_y=[EAVE - 0.15] * 4)


sys.modules["its own walls"] = sh.own_solid("oxgate_bowling_alley_painted", walls(), extra=bowed_solid)
ot.build(__file__, "its own walls", {"": {"seed": 63}}, paint, model,
         "Oxgate's bowling alley, painted: a 48 x 36 m hall of the 1960s with a bowed roof, a bar wing, an upswept canopy, a "
         "blank roof sign and a big pin. Walk in at the front (hall or bar) or by the back door: fourteen lanes with pins, ball "
         "returns, seats, a shoe counter and a bar with booths and a jukebox.")
