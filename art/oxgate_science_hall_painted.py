"""The university's science hall, painted: buff brick, long laboratory ribbon windows, fume stacks and the demonstration hall.

Run with:  python3 art/build.py oxgate_science_hall_painted
Today's shape and solid (art/oxgate_science_hall.py), on art/lib/oc_campus.py. The tablets stay blank. Somebody is
half way through a proof on the board and has left a lab coat on its hook.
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

W, E, N, S, T, FL, TOP, CEIL = -36.0, 36.0, -39.0, 39.0, 0.44, 0.36, 15.2, 5.22
BUFF, TAN = "#a8704f", "#c4a684"
SIDES = (("south", S, 3.2), ("north", N, 2.6), ("east", E, 2.6), ("west", W, 2.6))


def brick(r):
    cv.bricks(r, BUFF, "#c8b8a0", course=0.16, length=0.5)


def courses(r, v=0.0, a=0.0, b=None):
    for y in (5.2, 9.6, 14.0):
        cv.band(r, y - 0.17 - v, y + 0.17 - v, oc.LIME, a=a, b=b)


def paint(s, st):
    p = {}
    dice = np.random.default_rng(st["seed"] + 1)
    for n, name in enumerate(("wing a", "wing b")):
        p[name] = r = ot.block(s, name, 30.0, TOP, 34)
        brick(r)
        r.fill(oc.LDARK, r.box(0, 0, 30, 0.75))
        cv.band(r, 0.7, 0.92, oc.LIME)
        for f, (y0, y1) in enumerate(((1.45, 4.05), (6.3, 8.7), (10.7, 13.1))):
            r.fill(oc.LIME, r.box(1.7, y0 - 0.3, 28.3, y1 + 0.3))
            for k in range(8):
                cv.ribbon(r, 2.0 + 3.25 * k, y0, 5.25 + 3.25 * k, y1, oc.LIME, "#aeb5bc", seed=9 * f + 3 * k + n,
                          blind=float(dice.choice((0, 0, 0.2, 0.42, 0.65))), lit=dice.random() < 0.55)
            r.shade(r.box(1.7, y0 - 0.55, 28.3, y0 - 0.3), "#3a2018", 0.4)
        courses(r)
        for u in (0.35, 29.65):
            oc.quoin_column(r, u, 0.9, 13.9, (0.35, 0.35))
        cv.weather(r, 8, 0.4)
        r.drip(float(dice.uniform(4, 26)), 6.0, 2.6, 0.45, "#3a5a48", 0.4)       # where a lab drain spills
    p["mid"] = r = ot.block(s, "over the porch", 12.0, TOP - 4.6, 34)             # v = y - 4.6
    brick(r)
    r.fill(oc.LIME, r.box(0, 0, 12, 1.9))
    cv.ashlar(r.cut(0, 0, 12, 1.9, "porch head stone"), oc.LIME, oc.JOINT, 1.2, 0.45)
    for y0, y1 in ((2.0, 4.1), (6.1, 8.5)):
        r.fill(oc.LIME, r.box(1.1, y0 - 0.3, 10.9, y1 + 0.3))
        for k in range(3):
            cv.ribbon(r, 1.4 + 3.07 * k, y0, 4.47 + 3.07 * k, y1, oc.LIME, "#aeb5bc", seed=y0 + k, blind=float(dice.choice((0, 0.3))))
    courses(r, 4.6)
    cv.weather(r, 4, 0.2)
    p["tablet"] = r = ot.block(s, "blank tablet", 14.0, 0.95, 40)
    r.fill(oc.LIME)
    r.fill("#e8e2cc", r.box(0.6, 0.14, 13.4, 0.81))
    r.raised(0.6, 0.14, 13.4, 0.81, 0.07, sunk=True)
    for u in (0.3, 13.7):
        r.fill(oc.LDARK, r.oval(u, 0.47, 0.17, 0.17))
    r.mottle(1.4, 0.4, 0.08)

    def porch(name, door, high, transom):
        r = ot.block(s, name, 12.0, 4.6 - FL, 40)                                  # u from the left, v = y - FL
        cv.ashlar(r, oc.LIME, oc.JOINT, 1.2, 0.45)
        r.shade(op.ramp(r.Y, 2.4, 4.24), "#3a3428", 0.32)
        r.fill("#c8bfa6", r.box(6 - door / 2 - 0.3, 0, 6 + door / 2 + 0.3, high + 1.3))
        r.fill("#1c1c20", r.box(6 - door / 2, 0, 6 + door / 2, high))
        if transom:
            for k in range(3):
                op.pane(r, 6 - door / 2 + 0.06 + door / 3 * k, high + 0.14, 6 - door / 2 - 0.06 + door / 3 * (k + 1), high + 0.94, seed_x=k, warm=0.7)
        for u in (6 - door / 2 - 0.9, 6 + door / 2 + 0.9):
            r.fill("#3a4048", r.box(u - 0.2, 2.0, u + 0.2, 2.8))
            r.fill("#e8f4ff", r.box(u - 0.13, 2.1, u + 0.13, 2.7))
            op.glows(r, u - 0.13, 2.1, u + 0.13, 2.7)
        r.fill("#e8e4d8", r.box(1.2, 1.2, 2.3, 2.5))                                # a safety notice and an eyewash sign
        r.fill("#c8a030", r.poly([(1.75, 2.35), (1.4, 1.75), (2.1, 1.75)]))
        r.fill("#2a2418", r.box(1.72, 1.9, 1.78, 2.15) + r.box(1.72, 1.8, 1.78, 1.85))
        cv.weather(r, 3, 0.35)
        return r
    p["porch s"] = porch("front portal", 3.2, 2.8, True)
    p["porch"] = porch("side portal", 2.6, 2.6, False)
    p["cheek"] = r = ot.block(s, "portal side", 1.8, 4.3, 30)
    cv.ashlar(r, oc.LIME, oc.JOINT, 0.9, 0.45)
    r.shade(op.ramp(r.Y, 2.0, 4.3), "#3a3428", 0.3)
    cv.weather(r, 1, 0.35)
    p["column"] = oc.column_skin(s, 4.6 - FL, 0.48)
    p["lime"] = oc.coping(s)
    p["under"] = oc.small(s, "shaded stone", "#a69e8a")
    p["plinth"] = r = ot.strip(s, "plinth", 6.0, FL, 44)
    r.fill(oc.LDARK)
    r.mottle(0.6, 0.3, 0.14)
    for k in range(5):
        r.shade(r.box(1.2 * k, 0, 1.2 * k + 0.04, FL), "#3a3428", 0.6)
    r.shade(r.box(0, 0, 6, 0.12), "#3a4024", 0.4)
    p["tread"], p["riser"] = oc.stair(s)
    p["roof"] = oc.flat_roof(s, "#55585a")
    p["house"] = r = ot.block(s, "fume house", 26.0, 3.0, 36)                      # v = y - 14.8
    cv.ashlar(r, "#cfc8b6", oc.JOINT, 1.4, 0.55)
    r.fill("#6d757e", r.box(4.0, 0.95, 22.0, 2.45))
    for k in range(9):
        r.fill("#3c424a", r.box(4.1, 1.02 + 0.16 * k, 21.9, 1.1 + 0.16 * k))
    for k in range(10):
        r.fill("#9aa2aa", r.box(4.0 + 1.98 * k, 0.95, 4.1 + 1.98 * k, 2.45))
    r.fill("#3b434b", r.box(23.2, 0, 24.6, 2.2))
    cv.weather(r, 6, 0.3)
    p["stack"] = r = ot.block(s, "fume stack", 1.1, 1.6, 48)
    r.fill("#b4bac0")
    r.mottle(0.1, 1.0, 0.16, warm=False)
    for y in (0.3, 0.9, 1.45):
        r.fill("#6d757e", r.box(0, y, 1.1, y + 0.09))
    r.fill("#24262a", r.box(0, 1.5, 1.1, 1.6))
    r.drip(0.7, 1.45, 1.1, 0.15, "#6a4a28", 0.5)
    p["stack top"] = r = ot.block(s, "stack mouth", 1.1, 1.1, 40)
    r.fill("#8a929a")
    r.fill("#16161a", r.oval(0.55, 0.55, 0.38, 0.38))
    p["door"] = r = ot.block(s, "door leaf", 1.3, 2.8, 52)
    cv.door(r, 0.04, 0.0, 1.26, 2.76, "#3b434b", pair=False, brass="#c8ccd0")

    # ---- inside
    def room(name, wide, seed, extra, px=30):
        r = oc.wall_strip(s, name, wide, CEIL - FL, px)
        cv.room(r, "#dcdccc", "#6e8078", 1.3, "#3a4440")
        extra(r)
        return r

    def periodic(r):
        for k in range(2):
            u = 1.2 + 8 * k
            r.fill("#e8e4d4", r.box(u, 2.0, u + 3.6, 4.2))
            for i in range(18):
                for j in range(7):
                    if j == 0 and 0 < i < 17 or j < 3 and 1 < i < 12:
                        continue
                    r.fill(oc.SPINES[(i // 3) % 7], r.box(u + 0.1 + 0.19 * i, 3.8 - 0.24 * j, u + 0.27 + 0.19 * i, 4.0 - 0.24 * j))
            ot.glazing(r, u + 4.4, 2.0, u + 6.4, 4.0, panes=2, frame="#aeb5bc", day=True)

    def cabinets(r):
        for k in range(2):
            u = 0.6 + 8 * k
            r.fill(oc.OAK, r.box(u, 1.4, u + 4.0, 3.8))
            r.fill("#48686c", r.box(u + 0.1, 1.5, u + 3.9, 3.7))
            for row in range(3):
                x = u + 0.25
                while x < u + 3.6:
                    w = float(dice.uniform(0.14, 0.34))
                    c = ("#c8d8d8", "#a86030", "#4a8a5a", "#b8b0d0")[int(dice.integers(4))]
                    r.fill(c, r.box(x, 1.55 + 0.72 * row, x + w, 1.8 + 0.72 * row + w * 0.6) + r.box(x + w * 0.35, 1.8 + 0.72 * row, x + w * 0.65, 2.05 + 0.72 * row))
                    x += w + 0.12
                r.fill(oc.OAK, r.box(u, 1.45 + 0.72 * row, u + 4.0, 1.55 + 0.72 * row))
            r.light(r.line(u + 0.6, 1.5, u + 1.8, 3.7, 0.25, 0.2), "#e8f8f8", 0.3)
        cv.figure_coat(r, 6.4, 1.0, "#e8e8e4", "#3a5a6a")

    p["wall a"] = room("atrium windows", 16.0, 1, periodic)
    p["wall b"] = room("specimen cabinets", 16.0, 2, cabinets)

    def board_wall(name, board):
        r = ot.block(s, name, 37.6, CEIL - FL, 26)                                  # u = x + 18.8 (board side)
        cv.room(r, "#dcdccc", "#6e8078", 1.3, "#3a4440")
        for u in (4.8, 32.8):
            r.fill("#1c1c20", r.box(u - 1.3, 0, u + 1.3, 2.5))
            r.fill(oc.OAK, r.box(u - 1.45, 2.5, u + 1.45, 2.66))
        if board:
            r.fill(oc.OAK, r.box(11.8, 0.75, 25.8, 3.5))
            r.fill("#234232", r.box(12.0, 1.2, 25.6, 3.3))
            r.mottle(3.0, 1.0, 0.05)
            r.fill("#1a3226", r.box(18.75, 1.2, 18.85, 3.3))
            for row in range(4):                                                    # a proof, half done
                x = 12.4
                end = 18.3 if row < 3 else 14.8
                while x < end:
                    w = float(dice.uniform(0.12, 0.5))
                    y = 2.95 - 0.45 * row
                    r.fill("#d8e4d8", r.line(x, y + float(dice.uniform(-0.08, 0.08)), x + w * 0.6, y + float(dice.uniform(-0.1, 0.12)), 0.05) +
                           r.line(x + w * 0.3, y - 0.1, x + w * 0.5, y + 0.12, 0.04), 0.85)
                    x += w + 0.14
            r.fill("#d8e4d8", r.oval(22.2, 2.3, 0.7, 0.7) * (1 - r.oval(22.2, 2.3, 0.64, 0.64)) + r.line(22.2, 2.3, 23.4, 3.0, 0.05) +
                   r.line(20.4, 1.6, 24.6, 1.6, 0.05) + r.line(20.6, 1.4, 20.6, 3.0, 0.05), 0.85)
        else:
            oc.bookshelf(r, 14.0, 0.14, 23.6, 2.6, 8)
            r.fill("#e8e4d4", r.box(8.0, 1.8, 10.4, 3.4))
            r.fill("#3a5a8a", r.oval(9.2, 2.6, 0.7, 0.7))
            r.fill("#5a8a4a", r.oval(8.95, 2.75, 0.3, 0.24) + r.oval(9.45, 2.45, 0.2, 0.3))
        return r
    p["board"] = board_wall("chalkboard wall", True)
    p["board back"] = board_wall("corridor side of the board", False)
    p["floor"] = r = ot.strip(s, "terrazzo", 12.0, 12.0, 14)
    r.fill("#cdc8ba")
    r.mottle(0.12, 0.12, 0.18)
    r.mottle(2.4, 2.4, 0.08)
    for k in range(4):
        r.shade(r.box(3.0 * k, 0, 3.0 * k + 0.06, 12) + r.box(0, 3.0 * k, 12, 3.0 * k + 0.06), "#4a4438", 0.45)
    p["tile"] = r = ot.strip(s, "lab tile", 4.8, 4.8, 44)
    r.fill("#70757c")
    for i in range(8):
        for j in range(8):
            r.fill("#62676e" if (i + j) % 2 else "#7a7f86", r.box(0.6 * i + 0.02, 0.6 * j + 0.02, 0.6 * i + 0.58, 0.6 * j + 0.58))
    r.mottle(0.9, 0.9, 0.1, warm=False)
    p["ceiling"] = r = ot.strip(s, "tiled ceiling", 12.0, 12.0, 16)
    r.fill("#e8e6da")
    r.mottle(0.1, 0.1, 0.08)
    for k in range(10):
        r.shade(r.box(1.2 * k, 0, 1.2 * k + 0.07, 12) + r.box(0, 1.2 * k, 12, 1.2 * k + 0.07), "#6a6a60", 0.35)
    for x, y in ((2.45, 2.5), (8.45, 8.5)):
        r.fill("#f4fbff", r.box(x, y, x + 3.4, y + 1.1))
        op.glows(r, x, y, x + 3.4, y + 1.1)
    p["oak"] = oc.oak(s, "cabinet oak", "#755132")
    p["slate"] = r = oc.oak(s, "black bench top", "#26282c")
    p["bench"] = r = ot.block(s, "demonstration bench", 8.4, 0.88, 60)
    r.fill("#755132")
    r.mottle(0.1, 0.7, 0.16)
    for k in range(7):
        r.raised(0.1 + 1.19 * k, 0.1, 1.17 + 1.19 * k, 0.78, 0.04, sunk=True)
        r.fill("#c29b42", r.box(0.5 + 1.19 * k, 0.6, 0.78 + 1.19 * k, 0.66))
    p["apparatus"] = r = ot.block(s, "bench top gear", 8.6, 1.28, 44)
    r.fill("#24262a")
    r.mottle(1.0, 0.4, 0.12, warm=False)
    for x, y, c in ((0.8, 0.4, "#c8d8d8"), (1.3, 0.8, "#a86030"), (6.4, 0.5, "#4a8a5a"), (7.6, 0.75, "#c8d8d8")):
        r.shade(r.oval(x + 0.08, y - 0.08, 0.22, 0.22), "#000000", 0.5)
        r.fill(c, r.oval(x, y, 0.2, 0.2))
        r.light(r.oval(x - 0.05, y + 0.05, 0.07, 0.07), alpha=0.6)
    r.fill("#e8e4d4", r.box(4.6, 0.3, 5.3, 0.8))
    p["brass"] = oc.small(s, "bench brass", "#c29b42", 0.18)
    p["desk front"] = r = ot.block(s, "tier desk front", 9.6, 0.76, 50)
    r.fill("#755132")
    r.mottle(0.1, 0.6, 0.16)
    for k in range(8):
        r.raised(0.08 + 1.19 * k, 0.1, 1.15 + 1.19 * k, 0.66, 0.04, sunk=True)
    p["seats"] = r = ot.block(s, "row of seats", 9.8, 0.82, 56)
    r.fill("#1c2430")
    for k in range(14):
        r.fill("#314d69", r.box(0.04 + 0.7 * k, 0.06, 0.64 + 0.7 * k, 0.78))
        r.raised(0.12 + 0.7 * k, 0.3, 0.56 + 0.7 * k, 0.7, 0.04)
    p["seat top"] = r = ot.block(s, "seat cushions", 9.8, 0.62, 40)
    r.fill("#1c2430")
    for k in range(14):
        r.fill("#3a5878", r.box(0.04 + 0.7 * k, 0.05, 0.64 + 0.7 * k, 0.57))
    for x, c in ((2.3, "#f0eadc"), (6.5, "#c8b47a")):
        r.fill(c, r.box(x, 0.14, x + 0.4, 0.46))                                   # notes left on a seat
    p["case"] = r = ot.block(s, "display case base", 4.6, 1.1, 60)
    r.fill("#755132")
    for k in range(4):
        r.raised(0.1 + 1.12 * k, 0.12, 1.1 + 1.12 * k, 0.92, 0.05, sunk=True)
    p["specimens"] = r = ot.block(s, "display case", 4.5, 0.78, 80)
    r.fill("#48686c")
    r.fill("#755132", r.box(0, 0, 4.5, 0.08) + r.box(0, 0.72, 4.5, 0.78))
    for k in range(5):
        r.fill("#aeb5bc", r.box(1.11 * k, 0, 1.11 * k + 0.05, 0.78))
    r.fill("#e8dcc0", r.oval(0.55, 0.35, 0.22, 0.2) + r.box(0.47, 0.08, 0.63, 0.25))   # a skull, rocks, a model
    r.fill("#1c1a14", r.oval(0.48, 0.36, 0.05, 0.05) + r.oval(0.63, 0.36, 0.05, 0.05))
    r.fill("#8a5a8a", r.poly([(1.4, 0.08), (1.6, 0.55), (1.75, 0.3), (1.95, 0.45), (2.05, 0.08)]))
    r.fill("#c29b42", r.oval(2.75, 0.45, 0.2, 0.2) * (1 - r.oval(2.75, 0.45, 0.14, 0.14)) + r.box(2.72, 0.08, 2.78, 0.3))
    r.fill("#c85040", r.oval(3.7, 0.35, 0.14, 0.14))
    r.fill("#4060a8", r.oval(3.95, 0.5, 0.1, 0.1) + r.oval(3.45, 0.52, 0.1, 0.1))
    r.light(r.line(0.3, 0, 0.9, 0.78, 0.14, 0.1), "#e8f4f4", 0.35)
    p["case top"] = oc.small(s, "case glass", "#7a98a0", 0.12)
    return p


def outside(t, p, far):
    for way, edge, door in SIDES:
        half = E if way in ("south", "north") else S
        front = way == "south"
        t.face(way, -half, half, 0, FL, edge, p["plinth"]) if far else [t.face(way, a, b, 0, FL, edge, p["plinth"]) for a, b in ((-half, -6), (6, half))]
        wings = ("wing a", "wing b") if way in ("south", "west") else ("wing b", "wing a")
        for name, (a, b) in zip(wings, ((-half, -5.56), (5.56, half))):
            t.face(way, a, b, 0, TOP, edge, p[name], whole=True)
        t.face(way, -5.56, 5.56, 4.6, TOP, edge, p["mid"], -6, 6, 4.6)
        wall = p["porch s"] if front else p["porch"]
        if far:
            t.wall(way, edge, -6, 6, FL, 4.6, wall, Y0=FL)
            continue
        depth = 1.8
        oc.porch(t, way, edge, 6.0, 5.56, depth, FL, 4.6, wall, p["cheek"], p["under"], [(0.0, door, FL, FL + (2.8 if front else 2.6))])
        columns = (-5.4, -2.5, 2.5, 5.4) if way in ("south", "north") else (-5.4, -2.2, 2.2, 5.4)
        for u in columns:
            c = edge - oc.AHEAD[way] * 0.34
            t.box((u, (FL + 4.6) / 2, c) if way in ("south", "north") else (c, (FL + 4.6) / 2, u), (0.48, 4.6 - FL, 0.48), p["column"], sides="SNEW")
        oc.flight(t, p["tread"], p["riser"], way, 0.0, 12.0, edge, [(0, 0.18), (1.0, FL), (1.8, FL)])
        a, b = oc.span(way, 0.0, 1.8, edge)
        for face, u in zip(oc.INWARD[way], (-5.56, 5.56)):
            t.face(face, a, b, 0, FL, u, p["plinth"])
        at, back = sorted((edge - oc.AHEAD[way] * 1.8, edge - oc.AHEAD[way] * (1.8 + T)))
        cv.reveals(t, p["under"], "x" if way in ("south", "north") else "z", at, back, 0.0, door, FL, 2.8 if front else 2.6)
        for d in (-1, 1):                                                          # the doors stand open inward
            inward = edge - oc.AHEAD[way] * (1.8 + T + 0.6)
            if way in ("south", "north"):
                t.box((d * (door / 2 - 0.08), FL + 1.38, inward), (0.08, 2.72, 1.18), p["door"], sides="EW")
            else:
                t.box((inward, FL + 1.28, d * (door / 2 - 0.08)), (1.18, 2.52, 0.08), p["door"], sides="SN")
    t.face("south", -7.0, 7.0, 5.08, 6.03, S + 0.04, p["tablet"], whole=True, ground=False)
    t.face("west", -5.0, 5.0, 5.12, 5.98, W - 0.04, p["tablet"], whole=True, ground=False)
    if far:
        t.flat_up(W, E, N, S, TOP, p["roof"])
    else:
        oc.parapet(t, W, E, N, S, T, 0.12, 14.82, TOP + 0.24, p["roof"], p["lime"])
        oc.ring(t, p["lime"], W, E, N, S, TOP, TOP + 0.24, 0.12, under=None, top=False)
    t.box((0, 16.3, -8.0), (26.0, 3.0, 18.0), p["house"], sides="SNEW" if far else "SNEWU", per={"U": p["roof"]})
    for x in (-9.0, -3.0, 3.0, 9.0):
        t.box((x, 18.5, -8.0), (1.1, 1.6, 1.1), p["stack"], sides="SNEW" if far else "SNEWU", per={"U": p["stack top"]})


def inside(t, p):
    a, b, c, d = W + T, E - T, N + T, S - T
    deep, side = 2.24, 1.8 + T
    bites = [(-6, 6, S - side, 99), (-6, 6, -99, N + side)]
    for u, v, z0, z1 in oc.room_floor(-17.0, 17.0, -19.0, 19.0, []):
        t.flat_up(u, v, z0, z1, FL + 0.02, p["tile"])
    for x0, x1, z0, z1 in ((-19.0, -17.0, -19, 19), (17.0, 19.0, -19, 19)):
        t.flat_up(x0, x1, z0, z1, FL + 0.01, p["floor"])
    for x0, x1, z0, z1 in ((-19.0, 19.0, 19.0, d), (-19.0, 19.0, c, -19.0)):
        for u, v, q0, q1 in oc.room_floor(x0, x1, z0, z1, bites):
            t.flat_up(u, v, q0, q1, FL + 0.01, p["floor"])
    for u, v, z0, z1 in oc.room_floor(a, -19.0, -21.0, 21.0, [(-99, W + side, -6, 6)]):
        t.flat_up(u, v, z0, z1, FL + 0.01, p["floor"])
    for u, v, z0, z1 in oc.room_floor(19.0, b, -21.0, 21.0, [(E - side, 99, -6, 6)]):
        t.flat_up(u, v, z0, z1, FL + 0.01, p["floor"])
    for x0, x1, z0, z1 in ((-19.0, 19.0, c, d), (a, -19.0, -21.0, 21.0), (19.0, b, -21.0, 21.0)):
        t.flat_up(x0, x1, z0, z1, CEIL, p["ceiling"], down=True)

    def walls(way, at, lo, hi, r, holes=()):
        t.wall(way, at, lo, hi, FL, CEIL, r, holes, Y0=FL)
    # the outer walls, round the porches
    for way, edge, door in SIDES:
        inner = {"south": "north", "north": "south", "east": "west", "west": "east"}[way]
        reach, stop = (19.0, T) if way in ("south", "north") else (21.0, T)
        for lo, hi in ((-reach, -6.0), (6.0, reach)):
            walls(inner, edge - oc.AHEAD[way] * T, lo, hi, p["wall a"])
        high = 2.8 if way == "south" else 2.6
        walls(inner, edge - oc.AHEAD[way] * side, -6.0, 6.0, p["wall b"], [(0.0, door, FL, FL + high)])
        lo, hi = oc.span(way, T, side, edge)
        for face, u in zip(oc.INWARD[way], (6.0, -6.0)):
            walls(face, u, lo, hi, p["wall b"])
    # the closed laboratories in the corners
    for x, way in ((-19.0, "east"), (19.0, "west")):
        walls(way, x, c, -21.0, p["wall b"])
        walls(way, x, 21.0, d, p["wall b"])
    for x0, x1 in ((a, -19.0), (19.0, b)):
        walls("south", -21.0, x0, x1, p["wall b"])
        walls("north", 21.0, x0, x1, p["wall b"])
    # the demonstration hall
    doors = [(-14.0, 2.6, FL, FL + 2.5), (14.0, 2.6, FL, FL + 2.5)]
    walls("south", -18.37, -18.8, 18.8, p["board"], doors)
    walls("north", -18.63, -18.8, 18.8, p["board back"], doors)
    for x in (-14.0, 14.0):
        cv.reveals(t, p["under"], "x", -18.63, -18.37, x, 2.6, FL, 2.5)
    t.box((0, FL + 0.09, -14.8), (12.4, 0.18, 4.2), p["oak"], sides="SNEWU")
    t.box((0, FL + 0.62, -13.9), (8.4, 0.88, 1.15), p["bench"], sides="SNEW")
    t.box((0, FL + 1.09, -13.9), (8.6, 0.08, 1.28), p["slate"], sides="SNEWUD", per={"U": p["apparatus"]})
    for x in (-2.8, 0.0, 2.8):
        for way in ("south", "north"):
            t.face(way, x - 0.07, x + 0.07, FL + 1.13, FL + 1.51, -13.9, p["brass"], whole=True, ground=False)
    for x in (-1.7, 1.7):
        cv.strut(t, p["slate"], (x, FL + 1.1, -13.38), (x, FL + 1.99, -13.38), 0.05)
    cv.strut(t, p["slate"], (-1.7, FL + 1.99, -13.38), (1.7, FL + 1.99, -13.38), 0.05)
    for k in range(6):
        z, top = -7.2 + k * 2.4, FL + (k + 1) * 0.18
        t.flat_up(-13, 13, z - 1.2, z + 1.2, top, p["tile"])
        t.face("north", -13, 13, FL, top, z - 1.2, p["slate"], ground=False)
        for way, x in (("west", -13.0), ("east", 13.0)):
            t.face(way, z - 1.2, z + 1.2, FL, top, x, p["slate"], ground=False)
        for sx in (-1, 1):
            cx = sx * 7.1
            t.flat_up(cx - 4.9, cx + 4.9, z - 0.88, z - 0.42, top + 0.76, p["oak"])
            for way, at in (("north", z - 0.72), ("south", z - 0.58)):
                t.face(way, cx - 4.8, cx + 4.8, top, top + 0.72, at, p["desk front"], whole=True, ground=False)
            t.box((cx, top + 0.44, z + 0.3), (9.8, 0.82, 0.62), p["seats"], sides="SNEWU", per={"U": p["seat top"], "E": p["desk front"], "W": p["desk front"]})
    for k in range(5):                                                             # the aisle's steps down behind
        z, top = 6.15 + k * 0.32, FL + (5 - k) * 0.18
        t.flat_up(-1.7, 1.7, z - 0.16, z + 0.16, top, p["floor"])
        t.face("south", -1.7, 1.7, top - 0.18, top, z + 0.16, p["slate"], ground=False)
        for way, x in (("west", -1.7), ("east", 1.7)):
            t.face(way, z - 0.16, z + 0.16, FL, top, x, p["slate"], ground=False)
    t.face("south", -13.0, -1.7, FL, FL + 1.08, 6.0, p["slate"], ground=False)    # behind the top row
    t.face("south", 1.7, 13.0, FL, FL + 1.08, 6.0, p["slate"], ground=False)
    for x in (-9.5, 9.5):
        t.box((x, FL + 0.55, 29.5), (4.6, 1.1, 1.1), p["case"], sides="SNEW")
        t.box((x, FL + 1.48, 29.5), (4.5, 0.78, 1.0), p["specimens"], sides="SNEWU", per={"U": p["case top"]})


def model(t, p, st, far):
    outside(t, p, far)
    if far:
        return
    t.inside()
    inside(t, p)


ot.build(__file__, "oxgate_science_hall", {"": {"seed": 41}}, paint, model,
         "Oxgate University's science hall, painted: buff brick with limestone courses and long lit laboratory windows, "
         "four porches with blank tablets, the rooftop fume house and stacks, and the walkable atrium and demonstration "
         "hall with its bench, board, tiered rows and specimen cases.")
