"""Oxgate's movie palace on Main Street, painted: the terracotta, marquee bulbs, posters and brickwork are pictures.

Run with:  python3 art/build.py oxgate_movie_palace_painted
Today's shape and solid (art/oxgate_movie_palace.py), on art/lib/oc_trade.py. The marquee's front and the blade stay blank for
the game's lettering; its two sides say what is on. The usher's coat is on its hook, the popper is full and somebody has left a ticket roll in the booth.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import oc_public as cv
import oc_painter as op
import oc_shape as sh
import oc_trade as ot
from oc_game import wall_pieces

CREAM, LIGHT, SHADOWED, BRICK, TEAL, GOLD, CRIMSON = "#d9ceb6", "#ebe3d0", "#b7ab93", "#86453a", "#2a5a5e", "#cfa344", "#7c232b"
PANEL, CARPET = "#f2ecdc", "#7e2128"
W, E, N, S, T = -16.0, 16.0, -17.5, 17.5, 0.44
FL, FLOOR, CEIL, BACK, VES = 0.11, 0.08, 6.62, 5.4, 13.4
FACADE, AUD, FLY, SKIN = 16.2, 15.6, 22.6, S - 0.17
PARAPET = FACADE + 0.57                        # the top of the lobby block's side walls
DOORS = [(-3.4, 2.4, FLOOR, FLOOR + 2.6), (3.4, 2.4, FLOOR, FLOOR + 2.6)]
RIM = [(-7.18, S + 3.74), (7.18, S + 3.74), (9.6, S), (-9.6, S)]
MARQ = [(-7.0, S + 3.6), (7.0, S + 3.6), (9.4, S), (-9.4, S)]


def poster(r, x0, y0, x1, y1, n):
    """A picture bill, no words: four different pictures."""
    sky, land, fig = (("#d8763c", "#4a2a3a", "#1c141c"), ("#2a4a72", "#c8a860", "#8f2a2a"), ("#8f2a2a", "#1c1c28", "#e8d8b0"), ("#3a7a6a", "#20303a", "#e0a040"))[n % 4]
    r.fill(GOLD, r.box(x0 - 0.12, y0 - 0.12, x1 + 0.12, y1 + 0.12))
    r.fill(sky, r.box(x0, y0, x1, y1))
    w, h, mid = x1 - x0, y1 - y0, (x0 + x1) / 2
    r.fill("#f0d890", r.oval(x0 + w * (0.3 + 0.13 * n % 0.5), y0 + h * 0.72, w * 0.17, w * 0.17))
    r.fill(land, r.poly([(x0, y0), (x1, y0), (x1, y0 + h * 0.3), (mid, y0 + h * (0.42 - 0.04 * n)), (x0, y0 + h * 0.24)]))
    if n % 4 == 0:        # a rider
        r.fill(fig, r.oval(mid, y0 + h * 0.42, w * 0.2, h * 0.08))
        r.fill(fig, r.box(mid - 0.07, y0 + h * 0.44, mid + 0.07, y0 + h * 0.6) + r.oval(mid, y0 + h * 0.64, 0.09, 0.09))
    elif n % 4 == 1:      # two in profile
        for d in (-0.2, 0.2):
            r.fill(fig, r.oval(mid + d, y0 + h * 0.45, 0.19, 0.24) + r.poly([(mid + d - 0.3, y0), (mid + d + 0.3, y0), (mid + d, y0 + h * 0.4)]))
    elif n % 4 == 2:      # a long shadow and a lamp
        r.fill(fig, r.poly([(mid - 0.1, y0 + h * 0.6), (mid + 0.15, y0 + h * 0.6), (x1 - 0.1, y0), (x0 + 0.2, y0)]))
        r.fill(fig, r.oval(mid, y0 + h * 0.66, 0.14, 0.17))
    else:                 # something with too many arms
        r.fill(fig, r.oval(mid, y0 + h * 0.45, w * 0.22, h * 0.13))
        for k in range(5):
            r.fill(fig, r.line(mid, y0 + h * 0.4, x0 + 0.1 + k * (w - 0.2) / 4, y0 + 0.1 + 0.25 * (k % 2), 0.08))
    r.fill(PANEL, r.box(x0 + 0.1, y0 + 0.08, x1 - 0.1, y0 + 0.3), 0.85)
    r.light(r.poly([(x0, y0 + h * 0.5), (x0 + w * 0.35, y1), (x0 + w * 0.55, y1), (x0, y0 + h * 0.3)]), "#e8f0f0", 0.14)


def bulbs(r, x0, x1, y, step=0.42, size=0.085):
    x = x0 + step / 2
    while x < x1:
        r.fill("#ffe9a8", r.oval(x, y, size, size))
        r.light(r.oval(x, y, size * 1.9, size * 1.9, 0.6), "#f0b850", 0.5)
        x += step


def terracotta(r):
    cv.ashlar(r, CREAM, SHADOWED, 0.9, 0.55, ("#d0c4aa", "#e4dbc6"), 0.06)


def paint(s, st):
    p = {}
    # ---- the street front, ground floor: u = x + 16
    p["front"] = r = ot.block(s, "front ground", 32.0, 5.6, 30)
    terracotta(r)
    for n, x in enumerate((-13.6, -9.8, 9.8, 13.6)):
        u = x + 16
        r.fill(TEAL, r.box(u - 1.05, 3.45, u + 1.05, 3.7))
        r.fill("#8a6a2c", r.box(u - 1.0, 0.82, u + 1.0, 3.32))
        poster(r, u - 0.78, 1.0, u + 0.78, 3.14, (n, 1, 2, 3)[n])
        r.light(r.box(u - 0.9, 3.2, u + 0.9, 3.3), "#ffe8b0", 0.6)
    for a, b in ((0.0, 8.4), (23.6, 32.0)):
        r.fill("#5c1c24", r.box(a, 0, b, 0.82))
        r.shade(r.box(a, 0.78, b, 0.84), "#1c0a0c", 0.6)
        for k in range(5):
            r.shade(r.box(a + 1.7 * k, 0, a + 1.7 * k + 0.03, 0.78), "#1c0a0c", 0.6)
    cv.band(r, 4.5, 4.75, LIGHT)
    cv.band(r, 5.36, 5.6, LIGHT, 0.3)
    cv.weather(r, 6, 0.35)

    # ---- upper front, 5.6 to 16.2: u = x + 16, v = y - 5.6
    p["upper"] = r = ot.block(s, "front upper", 32.0, 10.6, 30)
    terracotta(r)
    for i, x in enumerate((-13.45, -9.75, -5.85, 5.85, 9.75, 13.45)):
        u = x + 16
        r.fill(SHADOWED, r.box(u - 1.2, 0.7, u + 1.2, 9.7))
        r.fill("#4a3c28", r.box(u - 1.05, 0.8, u + 1.05, 9.4))
        for j, (v0, v1) in enumerate(((0.85, 3.0), (4.1, 6.2), (7.3, 9.35))):
            op.pane(r, u - 0.98, v0, u - 0.05, v1, blind=(0.0, 0.3, 0.0, 0.55)[(i + 2 * j) % 4], seed_x=i + j, warm=0.6 if (i * 3 + j) % 7 == 2 else 0.0)
            op.pane(r, u + 0.05, v0, u + 0.98, v1, blind=(0.0, 0.0, 0.4)[(i + j) % 3], seed_x=i * 2 + j)
            r.fill(GOLD, r.box(u - 0.98, (v0 + v1) / 2 - 0.03, u + 0.98, (v0 + v1) / 2 + 0.03))
        for v in (3.55, 6.75):
            r.fill(TEAL, r.box(u - 1.05, v - 0.55, u + 1.05, v + 0.55))
            for d in (-0.6, 0.0, 0.6):
                r.fill(GOLD, r.line(u + d - 0.25, v - 0.2, u + d, v + 0.2, 0.08) + r.line(u + d, v + 0.2, u + d + 0.25, v - 0.2, 0.08))
            r.shade(r.box(u - 1.05, v - 0.55, u + 1.05, v - 0.4), "#0c2024", 0.6)
        r.fill(GOLD, r.oval(u, 9.4, 0.9, 0.45) * r.box(u - 1.05, 9.4, u + 1.05, 10.1))
        for k in range(1, 6):
            a = k * math.pi / 6
            r.fill("#8a6a2c", r.line(u, 9.4, u + 0.9 * math.cos(a), 9.4 + 0.45 * math.sin(a), 0.05))
        cv.band(r, 0.55, 0.75, LIGHT, a=u - 1.2, b=u + 1.2)
    for d in (-1.95, 1.95):                                                       # teal panels beside the blade
        u = 16 + d
        r.fill(TEAL, r.box(u - 0.8, 0.9, u + 0.8, 10.2))
        r.raised(u - 0.62, 1.1, u + 0.62, 10.0, 0.08, sunk=True)
        r.fill(GOLD, r.box(u - 0.12, 1.3, u + 0.12, 9.8))
        for v in (2.6, 4.6, 6.6, 8.6):
            r.fill(GOLD, r.line(u - 0.55, v, u, v + 0.6, 0.09) + r.line(u, v + 0.6, u + 0.55, v, 0.09))
    r.shade(r.box(0, 10.0, 32, 10.6), "#4a4030", 0.3)
    cv.weather(r, 10, 0.15)

    p["pilaster"] = r = ot.block(s, "pilaster", 1.2, 11.6, 36)
    r.fill(LIGHT)
    r.mottle(0.6, 1.5, 0.06)
    for x in (0.3, 0.6, 0.9):
        r.shade(r.box(x - 0.05, 0.4, x + 0.05, 10.6), "#6a5c44", 0.45)
        r.light(r.box(x + 0.05, 0.4, x + 0.09, 10.6), alpha=0.4)
    r.fill(TEAL, r.box(0, 10.75, 1.2, 11.2))
    r.fill(GOLD, r.box(0.1, 10.9, 1.1, 11.05))
    cv.weather(r, 2, 0.2)
    p["crown"] = r = ot.block(s, "crown band", 17.2, 0.9, 30)
    r.fill(LIGHT)
    r.mottle(1.0, 0.5, 0.07)
    x = 0.3
    while x < 17.0:
        r.fill(TEAL, r.poly([(x, 0.2), (x + 0.45, 0.2), (x + 0.22, 0.65)]))
        r.fill(GOLD, r.oval(x + 0.62, 0.45, 0.09, 0.09))
        x += 0.82
    r.fill(GOLD, r.box(0, 0.76, 17.2, 0.9))
    r.shade(r.box(0, 0, 17.2, 0.1), "#4a4030", 0.45)
    p["cope"] = r = ot.strip(s, "coping", 8.0, 0.44, 40)
    r.fill(LIGHT)
    r.mottle(0.5, 0.3, 0.09)
    r.shade(r.box(0, 0, 8, 0.1), "#4a4030", 0.45)
    for k in range(5):
        r.shade(r.box(1.6 * k, 0, 1.6 * k + 0.03, 0.44), "#5a5040", 0.7)

    # ---- lobby block flanks: 12.1 x 16.65
    p["flank"] = r = ot.block(s, "flank", S - BACK, FACADE + 0.45, 22)
    terracotta(r)
    for y in (7.8, 11.4):
        for u, b in ((3.2, 0.0), (7.4, 0.45 if y < 9 else 0.0)):
            cv.sash(r, u - 0.8, y - 1.1, u + 0.8, y + 1.1, "#3a5a58", LIGHT, blind=b, seed=u + y)
    cv.band(r, 5.36, 5.6, LIGHT)
    cv.band(r, 14.3, 14.55, TEAL)
    cv.band(r, 16.3, 16.65, LIGHT)
    cv.weather(r, 5)

    # ---- the auditorium's brick: 22.9 long x 15.6; west carries an old painted panel, east the fire stair
    for name in ("brick w", "brick e"):
        p[name] = r = ot.block(s, name, BACK - N, AUD, 20)
        cv.bricks(r, BRICK, course=0.2, length=0.62)
        z_u = (lambda z: z - N) if name == "brick w" else (lambda z: BACK - z)
        for z in (-15.0, -10.5, -6.0, -1.5, 3.0):
            u = z_u(z)
            r.shade(r.box(u - 0.45, 0, u + 0.45, AUD - 0.3), "#2a100c", 0.28)
            r.light(r.box(u - 0.45, 0, u - 0.35, AUD - 0.3), alpha=0.25)
            r.fill("#b7ab93", r.box(u - 0.55, AUD - 0.55, u + 0.55, AUD - 0.3))
        for z in (-8.25, 0.75):
            u = z_u(z)
            cv.door(r, u - 0.95, FLOOR, u + 0.95, FLOOR + 2.5, "#4a5056", glass=False, brass="#c8c8c0")
            r.fill(SHADOWED, r.box(u - 1.1, FLOOR + 2.58, u + 1.1, FLOOR + 2.82))
            r.fill("#b83a2a", r.box(u - 0.2, 2.9, u + 0.2, 3.1))
            r.light(r.box(u - 0.14, 2.93, u + 0.14, 3.07), "#ff9060", 0.6)
        if name == "brick w":
            u = z_u(-3.75)
            # the old painted ad: still readable, its paint thin and streaked, brick showing in the courses
            r.fill(PANEL, r.box(u - 3.4, 6.6, u + 3.4, 11.8), 0.62)
            for k in range(2):
                r.fill(CRIMSON, r.box(u - 3.15 + k * .12, 6.85 + k * .12, u + 3.15 - k * .12, 11.55 - k * .12), 0.6 if k == 0 else 0.0)
            r.fill(PANEL, r.box(u - 3.03, 6.97, u + 3.03, 11.43), 0.62)
            r.fill(TEAL, r.box(u - 3.03, 6.97, u + 3.03, 8.0), 0.62)
            r.letters("ALWAYS", u, 10.45, 0.62, CRIMSON, thick=0.2, thin=0.13, gap=0.25, serif=False)
            r.letters("70 DEGREES", u, 9.45, 0.62, CRIMSON, thick=0.2, thin=0.13, gap=0.25, serif=False)
            r.letters("INSIDE", u, 8.45, 0.62, CRIMSON, thick=0.2, thin=0.13, gap=0.25, serif=False)
            r.letters("SHOW EXTRA", u, 7.28, 0.42, LIGHT, thick=0.2, thin=0.13, gap=0.25, serif=False)
            r.shade(r.box(u - 3.4, 6.6, u + 3.4, 11.8) * op.ramp(r.noise(0.25, 1.6), 0.55, 0.8), BRICK, 0.45)
            for k in range(66):                              # the courses
                r.shade(r.box(u - 3.4, 6.6 + k * .079, u + 3.4, 6.612 + k * .079), BRICK, 0.35)
        else:
            u = z_u(-8.25)
            for y in (5.2, 9.4):
                r.shade(r.box(u - 1.6, y - 0.5, u + 3.2, y), "#20100c", 0.45)
                r.fill("#2c2e30", r.box(u - 1.6, y, u + 3.2, y + 0.12) + r.box(u - 1.6, y + 1.0, u + 3.2, y + 1.07))
                for k in range(13):
                    r.fill("#2c2e30", r.box(u - 1.6 + 0.4 * k, y, u - 1.55 + 0.4 * k, y + 1.0))
                cv.door(r, u - 0.7, y + 0.1, u + 0.5, y + 2.3, "#4a5056", glass=False, pair=False)
            for off in (0.0, 0.45):
                r.fill("#2c2e30", r.line(u + 3.0, 9.4 + off, u + 0.8, 5.3 + off, 0.09) + r.line(u + 0.8, 5.2 + off, u + 3.0, 3.0 + off, 0.09))
        cv.weather(r, 9, 0.5)
    p["rear"] = r = ot.block(s, "rear", 32.0, AUD, 18)
    cv.bricks(r, BRICK, course=0.22, length=0.66)
    cv.door(r, 14.3, FLOOR, 17.7, FLOOR + 3.5, "#4a5056", glass=False, brass="#c8c8c0")
    r.fill(SHADOWED, r.box(14.1, 3.6, 17.9, 3.85))
    cv.door(r, 24.0, FLOOR, 25.2, FLOOR + 2.3, "#3a4a44", pair=False, glass=False)
    r.fill("#2c2e30", r.box(5.0, 0, 5.18, AUD))
    r.light(r.oval(24.6, 2.7, 0.35, 0.25, 0.5), "#ffd080", 0.8)
    cv.weather(r, 10, 0.5)
    p["fly"] = r = ot.block(s, "fly tower", 21.6, FLY - AUD, 18)
    cv.bricks(r, "#6b332a", course=0.22, length=0.66)
    for x in (-6.0, 0.0, 6.0):
        u = 10.8 + x
        r.fill(SHADOWED, r.box(u - 1.25, 2.85, u + 1.25, 5.15))
        r.fill("#3a4046", r.box(u - 1.1, 3.0, u + 1.1, 5.0))
        for k in range(6):
            r.shade(r.box(u - 1.1, 3.1 + 0.33 * k, u + 1.1, 3.22 + 0.33 * k), "#0c0e10", 0.7)
    cv.weather(r, 7, 0.2)
    p["roof"] = r = ot.block(s, "tar roof", 8.0, 8.0, 12)
    r.fill("#45484b")
    r.mottle(2.0, 2.0, 0.14)
    for k in range(1, 4):
        r.shade(r.box(2.0 * k, 0, 2.0 * k + 0.06, 8), "#14161a", 0.5)

    # ---- the vestibule
    p["inner"] = r = ot.block(s, "vestibule wall", 15.2, 3.66, 46)                 # u = x + 7.6
    terracotta(r)
    r.fill("#5c1c24", r.box(0, 0, 15.2, 0.7))
    for x in (-3.4, 3.4):
        u = x + 7.6
        r.fill(GOLD, r.box(u - 1.34, 0, u + 1.34, 2.95))
        r.fill(TEAL, r.box(u - 1.26, 2.72, u + 1.26, 2.9))
    r.fill(GOLD, r.box(6.3, 1.0, 8.9, 3.5))
    op.pane(r, 6.45, 1.12, 8.75, 3.35, warm=0.75, seed_x=2.0)
    r.fill(GOLD, r.box(7.57, 1.12, 7.63, 3.35) + r.box(6.45, 2.7, 8.75, 2.76))
    for n, x in ((3, -6.35), (0, 6.35)):
        poster(r, x + 7.6 - 0.7, 0.95, x + 7.6 + 0.7, 2.9, n)
    cv.weather(r, 0, 0.3)
    p["cheek"] = r = ot.block(s, "vestibule side", S - VES, 3.66, 46)
    terracotta(r)
    r.fill("#5c1c24", r.box(0, 0, 4.1, 0.7))
    poster(r, 1.1, 0.95, 3.0, 3.0, 2)
    r.light(r.box(0.9, 3.15, 3.2, 3.25), "#ffe8b0", 0.7)
    cv.weather(r, 0, 0.3)
    p["terrazzo"] = r = ot.block(s, "terrazzo", 15.2, S - VES, 36)
    r.fill("#cdc5b4")
    r.mottle(0.08, 0.08, 0.14)
    r.mottle(1.6, 1.2, 0.07)
    r.fill(CRIMSON, r.box(2.8, 0.65, 12.4, 3.45))
    r.fill("#cdc5b4", r.box(3.3, 1.0, 11.9, 3.1))
    for k in range(12):
        a = k * math.pi / 6
        r.fill(GOLD, r.line(7.6, 2.05, 7.6 + 3.6 * math.cos(a), 2.05 + 1.0 * math.sin(a), 0.07))
    r.fill(TEAL, r.oval(7.6, 2.05, 1.5, 0.85))
    r.shade(r.oval(9.8, 0.8, 0.09, 0.07) + r.oval(5.1, 3.6, 0.07, 0.06) + r.oval(11.4, 2.6, 0.06, 0.05), "#20201c", 0.6)   # old gum
    p["soffit"] = r = ot.block(s, "bulb ceiling", 15.2, S - VES, 24)
    r.fill("#e6dcc4")
    r.mottle(1.0, 1.0, 0.07)
    for y in (1.1, 2.9):
        r.fill(GOLD, r.box(1.3, y - 0.28, 13.9, y + 0.28))
        bulbs(r, 1.5, 13.7, y)

    # ---- the ticket booth
    p["booth"] = r = ot.block(s, "booth", 1.9, 2.32, 90)
    r.fill(CRIMSON, r.box(0, 0, 1.9, 1.04))
    r.raised(0.16, 0.16, 1.74, 0.86, 0.05, sunk=True)
    r.fill(GOLD, r.line(0.4, 0.3, 0.95, 0.72, 0.04) + r.line(0.95, 0.72, 1.5, 0.3, 0.04) + r.box(0, 1.02, 1.9, 1.14))
    r.fill(GOLD, r.box(0.08, 1.14, 1.82, 2.32))
    op.pane(r, 0.18, 1.2, 1.72, 2.24, warm=0.9, seed_x=1.0)
    r.fill("#4a2a20", r.box(0.55, 1.2, 1.0, 1.45))                                # the stool and the ticket roll
    r.fill("#e8b0a0", r.oval(1.35, 1.34, 0.12, 0.12))
    r.fill(CRIMSON, r.oval(1.35, 1.34, 0.04, 0.04))
    r.fill(GOLD, r.box(0.93, 1.2, 0.97, 2.24))
    r.fill("#241a14", r.oval(0.95, 1.55, 0.14, 0.09))
    p["cap"] = r = ot.block(s, "booth cap", 2.1, 0.52, 60)
    r.fill(TEAL)
    r.fill(GOLD, r.box(0, 0.24, 2.1, 0.3) + r.box(0.3, 0.3, 1.8, 0.52))
    bulbs(r, 0.0, 2.1, 0.12, 0.26, 0.055)
    p["gold"] = r = ot.flat(s, "brass", GOLD, 0.14)
    p["steel"] = ot.flat(s, "rods", "#3c4046", 0.1, 16, 16)

    # ---- marquee: front 14 x 2.36, sides 4.33 x 2.36
    for name, long in (("marq front", 14.0), ("marq side", 4.33)):
        p[name] = r = ot.block(s, name, long, 2.36, 48)
        r.fill(CRIMSON)
        r.mottle(1.2, 0.8, 0.08)
        r.fill(GOLD, r.box(0, 0, long, 0.28) + r.box(0, 1.84, long, 2.18))
        r.fill(TEAL, r.box(0, 2.18, long, 2.36))
        r.fill("#8a6a2c", r.box(0.26, 0.34, long - 0.26, 1.78))
        r.fill(PANEL, r.box(0.36, 0.44, long - 0.36, 1.68))
        r.light(r.box(0.36, 0.44, long - 0.36, 1.68), "#fff4d0", 0.22)
        for y in (0.75, 1.06, 1.37):
            r.shade(r.box(0.36, y, long - 0.36, y + 0.025), "#8a8270", 0.5)        # the letter tracks, empty
        if name == "marq side":                              # (what is on; the front's board carries the house's own name, in the game's lettering)
            for word, y, tall in (("LAST FERRY", 1.12, 0.38), ("SHOWS 2 7 9", 0.58, 0.34)):
                r.letters(word, long / 2, y, tall, "#2a2422", thick=0.2, thin=0.15, gap=0.28, serif=False)
        op.glows(r, 0.36, 0.44, long - 0.36, 1.68)
        bulbs(r, 0.0, long, 0.14, 0.34, 0.07)
        bulbs(r, 0.0, long, 2.01, 0.34, 0.07)
    for name, long in (("rim front", 14.36), ("rim side", 4.46)):                 # the two brass rims, a row of bulbs on each
        p[name] = r = ot.block(s, name, long, 0.34, 48)
        r.fill(GOLD)
        r.shade(r.box(0, 0, long, 0.04) + r.box(0, 0.3, long, 0.34), "#4a3410", 0.5)
        bulbs(r, 0.0, long, 0.17, 0.34, 0.07)
    p["marq under"] = r = ot.block(s, "marquee soffit", 18.8, 3.6, 22)
    r.fill("#5c1a22")
    for y in (0.7, 1.7, 2.7):
        r.fill(GOLD, r.box(1.6, y - 0.25, 17.2, y + 0.25))
        bulbs(r, 1.8, 17.0, y, 0.55, 0.11)
    p["marq top"] = r = ot.flat(s, "marquee roof", "#34585a", 0.14)

    p["blade"] = r = ot.block(s, "blade", 2.2, 12.0, 34)
    r.fill(TEAL)
    r.fill(GOLD, r.box(0.14, 0.4, 2.06, 11.6))
    r.fill(PANEL, r.box(0.34, 0.7, 1.86, 11.3))
    r.light(r.box(0.34, 0.7, 1.86, 11.3), "#fff4d0", 0.2)
    op.glows(r, 0.34, 0.7, 1.86, 11.3)
    y = 0.6
    while y < 11.5:
        for x in (0.24, 1.96):
            r.fill("#ffe9a8", r.oval(x, y, 0.07, 0.07))
        y += 0.4
    p["blade edge"] = r = ot.block(s, "blade edge", 0.7, 12.0, 30)
    r.fill(GOLD)
    r.shade(r.box(0, 0, 0.1, 12) + r.box(0.6, 0, 0.7, 12), "#4a3410", 0.5)
    y = 0.4
    while y < 11.8:
        r.fill("#ffe9a8", r.oval(0.35, y, 0.1, 0.1))
        y += 0.45
    p["finial"] = r = ot.block(s, "finial", 2.4, 1.2, 36)
    r.fill(CRIMSON)
    r.fill(GOLD, r.box(0, 0, 2.4, 0.45))
    r.fill(GOLD, r.oval(1.2, 0.45, 0.75, 0.65) * r.box(0, 0.45, 2.4, 1.2))

    # ---- the lobby
    p["back wall"] = r = ot.block(s, "lobby back wall", 31.12, CEIL - FLOOR, 32)   # u = x + 15.56
    cv.room(r, "#d8ccb0", "#6a2830", 1.2, GOLD)
    for x in (-6.8, 0.0, 6.8):
        u = x + 15.56
        r.fill(GOLD, r.box(u - 1.58, 0, u + 1.58, 3.1))
        cv.door(r, u - 1.4, 0, u + 1.4, 2.8, "#641c23", glass=False)
        for d in (-0.7, 0.7):
            r.fill("#2a3038", r.oval(u + d, 1.95, 0.24, 0.24))
            r.fill(GOLD, r.oval(u + d, 1.95, 0.27, 0.27) * (1 - r.oval(u + d, 1.95, 0.21, 0.21)))
        r.fill(GOLD, r.oval(u, 3.1, 1.3, 1.0) * r.box(u - 1.4, 3.1, u + 1.4, 4.3))
        r.fill(TEAL, r.oval(u, 3.1, 0.95, 0.7) * r.box(u - 1.4, 3.1, u + 1.4, 4.3))
        for k in range(1, 8):
            a = k * math.pi / 8
            r.fill(GOLD, r.line(u, 3.1, u + 1.25 * math.cos(a), 3.1 + 0.95 * math.sin(a), 0.06))
    for n, x in enumerate((-10.8, -3.4, 3.4, 10.8)):
        u = x + 15.56
        poster(r, u - 0.77, 1.25, u + 0.77, 3.35, (2, 3, 0, 1)[n])
        r.light(r.oval(u, 3.8, 0.7, 0.5, 0.8), "#ffd890", 0.45)
    cv.figure_coat(r, 2.0, 0.9, "#6a1e28", "#6a1e28")                             # the usher's
    p["side wall"] = r = ot.block(s, "lobby side wall", S - T - BACK, CEIL - FLOOR, 32)
    cv.room(r, "#d8ccb0", "#6a2830", 1.2, GOLD)
    for n, u in enumerate((2.6, 7.6)):
        poster(r, u - 0.75, 1.4, u + 0.75, 3.5, n + 1)
    for u in (5.1, 10.2):
        r.fill(GOLD, r.poly([(u - 0.3, 3.0), (u + 0.3, 3.0), (u, 2.4)]))
        r.light(r.oval(u, 3.5, 0.6, 0.9, 0.9), "#ffd890", 0.6)
    p["front wall"] = r = ot.block(s, "lobby front wall", 31.12, CEIL - FLOOR, 24)  # seen from the north: u = 15.56 - x
    cv.room(r, "#d8ccb0", "#6a2830", 1.2, GOLD)
    for x in (-3.4, 3.4):
        u = 15.56 - x
        r.fill(GOLD, r.box(u - 1.34, 0, u + 1.34, 2.9))
        r.fill(TEAL, r.oval(u, 2.9, 1.3, 0.8) * r.box(u - 1.34, 2.9, u + 1.34, 3.8))
    r.fill(GOLD, r.box(14.26, 0.9, 16.86, 3.5))
    op.pane(r, 14.41, 1.02, 16.71, 3.35, lights=False)
    r.light(r.box(14.41, 1.02, 16.71, 3.35), "#cfdce0", 0.3)
    r.fill(GOLD, r.oval(15.56, 4.6, 0.62, 0.62))                                  # the lobby clock, twenty past seven
    r.fill(PANEL, r.oval(15.56, 4.6, 0.5, 0.5))
    r.fill("#1c1c22", r.line(15.56, 4.6, 15.34, 4.38, 0.06) + r.line(15.56, 4.6, 15.95, 4.42, 0.04))
    for n, x in enumerate((-11.8, 11.8)):
        poster(r, 15.56 - x - 0.75, 1.4, 15.56 - x + 0.75, 3.5, n * 3)
    p["carpet"] = r = ot.block(s, "lobby carpet", 31.12, VES - BACK + 3.66, 22)     # v = VES + 3.66 - z
    d = VES - BACK + 3.66
    r.fill(CARPET)
    r.mottle(0.12, 0.12, 0.12)
    y = 0.5
    k = 0
    while y < d:
        x = 0.5 + 0.55 * (k % 2)
        while x < 31.12:
            r.fill("#a8632c", r.poly([(x, y - 0.22), (x + 0.22, y), (x, y + 0.22), (x - 0.22, y)]))
            x += 1.1
        y += 0.55
        k += 1
    for a, b, c, e, col in ((3.56, 27.56, 4.66, 10.66, "#c89b3c"), (4.06, 27.06, 5.06, 10.26, CARPET)):
        r.fill(col, r.box(a, c, b, e))
    r.fill(TEAL, r.oval(15.56, 7.66, 3.2, 2.2))
    r.fill("#c89b3c", r.oval(15.56, 7.66, 1.9, 1.3))
    r.shade(r.oval(12.2, 4.4, 2.0, 1.0, 0.8) + r.oval(19.0, 4.4, 2.0, 1.0, 0.8), "#2a0c10", 0.3)   # worn to the doors
    for x, y in ((14.0, 9.9), (17.4, 10.3), (16.2, 9.5), (13.1, 10.6)):
        r.fill("#f0e4b0", r.oval(x, y, 0.06, 0.05))                                # spilt popcorn
    p["ceiling"] = r = ot.block(s, "lobby ceiling", 31.12, S - BACK, 16)
    r.fill("#e2d8c0")
    r.mottle(2.0, 2.0, 0.06)
    for i in range(8):
        for j in range(3):
            r.raised(0.3 + 3.87 * i, 0.5 + 3.8 * j, 3.6 + 3.87 * i, 3.9 + 3.8 * j, 0.14, sunk=True)
            r.fill(GOLD, r.oval(1.95 + 3.87 * i, 2.2 + 3.8 * j, 0.55, 0.55))
            r.fill("#fff0b8", r.oval(1.95 + 3.87 * i, 2.2 + 3.8 * j, 0.3, 0.3))
    p["pier"] = r = ot.block(s, "pier", 0.66, CEIL - FLOOR, 44)
    r.fill(LIGHT)
    r.mottle(0.3, 0.9, 0.1)
    for x in (0.2, 0.33, 0.46):
        r.shade(r.box(x - 0.025, 0.7, x + 0.025, 5.7), "#6a5c44", 0.5)
    r.fill(CRIMSON, r.box(0, 0, 0.66, 0.6))
    r.fill(GOLD, r.box(0, 0.6, 0.66, 0.7) + r.box(0, 5.8, 0.66, 6.05))
    p["counter"] = r = ot.block(s, "counter", 6.4, 1.08, 60)
    r.fill(CRIMSON)
    for k in range(5):
        r.raised(0.15 + 1.25 * k, 0.16, 1.2 + 1.25 * k, 0.9, 0.04, sunk=True)
        r.fill(GOLD, r.oval(0.68 + 1.25 * k, 0.53, 0.2, 0.2))
    r.fill(GOLD, r.box(0, 0.96, 6.4, 1.08) + r.box(0, 0, 6.4, 0.08))
    p["marble"] = r = ot.flat(s, "counter top", "#e6e0d2", 0.16)
    p["popper"] = r = ot.block(s, "popcorn machine", 1.8, 0.72, 90)
    r.fill(CRIMSON)
    r.fill("#f0c870", r.box(0.1, 0.08, 1.7, 0.56))
    for _ in range(150):
        x, y = float(r.rng.uniform(0.16, 1.64)), float(abs(r.rng.normal(0, 0.1)) + 0.1)
        r.fill(("#fff4cc", "#f8e090", "#e8c060")[int(r.rng.integers(3))], r.oval(x, min(y, 0.42), 0.04, 0.035))
    r.fill("#8a8f94", r.box(0.75, 0.38, 1.05, 0.54))
    r.fill(GOLD, r.box(0.88, 0.08, 0.92, 0.56))
    r.fill(PANEL, r.box(0.2, 0.6, 1.6, 0.68))
    p["candy"] = r = ot.block(s, "candy case", 2.2, 0.56, 90)
    r.fill(GOLD)
    r.fill("#2a3a40", r.box(0.07, 0.06, 2.13, 0.5))
    for i in range(14):
        for j in range(2):
            c = ("#d84a3a", "#f0b830", "#3a8a5a", "#e8e0d0", "#6a3a8a", "#2a6ab0")[(i * 5 + j * 2) % 6]
            r.fill(c, r.box(0.14 + 0.14 * i, 0.1 + 0.2 * j, 0.25 + 0.14 * i, 0.23 + 0.2 * j))
    r.light(r.line(0.3, 0.06, 0.8, 0.5, 0.06) + r.line(1.5, 0.06, 2.0, 0.5, 0.04), "#e8f4f4", 0.35)
    p["leaf"] = r = ot.block(s, "lobby door leaf", 1.06, 2.52, 56)
    cv.door(r, 0.04, 0.0, 1.02, 2.46, "#641c23", pair=False)
    return p


def outside(t, p, far):
    # ground floor wings and the vestibule
    for a, b in ((W, -7.6), (7.6, E)):
        t.face("south", a, b, 0, 5.6, S, p["front"], W, E, 0)
    t.face("south", -7.6, 7.6, 3.55, 5.6, S, p["front"], W, E, 0)
    if far:                                                                       # the recess is painted flat
        t.face("south", -7.6, 7.6, 0, 3.55, S - 0.05, p["inner"], whole=True)
    else:
        t.wall("south", VES + 0.18, -7.6, 7.6, FL, 3.55, p["inner"], DOORS, Y0=0.0)
    for way, x in () if far else (("east", -7.6 + T / 2), ("west", 7.6 - T / 2)):
        t.face(way, VES, S, 0, 3.55, x, p["cheek"], VES, S, 0)
    if not far:
        t.flat_up(-7.6, 7.6, VES, S, FL, p["terrazzo"], whole=True)
        t.flat_up(-7.6, 7.6, VES, S, 3.55, p["soffit"], down=True, whole=True)
    # the upper front
    t.face("south", W, E, 5.6, FACADE, SKIN, p["upper"], whole=True)
    t.box((0, 16.4, S - 0.05), (32.3, 0.44, 0.62), p["cope"], sides="SEWU" if not far else "S")
    for w, y, z in ((17.2, 17.05, S - 0.06), (9.4, 17.95, S - 0.05)):
        t.box((0, y, z), (w, 0.9, 0.58), p["crown"], sides="SNEWU", per={"E": p["cope"], "W": p["cope"], "U": p["cope"]})
    for w, h, d, y in ((17.6, 0.18, 0.64, 17.56), (9.8, 0.24, 0.68, 18.48)):      # the two brass ledges: their tops are what you stand on
        t.box((0, y, S - 0.02), (w, h, d), p["gold"], sides="S" if far else "SNEWU")
    for x, w, h in ((-15.3, 1.4, 16.5), (-11.6, 1.0, 16.5), (-7.9, 1.1, 16.8), (-3.8, 1.3, 17.6), (3.8, 1.3, 17.6),
                    (7.9, 1.1, 16.8), (11.6, 1.0, 16.5), (15.3, 1.4, 16.5)):
        if far and abs(x) > 8:
            continue
        t.box((x, (5.6 + h) / 2, S - 0.02), (w, h - 5.6, 0.42), p["pilaster"], sides="S" if far else "SEWU",
              per={"U": p["cope"]})
    # lobby block flanks, its parapet and roof
    for way, x in (("west", W), ("east", E)):
        t.face(way, BACK, S, 0, FACADE + 0.45, x, p["flank"], BACK, S, 0)
        t.face(way, BACK, S, FACADE + 0.45, PARAPET, x, p["cope"], ground=False)
        t.face("east" if way == "west" else "west", BACK, S, FACADE, PARAPET, x + (T if way == "west" else -T), p["cope"], ground=False)
    for a, b in ((W, W + T), (E - T, E)):
        t.flat_up(a, b, BACK, S, PARAPET, p["cope"], whole=True)
        t.face("south", a, b, FACADE, PARAPET, S, p["cope"], whole=True)
        t.face("north", a, b, AUD, PARAPET, BACK, p["cope"], whole=True)
    t.face("north", W + T, E - T, AUD, FACADE + 0.2, BACK, p["cope"])
    t.flat_up(W + T, E - T, BACK, SKIN, FACADE + 0.2, p["roof"], whole=True)
    # the auditorium and the fly tower
    t.face("west", N, BACK, 0, AUD, W, p["brick w"], whole=True)
    t.face("east", N, BACK, 0, AUD, E, p["brick e"], whole=True)
    t.face("north", W, E, 0, AUD, N, p["rear"], whole=True)
    if far:
        t.flat_up(W, E, N, BACK, AUD + 0.26, p["roof"], whole=True)
    else:                                                                         # the wall's top, and the roof a step up inside it
        t.flat_up(W, E, N, BACK, AUD, p["cope"], whole=True)
        t.box((0, AUD + 0.13, (N + BACK) / 2), (31.2, 0.26, BACK - N - 0.8), p["cope"], sides="SNEWU", per={"U": p["roof"]})
        t.box((0, AUD + 0.12, N + 0.24), (32.16, 0.24, 0.56), p["cope"], sides="SNEWU")
    for way, at, a, b in (("south", -11.3, -10.8, 10.8), ("north", -17.3, -10.8, 10.8), ("east", 10.8, -17.3, -11.3), ("west", -10.8, -17.3, -11.3)):
        if way in ("south", "north"):
            t.face(way, a, b, AUD, FLY, at, p["fly"], whole=True, ground=False)
        else:
            t.face(way, a, b, AUD, FLY, at, p["fly"], a, a + 21.6, AUD, ground=False)
    t.box((0, FLY + 0.14, -14.3), (22.0, 0.28, 6.4), p["cope"], sides="SNEWU", per={"U": p["roof"]})
    # the marquee
    cv.prism(t, [p["marq front"], p["marq side"], None, p["marq side"]], MARQ, 3.45, 5.81, top=p["marq top"], under=p["marq under"] if far else None)
    if not far:
        for y0, y1, under in ((3.45, 3.73, p["marq under"]), (5.27, 5.61, p["gold"])):
            cv.prism(t, [p["rim front"], p["rim side"], None, p["rim side"]], RIM, y0, y1, top=p["gold"], under=under)
    # the blade and its finial
    t.box((0, 11.7, S + 1.1), (0.72, 12.0, 2.2), p["blade"], sides="EW" if far else "SEWN", per={"S": p["blade edge"], "N": p["blade edge"]})
    t.box((0, 17.85, S + 1.1), (0.84, 0.5, 2.36), p["gold"], sides="SNEWU")
    t.box((0, 18.455, S + 0.95), (0.62, 0.71, 1.6), p["finial"], sides="SNEWU", per={"S": p["gold"], "N": p["gold"], "U": p["gold"]})
    # the ticket booth
    if far:
        return
    t.box((0, FLOOR + 1.16, 16.1), (1.9, 2.32, 1.7), p["booth"], sides="SNEW")
    t.box((0, FLOOR + 2.54, 16.1), (2.1, 0.52, 1.9), p["cap"], sides="SNEWUD", per={"U": p["marq top"], "D": p["gold"]})
    for rx, mx in ((-6.8, -6.2), (-2.6, -2.6), (2.6, 2.6), (6.8, 6.2)):
        cv.strut(t, p["steel"], (rx, 8.2, SKIN), (mx, 5.75, S + 3.1), 0.1)
    for x in (-3.4, 3.4):                                                         # the door reveals
        a, b = x - 1.2, x + 1.2
        t.face("east", VES - 0.18, VES + 0.18, FL, FLOOR + 2.6, a, p["gold"], whole=True)
        t.face("west", VES - 0.18, VES + 0.18, FL, FLOOR + 2.6, b, p["gold"], whole=True)
        t.flat_up(a, b, VES - 0.18, VES + 0.18, FLOOR + 2.6, p["gold"], down=True, whole=True)


def inside(t, p):
    a, b = W + T, E - T
    d = VES - BACK + 3.66
    # one carpet over the lobby and the two wings beside the vestibule
    for x0, x1, z0, z1 in ((a, b, BACK, VES - 0.18), (a, -7.6 - T / 2, VES - 0.18, S - T), (7.6 + T / 2, b, VES - 0.18, S - T)):
        pts = [(x0, FL, z1), (x1, FL, z1), (x1, FL, z0), (x0, FL, z0)]
        sh.shape(t, p["carpet"], pts, [(q[0] - a, min(d, max(0, VES + 3.66 - q[2]))) for q in pts], 1.0)
    for x in (-3.4, 3.4):
        t.flat_up(x - 1.2, x + 1.2, VES - 0.18, VES + 0.18, FL, p["gold"], whole=True)
    for x0, x1, z1 in ((a, b, VES - 0.18), (a, -7.6 - T / 2, S - T), (7.6 + T / 2, b, S - T)):
        t.flat_up(x0, x1, BACK if z1 < VES else VES - 0.18, z1, CEIL, p["ceiling"], down=True, whole=True)
    t.face("south", a, b, FLOOR, CEIL, BACK, p["back wall"], whole=True)
    t.face("east", BACK, S - T, FLOOR, CEIL, a, p["side wall"], whole=True)
    t.face("west", BACK, S - T, FLOOR, CEIL, b, p["side wall"], whole=True)
    mid = 7.6 + T / 2
    for x0, x1, y0, y1 in wall_pieces(-mid, mid, FLOOR, CEIL, DOORS):
        t.face("north", x0, x1, y0, y1, VES - 0.18, p["front wall"], a, b, FLOOR)
    # the front wall is one picture across the lobby: the part over the doors and the two wings
    for x0, x1 in ((a, -7.6 - T / 2), (7.6 + T / 2, b)):
        t.face("north", x0, x1, FLOOR, CEIL, S - T, p["front wall"], a, b, FLOOR)
    for way, x in (("west", -7.6 - T / 2), ("east", 7.6 + T / 2)):
        t.face(way, VES - 0.18, S - T, FLOOR, CEIL, x, p["side wall"], VES - 6.0, VES + 6.0, FLOOR)
    for x in (-10.4, 10.4):
        for z in (7.4, 11.4):
            t.box((x, (FLOOR + CEIL) / 2, z), (0.66, CEIL - FLOOR, 0.66), p["pier"], sides="SNEW")
    t.box((0, FLOOR + 0.54, 8.6), (6.4, 1.08, 1.4), p["counter"], sides="SNEW")
    t.box((0, FLOOR + 1.12, 8.6), (6.6, 0.1, 1.56), p["marble"], sides="SNEWU")
    t.box((-1.6, FLOOR + 1.53, 8.6), (1.8, 0.72, 0.92), p["popper"], sides="SNEWU", per={"U": p["gold"]})
    t.box((1.6, FLOOR + 1.45, 8.6), (2.2, 0.56, 0.92), p["candy"], sides="SNEWU", per={"U": p["gold"]})
    for dx in (-3.4, 3.4):
        for ds in (-1, 1):
            t.box((dx + ds * 1.12, FLOOR + 1.28, VES - 0.71), (0.08, 2.52, 1.06), p["leaf"], sides="EW")


def model(t, p, st, far):
    outside(t, p, far)
    if far:
        return
    t.inside()
    inside(t, p)


ot.build(__file__, "oxgate_movie_palace", {"": {"seed": 41}}, paint, model,
         "Oxgate's movie palace on Main Street, painted: cream terracotta front with teal and gold, a blank bulb-lit marquee "
         "and blade, the ticket booth and vestibule with its picture bills, two open lobby doors, the walkable lobby with its "
         "popcorn counter, brick auditorium and fly tower behind.")
