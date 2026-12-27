"""The 1910s armory, painted: two crenellated towers, the stone sally port and the long drill hall under its vault.

Run with:  python3 art/build.py oxgate_armory_painted
Today's shape and solid (art/oxgate_armory.py). The town still uses it: a Guard unit's old photographs, folding tables
for the Friday supper, a pickup's oil stain in the motor bay and a chalked tally nobody has wiped off.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import oc_civic as cv
import oc_home_paint as hm
import numpy as np
import oc_painter as op
import oc_shape as sh
import oc_trade as ot

DOOR, BAY = (0.0, 3.70, 0.04, 3.50), (0.0, 4.20, 0.04, 3.84)
PASS = [(0.0, 9.0, 0.0, 8.22)]
BRICK, DARK, STONE, SLATE, IRON, CREAM = "#8c3a2b", "#69281d", "#d1c9b8", "#2d323a", "#22252a", "#ede7d8"


def brick(r, colour=BRICK, plinth=True, y0=0.0):
    op.brick(r, colour, course=0.15, length=0.42, mortar="#a98a74", lively=0.42)
    r.mottle(3.0, 2.2, 0.14)
    if plinth and y0 < 1.3:
        r.fill(STONE, r.box(0, 0, r.mw, 1.3 - y0))
        for j, y in enumerate((0.0, 0.44, 0.88)):
            r.shade(r.box(0, y - y0, r.mw, y - y0 + 0.05), "#6a6252", 0.7)
            for k in range(int(r.mw / 0.9) + 1):
                x = 0.9 * k + 0.45 * (j % 2)
                r.shade(r.box(x, y - y0, x + 0.05, y - y0 + 0.44), "#6a6252", 0.55)
        r.shade((1 - op.ramp(r.Y, 0.0, 0.7)) * r.noise(0.7, 0.3), "#3a3426", 0.6)


def window(r, c, y, w, h, i, day=False):
    """A tall iron window in small panes under a stone head; y: its middle."""
    x0, x1, y0, y1 = c - w / 2, c + w / 2, y - h / 2, y + h / 2
    r.fill(STONE, r.box(x0 - 0.13, y1, x1 + 0.13, y1 + 0.18))
    r.raised(x0 - 0.13, y1, x1 + 0.13, y1 + 0.18, 0.035)
    r.fill(IRON, r.box(x0, y0, x1, y1))
    cols, rows = (3 if w > 1.8 else 2), 3
    for a in range(cols):
        for b in range(rows):
            p, q = x0 + 0.08 + (w - 0.1) * a / cols, y0 + 0.08 + (h - 0.1) * b / rows
            if day:
                r.fill("#b8d0dc", r.box(p, q, p + (w - 0.1) / cols - 0.06, q + (h - 0.1) / rows - 0.06))
            else:
                op.pane(r, p, q, p + (w - 0.1) / cols - 0.06, q + (h - 0.1) / rows - 0.06, seed_x=i + a + b * 2.3)
    r.fill(CREAM, r.box(c - 0.025, y0, c + 0.025, y1), 0.8)
    r.fill(STONE, r.box(x0 - 0.12, y0 - 0.14, x1 + 0.12, y0))
    r.shade(r.box(x0 - 0.1, y0 - 0.32, x1 + 0.1, y0 - 0.14), "#2a1410", 0.45)
    r.drip(x0 + 0.1, y0 - 0.14, 0.9, 0.14, "#2a1410", 0.4)
    r.drip(x1 - 0.1, y0 - 0.14, 0.6, 0.1, "#d8c8b0", 0.3)


def tower(s, name, w, side, seed):
    r = ot.block(s, name, w, 11.0, 40)
    brick(r)
    for y in (4.55, 8.20):
        r.fill(STONE, r.box(0, y - 0.1, w, y + 0.1))
        r.shade(r.box(0, y - 0.24, w, y - 0.1), "#2a1410", 0.45)
    window(r, w / 2, 6.4, 0.9 if side else 0.82, 1.85, seed)
    window(r, w / 2, 2.85, 0.9 if side else 0.82, 1.70, seed + 1)
    r.shade(r.box(0, 10.4, w, 11.0), "#1c1008", 0.45)
    r.drip(0.5, 10.7, 2.2, 0.3, "#2a1410", 0.4)
    r.drip(w - 0.4, 10.7, 1.4, 0.2, "#d8c8b0", 0.3)
    return r


def paint(s, st):
    p = {}
    p["towerf"] = tower(s, "tower front", 3.2, False, 1)
    p["towers"] = tower(s, "tower side", 3.4, True, 3)
    r = p["head"] = ot.block(s, "headhouse", 14.4, 9.1, 40)
    brick(r)
    for x, y, w, h, i in ((-4.85, 2.75, 1.65, 2.15, 4), (4.85, 2.75, 1.65, 2.15, 5), (-4.85, 6.75, 1.65, 2.05, 6), (4.85, 6.75, 1.65, 2.05, 7),
                          (-1.6, 7.05, 1.4, 1.85, 8), (1.6, 7.05, 1.4, 1.85, 9)):
        window(r, x + 7.2, y, w, h, i)
    for k in range(-4, 5):                                                      # voussoirs over the sally port
        a = k * 0.16
        r.fill(STONE, r.line(7.2 + 2.0 * k / 4, 3.55, 7.2 + 2.5 * k / 4, 4.45 - abs(a) * 0.3, 0.34))
    r.shade(r.box(0, 8.3, 14.4, 9.1), "#1c1008", 0.4)
    p["conn"] = r = ot.block(s, "connector", 2.2, 8.7, 30)
    brick(r, plinth=False)
    r.shade(r.box(0, 8.0, 2.2, 8.7), "#1c1008", 0.4)
    r = p["hall"] = ot.block(s, "hall side", 10.8, 7.2, 40)
    brick(r)
    for i, z in enumerate((-6.65, -3.15, 0.30)):
        window(r, z + 8.6, 4.15, 2.2, 3.4, 11 + i)                              # u from the north end (west face)
    r.shade(r.box(0, 6.6, 10.8, 7.2), "#1c1008", 0.45)
    r = p["rear"] = ot.block(s, "hall rear", 18.4, 7.2, 34)
    brick(r)
    for x in (-5.65, 5.65):
        window(r, x + 9.2, 4.15, 2.2, 3.1, 15)
    r.fill(STONE, r.box(9.2 - 2.42, 3.84, 9.2 + 2.42, 4.2))
    r.raised(9.2 - 2.42, 3.84, 9.2 + 2.42, 4.2, 0.04)
    for x in (-2.35, 2.1):
        r.fill("#d9a621", r.box(9.2 + x, 0.0, 9.2 + x + 0.25, 1.4))
        for k in range(5):
            r.fill(IRON, r.line(9.2 + x, 0.2 + 0.28 * k, 9.2 + x + 0.25, 0.4 + 0.28 * k, 0.08))
    p["crown"] = r = ot.block(s, "crown", 18.4, 3.0, 30)                        # y 7.2 up
    brick(r, plinth=False)
    for y in (1.51, 2.23, 2.94):
        r.fill(STONE, r.box(0, y - 0.09, 18.4, y + 0.07))
    r.fill(STONE, r.oval(9.2, 1.95, 0.5, 0.5))
    r.fill("#1c3354", r.oval(9.2, 1.95, 0.36, 0.36))
    r.fill("#d1a63f", r.poly([(9.0, 1.8), (9.4, 1.8), (9.2, 2.2)]))
    p["cap"] = r = ot.block(s, "coping", 2.0, 0.5, 48)
    r.fill(STONE)
    r.mottle(0.5, 0.3, 0.14)
    r.shade(r.box(0, 0, 2, 0.05), "#6a6252", 0.6)
    p["stone"] = r = ot.block(s, "stone", 1.3, 3.5, 40)
    r.fill(STONE)
    r.mottle(0.6, 0.5, 0.14)
    for k in range(1, 8):
        r.shade(r.box(0, 0.44 * k, 1.3, 0.44 * k + 0.04), "#6a6252", 0.7)
    r.shade((1 - op.ramp(r.Y, 0.0, 0.7)) * r.noise(0.4, 0.3), "#3a3426", 0.6)
    p["merlon"] = r = ot.block(s, "merlon", 0.8, 0.68, 56)
    brick(r, plinth=False)
    r.fill(STONE, r.box(0, 0.55, 0.8, 0.68))
    p["pil"] = r = ot.block(s, "pilaster", 0.56, 7.2, 40)
    brick(r, DARK, plinth=False)
    r.fill(STONE, r.box(0, 0, 0.56, 0.7))
    r.shade((1 - op.ramp(r.Y, 0.0, 0.9)), "#3a3426", 0.4)
    p["sign"] = r = ot.block(s, "tablet", 5.2, 0.74, 60)
    r.fill("#f2ede0")
    r.mottle(1.0, 0.3, 0.09)
    r.raised(0.07, 0.07, 5.13, 0.67, 0.04, sunk=True)
    for x in (0.6, 2.4, 4.4):
        r.drip(x, 0.68, 0.45, 0.14, "#8a7a5a", 0.4)
    p["slate"] = r = ot.block(s, "slate", 11.0, 4.0, 30)
    op.shingles(r, SLATE, row=0.24, tab=0.34)
    r.mottle(2.4, 1.0, 0.22)
    r.fill("#5a7a4a", op.ramp(r.noise(1.2, 0.8, 3), 0.7, 0.92), 0.3)
    for x in (2.0, 7.5):
        r.drip(x, 4.0, 2.0, 0.3, "#8a4a28", 0.4)
    p["flat"] = hm.tar(s, "roof", 16.0, 8.0)
    p["monitor"] = r = ot.block(s, "monitor", 8.2, 1.15, 40)
    brick(r, DARK, plinth=False)
    r.fill(IRON, r.box(0.3, 0.22, 7.9, 0.98))
    for k in range(12):
        op.pane(r, 0.38 + 0.625 * k, 0.28, 0.94 + 0.625 * k, 0.92, seed_x=k * 1.7)
    p["iron"] = ot.flat(s, "iron", IRON, 0.1)
    p["yellow"] = r = ot.block(s, "bollard", 0.24, 1.06, 64)
    r.fill("#d9a621")
    r.fill(IRON, r.box(0, 0.7, 0.24, 0.82))
    r.shade((1 - op.ramp(r.Y, 0, 0.3)), "#3a3020", 0.5)
    p["pole"] = ot.flat(s, "pole", CREAM, 0.1)
    p["gold"] = ot.flat(s, "gold", "#d1a63f", 0.12)
    p["flag"] = r = ot.block(s, "pennant", 1.76, 1.02, 40)
    r.fill("#1c3354")
    r.fill("#d1a63f", r.box(0, 0.39, 1.76, 0.63))
    r.fill("#d1a63f", r.oval(0.5, 0.51, 0.26, 0.26))
    r.fill("#1c3354", r.oval(0.5, 0.51, 0.14, 0.14))
    r.shade(r.noise(0.5, 1.0, 2), "#10182a", 0.3)
    p["kiosk"] = r = ot.block(s, "notice kiosk", 1.62, 1.04, 56)
    r.fill("#a19888")
    r.fill("#f2ede0", r.box(0.09, 0.09, 1.53, 0.95))
    for x, y, c in ((0.16, 0.45, "#e8d060"), (0.62, 0.3, "#f8f8f0"), (1.08, 0.5, "#a8c8d8"), (0.2, 0.14, "#e8a8a0")):
        r.fill(c, r.box(x, y, x + 0.34, y + 0.38))
        for k in range(3):
            r.fill("#3a342c", r.box(x + 0.04, y + 0.08 + 0.07 * k, x + 0.28, y + 0.1 + 0.07 * k))
    p["apron"] = r = ot.block(s, "apron", 22.4, 19.2, 26)
    r.fill("#6e6c66")
    r.mottle(2.0, 2.0, 0.2)
    for k in range(1, 8):
        r.shade(r.box(2.8 * k, 0, 2.8 * k + 0.05, 19.2), "#2a2824", 0.55)
    for y in (3.2, 6.4, 9.6, 12.8, 16.0):
        r.shade(r.box(0, y, 22.4, y + 0.05), "#2a2824", 0.55)
    r.fill("#b8b0a0", r.box(9.35, 16.0, 13.05, 19.2), 0.6)                       # the walk up to the door
    r.shade(r.oval(11.2, 1.0, 1.0, 0.7, 0.5), "#14120e", 0.55)
    r.fill("#d9a621", r.box(9.0, 0, 9.14, 1.6))
    r.fill("#d9a621", r.box(13.26, 0, 13.4, 1.6))
    p["edge"] = ot.flat(s, "apron edge", "#5a5850", 0.15)

    # indoors
    r = p["ifront"] = ot.block(s, "foyer front", 14.4, 8.64, 30)
    hm.wall_in(r, CREAM, "#6e4b2a", 1.4)
    for x, y, w, h, i in ((-4.85, 2.75, 1.65, 2.15, 4), (4.85, 2.75, 1.65, 2.15, 5), (-4.85, 6.75, 1.65, 2.05, 6), (4.85, 6.75, 1.65, 2.05, 7),
                          (-1.6, 7.05, 1.4, 1.85, 8), (1.6, 7.05, 1.4, 1.85, 9)):
        window(r, 7.2 - x, y, w, h, i, day=True)
    r = p["ifside"] = ot.block(s, "foyer side", 2.5, 8.64, 36)
    hm.wall_in(r, CREAM, "#6e4b2a", 1.4)
    for k in range(3):                                                           # the old unit, in rows
        for j in range(2):
            x, y = 0.25 + 0.72 * k, 1.8 + 0.6 * j
            r.fill("#3a2414", r.box(x, y, x + 0.58, y + 0.45))
            r.fill("#c8c0ac", r.box(x + 0.05, y + 0.05, x + 0.53, y + 0.4))
            for q in range(4):
                r.fill("#5a5448", r.oval(x + 0.12 + 0.11 * q, y + 0.18, 0.045, 0.09))
    r.fill("#d1a63f", r.box(0.7, 3.3, 1.8, 4.1))
    r.raised(0.7, 3.3, 1.8, 4.1, 0.08)
    r = p["ipier"] = ot.block(s, "passage wall", 4.3, 8.4, 34)
    hm.wall_in(r, CREAM, "#6e4b2a", 1.4)
    r.fill("#1c3354", r.poly([(1.6, 6.8), (3.0, 6.8), (3.0, 4.4), (2.3, 4.9), (1.6, 4.4)]))
    r.fill("#d1a63f", r.oval(2.3, 5.9, 0.4, 0.4))
    r.fill("#d1a63f", r.box(1.5, 6.8, 3.1, 6.92))
    r = p["ihall"] = ot.block(s, "drill hall side", 10.22, 7.2, 34)
    brick(r, plinth=False)
    r.fill(CREAM, r.box(0, 0, 10.22, 2.2))
    r.fill("#6e4b2a", r.box(0, 2.2, 10.22, 2.34))
    for i, z in enumerate((-6.65, -3.15, 0.30)):
        window(r, z + 8.2, 4.15, 2.2, 3.4, 11 + i, day=True)
    for k in range(9):                                                           # folding tables, stood on edge
        r.fill("#8a6a44", r.box(1.0 + 0.2 * k, 0.05, 1.15 + 0.2 * k, 1.6))
    r.fill("#24302c", r.box(5.6, 0.7, 7.9, 1.8))
    for k in range(4):
        for q in range(5):
            r.fill("#d8dcd0", r.box(5.85 + 0.45 * k + 0.07 * q, 1.1, 5.88 + 0.45 * k + 0.07 * q, 1.45), 0.8)
        r.fill("#d8dcd0", r.line(5.8 + 0.45 * k, 1.15, 6.2 + 0.45 * k, 1.4, 0.025), 0.8)
    r = p["irear"] = ot.block(s, "drill hall rear", 17.6, 7.2, 30)
    brick(r, plinth=False)
    r.fill(CREAM, r.box(0, 0, 17.6, 2.2))
    r.fill("#6e4b2a", r.box(0, 2.2, 17.6, 2.34))
    for x in (-5.65, 5.65):
        window(r, 8.8 - x, 4.15, 2.2, 3.1, 15, day=True)
    r.fill("#a63a30", r.box(3.6, 0.5, 4.0, 1.5))                                # extinguisher and a hose reel
    r.fill("#a63a30", r.oval(13.8, 1.3, 0.5, 0.5))
    r.fill(CREAM, r.oval(13.8, 1.3, 0.3, 0.3))
    p["iwood"] = r = ot.block(s, "drill floor", 17.6, 10.6, 36)
    r.fill("#9e7344")
    for k in range(58):
        r.shade(r.box(0, 0.185 * k, 17.6, 0.185 * k + 0.022), "#3a2410", 0.45)
    r.mottle(2.5, 0.2, 0.2)
    for m in (np.maximum(r.box(1.2, 1.0, 16.4, 9.6) - r.box(1.3, 1.1, 16.3, 9.5), 0), r.box(8.75, 1.0, 8.85, 9.6),
              np.maximum(r.oval(8.8, 5.3, 1.7, 1.7) - r.oval(8.8, 5.3, 1.6, 1.6), 0)):
        r.fill("#e8dcc0", m, 0.8)
    r.shade(r.oval(8.8, 1.2, 1.1, 0.7, 0.6), "#14100a", 0.55)                   # the pickup's drip
    p["iterr"] = r = ot.block(s, "foyer floor", 15.8, 4.9, 30)
    hm.tiles(r, "#a8a296", "#8a8478", 0.55)
    r.fill("#1c3354", r.oval(7.9, 2.4, 1.3, 1.3))
    r.fill("#d1a63f", r.poly([(7.1, 2.0), (8.7, 2.0), (7.9, 3.4)]))
    p["iroof"] = r = ot.block(s, "vault boards", 11.0, 4.0, 20)
    r.fill("#b09a78")
    for k in range(20):
        r.shade(r.box(0, 0.2 * k, 11, 0.2 * k + 0.025), "#3a2c18", 0.5)
    for x in (1.0, 4.0, 7.0, 10.0):
        r.fill("#454c54", r.box(x, 0, x + 0.2, 4.0))
    p["ceil"] = r = ot.block(s, "foyer ceiling", 15.8, 4.9, 14)
    hm.ceiling(r, lamps=[(4.0, 2.4, 1.4, 0.4), (11.8, 2.4, 1.4, 0.4)])
    p["steel"] = r = ot.flat(s, "steel", "#454c54", 0.14)
    p["lamp"] = r = ot.block(s, "lamp", 0.5, 0.3, 40)
    r.fill("#ffefc2")
    op.glows(r, 0, 0, 0.5, 0.3)
    p["oak"] = r = ot.block(s, "case", 1.9, 1.06, 40)
    r.fill("#6e4b2a")
    r.mottle(0.6, 0.1, 0.18)
    r.raised(0.1, 0.12, 0.9, 0.94, 0.05, sunk=True)
    r.raised(1.0, 0.12, 1.8, 0.94, 0.05, sunk=True)
    p["vitrine"] = r = ot.block(s, "show case", 1.84, 0.54, 50)
    r.fill("#8aa8b8")
    r.fill("#1c3354", r.box(0.25, 0.08, 0.6, 0.3))                               # a folded flag, a helmet, letters
    r.fill("#5a6a3a", r.oval(1.0, 0.14, 0.26, 0.2))
    r.fill("#e8e0cc", r.box(1.35, 0.08, 1.65, 0.34))
    r.light(r.line(0.2, 0.05, 0.7, 0.5, 0.1), "#ffffff", 0.45)
    r.shade(r.box(0, 0.5, 1.84, 0.54), "#2a1c10", 0.8)
    p["jamb"] = ot.flat(s, "jamb", STONE, 0.12)
    return p


def slope(t, r, xa, ya, xb, yb, z0, z1, th=0.18, far=False, under=None, edge=None):
    """One leaf of the vault from (xa, ya) to (xb, yb), xa < xb, running z0..z1."""
    L, D = r.mw, r.mh
    uv = [(0, 0), (L, 0), (L, D), (0, D)]
    if ya < yb:                                                                 # the eave is at xa, the west
        sh.shape(t, r, [(xa, ya, z0), (xa, ya, z1), (xb, yb, z1), (xb, yb, z0)], uv, 1.0)
    else:
        sh.shape(t, r, [(xb, yb, z1), (xb, yb, z0), (xa, ya, z0), (xa, ya, z1)], uv, 0.92)
    if far:
        return
    e = edge
    ev = [(0, 0), (e.mw, 0), (e.mw, e.mh), (0, e.mh)]
    sh.shape(t, e, [(xa, ya - th, z1), (xb, yb - th, z1), (xb, yb, z1), (xa, ya, z1)], ev, 0.9)
    sh.shape(t, e, [(xb, yb - th, z0), (xa, ya - th, z0), (xa, ya, z0), (xb, yb, z0)], ev, 0.9)


def under(t, r, xa, ya, xb, yb, z0, z1, th=0.18):
    uv = [(0, 0), (r.mw, 0), (r.mw, r.mh), (0, r.mh)]
    sh.shape(t, r, [(xa, ya - th, z0), (xb, yb - th, z0), (xb, yb - th, z1), (xa, ya - th, z1)], uv, 0.85)


def model(t, p, st, far):
    none = ()
    # the plaza
    t.flat_up(-11.2, 11.2, -9.6, 9.6, 0.02, p["apron"], whole=True)
    if not far:
        for way, at, a, b in (("south", 9.6, -11.2, 11.2), ("north", -9.6, -11.2, 11.2), ("east", 11.2, -9.6, 9.6), ("west", -11.2, -9.6, 9.6)):
            t.face(way, a, b, -0.14, 0.02, at, p["edge"], whole=True, ground=False)
    # the towers
    for cx in (-8.8, 8.8):
        out = "east" if cx > 0 else "west"
        t.face("south", cx - 1.6, cx + 1.6, 0, 11.0, 7.8, p["towerf"], whole=True)
        t.face("north", cx - 1.6, cx + 1.6, 0, 11.0, 4.4, p["towerf"], whole=True)
        for way, x in (("west", cx - 1.6), ("east", cx + 1.6)):
            t.face(way, 4.4, 7.8, 0, 11.0, x, p["towers"], whole=True)
        t.flat_up(cx - 1.6, cx + 1.6, 4.4, 7.8, 11.0, p["flat"], whole=True)
        if far:
            continue
        t.box((cx, 10.84, 6.1), (3.54, 0.32, 3.74), p["cap"], sides="SNEWUD")
        for mx, mz in ((-1.34, -1.44), (0.0, -1.44), (1.34, -1.44), (-1.34, 1.44), (0.0, 1.44), (1.34, 1.44), (-1.34, 0.0), (1.34, 0.0)):
            t.box((cx + mx, 11.37, 6.1 + mz), (0.68, 0.74, 0.68), p["merlon"], sides="SNEWU", per={"U": p["cap"]})
    # the headhouse and its battlements
    t.wall("south", 7.3, -7.2, 7.2, 0, 9.1, p["head"], none if far else [DOOR])
    t.flat_up(-7.3, 7.3, 2.2, 7.3, 8.82, p["flat"], whole=True)
    for way, x in (("west", -9.7), ("east", 9.7)):
        t.face(way, 2.2, 4.4, 0, 8.7, x, p["conn"], whole=True)
    for s in (-1, 1):
        t.flat_up(min(s * 7.9, s * 9.7), max(s * 7.9, s * 9.7), 2.2, 4.4, 8.7, p["flat"], whole=True)
    if not far:
        for way, a, b in (("north", -9.7, -9.2), ("north", 9.2, 9.7)):
            t.face(way, a, b, 0, 8.7, 2.2, p["conn"], whole=True)
        t.box((0.0, 8.94, 7.38), (14.4, 0.30, 0.48), p["cap"], sides="SUD")
        for mx in (-6.10, -4.58, -3.05, -1.52, 0.0, 1.52, 3.05, 4.58, 6.10):
            t.box((mx, 9.43, 7.12), (0.9, 0.68, 0.46), p["merlon"], sides="SNEWU", per={"U": p["cap"]})
    # the drill hall
    for way, x in (("west", -9.2), ("east", 9.2)):
        t.face(way, -8.6, 2.2, 0, 7.2, x, p["hall"], whole=True)
        if far:
            continue
        s = -1 if x < 0 else 1
        t.box((x + s * 0.08, 7.08, -3.2), (0.24, 0.24, 10.96), p["cap"], sides=("W" if s < 0 else "E") + "UD")
        for pz in (-8.40, -4.90, -1.40, 2.00):
            t.box((x + s * 0.12, 3.6, pz), (0.28, 7.2, 0.56), p["pil"], sides=("W" if s < 0 else "E") + "SN")
    t.wall("north", -8.6, -9.2, 9.2, 0, 7.2, p["rear"], none if far else [BAY])
    # the crown of the rear wall, both its faces, in three steps
    cr = p["crown"]
    steps = ((9.2, 7.2, 8.73), (6.6, 8.73, 9.47), (3.8, 9.47, 10.2))
    for hw, y0, y1 in steps:
        for z, flip in ((-8.6, True), (-8.2, False)):
            if far and not flip:
                continue
            pts = [(-hw, y0, z), (hw, y0, z), (hw, y1, z), (-hw, y1, z)]
            if flip:
                pts = [pts[1], pts[0], pts[3], pts[2]]
            sh.shape(t, cr, pts, [(9.2 - hw, y0 - 7.2), (9.2 + hw, y0 - 7.2), (9.2 + hw, y1 - 7.2), (9.2 - hw, y1 - 7.2)], 0.97)
        if not far:
            t.flat_up(-hw, hw, -8.68, -8.12, y1, p["cap"], whole=True)
            for way, x in (("west", -hw), ("east", hw)):
                t.face(way, -8.6, -8.2, y0, y1, x, p["conn"], whole=True, ground=False)
    # the front end of the vault behind the headhouse
    for hw, y0, y1 in ((7.2, 8.22, 10.07), (4.3, 9.05, 10.06)):
        if far and hw < 5:
            continue
        for way, z in (("south", 2.56), ("north", 2.2)):
            if far and way == "north":
                continue
            t.face(way, -hw, hw, y0 if hw > 5 else 10.07 - 0.01, y1 if hw > 5 else 10.55, z, p["conn"], whole=True, ground=False)
        t.flat_up(-hw, hw, 2.2, 2.56, y1 if hw > 5 else 10.55, p["cap"], whole=True)
    # the vault
    z0, z1 = -8.45, 2.45
    leaves = ((-9.45, 7.15, -5.95, 8.85), (-6.05, 8.82, 0.0, 10.05), (0.0, 10.05, 6.05, 8.82), (5.95, 8.85, 9.45, 7.15))
    for q in leaves:
        slope(t, p["slate"], *q, z0, z1, far=far, edge=p["conn"])
    # the roof light along the spine
    for way, x in (("west", -1.8), ("east", 1.8)):
        t.face(way, -7.2, 1.0, 9.55, 10.70, x, p["monitor"], whole=True, ground=False)
    for way, z in (("south", 1.0), ("north", -7.2)):
        t.face(way, -1.8, 1.8, 9.55, 10.75, z, p["conn"], whole=True, ground=False)
    slope(t, p["slate"], -2.05, 10.68, 0.0, 11.08, -7.4, 1.2, 0.14, far=far, edge=p["conn"])
    slope(t, p["slate"], 0.0, 11.08, 2.05, 10.68, -7.4, 1.2, 0.14, far=far, edge=p["conn"])
    # the flagpole and its pennant
    t.box((-5.4, 6.6, 8.6), (0.16, 11.7, 0.16), p["pole"], sides="SNEW")
    t.face("south", -5.36, -3.6, 11.24, 12.26, 8.6, p["flag"], whole=True, ground=False)
    t.face("north", -5.36, -3.6, 11.24, 12.26, 8.6, p["flag"], whole=True, ground=False)
    if far:
        return
    t.box((-5.4, 0.36, 8.6), (0.96, 0.72, 0.96), p["stone"], sides="SNEWU")
    t.box((-5.4, 0.76, 8.6), (1.06, 0.10, 1.06), p["cap"], sides="SNEWU")
    t.box((-5.4, 12.54, 8.6), (0.18, 0.18, 0.18), p["gold"], sides="SNEWU")
    # the sally port's stonework and the blank tablet
    for x in (-2.17, 2.17):
        t.box((x, 1.75, 7.38), (0.64, 3.5, 0.28), p["stone"], sides="SEWU")
    t.box((0.0, 3.78, 7.40), (4.98, 0.56, 0.32), p["cap"], sides="SEWUD")
    t.box((0.0, 3.92, 7.44), (0.56, 0.72, 0.32), p["cap"], sides="SEWUD")
    t.box((0.0, 5.10, 7.39), (5.54, 1.02, 0.16), p["cap"], sides="SEWUD")
    t.face("south", -2.6, 2.6, 4.73, 5.47, 7.50, p["sign"], whole=True, ground=False)
    # the notice kiosk and the bollards
    for x in (5.57, 7.13):
        t.box((x, 1.05, 8.65), (0.12, 2.10, 0.12), p["iron"], sides="SNEW")
    t.box((6.35, 1.48, 8.65), (1.62, 1.04, 0.14), p["cap"], sides="SNEWUD", per={"S": p["kiosk"]})
    t.box((6.35, 2.06, 8.65), (1.88, 0.12, 0.36), p["cap"], sides="SNEWUD")
    for x in (-2.45, 2.45):
        t.box((x, 0.53, -8.96), (0.22, 1.06, 0.22), p["yellow"], sides="SNEWU")
    cv.reveals(t, "south", 7.3, 0.4, [DOOR], p["jamb"], y_from=0.04)
    cv.reveals(t, "north", -8.6, 0.4, [BAY], p["jamb"], y_from=0.04)

    t.inside()
    # the foyer
    t.flat_up(-7.9, 7.9, 2.0, 6.9, 0.05, p["iterr"], whole=True)
    t.flat_up(-2.0, 2.0, 6.9, 7.3, 0.05, p["jamb"], whole=True)
    t.wall("north", 6.9, -7.2, 7.2, 0.05, 8.69, p["ifront"], [DOOR], Y0=0.05)
    for way, x in (("east", -7.2), ("west", 7.2)):
        t.face(way, 4.4, 6.9, 0.05, 8.69, x, p["ifside"], whole=True)
    for way, x in (("east", -7.9), ("west", 7.9)):
        t.face(way, 2.38, 4.4, 0.05, 8.69, x, p["ifside"], whole=True)
    for a, b in ((-7.9, -7.2), (7.2, 7.9)):
        t.face("north", a, b, 0.05, 8.69, 4.4, p["ifside"], whole=True)
    t.flat_up(-7.9, 7.9, 2.38, 6.9, 8.69, p["ceil"], down=True, whole=True)
    for a, b in ((-7.9, -4.5), (4.5, 7.9)):
        t.face("south", a, b, 0.05, 8.4, 2.38, p["ipier"], whole=True)
    for a, b in ((-8.8, -4.5), (4.5, 8.8)):
        t.face("north", a, b, 0.05, 8.4, 2.02, p["ipier"], whole=True)
    for way, x in (("east", -4.5), ("west", 4.5)):
        t.face(way, 2.02, 2.38, 0.05, 8.4, x, p["jamb"], whole=True)
    # the drill hall under its boards, trusses and lamps
    t.flat_up(-8.8, 8.8, -8.2, 2.02, 0.05, p["iwood"], whole=True)
    t.flat_up(-2.1, 2.1, -8.6, -8.2, 0.05, p["jamb"], whole=True)
    for way, x in (("east", -8.8), ("west", 8.8)):
        t.face(way, -8.2, 2.02, 0.05, 7.25, x, p["ihall"], whole=True)
    t.wall("south", -8.2, -8.8, 8.8, 0.05, 7.2, p["irear"], [BAY], Y0=0.05)
    for q in leaves:
        under(t, p["iroof"], *q, -8.2, 2.2)
    for tz in (-6.2, -3.2, -0.2):
        t.box((0.0, 7.12, tz), (17.6, 0.22, 0.16), p["steel"], sides="SND")
        for x in (-4.2, 4.2):
            t.box((x, 6.2, tz), (0.05, 1.72, 0.05), p["iron"], sides="SNEW")
            t.box((x, 5.28, tz), (0.62, 0.20, 0.62), p["steel"], sides="SNEWU")
            t.flat_up(x - 0.25, x + 0.25, tz - 0.15, tz + 0.15, 5.17, p["lamp"], down=True, whole=True, light=1.2)
    # the show cases in the foyer
    for x in (-4.4, 4.4):
        t.box((x, 0.56, 4.85), (1.9, 1.06, 0.76), p["oak"], sides="SNEWU")
        t.box((x, 1.36, 4.85), (1.84, 0.54, 0.70), p["vitrine"], sides="SNEWU")


ot.build(__file__, "oxgate_armory", {"": {"seed": 1912}}, paint, model,
         "The town armory, painted: two crenellated brick towers, the stone sally port under a blank tablet, the drill hall "
         "with its vaulted slate roof and roof light, flagpole and notice kiosk; foyer and drill hall walked in.")
