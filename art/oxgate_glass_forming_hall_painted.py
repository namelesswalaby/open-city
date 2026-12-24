"""Oxgate Glass & Bottling Works' forming hall, painted: where the furnace hall's glass becomes bottles. A new building.

Run with:  python3 art/build.py oxgate_glass_forming_hall_painted
For the drawing's 170 x 93 m `forming` lot (tools/plan_oxgate_flats.py), between the furnace hall to the north and the
bottling hall to the south. The furnace hall's brick and years, its own outline: two storeys of brick with pilasters,
stepped gable ends, a long louvred ventilator on the ridge, hooded louvres high in the long walls, truck doors at the
east end on the works lane and a covered bridge high up to the furnace hall. The bridge reaches 11 m past the lot's
north edge, to the furnace hall's wall. Zero on the ground at the middle of the lot.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import numpy as np

import oc_civic as cv
import oc_painter as op
import oc_shape as sh
import oc_trade as ot
import oc_works as ow

HX, ZN, ZS, ZC, T, FY = 83.0, -41.0, 45.0, 2.0, 0.5, 0.08
HZ = (ZS - ZN) / 2
EAVE, RIDGE = 13.0, 16.5
STEPS = ((HZ, 14.3), (28.0, 15.9), (13.0, 17.8))           # half width about ZC, top: the stepped gable ends
PIERS = [-78.0 + 12.0 * k for k in range(14)]
BAYS = [-72.0 + 12.0 * k for k in range(13)]
TRUCK = [(z, 5.5, FY, 5.6) for z in (-20.0, 0.0, 20.0)]
PERSON = [(60.0, 1.8, FY, 2.9)]
BZ, BY0, BY1, BW = -57.4, 8.4, 11.4, 2.5                    # the bridge: its far end, floor, eaves, half width
LINES = (-54.0, -18.0, 18.0, 54.0)
BRICK, INSIDE = "#7c463a", "#8a5444"


def boxes():
    out = [(-HX, HX, -0.5, FY, ZN, ZS),
           (-HX, HX, 0.0, EAVE, ZN, ZN + T), (-HX, -HX + T, 0.0, EAVE, ZN, ZS),
           (-HX, 59.1, 0.0, EAVE, ZS - T, ZS), (60.9, HX, 0.0, EAVE, ZS - T, ZS), (59.1, 60.9, 2.9, EAVE, ZS - T, ZS),
           (HX - T, HX, 5.6, EAVE, ZN, ZS),
           (-70.0, 70.0, 15.9, 20.2, ZC - 4.5, ZC + 4.5),
           (-BW, BW, BY0, BY1, BZ, ZN)]
    edges = [ZN] + [v for z, w, _, _ in TRUCK for v in (z - w / 2, z + w / 2)] + [ZS]
    out += [(HX - T, HX, 0.0, 5.6, a, b) for a, b in zip(edges[::2], edges[1::2])]
    for x in (-HX, HX - T):
        low = EAVE
        for half, top in STEPS:
            out.append((x, x + T, low, top, ZC - half, ZC + half))
            low = top
    for x in LINES:
        out += [(x - 5.0, x + 5.0, 0.0, 3.6, -32.0, -24.0), (x - 2.2, x + 2.2, 0.0, 2.2, -18.0, 30.0)]
    return out


def roof_solid(b):
    b.gable((0.0, EAVE, ZC), (2 * HX - 2 * T, 2 * HZ), RIDGE - EAVE, b.first, ridge="x", solid=True)
    b.gable((0.0, 20.2, ZC), (143.0, 11.2), 1.7, b.first, ridge="x", solid=True)                         # the ventilator's own roof
    b.gable((0.0, BY1, (BZ + ZN) / 2), (2 * BW, ZN - BZ), 0.8, b.first, ridge="z", solid=True)          # the bridge's
    for z, k in ((ZS, 1), (ZN, -1)):
        for x in PIERS:
            b.hit((x, 6.1, z + 0.175 * k), (0.9, 12.2, 0.35))
        for x in BAYS:
            if k > 0 or x != 0.0:                                                   # (the bridge leaves there)
                edge, ys = [(x - 3.8, z + 0.65 * k), (x + 3.8, z + 0.65 * k), (x + 3.8, z), (x - 3.8, z)], [11.3, 11.3, 11.85, 11.85]
                if k < 0:
                    edge, ys = edge[::-1], ys[::-1]
                b.slab(edge, 0, 0, b.first, solid=True, seen=False, top_y=ys, bottom_y=[y - 0.12 for y in ys])      # its hood


sys.modules["its own walls"] = sh.own_solid("oxgate_glass_forming_hall", boxes(), roof_solid)


# ---------------------------------------------------------------- paint
def arched(r, cx, x, y0, y1, fill):
    w = x / 2
    mask = np.maximum(r.box(cx - w, y0, cx + w, y1), r.oval(cx, y1, w, 0.55) * r.box(cx - w, y1, cx + w, y1 + 0.6))
    r.shade(np.maximum(r.box(cx - w - 0.35, y0, cx + w + 0.35, y1), r.oval(cx, y1, w + 0.35, 0.95) * r.box(cx - w - 0.4, y1, cx + w + 0.4, y1 + 1.0)), "#3a1c14", 0.55)
    r.fill(fill, mask)
    return mask


def louvred(r, cx, y0, y1, w=7.0, inner=False):
    """A tall louvred opening: dark slats, the warm of the machines between them."""
    m = arched(r, cx, w, y0, y1, "#c8823a" if not inner else "#d9e4ea")
    r.shade(m * op.ramp(r.Y, y0, y1 + 0.5), "#5a2410" if not inner else "#8a98a4", 0.6)
    for y in np.arange(y0 + 0.12, y1 + 0.5, 0.42):
        r.fill("#343a3f", m * r.box(cx - w / 2, y, cx + w / 2, y + 0.27))
        r.light(m * r.box(cx - w / 2, y + 0.21, cx + w / 2, y + 0.27), "#c8d0d4", 0.3)
    for x in (cx - w / 6, cx + w / 6):
        r.fill("#2c3136", m * r.box(x - 0.08, y0, x + 0.08, y1 + 0.6))
    r.fill("#cfc7b4", r.box(cx - w / 2 - 0.25, y0 - 0.25, cx + w / 2 + 0.25, y0))
    if not inner:
        op.glows(r, cx - w / 2, y0, cx + w / 2, y1)
        for x in (cx - w / 3, cx + w / 4):
            r.drip(x, y0 - 0.25, 1.4, 0.2, "#2c1a14", 0.5)


def brickwall(r, colour, high):
    ow.brickband(r, 1.0, high, colour)
    ow.concrete(r, 0.0, 1.0)


def bay(r, cx, inner=False, low=True):
    louvred(r, cx, 7.4, 10.8, inner=inner)
    if low:
        arched(r, cx, 6.0, 1.7, 4.8, "#2c3136")
        op.pane(r, cx - 2.9, 1.75, cx + 2.9, 4.8, seed_x=cx, lights=not inner)
        if inner:
            r.light(r.box(cx - 2.9, 1.75, cx + 2.9, 4.8), "#dceaf2", 0.55)
        for k in range(7):
            r.fill("#3c464b", r.box(cx - 3.0 + k - 0.05, 1.7, cx - 3.0 + k + 0.05, 5.0))
        for y in (2.75, 3.8):
            r.fill("#3c464b", r.box(cx - 3.0, y - 0.05, cx + 3.0, y + 0.05))
        r.fill("#cfc7b4", r.box(cx - 3.2, 1.45, cx + 3.2, 1.7))


def bands(r, inner=False):
    r.fill("#cfc7b4", r.box(0, 6.1, r.mw, 6.4))
    r.shade(r.box(0, 5.85, r.mw, 6.1), "#2e1c14", 0.4)
    if not inner:
        r.fill("#cfc7b4", r.box(0, 12.7, r.mw, 13.0))
        for x in np.arange(0.4, r.mw, 0.8):
            r.shade(r.box(x, 12.3, x + 0.4, 12.7), "#2e1c14", 0.55)
        ot.foot(r, 0.4)


def paint(s, st):
    p = {}
    for name, inner, colour in (("wall", False, BRICK), ("inside", True, INSIDE)):
        p[name] = r = ot.strip(s, "long " + name, 12.0, EAVE, 36 if not inner else 24)
        brickwall(r, colour, EAVE)
        bay(r, 6.0, inner)
        bands(r, inner)
        if inner:
            r.light(op.ramp(r.Y, 6.0, 0.0), "#e0a060", 0.15)
            r.shade(op.ramp(r.Y, 9.0, EAVE), "#141014", 0.5)
    p["plain"] = r = ot.strip(s, "plain brick", 12.0, EAVE, 30)
    brickwall(r, BRICK, EAVE)
    bands(r)
    p["door bay"] = r = ot.block(s, "office door bay", 12.0, EAVE, 36)
    brickwall(r, BRICK, EAVE)
    louvred(r, 6.0, 7.4, 10.8)
    bands(r)
    r.fill("#cfc7b4", r.box(4.6, FY, 7.4, 3.3))
    r.fill("#2c3136", r.box(5.0, FY, 7.0, 3.0))
    r.fill("#35503e", r.box(8.0, 1.6, 9.4, 2.7))                                # the shift board and a time clock hood
    for k in range(3):
        r.fill("#e8e0cf", r.box(8.15 + 0.42 * k, 1.8, 8.45 + 0.42 * k, 2.4))
    for name, inner, colour in (("truck end", False, BRICK), ("truck end inside", True, INSIDE)):
        p[name] = r = ot.block(s, name, ZS - ZN, EAVE, 12 if inner else 16)
        brickwall(r, colour, EAVE)
        u = (lambda z: ZS - z) if not inner else (lambda z: z - ZN)
        for z in (-30.0, -10.0, 10.0, 32.0):
            louvred(r, u(z), 7.4, 10.8, w=6.0, inner=inner)
        bands(r, inner)
        for z, w, _, head in TRUCK:
            a = u(z)
            r.fill("#cfc7b4", r.box(a - w / 2 - 0.4, head, a + w / 2 + 0.4, head + 0.5))
            for side in (-1, 1):
                r.fill("#d4a428", r.box(a + side * (w / 2 + 0.25) - 0.25, 0, a + side * (w / 2 + 0.25) + 0.25, 1.4))
                r.fill("#2a2622", r.box(a + side * (w / 2 + 0.25) - 0.25, 0.6, a + side * (w / 2 + 0.25) + 0.25, 0.9))
    p["pier"] = r = ot.block(s, "pilaster", 0.9, 12.2, 36)
    brickwall(r, "#8c5040", 12.2)
    r.fill("#cfc7b4", r.box(0, 6.1, 0.9, 6.4))
    r.fill("#cfc7b4", r.box(0, 11.9, 0.9, 12.2))
    ot.foot(r, 0.4)
    p["pier side"] = r = ot.block(s, "pilaster side", 0.35, 12.2, 36)
    brickwall(r, "#5e3428", 12.2)
    p["hood"] = r = ot.block(s, "louvre hood", 7.6, 0.6, 30)
    r.fill("#59636b")
    for x in np.arange(0.5, 7.6, 1.1):
        r.shade(r.box(x, 0, x + 0.1, 0.6), "#14181c", 0.5)
    r.light(r.box(0, 0, 7.6, 0.1), "#c8d0d4", 0.5)
    p["gable"] = r = ot.strip(s, "gable brick", 12.0, 5.0, 30)
    ow.brickband(r, 0.0, 5.0, BRICK)
    r.drip(3.0, 5.0, 3.0, 0.3, "#2c1a14", 0.45)
    r.drip(8.5, 5.0, 4.0, 0.4, "#2c1a14", 0.4)
    p["cope"] = ot.flat(s, "stone coping", "#c6bfae", 0.14)
    p["slope"] = r = ot.strip(s, "roof slope", 24.0, 43.2, 10)
    r.fill("#4c4a48")
    for y in np.arange(0, r.mh, 2.2):
        r.shade(r.box(0, y, 24, y + 0.2), "#14120f", 0.4)
    r.mottle(5.0, 6.0, 0.14)
    for x in (5.0, 14.0, 21.0):
        r.drip(x, r.mh * 0.9, 18.0, 0.9, ow.RUSTY, 0.45)
    r.shade(op.ramp(r.Y, r.mh - 9.0, r.mh), "#1c1612", 0.45)
    p["under"] = r = ot.strip(s, "roof boards", 24.0, 43.2, 8)
    r.fill("#54402c")
    for x in np.arange(0, 24, 6.0):
        r.fill("#2c3136", r.box(x, 0, x + 0.4, r.mh))
    for y in np.arange(1, r.mh, 4.0):
        r.shade(r.box(0, y, 24, y + 0.5), "#14100a", 0.55)
    p["vent"] = r = ot.strip(s, "ventilator louvres", 12.0, 4.3, 36)
    r.fill("#c8823a")
    for y in np.arange(0.1, 4.3, 0.5):
        r.fill("#3a4046", r.box(0, y, 12, y + 0.36))
        r.light(r.box(0, y + 0.28, 12, y + 0.36), "#c8d0d4", 0.45)
    for x in (0.0, 3.0, 6.0, 9.0, 12.0):
        r.fill("#8a9198", r.box(x - 0.2, 0, x + 0.2, 4.3))
    op.glows(r, 0.2, 0.4, 11.8, 3.9)
    p["vent roof"] = r = ot.strip(s, "ventilator roof", 12.0, 5.8, 24)
    r.fill("#656c72")
    for x in np.arange(0, 12, 1.0):
        r.shade(r.box(x, 0, x + 0.12, 5.8), "#101418", 0.45)
    r.mottle(3.0, 1.0, 0.16)
    r.drip(4.0, 3.4, 3.0, 0.3, ow.RUSTY, 0.55)
    p["bridge"] = r = ot.block(s, "bridge side", ZN - BZ, BY1 - BY0, 36)
    ow.cladding(r, 0.0, 3.0, colour="#5c646c", pitch=0.45, bay=4.1, at=0.0, patches=2)
    for x in np.arange(1.0, ZN - BZ - 1.5, 3.2):
        r.fill("#2c3136", r.box(x, 1.1, x + 1.8, 2.3))
        op.pane(r, x + 0.1, 1.2, x + 1.7, 2.2, seed_x=x)
    p["bridge under"] = r = ot.block(s, "bridge floor", 2 * BW, ZN - BZ, 16)
    ow.steelwork(r, "#3c4248")
    p["steel"] = ot.flat(s, "dark steel", "#2c3136", 0.14)
    p["floor"] = r = ot.block(s, "floor", 2 * HX - 2 * T, ZS - ZN - 2 * T, wide=640)
    r.fill("#8a857b")
    r.mottle(5.0, 5.0, 0.14)
    for x in np.arange(0, r.mw, 6.0):
        r.shade(r.box(x, 0, x + 0.15, r.mh), "#3a342c", 0.45)
    north = lambda z: ZS - T - z                                                # the picture's foot is the south wall
    for x in LINES:
        cx = x + HX - T
        r.shade(r.box(cx - 6.5, north(33), cx + 6.5, north(-35), 1.0), "#2a2218", 0.35)
        for a in (-3.8, 3.6):
            r.fill("#d4a428", r.box(cx + a, north(32), cx + a + 0.2, north(-18)), 0.7)
    for k in range(60):
        x, y = float(r.rng.uniform(2, r.mw - 3)), float(r.rng.uniform(2, r.mh - 3))
        r.fill(("#4e7a62", "#6e9c84", "#a8c4b4")[k % 3], r.box(x, y, x + 0.45, y + 0.3), 0.8)     # cullet
    p["machine"] = r = ot.block(s, "forming machine", 10.0, 3.6, 40)
    r.fill("#4e5c56")
    r.mottle(1.5, 0.8, 0.14)
    r.fill("#2c3136", r.box(0, 0, 10, 0.4))
    for x in np.arange(0.5, 9.5, 1.5):
        r.fill("#2c3136", r.box(x, 0.8, x + 1.1, 2.8))
        r.fill("#8f9aa2", r.box(x + 0.15, 1.0, x + 0.95, 1.9))
        r.fill("#3f7a5c", r.box(x + 0.42, 1.9, x + 0.68, 2.5))
        r.fill("#ffb040", r.box(x + 0.45, 2.5, x + 0.65, 2.75))
        r.fill("#c8d0d4", r.oval(x + 0.55, 3.2, 0.14, 0.14))
    r.fill("#d4a428", r.box(0, 2.9, 10, 3.02))
    p["machine top"] = r = ot.block(s, "machine top", 10.0, 8.0, 16)
    r.fill("#46524c")
    for x in np.arange(0.5, 9.5, 1.5):
        r.fill("#2c3136", r.box(x + 0.2, 0.5, x + 0.9, 7.5))
        r.fill("#c87830", r.oval(x + 0.55, 6.5, 0.35, 0.35))
    p["lehr"] = r = ot.strip(s, "lehr side", 12.0, 2.2, 36)
    r.fill("#667078")
    for x in np.arange(0, 12, 3.0):
        r.raised(x + 0.15, 0.45, x + 2.85, 1.85, 0.08)
        r.fill("#e8b040", r.box(x + 1.35, 1.4, x + 1.65, 1.56))
    r.fill("#33383e", r.box(0, 0, 12, 0.3))
    r.mottle(2.0, 0.6, 0.12)
    p["lehr end"] = r = ot.block(s, "lehr end", 4.4, 2.2, 40)
    r.fill("#667078")
    r.fill("#1c1d1f", r.box(0.4, 0.8, 4.0, 1.8))
    for x in np.arange(0.6, 3.8, 0.4):
        r.fill("#3f7a5c", r.box(x, 0.85, x + 0.22, 1.45))
        r.fill("#3f7a5c", r.box(x + 0.07, 1.45, x + 0.15, 1.65))
    p["lehr top"] = r = ot.strip(s, "lehr top", 12.0, 4.4, 20)
    r.fill("#565f66")
    for x in np.arange(0, 12, 2.0):
        r.fill("#3a4046", r.box(x, 0, x + 0.2, 4.4))
    return p


# ---------------------------------------------------------------- shape
def gable_end(t, p, k, far):
    """A stepped brick end wall standing over the roof."""
    out, inn = HX * k, (HX - T) * k
    way, back = ("east", "west") if k > 0 else ("west", "east")
    low = EAVE
    for i, (half, top) in enumerate(STEPS):
        a, b = ZC - half, ZC + half
        t.face(way, a, b, low, top, out, p["gable"], Y0=EAVE, ground=False)
        t.face(back, a, b, low, top, inn, p["gable"], Y0=EAVE, ground=False)
        x0, x1 = min(out, inn), max(out, inn)
        inner_half = STEPS[i + 1][0] if i + 1 < len(STEPS) else 0.0
        if inner_half:
            for c, d in ((a, ZC - inner_half), (ZC + inner_half, b)):
                t.flat_up(x0, x1, c, d, top, p["cope"], whole=True)
        else:
            t.flat_up(x0, x1, a, b, top, p["cope"], whole=True)
        if not far:
            t.face("north", x0, x1, low, top, a, p["cope"], whole=True, ground=False)
            t.face("south", x0, x1, low, top, b, p["cope"], whole=True, ground=False)
        low = top


def outside(t, p, far):
    t.stretch = True
    t.face("north", -78.0, 78.0, 0, EAVE, ZN, p["wall"], Y0=0)
    for a, b in ((-HX, -78.0), (78.0, HX)):
        t.face("north", a, b, 0, EAVE, ZN, p["plain"])
        t.face("south", a, b, 0, EAVE, ZS, p["plain"])
    if far:
        t.face("south", -78.0, 78.0, 0, EAVE, ZS, p["wall"], Y0=0)
    else:
        t.face("south", -78.0, 54.0, 0, EAVE, ZS, p["wall"], Y0=0)
        t.wall("south", ZS, 54.0, 66.0, 0, EAVE, p["door bay"], PERSON, Y0=0)
        t.face("south", 66.0, 78.0, 0, EAVE, ZS, p["wall"], Y0=0)
    t.face("west", ZN + 1.0, ZS - 1.0, 0, EAVE, -HX, p["wall"], Y0=0)
    for a, b in ((ZN, ZN + 1.0), (ZS - 1.0, ZS)):
        t.face("west", a, b, 0, EAVE, -HX, p["plain"])
    t.wall("east", HX, ZN, ZS, 0, EAVE, p["truck end"], [] if far else TRUCK, Y0=0)
    for k in (1, -1):
        gable_end(t, p, k, far)
    a = HX - T
    run = ((RIDGE - EAVE) ** 2 + HZ ** 2) ** 0.5
    for k, z in ((1, ZS), (-1, ZN)):
        sh.shape(t, p["slope"], [(-a * k, EAVE, z), (a * k, EAVE, z), (a * k, RIDGE, ZC), (-a * k, RIDGE, ZC)],
                 [(0, 0), (2 * a, 0), (2 * a, run), (0, run)])
    # the long ventilator on the ridge
    for way, z in (("south", ZC + 4.5), ("north", ZC - 4.5)):
        t.face(way, -70.0, 70.0, 15.9, 20.2, z, p["vent"], ground=False)
    for k in (1, -1):
        sh.shape(t, p["vent roof"], [(-71.5 * k, 20.2, ZC + 5.6 * k), (71.5 * k, 20.2, ZC + 5.6 * k), (71.5 * k, 21.9, ZC), (-71.5 * k, 21.9, ZC)],
                 [(0, 0), (143, 0), (143, 5.8), (0, 5.8)])
        way, x = ("east", 70.0 * k) if k > 0 else ("west", 70.0 * k)
        t.face(way, ZC - 4.5, ZC + 4.5, 15.9, 20.2, x, p["steel"], whole=True, ground=False)
        sh.shape(t, p["steel"], [(x, 20.2, ZC + 4.5 * k), (x, 20.2, ZC - 4.5 * k), (x, 21.75, ZC)], [(0, 0), (0.9, 0), (0.45, 0.6)])
    # the covered bridge to the furnace hall
    L = ZN - BZ
    for way, x in (("east", BW), ("west", -BW)):
        t.face(way, BZ, ZN, BY0, BY1, x, p["bridge"], whole=True, ground=False)
    for k in (1, -1):
        sh.shape(t, p["steel"], [(BW * k, BY1, ZN if k > 0 else BZ), (BW * k, BY1, BZ if k > 0 else ZN), (0, BY1 + 0.8, BZ if k > 0 else ZN),
                                 (0, BY1 + 0.8, ZN if k > 0 else BZ)], [(0, 0), (1, 0), (1, 0.6), (0, 0.6)])
    t.face("north", -BW, BW, BY0, BY1, BZ, p["bridge under"], whole=True, ground=False)
    sh.shape(t, p["steel"], [(BW, BY1, BZ), (-BW, BY1, BZ), (0, BY1 + 0.8, BZ)], [(0, 0), (1, 0), (0.5, 0.6)])
    t.flat_up(-BW, BW, BZ, ZN, BY0, p["bridge under"], down=True, whole=True)


def details(t, p):
    for way, z, k in (("south", ZS, 1), ("north", ZN, -1)):
        front = z + 0.35 * k
        for x in PIERS:
            t.face(way, x - 0.45, x + 0.45, 0, 12.2, front, p["pier"], whole=True)
            for side, sx in (("east", x + 0.45), ("west", x - 0.45)):
                t.face(side, min(z, front), max(z, front), 0, 12.2, sx, p["pier side"], whole=True)
            t.flat_up(x - 0.45, x + 0.45, min(z, front), max(z, front), 12.2, p["cope"], whole=True)
        for x in BAYS:
            if way == "north" and x == 0.0:
                continue                                                        # the bridge leaves here
            a, b = x - 3.8, x + 3.8
            pts = [(a, 11.3, z + 0.65 * k), (b, 11.3, z + 0.65 * k), (b, 11.85, z), (a, 11.85, z)]
            if k < 0:
                pts = [(b, 11.3, z - 0.65), (a, 11.3, z - 0.65), (a, 11.85, z), (b, 11.85, z)]
            cv.thin(t, p["hood"], pts, [(0, 0), (7.6, 0), (7.6, 0.6), (0, 0.6)])
    for x in (-1.8, 1.8):                                                       # the bridge's braces
        cv.thin(t, p["steel"], [(x, 5.4, ZN - 0.01), (x, BY0, ZN - 6.0), (x, BY0, ZN - 6.5), (x, 4.9, ZN - 0.01)], [(0, 0), (1, 0), (1, 0.1), (0, 0.1)])


def inside(t, p):
    a, c, d = HX - T, ZN + T, ZS - T
    t.flat_up(-a, a, c, d, FY + 0.005, p["floor"], whole=True)
    t.wall("north", d, -a, a, FY, EAVE, p["inside"], PERSON, Y0=0)
    t.face("south", -a, a, FY, EAVE, c, p["inside"], Y0=0, ground=False)
    t.face("east", c, d, FY, EAVE, -a, p["inside"], Y0=0, ground=False)
    t.wall("west", a, c, d, FY, EAVE, p["truck end inside"], TRUCK, Y0=0)
    cv.reveals(t, "east", HX, T, TRUCK, p["cope"])
    cv.reveals(t, "south", ZS, T, PERSON, p["cope"])
    run = ((RIDGE - EAVE) ** 2 + HZ ** 2) ** 0.5
    for k, z in ((1, ZS), (-1, ZN)):
        sh.shape(t, p["under"], [(a * k, EAVE, z), (-a * k, EAVE, z), (-a * k, RIDGE, ZC), (a * k, RIDGE, ZC)],
                 [(0, 0), (2 * a, 0), (2 * a, run), (0, run)], 0.75)
    for k, x in ((1, -a), (-1, a)):
        sh.shape(t, p["gable"], [(x, EAVE, ZC + HZ * k), (x, EAVE, ZC - HZ * k), (x, RIDGE, ZC)], [(0, 0), (2 * HZ, 0), (HZ, RIDGE - EAVE)], 0.5)
    for x in (-72.0, -48.0, -24.0, 0.0, 24.0, 48.0, 72.0):                      # trusses
        t.box((x, 12.85, (c + d) / 2), (0.3, 0.3, d - c), p["steel"], sides="EWD")
        for k in (1, -1):
            cv.thin(t, p["steel"], [(x, 12.9, ZC + 21.0 * k), (x, 14.6, ZC + 21.0 * k), (x, 14.6, ZC + 21.6 * k), (x, 12.9, ZC + 21.6 * k)],
                    [(0, 0), (1, 0), (1, 0.2), (0, 0.2)])
        cv.thin(t, p["steel"], [(x, 12.9, ZC - 0.2), (x, 12.9, ZC + 0.2), (x, RIDGE - 0.05, ZC + 0.2), (x, RIDGE - 0.05, ZC - 0.2)],
                [(0, 0), (0.4, 0), (0.4, 1), (0, 1)])
    for x in LINES:
        t.box((x, 1.8, -28.0), (10.0, 3.6, 8.0), p["machine"], sides="SNEWU", per={"U": p["machine top"]})
        t.box((x, 1.1, 6.0), (4.4, 2.2, 48.0), p["lehr"], sides="SNEWU", per={"S": p["lehr end"], "N": p["lehr end"], "U": p["lehr top"]})


def model(t, p, st, far):
    outside(t, p, far)
    if far:
        return
    details(t, p)
    t.inside()
    inside(t, p)


ot.build(__file__, "its own walls", {"": {"seed": 1914}}, paint, model,
         "Oxgate Glass & Bottling Works' forming hall, painted, a new building for the 170 x 93 m `forming` lot: brick with "
         "pilasters and stepped gable ends, hooded louvres, a long ridge ventilator, truck doors east, a covered bridge "
         "north to the furnace hall (11 m past the lot's edge), one walkable hall with forming machines and lehrs.")
