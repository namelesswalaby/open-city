"""The repeatable lecture hall, painted: three floors of Old Main's red brick under slate, a stone centre over each door.

Run with:  python3 art/build.py kit_lecture_hall_painted
Today's shape and solid (art/kit_lecture_hall.py), on art/lib/oc_campus.py. The tablets stay blank. Somebody left a
lecture half chalked up, coffee on the podium and a bag on the seats; the corridor's board is a term deep in flyers.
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

W, E, N, S, T, FL, TOP, CEIL, RIDGE = -36.0, 36.0, -16.0, 16.0, 0.42, 0.36, 14.6, 5.23, 17.8
DEEP = 1.6
# side: (its edge, half the porch, the door's width and height, the columns, how far the wall runs)
SIDES = {"south": (S, 5.0, 3.0, 2.7, (-4.4, -2.1, 2.1, 4.4), 36.0), "north": (N, 5.0, 3.0, 2.7, (-4.4, -2.1, 2.1, 4.4), 36.0),
         "east": (E, 4.4, 2.4, 2.55, (-3.8, -1.8, 1.8, 3.8), 16.0), "west": (W, 4.4, 2.4, 2.55, (-3.8, -1.8, 1.8, 3.8), 16.0)}
FLOORS = ((1.35, 4.2), (6.2, 8.85), (10.4, 13.05))


def courses(r):
    for y in (5.32, 9.55):
        cv.band(r, y - 0.13, y + 0.13, oc.LIME)
    r.fill(oc.LDARK, r.box(-1, 0, r.mw + 1, FL + 0.2))
    cv.band(r, FL + 0.14, FL + 0.34, oc.LIME)
    r.shade(r.box(-1, TOP - 0.5, r.mw + 1, TOP), "#2a1810", 0.4)


def paint(s, st):
    p = {}
    dice = np.random.default_rng(st["seed"] + 1)

    def brickwall(name, wide, centres, seed, px):
        r = ot.block(s, name, wide, TOP, px)
        cv.bricks(r, oc.BRICK, oc.MORTAR, course=0.2, length=0.6)
        r.mottle(3.0, 2.0, 0.1)
        courses(r)
        for f, (y0, y1) in enumerate(FLOORS):
            for k, u in enumerate(centres):
                cv.sash(r, u - 1.05, y0, u + 1.05, y1, frame=oc.FRAME, stone=oc.LIME, bars=1, blind=float(dice.choice((0, 0, 0.3, 0.55))),
                        lamp=0.6 if dice.random() < 0.18 else 0.0, seed=seed + 7 * f + k)
                if dice.random() < 0.1:                             # a window unit somebody hung out
                    r.fill("#9aa0a2", r.box(u - 0.45, y0, u + 0.45, y0 + 0.55))
                    r.shade(r.box(u - 0.45, y0 - 0.15, u + 0.45, y0), "#2a1810", 0.5)
                    r.drip(u + 0.2, y0, 1.1, 0.2, "#4a3020", 0.5)
        cv.weather(r, 9, 0.4, seed)
        return r
    # the walls either side of each porch, u from the left as seen
    for n, name in enumerate(("long a", "long b")):              # 31 m, windows 5.5 m apart
        p[name] = r = brickwall(name, 31.0, [4.0, 9.5, 15.0, 20.5, 26.0] if n == 0 else [5.0, 10.5, 16.0, 21.5, 27.0], 3 + n, 27)
        oc.quoin_column(r, 0.35 if n == 0 else 30.65, 0.7, TOP - 0.6, (0.35, 0.22))
    for n, name in enumerate(("end a", "end b")):                # 11.6 m, two windows at z 7 and 11
        p[name] = r = brickwall(name, 11.6, [5.0, 9.0] if n == 0 else [2.6, 6.6], 11 + n, 28)
        oc.quoin_column(r, 0.35 if n == 0 else 11.25, 0.7, TOP - 0.6, (0.35, 0.22))

    def centre(name, wide, ups, seed):
        r = ot.block(s, name, wide, TOP - 4.6, 28)                  # v = y - 4.6
        cv.ashlar(r, oc.LIME, oc.JOINT, 1.2, 0.5)
        for y in (5.32 - 4.6, 9.55 - 4.6):
            cv.band(r, y - 0.13, y + 0.13, "#e5dfd2")
        for y0, y1 in ((6.4, 8.85), (10.4, 13.05)):
            for k, u in enumerate(ups):
                cv.sash(r, wide / 2 + u - 0.9, y0 - 4.6, wide / 2 + u + 0.9, y1 - 4.6, frame=oc.FRAME, stone="#e5dfd2", bars=1,
                        blind=float(dice.choice((0, 0.25))), lamp=0.7 if k == 1 and y0 < 8 else 0.0, seed=seed + k + y0)
        r.shade(r.box(0, TOP - 5.1, wide, TOP - 4.6), "#3a3428", 0.35)
        cv.weather(r, 5, 0.2, seed)
        return r
    p["mid ns"] = centre("centre front", 10.0, (-3.0, 0.0, 3.0), 21)
    p["mid ew"] = centre("centre end", 8.8, (-2.4, 2.4), 31)
    p["tablet"] = r = ot.block(s, "blank tablet", 10.0, 0.85, 48)
    r.fill(oc.LIME)
    r.fill("#ece6d8", r.box(0.45, 0.12, 9.55, 0.73))
    r.raised(0.45, 0.12, 9.55, 0.73, 0.07, sunk=True)
    for u in (0.22, 9.78):
        r.fill(oc.LDARK, r.oval(u, 0.42, 0.14, 0.14))
    r.mottle(1.4, 0.4, 0.08)

    def porch(name, wide, door, high, seed):
        r = ot.block(s, name, wide, 4.6 - FL, 44)                   # v = y - FL
        cv.ashlar(r, oc.LIME, oc.JOINT, 1.2, 0.45)
        r.shade(op.ramp(r.Y, 2.4, 4.24), "#3a3428", 0.32)
        mid = wide / 2
        r.fill("#c8bfa6", r.box(mid - door / 2 - 0.25, 0, mid + door / 2 + 0.25, 3.9))
        r.fill("#1c1c20", r.box(mid - door / 2, 0, mid + door / 2, high))
        if door > 2.6:                                              # the light over the double doors
            for k in range(3):
                op.pane(r, mid - 1.44 + 0.98 * k, 2.82, mid - 0.52 + 0.98 * k, 3.69, seed_x=k + seed, warm=0.7)
        for u in (mid - door / 2 - 0.75, mid + door / 2 + 0.75):
            r.fill(oc.BRONZE, r.box(u - 0.18, 2.0, u + 0.18, 2.75))
            r.fill("#f4e0a0", r.box(u - 0.12, 2.1, u + 0.12, 2.65))
            op.glows(r, u - 0.12, 2.1, u + 0.12, 2.65)
        for k in range(4):                                          # flyers taped by the door
            u, y = mid + door / 2 + 0.35 + 0.18 * (k % 2), 0.9 + 0.3 * k
            r.fill(("#e8e0c8", "#c8583a", "#d8c050", "#90b0c8")[(k + seed) % 4], r.box(u, y, u + 0.26, y + 0.34), 0.9)
        cv.weather(r, 3, 0.35, seed)
        return r
    p["porch s"] = porch("front portal", 10.0, 3.0, 2.7, 1)
    p["porch e"] = porch("walk portal", 8.8, 2.4, 2.55, 2)
    p["cheek"] = r = ot.block(s, "portal side", 1.6, 4.3, 30)
    cv.ashlar(r, oc.LIME, oc.JOINT, 0.8, 0.45)
    r.shade(op.ramp(r.Y, 2.0, 4.3), "#3a3428", 0.3)
    cv.weather(r, 1, 0.35)

    def farporch(name, wide, door, high, cols):
        r = ot.block(s, name, wide, 4.6 - FL, 20)
        r.fill("#4a4438")
        r.fill("#1c1c20", r.box(wide / 2 - door / 2, 0, wide / 2 + door / 2, high))
        for u in cols:
            r.fill("#d8d0bc", r.box(wide / 2 + u - 0.23, 0, wide / 2 + u + 0.23, 4.6))
        return r
    p["far s"] = farporch("far portal", 10.0, 3.0, 2.7, (-4.4, -2.1, 2.1, 4.4))
    p["far e"] = farporch("far walk portal", 8.8, 2.4, 2.55, (-3.8, -1.8, 1.8, 3.8))
    p["column"] = oc.column_skin(s, 4.6 - FL, 0.46)
    p["lime"] = oc.coping(s)
    p["under"] = oc.small(s, "shaded stone", "#a69e8a")
    p["plinth"] = oc.stone_plinth(s, FL)
    p["tread"], p["riser"] = oc.stair(s)
    p["slate"] = r = oc.slate_roof(s, "roof slate", 72.0, 9.6, 14)
    for u in (12.0, 24.0, 48.0, 60.0):                           # lead vents along the slope
        r.fill("#6a7078", r.box(u, 6.2, u + 0.9, 6.9))
        r.shade(r.box(u, 6.0, u + 0.9, 6.2), "#141418", 0.6)
    p["flat"] = oc.flat_roof(s, "#44474a")
    p["door"] = r = ot.block(s, "door leaf", 1.16, 2.62, 52)
    cv.door(r, 0.04, 0.0, 1.12, 2.58, "#4d2f1e", pair=False)

    # ---- inside
    def room(name, wide, extra, px=30, dado="#6e492c"):
        r = ot.block(s, name, wide, CEIL - FL, px)
        cv.room(r, "#e6e0d0", dado, 1.15, "#3a2a18")
        extra(r)
        return r

    def board(r, u, w):
        r.fill(oc.OAK, r.box(u, 1.2, u + w, 2.7))
        r.fill("#b08a58", r.box(u + 0.08, 1.28, u + w - 0.08, 2.62))
        for k in range(int(w * 5)):
            x, y = float(dice.uniform(u + 0.1, u + w - 0.45)), float(dice.uniform(1.32, 2.2))
            r.fill(("#f0eadc", "#d8c050", "#c8583a", "#90b0c8")[k % 4], r.box(x, y, x + 0.28, y + 0.36))
            r.fill("#2a2420", r.box(x + 0.04, y + 0.24, x + 0.22, y + 0.28), 0.7)

    def classdoor(r, u):
        r.fill(oc.OAK, r.box(u - 0.7, 0, u + 0.7, 2.6))
        cv.door(r, u - 0.58, 0.0, u + 0.58, 2.48, "#5a3a22", pair=False)
        r.fill("#e8e4d4", r.box(u + 0.8, 1.6, u + 1.05, 1.85))

    def corridor(r, shift):
        for u in (3.0 + shift, 13.0 + shift, 22.0 + shift):
            classdoor(r, u)
        board(r, 6.5 + shift, 3.6)
        r.fill("#48505a", r.box(16.0 + shift, 0, 20.0 + shift, 1.9))      # lockers
        for k in range(10):
            r.shade(r.box(16.0 + shift + 0.4 * k, 0, 16.03 + shift + 0.4 * k, 1.9), "#101418", 0.7)
            r.fill("#20242a", r.box(16.16 + shift + 0.4 * k, 1.5, 16.24 + shift + 0.4 * k, 1.62))
    p["corr a"] = room("corridor north side", 28.0, lambda r: corridor(r, 0.0))
    p["corr b"] = room("corridor south side", 28.0, lambda r: corridor(r, 2.4))

    def lobby_side(r):
        for u in (2.2, 9.2):                                         # portraits of somebody's founders
            r.fill(oc.BRASS, r.box(u - 0.6, 2.0, u + 0.6, 3.6))
            r.fill("#3a2c28", r.box(u - 0.5, 2.1, u + 0.5, 3.5))
            r.fill("#c8a080", r.oval(u, 3.0, 0.2, 0.26))
            r.fill("#1c1c24", r.poly([(u - 0.42, 2.1), (u - 0.2, 2.72), (u + 0.2, 2.72), (u + 0.42, 2.1)]))
    p["lobby w"] = room("lobby portraits", 11.5, lobby_side)

    def lobby_east(r):                                               # 31.2 m, u = x from the south end; doors at 5.1 and 26.1
        for u in (5.1, 26.1):
            r.fill(oc.OAK, r.box(u - 1.4, 2.14, u + 1.4, 2.34))
        oc.bookshelf(r, 12.0, 0.9, 19.2, 2.9, 4)                      # the trophy case
        r.fill("#c8a23f", r.oval(14.0, 2.45, 0.22, 0.28) + r.oval(16.8, 1.6, 0.2, 0.3))
        r.light(r.line(12.4, 1.0, 15.0, 2.8, 0.3, 0.2), "#e8f8f8", 0.3)
        board(r, 8.0, 2.6)
        board(r, 20.6, 2.6)
    p["lobby e"] = room("lobby east", 31.2, lobby_east)

    def lobby_door(name, wide, door, high, transom):
        r = room(name, wide, lambda r: None, 30)
        mid = wide / 2
        r.fill(oc.OAK, r.box(mid - door / 2 - 0.16, 0, mid + door / 2 + 0.16, high + 0.16))
        r.fill("#1c1c20", r.box(mid - door / 2, 0, mid + door / 2, high))
        if transom:
            r.fill(oc.OAK, r.box(mid - 1.6, 2.74, mid + 1.6, 3.77))
            r.fill("#cfe0e4", r.box(mid - 1.5, 2.84, mid + 1.5, 3.69))
            r.fill(oc.OAK, r.box(mid - 0.52, 2.84, mid - 0.46, 3.69) + r.box(mid + 0.46, 2.84, mid + 0.52, 3.69))
        r.fill("#e8e4d4", r.oval(mid + door / 2 + 1.0, 3.0, 0.34, 0.34))                  # a clock
        r.fill("#2a2420", r.line(mid + door / 2 + 1.0, 3.0, mid + door / 2 + 1.0, 3.24, 0.04) + r.line(mid + door / 2 + 1.0, 3.0, mid + door / 2 + 1.18, 2.94, 0.04))
        return r
    p["lobby s"] = lobby_door("lobby at the front doors", 10.4, 3.0, 2.7, True)
    p["porchwall e"] = lobby_door("inside the walk door", 9.2, 2.4, 2.55, False)

    def acoustic(r, step=2.4):
        u = 0.5
        while u < r.mw - 1.6:
            r.fill("#8a5a38", r.box(u, 1.5, u + 1.5, 4.3))
            for k in range(9):
                r.shade(r.box(u + 0.08 + 0.16 * k, 1.56, u + 0.13 + 0.16 * k, 4.24), "#2a1808", 0.45)
            u += step
    p["aud side"] = room("hall side wall", 29.5, acoustic, 26)

    def front(r):                                                    # u = x +-15.58 wall behind the lecturer; doors at z +-10.5
        for u in (15.58 - 10.5, 15.58 + 10.5):
            r.fill(oc.OAK, r.box(u - 1.36, 0, u + 1.36, 2.66))
            r.fill("#1c1c20", r.box(u - 1.2, 0, u + 1.2, 2.5))
            r.fill("#3a8a50", r.box(u - 0.3, 2.75, u + 0.3, 3.0))
            op.glows(r, u - 0.3, 2.75, u + 0.3, 3.0)
        r.fill("#e8e4d4", r.oval(15.58, 4.15, 0.42, 0.42))
        r.fill("#2a2420", r.line(15.58, 4.15, 15.58, 4.45, 0.05) + r.line(15.58, 4.15, 15.35, 4.1, 0.05))
    p["aud front"] = room("lecture front", 31.16, front, 26)

    def rear(r):
        acoustic(r, 3.2)
        r.fill("#1c2024", r.box(12.6, 3.3, 18.6, 4.2))                # the projection window
        for k in range(3):
            r.fill("#8ab0c0", r.box(12.8 + 2.0 * k, 3.4, 14.4 + 2.0 * k, 4.1))
    p["aud rear"] = room("hall back wall", 31.16, rear, 24)
    p["chalk"] = r = ot.block(s, "chalkboard", 10.6, 2.0, 60)
    r.fill("#234232")
    r.mottle(1.5, 0.7, 0.12)
    r.fill("#8aa890", r.oval(8.6, 1.0, 1.4, 0.7, 0.9), 0.3)          # half rubbed out
    for row in range(4):
        x, y, end = 0.4, 1.66 - 0.36 * row, (6.2, 5.0, 6.0, 2.6)[row]
        while x < end:
            w = float(dice.uniform(0.12, 0.42))
            r.fill("#d8e4d8", r.line(x, y + float(dice.uniform(-0.06, 0.06)), x + w * 0.6, y + float(dice.uniform(-0.08, 0.1)), 0.04)
                   + r.line(x + w * 0.3, y - 0.08, x + w * 0.5, y + 0.1, 0.03), 0.85)
            x += w + 0.12
    r.fill("#d8e4d8", r.line(7.0, 0.35, 10.1, 0.35, 0.04) + r.line(7.2, 0.25, 7.2, 1.75, 0.04) + r.line(7.2, 0.4, 8.3, 1.4, 0.04)
           + r.line(8.3, 1.4, 9.8, 1.55, 0.04), 0.85)
    r.fill(oc.OAK, r.box(0, 0, 10.6, 0.1) + r.box(0, 1.9, 10.6, 2.0) + r.box(0, 0, 0.1, 2.0) + r.box(10.5, 0, 10.6, 2.0))
    p["floor"] = r = ot.strip(s, "terrazzo", 12.0, 12.0, 11)
    r.fill("#cdc8ba")
    r.mottle(0.12, 0.12, 0.18)
    r.mottle(2.4, 2.4, 0.08)
    for k in range(4):
        r.shade(r.box(3.0 * k, 0, 3.0 * k + 0.06, 12) + r.box(0, 3.0 * k, 12, 3.0 * k + 0.06), "#4a4438", 0.45)
    p["carpet"] = r = ot.strip(s, "hall carpet", 4.8, 4.8, 30)
    r.fill("#50545e")
    r.mottle(0.1, 0.1, 0.2)
    r.mottle(1.6, 1.6, 0.12)
    p["nosing"] = r = oc.oak(s, "step edge", "#3c3a40")
    r.fill("#c8a23f", r.box(0, 0.42, 4, 0.5), 0.8)
    p["ceiling"] = r = ot.strip(s, "tiled ceiling", 12.0, 12.0, 10)
    r.fill("#e8e6da")
    r.mottle(0.1, 0.1, 0.08)
    for k in range(10):
        r.shade(r.box(1.2 * k, 0, 1.2 * k + 0.07, 12) + r.box(0, 1.2 * k, 12, 1.2 * k + 0.07), "#6a6a60", 0.35)
    p["lamp"] = r = ot.block(s, "ceiling light", 2.6, 1.4, 20)
    r.fill("#fff1cc")
    r.shade(r.box(1.27, 0, 1.33, 1.4), "#8a8070", 0.6)
    op.glows(r, 0, 0, 2.6, 1.4)
    p["oak"] = oc.oak(s, "desk oak", "#6e492c")
    p["desk front"] = r = ot.block(s, "desk front", 10.2, 0.72, 40)
    r.fill("#755132")
    r.mottle(0.1, 0.6, 0.16)
    for k in range(8):
        r.raised(0.1 + 1.26 * k, 0.1, 1.22 + 1.26 * k, 0.62, 0.04, sunk=True)
    for x in (2.2, 6.9):
        r.fill("#e8e0c8", r.oval(x, 0.3, 0.07, 0.05))                 # gum
    p["seats"] = r = ot.block(s, "row of seats", 10.2, 0.82, 56)
    r.fill("#2a1614")
    for k in range(14):
        r.fill("#7d3530", r.box(0.04 + 0.725 * k, 0.06, 0.68 + 0.725 * k, 0.78))
        r.raised(0.12 + 0.725 * k, 0.3, 0.6 + 0.725 * k, 0.7, 0.04)
    p["seat top"] = r = ot.block(s, "seat cushions", 10.2, 0.64, 44)
    r.fill("#2a1614")
    for k in range(14):
        r.fill("#8c3e36", r.box(0.04 + 0.725 * k, 0.05, 0.68 + 0.725 * k, 0.59))
    r.fill("#3a5a3a", r.box(2.3, 0.08, 2.85, 0.56))                   # a backpack left behind, and notes
    r.fill("#1c2a1c", r.box(2.4, 0.3, 2.75, 0.34))
    r.fill("#f0eadc", r.box(7.4, 0.14, 7.8, 0.48))
    p["podium"] = r = ot.block(s, "podium", 1.15, 1.2, 56)
    r.fill("#6e492c")
    r.mottle(0.1, 0.6, 0.16)
    r.raised(0.12, 0.14, 1.03, 0.94, 0.05, sunk=True)
    r.fill("#c8a23f", r.oval(0.575, 0.56, 0.16, 0.16))
    r.fill("#1c140c", r.box(0, 1.1, 1.15, 1.2))
    p["podtop"] = r = ot.block(s, "podium top", 0.72, 1.15, 48)
    r.fill("#5a3a22")
    r.fill("#f0eadc", r.box(0.14, 0.4, 0.55, 0.9))
    r.fill("#e8e4e0", r.oval(0.4, 0.2, 0.09, 0.09))
    r.fill("#3a2414", r.oval(0.4, 0.2, 0.06, 0.06))
    return p


def outside(t, p, far):
    for way, (edge, half, door, high, columns, reach) in SIDES.items():
        ns = way in ("south", "north")
        if far:
            t.face(way, -reach, reach, 0, FL, edge, p["plinth"])
        else:
            for a, b in ((-reach, -half), (half, reach)):
                t.face(way, a, b, 0, FL, edge, p["plinth"])
        # "a" goes to the left as seen: a north or east wall is seen from the other way
        spans = ((-reach, -half), (half, reach))
        if way in ("north", "east"):
            spans = spans[::-1]
        for name, (a, b) in zip(("long a", "long b") if ns else ("end a", "end b"), spans):
            t.face(way, a, b, 0, TOP, edge, p[name], whole=True)
        t.face(way, -half, half, 4.6, TOP, edge, p["mid ns" if ns else "mid ew"], whole=True)
        if far:
            t.face(way, -half, half, FL, 4.6, edge, p["far s" if ns else "far e"], whole=True)
            continue
        cheek = half - T
        oc.porch(t, way, edge, half, cheek, DEEP, FL, 4.6, p["porch s" if ns else "porch e"], p["cheek"], p["under"], [(0.0, door, FL, FL + high)])
        for u in columns:
            c = edge - oc.AHEAD[way] * 0.32
            t.box((u, (FL + 4.6) / 2, c) if ns else (c, (FL + 4.6) / 2, u), (0.46, 4.6 - FL, 0.46), p["column"], sides="SNEW")
        oc.flight(t, p["tread"], p["riser"], way, 0.0, 2 * half, edge, [(0, 0.18), (0.9, FL), (DEEP, FL)])
        a, b = oc.span(way, 0.0, DEEP, edge)
        for face, u in zip(oc.INWARD[way], (-cheek, cheek)):
            t.face(face, a, b, 0, FL, u, p["plinth"])
        a, b = oc.span(way, DEEP, DEEP + T, edge)
        cv.reveals(t, p["under"], "x" if ns else "z", a, b, 0.0, door, FL, high)
        inward = edge - oc.AHEAD[way] * (DEEP + T + 0.55)
        for d in (-1, 1):                                             # the doors stand open inward
            u = d * (door / 2 - 0.08)
            t.box((u, FL + 1.3, inward) if ns else (inward, FL + 1.25, u), (0.08, 2.6, 1.12) if ns else (1.04, 2.48, 0.08), p["door"], sides="EW" if ns else "SN")
    for way, at in (("south", S + 0.05), ("north", N - 0.05)):
        t.face(way, -5.0, 5.0, 5.03, 5.88, at, p["tablet"], whole=True, ground=False)
    oc.ring(t, p["lime"], W, E, N, S, TOP, TOP + 0.34, 0.17, under=None if far else p["under"])
    low, x, z = TOP + 0.34, 27.0, 7.0
    for a, b, c, d in (((W, S), (E, S), (x, z), (-x, z)), ((E, N), (W, N), (-x, -z), (x, -z))):
        sh.shape(t, p["slate"], [(a[0], low, a[1]), (b[0], low, b[1]), (c[0], RIDGE, c[1]), (d[0], RIDGE, d[1])],
                 [(0, 0), (72, 0), (63, 9.6), (9, 9.6)])
    for a, b, c, d in (((E, S), (E, N), (x, -z), (x, z)), ((W, N), (W, S), (-x, z), (-x, -z))):
        sh.shape(t, p["slate"], [(a[0], low, a[1]), (b[0], low, b[1]), (c[0], RIDGE, c[1]), (d[0], RIDGE, d[1])],
                 [(0, 0), (32, 0), (23, 9.6), (9, 9.6)])
    t.flat_up(-x, x, -z, z, RIDGE, p["flat"])


def inside(t, p):
    lamp_y = CEIL - 0.04
    ix, iz = E - T, S - T
    porch_z, porch_x = S - DEEP - T, E - DEEP - T
    fy = FL + 0.024
    # the lobby, its corridor west and the hall east
    for u, v, z0, z1 in oc.room_floor(-5.88, 5.86, -iz, iz, [(-5.2, 5.2, porch_z, 99), (-5.2, 5.2, -99, -porch_z)]):
        t.flat_up(u, v, z0, z1, fy, p["floor"])
        t.flat_up(u, v, z0, z1, CEIL, p["ceiling"], down=True)
    t.flat_up(-porch_x, -5.88, -2.48, 2.48, fy, p["floor"])
    t.flat_up(-porch_x, -5.88, -2.48, 2.48, CEIL, p["ceiling"], down=True)
    for u, v, z0, z1 in oc.room_floor(6.14, ix, -iz, iz, [(porch_x, 99, -4.6, 4.6)]):
        t.flat_up(u, v, z0, z1, fy, p["carpet"])
        t.flat_up(u, v, z0, z1, CEIL, p["ceiling"], down=True)

    def walls(way, at, lo, hi, r, holes=()):
        t.wall(way, at, lo, hi, FL, CEIL, r, holes, Y0=FL)

    def plain(way, at, lo, hi, r):
        t.face(way, lo, hi, FL, CEIL, at, r, whole=True)
    plain("south", -2.48, -porch_x, -5.88, p["corr a"])
    plain("north", 2.48, -porch_x, -5.88, p["corr b"])
    # the walk doors from within, west at the corridor's end
    walls("east", -porch_x, -2.48, 2.48, p["porchwall e"], [(0.0, 2.4, FL, FL + 2.55)])
    # the porch backs and sides
    for k, way, inner in ((1, "south", "north"), (-1, "north", "south")):
        walls(inner, k * porch_z, -5.2, 5.2, p["lobby s"], [(0.0, 3.0, FL, FL + 2.7)])
        for x, face in ((-5.2, "west"), (5.2, "east")):
            plain(face, x, *sorted((k * porch_z, k * iz)), p["cheek"])
        for a, b in ((-5.88, -5.2), (5.2, 5.86)):
            plain(inner, k * iz, a, b, p["cheek"])
    for z0, z1 in ((-iz, -2.48), (2.48, iz)):                          # the lobby's west side
        plain("east", -5.88, z0, z1, p["lobby w"])
    doors = [(-10.5, 2.4, FL, FL + 2.5), (10.5, 2.4, FL, FL + 2.5)]
    walls("west", 5.86, -iz, iz, p["lobby e"], doors)
    for z in (-10.5, 10.5):
        cv.reveals(t, p["under"], "z", 5.86, 6.14, z, 2.4, FL, 2.5)
    # ---- the lecture hall
    walls("east", 6.14, -iz, iz, p["aud front"], doors)
    plain("north", iz, 6.14, ix, p["aud side"])
    plain("south", -iz, 6.14, ix, p["aud side"])
    for z0, z1 in ((-iz, -4.6), (4.6, iz)):
        plain("west", ix, z0, z1, p["aud rear"])
    walls("west", porch_x, -4.6, 4.6, p["porchwall e"], [(0.0, 2.4, FL, FL + 2.55)])
    plain("north", -4.6, porch_x, ix, p["cheek"])
    plain("south", 4.6, porch_x, ix, p["cheek"])
    t.face("east", -5.3, 5.3, FL + 1.1, FL + 3.1, 6.26, p["chalk"], whole=True, ground=False)
    t.box((6.24, FL + 1.06, 0), (0.18, 0.08, 10.8), p["oak"], sides="SNEU")
    t.box((8.0, FL + 0.09, 0), (3.6, 0.18, 11.4), p["oak"], sides="SNEWU")
    t.box((9.1, FL + 0.78, 0), (0.72, 1.20, 1.15), p["oak"], sides="SNEWU", per={"E": p["podium"], "U": p["podtop"]})
    for k in range(8):
        tx = 13.8 + k * 2.4
        x0, x1, top = tx - 1.2, tx + 1.2, FL + (k + 1) * 0.18
        t.flat_up(x0, x1, -14.7, 14.7, top, p["carpet"])
        t.face("west", -14.7, 14.7, top - 0.18, top, x0, p["nosing"], ground=False)
        for way, z in (("south", 14.7), ("north", -14.7)):
            t.face(way, x0, x1, FL, top, z, p["nosing"], ground=False)
        for cz in (-7.2, 7.2):
            t.flat_up(tx - 0.89, tx - 0.41, cz - 5.1, cz + 5.1, top + 0.76, p["oak"])
            for way, at in (("west", tx - 0.72), ("east", tx - 0.58)):
                t.face(way, cz - 5.0, cz + 5.0, top, top + 0.72, at, p["desk front"], whole=True, ground=False)
            x, y0, y1 = tx + 0.3, top + 0.03, top + 0.85
            for way, at in (("west", x - 0.32), ("east", x + 0.32)):
                t.face(way, cz - 5.1, cz + 5.1, y0, y1, at, p["seats"], whole=True, ground=False)
            for way, at in (("south", cz + 5.1), ("north", cz - 5.1)):
                t.face(way, x - 0.32, x + 0.32, y0, y1, at, p["desk front"], whole=True, ground=False)
            sh.shape(t, p["seat top"], [(x - 0.32, y1, cz - 5.1), (x - 0.32, y1, cz + 5.1), (x + 0.32, y1, cz + 5.1), (x + 0.32, y1, cz - 5.1)],
                     [(0, 0), (10.2, 0), (10.2, 0.64), (0, 0.64)], 0.9)
    for a, b in ((-14.7, -1.6), (1.6, 14.7)):                          # behind the top row
        t.face("east", a, b, FL, FL + 1.44, 31.8, p["nosing"], ground=False)
    for k in range(7):                                                  # the aisle's steps down to the east door
        x, top = 31.95 + k * 0.3, FL + (7 - k) * 0.18
        t.flat_up(x - 0.15, x + 0.15, -1.6, 1.6, top, p["carpet"])
        t.face("east", -1.6, 1.6, top - 0.18, top, x + 0.15, p["nosing"], ground=False)
        for way, z in (("south", 1.6), ("north", -1.6)):
            t.face(way, x - 0.15, x + 0.15, FL, top, z, p["nosing"], ground=False)
    for x in (-20.0, 0.0, 14.0, 22.0, 30.0):
        for z in (-8.0, 0.0, 8.0):
            if x >= 0.0 or z == 0.0:
                t.flat_up(x - 1.3, x + 1.3, z - 0.7, z + 0.7, lamp_y, p["lamp"], down=True, whole=True)


def model(t, p, st, far):
    outside(t, p, far)
    if far:
        return
    t.inside()
    inside(t, p)


ot.build(__file__, "kit_lecture_hall", {"": {"seed": 57}}, paint, model,
         "The repeatable lecture hall, painted: three floors of red brick under a hipped slate roof, four porches with a stone "
         "centre over them and blank tablets, the lobby, the west corridor and the raked lecture hall.")
