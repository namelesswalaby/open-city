"""Oxgate University's Collegiate Fieldhouse, painted.

Run with:  python3 art/build.py oxgate_fieldhouse_painted
Today's shape and solid (art/oxgate_fieldhouse.py), on art/lib/oc_campus.py. Collegiate red brick arena with dark-brick
pilasters, tall mullioned clerestory windows, blank Station Street frieze tablet, five-segment barrel-vaulted roof, and
walkable maple basketball court, cantilevered hoops, four-tier north bleachers, west locker room, and east stadium tunnel.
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

W, E = -45.00, 45.00
N, S = -19.50, 19.50
T = 0.44
FL = 0.08
EAVE_Y = 10.60
CY = 1.50

ROOF_PROF = ((-19.80, 10.73), (-11.50, 14.73), (-4.50, 16.78), (4.50, 16.78), (11.50, 14.73), (19.80, 10.73))
END_PROF = ((-19.50, 10.87), (-11.50, 14.73), (-4.50, 16.78), (4.50, 16.78), (11.50, 14.73), (19.50, 10.87))


def arena_bricks(r):
    cv.bricks(r, "#8c4235", oc.MORTAR, course=0.16, length=0.50)


def pilaster(r, cx, y0, y1, w=0.90):
    r.fill("#6c3127", r.box(cx - w / 2, y0, cx + w / 2, y1))
    r.mottle(1.2, 2.5, 0.05)
    r.shade(r.box(cx + w / 2, y0, cx + w / 2 + 0.14, y1), "#281410", 0.38)
    r.light(r.box(cx - w / 2, y0, cx - w / 2 + 0.07, y1), alpha=0.22)
    r.fill(oc.LIME, r.box(cx - w / 2 - 0.06, y1 - 0.28, cx + w / 2 + 0.06, y1))


def clerestory_window(r, cx, y0, y1, w=4.40, cols=4, rows=3, seed=0.0, day=False):
    x0, x1 = cx - w / 2, cx + w / 2
    r.fill("#e4ddd0", r.box(x0 - 0.15, y1, x1 + 0.15, y1 + 0.22))
    r.shade(r.box(x0 - 0.14, y1 - 0.06, x1 + 0.14, y1), "#241812", 0.38)
    r.fill("#434b53", r.box(x0, y0, x1, y1))
    pw = (w - 0.12) / cols
    for i in range(cols):
        a = x0 + 0.06 + i * pw + 0.03
        b = x0 + 0.06 + (i + 1) * pw - 0.03
        op.pane(r, a, y0 + 0.08, b, y1 - 0.08, seed_x=seed + i * 1.4, warm=0.55, lights=not day)
        if day:
            r.light(r.box(a, y0 + 0.08, b, y1 - 0.08), "#dcebf5", 0.52)
    for k in range(1, rows):
        gy = y0 + k * (y1 - y0) / rows
        r.fill("#434b53", r.box(x0, gy - 0.035, x1, gy + 0.035))
    r.fill("#e4ddd0", r.box(x0 - 0.15, y0 - 0.18, x1 + 0.15, y0))
    r.shade(r.box(x0 - 0.13, y0 - 0.34, x1 + 0.13, y0 - 0.18), "#2c1c14", 0.44)


def paint(s, st):
    p = {}
    dice = np.random.default_rng(st["seed"] + 9)

    def wing_block(name, seed_off, mirror=False):
        r = ot.block(s, name, 35.2, EAVE_Y, 21)
        arena_bricks(r)
        r.fill(oc.LDARK, r.box(0, 0, 35.2, 0.72))
        cv.band(r, 0.68, 0.88, oc.LIME)
        p_xs = (0.5, 12.0, 20.0, 27.8, 35.2) if not mirror else (0.0, 7.4, 15.2, 23.2, 34.7)
        w_xs = (8.0, 16.0, 24.0, 31.5) if not mirror else (3.7, 11.2, 19.2, 27.2)
        for px in p_xs:
            pilaster(r, px, 0.88, EAVE_Y - 0.34)
        for k, wx in enumerate(w_xs):
            clerestory_window(r, wx, 4.60, 9.50, 4.40, cols=4, rows=3, seed=seed_off + k * 5)
        cv.band(r, 4.10, 4.30, oc.LIME)
        r.fill(oc.LIME, r.box(0, EAVE_Y - 0.34, 35.2, EAVE_Y))
        r.shade(r.box(0, EAVE_Y - 0.56, 35.2, EAVE_Y - 0.34), "#2a1812", 0.38)
        cv.weather(r, 7, 0.40)
        return r

    p["wing l"] = wing_block("arena wing left", 11, mirror=False)
    p["wing r"] = wing_block("arena wing right", 43, mirror=True)

    # Central 19.6 m South Station Street entry bay (twin 3.20 x 2.80 m spectator portals + upper clerestories)
    r = p["south mid"] = ot.block(s, "south portal bay", 19.6, EAVE_Y, 24)
    arena_bricks(r)
    r.fill(oc.LDARK, r.box(0, 0, 19.6, 0.72))
    cv.band(r, 0.68, 0.88, oc.LIME)
    r.fill(oc.LIME, r.box(9.8 - 8.80, 0.0, 9.8 + 8.80, 3.85))
    cv.ashlar(r.cut(9.8 - 8.80, 0.0, 9.8 + 8.80, 3.85, "south portal stone"), oc.LIME, oc.JOINT, 1.1, 0.45)
    for px in (9.8 - 8.50, 9.8, 9.8 + 8.50):
        r.raised(px - 0.38, 0.08, px + 0.38, 3.65, 0.06)
    r.shade(r.box(9.8 - 8.85, 3.40, 9.8 + 8.85, 3.65), "#3b3226", 0.4)
    for dx in (9.8 - 6.00, 9.8 + 6.00):
        r.fill("#1d1612", r.box(dx - 1.60, FL, dx + 1.60, FL + 2.80))
        for side in (-1, 1):
            lx = dx + side * 2.02
            r.fill(oc.BRONZE, r.box(lx - 0.14, 2.05, lx + 0.14, 2.62))
            r.fill("#fff0be", r.box(lx - 0.09, 2.13, lx + 0.09, 2.53))
            op.glows(r, lx - 0.09, 2.13, lx + 0.09, 2.53)
    for wx in (9.8 - 4.50, 9.8 + 4.50):
        clerestory_window(r, wx, 6.10, 9.50, 6.20, cols=5, rows=2, seed=75 + wx)
    r.fill(oc.LIME, r.box(0, EAVE_Y - 0.34, 19.6, EAVE_Y))
    cv.weather(r, 4, 0.35)

    # Blank 16.00 x 1.10 m Station Street frieze tablet (`sign_panel`)
    r = p["tablet"] = ot.block(s, "blank fieldhouse tablet", 16.00, 1.10, 36)
    r.fill(oc.LIME)
    r.fill("#eee8d8", r.box(0.45, 0.14, 15.55, 0.96))
    r.raised(0.45, 0.14, 15.55, 0.96, 0.07, sunk=True)
    for u in (0.22, 15.78):
        r.fill(oc.LDARK, r.oval(u, 0.55, 0.14, 0.14))
    r.mottle(1.5, 0.5, 0.07)

    # Central 19.6 m North exit bay (central 2.40 x 2.55 m door + two 4.4 m clerestories)
    r = p["north mid"] = ot.block(s, "north exit bay", 19.6, EAVE_Y, 22)
    arena_bricks(r)
    r.fill(oc.LDARK, r.box(0, 0, 19.6, 0.72))
    cv.band(r, 0.68, 0.88, oc.LIME)
    cv.band(r, 4.10, 4.30, oc.LIME)
    r.fill(oc.LIME, r.box(9.8 - 1.52, FL, 9.8 + 1.52, FL + 2.86))
    r.fill("#1d1612", r.box(9.8 - 1.20, FL, 9.8 + 1.20, FL + 2.55))
    for wx in (9.8 - 5.50, 9.8 + 5.50):
        clerestory_window(r, wx, 4.60, 9.50, 4.40, cols=4, rows=3, seed=115 + wx)
    r.fill(oc.LIME, r.box(0, EAVE_Y - 0.34, 19.6, EAVE_Y))
    cv.weather(r, 4, 0.38)

    # West (closed) & East (open 2.40 x 2.55 m Stadium athlete door) 39.0 m end walls
    for tag, has_door, seed_off in (("end w", False, 155), ("end e", True, 195)):
        r = p[tag] = ot.block(s, tag, 39.0, EAVE_Y, 21)
        arena_bricks(r)
        r.fill(oc.LDARK, r.box(0, 0, 39.0, 0.72))
        cv.band(r, 0.68, 0.88, oc.LIME)
        cv.band(r, 4.10, 4.30, oc.LIME)
        for px in (0.45, 11.2, 19.5, 27.8, 38.55):
            if not (has_door and abs(px - 19.5) < 1.0):
                pilaster(r, px, 0.88, EAVE_Y - 0.34, 0.82)
        for k, wz in enumerate((-11.0, -4.5, 4.5, 11.0)):
            clerestory_window(r, 19.5 + wz, 5.00, 9.40, 3.20, cols=3, rows=3, seed=seed_off + k * 4)
        if has_door:
            r.fill(oc.LIME, r.box(19.5 - 1.54, FL, 19.5 + 1.54, FL + 2.88))
            r.fill("#1d1612", r.box(19.5 - 1.20, FL, 19.5 + 1.20, FL + 2.55))
            for side in (-1, 1):
                lx = 19.5 + side * 1.92
                r.fill(oc.BRONZE, r.box(lx - 0.13, 1.92, lx + 0.13, 2.45))
                r.fill("#fff0be", r.box(lx - 0.08, 1.99, lx + 0.08, 2.38))
                op.glows(r, lx - 0.08, 1.99, lx + 0.08, 2.38)
        r.fill(oc.LIME, r.box(0, EAVE_Y - 0.34, 39.0, EAVE_Y))
        cv.weather(r, 7, 0.40)

    # Arched barrel-vault brick end spandrel (39.0 x 6.2 m, with 14.0 x 2.40 m central clerestory)
    r = p["arch end"] = ot.block(s, "arch spandrel", 39.0, 6.2, 20)
    arena_bricks(r)
    clerestory_window(r, 19.5, 0.95, 3.35, 14.00, cols=10, rows=2, seed=241)
    cv.weather(r, 5, 0.25)

    # Standing-seam barrel-vaulted metal roof
    r = p["barrel"] = ot.strip(s, "barrel roof", 12.0, 9.2, 18)
    r.fill("#42474d")
    r.mottle(2.5, 2.5, 0.11, warm=False)
    for k in range(20):
        u = 0.60 * k
        r.shade(r.box(u, 0, u + 0.05, 9.2), "#1e2226", 0.52)
        r.light(r.box(u + 0.05, 0, u + 0.09, 9.2), alpha=0.22)

    p["lime"] = oc.coping(s, oc.LIME)
    p["under"] = oc.small(s, "shaded stone", "#9e9686")
    p["steel"] = oc.small(s, "arena steel", "#424952", 0.14)
    p["door"] = r = ot.block(s, "arena door", 1.18, 2.72, 46)
    cv.door(r, 0.04, 0.0, 1.14, 2.68, "#4b2e1e", glass=True, pair=False, brass=oc.BRASS)

    # ---- inside: Maple Court, Arena Walls, Vault Ceiling, Bleachers, Lockers & Stadium Tunnel
    r = p["court"] = ot.block(s, "maple basketball court", 34.00, 20.00, 22)
    r.fill("#cf9f64")
    r.mottle(3.2, 0.16, 0.14)
    for k in range(60):
        y_b = 0.333 * k
        r.shade(r.box(0, y_b, 34.0, y_b + 0.025), "#8c6132", 0.25)
    # Crimson keys, center jump circle, three-point arcs & crisp cream boundary lines
    cx, cz = 17.00, 10.00
    x0, x1, z0, z1 = cx - 15.20, cx + 15.20, cz - 9.00, cz + 9.00
    Crimson = "#8b2929"
    Line = "#f3efe4"
    r.fill(Crimson, r.box(x0, cz - 2.20, x0 + 6.00, cz + 2.20) + r.box(x1 - 6.00, cz - 2.20, x1, cz + 2.20))
    r.fill(Crimson, r.oval(cx, cz, 1.85, 1.85))
    # Outer boundary rectangle + center line
    lw = 0.13
    r.fill(Line, r.box(x0, z0, x1, z0 + lw) + r.box(x0, z1 - lw, x1, z1) +
           r.box(x0, z0, x0 + lw, z1) + r.box(x1 - lw, z0, x1, z1) + r.box(cx - lw / 2, z0, cx + lw / 2, z1))
    # Center circle ring & free-throw rings
    r.fill(Line, r.oval(cx, cz, 1.92, 1.92) * (1 - r.oval(cx, cz, 1.79, 1.79)))
    for kx, sgn in ((x0 + 6.00, 1), (x1 - 6.00, -1)):
        r.fill(Line, r.box(kx - lw / 2, cz - 2.20, kx + lw / 2, cz + 2.20))
        r.fill(Line, r.oval(kx, cz, 1.85, 1.85) * (1 - r.oval(kx, cz, 1.72, 1.72)))
        bx = x0 + 1.55 if sgn > 0 else x1 - 1.55
        arc = r.oval(bx, cz, 6.45, 6.45) * (1 - r.oval(bx, cz, 6.32, 6.32)) * r.box(x0, z0 + 0.9, x1, z1 - 0.9)
        arc = arc * (r.X >= bx if sgn > 0 else r.X <= bx)
        r.fill(Line, arc)
        r.fill(Line, r.box(x0 if sgn > 0 else bx, z0 + 0.90, bx if sgn > 0 else x1, z0 + 1.03) +
               r.box(x0 if sgn > 0 else bx, z1 - 1.03, bx if sgn > 0 else x1, z1 - 0.90))

    r = p["concourse"] = ot.strip(s, "arena concrete", 8.0, 8.0, 18)
    r.fill("#8c8e90")
    r.mottle(1.6, 1.6, 0.11, warm=False)
    for k in range(4):
        r.shade(r.box(2.0 * k, 0, 2.0 * k + 0.04, 8.0) + r.box(0, 2.0 * k, 8.0, 2.0 * k + 0.04), "#464a4e", 0.4)

    r = p["arena wall"] = oc.wall_strip(s, "arena inner brick", 16.0, EAVE_Y - FL, 20)
    arena_bricks(r)
    r.fill("#6f7378", r.box(0, 0, 16.0, 1.35))
    r.fill(oc.LIME, r.box(0, 1.35, 16.0, 1.46))
    for wx in (4.0, 12.0):
        clerestory_window(r, wx, 4.52, 9.42, 4.40, cols=4, rows=3, day=True)
    # Collegiate championship banners hanging high between the windows (crimson & gold, no words)
    for bx, col in ((8.0, "#8b2929"), (15.9, "#27415c")):
        if bx < 15.0:
            r.fill(col, r.poly([(bx - 0.65, 8.9), (bx + 0.65, 8.9), (bx + 0.65, 6.2), (bx, 5.75), (bx - 0.65, 6.2)]))
            r.fill("#d8b254", r.box(bx - 0.50, 8.55, bx + 0.50, 8.70) + r.oval(bx, 7.35, 0.28, 0.28))
    ot.under(r, 0.45, 0.9)

    r = p["part wall"] = ot.block(s, "mezzanine wall", 38.12, 4.60 - FL, 21)
    cv.room(r, "#eae4d6", "#71797e", 1.25, "#3e464c")
    # Scoreboard / game clock panel & varsity trophy case painted beside the changing-room / tunnel portal
    r.fill("#22262c", r.box(19.06 - 6.8, 2.35, 19.06 - 2.6, 3.85))
    r.fill("#d6b254", r.box(19.06 - 6.65, 2.50, 19.06 - 2.75, 2.60))
    for ox in (19.06 - 5.9, 19.06 - 3.6):
        r.fill("#ff6b38", r.box(ox - 0.35, 2.85, ox + 0.35, 3.45))
        op.glows(r, ox - 0.35, 2.85, ox + 0.35, 3.45)
    r.fill(oc.OAK, r.box(19.06 + 2.6, 1.05, 19.06 + 7.2, 2.85))
    r.fill("#3c5258", r.box(19.06 + 2.74, 1.18, 19.06 + 7.06, 2.72))
    for tx in (19.06 + 3.5, 19.06 + 4.9, 19.06 + 6.3):
        r.fill("#d4ad46", r.oval(tx, 1.85, 0.22, 0.30) + r.box(tx - 0.14, 1.22, tx + 0.14, 1.48))

    r = p["vault in"] = ot.strip(s, "arena vault ceiling", 11.0, 9.0, 18)
    r.fill("#d8d3c6")
    r.mottle(2.0, 2.0, 0.08)
    r.fill("#3c434b", r.box(0.0, 0.0, 0.44, 9.0))                                 # dark steel bowstring arch rib every 11 m
    for k in range(9):
        r.shade(r.box(0.44, 1.0 * k, 11.0, 1.0 * k + 0.04), "#6e6a60", 0.3)
    r.fill("#eef6ff", r.box(0.55, 2.2, 1.15, 6.8))                                # cool high-bay arena light bank
    op.glows(r, 0.55, 2.2, 1.15, 6.8)

    p["bleacher"] = oc.oak(s, "bleacher plank", "#7a5332")
    p["bleacher riser"] = oc.oak(s, "bleacher riser", "#563920")

    r = p["backboard"] = ot.block(s, "glass backboard", 1.85, 1.15, 48)
    r.fill("#3c5160")
    r.fill("#f2efe6", r.box(0, 0, 1.85, 0.07) + r.box(0, 1.08, 1.85, 1.15) +
           r.box(0, 0, 0.07, 1.15) + r.box(1.78, 0, 1.85, 1.15))
    r.fill("#f2efe6", r.box(0.62, 0.18, 1.23, 0.24) + r.box(0.62, 0.62, 1.23, 0.68) +
           r.box(0.62, 0.18, 0.68, 0.68) + r.box(1.17, 0.18, 1.23, 0.68))
    p["rim"] = oc.small(s, "hoop rim", "#cf4826", 0.08)

    # Locker room & Stadium tunnel
    r = p["locker wall"] = oc.wall_strip(s, "locker room wall", 10.0, 4.52 - FL, 24)
    cv.room(r, "#ece7da", "#9ba3a6", 1.40, "#4c545c")
    r.fill(oc.OAK, r.box(1.6, 1.50, 4.4, 2.95))                                   # coach's chalkboard play diagram
    r.fill("#224031", r.box(1.72, 1.62, 4.28, 2.83))
    r.fill("#e2ece2", r.oval(3.0, 2.22, 0.45, 0.45) * (1 - r.oval(3.0, 2.22, 0.39, 0.39)) +
           r.line(2.2, 1.9, 2.8, 2.35, 0.04) + r.line(3.5, 2.5, 3.15, 2.2, 0.04))
    cv.figure_coat(r, 7.2, 1.05, "#8b2929", "#8b2929")

    r = p["lockers"] = ot.block(s, "steel lockers", 8.20, 2.00, 38)
    r.fill("#395066")
    r.mottle(0.4, 0.8, 0.08, warm=False)
    n_l = 14
    lw_i = 8.20 / n_l
    for i in range(n_l):
        u0, u1 = i * lw_i + 0.03, (i + 1) * lw_i - 0.03
        r.raised(u0, 0.12, u1, 1.92, 0.025, sunk=True, lit="#587490", dark="#1e2d3b")
        for v in (1.58, 1.66, 1.74, 0.28, 0.36):
            r.shade(r.box(u0 + 0.08, v, u1 - 0.08, v + 0.03), "#15202b", 0.65)
        r.fill("#c8cfd6", r.box(u1 - 0.10, 0.96, u1 - 0.05, 1.12))
    r.fill("#222a33", r.box(0, 0, 8.20, 0.10))

    r = p["flat ceil"] = ot.strip(s, "room ceiling", 6.0, 6.0, 18)
    r.fill("#ece9de")
    r.mottle(0.8, 0.8, 0.06)
    r.fill("#f2f8ff", r.box(1.5, 2.6, 4.5, 3.4))
    op.glows(r, 1.5, 2.6, 4.5, 3.4)
    return p


def outside(t, p, far):
    # South Station Street facade (+Z = 19.50)
    t.face("south", W, -9.80, 0.0, EAVE_Y, S, p["wing l"], whole=True)
    t.face("south", 9.80, E, 0.0, EAVE_Y, S, p["wing r"], whole=True)
    s_holes = () if far else [(-6.00, 3.20, FL, FL + 2.80), (6.00, 3.20, FL, FL + 2.80)]
    t.wall("south", S, -9.80, 9.80, 0.0, EAVE_Y, p["south mid"], s_holes)
    t.face("south", -8.00, 8.00, 4.20, 5.30, S + 0.08, p["tablet"], whole=True, ground=False)

    # North facade (-Z = -19.50)
    t.face("north", 9.80, E, 0.0, EAVE_Y, N, p["wing l"], whole=True)
    t.face("north", W, -9.80, 0.0, EAVE_Y, N, p["wing r"], whole=True)
    n_holes = () if far else [(0.0, 2.40, FL, FL + 2.55)]
    t.wall("north", N, -9.80, 9.80, 0.0, EAVE_Y, p["north mid"], n_holes)

    # West & East end walls + 5-segment arched brick spandrels
    t.face("west", N, S, 0.0, EAVE_Y, W, p["end w"], whole=True)
    e_holes = () if far else [(0.0, 2.40, FL, FL + 2.55)]
    t.wall("east", E, N, S, 0.0, EAVE_Y, p["end e"], e_holes)

    for way, xf, sgn in (("west", W, 1), ("east", E, -1)):
        for (z0, y0), (z1, y1) in zip(END_PROF, END_PROF[1:]):
            if sgn > 0:
                pts = [(xf, EAVE_Y, z0), (xf, EAVE_Y, z1), (xf, y1, z1), (xf, y0, z0)]
                at = [(z0 + 19.5, 0), (z1 + 19.5, 0), (z1 + 19.5, y1 - EAVE_Y), (z0 + 19.5, y0 - EAVE_Y)]
            else:
                pts = [(xf, EAVE_Y, z1), (xf, EAVE_Y, z0), (xf, y0, z0), (xf, y1, z1)]
                at = [(19.5 - z1, 0), (19.5 - z0, 0), (19.5 - z0, y0 - EAVE_Y), (19.5 - z1, y1 - EAVE_Y)]
            sh.shape(t, p["arch end"], pts, at)

    # Five-segment standing-seam barrel-vaulted roof (eave 10.73 -> crown 16.78 m)
    ov = 0.45
    for (z0, y0), (z1, y1) in zip(ROOF_PROF, ROOF_PROF[1:]):
        seg_len = math.hypot(z1 - z0, y1 - y0)
        pts = [(W - ov, y0, z1), (E + ov, y0, z1), (E + ov, y1, z0), (W - ov, y1, z0)] if False else \
              [(W - ov, y1, z1), (E + ov, y1, z1), (E + ov, y0, z0), (W - ov, y0, z0)]
        sh.shape(t, p["barrel"], pts, [(0, 0), (90.9, 0), (90.9, seg_len), (0, seg_len)])

    if far:
        return
    for zf in (S, N):
        t.box((0.0, EAVE_Y + 0.14, zf + (0.08 if zf > 0 else -0.08)), (90.36, 0.28, 0.36), p["lime"], sides="SNEWU")
    for dx in (-6.00, 6.00):
        cv.reveals(t, p["under"], "x", S - T, S, dx, 3.20, FL, 2.80)
    cv.reveals(t, p["under"], "x", N, N + T, 0.0, 2.40, FL, 2.55)
    cv.reveals(t, p["under"], "z", E - T, E, 0.0, 2.40, FL, 2.55)


def inside(t, p):
    w_in, e_in, n_in, s_in = W + T, E - T, N + T, S - T

    # Concrete concourse, 34 x 20 m maple court (centered at z = +1.50), locker room & stadium tunnel floors
    t.flat_up(-31.86, 31.86, n_in, s_in, FL + 0.01, p["concourse"])
    t.flat_up(-17.00, 17.00, CY - 10.00, CY + 10.00, FL + 0.022, p["court"], whole=True)
    t.flat_up(w_in, -32.14, n_in, s_in, FL + 0.01, p["concourse"])
    t.flat_up(32.14, e_in, -3.48, 3.48, FL + 0.01, p["concourse"])

    # Mezzanine decks over West Changing Room & East Stadium Tunnel + soaring 5-segment barrel vault ceiling
    t.flat_up(w_in, -31.86, n_in, s_in, 4.72, p["concourse"])
    t.flat_up(31.86, e_in, n_in, s_in, 4.72, p["concourse"])
    for (z0, y0), (z1, y1) in zip(END_PROF, END_PROF[1:]):
        seg_len = math.hypot(z1 - z0, y1 - y0)
        pts = [(w_in, y0, z0), (e_in, y0, z0), (e_in, y1, z1), (w_in, y1, z1)]
        sh.shape(t, p["vault in"], pts, [(0, 0), (89.12, 0), (89.12, seg_len), (0, seg_len)], light=0.92)
    for way, xf, sgn in (("east", w_in, 1), ("west", e_in, -1)):
        t.face(way, n_in, s_in, 4.72, EAVE_Y, xf, p["arena wall"], n_in, s_in, FL)
        for (z0, y0), (z1, y1) in zip(END_PROF, END_PROF[1:]):
            z_a, z_b = max(n_in, min(s_in, z0)), max(n_in, min(s_in, z1))
            if sgn > 0:
                pts = [(xf, EAVE_Y, z_b), (xf, EAVE_Y, z_a), (xf, y0, z_a), (xf, y1, z_b)]
            else:
                pts = [(xf, EAVE_Y, z_a), (xf, EAVE_Y, z_b), (xf, y1, z_b), (xf, y0, z_a)]
            sh.shape(t, p["arch end"], pts, [(0, 0), (abs(z_b - z_a), 0), (abs(z_b - z_a), y1 - EAVE_Y), (0, y0 - EAVE_Y)], light=0.88)

    # Arena North & South walls
    t.wall("north", s_in, -31.86, 31.86, FL, EAVE_Y, p["arena wall"],
           [(-6.00, 3.20, FL, FL + 2.80), (6.00, 3.20, FL, FL + 2.80)], Y0=FL)
    t.wall("south", n_in, -31.86, 31.86, FL, EAVE_Y, p["arena wall"],
           [(0.0, 2.40, FL, FL + 2.55)], Y0=FL)
    for lo, hi in ((w_in, -31.86), (31.86, e_in)):
        t.face("north", lo, hi, 4.72, EAVE_Y, s_in, p["arena wall"], lo, hi, FL)
        t.face("south", lo, hi, 4.72, EAVE_Y, n_in, p["arena wall"], lo, hi, FL)

    # West Changing Room & East Stadium Tunnel partition walls (x = +-32.00)
    t.wall("east", -31.86, n_in, s_in, FL, 4.72, p["part wall"], [(0.0, 2.20, FL, FL + 2.45)], Y0=FL)
    cv.reveals(t, p["under"], "z", -32.14, -31.86, 0.0, 2.20, FL, 2.45, floor=False)
    t.wall("west", 31.86, n_in, s_in, FL, 4.72, p["part wall"], [(0.0, 2.80, FL, FL + 2.60)], Y0=FL)
    cv.reveals(t, p["under"], "z", 31.86, 32.14, 0.0, 2.80, FL, 2.60, floor=False)

    # Two cantilevered basketball stanchions & glass backboards (x_base = +-15.20)
    for x_base, sgn in ((-15.20, -1), (15.20, 1)):
        px = x_base + sgn * 1.55
        t.box((px, FL + 1.90, 0.0), (0.28, 3.80, 0.28), p["steel"], sides="SNEWU")
        t.box((x_base + sgn * 0.78, FL + 3.65, 0.0), (1.60, 0.20, 0.20), p["steel"], sides="SNEWUD")
        t.box((x_base, FL + 3.55, 0.0), (0.08, 1.15, 1.85), p["steel"], sides="SNWU" if sgn < 0 else "SNEU",
              per={"E" if sgn < 0 else "W": p["backboard"]})
        t.face("east" if sgn < 0 else "west", -0.925, 0.925, FL + 2.975, FL + 4.125, x_base - sgn * 0.04, p["backboard"], whole=True, ground=False)
        t.box((x_base - sgn * 0.32, FL + 3.05, 0.0), (0.56, 0.06, 0.56), p["rim"], sides="SNEWU")

    # Four-tier North wooden spectator bleachers (split cleanly around North exit x = -4.5..+4.5)
    for k in range(4):
        bz = -15.00 - k * 0.95
        by_top = FL + (k + 1) * 0.42
        by_prev = FL + k * 0.42
        for sx in (-1, 1):
            x0_b, x1_b = sx * 15.50 - 11.00, sx * 15.50 + 11.00
            t.flat_up(x0_b, x1_b, bz - 0.48, bz + 0.48, by_top, p["bleacher"])
            t.face("south", x0_b, x1_b, by_prev, by_top, bz + 0.48, p["bleacher riser"], ground=False)
            t.face("west", bz - 0.48, bz + 0.48, FL, by_top, x0_b, p["bleacher riser"], ground=False)
            t.face("east", bz - 0.48, bz + 0.48, FL, by_top, x1_b, p["bleacher riser"], ground=False)
            if k == 3:
                t.face("north", x0_b, x1_b, FL, by_top, bz - 0.48, p["bleacher riser"], ground=False)

    # Walkable West Changing Room (x = -44.56..-32.14)
    t.flat_up(w_in, -32.14, n_in, s_in, 4.48, p["flat ceil"], down=True)
    t.wall("west", -32.14, n_in, s_in, FL, 4.48, p["locker wall"], [(0.0, 2.20, FL, FL + 2.45)], Y0=FL)
    t.wall("east", w_in, n_in, s_in, FL, 4.48, p["locker wall"], Y0=FL)
    t.wall("north", s_in, w_in, -32.14, FL, 4.48, p["locker wall"], Y0=FL)
    t.wall("south", n_in, w_in, -32.14, FL, 4.48, p["locker wall"], Y0=FL)
    for lz in (-12.00, -5.50, 5.50, 12.00):
        t.box((-38.50, FL + 1.00, lz), (8.20, 2.00, 0.92), p["steel"], sides="SNEWU",
              per={"S": p["lockers"], "N": p["lockers"]})
        bz_l = lz + (1.45 if lz < 0 else -1.45)
        t.box((-38.50, FL + 0.44, bz_l), (7.20, 0.10, 0.46), p["bleacher"], sides="SNEWU")
        for lx in (-41.5, -38.5, -35.5):
            t.box((lx, FL + 0.20, bz_l), (0.10, 0.40, 0.36), p["steel"], sides="SNEW")

    # Walkable East Stadium Tunnel (x = 32.14..44.56, z = -3.48..+3.48)
    t.flat_up(32.14, e_in, -3.48, 3.48, 4.48, p["flat ceil"], down=True)
    t.wall("north", 3.48, 32.14, e_in, FL, 4.48, p["locker wall"], Y0=FL)
    t.wall("south", -3.48, 32.14, e_in, FL, 4.48, p["locker wall"], Y0=FL)
    t.wall("east", 32.14, -3.48, 3.48, FL, 4.48, p["locker wall"], [(0.0, 2.80, FL, FL + 2.60)], Y0=FL)
    t.wall("west", e_in, -3.48, 3.48, FL, 4.48, p["locker wall"], [(0.0, 2.40, FL, FL + 2.55)], Y0=FL)

    # Swung-in outer doors
    for dx in (-6.00, 6.00):
        for ds in (-1, 1):
            t.box((dx + ds * 1.52, FL + 1.38, S - T - 0.62), (0.08, 2.72, 1.18), p["door"], sides="EW")
    for ds in (-1, 1):
        t.box((ds * 1.14, FL + 1.25, N + T + 0.52), (0.08, 2.48, 1.00), p["door"], sides="EW")
        t.box((E - T - 0.52, FL + 1.25, ds * 1.14), (1.00, 2.48, 0.08), p["door"], sides="SN")


def model(t, p, st, far):
    outside(t, p, far)
    if far:
        return
    t.inside()
    inside(t, p)


ot.build(__file__, "oxgate_fieldhouse", {"": {"seed": 81}}, paint, model,
         "Oxgate University's Collegiate Fieldhouse, painted: red brick arena with dark-brick pilasters, tall mullioned "
         "clerestory windows, blank Station Street frieze tablet, five-segment barrel-vaulted roof, and walkable maple "
         "basketball court, cantilevered hoops, four-tier north bleachers, west locker room, and east stadium tunnel.")
