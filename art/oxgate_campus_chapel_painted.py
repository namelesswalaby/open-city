"""The university chapel, painted: brick and limestone, stained lancets, the bell tower's copper spire, the sanctuary.

Run with:  python3 art/build.py oxgate_campus_chapel_painted
Today's shape and solid (art/oxgate_campus_chapel.py), on art/lib/oc_campus.py. The tablet stays blank. The organist
has left a cardigan by the pipes and music open on the pulpit; the sexton's ladder leans in a corner.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np

import oc_campus as oc
import oc_painter as op
import oc_public as cv
import oc_shape as sh
import oc_trade as ot

W, E, N, S, T, FL = -18.0, 18.0, -27.5, 27.5, 0.46, 0.54
X, EAVE, RIDGE = 16.8, 10.6, 17.6
TZ = S - 6.8
GLASS = ("#2a4c7e", "#b88530", "#8a2c34", "#3a6a58", "#6a4a86", "#486a9a")


def stained(r, u, y0, wide, high, dice, lead="#1e1a18", head=True, lit=0.0):
    """A lancet of leaded colour in a limestone frame, pointed at the top."""
    half, y1 = wide / 2, y0 + high
    spring = y1 - half * 1.2 if head else y1
    def shape(g):
        return np.clip(r.box(u - half - g, y0 - g, u + half + g, spring) +
                       r.poly([(u - half - g, spring), (u + half + g, spring), (u + half * 0.55 + g, spring + (y1 - spring) * 0.66), (u, y1 + g * 1.4),
                               (u - half * 0.55 - g, spring + (y1 - spring) * 0.66)]), 0, 1) if head else r.box(u - half - g, y0 - g, u + half + g, y1 + g)
    r.fill(oc.LIME, shape(0.2))
    r.shade(shape(0.08), "#5a5040", 0.5)
    r.fill(lead, shape(0.0))
    cols = max(2, int(round(wide / 0.45)))
    w = wide / cols
    y = y0 + 0.05
    k = 0
    while y < y1:
        for c in range(cols):
            x = u - half + c * w
            pick = GLASS[int(dice.integers(len(GLASS))) if dice.random() < 0.45 else (0 if 0 < c < cols - 1 else 5)]
            r.fill(pick, r.box(x + 0.03, y, x + w - 0.03, y + 0.4) * shape(-0.07), 0.95)
        y += 0.45
        k += 1
    for x in (u - half / 2.6, u + half / 2.6) if wide > 2.5 else (u,):
        r.fill(oc.LIME if wide > 2.5 else lead, r.box(x - 0.05, y0, x + 0.05, y1) * shape(-0.03))
    r.fill("#e8d8a8", r.oval(u, spring, half * 0.42, half * 0.42) * shape(-0.05), 0.9)
    r.fill("#8a2c34", r.oval(u, spring, half * 0.22, half * 0.22))
    r.light(r.line(u - half, y0 + high * 0.15, u + half, y0 + high * 0.55, 0.35, 0.3) * shape(-0.05), "#e8f4ff", 0.22)
    r.fill(oc.LIME, r.box(u - half - 0.28, y0 - 0.34, u + half + 0.28, y0 - 0.12))
    r.shade(r.box(u - half - 0.22, y0 - 0.55, u + half + 0.22, y0 - 0.34), "#2a1810", 0.45)
    if lit:
        op.glows(r, u - half * 0.8, y0 + 0.2, u + half * 0.8, spring)


def brick(r):
    cv.bricks(r, oc.BRICK, oc.MORTAR, course=0.16, length=0.5)


def base(r, x0=0.0, x1=None):
    x1 = r.mw if x1 is None else x1
    r.fill(oc.LDARK, r.box(x0, 0, x1, 0.7))
    cv.band(r, 0.62, 0.82, oc.LIME, a=x0, b=x1)


def paint(s, st):
    p = {}
    dice = np.random.default_rng(st["seed"] + 1)
    wide = 16.0
    p["side"] = r = oc.wall_strip(s, "lancet bays", wide, EAVE - FL, 34)             # two bays of 8 m, v = y - FL
    brick(r)
    base(r)
    for k in range(2):
        stained(r, 4.0 + 8 * k, 1.6, 2.2, 6.9, dice, lit=k == 0)
        r.drip(4.0 + 8 * k - 1.1, 1.25, 1.1, 0.3, "#3a3028", 0.3)
    cv.band(r, 9.55, 9.95, oc.LIME)
    cv.weather(r, 6, 0.4)
    p["east mid"] = r = ot.block(s, "cloister door wall", 16.0, EAVE - FL, 34)       # u = 8 - z, v = y - FL
    brick(r)
    base(r)
    r.fill(oc.LIME, r.box(6.6, 0, 9.4, 3.0) + r.poly([(6.6, 3.0), (9.4, 3.0), (8.0, 3.9)]))
    r.fill("#24180e", r.box(7.0, 0, 9.0, 2.45))
    for u, y in ((3.0, 2.2), (13.0, 2.2)):
        r.fill(oc.BRONZE, r.box(u - 0.9, y - 0.2, u + 0.9, y + 1.3))
        r.fill("#e8e0c8", r.box(u - 0.75, y - 0.06, u + 0.75, y + 1.16))
        for k in range(7):
            r.shade(r.box(u - 0.55, y + 0.1 + 0.14 * k, u + 0.2 + 0.3 * (k % 2), y + 0.15 + 0.14 * k), "#303038", 0.6)
    for u in (4.0, 12.0):
        stained(r, u, 5.2, 1.7, 3.4, dice)
    cv.band(r, 9.55, 9.95, oc.LIME)
    cv.weather(r, 3, 0.4)

    def front(name, recess_top, big):
        r = ot.block(s, name, 2 * X, EAVE, 26)
        brick(r)
        base(r)
        for u in (4.2, 8.6, 25.0, 29.4):
            stained(r, u, 2.2, 1.7, 6.0, dice, lit=u == 8.6)
        r.fill(oc.LIME, r.box(X - 4.8, recess_top, X + 4.8, EAVE))
        cv.ashlar(r.cut(X - 4.8, recess_top, X + 4.8, EAVE, name + " portal"), oc.LIME, oc.JOINT, 1.2, 0.45)
        if big:
            stained(r, X, 5.7, 5.2, 4.4, dice, lit=True)
        else:
            r.fill("#e8e2cc", r.box(X - 3.4, 5.94, X + 3.4, 6.66))                       # the blank tablet
            r.raised(X - 3.4, 5.94, X + 3.4, 6.66, 0.07, sunk=True)
            stained(r, X, 7.4, 3.8, 3.1, dice, lit=True)
        cv.band(r, 10.2, 10.5, oc.LIME)
        for u in (0.45, 2 * X - 0.45, X - 5.2, X + 5.2):
            oc.quoin_column(r, u, 0.8, 10.2, (0.45, 0.3))
        cv.weather(r, 8, 0.4)
        return r
    p["south"] = front("south front", 5.4, False)
    p["north"] = front("north front", 4.6, True)

    def gable(name):
        r = ot.block(s, name, 2 * X, RIDGE - EAVE, 24)
        brick(r)
        r.fill(oc.LIME, r.oval(X, 2.3, 1.55, 1.55))
        r.fill("#1e1a18", r.oval(X, 2.3, 1.3, 1.3))
        for k in range(8):
            a = k * math.pi / 4
            r.fill(GLASS[k % 6], r.oval(X + 0.8 * math.sin(a), 2.3 + 0.8 * math.cos(a), 0.32, 0.32))
            r.fill(oc.LIME, r.line(X, 2.3, X + 1.3 * math.sin(a + 0.39), 2.3 + 1.3 * math.cos(a + 0.39), 0.08))
        r.fill("#e8d8a8", r.oval(X, 2.3, 0.34, 0.34))
        for a, b in (((0, 0), (X, 7.0)), ((X, 7.0), (2 * X, 0))):
            r.fill(oc.LIME, r.line(a[0], a[1] - 0.25, b[0], b[1] - 0.25, 0.55))
            r.shade(r.line(a[0], a[1] - 0.75, b[0], b[1] - 0.75, 0.35), "#2a1810", 0.4)
        r.mottle(3.0, 2.0, 0.1)
        return r
    p["gable"] = gable("gable end")

    p["porch s"] = r = ot.block(s, "front portal", 10.0, 5.5 - FL, 44)               # u = x + 5, v = y - FL
    cv.ashlar(r, oc.LIME, oc.JOINT, 1.1, 0.45)
    r.fill("#c8bfa6", r.box(3.0, 0, 7.0, 3.5) + r.poly([(3.0, 3.4), (7.0, 3.4), (5.0, 4.9)]))
    r.fill("#24180e", r.box(3.5, 0, 6.5, 3.2))
    stained(r, 5.0, 3.34, 3.0, 1.46, dice, head=False, lit=True)
    for u in (1.7, 8.3):
        r.fill(oc.BRONZE, r.box(u - 0.2, 2.0, u + 0.2, 2.9))
        r.fill("#f4e0a0", r.box(u - 0.12, 2.12, u + 0.12, 2.75))
        op.glows(r, u - 0.12, 2.12, u + 0.12, 2.75)
    r.shade(op.ramp(r.Y, 3.0, 4.9), "#3a3428", 0.25)
    cv.weather(r, 3, 0.35)
    p["porch n"] = r = ot.block(s, "garden door", 10.0, 4.7 - FL, 40)
    cv.ashlar(r, oc.LIME, oc.JOINT, 1.1, 0.45)
    r.fill("#24180e", r.box(3.9, 0, 6.1, 2.5))
    for u in (2.0, 8.0):
        stained(r, u, 1.0, 0.9, 2.4, dice)
    r.shade(op.ramp(r.Y, 2.6, 4.2), "#3a3428", 0.3)
    cv.weather(r, 2, 0.35)
    p["cheek"] = r = ot.block(s, "portal side", 2.4, 4.9, 30)
    cv.ashlar(r, oc.LIME, oc.JOINT, 1.1, 0.45)
    r.shade(op.ramp(r.Y, 2.0, 4.9), "#3a3428", 0.3)
    cv.weather(r, 1, 0.35)
    p["buttress"] = r = ot.block(s, "buttress", 1.35, 9.9 - FL, 36)
    brick(r)
    base(r)
    for y in (4.75, 8.9):
        cv.band(r, y, y + 0.28, oc.LIME, b=1.35)
    cv.weather(r, 2, 0.45)
    p["column"] = oc.column_skin(s, 5.0, 0.58)
    p["lime"] = oc.coping(s)
    p["under"] = oc.small(s, "shaded stone", "#a69e8a")
    p["plinth"] = r = ot.strip(s, "plinth", 6.0, FL, 44)
    r.fill(oc.LDARK)
    r.mottle(0.6, 0.3, 0.14)
    for k in range(5):
        r.shade(r.box(1.2 * k, 0, 1.2 * k + 0.04, FL), "#3a3428", 0.6)
    r.light(r.box(0, FL - 0.07, 6, FL), alpha=0.35)
    r.shade(r.box(0, 0, 6, 0.14), "#3a4024", 0.4)
    p["tread"], p["riser"] = oc.stair(s)
    p["slate"] = oc.slate_roof(s, w=40.0, h=19.0, px=15)

    # ---- the tower
    p["tower"] = r = ot.block(s, "bell tower", 8.2, 12.0, 34)                          # v = y - 11.8
    brick(r)
    for y in (6.0, 11.55):
        cv.band(r, y, y + 0.4, oc.LIME)
    r.fill(oc.LIME, r.box(2.3, 7.6, 5.9, 11.2))
    for u in (3.25, 4.95):
        r.fill("#1c1a18", r.box(u - 0.6, 7.8, u + 0.6, 10.2) + r.oval(u, 10.2, 0.6, 0.75))
        for k in range(8):
            r.fill("#6a6254", r.box(u - 0.6, 7.9 + 0.34 * k, u + 0.6, 8.04 + 0.34 * k))
    stained(r, 4.1, 2.4, 1.2, 3.0, dice, lit=True)
    for u in (0.4, 7.8):
        oc.quoin_column(r, u, 0.2, 11.55, (0.4, 0.28))
    cv.weather(r, 5, 0.25)
    p["lantern"] = r = ot.block(s, "lantern", 6.4, 2.4, 36)
    cv.ashlar(r, oc.LIME, oc.JOINT, 0.9, 0.4)
    for u in (1.9, 3.2, 4.5):
        stained(r, u, 0.45, 0.9, 1.6, dice, lit=True)
    cv.band(r, 2.15, 2.4, "#e2dac6")
    p["copper"] = r = ot.strip(s, "copper", 6.0, 1.6, 36)
    r.fill(oc.COPPER)
    r.mottle(0.8, 0.7, 0.18, warm=False)
    for k in range(10):
        r.shade(r.box(0.6 * k, 0, 0.6 * k + 0.05, 1.6), "#1c3a30", 0.55)
        r.drip(0.6 * k + 0.3, 1.6, float(dice.uniform(0.5, 1.4)), 0.16, "#2a5a48", 0.5)
    r.light(r.box(0, 1.5, 6, 1.6), "#d8f0d8", 0.3)
    p["brass"] = oc.small(s, "brass", oc.BRASS, 0.18)

    # ---- the sanctuary
    p["wall in"] = r = oc.wall_strip(s, "sanctuary bays", 16.0, EAVE - FL, 30)
    cv.room(r, oc.PLASTER, oc.OAK, 1.3, "#3a2414")
    for k in range(2):
        u = 4.0 + 8 * k
        stained(r, u, 1.6, 2.2, 6.9, dice, lit=False)
        r.fill("#c8bfa6", r.box(u + 3.7, 0, u + 4.3, EAVE - FL))
        r.shade(r.box(u + 4.3, 0, u + 4.55, EAVE - FL), "#5a5040", 0.35)
        for y in (2.2, 3.0):                                                          # hymn boards
            r.fill(oc.OAK, r.box(u + 1.9, y, u + 2.9, y + 0.6))
            r.fill("#f0eadc", r.box(u + 2.0, y + 0.1, u + 2.8, y + 0.26) + r.box(u + 2.0, y + 0.34, u + 2.8, y + 0.5))

    def end(name, door, high, big):
        r = ot.block(s, name, 2 * X, EAVE - FL, 24)
        cv.room(r, oc.PLASTER, oc.OAK, 1.3, "#3a2414")
        r.fill("#24180e", r.box(X - door / 2, 0, X + door / 2, high))
        r.fill(oc.OAK, r.box(X - door / 2 - 0.2, high, X + door / 2 + 0.2, high + 0.2))
        if big:
            stained(r, X, 4.6, 5.2, 5.0, dice, lit=False)
            r.fill("#7a2c2b", r.box(X - 6.2, 2.6, X - 3.6, 8.4) + r.box(X + 3.6, 2.6, X + 6.2, 8.4), 0.9)
            for u in (X - 4.9, X + 4.9):
                r.fill(oc.BRASS, r.box(u - 0.1, 4.0, u + 0.1, 7.4) + r.box(u - 0.7, 6.3, u + 0.7, 6.5))
        else:
            stained(r, X, 6.6, 3.8, 3.1, dice, lit=False)
            for u in (8.6, 25.0):
                stained(r, u, 1.66, 1.7, 6.0, dice)
            cv.figure_coat(r, X + 4.0, 1.0, "#4a3428", "#3a3a40")
        return r
    p["south in"] = end("narthex wall", 3.0, 3.2, False)
    p["north in"] = end("chancel wall", 2.2, 2.5, True)
    p["gable in"] = r = ot.block(s, "plaster gable", 2 * X, RIDGE - EAVE, 14)
    r.fill(oc.PLASTER)
    r.mottle(2.0, 1.5, 0.07)
    for a, b in (((0, 0), (X, 7.0)), ((X, 7.0), (2 * X, 0))):
        r.fill(oc.OAK, r.line(a[0], a[1], b[0], b[1], 0.8))
    r.fill(oc.OAK, r.box(X - 0.25, 0, X + 0.25, 7) + r.box(0, 0, 2 * X, 0.4))
    r.fill("#c89830", r.oval(X, 2.3, 1.3, 1.3))
    r.fill("#3a5a8a", r.oval(X, 2.3, 1.05, 1.05))
    r.fill("#e8d8a8", r.oval(X, 2.3, 0.4, 0.4))
    p["vault"] = r = ot.block(s, "timber roof", 56.0, 18.2, 12)                      # u = z, v = up the slope
    r.fill("#b89a70")
    for k in range(73):
        r.shade(r.box(0.76 * k, 0, 0.76 * k + 0.07, 18.2), "#5a3a20", 0.45)
    r.mottle(2.0, 3.0, 0.12)
    for k in range(8):
        r.fill("#4e3420", r.box(1.5 + 7.6 * k, 0, 2.0 + 7.6 * k, 18.2))
    for v in (0.0, 6.0, 12.0, 17.8):
        r.fill("#4e3420", r.box(0, v, 56, v + 0.35))
    r.shade(op.ramp(r.Y, 8, 18.2), "#2a1c14", 0.35)
    p["floor"] = r = ot.strip(s, "oak floor", 8.0, 8.0, 32)
    r.fill("#8a623f")
    for k in range(32):
        r.fill("#96704a" if k % 3 == 0 else "#80582f", r.box(0, 0.25 * k, 8, 0.25 * k + 0.23), float(dice.uniform(0.3, 0.8)))
        x = float(dice.uniform(0, 7.5))
        r.shade(r.box(x, 0.25 * k, x + 0.03, 0.25 * k + 0.25), "#2a1808", 0.6)
    r.mottle(1.5, 1.5, 0.08)
    p["carpet"] = r = ot.block(s, "aisle runner", 3.4, 38.0, 14)
    r.fill("#7a2c2b")
    r.mottle(0.2, 0.2, 0.14)
    r.fill(oc.BRASS, r.box(0.18, 0, 0.3, 38) + r.box(3.1, 0, 3.22, 38), 0.85)
    for k in range(12):
        r.fill("#a8823c", r.poly([(1.7, 3.2 * k + 0.9), (2.3, 3.2 * k + 1.6), (1.7, 3.2 * k + 2.3), (1.1, 3.2 * k + 1.6)]), 0.6)
    r.shade(r.box(1.1, 0, 2.3, 38), "#3a1410", 0.18)
    p["pew"] = r = ot.block(s, "pew back", 7.6, 0.62, 60)
    r.fill("#5e3d23")
    r.mottle(1.4, 0.05, 0.2)
    for k in range(8):
        r.raised(0.1 + 0.94 * k, 0.1, 0.96 + 0.94 * k, 0.46, 0.04, sunk=True)
    r.fill("#8a623f", r.box(0, 0.54, 7.6, 0.62))
    for u in (1.6, 4.4, 5.9):
        r.fill("#6a1c24", r.box(u, 0.16, u + 0.26, 0.44))                           # hymnals in the rack
    p["pew seat"] = oc.oak(s, "pew seat", "#6e4a2a")
    p["pew end"] = r = ot.block(s, "pew end", 0.58, 1.04, 60)
    r.fill("#5e3d23")
    r.mottle(0.05, 0.6, 0.18)
    r.raised(0.08, 0.14, 0.5, 0.8, 0.04, sunk=True)
    r.fill("#8a623f", r.oval(0.29, 0.92, 0.1, 0.09))
    p["marble"] = r = ot.strip(s, "chancel stone", 6.0, 1.4, 30)
    r.fill("#ddd6c4")
    r.mottle(0.5, 0.3, 0.14)
    for k in range(5):
        r.shade(r.box(1.2 * k, 0, 1.2 * k + 0.03, 1.4), "#4a4438", 0.45)
    p["altar"] = r = ot.block(s, "altar", 3.8, 1.08, 70)
    r.fill("#5e3d23")
    r.fill("#f0ece0", r.box(0.5, 0.25, 3.3, 1.08))
    r.fill("#c8a246", r.box(0.5, 0.25, 3.3, 0.33) + r.box(1.84, 0.4, 1.96, 0.94) + r.box(1.66, 0.7, 2.14, 0.8))
    for k in range(9):
        r.shade(r.box(0.6 + 0.3 * k, 0.33, 0.66 + 0.3 * k, 1.0), "#8a8478", 0.3)
    p["cloth"] = r = ot.block(s, "altar top", 3.96, 1.38, 50)
    r.fill("#f0ece0")
    r.mottle(0.6, 0.4, 0.08)
    for u in (0.5, 3.46):
        r.fill("#c8a246", r.oval(u, 0.7, 0.16, 0.16))
        r.fill("#fff0b0", r.oval(u, 0.7, 0.06, 0.06))
    r.fill("#8a2a28", r.box(1.6, 0.4, 2.3, 0.95))
    r.fill("#f4efdc", r.box(1.65, 0.46, 1.93, 0.9) + r.box(1.97, 0.46, 2.25, 0.9))
    p["pulpit"] = r = ot.block(s, "pulpit", 1.15, 1.36, 60)
    r.fill("#5e3d23")
    r.mottle(0.1, 0.7, 0.18)
    r.raised(0.14, 0.2, 1.01, 1.05, 0.05, sunk=True)
    r.fill("#c8a246", r.box(0.52, 0.35, 0.63, 0.9) + r.box(0.35, 0.68, 0.8, 0.77))
    r.fill("#8a623f", r.box(0, 1.22, 1.15, 1.36))
    p["organ"] = r = ot.block(s, "organ case", 4.6, 6.4, 40)                        # v = y - (FL + 0.54)
    r.fill("#5e3d23")
    r.mottle(0.2, 1.4, 0.18)
    r.raised(0.2, 0.25, 4.4, 1.9, 0.08, sunk=True)
    r.fill("#1e140c", r.box(0.35, 2.3, 4.25, 6.2))
    for k in range(11):
        u = 0.55 + 0.35 * k
        h = 3.7 - 0.28 * abs(k - 5)
        r.fill("#c8a246", r.box(u, 2.4, u + 0.27, 2.4 + h))
        r.light(r.box(u + 0.04, 2.4, u + 0.1, 2.4 + h), alpha=0.55)
        r.shade(r.box(u + 0.19, 2.4, u + 0.27, 2.4 + h), "#4a3010", 0.6)
        r.fill("#2a1c0c", r.oval(u + 0.135, 2.9, 0.09, 0.06))
    r.fill("#8a623f", r.box(0, 6.2, 4.6, 6.4) + r.box(0, 2.1, 4.6, 2.3))
    p["ladder"] = r = ot.block(s, "sexton's ladder", 1.0, 4.0, 30)
    r.fill(oc.PLASTER)
    for u in (0.12, 0.8):
        r.fill("#a8845a", r.line(u, 0, u + 0.06, 4.0, 0.09))
    for k in range(11):
        r.fill("#8a6a44", r.box(0.14, 0.3 + 0.34 * k, 0.86, 0.36 + 0.34 * k))
    p["beam"] = oc.oak(s, "roof beam", "#5a3a22")
    p["lamp"] = r = ot.block(s, "hanging lamp", 2.2, 0.5, 30)
    r.fill(oc.BRONZE)
    for k in range(4):
        r.fill("#fff1c0", r.box(0.12 + 0.53 * k, 0.08, 0.5 + 0.53 * k, 0.42))
        op.glows(r, 0.12 + 0.53 * k, 0.08, 0.5 + 0.53 * k, 0.42)
    p["door"] = r = ot.block(s, "door leaf", 1.3, 3.1, 52)
    cv.door(r, 0.04, 0.0, 1.26, 3.06, "#4e2e1a", glass=False, pair=False)
    for y in (0.5, 2.6):
        r.fill("#1c1812", r.box(0.04, y, 0.9, y + 0.08))
    return p


def buttresses(t, p, far):
    for sgn in (-1, 1):
        way, x, inner = ("west", W, W + 1.2) if sgn < 0 else ("east", E, E - 1.2)
        for z in (-24.0, -16.0, -8.0, 8.0, 16.0, 24.0):
            z0, z1 = z - 0.675, z + 0.675
            t.face(way, z0, z1, 0.0 if far else FL, 9.9, x, p["buttress"], whole=True, ground=False)
            if far:
                continue
            lo, hi = sorted((x, inner))
            for side, at in (("south", z1), ("north", z0)):
                t.face(side, lo, hi, FL, 9.9, at, p["buttress"], whole=True, ground=False)
            pts = [(x, 9.9, z1), (x, 9.9, z0), (inner, 10.55, z0), (inner, 10.55, z1)] if sgn > 0 else \
                  [(x, 9.9, z0), (x, 9.9, z1), (inner, 10.55, z1), (inner, 10.55, z0)]
            sh.shape(t, p["lime"], pts, [(0, 0), (1.35, 0), (1.35, 0.45), (0, 0.45)])


def roof(t, p, far):
    tip, top, a, b = X + 0.55, RIDGE + 0.24, N - 0.45, S + 0.45
    low = EAVE - 7.0 * 0.55 / X + 0.24
    uv = [(0, 0), (40, 0), (40, 19), (0, 19)]
    sh.shape(t, p["slate"], [(tip, low, b), (tip, low, a), (0, top, a), (0, top, b)], uv)
    sh.shape(t, p["slate"], [(-tip, low, a), (-tip, low, b), (0, top, b), (0, top, a)], uv)
    if far:
        return
    for sx in (-1, 1):                                                              # the eaves' and verges' thickness
        t.face("east" if sx > 0 else "west", a, b, low - 0.24, low, sx * tip, p["beam"], ground=False)
        for z, front in ((b, True), (a, False)):
            pts = [(sx * tip, low - 0.24, z), (0, top - 0.24, z), (0, top, z), (sx * tip, low, z)]
            if (sx > 0) == front:
                pts = [pts[1], pts[0], pts[3], pts[2]]
            sh.shape(t, p["lime"], pts, [(0, 0), (6, 0), (6, 0.45), (0, 0.45)])


def tower(t, p, far):
    a, b, c, d = -4.1, 4.1, TZ - 4.1, TZ + 4.1
    for way, at, lo, hi in (("south", d, a, b), ("north", c, a, b), ("east", b, c, d), ("west", a, c, d)):
        t.face(way, lo, hi, 11.8, 23.8, at, p["tower"], whole=True, ground=False)
    if not far:
        oc.ring(t, p["lime"], -4.1, 4.1, c, d, 23.8, 24.22, 0.2, under=p["under"])
    t.box((0, 25.4, TZ), (6.4, 2.4, 6.4), p["lantern"], sides="SNEW" if far else "SNEWU", per={"U": p["under"]})
    for y, size, high in ((27.2, 5.6, 1.2), (28.6, 3.6, 1.6), (30.2, 1.8, 1.6)):
        t.box((0, y, TZ), (size, high, size), p["copper"], sides="SNEW" if far else "SNEWU")
    if not far:
        t.box((0, 31.4, TZ), (0.36, 1.0, 0.36), p["brass"], sides="SNEWU")


def outside(t, p, far):
    for way, at, a, b, gap in (("south", S, W, E, 4.8), ("north", N, W, E, 4.8), ("east", E, N, S, 3.6), ("west", W, N, S, 0.0)):
        for u, v in ((a, -gap), (gap, b)) if gap and not (far and way != "south") else ((a, b),):
            t.face(way, u, v, 0, FL, at, p["plinth"])
    t.flat_up(W, -X, N, S, FL, p["tread"])                                          # the plinth's ledge under the buttresses
    t.flat_up(X, E, N, S, FL, p["tread"])
    t.face("west", N, S, FL, EAVE, -X, p["side"], -24.0, None, FL)
    if far:
        t.face("east", N, S, FL, EAVE, X, p["side"], None, 24.0, FL)
    else:
        t.face("east", N, -8.0, FL, EAVE, X, p["side"], None, 24.0, FL)
        t.face("east", 8.0, S, FL, EAVE, X, p["side"], None, 24.0, FL)
        t.wall("east", X, -8.0, 8.0, FL, EAVE, p["east mid"], [(0.0, 2.0, FL, FL + 2.45)], Y0=FL)
    for way, z, r, top, depth in (("south", S, p["south"], 5.4, -2.4), ("north", N, p["north"], 4.6, 2.4)):
        t.wall(way, z, -X, X, 0.0, EAVE, r, [] if far and way == "north" else [(0.0, 8.68, 0.0 if far else FL, top)])
        if not far:
            t.face(way, -4.8, 4.8, 0, FL, z + depth, p["plinth"])
    sh.shape(t, p["gable"], [(-X, EAVE, S), (X, EAVE, S), (0, RIDGE, S)], [(0, 0), (2 * X, 0), (X, 7)])
    sh.shape(t, p["gable"], [(X, EAVE, N), (-X, EAVE, N), (0, RIDGE, N)], [(0, 0), (2 * X, 0), (X, 7)])
    roof(t, p, far)
    tower(t, p, far)
    buttresses(t, p, far)

    zb, zn = S - 2.4, N + 2.4
    t.wall("south", zb, -4.8, 4.8, FL, 5.4, p["porch s"], [] if far else [(0.0, 3.0, FL, FL + 3.2)], Y0=FL)
    for way, x in (("east", -4.34), ("west", 4.34)):
        t.face(way, zb, S, 0.0 if far else FL, 5.4, x, p["cheek"], whole=True)
    if far:
        sh.shape(t, p["tread"], [(-4.8, 0, S), (4.8, 0, S), (4.8, FL, zb), (-4.8, FL, zb)], [(0, 0), (6, 0), (6, 0.6), (0, 0.6)], 0.95)
        return
    t.wall("north", zn, -4.8, 4.8, FL, 4.6, p["porch n"], [(0.0, 2.2, FL, FL + 2.5)], Y0=FL)
    for way, x in (("east", -4.34), ("west", 4.34)):
        t.face(way, N, zn, FL, 4.6, x, p["cheek"], whole=True)
    t.flat_up(-4.8, 4.8, zb, S, 5.4, p["under"], down=True, whole=True)
    t.flat_up(-4.8, 4.8, N, zn, 4.6, p["under"], down=True, whole=True)
    for x in (-4.3, -2.3, 2.3, 4.3):
        t.box((x, 2.93, S - 0.38), (0.58, 4.94, 0.58), p["column"], sides="SNEW")
    ledges = [(0, 0.18), (0.8, 0.36), (1.6, FL), (2.4, FL)]
    oc.flight(t, p["tread"], p["riser"], "south", 0.0, 9.6, S, ledges)
    oc.flight(t, p["tread"], p["riser"], "north", 0.0, 9.6, N, ledges)
    oc.flight(t, p["tread"], p["riser"], "east", 0.0, 7.2, E, [(0, 0.18), (0.8, 0.36), (1.5, FL), (2.2, FL)])
    for way, x in (("east", -4.8), ("west", 4.8)):
        t.face(way, zb, S, 0, FL, x, p["plinth"])
        t.face(way, N, zn, 0, FL, x, p["plinth"])
    for way, z in (("south", -3.6), ("north", 3.6)):
        t.face(way, X, E, 0, FL, z, p["plinth"])
    cv.reveals(t, p["under"], "x", zb - T, zb, 0.0, 3.0, FL, 3.2)
    cv.reveals(t, p["under"], "x", zn, zn + T, 0.0, 2.2, FL, 2.5)
    cv.reveals(t, p["under"], "z", X - T, X, 0.0, 2.0, FL, 2.45)
    for d in (-1, 1):
        t.box((d * 1.42, FL + 1.56, zb - T - 0.65), (0.08, 3.1, 1.26), p["door"], sides="EW")
        t.box((d * 1.04, FL + 1.22, zn + T + 0.5), (0.08, 2.42, 0.96), p["door"], sides="EW")
        t.box((X - T - 0.48, FL + 1.2, d * 0.94), (0.9, 2.38, 0.08), p["door"], sides="SN")


def inside(t, p):
    a, b, c, d = -X + T, X - T, N + T, S - T
    zb, zn = S - 2.4 - T, N + 2.4 + T
    for u, v, z0, z1 in oc.room_floor(a, b, c, d, [(-4.8, 4.8, zb, 99), (-4.8, 4.8, -99, zn)]):
        t.flat_up(u, v, z0, z1, FL + 0.01, p["floor"])
    t.flat_up(-1.7, 1.7, -13.7, 21.0, FL + 0.03, p["carpet"], whole=True)
    t.face("east", c, d, FL, EAVE, a, p["wall in"], -24.0, None, FL)
    t.face("west", c, -8.0, FL, EAVE, b, p["wall in"], None, 24.0, FL)
    t.face("west", 8.0, d, FL, EAVE, b, p["wall in"], None, 24.0, FL)
    t.wall("west", b, -8.0, 8.0, FL, EAVE, p["wall in"], [(0.0, 2.0, FL, FL + 2.45)], Y0=FL)
    for way, z, r, edge, recess, top, door, high in (("north", d, p["south in"], 4.8, zb, 5.4, 3.0, 3.2), ("south", c, p["north in"], 4.8, zn, 4.6, 2.2, 2.5)):
        t.wall(way, z, a, b, FL, EAVE, r, [(0.0, 9.6, FL, top)], Y0=FL)
        t.wall(way, recess, -edge, edge, FL, top, r, [(0.0, door, FL, FL + high)], Y0=FL)
        for side, x in (("east", edge), ("west", -edge)):
            t.face(side, min(z, recess), max(z, recess), FL, top, x, r, whole=False, ground=False)
    t.flat_up(-4.8, 4.8, zb, d, 5.4, p["beam"], whole=True)
    t.flat_up(-4.8, 4.8, c, zn, 4.6, p["beam"], whole=True)
    at = [(0, 0), (2 * X, 0), (X, 7)]
    sh.shape(t, p["gable in"], [(X, EAVE, d), (-X, EAVE, d), (0, RIDGE, d)], at)
    sh.shape(t, p["gable in"], [(-X, EAVE, c), (X, EAVE, c), (0, RIDGE, c)], at)
    low, top = EAVE - 0.02, RIDGE - 0.02
    uv = [(0, 0), (56, 0), (56, 18.2), (0, 18.2)]
    sh.shape(t, p["vault"], [(X, low, N), (X, low, S), (0, top, S), (0, top, N)], uv, 0.85)
    sh.shape(t, p["vault"], [(-X, low, S), (-X, low, N), (0, top, N), (0, top, S)], uv, 0.85)
    # the tower's foot hanging into the roof
    t.flat_up(-4.1, 4.1, TZ - 4.1, TZ + 4.1, 11.8, p["gable in"], down=True, whole=True)
    for way, at, lo, hi in (("south", TZ + 4.1, -4.1, 4.1), ("north", TZ - 4.1, -4.1, 4.1), ("east", 4.1, TZ - 4.1, TZ + 4.1), ("west", -4.1, TZ - 4.1, TZ + 4.1)):
        t.face(way, lo, hi, 11.8, 16.0, at, p["gable in"], whole=True, ground=False)
    for z in (-20.0, -12.0, -4.0, 4.0, 12.0, 20.0):
        t.box((0, EAVE - 0.3, z), (X * 2 - 1.2, 0.44, 0.38), p["beam"], sides="SND")
        t.box((0, EAVE - 0.6, z), (2.2, 0.14, 0.5), p["lamp"], sides="SND")
    for z in (18.0, 15.25, 12.5, 9.75, 7.0, 4.25, -4.0, -6.75):
        for x in (-6.8, 6.8):
            t.flat_up(x - 3.8, x + 3.8, z - 0.26, z + 0.26, FL + 0.49, p["pew seat"])
            for way, at in (("north", z + 0.17), ("south", z + 0.27)):
                t.face(way, x - 3.8, x + 3.8, FL + 0.47, FL + 1.09, at, p["pew"], whole=True, ground=False)
            for ox in (-3.72, 3.72):
                for way, dx in (("west", -0.07), ("east", 0.07)):
                    t.face(way, z - 0.29, z + 0.29, FL, FL + 1.04, x + ox + dx, p["pew end"], whole=True, ground=False)
    # the chancel: three stone steps up to the altar
    for half, front, y in ((11.0, -13.7, FL + 0.18), (10.4, -15.1, FL + 0.36), (9.8, -16.5, FL + 0.54)):
        back = -23.3
        t.flat_up(-half, half, back, front, y, p["marble"])
        t.face("south", -half, half, y - 0.18, y, front, p["riser"], ground=False)
        for way, x in (("west", -half), ("east", half)):
            t.face(way, back, front, y - 0.18, y, x, p["riser"], ground=False)
    y = FL + 0.54
    t.flat_up(-1.7, 1.7, -19.5, -16.5, y + 0.01, p["carpet"], whole=True)
    t.box((0, y + 0.57, -20.2), (3.8, 1.14, 1.25), p["altar"], sides="SNEWU", per={"U": p["cloth"]})
    t.box((-5.4, y + 0.68, -17.6), (1.15, 1.36, 1.15), p["pulpit"], sides="SNEWU", per={"U": p["pew seat"]})
    for x in (-8.6, 8.6):
        t.box((x, y + 3.2, -23.6), (4.6, 6.4, 1.1), p["organ"], sides="SEWU", per={"U": p["beam"], "E": p["beam"], "W": p["beam"]})
    t.face("south", 13.6, 14.6, FL, FL + 4.0, c + 0.05, p["ladder"], whole=True, ground=False)


def model(t, p, st, far):
    outside(t, p, far)
    if far:
        return
    t.inside()
    inside(t, p)


ot.build(__file__, "oxgate_campus_chapel", {"": {"seed": 31}}, paint, model,
         "Oxgate University's chapel, painted: brick and limestone with stepped buttresses, leaded stained lancets, the "
         "bell tower with its stepped copper spire, the blank tablet over the portal, and the walkable sanctuary with "
         "pews, runner, chancel, altar, pulpit and organ pipes.")
