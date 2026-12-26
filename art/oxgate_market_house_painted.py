"""Oxgate's 1894 Market House, painted: brick, limestone, the windows and the produce are pictures.

Run with:  python3 art/build.py oxgate_market_house_painted
Today's shape and solid (art/oxgate_market_house.py). Market morning: the egg seller's crates are out under the north
awning first, apples and squash on the others, sacks and scales by the walls inside, and a blank notice board.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import oc_civic as cv
import oc_painter as op
import oc_shape as sh
import oc_trade as ot

RED, LIME, GREEN, CREAM = "#8f3b2b", "#d1c9b8", "#1e4d34", "#f0eadc"
W, E, N, S, TH = -6.1, 6.1, -10.8, 10.8, 0.36
EAVE, RIDGE, PH = 6.4, 9.67, 3.84
PORTAL = [(0.0, 4.2, 0.04, PH)]
SIDE = [(0.0, 1.7, 0.04, 2.44)]
STEPS = ((6.51, 6.4, 7.18), (5.11, 7.18, 7.98), (3.66, 7.98, 8.78), (2.16, 8.78, 9.58), (1.15, 9.58, 10.34))
FAR_STEPS = ((5.11, 6.4, 7.98), (2.9, 7.98, 9.2), (1.15, 9.2, 10.34))


def paint(s, st):
    p = {}
    p["end"] = r = ot.block(s, "market front", E - W, EAVE, 46)
    cv.brickwork(r, RED)
    cv.limestone(r.cut(0, 0, r.mw, 1.05, name="plinth"), 1.3, 0.52, LIME)
    r.shade(r.box(0, 1.0, 12.2, 1.1), "#4a4030", 0.45)
    for u in (1.95, 10.25):
        cv.arched(r, u, 1.58, 1.6, 2.55)
    for u in (3.76, 8.44):                                                      # the rusticated piers
        cv.limestone(r.cut(u - 0.24, 0, u + 0.24, PH, name="pier"), 0.48, 0.48, "#c4bba8")
        r.raised(u - 0.24, 0, u + 0.24, PH, 0.05)
    r.fill(LIME, r.box(3.52, PH, 8.68, PH + 0.44))
    r.raised(3.52, PH, 8.68, PH + 0.44, 0.07)
    r.fill("#ddd6c4", r.box(5.88, PH + 0.04, 6.32, PH + 0.62))
    r.raised(5.88, PH + 0.04, 6.32, PH + 0.62, 0.05)
    r.fill(LIME, r.box(3.52, 4.67, 8.68, 5.63))
    r.fill("#f2ede0", r.box(3.7, 4.81, 8.5, 5.49))
    r.raised(3.7, 4.81, 8.5, 5.49, 0.06, sunk=True)
    for u in (4.3, 7.9):
        r.drip(u, 4.7, 0.9, 0.18, "#5a4a38", 0.4)
    cv.grime(r, 7)
    p["gable"] = r = ot.block(s, "stepped gable", 13.1, 4.0, 46)
    cv.brickwork(r, RED)
    for half, y0, y1 in STEPS:
        r.fill(LIME, r.box(6.55 - half, y1 - 6.4 - 0.15, 6.55 + half, y1 - 6.4))
        r.shade(r.box(6.55 - half, y1 - 6.4 - 0.24, 6.55 + half, y1 - 6.4 - 0.15), "#2c1c14", 0.45)
    r.fill(LIME, r.oval(6.55, 1.25, 0.76, 0.76))
    r.fill("#2a2c30", r.oval(6.55, 1.25, 0.55, 0.55))
    r.fill("#56707e", r.oval(6.55, 1.25, 0.5, 0.5))
    r.fill(CREAM, r.box(6.02, 1.22, 7.08, 1.28))
    r.fill(CREAM, r.box(6.52, 0.72, 6.58, 1.78))
    r.drip(6.55, 0.5, 0.5, 0.35, "#3a2a20", 0.4)
    r.mottle(2.5, 1.5, 0.07)
    p["flank"] = r = ot.block(s, "flank", S - N, EAVE, 46)
    cv.brickwork(r, RED)
    cv.limestone(r.cut(0, 0, r.mw, 1.05, name="plinth flank"), 1.35, 0.52, LIME)
    r.shade(r.box(0, 1.0, r.mw, 1.1), "#4a4030", 0.45)
    for z in (-8.5, -4.25, 0.0, 4.25, 8.5):
        cv.arched(r, z - N, 4.05, 2.1, 1.82)
    for z in (-10.6, -6.4, -2.1, 2.1, 6.4, 10.6):
        cv.pilaster(r, z - N, 0.44, 1.05, EAVE, "#6e2b1f")
    cv.band(r, EAVE - 0.26, EAVE)
    r.fill(LIME, r.box(9.75, 2.44, 11.85, 2.7))
    r.raised(9.75, 2.44, 11.85, 2.7, 0.04)
    r.shade(r.box(0, 2.9, r.mw, 3.6) * op.ramp(r.Y, 2.9, 3.6), "#3a2a20", 0.35)    # under the awning
    cv.grime(r, 12)
    p["stone"] = r = ot.strip(s, "coping", 4.0, 0.5, 60)
    cv.limestone(r, 1.0, 0.5, LIME)
    r.mottle(0.6, 0.3, 0.09)
    p["slate"] = r = ot.strip(s, "slate", 8.0, 7.3, 36)
    op.shingles(r, "#3a414c", row=0.32, tab=0.42)
    r.mottle(2.0, 2.0, 0.12, warm=False)
    for _ in range(9):
        r.drip(float(r.rng.uniform(0, 8)), float(r.rng.uniform(4, 7.3)), float(r.rng.uniform(1, 3)), 0.25, "#7d8a78", 0.3)
    p["boards"] = r = ot.strip(s, "roof boards", 8.0, 7.3, 24)
    r.fill("#8a6a45")
    r.mottle(2.0, 0.6, 0.12)
    for k in range(25):
        r.shade(r.box(0, 0.3 * k, 8, 0.3 * k + 0.04), "#2c1c0c", 0.5)
    for k in range(5):
        r.fill("#4a3420", r.box(1.6 * k, 0, 1.6 * k + 0.2, 7.3))
    p["monitor"] = r = ot.block(s, "clerestory", 16.8, 1.36, 34)
    cv.brickwork(r, "#6e2b1f")
    ot.glazing(r, 0.4, 0.5, 16.4, 1.24, 8, CREAM, lit=False)
    r.fill(LIME, r.box(0, 0.34, 16.8, 0.46))
    p["green"] = r = ot.strip(s, "green board", 4.0, 0.22, 90)
    r.fill(GREEN)
    r.mottle(0.5, 0.2, 0.15)
    r.fill("#c9b97a", r.box(0, 0.03, 4, 0.06))
    p["oak"] = r = ot.strip(s, "oak", 4.0, 0.9, 60)
    r.fill("#7c5734")
    r.mottle(1.0, 0.1, 0.18)
    for k in range(1, 6):
        r.shade(r.box(0, 0.16 * k, 4, 0.16 * k + 0.015), "#2a1808", 0.55)
    p["counter"] = r = ot.block(s, "stall counter", 3.6, 0.92, 60)
    r.fill("#7c5734")
    r.mottle(0.1, 0.8, 0.16)
    for k in range(4):
        r.raised(0.12 + 0.87 * k, 0.12, 0.87 + 0.87 * k, 0.8, 0.05, sunk=True)
    r.fill("#26302a", r.box(1.1, 0.3, 1.75, 0.68))                              # a chalk slate with prices wiped half off
    for k in range(3):
        r.fill("#c9c9bc", r.line(1.18, 0.4 + 0.1 * k, 1.66 - 0.1 * k, 0.4 + 0.1 * k, 0.025), 0.8)
    cv.grime(r, 2, 0.4)
    p["cream"] = ot.flat(s, "cream", CREAM, 0.1)
    p["iron"] = ot.flat(s, "iron", "#212429", 0.14)
    for name, fruit, leaf in (("apples", "#bf3426", "#e8b06a"), ("squash", "#d97a21", "#f0c060"), ("greens", "#397335", "#8fbe5a"), ("eggs", "#e8dcc0", "#fff8e8")):
        p[name] = r = ot.block(s, name, 0.7, 2.3, 56)
        r.fill("#b08956")
        for k in range(3):
            y = 0.12 + 0.74 * k
            r.fill("#3a2614", r.box(0.05, y, 0.65, y + 0.6))
            for row in range(4):
                for col in range(4):
                    x, z = 0.13 + 0.15 * col + float(r.rng.uniform(-0.02, 0.02)), y + 0.08 + 0.145 * row
                    r.fill(fruit, r.oval(x, z, 0.078, 0.072))
                    r.fill(leaf, r.oval(x - 0.02, z + 0.025, 0.028, 0.022), 0.8)
    p["crate"] = r = ot.block(s, "crate side", 2.3, 0.28, 56)
    r.fill("#b08956")
    r.mottle(0.3, 0.1, 0.16)
    for k in range(3):
        r.shade(r.box(0.02 + 0.77 * k, 0.1, 0.72 + 0.77 * k, 0.14), "#3a2614", 0.8)
        r.shade(r.box(0.73 + 0.77 * k, 0, 0.79 + 0.77 * k, 0.28), "#20140a", 0.8)
    p["awning"] = r = ot.block(s, "stall awning", 1.76, 3.5, 40)
    for k in range(8):
        r.fill(GREEN if k % 2 == 0 else CREAM, r.box(0, 0.4375 * k, 1.76, 0.4375 * k + 0.4375))
    r.mottle(0.5, 0.5, 0.1)
    p["floor"] = r = ot.block(s, "flags", E - W, S - N, 30)
    r.fill("#948f85")
    r.mottle(1.4, 1.4, 0.13)
    for k in range(25):
        r.fill("#6d695f", r.box(0, 0.9 * k, 12.2, 0.9 * k + 0.04))
        for j in range(9):
            x = 1.45 * j + (0.7 if k % 2 else 0.0)
            r.fill("#6d695f", r.box(x, 0.9 * k, x + 0.04, 0.9 * k + 0.9))
    r.shade(r.box(4.6, 0, 7.6, 21.6), "#57473a", 0.14)                          # worn down the middle
    for _ in range(60):                                                         # straw and fallen leaves
        x, z = float(r.rng.uniform(2, 10)), float(r.rng.uniform(0.5, 21))
        r.fill("#c7ab5c" if r.rng.random() < 0.7 else "#4f7a3a", r.line(x, z, x + float(r.rng.uniform(-0.25, 0.25)), z + float(r.rng.uniform(-0.2, 0.2)), 0.035), 0.7)
    p["apron"] = r = ot.block(s, "apron", 17.2, 23.6, 16)
    r.fill("#73706a")
    r.mottle(2.0, 2.0, 0.13)
    r.mottle(0.3, 0.3, 0.07)
    for k in range(1, 8):
        r.fill("#57544e", r.box(0, 3.0 * k, 17.2, 3.0 * k + 0.08))
    for _ in range(14):
        r.fill("#4a4438", r.oval(float(r.rng.uniform(1, 16)), float(r.rng.uniform(1, 22)), float(r.rng.uniform(0.2, 0.8)), float(r.rng.uniform(0.15, 0.6))), 0.3)
    for name, long, holes in (("in end", E - W - 2 * TH, "end"), ("in flank", S - N - 2 * TH, "flank")):
        p[name] = r = ot.block(s, name, long, EAVE, 26)
        r.fill("#d9cdb4")
        r.mottle(1.6, 1.6, 0.09)
        cv.brickwork(r.cut(0, 0, long, 1.7, name="dado " + name), "#8a4434")
        r.fill(LIME, r.box(0, 1.7, long, 1.86))
        if holes == "end":
            for u in (1.59, 9.89):
                cv.arched(r, u, 1.58, 1.6, 2.55, lit=False, day=True)
        else:
            for z in (-8.5, -4.25, 0.0, 4.25, 8.5):
                cv.arched(r, z - N - TH, 4.05, 2.1, 1.82, lit=False, day=True)
            for u in (0.9, 8.4, 12.2, 19.6):                                    # sacks and a platform scale by the wall
                for j, c in enumerate(("#b49a6a", "#a3875a", "#c2aa78")):
                    r.fill(c, r.oval(u + 0.42 * j - 0.4, 0.34 + 0.06 * (j % 2), 0.26, 0.4))
                    r.shade(r.oval(u + 0.42 * j - 0.4, 0.72 + 0.06 * (j % 2), 0.1, 0.07), "#4a3618", 0.7)
        ot.under(r, 0.35, 1.0)
    p["lamp"] = r = ot.block(s, "globe", 0.3, 0.3, 100)
    r.fill("#fff0c0")
    r.fill("#fffbe6", r.oval(0.13, 0.17, 0.08, 0.08))
    op.glows(r, 0.02, 0.02, 0.28, 0.28)
    p["copper"] = r = ot.strip(s, "copper", 3.0, 1.0, 60)
    r.fill("#4b8274")
    r.mottle(0.3, 0.8, 0.18, warm=False)
    for k in range(10):
        r.shade(r.box(0.3 * k, 0, 0.3 * k + 0.035, 1), "#14342c", 0.55)
    for _ in range(9):
        r.drip(float(r.rng.uniform(0, 3)), 1.0, float(r.rng.uniform(0.4, 1)), 0.1, "#a8d0bc", 0.5)
    p["bronze"] = r = ot.strip(s, "bronze", 2.4, 0.5, 60)
    r.fill("#a57c34")
    r.mottle(0.3, 0.3, 0.2)
    r.fill("#e0bc6a", r.box(0, 0.06, 2.4, 0.1))
    p["notice"] = r = ot.block(s, "notice board", 1.6, 1.02, 70)
    r.fill(GREEN)
    r.fill("#f2ede0", r.box(0.08, 0.08, 1.52, 0.94))
    r.raised(0.08, 0.08, 1.52, 0.94, 0.04, sunk=True)
    r.mottle(0.4, 0.3, 0.08)
    for x, y, c in ((0.2, 0.5, "#e6d38a"), (0.62, 0.2, "#d9e2e6"), (1.08, 0.46, "#e8c4b0")):   # handbills, no words
        r.fill(c, r.box(x, y, x + 0.32, y + 0.38))
        r.fill("#8c3a30", r.oval(x + 0.16, y + 0.35, 0.02, 0.02))
        for k in range(4):
            r.shade(r.box(x + 0.04, y + 0.06 + 0.06 * k, x + 0.28 - 0.04 * (k % 2), y + 0.08 + 0.06 * k), "#4a4a48", 0.5)
    return p


def twice(t, r, pts, at):
    """A thin face seen from both sides."""
    sh.shape(t, r, pts, at)
    sh.shape(t, r, [pts[1], pts[0], pts[3], pts[2]], [at[1], at[0], at[3], at[2]])


def slopes(t, r, half, eave, ridge, z0, z1, under=None):
    L, run = z1 - z0, math.hypot(half, ridge - eave)
    uv = [(0, 0), (L, 0), (L, run), (0, run)]
    for x, a, b in ((-half, z0, z1), (half, z1, z0)):
        sh.shape(t, r, [(x, eave, a), (x, eave, b), (0, ridge, b), (0, ridge, a)], uv)
        if under:
            sh.shape(t, under, [(x, eave - 0.14, b), (x, eave - 0.14, a), (0, ridge - 0.18, a), (0, ridge - 0.18, b)], uv, 0.7)


def gables(t, p, far):
    for way, z, inner in (("south", S, S - TH), ("north", N, N + TH)):
        other = "north" if way == "south" else "south"
        for half, y0, y1 in (FAR_STEPS if far else STEPS):
            t.face(way, -half, half, y0, y1, z, p["gable"], -6.55, 6.55, 6.4)
            t.face(other, -half, half, y0, y1, inner, p["gable"], -6.55, 6.55, 6.4, ground=False)
        if far:
            continue
        lo, hi = min(z, inner) - 0.06, max(z, inner) + 0.06
        for i, (half, y0, y1) in enumerate(STEPS):                              # the coping on each step
            up = STEPS[i + 1][0] if i + 1 < len(STEPS) else 0.0
            for a, b in ((-half - 0.06, -up), (up, half + 0.06)) if up else ((-half - 0.06, half + 0.06),):
                t.flat_up(a, b, lo, hi, y1, p["stone"], whole=True)
            for way2, x in (("west", -half), ("east", half)):
                t.face(way2, min(z, inner), max(z, inner), y0, y1, x, p["stone"], whole=True, ground=False)


def cupola(t, p, far):
    t.box((0, 10.88, 0), (2.28, 0.6, 2.28), p["stone"], sides="SNEWU")
    if not far:
        for k in range(8):
            a = (2 * k + 1) * math.pi / 8
            cv.post(t, 0.92 * math.cos(a), 0.92 * math.sin(a), 11.18, 12.16, 0.13, p["cream"])
        sh.round_wall(t, p["bronze"], 0, 0, 0.3, 11.42, 11.88, 6)
        sh.cap(t, p["bronze"], 0, 0, 0.3, 11.88, 6)
        cv.post(t, 0, 0, 11.88, 12.16, 0.08, p["iron"])
    else:
        cv.post(t, 0, 0, 11.18, 12.16, 0.7, p["cream"])
    n = 6 if far else 8
    for r0, y0, r1, y1 in ((1.18, 12.14, 0.56, 12.66), (0.56, 12.66, 0.1, 12.9)):
        for k in range(n):
            a, b = 2 * math.pi * (k + 0.5) / n, 2 * math.pi * (k + 1.5) / n
            pa, pb = (math.cos(a), math.sin(a)), (math.cos(b), math.sin(b))
            u = 3.0 / n
            sh.shape(t, p["copper"], [(r0 * pb[0], y0, r0 * pb[1]), (r0 * pa[0], y0, r0 * pa[1]), (r1 * pa[0], y1, r1 * pa[1]), (r1 * pb[0], y1, r1 * pb[1])],
                     [(k * u, 0), (k * u + u, 0), (k * u + u, 0.8), (k * u, 0.8)])
    if not far:
        sh.cap(t, p["copper"], 0, 0, 1.18, 12.14, 8, turn=math.pi / 8)
        cv.post(t, 0, 0, 12.88, 13.17, 0.08, p["bronze"])


def outside(t, p, far):
    if not far:
        t.flat_up(-8.6, 8.6, -11.8, 11.8, 0.02, p["apron"], whole=True)
    for way, z in (("south", S), ("north", N)):
        t.wall(way, z, W, E, 0, EAVE, p["end"], [] if far else PORTAL, Y0=0)
    for way, x in (("west", W), ("east", E)):
        t.wall(way, x, N, S, 0, EAVE, p["flank"], [] if far else SIDE, Y0=0)
    gables(t, p, far)
    slopes(t, p["slate"], 6.45, EAVE + 0.02, RIDGE, N + 0.3, S - 0.3)
    # the clerestory and its own little roof
    for way, x in (("west", -1.7), ("east", 1.7)):
        t.face(way, -8.4, 8.4, 8.96, 10.33, x, p["monitor"], whole=True, ground=False)
    for way, z in (("south", 8.4), ("north", -8.4)):
        t.face(way, -1.7, 1.7, 8.96, 10.33, z, p["monitor"], -8.4, 8.4, ground=False)
    slopes(t, p["slate"], 2.05, 10.34, 10.95, -8.65, 8.65)
    for z, a in ((8.4, 1), (-8.4, -1)):
        sh.shape(t, p["monitor"], [(-1.7 * a, 10.33, z), (1.7 * a, 10.33, z), (0, 10.93, z)], [(0, 0), (3.4, 0), (1.7, 0.4)])
    cupola(t, p, far)
    # the side awnings
    for side in (-1, 1):
        x0, x1 = 6.1 * side, 8.25 * side
        a, b = N + 0.45, S - 0.45
        za, zb = (a, b) if side < 0 else (b, a)
        uv = [(0, 0), (b - a, 0), (b - a, 2.27), (0, 2.27)]
        sh.shape(t, p["slate"], [(x1, 2.86, za), (x1, 2.86, zb), (x0, 3.58, zb), (x0, 3.58, za)], uv)
        if not far:
            sh.shape(t, p["boards"], [(x1, 2.74, zb), (x1, 2.74, za), (x0, 3.46, za), (x0, 3.46, zb)], uv, 0.7)
        t.face("west" if side < 0 else "east", a, b, 2.66, 2.86, x1, p["green"], whole=True, ground=False)
        for z in (a, b):
            twice(t, p["green"], [(x0, 3.46, z), (x1, 2.66, z), (x1, 2.86, z), (x0, 3.58, z)], [(0, 0), (2.2, 0), (2.2, 0.2), (0, 0.12)])
        if far:
            continue
        for tz in (-10.1, -6.4, -2.1, 2.1, 6.4, 10.1):
            xa, xb = 6.14 * side, 8.13 * side
            twice(t, p["iron"], [(xa, 4.52, tz), (xb, 2.89, tz), (xb, 2.95, tz), (xa, 4.6, tz)], [(0, 0), (1, 0), (1, 0.1), (0, 0.1)])
        for i, tz in enumerate((-8.3, -4.25, 4.25, 8.3)):
            fruit = ("eggs" if side < 0 else "greens") if i == 0 else ("apples", "squash", "greens")[(i + (side > 0)) % 3]
            x = 7.25 * side
            t.box((x, 0.78, tz), (1.08, 0.08, 2.35), p["oak"], sides="SNEWUD")
            for dz in (-0.98, 0.98):
                t.box((x, 0.39, tz + dz), (0.94, 0.74, 0.1), p["oak"], sides="SN")
            crates(t, p, x, 0.82, tz, 0.72, 2.0, p[fruit])


def crates(t, p, x, y, z, w, d, top):
    for way, at in (("south", z + d / 2), ("north", z - d / 2)):
        t.face(way, x - w / 2, x + w / 2, y, y + 0.28, at, p["crate"], x - w / 2, x - w / 2 + 2.3, ground=False)
    for way, at in (("west", x - w / 2), ("east", x + w / 2)):
        t.face(way, z - d / 2, z + d / 2, y, y + 0.28, at, p["crate"], whole=True, ground=False)
    t.flat_up(x - w / 2, x + w / 2, z - d / 2, z + d / 2, y + 0.28, top, whole=True)


def stall(t, p, side, z, fruit):
    """side: -1 against the west wall, 1 against the east."""
    cx = side * (6.1 - TH - 1.45)
    x = cx - side * 0.55
    t.box((x, 0.5, z), (0.78, 0.92, 3.6), p["counter"], sides="SNEW", per={"S": p["oak"], "N": p["oak"]})
    t.box((x, 0.99, z), (0.88, 0.07, 3.72), p["cream"], sides="SNEWU")
    crates(t, p, x, 1.02, z, 0.6, 3.0, p[fruit])
    for dz in (-1.75, 1.75):
        cv.post(t, cx - side * 0.85, z + dz, 0.04, 2.8, 0.1, p["oak"])
    xa, xb = cx - side * 0.15 - 0.88, cx - side * 0.15 + 0.88
    for y, down in ((2.85, False), (2.71, True)):
        t.flat_up(xa, xb, z - 1.75, z + 1.75, y, p["awning"], down=down, whole=True)
    for way, at, lo, hi in (("west", xa, z - 1.75, z + 1.75), ("east", xb, z - 1.75, z + 1.75), ("south", z + 1.75, xa, xb), ("north", z - 1.75, xa, xb)):
        t.face(way, lo, hi, 2.71, 2.85, at, p["green"], whole=True, ground=False)


def inside(t, p):
    a, b, c, d = W + TH, E - TH, N + TH, S - TH
    t.flat_up(a, b, c, d, 0.05, p["floor"], whole=True)
    t.wall("north", d, a, b, 0.05, EAVE, p["in end"], PORTAL, Y0=0)
    t.wall("south", c, a, b, 0.05, EAVE, p["in end"], PORTAL, Y0=0)
    for way, x in (("east", a), ("west", b)):
        t.wall(way, x, c, d, 0.05, EAVE, p["in flank"], SIDE, Y0=0)
    slopes_under(t, p["boards"], 6.1, EAVE, RIDGE - 0.14, c, d)
    t.flat_up(-1.7, 1.7, -8.4, 8.4, 8.95, p["boards"], down=True, whole=True)
    for tz in (-7.2, -2.4, 2.4, 7.2):
        t.box((0, 6.28, tz), (b - a, 0.16, 0.14), p["iron"], sides="SND")
        t.box((0, 5.46, tz), (0.05, 1.56, 0.05), p["iron"], sides="SNEW")
        sh.cap(t, p["iron"], 0, tz, 0.3, 4.66, 6, peak=0.14)
        t.box((0, 4.52, tz), (0.28, 0.28, 0.28), p["lamp"], sides="SNEWD")
    fruits = ("apples", "greens", "squash", "squash", "eggs", "apples")
    for i, sz in enumerate((-6.8, -2.5, 5.4)):
        stall(t, p, -1, sz, fruits[i])
        stall(t, p, 1, sz, fruits[3 + i])


def slopes_under(t, r, half, eave, ridge, z0, z1):
    L, run = z1 - z0, math.hypot(half, ridge - eave)
    uv = [(0, 0), (L, 0), (L, run), (0, run)]
    for x, a, b in ((-half, z1, z0), (half, z0, z1)):
        sh.shape(t, r, [(x, eave, a), (x, eave, b), (0, ridge, b), (0, ridge, a)], uv, 0.72)


def kiosk(t, p):
    kx, kz = 7.05, S + 0.55
    for dx in (-0.78, 0.78):
        cv.post(t, kx + dx, kz, 0.02, 2.1, 0.1, p["iron"])
    t.box((kx, 1.48, kz), (1.6, 1.02, 0.1), p["notice"], sides="SNEWD", per={"E": p["green"], "W": p["green"], "D": p["green"]})
    t.box((kx, 2.05, kz), (1.84, 0.1, 0.34), p["copper"], sides="SNEWUD")


def model(t, p, st, far):
    t.stretch = False
    outside(t, p, far)
    if far:
        return
    kiosk(t, p)
    for way, z in (("south", S), ("north", N)):
        cv.reveals(t, way, z, TH, PORTAL, p["stone"])
    for way, x in (("west", W), ("east", E)):
        cv.reveals(t, way, x, TH, SIDE, p["stone"])
    t.inside()
    inside(t, p)


ot.build(__file__, "oxgate_market_house", {"": {"seed": 1894}}, paint, model,
         "Oxgate's 1894 Market House, painted: red brick and limestone, stepped gables with blank frieze plaques, slate roof "
         "with its glazed clerestory and copper bell cupola, side awnings over produce tables, and the walk-through hall "
         "with six stalls.")
