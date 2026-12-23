"""Ostrander's truck wash, painted: one long drive-through bay for a whole rig, and the pay office on its side.

Run with:  python3 art/build.py oxgate_truck_wash_painted
New (the highway drawing's truck stop left the wash out for want of a model). The long way is east-west, for the drawing's
50 x 22 m box; front (+Z) is the office. Both ends are open 4.8 m wide and 5.1 m high, and nothing in the bay stands
inside that all the way through. The attendant's coffee, cap and receipt pad are on the office counter.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import oc_civic as cv
import oc_painter as op
import oc_shape as sh
import oc_trade as ot

L, HW, IN, EAVE, RIDGE, PORTAL, T = 16.0, 3.5, 3.2, 6.0, 6.8, 7.2, 0.3
OPEN, HEAD = 4.8, 5.1
HOLE = ((0.0, OPEN, 0.0, HEAD),)
OX0, OX1, OZ, OH = 4.0, 11.0, 8.5, 3.2
DOOR = ((6.0, 1.2, 0.0, 2.4),)
BRUSHES = [(x, z) for x in (-5.0, 3.0) for z in (-2.76, 2.76)]
BOLLARDS = [(x, z) for x in (-L - 0.5, L + 0.5) for z in (-2.95, 2.95)]
TANK, SHED = (-9.0, -5.1, 1.2, 3.8), (-5.5, -1.5, -5.8, -3.5, 2.8)
CREAM, RED, BLUE, STEEL, GALV = "#ddd6c4", "#a8332a", "#2d5a84", "#3b4147", "#a9b1b6"

boxes = [(-24.0, 24.0, -0.3, 0.04, -8.0, 10.0)]
for s_ in (-1, 1):
    boxes.append((-L, L, 0, EAVE, *sorted((s_ * IN, s_ * HW))))
    for x0, x1 in ((-L, -L + T), (L - T, L)):
        boxes.append((x0, x1, 0, PORTAL, *sorted((s_ * OPEN / 2, s_ * HW))))
boxes += [(-L, -L + T, HEAD, PORTAL, -OPEN / 2, OPEN / 2), (L - T, L, HEAD, PORTAL, -OPEN / 2, OPEN / 2),
          (-L, L, EAVE, EAVE + 0.4, -HW, HW)]
boxes += [(x - 0.36, x + 0.36, 0, 4.4, z - 0.36, z + 0.36) for x, z in BRUSHES]
boxes += [(x - 0.14, x + 0.14, 0, 1.1, z - 0.14, z + 0.14) for x, z in BOLLARDS]
boxes += [(OX0, OX0 + 0.25, 0, OH, HW, OZ), (OX1 - 0.25, OX1, 0, OH, HW, OZ), (OX0, 5.4, 0, OH, OZ - 0.25, OZ),
          (6.6, OX1, 0, OH, OZ - 0.25, OZ), (5.4, 6.6, 2.4, OH, OZ - 0.25, OZ), (OX0, OX1, OH - 0.2, OH, HW, OZ),
          (8.0, 10.75, 0, 1.1, 5.3, 6.0),
          (TANK[0] - 1.0, TANK[0] + 1.0, 0, TANK[3], TANK[1] - 1.0, TANK[1] + 1.0), (SHED[0], SHED[1], 0, SHED[4], SHED[2], SHED[3])]
sys.modules["its own walls"] = sh.own_solid("oxgate_truck_wash_painted", boxes)


def metal(r, colour=CREAM, rib=0.45):
    r.fill(colour)
    x = 0.0
    while x < r.mw:
        r.shade(r.box(x, 0, x + 0.07, r.mh), "#5a564c", 0.3)
        r.light(r.box(x + 0.09, 0, x + 0.16, r.mh), "#ffffff", 0.3)
        x += rib
    r.mottle(4.0, 2.0, 0.09)


def mud(r, high=1.6, amount=0.55):
    r.shade((1 - op.ramp(r.Y, 0.0, high)) * (0.35 + 0.65 * r.noise(0.8, 0.5)), "#5a4830", amount)


def rust(r, n, top):
    for _ in range(n):
        r.drip(float(r.rng.uniform(0.3, r.mw - 0.3)), float(r.rng.uniform(top * 0.5, top)), float(r.rng.uniform(0.6, 2.2)), float(r.rng.uniform(0.1, 0.3)), "#8a5230", 0.4)


def paint(s, st):
    p = {}
    p["side"] = r = ot.block(s, "side", 2 * L, EAVE, 30)
    metal(r)
    r.fill("#8f8a80", r.box(0, 0, r.mw, 1.0))
    for y in (0.25, 0.5, 0.75, 0.98):
        r.shade(r.box(0, y, r.mw, y + 0.03), "#3a362c", 0.5)
    r.fill(RED, r.box(0, 4.3, r.mw, 4.9))
    r.fill(BLUE, r.box(0, 4.0, r.mw, 4.2))
    for x in (2.5, 8.0, 13.5):                                                  # tall translucent panels
        r.fill("#5c666c", r.box(x - 0.07, 1.5, x + 1.87, 3.6))
        r.fill("#b9ccd0", r.box(x, 1.57, x + 1.8, 3.53))
        for k in range(1, 6):
            r.shade(r.box(x + 0.3 * k, 1.57, x + 0.3 * k + 0.04, 3.53), "#4a5a60", 0.45)
        r.shade(r.box(x, 1.57, x + 1.8, 2.3) * r.noise(0.3, 0.3), "#6a5a3a", 0.45)
    mud(r)
    rust(r, 16, EAVE)
    r.shade(r.box(0, EAVE - 0.25, r.mw, EAVE), "#2a241c", 0.45)
    p["portal"] = r = ot.block(s, "portal", 2 * HW, PORTAL, 48)
    metal(r)
    r.fill("#23282c", r.box(HW - OPEN / 2, 0, HW + OPEN / 2, HEAD))             # the opening, for far off (cut out near)
    for x0 in (HW - OPEN / 2 - 0.3, HW + OPEN / 2 + 0.02):
        r.fill("#e0b02c", r.box(x0, 0, x0 + 0.28, HEAD))
        for k in range(10):
            r.fill("#24221c", r.poly([(x0, 0.52 * k), (x0 + 0.28, 0.52 * k + 0.24), (x0 + 0.28, 0.52 * k + 0.48), (x0, 0.52 * k + 0.24)]))
    r.fill("#e0b02c", r.box(HW - OPEN / 2 - 0.3, HEAD, HW + OPEN / 2 + 0.3, HEAD + 0.22))
    r.fill(RED, r.box(0, 5.5, r.mw, 7.0))
    r.fill("#efe9da", r.box(0.7, 5.7, 6.3, 6.8))                                  # the blank board
    r.raised(0.7, 5.7, 6.3, 6.8, 0.07)
    r.fill(BLUE, r.box(0, 7.0, r.mw, PORTAL))
    r.fill("#1c2420", r.oval(0.35, 4.2, 0.14, 0.14))                              # red and green go lamps
    r.fill("#c8372c", r.oval(0.35, 4.55, 0.14, 0.14))
    r.fill("#3cc860", r.oval(0.35, 4.2, 0.11, 0.11))
    mud(r, 1.4)
    rust(r, 7, 5.4)
    p["roof"] = r = ot.block(s, "roof", 2 * L, 3.6, 16)
    metal(r, "#a2a8aa", 0.6)
    for x in (4.0, 13.0, 22.0):
        r.fill("#c6dade", r.box(x, 0.6, x + 2.4, 3.0), 0.85)
    r.shade(r.oval(27, 2.0, 3.0, 1.0, 0.8), "#6a4a30", 0.45)
    p["in side"] = r = ot.block(s, "bay wall", 2 * L, EAVE, 24)
    metal(r, "#c2c6c4")
    r.fill("#5f7f96", r.box(0, 0, r.mw, 2.4))
    for k in range(int(r.mw / 0.6)):
        r.shade(r.box(0.6 * k, 0, 0.6 * k + 0.03, 2.4), "#1c2c38", 0.4)
    r.fill("#e0b02c", r.box(0, 2.4, r.mw, 2.52))
    for x in (5.0, 16.0, 27.0):                                                  # hose reels and a brush on a hook
        r.fill("#24282c", r.oval(x, 1.9, 0.45, 0.45))
        r.fill("#c8372c", r.oval(x, 1.9, 0.16, 0.16))
        r.fill("#24282c", r.line(x + 0.4, 1.8, x + 0.9, 0.35, 0.07))
    for x in (2.5, 8.0, 13.5, 18.5, 24.0, 29.5):
        r.fill("#e8f4f4", r.box(x - 0.6, 3.5, x + 0.6, 3.75))
        r.light(r.oval(x, 3.6, 1.6, 1.0, 0.8), "#e8f8ff", 0.4)
    r.light((1 - op.ramp(r.Y, 0.4, 1.8)) * op.ramp(r.noise(0.3, 0.3), 0.6, 0.85), "#ffffff", 0.55)     # suds
    mud(r, 1.2, 0.35)
    rust(r, 18, EAVE)
    p["ceil"] = r = ot.block(s, "bay roof", 2 * L, 3.4, 12)
    r.fill("#8a9092")
    for k in range(17):
        r.shade(r.box(2.0 * k, 0, 2.0 * k + 0.18, 3.4), "#262c30", 0.55)
    r.mottle(2.0, 1.0, 0.1)
    p["slab"] = r = ot.block(s, "slab", 48.0, 18.0, 18)
    r.fill("#98958c")
    r.mottle(3.0, 2.5, 0.12)
    r.mottle(0.4, 0.4, 0.06)
    for x in range(4, 48, 4):
        r.shade(r.box(x, 0, x + 0.05, 18), "#46423a", 0.55)
    Z = lambda z: 10.0 - z                                                        # world z to the picture's y
    X = lambda x: x + 24.0
    r.shade(r.box(X(-19), Z(3.0), X(20), Z(-3.0), 0.8) * (0.5 + 0.5 * r.noise(2.0, 0.6)), "#3a4450", 0.45)     # wet
    for z in (1.0, -1.0):
        r.shade(r.box(X(-24), Z(z + 0.3), X(24), Z(z - 0.3), 0.15), "#1c1a16", 0.3)
    r.fill("#2a2e32", r.box(X(-13), Z(0.3), X(13), Z(-0.3)))                      # the drain
    for k in range(130):
        r.fill("#0e1012", r.box(X(-13) + 0.2 * k, Z(0.24), X(-13) + 0.2 * k + 0.08, Z(-0.24)))
    r.light(r.box(X(-8), Z(2.2), X(8), Z(-2.2), 1.0) * op.ramp(r.noise(0.35, 0.35), 0.66, 0.85), "#ffffff", 0.7)
    r.fill("#e8e6df", r.box(X(-20.6), Z(2.4), X(-20.2), Z(-2.4)))                  # the stop bar and arrows
    for x in (-22.8, 20.0):
        r.fill("#e8e6df", r.box(X(x), Z(0.15), X(x + 1.4), Z(-0.15)) + r.poly([(X(x + 1.2), Z(0.7)), (X(x + 2.4), Z(0.0)), (X(x + 1.2), Z(-0.7))]))
    r.shade(r.oval(X(-21), Z(1.5), 1.0, 0.7, 0.4), "#1c140c", 0.55)

    p["office"] = r = ot.block(s, "office front", OX1 - OX0, OH + 0.3, 56)
    metal(r)
    r.fill(RED, r.box(0, 2.65, r.mw, 3.25))
    r.fill("#efe9da", r.box(3.4, 2.72, 6.6, 3.18))
    r.raised(3.4, 2.72, 6.6, 3.18, 0.04)
    r.fill(STEEL, r.box(3.3, 0.9, 6.7, 2.35))
    for k in range(3):
        op.pane(r, 3.4 + 1.1 * k, 1.0, 4.44 + 1.1 * k, 2.25, seed_x=k * 2.0, lights=True)
    r.fill(STEEL, r.box(1.3, 0, 1.4, 2.5) + r.box(2.6, 0, 2.7, 2.5) + r.box(1.3, 2.4, 2.7, 2.5))
    r.fill("#e8c34c", r.box(0.35, 1.2, 1.0, 1.9))                                  # the price card
    for k in range(5):
        r.fill("#4a3a20", r.box(0.42, 1.3 + 0.11 * k, 0.93 - 0.1 * (k % 2), 1.34 + 0.11 * k))
    mud(r, 1.0, 0.4)
    p["office end"] = r = ot.block(s, "office end", OZ - HW, OH + 0.3, 48)
    metal(r)
    r.fill(RED, r.box(0, 2.65, r.mw, 3.25))
    r.fill("#24282c", r.oval(3.6, 1.6, 0.45, 0.45))
    r.fill("#c8a02c", r.oval(3.6, 1.6, 0.18, 0.18))
    r.fill("#24282c", r.line(3.9, 1.3, 4.4, 0.1, 0.07))
    r.fill(BLUE, r.box(0.8, 0.2, 2.0, 2.0))                                        # a drum of soap, painted on
    r.fill("#efe9da", r.box(0.95, 0.8, 1.85, 1.4))
    mud(r, 1.0, 0.45)
    p["cap"] = ot.flat(s, "cap", BLUE, 0.1)
    p["flat roof"] = r = ot.block(s, "office roof", 7.0, 5.0, 16)
    op.tar(r)
    r.fill("#9aa2a6", r.box(1.0, 1.2, 2.6, 2.6))

    def room(name, long):
        r = ot.block(s, name, long, 3.0, 48)
        r.fill("#c9b088")
        for k in range(int(long / 0.3) + 1):
            r.shade(r.box(0.3 * k, 0, 0.3 * k + 0.025, 3.0), "#4a3018", 0.45)
        r.mottle(1.2, 0.8, 0.1)
        r.shade(r.box(0, 2.5, long, 3.0) * op.ramp(r.Y, 2.5, 3.0), "#3a2a18", 0.45)
        r.shade((1 - op.ramp(r.Y, 0, 0.5)), "#3a2a18", 0.5)
        return r
    p["in back"] = r = room("office back", OX1 - OX0 - 0.5)
    r.fill("#c42f2a", r.box(0.4, 0, 1.5, 2.0))                                     # the drink machine
    r.fill("#1c2a34", r.box(0.52, 0.85, 1.12, 1.85))
    for i in range(4):
        for j in range(5):
            r.fill(("#e8e2d0", "#e8c04a", "#8fd0a0")[(i + j) % 3], r.box(0.57 + 0.13 * i, 0.93 + 0.18 * j, 0.65 + 0.13 * i, 1.06 + 0.18 * j))
    r.fill("#1c140c", r.box(1.2, 1.0, 1.38, 1.5))
    r.fill("#f4efdd", r.box(2.4, 1.3, 3.7, 2.3))                                    # the price list
    for k in range(7):
        r.fill("#4a4238", r.box(2.52, 1.42 + 0.12 * k, 3.3 - 0.15 * (k % 3), 1.46 + 0.12 * k))
    r.fill("#f4efdd", r.oval(5.4, 2.2, 0.26, 0.26))
    r.fill("#2a2420", r.line(5.4, 2.2, 5.4, 2.4, 0.03) + r.line(5.4, 2.2, 5.54, 2.14, 0.03))
    p["in end"] = r = room("office side", OZ - HW - 0.25)
    r.fill("#5a4632", r.box(0.8, 0.0, 3.4, 0.5))                                    # a bench and a route map
    r.fill("#6e553a", r.box(0.7, 0.45, 3.5, 0.6))
    r.fill("#d8e0c8", r.box(1.2, 1.2, 3.0, 2.3))
    for k, c in enumerate(("#c8372c", "#2d5a84", "#c8372c")):
        r.fill(c, r.line(1.3, 1.35 + 0.3 * k, 2.9, 1.6 + 0.25 * ((k + 1) % 3), 0.03))
    p["in front"] = r = room("office window", OX1 - OX0 - 0.5)
    ot.glazing(r, 0.35, 1.0, 3.55, 2.25, 3, STEEL, lit=False, day=True)
    p["lino"] = r = ot.block(s, "office floor", 6.5, 4.75, 32)
    r.fill("#8a8a72")
    r.blocks("#8a8a72", 0.3, 0.3, 0.012, "#3a3a2c", vary=0.1, offset=0.0)
    r.shade(r.oval(2.0, 1.0, 0.8, 1.4, 0.6), "#3a2a18", 0.45)
    p["in ceil"] = r = ot.block(s, "office ceiling", 6.5, 4.75, 24)
    r.fill("#d8d2c0")
    r.mottle(1.5, 1.5, 0.07)
    r.light(r.oval(3.2, 2.4, 1.6, 1.2, 0.8), "#ffe8b0", 0.5)
    r.fill("#fff6d4", r.box(2.4, 2.2, 4.0, 2.55))
    p["counter"] = r = ot.block(s, "counter", 2.75, 1.1, 60)
    r.fill("#7a5236")
    for k in range(3):
        r.raised(0.1 + 0.9 * k, 0.14, 0.85 + 0.9 * k, 0.9, 0.04, sunk=True)
    p["counter top"] = r = ot.block(s, "counter top", 2.75, 0.7, 72)
    r.fill("#4a5a62")
    r.mottle(0.5, 0.2, 0.1)
    r.fill("#f4f0e4", r.oval(0.35, 0.4, 0.09, 0.09))                                # his coffee, cap and receipt pad
    r.fill("#4a2a18", r.oval(0.35, 0.4, 0.06, 0.06))
    r.fill(RED, r.oval(0.95, 0.35, 0.16, 0.15) + r.box(0.95, 0.29, 1.22, 0.41))
    r.fill("#efe9da", r.box(1.5, 0.18, 1.85, 0.55))
    for k in range(4):
        r.fill("#4a4a52", r.box(1.55, 0.24 + 0.07 * k, 1.8, 0.26 + 0.07 * k))
    r.fill("#24282c", r.box(2.1, 0.15, 2.6, 0.55))
    r.fill("#8fd0a0", r.box(2.17, 0.4, 2.53, 0.5))

    p["brush"] = r = ot.block(s, "brush", 2.4, 4.4, 40)
    r.fill(BLUE)
    r.fill(RED, r.box(0, 1.7, 2.4, 2.8))
    for _ in range(420):
        x, y = float(r.rng.uniform(0, 2.3)), float(r.rng.uniform(0, 4.3))
        r.fill(("#8ab8d8", "#163050", "#e8e8e0")[int(r.rng.integers(3))], r.line(x, y, x + float(r.rng.uniform(0.04, 0.16)), y + float(r.rng.uniform(-0.05, 0.02)), 0.018), 0.65)
    mud(r, 1.4, 0.5)
    p["galv"] = r = ot.strip(s, "galvanised", 6.0, 0.4, 40)
    r.fill(GALV)
    r.mottle(0.8, 0.2, 0.14)
    for k in range(20):
        r.fill("#2a3238", r.oval(0.3 * k + 0.15, 0.1, 0.035, 0.035))
    p["steel"] = ot.flat(s, "steel", STEEL, 0.15)
    p["yellow"] = r = ot.block(s, "bollard", 0.28, 1.1, 80)
    r.fill("#e0b02c")
    r.fill("#24221c", r.box(0, 0.75, 0.28, 0.9))
    mud(r, 0.4, 0.6)
    p["tank"] = r = ot.strip(s, "tank", 7.5, TANK[3], 40)
    r.fill(GALV)
    for y in (0.2, 1.4, 2.6, 3.6):
        r.shade(r.box(0, y, 7.5, y + 0.08), "#3a4248", 0.6)
    r.mottle(0.8, 1.5, 0.12)
    rust(r, 9, TANK[3])
    p["tank top"] = ot.flat(s, "tank top", "#8a9298", 0.2)
    p["shed"] = r = ot.block(s, "pump shed", 4.0, 2.8, 40)
    metal(r, "#8f9a9c")
    r.fill(STEEL, r.box(0.4, 0, 1.4, 2.1))
    for k in range(6):
        r.fill("#22282c", r.box(2.2, 1.0 + 0.17 * k, 3.5, 1.07 + 0.17 * k))
    mud(r, 0.8, 0.5)
    return p


def model(t, p, st, far):
    t.stretch = True
    t.flat_up(-24.0, 24.0, -8.0, 10.0, 0.05, p["slab"], whole=True)
    for s_, way, back in ((1, "south", "north"), (-1, "north", "south")):
        t.face(way, -L, L, 0, EAVE, s_ * HW, p["side"])
        t.face(back, -L + T, L - T, 0, EAVE, s_ * IN, p["in side"])
        # the roof's two slopes, over and under
        a, b = (-L + T, L - T) if s_ > 0 else (L - T, -L + T)
        sh.shape(t, p["roof"], [(a, EAVE, s_ * HW), (b, EAVE, s_ * HW), (b, RIDGE, 0), (a, RIDGE, 0)], [(0, 0), (2 * L, 0), (2 * L, 3.6), (0, 3.6)])
        sh.shape(t, p["ceil"], [(b, EAVE + 0.02, s_ * IN), (a, EAVE + 0.02, s_ * IN), (a, RIDGE - 0.05, 0), (b, RIDGE - 0.05, 0)], [(0, 0), (2 * L, 0), (2 * L, 3.4), (0, 3.4)], 0.8)
    hole = () if far else HOLE
    for s_, way, back in ((1, "east", "west"), (-1, "west", "east")):
        t.wall(way, s_ * L, -HW, HW, 0, PORTAL, p["portal"], hole)
        t.wall(back, s_ * (L - T), -HW, HW, 0, PORTAL, p["portal"], hole)
        x0, x1 = sorted((s_ * L, s_ * (L - T)))
        if not far:
            cv.reveals(t, way, s_ * L, T, HOLE, p["yellow"])
            t.flat_up(x0, x1, -HW, HW, PORTAL, p["cap"], whole=True)
            for z_way, z in (("south", HW), ("north", -HW)):
                t.face(z_way, x0, x1, EAVE, PORTAL, z, p["cap"], whole=True, ground=False)
    # the office
    t.wall("south", OZ, OX0, OX1, 0, OH + 0.3, p["office"], () if far else DOOR)
    t.face("east", HW, OZ, 0, OH + 0.3, OX1, p["office end"], whole=True)
    t.face("west", HW, OZ, 0, OH + 0.3, OX0, p["office end"], whole=True)
    t.flat_up(OX0, OX1, HW, OZ, OH + 0.3 if far else OH + 0.05, p["flat roof"], whole=True)
    x, z, rad, high = TANK
    sh.round_wall(t, p["tank"], x, z, rad, 0, high, 5 if far else 8)
    sh.cap(t, p["tank top"], x, z, rad, high, 5 if far else 8, 0.4)
    x0, x1, z0, z1, h = SHED
    t.box(((x0 + x1) / 2, h / 2, (z0 + z1) / 2), (x1 - x0, h, z1 - z0), p["shed"], sides="NEWU", per={"U": p["flat roof"]})
    if far:
        return
    # the office parapet's back, the doorway, the door
    for way, a0, a1, at in (("north", OX0, OX1, OZ - 0.2), ("west", HW, OZ, OX1 - 0.2), ("east", HW, OZ, OX0 + 0.2), ("south", OX0, OX1, HW + 0.01)):
        t.face(way, a0, a1, OH + 0.05, OH + 0.3, at, p["cap"], whole=True, ground=False)
    for x0, x1, z0, z1 in ((OX0, OX1, OZ - 0.2, OZ), (OX0, OX0 + 0.2, HW, OZ - 0.2), (OX1 - 0.2, OX1, HW, OZ - 0.2)):
        t.flat_up(x0, x1, z0, z1, OH + 0.3, p["cap"], whole=True)
    cv.reveals(t, "south", OZ, 0.25, DOOR, p["steel"])
    # bay equipment: brushes, the gantries over them, the rinse arch and the blower, all clear of the way through
    for x, z in BRUSHES:
        sh.round_wall(t, p["brush"], x, z, 0.36, 0.15, 4.4, 8)
        sh.cap(t, p["steel"], x, z, 0.36, 4.4, 8, 0.15)
        t.box((x, 4.95, z), (0.14, 0.9, 0.14), p["steel"], sides="SNEW")
    for x in (-5.0, 3.0):
        t.box((x, 5.55, 0.0), (0.5, 0.3, 2 * IN), p["galv"], sides="EWD")
    t.box((11.0, 5.5, 0.0), (1.2, 0.55, 5.6), p["galv"], sides="EWD")
    for z in (-2.95, 2.95):
        t.box((-11.0, 2.8, z), (0.16, 5.6, 0.16), p["galv"], sides="SNEW")
    t.box((-11.0, 5.55, 0.0), (0.16, 0.16, 5.9), p["galv"], sides="EWD")
    for x, z in BOLLARDS:
        t.box((x, 0.55, z), (0.28, 1.1, 0.28), p["yellow"], sides="SNEWU")
    t.box((TANK[0], 3.3, -3.7), (0.18, 0.18, 1.2), p["galv"], sides="EWUD")
    t.box((-7.0, 0.9, -5.1), (1.9, 0.18, 0.18), p["galv"], sides="SNUD")

    t.inside()
    ix0, ix1, iz0, iz1 = OX0 + 0.25, OX1 - 0.25, HW + 0.01, OZ - 0.25
    t.flat_up(ix0, ix1, iz0, iz1, 0.06, p["lino"], whole=True)
    t.flat_up(ix0, ix1, iz0, iz1, OH - 0.2, p["in ceil"], down=True, whole=True)
    t.face("south", ix0, ix1, 0, 3.0, iz0, p["in back"], whole=True)
    t.face("east", iz0, iz1, 0, 3.0, ix0, p["in end"], whole=True)
    t.face("west", iz0, iz1, 0, 3.0, ix1, p["in end"], whole=True)
    t.wall("north", iz1, ix0, ix1, 0, 3.0, p["in front"], DOOR)
    t.box((9.375, 0.55, 5.65), (2.75, 1.1, 0.7), p["counter"], sides="SNWU", per={"U": p["counter top"]})
    t.box((5.42, 1.2, 7.66), (0.06, 2.35, 1.15), p["steel"], sides="EW")


ot.build(__file__, "its own walls", {"": {"seed": 868}}, paint, model,
         "Ostrander's truck wash: a 32 m drive-through bay open at both ends (4.8 x 5.1 m clear), side brushes, gantries and a "
         "drain, a walk-in pay office, a water tank and pump shed, a 48 x 18 m wet slab; blank boards.")
