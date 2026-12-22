"""Oxgate's firehouse, painted: red brick, sash windows, the open bays and the turnout room are pictures.

Run with:  python3 art/build.py oxgate_firehouse_painted
Today's shape and solid (art/oxgate_firehouse.py), on art/lib/oc_trade.py. The fascia and the boards stay blank.
Turnout coats hang in the lockers with their helmets, a pot of chili is on the bench and somebody is winning at cards.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import oc_public as cv
import oc_painter as op
import oc_shape as sh
import oc_trade as ot

BRICK, LIME, GREEN, RED, IRON, YELLOW, BRASS = "#954232", "#d3cbb5", "#2c4a38", "#b8281e", "#32353a", "#e0b030", "#c8a23f"
PLASTER, OAK, STEEL, TAN = "#d8d2c0", "#8a6038", "#70767c", "#b89a6a"
X, Z, T, FL, CEIL, EAVE = 6.2, 5.2, 0.32, 0.04, 4.09, 7.2
BAYS = (-3.35, 1.05)
FRONT = [(-3.35, 3.5, FL, FL + 3.85), (1.05, 3.5, FL, FL + 3.85), (4.65, 1.2, FL, FL + 2.25)]
REAR = [(4.65, 1.2, FL, FL + 2.15)]
TX, TZ = 4.65, -3.65


def brickwork(r):
    cv.bricks(r, BRICK, "#c8b49c", course=0.095, length=0.3)


def courses(r, wide):
    r.fill(LIME, r.box(0, 0, wide, 0.64))
    r.shade(r.box(0, 0.31, wide, 0.34) + r.box(0, 0, wide, 0.06), "#4a4030", 0.55)
    x = 0.7
    while x < wide:
        r.shade(r.box(x, 0, x + 0.02, 0.64), "#4a4030", 0.5)
        x += 1.2
    cv.band(r, 4.26, 4.44, LIME)
    cv.band(r, 7.01, 7.23, LIME)


def sash(r, u, w, y0, y1, seed, blind=0.0, lamp=0.0):
    r.fill(LIME, r.box(u - w / 2 - 0.12, y1, u + w / 2 + 0.12, y1 + 0.14))
    cv.sash(r, u - w / 2, y0, u + w / 2, y1, GREEN, LIME, bars=1, blind=blind, lamp=lamp, seed=seed)


def paint(s, st):
    p = {}
    p["front"] = r = ot.block(s, "front", 12.4, 8.1, 70)                            # u = x + 6.2
    brickwork(r)
    courses(r, 12.4)
    for x, b in ((-4.35, 0.0), (-1.65, 0.4), (1.35, 0.0), (4.35, 0.25)):
        sash(r, x + X, 1.35, 4.9, 6.3, x, b, 0.6 if x == 1.35 else 0.0)
    for x in BAYS:
        u = x + X
        r.fill(LIME, r.box(u - 1.93, 3.88, u + 1.93, 4.12))
        r.fill(LIME, r.poly([(u - 0.14, 3.83), (u + 0.14, 3.83), (u + 0.22, 4.2), (u - 0.22, 4.2)]))
        r.fill(IRON, r.box(u - 1.83, 0, u + 1.83, 3.89))
        r.fill("#161412", r.box(u - 1.72, 0, u + 1.72, 3.85))
    u = 4.65 + X
    r.fill(LIME, r.box(u - 0.76, 2.29, u + 0.76, 2.47))
    r.fill(GREEN, r.box(u - 0.66, 0, u + 0.66, 2.29))
    r.fill("#161412", r.box(u - 0.57, 0, u + 0.57, 2.27))
    r.fill(IRON, r.box(u - 0.11, 2.62, u + 0.11, 2.78))
    r.light(r.oval(u, 2.6, 0.4, 0.3, 0.9), "#ffe0a0", 0.7)
    u = 3.52 + X
    r.fill(LIME, r.box(u - 0.43, 1.11, u + 0.43, 2.13))
    r.fill("#e8e4d6", r.box(u - 0.36, 1.19, u + 0.36, 2.05))
    for x in (-5.28, -1.15, 2.98):                                                  # the turnout beacons
        u = x + X
        r.fill(IRON, r.box(u - 0.07, 3.62, u + 0.07, 3.76))
        r.fill("#e83a28", r.box(u - 0.09, 3.73, u + 0.09, 3.97))
        r.light(r.oval(u, 3.85, 0.25, 0.25, 0.9), "#ff7050", 0.6)
        op.glows(r, u - 0.08, 3.74, u + 0.08, 3.96)
    r.fill(LIME, r.box(X - 3.08, 7.96, X + 3.08, 8.1) + r.box(0, 7.68, 3.2, 7.82) + r.box(9.2, 7.68, 12.4, 7.82))
    cv.weather(r, 7, 0.35)
    r.shade((r.oval(2.8, 4.6, 0.5, 0.35, 0.9) + r.oval(7.3, 4.6, 0.5, 0.35, 0.9)), "#1c120c", 0.35)   # soot over the bays
    p["rear"] = r = ot.block(s, "rear", 12.4, 7.2, 50)                              # u = 6.2 - x
    brickwork(r)
    courses(r, 12.4)
    for x in BAYS:
        sash(r, X - x, 2.2, 1.25, 2.75, x, 0.3 if x > 0 else 0.0)
        sash(r, X - x, 1.45, 4.9, 6.3, x + 1)
    u = X - 4.65
    r.fill(GREEN, r.box(u - 0.66, 0, u + 0.66, 2.24))
    r.fill("#161412", r.box(u - 0.57, 0, u + 0.57, 2.19))
    r.light(r.oval(u, 2.35, 0.35, 0.25, 0.9), "#ffe0a0", 0.6)
    r.fill("#8a8e90", r.box(11.0, 0.8, 11.7, 1.7))
    cv.weather(r, 8, 0.45)
    for name, wins in (("west", [(-2.1, 1.65, 1.35, 2.75), (2.1, 1.65, 1.35, 2.75), (-2.1, 1.45, 4.9, 6.3), (2.1, 1.45, 4.9, 6.3)]),
                       ("east", [(2.2, 1.65, 1.05, 2.45), (-1.6, 1.45, 1.35, 2.75), (2.2, 1.45, 4.9, 6.3)])):
        p[name] = r = ot.block(s, name, 10.4, 7.2, 50)
        brickwork(r)
        courses(r, 10.4)
        for k, (z, w, y0, y1) in enumerate(wins):
            sash(r, z + Z if name == "west" else Z - z, w, y0, y1, z + k, (0, 0.35, 0.5, 0)[k % 4], 0.6 if name == "east" and k == 0 else 0.0)
        if name == "east":                                                          # a blank painted panel on the flank
            r.fill("#e8dcc0", r.box(6.1, 4.8, 9.4, 6.4), 0.5)
            r.shade(r.box(6.1, 4.8, 9.4, 6.4) * op.ramp(r.noise(0.4, 0.3), 0.45, 0.75), "#954232", 0.6)
        cv.weather(r, 6, 0.4)
    p["lime"] = r = ot.strip(s, "limestone", 6.0, 0.5, 40)
    r.fill(LIME)
    r.mottle(0.5, 0.3, 0.1)
    for k in range(5):
        r.shade(r.box(1.2 * k, 0, 1.2 * k + 0.025, 0.5), "#4a4030", 0.5)
    r.shade(r.box(0, 0, 6, 0.06), "#3a3020", 0.45)
    p["brick"] = r = ot.strip(s, "parapet brick", 4.0, 0.9, 50)
    brickwork(r)
    p["sign"] = r = ot.block(s, "blank fascia", 5.0, 0.68, 80)
    r.fill(LIME)
    r.fill("#ece8d8", r.box(0.1, 0.06, 4.9, 0.62))
    r.raised(0.14, 0.09, 4.86, 0.59, 0.04, sunk=True)
    for u in (0.8, 2.5, 4.2):
        r.fill(RED, r.oval(u, 0.66, 0.09, 0.05))
        r.light(r.poly([(u - 0.4, 0.1), (u + 0.4, 0.1), (u + 0.06, 0.62), (u - 0.06, 0.62)]), "#fff0c0", 0.25)
    p["tower"] = r = ot.block(s, "hose tower", 2.5, 2.6, 70)
    brickwork(r)
    r.fill(LIME, r.box(0.62, 1.55, 1.88, 2.53))
    r.fill("#1c1a18", r.box(0.7, 1.65, 1.8, 2.41))
    for k in range(5):
        r.fill("#4a4640", r.box(0.7, 1.72 + 0.14 * k, 1.8, 1.78 + 0.14 * k))
    r.fill(LIME, r.box(0, 2.45, 2.5, 2.6))
    cv.weather(r, 3, 0.3)
    p["slate"] = r = ot.block(s, "slate cap", 2.8, 1.6, 40)
    op.shingles(r, "#45484e", row=0.2, tab=0.26)
    r.mottle(1.0, 0.7, 0.1, warm=False)
    p["roof"] = r = ot.block(s, "roof", 12.4, 10.4, 14)
    r.fill("#4a4a4c")
    r.mottle(1.6, 1.6, 0.14)
    for k in range(1, 5):
        r.shade(r.box(0, 2.1 * k, 12.4, 2.1 * k + 0.07), "#14161a", 0.5)
    p["iron"] = ot.flat(s, "iron", IRON, 0.14, 32, 24)
    p["red"] = r = ot.flat(s, "engine red", RED, 0.14, 48, 32)
    p["brass"] = ot.flat(s, "brass", BRASS, 0.2, 32, 24)
    p["rolled"] = r = ot.block(s, "rolled door", 3.44, 0.34, 70)
    r.fill(RED)
    r.fill("#26343c", r.box(0.32, 0.08, 3.12, 0.26))
    for k in range(1, 7):
        r.fill(RED, r.box(0.32 + 0.4 * k - 0.04, 0.08, 0.32 + 0.4 * k + 0.04, 0.26))
    r.shade(r.box(0, 0, 3.44, 0.05), "#2a0806", 0.7)
    p["leaf"] = r = ot.block(s, "watch door", 1.04, 2.2, 56)
    cv.door(r, 0.02, 0.0, 1.02, 2.18, GREEN, pair=False)
    p["bollard"] = r = ot.block(s, "bollard", 0.18, 0.99, 90)
    r.fill(YELLOW)
    r.fill(RED, r.box(0, 0.93, 0.18, 0.99))
    r.fill(IRON, r.box(0, 0.62, 0.18, 0.72))
    r.shade(1 - op.ramp(r.Y, 0, 0.35), "#3a2a10", 0.55)
    p["hydrant"] = r = ot.block(s, "hydrant", 0.38, 0.9, 90)
    r.fill(RED)
    r.fill(IRON, r.box(0, 0, 0.38, 0.1))
    r.fill(BRASS, r.oval(0.19, 0.52, 0.06, 0.06))
    r.shade(r.box(0, 0.74, 0.38, 0.77), "#3a0806", 0.7)
    r.light(r.box(0.05, 0.1, 0.1, 0.9), alpha=0.25)
    p["alarm"] = r = ot.block(s, "alarm box", 0.3, 0.42, 110)
    r.fill(RED)
    r.fill("#f0ecdc", r.box(0.06, 0.1, 0.24, 0.32))
    r.fill(IRON, r.box(0.13, 0.14, 0.17, 0.24))
    p["apron"] = r = ot.block(s, "apron", 12.6, 1.88, 48)
    r.fill("#aaa598")
    r.mottle(0.8, 0.5, 0.14)
    for k in range(1, 6):
        r.shade(r.box(2.1 * k, 0, 2.1 * k + 0.03, 1.88), "#3a3428", 0.6)
    for x in BAYS:
        for d in (-1.15, 1.15):
            r.shade(r.box(x + 6.3 + d - 0.22, 0, x + 6.3 + d + 0.22, 1.88, 0.15), "#1c1a14", 0.3)   # tyre marks
    r.fill("#5a5a58", r.box(4.8, 0.5, 5.3, 1.0))
    p["pad"] = ot.flat(s, "rear pad", "#9a968a", 0.16, 64, 32)

    # ---- indoors
    p["floor"] = r = ot.block(s, "bay floor", 11.76, 9.76, 40)                      # v = 4.88 - z
    r.fill("#8c8a82")
    r.mottle(0.9, 0.9, 0.14)
    r.mottle(0.1, 0.1, 0.09)
    for x in BAYS:
        for d in (-1.15, 1.15):
            u = x + 5.88 + d
            r.fill(YELLOW, r.box(u - 0.06, 0.65, u + 0.06, 8.25), 0.9)
        r.shade(r.oval(x + 5.88, 3.4, 0.55, 1.1, 0.9), "#141210", 0.45)
    r.shade(r.box(0, 4.0, 11.76, 4.06), "#2a2820", 0.6)
    r.fill("#26282a", r.box(7.95, 6.25, 8.9, 7.2))                                   # the pole's mat
    p["ceiling"] = r = ot.block(s, "bay ceiling", 11.76, 9.76, 28)
    r.fill("#dcd6c4")
    r.mottle(1.0, 1.0, 0.07)
    for k in range(6):
        r.fill("#a8a292", r.box(2.15 * k, 0, 2.15 * k + 0.2, 9.76))
        r.shade(r.box(2.15 * k + 0.2, 0, 2.15 * k + 0.3, 9.76), "#5a5448", 0.6)
    for x in (2.53, 6.93, 10.43):
        for z in (2.68, 6.98):
            r.fill("#fff6c8", r.box(x - 0.18, z - 0.42, x + 0.18, z + 0.42))
            r.light(r.oval(x, z, 0.8, 1.1, 0.9), "#fff0b0", 0.25)
    r.fill("#1c1a18", r.oval(8.43, 6.73, 0.6, 0.6))                                   # the pole's hatch

    def wall(name, wide):
        r = ot.block(s, name, wide, CEIL - FL, 60)
        cv.room(r, PLASTER, BRICK, 1.2, IRON)
        return r

    def pane(r, u0, u1, y0, y1):
        r.fill(LIME, r.box(u0 - 0.09, y0 - 0.11, u1 + 0.09, y1 + 0.1))
        ot.glazing(r, u0, y0, u1, y1, panes=2, frame=GREEN, day=True)
    p["in front"] = r = wall("in front", 11.76)                                       # u = 5.88 - x
    for x in BAYS:
        u = 5.88 - x
        r.fill(IRON, r.box(u - 1.83, 0, u + 1.83, 3.9))
    r.fill(GREEN, r.box(0.57, 0, 1.9, 2.3))
    p["in rear"] = r = wall("in rear", 11.76)                                         # u = x + 5.88
    for x in BAYS:
        pane(r, x + 5.88 - 1.08, x + 5.88 + 1.08, 1.27, 2.73)
    r.fill(GREEN, r.box(10.53 - 0.66, 0, 10.53 + 0.66, 2.24))
    r.fill(RED, r.box(8.0, 2.4, 9.3, 3.0))                                            # the hose reel and axes
    r.fill(TAN, r.oval(8.65, 2.7, 0.27, 0.27))
    r.fill(RED, r.oval(8.65, 2.7, 0.1, 0.1))
    for u in (6.0, 6.4):
        r.fill(OAK, r.box(u, 1.7, u + 0.06, 3.0))
        r.fill(RED, r.poly([(u + 0.06, 2.75), (u + 0.3, 3.05), (u + 0.3, 2.65)]))
    p["in west"] = r = wall("in west", 9.76)                                          # u = 4.88 - z
    for z in (-2.1, 2.1):
        pane(r, 4.88 - z - 0.8, 4.88 - z + 0.8, 1.37, 2.73)
    p["in east"] = r = wall("in east", 9.76)                                          # u = z + 4.88
    pane(r, 7.08 - 0.8, 7.08 + 0.8, 1.07, 2.43)
    pane(r, 3.28 - 0.7, 3.28 + 0.7, 1.37, 2.73)
    u = 4.68                                                                          # the rail-crossing board
    r.fill(IRON, r.box(u - 1.1, 1.34, u + 1.1, 2.5))
    r.fill("#1e5a5a", r.box(u - 1.01, 1.43, u + 1.01, 2.41))
    for y in (1.62, 1.88, 2.14):
        r.fill("#5ab0a0", r.box(u - 0.95, y - 0.015, u + 0.95, y + 0.015))
    for a, y, w, c in ((-0.75, 2.15, 0.86, YELLOW), (-0.75, 1.88, 0.86, "#e84030"), (0.0, 1.62, 0.72, "#ffd870")):
        r.fill(c, r.box(u + a, y - 0.07, u + a + w, y + 0.07))
    op.glows(r, u - 1.01, 1.43, u + 1.01, 2.41)
    r.fill("#f0e8c8", r.oval(u, 3.15, 0.3, 0.3))
    r.fill("#1c1c22", r.line(u, 3.15, u, 3.4, 0.025) + r.line(u, 3.15, u + 0.17, 3.15, 0.035))
    p["lockers"] = r = ot.block(s, "turnout lockers", 3.8, 2.04, 100)                  # seen from the east: u = 2.7 - z
    r.fill("#8a1e18")
    for i, z in enumerate((-0.65, 0.3, 1.25, 2.2)):
        a = 2.7 - z
        r.fill("#2a1410", r.box(a + 0.03, 0.06, a + 0.9, 1.98))
        r.fill(TAN, r.poly([(a + 0.22, 1.52), (a + 0.7, 1.52), (a + 0.78, 0.6), (a + 0.14, 0.6)]))
        r.fill(TAN, r.line(a + 0.24, 1.45, a + 0.1, 0.85, 0.12) + r.line(a + 0.68, 1.45, a + 0.82, 0.85, 0.12))
        r.fill(YELLOW, r.box(a + 0.16, 0.86, a + 0.76, 0.96))
        r.fill("#d8d8d0", r.box(a + 0.16, 0.89, a + 0.76, 0.93))
        r.shade(r.line(a + 0.46, 1.5, a + 0.46, 0.62, 0.025), "#2a1808", 0.7)
        r.fill("#c82a1e" if i != 2 else "#e8e4d8", r.oval(a + 0.46, 1.72, 0.19, 0.17) * r.box(a, 1.66, a + 1, 2.0))
        r.fill("#1c1a18", r.box(a + 0.22, 1.63, a + 0.72, 1.68))
        r.fill("#22201c", r.box(a + 0.22, 0.1, a + 0.4, 0.45) + r.box(a + 0.52, 0.1, a + 0.7, 0.45))
    r.fill(IRON, r.box(0, 0, 3.8, 0.05) + r.box(0, 1.99, 3.8, 2.04))
    p["bench"] = r = ot.block(s, "air pack bench", 3.4, 1.55, 60)
    r.fill(PLASTER)
    r.fill(BRICK, r.box(0, 0, 3.4, 1.2))
    r.fill(STEEL, r.box(0, 0, 3.4, 0.92))
    for k in range(3):
        r.raised(0.1 + 1.12 * k, 0.1, 1.08 + 1.12 * k, 0.82, 0.04, sunk=True)
    r.fill(OAK, r.box(0, 0.92, 3.4, 0.98))
    for u in (0.55, 0.95, 1.35):                                                       # air bottles
        r.fill(YELLOW, r.box(u - 0.12, 0.98, u + 0.12, 1.42) + r.oval(u, 1.42, 0.12, 0.09))
        r.fill(IRON, r.box(u - 0.05, 1.48, u + 0.05, 1.55) + r.box(u - 0.12, 1.14, u + 0.12, 1.2))
    for u in (2.35, 2.9):
        for k, rr in enumerate((0.22, 0.15, 0.08)):
            r.fill(TAN if k != 1 else "#8a7048", r.oval(u, 1.2, rr, rr))
    p["top"] = r = ot.block(s, "bench top", 3.46, 0.78, 60)
    r.fill(OAK)
    r.mottle(0.6, 0.1, 0.14)
    r.fill(IRON, r.oval(2.8, 0.4, 0.24, 0.24))                                          # the chili pot
    r.fill("#8a2a18", r.oval(2.8, 0.4, 0.18, 0.18))
    for i, x in enumerate((0.5, 0.75, 1.0, 1.7)):
        r.fill("#f0ecdc", r.box(x, 0.2 + 0.08 * (i % 2), x + 0.16, 0.45 + 0.08 * (i % 2)))
        r.fill("#c02a20", r.oval(x + 0.08, 0.33 + 0.08 * (i % 2), 0.03, 0.04))
    p["desk"] = r = ot.strip(s, "watch desk", 1.9, 0.88, 60)
    r.fill(OAK)
    r.mottle(0.1, 0.6, 0.14)
    r.raised(0.1, 0.12, 0.9, 0.74, 0.05, sunk=True)
    r.raised(1.0, 0.12, 1.8, 0.74, 0.05, sunk=True)
    p["desk top"] = r = ot.block(s, "watch desk top", 1.96, 0.88, 60)
    r.fill(OAK)
    r.mottle(0.5, 0.1, 0.14)
    r.fill("#f0ecdc", r.box(0.7, 0.2, 1.15, 0.65))
    for k in range(6):
        r.shade(r.box(0.75, 0.26 + 0.06 * k, 1.1, 0.275 + 0.06 * k), "#202838", 0.6)
    r.fill("#e8e4dc", r.oval(1.65, 0.25, 0.09, 0.09))
    r.fill("#3a241a", r.oval(1.65, 0.25, 0.06, 0.06))
    p["set"] = r = ot.block(s, "radio set", 0.34, 0.3, 120)
    r.fill(IRON)
    for k in range(5):
        r.fill("#5a5e62", r.box(0.04, 0.06 + 0.035 * k, 0.2, 0.075 + 0.035 * k))
    r.fill("#8ae8a0", r.box(0.23, 0.18, 0.3, 0.24))
    r.fill(BRASS, r.oval(0.265, 0.1, 0.035, 0.035))
    return p


def outside(t, p, far):
    t.wall("south", Z, -X, X, 0, EAVE, p["front"], [] if far else FRONT, Y0=0)
    t.wall("north", -Z, -X, X, 0, EAVE, p["rear"], [] if far else REAR)
    t.face("west", -Z, Z, 0, EAVE, -X, p["west"], whole=True)
    t.face("east", -Z, Z, 0, EAVE, X, p["east"], whole=True)
    # the stepped front parapet (its brick and coping are on the front picture)
    t.face("south", -X, X, EAVE, 7.72, Z, p["front"], -X, X, 0, ground=False)
    t.face("south", -3.0, 3.0, 7.72, 8.09, Z, p["front"], -X, X, 0, ground=False)
    for way, at, a0, a1 in (("north", -Z, -X, X), ("west", -X, -Z, Z), ("east", X, -Z, Z)):
        t.face(way, a0, a1, EAVE, 7.72, at, p["brick"], ground=False)
    if not far:
        ix, iz = X - T, Z - T
        for way, at, a0, a1, top in (("north", iz, -X, X, 7.72), ("south", -iz, -X, X, 7.72), ("east", -ix, -iz, iz, 7.72), ("west", ix, -iz, iz, 7.72)):
            t.face(way, a0, a1, 7.12, top, at, p["brick"], ground=False)
        t.face("north", -3.0, 3.0, 7.72, 8.09, iz, p["brick"], ground=False)
        for x0, x1, z0, z1, y in ((-X, -3.0, iz, Z, 7.72), (3.0, X, iz, Z, 7.72), (-3.0, 3.0, iz, Z, 8.09),
                                  (-X, X, -Z, -iz, 7.72), (-X, -ix, -iz, iz, 7.72), (ix, X, -iz, iz, 7.72)):
            t.flat_up(x0, x1, z0, z1, y, p["lime"], whole=True)
        for x, way in ((-3.0, "west"), (3.0, "east")):
            t.face(way, iz, Z, 7.72, 8.09, x, p["lime"], whole=True, ground=False)
    t.flat_up(-X + T, X - T, -Z + T, Z - T, 7.24, p["roof"], whole=True)
    t.face("south", -2.5, 2.5, 7.14, 7.82, Z + 0.05, p["sign"], whole=True, ground=False)
    # the hose tower and its slate cap
    a, b, c, d = TX - 1.25, TX + 1.25, TZ - 1.25, TZ + 1.25
    for way, at, a0, a1 in (("south", d, a, b), ("north", c, a, b), ("east", b, c, d), ("west", a, c, d)):
        t.face(way, a0, a1, 7.24, 9.85, at, p["tower"], whole=True, ground=False)
    base = [(a - 0.12, 9.82, d + 0.12), (b + 0.12, 9.82, d + 0.12), (b + 0.12, 9.82, c - 0.12), (a - 0.12, 9.82, c - 0.12)]
    for i in range(4):
        sh.shape(t, p["slate"], [base[i], base[(i + 1) % 4], (TX, 10.65, TZ)], [(0, 0), (2.8, 0), (1.4, 1.6)])
    t.flat_up(a - 0.12, b + 0.12, c - 0.12, d + 0.12, 9.82, p["lime"], down=True, whole=True)
    # the yard things
    for x in (-5.28, -1.15, 2.98):
        t.box((x, 0.53, Z + 0.36), (0.18, 0.99, 0.18), p["bollard"], sides="SEW" if far else "SNEWU")
    t.box((-5.55, 0.49, Z + 1.12), (0.3, 0.9, 0.3), p["hydrant"], sides="SEW" if far else "SNEWU")
    cv.strut(t, p["iron"], (5.65, 0.0, Z + 1.12), (5.65, 1.2, Z + 1.12), 0.1)
    t.box((5.65, 1.41, Z + 1.12), (0.3, 0.42, 0.24), p["alarm"], sides="SEW" if far else "SNEWUD")
    if far:
        return
    t.box((5.65, 1.76, Z + 1.12), (0.14, 0.24, 0.14), p["red"], sides="SNEWU")
    t.box((-5.55, 0.6, Z + 1.12), (0.42, 0.15, 0.15), p["red"], sides="SNEWU")
    t.box((4.65, 2.56, -Z - 0.42), (1.66, 0.08, 0.84), p["iron"], sides="NEWUD")
    t.flat_up(-6.3, 6.3, Z, Z + 1.88, FL, p["apron"], whole=True)
    t.flat_up(3.55, 5.75, -Z - 1.2, -Z, FL, p["pad"], whole=True)
    for x, w, h in ((-3.35, 3.5, 3.85), (1.05, 3.5, 3.85), (4.65, 1.2, 2.25)):
        cv.reveals(t, p["iron"], "x", Z - T, Z, x, w, FL, h)
    cv.reveals(t, p["iron"], "x", -Z, -Z + T, 4.65, 1.2, FL, 2.15)


def inside(t, p):
    a, b, c, d = -X + T, X - T, -Z + T, Z - T
    t.flat_up(a, b, c, d, FL, p["floor"], whole=True)
    t.flat_up(a, b, c, d, CEIL, p["ceiling"], down=True, whole=True)
    t.wall("north", d, a, b, FL, CEIL, p["in front"], FRONT)
    t.wall("south", c, a, b, FL, CEIL, p["in rear"], REAR)
    t.face("east", c, d, FL, CEIL, a, p["in west"], whole=True)
    t.face("west", c, d, FL, CEIL, b, p["in east"], whole=True)
    # the rolled-up doors and their tracks
    for x in BAYS:
        t.box((x, FL + 3.68, Z - 0.16), (3.44, 0.34, 0.1), p["rolled"], sides="SND")
        for dx in (-1.66, 1.66):
            cv.strut(t, p["iron"], (x + dx, 3.92, Z - 0.3), (x + dx, 3.92, Z - 3.5), 0.08)
    t.box((4.14, FL + 1.11, Z - 0.8), (0.06, 2.2, 1.04), p["leaf"], sides="EWSNU")
    # lockers, the pole, the air-pack bench, the watch desk
    t.box((-5.58, FL + 1.02, 0.8), (0.58, 2.04, 3.8), p["lockers"], sides="SNEU", per={"S": p["red"], "N": p["red"], "U": p["red"]})
    cv.strut(t, p["brass"], (2.55, FL, -1.85), (2.55, CEIL, -1.85), 0.11)
    t.box((-2.2, FL + 0.77, -4.52), (3.4, 1.54, 0.72), p["bench"], sides="SEW", per={"E": p["red"], "W": p["red"]})
    t.flat_up(-3.9, -0.5, -4.88, -4.14, FL + 0.97, p["top"], whole=True)
    t.box((4.55, FL + 0.44, 0.55), (1.9, 0.88, 0.82), p["desk"], sides="SNEW")
    t.flat_up(3.57, 5.53, 0.11, 0.99, FL + 0.89, p["desk top"], whole=True)
    t.box((4.15, FL + 1.04, 0.55), (0.34, 0.3, 0.26), p["set"], sides="SNEWU", per={"E": p["iron"], "N": p["iron"], "U": p["iron"]})
    t.box((5.05, FL + 1.02, 0.62), (0.26, 0.24, 0.2), p["brass"], sides="SNEWU")


def model(t, p, st, far):
    outside(t, p, far)
    if far:
        return
    t.inside()
    inside(t, p)


ot.build(__file__, "oxgate_firehouse", {"": {"seed": 53}}, paint, model,
         "Oxgate's 1924 firehouse, painted: red brick and limestone, the stepped parapet with its blank fascia, the hose "
         "tower, two open bays and the watch door, hydrant and alarm box, and the walkable ground floor with turnout "
         "lockers, the brass pole, the air-pack bench and the watch desk under the rail-crossing board.")
