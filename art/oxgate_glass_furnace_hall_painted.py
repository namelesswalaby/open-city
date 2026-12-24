"""Oxgate Glass & Bottling Works' furnace hall, painted: brick, ribbed steel and the orange furnace mouths are pictures.

Run with:  python3 art/build.py oxgate_glass_furnace_hall_painted
Today's shape and solid (art/oxgate_glass_furnace_hall.py): four open doors on the south, the hall walked into past the
furnaces and lehrs, the roof monitor and six stacks. The tanks never go out, so every opening is lit all night.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np

import oc_civic as cv
import oc_painter as op
import oc_shape as sh
import oc_trade as ot
import oc_works as ow

HX, HZ, T, FY = 84.0, 42.0, 0.55, 0.08
EAVE, RIDGE = 16.4, 20.6
DOORS = (-60.0, -24.0, 24.0, 60.0)
HOLES = [(x, 8.4, FY, 6.2) for x in DOORS]
BRICK, STEEL = "#7c463a", "#5c646c"


def glow(r, x0, y0, x1, y1, louvres=True):
    """An opening with the furnace light behind it."""
    r.fill("#2c3136", r.box(x0 - 0.25, y0 - 0.25, x1 + 0.25, y1 + 0.25))
    r.fill("#f5721c", r.box(x0, y0, x1, y1))
    r.light(r.box(x0, y0, x1, y1) * r.oval((x0 + x1) / 2, y0, (x1 - x0) * 0.6, (y1 - y0) * 1.1, 0.8), "#ffe27a", 0.9)
    r.shade(r.box(x0, y1 - (y1 - y0) * 0.45, x1, y1), "#8a2408", 0.5)
    for x in np.arange(x0 + 1.2, x1 - 0.3, 1.2):
        r.fill("#3a2418", r.box(x, y0, x + 0.1, y1))
    if louvres:
        for y in np.arange(y0 + 0.5, y1 - 0.2, 0.9):
            r.fill("#292d32", r.box(x0 - 0.1, y, x1 + 0.1, y + 0.18))
    op.glows(r, x0, y0, x1, y1)


def shell(r, inner=False):
    ow.cladding(r, 6.4, EAVE, colour=STEEL if not inner else "#4a4e52", bay=100.0, at=-50.0, patches=1)
    ow.works_brick(r, BRICK if not inner else "#8a5444", y1=6.4)
    r.fill("#8d8578", r.box(0, 6.3, r.mw, 6.55))


def paint(s, st):
    p = {}
    for name, inner in (("wall", False), ("inside", True)):
        p[name] = r = ot.strip(s, "long " + name, 12.0, EAVE, 36 if not inner else 24)
        shell(r, inner)
        glow(r, 2.4, 8.7, 9.6, 12.5)
        for a, b in ((0.0, 0.38), (11.62, 12.0)):
            r.fill("#2c3036", r.box(a, 0, b, EAVE))
        r.shade(r.box(0.38, 0, 0.75, EAVE), "#14100c", 0.45)
        if inner:
            r.light(op.ramp(r.Y, 14.0, 0.0), "#ff9a40", 0.22)
            r.shade(op.ramp(r.Y, 11.0, EAVE), "#141014", 0.65)
        else:
            r.drip(5.0, 8.4, 3.5, 0.4, "#2c201c", 0.45)
            ot.foot(r, 0.35)
        r.coping = None
    p["end"] = r = ot.strip(s, "end wall", 16.0, EAVE, 32)
    shell(r)
    glow(r, 3.2, 8.7, 12.8, 12.5)
    r.drip(8.0, 8.4, 4.0, 0.5, "#2c201c", 0.45)
    ot.foot(r, 0.35)
    p["plain"] = r = ot.strip(s, "corner wall", 6.0, EAVE, 24)
    shell(r)
    ot.foot(r, 0.35)
    p["gable"] = r = ot.block(s, "gable", 2 * HZ, RIDGE - EAVE, 8)
    ow.cladding(r, 0.0, RIDGE - EAVE, colour=STEEL, pitch=1.0, bay=12.0, at=6.0, patches=0)
    r.fill("#24282d", r.oval(HZ, 1.6, 1.3, 1.3))
    p["slope"] = r = ot.strip(s, "roof slope", 24.0, 42.3, 10)
    r.fill("#474b50")
    for x in np.arange(0, 24, 1.0):
        r.shade(r.box(x, 0, x + 0.2, r.mh), "#14181c", 0.4)
    r.mottle(5.0, 8.0, 0.14)
    for x in (3.0, 11.0, 19.5):
        r.drip(x, r.mh * 0.95, 22.0, 1.0, ow.RUSTY, 0.5)
    r.shade(op.ramp(r.Y, r.mh - 14.0, r.mh), "#1c1612", 0.55)                   # soot by the monitor
    p["under"] = r = ot.strip(s, "roof inside", 24.0, 42.3, 8)
    r.fill("#26272a")
    for x in np.arange(0, 24, 12.0):
        r.fill("#4a4e54", r.box(x, 0, x + 0.7, r.mh))
    for y in np.arange(2, r.mh, 8.0):
        r.fill("#3c4045", r.box(0, y, 24, y + 0.4))
    r.light(1 - op.ramp(r.Y, 0.0, 30.0), "#b0602c", 0.2)
    p["monitor"] = r = ot.strip(s, "monitor side", 12.0, 3.2, 40)
    r.fill("#2f343a")
    glow(r, 0.6, 0.75, 11.4, 2.6)
    p["monitor end"] = r = ot.block(s, "monitor end", 14.0, 3.2, 30)
    ow.steelwork(r, "#3c4248")
    p["cap"] = ot.flat(s, "monitor cap", "#3a3e43", 0.14)
    p["stack"] = r = ot.strip(s, "stack", 9.0, 8.5, 28)
    r.fill("#858c92")
    r.mottle(1.5, 2.0, 0.14)
    for x in np.arange(0, 9, 1.5):
        r.light(r.box(x + 0.2, 0, x + 0.55, 8.5), alpha=0.3)
        r.shade(r.box(x + 1.0, 0, x + 1.5, 8.5), "#1c2024", 0.3)
    for y in (2.6, 5.4):
        r.fill("#3a4046", r.box(0, y, 9, y + 0.22))
    r.shade(op.ramp(r.Y, 6.0, 8.5), "#14100c", 0.75)
    r.drip(4.0, 6.0, 5.0, 0.4, ow.RUSTY, 0.6)
    p["flue"] = ot.flat(s, "flue mouth", "#17130f", 0.1)
    p["floor"] = r = ot.block(s, "floor", 2 * HX - 2 * T, 2 * HZ - 2 * T, wide=640)
    r.fill("#8a857b")
    r.mottle(5.0, 5.0, 0.14)
    for x in np.arange(0, r.mw, 6.0):
        r.shade(r.box(x, 0, x + 0.15, r.mh), "#3a342c", 0.45)
    for dx in DOORS:
        cx = dx + HX - T
        r.shade(r.box(cx - 5.0, 0, cx + 5.0, r.mh) * r.noise(2.0, 6.0), "#3a2c1c", 0.5)
        r.light(r.oval(cx, HZ + 2.0, 9.0, 8.0, 0.9), "#ff9a40", 0.35)
        for a in (-3.6, 3.4):
            r.fill("#d4a428", r.box(cx + a, 0, cx + a + 0.2, r.mh), 0.6)
    p["furnace side"] = r = ot.block(s, "furnace side", 14.0, 5.2, 24)
    ow.brickband(r, 0.0, 5.2, "#8c5040")
    for x in np.arange(1.0, 14, 3.0):
        r.fill("#33383e", r.box(x, 0, x + 0.3, 5.2))
    r.fill("#33383e", r.box(0, 3.9, 14, 4.2))
    glow(r, 5.6, 1.4, 6.8, 2.4, louvres=False)
    p["furnace front"] = r = ot.block(s, "furnace front", 6.4, 5.2, 40)
    ow.brickband(r, 0.0, 5.2, "#8c5040")
    glow(r, 1.1, 1.7, 5.3, 3.9)
    for x in (1.6, 3.0, 4.4):                                                   # the forming machine under its mouth
        r.fill("#59636b", r.box(x - 0.45, 0.0, x + 0.45, 1.3))
        r.fill("#8f9aa2", r.box(x - 0.3, 1.3, x + 0.3, 1.6))
        r.fill("#ffb040", r.box(x - 0.08, 1.6, x + 0.08, 1.9))
    r.shade(r.box(0, 4.4, 6.4, 5.2), "#14100c", 0.6)
    p["lehr"] = r = ot.strip(s, "lehr side", 12.0, 2.4, 40)
    r.fill("#667078")
    for x in np.arange(0, 12, 3.0):
        r.raised(x + 0.15, 0.5, x + 2.85, 2.0, 0.08)
        r.fill("#e8b040", r.box(x + 1.35, 1.5, x + 1.65, 1.68))
    r.fill("#33383e", r.box(0, 0, 12, 0.35))
    r.mottle(2.0, 0.6, 0.12)
    p["lehr end"] = r = ot.block(s, "lehr end", 4.4, 2.4, 40)
    r.fill("#667078")
    glow(r, 0.8, 0.6, 3.6, 1.8, louvres=False)
    p["lehr top"] = r = ot.strip(s, "lehr top", 12.0, 4.4, 24)
    r.fill("#565f66")
    for x in np.arange(0, 12, 2.0):
        r.fill("#3a4046", r.box(x, 0, x + 0.2, 4.4))
    r.mottle(2.0, 1.0, 0.14)
    p["beam"] = ot.flat(s, "dark steel", "#2c3136", 0.14)
    p["sign"] = r = ot.block(s, "sign", 26.0, 2.0, wide=520)
    ow.signboard(r)
    return p


def stack(t, p, x, z, sides):
    sh.round_wall(t, p["stack"], x, z, 1.3, 18.5, 27.0, sides)
    if sides > 4:
        sh.cap(t, p["flue"], x, z, 1.3, 27.0, sides)


def outside(t, p, far):
    t.stretch = True
    for way, z, holes in (("south", HZ, [] if far else HOLES), ("north", -HZ, [])):
        t.wall(way, z, -78.0, 78.0, 0, EAVE, p["wall"], holes, Y0=0)
        for a, b in ((-HX, -78.0), (78.0, HX)):
            t.face(way, a, b, 0, EAVE, z, p["plain"])
    for way, x in (("east", HX), ("west", -HX)):
        t.face(way, -40.0, 40.0, 0, EAVE, x, p["end"], ground=False)
        for a, b in ((-HZ, -40.0), (40.0, HZ)):
            t.face(way, a, b, 0, EAVE, x, p["plain"], ground=False)
    for k in (1, -1):
        sh.shape(t, p["gable"], [(HX * k, EAVE, HZ * k), (HX * k, EAVE, -HZ * k), (HX * k, RIDGE, 0)], [(0, 0), (2 * HZ, 0), (HZ, RIDGE - EAVE)])
        sh.shape(t, p["slope"], [(-HX * k, EAVE, HZ * k), (HX * k, EAVE, HZ * k), (HX * k, RIDGE, 0), (-HX * k, RIDGE, 0)],
                 [(0, 0), (2 * HX, 0), (2 * HX, 42.3), (0, 42.3)])
    # the long monitor along the ridge
    for way, z in (("south", 7.08), ("north", -7.08)):
        t.face(way, -78.0, 78.0, 19.6, 22.8, z, p["monitor"], ground=False)
    for way, x in (("east", 78.0), ("west", -78.0)):
        t.face(way, -7.08, 7.08, 19.6, 22.8, x, p["monitor end"], whole=True, ground=False)
    t.flat_up(-79.0, 79.0, -7.8, 7.8, 23.13, p["cap"], whole=True)
    if not far:
        t.flat_up(-79.0, 79.0, -7.8, 7.8, 22.77, p["cap"], down=True, whole=True)
        for way, at, lo, hi in (("south", 7.8, -79.0, 79.0), ("north", -7.8, -79.0, 79.0), ("east", 79.0, -7.8, 7.8), ("west", -79.0, -7.8, 7.8)):
            t.face(way, lo, hi, 22.77, 23.13, at, p["cap"], whole=True, ground=False)
    for x in (-60.0, -36.0, -12.0, 12.0, 36.0, 60.0):
        stack(t, p, x, -18.0, 4 if far else 8)
    t.face("south", -13.0, 13.0, 13.8, 15.8, HZ + 0.56, p["sign"], whole=True, ground=False)


def inside(t, p):
    a, c = HX - T, HZ - T
    t.flat_up(-a, a, -c, c, FY + 0.005, p["floor"], whole=True)
    t.wall("north", c, -a, a, FY, EAVE, p["inside"], HOLES, Y0=0)
    t.wall("south", -c, -a, a, FY, EAVE, p["inside"], [], Y0=0)
    for way, x, k in (("east", -a, -1), ("west", a, 1)):
        t.face(way, -c, c, FY, EAVE, x, p["inside"], Y0=0, ground=False)
        sh.shape(t, p["gable"], [(x, EAVE, -c * k), (x, EAVE, c * k), (x, RIDGE - 0.1, 0)], [(0, 0), (2 * c, 0), (c, RIDGE - EAVE)], 0.45)
    for k in (1, -1):
        sh.shape(t, p["under"], [(HX * k, EAVE, HZ * k), (-HX * k, EAVE, HZ * k), (-HX * k, RIDGE, 0), (HX * k, RIDGE, 0)],
                 [(0, 0), (2 * HX, 0), (2 * HX, 42.3), (0, 42.3)], 0.8)
    for x in (-72.0, -48.0, -24.0, 0.0, 24.0, 48.0, 72.0):
        t.box((x, 16.2, 0.0), (0.5, 0.5, 2 * c), p["beam"], sides="EWD")
    cv.reveals(t, "south", HZ, T, HOLES, p["plain"])
    for dx in DOORS:
        t.box((dx, FY + 1.2, 14.0), (4.4, 2.4, 34.0), p["lehr"], sides="SNEWU", per={"S": p["lehr end"], "U": p["lehr top"]})
        t.box((dx, FY + 2.6, -12.0), (6.4, 5.2, 14.0), p["furnace side"], sides="SNEWU", per={"S": p["furnace front"], "N": p["furnace front"], "U": p["beam"]})


def model(t, p, st, far):
    outside(t, p, far)
    if far:
        return
    for dx in DOORS:                                                            # the rolled shutters over the doors
        t.box((dx, 6.45, HZ + 0.18), (9.2, 0.6, 0.45), p["beam"], sides="SEWUD")
    t.inside()
    inside(t, p)


ot.build(__file__, "oxgate_glass_furnace_hall", {"": {"seed": 1913}}, paint, model,
         "Oxgate Glass & Bottling Works' furnace hall, painted: brick below ribbed steel, lit furnace openings on all four "
         "sides and in the roof monitor, six stacks, four open south doors onto the walkable floor with furnaces and lehrs.")
