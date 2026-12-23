"""The university's dining hall, painted: red brick, tall refectory windows, a slate roof, the long tables and the line.

Run with:  python3 art/build.py oxgate_dining_hall_painted
Today's shape and solid (art/oxgate_dining_hall.py), on art/lib/oc_campus.py. The tablets and menu boards stay blank.
The cook has hung an apron by the kitchen passage and left trays stacked at the till.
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

W, E, N, S, T, FL, EAVE, RIDGE, CEIL = -36.0, 36.0, -17.0, 17.0, 0.42, 0.18, 10.4, 14.0, 5.23
PX, P = -8.0, 4.58                                                              # the porch's middle and its cheeks
NSX = ((-31, 2.4), (-25, 2.4), (-19, 2.4), (3, 2.4), (9, 2.4), (15, 2.4), (21, 1.8), (27, 1.8), (32, 1.8))


def paint(s, st):
    p = {}
    dice = np.random.default_rng(st["seed"] + 1)

    def brick(name, wide, windows):
        r = ot.block(s, name, wide, EAVE, 26)
        cv.bricks(r, oc.BRICK, oc.MORTAR, course=0.16, length=0.5)
        r.fill(oc.LDARK, r.box(0, 0, wide, 0.7))
        cv.band(r, 0.66, 0.86, oc.LIME)
        for u, w, floors in windows:
            for f in floors:
                y0, y1 = ((1.15, 4.25), (6.2, 8.95))[f]
                cv.sash(r, u - w / 2, y0, u + w / 2, y1, oc.FRAME, oc.LIME, "round" if f == 0 and w > 2 else "flat", 2,
                        float(dice.choice((0, 0, 0, 0.3, 0.55))), lamp=0.7 if f == 0 and dice.random() < 0.3 else 0.0, seed=u + f * 7)
        cv.band(r, 5.2, 5.44, oc.LIME)
        r.shade(r.box(0, EAVE - 0.6, wide, EAVE), "#2a1810", 0.35)
        for k in range(int(wide / 0.55)):
            r.fill(oc.LIME, r.box(0.55 * k, EAVE - 0.3, 0.55 * k + 0.24, EAVE - 0.04))
        cv.weather(r, int(wide / 4), 0.4)
        return r
    both = (0, 1)
    for way, sign, ends in (("south", 1, (W, E)), ("north", -1, (E, W))):
        for side, (a, b) in zip(("left", "right"), ((ends[0], PX - sign * P), (PX + sign * P, ends[1]))):
            wide = abs(b - a)
            p["%s %s" % (way, side)] = r = brick("%s wall %s" % (way, side), wide,
                                                  [(sign * (x - a), w, both) for x, w in NSX if 0 < sign * (x - a) < wide])
            oc.quoin_column(r, 0.45 if side == "left" else wide - 0.45, 0.9, 9.7)
    p["west north"] = r = brick("walk side north", 12.82, [(17 + z, 2.3, both) for z in (-12.0, -7.8)])
    oc.quoin_column(r, 0.45, 0.9, 9.7)
    p["west south"] = r = brick("walk side south", 12.82, [(z - 4.18, 2.3, both) for z in (7.8, 12.0)])
    oc.quoin_column(r, 12.82 - 0.45, 0.9, 9.7)
    p["east"] = r = brick("street side", 34.0, [(17 - z, 2.1, (1,)) for z in (-11.5, -4.5, 4.5, 11.5)])   # u = 17 - z
    for z, w, h in ((-4.5, 3.2, 2.9), (4.5, 1.4, 2.25)):
        u = 17 - z
        r.fill("#8a929a", r.box(u - w / 2 - 0.18, FL, u + w / 2 + 0.18, FL + h + 0.22))
        r.fill("#1c1a18", r.box(u - w / 2, FL, u + w / 2, FL + h))
    for u in (19.65, 23.35):                                                      # bumper posts, yellow and scraped
        r.fill("#c8a030", r.box(u - 0.14, FL, u + 0.14, 1.3))
        r.fill("#2a2418", r.box(u - 0.14, 0.5, u + 0.14, 0.66) + r.box(u - 0.14, 0.95, u + 0.14, 1.11))
    r.fill("#5a6068", r.box(5.0, 1.6, 8.2, 3.4))                                  # the kitchen's exhaust louver
    for k in range(9):
        r.fill("#2a2e34", r.box(5.1, 1.7 + 0.18 * k, 8.1, 1.78 + 0.18 * k))
    r.drip(6.6, 1.6, 1.4, 0.6, "#3a3020", 0.45)
    cv.band(r, 0.0, FL, oc.LDARK)
    for name, wide, at in (("mid", 2 * P, (-3.0, 0.0, 3.0)), ("mid w", 8.36, (-2.4, 2.4))):    # v = y - 4.5
        p[name] = r = ot.block(s, "over the %s porch" % ("front" if name == "mid" else "side"), wide, EAVE - 4.5, 38)
        cv.ashlar(r, oc.LIME, oc.JOINT, 1.2, 0.45)
        for u in at:
            cv.sash(r, wide / 2 + u - 0.9, 1.95, wide / 2 + u + 0.9, 4.45, oc.FRAME, "#e2dac6", "round", 1, seed=u, lamp=0.5 if u == 0 else 0.0)
        cv.band(r, 0.7, 0.94, "#e2dac6")
        r.shade(r.box(0, 5.3, wide, 5.9), "#3a3020", 0.35)
        cv.weather(r, 3, 0.2)
    p["tablet"] = r = ot.block(s, "blank tablet", 11.0, 0.9, 48)
    r.fill(oc.LIME)
    r.fill("#e8e2cc", r.box(0.6, 0.13, 10.4, 0.77))
    r.raised(0.6, 0.13, 10.4, 0.77, 0.07, sunk=True)
    for u in (0.3, 10.7):
        r.fill(oc.LDARK, r.oval(u, 0.45, 0.16, 0.16))
    r.mottle(1.2, 0.4, 0.08)
    p["porch ns"] = oc.porch_stone(s, "front portal", 10.0, FL, 4.5, 3.2, 2.7)
    p["porch w"] = oc.porch_stone(s, "walk portal", 9.2, FL, 4.5, 2.8, 2.6, transom=False)
    p["cheek"] = oc.cheek_stone(s, 1.4, 4.32)
    p["column"] = oc.column_skin(s, 4.5 - FL, 0.46)
    p["lime"] = oc.coping(s)
    p["under"] = oc.small(s, "shaded stone", "#a69e8a")
    p["plinth"] = oc.stone_plinth(s, FL)
    p["tread"], p["riser"] = oc.stair(s)
    p["slate"] = oc.slate_roof(s, w=72.0, h=10.6, px=14)
    p["roof"] = oc.flat_roof(s)
    p["door"] = r = ot.block(s, "door leaf", 1.3, 2.65, 52)
    cv.door(r, 0.04, 0.0, 1.26, 2.61, "#4e2e1a", pair=False)
    p["steel door"] = r = ot.block(s, "steel door", 3.2, 2.2, 36)
    r.fill("#444c54")
    for k in range(12):
        r.shade(r.box(0, 0.18 * k, 3.2, 0.18 * k + 0.04), "#101418", 0.6)
    r.drip(2.6, 2.2, 1.4, 0.25, "#6a4a28", 0.4)

    # ---- inside
    def room(name, wide, extra, px=30, dado=oc.OAK):
        r = oc.wall_strip(s, name, wide, CEIL - FL, px)
        cv.room(r, "#e6dcc6", dado, 1.35, "#3a2414")
        extra(r)
        return r

    def windows(r):
        for u in (3.0, 9.0):
            r.fill(oc.LIME, r.box(u - 1.35, 1.55, u + 1.35, 4.2) + r.oval(u, 4.2, 1.35, 0.6))
            ot.glazing(r, u - 1.2, 1.7, u + 1.2, 4.15, panes=3, frame=oc.FRAME, day=True)

    def pictures(r):
        for u, sky, land in ((3.0, "#a8c0d0", "#7a8a4a"), (9.0, "#d8b888", "#8a6a3a")):    # county landscapes
            r.fill(oc.BRASS, r.box(u - 1.6, 1.9, u + 1.6, 3.9))
            r.fill(sky, r.box(u - 1.45, 2.05, u + 1.45, 3.75))
            r.fill(land, r.box(u - 1.45, 2.05, u + 1.45, 2.7) + r.oval(u - 0.5, 2.7, 0.9, 0.35) * r.box(u - 1.45, 2.7, u + 1.45, 3.75))
            r.fill("#8a3428", r.box(u + 0.4, 2.55, u + 0.9, 2.95) + r.poly([(u + 0.35, 2.95), (u + 0.95, 2.95), (u + 0.65, 3.25)]))
        r.fill("#f0eadc", r.oval(6.0, 4.0, 0.42, 0.42))
        r.fill("#1c1c22", r.line(6.0, 4.0, 5.8, 4.22, 0.05) + r.line(6.0, 4.0, 6.36, 3.98, 0.035))
    p["wall a"] = room("dining windows", 12.0, windows)
    p["wall b"] = room("dining pictures", 12.0, pictures)

    def tiled(name, board):
        r = ot.block(s, name, 33.16, CEIL - FL, 30)                               # u = z + 16.58 from the west
        cv.room(r, "#e8e4d8", "#c8ccc8", 1.7, "#6a6e72")
        for k in range(110):
            r.shade(r.box(0.3 * k, 0, 0.3 * k + 0.02, 1.7), "#6a6e72", 0.4)
        for u in (5.08, 28.08):
            r.fill("#1c1a18", r.box(u - 1.1, 0, u + 1.1, 2.35))
            r.fill("#8a929a", r.box(u - 1.22, 2.35, u + 1.22, 2.5))
        if board:
            cv.figure_coat(r, 7.2, 0.9, "#e8e8e0", "#e8e8e0")
        else:
            r.fill("#aeb5bc", r.box(9.0, 2.6, 24.0, 2.72))
            x = 9.2
            while x < 23.6:
                w = float(dice.uniform(0.4, 0.9))
                r.fill(("#8a929a", "#aeb5bc", "#c88850")[int(dice.integers(3))], r.box(x, 2.72, x + w, 2.72 + float(dice.uniform(0.3, 0.8))))
                x += w + 0.2
        return r
    p["divider"] = tiled("serving wall", True)
    p["kitchen"] = tiled("kitchen wall", False)
    p["tile"] = r = ot.strip(s, "quarry tile", 4.8, 4.8, 44)
    r.fill("#a86848")
    for i in range(12):
        for j in range(12):
            r.fill(("#b87450", "#9a5c40", "#c08058", "#a86848")[int(dice.integers(4))], r.box(0.4 * i + 0.02, 0.4 * j + 0.02, 0.4 * i + 0.38, 0.4 * j + 0.38))
    r.mottle(1.2, 1.2, 0.1)
    p["kitchen floor"] = r = ot.strip(s, "kitchen tile", 4.8, 4.8, 30)
    r.fill("#8a8e92")
    r.mottle(0.1, 0.1, 0.14, warm=False)
    for k in range(8):
        r.shade(r.box(0.6 * k, 0, 0.6 * k + 0.04, 4.8) + r.box(0, 0.6 * k, 4.8, 0.6 * k + 0.04), "#3a3c40", 0.6)
    p["ceiling"] = r = ot.strip(s, "beamed ceiling", 8.0, 8.0, 20)
    r.fill("#e8e2d2")
    r.mottle(1.4, 1.4, 0.07)
    for k in range(2):
        r.fill(oc.OAK, r.box(4.0 * k, 0, 4.0 * k + 0.3, 8))
        r.shade(r.box(4.0 * k + 0.3, 0, 4.0 * k + 0.45, 8), "#4a3018", 0.45)
    r.fill(oc.BRONZE, r.box(1.5, 3.3, 2.8, 4.7))
    r.fill("#fff0bc", r.box(1.62, 3.42, 2.68, 4.58))
    op.glows(r, 1.62, 3.42, 2.68, 4.58)
    p["oak"] = oc.oak(s)
    p["top"] = r = ot.block(s, "refectory top", 4.2, 1.1, 50)
    r.fill("#8a5c36")
    r.mottle(1.0, 0.04, 0.2)
    for x, y in ((0.4, 0.2), (1.8, 0.6), (3.1, 0.18)):                            # trays left out
        r.fill("#9a5030", r.box(x, y, x + 0.62, y + 0.42))
        r.fill("#e8e4d8", r.oval(x + 0.2, y + 0.21, 0.13, 0.13))
        r.fill("#c8d8d8", r.oval(x + 0.47, y + 0.28, 0.06, 0.06))
    p["line"] = r = ot.block(s, "serving counter", 17.5, 0.92, 44)
    r.fill("#98a1aa")
    r.mottle(0.08, 0.7, 0.12, warm=False)
    for k in range(14):
        r.raised(0.1 + 1.24 * k, 0.1, 1.24 + 1.24 * k, 0.72, 0.04, sunk=True)
    r.fill("#c8ccd0", r.box(0, 0.8, 17.5, 0.9))
    p["pans"] = r = ot.block(s, "steam table", 17.5, 1.2, 40)
    r.fill("#b8bec4")
    r.mottle(1.0, 0.3, 0.1, warm=False)
    for k in range(16):
        x = 0.3 + 1.06 * k
        r.fill("#4a5056", r.box(x, 0.18, x + 0.9, 1.0))
        food = ("#c89030", "#8a4a28", "#5a7a30", "#e8d8a0", "#a83820")[int(dice.integers(5))]
        r.fill(food, r.box(x + 0.07, 0.25, x + 0.83, 0.93))
        r.mottle(0.08, 0.08, 0.04)
    p["till"] = r = ot.block(s, "cashier stand", 1.6, 1.0, 60)
    r.fill(oc.OAK)
    r.mottle(0.1, 0.6, 0.16)
    r.raised(0.12, 0.14, 1.48, 0.84, 0.05, sunk=True)
    p["till top"] = r = ot.block(s, "till and trays", 1.2, 1.6, 60)
    r.fill("#8a5c36")
    r.fill("#2a2e34", r.box(0.25, 0.9, 0.95, 1.45))
    r.fill("#c8d8b8", r.box(0.35, 1.25, 0.85, 1.38))
    for k in range(3):
        r.fill("#9a5030", r.box(0.2 + 0.04 * k, 0.12 + 0.06 * k, 0.9 + 0.04 * k, 0.6 + 0.06 * k))
        r.shade(r.box(0.2 + 0.04 * k, 0.12 + 0.06 * k, 0.9 + 0.04 * k, 0.15 + 0.06 * k), "#1c0c04", 0.6)
    p["menu"] = r = ot.block(s, "blank menu board", 7.2, 1.15, 50)
    r.fill("#5a3a22")
    for k in range(3):
        r.fill("#272a2e", r.box(0.1 + 2.37 * k, 0.1, 2.36 + 2.37 * k, 1.05))
        r.shade(r.oval(1.3 + 2.37 * k, 0.55, 0.9, 0.3, 0.9), "#808488", 0.2)
    p["island"] = r = ot.block(s, "prep island", 5.8, 0.92, 50)
    r.fill("#98a1aa")
    r.fill("#3a4046", r.box(0.2, 0.08, 5.6, 0.66))
    for k in range(7):
        r.fill("#aeb5bc", r.box(0.2 + 0.9 * k, 0.08, 0.26 + 0.9 * k, 0.66))
        r.fill("#c8ccd0", r.oval(0.65 + 0.9 * k, 0.35, 0.28, 0.14))
    r.fill("#c8ccd0", r.box(0, 0.36, 5.8, 0.42) + r.box(0, 0.82, 5.8, 0.92))
    p["island top"] = r = ot.block(s, "prep top", 5.8, 1.5, 40)
    r.fill("#b8bec4")
    r.mottle(1.0, 0.1, 0.14, warm=False)
    r.fill("#c8a878", r.box(0.6, 0.4, 1.8, 1.1))
    r.fill("#5a7a30", r.oval(1.2, 0.75, 0.3, 0.22))
    r.fill("#4a5056", r.oval(3.4, 0.8, 0.45, 0.45) + r.oval(4.6, 0.6, 0.35, 0.35))
    return p


def outside(t, p, far):
    for way, at, a, b in (("south", S, W, E), ("north", N, W, E), ("east", E, N, S), ("west", W, N, S)):
        t.face(way, a, b, 0, FL, at, p["plinth"])
    for way, edge, sign in (("south", S, 1), ("north", N, -1)):
        first, second = ((W, PX - P), (PX + P, E))
        if sign < 0:
            first, second = second, first
        for r, (a, b) in ((p[way + " left"], first), (p[way + " right"], second)):
            sh.shape(t, r, [(a if sign > 0 else b, FL, edge), (b if sign > 0 else a, FL, edge), (b if sign > 0 else a, EAVE, edge), (a if sign > 0 else b, EAVE, edge)],
                     [(0, FL), (b - a, FL), (b - a, EAVE), (0, EAVE)], 1.0 if sign > 0 else 0.97)
        t.face(way, PX - P, PX + P, 4.5, EAVE, edge, p["mid"], whole=True, ground=False)
        t.face(way, PX - 5.5, PX + 5.5, 5.0, 5.9, edge + sign * 0.05, p["tablet"], whole=True, ground=False)
        if far:
            t.wall(way, edge, PX - 5, PX + 5, FL, 4.5, p["porch ns"], Y0=FL)
        else:
            oc.entry(t, p, way, edge, 5.0, 1.4, FL, 4.5, p["porch ns"], 3.2, 2.7, (-4.4, -2.1, 2.1, 4.4), T, mid=PX, steps=False)
    t.face("west", N, -4.18, FL, EAVE, W, p["west north"], whole=True)
    t.face("west", 4.18, S, FL, EAVE, W, p["west south"], whole=True)
    t.face("west", -4.18, 4.18, 4.5, EAVE, W, p["mid w"], whole=True, ground=False)
    if far:
        t.wall("west", W, -4.6, 4.6, FL, 4.5, p["porch w"], Y0=FL)
        t.face("east", N, S, FL, EAVE, E, p["east"], whole=True)
    else:
        oc.entry(t, p, "west", W, 4.6, 1.4, FL, 4.5, p["porch w"], 2.8, 2.6, (-4.0, -1.9, 1.9, 4.0), T, steps=False)
        t.wall("east", E, N, S, FL, EAVE, p["east"], [(-4.5, 3.2, FL, FL + 2.9), (4.5, 1.4, FL, FL + 2.25)], Y0=0.0)
        oc.ring(t, p["lime"], W, E, N, S, EAVE - 0.03, EAVE + 0.31, 0.2, under=p["under"])
    lo, x, z, o = EAVE + 0.3, 26.5, 7.5, 0.2
    slope = 10.1
    for pts, wide, top in (([(W - o, lo, S + o), (E + o, lo, S + o), (x, RIDGE, z), (-x, RIDGE, z)], 72.0, 53.0),
                           ([(E + o, lo, N - o), (W - o, lo, N - o), (-x, RIDGE, -z), (x, RIDGE, -z)], 72.0, 53.0),
                           ([(E + o, lo, S + o), (E + o, lo, N - o), (x, RIDGE, -z), (x, RIDGE, z)], 34.0, 15.0),
                           ([(W - o, lo, N - o), (W - o, lo, S + o), (-x, RIDGE, z), (-x, RIDGE, -z)], 34.0, 15.0)):
        a = (wide - top) / 2
        sh.shape(t, p["slate"], pts, [(0, 0), (wide, 0), (wide - a, slope), (a, slope)])
    t.flat_up(-x, x, -z, z, RIDGE, p["roof"])


def inside(t, p):
    a, b, c, d = W + T, E - T, N + T, S - T
    side = 1.4 + T
    for u, v, z0, z1 in oc.room_floor(a, 21.37, c, d, [(PX - 5, PX + 5, S - side, 99), (PX - 5, PX + 5, -99, N + side), (-99, W + side, -4.6, 4.6)]):
        t.flat_up(u, v, z0, z1, FL + 0.02, p["tile"])
    t.flat_up(21.37, b, c, d, FL + 0.02, p["kitchen floor"])
    t.flat_up(a, b, c, d, CEIL, p["ceiling"], down=True)

    def walls(way, at, lo, hi, r, holes=()):
        t.wall(way, at, lo, hi, FL, CEIL, r, holes, Y0=FL)
    for way, edge, inner in (("south", S, "north"), ("north", N, "south")):
        for lo, hi, r in ((a, PX - 5, "wall a"), (PX + 5, 21.37, "wall a"), (21.63, b, "kitchen")):
            walls(inner, edge - oc.AHEAD[way] * T, lo, hi, p[r])
        walls(inner, edge - oc.AHEAD[way] * side, PX - 5, PX + 5, p["wall b"], [(PX, 3.2, FL, FL + 2.7)])
        lo, hi = oc.span(way, T, side, edge)
        for face, u in zip(oc.INWARD[way], (PX + 5, PX - 5)):
            walls(face, u, lo, hi, p["wall b"])
    for lo, hi in ((c, -4.6), (4.6, d)):
        walls("east", a, lo, hi, p["wall a"])
    walls("east", W + side, -4.6, 4.6, p["wall b"], [(0.0, 2.8, FL, FL + 2.6)])
    lo, hi = oc.span("west", T, side, W)
    walls("north", 4.6, lo, hi, p["wall b"])
    walls("south", -4.6, lo, hi, p["wall b"])
    walls("west", b, c, d, p["kitchen"], [(-4.5, 3.2, FL, FL + 2.9), (4.5, 1.4, FL, FL + 2.25)])
    for zc, w, high in ((-4.5, 3.2, 2.9), (4.5, 1.4, 2.25)):
        cv.reveals(t, p["under"], "z", E - T, E, zc, w, FL, high)
    t.box((E - T - 0.16, FL + 2.74, -4.5), (0.28, 0.34, 3.2), p["steel door"], sides="SNWD")     # rolled up
    t.box((E - T - 0.52, FL + 1.1, 3.86), (0.98, 2.18, 0.06), p["steel door"], sides="SN")
    doors = [(-11.5, 2.2, FL, FL + 2.35), (11.5, 2.2, FL, FL + 2.35)]
    walls("west", 21.37, c, d, p["divider"], doors)
    walls("east", 21.63, c, d, p["kitchen"], doors)
    for zc in (-11.5, 11.5):
        cv.reveals(t, p["under"], "z", 21.37, 21.63, zc, 2.2, FL, 2.35, floor=False)
    for x in (-26.5, -18.5, 1.5, 9.5):
        for z in (-10.5, -5.8, 5.8, 10.5):
            if x < -22.0 and abs(z) < 6.5:
                continue
            t.box((x, FL + 0.76, z), (4.2, 0.08, 1.1), p["oak"], sides="SNEWU", per={"U": p["top"]})
            for ox in (-1.55, 1.55):
                for way in ("east", "west"):
                    t.face(way, z - 0.42, z + 0.42, FL, FL + 0.72, x + ox, p["oak"], ground=False)
            for dz in (-0.82, 0.82):
                t.box((x, FL + 0.44, z + dz), (3.8, 0.08, 0.36), p["oak"], sides="SNU")
                for ox in (-1.4, 1.4):
                    t.face("east" if ox < 0 else "west", z + dz - 0.16, z + dz + 0.16, FL, FL + 0.42, x + ox, p["oak"], ground=False)
    t.box((17.8, FL + 0.46, 0), (1.2, 0.92, 17.5), p["line"], sides="SNEWU", per={"U": p["pans"], "S": p["island"], "N": p["island"]})
    t.box((17.08, FL + 0.84, 0), (0.34, 0.06, 17.5), p["line"], sides="SNWU")
    for z in (-8.2, -2.7, 2.7, 8.2):                                              # the sneeze guard: posts and a rail
        cv.strut(t, p["island top"], (17.42, FL + 0.92, z), (17.42, FL + 1.56, z), 0.05)
    cv.strut(t, p["island top"], (17.42, FL + 1.56, -8.2), (17.42, FL + 1.56, 8.2), 0.05)
    t.box((16.8, FL + 0.5, 10.6), (1.2, 1.0, 1.6), p["till"], sides="SNEWU", per={"U": p["till top"]})
    for z in (-4.8, 4.8):
        t.face("west", z - 3.6, z + 3.6, FL + 1.88, FL + 3.03, 21.27, p["menu"], whole=True, ground=False)
    for z in (-10.5, 10.5):
        t.box((27.5, FL + 0.46, z), (5.8, 0.92, 1.5), p["island"], sides="SNEWU", per={"U": p["island top"]})


def model(t, p, st, far):
    outside(t, p, far)
    if far:
        return
    t.inside()
    inside(t, p)


ot.build(__file__, "oxgate_dining_hall", {"": {"seed": 67}}, paint, model,
         "Oxgate University's dining hall, painted: red brick and limestone, three columned porches with blank tablets, "
         "the service bay on the street side, a hipped slate roof, and the walkable hall with its long tables, serving "
         "line, till and kitchen.")
