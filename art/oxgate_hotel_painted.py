"""Oxgate's Grand Station Hotel, painted: limestone base, buff-brick room floors and every sash window are pictures.

Run with:  python3 art/build.py oxgate_hotel_painted
Today's shape and solid (art/oxgate_hotel.py). A railway hotel past its best and still proud: a night clerk has the desk,
a few guests are up, one has a towel over the sill, and the roof sign and door valance are blank.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import oc_civic as cv
import oc_painter as op
import oc_shape as sh
import oc_trade as ot
from oxgate_hotel import BASE_TOP_Y, COURT_E, COURT_W, COURT_Z, E, F8_TOP_Y, FLOOR_Y, LOBBY_CEIL_Y, N, S, SHAFT_TOP_Y, T, W

BUFF, LIME = "#b0825d", "#d6cfc0"
HIGH = F8_TOP_Y - BASE_TOP_Y
DOOR = [(0.0, 3.4, FLOOR_Y, FLOOR_Y + 3.2)]
WING = (-17.2, -13.8, -10.4, 10.4, 13.8, 17.2)
BACK = (-16.8, -12.6, -8.4, -4.2, 0.0, 4.2, 8.4, 12.6, 16.8)
SIDE = (-11.6, -7.0, -2.4, 2.2, 6.8, 11.4)


def upper(r, us, w=1.45):
    """Five buff-brick room floors and the limestone crown over them."""
    cv.brickwork(r, BUFF)
    crown = SHAFT_TOP_Y - BASE_TOP_Y
    cv.limestone(r.cut(0, crown, r.mw, HIGH, name="crown"), 1.4, 0.55)
    cv.band(r, crown - 0.17, crown + 0.17)
    for k in range(6):
        y0, y1 = (k * 3.6 + 0.85, k * 3.6 + 2.8) if k < 5 else (26.85 - BASE_TOP_Y, 29.35 - BASE_TOP_Y)
        for u in us:
            op.window(r, u - w / 2, y0, u + w / 2, y1, blinds=(float(r.rng.choice([0.0, 0.2, 0.35, 0.6])), 0.0), frame="#4a3a2c", trim="#e5e0d4", seed_x=u + k)
            r.fill("#e5e0d4", r.box(u - w / 2 - 0.15, y1 + 0.05, u + w / 2 + 0.15, y1 + 0.28))
    for _ in range(9):
        r.drip(float(r.rng.uniform(0.5, r.mw - 0.5)), float(r.rng.uniform(8, HIGH)), float(r.rng.uniform(2, 6)), 0.3, "#5a4030", 0.3)


def lower(r, ground, second, w, door=None):
    """The rusticated two-storey base: tall lobby windows under, the dining floor over."""
    cv.limestone(r, 1.6, 0.56)
    for k in range(1, 9):
        r.shade(r.box(0, 0.56 * k, r.mw, 0.56 * k + 0.07), "#4a4234", 0.45)
    r.shade(r.box(0, 0, r.mw, 0.9), "#6a5e4c", 0.45)
    for u in ground:
        cv.window(r, u, 1.05, 2.1, 2.8, 3, 0.7)
    for u in second:
        cv.window(r, u, 5.55, w, 1.7, 2, 0.6)
    cv.band(r, 4.55, 4.85)
    if door:
        r.fill("#e5e0d4", r.box(door - 2.05, 0, door + 2.05, 3.6))
    cv.grime(r, int(r.mw / 4))


def paint(s, st):
    p = {}
    p["front0"] = r = ot.block(s, "front base", E - W, BASE_TOP_Y, 25)
    lower(r, [x - W for x in (-16.2, -12.0, -7.8, 7.8, 12.0, 16.2)], [x - W for x in (-16.2, -12.0, -7.8, -3.8, 0.0, 3.8, 7.8, 12.0, 16.2)], 1.65, -W)
    p["back0"] = r = ot.block(s, "back base", E - W, BASE_TOP_Y, 13)
    lower(r, [E - x for x in (-15.0, -10.5, 10.5, 15.0)], [E - x for x in BACK], 1.65)
    p["side0"] = r = ot.block(s, "side base", S - N, BASE_TOP_Y, 20)
    lower(r, [z - N for z in (-10.5, -5.25, 0.0, 5.25, 10.5)], [z - N for z in (-10.5, -5.25, 0.0, 5.25, 10.5)], 1.75)
    p["wing"] = r = ot.block(s, "wing front", COURT_W - W, HIGH, 27)
    upper(r, [x - W for x in WING[:3]])
    p["court"] = r = ot.block(s, "light court", COURT_E - COURT_W, HIGH, 22)
    upper(r, [x - COURT_W for x in (-4.5, 0.0, 4.5)], 1.55)
    p["flank"] = r = ot.block(s, "court flank", S - COURT_Z, HIGH, 22)
    upper(r, [2.8, 6.2], 1.35)
    p["side"] = r = ot.block(s, "side rooms", S - N, HIGH, 20)
    upper(r, [z - N for z in SIDE])
    r.fill("#c8503c", r.box(20.0, 12.0, 20.9, 12.9))                              # a towel out to dry
    p["back"] = r = ot.block(s, "back rooms", E - W, HIGH, 16)
    upper(r, [E - x for x in BACK])

    p["cornice"] = r = ot.strip(s, "cornice", 4.0, 0.5, 80)
    r.fill("#e5e0d4")
    r.mottle(1.0, 0.3, 0.07)
    for k in range(10):
        r.fill("#c4bcaa", r.box(0.4 * k, 0.05, 0.4 * k + 0.18, 0.28))
        r.shade(r.box(0.4 * k + 0.18, 0, 0.4 * k + 0.27, 0.28), "#3a2c22", 0.45)
    r.shade(r.box(0, 0.28, 4.0, 0.34), "#4a4030", 0.5)
    p["lime"] = r = ot.flat(s, "dressed", "#e0dacb", 0.09, 64, 64, (2.0, 2.0))
    p["roof"] = r = ot.block(s, "roof", 20.0, 15.0, 8)
    op.tar(r, 2.5)
    r.mottle(3.0, 3.0, 0.11)
    p["pent"] = r = ot.block(s, "penthouse", 10.4, 3.0, 24)
    cv.limestone(r, 1.3, 0.5)
    for x in (1.4, 3.6):
        r.fill("#4c281c", r.box(x, 0.2, x + 1.0, 2.3))
    for k in range(9):
        r.fill("#3d4145", r.box(6.4, 0.6 + 0.18 * k, 9.0, 0.7 + 0.18 * k))
    cv.grime(r, 4, 1.0)
    p["iron"] = ot.flat(s, "iron", "#2c3032", 0.14)
    p["signboard"] = r = ot.block(s, "roof sign", 15.6, 2.2, 36)
    r.fill("#f2ece0")
    r.raised(0.15, 0.15, 15.45, 2.05, 0.1, sunk=True)
    r.mottle(1.5, 0.8, 0.08)
    for x in (1.0, 5.5, 9.0, 14.0):
        r.drip(x, 2.1, 1.6, 0.2, "#8a5a38", 0.4)
    for k in range(40):
        r.fill("#c9b070", r.oval(0.3 + 0.385 * k, 0.09, 0.06, 0.06))
        r.fill("#c9b070", r.oval(0.3 + 0.385 * k, 2.11, 0.06, 0.06))
    p["canopy"] = r = ot.strip(s, "canopy", 4.0, 0.98, 64)
    r.fill("#214a3e")
    r.mottle(0.8, 0.4, 0.12)
    for y in (0.0, 0.84):
        r.fill("#cfa446", r.box(0, y, 4.0, y + 0.14))
    for k in range(8):
        r.raised(0.05 + 0.5 * k, 0.24, 0.45 + 0.5 * k, 0.74, 0.04, sunk=True)
        r.fill("#f8e6ae", r.oval(0.25 + 0.5 * k, 0.07, 0.05, 0.05))
    p["valance"] = r = ot.block(s, "valance", 8.2, 0.54, 90)
    r.fill("#f2ece0")
    r.raised(0.05, 0.05, 8.15, 0.49, 0.05, sunk=True)
    r.mottle(1.0, 0.3, 0.07)
    p["soffit"] = r = ot.block(s, "soffit", 9.4, 3.4, 30)
    r.fill("#2c5a4c")
    for x in range(8):
        for y in range(3):
            r.raised(0.15 + 1.15 * x, 0.15 + 1.07 * y, 1.15 + 1.15 * x, 1.07 + 1.07 * y, 0.06, sunk=True)
            r.light(r.oval(0.65 + 1.15 * x, 0.61 + 1.07 * y, 0.3, 0.3, 0.2), "#fbeab0", 0.7)
    p["leaf"] = r = ot.block(s, "door leaf", 1.48, 3.12, 50)
    r.fill("#4c281c")
    r.mottle(0.1, 1.0, 0.13)
    ot.glazing(r, 0.2, 1.15, 1.28, 2.85, 2, "#cfa446", lit=False)
    r.raised(0.18, 0.18, 1.3, 0.9, 0.05, sunk=True)

    # the lobby
    p["floor"] = r = ot.block(s, "marble", E - W, S - N, 22)
    r.fill("#e2ddd2")
    r.mottle(1.2, 1.2, 0.08)
    for x in range(40):
        for y in range((x % 2), 30, 2):
            r.shade(r.box(x, y, x + 1, y + 1), "#8a8478", 0.3)
    for x0, x1, y0, y1 in ((17.9, 22.1, 1.0, 29.5), (26.3, 34.7, 10.0, 22.0)):
        r.fill("#7a2229", r.box(x0, y0, x1, y1))
        r.fill("#c9a24a", r.box(x0 + 0.2, y0 + 0.2, x1 - 0.2, y1 - 0.2))
        r.fill("#7a2229", r.box(x0 + 0.32, y0 + 0.32, x1 - 0.32, y1 - 0.32))
        r.mottle(0.3, 0.3, 0.05)
    p["ceiling"] = r = ot.block(s, "ceiling", E - W, S - N, 12)
    r.fill("#ede8dd")
    r.mottle(2.0, 2.0, 0.05)
    for x in range(2, 40, 6):
        for y in range(2, 30, 6):
            r.raised(x - 1.6, y - 1.6, x + 1.6, y + 1.6, 0.2, sunk=True)
            r.light(r.oval(x, y, 1.6, 1.6, 1.4), "#ffedb8", 0.5)
            r.fill("#fff3c4", r.oval(x, y, 0.35, 0.35))
    for name, long, windows, south in (("in front", E - W - 2 * T, [x - W - T for x in (-16.2, -12.0, -7.8, 7.8, 12.0, 16.2)], True),
                                       ("in side", S - N - 2 * T, [z - N - T for z in (-10.5, -5.25, 0.0, 5.25, 10.5)], False),
                                       ("in back", E - W - 2 * T, [], False)):
        p[name] = r = ot.block(s, name, long, LOBBY_CEIL_Y - 0.32 - FLOOR_Y, 18)
        r.fill("#e8dcc4")
        r.mottle(1.5, 1.5, 0.07)
        r.fill("#563020", r.box(0, 0, long, 0.95))
        for k in range(int(long / 1.0)):
            r.raised(k + 0.12, 0.15, k + 0.88, 0.8, 0.05, sunk=True)
        for u in windows:
            cv.window(r, u, 1.05, 2.1, 2.8, 3, 0.7, lit=False, day=True, frame="#563020")
            r.fill("#7a2229", r.box(u - 1.4, 0.95, u - 1.05, 4.1))
            r.fill("#7a2229", r.box(u + 1.05, 0.95, u + 1.4, 4.1))
        if name == "in back":
            for x in (-3.6, 0.0, 3.6):                                            # the elevators, shut
                u = x - W - T
                r.fill("#3d3328", r.box(u - 1.0, 0, u + 1.0, 3.0))
                r.fill("#cfa446", r.box(u - 0.8, 0, u + 0.8, 2.7))
                for i in range(1, 7):
                    r.shade(r.box(u - 0.8 + 0.23 * i, 0, u - 0.77 + 0.23 * i, 2.7), "#6a4a18", 0.5)
                r.fill("#1b1d1f", r.box(u - 0.03, 0, u + 0.03, 2.7))
                r.fill("#1b1d1f", r.oval(u, 3.45, 0.42, 0.32))
                r.fill("#f8e6ae", r.line(u, 3.3, u + 0.25, 3.6, 0.05))
            for x in (-12.0, 12.0):                                               # the key rack and a clock
                u = x - W - T
                r.fill("#563020", r.box(u - 2.0, 1.3, u + 2.0, 3.2))
                for i in range(9):
                    for j in range(4):
                        r.fill("#2a1810", r.box(u - 1.85 + 0.42 * i, 1.45 + 0.42 * j, u - 1.52 + 0.42 * i, 1.75 + 0.42 * j))
                        if r.rng.random() < 0.6:
                            r.fill("#d8b860", r.box(u - 1.72 + 0.42 * i, 1.5 + 0.42 * j, u - 1.65 + 0.42 * i, 1.68 + 0.42 * j))
        ot.under(r, 0.4, 0.8)
    p["column"] = r = ot.block(s, "column", 0.64, LOBBY_CEIL_Y - 0.4, 60)
    r.fill("#e5e0d4")
    r.mottle(0.2, 1.4, 0.12)
    r.fill("#b4ac9c", r.box(0, 0, 0.64, 0.4))
    r.fill("#cfa446", r.box(0, LOBBY_CEIL_Y - 0.9, 0.64, LOBBY_CEIL_Y - 0.78))
    p["desk"] = r = ot.block(s, "desk front", 11.0, 1.12, 40)
    r.fill("#563020")
    r.mottle(0.12, 0.9, 0.14)
    for k in range(11):
        r.raised(0.12 + k, 0.18, 0.88 + k, 0.92, 0.05, sunk=True)
    r.fill("#cfa446", r.box(0, 0.08, 11.0, 0.14))
    p["desktop"] = r = ot.block(s, "desk top", 1.3, 11.2, 30)
    r.fill("#e2ddd2")
    r.mottle(0.6, 0.6, 0.1)
    r.fill("#7a2229", r.box(0.4, 5.0, 0.9, 5.7))                                  # the register, open
    r.fill("#f0eadc", r.box(0.44, 5.05, 0.86, 5.65))
    r.fill("#cfa446", r.oval(0.65, 6.3, 0.13, 0.13))
    p["sofa"] = r = ot.block(s, "sofa", 3.2, 0.76, 45)
    r.fill("#2d4c46")
    r.mottle(0.3, 0.3, 0.12)
    for k in range(1, 4):
        r.shade(r.box(0.8 * k, 0, 0.8 * k + 0.05, 0.76), "#10201c", 0.6)
    r.light(r.box(0, 0.66, 3.2, 0.74), alpha=0.3)
    p["wood"] = ot.flat(s, "mahogany", "#563020", 0.16)
    p["brass"] = ot.flat(s, "brass", "#cfa446", 0.12)
    return p


def block3(t, p, x0, x1, z0, z1, y, h, under=True):
    """A projecting course: its sides, top and underside."""
    c, size = ((x0 + x1) / 2, y, (z0 + z1) / 2), (x1 - x0, h, z1 - z0)
    t.box(c, size, p["cornice"], sides="SNEWU" + ("D" if under else ""), per={"U": p["lime"], "D": p["lime"]})


def outside(t, p, far):
    t.wall("south", S, W, E, 0, BASE_TOP_Y, p["front0"], [] if far else DOOR)
    t.face("north", W, E, 0, BASE_TOP_Y, N, p["back0"], whole=True)
    t.face("west", N, S, 0, BASE_TOP_Y, W, p["side0"], whole=True)
    t.face("east", N, S, 0, BASE_TOP_Y, E, p["side0"], whole=True)
    block3(t, p, W - 0.32, E + 0.32, N - 0.32, S + 0.32, BASE_TOP_Y, 0.44, not far)
    for a, b in ((W, COURT_W), (COURT_E, E)):
        t.face("south", a, b, BASE_TOP_Y, F8_TOP_Y, S, p["wing"], whole=True, ground=False)
    t.face("south", COURT_W, COURT_E, BASE_TOP_Y, F8_TOP_Y, COURT_Z, p["court"], whole=True, ground=False)
    t.face("east", COURT_Z, S, BASE_TOP_Y, F8_TOP_Y, COURT_W, p["flank"], whole=True, ground=False)
    t.face("west", COURT_Z, S, BASE_TOP_Y, F8_TOP_Y, COURT_E, p["flank"], whole=True, ground=False)
    t.face("north", W, E, BASE_TOP_Y, F8_TOP_Y, N, p["back"], whole=True, ground=False)
    t.face("west", N, S, BASE_TOP_Y, F8_TOP_Y, W, p["side"], whole=True, ground=False)
    t.face("east", N, S, BASE_TOP_Y, F8_TOP_Y, E, p["side"], whole=True, ground=False)
    t.flat_up(COURT_W, COURT_E, COURT_Z, S, BASE_TOP_Y + 0.31, p["roof"], whole=True)
    block3(t, p, W - 0.6, E + 0.6, N - 0.6, COURT_Z + 0.6, F8_TOP_Y, 0.5, not far)
    for a, b in ((W - 0.6, COURT_W + 0.6), (COURT_E - 0.6, E + 0.6)):
        block3(t, p, a, b, COURT_Z + 0.6, S + 0.6, F8_TOP_Y, 0.5, not far)
    t.flat_up(W + 0.4, E - 0.4, N + 0.4, COURT_Z - 0.4, F8_TOP_Y + 0.43, p["roof"], whole=True)
    for a, b in ((W + 0.4, COURT_W - 0.4), (COURT_E + 0.4, E - 0.4)):
        t.flat_up(a, b, COURT_Z, S - 0.4, F8_TOP_Y + 0.43, p["roof"], whole=True)
    t.box((0, F8_TOP_Y + 1.75, -6.5), (10.4, 3.0, 7.6), p["pent"], sides="SNEW")
    t.box((0, F8_TOP_Y + 3.35, -6.5), (10.9, 0.24, 8.1), p["lime"], sides="SNEWU")
    z = COURT_Z - 0.4
    t.box((0, 33.7, z), (16.4, 2.7, 0.24), p["iron"], sides="SNEWU")
    t.face("south", -7.8, 7.8, 32.6, 34.8, z + 0.13, p["signboard"], whole=True, ground=False)
    canopy = {"D": p["soffit"], "U": p["iron"]}
    t.box((0, 3.98, S + 1.6), (9.44, 0.98, 3.36), p["canopy"], sides="SEWUD", per=canopy)
    t.face("south", -4.1, 4.1, 3.71, 4.25, S + 3.29, p["valance"], whole=True, ground=False)
    for x in (-6.8, -2.2, 2.2, 6.8):
        if not far or abs(x) > 3:
            cv.post(t, x, z, 30.6, 32.4, 0.2, p["iron"], sides="SNEW" if not far else "S")
    if far:
        return
    for x in (-6.8, -2.2, 2.2, 6.8):
        for way in (1, -1):
            pts = [(x + 0.06 * way, 30.6, z - 2.2), (x + 0.06 * way, 30.6, z - 2.35), (x + 0.06 * way, 34.4, z - 0.2), (x + 0.06 * way, 34.4, z - 0.05)]
            sh.shape(t, p["iron"], pts if way > 0 else [pts[1], pts[0], pts[3], pts[2]], [(0, 0), (0.1, 0), (0.1, 0.6), (0, 0.6)])
    for x in (-3.6, 3.6):                                                         # the canopy's tie rods
        for way in (1, -1):
            pts = [(x + 0.05 * way, 6.1, S), (x + 0.05 * way, 4.44, S + 2.9), (x + 0.05 * way, 4.56, S + 2.9), (x + 0.05 * way, 6.22, S)]
            sh.shape(t, p["iron"], pts if way > 0 else [pts[1], pts[0], pts[3], pts[2]], [(0, 0), (0.9, 0), (0.9, 0.1), (0, 0.1)])
    cv.reveals(t, "south", S, T, DOOR, p["lime"])
    t.flat_up(-1.7, 1.7, S - T, S, FLOOR_Y + 0.02, p["lime"], whole=True)


def inside(t, p):
    a, b, c, d = W + T, E - T, N + T, S - T
    top = LOBBY_CEIL_Y - 0.32
    t.flat_up(a, b, c, d, FLOOR_Y + 0.02, p["floor"], whole=True)
    t.flat_up(a, b, c, d, top, p["ceiling"], down=True, whole=True)
    t.wall("north", d, a, b, FLOOR_Y, top, p["in front"], DOOR)
    t.face("south", a, b, FLOOR_Y, top, c, p["in back"], whole=True)
    t.face("east", c, d, FLOOR_Y, top, a, p["in side"], whole=True)
    t.face("west", c, d, FLOOR_Y, top, b, p["in side"], whole=True)
    for side in (-1, 1):
        t.box((side * 1.62, FLOOR_Y + 1.58, S - T - 0.78), (0.08, 3.12, 1.48), p["leaf"], sides="EW")
    for x in (-5.6, 5.6):
        for z in (-7.5, -1.5, 4.5, 10.5):
            cv.post(t, x, z, FLOOR_Y, top, 0.64, p["column"])
    t.box((-11.6, FLOOR_Y + 0.56, 1.5), (1.15, 1.12, 11.0), p["desk"], sides="SNEW", per={"S": p["wood"], "N": p["wood"]})
    t.box((-11.6, FLOOR_Y + 1.16, 1.5), (1.3, 0.1, 11.2), p["desktop"], sides="SNEWU")
    for lz in (-2.0, 4.0):
        for side in (-1, 1):
            z = lz + side * 1.4
            t.box((10.5, FLOOR_Y + 0.25, z), (3.2, 0.5, 0.96), p["sofa"], sides="SNEWU")
            t.box((10.5, FLOOR_Y + 0.62, z + side * 0.34), (3.2, 0.3, 0.28), p["sofa"], sides="SNEWU")
        t.box((10.5, FLOOR_Y + 0.26, lz), (1.8, 0.52, 0.96), p["wood"], sides="SNEWU")
    for x in (-3.6, 0.0, 3.6):
        t.box((x, FLOOR_Y + 2.82, N + T + 0.1), (1.9, 0.14, 0.2), p["brass"], sides="SEWUD")


def model(t, p, st, far):
    outside(t, p, far)
    if far:
        return
    t.inside()
    inside(t, p)


ot.build(__file__, "oxgate_hotel", {"": {"seed": 341}}, paint, model,
         "Oxgate's Grand Station Hotel, painted: a two-storey limestone base, buff-brick room floors round a front light "
         "court, deep cornices, a blank roof sign and door valance, and the walkable marble lobby with desk, columns, "
         "seats and shut elevators.")
