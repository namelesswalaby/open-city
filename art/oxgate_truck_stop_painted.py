"""Oxgate's truck stop, painted: the lot, its stripes and the scale are one picture; canopies, store and diner are real.

Run with:  python3 art/build.py oxgate_truck_stop_painted
Today's shape and solid (art/oxgate_truck_stop.py), on art/lib/oc_trade.py. A family from out of state owns it and the
cook rents the diner: trucks round the back, cars at the front.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import oc_painter as op
import oc_trade as ot

STUCCO, TEAL, AMBER, CREAM, BRICK = "#d9ccb0", "#2f6e70", "#d8922e", "#ede5d0", "#8e4a35"
RED, BLUE, YELLOW, DARK, CONC = "#b23a2c", "#2c5f96", "#d9a526", "#2c2b2e", "#b3ada0"
LOT = (-59.0, 59.0, -39.0, 39.0)
SX0, SX1, SZ0, SZ1 = -6.0, 24.0, 2.0, 20.0
WH, PH, FLOOR, CEIL, T = 4.6, 5.45, 0.05, 4.3, 0.32
SOUTH = [(3.0, 1.8, 0.0, 2.39), (15.0, 1.8, 0.0, 2.39)]
NORTH = [(4.5, 1.6, 0.0, 2.34), (17.5, 1.2, 0.0, 2.29)]
POLES = [(-56.5, -36.5), (-19.0, -36.5), (19.0, -36.5), (56.5, -36.5), (-56.5, -9.5), (56.5, -9.5), (-54.0, 28.0), (54.0, 28.0)]
ISLES = (-45.5, -38.5, -31.5, -24.5)


def lot(r):
    """Metres from the west edge and the SOUTH edge (the road side): r's up is north."""
    def X(x):
        return x - LOT[0]

    def Y(z):
        return LOT[3] - z
    r.fill("#59585a")
    r.mottle(9.0, 7.0, 0.14, warm=False)
    r.mottle(0.7, 0.7, 0.08, warm=False)
    for x, z, w, d in ((-20.0, -8.0, 9, 5), (30.0, -6.0, 7, 8), (-48.0, 24.0, 10, 6)):          # patched
        r.fill("#444347", r.box(X(x), Y(z + d), X(x + w), Y(z), 0.3), 0.8)
    for x in ISLES:                                                              # where the rigs stand and drip
        r.shade(r.oval(X(x + 3.3), Y(3.0), 1.4, 6.0, 0.9), "#2a2628", 0.55)
    for x0, x1, z0, z1 in ((-50.0, -20.0, -8.0, 16.0), (-4.0, 22.0, 23.0, 36.0), (-6.3, 24.3, -0.5, 2.0), (-6.3, 24.3, 20.0, 22.5)):
        r.fill("#a49e90", r.box(X(x0), Y(z1), X(x1), Y(z0)))
        x = x0 + 5.0
        while x < x1:
            r.shade(r.box(X(x), Y(z1), X(x) + 0.12, Y(z0)), "#6a645a", 0.6)
            x += 5.0
    for x in ISLES + (3.5, 14.5):
        r.shade(r.oval(X(x + 1.8), Y(4.0 if x < -20 else 29.5), 0.9, 2.2, 0.9), "#4a3c30", 0.5)
    pitch = 4.0 / math.sin(math.radians(60))
    for i in range(21):
        x = -53.0 + i * pitch
        r.fill("#c9a23a", r.line(X(x), Y(-12.5), X(x + 11.5), Y(-32.42), 0.2), 0.85)
        if i < 20:
            r.shade(r.line(X(x + 4.5), Y(-17.0), X(x + 10.0), Y(-27.0), 1.0, 0.3), "#2a2628", float(r.rng.uniform(0.15, 0.5)))
    for k in range(7):
        r.fill("#dcd8c8", r.box(X(24.43 + 2.8 * k), Y(31.7), X(24.57 + 2.8 * k), Y(26.3)), 0.85)
    r.fill("#bcb6a8", r.box(X(42.2), Y(19.0), X(45.8), Y(-2.0)))                 # the truck scale's deck
    for z in (-2.0, 1.5, 8.5, 15.5, 19.0):
        r.fill(DARK, r.box(X(42.2), Y(z) - 0.12, X(45.8), Y(z) + 0.02), 0.8)
    for x, z in ((-12.0, -9.0), (-12.0, 26.0), (36.0, -9.0), (34.0, 24.0)):     # painted arrows
        r.fill("#dcd8c8", r.box(X(x) - 0.2, Y(z) - 2.0, X(x) + 0.2, Y(z)), 0.6)
        r.fill("#dcd8c8", r.poly([(X(x) - 0.8, Y(z)), (X(x) + 0.8, Y(z)), (X(x), Y(z) + 1.4)]), 0.6)


def stucco(r, x_of, windows, high=PH):
    """A store wall: brick foot, stucco, windows (middle x, width, sill, head), the teal parapet."""
    r.fill(STUCCO)
    r.mottle(1.6, 1.2, 0.07)
    r.fill(BRICK, r.box(0, 0, r.mw, 0.9))
    for k in range(int(r.mw / 0.42)):
        r.shade(r.box(0.42 * k, 0, 0.42 * k + 0.03, 0.9), "#4a2a1a", 0.35)
    for y in (0.3, 0.6):
        r.shade(r.box(0, y, r.mw, y + 0.03), "#4a2a1a", 0.35)
    r.fill(CREAM, r.box(0, 0.9, r.mw, 1.0))
    for i, (mid, w, y0, y1) in enumerate(windows):
        x = x_of(mid)
        ot.glazing(r, x - w / 2, y0 + 0.05, x + w / 2, y1, panes=max(2, int(round(w / 1.4))), frame="#c2c4c0")
        r.shade(r.box(x - w / 2, y0 - 0.25, x + w / 2, y0), "#5a4030", 0.35)
    r.fill(TEAL, r.box(0, WH, r.mw, high))
    r.fill(AMBER, r.box(0, WH, r.mw, WH + 0.14))
    r.fill(CREAM, r.box(0, high - 0.12, r.mw, high))
    op.weather(r, top=0.15, foot=0.4, runs=7)


def paint(s, st):
    p = {}
    p["lot"] = r = ot.block(s, "lot", LOT[1] - LOT[0], LOT[3] - LOT[2], 8.5)
    lot(r)
    front = SOUTH
    p["front"] = r = ot.block(s, "store front", 30.0, PH, 32)
    stucco(r, lambda x: x - SX0, [(-2.0, 4.4, 0.9, 2.8), (9.0, 5.4, 0.9, 2.8), (20.0, 4.4, 0.9, 2.8)])
    for mid, w, _, head in front:
        x = mid - SX0
        r.fill("#c2c4c0", r.box(x - w / 2 - 0.1, 0, x + w / 2 + 0.1, head + 0.1))
    r.fill(CREAM, r.box(8.0, 4.72, 22.0, 5.3))
    r.raised(8.05, 4.77, 21.95, 5.25, 0.05, sunk=True)
    for x, c in ((6.4, RED), (23.1, BLUE)):                                     # painted-out posters by the doors
        r.fill(c, r.box(x, 1.2, x + 0.9, 2.4))
        r.fill(CREAM, r.oval(x + 0.45, 2.0, 0.28, 0.24))
        for k in range(3):
            r.fill(CREAM, r.box(x + 0.12, 1.32 + 0.13 * k, x + 0.78, 1.37 + 0.13 * k), 0.8)
    p["back"] = r = ot.block(s, "store back", 30.0, PH, 32)
    stucco(r, lambda x: SX1 - x, [(-1.5, 4.2, 1.0, 2.6), (10.5, 4.2, 1.0, 2.6)])
    for mid, w, _, head in NORTH:
        x = SX1 - mid
        r.fill("#c2c4c0", r.box(x - w / 2 - 0.1, 0, x + w / 2 + 0.1, head + 0.1))
    r.fill(CREAM, r.box(9.0, 4.72, 21.0, 5.3))
    x = SX1 - 17.5
    r.fill(CREAM, r.box(x - 1.1, 2.5, x + 1.1, 2.94))
    r.fill(BLUE, r.oval(x - 0.6, 2.72, 0.13, 0.13))
    for k in range(3):
        r.fill(BLUE, r.line(x - 0.6, 2.72, x - 0.75 + 0.15 * k, 2.55, 0.025))
    r.fill("#8d9096", r.box(3.0, 1.2, 4.1, 2.0))
    r.drip(3.5, 1.2, 1.0, 0.4, alpha=0.6)
    p["west"] = r = ot.block(s, "store west", 18.0, PH, 32)
    stucco(r, lambda z: z - SZ0, [(7.5, 3.6, 1.0, 2.6), (14.5, 3.6, 1.0, 2.6)])
    p["east"] = r = ot.block(s, "store east", 18.0, PH, 32)
    stucco(r, lambda z: SZ1 - z, [(14.0, 4.4, 0.95, 2.75)])
    p["inwest"] = r = ot.block(s, "inside west", 18.0, CEIL, 28)
    r.fill(CREAM)
    r.mottle(1.6, 1.0, 0.05)
    for mid in (7.5, 14.5):                                                     # seen from inside: left is north
        x = mid - SZ0
        ot.glazing(r, x - 1.8, 1.05, x + 1.8, 2.6, panes=3, frame="#c2c4c0", day=True)
    r.fill(TEAL, r.box(0, 3.1, 18, 3.45))
    ot.foot(r, 0.35)
    p["ineast"] = r = ot.block(s, "inside east", 18.0, CEIL, 28)
    r.fill(CREAM)
    r.mottle(1.6, 1.0, 0.05)
    x = 14.0 - SZ0
    ot.glazing(r, x - 2.2, 1.0, x + 2.2, 2.75, panes=3, frame="#c2c4c0", day=True)
    r.fill(RED, r.box(0, 3.1, 18, 3.45))
    ot.foot(r, 0.35)
    p["inwall"] = r = ot.strip(s, "inside wall", 10.0, CEIL, 28)
    r.fill(CREAM)
    r.mottle(1.6, 1.0, 0.05)
    r.fill(TEAL, r.box(0, 0, 10, 0.3))
    r.fill("#9aa4a6", r.box(0.6, 0.3, 4.4, 2.3))                                # a wall of drink coolers
    for k in range(4):
        r.fill("#c2c4c0", r.box(0.6 + 0.95 * k, 0.3, 0.66 + 0.95 * k, 2.3))
        for row in range(4):
            y = 0.42 + 0.47 * row
            for j in range(5):
                c = (RED, BLUE, AMBER, "#3a7a4a", CREAM)[int(r.rng.integers(5))]
                r.fill(c, r.box(0.72 + 0.95 * k + 0.17 * j, y, 0.83 + 0.95 * k + 0.17 * j, y + 0.3))
    r.light(r.box(0.6, 0.3, 4.4, 2.3), "#dff4ff", 0.2)
    r.fill("#f2eee2", r.box(5.8, 1.3, 7.6, 2.6))                                 # the road map
    for k in range(5):
        r.fill((BLUE, RED, "#3a7a4a")[k % 3], r.line(5.9, 1.45 + 0.2 * k, 7.5, 2.4 - 0.17 * k, 0.03))
    for k in range(3):
        r.fill("#55504a", r.box(8.3, 1.5 + 0.35 * k, 9.5, 1.56 + 0.35 * k))
        for j in range(5):
            r.fill((AMBER, RED, TEAL)[(j + k) % 3], r.box(8.35 + 0.23 * j, 1.56 + 0.35 * k, 8.52 + 0.23 * j, 1.8 + 0.35 * k))
    ot.under(r, 0.5, 0.6)
    p["shower"] = r = ot.block(s, "shower doors", 9.0, 3.3, 36)
    r.fill("#cfdcda")
    for k in range(30):
        r.shade(r.box(0.3 * k, 0, 0.3 * k + 0.015, 3.3), "#4a6a68", 0.4)
    for k in range(11):
        r.shade(r.box(0, 0.3 * k, 9, 0.3 * k + 0.015), "#4a6a68", 0.4)
    for k, stx in enumerate((16.0, 19.2, 22.0)):                                # seen from the north: left is east
        x = 23.6 - stx
        r.fill(TEAL, r.box(x - 0.5, 0, x + 0.5, 2.2))
        r.raised(x - 0.4, 0.2, x + 0.4, 2.0, 0.05, sunk=True)
        r.fill(RED if k == 1 else "#4a9a5a", r.oval(x + 0.28, 1.15, 0.07, 0.07))
        r.fill(CREAM, r.box(x - 0.15, 2.3, x + 0.15, 2.62))
        r.letters("123"[k], x, 2.34, 0.23, DARK)
    ot.foot(r, 0.35)
    p["floor"] = r = ot.block(s, "store floor", 30.0, 18.0, 20)
    r.fill("#cdc2a6")
    r.mottle(2.0, 2.0, 0.07)
    for i in range(60):
        for j in range(36):
            if (i + j) % 2:
                r.shade(r.box(i * 0.5, j * 0.5, i * 0.5 + 0.5, j * 0.5 + 0.5), "#9a8a70", 0.45)
    for x, y in ((9.0, 2.0), (21.0, 2.0), (10.5, 16.0), (23.5, 16.0), (9, 9)):   # scuffed by the doors
        r.shade(r.oval(x, y, 1.6, 2.0, 0.9), "#5a4a3a", 0.3)
    p["ceil"] = r = ot.block(s, "store ceiling", 30.0, 18.0, 10)
    r.fill("#e6e0d0")
    r.mottle(3.0, 3.0, 0.05)
    for i in range(5):
        for j in range(3):
            x, y = 3.0 + 6 * i, 3.0 + 6 * j
            r.light(r.oval(x, y, 2.2, 1.6, 0.9), "#fff0c8", 0.6)
            r.fill("#fff8e0", r.box(x - 1.2, y - 0.25, x + 1.2, y + 0.25))
    p["shelves"] = r = ot.block(s, "shelves", 5.4, 1.7, 40)
    r.fill("#8d9096")
    for row in range(4):
        y = 0.12 + 0.4 * row
        x = 0.08
        while x < 5.2:
            w = float(r.rng.uniform(0.14, 0.32))
            c = (RED, BLUE, AMBER, "#3a7a4a", CREAM, "#7a4a8a")[int(r.rng.integers(6))]
            r.fill(c, r.box(x, y, x + w - 0.03, y + float(r.rng.uniform(0.18, 0.32))))
            r.fill(CREAM, r.box(x + 0.02, y + 0.08, x + w - 0.05, y + 0.13), 0.7)
            x += w
    r.shade(r.box(0, 0, 5.4, 0.1), DARK, 0.6)
    p["counter"] = r = ot.block(s, "counter", 7.7, 0.96, 40)
    r.fill(TEAL)
    r.mottle(0.9, 0.2, 0.08)
    for k in range(17):
        r.shade(r.box(0.45 * k, 0, 0.45 * k + 0.03, 0.96), DARK, 0.45)
    r.fill("#c2c4c0", r.box(0, 0.84, 7.7, 0.96))
    r.fill(AMBER, r.box(0, 0.68, 7.7, 0.74))
    p["steel"] = r = ot.flat(s, "stainless", "#b6bcc0", 0.1)
    p["top"] = r = ot.block(s, "grill top", 4.0, 0.9, 48)
    r.fill("#b6bcc0")
    r.mottle(0.6, 0.3, 0.1)
    r.fill("#3a3434", r.box(0.3, 0.12, 1.9, 0.78))                              # the flattop, two eggs and bacon on it
    for x in (0.7, 1.15):
        r.fill("#f4efe2", r.oval(x, 0.5, 0.15, 0.13))
        r.fill("#e8a820", r.oval(x, 0.5, 0.055, 0.055))
    for k in range(3):
        r.fill("#9a4a2a", r.box(1.45 + 0.12 * k, 0.25, 1.52 + 0.12 * k, 0.65))
    for x in (2.6, 3.2):
        r.fill("#efeadc", r.oval(x, 0.45, 0.19, 0.19))
        r.fill("#6a3a1a", r.oval(x, 0.45, 0.09, 0.09))
    p["vinyl"] = r = ot.flat(s, "vinyl", RED, 0.1)
    p["wood"] = r = ot.flat(s, "table top", "#9a6a40", 0.12)
    p["roof"] = r = ot.block(s, "roof", 30.0, 18.0, 10)
    r.fill("#6c6862")
    r.mottle(3.0, 2.5, 0.14)
    for x, y in ((7, 9), (21, 9)):
        r.shade(r.oval(x, y, 3, 2.5, 0.9), "#3a342c", 0.3)
    p["amber"] = ot.flat(s, "eyebrow", AMBER, 0.12)
    p["teal"] = ot.flat(s, "teal", TEAL, 0.08)
    p["cream"] = ot.flat(s, "cream", CREAM, 0.07)
    p["conc"] = r = ot.flat(s, "concrete", CONC, 0.14)
    p["dark"] = ot.flat(s, "dark", DARK, 0.08)
    p["yellow"] = ot.flat(s, "yellow", YELLOW, 0.14)
    p["pole"] = ot.flat(s, "pole", "#8d949a", 0.1)
    p["lamp"] = ot.flat(s, "lamp", "#fff0c4", 0.0)
    p["jersey"] = r = ot.strip(s, "barrier", 12.0, 0.9, 30)
    r.fill(CONC)
    r.mottle(1.0, 0.5, 0.1)
    for x in (0.0, 4.0, 8.0):
        r.shade(r.box(x, 0, x + 0.07, 0.9), "#4a443a", 0.8)
    r.shade((1 - op.ramp(r.Y, 0.0, 0.5)) * r.noise(0.5, 0.3), "#3a3028", 0.8)
    r.fill(DARK, r.line(5.4, 0.3, 6.3, 0.55, 0.05), 0.7)
    for name, wide in (("diesel fascia", 28.4), ("car fascia", 22.0)):
        p[name] = r = ot.block(s, name, wide, 1.08, 32)
        r.fill(TEAL)
        r.fill(CREAM, r.box(0, 0.45, wide, 1.08))
        r.fill(AMBER, r.box(0, 0.2, wide, 0.42))
        r.fill("#f6f1e2", r.box(wide / 2 - 4.0, 0.48, wide / 2 + 4.0, 0.98))
        r.raised(wide / 2 - 3.95, 0.52, wide / 2 + 3.95, 0.94, 0.04, sunk=True)
        r.mottle(2.0, 0.6, 0.05)
        for x in (3.0, wide - 5.0, wide - 1.6):
            r.drip(x, 0.45, 0.4, 0.3, alpha=0.5)
    p["soffit"] = r = ot.block(s, "soffit", 28.4, 20.0, 9)
    r.fill("#d8d2c0")
    r.mottle(3.0, 3.0, 0.07)
    for k in range(4):
        x = 28.4 / 2 + (-45.5 + 7 * k + 3.2 + 35.0)
        r.light(r.box(x - 1.2, 6.0, x + 1.2, 14.0, 1.0), "#fff0c8", 0.6)
        r.fill("#fff8e0", r.box(x - 0.25, 7.0, x + 0.25, 13.0))
    r.shade(r.oval(8, 9, 4, 3, 0.9), "#5a5048", 0.2)
    for name, colour, w, h in (("diesel pump", RED, 1.1, 1.88), ("def pump", BLUE, 0.85, 1.72), ("car pump", RED, 0.84, 1.54)):
        p[name] = r = ot.block(s, name, w, h, 56)
        r.fill(colour)
        r.mottle(0.5, 0.6, 0.08)
        r.fill("#c2c4c0", r.box(0.08, h - 0.68, w - 0.08, h - 0.12))
        r.fill("#1c2a2c", r.box(0.16, h - 0.45, w - 0.16, h - 0.2))
        for k in range(3):
            r.fill("#8ae0b0", r.box(0.22 + 0.16 * k, h - 0.38, 0.32 + 0.16 * k, h - 0.28))
        r.fill(CREAM, r.box(0.14, h - 0.64, w - 0.14, h - 0.52))
        r.fill(DARK, r.line(w - 0.2, h - 0.8, w - 0.12, 0.35, 0.07))
        r.fill(DARK, r.line(w - 0.12, 0.35, w * 0.4, 0.55, 0.07))
        r.fill("#e8e2d0", r.box(0.2, 0.75, 0.42, 1.0))
        r.shade((1 - op.ramp(r.Y, 0.0, 0.5)), "#3a2a1c", 0.6)
    p["pylon"] = r = ot.block(s, "pylon sign", 5.8, 3.4, 30)
    r.fill(TEAL)
    r.fill(CREAM, r.box(0.3, 0.32, 5.5, 3.08))
    r.fill(AMBER, r.box(0.3, 2.45, 5.5, 2.75))
    r.mottle(1.0, 0.8, 0.06)
    r.raised(0.42, 0.44, 5.38, 2.25, 0.07, sunk=True)
    r.fill(RED, r.box(0.75, 0.9, 1.5, 1.9))                                     # a pump and a steaming mug
    r.fill(CREAM, r.box(0.9, 1.45, 1.35, 1.75))
    r.fill(DARK, r.line(1.5, 1.7, 1.75, 1.0, 0.07))
    r.fill(DARK, r.box(4.3, 0.95, 4.95, 1.6))
    r.fill(DARK, r.oval(5.05, 1.3, 0.22, 0.2))
    r.fill(CREAM, r.oval(5.03, 1.3, 0.11, 0.1))
    for k in range(2):
        r.fill("#8a8078", r.line(4.45 + 0.3 * k, 1.75, 4.55 + 0.3 * k, 2.1, 0.05))
    r.drip(3.1, 3.0, 1.4, 0.2, alpha=0.35)
    p["ice"] = r = ot.block(s, "ice chest", 1.8, 1.3, 48)
    r.fill("#e6e8e4")
    r.fill(BLUE, r.box(0, 0.85, 1.8, 1.3))
    for k in range(3):
        x = 0.45 + 0.45 * k
        for a in range(3):
            dx, dy = math.cos(a * 1.047) * 0.13, math.sin(a * 1.047) * 0.13
            r.fill(CREAM, r.line(x - dx, 1.08 - dy, x + dx, 1.08 + dy, 0.035))
    r.raised(0.1, 0.12, 0.85, 0.75, 0.05)
    r.raised(0.95, 0.12, 1.7, 0.75, 0.05)
    r.shade(1 - op.ramp(r.Y, 0.0, 0.4), "#5a4a3a", 0.5)
    p["cage"] = r = ot.block(s, "gas bottles", 1.6, 1.5, 48)
    r.fill("#3c4044")
    for row in range(2):
        for k in range(4):
            r.fill("#d8d8d0", r.oval(0.24 + 0.37 * k, 0.4 + 0.68 * row, 0.16, 0.27))
            r.fill("#8a8a80", r.box(0.18 + 0.37 * k, 0.63 + 0.68 * row, 0.3 + 0.37 * k, 0.72 + 0.68 * row))
    for k in range(9):
        r.fill("#6a7074", r.box(0.2 * k, 0, 0.2 * k + 0.035, 1.5), 0.85)
    r.fill("#6a7074", r.box(0, 0.7, 1.6, 0.76))
    return p


def jambs(t, p, hole, z0, z1):
    a, b, head = hole[0] - hole[1] / 2, hole[0] + hole[1] / 2, hole[3]
    t.face("east", z0, z1, 0, head, a, p["steel"], whole=True)
    t.face("west", z0, z1, 0, head, b, p["steel"], whole=True)
    t.flat_up(a, b, z0, z1, head, p["steel"], down=True, whole=True)


def store(t, p, far):
    t.wall("south", SZ1, SX0, SX1, 0, PH, p["front"], [] if far else SOUTH)
    t.wall("north", SZ0, SX0, SX1, 0, PH, p["back"], [] if far else NORTH)
    t.face("west", SZ0, SZ1, 0, PH, SX0, p["west"], whole=True)
    t.face("east", SZ0, SZ1, 0, PH, SX1, p["east"], whole=True)
    t.flat_up(SX0, SX1, SZ0, SZ1, WH, p["roof"], whole=True)
    for z, d in ((SZ1, 1), (SZ0, -1)):
        half = 11.0 if d > 0 else 10.0
        t.box((9.0, 3.16, z + 0.9 * d), (2 * half, 0.22, 1.8), p["amber"], sides=("SEWUD" if d > 0 else "NEWUD"))
    if far:
        return
    a, b, c, d = SX0 + T, SX1 - T, SZ0 + T, SZ1 - T
    for way, at, lo, hi in (("north", SZ1 - T, a, b), ("south", SZ0 + T, a, b), ("east", SX0 + T, c, d), ("west", SX1 - T, c, d)):
        t.face(way, lo, hi, WH, PH, at, p["teal"], whole=True, ground=False)
    for u0, u1, v0, v1 in ((SX0, SX1, SZ0, c), (SX0, SX1, d, SZ1), (SX0, a, c, d), (b, SX1, c, d)):
        t.flat_up(u0, u1, v0, v1, PH, p["cream"], whole=True)
    for hole in SOUTH:
        jambs(t, p, hole, SZ1 - T, SZ1)
    for hole in NORTH:
        jambs(t, p, hole, SZ0, SZ0 + T)
    for hx in (1.0, 15.0):
        t.box((hx, WH + 0.5, 9.5), (2.2, 1.0, 1.8), p["pole"], sides="SNEWU", per={"U": p["dark"]})


def diesel(t, p, far):
    t.box((-35.0, 5.72, 4.0), (28.4, 1.04, 20.0), p["diesel fascia"], sides="SNEWUD",
          per={"U": p["roof"], "D": p["soffit"], "E": p["teal"], "W": p["teal"]})
    for x in ISLES:
        if not far:
            t.box((x, 0.11, 4.0), (1.4, 0.22, 15.0), p["conc"], sides="SNEWU")
            for z in (-3.1, 11.1):
                t.box((x, 0.66, z), (0.22, 1.1, 0.22), p["yellow"], sides="SNEWU")
        for z in (-0.4, 8.4):
            t.box((x, 2.6, z), (0.38, 5.2, 0.38), p["cream"], sides="SE" if far else "SNEW")
        if far:
            continue
        for z, w, h, d, piece in ((2.8, 0.76, 1.88, 1.1, "diesel pump"), (5.8, 0.66, 1.72, 0.85, "def pump")):
            t.box((x, 0.21 + h / 2, z), (w, h, d), p[piece], sides="SNEWU", per={"U": p["dark"]})


def cars(t, p, far):
    t.box((9.0, 4.94, 29.5), (22.0, 0.88, 9.0), p["car fascia"], sides="SNEWUD",
          per={"U": p["roof"], "D": p["soffit"], "E": p["teal"], "W": p["teal"]})
    for x in (3.5, 14.5):
        t.box((x, 2.25, 29.5), (0.34, 4.5, 0.34), p["cream"], sides="SE" if far else "SNEW")
        if far:
            continue
        t.box((x, 0.1, 29.5), (1.2, 0.2, 7.6), p["conc"], sides="SNEWU")
        for z in (27.4, 31.6):
            t.box((x, 0.96, z), (0.64, 1.54, 0.84), p["car pump"], sides="SNEWU", per={"U": p["dark"]})
        for z in (25.95, 33.05):
            t.box((x, 0.56, z), (0.18, 0.92, 0.18), p["yellow"], sides="SNEWU")


def yard(t, p, far):
    t.flat_up(LOT[0], LOT[1], LOT[2], LOT[3], 0.035, p["lot"], whole=True)
    for way, at, a, b in (("south", -38.66, -58.8, 58.8), ("east", -58.66, -38.8, 18.0), ("west", 58.66, -38.8, 18.0)):
        t.face(way, a, b, 0, 0.86, at, p["jersey"])
    t.box((48.0, 12.6, 34.0), (5.8, 3.4, 0.46), p["pylon"], sides="SN" if far else "SNEWUD",
          per={"E": p["teal"], "W": p["teal"], "U": p["teal"], "D": p["teal"]})
    t.box((48.0, 5.9, 34.0), (0.48, 10.0, 0.48), p["dark"], sides="SE" if far else "SNEW")
    if far:
        return
    for way, at, a, b in (("north", -38.94, -58.8, 58.8), ("west", -58.94, -38.8, 18.0), ("east", 58.94, -38.8, 18.0)):
        t.face(way, a, b, 0, 0.86, at, p["jersey"])
    t.flat_up(-58.94, 58.94, -38.94, -38.66, 0.86, p["conc"], whole=True)
    t.flat_up(-58.94, -58.66, -38.66, 18.0, 0.86, p["conc"], whole=True)
    t.flat_up(58.66, 58.94, -38.66, 18.0, 0.86, p["conc"], whole=True)
    t.box((48.0, 0.5, 34.0), (1.1, 1.0, 1.1), p["conc"], sides="SNEWU")
    for x, z in POLES:
        t.box((x, 0.42, z), (0.64, 0.84, 0.64), p["conc"], sides="SNEWU")
        t.box((x, 6.1, z), (0.2, 10.6, 0.2), p["pole"], sides="SNEW")
        t.box((x, 11.36, z), (1.9, 0.22, 0.3), p["dark"], sides="SNEWU")
        t.flat_up(x - 0.9, x + 0.9, z - 0.13, z + 0.13, 11.24, p["lamp"], down=True, whole=True)
    # the scale: kerbs and the ticket post a driver leans out to
    for side in (-1, 1):
        t.box((44.0 + side * 1.94, 0.13, 8.5), (0.24, 0.22, 21.0), p["yellow"], sides="SNEWU")
    t.box((41.58, 1.48, 3.3), (0.18, 2.72, 0.18), p["yellow"], sides="SNEWU")
    t.box((41.74, 2.45, 3.3), (0.28, 0.44, 0.36), p["dark"], sides="SNEWUD")
    t.box((41.58, 1.75, 3.52), (0.64, 0.48, 0.05), p["cream"], sides="SNU")


def front_of_store(t, p):
    t.box((-3.6, 0.69, 20.55), (1.8, 1.3, 0.8), p["ice"], sides="SEWU", per={"E": p["cream"], "W": p["cream"], "U": p["cream"]})
    t.box((22.6, 0.79, 20.5), (1.6, 1.5, 0.7), p["cage"], sides="SEWU", per={"E": p["dark"], "W": p["dark"], "U": p["dark"]})
    for x, z, c in ((5.0, 20.5, "teal"), (13.0, 20.5, "teal"), (6.6, 1.5, "dark"), (-4.0, 1.4, "dark")):
        t.box((x, 0.55, z), (0.6, 1.02, 0.6), p[c], sides="SNEWU")
    t.box((20.6, 0.2, 1.4), (0.5, 0.32, 0.4), p["yellow"], sides="SNEWU")        # the cleaner's bucket and mop
    t.box((20.75, 0.75, 1.45), (0.05, 1.2, 0.05), p["wood"], sides="SNEW")


def inside(t, p):
    a, b, c, d = SX0 + T, SX1 - T, SZ0 + T, SZ1 - T
    t.flat_up(a, b, c, d, FLOOR, p["floor"], whole=True)
    t.flat_up(a, b, c, d, CEIL, p["ceil"], down=True, whole=True)
    for hole, z0 in [(h, SZ1 - T) for h in SOUTH] + [(h, SZ0) for h in NORTH]:
        t.flat_up(hole[0] - hole[1] / 2, hole[0] + hole[1] / 2, z0, z0 + T, FLOOR, p["conc"], whole=True)
    t.wall("north", d, a, b, FLOOR, CEIL, p["inwall"], SOUTH)
    t.wall("south", c, a, b, FLOOR, CEIL, p["inwall"], NORTH)
    t.face("east", c, d, FLOOR, CEIL, a, p["inwest"], whole=True)
    t.face("west", c, d, FLOOR, CEIL, b, p["ineast"], whole=True)
    # the showers' corner
    t.box((14.5, 1.65, 5.7), (0.2, 3.3, 6.7), p["cream"], sides="SNEWU")
    t.face("north", 14.6, b, FLOOR, 3.3, 8.9, p["shower"], whole=True)
    t.face("south", 14.4, b, FLOOR, 3.3, 9.1, p["inwall"])
    t.flat_up(14.4, b, 8.9, 9.1, 3.3, p["cream"], whole=True)
    # till counter and the two aisles
    t.box((3.0, FLOOR + 0.48, 11.5), (4.6, 0.96, 1.2), p["counter"], sides="SNEWU", per={"U": p["steel"]})
    t.box((1.6, FLOOR + 1.16, 11.5), (0.5, 0.4, 0.4), p["dark"], sides="SNEWU")
    t.box((4.4, FLOOR + 1.2, 11.4), (0.34, 0.48, 0.34), p["steel"], sides="SNEWU")
    for x in (-2.6, 0.2):
        t.box((x, FLOOR + 0.85, 13.5), (0.85, 1.7, 5.4), p["shelves"], sides="SNEWU", per={"U": p["steel"], "S": p["teal"], "N": p["teal"]})
    # the cook's end
    t.box((19.0, FLOOR + 0.46, 11.4), (7.6, 0.92, 0.8), p["counter"], sides="SNEWU", per={"U": p["top"]})
    t.box((19.0, 2.65, 9.65), (6.4, 0.56, 1.1), p["steel"], sides="SNEWUD")
    t.box((19.0, 3.6, 9.65), (0.7, 1.35, 0.7), p["steel"], sides="SEW")
    for k in range(6):
        x = 15.8 + k * 1.26
        t.box((x, FLOOR + 0.64, 12.25), (0.36, 0.08, 0.36), p["vinyl"], sides="SNEWU")
        t.box((x, FLOOR + 0.3, 12.25), (0.08, 0.6, 0.08), p["steel"], sides="SNEW")
    for z in (14.4, 16.8):
        t.box((22.4, FLOOR + 0.74, z), (1.4, 0.06, 0.86), p["wood"], sides="SNEWUD")
        t.box((22.4, FLOOR + 0.36, z), (0.14, 0.72, 0.14), p["dark"], sides="SNEW")
        for s in (-0.68, 0.68):
            t.box((22.4, FLOOR + 0.48, z + s), (1.36, 0.84, 0.44), p["vinyl"], sides="SNEWU")
    t.box((23.2, FLOOR + 1.6, 9.9), (0.4, 0.6, 0.1), p["cream"], sides="SW")     # the cook's apron on its peg


def model(t, p, st, far):
    yard(t, p, far)
    diesel(t, p, far)
    cars(t, p, far)
    store(t, p, far)
    if far:
        return
    front_of_store(t, p)
    t.inside()
    inside(t, p)


ot.build(__file__, "oxgate_truck_stop", {"": {"seed": 83}}, paint, model,
         "Oxgate's truck stop, painted: a 118 x 78 m lot with its bays, arrows and scale painted on, the diesel canopy with four "
         "pull-through lanes, the car canopy, the walkable store with coolers, aisles, grill, stools, booths and showers, the "
         "barrier round the field and the roadside sign.")
