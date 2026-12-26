"""The 1964 Bottom Road coin laundromat, painted: turquoise fascia, awning, five exhaust stacks and the machines.

Run with:  python3 art/build.py oxgate_laundromat_painted
Today's shape and solid (art/oxgate_laundromat.py). The attendant has left the change machine lit, a sock is on the
floor, two baskets wait on the counter and one washer's door card says it is out of order.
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

HW, ZB, ZF, T = 7.20, -5.40, 4.80, 0.30
PARA, ROOF, CEIL, FLOOR = 4.45, 3.94, 3.65, 0.045
BRICK, TURQ, MUSTARD, CREAM, CHROME = "#9d634d", "#29858c", "#dba437", "#ece7d9", "#c3cacf"
DOOR = [(0.0, 1.80, 0.0, 2.33)]
REAR = [(-4.20, 1.40, 0.0, 2.24)]
STACKS = (-2.40, -1.25, -0.10, 1.05, 2.20)


def drums(r, x0, y0, x1, y1):
    a = x0 + 0.2
    while a < x1 - 0.75:
        r.fill(CHROME, r.box(a, y0, a + 0.7, y0 + 1.0))
        r.fill(TURQ, r.box(a, y0 + 0.82, a + 0.7, y0 + 0.97))
        r.fill(CREAM, r.oval(a + 0.35, y0 + 0.42, 0.26, 0.26))
        r.fill("#262c32", r.oval(a + 0.35, y0 + 0.42, 0.18, 0.18))
        a += 0.9
    r.fill("#f0e8cc", r.box(x0 + 0.4, y1 - 0.6, x0 + 2.2, y1 - 0.2))
    r.letters("OPEN", x0 + 1.3, y1 - 0.52, 0.26, "#b8392c", thick=0.2, thin=0.14, serif=False)


def louvre(r, x0, y0, x1, y1):
    r.fill("#464d54", r.box(x0, y0, x1, y1))
    y = y0 + 0.1
    while y < y1 - 0.06:
        r.shade(r.box(x0 + 0.08, y, x1 - 0.08, y + 0.05), "#14161a", 0.75)
        y += 0.14


def paint(s, st):
    p = {}
    p["front"] = r = ot.block(s, "front", 2 * HW, PARA, 64)
    cv.brickwork(r, BRICK)
    for x in (HW - 3.675, HW + 3.675):
        hm.shopfront(r, x, 5.48, 0.72, 2.90, 3, CHROME, CREAM, show=drums)
    for x in (0.75, HW + 0.9):
        r.fill(TURQ, r.box(x, 0, x + 5.55, 0.68))
        for k in range(14):
            r.shade(r.box(x + 0.4 * k, 0, x + 0.4 * k + 0.03, 0.68), "#0e3438", 0.5)
    ot.glazing(r, HW - 0.9, 2.44, HW + 0.9, 2.86, 3, CHROME, False)
    r.shade(r.box(0, 2.55, 2 * HW, 2.90), "#201a16", 0.35)
    r.fill(TURQ, r.box(0, 3.00, 2 * HW, PARA))
    r.mottle(2.0, 0.7, 0.07)
    r.fill(MUSTARD, r.box(0, 3.11, 2 * HW, 3.25))
    r.fill(MUSTARD, r.box(0, 4.27, 2 * HW, 4.37))
    r.fill(CHROME, r.box(HW - 4.71, 3.33, HW + 4.71, 4.20))
    r.fill("#f5f1e6", r.box(HW - 4.60, 3.40, HW + 4.60, 4.13))
    r.raised(HW - 4.60, 3.40, HW + 4.60, 4.13, 0.05, sunk=True)
    for k in range(7):
        r.drip(HW - 4.2 + 1.4 * k, 4.12, float(r.rng.uniform(0.2, 0.6)), 0.1, "#8a7a5a", 0.3)
    hm.old(r, 0.8, 8)

    p["east"] = r = ot.block(s, "east", ZF - ZB, 4.33, 48)
    cv.brickwork(r, BRICK)
    for cz in (-2.20, 0.80):
        u = ZF - cz
        r.fill(CREAM, r.box(u - 1.28, 2.46, u + 1.28, 3.44))
        ot.glazing(r, u - 1.2, 2.56, u + 1.2, 3.34, 4, CHROME)
        r.drip(u - 1.1, 2.46, 1.5, 0.2, "#4a3a30", 0.4)
    hm.old(r, 1.3, 7)
    p["west"] = r = ot.block(s, "west", ZF - ZB, 4.33, 44)
    cv.brickwork(r, BRICK)
    r.fill("#d8cdb4", r.box(2.6, 1.1, 7.4, 2.7), 0.45)                           # an old painted panel, worn
    r.shade(r.noise(0.3, 0.3) * r.box(2.6, 1.1, 7.4, 2.7), "#7a4a3a", 0.35)
    hm.old(r, 1.3, 7)
    p["back"] = r = ot.block(s, "back", 2 * HW, 4.33, 44)
    cv.brickwork(r, "#94594a")
    d = HW + 4.20
    hm.doorframe(r, d, 1.4, 2.24, "#464d54")
    r.light(r.oval(HW - 0.1, 4.2, 3.4, 1.4, 1.2), "#e8ddd0", 0.25)               # lint and steam on the brick
    for x in (1.0, 12.2):
        r.fill("#7c848a", r.box(x, 0.9, x + 0.5, 1.6))
    hm.old(r, 1.4, 9)

    p["roof"] = hm.tar(s, "roof", 13.8, 9.6)
    p["cope"] = hm.coping(s, CREAM)
    p["turq"] = r = ot.strip(s, "turquoise", 4.0, 1.5, 36)
    r.fill(TURQ)
    r.mottle(0.9, 0.7, 0.12)
    r.drip(1.3, 1.5, 1.2, 0.2, "#8a5a32", 0.4)
    p["awning"] = r = ot.strip(s, "awning", 4.0, 1.36, 36)
    r.fill(CHROME)
    r.mottle(1.0, 0.5, 0.1)
    for k in range(10):
        r.shade(r.box(0.4 * k, 0, 0.4 * k + 0.04, 1.36), "#3a4046", 0.55)
    r.drip(2.6, 1.36, 1.1, 0.25, "#8a5a32", 0.4)
    p["soffit"] = r = ot.block(s, "soffit", 14.2, 1.36, 20)
    r.fill("#aab0b4")
    for x in (2.7, 7.1, 11.5):
        r.light(r.oval(x, 0.68, 2.2, 0.5, 0.4), "#fff0c0", 0.6)
        r.fill("#fbf0be", r.box(x - 1.7, 0.58, x + 1.7, 0.78))
        op.glows(r, x - 1.7, 0.58, x + 1.7, 0.78)
    p["blade"] = r = ot.block(s, "blade", 1.14, 1.78, 60)
    r.fill(MUSTARD)
    r.fill(TURQ, r.box(0.06, 0.06, 1.08, 1.72))
    r.fill("#f5f1e6", r.box(0.11, 0.11, 1.03, 1.67))
    r.raised(0.11, 0.11, 1.03, 1.67, 0.04, sunk=True)
    r.drip(0.3, 1.66, 0.7, 0.1, "#8a6a4a", 0.35)
    p["steel"] = ot.flat(s, "steel", "#464d54", 0.14)
    p["duct"] = r = ot.strip(s, "duct", 0.8, 4.2, 40)
    r.fill(CHROME)
    r.mottle(0.2, 0.9, 0.14)
    for k in range(8):
        r.shade(r.box(0, 0.55 * k, 0.8, 0.55 * k + 0.05), "#3a4046", 0.55)
    r.shade(r.box(0.55, 0, 0.8, 4.2), "#5a6066", 0.3)
    p["hole"] = ot.flat(s, "hole", "#262c32", 0.1)
    p["vent"] = hm.vent(s, "makeup air", "#70787e", 3.4, 1.12)
    p["bumpout"] = r = ot.block(s, "closet", 3.6, 2.9, 40)
    cv.brickwork(r, "#94594a")
    louvre(r, 0.9, 1.3, 2.7, 2.25)
    hm.old(r, 0.9, 2)
    p["concrete"] = r = ot.strip(s, "concrete", 4.0, 1.44, 30)
    r.fill("#9a9890")
    r.mottle(0.6, 0.5, 0.16)
    for k in range(3):
        r.shade(r.box(1.33 * k, 0, 1.33 * k + 0.04, 1.44), "#3a382f", 0.6)

    # indoors
    xl, zl, hi = 2 * (HW - T), ZF - ZB - 2 * T, CEIL - FLOOR
    p["ifront"] = r = ot.block(s, "in front", xl, hi, 30)
    hm.wall_in(r, "#ece7d9", TURQ, 0.68)
    for c in (xl / 2 - 3.675, xl / 2 + 3.675):
        ot.glazing(r, c - 2.74, 0.68, c + 2.74, 2.86, 3, CHROME, day=True)
    p["iback"] = r = ot.block(s, "in back", xl, hi, 30)
    hm.wall_in(r, "#ece7d9", TURQ, 0.9)
    r.fill("#f2efe4", r.oval(xl / 2 + 0.6, 2.75, 0.36, 0.36))
    r.line(xl / 2 + 0.6, 2.75, xl / 2 + 0.6, 3.0, 0.05)
    hm.poster(r, 8.3, 1.4, 1.0, 1.2, "#f0ead8", "#d85f3c")
    hm.poster(r, 10.0, 1.6, 0.8, 0.9, "#efe6cc", TURQ)
    p["iwest"] = r = ot.block(s, "in west", zl, hi, 32)
    hm.wall_in(r, "#ece7d9", TURQ, 0.9)
    hm.poster(r, 8.0, 1.5, 0.8, 1.0, "#f0ead8", "#d85f3c")
    p["ieast"] = r = ot.block(s, "in east", zl, hi, 36)
    hm.wall_in(r, "#ece7d9", TURQ, 0.9)
    for cz in (-2.20, 0.80):
        u = cz - (ZB + T)
        ot.glazing(r, u - 1.2, 2.52, u + 1.2, 3.30, 4, CHROME, day=True)
    u = 2.15 - (ZB + T)
    r.fill(TURQ, r.box(u - 0.86, 2.02, u + 0.86, 2.94))
    r.fill("#f5f1e6", r.box(u - 0.8, 2.08, u + 0.8, 2.88))
    p["floor"] = r = ot.block(s, "floor", xl, zl, 30)
    hm.tiles(r, "#e2ddd0", None, 0.42, "#a8a294")
    for ax in (-3.30, 3.30):
        r.fill("#76a8ab", r.box(ax + xl / 2 - 0.28, 0.6, ax + xl / 2 + 0.28, 9.4), 0.85)
    r.shade(r.oval(xl / 2, 5.0, 2.4, 3.6, 1.2), "#6a6250", 0.14)
    r.fill("#d85f3c", r.line(8.9, 3.2, 9.15, 3.35, 0.09))                        # one sock
    p["ceil"] = r = ot.block(s, "ceiling", xl, zl, 18)
    hm.ceiling(r, lamps=[(x + xl / 2, zl / 2 - z + 0.3, 0.45, 1.8) for x in (-3.3, 3.3) for z in (-3.1, -0.3, 2.5)])
    p["jamb"] = ot.flat(s, "jamb", CHROME, 0.1)
    p["door"] = r = ot.block(s, "door leaf", 1.02, 2.28, 50)
    r.fill(CHROME)
    ot.glazing(r, 0.12, 0.3, 0.9, 2.1, 1, "#8a9298", False, day=True)
    r.fill("#464d54", r.box(0.1, 1.1, 0.92, 1.18))
    p["washers"] = r = ot.block(s, "washers", 4.2, 1.0, 72)
    r.fill(CHROME)
    r.mottle(0.6, 0.5, 0.08)
    r.fill(TURQ, r.box(0, 0.82, 4.2, 0.98))
    for i in range(4):
        x = 0.15 + 1.03 * i
        r.shade(r.box(x - 0.1, 0, x - 0.04, 1.0), "#2a3036", 0.8)
        r.fill(CREAM, r.oval(x + 0.36, 0.42, 0.27, 0.27))
        r.fill("#262c32", r.oval(x + 0.36, 0.42, 0.2, 0.2))
        r.fill("#5a7a88", r.oval(x + 0.30, 0.47, 0.09, 0.06))
        r.fill("#e8e4d4", r.box(x + 0.55, 0.85, x + 0.68, 0.95))
    r.fill("#f2e6b0", r.box(2.36, 0.56, 2.72, 0.76))                             # out of order
    r.fill("#8a3a30", r.line(2.4, 0.66, 2.68, 0.66, 0.03))
    p["chase"] = r = ot.strip(s, "chase", 4.2, 0.3, 40)
    r.fill(TURQ)
    r.mottle(0.5, 0.2, 0.12)
    p["washer_top"] = r = ot.block(s, "washer top", 1.84, 4.2, 30)
    r.fill("#b8c0c4")
    r.mottle(0.5, 0.5, 0.1)
    r.fill(TURQ, r.box(0.75, 0, 1.09, 4.2))
    for i in range(1, 4):
        r.shade(r.box(0, 1.03 * i, 1.84, 1.03 * i + 0.05), "#2a3036", 0.7)
    r.fill("#dba437", r.box(0.2, 2.4, 0.55, 2.85))
    p["dryers"] = r = ot.block(s, "dryers", 6.42, 2.2, 64)
    r.fill(CREAM)
    for i in range(6):
        x = 0.01 + 1.07 * i
        r.shade(r.box(x, 0, x + 0.06, 2.2), "#4a4438", 0.7)
        for y in (0.64, 1.62):
            r.fill(CHROME, r.oval(x + 0.53, y, 0.37, 0.37))
            r.fill("#262c32", r.oval(x + 0.53, y, 0.27, 0.27))
            r.light(r.oval(x + 0.43, y + 0.1, 0.08, 0.05), "#cfe6e6", 0.5)
        r.fill(TURQ, r.box(x + 0.1, 1.04, x + 0.98, 1.22))
        r.fill("#e8d27a", r.box(x + 0.7, 1.08, x + 0.85, 1.18))
    p["soffit_in"] = r = ot.strip(s, "soffit in", 6.9, 1.48, 30)
    r.fill(TURQ)
    r.mottle(1.2, 0.5, 0.12)
    r.fill(MUSTARD, r.box(0, 0.12, 6.9, 0.24))
    p["cream"] = ot.flat(s, "cream", CREAM, 0.08)
    p["counter"] = r = ot.block(s, "counter", 0.96, 4.8, 36)
    r.fill(CREAM)
    r.mottle(0.3, 0.8, 0.1)
    r.fill("#5f8aa0", r.box(0.2, 0.4, 0.7, 1.0))
    r.fill("#d85f3c", r.box(0.25, 3.6, 0.75, 4.1))
    for name, c in (("basket_m", MUSTARD), ("basket_c", "#d85f3c")):
        p[name] = r = ot.block(s, name, 0.64, 0.36, 70)
        r.fill(c)
        for k in range(6):
            r.shade(r.box(0.04 + 0.11 * k, 0.06, 0.09 + 0.11 * k, 0.24), "#4a2a18", 0.6)
    p["towels"] = r = ot.block(s, "towels", 0.5, 0.66, 50)
    r.fill(CREAM)
    r.fill("#5f8aa0", r.oval(0.2, 0.22, 0.18, 0.2))
    r.fill("#c8605a", r.oval(0.3, 0.46, 0.17, 0.15))
    p["soap"] = r = ot.block(s, "soap", 0.72, 1.1, 60)
    r.fill(TURQ)
    for i in range(3):
        for j in range(3):
            r.fill(hm.GOODS[(i + j) % 6], r.box(0.08 + 0.2 * i, 0.4 + 0.2 * j, 0.24 + 0.2 * i, 0.56 + 0.2 * j))
    r.fill("#262c32", r.box(0.12, 0.12, 0.6, 0.26))
    p["changer"] = r = ot.block(s, "changer", 0.58, 0.86, 60)
    r.fill(MUSTARD)
    r.fill("#262c32", r.box(0.1, 0.55, 0.48, 0.75))
    r.letters("CHANGE", 0.29, 0.6, 0.1, "#e8d27a", thick=0.22, thin=0.18, serif=False)
    r.fill(CHROME, r.box(0.18, 0.18, 0.4, 0.34))
    p["bench"] = r = ot.strip(s, "bench", 2.7, 0.62, 45)
    r.fill("#d85f3c")
    r.mottle(0.3, 0.2, 0.12)
    for k in range(1, 4):
        r.shade(r.box(0.675 * k, 0, 0.675 * k + 0.03, 0.62), "#4a1c10", 0.6)
    p["wire"] = r = ot.block(s, "cart", 0.84, 0.42, 60)
    r.fill("#6a7076")
    for k in range(8):
        r.fill(CHROME, r.box(0.02 + 0.11 * k, 0, 0.05 + 0.11 * k, 0.42))
    r.fill(CHROME, r.box(0, 0.36, 0.84, 0.42))
    return p


def model(t, p, st, far):
    none = ()
    t.wall("south", ZF, -HW, HW, 0, PARA, p["front"], none if far else DOOR)
    t.wall("north", ZB, -HW, HW, 0, 4.33, p["back"], none if far else REAR)
    t.wall("east", HW, ZB, ZF, 0, 4.33, p["east"])
    t.wall("west", -HW, ZB, ZF, 0, 4.33, p["west"])
    # the fascia's parapet above the side walls, its back and top
    t.face("north", -HW, HW, ROOF, PARA, ZF - T, p["turq"], ground=False)
    for way, at in (("east", HW), ("west", -HW)):
        t.face(way, ZF - T, ZF, 4.33, PARA, at, p["cope"], ground=False, whole=True)
    t.flat_up(-HW - 0.08, HW + 0.08, ZF - T - 0.08, ZF + 0.08, PARA + 0.09, p["cope"])
    t.face("south", -HW - 0.08, HW + 0.08, PARA - 0.03, PARA + 0.09, ZF + 0.08, p["cope"], ground=False)
    if far:
        t.flat_up(-HW, HW, ZB, ZF - T, ROOF, p["roof"], whole=True)
    else:
        a, b, c = -HW + T, HW - T, ZB + T
        t.flat_up(a, b, c, ZF - T, ROOF, p["roof"], whole=True)
        for way, at, lo, hi in (("south", c, a, b), ("east", a, c, ZF - T), ("west", b, c, ZF - T)):
            t.face(way, lo, hi, ROOF, 4.33, at, p["back"] if way == "south" else p["west"], ground=False, whole=True)
        for x0, x1, z0, z1 in ((-HW, HW, ZB, c), (-HW, a, c, ZF - T), (b, HW, c, ZF - T)):
            t.flat_up(x0, x1, z0, z1, 4.33, p["cope"], whole=True)
    # awning
    zc = ZF + 0.68
    t.box((0.0, 2.98, zc), (2 * HW - 0.20, 0.24, 1.36), p["awning"], sides="SUDEW", per={"S": p["turq"], "D": p["soffit"]})
    # the blade sign off the east corner
    bz = ZF - 0.22
    t.box((HW + 0.72, 3.50, bz), (1.14, 1.78, 0.18), p["blade"], sides="SNEWU", per={"E": p["turq"], "W": p["turq"], "U": p["turq"]})
    for by in (2.82, 4.18):
        if not far:
            t.box((HW + 0.07, by, bz), (0.16, 0.07, 0.07), p["steel"], sides="SNUD")
    # the five stacks and the manifold
    for vx in STACKS:
        if far:
            t.face("north", vx - 0.14, vx + 0.14, 1.13, 5.38, ZB - 0.31, p["duct"])
            continue
        t.box((vx, 3.22, ZB - 0.18), (0.28, 4.18, 0.26), p["duct"], sides="NEW")
        t.box((vx, 5.24, ZB - 0.32), (0.32, 0.30, 0.54), p["duct"], sides="SNEWUD")
        t.face("north", vx - 0.14, vx + 0.14, 5.02, 5.18, ZB - 0.60, p["hole"], whole=True, ground=False)
    t.box((3.20, 4.50, -2.20), (3.40, 1.14, 2.40), p["vent"], sides="SNEWU", per={"U": p["cope"]})
    if far:
        return
    t.box((-0.10, 0.96, ZB - 0.16), (5.20, 0.44, 0.34), p["duct"], sides="NEWUD")
    t.box((4.80, 1.45, ZB - 0.14), (3.60, 2.90, 0.28), p["bumpout"], sides="NEWU", per={"E": p["back"], "W": p["back"], "U": p["cope"]})
    t.flat_up(-HW - 0.10, HW + 0.10, ZF, ZF + 1.44, 0.04, p["concrete"])
    t.flat_up(-5.50, -2.90, ZB - 1.10, ZB, 0.04, p["concrete"])
    t.box((-4.20, 2.56, ZB - 0.44), (1.96, 0.10, 0.92), p["steel"], sides="SNEWUD")
    t.face("east", ZB - 1.10, ZB, FLOOR, 2.18, -4.79, p["door"], whole=True)
    t.face("west", ZB - 1.10, ZB, FLOOR, 2.18, -4.84, p["door"], whole=True)
    cv.reveals(t, "south", ZF, T, DOOR, p["jamb"], y_from=FLOOR)
    cv.reveals(t, "north", ZB, T, REAR, p["jamb"], y_from=FLOOR)

    t.inside()
    x0, x1, z0, z1 = -HW + T, HW - T, ZB + T, ZF - T
    t.wall("north", z1, x0, x1, FLOOR, CEIL, p["ifront"], DOOR, Y0=FLOOR)
    t.wall("south", z0, x0, x1, FLOOR, CEIL, p["iback"], REAR, Y0=FLOOR)
    t.wall("east", x0, z0, z1, FLOOR, CEIL, p["iwest"])
    t.wall("west", x1, z0, z1, FLOOR, CEIL, p["ieast"])
    t.flat_up(x0, x1, z0, z1, FLOOR, p["floor"])
    t.flat_up(x0, x1, z0, z1, CEIL, p["ceil"], down=True)
    for way, x in (("east", 0.85), ("west", 0.79)):
        t.face(way, ZF - 1.19, ZF - 0.17, FLOOR, 2.32, x, p["door"], whole=True)
    # dryers and the bulkhead over them
    t.face("east", -3.71, 2.71, FLOOR, 2.20, -6.07, p["dryers"], whole=True)
    for way, z in (("south", 2.71), ("north", -3.71)):
        t.face(way, x0, -6.07, FLOOR, 2.20, z, p["cream"], whole=True)
    t.box((-6.54, 2.92, -0.50), (0.98, 1.45, 6.90), p["soffit_in"], sides="SNE")
    # the washer island
    for way, x in (("east", 0.92), ("west", -0.92)):
        t.face(way, -2.60, 1.80, FLOOR, 1.00, x, p["washers"], -2.50, 1.70, FLOOR)
    for way, z in (("south", 1.80), ("north", -2.60)):
        t.face(way, -0.92, 0.92, FLOOR, 1.00, z, p["cream"], whole=True)
    t.flat_up(-0.92, 0.92, -2.60, 1.80, 1.00, p["washer_top"], whole=True)
    t.box((0.0, 1.12, -0.40), (0.34, 0.24, 4.10), p["chase"], sides="SNEWU")
    # folding counter and what is on it
    t.box((6.50, 0.88, -1.75), (0.96, 0.08, 4.80), p["cream"], sides="SNWUD", per={"U": p["counter"]})
    for lz in (-3.95, -1.75, 0.45):
        t.box((6.50, 0.44, lz), (0.86, 0.84, 0.10), p["jamb"], sides="SNW")
    for bz_, name in ((-2.80, "basket_m"), (-0.45, "basket_c")):
        t.box((6.46, 1.10, bz_), (0.48, 0.34, 0.64), p[name], sides="SNWU", per={"U": p["towels"]})
    t.box((6.78, 1.38, 1.65), (0.44, 1.10, 0.72), p["soap"], sides="SNWU", per={"S": p["chase"], "N": p["chase"], "U": p["chase"]})
    t.box((6.78, 1.42, 2.65), (0.38, 0.86, 0.58), p["changer"], sides="SNWU", per={"S": p["cream"], "N": p["cream"], "U": p["cream"]})
    # bench and cart
    t.box((3.80, 0.46, 3.92), (2.70, 0.10, 0.58), p["bench"], sides="SNEWUD")
    t.box((3.80, 0.82, 4.18), (2.70, 0.62, 0.08), p["bench"], sides="SNEWU")
    for bx in (2.68, 4.92):
        t.box((bx, 0.23, 3.92), (0.08, 0.40, 0.50), p["jamb"], sides="SNEW")
    t.box((4.40, 0.56, -2.40), (0.64, 0.42, 0.84), p["wire"], sides="SNEWU", per={"U": p["towels"]})
    t.box((4.40, 0.18, -2.40), (0.54, 0.30, 0.74), p["steel"], sides="SNEW")
    t.box((4.40, 0.99, -2.40), (0.05, 0.44, 0.05), p["jamb"], sides="SNEW")
    t.box((4.40, 1.23, -2.40), (0.06, 0.06, 0.84), p["jamb"], sides="SNEWUD")


ot.build(__file__, "oxgate_laundromat", {"": {"seed": 643}}, paint, model,
         "The 1964 Bottom Road coin laundromat, painted: turquoise fascia and blade sign with blank panels, lit awning, "
         "five exhaust stacks, both doors open, the dryer bank, washer island, counter and bench walked in.")
