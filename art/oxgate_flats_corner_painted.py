"""Bottom Road Grocery and Laundromat, painted: brick to the street, block to the alley, the stock and the wash in paint.

Run with:  python3 art/build.py oxgate_flats_corner_painted
Today's shape and solid (art/oxgate_flats_corner.py). A grocer and whoever minds the machines work here: apples and
cans in the window, a chalked price card, one washer mid-cycle and a basket of somebody's towels left on the table.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import oc_civic as cv
import oc_home_paint as hm
import oc_painter as op
import oc_trade as ot

X, Z, T = 6.0, 5.0, 0.30
FLOOR, CEIL, ROOF, PARA = 0.04, 3.60, 4.06, 4.60
DOORS = [(-4.30, 1.40, 0.0, 2.30), (1.60, 1.40, 0.0, 2.30)]
REAR = [(-4.40, 1.10, 0.0, 2.20)]
PASS = [(1.40, 1.20, FLOOR, 2.24)]
WASHERS = [-3.95 + 0.8 * i for i in range(6)]


def fronts(x):
    return x + X


def grocery(r, x0, y0, x1, y1):
    for k in range(3):
        y = y0 + 0.1 + 0.55 * k
        r.fill("#6a4c30", r.box(x0, y - 0.08, x1, y))
        a = x0 + 0.1
        while a < x1 - 0.2:
            c = hm.GOODS[int(r.rng.integers(4))]
            for i in range(3):
                r.fill(c, r.oval(a + 0.09 * i + 0.05, y + 0.09, 0.07, 0.07))
            r.fill(c, r.oval(a + 0.14, y + 0.19, 0.07, 0.07))
            a += 0.42
    r.fill("#f0e8cc", r.box(x0 + 0.25, y1 - 0.75, x0 + 1.0, y1 - 0.3))
    r.letters("EGGS", x0 + 0.62, y1 - 0.66, 0.26, "#8a3a30", thick=0.2, thin=0.14, serif=False)


def washhouse(r, x0, y0, x1, y1):
    a = x0 + 0.15
    while a < x1 - 0.7:
        r.fill("#c6ccd0", r.box(a, y0, a + 0.62, y0 + 0.95))
        r.fill("#2a3036", r.oval(a + 0.31, y0 + 0.45, 0.2, 0.2))
        r.fill("#6fb0b4", r.oval(a + 0.31, y0 + 0.45, 0.13, 0.13))
        r.fill("#c6ccd0", r.box(a, y0 + 1.02, a + 0.62, y0 + 1.6))
        r.fill("#2a3036", r.oval(a + 0.31, y0 + 1.3, 0.19, 0.19))
        a += 0.72


def paint(s, st):
    p = {}
    p["front"] = r = ot.block(s, "front", 2 * X, PARA, 72)
    cv.brickwork(r, "#9a5543")
    hm.shopfront(r, fronts(-1.80), 3.2, 0.65, 2.65, show=grocery)
    hm.shopfront(r, fronts(4.00), 3.0, 0.65, 2.65, show=washhouse)
    for d in DOORS:
        hm.doorframe(r, fronts(d[0]), 1.4, 2.3)
    r.shade(r.box(0, 2.35, 12, 2.9), "#201a16", 0.4)                             # under the canopy
    for x0, frame, ink, word in ((0.62, "#d6a336", "#6a4a12", ""), (6.12, "#2f788a", "#174450", "")):
        r.fill(frame, r.box(x0, 3.50, x0 + 5.26, 4.20))
        r.fill("#ece6d4", r.box(x0 + 0.13, 3.60, x0 + 5.13, 4.10))
        r.raised(x0 + 0.13, 3.60, x0 + 5.13, 4.10, 0.04, sunk=True)
        for k in range(5):
            r.drip(x0 + 0.5 + k * 1.05, 4.08, float(r.rng.uniform(0.15, 0.45)), 0.09, "#8a7a5a", 0.35)
    hm.old(r)
    p["east"] = r = ot.block(s, "east", 2 * Z, PARA, 60)
    cv.brickwork(r, "#9a5543")
    hm.shopfront(r, Z - 2.20, 2.8, 0.85, 2.65, show=washhouse)
    r.fill("#d8d2c0", r.box(6.4, 0.9, 8.6, 2.9), 0.28)                           # a painted-over handbill
    r.shade(r.noise(0.3, 0.3) * r.box(6.4, 0.9, 8.6, 2.9), "#8a3a30", 0.3)
    hm.old(r)
    p["west"] = r = ot.block(s, "west", 2 * Z, PARA, 40)
    hm.block_wall(r)
    r.fill("#8d8a80", r.box(1.2, 0.1, 4.4, 1.7), 0.6)                            # a patch where a sign came down
    r.drip(7.3, 4.5, 3.6, 0.5, "#5a5048", 0.45)
    hm.old(r, 1.4)
    p["back"] = r = ot.block(s, "back", 2 * X, PARA, 40)
    hm.block_wall(r)
    d = X + 4.40
    hm.doorframe(r, d, 1.1, 2.2, "#3c444c")
    r.fill("#5c636a", r.box(3.2, 1.6, 4.6, 2.3))                                 # a louvre and the meters
    for k in range(5):
        r.shade(r.box(3.25, 1.66 + 0.13 * k, 4.55, 1.71 + 0.13 * k), "#14161a", 0.7)
    for k in range(2):
        r.fill("#7c848a", r.box(6.0 + 0.55 * k, 1.1, 6.4 + 0.55 * k, 1.7))
        r.fill("#c8d4d8", r.oval(6.2 + 0.55 * k, 1.48, 0.12, 0.12))
        r.fill("#4a5056", r.box(6.18 + 0.55 * k, 0, 6.23 + 0.55 * k, 1.1))
    hm.old(r, 1.4, 9)

    p["roof"] = hm.tar(s, "roof", 11.4, 9.4)
    p["cope"] = hm.coping(s)
    p["canopy"] = r = ot.strip(s, "canopy", 6.0, 0.6, 40)
    r.fill("#3c444c")
    r.mottle(1.0, 0.3, 0.14)
    for k in range(12):
        r.shade(r.box(0.5 * k, 0, 0.5 * k + 0.04, 0.6), "#101418", 0.55)
    r.drip(1.7, 0.6, 0.6, 0.2, "#8a5a32", 0.5)
    r.drip(4.4, 0.6, 0.5, 0.14, "#8a5a32", 0.45)
    p["canopy_top"] = r = ot.block(s, "canopy top", 12.2, 1.1, 20)
    r.fill("#565e66")
    r.mottle(1.4, 0.5, 0.18)
    p["vent"] = hm.vent(s)
    p["metal"] = ot.flat(s, "metal", "#8b9298", 0.12)
    p["dark"] = ot.flat(s, "dark trim", "#2a2e33", 0.1)
    p["yellow"] = r = ot.strip(s, "bollard", 0.56, 0.92, 70)
    r.fill("#d4a62a")
    r.mottle(0.2, 0.3, 0.18)
    r.shade(r.box(0, 0, 0.56, 0.2), "#3a3020", 0.6)

    # indoors
    zlen, xlen = 2 * (Z - T), X - T
    for side in "gw":
        p[side + "front"] = r = ot.block(s, side + " in front", xlen, CEIL - FLOOR, 40)
        hm.wall_in(r, "#e6e1d3", None if side == "g" else "#5f98a0")
    for side, wx, ww, x0 in (("g", -1.80, 3.2, -X + T), ("w", 4.00, 3.0, 0.0)):
        r = p[side + "front"]
        c = (x0 + xlen) - wx                              # looking south, the wall runs from the east
        ot.glazing(r, c - ww / 2, 0.61, c + ww / 2, 2.61, 3, "#2a2e33", day=True)
    hm.poster(p["wfront"], 0.25, 1.5, 0.7, 0.9, "#efe6cc", "#2f788a")

    p["gwest"] = r = ot.block(s, "g west", zlen, CEIL - FLOOR, 36)
    hm.wall_in(r)
    hm.goods(r.cut(0.3, 0, 6.6, 2.3, name="stock"), 0.44)
    hm.poster(r, 7.2, 1.5, 0.8, 1.0)
    p["gback"] = r = ot.block(s, "g back", xlen, CEIL - FLOOR, 36)
    hm.wall_in(r)
    c = -4.40 - (-X + T)
    r.fill("#3c444c", r.box(c - 0.65, 0, c + 0.65, 2.26))
    r.letters("STOCK", c, 2.42, 0.2, "#4a4038", thick=0.2, thin=0.14, serif=False)
    p["gmid"] = r = ot.block(s, "g mid", zlen, CEIL - FLOOR, 30)
    hm.wall_in(r)
    hm.goods(r.cut(0.2, 0, 2.9, 1.9, name="stock2"), 0.46, colours=("#e6dcc0", "#b8392c", "#d9a13a", "#c9b890"))
    p["wmid"] = r = ot.block(s, "w mid", zlen, CEIL - FLOOR, 30)
    hm.wall_in(r, "#e6e1d3", "#5f98a0")
    for k in range(3):                                                          # the dryers
        a = 4.4 + 0.95 * k
        r.fill("#c2c8cc", r.box(a, 0, a + 0.9, 2.0))
        for y in (0.55, 1.5):
            r.fill("#3a4046", r.oval(a + 0.45, y, 0.34, 0.34))
            r.fill("#1e2428", r.oval(a + 0.45, y, 0.26, 0.26))
        r.shade(r.box(a, 0.98, a + 0.9, 1.04), "#30363a", 0.7)
    hm.poster(r, 7.6, 1.4, 0.9, 1.1, "#f0ead8", "#b8392c")
    p["weast"] = r = ot.block(s, "w east", zlen, CEIL - FLOOR, 30)
    hm.wall_in(r, "#e6e1d3", "#5f98a0")
    ot.glazing(r, (Z - T) + 2.2 - 1.4, 0.81, (Z - T) + 2.2 + 1.4, 2.61, 3, "#2a2e33", day=True)
    p["wback"] = r = ot.block(s, "w back", xlen, CEIL - FLOOR, 30)
    hm.wall_in(r, "#e6e1d3", "#5f98a0")
    r.fill("#f2efe4", r.oval(3.0, 2.6, 0.32, 0.32))
    r.fill("#2a2e33", r.line(3.0, 2.6, 3.0, 2.82, 0.04))
    r.fill("#2a2e33", r.line(3.0, 2.6, 3.14, 2.55, 0.04))
    hm.poster(r, 1.0, 1.5, 0.9, 0.8)

    p["gfloor"] = r = ot.block(s, "g floor", xlen, zlen, 30)
    hm.tiles(r, "#a89e88", "#93775e", 0.6)
    r.shade(r.oval(1.4, 5.5, 0.8, 3.0, 1.0), "#5a5040", 0.3)
    p["wfloor"] = r = ot.block(s, "w floor", xlen, zlen, 30)
    hm.tiles(r, "#c9c6ba", "#7fa8aa", 0.55)
    r.shade(r.oval(4.4, 4.0, 0.7, 3.4, 1.0), "#4a4a44", 0.3)
    lamps = [(x, z, 1.4, 0.24) for x in (2.7,) for z in (2.9, 6.5)]
    p["ceil"] = r = ot.block(s, "ceiling", xlen, zlen, 18)
    hm.ceiling(r, lamps=lamps)
    p["jamb"] = ot.flat(s, "jamb", "#3c444c", 0.12)
    p["wood"] = r = ot.strip(s, "wood", 2.0, 1.0, 60)
    r.fill("#7a5a3c")
    r.mottle(0.5, 0.08, 0.18)
    for k in range(1, 4):
        r.shade(r.box(0, 0.25 * k, 2, 0.25 * k + 0.02), "#2a1c10", 0.6)
    p["top"] = r = ot.block(s, "counter top", 1.8, 0.74, 60)
    r.fill("#cfc8b8")
    r.mottle(0.3, 0.3, 0.12)
    r.fill("#3a3f44", r.box(0.2, 0.15, 0.65, 0.55))
    r.fill("#9fc8a0", r.box(0.26, 0.4, 0.59, 0.5))
    r.fill("#e6dcc0", r.box(1.0, 0.2, 1.4, 0.45))
    p["aisle"] = r = ot.block(s, "aisle", 3.8, 1.48, 56)
    hm.goods(r, 0.45)
    p["aisle_top"] = r = ot.block(s, "aisle top", 0.76, 3.8, 30)
    r.fill("#8a6a48")
    for k in range(16):
        r.fill(hm.GOODS[k % 6], r.box(0.1 + 0.28 * (k % 2), 0.1 + 0.23 * k, 0.4 + 0.28 * (k % 2), 0.3 + 0.23 * k))
    p["cooler"] = r = ot.block(s, "cooler", 2.4, 2.04, 56)
    r.fill("#adb4ba")
    hm.goods(r.cut(0.12, 0.3, 2.28, 1.86, name="drinks"), 0.38, "#dce8e4", ("#b8392c", "#3f7a45", "#2f5f86", "#e8e4d0", "#d9a13a"))
    for x in (0.12, 0.84, 1.56, 2.24):
        r.fill("#7c848a", r.box(x, 0.3, x + 0.05, 1.86))
    r.light(r.box(0.12, 1.75, 2.28, 1.86), "#e8fff8", 0.8)
    p["crate"] = r = ot.block(s, "crate", 0.64, 0.6, 60)
    r.fill("#9e774c")
    for k in range(4):
        r.shade(r.box(0, 0.15 * k, 0.64, 0.15 * k + 0.03), "#3a2814", 0.7)
    r.fill("#8a3a30", r.box(0.18, 0.2, 0.46, 0.38))
    p["washer"] = r = ot.block(s, "washer", 0.72, 1.12, 72)
    r.fill("#c6ccd0")
    r.mottle(0.3, 0.5, 0.08)
    r.fill("#3a4046", r.box(0, 0.94, 0.72, 1.12))
    r.fill("#36c9c2", r.box(0.45, 0.98, 0.62, 1.07))
    r.fill("#8b9298", r.oval(0.36, 0.56, 0.27, 0.27))
    r.fill("#1e2830", r.oval(0.36, 0.56, 0.21, 0.21))
    r.fill("#7a9aa4", r.oval(0.33, 0.50, 0.14, 0.09))
    r.fill("#b8504a", r.oval(0.40, 0.48, 0.07, 0.05))
    p["table"] = r = ot.block(s, "folding table", 1.16, 2.48, 40)
    r.fill("#cfc8b8")
    r.mottle(0.4, 0.8, 0.1)
    r.fill("#6a4a30", r.oval(0.55, 1.7, 0.36, 0.42))                            # somebody's basket of towels
    r.fill("#d8d4c4", r.oval(0.5, 1.75, 0.27, 0.3))
    r.fill("#c8605a", r.oval(0.66, 1.6, 0.18, 0.2))
    r.fill("#5f98a0", r.box(0.25, 0.45, 0.85, 0.85))
    p["kiosk"] = r = ot.block(s, "kiosk", 0.96, 1.84, 60)
    r.fill("#42505c")
    r.mottle(0.4, 0.6, 0.1)
    r.fill("#36c9c2", r.box(0.22, 1.14, 0.74, 1.5))
    for k in range(3):
        r.fill("#0e3a3c", r.box(0.28, 1.2 + 0.09 * k, 0.62 - 0.1 * k, 1.24 + 0.09 * k))
    r.fill("#1e2428", r.box(0.34, 0.8, 0.62, 0.94))
    return p


def model(t, p, st, far):
    none = ()
    hm.outer(t, -X, X, -Z, Z, PARA, {"south": (p["front"], none if far else DOORS), "north": (p["back"], none if far else REAR),
                                     "east": (p["east"], none), "west": (p["west"], none)})
    if far:
        t.flat_up(-X, X, -Z, Z, ROOF, p["roof"], whole=True)
        for way, at, a, b in (("south", Z, -X, X), ("north", -Z, -X, X), ("east", X, -Z, Z), ("west", -X, -Z, Z)):
            t.face(way, a, b, PARA, PARA + 0.1, at, p["cope"])
    else:
        ot.parapet(t, p, -X, X, -Z, Z, ROOF, PARA + 0.1, T, p["roof"], p["cope"], p["cope"])
        for way, at, a, b in (("south", Z + 0.05, -X, X), ("north", -Z - 0.05, -X, X), ("east", X + 0.05, -Z, Z), ("west", -X - 0.05, -Z, Z)):
            t.face(way, a, b, PARA, PARA + 0.1, at, p["cope"])
    t.box((0.0, 2.95, Z + 0.55), (2 * X + 0.16, 0.18, 1.10), p["canopy"], sides="SUD" + "EW", per={"U": p["canopy_top"], "D": p["canopy_top"]})
    t.box((-2.40, ROOF + 0.425, -1.20), (1.80, 0.85, 1.30), p["vent"], sides="SNEWU", per={"U": p["metal"]})
    for vz in (-1.60, 0.40):
        t.box((4.40, ROOF + 0.36, vz), (0.52, 0.72, 0.52), p["metal"], sides="SNEW")
    if far:
        return
    for vz in (-1.60, 0.40):
        t.box((4.40, ROOF + 0.75, vz), (0.64, 0.08, 0.64), p["dark"], sides="SNEWUD")
    for bx in (5.80, 6.30):
        t.box((bx, 0.46, Z + 0.42), (0.14, 0.92, 0.14), p["yellow"], sides="SNEWU", per={"U": p["dark"]})

    t.inside()
    hi = CEIL - 0.0
    gf = [DOORS[0]]
    wf = [DOORS[1]]
    t.wall("north", Z - T, -X + T, 0.0, FLOOR, hi, p["gfront"], gf)
    t.wall("north", Z - T, 0.0, X - T, FLOOR, hi, p["wfront"], wf)
    t.wall("south", -Z + T, -X + T, 0.0, FLOOR, hi, p["gback"], REAR)
    t.wall("south", -Z + T, 0.0, X - T, FLOOR, hi, p["wback"])
    t.wall("east", -X + T, -Z + T, Z - T, FLOOR, hi, p["gwest"])
    t.wall("west", X - T, -Z + T, Z - T, FLOOR, hi, p["weast"])
    hm.partition(t, 0.0, -Z + T, Z - T, FLOOR, hi, 0.16, p["gmid"], p["wmid"], PASS, p["jamb"])
    cv.reveals(t, "south", Z, T, DOORS, p["jamb"], y_from=FLOOR)
    cv.reveals(t, "north", -Z, T, REAR, p["jamb"], y_from=FLOOR)
    t.flat_up(-X + T, 0.0, -Z + T, Z - T, FLOOR, p["gfloor"])
    t.flat_up(0.0, X - T, -Z + T, Z - T, FLOOR, p["wfloor"])
    for x0, x1 in ((-X + T, 0.0), (0.0, X - T)):
        t.flat_up(x0, x1, -Z + T, Z - T, CEIL, p["ceil"], down=True)
    y = FLOOR
    t.box((-4.72, y + 0.48, 2.35), (1.76, 0.96, 0.68), p["wood"], sides="SNEW")
    t.box((-4.72, y + 0.99, 2.35), (1.82, 0.06, 0.74), p["top"], sides="SNEWU")
    for gx in (-3.45, -1.55):
        t.box((gx, y + 0.74, -0.60), (0.76, 1.48, 3.80), p["aisle"], sides="SNEWU", per={"S": p["wood"], "N": p["wood"], "U": p["aisle_top"]})
    t.box((-1.80, y + 1.02, -4.28), (2.40, 2.04, 0.78), p["cooler"], sides="SEWU", per={"E": p["metal"], "W": p["metal"], "U": p["metal"]})
    for cy in (0.30, 0.90):
        t.box((-3.30, y + cy, -4.28), (0.62, 0.60, 0.62), p["crate"], sides="SEWU")
    for wz in WASHERS:
        t.box((5.22, y + 0.56, wz), (0.86, 1.12, 0.72), p["washer"], sides="SNWU", per={"S": p["metal"], "N": p["metal"], "U": p["metal"]})
    t.box((2.70, y + 0.44, 0.30), (1.10, 0.88, 2.40), p["wood"], sides="SNEW")
    t.box((2.70, y + 0.91, 0.30), (1.16, 0.06, 2.48), p["table"], sides="SNEWU")
    t.box((4.00, y + 0.42, 4.25), (2.00, 0.06, 0.44), p["wood"], sides="SNEWUD")
    for lx in (3.15, 4.85):
        t.box((lx, y + 0.21, 4.25), (0.08, 0.42, 0.40), p["dark"], sides="SNEW")
    t.box((0.48, y + 0.92, -3.50), (0.76, 1.84, 0.96), p["kiosk"], sides="SNEU", per={"S": p["metal"], "N": p["metal"], "U": p["metal"]})


ot.build(__file__, "oxgate_flats_corner", {"": {"seed": 641}}, paint, model,
         "Bottom Road grocery and laundromat, painted: brick to the street with two blank sign boards, block to the alley, "
         "both doors and the pass-through open, the stocked shop and the six washers walked in.")
