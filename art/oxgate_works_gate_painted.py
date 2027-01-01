"""Oxgate's works gate and time office, painted: brick, the works clock, the turnstile steel and the striped arm.

Run with:  python3 art/build.py oxgate_works_gate_painted
Today's shape and solid (art/oxgate_works_gate.py), with the lifting arm still its own part `boom` (its collider
`boom-colonly` under it). The clock says five to seven: the timekeeper has the cards out and his coffee poured.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np

import oc_build as oc
import oc_civic as cv
import oc_painter as op
import oc_shape as sh
import oc_trade as ot
import oc_works as ow
from oc_game import bl

X0, X1, Z0, Z1, T, H, FY = -11.4, -3.4, -3.4, 3.4, 0.3, 3.85, 0.08
CX = (X0 + X1) / 2
DOOR = (CX + 1.6, 1.4, FY, FY + 2.25)
BRICK, DARK, LIME = "#8c4438", "#683228", "#cdc7b8"
PIVOT = (4.2, 1.12, 1.4)


def wall(r, inside=False):
    if inside:
        r.fill("#d8cfb4")
        r.mottle(1.5, 1.5, 0.08)
        r.fill("#6e7a62", r.box(0, 0, r.mw, 1.1))
        r.fill("#4e3520", r.box(0, 1.08, r.mw, 1.18))
    else:
        ow.brickband(r, 0.45, H, BRICK)
        ow.concrete(r, 0.0, 0.45)


def office_window(r, x0, x1, inside=False):
    y0, y1 = 1.0 - FY, 2.55 - FY
    r.fill(LIME, r.box(x0 - 0.14, y0 - 0.14, x1 + 0.14, y1 + 0.16))
    cv.window(r, (x0 + x1) / 2, y0, x1 - x0, y1 - y0, panes=3, transom=0.72, lit=not inside, day=inside, trim=LIME)


def paint(s, st):
    p = {}
    for name, inner in (("front", False), ("front in", True)):
        p[name] = r = ot.block(s, "office " + name, 8.0, H - FY, 72)
        wall(r, inner)
        a = (CX - 1.5) - X0 if not inner else X1 - (CX - 1.5)
        office_window(r, a - 1.1, a + 1.1, inner)
        d = DOOR[0] - X0 if not inner else X1 - DOOR[0]
        r.fill("#424a52", r.box(d - 0.82, 0, d + 0.82, 2.37))
        if inner:                                                               # the time clock by the door, cards beside
            r.fill("#3a3f44", r.box(1.5 - 1.2, 1.3, 1.5 - 0.8, 1.9))
        else:
            r.fill("#d4a428", r.box(d - 1.2, 1.5, d - 0.9, 1.9))
            ot.foot(r, 0.35)
    for name, inner in (("back", False), ("back in", True)):
        p[name] = r = ot.block(s, "office " + name, 8.0, H - FY, 56)
        wall(r, inner)
        office_window(r, 4.0 - 1.3, 4.0 + 1.3, inner)
        if inner:
            r.fill("#4e3520", r.box(0.5, 1.6, 2.2, 1.68))                       # lunch pails on the shelf
            for x, c in ((0.6, "#3c4a54"), (1.15, "#8c3a30"), (1.7, "#4a5a46")):
                r.fill(c, r.box(x, 1.68, x + 0.4, 1.92))
                r.fill(c, r.oval(x + 0.2, 1.92, 0.2, 0.1))
            r.fill("#c9d0c0", r.box(6.0, 1.3, 7.3, 2.6))                        # the shift roster
            for y in np.arange(1.45, 2.45, 0.14):
                r.shade(r.box(6.1, y, 7.2, y + 0.04), "#2a2c30", 0.6)
        else:
            ot.foot(r, 0.35)
    for name, inner in (("east", False), ("east in", True)):
        p[name] = r = ot.block(s, "office " + name, Z1 - Z0, H - FY, 64)
        wall(r, inner)
        office_window(r, 1.6, 5.2, inner)
        if not inner:
            ot.foot(r, 0.35)
    for name, inner in (("west", False), ("west in", True)):
        p[name] = r = ot.block(s, "office " + name, Z1 - Z0, H - FY, 48)
        wall(r, inner)
        if inner:                                                               # the card rack
            r.fill("#5a4430", r.box(1.4, 0.7, 5.4, 2.4))
            for j in range(6):
                for i in range(14):
                    if (i * 5 + j * 3) % 11:
                        r.fill(("#eee6cc", "#e4d6a8")[(i + j) % 2], r.box(1.5 + 0.275 * i, 0.82 + 0.26 * j, 1.69 + 0.275 * i, 1.01 + 0.26 * j))
            r.fill("#24282c", r.oval(6.0, 2.5, 0.28, 0.28))
            r.fill("#eee8da", r.oval(6.0, 2.5, 0.23, 0.23))
        else:
            r.drip(5.0, H - FY, 2.6, 0.5, "#3a2c24", 0.45)
            ot.foot(r, 0.35)
    p["para"] = r = ot.strip(s, "parapet", 8.0, 0.56, 64)
    ow.brickband(r, 0.0, 0.56, DARK)
    p["lime"] = ot.flat(s, "limestone", LIME, 0.14)
    p["pediment"] = r = ot.block(s, "pediment", 3.4, 1.5, 72)
    ow.brickband(r, 0.0, 1.5, BRICK)
    r.shade(r.oval(1.7, 0.6, 0.86, 0.86, 0.5), "#20100c", 0.5)
    p["clock"] = r = ot.block(s, "clock", 1.36, 1.36, 140)
    r.fill("#2b3035")
    r.fill("#f2eee4", r.oval(0.68, 0.68, 0.57, 0.57))
    for i in range(12):
        a = i * np.pi / 6
        r.fill("#1e2022", r.line(0.68 + 0.43 * np.sin(a), 0.68 + 0.43 * np.cos(a), 0.68 + 0.52 * np.sin(a), 0.68 + 0.52 * np.cos(a),
                                 0.05 if i % 3 == 0 else 0.025))
    for a, long, wide in ((6.9 / 12, 0.3, 0.06), (55 / 60, 0.45, 0.04)):        # five to seven
        a *= 2 * np.pi
        r.fill("#1e2022", r.line(0.68, 0.68, 0.68 + long * np.sin(a), 0.68 + long * np.cos(a), wide))
    r.fill("#8c3a30", r.oval(0.68, 0.68, 0.05, 0.05))
    p["rim"] = ot.flat(s, "clock rim", "#2b3035", 0.1)
    p["tar"] = r = ot.block(s, "flat roof", 8.2, 7.0, 24)
    op.tar(r)
    p["pad"] = r = ot.block(s, "pad", 15.5, 12.0, 40)
    r.fill("#a4a097")
    r.mottle(2.0, 2.0, 0.14)
    for x in np.arange(0, 15.5, 2.6):
        r.shade(r.box(x, 0, x + 0.04, 12), "#3a362c", 0.55)
    for y in (3.0, 6.0, 9.0):
        r.shade(r.box(0, y, 15.5, y + 0.04), "#3a362c", 0.55)
    for x in (-2.25, -0.75, 0.75, 2.25):                                        # the worn path through each turnstile
        r.shade(r.oval(x + 12.0, 6.0, 0.45, 3.8, 0.7), "#3a3226", 0.4)
    r.fill("#d9a62c", r.box(8.2, 4.0, 15.5, 4.12))
    r.fill("#d9a62c", r.box(8.2, 7.9, 15.5, 8.02))
    p["edge"] = ot.flat(s, "pad edge", "#8c877d", 0.16)
    p["soffit"] = r = ot.block(s, "canopy under", 7.2, 7.2, 36)
    r.fill("#3a4046")
    for x in np.arange(0, 7.2, 1.2):
        r.fill("#565d64", r.box(x, 0, x + 0.16, 7.2))
    for x in (1.6, 5.4):
        r.fill("#ffeec0", r.box(x, 1.4, x + 0.3, 5.8))
        op.glows(r, x, 1.4, x + 0.3, 5.8)
    p["fascia"] = r = ot.strip(s, "canopy edge", 7.4, 0.4, 70)
    r.fill("#485058")
    r.fill("#2b3035", r.box(0, 0, 7.4, 0.28))
    r.light(r.box(0, 0.36, 7.4, 0.4), alpha=0.4)
    for x in (0.9, 3.3, 6.0):
        r.drip(x, 0.28, 0.28, 0.2, ow.RUSTY, 0.5)
    p["canopy top"] = r = ot.block(s, "canopy top", 7.4, 7.4, 24)
    r.fill("#485058")
    r.mottle(1.5, 1.5, 0.18)
    for x in np.arange(0.6, 7.4, 1.2):
        r.shade(r.box(x, 0, x + 0.1, 7.4), "#14181c", 0.4)
    p["post"] = r = ot.strip(s, "steel post", 3.0, 0.3, 90)
    r.fill("#485058")
    r.light(r.box(0, 0.18, 3, 0.24), alpha=0.45)
    r.mottle(0.5, 0.1, 0.16)
    p["bright"] = r = ot.strip(s, "stainless", 2.4, 0.2, 100)
    r.fill("#a8b0b8")
    r.light(r.box(0, 0.11, 2.4, 0.15), alpha=0.7)
    r.shade(r.box(0, 0, 2.4, 0.05), "#20262c", 0.4)
    r.mottle(0.3, 0.1, 0.14)
    p["fence"] = r = ot.block(s, "fence", 1.44, 2.2, 90)
    r.fill("#2b3035")
    for x in np.arange(0.08, 1.4, 0.17):
        r.fill("#59626a", r.box(x, 0.1, x + 0.055, 2.08))
    for y in (0.3, 1.9):
        r.fill("#59626a", r.box(0, y, 1.44, y + 0.07))
    r.drip(0.9, 2.2, 1.8, 0.1, ow.RUSTY, 0.4)
    p["yellow"] = r = ot.block(s, "pedestal", 0.5, 1.15, 90)
    r.fill("#d4a428")
    r.fill("#22242a", r.box(0, 0, 0.5, 0.3) * (((r.Y + r.X) % 0.24) < 0.12))
    r.raised(0.09, 0.45, 0.41, 0.98, 0.03)
    r.fill("#b8322c", r.oval(0.25, 0.82, 0.05, 0.05))
    r.mottle(0.2, 0.3, 0.14)
    p["arm"] = r = ot.strip(s, "arm", 7.15, 0.2, 100)
    r.fill("#2b3035", r.box(0, 0, 0.55, 0.2))
    for i in range(6):
        r.fill(("#b8322c", "#f0eee8")[i % 2], r.box(0.55 + 1.1 * i, 0, 1.65 + 1.1 * i, 0.2))
    r.mottle(0.6, 0.1, 0.1)
    p["sign"] = r = ot.block(s, "notice board", 2.8, 1.24, 80)
    ow.signboard(r)
    r.letters("BEEPIS", 1.4, 0.60, 0.17, "#7a2f26", thick=0.24, thin=0.16, gap=0.26, serif=False)
    r.letters("CEREAL WORKS", 1.4, 0.47, 0.09, "#3a2a22", thick=0.2, thin=0.15, gap=0.3, serif=False)
    p["floor"] = r = ot.block(s, "office floor", X1 - X0 - 2 * T, Z1 - Z0 - 2 * T, 48)
    r.fill("#8d8a80")
    for i in range(15):
        for j in range(12):
            if (i + j) % 2:
                r.fill("#5c6258", r.box(0.5 * i, 0.5 * j, 0.5 * i + 0.5, 0.5 * j + 0.5))
    r.mottle(1.5, 1.5, 0.16)
    r.shade(r.oval(5.6, 1.0, 1.4, 1.2, 0.8), "#3a3226", 0.35)
    p["ceiling"] = r = ot.block(s, "office ceiling", X1 - X0, Z1 - Z0, 24)
    r.fill("#c9c2aa")
    r.mottle(2.0, 2.0, 0.08)
    r.fill("#fff0c4", r.box(2.6, 3.1, 5.4, 3.7))
    p["counter"] = r = ot.strip(s, "counter front", 3.8, 1.04, 90)
    r.fill("#7a5838")
    for x in np.arange(0.1, 3.8, 0.75):
        r.raised(x, 0.15, x + 0.65, 0.85, 0.05, sunk=True)
    r.mottle(1.0, 0.2, 0.14)
    p["counter top"] = r = ot.block(s, "counter top", 1.1, 3.8, 70)
    r.fill("#9a744a")
    r.mottle(0.4, 1.0, 0.12)
    r.fill("#eee6cc", r.box(0.2, 0.4, 0.75, 1.1))                               # cards, the ledger, coffee
    r.fill("#35503c", r.box(0.25, 1.6, 0.85, 2.35))
    r.fill("#e8e4d8", r.oval(0.55, 3.0, 0.11, 0.11))
    r.fill("#4a3020", r.oval(0.55, 3.0, 0.07, 0.07))
    return p


def disc(t, p, x, y, z, rad, sides, far):
    """The clock face, a flat many-sided disc looking south."""
    pts = [(x + rad * np.sin(a), y + rad * np.cos(a)) for a in np.arange(sides) * -2 * np.pi / sides]
    at = lambda q: (0.68 + (q[0] - x), 0.68 + (q[1] - y))
    for i in range(1, sides - 1):
        tri = [pts[0], pts[i], pts[i + 1]]
        sh.shape(t, p["clock"], [(a, b, z) for a, b in tri], [at(q) for q in tri], 1.0)


def pbox(t, c, size, r, sides="SNEWU"):
    """A small box wearing a whole piece (or the start of a strip) on every side."""
    t.box(c, size, r, sides=sides)


def arm(t, p, origin=(0.0, 0.0, 0.0)):
    ox, oy, oz = origin
    x0, x1, y, z = PIVOT[0] - 0.55 - ox, PIVOT[0] + 6.6 - ox, PIVOT[1] - oy, PIVOT[2] - oz
    for way, at in (("south", z + 0.05), ("north", z - 0.05)):
        t.face(way, x0, x1, y - 0.05, y + 0.05, at, p["arm"], whole=True, ground=False)
    t.flat_up(x0, x1, z - 0.05, z + 0.05, y + 0.05, p["arm"], whole=True)
    t.flat_up(x0, x1, z - 0.05, z + 0.05, y - 0.05, p["arm"], down=True, whole=True)
    for way, x in (("east", x1), ("west", x0)):
        t.face(way, z - 0.05, z + 0.05, y - 0.05, y + 0.05, x, p["rim"], whole=True, ground=False)


def office(t, p, far):
    door = [] if far else [DOOR]
    t.wall("south", Z1, X0, X1, FY, H, p["front"], door, Y0=FY)
    t.face("north", X0, X1, FY, H, Z0, p["back"], whole=True)
    t.face("east", Z0, Z1, FY, H, X1, p["east"], whole=True)
    t.face("west", Z0, Z1, FY, H, X0, p["west"], whole=True)
    t.box((CX, H + 0.15, 0.0), (8.2, 0.3, 7.0), p["tar"], sides="SNEWU", per={s: p["para"] for s in "SNEW"})
    t.box((CX, H + 0.45, Z1 - 0.18), (8.2, 0.55, 0.36), p["para"], sides="SNEW")
    t.box((CX, H + 0.78, Z1 - 0.18), (8.4, 0.14, 0.44), p["lime"], sides="SNEWU")
    t.box((CX, 5.15, Z1 - 0.18), (3.4, 1.5, 0.42), p["pediment"], sides="SNEW", per={s: p["para"] for s in "NEW"})
    t.box((CX, 5.96, Z1 - 0.18), (3.64, 0.16, 0.5), p["lime"], sides="SNEWU")
    disc(t, p, CX, 5.05, Z1 + 0.15, 0.68, 6 if far else 12, far)
    if far:
        return
    for i in range(12):                                                         # the clock's rim, standing proud
        a, b = -i * np.pi / 6, -(i + 1) * np.pi / 6
        pa, pb = (CX + 0.68 * np.sin(a), 5.05 + 0.68 * np.cos(a)), (CX + 0.68 * np.sin(b), 5.05 + 0.68 * np.cos(b))
        sh.shape(t, p["rim"], [(pa[0], pa[1], Z1 + 0.03), (pa[0], pa[1], Z1 + 0.15), (pb[0], pb[1], Z1 + 0.15), (pb[0], pb[1], Z1 + 0.03)],
                 [(0, 0), (0.1, 0), (0.1, 0.3), (0, 0.3)])
    for y, h in ((0.94, 0.14), (2.62, 0.16)):
        t.box((CX - 1.5, y, Z1 + 0.05), (2.42, h, 0.18), p["lime"], sides="SEWUD")
    cv.reveals(t, "south", Z1, T, [DOOR], p["lime"])


def canopy(t, p, far):
    t.box((0.1, 3.5, 0.0), (7.2, 0.28, 7.2), p["fascia"], sides="SNEW")
    t.box((0.1, 3.68, 0.0), (7.4, 0.12, 7.4), p["fascia"], sides="SNEWU", per={"U": p["canopy top"]})
    t.flat_up(-3.5, 3.7, -3.6, 3.6, 3.36, p["soffit"], down=True, whole=True)
    for z in (-3.2, 3.2):
        t.box((3.2, 1.75, z), (0.24, 3.5, 0.24), p["post"], sides="SNEW")


def turnstiles(t, p, far):
    for x in (-2.25, -0.75, 0.75, 2.25):
        if far:
            t.face("south", x - 0.62, x + 0.62, 0, 2.4, 0.0, p["fence"], whole=True)
            continue
        t.box((x, 2.28, 0.0), (1.35, 0.24, 1.35), p["post"], sides="SNEWUD")
        for dx in (-0.56, 0.56):
            t.box((x + dx, 1.15, 0.0), (0.12, 2.2, 0.12), p["bright"], sides="SNEW")
        t.box((x, 1.15, 0.0), (0.1, 2.2, 0.1), p["bright"], sides="SNEW")
        for y in (0.65, 1.15, 1.65):
            cv.thin(t, p["bright"], [(x - 0.48, y - 0.03, 0), (x + 0.48, y - 0.03, 0), (x + 0.48, y + 0.03, 0), (x - 0.48, y + 0.03, 0)],
                    [(0, 0), (0.96, 0), (0.96, 0.2), (0, 0.2)])
            cv.thin(t, p["bright"], [(x, y - 0.03, -0.48), (x, y - 0.03, 0.48), (x, y + 0.03, 0.48), (x, y + 0.03, -0.48)],
                    [(0, 0), (0.96, 0), (0.96, 0.2), (0, 0.2)])
    for c, size in (((-3.1, 1.15, 0.0), (0.62, 2.2, 0.12)), ((3.5, 1.15, 0.0), (1.42, 2.2, 0.12)), ((4.2, 1.15, 0.7), (0.12, 2.2, 1.44))):
        t.box(c, size, p["fence"], sides="SNEWU", per={"U": p["rim"]})


def lane(t, p, far):
    t.box((4.2, 0.12, 1.4), (1.1, 0.24, 2.6), p["edge"], sides="SNEWU")
    t.box((4.2, 0.78, 1.4), (0.48, 1.15, 0.48), p["yellow"], sides="SNEW")
    t.box((4.2, 1.42, 1.4), (0.54, 0.16, 0.54), p["rim"], sides="SNEWU")
    t.box((10.9, 0.65, 1.4), (0.22, 1.3, 0.22), p["yellow"], sides="SNEWU")
    for x in (-11.2, -8.6):
        t.box((x, 0.65, 4.9), (0.14, 1.3, 0.14), p["rim"], sides="SNEW")
    t.box((-9.9, 1.85, 4.9), (2.8, 1.24, 0.16), p["rim"], sides="SNEWUD", per={"S": p["sign"], "N": p["sign"]})


def inside(t, p):
    a, b, c, d = X0 + T, X1 - T, Z0 + T, Z1 - T
    t.flat_up(a, b, c, d, FY + 0.01, p["floor"], whole=True)
    t.wall("north", d, a, b, FY, H - 0.02, p["front in"], [DOOR], Y0=FY)
    t.face("south", a, b, FY, H - 0.02, c, p["back in"], whole=True)
    t.face("west", c, d, FY, H - 0.02, b, p["east in"], whole=True)
    t.face("east", c, d, FY, H - 0.02, a, p["west in"], whole=True)
    t.flat_up(a, b, c, d, H - 0.02, p["ceiling"], down=True, whole=True)
    t.box((X1 - 1.1, FY + 0.52, -0.5), (1.1, 1.04, 3.8), p["counter"], sides="SNEWU", per={"U": p["counter top"]})


def far_model(t, p):
    """A hundred-odd triangles: the office and its clock gable, the canopy slab, one face of turnstiles, the arm."""
    t.face("south", X0, X1, 0, H, Z1, p["front"], whole=True)
    t.face("north", X0, X1, 0, H, Z0, p["back"], whole=True)
    t.face("east", Z0, Z1, 0, H, X1, p["east"], whole=True)
    t.face("west", Z0, Z1, 0, H, X0, p["west"], whole=True)
    t.box((CX, H + 0.15, 0.0), (8.2, 0.3, 7.0), p["para"], sides="SNEWU", per={"U": p["tar"]})
    t.box((CX, 5.15, Z1 - 0.18), (3.4, 1.7, 0.42), p["pediment"], sides="SNEWU")
    disc(t, p, CX, 5.05, Z1 + 0.05, 0.68, 6, True)
    t.box((0.1, 3.55, 0.0), (7.4, 0.4, 7.4), p["fascia"], sides="SNEWUD", per={"U": p["canopy top"], "D": p["soffit"]})
    for z in (-3.2, 3.2):
        t.box((3.2, 1.75, z), (0.24, 3.5, 0.24), p["post"], sides="SE")
    for way, z in (("south", 0.05), ("north", -0.05)):
        t.face(way, -2.9, 2.9, 0, 2.4, z, p["fence"], whole=True)
    t.face("south", PIVOT[0] - 0.55, PIVOT[0] + 6.6, 1.05, 1.19, PIVOT[2], p["arm"], whole=True, ground=False)
    t.face("north", PIVOT[0] - 0.55, PIVOT[0] + 6.6, 1.05, 1.19, PIVOT[2], p["arm"], whole=True, ground=False)
    t.box((4.2, 0.7, 1.4), (0.48, 1.4, 0.48), p["yellow"], sides="SNEW")
    t.box((10.9, 0.65, 1.4), (0.22, 1.3, 0.22), p["yellow"], sides="SE")
    t.face("south", -11.3, -8.5, 1.23, 2.47, 4.98, p["sign"], whole=True, ground=False)
    t.face("north", -11.3, -8.5, 1.23, 2.47, 4.82, p["sign"], whole=True, ground=False)


def model(t, p, st, far):
    if far:
        far_model(t, p)
        return
    pad = (15.5, 12.0)
    t.flat_up(-12.0, 3.5, -6.0, 6.0, FY, p["pad"], whole=True)
    for way, at in (("south", 6.0), ("north", -6.0)):
        t.face(way, -12.0, 3.5, 0, FY, at, p["edge"], whole=True)
    for way, at in (("east", 3.5), ("west", -12.0)):
        t.face(way, -pad[1] / 2, pad[1] / 2, 0, FY, at, p["edge"], whole=True)
    office(t, p, far)
    canopy(t, p, far)
    turnstiles(t, p, far)
    lane(t, p, far)
    t.inside()
    inside(t, p)


def boom(name, png, s, p):
    """The arm as a part of its own, its joint at the post, so the game can raise it; its collider rides under it."""
    k = ot.T(s, False)
    arm(k, p, PIVOT)
    obj = k.k.make("boom", png)
    obj.location = bl(PIVOT)
    col = oc.Part("boom-colonly", origin=bl(PIVOT))
    col.beam(bl(PIVOT), bl((PIVOT[0] + 6.6, PIVOT[1], PIVOT[2])), 0.16, 1.2, oc.mat("own_solid", "#808080"))
    col.finish()
    col.obj.data.materials.clear()
    col.obj.parent = obj
    col.obj.location = (0, 0, 0)


ot.build(__file__, "oxgate_works_gate", {"": {"seed": 1919}}, paint, model,
         "Oxgate's works gate, painted: the brick time office with its works clock at five to seven, the canopy over four "
         "turnstiles, the lifting arm (part `boom`, child `boom-colonly`) and the notice board.", parts=boom)
