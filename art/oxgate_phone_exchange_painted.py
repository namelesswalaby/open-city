"""Oxgate's telephone exchange, painted: a blind brick switching block in precast piers, and the microwave mast on top.

Run with:  python3 art/build.py oxgate_phone_exchange_painted
Today's shape and solid (art/oxgate_phone_exchange.py). Brick, louvres, the stair slit and the roll door are pictures;
piers, belt, cornice, mast and dishes are shapes. The night man's hard hat and time card are in the vestibule, and the
step is littered with his cigarette ends.
"""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import oc_civic as cv
import oc_painter as op
import oc_shape as sh
import oc_trade as ot
from oxgate_phone_exchange import E, FLOOR_Y, MAST_TOP_Y, N, PARAPET_Y, S, T, W

BRICK, CONC, DARK, GALV, STEEL = "#6f4b3e", "#aca89e", "#7f7c75", "#a4acb4", "#3b4147"
LOW, DECK = 3.6, 22.84
MX, MZ, BASE, TIP = 2.0, -1.0, 1.9, 0.62
VX0, VX1, VZ = -12.0, -7.0, 7.6                                             # the vestibule
DISHES = ((0.0, 38.2, 1.65, 0.0, 1.55), (1.60, 39.8, -0.15, 90.0, 1.40), (-1.70, 34.0, 0.20, -90.0, 1.65), (0.85, 34.4, -1.65, 165.0, 1.30))


def brickface(r, piers, seed_runs=10):
    r.fill(BRICK)
    for j in range(int(r.mh / 0.3) + 1):                                    # courses, two to a painted line
        r.shade(r.box(0, 0.3 * j, r.mw, 0.3 * j + 0.05), "#2e1c16", 0.3)
        r.fill("#8a5e4a", r.box(0, 0.3 * j + 0.12, r.mw, 0.3 * j + 0.2) * (r.noise(1.4, 0.1) > 0.62), 0.4)
    r.mottle(6.0, 4.0, 0.14)
    r.mottle(0.8, 0.5, 0.07)
    for x in piers:                                                         # the dark in each pier's corner
        r.shade(r.box(x - 0.7, 0, x + 0.7, r.mh, 0.2), "#2a1a14", 0.3)
    r.shade(r.box(0, r.mh - 1.4, r.mw, r.mh) * op.ramp(r.Y, r.mh - 1.4, r.mh), "#1c100c", 0.45)
    for _ in range(seed_runs):
        r.drip(float(r.rng.uniform(1, r.mw - 1)), float(r.rng.choice([r.mh - 0.6, 12.0, 3.4])),
               float(r.rng.uniform(1.0, 5.0)), float(r.rng.uniform(0.2, 0.6)), "#d8d0c0", 0.18)


def louvre(r, cx, cy, w=3.6, h=1.05):
    r.fill(CONC, r.box(cx - w / 2 - 0.18, cy - h / 2 - 0.18, cx + w / 2 + 0.18, cy + h / 2 + 0.18))
    r.fill("#2d3236", r.box(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2))
    for k in range(5):
        y = cy - h / 2 + 0.06 + k * 0.21
        r.fill("#6a7278", r.box(cx - w / 2 + 0.05, y, cx + w / 2 - 0.05, y + 0.07))
    r.drip(cx - w / 4, cy - h / 2 - 0.18, 2.4, 0.5, "#2a1c16", 0.4)
    r.drip(cx + w / 3, cy - h / 2 - 0.18, 1.5, 0.3, "#2a1c16", 0.35)


def concrete(r, joint=1.8):
    r.fill(CONC)
    x = joint
    while x < r.mw:
        r.shade(r.box(x, 0, x + 0.05, r.mh), "#4a463c", 0.45)
        x += joint
    r.mottle(2.0, 1.2, 0.1)
    r.mottle(0.3, 1.0, 0.05)


def paint(s, st):
    p = {}
    up = PARAPET_Y - LOW
    for name, long, piers, slit in (("south", E - W, [x - W for x in (-14.7, -9, -3, 3, 9, 14.7)], True),
                                    ("north", E - W, [E - x for x in (-14.7, -9, -3, 3, 9, 14.7)], False),
                                    ("east", S - N, [S - z for z in (-11.7, -6, 0, 6, 11.7)], False),
                                    ("west", S - N, [z - N for z in (-11.7, -6, 0, 6, 11.7)], False)):
        p[name] = r = ot.block(s, name, long, up, 17)
        brickface(r, piers)
        if name in ("south", "north"):
            for y in (7.8, 16.6):
                for x in (-6.0, 6.0):
                    louvre(r, x - W if name == "south" else E - x, y - LOW)
        else:                                                               # old cable ways, bricked up
            for x, y in ((8.8, 9.0), (14.9, 3.2)):
                r.fill("#8a6454", r.box(x, y, x + 2.2, y + 2.6))
                r.shade(r.box(x, y + 2.45, x + 2.2, y + 2.6), "#2a1a14", 0.6)
        if slit:
            x = 12.4 - W
            r.fill(CONC, r.box(x - 0.55, 13 - 7.45 - LOW, x + 0.55, 13 + 7.45 - LOW))
            for k in range(12):
                y = 13 - 7.25 - LOW + k * 1.21
                op.pane(r, x - 0.37, y, x + 0.37, y + 1.12, seed_x=k * 0.7, lights=k % 4 != 2)
                r.light(r.box(x - 0.37, y, x + 0.37, y + 1.12), "#cfe0dc", 0.3)
    # the ground storey
    def ground(name, long, px=30):
        r = ot.block(s, name, long, LOW, px)
        concrete(r)
        r.shade((1 - op.ramp(r.Y, 0.0, 1.0)) * (0.35 + 0.65 * r.noise(1.2, 0.4)), "#4a3e2c", 0.5)
        r.shade(r.box(0, LOW - 0.5, long, LOW), "#2a2620", 0.35)
        return r
    p["front"] = r = ground("front", E - W)
    for x in (0.0, 6.0):
        a = x - W
        r.fill(STEEL, r.box(a - 1.2, 1.72, a + 1.2, 2.78))
        op.pane(r, a - 1.1, 1.8, a + 1.1, 2.7, seed_x=x, lights=True)
        r.light(r.box(a - 1.1, 1.8, a + 1.1, 2.7), "#cfe0dc", 0.3)
        for k in range(10):
            r.fill("#2a2e32", r.box(a - 1.05 + 0.23 * k, 1.72, a - 1.01 + 0.23 * k, 2.78))
        r.drip(a - 0.8, 1.7, 0.9, 0.3, "#6a4a30", 0.45)
    a = -9.5 - W
    r.fill(STEEL, r.box(a - 0.68, 0, a + 0.68, 2.33))
    r.fill("#e6e2d8", r.box(a - 0.9, 3.04, a + 0.9, 3.46))                     # the blank name plate
    r.raised(a - 0.9, 3.04, a + 0.9, 3.46, 0.05)
    r.light(r.oval(a, 2.4, 1.1, 0.9, 0.7), "#ffe6b0", 0.5)
    r.fill("#59646a", r.box(a + 0.95, 1.2, a + 1.2, 1.6))                     # the bell and speaker
    for k in range(4):
        r.fill("#1c2024", r.box(a + 0.99, 1.26 + 0.07 * k, a + 1.16, 1.29 + 0.07 * k))
    r.fill("#8a2a22", r.oval(a + 14.0, 0.9, 0.16, 0.16))                        # a standpipe cap
    p["rear"] = r = ground("rear", E - W, 24)
    r.fill("#59544c", r.box(4.0, 0.5, 6.0, 1.9))
    for k in range(6):
        r.shade(r.box(4.1, 0.6 + 0.2 * k, 5.9, 0.68 + 0.2 * k), "#14120e", 0.7)
    for x in (12.0, 12.5, 13.0):
        r.fill("#4a5054", r.box(x, 0, x + 0.16, 3.1))
    r.drip(5.0, 0.5, 0.45, 0.8, "#2a241a", 0.5)
    p["side e"] = r = ground("east ground", S - N, 24)
    r.fill("#59646a", r.box(14.0, 0.4, 16.4, 2.0))
    r.shade(r.box(15.18, 0.4, 15.22, 2.0), "#14181c", 0.8)
    r.fill("#e8c34c", r.poly([(14.5, 1.3), (14.75, 1.75), (15.0, 1.3)]))
    p["side w"] = r = ground("west ground", S - N, 24)
    a = -3.0 - N
    r.fill(DARK, r.box(a - 1.85, 0, a + 1.85, 3.5))
    r.fill(STEEL, r.box(a - 1.7, 0, a + 1.7, 3.3))
    for k in range(17):
        r.shade(r.box(a - 1.7, 0.19 * k, a + 1.7, 0.19 * k + 0.05), "#0e1216", 0.6)
    r.fill("#c8a02c", r.box(a - 1.7, 0, a + 1.7, 0.18))
    r.shade(r.oval(a + 0.4, 1.0, 0.7, 0.5, 0.4), "#6a4a30", 0.4)

    p["concrete"] = r = ot.strip(s, "precast", 6.0, 0.7, 40)
    concrete(r)
    p["pier"] = r = ot.block(s, "pier", 0.85, up, 17)
    concrete(r, 9.0)
    for k in range(1, 5):
        r.shade(r.box(0, 4.4 * k - 0.6, 0.85, 4.4 * k - 0.52), "#4a463c", 0.6)
    r.shade((1 - op.ramp(r.Y, 0, 2.0)), "#5a4634", 0.35)
    for _ in range(4):
        r.drip(float(r.rng.uniform(0.1, 0.7)), float(r.rng.uniform(6, up)), 4.0, 0.2, "#5a5040", 0.3)
    p["roof"] = r = ot.block(s, "roof", E - W, S - N, 12)
    op.tar(r)
    for x, y in ((3, 3), (22, 16), (24, 4)):
        r.fill("#5c6064", r.box(x, y, x + 3.5, y + 2.6), 0.8)
        r.shade(r.oval(x + 1.7, y + 1.3, 0.9, 0.9), "#14161a", 0.6)
    r.shade(r.oval(10, 18, 3, 2, 1.5), "#161412", 0.45)
    p["house"] = r = ot.block(s, "headhouse", 7.6, 2.5, 30)
    concrete(r, 1.9)
    r.fill(STEEL, r.box(0.8, 0, 1.8, 2.0))
    for x in (2.8, 5.0):
        r.fill("#2d3236", r.box(x, 0.6, x + 1.6, 1.9))
        for k in range(6):
            r.fill("#6a7278", r.box(x + 0.05, 0.68 + 0.2 * k, x + 1.55, 0.74 + 0.2 * k))
    r.drip(3.6, 0.6, 0.6, 0.6, "#3a2c1c", 0.5)
    p["galv"] = r = ot.strip(s, "galvanised", 2.0, 0.2, 40)
    r.fill(GALV)
    r.mottle(0.3, 0.1, 0.2)
    p["steel"] = ot.flat(s, "steel", STEEL, 0.15)
    p["beacon"] = r = ot.flat(s, "beacon", "#c82d26", 0.05)
    r.light(r.oval(0.5, 0.35, 0.3, 0.25, 0.2), "#ffd0a0", 0.8)
    p["dish"] = r = ot.block(s, "dish", 3.0, 3.0, 40)
    r.fill("#e5e3db")
    for rad, a in ((1.45, 0.35), (1.05, 0.18), (0.6, 0.14)):
        r.shade(r.oval(1.5, 1.5, rad, rad) - r.oval(1.5, 1.5, rad - 0.07, rad - 0.07), "#4a4e52", a + 0.2)
    r.mottle(0.6, 0.6, 0.08)
    r.drip(1.0, 2.0, 1.4, 0.25, "#8a6a44", 0.4)
    r.fill("#3b4147", r.oval(1.5, 1.5, 0.2, 0.2))
    p["back"] = r = ot.strip(s, "dish back", 2.0, 0.6, 40)
    r.fill("#8a9198")
    r.mottle(0.3, 0.3, 0.14)
    r.drip(0.8, 0.6, 0.5, 0.2, "#7a4a2a", 0.5)
    p["canopy"] = r = ot.block(s, "canopy", 2.4, 1.3, 30)
    concrete(r, 9.0)
    r.shade(r.oval(1.9, 0.4, 0.5, 0.3, 0.3), "#2a3a1c", 0.45)
    p["lamp"] = ot.flat(s, "lamp", "#f8e6b8", 0.04)
    p["step"] = r = ot.block(s, "step", 2.4, 1.9, 48)
    r.fill(CONC)
    r.mottle(0.5, 0.5, 0.14)
    r.shade(r.oval(1.2, 1.2, 0.5, 0.8, 0.4), "#3a3024", 0.35)
    for _ in range(26):
        x, y = float(r.rng.uniform(1.7, 2.3)), float(r.rng.uniform(0.2, 1.3))
        r.fill("#e8e0cc", r.line(x, y, x + 0.07, y + float(r.rng.uniform(-0.04, 0.04)), 0.022))
        r.fill("#c88a3a", r.oval(x, y, 0.014, 0.014))

    # inside the vestibule
    def room(name, long):
        r = ot.block(s, name, long, LOW, 48)
        r.fill("#dad6cc")
        r.blocks("#dad6cc", 0.8, 0.4, 0.02, "#98948a", vary=0.03)
        r.fill("#5a6a5a", r.box(0, 0, long, 1.2))
        r.mottle(1.0, 0.8, 0.1)
        r.shade((1 - op.ramp(r.Y, 0, 0.7)), "#4a3e2c", 0.45)
        r.shade(r.box(0, LOW - 0.6, long, LOW) * op.ramp(r.Y, LOW - 0.6, LOW), "#3a342a", 0.4)
        return r
    p["in back"] = r = room("vestibule back", VX1 - VX0)
    a = -9.5 - VX0
    r.fill(DARK, r.box(a - 0.68, 0, a + 0.68, 2.4))
    r.fill(STEEL, r.box(a - 0.57, 0, a + 0.57, 2.27))
    r.fill("#c8ccd0", r.box(a + 0.32, 1.02, a + 0.46, 1.1))
    op.pane(r, a - 0.15, 1.5, a + 0.15, 1.95, seed_x=4.0, lights=True)
    r.fill("#c82d26", r.box(a - 0.45, 2.55, a + 0.45, 2.85))
    r.fill("#e8e2d0", r.box(a - 0.35, 2.65, a + 0.35, 2.75))
    p["in west"] = r = room("vestibule west", S - T - VZ)
    r.fill("#4a4e52", r.box(1.0, 1.25, 1.7, 1.95))                             # the punch clock and cards
    r.fill("#f2ecd8", r.oval(1.35, 1.72, 0.17, 0.17))
    r.fill("#2a2420", r.line(1.35, 1.72, 1.35, 1.85, 0.025) + r.line(1.35, 1.72, 1.45, 1.66, 0.025))
    r.fill("#6a5a3a", r.box(1.9, 1.15, 2.9, 1.95))
    for k in range(7):
        r.fill("#e8dcb0", r.box(1.96 + 0.13 * k, 1.25, 2.04 + 0.13 * k, 1.75 + 0.12 * (k == 2)))
    p["in east"] = r = room("vestibule east", S - T - VZ)
    r.fill("#3b3228", r.box(0.6, 1.95, 2.6, 2.02))                             # a coat hook rail, the hard hat and jacket
    r.fill("#e8c34c", r.oval(1.0, 2.0, 0.22, 0.2) * r.box(0.7, 2.0, 1.3, 2.3))
    r.fill("#e8c34c", r.box(0.72, 1.98, 1.28, 2.04))
    r.fill("#3a4a62", r.poly([(1.75, 1.95), (1.95, 1.95), (2.25, 1.6), (2.15, 0.95), (1.55, 0.95), (1.45, 1.6)]))
    r.fill("#e8e2d0", r.box(3.0, 1.4, 3.6, 2.2))
    for k in range(9):
        r.fill("#6a6a70", r.box(3.07, 1.5 + 0.07 * k, 3.5, 1.52 + 0.07 * k))
    p["in front"] = r = room("vestibule front", VX1 - VX0)
    p["in floor"] = r = ot.block(s, "vestibule floor", VX1 - VX0, S - T - VZ, 40)
    r.fill("#8a8478")
    r.blocks("#8a8478", 0.5, 0.5, 0.02, "#3a362e", vary=0.08, offset=0.0)
    r.shade(r.oval(2.5, 2.0, 0.6, 1.8, 0.5), "#3a2c1c", 0.35)
    r.fill("#4a3a2a", r.box(1.95, 2.9, 3.05, 3.7))                              # the door mat
    p["in ceil"] = r = ot.block(s, "vestibule ceiling", VX1 - VX0, S - T - VZ, 24)
    r.fill("#b8b4a8")
    r.mottle(1.0, 1.0, 0.1)
    r.light(r.oval(2.5, 2.0, 1.2, 1.2, 0.9), "#ffe8b0", 0.6)
    r.fill("#fff6d4", r.box(2.0, 1.85, 3.0, 2.15))
    p["door"] = r = ot.block(s, "door", 0.9, 2.16, 48)
    r.fill(STEEL)
    r.mottle(0.2, 0.8, 0.1)
    r.fill("#c8ccd0", r.box(0.68, 1.0, 0.82, 1.08))
    r.fill("#59646a", r.box(0.1, 0.05, 0.8, 0.3))
    return p


# ------------------------------------------------------------------ shapes
def strut(t, r, a, b, wide, normal, both=True):
    """One flat strip from a to b lying in a face of the mast (normal: out of that face), seen from both sides, or from outside only."""
    a, b = np.array(a, float), np.array(b, float)
    d = b - a
    L = float(np.linalg.norm(d))
    w = np.cross(normal, d)
    w = w / np.linalg.norm(w) * wide / 2
    pts = [tuple(a - w), tuple(b - w), tuple(b + w), tuple(a + w)]
    at = [(0, 0), (min(L, r.mw), 0), (min(L, r.mw), r.mh), (0, r.mh)]
    sh.shape(t, r, pts, at, 0.95)
    if both:
        sh.shape(t, r, [pts[0], pts[3], pts[2], pts[1]], [at[0], at[3], at[2], at[1]], 0.85)


def dish(t, p, x, y, z, yaw, rad, far):
    ang = math.radians(yaw)
    f = np.array([math.sin(ang), 0.0, math.cos(ang)])
    rt = np.array([math.cos(ang), 0.0, -math.sin(ang)])
    c = np.array([x, y, z])
    n = 6 if far else 8
    fan = lambda v: [[v[0], v[i], v[i + 1], v[min(i + 2, n - 1)]] for i in range(1, n - 1, 2)]
    front = [c + f * 0.35 + rt * math.cos(math.tau * i / n) * rad + np.array([0, math.sin(math.tau * i / n) * rad, 0]) for i in range(n)]
    back = [c - f * 0.25 + rt * math.cos(math.tau * i / n) * rad * 0.72 + np.array([0, math.sin(math.tau * i / n) * rad * 0.72, 0]) for i in range(n)]
    face = p["dish"]
    uv = lambda i: (1.5 + 1.45 * math.cos(math.tau * i / n), 1.5 + 1.45 * math.sin(math.tau * i / n))
    for q in fan(list(range(n))):                                                # the face, then the back
        sh.shape(t, face, [tuple(front[i]) for i in q], [uv(i) for i in q], 1.0)
        sh.shape(t, p["back"], [tuple(back[i]) for i in q[::-1]], [(uv(i)[0] / 3, uv(i)[1] / 5) for i in q[::-1]], 0.75)
    for i in range(0 if far else n):
        j = (i + 1) % n
        sh.shape(t, p["back"], [tuple(back[i]), tuple(back[j]), tuple(front[j]), tuple(front[i])], [(0, 0), (0.6, 0), (0.6, 0.6), (0, 0.6)])
    if not far:
        strut(t, p["steel"], c - f * 0.95, c - f * 0.2, 0.18, (0, 1.0, 0))


def model(t, p, st, far):
    t.stretch = True                                                             # long tops as one face each
    door = () if far else ((-9.5, 1.1, 0.0, FLOOR_Y + 2.2),)
    t.wall("south", S, W, E, 0, LOW, p["front"], door)
    t.wall("north", N, W, E, 0, LOW, p["rear"])
    t.wall("east", E, N, S, 0, LOW, p["side e"])
    t.wall("west", W, N, S, 0, LOW, p["side w"])
    top = PARAPET_Y
    for way, at, a, b, key in (("south", S, W, E, "south"), ("north", N, W, E, "north"), ("east", E, N, S, "east"), ("west", W, N, S, "west")):
        t.face(way, a, b, LOW, top, at, p[key], whole=True, ground=False)
    n = 1 if far else 6
    ys = [23.0 + k * (MAST_TOP_Y - 23.0) / n for k in range(n + 1)]
    hs = [BASE + (TIP - BASE) * k / n for k in range(n + 1)]
    at = lambda k, sx, sz: (MX + sx * hs[k], ys[k], MZ + sz * hs[k])
    for sx, sz in ((-1, -1), (-1, 1), (1, -1), (1, 1)):                            # the legs, two strips each
        strut(t, p["galv"], at(0, sx, sz), at(n, sx, sz), 0.2 if far else 0.16, (0, 0, sz))
        if not far:
            strut(t, p["galv"], at(0, sx, sz), at(n, sx, sz), 0.16, (sx, 0, 0))
    for d in DISHES:
        dish(t, p, MX + d[0], d[1], MZ + d[2], d[3], d[4], far)
    t.box((-7.5, 23.55, -3.0), (7.6, 2.5, 6.8), p["house"], sides="SNEWU", per={"U": p["canopy"]})
    if far:
        t.flat_up(W, E, N, S, PARAPET_Y, p["roof"], whole=True)
        return
    for k in range(n):
        for side, normal in ((lambda k, q: at(k, q, 1), (0, 0, 1)), (lambda k, q: at(k, q, -1), (0, 0, -1)),
                             (lambda k, q: at(k, 1, q), (1, 0, 0)), (lambda k, q: at(k, -1, q), (-1, 0, 0))):
            strut(t, p["galv"], side(k + 1, -1), side(k + 1, 1), 0.1, normal)
            strut(t, p["galv"], side(k, -1), side(k + 1, 1), 0.085, normal)
            strut(t, p["galv"], side(k, 1), side(k + 1, -1), 0.085, normal)
    t.box((MX, 35.8, MZ), (3.1, 0.18, 3.1), p["steel"], sides="SNEWUD")
    for sz in (-1, 1):
        strut(t, p["galv"], (MX - 1.55, 36.85, MZ + sz * 1.5), (MX + 1.55, 36.85, MZ + sz * 1.5), 0.08, (0, 0, 1))
        for sx in (-1, 1):
            strut(t, p["galv"], (MX + sx * 1.52, 35.8, MZ + sz * 1.5), (MX + sx * 1.52, 36.85, MZ + sz * 1.5), 0.08, (0, 0, 1))
    t.box((MX, MAST_TOP_Y + 0.08, MZ), (1.4, 0.16, 1.4), p["steel"], sides="SNEWUD")
    strut(t, p["galv"], (MX, MAST_TOP_Y + 0.1, MZ), (MX, MAST_TOP_Y + 1.2, MZ), 0.1, (0, 0, 1))
    t.box((MX, MAST_TOP_Y + 1.25, MZ), (0.28, 0.34, 0.28), p["beacon"], sides="SNEWU")
    t.box((MX, 22.75, MZ), (5.2, 1.1, 5.2), p["concrete"], sides="SNEWU", per={"U": p["canopy"]})
    # the piers, the belt, the cornice and the roof
    up, mid = PARAPET_Y - LOW, (LOW + PARAPET_Y) / 2
    for x in (-14.7, -9.0, -3.0, 3.0, 9.0, 14.7):
        for sgn, z, q in ((1, S + 0.18, "S"), (-1, N - 0.18, "N")):
            t.box((x, mid, z), (0.85, up, 0.4), p["pier"], sides=q + "EW")
    for z in (-11.7, -6.0, 0.0, 6.0, 11.7):
        for x, q in ((E + 0.18, "E"), (W - 0.18, "W")):
            t.box((x, mid, z), (0.4, up, 0.85), p["pier"], sides=q + "SN")
    k = 0.325
    for x0, x1, z0, z1, q in ((W - k, E + k, S, S + k, "SEWUD"), (W - k, E + k, N - k, N, "NEWUD"), (W - k, W, N, S, "WUD"), (E, E + k, N, S, "EUD")):
        t.box(((x0 + x1) / 2, 3.65, (z0 + z1) / 2), (x1 - x0, 0.55, z1 - z0), p["concrete"], sides=q)
    o, w = 0.36, 0.85
    for x0, x1, z0, z1, q in ((W - o, E + o, S + o - w, S + o, "SNEWUD"), (W - o, E + o, N - o, N - o + w, "SNEWUD"),
                              (W - o, W - o + w, N - o + w, S + o - w, "EWUD"), (E + o - w, E + o, N - o + w, S + o - w, "EWUD")):
        t.box(((x0 + x1) / 2, PARAPET_Y - 0.25, (z0 + z1) / 2), (x1 - x0, 0.68, z1 - z0), p["concrete"], sides=q)
    t.flat_up(W + 0.3, E - 0.3, N + 0.3, S - 0.3, DECK, p["roof"], whole=True)
    # the door: hood, lamp, step and reveals
    t.box((-9.5, 2.75, S + 0.65), (2.4, 0.24, 1.3), p["concrete"], sides="SEWUD", per={"U": p["canopy"]})
    t.box((-9.5, 2.59, S + 0.5), (0.5, 0.08, 0.3), p["lamp"], sides="SEWD")
    t.box((-9.5, -0.04, S + 0.95), (2.4, 0.14, 1.9), p["concrete"], sides="SEWU", per={"U": p["step"]})
    cv.reveals(t, "south", S, T, ((-9.5, 1.1, 0.0, FLOOR_Y + 2.2),), p["steel"])

    t.inside()
    z1 = S - T
    t.flat_up(VX0, VX1, VZ, z1, FLOOR_Y + 0.03, p["in floor"], whole=True)
    t.flat_up(VX0, VX1, VZ, z1, LOW, p["in ceil"], down=True, whole=True)
    t.wall("south", VZ, VX0, VX1, 0, LOW, p["in back"])
    t.wall("east", VX0, VZ, z1, 0, LOW, p["in west"])
    t.wall("west", VX1, VZ, z1, 0, LOW, p["in east"])
    t.wall("north", z1, VX0, VX1, 0, LOW, p["in front"], ((-9.5, 1.1, 0.0, FLOOR_Y + 2.2),))
    t.box((-9.0, FLOOR_Y + 1.08, S - T - 0.48), (0.06, 2.16, 0.9), p["door"], sides="EW")


ot.build(__file__, "oxgate_phone_exchange", {"": {"seed": 553}}, paint, model,
         "Oxgate's telephone exchange, painted: blind brick in precast piers, belt and cornice, a 20 m lattice mast with four "
         "microwave dishes, one steel door into a small lit vestibule, a blank name plate.")
