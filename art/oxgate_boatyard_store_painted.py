"""The boatyard store in the old river warehouse, painted: stone below, old brick above, the hoist still on the gable.

Run with:  python3 art/build.py oxgate_boatyard_store_painted
Today's shape and solid (art/oxgate_boatyard_store.py). A marine supply people work in: paddles and life vests on the
wall, paint cans on the shelves, a chalk river gauge, a mug on the counter and a runabout in the bay waiting on a trailer.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import oc_civic as cv
import oc_home_paint as hm
import oc_painter as op
import oc_shape as sh
import oc_trade as ot

WX, WZ = 36.4, 23.6
W, E, N, S = -18.2, 18.2, -11.8, 11.8
T, FY, GF, EAVES, RIDGE = 0.48, 0.08, 4.60, 13.00, 16.60
DOOR, BAY = (-8.2, 2.20, FY, FY + 2.50), (3.5, 5.60, FY, FY + 4.10)
STONE, BRICK, LIME, TIMBER, IRON, TIN = "#969084", "#7e3d32", "#b8b2a5", "#593e28", "#2a2d31", "#4a5258"
BOATWIN = ((-13.8, 3.40), (-3.4, 3.00), (13.4, 3.40))
UPWIN = (-14.2, -9.2, -4.2, 4.2, 9.2, 14.2)


def stonework(r):
    op.stone(r, STONE, h=0.42, w=0.95, vary=0.05, chance=0.4)
    r.mottle(3.0, 1.4, 0.12)
    r.shade((1 - op.ramp(r.Y, 0.0, 1.1)) * (0.5 + 0.6 * r.noise(0.7, 0.4)), "#3c3a2e", 0.5)


def brickwork(r):
    op.brick(r, BRICK, course=0.15, length=0.46, mortar="#a8917c", lively=0.45)
    r.mottle(4.0, 2.2, 0.14)
    r.fill("#c9a78a", op.ramp(r.noise(2.5, 1.2, 3), 0.62, 0.9), 0.18)          # old limewash coming off


def quoins(r):
    """Dressed corner stones up both ends of a face, long and short."""
    for i in range(int(r.mh / 0.55) + 1):
        w = 0.72 if i % 2 == 0 else 0.46
        for x0, x1 in ((0.0, w), (r.mw - w, r.mw)):
            r.fill(LIME, r.box(x0, i * 0.55 + 0.03, x1, i * 0.55 + 0.52))
            r.raised(x0, i * 0.55 + 0.03, x1, i * 0.55 + 0.52, 0.035)


def upwindow(r, c, y, i):
    """A small warehouse window under a stone lintel; y: its middle, on the piece."""
    r.fill(LIME, r.box(c - 0.79, y + 0.86, c + 0.79, y + 1.06))
    r.raised(c - 0.79, y + 0.86, c + 0.79, y + 1.06, 0.03)
    r.fill("#2c2018", r.box(c - 0.70, y - 0.90, c + 0.70, y + 0.86))
    op.pane(r, c - 0.60, y - 0.82, c + 0.60, y + 0.78, (0.0, 0.0, 0.45, 0.0, 0.2)[i % 5], seed_x=i * 1.3)
    r.fill("#6a5644", r.box(c - 0.03, y - 0.82, c + 0.03, y + 0.78))
    r.fill("#6a5644", r.box(c - 0.60, y - 0.05, c + 0.60, y + 0.02))
    r.fill(LIME, r.box(c - 0.82, y - 1.04, c + 0.82, y - 0.90))
    r.shade(r.box(c - 0.78, y - 1.24, c + 0.78, y - 1.04), "#2a1a14", 0.45)
    r.drip(c - 0.6, y - 1.04, 1.1, 0.14, "#3a241a", 0.45)
    r.drip(c + 0.55, y - 1.04, 0.7, 0.09, "#d8c8b0", 0.3)


def upper(r, hoist, seed):
    brickwork(r)
    for y in (GF + 3.75 - GF, ):
        r.fill("#5e2c24", r.box(0, y, r.mw, y + 0.16), 0.7)
    for i, x in enumerate(UPWIN):
        upwindow(r, x - W, 7.10 - GF, i + seed)
        upwindow(r, x - W, 10.65 - GF, i + seed + 3)
    for x in (2.4, 11.6, 24.8, 34.0):                                          # the iron stars on the tie rods
        for y in (3.9, 7.8):
            r.fill(IRON, r.line(x - 0.2, y - 0.2, x + 0.2, y + 0.2, 0.06))
            r.fill(IRON, r.line(x - 0.2, y + 0.2, x + 0.2, y - 0.2, 0.06))
            r.drip(x, y - 0.15, 1.3, 0.1, "#6a3a20", 0.45)
    if hoist:
        c = WX / 2
        for ly, open_ in ((7.10 - GF, False), (10.45 - GF, True)):
            r.fill(LIME, r.box(c - 1.38, ly - 1.45, c + 1.38, ly - 1.27))
            r.fill("#2c2018", r.box(c - 1.28, ly - 1.3, c + 1.28, ly + 1.36))
            for k in range(8):
                r.fill(TIMBER, r.box(c - 1.18 + 0.295 * k, ly - 1.27, c - 0.90 + 0.295 * k, ly + 1.28))
            for y in (ly - 0.8, ly + 0.8):
                r.fill(IRON, r.box(c - 1.18, y, c + 1.18, y + 0.09))
            r.fill("#1c140e", r.box(c - 0.015, ly - 1.27, c + 0.015, ly + 1.28))
            r.drip(c - 1.0, ly - 1.45, 0.9, 0.18, "#2e2018", 0.5)
    quoins(r)
    r.shade(r.box(0, r.mh - 0.5, r.mw, r.mh), "#1c1410", 0.45)
    for x in (6.8, 29.7):                                                      # downpipes
        r.shade(r.box(x + 0.14, 0, x + 0.3, r.mh), "#1c1410", 0.45)
        r.fill("#3f4a46", r.box(x, 0, x + 0.16, r.mh))
        r.drip(x + 0.08, 1.2, 1.2, 0.35, "#2e3a2a", 0.4)


def shopwindow(r, c, w, k):
    r.fill(LIME, r.box(c - w / 2 - 0.2, 3.10 - FY, c + w / 2 + 0.2, 3.44 - FY))
    r.raised(c - w / 2 - 0.2, 3.10 - FY, c + w / 2 + 0.2, 3.44 - FY, 0.04)
    ot.glazing(r, c - w / 2 + 0.08, 0.90 - FY, c + w / 2 - 0.08, 3.04 - FY, 4, TIMBER)
    r.fill(TIMBER, r.box(c - w / 2, 2.35, c + w / 2, 2.43))
    r.fill(LIME, r.box(c - w / 2 - 0.15, 0.66 - FY, c + w / 2 + 0.15, 0.84 - FY))
    r.drip(c - w / 3, 0.58, 0.6, 0.12, "#3c3a2e", 0.5)
    if k == 0:                                                                 # an outboard and a coil of line on show
        r.fill("#a63a30", r.oval(c - 0.8, 1.55, 0.28, 0.34))
        r.fill("#c8ccd0", r.box(c - 0.86, 0.85, c - 0.74, 1.3))
        r.fill("#c8a46a", r.oval(c + 0.7, 1.05, 0.42, 0.18))
        r.fill("#2a2620", r.oval(c + 0.7, 1.05, 0.16, 0.06))
    elif k == 1:                                                               # life ring
        r.fill("#e8e0d0", r.oval(c, 1.65, 0.46, 0.46))
        r.fill("#c8402e", r.box(c - 0.09, 1.19, c + 0.09, 2.11) * r.oval(c, 1.65, 0.46, 0.46))
        r.fill("#c8402e", r.box(c - 0.46, 1.56, c + 0.46, 1.74) * r.oval(c, 1.65, 0.46, 0.46))
        r.fill("#253038", r.oval(c, 1.65, 0.25, 0.25))
    else:                                                                      # paint cans stacked
        for i, col in enumerate(("#2f5a8a", "#c8a038", "#8a3a30", "#e0d8c4", "#3f6a4a")):
            x = c - 1.2 + 0.55 * (i % 3) + 0.27 * (i // 3)
            y = 0.85 + 0.42 * (i // 3)
            r.fill(col, r.box(x, y, x + 0.42, y + 0.4))
            r.fill("#d8d8d8", r.box(x, y + 0.34, x + 0.42, y + 0.4))


def ground(r, front):
    stonework(r)
    if front:
        for k, (x, w) in enumerate(BOATWIN):
            shopwindow(r, x - W, w, k)
        for x, w, head in ((DOOR[0] - W, DOOR[1], 2.50), (BAY[0] - W, BAY[1], 4.10)):
            for s in (-1, 1):
                for i in range(int(head / 0.5) + 1):
                    a = x + s * (w / 2) - (0.0 if s > 0 else 0.34)
                    r.fill(LIME, r.box(a, i * 0.5 + 0.02, a + 0.34, min(head, i * 0.5 + 0.47)))
            r.fill(LIME, r.box(x - w / 2 - 0.34, head, x + w / 2 + 0.34, head + 0.28))
        r.fill("#e8c04a", r.box(BAY[0] - W - 3.14, 0.0, BAY[0] - W - 2.8, 1.2))   # scraped guard paint
        r.fill("#e8c04a", r.box(BAY[0] - W + 2.8, 0.0, BAY[0] - W + 3.14, 1.2))
        r.fill("#e9e2cf", r.box(8.2, 1.3, 9.2, 2.0))                           # a notice by the door
        for i in range(4):
            r.fill("#4a4038", r.box(8.3, 1.45 + 0.13 * i, 9.1 - 0.15 * (i % 2), 1.49 + 0.13 * i))
    else:
        for x in (4.0, 13.0, 23.0, 32.0):
            ot.glazing(r, x - 0.8, 1.9, x + 0.8, 3.1, 2, IRON)
            for i in range(5):
                r.fill(IRON, r.box(x - 0.7 + 0.35 * i, 1.85, x - 0.66 + 0.35 * i, 3.15))
            r.fill(LIME, r.box(x - 0.95, 3.14, x + 0.95, 3.36))
            r.drip(x, 1.85, 1.2, 0.2, "#3c3a2e", 0.45)
    quoins(r)
    ot.under(r, 0.5, 0.5)


def paint(s, st):
    p = {}
    p["gf"] = r = ot.block(s, "ground front", WX, GF - FY, 26)
    ground(r, True)
    p["gb"] = r = ot.block(s, "ground back", WX, GF - FY, 20)
    ground(r, False)
    p["gs"] = r = ot.block(s, "ground side", WZ, GF - FY, 22)
    stonework(r)
    quoins(r)
    ot.glazing(r, 16.6, 1.9, 18.2, 3.1, 2, IRON)
    r.fill(LIME, r.box(16.45, 3.14, 18.35, 3.36))
    ot.under(r, 0.5, 0.5)
    p["uf"] = r = ot.block(s, "upper front", WX, EAVES - GF, 27)
    upper(r, True, 0)
    p["ub"] = r = ot.block(s, "upper back", WX, EAVES - GF, 20)
    upper(r, False, 2)
    p["us"] = r = ot.block(s, "upper side", WZ, EAVES - GF, 22)
    brickwork(r)
    for i, x in enumerate((3.2, 9.0, 15.0, 20.6)):                             # bricked up long ago
        for y in (2.4, 6.0):
            r.fill(LIME, r.box(x - 0.8, y + 0.86, x + 0.8, y + 1.04))
            if i == 2 and y > 3:
                upwindow(r, x, y, 2)
                continue
            r.fill("#8e5444", r.box(x - 0.65, y - 0.85, x + 0.65, y + 0.86))
            r.raised(x - 0.65, y - 0.85, x + 0.65, y + 0.86, 0.05, sunk=True)
            for k in range(9):
                r.shade(r.box(x - 0.65, y - 0.85 + 0.19 * k, x + 0.65, y - 0.83 + 0.19 * k), "#3a2018", 0.35)
    r.fill("#d8ccb0", r.box(5.0, 3.55, 18.6, 4.55), 0.38)                      # a painted name long gone
    r.shade(r.box(5.0, 3.55, 18.6, 4.55) * op.ramp(r.noise(0.5, 0.3, 3), 0.45, 0.8), BRICK, 0.6)
    quoins(r)
    r.shade(r.box(0, r.mh - 0.5, r.mw, r.mh), "#1c1410", 0.45)
    p["gable"] = r = ot.block(s, "gable", WX, RIDGE - EAVES, 20)
    brickwork(r)
    c, y = WX / 2, 2.55                                                        # the loft's round louvre, over the beam
    r.fill(LIME, r.oval(c, y, 0.72, 0.72))
    r.fill("#201a16", r.oval(c, y, 0.55, 0.55))
    for k in range(4):
        r.fill("#6a5644", r.box(c - 0.5, y - 0.4 + 0.23 * k, c + 0.5, y - 0.27 + 0.23 * k) * r.oval(c, y, 0.55, 0.55))
    r.drip(c, y - 0.7, 0.9, 0.4, "#3a241a", 0.4)
    p["sign"] = r = ot.block(s, "sign", 32.4, 0.96, 28)
    r.fill("#e6dfcb")
    r.mottle(2.5, 0.5, 0.1)
    r.raised(0.07, 0.07, 32.33, 0.89, 0.05, sunk=True)
    r.fill("#1f4a6e", r.box(0.2, 0.18, 32.2, 0.24))
    r.fill("#1f4a6e", r.box(0.2, 0.74, 32.2, 0.78))
    for x in (1.5, 6.2, 11.0, 17.7, 24.0, 30.1):
        r.drip(x, 0.9, float(r.rng.uniform(0.4, 0.85)), 0.2, "#8a5a38", 0.45)
    p["edge"] = ot.flat(s, "sign edge", "#cfc7b2", 0.1)
    p["roof"] = r = ot.block(s, "roof", WZ + 1.0, 19.0, 20)
    r.fill(TIN)
    r.mottle(3.0, 6.0, 0.18)
    for k in range(int((WZ + 1.0) / 0.6)):
        r.light(r.box(0.6 * k, 0, 0.6 * k + 0.06, 19.0), alpha=0.3)
        r.shade(r.box(0.6 * k + 0.06, 0, 0.6 * k + 0.13, 19.0), "#14181c", 0.45)
    for y in (6.3, 12.6):
        r.shade(r.box(0, y, r.mw, y + 0.08), "#14181c", 0.5)
    for _ in range(26):
        r.drip(float(r.rng.uniform(0.3, r.mw - 0.3)), float(r.rng.uniform(5, 19)), float(r.rng.uniform(2, 7)), float(r.rng.uniform(0.15, 0.5)), "#8a4a28", 0.45)
    r.fill("#8a9298", r.box(14.4, 3.0, 17.4, 8.2), 0.8)                        # a new sheet where it leaked
    r.shade(r.box(0, 0, r.mw, 0.5), "#14181c", 0.4)
    p["timber"] = r = ot.flat(s, "timber", TIMBER, 0.2)
    p["iron"] = ot.flat(s, "iron", IRON, 0.15)
    p["apron"] = r = ot.block(s, "apron", 6.4, 1.9, 30)
    r.fill("#928e86")
    r.mottle(1.0, 0.7, 0.18)
    r.shade(r.line(1.2, 0.0, 1.5, 1.9, 0.03), "#3a362c", 0.6)
    r.shade(r.oval(4.4, 0.9, 0.7, 0.4, 0.3), "#1c1a18", 0.5)

    # the boat on its trailer
    p["hull"] = r = ot.strip(s, "hull", 8.0, 0.92, 48)
    r.fill("#ece9e0")
    r.fill("#224c78", r.box(0, 0.60, 8, 0.78))
    r.fill("#c8402e", r.box(0, 0.54, 8, 0.58))
    r.fill("#6a2e28", r.box(0, 0.0, 8, 0.18))
    r.shade(1 - op.ramp(r.Y, 0.0, 0.5), "#3a3a30", 0.35)
    r.light(r.box(0, 0.85, 8, 0.92), alpha=0.6)
    r.drip(2.2, 0.5, 0.4, 0.3, "#6a6a50", 0.4)
    p["deck"] = r = ot.block(s, "deck", 2.3, 5.8, 30)
    r.fill("#e4e0d4")
    r.fill("#c9bca4", r.box(0.3, 1.6, 2.0, 4.0))
    r.fill("#2f4a63", r.box(0.45, 3.0, 0.95, 3.6))
    r.fill("#2f4a63", r.box(1.35, 3.0, 1.85, 3.6))
    r.fill("#2f4a63", r.box(0.4, 1.7, 1.9, 2.2))
    r.fill("#2a2d31", r.oval(1.6, 3.95, 0.2, 0.2))
    r.fill("#d0ccc0", r.line(0.55, 4.5, 1.15, 5.6, 0.05))
    r.fill("#d0ccc0", r.line(1.75, 4.5, 1.15, 5.6, 0.05))
    p["glass"] = r = ot.block(s, "windshield", 1.8, 0.6, 40)
    ot.glazing(r, 0.08, 0.08, 1.72, 0.52, 3, "#c8ccd0", False)
    p["motor"] = r = ot.block(s, "outboard", 0.54, 1.2, 50)
    r.fill("#2a2d31")
    r.fill("#c8402e", r.box(0, 0.78, 0.54, 0.9))
    r.light(r.box(0.06, 0.95, 0.2, 1.14), alpha=0.5)
    p["wheel"] = r = ot.block(s, "wheel", 0.7, 0.7, 64)
    r.fill("#1e2022")
    r.fill("#8a9096", r.oval(0.35, 0.35, 0.17, 0.17))
    r.fill("#2a2d31", r.oval(0.35, 0.35, 0.06, 0.06))
    p["trailer"] = ot.flat(s, "trailer", "#343a40", 0.2)

    # indoors
    xl = WX - 2 * T
    p["ifront"] = r = ot.block(s, "inside front", xl, GF - FY, 18)
    stonework(r)
    r.fill("#d6cfbd", r.box(0, 0, xl, 4.5), 0.55)
    for x, w in BOATWIN:
        ot.glazing(r, x - W - T - w / 2 + 0.08, 0.82, x - W - T + w / 2 - 0.08, 2.96, 4, TIMBER, day=True)
    ot.foot(r, 0.35)
    p["iback"] = r = ot.block(s, "inside back", xl, GF - FY, 26)
    r.fill("#d6cfbd")
    r.mottle(2.0, 1.2, 0.1)
    for y in (1.3, 2.1, 2.9):                                                  # shelves of cans and cleats
        r.fill(TIMBER, r.box(1.0, y, 10.5, y + 0.09))
        x = 1.15
        while x < 10.0:
            w, h = float(r.rng.uniform(0.18, 0.45)), float(r.rng.uniform(0.2, 0.55))
            r.fill(("#2f5a8a", "#c8a038", "#8a3a30", "#e0d8c4", "#3f6a4a", "#8a9298")[int(r.rng.integers(6))], r.box(x, y + 0.09, x + w, y + 0.09 + h))
            x += w + float(r.rng.uniform(0.04, 0.25))
    for x in (13.0, 13.7, 14.4):                                               # paddles
        r.fill("#b88a52", r.box(x, 1.3, x + 0.09, 3.3))
        r.fill("#b88a52", r.oval(x + 0.045, 1.2, 0.2, 0.5))
    for x in (16.2, 17.3, 18.4, 19.5):                                         # life vests
        r.fill("#e06a28", r.box(x, 1.7, x + 0.8, 2.75))
        r.fill("#d6cfbd", r.oval(x + 0.4, 2.75, 0.2, 0.22))
        r.fill("#2a2620", r.box(x, 2.0, x + 0.8, 2.08))
        r.fill("#2a2620", r.box(x + 0.39, 1.7, x + 0.41, 2.55))
    r.fill("#24302c", r.box(22.0, 1.4, 24.4, 3.0))                             # the river stage, in chalk
    r.raised(21.9, 1.3, 24.5, 3.1, 0.1)
    for i in range(5):
        r.fill("#d8dcd0", r.box(22.2, 1.6 + 0.26 * i, 22.2 + 0.7 + 0.2 * (i % 3), 1.66 + 0.26 * i), 0.7)
    r.fill("#d8dcd0", r.line(23.3, 1.7, 23.7, 2.3, 0.035), 0.8)
    r.fill("#d8dcd0", r.line(23.7, 2.3, 24.2, 2.05, 0.035), 0.8)
    for x, rad in ((26.5, 0.65), (28.2, 0.5), (29.6, 0.65)):                   # coils of line on pegs
        r.fill("#c8a46a", r.oval(x, 2.2, rad, rad))
        r.fill("#8a6a40", r.oval(x, 2.2, rad * 0.75, rad * 0.75))
        r.fill("#d6cfbd", r.oval(x, 2.2, rad * 0.45, rad * 0.45))
        r.fill(IRON, r.box(x - 0.05, 2.2 + rad * 0.55, x + 0.05, 2.2 + rad + 0.2))
    hm.poster(r, 31.2, 1.3, 1.1, 1.5, "#cfe0e4", "#2a5a7a")
    hm.old(r, 0.6, 5)
    p["iside"] = r = ot.block(s, "inside side", WZ - 2 * T, GF - FY, 22)
    stonework(r)
    r.fill("#d6cfbd", r.box(0, 0, r.mw, 4.5), 0.6)
    r.fill("#8a3a30", r.box(3.0, 1.0, 4.2, 2.6))                               # a tool board
    for i in range(5):
        r.fill("#c8ccd0", r.line(3.15 + 0.22 * i, 1.2, 3.25 + 0.22 * i, 2.3, 0.05))
    for k in range(3):                                                         # a canoe's ribs, hung flat
        r.fill(("#3f6a4a", "#a63a30", "#2f5a8a")[k], r.oval(14.5, 1.4 + 0.8 * k, 3.6, 0.24))
        r.fill("#e8dcc0", r.box(11.2, 1.39 + 0.8 * k, 17.8, 1.43 + 0.8 * k))
    ot.foot(r, 0.35)
    p["floor"] = r = ot.block(s, "floor", xl, WZ - 2 * T, 16)
    r.fill("#827e76")
    r.mottle(2.4, 2.0, 0.18)
    for k in range(1, 6):
        r.shade(r.box(6 * k, 0, 6 * k + 0.05, r.mh), "#3a362c", 0.5)
    r.shade(r.box(0, 11.3, r.mw, 11.36), "#3a362c", 0.5)
    for _ in range(14):
        r.shade(r.oval(float(r.rng.uniform(19, 25)), float(r.rng.uniform(0, 8)), 0.6, 0.4, 0.4), "#2a241c", 0.4)
    r.fill("#e8c04a", r.box(18.2, 0, 18.34, 9.0))                              # the lane kept clear to the bay
    r.fill("#e8c04a", r.box(24.8, 0, 24.94, 9.0))
    p["ceil"] = r = ot.strip(s, "ceiling", 6.0, 6.0, 24)
    r.fill("#8a6a48")
    for k in range(12):
        r.shade(r.box(0, 0.5 * k, 6, 0.5 * k + 0.04), "#2a1c10", 0.55)
    r.fill("#4a3424", r.box(0, 2.6, 6, 3.0))
    r.fill("#f5e3ba", r.box(1.5, 4.6, 3.6, 4.85))
    op.glows(r, 1.5, 4.6, 3.6, 4.85)
    p["jamb"] = ot.flat(s, "jamb", LIME, 0.14)
    p["counter"] = r = ot.block(s, "counter", 8.6, 1.04, 48)
    r.fill("#7a5838")
    for k in range(29):
        r.shade(r.box(0.3 * k, 0, 0.3 * k + 0.03, 1.04), "#2a1c10", 0.55)
    r.fill("#e9e2cf", r.box(2.0, 0.45, 2.6, 0.8))
    r.fill("#c8402e", r.box(5.5, 0.4, 7.0, 0.7))
    ot.foot(r, 0.4)
    p["top"] = r = ot.block(s, "counter top", 8.8, 1.1, 40)
    r.fill("#a98456")
    r.mottle(1.2, 0.15, 0.18)
    r.fill("#e9e2cf", r.box(3.0, 0.3, 3.9, 0.9))                               # the order book, a mug, a reel
    r.fill("#4a5a8a", r.box(3.42, 0.3, 3.48, 0.9))
    r.fill("#f0ead8", r.oval(4.4, 0.65, 0.16, 0.16))
    r.fill("#3a2414", r.oval(4.4, 0.65, 0.11, 0.11))
    r.fill("#8a9298", r.oval(6.8, 0.55, 0.3, 0.3))
    r.fill("#c8a46a", r.oval(6.8, 0.55, 0.2, 0.2))
    p["shelf"] = r = ot.block(s, "shelf unit", 7.6, 2.0, 44)
    hm.goods(r, 0.5, "#4a3826")
    p["shelfend"] = ot.flat(s, "shelf end", "#7a5838", 0.18)
    return p


def beam(t, r, a, b, w, far=False):
    """A square timber from a to b in the y-z plane at x = 0: its two sides and underside."""
    (ya, za), (yb, zb) = a, b
    h = w / 2
    for x, pts in ((h, [(h, ya - h, za), (h, ya + h, za), (h, yb + h, zb), (h, yb - h, zb)]),):
        sh.shape(t, r, pts[::-1], [(0, 0), (r.mw, 0), (r.mw, r.mh), (0, r.mh)], 0.9)
    sh.shape(t, r, [(-h, ya - h, za), (-h, ya + h, za), (-h, yb + h, zb), (-h, yb - h, zb)], [(0, 0), (r.mw, 0), (r.mw, r.mh), (0, r.mh)], 0.9)
    sh.shape(t, r, [(-h, ya - h, za), (-h, yb - h, zb), (h, yb - h, zb), (h, ya - h, za)], [(0, 0), (r.mw, 0), (r.mw, r.mh), (0, r.mh)], 0.6)


def model(t, p, st, far):
    none = ()
    # outside walls
    t.wall("south", S, W, E, FY, GF, p["gf"], none if far else [DOOR, BAY])
    t.wall("north", N, W, E, FY, GF, p["gb"])
    for way, x in (("west", W), ("east", E)):
        t.face(way, N, S, FY, GF, x, p["gs"])
        t.face(way, N, S, GF, EAVES, x, p["us"], ground=False)
    t.face("south", W, E, GF, EAVES, S, p["uf"], ground=False)
    t.face("north", W, E, GF, EAVES, N, p["ub"], ground=False)
    g = [(W, EAVES), (E, EAVES), (0.0, RIDGE)]
    sh.shape(t, p["gable"], [(x, y, S) for x, y in g], [(x - W, y - EAVES) for x, y in g], 1.0)
    sh.shape(t, p["gable"], [(-x, y, N) for x, y in g], [(x - W, y - EAVES) for x, y in g], 0.95)
    # the roof
    tip, ylo, yhi = E + 0.5, EAVES + 0.14, RIDGE + 0.24
    z0, z1 = N - 0.5, S + 0.5
    L, D = z1 - z0, 19.0
    sh.shape(t, p["roof"], [(tip, ylo, z1), (tip, ylo, z0), (0, yhi, z0), (0, yhi, z1)], [(0, 0), (L, 0), (L, D), (0, D)], 0.92)
    sh.shape(t, p["roof"], [(-tip, ylo, z0), (-tip, ylo, z1), (0, yhi, z1), (0, yhi, z0)], [(0, 0), (L, 0), (L, D), (0, D)], 1.0)
    # the sign band, proud of the lintel
    t.box((0.0, 5.08, S + 0.07), (32.4, 0.96, 0.18), p["edge"], sides="SEWU", per={"S": p["sign"]})
    # the hoist
    t.box((0.0, 14.85, S + 0.85), (0.34, 0.36, 2.00), p["timber"], sides="SEW" if far else "SEWUD")
    # the boat on its trailer
    BX, BZ = 3.50, 9.30
    hull = [(BX - 1.02, BZ - 2.65), (BX + 1.02, BZ - 2.65), (BX + 1.12, BZ + 0.95), (BX, BZ + 3.15), (BX - 1.12, BZ + 0.95)]
    hull = cv.ordered(hull)
    u = 0.0
    for a, b in zip(hull, hull[1:] + hull[:1]):
        cv.span(t, p["hull"], a, b, 0.56, 1.48, u0=u, v0=0.56)
        u += ((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2) ** 0.5
    cv.fan(t, p["deck"], hull, 1.48)
    if far:
        return
    # eaves: the dark under the overhang and the boards on the gable ends
    for s in (-1, 1):
        x = s * tip
        xs = sorted((x, s * E))
        t.flat_up(xs[0], xs[1], z0, z1, ylo - 0.02, p["timber"], down=True, whole=True)
    for z, face in ((z1, 1), (z0, -1)):
        for s in (-1, 1):
            a, b = (s * tip, ylo), (0.0, yhi)
            q = [(a[0], a[1] - 0.26, z), (b[0], b[1] - 0.26, z), (b[0], b[1], z), (a[0], a[1], z)]
            if (s * face) > 0:
                q = [q[1], q[0], q[3], q[2]]
            sh.shape(t, p["timber"], q, [(0, 0), (1, 0), (1, 0.7), (0, 0.7)], 0.85)
    beam(t, p["timber"], (13.30, S + 0.10), (14.75, S + 1.55), 0.22)
    t.box((0.0, 14.25, S + 1.68), (0.24, 0.65, 0.44), p["iron"], sides="SNEWD")
    t.flat_up(3.5 - 3.2, 3.5 + 3.2, S, S + 1.9, 0.05, p["apron"], whole=True)
    t.box((3.5, FY + 4.22, S + 0.02), (6.40, 0.28, 0.20), p["iron"], sides="SEWD")
    cv.reveals(t, "south", S, T, [DOOR, BAY], p["jamb"], y_from=FY)
    # windshield, outboard, trailer
    for sides, c, sz in (("SN", (BX, 1.78, BZ + 0.60), (1.78, 0.60, 0.04)), ("EW", (BX - 0.86, 1.78, BZ + 0.12), (0.04, 0.56, 0.98)),
                         ("EW", (BX + 0.86, 1.78, BZ + 0.12), (0.04, 0.56, 0.98))):
        t.box(c, sz, p["glass"], sides=sides)
    t.box((BX, 1.38, BZ - 2.90), (0.48, 1.20, 0.54), p["motor"], sides="NEWUD")
    t.box((BX, 0.48, BZ), (2.05, 0.14, 5.40), p["trailer"], sides="SNEWU")
    for s in (-1, 1):
        sh.shape(t, p["trailer"], [(BX + s * 0.98, 0.50, BZ + 2.40), (BX + s * 0.86, 0.50, BZ + 2.40), (BX - s * 0.06, 0.50, BZ + 4.20),
                                   (BX + s * 0.06, 0.50, BZ + 4.20)][::1 if s > 0 else -1], [(0, 0), (1, 0), (1, 0.7), (0, 0.7)], 1.0)
    t.box((BX, 0.26, BZ + 3.75), (0.10, 0.44, 0.10), p["trailer"], sides="SNEW")
    hexa = [(0.34, 0.0), (0.17, 0.30), (-0.17, 0.30), (-0.34, 0.0), (-0.17, -0.30), (0.17, -0.30)]
    for tx, s in ((BX - 1.26, -1), (BX + 1.26, 1)):
        for tz in (BZ - 0.55, BZ + 0.45):
            for ids in ((0, 1, 2, 3), (3, 4, 5, 0)):
                pts = [(tx, 0.40 + hexa[i][1], tz - s * hexa[i][0]) for i in ids]
                sh.shape(t, p["wheel"], pts, [(0.35 - s * 0 + hexa[i][0], 0.35 + hexa[i][1]) for i in ids], 0.95)
            t.flat_up(min(tx, tx - s * 0.22), max(tx, tx - s * 0.22), tz - 0.17, tz + 0.17, 0.70, p["trailer"], whole=True)

    t.inside()
    a, b, c, d = W + T, E - T, N + T, S - T
    f, h = FY + 0.04, GF
    t.wall("south", c, a, b, f, h, p["iback"], Y0=FY)
    t.wall("north", d, a, b, f, h, p["ifront"], [DOOR, BAY], Y0=FY)
    t.face("east", c, d, f, h, a, p["iside"], whole=True)
    t.face("west", c, d, f, h, b, p["iside"], whole=True)
    t.flat_up(a, b, c, d, f, p["floor"], whole=True)
    t.flat_up(a, b, c, d, h, p["ceil"], down=True)
    t.flat_up(DOOR[0] - 1.1, DOOR[0] + 1.1, d, S, f, p["apron"], whole=True)
    t.flat_up(BAY[0] - 2.8, BAY[0] + 2.8, d, S, f, p["apron"], whole=True)
    # counter and rope shelves
    t.box((-10.4, FY + 0.46, 1.6), (8.6, 0.92, 0.90), p["counter"], sides="SNEW")
    t.box((-10.4, FY + 0.98, 1.6), (8.8, 0.12, 1.10), p["top"], sides="SNEWU", per={q: p["shelfend"] for q in "SNEW"})
    t.box((-15.0, FY + 1.00, 5.4), (1.10, 2.00, 7.6), p["shelfend"], sides="SNEWU", per={"E": p["shelf"], "W": p["shelf"]})


ot.build(__file__, "oxgate_boatyard_store", {"": {"seed": 913}}, paint, model,
         "The boatyard store in the old stone and brick river warehouse, painted: the open boat bay with a runabout on its "
         "trailer, the walk-in marine supply beside it, the gable hoist and a blank board over the doors.")
