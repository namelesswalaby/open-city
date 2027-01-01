"""The university's student union, painted: red brick, tall sashes, a hipped slate roof, the copper cupola and the lounge.

Run with:  python3 art/build.py oxgate_student_union_painted
Today's shape and solid (art/oxgate_student_union.py), on art/lib/oc_campus.py. The tablets and menu boards stay
blank. The counter man has hung up his apron; somebody has left a backpack and a half-finished poster on a table.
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

W, E, N, S, T, FL, EAVE, RIDGE, CEIL = -36.0, 36.0, -39.0, 39.0, 0.44, 0.36, 10.6, 14.8, 5.23
P = 4.56                                                                        # where a porch's cheeks stand
NSX = (-31.0, -25.0, -19.0, -13.0, -8.5)
EWZ = (-33.0, -27.0, -21.0, -15.0, -9.0)
SIDES = (("south", S, 3.2, 2.8, E), ("north", N, 3.2, 2.8, E), ("east", E, 2.8, 2.65, S), ("west", W, 2.8, 2.65, S))


def paint(s, st):
    p = {}
    dice = np.random.default_rng(st["seed"] + 1)

    def wing(name, wide, at):
        r = ot.block(s, name, wide, EAVE, 30)
        cv.bricks(r, oc.BRICK, oc.MORTAR, course=0.16, length=0.5)
        r.fill(oc.LDARK, r.box(0, 0, wide, 0.8))
        cv.band(r, 0.75, 0.97, oc.LIME)
        for u in at:
            for f, y in enumerate((1.35, 6.2)):
                cv.sash(r, u - 1.15, y, u + 1.15, y + 2.9, oc.FRAME, oc.LIME, "flat", 2,
                        float(dice.choice((0, 0, 0, 0.3, 0.55))), lamp=0.6 if dice.random() < 0.12 else 0.0, seed=u + f * 7)
            r.fill(oc.LIME, r.poly([(u - 0.2, 4.55), (u + 0.2, 4.55), (u + 0.14, 4.25), (u - 0.14, 4.25)]))
        cv.band(r, 5.2, 5.44, oc.LIME)
        r.shade(r.box(0, EAVE - 0.6, wide, EAVE), "#2a1810", 0.35)
        for k in range(int(wide / 0.55)):
            r.fill(oc.LIME, r.box(0.55 * k, EAVE - 0.3, 0.55 * k + 0.24, EAVE - 0.04))
        cv.weather(r, int(wide / 4), 0.4)
        return r
    ns, ew = E - P, S - P
    p["south a"] = r = wing("south wing", ns, [x - W for x in NSX])
    oc.quoin_column(r, 0.45, 1.0, 9.9)
    p["south b"] = r = wing("south wing east", ns, [ns - (x - W) for x in NSX])
    oc.quoin_column(r, ns - 0.45, 1.0, 9.9)
    p["west a"] = r = wing("side wing", ew, [z - N for z in EWZ])
    oc.quoin_column(r, 0.45, 1.0, 9.9)
    p["west b"] = r = wing("side wing south", ew, [ew - (z - N) for z in EWZ])
    oc.quoin_column(r, ew - 0.45, 1.0, 9.9)
    p["mid"] = r = ot.block(s, "over the porch", 2 * P, EAVE - 4.6, 40)            # v = y - 4.6
    cv.ashlar(r, oc.LIME, oc.JOINT, 1.2, 0.45)
    for u in (-3.0, 0.0, 3.0):
        cv.sash(r, P + u - 0.95, 1.85, P + u + 0.95, 4.75, oc.FRAME, "#e2dac6", "round", 1, seed=u,
                lamp=0.5 if u == 0 else 0.0)
    cv.band(r, 0.6, 0.84, "#e2dac6")
    r.shade(r.box(0, 5.4, 2 * P, 6.0), "#3a3020", 0.35)
    for k in range(16):
        r.fill("#e2dac6", r.box(0.57 * k + 0.1, 5.7, 0.57 * k + 0.36, 5.96))
    cv.weather(r, 3, 0.2)
    p["tablet"] = r = ot.block(s, "blank tablet", 11.0, 0.95, 48)
    r.fill(oc.LIME)
    r.fill("#e8e2cc", r.box(0.6, 0.14, 10.4, 0.81))
    r.raised(0.6, 0.14, 10.4, 0.81, 0.07, sunk=True)
    for u in (0.3, 10.7):
        r.fill(oc.LDARK, r.oval(u, 0.47, 0.17, 0.17))
    r.mottle(1.2, 0.4, 0.08)
    p["porch ns"] = r = oc.porch_stone(s, "front portal", 10.0, FL, 4.6, 3.2, 2.8)
    p["porch ew"] = r = oc.porch_stone(s, "side portal", 10.0, FL, 4.6, 2.8, 2.65)
    for u, c in ((1.0, "#e8d870"), (1.7, "#e8a0a0"), (2.35, "#a8c8d8")):         # dance and club notices
        r.fill(c, r.box(u, 1.2, u + 0.55, 1.95))
        for k in range(4):
            r.shade(r.box(u + 0.08, 1.3 + 0.13 * k, u + 0.47, 1.34 + 0.13 * k), "#303040", 0.55)
    p["cheek"] = oc.cheek_stone(s, 1.8, 4.24)
    p["column"] = oc.column_skin(s, 4.6 - FL, 0.48)
    p["lime"] = oc.coping(s)
    p["under"] = oc.small(s, "shaded stone", "#a69e8a")
    p["plinth"] = oc.stone_plinth(s, FL)
    p["tread"], p["riser"] = oc.stair(s)
    p["slate"] = oc.slate_roof(s, w=78.0, h=13.0, px=13)
    p["roof"] = oc.flat_roof(s)
    p["lantern"] = r = ot.block(s, "cupola", 6.4, 2.2, 56)
    r.fill("#e2dac6")
    r.mottle(0.6, 0.5, 0.1)
    for k in range(3):
        u = 1.2 + 2.0 * k
        r.fill("#c8bfa6", r.box(u - 0.72, 0.2, u + 0.72, 1.5) + r.oval(u, 1.5, 0.72, 0.55))
        r.fill("#2a3038", r.box(u - 0.55, 0.35, u + 0.55, 1.5) + r.oval(u, 1.5, 0.55, 0.4))
        r.fill("#e8c870", r.box(u - 0.42, 0.45, u + 0.42, 1.45), 0.85)
        r.fill("#c8bfa6", r.box(u - 0.04, 0.35, u + 0.04, 1.9) + r.box(u - 0.55, 1.0, u + 0.55, 1.08))
        op.glows(r, u - 0.42, 0.45, u + 0.42, 1.45)
    cv.weather(r, 2, 0.25)
    p["copper"] = r = ot.strip(s, "copper", 6.0, 0.95, 40)
    r.fill(oc.COPPER)
    r.mottle(0.8, 0.5, 0.18, warm=False)
    for k in range(10):
        r.shade(r.box(0.6 * k, 0, 0.6 * k + 0.05, 0.95), "#1c3a30", 0.55)
        r.drip(0.6 * k + 0.3, 0.95, float(dice.uniform(0.4, 0.9)), 0.16, "#2a5a48", 0.5)
    r.light(r.box(0, 0.87, 6, 0.95), "#d8f0d8", 0.3)
    p["door"] = r = ot.block(s, "door leaf", 1.3, 2.75, 52)
    cv.door(r, 0.04, 0.0, 1.26, 2.71, "#4e2e1a", pair=False)

    # ---- inside
    def room(name, wide, extra, px=30):
        r = oc.wall_strip(s, name, wide, CEIL - FL, px)
        cv.room(r, "#e4dccb", oc.OAK, 1.35, "#3a2414")
        extra(r)
        return r

    def windows(r):
        for u in (3.0, 9.0):
            r.fill(oc.LIME, r.box(u - 1.3, 1.55, u + 1.3, 4.3))
            ot.glazing(r, u - 1.15, 1.7, u + 1.15, 4.15, panes=3, frame=oc.FRAME, day=True)
            r.fill("#8a2c34", r.box(u - 1.7, 1.5, u - 1.2, 4.4) + r.box(u + 1.2, 1.5, u + 1.7, 4.4))

    def boards(r):
        for u in (1.0, 7.0):
            r.fill("#5a3a22", r.box(u, 1.8, u + 3.6, 3.8))
            r.fill("#b8945c", r.box(u + 0.1, 1.9, u + 3.5, 3.7))
            x = u + 0.25
            while x < u + 3.0:
                w, h = float(dice.uniform(0.35, 0.6)), float(dice.uniform(0.5, 1.0))
                y = float(dice.uniform(2.05, 3.55 - h))
                r.fill(("#f0eadc", "#e8d870", "#a8c8d8", "#e8a0a0", "#b8d8a8")[int(dice.integers(5))], r.box(x, y, x + w, y + h))
                for k in range(3):
                    r.shade(r.box(x + 0.07, y + 0.12 + 0.12 * k, x + w - 0.07, y + 0.15 + 0.12 * k), "#303040", 0.5)
                x += w + 0.1
        for u, c in ((5.4, "#8a2c34"), (11.3, "#2a4a68")):                        # college pennants, no letters
            r.fill(c, r.poly([(u - 0.6, 4.0), (u + 0.6, 4.0), (u, 2.6)]))
            r.fill(oc.BRASS, r.oval(u, 3.6, 0.17, 0.17) + r.box(u - 0.65, 4.0, u + 0.65, 4.08))
    p["wall a"] = room("lounge windows", 12.0, windows)
    p["wall b"] = room("notice boards", 12.0, boards)
    p["floor"] = r = ot.strip(s, "terrazzo", 12.0, 12.0, 14)
    r.fill("#c8bcaa")
    r.mottle(0.12, 0.12, 0.18)
    r.mottle(2.4, 2.4, 0.08)
    for k in range(4):
        r.shade(r.box(3.0 * k, 0, 3.0 * k + 0.06, 12) + r.box(0, 3.0 * k, 12, 3.0 * k + 0.06), "#4a4438", 0.45)
        r.fill("#8a5a48", r.box(3.0 * k + 1.2, 1.2, 3.0 * k + 1.8, 1.8) + r.box(3.0 * k + 1.2, 7.2, 3.0 * k + 1.8, 7.8), 0.7)
    p["ceiling"] = r = ot.strip(s, "plaster ceiling", 12.0, 12.0, 16)
    r.fill("#e8e2d2")
    r.mottle(1.4, 1.4, 0.07)
    for k in range(2):
        r.fill("#c8bfa6", r.box(6.0 * k, 0, 6.0 * k + 0.4, 12) + r.box(0, 6.0 * k, 12, 6.0 * k + 0.4))
        r.shade(r.box(6.0 * k + 0.4, 0, 6.0 * k + 0.6, 12) + r.box(0, 6.0 * k + 0.4, 12, 6.0 * k + 0.6), "#5a5040", 0.35)
    for x, y in ((3.2, 3.2), (9.2, 9.2)):
        r.fill(oc.BRONZE, r.oval(x, y, 1.0, 1.0))
        r.fill("#fff0bc", r.oval(x, y, 0.85, 0.85))
        op.glows(r, x - 0.6, y - 0.6, x + 0.6, y + 0.6)
    p["oak"] = oc.oak(s)
    p["rug"] = r = ot.block(s, "lounge rug", 6.4, 5.2, 30)
    r.fill("#6f3a32")
    r.mottle(0.12, 0.12, 0.2)
    r.fill("#c8a246", r.box(0.25, 0.25, 6.15, 4.95) * (1 - r.box(0.4, 0.4, 6.0, 4.8)))
    r.fill("#2a4a58", r.oval(3.2, 2.6, 2.1, 1.6), 0.7)
    r.fill("#c8b078", r.oval(3.2, 2.6, 1.1, 0.8), 0.6)
    p["leather"] = r = ot.block(s, "sofa", 2.6, 0.68, 60)
    r.fill("#5c3b29")
    r.mottle(0.4, 0.2, 0.18)
    for k in range(3):
        r.raised(0.12 + 0.82 * k, 0.12, 0.9 + 0.82 * k, 0.6, 0.06)
        r.fill("#c8a246", r.oval(0.5 + 0.82 * k, 0.38, 0.025, 0.025))
    p["cushion"] = r = ot.block(s, "sofa top", 2.6, 0.96, 50)
    r.fill("#6a452f")
    r.mottle(0.4, 0.2, 0.2)
    for k in range(3):
        r.raised(0.14 + 0.8 * k, 0.1, 0.9 + 0.8 * k, 0.72, 0.05)
    r.shade(r.box(0, 0.74, 2.6, 0.96), "#1c0c06", 0.4)
    p["table"] = r = ot.block(s, "coffee table", 1.7, 0.92, 70)
    r.fill("#8a5c36")
    r.mottle(0.8, 0.05, 0.2)
    r.fill("#f0eadc", r.box(0.25, 0.2, 0.75, 0.6))
    r.fill("#c85040", r.oval(1.2, 0.55, 0.14, 0.14))
    r.fill("#5a3020", r.oval(1.2, 0.55, 0.09, 0.09))
    p["top"] = r = ot.block(s, "study table top", 3.4, 1.15, 50)
    r.fill("#8a5c36")
    r.mottle(1.0, 0.05, 0.18)
    r.fill("#e8d870", r.box(0.5, 0.25, 1.4, 0.9))                                  # the poster
    r.fill("#c83a30", r.box(0.6, 0.62, 1.3, 0.76) + r.box(0.6, 0.42, 0.95, 0.5))
    r.fill("#3a5c42", r.box(2.3, 0.3, 2.8, 0.85))                                 # a backpack
    r.fill("#24402c", r.box(2.3, 0.6, 2.8, 0.66))
    p["brick"] = r = ot.block(s, "chimney breast", 4.4, CEIL - FL, 44)
    cv.bricks(r, "#8a4434", "#bca890", course=0.11, length=0.34)
    r.fill(oc.LIME, r.box(1.0, 0, 3.4, 1.4))
    r.fill("#140c08", r.box(1.25, 0, 3.15, 1.15))
    r.fill("#e87820", r.poly([(1.6, 0.15), (1.9, 0.75), (2.15, 0.4), (2.4, 0.95), (2.65, 0.45), (2.85, 0.15)]))
    r.fill("#f8d050", r.poly([(1.9, 0.15), (2.15, 0.35), (2.4, 0.6), (2.6, 0.15)]))
    op.glows(r, 1.6, 0.15, 2.85, 0.7)
    r.shade(op.ramp(r.Y, 1.4, 4.0) * r.box(1.2, 1.4, 3.2, 4.87), "#2a1810", 0.25)
    r.fill(oc.BRASS, r.oval(2.2, 3.0, 0.55, 0.55))
    r.fill("#f0eadc", r.oval(2.2, 3.0, 0.45, 0.45))
    r.fill("#1c1c22", r.line(2.2, 3.0, 2.05, 3.25, 0.05) + r.line(2.2, 3.0, 2.6, 3.0, 0.035))
    p["counter"] = r = ot.block(s, "lunch counter front", 10.4, 1.0, 60)
    r.fill(oc.OAK)
    r.mottle(0.1, 0.7, 0.16)
    for k in range(11):
        r.raised(0.08 + 0.94 * k, 0.16, 0.94 + 0.94 * k, 0.86, 0.04, sunk=True)
    r.fill("#c8c4bc", r.box(0, 0.08, 10.4, 0.16))
    p["counter top"] = r = oc.oak(s, "counter marble", "#d8d0c0")
    p["steel"] = r = ot.block(s, "grill and coffee line", 9.6, 0.92, 56)
    r.fill("#8a929a")
    r.mottle(0.08, 0.8, 0.12, warm=False)
    for k in range(8):
        r.raised(0.08 + 1.19 * k, 0.08, 1.19 + 1.19 * k, 0.66, 0.04, sunk=True)
        r.fill("#3a4046", r.box(0.45 + 1.19 * k, 0.55, 0.82 + 1.19 * k, 0.6))
        r.fill("#1c1c20", r.oval(0.4 + 1.19 * k, 0.8, 0.07, 0.07) + r.oval(0.85 + 1.19 * k, 0.8, 0.07, 0.07))
    p["menu"] = r = ot.block(s, "blank menu board", 7.2, 1.15, 50)
    r.fill("#5a3a22")
    for k in range(3):
        r.fill("#2a2d30", r.box(0.1 + 2.37 * k, 0.1, 2.36 + 2.37 * k, 1.05))
        r.shade(r.oval(1.3 + 2.37 * k, 0.55, 0.9, 0.3, 0.9), "#808488", 0.2)
    p["kitchen"] = r = ot.block(s, "counter back wall", 33.0, CEIL - FL, 30)      # u = z + 16.5 seen from the west
    cv.room(r, "#e8e4d8", "#c8ccc8", 1.6, "#6a6e72")
    for k in range(int(33 / 0.3)):
        r.shade(r.box(0.3 * k, 0, 0.3 * k + 0.02, 1.6), "#6a6e72", 0.4)
    r.fill("#24180e", r.box(14.4, 0, 18.6, 2.6))
    r.fill(oc.OAK, r.box(14.2, 2.6, 18.8, 2.76))
    cv.figure_coat(r, 13.2, 0.9, "#e8e8e0", "#e8e8e0")
    for x0 in (2.0, 25.0):
        r.fill("#aeb5bc", r.box(x0, 3.4, x0 + 6.0, 3.5))
        x = x0 + 0.2
        while x < x0 + 5.7:
            c = ("#e8e4d8", "#c83a30", "#c8a030", "#3a5c8a")[int(dice.integers(4))]
            r.fill(c, r.box(x, 3.5, x + 0.28, 3.95))
            x += 0.42
    p["stool"] = r = ot.block(s, "stool", 0.44, 0.72, 64)
    r.fill("#2a1c14")
    r.fill("#c8c4bc", r.box(0.18, 0.04, 0.26, 0.6) + r.box(0.08, 0.04, 0.36, 0.1) + r.box(0.1, 0.22, 0.34, 0.26))
    r.fill("#8a3028", r.box(0, 0.58, 0.44, 0.72))
    p["seat"] = r = ot.block(s, "stool seat", 0.44, 0.44, 48)
    r.fill("#8a3028")
    r.light(r.oval(0.18, 0.26, 0.12, 0.1), alpha=0.35)
    return p


def outside(t, p, far):
    for way, edge, door, high, half in SIDES:
        ns = way in ("south", "north")
        if far:
            t.face(way, -half, half, 0, FL, edge, p["plinth"])
        else:
            for a, b in ((-half, -5), (5, half)):
                t.face(way, a, b, 0, FL, edge, p["plinth"])
        # seen from outside, the first piece is on the left
        first, second = ((-half, -P), (P, half))
        if way in ("north", "east"):
            first, second = second, first
        stem = "south" if ns else "west"
        t.face(way, *first, 0, EAVE, edge, p[stem + " a"], whole=True)
        t.face(way, *second, 0, EAVE, edge, p[stem + " b"], whole=True)
        t.face(way, -P, P, 4.6, EAVE, edge, p["mid"], whole=True, ground=False)
        wall = p["porch ns"] if ns else p["porch ew"]
        if far:
            t.wall(way, edge, -5, 5, FL, 4.6, wall, Y0=FL)
            continue
        columns = (-4.4, -2.2, 2.2, 4.4) if ns else (-4.4, -2.0, 2.0, 4.4)
        oc.entry(t, p, way, edge, 5.0, 1.8, FL, 4.6, wall, door, high, columns)
        t.face(way, -5.5, 5.5, 5.08, 6.03, edge + oc.AHEAD[way] * 0.05, p["tablet"], whole=True, ground=False)
    if far:
        t.face("south", -5.5, 5.5, 5.08, 6.03, S + 0.06, p["tablet"], whole=True, ground=False)
    else:
        oc.ring(t, p["lime"], W, E, N, S, EAVE - 0.03, EAVE + 0.32, 0.2, under=p["under"])
    # the hipped roof and its flat top
    lo, x, z = EAVE + 0.32, 24.0, 27.0
    o = 0.2
    for pts, wide, top in (([(W - o, lo, S + o), (E + o, lo, S + o), (x, RIDGE, z), (-x, RIDGE, z)], 72.0, 48.0),
                           ([(E + o, lo, N - o), (W - o, lo, N - o), (-x, RIDGE, -z), (x, RIDGE, -z)], 72.0, 48.0),
                           ([(E + o, lo, S + o), (E + o, lo, N - o), (x, RIDGE, -z), (x, RIDGE, z)], 78.0, 54.0),
                           ([(W - o, lo, N - o), (W - o, lo, S + o), (-x, RIDGE, z), (-x, RIDGE, -z)], 78.0, 54.0)):
        a = (wide - top) / 2
        sh.shape(t, p["slate"], pts, [(0, 0), (wide, 0), (wide - a, 12.6), (a, 12.6)])
    t.flat_up(-x, x, -z, z, RIDGE, p["roof"])
    # the cupola
    t.box((0, RIDGE + 1.1, 0), (6.4, 2.2, 6.4), p["lantern"], sides="SNEW")
    if not far:
        oc.ring(t, p["lime"], -3.2, 3.2, -3.2, 3.2, RIDGE + 2.23, RIDGE + 2.57, 0.2, under=p["under"], top=False)
    t.flat_up(-3.4, 3.4, -3.4, 3.4, RIDGE + 2.57, p["lime"], whole=True)
    t.box((0, RIDGE + 3.05, 0), (5.2, 0.96, 5.2), p["copper"], sides="SNEWU")
    t.box((0, RIDGE + 3.65, 0), (3.0, 0.45, 3.0), p["copper"], sides="SNEWU")


def inside(t, p):
    a, b, c, d = W + T, E - T, N + T, S - T
    side = 1.8 + T
    for u, v, z0, z1 in oc.room_floor(-19.0, 19.0, c, d, [(-5, 5, S - side, 99), (-5, 5, -99, N + side)]):
        t.flat_up(u, v, z0, z1, FL + 0.02, p["floor"])
    for u, v, z0, z1 in oc.room_floor(a, -19.0, -21.0, 21.0, [(-99, W + side, -5, 5)]):
        t.flat_up(u, v, z0, z1, FL + 0.02, p["floor"])
    for u, v, z0, z1 in oc.room_floor(19.0, b, -21.0, 21.0, [(E - side, 99, -5, 5)]):
        t.flat_up(u, v, z0, z1, FL + 0.02, p["floor"])
    for x0, x1, z0, z1 in ((-19.0, 19.0, c, d), (a, -19.0, -21.0, 21.0), (19.0, b, -21.0, 21.0)):
        t.flat_up(x0, x1, z0, z1, CEIL, p["ceiling"], down=True)

    def walls(way, at, lo, hi, r, holes=()):
        t.wall(way, at, lo, hi, FL, CEIL, r, holes, Y0=FL)
    for way, edge, door, high, half in SIDES:
        inner = {"south": "north", "north": "south", "east": "west", "west": "east"}[way]
        ns = way in ("south", "north")
        reach = 19.0 if ns else 21.0
        for lo, hi in ((-reach, -5.0), (5.0, reach)):
            walls(inner, edge - oc.AHEAD[way] * T, lo, hi, p["wall a"])
        walls(inner, edge - oc.AHEAD[way] * side, -5.0, 5.0, p["wall b"], [(0.0, door, FL, FL + high)])
        lo, hi = oc.span(way, T, side, edge)
        for face, u in zip(oc.INWARD[way], (5.0, -5.0)):
            walls(face, u, lo, hi, p["wall b"])
    for x, way in ((-19.0, "east"), (19.0, "west")):                              # the closed corner rooms
        walls(way, x, c, -21.0, p["wall b"])
        walls(way, x, 21.0, d, p["wall b"])
    for x0, x1 in ((a, -19.0), (19.0, b)):
        walls("south", -21.0, x0, x1, p["wall b"])
        walls("north", 21.0, x0, x1, p["wall a"])
    for x in (-11.0, 11.0):
        for z in (-13.0, 13.0):
            t.box((x, (FL + CEIL) / 2, z), (0.72, CEIL - FL, 0.72), p["column"], sides="SNEW")
    # two lounge seating groups
    for z in (7.2, -7.2):
        x = -11.5
        t.flat_up(x - 3.2, x + 3.2, z - 2.6, z + 2.6, FL + 0.035, p["rug"], whole=True)
        for cx, cz, sx, sz in ((x, z - 1.65, 2.6, 0.96), (x, z + 1.65, 2.6, 0.96), (x - 2.2, z, 0.96, 1.15), (x + 2.2, z, 0.96, 1.15)):
            t.box((cx, FL + 0.38, cz), (sx, 0.68, sz), p["leather"], sides="SNEWU", per={"U": p["cushion"]})
        t.box((x, FL + 0.28, z), (1.7, 0.46, 0.92), p["oak"], sides="SNEWU", per={"U": p["table"]})
    # study tables with their benches
    for x, z in ((-22.5, 11.0), (-22.5, -11.0), (14.5, 8.8), (14.5, -8.8)):
        t.box((x, FL + 0.76, z), (3.4, 0.08, 1.15), p["oak"], sides="SNEWU", per={"U": p["top"]})
        for sx in (-1.2, 1.2):
            for way in ("east", "west"):
                t.face(way, z - 0.42, z + 0.42, FL, FL + 0.72, x + sx, p["oak"], ground=False)
        for sz in (-0.84, 0.84):
            t.box((x, FL + 0.44, z + sz), (2.8, 0.08, 0.38), p["oak"], sides="SNU")
            for sx in (-1.3, 1.3):
                t.face("east" if sx < 0 else "west", z + sz - 0.16, z + sz + 0.16, FL, FL + 0.4, x + sx, p["oak"], ground=False)
    # The back of the fireplace faces the west study tables.
    t.box((-18.4, (FL + CEIL) / 2, -15.5), (1.1, CEIL - FL, 4.4), p["brick"], sides="SNEW")
    t.box((-17.75, FL + 1.55, -15.5), (0.36, 0.2, 4.65), p["oak"], sides="SNEUD")
    # the lunch counter, its stools and the back wall
    gap = [(0.0, 4.2, FL, FL + 2.6)]
    walls("west", 27.08, -16.5, 16.5, p["kitchen"], gap)
    walls("east", 27.32, -16.5, 16.5, p["wall b"], gap)
    cv.reveals(t, p["under"], "z", 27.08, 27.32, 0.0, 4.2, FL, 2.6, floor=False)
    for z, way in ((16.5, "south"), (-16.5, "north")):
        t.face(way, 27.08, 27.32, FL, CEIL, z, p["wall b"])
    for sz in (-1, 1):
        cz = sz * 8.6
        t.box((22.6, FL + 0.5, cz), (1.05, 1.0, 10.4), p["counter"], sides="SNEW")
        t.box((22.6, FL + 1.03, cz), (1.22, 0.06, 10.56), p["counter top"], sides="SNEWU")
        t.box((26.5, FL + 0.46, cz), (1.1, 0.92, 9.6), p["steel"], sides="SNWU", per={"U": p["counter top"]})
        t.face("west", cz - 3.6, cz + 3.6, FL + 1.88, FL + 3.03, 27.0, p["menu"], whole=True, ground=False)
        for k in range(-2, 3):
            t.box((21.55, FL + 0.36, cz + k * 1.9), (0.44, 0.72, 0.44), p["stool"], sides="SNEWU", per={"U": p["seat"]})


def model(t, p, st, far):
    outside(t, p, far)
    if far:
        return
    t.inside()
    inside(t, p)


ot.build(__file__, "oxgate_student_union", {"": {"seed": 53}}, paint, model,
         "Oxgate University's student union, painted: red brick and limestone, four columned porches with blank tablets, "
         "a hipped slate roof and lit copper cupola, and the walkable commons with lounge groups, study tables, the "
         "fireplace and the lunch counter.")
