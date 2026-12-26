"""The 1952 county vet's clinic and large-animal barn, painted: cream block over brick, white boards, tin roof.

Run with:  python3 art/build.py oxgate_veterinary_painted
Today's shape and solid (art/oxgate_veterinary.py). The vet's boots stand by the back door, a dog's lead hangs at the
desk, the chute has straw and a bucket under it and yesterday's mud is still tracked through the drive-through.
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

ZB, ZF, T, FLOOR = -5.40, 5.40, 0.28, 0.065
CX0, CX1, BX1 = -9.60, -0.60, 8.60
CH, CR, BH, BR = 3.85, 5.45, 4.70, 7.90
PX = 4.00
BRICK, BLOCK, BOARD, TEAL = "#8d4335", "#e5dfd0", "#eceae2", "#265c5a"
DOOR = [(-5.10, 1.80, 0.0, 2.30)]
STAFF = [(-5.10, 1.20, 0.0, 2.20)]
PORT = [(PX, 3.80, 0.0, 3.40)]
PASS = [(0.0, 1.40, FLOOR, 2.25)]


def clinic(r, L, windows=()):
    hm.block_wall(r, BLOCK)
    cv.brickwork(r.cut(0, 0, L, 1.16, name="wainscot"), BRICK)
    r.fill("#9c9a92", r.box(0, 1.15, L, 1.23))
    r.shade(r.box(0, 1.08, L, 1.15), "#3a2c22", 0.5)
    for u, y0, w, h in windows:
        r.fill(TEAL, r.box(u - w / 2 - 0.09, y0 - 0.09, u + w / 2 + 0.09, y0 + h + 0.09))
        ot.glazing(r, u - w / 2, y0, u + w / 2, y0 + h, 3, TEAL)
        r.drip(u - w / 3, y0 - 0.09, 0.8, 0.18, "#8a7a5a", 0.5)
    hm.old(r, 0.8, 5)


def boards(r):
    r.fill(BOARD)
    r.mottle(0.4, 2.5, 0.07)
    x = 0.0
    while x < r.mw:
        r.shade(r.box(x, 0, x + 0.035, r.mh), "#5a564a", 0.55)
        r.light(r.box(x + 0.035, 0, x + 0.07, r.mh), alpha=0.5)
        x += 0.3
    r.fill("#9c9a92", r.box(0, 0, r.mw, 0.9))
    r.shade(r.box(0, 0.9, r.mw, 0.96), "#2a2620", 0.6)
    r.shade((1 - op.ramp(r.Y, 0.0, 1.8)) * r.noise(0.7, 0.5), "#6a5034", 0.55)


def paint(s, st):
    p = {}
    wf = CX1 - CX0
    p["front"] = r = ot.block(s, "clinic front", wf, CH, 56)
    mids = ((-9.60 + -6.00) / 2, (-4.20 + -0.74) / 2)
    widths = (-6.00 - -9.60, -0.74 - -4.20)
    clinic(r, wf, [(m - CX0, 1.47, w - 0.98, 1.30) for m, w in zip(mids, widths)])
    hm.doorframe(r, -5.10 - CX0, 1.8, 2.30, TEAL)
    u = -7.8 - CX0
    r.letters("OPEN", u, 2.3, 0.22, "#f4efe2", thick=0.22, thin=0.18, serif=False)
    p["back"] = r = ot.block(s, "clinic back", wf, CH, 48)
    clinic(r, wf, [(CX1 - -2.60, 1.55, 1.6, 1.2)])
    hm.doorframe(r, CX1 - -5.10, 1.2, 2.20, TEAL)
    p["west"] = r = ot.block(s, "clinic west", ZF - ZB, CH, 48)
    clinic(r, ZF - ZB, [(-2.20 - ZB, 1.59, 1.92, 1.12), (1.80 - ZB, 1.59, 1.92, 1.12)])
    p["gable"] = r = ot.block(s, "clinic gable", ZF - ZB, CR - CH, 36)
    hm.block_wall(r, BLOCK)
    r.fill("#8a8678", r.box(5.0, 0.35, 5.8, 0.9))
    for k in range(4):
        r.shade(r.box(5.05, 0.42 + 0.12 * k, 5.75, 0.47 + 0.12 * k), "#1c1c18", 0.7)
    p["shingle"] = r = ot.block(s, "shingles", 9.55, 6.1, 36)
    op.shingles(r, "#45484c")
    r.shade(r.noise(1.5, 1.0) ** 2, "#4a5a30", 0.3)
    p["teal"] = r = ot.strip(s, "teal", 4.0, 0.3, 50)
    r.fill(TEAL)
    r.mottle(0.8, 0.2, 0.14)
    p["under"] = ot.flat(s, "soffit", "#cfc8b4", 0.1)

    p["bfront"] = r = ot.block(s, "barn end", BX1 - CX1, BH, 52)
    boards(r)
    u = PX - CX1
    r.fill(TEAL, r.box(u - 2.05, 0, u + 2.05, 3.56))
    p["beast"] = r = ot.block(s, "barn side", ZF - ZB, BH, 48)
    boards(r)
    for wz in (-3.20, 0.0, 3.20):
        u = ZF - wz
        r.fill(TEAL, r.box(u - 0.68, 2.43, u + 0.68, 3.47))
        ot.glazing(r, u - 0.6, 2.51, u + 0.6, 3.39, 2, TEAL)
        r.drip(u, 2.43, 1.3, 0.3, "#7a6a48", 0.45)
    p["bgable"] = r = ot.block(s, "barn gable", BX1 - CX1, BR - BH, 44)
    r.fill(BOARD)
    r.mottle(0.4, 1.5, 0.07)
    x = 0.0
    while x < r.mw:
        r.shade(r.box(x, 0, x + 0.035, r.mh), "#5a564a", 0.55)
        x += 0.3
    u = PX - CX1
    r.fill(TEAL, r.box(u - 0.7, 0.85, u + 0.7, 1.95))
    r.fill("#2a2620", r.box(u - 0.6, 0.94, u + 0.6, 1.86))
    r.fill("#c8a24a", r.oval(u, 0.98, 0.5, 0.22))
    for k in (-0.2, 0.2):
        r.fill(TEAL, r.box(u + k - 0.02, 0.94, u + k + 0.02, 1.86))
    r.drip(u, 0.85, 0.8, 0.5, "#7a6a48", 0.4)
    p["tin"] = r = ot.block(s, "tin", 11.7, 5.8, 32)
    r.fill("#949ca2")
    r.mottle(1.5, 1.5, 0.12)
    for k in range(24):
        r.shade(r.box(0.5 * k, 0, 0.5 * k + 0.05, 5.8), "#3a4248", 0.55)
        r.light(r.box(0.5 * k + 0.05, 0, 0.5 * k + 0.09, 5.8), "#eef4f8", 0.45)
    for x in (2.3, 6.8, 9.9):
        r.drip(x, 5.8, float(r.rng.uniform(2.0, 4.5)), 0.4, "#8a4a26", 0.45)
    p["rafters"] = r = ot.block(s, "rafters", 11.7, 5.8, 24)
    r.fill("#8a7454")
    r.mottle(1.0, 1.0, 0.16)
    for k in range(10):
        r.fill("#5a4630", r.box(1.25 * k, 0, 1.25 * k + 0.16, 5.8))
    for k in range(5):
        r.shade(r.box(0, 1.35 * k + 0.4, 11.7, 1.35 * k + 0.55), "#2a1c10", 0.6)
    p["leaf"] = r = ot.block(s, "barn door", 1.76, 3.34, 52)
    r.fill(TEAL)
    r.mottle(0.2, 1.2, 0.14)
    for x0, y0, x1, y1 in ((0.1, 0.18, 1.66, 3.12), (0.1, 3.12, 1.66, 0.18)):
        r.fill(BOARD, r.line(x0, y0, x1, y1, 0.11))
    for y in (0.12, 3.22):
        r.fill(BOARD, r.box(0, y - 0.06, 1.76, y + 0.06))
    r.shade((1 - op.ramp(r.Y, 0.0, 1.0)) * r.noise(0.3, 0.3), "#4a3420", 0.6)
    p["steel"] = ot.flat(s, "steel", "#6a7279", 0.16)
    p["lamp"] = r = ot.flat(s, "lamp", "#f5e8ba", 0.02)
    op.glows(r, 0.05, 0.05, 0.95, 0.65)
    p["sign"] = r = ot.block(s, "sign board", 5.36, 0.80, 50)
    r.fill(TEAL)
    r.fill("#f4efe2", r.box(0.08, 0.06, 5.28, 0.74))
    r.raised(0.08, 0.06, 5.28, 0.74, 0.04, sunk=True)
    for x in (0.9, 2.8, 4.4):
        r.drip(x, 0.72, 0.4, 0.1, "#8a7a5a", 0.35)
    p["road"] = r = ot.block(s, "road sign", 2.06, 1.04, 50)
    r.fill(TEAL)
    r.fill("#f4efe2", r.box(0.08, 0.07, 1.98, 0.97))
    r.raised(0.08, 0.07, 1.98, 0.97, 0.04, sunk=True)
    r.drip(1.5, 0.95, 0.6, 0.12, "#8a7a5a", 0.4)
    p["apron"] = r = ot.block(s, "walk", 9.0, 1.6, 30)
    r.fill("#9c9a92")
    r.mottle(0.6, 0.5, 0.16)
    for k in range(1, 6):
        r.shade(r.box(1.5 * k, 0, 1.5 * k + 0.04, 1.6), "#3a382f", 0.6)

    # indoors: the clinic
    xl, zl = CX1 - T / 2 - (CX0 + T), ZF - ZB - 2 * T
    hi = CH - FLOOR
    p["ifront"] = r = ot.block(s, "in front", xl, hi, 36)
    hm.wall_in(r, "#e8e4d4", "#8fb0a8", 1.16)
    for m, w in zip(mids, widths):
        u = (CX1 - T / 2) - m
        ot.glazing(r, u - (w - 0.98) / 2, 1.41, u + (w - 0.98) / 2, 2.71, 3, TEAL, day=True)
    hm.poster(r, (CX1 - T / 2) - -6.45, 1.5, 0.3, 0.9)
    p["iback"] = r = ot.block(s, "in back", xl, hi, 36)
    hm.wall_in(r, "#e8e4d4", "#8fb0a8", 1.16)
    u = -2.60 - (CX0 + T)
    ot.glazing(r, u - 0.72, 1.55, u + 0.72, 2.7, 2, TEAL, day=True)
    u = -5.10 - (CX0 + T)
    for k in (-0.95, -0.72):                                                    # the vet's boots
        r.fill("#3a4a30", r.box(u + k - 0.08, 0, u + k + 0.08, 0.42) + r.box(u + k - 0.08, 0, u + k + 0.17, 0.12))
    hm.poster(r, 0.8, 1.5, 0.9, 1.1, "#f0ead8", TEAL)
    p["iwest"] = r = ot.block(s, "in west", zl, hi, 36)
    hm.wall_in(r, "#e8e4d4", "#8fb0a8", 1.16)
    for wz in (-2.20, 1.80):
        u = wz - (ZB + T)
        ot.glazing(r, u - 0.96, 1.52, u + 0.96, 2.65, 3, TEAL, day=True)
    hm.poster(r, 4.3, 1.4, 1.0, 1.3, "#f0ead8", "#8a3a30")
    p["iparty"] = r = ot.block(s, "in party", zl, hi, 36)
    hm.wall_in(r, "#e8e4d4", "#8fb0a8", 1.16)
    u = (ZF - T) - 2.0
    r.fill("#5a4634", r.box(u - 0.6, 2.0, u + 0.6, 2.08))
    r.line(u - 0.3, 2.0, u - 0.3, 1.3, 0.04)
    r.fill("#b8392c", r.oval(u - 0.3, 1.25, 0.1, 0.16) - r.oval(u - 0.3, 1.25, 0.06, 0.11))
    hm.goods(r.cut(1.0, 1.4, 2.6, 2.7, name="meds"), 0.4, "#c8c4b0", ("#7a5030", "#e8e4d0", "#3a6a8a", "#8a3a30"))
    p["cfloor"] = r = ot.block(s, "terrazzo", xl, zl, 30)
    r.fill("#cfc9bc")
    r.mottle(2.0, 2.0, 0.1)
    r.mottle(0.08, 0.08, 0.1)
    for k in range(1, 9):
        r.shade(r.box(1.1 * k, 0, 1.1 * k + 0.025, zl), "#6a6456", 0.4)
    r.shade(r.oval(4.4, 9.4, 1.0, 1.6, 0.8), "#6a5238", 0.3)
    p["cceil"] = r = ot.block(s, "clinic ceiling", xl, zl, 16)
    hm.ceiling(r, lamps=[(-5.10 - (CX0 + T), zl / 2 - lz, 1.6, 0.7) for lz in (-2.0, 2.2)])

    # indoors: the barn
    bl_, bz = BX1 - T - (CX1 + T / 2), zl
    p["bin_end"] = r = ot.block(s, "barn in end", bl_, BH - FLOOR, 32)
    boards(r)
    r.shade(r.box(0, 2.9, bl_, 3.0), "#4a3a24", 0.7)
    p["bin_gable"] = r = ot.block(s, "barn in gable", BX1 - CX1, BR - BH, 24)
    r.fill("#d8d4c4")
    r.mottle(0.5, 1.5, 0.12)
    x = 0.0
    while x < r.mw:
        r.shade(r.box(x, 0, x + 0.035, r.mh), "#5a564a", 0.6)
        x += 0.3
    r.fill("#c4d8dc", r.box(PX - CX1 - 0.6, 0.94, PX - CX1 + 0.6, 1.86))
    p["bin_east"] = r = ot.block(s, "barn in east", bz, BH - FLOOR, 32)
    boards(r)
    for wz in (-3.20, 0.0, 3.20):
        u = wz - (ZB + T)
        ot.glazing(r, u - 0.6, 2.45, u + 0.6, 3.33, 2, TEAL, day=True)
    for u in (1.5, 8.6):                                                        # halters on their pegs
        r.fill("#7a3a2a", r.oval(u, 1.75, 0.22, 0.34) - r.oval(u, 1.75, 0.15, 0.27))
    p["bin_west"] = r = ot.block(s, "barn in west", bz, BH - FLOOR, 32)
    boards(r)
    r.fill("#8a6a44", r.box(1.0, 1.5, 3.4, 1.58))
    for x, c in ((1.2, "#6a7279"), (1.8, "#b8392c"), (2.5, "#d8d0b8")):
        r.fill(c, r.box(x, 1.58, x + 0.4, 2.0))
    p["bfloor"] = r = ot.block(s, "barn floor", bl_, bz, 32)
    r.fill("#8c8a82")
    r.mottle(2.0, 2.0, 0.15)
    r.mottle(0.3, 0.3, 0.09)
    u = PX - (CX1 + T / 2)
    for k in (-0.8, 0.8):
        r.shade(r.box(u + k - 0.25, 0, u + k + 0.25, bz) * r.noise(0.4, 0.8), "#4a3418", 0.65)
    r.fill("#b89a50", r.box(6.9, 1.4, 8.9, 9.0) * op.ramp(r.noise(0.25, 0.12), 0.45, 0.7), 0.85)    # straw
    r.fill("#4a5258", r.oval(7.6, 3.0, 0.22, 0.22))
    p["oak"] = r = ot.strip(s, "oak", 2.5, 1.06, 50)
    r.fill("#735032")
    r.mottle(0.6, 0.1, 0.18)
    for k in range(3):
        r.raised(0.1 + 0.83 * k, 0.12, 0.76 + 0.83 * k, 0.86, 0.04, sunk=True)
    p["cabinet"] = r = ot.block(s, "cabinet", 2.4, 1.7, 50)
    r.fill("#735032")
    hm.goods(r.cut(0.1, 0.85, 2.3, 1.62, name="bottles"), 0.36, "#4a3824", ("#7a5030", "#e8e4d0", "#3a6a8a", "#b8392c"))
    for x in (0.1, 0.85, 1.6):
        r.raised(x, 0.12, x + 0.7, 0.72, 0.04, sunk=True)
        r.fill("#c8b070", r.oval(x + 0.6, 0.45, 0.04, 0.04))
    p["top"] = r = ot.flat(s, "steel top", "#aab2b8", 0.1)
    return p


def cupola(t, p, far):
    t.box((PX, 7.95, 0.0), (1.50, 0.90, 1.50), p["under"], sides="SNEW")
    t.box((PX, 8.22, 0.0), (1.56, 0.44, 1.56), p["teal"], sides="SNEW")
    y0 = 8.49
    lo = cv.ordered(cv.square(PX, 0.0, 1.84, 1.84))
    for i in range(4):
        a, b = lo[i], lo[(i + 1) % 4]
        sh.shape(t, p["steel"], [(a[0], y0, a[1]), (b[0], y0, b[1]), (PX, 8.96, 0.0)], [(0, 0), (1, 0), (0.5, 0.7)])


def model(t, p, st, far):
    none = ()
    # the clinic
    t.wall("south", ZF, CX0, CX1, 0, CH, p["front"], none if far else DOOR)
    t.wall("north", ZB, CX0, CX1, 0, CH, p["back"], none if far else STAFF)
    t.face("west", ZB, ZF, 0, CH, CX0, p["west"])
    sh.shape(t, p["gable"], [(CX0, CH, ZB), (CX0, CH, ZF), (CX0, CR, 0.0)], [(0, 0), (10.8, 0), (5.4, CR - CH)])
    x0, x1 = CX0 - 0.45, CX1 + 0.10
    ze, ye = ZF + 0.50, CH - 0.50 * (CR - CH) / 5.4
    for s in (1, -1):
        a, b = (x0, x1) if s > 0 else (x1, x0)
        sh.shape(t, p["shingle"], [(a, ye + 0.17, s * ze), (b, ye + 0.17, s * ze), (b, CR + 0.17, 0.0), (a, CR + 0.17, 0.0)], [(0, 0), (9.55, 0), (9.55, 6.1), (0, 6.1)])
        sh.shape(t, p["teal"], [(a, ye, s * ze), (b, ye, s * ze), (b, ye + 0.17, s * ze), (a, ye + 0.17, s * ze)], [(0, 0), (4, 0), (4, 0.3), (0, 0.3)])
        sh.shape(t, p["under"], [(x1 if s > 0 else x0, ye, s * ze), (x0 if s > 0 else x1, ye, s * ze), (x0 if s > 0 else x1, CH, s * 5.4), (x1 if s > 0 else x0, CH, s * 5.4)],
                 [(0, 0), (1, 0), (1, 0.7), (0, 0.7)])
        # the west verge
        pts = [(x0, ye, s * ze), (x0, CR, 0.0), (x0, CR + 0.17, 0.0), (x0, ye + 0.17, s * ze)]
        if s > 0:
            pts = [pts[1], pts[0], pts[3], pts[2]]
        sh.shape(t, p["teal"], pts, [(0, 0), (4, 0), (4, 0.3), (0, 0.3)])
    # the barn
    t.wall("south", ZF, CX1, BX1, 0, BH, p["bfront"], none if far else PORT, Y0=0.0)
    t.wall("north", ZB, CX1, BX1, 0, BH, p["bfront"], none if far else PORT, Y0=0.0)
    t.face("east", ZB, ZF, 0, BH, BX1, p["beast"])
    t.face("west", ZB, ZF, CH, BH, CX1 - T / 2, p["beast"], None, None, 0.0, ground=False)
    mx = (CX1 + BX1) / 2
    for s in (1, -1):
        z = s * ZF
        a, b = (CX1, BX1) if s > 0 else (BX1, CX1)
        sh.shape(t, p["bgable"], [(a, BH, z), (b, BH, z), (mx, BR, z)], [(0, 0), (9.2, 0), (4.6, BR - BH)])
    ze = ZF + 0.45
    half = 4.6 + 0.45
    ye = BH - 0.45 * (BR - BH) / 4.6
    for s in (-1, 1):
        x = mx + s * half
        za, zb = (ze, -ze) if s > 0 else (-ze, ze)
        sh.shape(t, p["tin"], [(x, ye + 0.17, za), (x, ye + 0.17, zb), (mx, BR + 0.17, zb), (mx, BR + 0.17, za)], [(0, 0), (11.7, 0), (11.7, 5.8), (0, 5.8)])
        sh.shape(t, p["steel"], [(x, ye, za), (x, ye, zb), (x, ye + 0.17, zb), (x, ye + 0.17, za)], [(0, 0), (1, 0), (1, 0.7), (0, 0.7)])
        for z, north in ((ze, False), (-ze, True)):
            pts = [(x, ye, z), (mx, BR, z), (mx, BR + 0.17, z), (x, ye + 0.17, z)]
            if (s > 0) != north:
                pts = [pts[1], pts[0], pts[3], pts[2]]
            sh.shape(t, p["teal"], pts, [(0, 0), (4, 0), (4, 0.3), (0, 0.3)])
    cupola(t, p, far)
    # canopy, posts and the two sign boards
    t.box((-5.10, 3.22, 6.20), (8.60, 0.24, 1.60), p["teal"], sides="SEWU" if far else "SEWUD", per={"D": p["under"]})
    t.face("south", -7.78, -2.42, 3.20, 4.00, 7.05, p["sign"], whole=True, ground=False)
    t.face("south", -2.68, -0.62, 1.53, 2.57, 7.62, p["road"], whole=True, ground=False)
    if far:
        return
    t.face("north", -7.78, -2.42, 3.34, 4.00, 7.00, p["teal"], whole=True, ground=False)
    t.face("north", -2.68, -0.62, 1.53, 2.57, 7.50, p["road"], whole=True, ground=False)
    for x in (-9.15, -1.05):
        t.box((x, 1.55, 6.86), (0.12, 3.10, 0.12), p["steel"], sides="SNEW")
    for x in (-2.43, -0.87):
        t.box((x, 1.25, 7.55), (0.08, 2.50, 0.08), p["steel"], sides="SNEW")
    t.flat_up(CX0, CX1, ZF, ZF + 1.60, 0.05, p["apron"], whole=True)
    for s in (-1.0, 1.0):                                                       # the barn doors, swung back
        z = s * (ZF + 0.08)
        for side in (-1.0, 1.0):
            x = PX + side * (1.90 + 0.92)
            t.face("south" if s > 0 else "north", x - 0.88, x + 0.88, 0.03, 3.37, z, p["leaf"], whole=True)
    for z in (-3.40, 0.0, 3.40):
        t.box((9.35, 0.58, z), (0.07, 1.16, 0.07), p["steel"], sides="SNEW")
    t.box((9.35, 1.14, 0.0), (0.07, 0.07, 7.00), p["steel"], sides="SNEWU")
    cv.reveals(t, "south", ZF, T, DOOR, p["teal"], y_from=FLOOR)
    cv.reveals(t, "north", ZB, T, STAFF, p["teal"], y_from=FLOOR)
    cv.reveals(t, "south", ZF, T, PORT, p["teal"], y_from=FLOOR)
    cv.reveals(t, "north", ZB, T, PORT, p["teal"], y_from=FLOOR)

    t.inside()
    z0, z1 = ZB + T, ZF - T
    c0, c1 = CX0 + T, CX1 - T / 2
    t.wall("north", z1, c0, c1, FLOOR, CH, p["ifront"], DOOR, Y0=FLOOR)
    t.wall("south", z0, c0, c1, FLOOR, CH, p["iback"], STAFF, Y0=FLOOR)
    t.wall("east", c0, z0, z1, FLOOR, CH, p["iwest"])
    t.wall("west", c1, z0, z1, FLOOR, CH, p["iparty"], PASS)
    t.flat_up(c0, c1, z0, z1, FLOOR, p["cfloor"], whole=True)
    t.flat_up(c0, c1, z0, z1, CH, p["cceil"], down=True, whole=True)
    cv.reveals(t, "east", CX1 + T / 2, T, PASS, p["teal"], y_from=FLOOR)
    b0, b1 = CX1 + T / 2, BX1 - T
    t.wall("north", z1, b0, b1, FLOOR, BH, p["bin_end"], PORT, Y0=FLOOR)
    t.wall("south", z0, b0, b1, FLOOR, BH, p["bin_end"], PORT, Y0=FLOOR)
    t.wall("west", b1, z0, z1, FLOOR, BH, p["bin_east"])
    t.wall("east", b0, z0, z1, FLOOR, BH, p["bin_west"], PASS)
    t.flat_up(b0, b1, z0, z1, FLOOR, p["bfloor"], whole=True)
    mx = (CX1 + BX1) / 2
    for s, z in ((1, z1), (-1, z0)):
        a, b = (BX1, CX1) if s > 0 else (CX1, BX1)
        sh.shape(t, p["bin_gable"], [(a, BH, z), (b, BH, z), (mx, BR, z)], [(a - CX1, 0), (b - CX1, 0), (4.6, BR - BH)])
    for s in (-1, 1):                                                           # under the tin
        x = mx + s * 4.6
        za, zb = (z0, z1) if s > 0 else (z1, z0)
        sh.shape(t, p["rafters"], [(x, BH, za), (x, BH, zb), (mx, BR, zb), (mx, BR, za)], [(0, 0), (11.7, 0), (11.7, 5.8), (0, 5.8)], 0.82)
    # the desk, the benches, the table, the cabinet
    t.box((-2.25, 0.56, 2.00), (2.50, 1.06, 0.70), p["oak"], sides="SNEWU")
    t.box((-8.95, 0.48, 2.40), (0.58, 0.10, 2.20), p["oak"], sides="SNEWU")
    for z in (1.5, 3.3):
        t.box((-8.95, 0.25, z), (0.50, 0.38, 0.10), p["steel"], sides="SNEW")
    t.box((-7.60, 0.48, -2.60), (0.28, 0.90, 0.28), p["steel"], sides="SNEW")
    t.box((-7.60, 0.94, -2.60), (1.40, 0.08, 0.80), p["top"], sides="SNEWUD")
    t.box((-2.50, 0.88, -4.85), (2.40, 1.70, 0.55), p["cabinet"], sides="SEWU", per={"E": p["oak"], "W": p["oak"], "U": p["oak"]})
    # the chute and the pens
    for z in (-3.60, -1.20, 1.20, 3.60):
        t.box((6.55, 0.86, z), (0.08, 1.66, 0.08), p["steel"], sides="SNEW")
    for y in (0.55, 1.05, 1.55):
        t.box((6.55, y, 0.0), (0.07, 0.07, 7.20), p["steel"], sides="SNEWU")
    for y in (0.60, 1.20):
        for z in (-1.20, 1.20):
            t.box((7.50, y, z), (1.80, 0.07, 0.07), p["steel"], sides="SNUD")
    for z in (-2.4, 2.4):
        t.box((PX, 6.0, z), (0.05, 3.80, 0.05), p["steel"], sides="SE")
        t.box((PX, BH - 0.78, z), (0.48, 0.18, 0.48), p["lamp"], sides="SNEWUD")


ot.build(__file__, "oxgate_veterinary", {"": {"seed": 646}}, paint, model,
         "The 1952 county veterinary clinic and large-animal barn, painted: blank canopy and road boards, both drive-through "
         "portals and clinic doors open, waiting room, exam table, chute and pens walked in.")
