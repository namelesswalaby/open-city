"""The portico church, painted: buff brick over a stone basement, four columns, slate roof and the copper cupola.

Run with:  python3 art/build.py oxgate_church_portico_painted
Today's shape and solid (art/oxgate_church_portico.py). The basement is set up for supper: paper on the tables, a coffee
urn and a casserole on the counter; upstairs the hymn numbers are still up from Sunday.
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

CX, W, E, ZN, ZS, ZP, T = -1.35, -8.35, 5.65, -13.60, 7.00, 10.40, 0.38
BC, FL, EAVE, RIDGE = 2.16, 2.28, 6.30, 8.40
BUFF, LIME, TRIM = "#cbb38a", "#d2cab8", "#ece7da"
WEST_W = (-10.20, -6.40, -2.60, 1.20, 4.60)
EAST_W = (-10.20, -6.40, -2.60, 4.40)
DOOR = [(CX, 1.80, FL, FL + 2.40)]
SIDE = [(0.60, 1.50, FL, FL + 2.30)]
BDOOR = [(-5.20, 1.40, 0.0, 2.04)]
NAVE_CEIL = 6.12


def sash(r, c, y0, y1, w, day=False):
    r.fill(LIME, r.box(c - w / 2 - 0.11, y0 - 0.1, c + w / 2 + 0.11, y0) + r.box(c - w / 2 - 0.11, y1, c + w / 2 + 0.11, y1 + 0.1))
    r.fill(TRIM, r.box(c - w / 2, y0, c + w / 2, y1))
    g = r.box(c - w / 2 + 0.08, y0 + 0.08, c + w / 2 - 0.08, y1 - 0.08)
    r.fill("#d9b66c", g)
    r.fill("#b88c48", g * op.ramp(r.noise(0.3, 0.4), 0.55, 0.7), 0.7)
    r.light(g * op.ramp(r.Y, y0, y1), "#fff4cc", 0.55 if day else 0.3)
    r.fill(TRIM, r.box(c - 0.025, y0, c + 0.025, y1))
    for k in (0.33, 0.5, 0.67):
        y = y0 + (y1 - y0) * k
        r.fill(TRIM, r.box(c - w / 2, y - 0.025, c + w / 2, y + 0.025))
    r.shade(r.box(c - w / 2 - 0.09, y0 - 0.2, c + w / 2 + 0.09, y0 - 0.1), "#3a2c20", 0.45)
    if not day:
        op.glows(r, c - w / 2, y0, c + w / 2, y1)


def upper(r):
    """A brick storey, its foot at the main floor."""
    op.brick(r, BUFF, course=0.14, length=0.46, mortar="#e0d2b4", lively=0.3)
    r.mottle(4.0, 2.0, 0.08)
    r.fill(LIME, r.box(0, 0, r.mw, 0.09))
    r.fill(LIME, r.box(0, r.mh - 0.3, r.mw, r.mh))
    r.shade(r.box(0, r.mh - 0.4, r.mw, r.mh - 0.3), "#4a3420", 0.45)
    for _ in range(int(r.mw / 2.5)):
        r.drip(float(r.rng.uniform(0.3, r.mw - 0.3)), r.mh - 0.3, float(r.rng.uniform(0.6, 2.0)), 0.25, "#7a5a38", 0.25)


def basement(r):
    cv.limestone(r, 0.9, 0.38, "#aba392")
    r.fill(LIME, r.box(0, FL - 0.09, r.mw, FL))
    cv.grime(r, int(r.mw / 3), 1.2)


def low(r, c, w=1.8):
    r.fill(LIME, r.box(c - w / 2 - 0.08, 1.18, c + w / 2 + 0.08, 1.26))
    ot.glazing(r, c - w / 2, 1.28, c + w / 2, 1.92, 3, TRIM)


def paint(s, st):
    p = {}
    wide, long, up = E - W, ZS - ZN, EAVE - FL
    p["front"] = r = ot.block(s, "front", wide, up, 44)
    upper(r)
    u = CX - W
    for x in (-4.30, 4.30):
        sash(r, u + x, 0.80, 3.20, 1.50)
    r.fill(LIME, r.box(u - 1.12, 2.40, u + 1.12, 2.54))
    r.fill(TRIM, r.box(u - 1.02, 0, u + 1.02, 2.40))
    p["west"] = r = ot.block(s, "west", long, up, 36)
    upper(r)
    for z in WEST_W:
        sash(r, z - ZN, 0.85, 3.25, 1.40)
    p["east"] = r = ot.block(s, "east", long, up, 36)
    upper(r)
    for z in EAST_W:
        sash(r, ZS - z, 0.85, 3.25, 1.40)
    r.fill(LIME, r.box(ZS - 0.60 - 0.86, 2.30, ZS - 0.60 + 0.86, 2.42))
    p["back"] = r = ot.block(s, "back", wide, up, 30)
    upper(r)
    r.shade(r.box(6.2, 0, 7.8, up) * r.noise(0.5, 1.5), "#5a4430", 0.3)
    p["bwest"] = r = ot.block(s, "basement west", long, FL, 40)
    basement(r)
    for z in (-10.20, -0.80, 3.20):
        low(r, z - ZN)
    hm.doorframe(r, -5.20 - ZN, 1.4, 2.04, "#4d2f1e")
    p["beast"] = r = ot.block(s, "basement east", long, FL, 30)
    basement(r)
    low(r, ZS - 4.20)
    p["bnorth"] = r = ot.block(s, "basement north", wide, FL, 30)
    basement(r)
    for x in (-3.60, 3.60):
        low(r, (E - CX) - x)
    p["bsouth"] = r = ot.strip(s, "basement stone", 4.0, FL, 40)
    basement(r)
    p["gable"] = r = ot.block(s, "brick gable", wide, RIDGE - EAVE, 24)
    op.brick(r, BUFF, course=0.14, length=0.46, mortar="#e0d2b4", lively=0.3)
    p["ped"] = r = ot.block(s, "pediment", wide, RIDGE - EAVE, 52)
    cv.limestone(r, 1.6, 0.5, LIME)
    r.shade(r.poly([(0.7, 0.2), (wide - 0.7, 0.2), (wide / 2, 1.88)]), "#5a5040", 0.18)
    r.fill(TRIM, r.oval(wide / 2, 0.9, 0.46, 0.46))
    r.fill("#d9b66c", r.oval(wide / 2, 0.9, 0.34, 0.34))
    r.fill(TRIM, r.box(wide / 2 - 0.02, 0.55, wide / 2 + 0.02, 1.25) + r.box(wide / 2 - 0.35, 0.88, wide / 2 + 0.35, 0.92))
    op.glows(r, wide / 2 - 0.25, 0.65, wide / 2 + 0.25, 1.15)
    p["slate"] = r = ot.block(s, "slate", 24.54, 7.8, 28)
    op.shingles(r, "#48505a", 0.24, 0.3)
    r.shade(r.noise(2.0, 1.2) ** 2, "#3a4a34", 0.3)
    p["entab"] = r = ot.strip(s, "entablature", 4.0, 0.48, 52)
    r.fill(LIME)
    r.mottle(1.0, 0.3, 0.1)
    for k in range(16):
        r.fill("#aca48f", r.box(0.25 * k, 0.3, 0.25 * k + 0.12, 0.4))
    r.shade(r.box(0, 0.12, 4.0, 0.16), "#4a4234", 0.5)
    p["lime"] = ot.flat(s, "limestone", LIME, 0.09)
    p["shade"] = ot.flat(s, "soffit", "#a8a292", 0.1)
    p["column"] = r = ot.block(s, "column", 1.76, 3.02, 56)
    r.fill(TRIM)
    r.mottle(0.3, 1.5, 0.08)
    for k in range(12):
        x = 0.147 * k
        r.shade(r.box(x, 0.15, x + 0.04, 2.87), "#7a745e", 0.45)
    r.shade((1 - op.ramp(r.Y, 0.0, 0.7)) * r.noise(0.3, 0.3), "#6a5a40", 0.4)
    p["step"] = r = ot.block(s, "steps", 4.2, 0.45, 48)
    r.fill(LIME)
    r.mottle(1.0, 0.2, 0.16)
    r.shade(r.box(0, 0.25, 4.2, 0.45), "#5a5040", 0.2)
    p["cup"] = r = ot.block(s, "cupola base", 2.24, 1.52, 50)
    r.fill(TRIM)
    for k in range(9):
        r.shade(r.box(0, 0.17 * k, 2.24, 0.17 * k + 0.025), "#6a6658", 0.45)
    r.raised(0.5, 0.45, 1.74, 1.3, 0.06, sunk=True)
    p["oct"] = r = ot.block(s, "lantern", 5.4, 0.97, 56)
    r.fill(TRIM)
    for k in range(8):
        x = 0.675 * k
        r.fill("#35393e", r.box(x + 0.16, 0.12, x + 0.52, 0.8) + r.oval(x + 0.34, 0.8, 0.18, 0.12))
        for j in range(4):
            r.fill("#c8c6bc", r.box(x + 0.16, 0.2 + 0.16 * j, x + 0.52, 0.25 + 0.16 * j))
    p["copper"] = r = ot.strip(s, "copper", 4.0, 1.0, 50)
    r.fill("#4b8574")
    r.mottle(0.6, 0.5, 0.16)
    for k in range(8):
        r.shade(r.box(0.5 * k, 0, 0.5 * k + 0.05, 1.0), "#16302a", 0.6)
    p["brass"] = ot.flat(s, "brass", "#c89f3c", 0.16)
    p["iron"] = ot.flat(s, "iron", "#25282c", 0.14)
    p["conc"] = r = ot.block(s, "ramp", 1.26, 4.0, 30)
    r.fill("#a8a398")
    r.mottle(0.5, 0.8, 0.17)
    r.shade(r.oval(0.63, 2.0, 0.35, 2.0, 0.5), "#5a5448", 0.2)
    p["concside"] = r = ot.strip(s, "ramp side", 4.0, 2.28, 24)
    r.fill("#989388")
    r.mottle(1.0, 0.6, 0.16)
    r.shade((1 - op.ramp(r.Y, 0.0, 0.8)), "#4a4030", 0.4)
    p["board"] = r = ot.block(s, "message board", 1.76, 1.02, 60)
    r.fill(TRIM)
    r.fill("#f0ece0", r.box(0.09, 0.09, 1.67, 0.93))
    r.raised(0.09, 0.09, 1.67, 0.93, 0.03, sunk=True)
    for k in range(3):
        r.fill("#b8b2a0", r.box(0.15, 0.29 + 0.2 * k, 1.61, 0.302 + 0.2 * k))

    # the nave
    il, iw, h = ZS - ZN - 2 * T, wide - 2 * T, NAVE_CEIL - FL
    for name, zs in (("nwest", WEST_W), ("neast", EAST_W)):
        p[name] = r = ot.block(s, name, il, h, 30)
        hm.wall_in(r, "#ebe5d7", "#8a6a48", 0.75)
        for z in zs:
            sash(r, z - (ZN + T), 0.85, 3.25, 1.40, True)
    p["nsouth"] = r = ot.block(s, "nave south", iw, h, 30)
    hm.wall_in(r, "#ebe5d7", "#8a6a48", 0.75)
    u = (E - T) - CX
    for x in (-4.30, 4.30):
        sash(r, u + x, 0.80, 3.20, 1.50, True)
    p["nnorth"] = r = ot.block(s, "nave north", iw, h, 36)
    hm.wall_in(r, "#ebe5d7", "#8a6a48", 0.75)
    c = CX - (W + T)
    for x in (c - 4.6, c + 3.7):
        r.fill("#3a2a1c", r.box(x, 1.7, x + 0.9, 2.7))
        for k, num in enumerate(("304", "91", "562")):
            r.letters(num, x + 0.45, 2.43 - 0.3 * k, 0.18, "#f0ead8", thick=0.22, thin=0.16, serif=False)
    r.fill("#7d2828", r.box(c - 2.7, 0.34, c + 2.7, 3.7))
    p["nfloor"] = r = ot.block(s, "nave floor", iw, il, 24)
    r.fill("#7a5b3c")
    r.mottle(1.5, 0.2, 0.18)
    for k in range(int(iw / 0.22)):
        r.shade(r.box(0.22 * k, 0, 0.22 * k + 0.015, il), "#2a1c10", 0.55)
    r.fill("#7d2828", r.box(c - 0.95, 2.0, c + 0.95, il - 0.4))
    p["nceil"] = r = ot.block(s, "nave ceiling", iw, il, 16)
    hm.ceiling(r, "#ebe5d7", lamps=[(c + x, z, 0.5, 0.5) for x in (-3.2, 3.2) for z in (4.0, 9.5, 15.0)])
    p["pew"] = r = ot.strip(s, "pew", 3.8, 0.5, 48)
    r.fill("#5c3b24")
    r.mottle(0.8, 0.08, 0.2)
    r.shade(r.box(0, 0.24, 3.8, 0.27), "#1c0c04", 0.55)
    p["carpet"] = ot.flat(s, "carpet", "#7d2828", 0.16)
    p["organ"] = r = ot.block(s, "organ", 4.6, 3.3, 40)
    r.fill("#5c3b24")
    r.mottle(0.2, 1.0, 0.14)
    for k in range(5):
        r.raised(0.15 + 0.88 * k, 0.15, 0.95 + 0.88 * k, 1.05, 0.05, sunk=True)
    for k in range(15):
        x = 0.35 + 0.27 * k
        top = 3.1 - abs(k - 7) * 0.12
        r.fill("#c89f3c", r.box(x, 1.25, x + 0.18, top))
        r.light(r.box(x + 0.04, 1.25, x + 0.08, top), "#fff4c0", 0.7)
        r.fill("#3a2a10", r.box(x + 0.03, 1.45, x + 0.15, 1.52))
    # the basement
    for name, length in (("cend", iw), ("cside", il)):
        p[name] = r = ot.block(s, name, length, BC - 0.02, 28)
        hm.wall_in(r, "#d8d2bc", "#6a8a80", 0.9)
    r = p["cend"]
    hm.poster(r, 1.2, 1.1, 0.8, 0.8, "#f0ead8", "#8a3a30")
    hm.poster(r, iw - 2.2, 1.1, 0.8, 0.8, "#efe6cc", "#315375")
    r = p["cside"]
    for x in (3.0, 9.0, 14.0):
        ot.glazing(r, x - 0.9, 1.26, x + 0.9, 1.92, 3, TRIM, False, True)
    p["cfloor"] = r = ot.block(s, "basement floor", iw, il, 20)
    hm.tiles(r, "#a8a398", "#8f8a7c", 0.6)
    p["cceil"] = r = ot.block(s, "basement ceiling", iw, il, 14)
    hm.ceiling(r, "#d8d2c0", lamps=[(c + x, z, 0.4, 1.6) for x in (-3.0, 3.0) for z in (3.0, 9.0, 15.0)])
    p["counter"] = r = ot.block(s, "counter", 6.4, 0.9, 50)
    r.fill("#695542")
    for k in range(6):
        r.raised(0.15 + 1.05 * k, 0.1, 1.05 + 1.05 * k, 0.76, 0.04, sunk=True)
    p["ctop"] = r = ot.block(s, "counter top", 6.4, 0.76, 45)
    r.fill("#c8c2b0")
    r.mottle(0.6, 0.2, 0.1)
    r.fill("#8a9096", r.oval(1.0, 0.4, 0.26, 0.26))
    r.fill("#b8602e", r.box(2.4, 0.2, 3.1, 0.6))
    r.fill("#e8c870", r.box(2.48, 0.27, 3.02, 0.53))
    for k in range(5):
        r.fill("#f4f0e4", r.oval(4.4 + 0.22 * k, 0.4, 0.09, 0.09))
    p["table"] = r = ot.block(s, "supper table", 2.8, 0.9, 40)
    r.fill("#e8e4d8")
    for x in (0.4, 1.4, 2.4):
        for y in (0.22, 0.68):
            r.fill("#c8c4b4", r.oval(x, y, 0.15, 0.15))
            r.fill("#f8f6ee", r.oval(x, y, 0.11, 0.11))
    r.fill("#4a7a5a", r.oval(1.9, 0.45, 0.14, 0.14))
    p["wood"] = ot.flat(s, "wood", "#7a5b3c", 0.18)
    p["fridge"] = r = ot.block(s, "refrigerator", 0.9, 1.8, 50)
    r.fill("#c8ccd0")
    r.mottle(0.3, 0.8, 0.1)
    r.shade(r.box(0, 1.2, 0.9, 1.23), "#2a2e32", 0.7)
    r.fill("#8a9096", r.box(0.72, 0.7, 0.77, 1.1) + r.box(0.72, 1.35, 0.77, 1.6))
    r.fill("#f0e8b0", r.box(0.2, 1.4, 0.45, 1.65))
    p["jamb"] = ot.flat(s, "jamb", "#e0dccc", 0.1)
    p["door"] = r = ot.block(s, "door leaf", 0.84, 2.34, 56)
    r.fill("#4d2f1e")
    r.mottle(0.1, 0.8, 0.18)
    for y in (0.2, 1.25):
        r.raised(0.1, y, 0.74, y + 0.88, 0.04, sunk=True)
    r.fill("#c89f3c", r.oval(0.72, 1.15, 0.035, 0.035))
    return p


def rail(t, p, a, b, h=0.90):
    """Two bars from a to b (x, y, z of the floor) and their posts, seen from both sides."""
    def both(pts):
        at = [(0, 0), (1, 0), (1, 0.6), (0, 0.6)]
        sh.shape(t, p["iron"], pts, at, 0.95)
        sh.shape(t, p["iron"], [pts[1], pts[0], pts[3], pts[2]], at, 0.95)
    for y in (h, h * 0.5):
        both([(a[0], a[1] + y - 0.03, a[2]), (b[0], b[1] + y - 0.03, b[2]), (b[0], b[1] + y + 0.025, b[2]), (a[0], a[1] + y + 0.025, a[2])])
    L = ((b[0] - a[0]) ** 2 + (b[2] - a[2]) ** 2) ** 0.5
    n = max(2, int(round(L / 3.0)) + 1)
    dx, dz = (b[0] - a[0]) / L, (b[2] - a[2]) / L
    for i in range(n):
        x, y, z = (a[j] + (b[j] - a[j]) * i / (n - 1) for j in range(3))
        both([(x - dx * 0.03, y, z - dz * 0.03), (x + dx * 0.03, y, z + dz * 0.03), (x + dx * 0.03, y + h, z + dz * 0.03), (x - dx * 0.03, y + h, z - dz * 0.03)])


def gable(t, r, z, north):
    a, b = (E, W) if north else (W, E)
    sh.shape(t, r, [(a, EAVE, z), (b, EAVE, z), (CX, RIDGE, z)], [(0, 0), (E - W, 0), (CX - W, RIDGE - EAVE)])


def ramp(t, p, x0, x1, za, ya, zb, yb, out, far):
    """A flight from (za, ya) down to (zb, yb): za is the south end. out: the side seen, "east" or "west"."""
    sh.shape(t, p["conc"], [(x0, ya, za), (x1, ya, za), (x1, yb, zb), (x0, yb, zb)], [(0, 0), (1.26, 0), (1.26, 4.0), (0, 4.0)])
    x = x1 if out == "east" else x0
    pts = [(x, 0.0, za), (x, 0.0, zb), (x, yb, zb), (x, ya, za)]
    if out == "west":
        pts = [pts[1], pts[0], pts[3], pts[2]]
    L = za - zb
    at = [(0, 0), (L, 0), (L, yb), (0, ya)]
    if out == "west":
        at = [(0, 0), (L, 0), (L, ya), (0, yb)]
    if ya < 0.01:
        pts, at = pts[:3], at[:3]
    sh.shape(t, p["concside"], pts, at)


def model(t, p, st, far):
    none = ()
    # the basement
    t.face("west", ZN, ZS, 0, FL, W, p["bwest"]) if far else t.wall("west", W, ZN, ZS, 0, FL, p["bwest"], BDOOR)
    t.face("east", ZN, ZS, 0, FL, E, p["beast"])
    t.face("north", W, E, 0, FL, ZN, p["bnorth"])
    t.face("south", W, E, 0, FL, ZS, p["bsouth"])
    # the brick storey
    t.wall("south", ZS, W, E, FL, EAVE, p["front"], none if far else DOOR, Y0=FL)
    t.face("west", ZN, ZS, FL, EAVE, W, p["west"], None, None, FL)
    t.wall("east", E, ZN, ZS, FL, EAVE, p["east"], none if far else SIDE, Y0=FL)
    t.face("north", W, E, FL, EAVE, ZN, p["back"], None, None, FL)
    gable(t, p["gable"], ZS, False)
    gable(t, p["gable"], ZN, True)
    gable(t, p["ped"], ZP + 0.10, False)
    if not far:
        gable(t, p["gable"], ZP - 0.22, True)
    # the roof
    z0, z1 = ZN - 0.30, ZP + 0.24
    ye = EAVE - (RIDGE - EAVE) / 7.0 * 0.38
    for s in (-1, 1):
        x = CX + s * 7.38
        za, zb = (z1, z0) if s > 0 else (z0, z1)
        sh.shape(t, p["slate"], [(x, ye + 0.18, za), (x, ye + 0.18, zb), (CX, RIDGE + 0.18, zb), (CX, RIDGE + 0.18, za)], [(0, 0), (24.54, 0), (24.54, 7.8), (0, 7.8)])
        for z, north in () if far else ((z1, False), (z0, True)):
            pts = [(x, ye - 0.04, z), (CX, RIDGE - 0.04, z), (CX, RIDGE + 0.19, z), (x, ye + 0.19, z)]
            if (s > 0) != north:
                pts = [pts[1], pts[0], pts[3], pts[2]]
            sh.shape(t, p["lime"], pts, [(0, 0), (1, 0), (1, 0.6), (0, 0.6)])
    # the portico
    zm = (ZS + ZP) / 2
    t.box((CX, FL / 2, zm), (E - W, FL, ZP - ZS), p["bsouth"], sides="S" if far else "SEW")
    t.flat_up(W - 0.09, E + 0.09, ZS, ZP + 0.07, FL + 0.01, p["lime"])
    for way, at, a, b in (("south", ZP + 0.09, W - 0.04, E + 0.04), ("east", E + 0.04, ZS, ZP + 0.09), ("west", W - 0.04, ZS, ZP + 0.09)):
        t.face(way, a, b, 5.82, 6.30, at, p["entab"], ground=False)
    if not far:
        t.flat_up(W - 0.04, E + 0.04, ZS, ZP + 0.09, 5.82, p["shade"], down=True)
    for x in (CX - 6.10, CX - 2.55, CX + 2.55, CX + 6.10):
        sh.round_wall(t, p["column"], x, 9.85, 0.28, FL + 0.32, 5.60, 4 if far else 8)
        if not far:
            t.box((x, FL + 0.16, 9.85), (0.76, 0.32, 0.76), p["lime"], sides="SNEWU")
            t.box((x, 5.71, 9.85), (0.78, 0.22, 0.78), p["lime"], sides="SNEWD")
    # the steps
    riser = FL / 13
    if far:
        sh.shape(t, p["step"], [(CX - 2.1, 0.0, 13.52), (CX + 2.1, 0.0, 13.52), (CX + 2.1, FL, ZP), (CX - 2.1, FL, ZP)], [(0, 0), (4.2, 0), (4.2, 0.45), (0, 0.45)])
    else:
        for i in range(12):
            top, z = FL - (i + 1) * riser, ZP + i * 0.26
            sh.shape(t, p["step"], [(CX - 2.1, top - riser, z + 0.26), (CX + 2.1, top - riser, z + 0.26), (CX + 2.1, top, z + 0.26), (CX - 2.1, top, z + 0.26)], [(0, 0), (4.2, 0), (4.2, 0.17), (0, 0.17)])
            t.flat_up(CX - 2.1, CX + 2.1, z, z + 0.26, top, p["step"], whole=True)
            for way, x in (("east", CX + 2.1), ("west", CX - 2.1)):
                t.face(way, z, z + 0.26, 0, top, x, p["concside"])
    # the cupola
    cz = 5.60
    t.box((CX, 8.16, cz), (2.24, 1.52, 2.24), p["cup"], sides="SNEW")
    if not far:
        t.box((CX, 8.97, cz), (2.44, 0.12, 2.44), p["lime"], sides="SNEWU")
    n = 4 if far else 8
    sh.round_wall(t, p["oct"], CX, cz, 0.92, 9.03, 10.00, 8 if not far else 4)
    if not far:
        sh.round_wall(t, p["entab"], CX, cz, 1.02, 10.00, 10.10, 8)
    sh.cap(t, p["copper"], CX, cz, 1.02, 10.10, n, 0.68)
    if not far:
        t.box((CX, 10.87, cz), (0.08, 0.30, 0.08), p["brass"], sides="SNEW")
        t.box((CX, 10.88, cz), (0.28, 0.06, 0.06), p["brass"], sides="SNUD")
    # the switchback ramp up the east side
    xb0, xb1, xa0, xa1 = E + 0.02, E + 1.28, E + 1.36, E + 2.62
    ramp(t, p, xa0, xa1, 10.40, 0.0, 1.20, 0.76, "east", far)
    ramp(t, p, xa0, xa1, -0.30, 0.76, -9.50, 1.52, "east", far)
    ramp(t, p, xb0, xb1, -0.30, 2.28, -9.50, 1.52, "east", far)
    for x0, x1, a, b, y in ((xa0, xa1, -0.30, 1.20, 0.76), (xb0, xa1, -11.10, -9.50, 1.52), (xb0, xb1, -0.30, 1.50, 2.28)):
        t.box(((x0 + x1) / 2, y / 2, (a + b) / 2), (x1 - x0, y, b - a), p["concside"], sides="E" if far else "SNEU", per={"U": p["conc"]})
    # the message board
    sx, sz = CX - 5.20, 11.90
    if not far:
        for x in (sx - 0.76, sx + 0.76):
            t.box((x, 0.52, sz), (0.12, 1.04, 0.12), p["lime"], sides="SNEW")
        t.box((sx, 2.08, sz), (1.92, 0.10, 0.24), p["copper"], sides="SNEWU")
    t.box((sx, 1.52, sz), (1.76, 1.02, 0.16), p["board"], sides="S" if far else "SNEW", per={"E": p["jamb"], "W": p["jamb"]})
    if far:
        return
    t.flat_up(xa0, xa1, 10.40, 11.90, 0.04, p["conc"], whole=True)
    # rails: porch, steps, ramp
    for a, b in (((CX - 6.85, ZS), (CX - 6.85, ZP - 0.10)), ((CX + 6.85, ZS), (CX + 6.85, ZP - 0.10)),
                 ((CX - 6.85, ZP - 0.10), (CX - 2.10, ZP - 0.10)), ((CX + 2.10, ZP - 0.10), (CX + 6.85, ZP - 0.10))):
        rail(t, p, (a[0], FL, a[1]), (b[0], FL, b[1]))
    for x in (CX - 2.05, CX + 2.05):
        rail(t, p, (x, FL, ZP - 0.08), (x, 0.0, 13.62))
    a = xa1 - 0.05
    b = xa0 + 0.05
    for x in (a, b):
        rail(t, p, (x, 0.0, 11.85), (x, 0.0, 10.40))
        rail(t, p, (x, 0.0, 10.40), (x, 0.76, 1.20))
        rail(t, p, (x, 0.76, 1.20), (x, 0.76, -0.30))
        rail(t, p, (x, 0.76, -0.30), (x, 1.52, -9.50))
    for x in (xb0 + 0.06, xb1 - 0.05):
        rail(t, p, (x, 1.52, -9.50), (x, 2.28, -0.30))
    rail(t, p, (a, 1.52, -9.50), (a, 1.52, -11.05))
    rail(t, p, (xb0 + 0.05, 1.52, -11.05), (a, 1.52, -11.05))
    rail(t, p, (xb0 + 0.06, 1.52, -11.05), (xb0 + 0.06, 1.52, -9.50))
    rail(t, p, (xb1 - 0.05, 2.28, -0.30), (xb1 - 0.05, 2.28, 1.45))
    rail(t, p, (xb0 + 0.05, 2.28, 1.45), (xb1 - 0.05, 2.28, 1.45))
    cv.reveals(t, "south", ZS, T, DOOR, p["jamb"], y_from=FL)
    cv.reveals(t, "east", E, T, SIDE, p["jamb"], y_from=FL)
    cv.reveals(t, "west", W, T, BDOOR, p["jamb"])

    t.inside()
    a, b, c, d = W + T, E - T, ZN + T, ZS - T
    t.wall("east", a, c, d, FL, NAVE_CEIL, p["nwest"], Y0=FL)
    t.wall("west", b, c, d, FL, NAVE_CEIL, p["neast"], SIDE, Y0=FL)
    t.wall("north", d, a, b, FL, NAVE_CEIL, p["nsouth"], DOOR, Y0=FL)
    t.wall("south", c, a, b, FL, NAVE_CEIL, p["nnorth"], Y0=FL)
    t.flat_up(a, b, c, d, FL + 0.02, p["nfloor"], whole=True)
    t.flat_up(a, b, c, d, NAVE_CEIL, p["nceil"], down=True, whole=True)
    for i in range(5):
        z = 4.20 - i * 2.10
        for s in (-1, 1):
            x = CX + s * 3.25
            t.box((x, FL + 0.44, z), (3.80, 0.06, 0.44), p["pew"], sides="SNEWU")
            t.box((x, FL + 0.74, z + 0.20), (3.80, 0.48, 0.06), p["pew"], sides="SNU")
            for e in (-1.82, 1.82):
                t.box((x + e, FL + 0.45, z + 0.02), (0.08, 0.90, 0.48), p["pew"], sides="SNEW")
    t.box((CX, FL + 0.17, -10.90), (E - W - 2 * T, 0.34, 4.60), p["carpet"], sides="SU")
    t.box((CX, FL + 0.085, -8.38), (5.20, 0.17, 0.44), p["wood"], sides="SEWU")
    t.box((CX - 1.80, FL + 0.90, -9.40), (0.90, 1.12, 0.70), p["pew"], sides="SNEWU")
    t.box((CX, FL + 1.99, -12.60), (4.60, 3.30, 0.85), p["organ"], sides="SEWU", per={q: p["pew"] for q in "EWU"})
    for w2, side, dx in (("east", -1, 0.03), ("west", -1, -0.03), ("east", 1, 0.03), ("west", 1, -0.03)):
        t.face(w2, ZS - T - 0.86, ZS - T - 0.02, FL, FL + 2.34, CX + side * 0.87 + dx, p["door"], whole=True)
    for w2, z in (("south", -0.07), ("north", -0.13)):
        t.face(w2, E - T - 0.83, E - T - 0.01, FL, FL + 2.24, z, p["door"], whole=True)
    # supper downstairs
    t.wall("east", a, c, d, 0.02, BC, p["cside"], BDOOR, Y0=0.02)
    t.face("west", c, d, 0.02, BC, b, p["cside"])
    t.face("north", a, b, 0.02, BC, d, p["cend"])
    t.face("south", a, b, 0.02, BC, c, p["cend"])
    t.flat_up(a, b, c, d, 0.03, p["cfloor"], whole=True)
    t.flat_up(a, b, c, d, BC, p["cceil"], down=True, whole=True)
    t.box((CX, 0.47, -12.60), (6.40, 0.90, 0.76), p["counter"], sides="SEWU", per={"E": p["wood"], "W": p["wood"], "U": p["ctop"]})
    t.box((CX + 4.40, 0.92, -12.60), (0.90, 1.80, 0.82), p["fridge"], sides="SEWU", per={q: p["jamb"] for q in "EWU"})
    for z in (-7.60, -2.00):
        for s in (-1, 1):
            x = CX + s * 2.80
            t.box((x, 0.74, z), (2.80, 0.06, 0.90), p["table"], sides="SNEWU", per={q: p["wood"] for q in "SNEW"})
            for lx in (-1.20, 1.20):
                t.box((x + lx, 0.37, z), (0.08, 0.70, 0.76), p["iron"], sides="SNEW")


ot.build(__file__, "oxgate_church_portico", {"": {"seed": 649}}, paint, model,
         "The portico church, painted: stone basement, buff brick, four columns and a pediment, slate roof, copper "
         "cupola, front steps and switchback ramp; the nave and the supper room downstairs walked in; blank message board.")
