"""Oxgate's second-corner bar, painted: cream brick on green glazed tile, the barman's flat over it.

Run with:  python3 art/build.py oxgate_second_corner_bar_painted
Today's shape and solid (art/oxgate_second_corner_bar.py). The flat's side door is seen and open: today's plaster box and
green tile ran across it. The barman's towel, glasses and last night's tally are on the counter; upstairs, his rug and socks.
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
from oxgate_second_corner_bar import CX, CZ, FL, PAR, R, RUN, SEG, T, X0, X1, Z0, Z1, plan

CREAM, TILE, MAROON, STONE, PLASTER, WOOD = "#d8ccad", "#2e5a47", "#6a2a2a", "#bfb8a6", "#dccfb4", "#5b3a26"
ARC, RI = R * math.pi / 2, R - T
SX0, SX1, SZ0 = X0 + T, X0 + T + 1.1, Z0 + T + 0.1
ZTOP, UP, CEIL = SZ0 + FL[1] * RUN, FL[1], FL[2] - 0.3


def angle(k):
    return math.radians(90 + 90 * k / SEG)


def at_r(rad, k):
    return (CX + rad * math.cos(angle(k)), CZ + rad * math.sin(angle(k)))


# ------------------------------------------------------------------ outside paint
def brick_wall(r):
    r.fill(CREAM)
    for j in range(int(r.mh / 0.16) + 1):                                     # brick courses under old cream paint
        r.shade(r.box(0, 0.16 * j, r.mw, 0.16 * j + 0.025), "#8a7a5c", 0.25)
        for i in range(int(r.mw / 0.48) + 2):
            x = 0.48 * i - (0.24 if j % 2 else 0.0)
            r.shade(r.box(x, 0.16 * j, x + 0.025, 0.16 * j + 0.16), "#8a7a5c", 0.18)
    r.mottle(3.5, 2.5, 0.1)
    for _ in range(int(r.mw * 0.7)):                                          # paint flaked to the brick
        x, y = float(r.rng.uniform(0.3, r.mw - 0.3)), float(r.rng.uniform(1.1, 3.4))
        r.fill("#a0604a", r.oval(x, y, float(r.rng.uniform(0.05, 0.2)), float(r.rng.uniform(0.04, 0.1)), 0.03), 0.6)


def finish(r, door=()):
    """The green tile, the band at the flat's floor, grime and runs. door: [(x0, x1)] left out of the tile."""
    tile = r.box(0, 0, r.mw, 0.9)
    for a, b in door:
        tile = tile * (1 - r.box(a, 0, b, 0.9))
    r.fill(TILE, tile)
    for i in range(int(r.mw / 0.2) + 1):
        r.shade(r.box(0.2 * i, 0, 0.2 * i + 0.022, 0.9) * tile, "#10261c", 0.55)
        r.light(r.box(0.2 * i + 0.03, 0.55, 0.2 * i + 0.07, 0.82) * tile, "#d8f0e0", 0.35)
    for y in (0.3, 0.6):
        r.shade(r.box(0, y, r.mw, y + 0.022) * tile, "#10261c", 0.55)
    cv.band(r, UP - 0.03, UP + 0.13, STONE)
    cv.band(r, PAR - 0.55, PAR - 0.42, STONE)
    r.shade((1 - op.ramp(r.Y, 0.0, 1.0)) * (0.35 + 0.65 * r.noise(1.0, 0.5)), "#54432e", 0.45)
    r.shade(op.ramp(r.Y, PAR - 0.9, PAR) * r.noise(0.9, 0.9), "#5a4a38", 0.35)
    for _ in range(int(r.mw * 0.8)):
        r.drip(float(r.rng.uniform(0.2, r.mw - 0.2)), float(r.rng.choice([PAR - 0.55, UP - 0.05])),
               float(r.rng.uniform(0.4, 1.5)), float(r.rng.uniform(0.08, 0.3)), "#6a5a44", 0.3)


def sash(r, cx, w, y0, y1, amber=False, mullions=1, blind=0.0):
    x0, x1 = cx - w / 2, cx + w / 2
    r.shade(r.box(x0 - 0.1, y0 - 0.32, x1 + 0.1, y0 - 0.1), "#3a2c22", 0.45)
    r.fill(MAROON, r.box(x0 - 0.1, y0 - 0.02, x1 + 0.1, y1 + 0.1))
    split = y0 + (y1 - y0) * 0.7
    op.pane(r, x0, y0, x1, y1, seed_x=cx, blind=blind, lights=True)
    if amber:
        r.fill("#b9843e", r.box(x0, split, x1, y1), 0.9)
        for i in range(1, int(w / 0.16) + 1):
            r.shade(r.line(x0 + 0.16 * i - 0.16, split, x0 + 0.16 * i, y1, 0.018), "#3a2410", 0.7)
            r.shade(r.line(x0 + 0.16 * i - 0.16, y1, x0 + 0.16 * i, split, 0.018), "#3a2410", 0.7)
        r.light(r.box(x0, split, x0 + w * 0.4, y1), "#ffe2a0", 0.25)
    r.fill(MAROON, r.box(x0, split - 0.035, x1, split + 0.035))
    for i in range(mullions):
        m = x0 + w * (i + 1) / (mullions + 1)
        r.fill(MAROON, r.box(m - 0.03, y0, m + 0.03, y1))
    r.fill(STONE, r.box(x0 - 0.16, y0 - 0.14, x1 + 0.16, y0 - 0.02))
    r.light(r.box(x0 - 0.16, y0 - 0.05, x1 + 0.16, y0 - 0.02), alpha=0.6)
    r.fill(STONE, r.box(x0 - 0.14, y1 + 0.08, x1 + 0.14, y1 + 0.22))
    r.drip(x0, y0 - 0.14, 0.5, 0.14, "#6a5a44", 0.4)
    r.drip(x1, y0 - 0.14, 0.6, 0.14, "#6a5a44", 0.4)


def paint(s, st):
    p = {}
    # front (south): x = world x - CX
    p["front"] = r = ot.block(s, "front", X1 - CX, PAR, 56)
    brick_wall(r)
    finish(r)
    for mid, w in ((0.2, 2.0), (3.0, 1.4), (5.4, 1.1)):
        sash(r, mid - CX, w, 0.9, 3.0, True, 1 if w > 1.2 else 0, blind=0.0)
    for mid, w, b in ((-1.0, 1.0, 0.4), (1.3, 1.0, 0.0), (4.6, 1.3, 0.65)):
        sash(r, mid - CX, w, 4.5, 6.1, blind=b)
    r.fill("#eadfc2", r.box(1.9, 3.12, 7.5, 3.68))                            # the blank sign board
    r.raised(1.9, 3.12, 7.5, 3.68, 0.06)
    r.fill(MAROON, r.box(2.05, 3.2, 7.35, 3.23) + r.box(2.05, 3.57, 7.35, 3.6))
    r.mottle(1.2, 0.5, 0.04)
    # side street (west): x = world z - Z0
    p["side"] = r = ot.block(s, "side", CZ - Z0, PAR, 48)
    brick_wall(r)
    finish(r, [(0.0 - Z0, 1.2 - Z0)])
    r.fill(STONE, r.box(5.86, 2.3, 7.34, 2.58))
    r.shade(r.box(5.86, 2.3, 7.34, 2.36), "#3a2c22", 0.5)
    r.fill(MAROON, r.box(5.9, 0, 6.0, 2.3) + r.box(7.2, 0, 7.3, 2.3))           # the flat door's frame
    r.fill("#c4a050", r.box(7.45, 1.25, 7.62, 1.55))                           # bell and letter slot
    r.fill("#3a2a1c", r.oval(7.535, 1.45, 0.035, 0.035) + r.box(7.48, 1.3, 7.59, 1.33))
    sash(r, -4.6 - Z0, 1.0, 1.5, 2.6, mullions=0)
    sash(r, 1.2 - Z0, 1.0, 4.5, 6.1, blind=0.3)
    sash(r, -1.4 - Z0, 1.0, 4.5, 6.1)
    sash(r, -4.8 - Z0, 0.8, 4.8, 6.0, mullions=0, blind=0.5)
    # east, blank but for a painted-out beer advert: x = Z1 - world z
    p["east"] = r = ot.block(s, "east", Z1 - Z0, PAR, 32)
    brick_wall(r)
    finish(r)
    r.fill("#9a8f76", r.box(2.2, 0.9, 7.4, 3.1), 0.75)
    r.fill(CREAM, r.box(2.6, 1.3, 7.0, 2.7), 0.65)
    r.fill("#8a3a30", r.oval(3.6, 2.0, 0.55, 0.55), 0.35)                       # a tankard, nearly gone
    r.fill("#b07a30", r.box(4.6, 1.55, 5.2, 2.35) + r.oval(5.28, 1.95, 0.2, 0.26), 0.35)
    r.fill("#e8dfc8", r.oval(4.9, 2.38, 0.42, 0.16), 0.45)
    r.mottle(0.7, 0.4, 0.07)
    sash(r, Z1 + 3.6, 1.0, 4.5, 6.1, blind=0.2)
    # back (north): x = X1 - world x
    p["back"] = r = ot.block(s, "back", X1 - X0, PAR, 32)
    brick_wall(r)
    finish(r, [(X1 - 5.0, X1 - 3.8)])
    r.fill(MAROON, r.box(X1 - 5.1, 0, X1 - 5.0, 2.3) + r.box(X1 - 3.8, 0, X1 - 3.7, 2.3))
    sash(r, X1 - 0.8, 1.0, 1.2, 2.4, mullions=0)
    for mid, w, y0, y1 in ((-3.9, 1.0, 4.5, 6.1), (-0.2, 0.7, 4.9, 6.0), (3.4, 1.0, 4.5, 6.1)):
        sash(r, X1 - mid, w, y0, y1, mullions=0 if w < 0.8 else 1)
    r.fill("#59544c", r.box(9.6, 0.9, 9.72, 7.2))                              # a drain pipe
    r.light(r.box(9.6, 0.9, 9.64, 7.2), alpha=0.4)
    r.drip(9.7, 1.4, 1.2, 0.5, "#4a5a3a", 0.5)
    # the curve: x = arc length from its west end
    p["curve"] = r = ot.block(s, "curve", ARC, PAR + 1.0, 64)
    brick_wall(r)
    finish(r, [(R * math.radians(30), R * math.radians(60))])
    for a, b in ((0.04, 0.94), (0.98, 1.86), (3.8, 4.68), (4.72, 5.61)):
        sash(r, (a + b) / 2, b - a - 0.1, 0.9, 3.1, True, 0)
    for k, bl in ((0, 0.3), (2, 0.0), (4, 0.55), (5, 0.0)):
        sash(r, R * math.radians(82.5 - 15 * k), 0.62, 4.5, 6.1, mullions=0, blind=bl)
    a, b = R * math.radians(30), R * math.radians(60)
    r.fill(MAROON, r.box(a - 0.06, 0, b + 0.06, 2.82))
    op.pane(r, a + 0.04, 2.3, b - 0.04, 2.74, seed_x=2.0, lights=True)
    r.fill("#b9843e", r.box(a + 0.04, 2.3, b - 0.04, 2.74), 0.85)
    for i in range(12):
        r.shade(r.line(a + 0.16 * i, 2.3, a + 0.16 * i + 0.16, 2.74, 0.018) * r.box(a, 2.3, b, 2.74), "#3a2410", 0.7)

    p["cope"] = r = ot.strip(s, "coping", 4.0, 0.3, 40)
    r.fill(STONE)
    r.mottle(0.5, 0.2, 0.12)
    for i in range(4):
        r.shade(r.box(i + 0.5, 0, i + 0.53, 0.3), "#6a6456", 0.5)
    p["roof"] = r = ot.block(s, "roof", 13.0, 12.0, 20)
    op.tar(r)
    r.shade(r.oval(9.5, 3.0, 2.0, 1.4, 1.0), "#201c18", 0.35)
    for x, y in ((3.0, 8.0), (6.0, 3.5)):
        r.fill("#6a6e72", r.box(x, y, x + 1.6, y + 1.1), 0.8)
    p["canopy"] = r = ot.strip(s, "canopy top", 2.0, 1.1, 40)
    r.fill("#4f5357")
    r.mottle(0.5, 0.3, 0.14)
    for i in range(6):
        r.shade(r.box(0.33 * i, 0, 0.33 * i + 0.03, 1.1), "#22262a", 0.6)
    p["soffit"] = r = ot.block(s, "canopy under", 0.95, 1.1, 48)
    r.fill("#c9bda0")
    r.mottle(0.3, 0.3, 0.08)
    r.shade(r.box(0, 0, 0.03, 1.1), "#4a4032", 0.6)
    r.light(r.oval(0.48, 0.6, 0.35, 0.35, 0.25), "#fff0b8", 0.7)
    r.fill("#fff6cc", r.oval(0.48, 0.6, 0.11, 0.11))
    p["fascia"] = r = ot.strip(s, "fascia", 2.0, 0.3, 64)
    r.fill(MAROON)
    r.fill("#c4a050", r.box(0, 0.04, 2, 0.065) + r.box(0, 0.235, 2, 0.26))
    r.mottle(0.4, 0.2, 0.08)
    p["blade"] = r = ot.block(s, "blade", 0.9, 2.6, 56)
    r.fill(MAROON)
    r.fill("#efe8d6", r.box(0.09, 0.1, 0.81, 2.5))
    r.raised(0.09, 0.1, 0.81, 2.5, 0.05, sunk=True)
    for y in (0.3, 2.3):
        r.fill("#c4a050", r.oval(0.45, y, 0.09, 0.09))
    r.drip(0.3, 0.2, 0.1, 0.1, "#6a5a44", 0.5)
    r.mottle(0.4, 0.8, 0.06)
    p["maroon"] = ot.flat(s, "maroon", MAROON, 0.1)
    p["iron"] = ot.flat(s, "iron", "#2a2d30", 0.15)
    p["chrome"] = ot.flat(s, "chrome", "#aeb6bc", 0.12)
    p["door"] = r = ot.block(s, "door", 0.9, 2.3, 56)
    r.fill("#3b2a1e")
    r.mottle(0.1, 0.8, 0.12)
    for y0, y1 in ((0.18, 0.9), (1.05, 2.12)):
        r.raised(0.14, y0, 0.76, y1, 0.05, sunk=True)
    op.pane(r, 0.24, 1.35, 0.66, 2.0, lights=True)
    r.fill("#c4a050", r.box(0.66, 1.0, 0.8, 1.06) + r.box(0.14, 0.04, 0.76, 0.16))
    p["keg"] = r = ot.strip(s, "keg", 1.4, 0.6, 48)
    r.fill("#b4bcc2")
    for y in (0.02, 0.18, 0.4, 0.55):
        r.shade(r.box(0, y, 1.4, y + 0.04), "#3a4248", 0.6)
    r.mottle(0.15, 0.4, 0.12)
    p["hatch"] = r = ot.block(s, "hatch", 1.6, 1.2, 40)
    r.fill("#34383c")
    for i in range(8):
        for j in range(6):
            r.light(r.line(0.2 * i + 0.04, 0.2 * j + 0.05, 0.2 * i + 0.14, 0.2 * j + 0.15, 0.025), "#c8d0d8", 0.35)
    r.shade(r.box(0.77, 0, 0.83, 1.2), "#0c0e10", 0.8)
    r.drip(0.4, 1.1, 0.9, 0.2, "#8a5530", 0.45)
    p["bin"] = r = ot.block(s, "bins", 1.6, 1.2, 40)
    r.fill("#4a5a4a")
    for x in (0.0, 0.79, 1.57):
        r.shade(r.box(x, 0, x + 0.04, 1.2), "#141c14", 0.6)
    r.fill("#35422f", r.box(0, 1.02, 1.6, 1.2))
    r.mottle(0.4, 0.3, 0.15)
    r.drip(0.5, 1.0, 0.8, 0.3, "#2a241c", 0.6)
    p["chimney"] = r = ot.block(s, "chimney", 0.9, 1.4, 40)
    r.fill("#c9bc9c")
    for j in range(9):
        r.shade(r.box(0, 0.16 * j, 0.9, 0.16 * j + 0.025), "#7a6a50", 0.4)
    r.shade(op.ramp(r.Y, 0.7, 1.4), "#241c14", 0.6)
    p["yard"] = r = ot.block(s, "yard", 10.0, 3.2, 24)
    r.fill("#939089")
    r.mottle(1.5, 1.0, 0.14)
    for x in (2.5, 5.0, 7.5):
        r.shade(r.box(x, 0, x + 0.05, 3.2), "#4a463e", 0.5)
    r.shade(r.oval(5.8, 2.4, 1.0, 0.6, 0.4), "#3a3026", 0.45)
    for _ in range(14):
        r.fill("#c4a050", r.oval(float(r.rng.uniform(3, 8)), float(r.rng.uniform(1.4, 3.0)), 0.03, 0.03))

    # ------------------------------------------------------------- inside
    def room(name, long, windows, px=34):
        """An inner face, both floors: wainscot and paper downstairs, plaster upstairs, windows looking out."""
        r = ot.block(s, name, long, CEIL, px)
        r.fill("#b98f5e")
        for i in range(int(long / 0.3) + 1):
            r.shade(r.box(0.3 * i, 1.1, 0.3 * i + 0.1, UP - 0.24), "#7a3a24", 0.22)
        r.fill(WOOD, r.box(0, 0, long, 1.1))
        for i in range(int(long / 0.5) + 1):
            r.shade(r.box(0.5 * i, 0.1, 0.5 * i + 0.04, 1.0), "#1c0e06", 0.5)
        r.fill("#7a5236", r.box(0, 1.06, long, 1.14))
        r.fill("#d9ceb4", r.box(0, UP, long, CEIL))
        r.fill("#7a6a54", r.box(0, UP, long, UP + 0.14))
        r.mottle(2.0, 1.4, 0.08)
        r.shade(r.box(0, UP - 0.9, long, UP - 0.24) * op.ramp(r.Y, UP - 0.9, UP - 0.24), "#3a2416", 0.4)
        for x, w, y0, y1 in windows:
            ot.glazing(r, x - w / 2, y0, x + w / 2, y1, 2, MAROON, lit=False, day=True)
        return r
    a1 = X1 - T
    p["front in"] = r = room("front in", a1 - CX, [(a1 - 0.2, 2.0, 0.9, 3.0), (a1 - 3.0, 1.4, 0.9, 3.0), (a1 - 5.4, 1.0, 0.9, 3.0)]
                             + [(a1 - m, w, 4.5, 6.1) for m, w in ((-1.0, 1.0), (1.3, 1.0), (4.6, 1.3))])
    p["side in"] = r = room("side in", CZ - Z0 - T, [(CZ + 4.6, 1.0, 1.5, 2.6), (CZ - 1.2, 1.0, 4.5, 6.1), (CZ + 1.4, 1.0, 4.5, 6.1), (CZ + 4.8, 0.8, 4.8, 6.0)])
    z0 = Z0 + T
    p["east in"] = r = room("east in", Z1 - Z0 - 2 * T, [(-3.6 - z0, 1.0, 4.5, 6.1)])
    for x, c in ((1.0 - z0 + 3.0, "#36648b"), (-z0 - 4.4, "#8a5a30")):        # a pennant and a framed team photo
        r.fill("#3b2a1e", r.box(x, 2.75, x + 0.7, 3.25))
        r.fill(c, r.box(x + 0.07, 2.82, x + 0.63, 3.18))
    a0 = X0 + T
    p["back in"] = r = room("back in", X1 - T - a0, [(0.8 - a0, 1.0, 1.2, 2.4)] + [(m - a0, w, y0, y1) for m, w, y0, y1 in ((-3.9, 1.0, 4.5, 6.1), (-0.2, 0.7, 4.9, 6.0), (3.4, 1.0, 4.5, 6.1))])
    r.fill("#1c3a24", r.box(3.0 - a0, 1.4, 3.9 - a0, 2.6))                    # a dart board
    r.fill("#d8c9a0", r.oval(3.45 - a0, 2.0, 0.3, 0.3))
    r.fill("#9e3832", r.oval(3.45 - a0, 2.0, 0.21, 0.21))
    r.fill("#1c1c1c", r.oval(3.45 - a0, 2.0, 0.12, 0.12))
    r.fill("#c42f2a", r.oval(3.45 - a0, 2.0, 0.04, 0.04))
    inner_arc = RI * math.pi / 2
    p["curve in"] = r = room("curve in", inner_arc, [], 40)
    for a, b in ((0.05, 0.82), (0.9, 1.66), (3.52, 4.28), (4.36, 5.13)):
        ot.glazing(r, a, 0.9, b, 3.1, 1, MAROON, lit=False, day=True)
    for k in (0, 2, 4, 5):
        x = RI * math.radians(15 * k + 7.5)
        ot.glazing(r, x - 0.3, 4.5, x + 0.3, 6.1, 1, MAROON, lit=False, day=True)
    r.fill(MAROON, r.box(RI * math.radians(30), 0, RI * math.radians(60), 2.82))
    ot.glazing(r, RI * math.radians(30) + 0.06, 2.3, RI * math.radians(60) - 0.06, 2.74, 3, MAROON, lit=False, day=True)

    p["plaster"] = r = ot.strip(s, "plaster", 6.0, 3.6, 24)
    r.fill(PLASTER)
    r.mottle(1.4, 1.0, 0.1)
    r.fill("#7a6a54", r.box(0, 0, 6, 0.14))
    r.shade(r.oval(2.0, 1.2, 0.6, 0.5, 0.4), "#6a5a44", 0.3)
    p["floor"] = r = ot.block(s, "floor", X1 - X0, Z1 - Z0, 28)
    r.fill("#5a4330")
    for i in range(52):
        r.shade(r.box(0.25 * i, 0, 0.25 * i + 0.025, 12), "#20140a", 0.55)
        for j in range(4):
            y = float(r.rng.uniform(0, 12))
            r.shade(r.box(0.25 * i, y, 0.25 * i + 0.25, y + 0.03), "#20140a", 0.55)
    r.mottle(2.5, 2.5, 0.14)
    r.light(r.box(9.6, 2.0, 10.4, 10.0, 0.5) * r.noise(0.5, 1.0), "#d8a868", 0.3)     # worn along the bar
    r.light(r.oval(2.2, 2.2, 1.2, 1.2, 0.8), "#d8a868", 0.25)
    for _ in range(90):
        r.fill("#d8b46a", r.oval(float(r.rng.uniform(1, 12)), float(r.rng.uniform(1, 11)), 0.03, 0.015), 0.7)
    p["upfloor"] = r = ot.block(s, "upstairs floor", X1 - X0, Z1 - Z0, 20)
    r.fill("#7a5a3c")
    for i in range(65):
        r.shade(r.box(0, 0.19 * i, 13, 0.19 * i + 0.025), "#2a1c10", 0.45)
    r.mottle(2.0, 2.0, 0.1)
    r.fill("#7d2d28", r.box(6.2, 7.6, 9.6, 9.8))                                # the barman's rug and socks
    r.fill("#d8b46a", r.box(6.4, 7.8, 9.4, 9.6))
    r.fill("#2e5a47", r.box(6.55, 7.95, 9.25, 9.45))
    for x, y in ((8.0, 3.0), (8.5, 3.25)):
        r.fill("#c8c2b2", r.poly([(x, y), (x + 0.14, y), (x + 0.16, y + 0.35), (x + 0.34, y + 0.42), (x + 0.3, y + 0.54), (x + 0.02, y + 0.44)]))
    p["ceil"] = r = ot.block(s, "ceiling", X1 - X0, Z1 - Z0, 8)
    r.fill("#8a7a62")
    for i in range(14):
        r.shade(r.box(i, 0, i + 0.14, 12), "#2a1c10", 0.6)
    r.mottle(3.0, 3.0, 0.08)
    p["wood"] = r = ot.strip(s, "wood", 3.0, 1.1, 48)
    r.fill(WOOD)
    r.mottle(1.0, 0.1, 0.16)
    for i in range(6):
        r.raised(0.5 * i + 0.07, 0.12, 0.5 * i + 0.43, 0.92, 0.04, sunk=True)
    p["counter"] = r = ot.block(s, "counter top", 0.9, 7.4, 48)
    r.fill("#6e452a")
    r.mottle(0.1, 1.2, 0.16)
    r.light(r.box(0.1, 0, 0.18, 7.4), alpha=0.5)
    for y in (0.8, 2.1, 2.3, 4.4, 6.1):
        r.shade(r.oval(0.47, y - 0.03, 0.1, 0.1), "#1c0e06", 0.5)
        r.fill("#e8e2d0", r.oval(0.42, y, 0.085, 0.085))
        r.fill("#c8892c", r.oval(0.42, y, 0.055, 0.055))
    r.fill("#d8d4c8", r.poly([(0.3, 3.0), (0.72, 3.1), (0.66, 3.55), (0.26, 3.45)]))     # his towel
    r.fill("#36648b", r.line(0.29, 3.12, 0.69, 3.22, 0.05))
    r.fill("#f4efdd", r.box(0.45, 5.0, 0.72, 5.36))                                        # last night's tally
    for k in range(5):
        r.fill("#4a4238", r.box(0.49, 5.05 + 0.06 * k, 0.66, 5.07 + 0.06 * k))
    p["backbar"] = r = ot.block(s, "back bar", 6.0, 2.4, 56)
    r.fill("#3e2618")
    r.fill("#8fa6ac", r.box(0.4, 1.1, 5.6, 2.25))
    r.light(r.poly([(1.0, 1.1), (2.0, 1.1), (2.9, 2.25), (1.9, 2.25)]), "#eef6f8", 0.5)
    for y in (1.15, 1.72):
        r.fill("#6e452a", r.box(0.25, y - 0.08, 5.75, y))
        for i in range(30):
            x = 0.45 + 0.17 * i + float(r.rng.uniform(-0.02, 0.02))
            c = ("#5a3418", "#2e5a32", "#c49a5c", "#7a2a24", "#cfd8da")[int(r.rng.integers(5))]
            h = float(r.rng.uniform(0.26, 0.42))
            r.fill(c, r.box(x, y, x + 0.11, y + h * 0.66) + r.box(x + 0.035, y + h * 0.6, x + 0.075, y + h))
            r.fill("#ece4cc", r.box(x + 0.015, y + 0.07, x + 0.095, y + 0.17))
    for i in range(12):
        r.raised(0.5 * i + 0.06, 0.1, 0.5 * i + 0.44, 0.9, 0.04, sunk=True)
    r.fill("#f6e3a0", r.box(0.25, 2.3, 5.75, 2.36))
    p["vinyl"] = r = ot.strip(s, "vinyl", 1.4, 0.8, 40)
    r.fill("#7d2d28")
    for i in range(7):
        r.shade(r.box(0.2 * i, 0, 0.2 * i + 0.03, 0.8), "#2a0c0a", 0.5)
        r.light(r.box(0.2 * i + 0.06, 0, 0.2 * i + 0.11, 0.8), "#ffb8a0", 0.2)
    r.mottle(0.3, 0.3, 0.1)
    p["table"] = r = ot.block(s, "booth table", 1.4, 0.8, 40)
    r.fill("#6e452a")
    r.mottle(0.6, 0.15, 0.15)
    r.fill("#e8e2d0", r.oval(0.35, 0.45, 0.08, 0.08))
    r.fill("#c8892c", r.oval(0.35, 0.45, 0.05, 0.05))
    r.fill("#b8392c", r.box(0.95, 0.3, 1.12, 0.52))
    p["felt"] = r = ot.block(s, "felt", 1.3, 2.3, 48)
    r.fill(WOOD)
    r.fill("#2c6a45", r.box(0.1, 0.1, 1.2, 2.2))
    r.mottle(0.4, 0.4, 0.08)
    for x, y in ((0.1, 0.1), (1.2, 0.1), (0.1, 2.2), (1.2, 2.2), (0.1, 1.15), (1.2, 1.15)):
        r.fill("#100c08", r.oval(x, y, 0.08, 0.08))
    for x, y, c in ((0.6, 1.7, "#e8c34c"), (0.72, 1.82, "#9e3832"), (0.5, 1.85, "#36648b"), (0.66, 1.93, "#1c1c1c"), (0.6, 0.55, "#f4f0e4"), (0.95, 1.1, "#c0661e")):
        r.fill(c, r.oval(x, y, 0.042, 0.042))
    r.fill("#c9a85c", r.line(0.2, 0.25, 0.57, 0.5, 0.025))
    p["juke"] = r = ot.block(s, "jukebox", 0.8, 1.6, 56)
    r.fill(MAROON)
    r.fill("#f6d880", r.box(0.1, 0.95, 0.7, 1.45) + r.oval(0.4, 1.45, 0.3, 0.12))
    for k in range(5):
        r.fill("#4a2a18", r.box(0.16, 1.02 + 0.08 * k, 0.64, 1.05 + 0.08 * k))
    r.fill("#c4a050", r.box(0.1, 0.12, 0.7, 0.8))
    for k in range(6):
        r.shade(r.box(0.14 + 0.1 * k, 0.16, 0.18 + 0.1 * k, 0.76), "#3a2410", 0.7)
    return p


# ------------------------------------------------------------------ shapes
def arc_face(t, r, rad, y0, y1, k0, k1, inside=False, v0=0.0):
    """A curved wall over pieces k0..k1; the picture runs along it from the left as seen."""
    for k in range(k0, k1):
        a, b = at_r(rad, k), at_r(rad, k + 1)
        if inside:
            ua, ub = rad * math.radians(15 * k), rad * math.radians(15 * (k + 1))
            left, right, ul, ur = a, b, ua, ub
        else:
            ua, ub = rad * math.radians(90 - 15 * k), rad * math.radians(75 - 15 * k)
            left, right, ul, ur = b, a, ub, ua
        sh.shape(t, r, [(left[0], y0, left[1]), (right[0], y0, right[1]), (right[0], y1, right[1]), (left[0], y1, left[1])],
                 [(ul, y0 - v0), (ur, y0 - v0), (ur, y1 - v0), (ul, y1 - v0)])


def ring(t, r, r_in, r_out, y, k0, k1, down=False):
    """A flat curved band (a coping, a canopy), looking up, or down."""
    for k in range(k0, k1):
        a, b, c, d = at_r(r_out, k + 1), at_r(r_out, k), at_r(r_in, k), at_r(r_in, k + 1)
        pts = [(a[0], y, a[1]), (b[0], y, b[1]), (c[0], y, c[1]), (d[0], y, d[1])]
        at = [(0, 0), (r.mw * (0.45 if r.wrap else 1), 0), (r.mw * (0.45 if r.wrap else 1), r.mh), (0, r.mh)]
        if down:
            pts, at = pts[::-1], at[::-1]
        sh.shape(t, r, pts, at)


def vquad(t, r, a, b, y0, y1, whole=True):
    """An upright face from a to b (x, z), left to right as seen."""
    w = r.mw if whole else math.hypot(b[0] - a[0], b[1] - a[1])
    h = r.mh if whole else y1 - y0
    sh.shape(t, r, [(a[0], y0, a[1]), (b[0], y0, b[1]), (b[0], y1, b[1]), (a[0], y1, a[1])], [(0, 0), (w, 0), (w, h), (0, h)])


def model(t, p, st, far):
    t.stretch = True                                                             # long tops as one face each
    top = PAR if far else PAR + 0.12
    front_door = () if far else ((0.6, 1.2, 0.0, 2.3),)
    back_door = () if far else ((4.4, 1.2, 0.0, 2.3),)
    t.wall("south", Z1, CX, X1, 0, PAR, p["front"])
    t.wall("west", X0, Z0, CZ, 0, PAR, p["side"], front_door)
    t.wall("east", X1, Z0, Z1, 0, PAR, p["east"])
    t.wall("north", Z0, X0, X1, 0, PAR, p["back"], back_door)
    arc_face(t, p["curve"], R, 0, PAR, 0, 2)
    arc_face(t, p["curve"], R, 0, PAR, 4, 6)
    arc_face(t, p["curve"], R, 0 if far else 2.25, PAR, 2, 4)
    # canopy
    ring(t, p["canopy"], R - 0.02, R + 1.13, 2.96, 0, SEG)
    for k in range(SEG):
        a, b = at_r(R + 1.13, k + 1), at_r(R + 1.13, k)
        vquad(t, p["fascia"], a, b, 2.7, 3.0, whole=False)
    # blade sign
    bx = CX + 0.7
    t.box((bx, 5.0, Z1 + 0.85), (0.2, 2.6, 0.9), p["maroon"], sides="SNEWUD", per={"E": p["blade"], "W": p["blade"]})
    if far:
        cv.fan(t, p["roof"], [(X0, Z0), (X1, Z0), (X1, Z1)] + [at_r(R, k) for k in range(SEG + 1)], PAR)
        arc_face(t, p["curve"], R, PAR, PAR + 0.9, 2, 6)
        t.box((4.2, PAR + 0.7, -4.4), (0.9, 1.4, 0.7), p["chimney"], sides="SNEW")
        return
    for y in (4.0, 6.0):
        t.box((bx, y, Z1 + 0.35), (0.06, 0.06, 0.7), p["iron"], sides="EWU")
    ring(t, p["soffit"], R - 0.02, R + 1.13, 2.86, 0, SEG, down=True)
    # parapet: coping, its inner face, the roof, the stepped part over the curve
    cope = p["cope"]
    for c, size in (((CX + X1) / 2, Z1 - T / 2), (X1 - CX, T + 0.2)), (((X0 + X1) / 2, Z0 + T / 2), (X1 - X0 + 0.2, T + 0.2)):
        t.box((c[0], PAR + 0.06, c[1]), (size[0], 0.12, size[1]), cope, sides="SNU")
    for x, z, d in ((X1 - T / 2, (Z0 + Z1) / 2, Z1 - Z0 + 0.2), (X0 + T / 2, (Z0 + CZ) / 2, CZ - Z0)):
        t.box((x, PAR + 0.06, z), (T + 0.2, 0.12, d), cope, sides="EWU")
    arc_face(t, cope, R + 0.06, PAR, PAR + 0.12, 0, 2)
    ring(t, cope, R - T - 0.06, R + 0.06, PAR + 0.12, 0, 2)
    arc_face(t, p["curve"], R, PAR, PAR + 0.9, 2, 6)
    arc_face(t, p["plaster"], R - T, FL[2], PAR + 0.9, 2, 6, inside=True, v0=FL[2])
    arc_face(t, p["plaster"], R - T, FL[2], PAR, 0, 2, inside=True, v0=FL[2])
    arc_face(t, cope, R + 0.06, PAR + 0.9, PAR + 1.01, 2, 6)
    ring(t, cope, R - T - 0.06, R + 0.06, PAR + 1.01, 2, 6)
    for k, way in ((2, 1), (6, -1)):                                            # the step's two ends
        a, b = at_r(R, k), at_r(R - T, k)
        vquad(t, p["plaster"], *((a, b) if way > 0 else (b, a)), PAR, PAR + 1.01)
    t.face("north", CX, X1 - T, FL[2], PAR, Z1 - T, p["plaster"], whole=True, ground=False)
    t.face("south", X0 + T, X1 - T, FL[2], PAR, Z0 + T, p["plaster"], whole=True, ground=False)
    t.face("west", Z0 + T, Z1 - T, FL[2], PAR, X1 - T, p["plaster"], whole=True, ground=False)
    t.face("east", Z0 + T, CZ, FL[2], PAR, X0 + T, p["plaster"], whole=True, ground=False)
    cv.fan(t, p["roof"], plan(T), FL[2])
    t.box((4.2, PAR + 0.6, -4.4), (0.9, 1.4, 0.7), p["chimney"])
    t.box((4.2, PAR + 1.35, -4.4), (1.0, 0.1, 0.8), cope, sides="SNEWU")
    t.box((-1.5, FL[2] + 0.4, -3.0), (1.6, 0.8, 1.0), p["iron"], sides="SNEWU", per={"U": p["hatch"]})
    # the step, the doors, the yard
    for k in (2, 3):
        a, b, c, d = at_r(R + 0.05, k + 1), at_r(R + 0.05, k), at_r(R - 0.5, k), at_r(R - 0.5, k + 1)
        sh.shape(t, cope, [(q[0], 0.065, q[1]) for q in (a, b, c, d)], [(0, 0), (1, 0), (1, 0.3), (0, 0.3)])
    a = math.radians(135)
    dx, dz = CX + (R - 0.6) * math.cos(a) + 0.3, CZ + (R - 0.6) * math.sin(a) + 0.3
    h = 0.4 / math.sqrt(2)
    one, two = (dx - h, dz - h), (dx + h, dz + h)
    vquad(t, p["door"], one, two, 0.05, 2.25)
    vquad(t, p["door"], two, one, 0.05, 2.25)
    t.box((X0 + 0.45, 1.15, 1.22), (0.8, 2.3, 0.05), p["door"], sides="SN")
    t.box((X0 - 0.08, 2.4, 0.6), (0.16, 0.2, 1.5), cope, sides="SNWUD")
    cv.reveals(t, "west", X0, T, ((0.6, 1.2, 0.0, 2.3),), p["plaster"])
    cv.reveals(t, "north", Z0, T, ((4.4, 1.2, 0.0, 2.3),), p["plaster"])
    for k, way in ((2, 1), (4, -1)):
        a, b = at_r(R, k), at_r(RI, k)
        vquad(t, p["maroon"], *((b, a) if way > 0 else (a, b)), 0.0, 2.25)
    ring(t, p["maroon"], RI, R, 2.25, 2, 4, down=True)
    t.box((4.4, 2.42, Z0 - 0.2), (1.5, 0.12, 0.4), p["maroon"], sides="NEWUD")
    t.box((2.2, 0.3, Z0 - 0.7), (1.6, 0.6, 1.2), p["iron"], sides="SNEWU", per={"U": p["hatch"]})
    for kx in (-0.6, -0.1):
        sh.round_wall(t, p["keg"], kx, Z0 - 0.5, 0.22, 0.0, 0.6, 6)
        sh.cap(t, p["chrome"], kx, Z0 - 0.5, 0.22, 0.6, 6)
    t.box((-2.8, 0.6, Z0 - 0.7), (1.6, 1.2, 0.9), p["bin"], sides="SNEWU")
    t.flat_up(-4.5, 5.5, Z0 - 3.2, Z0, 0.04, p["yard"])

    # ------------------------------------------------------------- inside
    t.inside()
    cv.fan(t, p["floor"], plan(0.02), 0.05)
    t.wall("north", Z1 - T, CX, X1 - T, 0, CEIL, p["front in"])
    t.wall("east", X0 + T, Z0 + T, CZ, 0, CEIL, p["side in"], ((0.6, 1.2, 0.0, 2.3),))
    t.wall("west", X1 - T, Z0 + T, Z1 - T, 0, CEIL, p["east in"])
    t.wall("south", Z0 + T, X0 + T, X1 - T, 0, CEIL, p["back in"], ((4.4, 1.2, 0.0, 2.3),))
    arc_face(t, p["curve in"], RI, 0, CEIL, 0, 2, inside=True)
    arc_face(t, p["curve in"], RI, 0, CEIL, 4, 6, inside=True)
    arc_face(t, p["curve in"], RI, 2.25, CEIL, 2, 4, inside=True)
    # the flat's floor (the stair well left open), its ceiling below and the flat's own
    part_a = [(SX1, Z0 + T), (X1 - T, Z0 + T), (X1 - T, ZTOP), (SX1, ZTOP)]
    part_b = [(X0 + T, ZTOP), (SX1, ZTOP), (X1 - T, ZTOP), (X1 - T, Z1 - T)] + plan(T)[3:]
    for part in (part_a, part_b):
        cv.fan(t, p["upfloor"], part, UP)
        cv.fan(t, p["ceil"], part, UP - 0.24, down=True)
    cv.fan(t, p["ceil"], plan(T), CEIL, down=True)
    t.face("east", Z0 + T, ZTOP, UP - 0.24, UP, SX1, p["wood"], whole=True)      # the well's edge, seen from the stair
    t.face("west", Z0 + T, ZTOP, UP - 0.24, UP, SX1, p["wood"], whole=True)
    # the stair
    n = round(UP / 0.18)
    run = UP * RUN
    for i in range(n):
        za, zb = SZ0 + run * i / n, SZ0 + run * (i + 1) / n
        y = UP * (i + 1) / n
        t.flat_up(SX0, SX1, za, zb, y, p["wood"], whole=True)
        t.face("north", SX0, SX1, y - 0.18, y, za, p["wood"], whole=True)
        t.face("east", za, zb, y - 0.18, y, SX1, p["wood"], whole=True)
    sh.shape(t, p["wood"], [(SX0, 0.0, SZ0 + 0.3), (SX1, 0.0, SZ0 + 0.3), (SX1, UP - 0.2, SZ0 + run), (SX0, UP - 0.2, SZ0 + run)],
             [(0, 0), (1.1, 0), (1.1, 1.1), (0, 1.1)])
    # the flat's hall walls downstairs
    hx = SX1 + 1.1
    for way, x in (("west", hx - 0.06), ("east", hx + 0.06)):
        t.face(way, Z0 + T, 1.45, 0, UP - 0.24, x, p["plaster"], Y0=0, A0=Z0 + T, A1=1.45)
    for way, z in (("south", 1.51), ("north", 1.39)):
        t.face(way, X0 + T, hx + 0.06, 0, UP - 0.24, z, p["plaster"], whole=True)
    t.face("east", 1.39, 1.51, 0, UP - 0.24, hx + 0.06, p["plaster"], whole=True)
    # upstairs: the rail round the well, the partition, the lamp
    rz = (SZ0 + ZTOP - 0.7) / 2
    for y in (UP + 1.0, UP + 0.5):
        t.box((SX1 + 0.05, y, rz), (0.06, 0.07, ZTOP - 0.7 - SZ0), p["wood"], sides="EWU")
    for zz in (SZ0 + 0.3, (SZ0 + ZTOP) / 2, ZTOP - 0.7):
        t.box((SX1 + 0.05, UP + 0.5, zz), (0.06, 1.0, 0.06), p["wood"], sides="SNEW")
    door = ((3.4, 0.9, UP, UP + 2.1),)
    for way, z in (("south", 0.25), ("north", 0.15)):
        t.wall(way, z, SX1 + 0.1, X1 - T, UP, CEIL, p["plaster"], door, Y0=UP)
    cv.reveals(t, "south", 0.25, 0.1, door, p["wood"], y_from=UP)
    t.face("west", 0.15, 0.25, UP, CEIL, SX1 + 0.1, p["plaster"], whole=True)
    t.box((2.0, CEIL - 0.04, 2.6), (0.4, 0.07, 0.4), p["chrome"], sides="SNEWD")
    # the bar
    t.box((4.6, 0.55, -0.4), (0.7, 1.1, 7.2), p["wood"], sides="SNEW")
    t.box((4.55, 1.12, -0.4), (0.9, 0.06, 7.4), p["wood"], sides="SNEWUD", per={"U": p["counter"]})
    t.box((4.2, 0.18, -0.4), (0.05, 0.05, 7.0), p["chrome"], sides="WU")
    t.box((X1 - T - 0.25, 1.4, -0.4), (0.45, 2.4, 6.0), p["wood"], sides="SNWU", per={"W": p["backbar"]})
    for z in (-3.0, -1.8, -0.6, 0.6, 1.8):
        t.box((3.75, 0.38, z), (0.08, 0.7, 0.08), p["chrome"], sides="SNEW")
        t.box((3.75, 0.76, z), (0.38, 0.08, 0.38), p["vinyl"], sides="SNEWU")
    for z in (-2.6, 0.1):
        t.box((-2.6, 0.72, z), (1.4, 0.06, 0.8), p["wood"], sides="SNEWU", per={"U": p["table"]})
        t.box((-2.6, 0.35, z), (0.12, 0.68, 0.12), p["iron"], sides="SNEW")
        for q in (-1, 1):
            t.box((-2.6, 0.42, z + q * 0.8), (1.4, 0.12, 0.5), p["vinyl"], sides="SNEWU")
            t.box((-2.6, 0.78, z + q * 1.0), (1.4, 0.8, 0.12), p["wood"], sides="SNEWU", per={"N" if q > 0 else "S": p["vinyl"]})
            t.box((-2.6, 0.18, z + q * 0.8), (1.3, 0.36, 0.4), p["wood"], sides="SNEW")
    t.box((0.6, 0.8, -3.6), (1.3, 0.2, 2.3), p["wood"], sides="SNEWUD", per={"U": p["felt"]})
    for lx in (-0.5, 0.5):
        for lz in (-0.95, 0.95):
            t.box((0.6 + lx, 0.35, -3.6 + lz), (0.12, 0.7, 0.12), p["wood"], sides="SNEW")
    t.box((0.6, 3.2, -3.6), (0.4, 0.1, 1.2), p["maroon"], sides="SNEWD")
    t.box((1.8, 0.8, Z0 + T + 0.3), (0.8, 1.6, 0.5), p["maroon"], sides="SEWU", per={"S": p["juke"]})


ot.build(__file__, "oxgate_second_corner_bar", {"": {"seed": 814}}, paint, model,
         "Oxgate's second-corner bar, painted: cream brick on green glazed tile round a curved corner door and canopy, blank "
         "blade sign, the barman's flat over it with its own side door and stair; counter, booths and pool table inside.")
