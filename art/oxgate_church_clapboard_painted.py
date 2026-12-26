"""Walnut Street Gospel Hall, painted: white clapboard, pointed amber windows, a louvered belfry, plain oak inside.

Run with:  python3 art/build.py oxgate_church_clapboard_painted
Today's shape and solid (art/oxgate_church_clapboard.py). Someone has been in for Wednesday: the pantry shelves are
half stocked, a crate is open, the firewood is stacked for whoever needs it and a hymnbook is left on a back bench.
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

CX, W, E, ZN, ZS, T = -0.80, -5.80, 4.20, -9.00, 9.00, 0.28
FL, EAVE, RIDGE = 0.54, 4.30, 7.20
WHITE, TRIM, BRICK, AMBER = "#eceae0", "#f5f3ec", "#8e4a3b", "#e2bf73"
DOOR = [(CX, 1.70, FL, FL + 2.30)]
SIDE = [(0.90, 1.40, FL, FL + 2.24)]
WEST_W = (-6.40, -3.20, 0.00, 3.20, 6.40)
EAST_W = (-6.40, -3.20, 4.10, 6.80)
# the pantry lean-to
L0, L1, LZ0, LT, LB, LF = -5.60, 0.60, -12.20, 0.22, 2.48, 3.38
LDOOR = [(-10.60, 1.30, 0.0, 2.15)]


def clap(r, colour=WHITE):
    r.fill(colour)
    r.mottle(2.0, 1.2, 0.07)
    y = 0.0
    while y < r.mh:
        r.shade(r.box(0, y, r.mw, y + 0.028), "#6a6658", 0.5)
        r.light(r.box(0, y + 0.028, r.mw, y + 0.05), alpha=0.6)
        y += 0.18


def lancet(r, c, y0, spring, tip, w, day=False):
    h = w / 2
    shape = lambda g: r.poly([(c - h - g, y0 - g), (c + h + g, y0 - g), (c + h + g, spring), (c, tip + g * 1.6), (c - h - g, spring)])
    r.fill(TRIM, shape(0.11))
    r.shade((shape(0.035) - shape(0)).clip(0, 1), "#4a4030", 0.6)
    glass = shape(0)
    r.fill(AMBER, glass)
    r.fill("#c8984a", glass * op.ramp(r.noise(0.25, 0.3), 0.55, 0.7), 0.7)
    r.light(glass * op.ramp(r.Y, y0, tip), "#fff4cc", 0.35 if not day else 0.6)
    r.fill(TRIM, r.box(c - 0.025, y0, c + 0.025, tip) * glass)
    for k in (0.32, 0.64):
        y = y0 + (spring - y0) * k
        r.fill(TRIM, r.box(c - h, y - 0.025, c + h, y + 0.025))
    r.fill(TRIM, r.box(c - h - 0.12, y0 - 0.09, c + h + 0.12, y0))
    r.shade(r.box(c - h - 0.1, y0 - 0.16, c + h + 0.1, y0 - 0.09), "#3a3428", 0.45)
    if not day:
        op.glows(r, c - h, y0, c + h, spring)


def outside_wall(r):
    clap(r)
    r.fill(TRIM, r.box(0, FL - 0.03, r.mw, FL + 0.08))
    cv.brickwork(r.cut(0, 0, r.mw, FL - 0.03, name="base" + str(len(r.sheet.pieces))), BRICK)
    r.fill(TRIM, r.box(0, EAVE - 0.18, r.mw, EAVE))
    r.fill(TRIM, r.box(0, FL, 0.09, EAVE))
    r.fill(TRIM, r.box(r.mw - 0.09, FL, r.mw, EAVE))
    r.shade((1 - op.ramp(r.Y, FL, 1.8)) * r.noise(0.9, 0.5), "#6a6048", 0.35)
    for _ in range(int(r.mw / 2.5)):
        r.drip(float(r.rng.uniform(0.3, r.mw - 0.3)), EAVE - 0.18, float(r.rng.uniform(0.6, 2.2)), 0.2, "#7a745e", 0.25)


def paint(s, st):
    p = {}
    wide, long = E - W, ZS - ZN
    p["front"] = r = ot.block(s, "front", wide, EAVE, 56)
    outside_wall(r)
    u = CX - W
    r.fill(TRIM, r.box(u - 1.03, FL, u + 1.03, FL + 2.44))
    for x in (-3.10, 3.10):
        lancet(r, u + x, FL + 1.0, FL + 2.36, FL + 3.0, 0.96)
    p["back"] = r = ot.block(s, "back", wide, EAVE, 36)
    outside_wall(r)
    p["west"] = r = ot.block(s, "west", long, EAVE, 44)
    outside_wall(r)
    for z in WEST_W:
        lancet(r, z - ZN, FL + 1.0, FL + 2.40, FL + 3.08, 1.0)
    p["east"] = r = ot.block(s, "east", long, EAVE, 44)
    outside_wall(r)
    for z in EAST_W:
        lancet(r, ZS - z, FL + 1.0, FL + 2.40, FL + 3.08, 1.0)
    r.fill(TRIM, r.box(ZS - 0.90 - 0.82, FL, ZS - 0.90 + 0.82, FL + 2.38))
    p["gable"] = r = ot.block(s, "gable", wide, RIDGE - EAVE, 52)
    clap(r)
    lancet(r, CX - W, 0.40, 1.25, 1.78, 0.68)
    r.drip(CX - W, 0.28, 0.3, 0.5, "#7a745e", 0.3)
    p["ngable"] = r = ot.block(s, "north gable", wide, RIDGE - EAVE, 24)
    clap(r)
    p["shingle"] = r = ot.block(s, "shingles", 18.72, 6.2, 34)
    op.shingles(r, "#4a4d52")
    r.shade(r.noise(2.0, 1.0) ** 2, "#4a5a34", 0.3)
    for x in (3.0, 9.5, 14.0):
        r.fill("#62656a", r.box(x, float(r.rng.uniform(0.8, 4.0)), x + 0.7, 4.6 if x > 9 else 4.2) * r.noise(0.2, 0.2), 0.5)
    p["trim"] = ot.flat(s, "trim", TRIM, 0.07)
    p["brick"] = r = ot.strip(s, "brick", 3.0, 0.54, 60)
    cv.brickwork(r, BRICK)
    p["deck"] = r = ot.block(s, "porch deck", 3.5, 1.8, 40)
    r.fill("#7a5c40")
    r.mottle(1.0, 0.2, 0.16)
    for k in range(22):
        r.shade(r.box(0.16 * k, 0, 0.16 * k + 0.014, 1.8), "#2a1c10", 0.6)
    p["step"] = r = ot.block(s, "concrete", 2.3, 1.6, 36)
    r.fill("#a8a398")
    r.mottle(0.6, 0.4, 0.17)
    p["iron"] = ot.flat(s, "iron", "#25282c", 0.14)
    p["brass"] = ot.flat(s, "brass", "#c89f3c", 0.14)
    p["belfry"] = r = ot.block(s, "belfry base", 1.72, 1.26, 60)
    clap(r)
    r.fill(TRIM, r.box(0, 0, 0.12, 1.26))
    r.fill(TRIM, r.box(1.60, 0, 1.72, 1.26))
    p["louvre"] = r = ot.block(s, "louvres", 1.66, 0.76, 70)
    r.fill("#35393e")
    for k in range(5):
        r.fill("#d8d6cc", r.box(0, 0.06 + 0.14 * k, 1.66, 0.11 + 0.14 * k))
        r.shade(r.box(0, 0.02 + 0.14 * k, 1.66, 0.06 + 0.14 * k), "#08090a", 0.6)
    for x in (0.0, 1.52):
        r.fill(TRIM, r.box(x, 0, x + 0.14, 0.76))
    p["spire"] = r = ot.block(s, "spire", 1.84, 1.1, 50)
    op.shingles(r, "#45484c", 0.17, 0.2)
    p["board"] = r = ot.block(s, "message board", 1.72, 0.98, 60)
    r.fill(TRIM)
    r.fill("#f0ece0", r.box(0.08, 0.08, 1.64, 0.90))
    r.raised(0.08, 0.08, 1.64, 0.90, 0.03, sunk=True)
    for k in range(3):
        r.fill("#b8b2a0", r.box(0.14, 0.27 + 0.19 * k, 1.58, 0.282 + 0.19 * k))
    p["lean"] = r = ot.block(s, "pantry wall", L1 - L0, LF, 40)
    clap(r)
    u = L1 - (L0 + L1) / 2
    r.fill(TRIM, r.box(u - 0.78, 0.97, u + 0.78, 2.01))
    ot.glazing(r, u - 0.68, 1.07, u + 0.68, 1.93, 2, TRIM, False)
    r.shade((1 - op.ramp(r.Y, 0.0, 1.0)) * r.noise(0.5, 0.4), "#6a6048", 0.4)
    p["leanside"] = r = ot.block(s, "pantry side", 3.2, LF, 40)
    clap(r)
    r.fill(TRIM, r.box(0.82, 0, 2.38, 2.24))
    r.shade((1 - op.ramp(r.Y, 0.0, 1.0)) * r.noise(0.5, 0.4), "#6a6048", 0.4)
    p["logs"] = r = ot.block(s, "log ends", 2.7, 1.44, 56)
    r.fill("#2c2014")
    for row in range(6):
        for k in range(12):
            x, y = 0.15 + 0.215 * k + 0.1 * (row % 2), 0.22 + 0.19 * row
            if row == 5 and k % 3:
                continue
            r.fill("#5a422c", r.oval(x, y, 0.105, 0.1))
            r.fill(("#8f6944", "#b08a5a", "#7a5434")[int(r.rng.integers(3))], r.oval(x, y, 0.08, 0.076))
            r.fill("#5a3a22", r.oval(x, y, 0.02, 0.02))
    r.fill("#4e3622", r.box(0, 0, 2.7, 0.14))
    for x in (0.0, 2.6):
        r.fill("#4e3622", r.box(x, 0, x + 0.1, 1.44))
    p["bark"] = r = ot.block(s, "bark", 2.7, 0.64, 24)
    r.fill("#5a422c")
    r.mottle(0.1, 0.6, 0.25)

    # indoors
    p["in_side"] = r = ot.block(s, "nave west", long - 2 * T, EAVE - FL, 36)
    hm.wall_in(r, "#e8e3d3", "#c8bfa4", 1.0)
    for z in WEST_W:
        lancet(r, z - (ZN + T), 1.0, 2.40, 3.08, 1.0, True)
    p["in_east"] = r = ot.block(s, "nave east", long - 2 * T, EAVE - FL, 36)
    hm.wall_in(r, "#e8e3d3", "#c8bfa4", 1.0)
    for z in EAST_W:
        lancet(r, z - (ZN + T), 1.0, 2.40, 3.08, 1.0, True)
    p["in_front"] = r = ot.block(s, "nave south", wide - 2 * T, EAVE - FL, 36)
    hm.wall_in(r, "#e8e3d3", "#c8bfa4", 1.0)
    u = (E - T) - CX
    for x in (-3.10, 3.10):
        lancet(r, u + x, 1.0, 2.36, 3.0, 0.96, True)
    hm.poster(r, u + 1.3, 1.5, 0.6, 0.8, "#f0ead8", "#5a4632")
    p["in_back"] = r = ot.block(s, "nave north", wide - 2 * T, EAVE - FL, 36)
    hm.wall_in(r, "#e8e3d3", "#c8bfa4", 1.0)
    c = CX - (W + T)
    r.fill("#6e5034", r.box(c - 0.07, 1.6, c + 0.07, 3.2) + r.box(c - 0.45, 2.6, c + 0.45, 2.74))
    r.fill("#3a2a1c", r.box(c + 1.9, 1.7, c + 2.6, 2.5))
    for k, t in enumerate(("12", "47", "8")):
        r.letters(t, c + 2.25, 2.25 - 0.22 * k, 0.15, "#f0ead8", thick=0.22, thin=0.16, serif=False)
    p["in_gable"] = r = ot.block(s, "nave gable", wide - 2 * T, RIDGE - EAVE, 20)
    clap(r, "#e8e3d3")
    p["rafters"] = r = ot.block(s, "nave roof", 18.0, 5.8, 22)
    r.fill("#8a6c48")
    r.mottle(2.0, 0.4, 0.18)
    for k in range(17):
        r.shade(r.box(0, 0.35 * k, 18, 0.35 * k + 0.04), "#3a2814", 0.55)
    for k in range(13):
        r.fill("#4e3622", r.box(1.5 * k, 0, 1.5 * k + 0.14, 5.8))
    p["floor"] = r = ot.block(s, "floor", wide - 2 * T, long - 2 * T, 30)
    r.fill("#6e5034")
    r.mottle(1.5, 0.2, 0.18)
    for k in range(int((wide - 2 * T) / 0.22)):
        r.shade(r.box(0.22 * k, 0, 0.22 * k + 0.015, long), "#2a1c10", 0.6)
    c = CX - (W + T)
    r.shade(r.oval(c, 9.0, 0.7, 8.0, 0.8), "#c8a878", 0.18)
    p["oak"] = r = ot.strip(s, "oak", 2.9, 0.4, 50)
    r.fill("#7d5532")
    r.mottle(0.8, 0.06, 0.18)
    r.shade(r.box(0, 0.19, 2.9, 0.21), "#2a1808", 0.5)
    p["timber"] = ot.flat(s, "timber", "#4e3622", 0.16)
    p["red"] = ot.flat(s, "hymnbook", "#8a2f2a", 0.12)
    p["globe"] = r = ot.flat(s, "globe", "#f8f0d2", 0.02)
    op.glows(r, 0.05, 0.05, 0.95, 0.65)
    p["pin"] = r = ot.block(s, "pantry in", L1 - L0 - 2 * LT, 2.6, 36)
    hm.wall_in(r, "#e8e3d3")
    ot.glazing(r, 2.18, 1.07, 3.54, 1.93, 2, TRIM, False, True)
    p["pside"] = r = ot.block(s, "pantry side in", 2.76, 2.6, 36)
    hm.wall_in(r, "#e8e3d3")
    hm.poster(r, 0.4, 1.4, 0.6, 0.8, "#f0ead8", "#487c4b")
    p["shelves"] = r = ot.block(s, "pantry shelves", 2.2, 1.8, 60)
    hm.goods(r, 0.46, "#4e3622", ("#b43d32", "#cf9e38", "#487c4b", "#d8cdb0"))
    p["crate"] = r = ot.block(s, "crate", 0.76, 0.40, 60)
    r.fill("#8f6944")
    for k in range(3):
        r.shade(r.box(0, 0.13 * k, 0.76, 0.13 * k + 0.025), "#3a2814", 0.7)
    p["jamb"] = ot.flat(s, "jamb", "#e0ddd0", 0.1)
    p["door"] = r = ot.block(s, "door leaf", 0.78, 2.24, 56)
    r.fill("#4c3220")
    r.mottle(0.1, 0.8, 0.18)
    for y in (0.2, 1.2):
        r.raised(0.1, y, 0.68, y + 0.82, 0.04, sunk=True)
    r.fill("#c89f3c", r.oval(0.66, 1.1, 0.035, 0.035))
    return p


def both(t, r, pts, at):
    """A thin thing seen from both sides."""
    sh.shape(t, r, pts, at, 0.95)
    sh.shape(t, r, [pts[1], pts[0], pts[3], pts[2]], [at[1], at[0], at[3], at[2]], 0.95)


def rail(t, p, a, b, h=0.90):
    """Two bars from a to b (x, y, z of the floor) and their posts."""
    at = [(0, 0), (1, 0), (1, 0.6), (0, 0.6)]
    for y in (h, h * 0.5):
        both(t, p["iron"], [(a[0], a[1] + y - 0.03, a[2]), (b[0], b[1] + y - 0.03, b[2]), (b[0], b[1] + y + 0.025, b[2]), (a[0], a[1] + y + 0.025, a[2])], at)
    L = ((b[0] - a[0]) ** 2 + (b[2] - a[2]) ** 2) ** 0.5
    n = max(2, int(round(L / 2.0)) + 1)
    dx, dz = (b[0] - a[0]) / L, (b[2] - a[2]) / L
    for i in range(n):
        k = i / (n - 1)
        x, y, z = (a[j] + (b[j] - a[j]) * k for j in range(3))
        both(t, p["iron"], [(x - dx * 0.03, y, z - dz * 0.03), (x + dx * 0.03, y, z + dz * 0.03), (x + dx * 0.03, y + h, z + dz * 0.03), (x - dx * 0.03, y + h, z - dz * 0.03)], at)


def gable(t, r, x0, x1, xm, ye, yr, z, north, u0=0.0, y0=None):
    a, b = (x1, x0) if north else (x0, x1)
    y0 = ye if y0 is None else y0
    sh.shape(t, r, [(a, ye, z), (b, ye, z), (xm, yr, z)], [(abs(a - (x1 if north else x0)) + u0, ye - y0), (abs(b - (x1 if north else x0)) + u0, ye - y0), ((x1 - x0) / 2 + u0, yr - y0)])


def model(t, p, st, far):
    none = ()
    # the meeting house
    t.wall("south", ZS, W, E, 0, EAVE, p["front"], none if far else DOOR)
    t.wall("north", ZN, W, E, 0, EAVE, p["back"])
    t.face("west", ZN, ZS, 0, EAVE, W, p["west"])
    t.wall("east", E, ZN, ZS, 0, EAVE, p["east"], none if far else SIDE)
    gable(t, p["gable"], W, E, CX, EAVE, RIDGE, ZS, False)
    gable(t, p["ngable"], W, E, CX, EAVE, RIDGE, ZN, True)
    z0, z1 = ZN - 0.36, ZS + 0.36
    slope = (RIDGE - EAVE) / 5.0
    ye = EAVE - slope * 0.42
    for s in (-1, 1):
        x = CX + s * 5.42
        za, zb = (z1, z0) if s > 0 else (z0, z1)
        sh.shape(t, p["shingle"], [(x, ye + 0.16, za), (x, ye + 0.16, zb), (CX, RIDGE + 0.16, zb), (CX, RIDGE + 0.16, za)], [(0, 0), (18.72, 0), (18.72, 6.2), (0, 6.2)])
        for z, north in () if far else ((z1, False), (z0, True)):                 # the bargeboards
            pts = [(x, ye - 0.06, z), (CX, RIDGE - 0.06, z), (CX, RIDGE + 0.17, z), (x, ye + 0.17, z)]
            if (s > 0) != north:
                pts = [pts[1], pts[0], pts[3], pts[2]]
            sh.shape(t, p["trim"], pts, [(0, 0), (1, 0), (1, 0.6), (0, 0.6)])
        if not far:
            sh.shape(t, p["jamb"], [(x, ye, zb), (x, ye, za), (CX + s * 5.0, EAVE, za), (CX + s * 5.0, EAVE, zb)], [(0, 0), (1, 0), (1, 0.6), (0, 0.6)], 0.7)
    # the belfry
    bz = 5.40
    t.box((CX, 6.83, bz), (1.72, 1.26, 1.72), p["belfry"], sides="SNEW")
    if not far:
        t.box((CX, 7.50, bz), (1.88, 0.09, 1.88), p["trim"], sides="SNEWUD")
    t.box((CX, 7.90, bz), (1.66, 0.72, 1.66), p["louvre"], sides="SNEW")
    if not far:
        t.box((CX, 8.30, bz), (1.92, 0.09, 1.92), p["trim"], sides="SNEWUD")
    lo = cv.ordered(cv.square(CX, bz, 1.84, 1.84))
    for i in range(4):
        a, b = lo[i], lo[(i + 1) % 4]
        sh.shape(t, p["spire"], [(a[0], 8.34, a[1]), (b[0], 8.34, b[1]), (CX, 8.96, bz)], [(0, 0), (1.84, 0), (0.92, 1.1)])
    if not far:
        t.box((CX, 8.91, bz), (0.08, 0.18, 0.08), p["brass"], sides="SNEW")
    # the porch
    s0, s1 = ZS, ZS + 1.70
    for way, at, a, b in (("south", s1, CX - 1.70, CX + 1.70), ("east", CX + 1.70, s0, s1), ("west", CX - 1.70, s0, s1)):
        t.face(way, a, b, 0, 0.48, at, p["brick"])
    t.box((CX, FL - 0.03, (s0 + s1) / 2), (3.52, 0.06, 1.78), p["deck"], sides="SU" if far else "SEWU")
    for s in (-1, 1):
        t.box((CX + s * 1.48, FL + 1.25, s1 - 0.18), (0.16, 2.50, 0.16), p["trim"], sides="SE" if far else "SNEW")
    gable(t, p["trim"], CX - 1.74, CX + 1.74, CX, 3.04, 3.84, s1 + 0.14, False)
    for s in (-1, 1):
        x = CX + s * 1.90
        za, zb = (s1 + 0.22, s0 - 0.04) if s > 0 else (s0 - 0.04, s1 + 0.22)
        sh.shape(t, p["spire"], [(x, 3.08, za), (x, 3.08, zb), (CX, 3.96, zb), (CX, 3.96, za)], [(0, 0), (1.84, 0), (1.84, 1.1), (0, 1.1)])
        if far:
            continue
        pts = [(x, 2.96, s1 + 0.22), (CX, 3.84, s1 + 0.22), (CX, 3.96, s1 + 0.22), (x, 3.08, s1 + 0.22)]
        if s > 0:
            pts = [pts[1], pts[0], pts[3], pts[2]]
        sh.shape(t, p["trim"], pts, [(0, 0), (1, 0), (1, 0.6), (0, 0.6)])
        if not far:                                                             # under the porch hood
            sh.shape(t, p["jamb"], [(x, 2.96, zb), (x, 2.96, za), (CX, 3.84, za), (CX, 3.84, zb)], [(0, 0), (1, 0), (1, 0.6), (0, 0.6)], 0.7)
    for i in range(2):
        top, z = FL - (i + 1) * 0.18, s1 + (i + 0.5) * 0.30
        t.box((CX, top / 2, z), (2.30, top, 0.30), p["step"], sides="U" if far else "SEWU")
    # the ramp on the east side
    r0, r1 = E + 0.04, E + 1.44
    conc = p["step"]
    sh.shape(t, conc, [(r0, 0.0, 8.60), (r1, 0.0, 8.60), (r1, FL, 2.00), (r0, FL, 2.00)], [(0, 0), (1.4, 0), (1.4, 1.6), (0, 1.6)])
    if not far:
        sh.shape(t, conc, [(r1, 0.0, 8.60), (r1, 0.0, 2.00), (r1, FL, 2.00)], [(0, 0), (2.3, 0), (2.3, 0.54)])
        t.flat_up(r0, r1, 8.60, 10.10, 0.04, conc, whole=True)
    t.box(((r0 + r1) / 2, FL / 2, 0.90), (1.40, FL, 2.20), conc, sides="U" if far else "NEU")
    # the message board
    bx, bz2 = CX - 4.45, ZS + 1.85
    for x in () if far else (bx - 0.74, bx + 0.74):
        t.box((x, 0.45, bz2), (0.11, 0.90, 0.11), p["trim"], sides="SNEW")
    t.box((bx, 1.32, bz2), (1.72, 0.98, 0.15), p["board"], sides="S" if far else "SNEW", per={"E": p["trim"], "W": p["trim"]})
    if not far:
        t.box((bx, 1.87, bz2), (1.92, 0.12, 0.28), p["spire"], sides="SNEWU")
    # the pantry lean-to and the firewood
    zm = (LZ0 + ZN) / 2
    t.wall("north", LZ0, L0, L1, 0, LB, p["lean"], Y0=0.0)
    t.wall("west", L0, LZ0, ZN, 0, LB, p["leanside"], none if far else LDOOR, Y0=0.0)
    t.face("east", LZ0, ZN, 0, LB, L1, p["leanside"], None, None, 0.0)
    for way, x in (("west", L0), ("east", L1)):
        pts = [(x, LB, LZ0), (x, LB, ZN), (x, LF, ZN)]
        at = [(0, LB), (3.2, LB), (3.2, LF)]
        if way == "east":
            pts, at = [(x, LB, ZN), (x, LB, LZ0), (x, LF, ZN)], [(0, LB), (3.2, LB), (0, LF)]
        sh.shape(t, p["leanside"], pts, at)
    xa, xb = L0 - 0.25, E - 0.20
    k = (LF - LB) / 3.20
    za, ya = LZ0 - 0.26, LB - k * 0.26
    sh.shape(t, p["shingle"], [(xb, ya + 0.14, za), (xa, ya + 0.14, za), (xa, LF + 0.14, ZN), (xb, LF + 0.14, ZN)], [(0, 0), (9.0, 0), (9.0, 3.5), (0, 3.5)])
    sh.shape(t, p["trim"], [(xb, ya, za), (xa, ya, za), (xa, ya + 0.14, za), (xb, ya + 0.14, za)], [(0, 0), (1, 0), (1, 0.6), (0, 0.6)])
    for x, way in () if far else ((xa, "west"), (xb, "east")):
        pts = [(x, ya, za), (x, LF, ZN), (x, LF + 0.14, ZN), (x, ya + 0.14, za)]
        if way == "east":
            pts = [pts[1], pts[0], pts[3], pts[2]]
        sh.shape(t, p["trim"], pts, [(0, 0), (1, 0), (1, 0.6), (0, 0.6)])
    for z in () if far else (LZ0 + 0.14, ZN - 0.20):
        h = LB + k * (z - LZ0)
        t.box((xb - 0.16, h / 2, z), (0.14, h, 0.14), p["trim"], sides="SNEW")
    f0, f1 = L1 + 0.30, xb - 0.40
    t.box(((f0 + f1) / 2, 0.72, -10.55), (f1 - f0, 1.44, 0.64), p["logs"], sides="NU" if far else "SNEWU", per={"E": p["bark"], "W": p["bark"], "U": p["bark"]})
    if far:
        return
    for x in (CX - 1.64, CX + 1.64):                                             # porch rails
        rail(t, p, (x, FL, s0 + 0.04), (x, FL, s1 - 0.06))
    for s in (-1, 1):
        rail(t, p, (CX + s * 1.64, FL, s1 - 0.06), (CX + s * 1.15, FL, s1 - 0.06))
        rail(t, p, (CX + s * 1.10, FL, s1 - 0.06), (CX + s * 1.10, 0.0, s1 + 0.68))
    for x, zend in ((r1 - 0.06, -0.15), (r0 + 0.06, 1.70)):                      # ramp rails
        rail(t, p, (x, 0.0, 10.05), (x, 0.0, 8.60))
        rail(t, p, (x, 0.0, 8.60), (x, FL, 2.00))
        rail(t, p, (x, FL, 2.00), (x, FL, zend))
    rail(t, p, (r0 + 0.06, FL, -0.15), (r1 - 0.06, FL, -0.15))
    cv.reveals(t, "south", ZS, T, DOOR, p["jamb"], y_from=FL)
    cv.reveals(t, "east", E, T, SIDE, p["jamb"], y_from=FL)
    cv.reveals(t, "west", L0, LT, LDOOR, p["jamb"])

    t.inside()
    a, b, c, d = W + T, E - T, ZN + T, ZS - T
    t.wall("east", a, c, d, FL, EAVE, p["in_side"], Y0=FL)
    t.wall("west", b, c, d, FL, EAVE, p["in_east"], SIDE, Y0=FL)
    t.wall("north", d, a, b, FL, EAVE, p["in_front"], DOOR, Y0=FL)
    t.wall("south", c, a, b, FL, EAVE, p["in_back"], Y0=FL)
    gable(t, p["in_gable"], a, b, CX, EAVE, RIDGE - 0.16, c, False)
    gable(t, p["in_gable"], a, b, CX, EAVE, RIDGE - 0.16, d, True)
    for s in (-1, 1):
        x = CX + s * 5.0
        za, zb = (c, d) if s > 0 else (d, c)
        sh.shape(t, p["rafters"], [(x, EAVE - 0.01, za), (x, EAVE - 0.01, zb), (CX, RIDGE, zb), (CX, RIDGE, za)], [(0, 0), (18, 0), (18, 5.8), (0, 5.8)], 0.85)
    t.flat_up(a, b, c, d, FL, p["floor"], whole=True)
    for z in (-5.60, -1.60, 2.40, 6.00):
        t.box((CX, EAVE - 0.08, z), (10.0 - 2 * T, 0.16, 0.16), p["timber"], sides="SND")
    for z in (-5.60, -1.60, 2.40):
        for s in (-1, 1):
            x = CX + s * 2.15
            t.box((x, 3.64, z), (0.04, 1.16, 0.04), p["iron"], sides="SE")
            t.box((x, 2.94, z), (0.24, 0.24, 0.24), p["globe"], sides="SNEWUD")
    for z in (5.60, 3.60, -1.40, -3.40, -5.40):
        for s in (-1, 1):
            x = CX + s * 2.55
            t.box((x, FL + 0.44, z), (2.90, 0.06, 0.40), p["oak"], sides="SNEWU")
            t.box((x, FL + 0.72, z + 0.18), (2.90, 0.34, 0.05), p["oak"], sides="SNU")
            for e in (-1.36, 1.36):
                t.box((x + e, FL + 0.43, z + 0.02), (0.07, 0.86, 0.42), p["oak"], sides="SNEW")
    t.box((CX + 2.9, FL + 0.50, 5.55), (0.22, 0.06, 0.16), p["red"], sides="SNEWU")
    t.box((CX, FL + 0.11, -7.75), (6.40, 0.22, 1.90), p["deck"], sides="SEWU")
    t.box((CX, FL + 0.76, -7.25), (0.64, 1.08, 0.48), p["oak"], sides="SNEW")
    t.box((CX, FL + 1.32, -7.25), (0.76, 0.06, 0.56), p["timber"], sides="SNEWU")
    t.box((CX - 1.45, FL + 0.48, ZS - 0.78), (0.12, 0.96, 0.12), p["timber"], sides="SNEW")
    t.box((CX - 1.45, FL + 1.08, ZS - 0.78), (0.34, 0.26, 0.28), p["timber"], sides="SNEWU")
    for x, way in ((CX - 0.82, "east"), (CX + 0.82, "west")):                    # the doors, pinned open
        for w2, dx in (("east", 0.03), ("west", -0.03)):
            t.face(w2, ZS - T - 0.80, ZS - T - 0.02, FL, FL + 2.24, x + dx, p["door"], whole=True)
    for w2, z in (("south", 0.25), ("north", 0.19)):
        t.face(w2, E - T - 0.75, E - T - 0.01, FL, FL + 2.18, z, p["door"], whole=True)
    # the pantry
    a, b, c = L0 + LT, L1 - LT, LZ0 + LT
    t.wall("south", c, a, b, 0.04, 2.60, p["pin"], Y0=0.0)
    t.wall("east", a, c, ZN, 0.04, 2.60, p["pside"], LDOOR, Y0=0.0)
    t.face("west", c, ZN, 0.04, 2.60, b, p["pside"], None, None, 0.0)
    t.wall("north", ZN - 0.01, a, b, 0.04, LF, p["pin"], Y0=0.0)
    sh.shape(t, p["rafters"], [(a, LB, c), (b, LB, c), (b, LF, ZN), (a, LF, ZN)], [(0, 0), (6, 0), (6, 3), (0, 3)], 0.8)
    t.flat_up(a, b, c, ZN, 0.04, p["step"], whole=True)
    t.box((L1 - 0.56, 0.90, -10.50), (0.52, 1.80, 2.20), p["shelves"], sides="SNWU", per={q: p["timber"] for q in "SNU"})
    zm = (L0 + L1) / 2
    for dx in (-0.60, 0.30):
        t.box((zm + dx, 0.24, -11.40), (0.76, 0.40, 0.56), p["crate"], sides="SNEWU")


ot.build(__file__, "oxgate_church_clapboard", {"": {"seed": 648}}, paint, model,
         "Walnut Street Gospel Hall, painted: white clapboard meeting house with pointed amber windows, louvered belfry, "
         "porch, steps and ramp, the plain oak nave and the pantry lean-to with firewood walked in; blank message board.")
