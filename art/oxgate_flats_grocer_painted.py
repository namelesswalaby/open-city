"""The 1958 Bottom Road corner grocery, painted: striped awnings, produce stands, the crest, the stocked aisles.

Run with:  python3 art/build.py oxgate_flats_grocer_painted
Today's shape and solid (art/oxgate_flats_grocer.py). The family who run it have the stands out already; a delivery
waits on its pallets in the alley, the belt has somebody's shopping on it and the register drawer is shut.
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

HW, ZB, ZF, T = 7.60, -5.60, 5.20, 0.30
PARA, CREST, ROOF, CEIL, FLOOR = 4.65, 5.55, 4.10, 3.81, 0.045
BRICK = "#9a5743"
DOOR = [(0.0, 2.20, 0.0, 2.40)]
REAR = [(-3.80, 1.50, 0.0, 2.30)]
RED, CREAM, GREEN = "#b43429", "#ece6d8", "#235c3e"


def shelves_window(r, x0, y0, x1, y1):
    a = x0 + 0.1
    while a < x1 - 0.8:
        r.fill("#3a3028", r.box(a, y0, a + 0.75, y0 + 1.5))
        hm.goods(r.cut(a, y0, a + 0.75, y0 + 1.5, name="shown"), 0.45)
        a += 1.35
    r.fill("#f0e8cc", r.box(x0 + 0.3, y1 - 0.65, x0 + 1.9, y1 - 0.2))
    r.letters("FRESH", x0 + 1.1, y1 - 0.56, 0.28, RED, thick=0.2, thin=0.14, serif=False)


def paint(s, st):
    p = {}
    p["front"] = r = ot.block(s, "front", 2 * HW, CREST, 64)
    cv.brickwork(r, BRICK)
    r.fill(CREAM, r.box(0, 3.16, 2 * HW, CREST))
    for x in (3.65, 11.55):
        hm.shopfront(r, x, 5.64, 0.80, 3.10, 3, "#c2c9ce", GREEN, show=shelves_window)
    for x in (0.8, 8.7):
        r.fill(GREEN, r.box(x, 0, x + 5.7, 0.74))
        for k in range(5):
            r.raised(x + 0.15 + 1.1 * k, 0.12, x + 1.15 + 1.1 * k, 0.62, 0.04, sunk=True)
    ot.glazing(r, HW - 1.1, 2.50, HW + 1.1, 3.06, 4, "#c2c9ce", False)
    r.fill(RED, r.box(0, 3.35, 2 * HW, 3.49))
    r.fill(GREEN, r.box(HW - 4.83, 3.91, HW + 4.83, 5.01))
    r.fill("#f2eee2", r.box(HW - 4.70, 3.99, HW + 4.70, 4.93))
    r.raised(HW - 4.70, 3.99, HW + 4.70, 4.93, 0.05, sunk=True)
    for x in (0.0, HW + 5.4):
        r.fill(RED, r.box(x, PARA, x + 2.2, PARA + 0.12))
    r.fill(RED, r.box(HW - 5.5, CREST - 0.12, HW + 5.5, CREST))
    hm.old(r, 0.9, 9)

    p["side"] = r = ot.strip(s, "side brick", 5.4, PARA, 60)
    cv.brickwork(r, BRICK)
    hm.old(r, 1.3, 3)
    p["east"] = r = ot.block(s, "east", ZF - ZB, PARA, 48)
    cv.brickwork(r, BRICK)
    for cz in (-2.40, 1.20):
        u = ZF - cz
        r.fill(CREAM, r.box(u - 1.35, 2.66, u + 1.35, 3.64))
        r.cut(u - 1.25, 2.74, u + 1.25, 3.56, name="bricks%d" % (cz > 0)).blocks("#8fb6ba", 0.25, 0.22, 0.03, "#5c6c70", vary=0.08, offset=0.0)
        op.glows(r, u - 1.25, 2.74, u + 1.25, 3.56)
        r.drip(u - 1.2, 2.66, 1.4, 0.2, "#4a3a30", 0.4)
    r.fill("#d8cdb4", r.box(4.2, 0.9, 7.0, 2.2), 0.3)                            # a faded painted-out sign
    hm.old(r, 1.3, 7)
    p["back"] = r = ot.block(s, "back", 2 * HW, PARA, 44)
    cv.brickwork(r, "#8e5442")
    hm.doorframe(r, HW + 3.80, 1.5, 2.3, "#454c53")
    for x in (2.0, 5.0):
        r.fill("#454c53", r.box(x, 2.7, x + 0.9, 3.3))
        for k in range(4):
            r.shade(r.box(x + 0.05, 2.76 + 0.13 * k, x + 0.85, 2.8 + 0.13 * k), "#101214", 0.7)
    r.fill("#7c848a", r.box(9.6, 0.9, 10.1, 1.6))
    r.line(9.85, 1.6, 9.85, 4.6, 0.05)
    hm.old(r, 1.5, 9)

    p["roof"] = hm.tar(s, "roof", 14.6, 10.2)
    p["cope"] = hm.coping(s, CREAM)
    p["coral"] = hm.coping(s, RED)
    p["creamwall"] = r = ot.strip(s, "cream", 4.0, 1.0, 40)
    r.fill(CREAM)
    r.mottle(1.0, 0.5, 0.1)
    for side in ("awning", "valance"):
        h = 1.72 if side == "awning" else 0.24
        p[side] = r = ot.block(s, side, 5.6, h, 60)
        r.fill(CREAM)
        for i in range(0, 8, 2):
            r.fill(RED, r.box(0.7 * i, 0, 0.7 * i + 0.7, h))
        r.mottle(0.9, 0.5, 0.1)
        for i in range(8):
            r.shade(r.box(0.7 * i, 0, 0.7 * i + 0.03, h), "#4a2a20", 0.5)
        if side == "awning":
            r.shade(1 - op.ramp(r.Y, 0.0, 0.5), "#8a7060", 0.35)
    p["green"] = ot.flat(s, "green", GREEN, 0.14)
    p["steel"] = ot.flat(s, "steel", "#454c53", 0.14)
    p["chrome"] = ot.flat(s, "chrome", "#c2c9ce", 0.08)
    p["vent"] = hm.vent(s, "condenser", "#70787e", 2.4, 0.96)
    p["concrete"] = r = ot.strip(s, "concrete", 4.0, 1.8, 30)
    r.fill("#97958d")
    r.mottle(0.6, 0.5, 0.16)
    for k in range(3):
        r.shade(r.box(1.33 * k, 0, 1.33 * k + 0.04, 1.8), "#3a382f", 0.6)
    p["produce"] = r = ot.block(s, "produce", 3.4, 0.86, 50)
    r.fill("#8a6642")
    for i, c in enumerate(("#c83b2e", "#45803c", "#dc8529")):
        x = 0.14 + 1.04 * i
        r.fill("#5a4028", r.box(x, 0.06, x + 1.0, 0.8))
        for y in range(5):
            for k in range(7):
                a, b = x + 0.1 + 0.13 * k + 0.05 * (y % 2), 0.14 + 0.135 * y
                r.fill(c, r.oval(a, b, 0.075, 0.072))
                r.light(r.oval(a - 0.02, b + 0.02, 0.025, 0.025, 0.02), alpha=0.6)
    p["stand"] = r = ot.block(s, "stand", 3.4, 1.05, 45)
    r.fill("#8a6642")
    for k in range(6):
        r.shade(r.box(0, 0.17 * k, 3.4, 0.17 * k + 0.035), "#3a2814", 0.7)
    for x in (0.35, 1.45, 2.55):
        r.fill("#efe8d0", r.box(x, 0.6, x + 0.45, 0.88))
        r.fill("#3a3028", r.box(x + 0.08, 0.7, x + 0.36, 0.77))
    p["ice"] = r = ot.block(s, "ice chest", 1.36, 1.18, 60)
    r.fill(CREAM)
    r.fill(RED, r.box(0.06, 0.62, 1.30, 0.98))
    r.letters("ICE", 0.68, 0.68, 0.24, CREAM, thick=0.24, thin=0.18, serif=False)
    r.drip(1.1, 0.6, 0.5, 0.12, "#8a4a26", 0.5)
    p["pallet"] = r = ot.block(s, "pallet", 1.2, 0.66, 56)
    r.fill("#8a6642")
    r.shade(r.box(0, 0.19, 1.2, 0.23), "#2a1c10", 0.8)
    for x in (0.1, 0.5, 0.9):
        r.shade(r.box(x, 0.02, x + 0.18, 0.14), "#1c140c", 0.8)
        r.fill("#c83b2e", r.box(x, 0.36, x + 0.24, 0.56))
    p["bin"] = r = ot.block(s, "bin", 1.64, 1.12, 40)
    r.fill("#3f5a4a")
    r.mottle(0.6, 0.4, 0.16)
    r.shade(r.box(0, 0.92, 1.64, 1.0), "#101410", 0.7)
    r.drip(0.4, 0.9, 0.8, 0.2, "#8a4a26", 0.6)

    # indoors
    xl, zl, hi = 2 * (HW - T), ZF - ZB - 2 * T, CEIL - FLOOR
    p["ifront"] = r = ot.block(s, "in front", xl, hi, 32)
    hm.wall_in(r, "#efe9da", GREEN, 0.76)
    for c in (xl / 2 - 3.95, xl / 2 + 3.95):
        ot.glazing(r, c - 2.82, 0.76, c + 2.82, 3.06, 3, "#c2c9ce", day=True)
    p["iback"] = r = ot.block(s, "in back", xl, hi, 32)
    hm.wall_in(r, "#efe9da", "#a95c48", 0.5)
    r.fill(GREEN, r.box(HW - T + 2.6 - 1.68, 2.3, HW - T + 2.6 + 1.68, 2.98))
    r.fill("#f2eee2", r.box(HW - T + 2.6 - 1.6, 2.36, HW - T + 2.6 + 1.6, 2.92))
    hm.poster(r, 0.7, 1.5, 0.9, 1.1)
    p["iwest"] = r = ot.block(s, "in west", zl, hi, 32)
    hm.wall_in(r, "#efe9da", "#a95c48", 0.5)
    hm.goods(r.cut(0.6, 0, 7.6, 2.2, name="wall stock"), 0.44)
    hm.poster(r, 8.3, 1.4, 0.9, 1.1, "#f0e8cc", GREEN)
    p["ieast"] = r = ot.block(s, "in east", zl, hi, 32)
    hm.wall_in(r, "#efe9da", "#a95c48", 0.5)
    hm.goods(r.cut(3.0, 0, 9.0, 2.2, name="wall stock2"), 0.44, colours=("#e6dcc0", "#dc8529", "#45803c", "#c9b890"))
    for cz in (-2.40, 1.20):
        u = cz - (ZB + T)
        r.cut(u - 1.25, 2.7, u + 1.25, 3.5, name="inbricks%d" % (cz > 0)).blocks("#c4e0e2", 0.25, 0.22, 0.03, "#7c8c90", vary=0.06, offset=0.0)
    p["floor"] = r = ot.block(s, "floor", xl, zl, 30)
    hm.tiles(r, "#e4dfd2", None, 0.45, "#a8a294")
    for ix in range(-4, 5):
        for iz in range(-3, 4):
            if (ix + iz) % 2 == 0:
                cx, cy = ix * 1.60 + xl / 2, zl / 2 - (iz * 1.45 + 0.2)
                r.fill("#b06854", r.box(cx - 0.6, cy - 0.57, cx + 0.6, cy + 0.57), 0.75)
    r.shade(r.oval(xl / 2, 3.0, 1.0, 5.0, 1.0), "#5a5040", 0.25)
    p["ceil"] = r = ot.block(s, "ceiling", xl, zl, 18)
    hm.ceiling(r, lamps=[(x + xl / 2, z, 0.4, 1.8) for x in (-4.8, 0.0, 4.8) for z in (2.0, 5.4, 8.0)])
    p["jamb"] = ot.flat(s, "jamb", "#8a8e90", 0.12)
    p["door"] = r = ot.block(s, "door leaf", 0.98, 2.34, 50)
    r.fill("#c2c9ce")
    ot.glazing(r, 0.12, 0.3, 0.86, 2.16, 1, "#8a9298", False, day=True)
    r.fill("#454c53", r.box(0.1, 1.1, 0.88, 1.18))
    p["aisle"] = r = ot.block(s, "aisle", 4.4, 1.8, 50)
    hm.goods(r, 0.42, "#c8c2b0")
    p["aisle_end"] = r = ot.block(s, "aisle end", 1.06, 1.8, 50)
    hm.goods(r, 0.42, "#235c3e", ("#dc8529", "#e6dcc0", "#c83b2e"))
    p["cooler"] = r = ot.block(s, "cooler", 8.2, 2.1, 50)
    r.fill(CREAM)
    r.fill(GREEN, r.box(0, 0.03, 8.2, 0.65))
    hm.goods(r.cut(0.2, 0.7, 8.0, 1.86, name="dairy"), 0.38, "#d8ecea", ("#f2efe4", "#d9a13a", "#c83b2e", "#e8a0a0", "#45803c"))
    for k in range(8):
        r.fill("#c2c9ce", r.box(0.2 + 1.11 * k, 0.65, 0.25 + 1.11 * k, 1.9))
    r.light(r.box(0.2, 1.86, 8.0, 2.02), "#fff8d8", 0.85)
    p["counter"] = r = ot.strip(s, "counter", 2.7, 0.92, 50)
    r.fill(GREEN)
    r.mottle(0.6, 0.3, 0.14)
    for k in range(3):
        r.raised(0.1 + 0.9 * k, 0.14, 0.8 + 0.9 * k, 0.76, 0.04, sunk=True)
    p["belt"] = r = ot.block(s, "belt", 2.78, 0.92, 45)
    r.fill("#c2c9ce")
    r.fill("#24282c", r.box(1.1, 0.18, 2.66, 0.74))
    for x, c in ((1.3, "#c83b2e"), (1.62, "#e6dcc0"), (2.0, "#45803c"), (2.3, "#2f5f86")):
        r.fill(c, r.box(x, 0.3, x + 0.22, 0.58))
    p["register"] = r = ot.block(s, "register", 0.52, 0.38, 70)
    r.fill("#c2c9ce")
    r.fill("#24282c", r.box(0.06, 0.2, 0.46, 0.34))
    r.fill("#e8d27a", r.box(0.1, 0.24, 0.3, 0.3))
    for k in range(5):
        r.fill("#4a4038", r.oval(0.09 + 0.085 * k, 0.1, 0.03, 0.03))
    return p


def crest(t, p, far):
    x = 5.40
    y0, y1 = PARA, CREST
    t.face("south", -x, x, y0, y1, ZF, p["front"], -HW, HW, 0.0, ground=False)
    t.face("north", -x, x, y0, y1, ZF - T, p["creamwall"], ground=False, whole=True)
    for way, at in (("east", x), ("west", -x)):
        t.face(way, ZF - T, ZF, y0, y1, at, p["creamwall"], ground=False, whole=True)
    t.flat_up(-x - 0.08, x + 0.08, ZF - T - 0.05, ZF + 0.08, y1 + 0.05, p["coral"], whole=True)


def model(t, p, st, far):
    none = ()
    t.wall("south", ZF, -HW, HW, 0, PARA, p["front"], none if far else DOOR, Y0=0.0)
    t.wall("north", ZB, -HW, HW, 0, PARA, p["back"], none if far else REAR)
    t.wall("east", HW, ZB, ZF, 0, PARA, p["east"])
    t.face("west", ZB, ZF, 0, PARA, -HW, p["side"])
    crest(t, p, far)
    if far:
        t.flat_up(-HW, HW, ZB, ZF, ROOF, p["roof"], whole=True)
    else:
        ot.parapet(t, p, -HW, HW, ZB, ZF, ROOF, PARA + 0.1, T, p["roof"], p["side"], p["cope"])
        for way, at, a, b in (("south", ZF, -HW, HW), ("north", ZB, -HW, HW), ("east", HW, ZB, ZF), ("west", -HW, ZB, ZF)):
            t.face(way, a, b, PARA, PARA + 0.1, at, p["cope"], ground=False)
    # the striped awnings and the little roof over the door
    for x0 in (-6.85, 1.25):
        x1 = x0 + 5.6
        zo = ZF + 1.58
        sh.shape(t, p["awning"], [(x0, 2.66, zo), (x1, 2.66, zo), (x1, 3.29, ZF), (x0, 3.29, ZF)], [(0, 0), (5.6, 0), (5.6, 1.72), (0, 1.72)])
        sh.shape(t, p["valance"], [(x0, 2.46, zo), (x1, 2.46, zo), (x1, 2.68, zo), (x0, 2.68, zo)], [(0, 0), (5.6, 0), (5.6, 0.22), (0, 0.22)])
        if not far:
            sh.shape(t, p["awning"], [(x0, 3.27, ZF), (x1, 3.27, ZF), (x1, 2.64, zo - 0.01), (x0, 2.64, zo - 0.01)], [(0, 1.7), (5.6, 1.7), (5.6, 0), (0, 0)], 0.6)
    t.box((0.0, 3.16, ZF + 0.72), (2.52, 0.18, 1.44), p["green"], sides="SUDEW")
    for cx in (-3.60, 2.80):
        t.box((cx, 4.58, -2.60), (2.40, 0.96, 1.80), p["vent"], sides="SNEWU", per={"U": p["chrome"]})
    for cx, sx in ((-4.40, 3.40), (3.95, 3.40)):
        t.box((cx, 0.53, ZF + 0.62), (sx, 1.06, 0.86), p["stand"], sides="SNEWU", per={"U": p["produce"]})
    t.box((6.55, 0.62, ZF + 0.56), (1.36, 1.18, 0.78), p["ice"], sides="SEWU", per={"U": p["chrome"], "E": p["chrome"], "W": p["chrome"]})
    if far:
        return
    for z0, z1 in ((ZF, ZF + 1.80), (ZB - 1.0, ZB)):
        t.flat_up(-HW - 0.12, HW + 0.12, z0, z1, 0.04, p["concrete"])
    for px in (2.30, 3.85):
        t.box((px, 0.34, ZB - 0.55), (1.20, 0.66, 0.92), p["pallet"], sides="SNEWU")
    t.box((6.10, 0.58, ZB - 0.66), (1.64, 1.12, 1.06), p["bin"], sides="SNEWU")
    t.box((-3.80, 2.62, ZB - 0.48), (2.10, 0.10, 0.98), p["steel"], sides="SNEWUD")
    t.face("east", ZB - 1.16, ZB, FLOOR, 2.24, -4.47, p["green"], whole=True)
    t.face("west", ZB - 1.16, ZB, FLOOR, 2.24, -4.52, p["green"], whole=True)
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
    for side in (-1, 1):
        x = side * 1.02
        for way, dx in (("east", 0.03), ("west", -0.03)):
            t.face(way, ZF - 1.15, ZF - 0.17, FLOOR, 2.37, x + dx, p["door"], whole=True)
    for gx in (-2.60, 2.40):
        t.box((gx, 0.90, -0.20), (1.06, 1.72, 4.40), p["aisle"], sides="SNEWU", per={"S": p["aisle_end"], "N": p["aisle_end"], "U": p["chrome"]})
    t.box((2.60, 1.08, ZB + 0.77), (8.20, 2.10, 0.94), p["cooler"], sides="SEWU", per={"E": p["chrome"], "W": p["chrome"], "U": p["chrome"]})
    t.box((-3.85, 0.48, 3.35), (2.70, 0.92, 0.86), p["counter"], sides="SNEW")
    t.box((-3.85, 0.96, 3.35), (2.78, 0.07, 0.92), p["belt"], sides="SNEWU", per={"S": p["chrome"], "N": p["chrome"], "E": p["chrome"], "W": p["chrome"]})
    t.box((-4.45, 1.18, 3.35), (0.52, 0.38, 0.46), p["register"], sides="SNEWU", per={"E": p["chrome"], "W": p["chrome"], "U": p["chrome"]})


ot.build(__file__, "oxgate_flats_grocer", {"": {"seed": 642}}, paint, model,
         "The 1958 Bottom Road corner grocery, painted: stepped crest with a blank sign board, striped awnings, produce "
         "stands and ice chest, both doors open, two stocked aisles, dairy case and checkout walked in.")
