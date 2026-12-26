"""Oxgate's steel footbridge over the railroad, painted: the Warren trusses, both switchback stairs and the long ramps.

Run with:  python3 art/build.py oxgate_footbridge_painted
Today's size and solid (art/oxgate_footbridge.py). The county repainted half of it and stopped: fresh green patches over
rust, a chalk hopscotch on one landing, gum on the deck, a lost mitten by the east stairs.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import oc_painter as op
import oc_shape as sh
import oc_trade as ot
from oxgate_footbridge import DECK_Y, E, LX, TOP_Y, W, WZ

GREEN, DARK, RUST, CONC = "#4d6b5c", "#33463e", "#8a4f2c", "#9a968c"


def steel(r, colour, rust, rivets=0.0):
    r.fill(colour)
    r.mottle(1.2, 0.4, 0.12)
    r.shade(r.noise(0.7, 0.25).clip(0, 1) ** 3, RUST, rust)
    if rivets:
        x = 0.1
        while x < r.mw:
            for y in (0.06, r.mh - 0.06):
                r.shade(r.oval(x + 0.02, y - 0.02, 0.035, 0.035), "#16201c", 0.6)
                r.light(r.oval(x, y, 0.028, 0.028), "#d0e0d4", 0.5)
            x += rivets


def paint(s, st):
    p = {}
    p["deck"] = r = ot.strip(s, "deck", 10.0, 4.0)
    r.fill("#8c887e")
    r.mottle(1.5, 1.2, 0.12)
    for k in range(5):
        r.shade(r.box(2 * k, 0, 2 * k + 0.05, 4), "#33302a", 0.55)
    r.shade(r.box(0, 1.3, 10, 2.7, 0.7), "#5a5248", 0.3)
    for y in (0.0, 3.82):
        r.fill("#d0a62c", r.box(0, y, 10, y + 0.18), 0.85)
    for _ in range(70):
        r.fill("#3c3a36" if r.rng.random() < 0.6 else "#c8c2b4", r.oval(float(r.rng.uniform(0.2, 9.8)), float(r.rng.uniform(0.3, 3.7)), 0.04, 0.035), 0.8)
    r.fill("#a8362c", r.poly([(7.1, 0.5), (7.32, 0.52), (7.3, 0.82), (7.2, 0.7), (7.08, 0.8)]))      # the mitten
    p["under"] = r = ot.strip(s, "underside", 10.0, 4.0, 40)
    r.fill("#54584f")
    r.mottle(1.5, 1.5, 0.15)
    for k in range(4):
        r.fill(DARK, r.box(2.5 * k, 0, 2.5 * k + 0.25, 4))
    r.drip(3.7, 3.8, 3.0, 0.3, RUST, 0.45)
    p["girder"] = r = ot.strip(s, "girder", 10.0, 0.46)
    steel(r, DARK, 0.8, 0.3)
    r.light(r.box(0, 0.4, 10, 0.46), "#c0d8c8", 0.35)
    r.fill("#5d8570", r.box(6.0, 0.0, 8.3, 0.46), 0.6)                                               # the new paint
    for x in (1.2, 4.5, 9.3):
        r.drip(x, 0.44, 0.4, 0.14, RUST, 0.6)
        r.fill("#e8e4d8", r.oval(x + 0.5, 0.38, 0.05, 0.08), 0.8)
    p["chord"] = r = ot.strip(s, "chord", 10.0, 0.24)
    steel(r, GREEN, 0.7, 0.3)
    p["post"] = r = ot.block(s, "truss post", 0.2, 3.3, 80)
    steel(r, GREEN, 0.6)
    r.shade(r.box(0.14, 0, 0.2, 3.3), "#16201c", 0.5)
    y = 0.15
    while y < 3.2:
        r.light(r.oval(0.07, y, 0.025, 0.025), "#d0e0d4", 0.6)
        y += 0.28
    r.shade(1 - op.ramp(r.Y, 0, 0.7), RUST, 0.6)
    p["rail"] = r = ot.strip(s, "handrail", 6.0, 0.12, 40)
    r.fill("#aab4b0")
    r.mottle(0.6, 0.1, 0.16)
    p["bar"] = r = ot.strip(s, "rail bar", 6.0, 0.12, 40)
    steel(r, GREEN, 0.6)
    p["hazard"] = r = ot.strip(s, "clearance stripes", 4.0, 0.16, 80)
    r.fill("#e0b42c")
    for k in range(8):
        r.fill("#24221e", r.poly([(0.5 * k, 0), (0.5 * k + 0.25, 0), (0.5 * k + 0.4, 0.16), (0.5 * k + 0.15, 0.16)]))
    r.mottle(0.5, 0.2, 0.15)
    p["ramp"] = r = ot.strip(s, "ramp", 6.0, 2.0)
    r.fill("#928e84")
    r.mottle(0.8, 0.6, 0.12)
    for k in range(30):
        r.shade(r.box(0.2 * k, 0.15, 0.2 * k + 0.035, 1.85), "#3c3830", 0.3)
    for y in (0.0, 1.88):
        r.fill("#d0a62c", r.box(0, y, 6, y + 0.12), 0.8)
    r.shade(r.box(0, 0.7, 6, 1.3, 0.4), "#54483a", 0.25)
    p["landing"] = r = ot.block(s, "landing", 2.0, 4.2, 56)
    r.fill("#928e84")
    r.mottle(0.6, 0.8, 0.13)
    for k in range(5):                                                                               # hopscotch
        y = 0.6 + 0.48 * k
        for a in ((0.75,) if k % 2 == 0 else (0.5, 1.0)):
            r.fill("#ece4f0", r.box(a, y, a + 0.5, y + 0.46), 0.75)
            r.fill("#928e84", r.box(a + 0.05, y + 0.05, a + 0.45, y + 0.41))
    r.fill("#e8c0c8", r.oval(1.0, 3.35, 0.4, 0.3), 0.6)
    p["stair"] = r = ot.block(s, "stair", 6.95, 2.2, 56)
    r.fill("#8c887e")
    r.mottle(0.6, 0.6, 0.12)
    for k in range(20):
        x = 6.95 * k / 20
        r.shade(r.box(x, 0, x + 0.09, 2.2), "#1c1a16", 0.65)
        r.fill("#d0a62c", r.box(x + 0.25, 0.08, x + 0.34, 2.12), 0.85)
    p["side"] = r = ot.strip(s, "slab edge", 6.0, 0.26, 40)
    steel(r, DARK, 0.7, 0.4)
    p["column"] = r = ot.block(s, "column", 0.4, 6.6, 40)
    steel(r, DARK, 0.6)
    r.light(r.box(0.05, 0, 0.12, 6.6), "#a8c0b0", 0.4)
    r.shade(1 - op.ramp(r.Y, 0, 1.0), RUST, 0.7)
    p["pier"] = r = ot.strip(s, "pedestal", 4.0, 1.2, 60)
    r.fill(CONC)
    r.mottle(0.5, 0.5, 0.14)
    for x in (0.7, 1.9, 3.3):
        r.drip(x, 1.2, 0.8, 0.2, RUST, 0.45)
    r.shade((1 - op.ramp(r.Y, 0, 0.55)) * (0.4 + 0.6 * r.noise(0.4, 0.2)), "#4a4a2c", 0.6)
    p["lamp"] = r = ot.flat(s, "lamp", "#f4ecc8", 0.05)
    op.glows(r, 0.05, 0.05, 0.95, 0.65)
    return p


def quad2(t, r, pts, mw, mh):
    """A thin flat bar, seen from both sides."""
    at = [(0, 0), (mw, 0), (mw, mh), (0, mh)]
    sh.shape(t, r, pts, at, 0.93)
    sh.shape(t, r, [pts[1], pts[0], pts[3], pts[2]], at, 0.93)


def bar(t, r, a, b, w):
    """A slanted or level bar in an upright plane from a to b, w tall."""
    L = math.dist(a, b)
    quad2(t, r, [(a[0], a[1] - w / 2, a[2]), (b[0], b[1] - w / 2, b[2]), (b[0], b[1] + w / 2, b[2]), (a[0], a[1] + w / 2, a[2])],
          min(L, r.mw), r.mh)


def post(t, r, x, z, y0, y1, w, along_x=True, mh=None):
    dx, dz = (w / 2, 0) if along_x else (0, w / 2)
    quad2(t, r, [(x - dx, y0, z - dz), (x + dx, y0, z + dz), (x + dx, y1, z + dz), (x - dx, y1, z - dz)], r.mw, mh or r.mh)


PLACED = set()


def rail(t, p, a, b):
    """The guard rail above the walking line a-b."""
    for h, w, r in ((1.05, 0.09, p["rail"]), (0.55, 0.07, p["bar"])):
        bar(t, r, (a[0], a[1] + h, a[2]), (b[0], b[1] + h, b[2]), w)
    n = max(1, round(math.dist(a, b) / 9.0))
    for k in range(n + 1):
        f = k / n
        x, y, z = (a[i] + (b[i] - a[i]) * f for i in range(3))
        spot = (round(x), round(y), round(z), t)
        if spot in PLACED:                                                        # a corner two rails share
            continue
        PLACED.add(spot)
        dx, dz = (0.07, 0.0) if abs(b[0] - a[0]) > abs(b[2] - a[2]) else (0.0, 0.07)     # a tapered stake
        q = [(x - dx, y, z - dz), (x + dx, y, z + dz), (x, y + 1.08, z)]
        sh.shape(t, p["bar"], q, [(0, 0), (0.14, 0), (0.07, 0.12)], 0.9)
        sh.shape(t, p["bar"], [q[1], q[0], q[2]], [(0, 0), (0.14, 0), (0.07, 0.12)], 0.9)


def slab(t, p, top, ax, ya, bx, yb, z0, z1, thick=0.24, far=False):
    if ax > bx:
        ax, ya, bx, yb = bx, yb, ax, ya
    L = bx - ax
    sh.shape(t, top, [(ax, ya, z1), (bx, yb, z1), (bx, yb, z0), (ax, ya, z0)], [(0, 0), (L, 0), (L, top.mh), (0, top.mh)])
    if far:
        return
    sh.shape(t, p["under"], [(ax, ya - thick, z0), (bx, yb - thick, z0), (bx, yb - thick, z1), (ax, ya - thick, z1)],
             [(0, 0), (L, 0), (L, z1 - z0), (0, z1 - z0)])
    e = p["side"]
    at = [(0, 0), (L, 0), (L, e.mh), (0, e.mh)]
    sh.shape(t, e, [(ax, ya - thick, z1), (bx, yb - thick, z1), (bx, yb, z1), (ax, ya, z1)], at)
    sh.shape(t, e, [(bx, yb - thick, z0), (ax, ya - thick, z0), (ax, ya, z0), (bx, yb, z0)], at)


def landing(t, p, x0, x1, z0, z1, y):
    x0, x1 = sorted((x0, x1))
    t.box(((x0 + x1) / 2, y - 0.12, (z0 + z1) / 2), (x1 - x0, 0.24, z1 - z0), p["side"], sides="SNEWUD",
          per={"U": p["landing"], "D": p["under"]})


def column(t, p, x, z, y):
    if y > 0.6:
        sh.round_wall(t, p["column"], x, z, 0.13, 0.5, y, 3)
    t.box((x, 0.08, z), (0.48, 0.86, 0.48), p["pier"], sides="SNEWU")


def access(t, p, side):
    def gx(u):
        return side * (42.5 - u)

    def walk(u0, y0, z0, u1, y1, z1):
        rail(t, p, (gx(u0), y0, z0), (gx(u1), y1, z1))
    landing(t, p, gx(-2), gx(0), -4.2, 4.1, DECK_Y)                              # the top landing
    walk(-2, DECK_Y, -4.2, -2, DECK_Y, 4.1)
    walk(-2, DECK_Y, -4.2, 0, DECK_Y, -4.2)
    walk(-2, DECK_Y, 4.1, 0, DECK_Y, 4.1)
    for z in (3.9, -4.0, 0.0):
        column(t, p, gx(-1.85), z, DECK_Y - 0.24)
    slab(t, p, p["stair"], gx(0), 6.9, gx(6), 3.5, -4.2, -2.0, 0.3)              # the two flights of stairs
    slab(t, p, p["stair"], gx(6), 3.45, gx(0), 0.05, -6.6, -4.4, 0.3)
    for z in (-4.18, -2.02):
        walk(0, DECK_Y, z, 6, 3.5, z)
    for z in (-6.58, -4.42):
        walk(6, 3.5, z, 0, 0.05, z)
    landing(t, p, gx(6), gx(8.2), -6.6, -2.0, 3.5)
    walk(8.2, 3.5, -6.6, 8.2, 3.5, -2.0)
    walk(6, 3.5, -2.0, 8.2, 3.5, -2.0)
    walk(6, 3.5, -6.6, 8.2, 3.5, -6.6)
    for u, z in ((8.0, -2.2), (8.0, -6.4), (6.1, -4.3)):
        column(t, p, gx(u), z, 3.26)
    t.box(((gx(-1.6) + gx(0.2)) / 2, -0.1, -5.5), (1.9, 0.28, 2.3), p["pier"], sides="SNEWU")
    for z0, z1, ya, yb, yd in ((2.1, 4.1, 7.0, 6.125, 5.25), (4.3, 6.3, 3.5, 4.375, 5.25), (6.5, 8.5, 3.5, 2.625, 1.75),
                               (8.7, 10.7, 0.0, 0.875, 1.75)):                    # the four passes of the ramp
        for u0, y0, u1, y1 in ((0, ya, 10.5, yb), (10.5, yb, 12.5, yb), (12.5, yb, 23, yd)):
            slab(t, p, p["ramp"], gx(u0), y0, gx(u1), y1, z0, z1, 0.22)
        for z in (z0 + 0.05, z1 - 0.05):
            walk(0, ya, z, 23, yd, z)
        for u, y in ((0.2, ya), (11.5, yb), (22.8, yd)):
            column(t, p, gx(u), (z0 + z1) / 2, y - 0.22)
    for u0, u1, z0, z1, y in ((23, 25, 2.1, 6.3, 5.25), (-2, 0, 4.3, 8.5, 3.5), (23, 25, 6.5, 10.7, 1.75)):   # the turns
        landing(t, p, gx(u0), gx(u1), z0, z1, y)
        end, start = (u1, u0) if u0 > 0 else (u0, u1)
        walk(end, y, z0, end, y, z1)
        walk(start, y, z0, end, y, z0)
        walk(start, y, z1, end, y, z1)
        for z in (z0 + 0.2, z1 - 0.2):
            column(t, p, gx(end - 0.2 if u0 > 0 else end + 0.2), z, y - 0.22)
    t.box(((gx(-2) + gx(0)) / 2, -0.08, 9.7), (2.1, 0.22, 2.2), p["pier"], sides="SNEWU")


def model(t, p, st, far):
    t.stretch = False
    hw = WZ / 2
    t.flat_up(W, E, -hw, hw, DECK_Y, p["deck"])
    t.flat_up(W, E, -hw, hw, DECK_Y - 0.28, p["under"], down=True)
    for sgn, way in ((-1, "north"), (1, "south")):
        zf = sgn * (hw + 0.1)
        t.face(way, W, E, DECK_Y - 0.45, DECK_Y + 0.01, sgn * (hw + 0.22), p["girder"], ground=False)
        t.face(way, W, E, TOP_Y - 0.12, TOP_Y + 0.12, sgn * (hw + 0.22), p["chord"], ground=False)
        other = "south" if sgn < 0 else "north"
        t.face(other, W, E, TOP_Y - 0.12, TOP_Y + 0.12, sgn * (hw - 0.02), p["chord"], ground=False)
        if not far:
            t.face(other, W, E, DECK_Y, DECK_Y + 0.14, sgn * (hw - 0.02), p["girder"], Y0=DECK_Y - 0.3, ground=False)
            t.flat_up(W, E, *sorted((sgn * (hw - 0.02), sgn * (hw + 0.22))), TOP_Y + 0.12, p["chord"])
            t.face(way, -16, 16, DECK_Y - 0.42, DECK_Y - 0.26, sgn * (hw + 0.25), p["hazard"], ground=False)
            for h, w, r in ((1.05, 0.09, p["rail"]), (0.55, 0.07, p["bar"])):
                t.face(way, W, E, DECK_Y + h - w / 2, DECK_Y + h + w / 2, sgn * (hw - 0.06), r, ground=False)
                t.face(other, W, E, DECK_Y + h - w / 2, DECK_Y + h + w / 2, sgn * (hw - 0.06), r, ground=False)
        step = LX / 3 if far else 5.0
        for k in range(int(round(LX / step)) + 1):
            x = W + k * step
            post(t, p["post"], x, zf, DECK_Y, TOP_Y, 0.34 if far else 0.2)
            if not far and k < 17:
                a, b = (DECK_Y, TOP_Y) if k % 2 == 0 else (TOP_Y, DECK_Y)
                bar(t, p["chord"], (x, a, zf), (x + 5, b, zf), 0.17)
    for x in (-42.2, -16.5, 16.5, 42.2):                                          # the four piers
        if far:
            post(t, p["column"], x, 0.0, 0.0, DECK_Y - 0.4, 4.4, False)
            continue
        t.box((x, DECK_Y - 0.56, 0), (0.58, 0.36, WZ + 0.6), p["girder"], sides="SNEWD")
        for sgn in (-1, 1):
            t.box((x, 0.16, sgn * 2.15), (0.96, 1.24, 0.96), p["pier"], sides="SNEWU")
            t.box((x, 3.6, sgn * 2.02), (0.34, 5.8, 0.34), p["column"], sides="SNEW")
        t.box((x, 3.6, 0), (0.22, 0.22, 4.0), p["girder"], sides="EWUD")
        for y0, z0, y1, z1 in ((0.95, -2.0, 3.6, 2.0), (0.95, 2.0, 3.6, -2.0), (3.6, -2.0, 6.35, 2.0), (3.6, 2.0, 6.35, -2.0)):
            bar(t, p["chord"], (x, y0, z0), (x, y1, z1), 0.14)
    if far:
        for side in (-1, 1):
            def gx(u):
                return side * (42.5 - u)
            slab(t, p, p["landing"], gx(-2), DECK_Y, gx(0), DECK_Y, -4.2, 4.1, far=True)
            slab(t, p, p["stair"], gx(0), 6.9, gx(6), 3.5, -4.2, -2.0, far=True)
            slab(t, p, p["stair"], gx(6), 3.45, gx(0), 0.05, -6.6, -4.4, far=True)
            for z0, z1, ya, yd in ((2.1, 4.1, 7.0, 5.25), (4.3, 6.3, 3.5, 5.25), (6.5, 8.5, 3.5, 1.75), (8.7, 10.7, 0.0, 1.75)):
                a, b = (gx(0), ya, gx(23), yd) if side < 0 else (gx(23), yd, gx(0), ya), None
                ax, y0, bx, y1 = a
                slab(t, p, p["ramp"], ax, y0, bx, y1, z0, z1, far=True)
                q = [(ax, y0 - 0.22, z1), (bx, y1 - 0.22, z1), (bx, y1 + 0.3, z1), (ax, y0 + 0.3, z1)]
                sh.shape(t, p["side"], q, [(0, 0), (6, 0), (6, 0.26), (0, 0.26)])
        return
    for k in range(18):                                                           # overhead braces and lamps
        x = W + k * 5.0
        t.box((x, TOP_Y, 0), (0.2, 0.22, WZ + 0.3), p["chord"], sides="EWD")
        if k % 2 == 0:
            t.box((x, TOP_Y - 0.22, 0), (0.36, 0.12, 0.36), p["lamp"], sides="SEWD")
    for side in (-1, 1):
        access(t, p, side)


ot.build(__file__, "oxgate_footbridge", {"": {"seed": 1911}}, paint, model,
         "Oxgate's steel footbridge over the railroad, painted: 85 m Warren trusses, lamps and clearance stripes, two-flight "
         "stairs and four-pass ramps at both ends, with thin posts and rails.")
