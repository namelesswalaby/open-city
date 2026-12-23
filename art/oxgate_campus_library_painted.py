"""The university's main library, painted: limestone, tall stack windows, the colonnade and the reading room.

Run with:  python3 art/build.py oxgate_campus_library_painted
Today's shape and solid (art/oxgate_campus_library.py), on art/lib/oc_campus.py. The tablets stay blank. The
librarian has left a coat on the hook behind the desk and a cart of returns half shelved.
"""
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

W, E, N, S, T = -36.0, 36.0, -39.0, 39.0, 0.46
FL, TOP, CEIL = 0.54, 16.4, 6.02
STONE = "#d2c9b2"


def stone(r):
    cv.ashlar(r, STONE, oc.JOINT, 1.5, 0.55, tints=("#c8bea6", "#dad2bc"))


def paint(s, st):
    p = {}
    dice = np.random.default_rng(st["seed"] + 1)
    # four bays of 6 m, a window in the middle of each
    p["bay"] = r = oc.wall_strip(s, "stack window bays", 24.0, TOP, 30)
    stone(r)
    r.fill(oc.LDARK, r.box(0, 0, 24, 1.3))
    for y in (0.42, 0.86):
        r.shade(r.box(0, y, 24, y + 0.06), "#2a2620", 0.55)
    for k in range(4):
        u = 3.0 + 6.0 * k
        for x in (u - 2.95, u + 2.95):
            r.shade(r.box(x - 0.06, 1.3, x + 0.06, 15.0), "#5a5040", 0.22)
        r.fill(oc.LIME, r.box(u - 1.45, 1.6, u + 1.45, 14.85))
        r.shade(r.box(u - 1.62, 1.6, u - 1.45, 14.9), "#4a4030", 0.4)
        r.fill(oc.BRONZE, r.box(u - 1.2, 1.9, u + 1.2, 14.5))
        for y0, y1 in ((2.0, 5.75), (6.75, 10.15), (11.15, 14.4)):
            for j in range(2):
                op.pane(r, u - 1.12 + 1.15 * j, y0, u - 0.03 + 1.15 * j, y1, blind=float(dice.choice((0, 0, 0.18, 0.4, 0.62))),
                        seed_x=u + j + y0, warm=0.55 if dice.random() < 0.12 else 0.0)
            for q in (0.34, 0.67):
                r.fill(oc.BRONZE, r.box(u - 1.2, y0 + (y1 - y0) * q, u + 1.2, y0 + (y1 - y0) * q + 0.07))
        for y in (5.8, 10.2):                                                     # bronze spandrels
            r.raised(u - 1.0, y + 0.14, u + 1.0, y + 0.78, 0.07, lit="#a89060", dark="#1c160c")
            r.fill("#6a5838", r.oval(u, y + 0.46, 0.22, 0.22))
        r.fill(oc.LIME, r.box(u - 1.6, 1.45, u + 1.6, 1.82))
        r.shade(r.box(u - 1.55, 1.18, u + 1.55, 1.45), "#3a3020", 0.45)
        r.fill(oc.LIME, r.box(u - 1.6, 14.5, u + 1.6, 14.86))
        r.drip(u - 1.4, 1.45, 1.3, 0.3, "#5a5448", 0.3)
        r.drip(u + 1.35, 1.45, 0.9, 0.22, "#5a5448", 0.3)
    cv.band(r, 15.2, 15.5, oc.LIME)
    for k in range(48):                                                           # dentils under the cornice
        r.shade(r.box(0.5 * k, 16.0, 0.5 * k + 0.22, 16.4), "#4a4030", 0.35)
    cv.weather(r, 9, 0.4)

    p["ent"] = r = ot.block(s, "entablature", 20.0, TOP - 13.6, 36)
    stone(r)
    cv.band(r, 0.0, 0.3, oc.LIME)
    r.fill(oc.LIME, r.box(0.7, 0.6, 19.3, 2.0))
    r.fill("#e8e1cd", r.box(1.0, 0.72, 19.0, 1.88))
    r.raised(1.0, 0.72, 19.0, 1.88, 0.09, sunk=True)
    for u in (0.35, 19.65):
        r.fill(oc.LDARK, r.oval(u, 1.3, 0.24, 0.24))
    r.mottle(1.6, 0.5, 0.09)
    for k in range(40):
        r.shade(r.box(0.5 * k, 2.4, 0.5 * k + 0.22, 2.8), "#4a4030", 0.35)

    p["porch"] = r = ot.block(s, "colonnade wall", 20.0, 13.8 - FL, 36)             # u = x + 10, v = y - FL
    stone(r)
    r.shade(op.ramp(r.Y, 7.0, 13.2), "#3a3428", 0.3)
    r.fill(oc.LIME, r.box(7.8, 0, 12.2, 4.8))
    r.shade(r.box(8.1, 0, 11.9, 4.5), "#2a2014", 0.5)
    r.fill("#1c140c", r.box(8.2, 0, 11.8, 3.0))
    r.fill(oc.BRONZE, r.box(8.2, 3.1, 11.8, 4.4))
    for k in range(3):
        op.pane(r, 8.3 + 1.18 * k, 3.2, 9.36 + 1.18 * k, 4.3, seed_x=k, warm=0.7)
    for u in (3.2, 16.8):
        r.fill(oc.LIME, r.box(u - 1.45, 1.0, u + 1.45, 11.2))
        r.fill(oc.BRONZE, r.box(u - 1.2, 1.25, u + 1.2, 10.9))
        for j in range(2):
            for k in range(3):
                op.pane(r, u - 1.12 + 1.15 * j, 1.35 + 3.2 * k, u - 0.03 + 1.15 * j, 4.35 + 3.2 * k, seed_x=u + j + k, warm=0.4 if k == 0 else 0.0)
    for u in (6.9, 13.1):                                                          # lamps either side of the doors
        r.fill(oc.BRONZE, r.box(u - 0.2, 2.2, u + 0.2, 3.0))
        r.fill("#f4e0a0", r.box(u - 0.13, 2.3, u + 0.13, 2.85))
        op.glows(r, u - 0.13, 2.3, u + 0.13, 2.85)
    cv.weather(r, 4, 0.35)

    p["entry"] = r = ot.block(s, "side entrance", 10.4, 5.2 - FL, 40)              # north and west: u from the left as seen
    stone(r)
    r.shade(op.ramp(r.Y, 3.0, 4.66), "#3a3428", 0.4)
    r.fill(oc.LIME, r.box(3.45, 0, 6.95, 3.4))
    r.fill("#1c140c", r.box(3.8, 0, 6.6, 2.65))
    r.fill("#5a3a22", r.box(1.2, 1.1, 2.6, 2.5))
    r.fill("#c8bfa6", r.box(1.35, 1.25, 1.9, 2.3))
    r.fill("#a8c0c8", r.box(2.0, 1.4, 2.45, 2.1))
    r.fill("#24303a", r.box(7.9, 0.9, 9.2, 2.1))
    r.raised(7.9, 0.9, 9.2, 2.1, 0.1, lit="#a89060", dark="#1c160c")               # the book return
    r.fill("#0c0a08", r.box(8.2, 1.65, 8.9, 1.8))

    p["pier"] = r = ot.block(s, "corner pier", 1.5, TOP, 28)
    stone(r)
    oc.quoin_column(r, 0.75, 1.3, 15.2, (0.72, 0.52))
    r.fill(oc.LDARK, r.box(0, 0, 1.5, 1.3))
    cv.band(r, 15.2, 15.5, oc.LIME, b=1.5)
    cv.weather(r, 2, 0.4)
    p["recess"] = r = ot.block(s, "recess side", 2.4, 13.8, 26)
    stone(r)
    r.shade(op.ramp(r.Y, 6.0, 13.8), "#3a3428", 0.35)
    cv.weather(r, 1, 0.35)
    p["column"] = oc.column_skin(s, 13.42 - 0.18)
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
    p["roof"] = oc.flat_roof(s)
    p["monitor"] = r = oc.wall_strip(s, "roof clerestory", 12.0, 3.5, 40)          # v = y - 15.9
    stone(r)
    r.fill(oc.BRONZE, r.box(0, 0.78, 12, 2.54))
    for k in range(5):
        op.pane(r, 0.14 + 2.4 * k, 0.88, 2.26 + 2.4 * k, 2.44, seed_x=k, warm=0.35)
    cv.band(r, 2.56, 2.72, oc.LIME)
    cv.weather(r, 3, 0.25)
    p["copper"] = r = ot.strip(s, "copper", 6.0, 0.5, 40)
    r.fill(oc.COPPER)
    r.mottle(0.7, 0.2, 0.16, warm=False)
    for k in range(10):
        r.shade(r.box(0.6 * k, 0, 0.6 * k + 0.05, 0.5), "#1c3a30", 0.6)
    p["copper top"] = r = ot.block(s, "copper top", 12.0, 12.0, 10)
    r.fill(oc.COPPER)
    r.mottle(2.5, 2.5, 0.16, warm=False)
    for k in range(12):
        r.shade(r.box(1.0 * k, 0, 1.0 * k + 0.08, 12), "#1c3a30", 0.55)
    p["door"] = r = ot.block(s, "door leaf", 1.4, 2.9, 52)
    cv.door(r, 0.04, 0.0, 1.36, 2.86, oc.OAK, pair=False)

    # ---- the reading room
    def room(name, wide, seed, extra=None, px=34):
        r = oc.wall_strip(s, name, wide, CEIL - FL, px)
        cv.room(r, oc.PLASTER, oc.OAK, 1.4, "#3a2414")
        for k in range(int(wide // 6)):
            oc.bookshelf(r, 0.6 + 6 * k, 0.14, 4.6 + 6 * k, 2.9, seed + k)
        if extra:
            extra(r)
        return r

    def arches(r):
        for k in range(2):
            u = 2.6 + 6 * k
            r.fill(oc.OAK, r.oval(u, 3.55, 1.35, 1.35) * r.box(u - 1.4, 3.55, u + 1.4, 5.0) + r.box(u - 1.35, 3.2, u + 1.35, 3.55))
            ot.glazing(r, u - 1.15, 3.3, u + 1.15, 4.6, panes=3, frame=oc.FRAME, day=True)

    def portraits(r):
        for u, coat, hair in ((5.3, "#1c1c28", "#d8d4cc"), (11.3, "#4a2430", "#3a2418")):
            r.fill(oc.BRASS, r.box(u - 0.5, 2.0, u + 0.5, 3.3))
            r.fill("#3a2c24", r.box(u - 0.4, 2.1, u + 0.4, 3.2))
            r.fill(coat, r.oval(u, 2.1, 0.32, 0.55) * r.box(u - 0.4, 2.1, u + 0.4, 3.0))
            r.fill("#c89a78", r.oval(u, 2.78, 0.14, 0.18))
            r.fill(hair, r.oval(u, 2.92, 0.17, 0.09))
        r.fill("#f0eadc", r.oval(2.6, 4.0, 0.42, 0.42))
        r.fill(oc.BRONZE, r.oval(2.6, 4.0, 0.5, 0.5) * (1 - r.oval(2.6, 4.0, 0.42, 0.42)))
        r.fill("#1c1c22", r.line(2.6, 4.0, 2.4, 4.22, 0.05) + r.line(2.6, 4.0, 2.98, 3.98, 0.035))

    p["wall a"] = room("reading room windows", 12.0, 3, arches)
    p["wall b"] = room("reading room portraits", 12.0, 11, portraits)
    p["desk wall"] = r = ot.block(s, "stair hall", 9.6, CEIL - FL, 40)              # round the front doors, u = 4.8 - x
    cv.room(r, oc.PLASTER, oc.OAK, 1.4, "#3a2414")
    r.fill("#1c140c", r.box(3.0, 0, 6.6, 3.0))
    r.fill(oc.LIME, r.box(2.8, 3.0, 6.8, 3.14) + r.box(2.8, 0, 3.0, 3.14) + r.box(6.6, 0, 6.8, 3.14))
    ot.glazing(r, 3.0, 3.2, 6.6, 4.4, panes=3, frame=oc.FRAME, day=True)
    cv.figure_coat(r, 1.4, 0.9, "#6a5a3a", "#4a2a26")
    r.fill("#5a3a22", r.box(7.3, 1.6, 9.2, 3.1))
    r.fill("#b8945c", r.box(7.4, 1.7, 9.1, 3.0))
    for x, c in ((7.5, "#f0eadc"), (8.05, "#e8d870"), (8.55, "#a8c8d8")):
        r.fill(c, r.box(x, 1.95, x + 0.45, 2.6))
    p["floor"] = r = ot.strip(s, "terrazzo", 12.0, 12.0, 16)
    r.fill("#c6bcaa")
    r.mottle(0.12, 0.12, 0.18)
    r.mottle(2.4, 2.4, 0.08)
    for k in range(4):
        r.shade(r.box(3.0 * k, 0, 3.0 * k + 0.06, 12), "#4a4438", 0.45)
        r.shade(r.box(0, 3.0 * k, 12, 3.0 * k + 0.06), "#4a4438", 0.45)
    r.fill("#8a3a30", r.box(4.5, 0, 7.5, 12), 0.8)                                  # a runner down every aisle
    r.fill(oc.BRASS, r.box(4.62, 0, 4.72, 12) + r.box(7.28, 0, 7.38, 12), 0.8)
    r.shade(r.oval(6.0, 6.0, 1.0, 5.0, 0.9), "#3a3020", 0.25)
    p["ceiling"] = r = ot.strip(s, "coffered ceiling", 12.0, 12.0, 16)
    r.fill(oc.PLASTER)
    r.mottle(1.4, 1.4, 0.07)
    for k in range(3):
        r.fill(oc.OAK, r.box(4.0 * k, 0, 4.0 * k + 0.35, 12) + r.box(0, 4.0 * k, 12, 4.0 * k + 0.35))
        r.shade(r.box(4.0 * k + 0.35, 0, 4.0 * k + 0.55, 12) + r.box(0, 4.0 * k + 0.35, 12, 4.0 * k + 0.55), "#4a3018", 0.4)
    r.fill(oc.BRONZE, r.box(4.9, 4.9, 7.5, 7.5))
    r.fill("#fff0bc", r.box(5.05, 5.05, 7.35, 7.35))
    op.glows(r, 5.05, 5.05, 7.35, 7.35)
    p["oak"] = oc.oak(s)
    p["top"] = r = ot.block(s, "table top", 4.6, 1.35, 44)
    r.fill("#8a5c36")
    r.mottle(1.4, 0.05, 0.18)
    r.raised(0.1, 0.1, 4.5, 1.25, 0.05)
    for x, y, c in ((0.6, 0.3, "#f0eadc"), (1.9, 0.7, "#f0eadc"), (3.5, 0.25, "#7c2f2a")):
        r.shade(r.box(x + 0.06, y - 0.06, x + 0.62, y + 0.36), "#3a2010", 0.5)
        r.fill(c, r.box(x, y, x + 0.56, y + 0.4))
        r.shade(r.box(x + 0.27, y, x + 0.29, y + 0.4), "#4a4438", 0.5)
    p["chair"] = oc.chair_skin(s)
    p["seat"] = oc.small(s, "chair seat", "#6e4428", 0.14)
    p["lamp"] = r = ot.block(s, "banker's lamp", 0.3, 0.4, 100)
    r.fill("#8a5a34")
    r.fill(oc.BRASS, r.box(0.13, 0, 0.17, 0.26) + r.box(0.05, 0, 0.25, 0.05))
    r.fill("#2b7a50", r.box(0, 0.24, 0.3, 0.4))
    r.fill("#f8e8a8", r.box(0.03, 0.22, 0.27, 0.26))
    op.glows(r, 0.03, 0.2, 0.27, 0.3)
    p["shelves"] = r = ot.block(s, "bookstack", 5.6, 2.4, 56)
    oc.bookshelf(r, 0, 0, 5.6, 2.4, 40)
    p["desk"] = r = ot.block(s, "desk front", 8.4, 1.08, 56)
    r.fill(oc.OAK)
    r.mottle(0.1, 0.8, 0.14)
    for k in range(7):
        r.raised(0.1 + 1.18 * k, 0.16, 1.16 + 1.18 * k, 0.86, 0.05, sunk=True)
    r.fill(oc.LIME, r.box(0, 0.98, 8.4, 1.08))
    r.fill("#2a1808", r.box(0, 0, 8.4, 0.1))
    p["cards"] = r = ot.block(s, "card catalog", 5.4, 1.36, 56)
    r.fill("#5e3b22")
    for i in range(13):
        for j in range(4):
            x, y = 0.08 + 0.41 * i, 0.14 + 0.29 * j
            r.raised(x, y, x + 0.37, y + 0.25, 0.03)
            r.fill("#e8dcb8", r.box(x + 0.1, y + 0.13, x + 0.27, y + 0.19))
            r.fill(oc.BRASS, r.box(x + 0.15, y + 0.05, x + 0.22, y + 0.09))
    r.fill("#e8dcb8", r.box(2.2, 0.55, 2.55, 1.0))                                   # one drawer left out
    return p


def outside(t, p, far):
    # the plinth: all round, broken where the three flights are
    for way, at, gap in (("south", S, 10.0), ("north", N, 5.0), ("west", W, 5.0)):
        a, b = (W, E) if way != "west" else (N, S)
        for u, v in ((a, -gap), (gap, b)) if not far or way == "south" else ((a, b),):
            t.face(way, u, v, 0, FL, at, p["plinth"])
    t.face("east", N, S, 0, FL, E, p["plinth"])
    for a, b, A0 in ((W, -9.54, -33.5), (9.54, E, -33.5 + 6 * 7)):
        t.face("south", a, b, FL, TOP, S, p["bay"], A0, b, 0)
    t.face("south", -9.54, 9.54, 13.6, TOP, S, p["ent"], whole=True, ground=False)
    t.face("north", W, -4.54, FL, TOP, N, p["bay"], W, -5.0 + 0.7, 0)
    t.face("north", 4.54, E, FL, TOP, N, p["bay"], 5.0, E + 0.5, 0)
    t.face("north", -4.54, 4.54, 5.2, TOP, N, p["bay"], -5.0, 5.0, 0)
    for a, b in ((N, -4.54), (4.54, S)):
        t.face("west", a, b, FL, TOP, W, p["bay"], N, b - 0.0, 0)
    t.face("west", -4.54, 4.54, 5.2, TOP, W, p["bay"], -5.0, 5.0, 0)
    t.face("east", N, S, FL, TOP, E, p["bay"], N, S, 0)
    for x, z in () if far else ((W, S), (E, S), (W, N), (E, N)):
        sx, sz = (1 if x > 0 else -1), (1 if z > 0 else -1)
        lo, hi = sorted((x, x - sx * 1.5))
        t.face("south" if sz > 0 else "north", lo, hi, 0, TOP, z + sz * 0.03, p["pier"], whole=True)
        lo, hi = sorted((z, z - sz * 1.5))
        t.face("east" if sx > 0 else "west", lo, hi, 0, TOP, x + sx * 0.03, p["pier"], whole=True)

    # south colonnade
    zb = S - 2.4
    door = [(0.0, 3.6, FL, FL + 3.0)]
    t.wall("south", zb, -10.0, 10.0, FL, 13.6, p["porch"], [] if far else door, Y0=FL)
    for way, x in (("east", -9.54), ("west", 9.54)):
        t.face(way, zb, S, 0.0 if far else FL, 13.6, x, p["recess"], whole=True)
    if not far:
        t.flat_up(-10, 10, zb, S, 13.6, p["under"], down=True, whole=True)
    for x in (-8.8, -5.4, -2.4, 2.4, 5.4, 8.8):
        t.box((x, 6.89, S - 0.56), (0.86, 13.42, 0.86), p["column"], sides="SEW" if far else "SNEW")
    # north and west porches
    t.wall("north", N if far else N + 2.4, -5.0, 5.0, FL, 5.2, p["entry"], [] if far else [(0.0, 2.4, FL, FL + 2.5)], Y0=FL)
    t.wall("west", W if far else W + 2.4, -5.0, 5.0, FL, 5.2, p["entry"], [] if far else [(0.0, 2.8, FL, FL + 2.65)], Y0=FL)
    if not far:
        t.flat_up(-5, 5, N, N + 2.4, 5.2, p["under"], down=True, whole=True)
        t.flat_up(W, W + 2.4, -5, 5, 5.2, p["under"], down=True, whole=True)
    for way, x in () if far else (("east", -4.54), ("west", 4.54)):
        t.face(way, N, N + 2.4, FL, 5.2, x, p["recess"], whole=True)
    for way, z in () if far else (("south", -4.54), ("north", 4.54)):
        t.face(way, W, W + 2.4, FL, 5.2, z, p["recess"], whole=True)
    for c in () if far else (-4.3, -2.0, 2.0, 4.3):
        t.box((c, 2.87, N + 0.44), (0.54, 4.66, 0.54), p["column"], sides="SNEW")
        t.box((W + 0.44, 2.87, c), (0.54, 4.66, 0.54), p["column"], sides="SNEW")

    # the roof
    oc.ring(t, p["lime"], W, E, N, S, TOP, TOP + 0.36, 0.25, under=None if far else p["under"], top=False)
    if far:
        t.flat_up(W - 0.25, E + 0.25, N - 0.25, S + 0.25, TOP + 0.36, p["roof"])
    else:                                                                          # the deck, inside its parapet
        deck, lip = 16.07, TOP + 0.36
        t.flat_up(W + T, E - T, N + T, S - T, deck, p["roof"])
        for u0, u1, v0, v1 in ((W - 0.25, E + 0.25, N - 0.25, N + T), (W - 0.25, E + 0.25, S - T, S + 0.25),
                               (W - 0.25, W + T, N + T, S - T), (E - T, E + 0.25, N + T, S - T)):
            t.flat_up(u0, u1, v0, v1, lip, p["lime"], whole=True)
        for way, at, u, v in (("south", N + T, W + T, E - T), ("north", S - T, W + T, E - T), ("east", W + T, N + T, S - T), ("west", E - T, N + T, S - T)):
            t.face(way, u, v, deck, lip, at, p["lime"], ground=False)
    for way, at, a, b in (("south", 21.0, -17.0, 17.0), ("north", -21.0, -17.0, 17.0), ("east", 17.0, -21.0, 21.0), ("west", -17.0, -21.0, 21.0)):
        t.face(way, a, b, TOP + 0.36, 19.0, at, p["monitor"], a, b, 15.9, ground=False)
    for way, at, a, b in (("south", 21.4, -17.4, 17.4), ("north", -21.4, -17.4, 17.4), ("east", 17.4, -21.4, 21.4), ("west", -17.4, -21.4, 21.4)):
        t.face(way, a, b, 18.95, 19.41, at, p["copper"], ground=False)
    t.flat_up(-17.4, 17.4, -21.4, 21.4, 19.41, p["copper top"], whole=True)

    if far:
        sh.shape(t, p["tread"], [(-10, 0, S), (10, 0, S), (10, FL, zb), (-10, FL, zb)], [(0, 0), (6, 0), (6, 0.6), (0, 0.6)], 0.95)
        return
    # the three flights, cut into the plinth
    oc.flight(t, p["tread"], p["riser"], "south", 0.0, 20.0, S, [(0, 0.18), (0.7, 0.36), (1.5, FL), (2.4, FL)])
    oc.flight(t, p["tread"], p["riser"], "north", 0.0, 10.0, N, [(0, 0.18), (0.7, 0.36), (1.5, FL), (2.4, FL)])
    oc.flight(t, p["tread"], p["riser"], "west", 0.0, 10.0, W, [(0, 0.18), (0.7, 0.36), (1.5, FL), (2.4, FL)])
    for way, x in (("east", -9.54), ("west", 9.54)):
        t.face(way, zb, S, 0, FL, x, p["plinth"])
    for way, x in (("east", -4.54), ("west", 4.54)):
        t.face(way, N, N + 2.4, 0, FL, x, p["plinth"])
    for way, z in (("south", -4.54), ("north", 4.54)):
        t.face(way, W, W + 2.4, 0, FL, z, p["plinth"])
    cv.reveals(t, p["under"], "x", zb - T, zb, 0.0, 3.6, FL, 3.0)
    cv.reveals(t, p["under"], "x", N + 2.4, N + 2.4 + T, 0.0, 2.4, FL, 2.5)
    cv.reveals(t, p["under"], "z", W + 2.4, W + 2.4 + T, 0.0, 2.8, FL, 2.65)
    for d in (-1, 1):                                                              # the doors stand open inward
        t.box((d * 1.72, FL + 1.48, zb - T - 0.72), (0.08, 2.92, 1.4), p["door"], sides="EW")
        t.box((d * 1.14, FL + 1.22, N + 2.4 + T + 0.55), (0.08, 2.42, 1.06), p["door"], sides="EW")
        t.box((W + 2.4 + T + 0.62, FL + 1.3, d * 1.32), (1.18, 2.58, 0.08), p["door"], sides="SN")


def inside(t, p):
    a, b, c, d = W + T, E - T, N + T, S - T
    zb, zn, xw = S - 2.4 - T, N + 2.4 + T, W + 2.4 + T
    for u, v, z0, z1 in oc.room_floor(-22.0, 22.0, c, d, [(-10, 10, zb, 99), (-5, 5, -99, zn)]):
        t.flat_up(u, v, z0, z1, FL + 0.02, p["floor"])
    for u, v, z0, z1 in oc.room_floor(a, -22.0, -25.0, 25.0, [(-99, xw, -5.0, 5.0)]):
        t.flat_up(u, v, z0, z1, FL + 0.02, p["floor"])
    t.flat_up(22.0, b, -25.0, 25.0, FL + 0.02, p["floor"])
    for u, v, z0, z1 in ((-22.0, 22.0, c, d), (a, -22.0, -25.0, 25.0), (22.0, b, -25.0, 25.0)):
        t.flat_up(u, v, z0, z1, CEIL, p["ceiling"], down=True)

    def walls(way, at, lo, hi, r, holes=()):
        t.wall(way, at, lo, hi, FL, CEIL, r, holes, Y0=FL)
    # front and back, with their bays
    for x0, x1 in ((-22.0, -10.0), (10.0, 22.0)):
        walls("north", d, x0, x1, p["wall a"])
    walls("north", zb, -4.8, 4.8, p["desk wall"], [(0.0, 3.6, FL, FL + 3.0)])
    for x0, x1 in ((-10.2, -4.8), (4.8, 10.2)):
        walls("north", zb, x0, x1, p["wall b"])
    walls("east", -10.0, zb, d, p["wall b"])
    walls("west", 10.0, zb, d, p["wall b"])
    for x0, x1 in ((-22.0, -5.2), (5.2, 22.0)):
        walls("south", c, x0, x1, p["wall a"])
    walls("south", zn, -5.2, 5.2, p["wall b"], [(0.0, 2.4, FL, FL + 2.5)])
    walls("east", -5.0, c, zn, p["wall b"])
    walls("west", 5.0, c, zn, p["wall b"])
    # the sides, and the closed stack rooms in the corners
    for z0, z1 in ((-25.0, -5.2), (5.2, 25.0)):
        walls("east", a, z0, z1, p["wall a"])
    walls("east", xw, -5.2, 5.2, p["wall b"], [(0.0, 2.8, FL, FL + 2.65)])
    walls("south", -5.0, a, xw, p["wall b"])
    walls("north", 5.0, a, xw, p["wall b"])
    walls("west", b, -25.0, 25.0, p["wall a"])
    for z0, z1 in ((c, -25.0), (25.0, d)):
        walls("east", -22.0, z0, z1, p["wall b"])
        walls("west", 22.0, z0, z1, p["wall b"])
    for x0, x1 in ((a, -22.0), (22.0, b)):
        walls("south", -25.0, x0, x1, p["wall a"])
        walls("north", 25.0, x0, x1, p["wall a"])

    for x in (-13.0, 13.0):
        for z in (-15.0, 0.0, 15.0):
            t.box((x, (FL + CEIL) / 2, z), (0.76, CEIL - FL, 0.76), p["column"], sides="SNEW")
    for x, deep in ((10.5, 1.15), ):
        t.box((x, FL + 0.55, 21.5), (8.4, 1.1, deep), p["desk"], sides="SNEWU", per={"U": p["oak"]})
    t.box((14.2, FL + 0.55, 18.8), (1.05, 1.1, 4.4), p["desk"], sides="SNEWU", per={"U": p["oak"]})
    t.box((-11.5, FL + 0.68, 21.5), (5.4, 1.36, 0.9), p["cards"], sides="SNEWU", per={"U": p["oak"], "E": p["oak"], "W": p["oak"]})
    for x in (-7.2, 7.2):
        for z in (10.0, 4.0, -4.0, -10.0):
            t.box((x, FL + 0.76, z), (4.6, 0.08, 1.35), p["oak"], sides="SNEWU", per={"U": p["top"]})
            for ox in (-1.75, 1.75):
                for way in ("east", "west"):
                    t.face(way, z - 0.5, z + 0.5, FL, FL + 0.72, x + ox, p["oak"], whole=False, ground=False)
            for ox in (-1.2, 1.2):
                for way in ("south", "north"):
                    t.face(way, x + ox - 0.15, x + ox + 0.15, FL + 0.8, FL + 1.2, z, p["lamp"], whole=True, ground=False)
            for side in (-1, 1):
                for ox in (-1.45, 0.0, 1.45):
                    oc.chair(t, p["chair"], p["seat"], x + ox, z + side * 0.95, FL, side)
    for z in (14.0, 7.0, -7.0, -14.0):
        for x in (-21.3, 21.3):
            t.box((x, FL + 1.2, z), (0.58, 2.4, 5.6), p["shelves"], sides="SNEWU", per={"S": p["oak"], "N": p["oak"], "U": p["oak"]})
    for x in (-15.0, -8.0, 8.0, 15.0):
        t.box((x, FL + 1.2, -24.2), (5.6, 2.4, 0.58), p["shelves"], sides="SNEWU", per={"E": p["oak"], "W": p["oak"], "U": p["oak"]})


def model(t, p, st, far):
    outside(t, p, far)
    if far:
        return
    t.inside()
    inside(t, p)


ot.build(__file__, "oxgate_campus_library", {"": {"seed": 23}}, paint, model,
         "Oxgate University's main library, painted: limestone with tall bronze stack windows, the six-column colonnade "
         "with its blank tablet, two side porches, a lit roof clerestory under copper, and the walkable reading room with "
         "the desk, card catalog, long tables, lamps and bookstacks.")
