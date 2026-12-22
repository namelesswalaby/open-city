"""Oxgate's Union Station, painted: brick and limestone, the waiting hall's windows, the clock faces and boards are pictures.

Run with:  python3 art/build.py oxgate_union_station_painted
Today's shape and solid (art/oxgate_union_station.py). The morning train is chalked up late: a ticket agent is behind the
brass, a trunk waits by the counter, the clocks are right and the stone over the doors is blank.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import oc_civic as cv
import oc_painter as op
import oc_shape as sh
import oc_trade as ot
from oxgate_union_station import E, FLOOR_Y, HALL_E, HALL_EAVE_Y, HALL_W, HEAD_N, N, S, T, W, WING_EAVE_Y

RED = "#94432f"
HZ, HD = (HEAD_N + S) / 2, S - HEAD_N
TX, TZ = 24.2, 16.6
DOORS = [(x, 3.2, FLOOR_Y, FLOOR_Y + 3.4) for x in (-6.0, 0.0, 6.0)]
ARCH = [(x, 4.6, FLOOR_Y, FLOOR_Y + 4.2) for x in (-12.0, 0.0, 12.0)]
EAVE, ZM, Z0 = 6.2, -8.4, -18.8


def front(r, u, low, high, doors=()):
    cv.brickwork(r, RED)
    cv.limestone(r.cut(0, 0, r.mw, 1.12, name="base"), 1.5, 0.55, "#c6bdaa")
    for x in low:
        cv.arched(r, u(x), 1.4, 2.2, 3.0)
    for x in high:
        cv.arched(r, u(x), 6.2, 2.4, 4.4)
    for x, w, sill, head in doors:
        a = u(x)
        r.fill("#e5e0d4", r.box(a - w / 2 - 0.3, 0, a + w / 2 + 0.3, head + 0.4))
    for x in (0.3, r.mw - 0.3):
        cv.pilaster(r, x, 0.6, 1.12, HALL_EAVE_Y)
    cv.band(r, 5.66, 5.94)
    cv.band(r, HALL_EAVE_Y - 0.5, HALL_EAVE_Y)
    cv.grime(r, 8)


def paint(s, st):
    p = {}
    wide = HALL_E - HALL_W
    p["front"] = r = ot.block(s, "hall front", wide, HALL_EAVE_Y, 22)
    front(r, lambda x: x - HALL_W, (-17.6, -13.2, 13.2, 17.6), (-17.6, -13.2, -6.0, 0.0, 6.0, 13.2, 17.6), DOORS)
    p["tracks"] = r = ot.block(s, "track side", wide, HALL_EAVE_Y, 22)
    front(r, lambda x: HALL_E - x, (-17.6, -6.0, 6.0, 17.6), (-17.6, -12.0, -6.0, 0.0, 6.0, 12.0, 17.6), ARCH)
    p["wing"] = r = ot.strip(s, "wing", 4.65, WING_EAVE_Y, 36)
    cv.brickwork(r, RED)
    cv.limestone(r.cut(0, 0, 4.65, 1.12, name="base"), 1.55, 0.55, "#c6bdaa")
    cv.window(r, 2.32, 1.65, 1.7, 2.2, 2, 0.6)
    cv.window(r, 2.32, 5.7, 1.7, 2.2, 2, 0.6)
    cv.band(r, 4.78, 5.02)
    cv.band(r, WING_EAVE_Y - 0.35, WING_EAVE_Y)
    cv.grime(r, 3)
    p["end"] = r = ot.block(s, "hall flank", HD, HALL_EAVE_Y, 14)
    cv.brickwork(r, RED)
    cv.arched(r, HD / 2, 9.6, 2.0, 2.4)
    cv.band(r, HALL_EAVE_Y - 0.5, HALL_EAVE_Y)
    p["gable"] = r = ot.block(s, "gable", 19.0, 4.6, 26)
    cv.limestone(r, 1.6, 0.6)
    r.fill("#8d8473", r.oval(9.5, 1.9, 1.35, 1.35))
    r.fill("#31505e", r.oval(9.5, 1.9, 1.1, 1.1))
    for dx, dy in ((0.0, 1.1), (1.1, 0.0), (0.78, 0.78), (-0.78, 0.78)):
        r.fill("#e5e0d4", r.line(9.5 - dx, 1.9 - dy, 9.5 + dx, 1.9 + dy, 0.09))
    p["slate"] = r = ot.strip(s, "slate", 8.0, 7.0, 36)
    op.shingles(r, "#414a55", row=0.32, tab=0.4)
    r.mottle(2.0, 2.0, 0.1, warm=False)
    p["lime"] = r = ot.strip(s, "cornice", 4.0, 0.44, 70)
    r.fill("#ded8ca")
    r.mottle(1.0, 0.2, 0.08)
    for k in range(10):
        r.shade(r.box(0.4 * k, 0, 0.4 * k + 0.16, 0.2), "#3a2c22", 0.4)
    r.shade(r.box(0, 0.2, 4.0, 0.26), "#4a4030", 0.45)
    p["sign"] = r = ot.block(s, "stone sign", 15.6, 1.1, 40)
    r.fill("#e5e0d4")
    r.fill("#efe9da", r.box(0.4, 0.13, 15.2, 0.97))
    r.raised(0.4, 0.13, 15.2, 0.97, 0.08, sunk=True)
    r.mottle(2.0, 0.6, 0.07)
    p["canopy"] = r = ot.strip(s, "canopy edge", 4.0, 0.46, 80)
    r.fill("#3a4248")
    r.fill("#cfa446", r.box(0, 0.32, 4.0, 0.46))
    for k in range(16):
        r.fill("#cfa446", r.oval(0.125 + 0.25 * k, 0.15, 0.05, 0.05))
    p["glass"] = r = ot.strip(s, "roof glass", 6.0, 3.0, 40)
    ot.glazing(r, 0.06, 0.06, 5.94, 2.94, 6, "#3a4248", lit=False)
    r.light(r.box(0, 0, 6, 3), "#a8c0cc", 0.35)
    p["iron"] = ot.flat(s, "iron", "#2c3238", 0.14)
    p["steel"] = ot.flat(s, "steel", "#4a545c", 0.14)
    p["stone"] = ot.flat(s, "stone", "#cfc7b4", 0.1, 64, 64, (2.0, 2.0))
    p["tower"] = r = ot.block(s, "clock tower", 6.4, 22.8, 24)
    cv.brickwork(r, RED)
    for y in (3.0, 7.6, 14.0):
        cv.arched(r, 3.2, y, 1.8, 2.4)
    for x in (0.31, 6.09):
        cv.pilaster(r, x, 0.62, 0, 22.8)
    for y in (12.8, 17.6, 22.6):
        cv.band(r, y - 0.19, min(22.8, y + 0.19))
    r.fill("#cfa446", r.oval(3.2, 20.1, 1.42, 1.42))
    r.fill("#f4efdc", r.oval(3.2, 20.1, 1.18, 1.18))
    for k in range(12):
        a = k * 3.14159 / 6
        r.fill("#22222a", r.line(3.2 + 0.92 * op.np.sin(a), 20.1 + 0.92 * op.np.cos(a), 3.2 + 1.1 * op.np.sin(a), 20.1 + 1.1 * op.np.cos(a), 0.08))
    r.fill("#22222a", r.line(3.2, 20.1, 2.62, 20.48, 0.13))
    r.fill("#22222a", r.line(3.2, 20.1, 3.9, 20.55, 0.08))
    op.glows(r, 2.2, 19.1, 4.2, 21.1)
    cv.grime(r, 5)
    p["shed"] = r = ot.strip(s, "shed roof", 8.0, 10.7, 24)
    r.fill("#4d565e")
    r.mottle(2.0, 2.0, 0.1, warm=False)
    for k in range(10):
        r.shade(r.box(0.8 * k, 0, 0.8 * k + 0.08, 10.7), "#141a20", 0.55)
        r.light(r.box(0.8 * k + 0.08, 0, 0.8 * k + 0.14, 10.7), "#c8d4dc", 0.35)
    for _ in range(14):
        r.drip(float(r.rng.uniform(0, 8)), float(r.rng.uniform(3, 10.7)), float(r.rng.uniform(1, 3)), 0.3, "#7a4a2a", 0.45)
    p["under"] = r = ot.strip(s, "shed boards", 8.0, 10.7, 20)
    r.fill("#8a8476")
    r.mottle(1.5, 1.5, 0.08)
    for k in range(27):
        r.shade(r.box(0, 0.4 * k, 8, 0.4 * k + 0.05), "#3a3428", 0.55)
    r.fill("#3a4248", r.box(3.8, 0, 4.2, 10.7))
    p["platform"] = r = ot.strip(s, "platform", 12.0, 22.0, 17)
    r.fill("#9a958a")
    r.mottle(1.6, 1.6, 0.11)
    for x in range(0, 12, 3):
        r.fill("#706c62", r.box(x, 0, x + 0.07, 22))
    for y in range(0, 22, 3):
        r.fill("#706c62", r.box(0, y, 12, y + 0.07))
    p["edge"] = r = ot.strip(s, "platform edge", 4.0, 0.48, 70)
    r.fill("#d8b23a")
    r.mottle(0.4, 0.2, 0.14)
    for k in range(16):
        r.fill("#8a6a1a", r.oval(0.125 + 0.25 * k, 0.24, 0.05, 0.05))

    p["floor"] = r = ot.block(s, "terrazzo", wide, HD, 17)
    r.fill("#cbc3b0")
    r.mottle(0.12, 0.12, 0.12)
    r.mottle(2.0, 2.0, 0.07)
    mx, mz = wide / 2, HD / 2
    r.fill("#6a4a40", r.box(mx - 17, mz - 5.8, mx + 17, mz + 5.8))
    r.fill("#cbc3b0", r.box(mx - 16.4, mz - 5.2, mx + 16.4, mz + 5.2))
    for k in range(8):
        a = k * 3.14159 / 4
        r.fill("#6a4a40", r.line(mx, mz, mx + 2.6 * op.np.sin(a), mz + 2.6 * op.np.cos(a), 0.5 if k % 2 == 0 else 0.25))
    r.fill("#c9a24a", r.oval(mx, mz, 0.7, 0.7))
    p["ceiling"] = r = ot.block(s, "ceiling", wide, HD, 14)
    r.fill("#e4dcc8")
    r.mottle(2.0, 2.0, 0.06)
    for x in range(2, 44, 4):
        for y in range(2, 18, 4):
            r.raised(x - 1.6, y - 1.6, x + 1.6, y + 1.6, 0.18, sunk=True)
    for x in range(10, 44, 12):
        r.light(r.oval(x, mz, 2.2, 2.2, 1.8), "#ffe9a8", 0.55)
        r.fill("#fff3c4", r.oval(x, mz, 0.5, 0.5))
    for name, long, u in (("in south", wide - 2 * T, lambda x: (HALL_E - T) - x), ("in north", wide - 2 * T, lambda x: x - (HALL_W + T)), ("in end", HD - 2 * T, None)):
        p[name] = r = ot.block(s, name, long, HALL_EAVE_Y - 0.45 - FLOOR_Y, 14)
        r.fill("#e2d6ba")
        r.mottle(2.0, 2.0, 0.07)
        cv.brickwork(r.cut(0, 0, long, 1.6, name="dado " + name), "#8a5038")
        r.fill("#ded8ca", r.box(0, 1.6, long, 1.8))
        if u:
            for x in (-17.6, -13.2, -6.0, 0.0, 6.0, 13.2, 17.6):
                cv.arched(r, u(x), 6.1, 2.4, 4.4, lit=False, day=True)
        if name == "in south":
            for x in (-17.6, -13.2, 13.2, 17.6):
                cv.arched(r, u(x), 1.3, 2.2, 3.0, lit=False, day=True)
        if name == "in end":
            cv.arched(r, long / 2, 6.1, 2.4, 4.4, lit=False, day=True)
            r.fill("#3a2a1c", r.box(long / 2 - 2.2, 2.2, long / 2 + 2.2, 4.8))           # the county map
            r.fill("#d8ceb0", r.box(long / 2 - 2.05, 2.35, long / 2 + 2.05, 4.65))
            for x0, y0, x1, y1 in ((-1.9, 0.3, 1.8, 1.7), (-1.0, 2.0, 0.6, 0.2), (-1.9, 1.5, 1.9, 1.2)):
                r.fill("#8c3a30", r.line(long / 2 + x0, 2.4 + y0, long / 2 + x1, 2.4 + y1, 0.07))
        ot.under(r, 0.4, 1.4)
    p["board"] = r = ot.block(s, "departures", 6.4, 2.2, 70)
    r.fill("#cfa446")
    r.fill("#1e2620", r.box(0.2, 0.16, 6.2, 2.04))
    for i, t in enumerate(("DEPARTURES", "CHICAGO  715  LATE", "ST LOUIS  940", "OMAHA  1205")):
        r.letters(t, 3.2, 1.66 - 0.45 * i, 0.3, "#f0ead0" if i else "#f8d060", thick=0.05, thin=0.04)
    p["oak"] = r = ot.strip(s, "oak", 4.2, 0.7, 60)
    r.fill("#6a4526")
    r.mottle(1.2, 0.1, 0.16)
    for k in range(1, 6):
        r.shade(r.box(0, 0.12 * k, 4.2, 0.12 * k + 0.012), "#2a1808", 0.55)
    p["ticket"] = r = ot.block(s, "ticket front", 10.6, 1.12, 40)
    r.fill("#6a4526")
    r.mottle(0.12, 0.9, 0.14)
    for k in range(10):
        r.raised(0.15 + 1.04 * k, 0.16, 1.05 + 1.04 * k, 0.92, 0.05, sunk=True)
    p["brass"] = ot.flat(s, "brass", "#cfa446", 0.12)
    p["trunk"] = r = ot.block(s, "trunk", 1.3, 0.7, 60)
    r.fill("#5a3a26")
    r.mottle(0.3, 0.2, 0.15)
    for x in (0.25, 1.0):
        r.fill("#2c2018", r.box(x, 0, x + 0.07, 0.7))
    r.fill("#d8c890", r.box(0.5, 0.25, 0.82, 0.5))
    r.fill("#a84a38", r.oval(0.95, 0.45, 0.1, 0.1))
    return p


def slope(t, r, pts, u, v):
    sh.shape(t, r, pts, [(0, 0), (u, 0), (u, v), (0, v)])


def headhouse(t, p, far):
    wide = HALL_E - HALL_W
    t.wall("south", S, HALL_W, HALL_E, 0, HALL_EAVE_Y, p["front"], [] if far else DOORS, Y0=0)
    t.wall("north", HEAD_N, HALL_W, HALL_E, 0, HALL_EAVE_Y, p["tracks"], [] if far else ARCH, Y0=0)
    for way, x in (("west", HALL_W), ("east", HALL_E)):
        t.face(way, HEAD_N, S, 0, HALL_EAVE_Y, x, p["end"], whole=True)
    if not far:
        t.box((0, HALL_EAVE_Y, HZ), (wide + 0.9, 0.44, HD + 0.9), p["lime"], sides="SNEWD", per={"D": p["stone"]})
    y0, y1 = HALL_EAVE_Y + 0.22, HALL_EAVE_Y + 5.3
    a, b = HEAD_N - 0.5, S + 0.5
    x = HALL_E + 0.4
    slope(t, p["slate"], [(-x, y0, b), (x, y0, b), (x, y1, HZ), (-x, y1, HZ)], 2 * x, 10.8)
    slope(t, p["slate"], [(x, y0, a), (-x, y0, a), (-x, y1, HZ), (x, y1, HZ)], 2 * x, 10.8)
    for side in (1, -1):
        sh.shape(t, p["end"], [(x * side, y0, HZ + (HD / 2 + 0.5) * side), (x * side, y0, HZ - (HD / 2 + 0.5) * side), (x * side, y1, HZ)], [(0, 9.0), (HD, 9.0), (HD / 2, 12.4)])
    gz0, gz1, top = S - 8.6, S + 0.6, HALL_EAVE_Y + 4.7
    sh.shape(t, p["gable"], [(-9.5, y0, gz1), (9.5, y0, gz1), (0, top, gz1)], [(0, 0), (19, 0), (9.5, 4.6)])
    slope(t, p["slate"], [(9.5, y0, gz1), (9.5, y0, gz0), (0, top, gz0), (0, top, gz1)], 9.2, 10.5)
    slope(t, p["slate"], [(-9.5, y0, gz0), (-9.5, y0, gz1), (0, top, gz1), (0, top, gz0)], 9.2, 10.5)
    # the string course and blank stone sign over the doors, the porte-cochere
    t.face("south", -7.8, 7.8, 4.7, 5.8, S + 0.18, p["sign"], whole=True, ground=False)
    canopy = {"D": p["glass"], "U": p["glass"]}
    t.box((0, 4.39, S + 1.6), (19.1, 0.46, 3.4), p["canopy"], sides="SU" if far else "SEWUD", per=canopy)
    for cx in (-8.8, -3.2, 3.2, 8.8):
        if not far:
            cv.post(t, cx, S + 2.95, FLOOR_Y, 4.2, 0.26, p["iron"])
            t.box((cx, FLOOR_Y + 0.36, S + 2.95), (0.48, 0.72, 0.48), p["stone"], sides="SNEWU")
    # the two wings
    for side, x0, x1 in ((-1, W, HALL_W), (1, HALL_E, E)):
        xm, ww = (x0 + x1) / 2, x1 - x0
        t.face("south", x0, x1, 0, WING_EAVE_Y, S, p["wing"])
        t.face("north", x0, x1, 0, WING_EAVE_Y, HEAD_N, p["wing"])
        t.face("west" if side < 0 else "east", HEAD_N, S, 0, WING_EAVE_Y, x0 if side < 0 else x1, p["wing"])
        if not far:
            t.box((xm, WING_EAVE_Y, HZ), (ww + 0.6, 0.38, HD + 0.6), p["lime"], sides="SNEW")
        lo = cv.ordered(cv.square(xm, HZ, ww + 0.6, HD + 0.8))
        hi = cv.ordered(cv.square(xm, HZ, ww - 6.0, 0.2))
        for i in range(4):
            a, b, c, d = lo[i], lo[(i + 1) % 4], hi[(i + 1) % 4], hi[i]
            L = max(abs(b[0] - a[0]), abs(b[1] - a[1]))
            sh.shape(t, p["slate"], [(a[0], WING_EAVE_Y + 0.19, a[1]), (b[0], WING_EAVE_Y + 0.19, b[1]), (c[0], 12.6, c[1]), (d[0], 12.6, d[1])],
                     [(0, 0), (L, 0), (L - 3.3, 9.0), (3.3, 9.0)])
        if not far:
            cv.fan(t, p["stone"], hi, 12.6)
        if not far:
            way = "west" if side < 0 else "east"
            t.face(way, 9.4, 12.6, FLOOR_Y, FLOOR_Y + 3.0, (x0 if side < 0 else x1) + 0.12 * side, p["oak"], whole=True)
    # the clock tower
    t.box((TX, 11.4, TZ), (6.4, 22.8, 6.4), p["tower"], sides="SNEW")
    if not far:
        t.box((TX, 22.6, TZ), (7.0, 0.38, 7.0), p["lime"], sides="SNEWUD", per={"U": p["stone"], "D": p["stone"]})
    lo = cv.ordered(cv.square(TX, TZ, 6.8, 6.8))
    for a, b in zip(lo, lo[1:] + lo[:1]):
        sh.shape(t, p["slate"], [(a[0], 22.8, a[1]), (b[0], 22.8, b[1]), (TX, 28.4, TZ)], [(0, 0), (6.8, 0), (3.4, 6.6)])
    if not far:
        sh.cap(t, p["brass"], TX, TZ, 0.34, 28.2, 6, peak=1.6)


def shed(t, p, far):
    half, eave, ridge = 41.8, EAVE + 0.38, 10.02
    for z, other in ((Z0, ZM), (HEAD_N, ZM)):
        way = 1 if z > ZM else -1
        pts = [(-half * way, eave, z), (half * way, eave, z), (half * way, ridge, ZM), (-half * way, ridge, ZM)]
        sh.shape(t, p["shed"], pts, [(0, 0), (83.6, 0), (83.6, 10.7), (0, 10.7)])
        if not far:
            sh.shape(t, p["under"], [(q[0], q[1] - 0.22, q[2]) for q in (pts[1], pts[0], pts[3], pts[2])], [(0, 0), (83.6, 0), (83.6, 10.7), (0, 10.7)], 0.72)
    t.box((0, 10.53, ZM), (76.0, 1.05, 4.2), p["glass"], sides="SN" if far else "SNEW")
    for side in (1, -1):
        pts = [(-38.5 * side, 11.05, ZM + 2.4 * side), (38.5 * side, 11.05, ZM + 2.4 * side), (38.5 * side, 11.95, ZM), (-38.5 * side, 11.95, ZM)]
        slope(t, p["shed"], pts, 77.0, 2.6)
    for cx in (-38.0, -25.5, -13.0, 0.0, 13.0, 25.5, 38.0):
        for cz in (-15.8, -6.2):
            if not far or cx in (-38.0, -13.0, 13.0, 38.0):
                cv.post(t, cx, cz, FLOOR_Y, EAVE, 0.34, p["steel"], sides="SNEW" if not far else "N")
            if not far:
                t.box((cx, FLOOR_Y + 0.3, cz), (0.56, 0.6, 0.56), p["stone"], sides="SNEWU")
        if not far:
            t.box((cx, EAVE + 0.12, ZM), (0.28, 0.32, 20.8), p["steel"], sides="EWD")
    for z in (Z0, -6.2):
        t.box((0, EAVE + 0.2, z), (83.6, 0.5, 0.3), p["steel"], sides="SN" if far else "SNEWD")


def inside(t, p):
    a, b, c, d = HALL_W + T, HALL_E - T, HEAD_N + T, S - T
    top = HALL_EAVE_Y - 0.45
    t.flat_up(a, b, c, d, FLOOR_Y + 0.04, p["floor"], whole=True)
    t.flat_up(a, b, c, d, top, p["ceiling"], down=True, whole=True)
    t.wall("north", d, a, b, FLOOR_Y, top, p["in south"], DOORS)
    t.wall("south", c, a, b, FLOOR_Y, top, p["in north"], ARCH)
    t.face("east", c, d, FLOOR_Y, top, a, p["in end"], whole=True)
    t.face("west", c, d, FLOOR_Y, top, b, p["in end"], whole=True)
    for tx in (-16.0, -8.0, 0.0, 8.0, 16.0):
        t.box((tx, top - 0.22, HZ), (0.34, 0.44, d - c), p["oak"], sides="EWD")
    for x, *_ in DOORS:
        for side in (-1, 1):
            t.box((x + side * 1.5, FLOOR_Y + 1.66, S - T - 0.72), (0.08, 3.3, 1.38), p["oak"], sides="EW")
    for bx in (-14.5, -8.5, 8.5, 14.5):
        for bz in (6.8, 11.2, 15.6):
            bench(t, p, bx, bz)
    x = HALL_W + 1.4
    t.box((x, FLOOR_Y + 0.56, 11.0), (1.2, 1.12, 10.6), p["ticket"], sides="SNEW", per={"S": p["oak"], "N": p["oak"]})
    t.box((x, FLOOR_Y + 1.16, 11.0), (1.36, 0.1, 10.8), p["stone"], sides="SNEWU")
    t.box((HALL_W + 1.94, FLOOR_Y + 2.3, 11.0), (0.1, 0.16, 10.6), p["brass"], sides="EWSNUD")
    for tz in (6.2, 8.6, 11.0, 13.4, 15.8):
        t.box((HALL_W + 1.94, FLOOR_Y + 1.74, tz), (0.08, 1.08, 0.08), p["brass"], sides="SNEW")
    t.face("south", -3.2, 3.2, 5.1, 7.3, HEAD_N + 0.66, p["board"], whole=True, ground=False)
    t.box((-18.6, FLOOR_Y + 0.35, 17.2), (1.3, 0.7, 0.7), p["trunk"], sides="SNEWU")


def bench(t, p, x, z):
    t.box((x, FLOOR_Y + 0.24, z), (4.2, 0.44, 1.36), p["oak"], sides="SNEWU")
    t.box((x, FLOOR_Y + 0.78, z), (4.2, 0.68, 0.16), p["oak"], sides="SNEWU")
    for ax in (-2.06, 2.06):
        t.box((x + ax, FLOOR_Y + 0.56, z), (0.1, 0.22, 1.38), p["iron"], sides="EWSNU")


def model(t, p, st, far):
    t.stretch = False
    t.flat_up(W, E, N, HEAD_N, FLOOR_Y, p["platform"], whole=far)
    if not far:
        t.flat_up(W, E, N + 0.21, N + 0.69, FLOOR_Y + 0.01, p["edge"])
    headhouse(t, p, far)
    shed(t, p, far)
    if far:
        return
    for way, z, holes in (("south", S, DOORS), ("north", HEAD_N, ARCH)):
        cv.reveals(t, way, z, T, holes, p["stone"])
    t.inside()
    inside(t, p)
    for bx in (-20.0, -6.5, 6.5, 20.0):                                          # the platform benches
        bench(t, p, bx, -6.2)


ot.build(__file__, "oxgate_union_station", {"": {"seed": 417}}, paint, model,
         "Oxgate's Union Station, painted: the brick headhouse with its gable and clock tower, three doors under the "
         "porte-cochere and a blank stone sign, the walkable waiting hall with benches, ticket counter and departures "
         "board, three open archways, and the steel train shed over the platform.")
