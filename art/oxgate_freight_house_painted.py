"""Oxgate's railroad freight house, painted: brick, plank doors, crates and slate are pictures.

Run with:  python3 art/build.py oxgate_freight_house_painted
Today's shape and solid (art/oxgate_freight_house.py). A car was unloaded this morning: chalk marks on the doors, hand
truck tracks on the dock, the scale by the agent's partition and his blank name board on the east end.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import oc_civic as cv
import oc_painter as op
import oc_shape as sh
import oc_trade as ot
from oxgate_freight_house import BE, BN, BS, BW, PLAT_Y, RIDGE_Y, T

LIME, DOOR, TIMBER = "#cfc7b7", "#4c5a4d", "#69492c"
DX = (-22.5, -15.0, -7.5, 0.0, 7.5, 15.0)
OPEN = (-15.0, 0.0, 15.0)
OFF = (21.5, 25.0)
TOP = 5.05                                        # the long walls run up to the roof
P = PLAT_Y
SIDE = [(x, 2.8, P, P + 2.7) for x in OPEN]
EAST = [(0.0, 1.15, P, P + 2.25)]
HW, HZ, EAVE, RIDGE = 30.25, 7.75, 3.88, RIDGE_Y
W_IN, E_IN = BW + T, BE - T


def plank_door(r, x0, x1, y0, y1, chalk=True):
    r.fill(DOOR, r.box(x0, y0, x1, y1))
    for k in range(int((x1 - x0) / 0.2) + 1):
        r.shade(r.box(x0 + 0.2 * k, y0, x0 + 0.2 * k + 0.025, y1), "#1c241c", 0.6)
    for y in (y0 + 0.12, (y0 + y1) / 2 - 0.05, y1 - 0.24):
        r.fill("#4e3520", r.box(x0, y, x1, y + 0.12))
    r.fill("#23343e", r.box((x0 + x1) / 2 - 0.9, y0 + 1.75, (x0 + x1) / 2 + 0.9, y0 + 2.45))
    r.fill(DOOR, r.box((x0 + x1) / 2 - 0.02, y0 + 1.75, (x0 + x1) / 2 + 0.02, y0 + 2.45))
    r.drip((x0 + x1) / 2 + 0.6, y1, 1.6, 0.12, "#7a4a2a", 0.4)
    if chalk:
        for k in range(3):
            r.fill("#d8d8c8", r.line(x0 + 0.35 + 0.16 * k, y0 + 1.1, x0 + 0.42 + 0.16 * k, y0 + 1.45, 0.025), 0.7)


def sash(r, x, y0, w, h, lit=True, day=False):
    r.fill(LIME, r.box(x - w / 2 - 0.12, y0 - 0.14, x + w / 2 + 0.12, y0 + h + 0.16))
    op.pane(r, x - w / 2, y0, x + w / 2, y0 + h, blind=0.35, seed_x=x, lights=lit and not day)
    if day:
        r.light(r.box(x - w / 2, y0, x + w / 2, y0 + h), "#dceaf2", 0.5)
    r.fill("#e8e0cf", r.box(x - w / 2, y0 + h / 2 - 0.03, x + w / 2, y0 + h / 2 + 0.03))
    r.fill("#e8e0cf", r.box(x - 0.025, y0, x + 0.025, y0 + h))


def side_wall(r, u, inside=False):
    """One long wall; u: metres along x to metres along the picture. The picture's foot is the dock."""
    if inside:
        r.fill("#9a5a46")
    cv.brickwork(r, "#8d4739" if not inside else "#94604e")
    for x in DX:
        a = u(x)
        r.fill("#4a4038", r.box(a - 1.58, 0, a + 1.58, 2.7))
        r.fill(LIME, r.box(a - 1.58, 2.71, a + 1.58, 2.93))
        if not inside:
            lo, hi = sorted((u(x - 1.55), u(x + 4.05)))
            r.fill("#282c30", r.box(lo, 2.9, hi, 2.98))
        if x not in OPEN:
            plank_door(r, a - 1.4, a + 1.4, 0, 2.7, not inside)
    for x in OFF:
        sash(r, u(x), 0.9, 1.35, 1.65, lit=not inside, day=inside)
    cv.grime(r, 14, 1.2, 0.35)
    ot.under(r, 0.55 if not inside else 0.4, 0.7)


def paint(s, st):
    p = {}
    wide, high = BE - BW, TOP - P
    p["truck"] = r = ot.block(s, "truck side", wide, high, 18, wide=1008)
    side_wall(r, lambda x: x - BW)
    p["rail"] = r = ot.block(s, "rail side", wide, high, 18, wide=1008)
    side_wall(r, lambda x: BE - x)
    p["in south"] = r = ot.block(s, "inside truck wall", wide - 2 * T, high, 18, wide=1000)
    side_wall(r, lambda x: E_IN - x, True)
    p["in north"] = r = ot.block(s, "inside rail wall", wide - 2 * T, high, 18, wide=1000)
    side_wall(r, lambda x: x - W_IN, True)
    p["slid"] = r = ot.block(s, "slid door", 2.78, 2.68, 60)
    plank_door(r, 0, 2.78, 0, 2.68)
    for name, u, holes in (("east", lambda z: BS - z, True), ("west", lambda z: z - BN, False)):
        p[name] = r = ot.block(s, name + " end", BS - BN, high, 44)
        cv.brickwork(r, "#8d4739")
        if holes:
            for z in (-2.8, 2.8):
                sash(r, u(z), 0.9, 1.25, 1.6)
            r.fill(LIME, r.box(u(0) - 0.72, 2.26, u(0) + 0.72, 2.45))
        cv.grime(r, 5, 1.2)
    p["board"] = r = ot.block(s, "name board", 5.38, 0.96, 60)
    r.fill("#4e3520")
    r.fill("#eee7d6", r.box(0.1, 0.08, 5.28, 0.88))
    r.raised(0.1, 0.08, 5.28, 0.88, 0.05, sunk=True)
    r.mottle(1.0, 0.3, 0.08)
    r.drip(4.3, 0.86, 0.7, 0.15, "#6a5a48", 0.45)
    p["gable"] = r = ot.block(s, "gable", BS - BN, RIDGE - TOP + 0.2, 40)
    cv.brickwork(r, "#8d4739")
    r.fill(LIME, r.oval(5.1, 1.15, 0.6, 0.6))
    r.fill("#1b1d1f", r.oval(5.1, 1.15, 0.46, 0.46))
    for k in range(5):
        r.fill("#69492c", r.box(4.68, 0.82 + 0.16 * k, 5.52, 0.9 + 0.16 * k) * r.oval(5.1, 1.15, 0.46, 0.46))
    p["slate"] = r = ot.strip(s, "slate", 10.0, 8.6, 30)
    op.shingles(r, "#424950", row=0.34, tab=0.46)
    r.mottle(2.4, 2.4, 0.12, warm=False)
    for _ in range(12):
        r.drip(float(r.rng.uniform(0, 10)), float(r.rng.uniform(3, 8.6)), float(r.rng.uniform(1, 3.5)), 0.3, "#6a5038", 0.35)
    p["boards"] = r = ot.strip(s, "roof boards", 10.0, 8.6, 22)
    r.fill("#76583a")
    r.mottle(2.0, 0.6, 0.12)
    for k in range(29):
        r.shade(r.box(0, 0.3 * k, 10, 0.3 * k + 0.045), "#1c1006", 0.5)
    for k in range(4):
        r.fill("#4e3520", r.box(2.5 * k, 0, 2.5 * k + 0.2, 8.6))
    p["fascia"] = r = ot.strip(s, "eave board", 6.0, 0.18, 100)
    r.fill("#2c3136")
    r.mottle(0.6, 0.1, 0.2)
    p["timber"] = r = ot.strip(s, "heavy timber", 4.0, 0.3, 80)
    r.fill("#4e3520")
    r.mottle(1.0, 0.08, 0.2)
    for y in (0.08, 0.19):
        r.shade(r.box(0, y, 4, y + 0.012), "#140a02", 0.6)
    p["dock face"] = r = ot.strip(s, "dock face", 6.0, P, 60)
    r.fill("#929088")
    r.mottle(1.5, 0.5, 0.12)
    r.mottle(0.2, 0.2, 0.08)
    for x in (2.0, 4.0):
        r.fill("#66645c", r.box(x, 0, x + 0.04, P))
    r.shade(1 - op.ramp(r.Y, 0.0, 0.45), "#4a3c28", 0.4)
    for x in (0.7, 3.1, 5.2):
        r.drip(x, P - 0.2, 0.6, 0.3, "#3a3428", 0.3)
    p["deck"] = r = ot.strip(s, "dock boards", 6.0, 2.4, 45)
    r.fill("#8a7f70")
    r.mottle(1.0, 1.0, 0.1)
    for k in range(30):
        r.shade(r.box(0.2 * k, 0, 0.2 * k + 0.025, 2.4), "#2a2014", 0.55)
    for y in (0.8, 1.35):
        r.shade(r.box(0, y, 6, y + 0.07), "#2a2420", 0.2)
    p["floor"] = r = ot.block(s, "plank floor", E_IN - W_IN, BS - BN - 2 * T, 18, wide=1000)
    r.fill("#6e5034")
    r.mottle(2.0, 0.3, 0.16)
    for k in range(48):
        r.shade(r.box(0, 0.2 * k, r.mw, 0.2 * k + 0.03), "#1e1208", 0.5)
    r.shade(r.box(0, 3.9, r.mw, 5.5), "#a89478", 0.18)
    for x in OPEN:
        r.shade(r.box(x - W_IN - 0.9, 0, x - W_IN + 0.9, r.mh), "#a89478", 0.2)
    sx = 17.2 - W_IN                                                              # the platform scale, let into the floor
    r.fill("#282c30", r.box(sx - 0.9, 1.0, sx + 0.9, 2.6))
    r.fill("#5a5e62", r.box(sx - 0.78, 1.12, sx + 0.78, 2.48))
    for k in range(6):
        r.shade(r.box(sx - 0.78, 1.25 + 0.2 * k, sx + 0.78, 1.29 + 0.2 * k), "#14181c", 0.5)
    for name, top in (("crate", "#a37b4b"), ("crate dark", "#7f5d35")):
        p[name] = r = ot.block(s, name, 2.0, 1.2, 60)
        r.fill(top)
        r.mottle(0.4, 0.1, 0.16)
        for y in (0.3, 0.6, 0.9):
            r.shade(r.box(0, y, 2, y + 0.025), "#2a1808", 0.6)
        for x in (0.0, 1.86):
            r.fill("#69492c", r.box(x, 0, x + 0.14, 1.2))
        r.fill("#69492c", r.line(0.14, 0.12, 1.86, 1.08, 0.13))
        r.fill("#69492c", r.box(0, 0, 2, 0.12))
        r.fill("#69492c", r.box(0, 1.08, 2, 1.2))
        r.fill("#e8e0cf", r.box(1.3, 0.72, 1.7, 0.98))
        r.fill("#8c3a30", r.oval(0.5, 0.8, 0.12, 0.12))
    p["partition"] = r = ot.block(s, "partition", BS - BN - 2 * T, 3.42, 40)
    r.fill("#76583a")
    r.mottle(0.2, 1.0, 0.14)
    for k in range(48):
        r.shade(r.box(0.2 * k, 0, 0.2 * k + 0.025, 3.42), "#1c1006", 0.5)
    r.fill("#eee7d6", r.box(1.3, 1.3, 2.5, 2.2))                                  # waybills on their nails
    for k in range(5):
        r.fill(("#f2ede0", "#e8d890", "#e8c4b0")[k % 3], r.box(1.38 + 0.21 * k, 1.5 + 0.05 * (k % 2), 1.55 + 0.21 * k, 1.95))
    r.fill("#23343e", r.box(6.2, 1.2, 7.8, 2.2))                                  # the agent's ticket window
    r.fill("#c9a03a", r.box(6.2, 1.16, 7.8, 1.24))
    for k in range(5):
        r.fill("#c9a03a", r.box(6.3 + 0.32 * k, 1.2, 6.34 + 0.32 * k, 2.2))
    p["brick"] = r = ot.strip(s, "chimney brick", 3.0, 3.8, 50)
    cv.brickwork(r, "#6b342a")
    r.shade(r.box(0, 3.0, 3, 3.8) * op.ramp(r.Y, 3.0, 3.8), "#14100c", 0.5)
    p["lime"] = ot.flat(s, "dressed", LIME, 0.12)
    return p


def dock(t, p, far):
    a, b = BW, BE
    for way, z in (("south", 7.5), ("north", -7.5)):
        t.face(way, a, b, 0, P, z, p["dock face"])
    t.face("west", -7.5, 7.5, 0, P, a, p["dock face"])
    t.face("east", -7.5, 7.5, 0, P, b, p["dock face"])
    for z0, z1 in ((-7.5, BN), (BS, 7.5)):
        t.flat_up(a, b, z0, z1, P + 0.02, p["deck"])
    if far:
        return
    for way, z, s in (("south", 7.63, 1), ("north", -7.63, -1)):
        t.face(way, a, b, P - 0.22, P + 0.03, z, p["timber"], ground=False)
        t.flat_up(a, b, min(z, z - s * 0.13), max(z, z - s * 0.13), P + 0.03, p["timber"])
    # the east landing and its steps to both sides
    t.flat_up(BE, BE + 2.0, BN, BS, P, p["dock face"], whole=True)
    t.face("east", BN, BS, 0, P, BE + 2.0, p["dock face"])
    for side in (1, -1):
        for k in range(6):
            h = P - k * 0.18
            z0 = side * (BS + k * 0.36)
            z1 = side * (BS + k * 0.36 + 0.36)
            x0, x1 = BE + 0.05, BE + 1.95
            t.flat_up(x0, x1, min(z0, z1), max(z0, z1), h, p["dock face"], whole=True)
            t.face("south" if side > 0 else "north", x0, x1, h - 0.18, h, z1, p["dock face"], whole=True, ground=False)
            t.face("east", min(z0, z1), max(z0, z1), 0, h, x1, p["dock face"])
    # the west landing and the hand truck ramp
    t.flat_up(BW - 2.0, BW, -5.1, 0.1, P, p["dock face"], whole=True)
    t.face("west", -5.1, 0.1, 0, P, BW - 2.0, p["dock face"])
    t.face("north", BW - 2.0, BW, 0, P, -5.1, p["dock face"], whole=True)
    x0, x1 = BW - 1.96, BW - 0.04
    sh.shape(t, p["deck"], [(x0, 0.02, 7.2), (x1, 0.02, 7.2), (x1, P, 0.1), (x0, P, 0.1)], [(0, 0), (1.9, 0), (1.9, 2.4), (0, 2.4)])
    sh.shape(t, p["dock face"], [(x0, 0, 0.1), (x0, 0, 7.2), (x0, 0.02, 7.2), (x0, P, 0.1)], [(0, 0), (7.1, 0), (7.1, 0.02), (0, P)])


def shed(t, p, far):
    for way, z, r in (("south", BS, "truck"), ("north", BN, "rail")):
        t.wall(way, z, BW, BE, P, TOP, p[r], [] if far else SIDE, Y0=P)
    t.wall("east", BE, BN, BS, P, TOP, p["east"], [] if far else EAST, Y0=P)
    t.face("west", BN, BS, P, TOP, BW, p["west"], whole=True)
    for way, x, a in (("east", BE, 1), ("west", BW, -1)):
        sh.shape(t, p["gable"], [(x, TOP, BS * a), (x, TOP, BN * a), (x, RIDGE, 0)], [(0, 0), (BS - BN, 0), ((BS - BN) / 2, RIDGE - TOP)])
    run = ((RIDGE - EAVE) ** 2 + HZ ** 2) ** 0.5
    uv = [(0, 0), (2 * HW, 0), (2 * HW, run), (0, run)]
    for a in (1, -1):
        sh.shape(t, p["slate"], [(-HW * a, EAVE + 0.18, HZ * a), (HW * a, EAVE + 0.18, HZ * a), (HW * a, RIDGE + 0.18, 0), (-HW * a, RIDGE + 0.18, 0)], uv)
        sh.shape(t, p["boards"], [(HW * a, EAVE, HZ * a), (-HW * a, EAVE, HZ * a), (-HW * a, RIDGE, 0), (HW * a, RIDGE, 0)], uv, 0.62)
        way = "south" if a > 0 else "north"
        t.face(way, -HW, HW, EAVE, EAVE + 0.18, HZ * a, p["fascia"], ground=False)
    # the roof's thickness at both ends
    for x, way in ((HW, 1), (-HW, -1)):
        for a in (1, -1):
            pts = [(x, EAVE, HZ * a), (x, RIDGE, 0), (x, RIDGE + 0.18, 0), (x, EAVE + 0.18, HZ * a)]
            if way * a < 0:
                pts = [(x, RIDGE, 0), (x, EAVE, HZ * a), (x, EAVE + 0.18, HZ * a), (x, RIDGE + 0.18, 0)]
            sh.shape(t, p["fascia"], pts, [(0, 0), (run, 0), (run, 0.18), (0, 0.18)])
    t.box((23.0, 7.2, -2.0), (0.96, 3.8, 0.96), p["brick"], sides="SNEW")
    t.box((23.0, 9.16, -2.0), (1.16, 0.18, 1.16), p["lime"], sides="SNEWU")
    if far:
        return
    for x in OPEN:                                                                # the doors slid aside on their rails
        t.face("south", x + 1.49, x + 4.27, P, P + 2.68, BS + 0.14, p["slid"], whole=True, ground=False)
        t.face("north", x + 1.49, x + 4.27, P, P + 2.68, BN - 0.14, p["slid"], whole=True, ground=False)
    for k in range(12):
        x = -27.5 + 5.0 * k
        for a in (1, -1):
            z0, z1 = BS * a, (BS + 2.25) * a
            cv.thin(t, p["timber"], [(x, 2.9, z0), (x, EAVE - 0.02, z1), (x, EAVE + 0.2, z1), (x, 3.2, z0)], [(0, 0), (2.4, 0), (2.4, 0.22), (0, 0.22)])
    t.face("east", -2.69, 2.69, 3.92, 4.88, BE + 0.14, p["board"], whole=True, ground=False)


def inside(t, p):
    a, b, c, d = W_IN, E_IN, BN + T, BS - T
    t.flat_up(a, b, c, d, P + 0.03, p["floor"], whole=True)
    t.wall("north", d, a, b, P, TOP, p["in south"], SIDE, Y0=P)
    t.wall("south", c, a, b, P, TOP, p["in north"], SIDE, Y0=P)
    t.face("east", c, d, P, TOP, a, p["west"], whole=True)
    t.wall("west", b, c, d, P, TOP, p["east"], EAST, Y0=P)
    for way, x, k in (("east", a, 1), ("west", b, -1)):                           # the gables from within
        sh.shape(t, p["gable"], [(x, TOP, d * k), (x, TOP, c * k), (x, RIDGE - 0.1, 0)], [(0, 0), (d - c, 0), ((d - c) / 2, RIDGE - TOP)])
    for x in (-20.0, -10.0, 0.0, 10.0, 19.0):
        t.box((x, 4.5, 0.0), (0.24, 0.3, d - c), p["timber"], sides="EWD")
        cv.thin(t, p["timber"], [(x, 4.6, -0.12), (x, 4.6, 0.12), (x, RIDGE - 0.1, 0.12), (x, RIDGE - 0.1, -0.12)], [(0, 0), (0.24, 0), (0.24, 0.3), (0, 0.3)])
    for side, x in (("west", 18.89), ("east", 19.11)):
        t.wall(side, x, c, d, P, 4.5, p["partition"], [(0.0, 1.6, P, P + 2.35)], Y0=P)
    for x, z in ((-22.5, 2.2), (-7.5, -2.2), (7.5, 2.2), (-7.5, 2.2)):
        t.box((x, P + 0.6, z), (2.0, 1.2, 1.8), p["crate"], sides="SNEWU")
        t.box((x + 0.1, P + 1.61, z), (1.35, 0.82, 1.35), p["crate dark"], sides="SNEWU")
    t.box((BE - T - 0.5, P + 1.11, 0.5), (0.94, 2.2, 0.06), p["slid"], sides="SNEWU")


def model(t, p, st, far):
    t.stretch = False
    dock(t, p, far)
    shed(t, p, far)
    if far:
        return
    for way, at in (("south", BS), ("north", BN)):
        cv.reveals(t, way, at, T, SIDE, p["lime"])
    cv.reveals(t, "east", BE, T, EAST, p["lime"])
    t.inside()
    inside(t, p)


ot.build(__file__, "oxgate_freight_house", {"": {"seed": 1903}}, paint, model,
         "Oxgate's railroad freight house, painted: the brick shed with sliding doors, three open each side, the two "
         "loading docks with their steps and ramp, the wide slate roof on timber braces, and the walkable plank floor "
         "with crates, the scale and the agent's partition.")
