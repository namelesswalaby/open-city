"""Oxgate's 1924 Brick Civic Gymnasium and Community Rec Hall, painted.

Run with:  python3 art/build.py oxgate_rec_hall_painted
Today's shape and solid (art/oxgate_rec_hall.py), on art/lib/oc_campus.py. Georgian-Revival red brick and Indiana
limestone with alternating corner quoins, tall keystoned gymnasium windows, four-column stone pediment portico with
blank frieze tablet, hipped dark-slate roof crowned by an octagonal white and verdigris-copper cupola lantern, front
planters, bike rack, blank schedule kiosk, and walkable maple basketball court with bleachers, hoops, and check-in desk.
"""
import math
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np

import oc_campus as oc
import oc_painter as op
import oc_public as cv
import oc_shape as sh
import oc_trade as ot

MX0, MX1 = -10.60, 10.60
MZ0, MZ1 = -6.80, 6.80
WT = 0.40
PLINTH_H = 1.05
EAVE_Y = 8.10
PZ1 = 9.05
WHITE = "#f2efe6"


def rec_bricks(r):
    cv.bricks(r, "#8f3c2c", oc.MORTAR, course=0.16, length=0.48)


def gym_window(r, cx, cy, w=2.00, h=3.80, seed=0.0, day=False):
    x0, x1, y0, y1 = cx - w / 2, cx + w / 2, cy - h / 2, cy + h / 2
    r.fill(oc.LIME, r.box(x0 - 0.14, y1, x1 + 0.14, y1 + 0.20))
    r.fill("#e6dfd0", r.box(cx - 0.16, y1 - 0.02, cx + 0.16, y1 + 0.30))          # proud keystone
    r.shade(r.box(x0 - 0.13, y1 - 0.05, x1 + 0.13, y1), "#2c1a12", 0.38)
    r.fill(WHITE, r.box(x0, y0, x1, y1))
    pw = (w - 0.14) / 3
    for i in range(3):
        a, b = x0 + 0.07 + i * pw + 0.02, x0 + 0.07 + (i + 1) * pw - 0.02
        op.pane(r, a, y0 + 0.08, b, y1 - 0.08, seed_x=seed + i * 1.3, warm=0.68, lights=not day)
        if day:
            r.light(r.box(a, y0 + 0.08, b, y1 - 0.08), "#dcebf5", 0.52)
    for dy in (-h * 0.28, 0.0, h * 0.28):
        r.fill(WHITE, r.box(x0 + 0.04, cy + dy - 0.025, x1 - 0.04, cy + dy + 0.025))
    r.fill("#e4ddd0", r.box(x0 - 0.15, y0 - 0.16, x1 + 0.15, y0))
    r.shade(r.box(x0 - 0.13, y0 - 0.32, x1 + 0.13, y0 - 0.16), "#2f1e14", 0.44)


def wall_shell(r, wide):
    rec_bricks(r)
    r.fill(oc.LIME, r.box(0, 0, wide, PLINTH_H))
    cv.ashlar(r.cut(0, 0, wide, PLINTH_H, "plinth ashlar"), oc.LIME, oc.JOINT, 1.0, 0.38)
    cv.band(r, PLINTH_H - 0.04, PLINTH_H + 0.12, "#b5ad9c")
    r.fill(oc.LIME, r.box(0, EAVE_Y - 0.28, wide, EAVE_Y))
    r.shade(r.box(0, EAVE_Y - 0.48, wide, EAVE_Y - 0.28), "#2c1810", 0.38)
    for u in (0.34, wide - 0.34):
        oc.quoin_column(r, u, PLINTH_H + 0.14, EAVE_Y - 0.34, (0.34, 0.22))


def paint(s, st):
    p = {}

    # Front (+Z) 21.20 m wall: open 2.70 x 2.84 m doorway + 4 keystoned gym windows
    r = p["front"] = ot.block(s, "front wall", 21.20, EAVE_Y, 26)
    wall_shell(r, 21.20)
    for k, wx in enumerate((-7.90, -5.05, 5.05, 7.90)):
        gym_window(r, 10.60 + wx, 4.45, 2.00, 3.80, seed=10 + k * 4)
    r.fill(oc.LIME, r.box(10.60 - 1.62, 0.0, 10.60 + 1.62, 3.16))
    r.fill("#1d140f", r.box(10.60 - 1.35, 0.0, 10.60 + 1.35, 2.84))
    r.shade(r.box(10.60 - 3.60, 4.60, 10.60 + 3.60, 5.55), "#241912", 0.36)
    cv.weather(r, 5, 0.38)

    # Rear (-Z) 21.20 m wall: open 2.20 x 2.54 m park exit + 4 tall windows + upper center window
    r = p["back"] = ot.block(s, "rear wall", 21.20, EAVE_Y, 24)
    wall_shell(r, 21.20)
    for k, wx in enumerate((-7.90, -5.05, 5.05, 7.90)):
        gym_window(r, 10.60 - wx, 4.45, 2.00, 3.80, seed=40 + k * 4)
    gym_window(r, 10.60, 5.20, 2.10, 2.55, seed=65)
    r.fill(oc.LIME, r.box(10.60 - 1.34, 0.0, 10.60 + 1.34, 2.82))
    r.fill("#1d140f", r.box(10.60 - 1.10, 0.0, 10.60 + 1.10, 2.54))
    cv.weather(r, 5, 0.40)

    # West & East 13.60 m side walls (3 tall keystoned gym windows each)
    for tag, seed_off in (("west", 85), ("east", 115)):
        r = p[tag] = ot.block(s, tag + " wall", 13.60, EAVE_Y, 24)
        wall_shell(r, 13.60)
        for k, wz in enumerate((-3.60, 0.0, 3.60)):
            gym_window(r, 6.80 + wz, 4.55, 2.10, 3.60, seed=seed_off + k * 5)
        cv.weather(r, 4, 0.38)

    # Limestone portico, pediment, blank tablets, slate roof, cupola lantern & plaza props
    p["lime"] = oc.coping(s, oc.LIME)
    p["dark stone"] = oc.coping(s, "#a69e8e")
    p["column"] = oc.column_skin(s, 4.54, 0.46)
    p["under"] = oc.small(s, "shaded stone", "#9c9484")

    r = p["pediment"] = ot.block(s, "portico pediment", 7.10, 1.36, 36)
    cv.ashlar(r, oc.LIME, oc.JOINT, 0.9, 0.36)
    r.fill("#e6dfd0", r.oval(3.55, 0.56, 0.32, 0.32))
    r.shade(r.line(0, 0, 3.55, 1.30, 0.10) + r.line(3.55, 1.30, 7.10, 0, 0.10), "#4a4030", 0.4)

    r = p["tablet"] = ot.block(s, "blank portico tablet", 4.82, 0.66, 48)
    r.fill("#a69e8e")
    r.fill("#f2ede0", r.box(0.14, 0.08, 4.68, 0.58))
    r.raised(0.14, 0.08, 4.68, 0.58, 0.05, sunk=True)

    r = p["soffit"] = ot.block(s, "portico soffit", 7.0, 2.35, 22)
    r.fill("#bfb7a4")
    r.mottle(0.9, 0.7, 0.08)
    r.raised(0.4, 0.3, 6.6, 2.05, 0.08, sunk=True)

    p["slate"] = oc.slate_roof(s, w=22.4, h=7.5, px=18)
    p["roof"] = oc.flat_roof(s, "#363b42")

    # Cupola pedestal, glowing octagonal lantern drum & verdigris-copper dome
    r = p["cupola base"] = ot.block(s, "cupola base", 2.40, 0.76, 42)
    r.fill(WHITE)
    r.mottle(0.5, 0.3, 0.06)
    r.raised(0.16, 0.12, 2.24, 0.62, 0.04, sunk=True)

    r = p["lantern"] = ot.strip(s, "cupola lantern", 6.16, 0.84, 48)              # 8 faces, 0.77 m each
    r.fill(WHITE)
    for k in range(8):
        u0 = k * 0.77
        r.fill("#3c4854", r.box(u0 + 0.11, 0.08, u0 + 0.66, 0.74))
        r.fill("#ffefc0", r.box(u0 + 0.15, 0.12, u0 + 0.62, 0.68))
        op.glows(r, u0 + 0.15, 0.12, u0 + 0.62, 0.68)
        r.fill(WHITE, r.box(u0 + 0.37, 0.10, u0 + 0.40, 0.72) + r.box(u0 + 0.13, 0.40, u0 + 0.64, 0.43))

    r = p["copper"] = ot.block(s, "copper dome", 2.4, 2.4, 34)
    r.fill("#4c8274")
    r.mottle(0.6, 0.6, 0.14, warm=False)
    for k in range(8):
        ang = k * math.pi / 4
        r.shade(r.line(1.2, 1.2, 1.2 + 1.15 * math.cos(ang), 1.2 + 1.15 * math.sin(ang), 0.05), "#26473e", 0.45)
    p["gold"] = oc.small(s, "weathervane gold", "#cfa444", 0.12)
    p["bronze"] = oc.small(s, "lamp bronze", "#2b251f", 0.1)
    r = p["globe"] = ot.block(s, "lamp globe", 0.3, 0.3, 64)
    r.fill("#fff0c2")
    op.glows(r, 0.03, 0.03, 0.27, 0.27)

    # Plaza apron, boxwood planters, bike rack & blank community schedule kiosk
    r = p["apron"] = ot.strip(s, "plaza apron", 6.0, 6.0, 20)
    r.fill("#868279")
    r.mottle(1.2, 1.2, 0.10)
    for k in range(4):
        r.shade(r.box(1.5 * k, 0, 1.5 * k + 0.035, 6.0) + r.box(0, 1.5 * k, 6.0, 1.5 * k + 0.035), "#4c4942", 0.38)

    r = p["hedge"] = ot.block(s, "boxwood hedge", 1.0, 0.8, 40)
    r.fill("#2d5731")
    r.mottle(0.14, 0.14, 0.18, warm=False)
    r.shade(1 - op.ramp(r.Y, 0.0, 0.35), "#162e18", 0.4)

    p["iron"] = oc.small(s, "wrought iron", "#23262b", 0.1)
    p["kiosk post"] = r = ot.block(s, "kiosk brick", 0.40, 2.10, 40)
    rec_bricks(r)
    r = p["kiosk board"] = ot.block(s, "blank kiosk board", 1.62, 1.02, 48)
    r.fill("#9c9484")
    r.fill("#f2ede0", r.box(0.09, 0.08, 1.53, 0.94))
    r.raised(0.09, 0.08, 1.53, 0.94, 0.04, sunk=True)

    # ---- inside: Walkable Maple Basketball Court, Bleachers, Hoops & Check-In Desk
    r = p["court"] = ot.block(s, "maple court", 20.40, 12.80, 26)
    r.fill("#c89a58")
    r.mottle(2.6, 0.15, 0.14)
    for k in range(48):
        r.shade(r.box(0, 0.266 * k, 20.40, 0.266 * k + 0.02), "#865d2c", 0.24)
    cx, cz = 10.20, 6.40
    x0, x1, z0, z1 = cx - 9.10, cx + 9.10, cz - 5.10, cz + 5.10
    Green, Line = "#22593a", "#f0eadc"
    lw = 0.11
    r.fill(Green, r.box(x0, cz - 1.60, x0 + 3.80, cz + 1.60) + r.box(x1 - 3.80, cz - 1.60, x1, cz + 1.60))
    r.fill(Green, r.oval(cx, cz, 1.65, 1.65))
    r.fill(Line, r.box(x0, z0, x1, z0 + lw) + r.box(x0, z1 - lw, x1, z1) +
           r.box(x0, z0, x0 + lw, z1) + r.box(x1 - lw, z0, x1, z1) + r.box(cx - lw / 2, z0, cx + lw / 2, z1))
    r.fill(Line, r.oval(cx, cz, 1.72, 1.72) * (1 - r.oval(cx, cz, 1.60, 1.60)))
    for kx, sgn in ((x0 + 3.80, 1), (x1 - 3.80, -1)):
        r.fill(Line, r.box(kx - lw / 2, cz - 1.60, kx + lw / 2, cz + 1.60))
        r.fill(Line, r.oval(kx, cz, 1.60, 1.60) * (1 - r.oval(kx, cz, 1.49, 1.49)))
        bx = x0 + 1.15 if sgn > 0 else x1 - 1.15
        arc = r.oval(bx, cz, 4.45, 4.45) * (1 - r.oval(bx, cz, 4.34, 4.34)) * r.box(x0, z0 + 0.55, x1, z1 - 0.55)
        arc = arc * (r.X >= bx if sgn > 0 else r.X <= bx)
        r.fill(Line, arc)

    r = p["in fb"] = ot.block(s, "gym wall fb", 20.40, 8.00, 22)
    cv.room(r, "#e9e2d2", "#a98c63", 1.55, "#5c4024")
    for wx in (-7.90, -5.05, 5.05, 7.90):
        gym_window(r, 10.20 + wx, 4.40, 2.00, 3.80, day=True)
    r.fill("#f2ede0", r.oval(10.20, 6.85, 0.36, 0.36))                             # gym wall clock
    r.fill("#1d2024", r.line(10.20, 6.85, 10.20, 7.08, 0.035) + r.line(10.20, 6.85, 10.42, 6.85, 0.03))

    r = p["in side"] = ot.block(s, "gym wall side", 12.80, 8.00, 24)
    cv.room(r, "#e9e2d2", "#a98c63", 1.55, "#5c4024")
    for wz in (-3.60, 0.0, 3.60):
        gym_window(r, 6.40 + wz, 4.50, 2.10, 3.60, day=True)
    # Padded forest-green baseline safety mats under the basketball hoop
    for k in range(4):
        mx = 6.40 - 1.52 + 0.78 * k
        r.fill("#225038", r.box(mx, 0.16, mx + 0.70, 2.05))
        r.raised(mx, 0.16, mx + 0.70, 2.05, 0.04, lit="#377354", dark="#143322")

    r = p["gym ceil"] = ot.strip(s, "gym ceiling", 7.0, 6.4, 18)
    r.fill("#ded8c8")
    r.mottle(1.5, 1.5, 0.07)
    r.fill("#5c4024", r.box(0, 0, 0.32, 6.4))
    for k in range(8):
        r.shade(r.box(0.32, 0.8 * k, 7.0, 0.8 * k + 0.03), "#827a6a", 0.32)

    p["oak"] = oc.oak(s, "bleacher oak", "#7a5430")
    r = p["desk"] = ot.block(s, "check-in desk", 2.20, 0.94, 48)
    r.fill("#7a5430")
    r.mottle(0.12, 0.6, 0.16)
    for k in range(3):
        r.raised(0.12 + 0.68 * k, 0.12, 0.70 + 0.68 * k, 0.80, 0.04, sunk=True)
    r = p["desk top"] = ot.block(s, "check-in top", 2.32, 0.86, 48)
    r.fill(oc.LIME)
    r.mottle(0.5, 0.4, 0.08)
    r.fill("#e8e2d2", r.box(0.45, 0.20, 1.05, 0.62))                               # sign-in clipboard & basketball
    r.fill("#c85824", r.oval(1.75, 0.44, 0.16, 0.16))

    r = p["backboard"] = ot.block(s, "hoop backboard", 1.82, 1.12, 48)
    r.fill("#41596c")
    r.fill(WHITE, r.box(0, 0, 1.82, 0.07) + r.box(0, 1.05, 1.82, 1.12) +
           r.box(0, 0, 0.07, 1.12) + r.box(1.75, 0, 1.82, 1.12))
    r.fill(WHITE, r.box(0.61, 0.18, 1.21, 0.24) + r.box(0.61, 0.62, 1.21, 0.68) +
           r.box(0.61, 0.18, 0.67, 0.68) + r.box(1.15, 0.18, 1.21, 0.68))
    p["rim"] = oc.small(s, "orange rim", "#db4e1f", 0.08)
    return p


def outside(t, p, far):
    # Civic plaza apron
    t.flat_up(-11.40, 11.40, -7.90, 9.70, 0.02, p["apron"])

    # Main Georgian-Revival red-brick & limestone shell
    f_hole = () if far else [(0.0, 2.70, 0.04, 2.84)]
    b_hole = () if far else [(0.0, 2.20, 0.04, 2.54)]
    t.wall("south", MZ1, MX0, MX1, 0.0, EAVE_Y, p["front"], f_hole)
    t.wall("north", MZ0, MX0, MX1, 0.0, EAVE_Y, p["back"], b_hole)
    t.face("west", MZ0, MZ1, 0.0, EAVE_Y, MX0, p["west"], whole=True)
    t.face("east", MZ0, MZ1, 0.0, EAVE_Y, MX1, p["east"], whole=True)

    if not far:
        oc.ring(t, p["lime"], MX0, MX1, MZ0, MZ1, EAVE_Y - 0.10, EAVE_Y + 0.16, 0.28, under=p["under"], top=False)

    # Four-column Indiana-limestone front pediment portico (+Z = 6.80..9.05)
    if not far:
        t.box((0.0, 0.05, 7.92), (7.10, 0.08, 2.35), p["lime"], sides="SEWU")
    for px in (-3.05, -1.55, 1.55, 3.05):
        if far:
            t.box((px, 2.34, PZ1 - 0.30), (0.46, 4.50, 0.46), p["column"], sides="SEW")
        else:
            cv.column(t, p["column"], p["dark stone"], px, PZ1 - 0.30, 0.09, 4.58, rad=0.22, sides=8)
    if not far:
        for lx in (-3.05, 3.05):
            t.box((lx, 2.55, PZ1 + 0.04), (0.14, 0.12, 0.22), p["bronze"], sides="SNEWU")
            t.box((lx, 2.74, PZ1 + 0.14), (0.24, 0.26, 0.24), p["globe"], sides="SNEWU")

    t.box((0.0, 4.98, 7.92), (7.00, 0.80, 2.35), p["lime"],
          sides="SEW" if far else "SEWD", per={"D": p["soffit"]})
    if not far:
        t.face("south", -2.41, 2.41, 4.65, 5.31, PZ1 + 0.11, p["tablet"], whole=True, ground=False)
    sh.shape(t, p["pediment"], [(-3.55, 5.38, PZ1), (3.55, 5.38, PZ1), (0.0, 6.74, PZ1)],
             [(0, 0), (7.10, 0), (3.55, 1.36)])
    sh.shape(t, p["slate"], [(-3.72, 5.34, MZ1), (-3.72, 5.34, PZ1 + 0.14), (0.0, 6.84, PZ1 + 0.14), (0.0, 6.84, MZ1)],
             [(0, 0), (2.4, 0), (2.4, 4.0), (0, 4.0)])
    sh.shape(t, p["slate"], [(3.72, 5.34, PZ1 + 0.14), (3.72, 5.34, MZ1), (0.0, 6.84, MZ1), (0.0, 6.84, PZ1 + 0.14)],
             [(0, 0), (2.4, 0), (2.4, 4.0), (0, 4.0)])

    # Sweeping hipped dark-slate roof (8.10/8.16 -> 10.25 m)
    y_hip = EAVE_Y if far else (EAVE_Y + 0.16)
    o = 0.28 if far else 0.52
    x0, x1, z0, z1 = MX0 - o, MX1 + o, MZ0 - o, MZ1 + o
    tx0, tx1, tz0, tz1 = -5.80, 5.80, -1.40, 1.40
    for pts, wide, top in (
        ([(x0, y_hip, z1), (x1, y_hip, z1), (tx1, 10.25, tz1), (tx0, 10.25, tz1)], x1 - x0, tx1 - tx0),
        ([(x1, y_hip, z0), (x0, y_hip, z0), (tx0, 10.25, tz0), (tx1, 10.25, tz0)], x1 - x0, tx1 - tx0),
        ([(x1, y_hip, z1), (x1, y_hip, z0), (tx1, 10.25, tz0), (tx1, 10.25, tz1)], z1 - z0, tz1 - tz0),
        ([(x0, y_hip, z0), (x0, y_hip, z1), (tx0, 10.25, tz1), (tx0, 10.25, tz0)], z1 - z0, tz1 - tz0),
    ):
        a = (wide - top) / 2
        sh.shape(t, p["slate"], pts, [(0, 0), (wide, 0), (wide - a, 6.8), (a, 6.8)])
    t.flat_up(tx0, tx1, tz0, tz1, 10.25, p["roof"])

    # Central white & verdigris-copper octagonal Georgian cupola lantern (10.16 .. 12.67 m)
    t.box((0.0, 10.52, 0.0), (2.40, 0.72, 2.40), p["cupola base"], sides="SNEWU", per={"U": p["dark stone"]})
    n_cup = 4 if far else 8
    turn_cup = math.pi / 4 if far else math.pi / 8
    sh.round_wall(t, p["lantern"], 0.0, 0.0, 0.98, 10.88, 11.72, n_cup, turn=turn_cup)
    sh.cap(t, p["copper"], 0.0, 0.0, 1.18, 11.72, n_cup, peak=0.68, turn=turn_cup)
    if not far:
        cv.strut(t, p["gold"], (0.0, 12.38, 0.0), (0.0, 12.68, 0.0), 0.06)

    # Front plaza planters, west bike rack & east blank community schedule kiosk
    KX, KZ = 7.90, MZ1 + 1.65
    if far:
        t.box((KX, 1.10, KZ), (1.76, 2.16, 0.24), p["kiosk board"], sides="SNU", per={"U": p["lime"]})
        return

    for px in (-4.45, 4.45):
        t.box((px, 0.38, MZ1 + 1.05), (1.12, 0.72, 0.92), p["lime"], sides="SNEWU")
        t.box((px, 0.88, MZ1 + 1.05), (0.96, 0.44, 0.76), p["hedge"], sides="SNEWU")
    # West 5-loop steel bike rack
    t.box((-7.80, 0.05, MZ1 + 1.55), (2.80, 0.05, 0.60), p["iron"], sides="SNEWU")
    for bx in (-8.80, -8.30, -7.80, -7.30, -6.80):
        t.box((bx, 0.44, MZ1 + 1.55), (0.05, 0.74, 0.56), p["iron"], sides="EWU")
    # East brick-and-stone schedule kiosk
    for dx in (-0.78, 0.78):
        t.box((KX + dx, 1.06, KZ), (0.20, 2.08, 0.20), p["kiosk post"], sides="SNEW")
    t.box((KX, 1.48, KZ), (1.62, 1.02, 0.14), p["dark stone"], sides="SNEW",
          per={"S": p["kiosk board"], "N": p["kiosk board"]})
    t.box((KX, 2.08, KZ), (1.96, 0.14, 0.42), p["lime"], sides="SNEWUD")

    # Doorway reveals & thresholds
    cv.reveals(t, p["lime"], "x", MZ1 - WT, MZ1, 0.0, 2.70, 0.04, 2.80)
    cv.reveals(t, p["lime"], "x", MZ0, MZ0 + WT, 0.0, 2.20, 0.04, 2.50)


def inside(t, p):
    w_in, e_in, n_in, s_in = MX0 + WT, MX1 - WT, MZ0 + WT, MZ1 - WT

    # Walkable maple basketball court with green key lanes & center circle
    t.flat_up(w_in, e_in, n_in, s_in, 0.052, p["court"], whole=True)
    t.flat_up(w_in, e_in, n_in, s_in, 8.05, p["gym ceil"], down=True)

    # Inner gymnasium walls
    t.wall("north", s_in, w_in, e_in, 0.05, 8.05, p["in fb"], [(0.0, 2.70, 0.05, 2.84)], Y0=0.05)
    t.wall("south", n_in, w_in, e_in, 0.05, 8.05, p["in fb"], [(0.0, 2.20, 0.05, 2.54)], Y0=0.05)
    t.face("east", n_in, s_in, 0.05, 8.05, w_in, p["in side"], whole=True)
    t.face("west", n_in, s_in, 0.05, 8.05, e_in, p["in side"], whole=True)

    # Twin suspended glass-backboard hoops with orange rims
    for x_wall, sgn in ((w_in, 1.0), (e_in, -1.0)):
        bx = x_wall + sgn * 1.15
        t.box((x_wall + sgn * 0.58, 3.55, 0.0), (1.14, 0.12, 0.12), p["iron"], sides="SNEWUD")
        t.box((bx, 3.55, 0.0), (0.08, 1.12, 1.82), p["cupola base"], sides="SNWU" if sgn < 0 else "SNEU")
        t.face("east" if sgn > 0 else "west", -0.91, 0.91, 2.99, 4.11, bx + sgn * 0.045, p["backboard"], whole=True, ground=False)
        t.box((bx + sgn * 0.32, 3.07, 0.0), (0.48, 0.06, 0.48), p["rim"], sides="SNEWU")

    # Two 3-tier varnished oak spectator bleachers along north wall
    cz = n_in + 0.45
    for cx in (-5.60, 5.60):
        for i in range(3):
            by = 0.42 + i * 0.44
            bz = cz + (2 - i) * 0.56
            t.box((cx, by, bz), (5.80, 0.10, 0.48), p["oak"], sides="SNEWU")
            for dx in (-2.55, 0.0, 2.55):
                t.box((cx + dx, by * 0.5, bz), (0.12, by - 0.05, 0.38), p["iron"], sides="EW")

    # Front lobby oak check-in desk (east of front entrance, clear of doorway)
    t.box((3.25, 0.50, s_in - 0.85), (2.20, 0.94, 0.76), p["desk"], sides="SNEW",
          per={"E": p["oak"], "W": p["oak"]})
    t.box((3.25, 1.00, s_in - 0.85), (2.32, 0.07, 0.86), p["lime"], sides="SNEWU", per={"U": p["desk top"]})

    # Six warm hanging gym high-bay lamps
    for lx in (-5.80, 0.0, 5.80):
        for lz in (-2.40, 2.40):
            cv.strut(t, p["iron"], (lx, 6.32, lz), (lx, 8.05, lz), 0.04)
            t.box((lx, 6.26, lz), (0.56, 0.14, 0.56), p["cupola base"], sides="SNEWU")
            t.box((lx, 6.08, lz), (0.28, 0.24, 0.28), p["globe"], sides="SNEWD")


def model(t, p, st, far):
    outside(t, p, far)
    if far:
        return
    t.inside()
    inside(t, p)


ot.build(__file__, "oxgate_rec_hall", {"": {"seed": 93}}, paint, model,
         "1924 Oxgate Brick Civic Gymnasium and Community Rec Hall, painted: Georgian-Revival red brick and limestone "
         "with corner quoins, keystoned gym windows, four-column pediment portico with blank tablet, hipped slate roof "
         "and octagonal white-and-copper cupola lantern, front planters, bike rack, blank schedule kiosk, and walkable "
         "maple basketball court with hoops, oak bleachers, check-in desk, and hanging high-bay lamps.")
