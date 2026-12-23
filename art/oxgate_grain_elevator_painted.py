"""Oxgate's grain elevator, painted, at the size the town's plot wants: about 90 x 35 m of silos, shed and siding.

Run with:  python3 art/build.py oxgate_grain_elevator_painted
Beepis's. Trucks come in off the highway (front, +Z), stop at the sample booth, cross the scale and tip under the roof of
the drive-through shed; the staff come in by the office at the east end; the rail siding runs behind. Four old concrete
silos, the head house, two newer steel bins. New and far larger than art/oxgate_grain_elevator.py (which stays), so it has
its own solid shape.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_painter as op
import oc_shape as sh
import oc_trade as ot
from oc_game import wall_pieces

CONC, STEEL, RUST, DARK, YELLOW, BRICK = "#cfc6b2", "#a9b0b2", "#8a4a26", "#2c2b2e", "#d9a526", "#8e4a35"
FLOOR = 0.05
SZ = -2.0                                                  # the line the silos stand on
OLD = ((-39.3, 3.9, 20.5, 0.3), (-30.9, 4.3, 25.8, 1.9), (-22.2, 4.2, 25.8, 4.0), (-13.5, 4.35, 25.8, 2.7))
NEW = ((6.8, 5.8, 15.6, 0.2), (18.6, 4.9, 13.4, 2.4))
HH = (-9.0, 0.4, -6.6, 2.6, 36.0)                          # the head house: x0, x1, z0, z1, height
SHED = (27.6, 40.4, -9.0, 11.0)                            # x0, x1, z0, z1
EAVE, RIDGE, DOORW, DOORH, MID = 6.2, 8.9, 7.0, 5.5, 34.0
OFF = (40.4, 45.2, -12.5, -4.5)                            # the office, against the shed's east wall
OFFDOOR = (-8.5, 1.1, 0.0, 2.3)                            # on its east face: middle z, width, sill, head
BOOTH = (41.4, 44.4, 11.4, 14.4)
BOOTHDOOR = (12.9, 1.0, 0.0, 2.2)                          # on its east face


def concrete(r, patched):
    r.fill(CONC)
    r.mottle(5.0, 4.0, 0.08)
    r.shade(r.noise(1.2, 7.0, 3) ** 2, "#7a6e60", 0.30)
    y = 1.3
    while y < r.mh:                                        # the lifts the form was slipped in
        r.shade(r.box(0, y, r.mw, y + 0.09), "#8a7e70", 0.45)
        r.light(r.box(0, y + 0.09, r.mw, y + 0.18), alpha=0.14)
        y += 1.45
    for _ in range(14):
        r.drip(r.rng.uniform(0, r.mw), r.mh, r.rng.uniform(4, 16), r.rng.uniform(0.25, 0.8), "#6a5a48", r.rng.uniform(0.25, 0.5))
    if patched:
        for x, y, w, h in ((4.0, 9.0, 2.6, 4.2), (15.0, 3.0, 3.4, 2.6), (20.5, 17.0, 1.8, 3.0)):
            r.fill("#ded9cc", r.box(x, y, x + w, y + h, 0.12), 0.75)
        r.fill("#4a3c30", r.line(10.0, 4.0, 10.9, 15.0, 0.09), 0.7)
    r.fill("#8d8579", r.box(0, 0, r.mw, 1.1))
    r.shade((1 - op.ramp(r.Y, 0.2, 4.0)) * (0.4 + 0.6 * r.noise(1.0, 0.7)), "#6a4c32", 0.55)
    r.shade(r.box(0, r.mh - 0.6, r.mw, r.mh), "#5a4c40", 0.5)


def corrugated(r, rust):
    r.fill(STEEL)
    r.mottle(6.0, 3.0, 0.07, warm=False)
    y = 0.0
    while y < r.mh:
        r.shade(r.box(0, y, r.mw, y + 0.11), "#666a70", 0.45)
        r.light(r.box(0, y + 0.16, r.mw, y + 0.27), "#eef4f4", 0.2)
        y += 0.45
    for x in range(12):                                     # the stiffeners
        u = r.mw * (x + 0.5) / 12
        r.fill("#c6cccc", r.box(u - 0.1, 0, u + 0.1, r.mh), 0.7)
        r.shade(r.box(u + 0.1, 0, u + 0.2, r.mh), "#4a4c52", 0.45)
    for _ in range(rust):
        r.drip(r.rng.uniform(0, r.mw), r.rng.uniform(r.mh * 0.3, r.mh), r.rng.uniform(1.5, 6), r.rng.uniform(0.2, 0.55), RUST, 0.6)
    r.fill("#8d8579", r.box(0, 0, r.mw, 0.7))
    r.shade((1 - op.ramp(r.Y, 0.0, 2.6)) * (0.4 + 0.6 * r.noise(1.0, 0.7)), "#6a4c32", 0.45)


def sheet_metal(r, colour):
    r.fill(colour)
    r.mottle(2.0, 2.0, 0.08, warm=False)
    x = 0.0
    while x < r.mw:
        r.shade(r.box(x, 0, x + 0.09, r.mh), "#5a5c62", 0.4)
        r.light(r.box(x + 0.09, 0, x + 0.17, r.mh), alpha=0.15)
        x += 0.42


def paint(s, st):
    p = {}
    p["old"] = r = ot.block(s, "old silo", 26.0, 25.8, 18)
    concrete(r, False)
    p["patched"] = r = ot.block(s, "patched silo", 26.0, 25.8, 18)
    concrete(r, True)
    p["bin"] = r = ot.block(s, "steel bin", 33.0, 15.6, 16)
    corrugated(r, 9)
    p["cone"] = r = ot.block(s, "bin roof", 11.0, 11.0, 14)
    r.fill("#b4bbbd")
    r.mottle(3.0, 3.0, 0.09, warm=False)
    for k in range(20):
        a = k * math.pi / 10
        r.shade(r.line(5.5, 5.5, 5.5 + 7 * math.cos(a), 5.5 + 7 * math.sin(a), 0.1), "#5a5c62", 0.5)
    r.shade(r.oval(3.2, 3.6, 2.0, 1.6, 0.9), "#8a5a38", 0.35)
    r.fill("#63686c", r.oval(5.5, 5.5, 0.8, 0.8))
    p["slabtop"] = r = ot.block(s, "silo top", 8.6, 8.6, 12)
    r.fill("#a8a090")
    r.mottle(1.5, 1.5, 0.1)

    W, D, H = HH[1] - HH[0], HH[3] - HH[2], HH[4]
    for name, wide, seed in (("head front", W, 0), ("head side", D, 1)):
        p[name] = r = ot.block(s, name, wide, H, 17)
        concrete(r, False)
        for k, y in enumerate((5.5, 12.0, 18.5, 25.0, 31.5)):
            x = 1.4 + ((k + seed) % 2) * (wide - 4.2)
            r.fill("#8d8a82", r.box(x - 0.12, y - 0.12, x + 1.52, y + 1.72))
            op.pane(r, x, y, x + 0.66, y + 1.6, seed_x=k, lights=k in (0, 4) and seed == 0)
            op.pane(r, x + 0.74, y, x + 1.4, y + 1.6, seed_x=k + 1, lights=k == 4 and seed == 0)
            r.drip(x + 0.7, y - 0.1, 2.6, 0.5, "#5a4a3a", 0.45)
        if seed == 0:
            r.fill("#6a6660", r.box(2.0, 0, 3.4, 2.5))
            op.door(r, 2.1, 0.02, 3.3, 2.4, colour="#4a6a50", lights=False)
            r.fill(YELLOW, r.box(3.8, 1.2, 4.6, 2.2))
            r.fill(DARK, r.poly([(3.95, 1.35), (4.45, 1.35), (4.2, 1.95)]))
        else:
            for k in range(58):                              # the iron ladder up the side, painted
                r.fill("#4a4440", r.box(6.6, 1.0 + 0.6 * k, 7.3, 1.07 + 0.6 * k), 0.85)
            for x in (6.6, 7.24):
                r.fill("#3c3834", r.box(x, 0.8, x + 0.08, H - 1.0))

    p["sign"] = r = ot.block(s, "sign board", 8.0, 3.4, 30)
    r.fill("#2f5a46")
    r.fill("#ece5d0", r.box(0.2, 0.2, 7.8, 3.2))
    r.mottle(1.2, 0.9, 0.07)
    r.raised(0.4, 0.4, 7.6, 3.0, 0.08, sunk=True)
    for k, x in enumerate((1.1, 6.9)):                       # an ear of wheat either side of the empty field
        r.fill("#b8862a", r.line(x, 0.8, x, 2.6, 0.07))
        for j in range(4):
            y = 1.5 + 0.3 * j
            r.fill("#c9972e", r.line(x, y, x - 0.28, y + 0.3, 0.13))
            r.fill("#c9972e", r.line(x, y, x + 0.28, y + 0.3, 0.13))
    r.shade(op.ramp(r.noise(1.2, 0.8), 0.55, 0.9), "#7a5a3a", 0.3)
    r.drip(5.2, 3.0, 2.2, 0.25, alpha=0.4)

    p["gallery"] = r = ot.strip(s, "gallery", 13.0, 3.0, 24)
    sheet_metal(r, "#b9bdb6")
    for x in (1.2, 5.4, 10.4):
        r.fill("#6a6e70", r.box(x - 0.1, 1.2, x + 1.5, 2.3))
        op.pane(r, x, 1.3, x + 1.4, 2.2, lights=False, seed_x=x)
    r.shade(r.box(0, 0, 13, 0.35), "#3a2c22", 0.6)
    r.drip(3.6, 2.9, 2.0, 0.4, RUST, 0.5)
    r.drip(9.0, 2.9, 2.6, 0.3, RUST, 0.45)

    p["shed"] = r = ot.strip(s, "shed wall", 10.0, EAVE, 30)
    sheet_metal(r, "#9fa6a4")
    r.fill("#8d8579", r.box(0, 0, 10, 0.6))
    r.shade((1 - op.ramp(r.Y, 0.0, 2.0)) * (0.4 + 0.6 * r.noise(0.8, 0.5)), "#6a4c32", 0.6)
    for x, y in ((2.2, 6.0), (6.9, 4.2), (8.8, 6.1)):
        r.drip(x, y, 2.4, 0.3, RUST, 0.55)
    p["shed end"] = r = ot.block(s, "shed end", SHED[1] - SHED[0], RIDGE, 30)
    sheet_metal(r, "#9fa6a4")
    mid, half = MID - SHED[0], DOORW / 2
    r.fill("#5f6466", r.box(mid - half - 0.25, 0, mid + half + 0.25, DOORH + 0.25))
    for x in (mid - half - 0.25, mid + half):
        for k in range(14):
            r.fill(YELLOW if k % 2 == 0 else DARK, r.box(x, 0.4 * k, x + 0.25, 0.4 * k + 0.4))
    r.fill("#e8e2d0", r.box(mid - 1.6, DOORH + 0.45, mid + 1.6, DOORH + 1.05))       # the clearance board, painted over
    r.shade((1 - op.ramp(r.Y, 0.0, 2.0)) * (0.4 + 0.6 * r.noise(0.8, 0.5)), "#6a4c32", 0.5)
    for x in (1.4, 4.0, 10.6):
        r.drip(x, 6.0, 3.0, 0.3, RUST, 0.45)
    p["metal roof"] = r = ot.strip(s, "metal roof", 12.0, 7.0, 16)
    sheet_metal(r, "#7f8688")
    r.shade(r.oval(4, 2, 2.0, 1.5, 0.8), "#7a4220", 0.45)
    r.shade(r.oval(9.5, 5, 1.4, 2.0, 0.8), "#7a4220", 0.35)
    p["inshed"] = r = ot.strip(s, "shed inside", 10.0, EAVE, 24)
    r.fill("#8a908e")
    for k in range(5):
        r.fill("#55504c", r.box(2 * k, 0, 2 * k + 0.2, EAVE))
    for y in (2.0, 4.2):
        r.fill("#6a6660", r.box(0, y, 10, y + 0.14))
    r.shade(r.box(0, EAVE - 2.0, 10, EAVE) * op.ramp(r.Y, EAVE - 2.0, EAVE), "#4a3c30", 0.7)
    r.fill("#d9863a", r.box(3.0, 1.1, 3.6, 2.1))               # a hi-vis coat on its peg, a broom, a fire bottle
    r.fill("#e8d85a", r.box(3.0, 1.45, 3.6, 1.58))
    r.fill("#8c603c", r.line(5.2, 0.2, 5.6, 1.9, 0.07))
    r.fill("#c9a85a", r.box(4.9, 0.0, 5.45, 0.3))
    r.fill("#b03a2a", r.box(7.0, 0.8, 7.25, 1.5))
    r.shade((1 - op.ramp(r.Y, 0.0, 1.2)), "#7a5a30", 0.55)
    p["grate"] = r = ot.block(s, "scale deck", DOORW, 20.0, 24)
    r.fill("#8f887a")
    r.mottle(1.5, 1.5, 0.1)
    r.fill("#c9a24a", r.oval(3.5, 8.0, 3.0, 4.0, 0.9), 0.6)      # spilled grain
    r.fill("#24232a", r.box(1.6, 8.2, 5.4, 11.8))
    for k in range(12):
        r.fill("#77767a", r.box(1.7 + 0.31 * k, 8.3, 1.8 + 0.31 * k, 11.7))
    for x in (1.35, 5.4):
        r.fill(YELLOW, r.box(x, 8.0, x + 0.25, 12.0))
    for y in (8.0, 11.8):
        r.fill(YELLOW, r.box(1.35, y, 5.65, y + 0.2))
    r.fill("#5a5650", r.box(0.6, 14.0, 6.4, 19.0))
    r.raised(0.6, 14.0, 6.4, 19.0, 0.12, sunk=True)
    for x in (1.3, 5.2):
        r.shade(r.box(x, 0, x + 0.6, 20, 0.2), "#3a3028", 0.35)
    r.fill("#d8b45a", r.noise(0.12, 0.12) ** 6, 0.9)

    p["brick"] = r = ot.block(s, "office wall", 8.0, 3.2, 40)
    r.blocks(BRICK, 0.4, 0.14, 0.025, "#b8a890", vary=0.06)
    r.fill("#8d8579", r.box(0, 0, 8, 0.3))
    for x in (1.0, 5.6):
        r.fill("#d8d2c2", r.box(x - 0.08, 0.95, x + 1.48, 2.35))
        op.pane(r, x, 1.05, x + 0.66, 2.25, warm=0.3, seed_x=x)
        op.pane(r, x + 0.74, 1.05, x + 1.4, 2.25, blind=0.5 if x > 3 else 0.0, seed_x=x + 1)
    op.weather(r, top=0.3, foot=0.45, runs=3)
    p["office in"] = r = ot.block(s, "office inside", 8.0, 3.0, 36)
    r.fill("#d9cfb8")
    r.mottle(1.2, 0.9, 0.06)
    r.fill("#8c603c", r.box(0, 0, 8, 1.0))
    r.fill("#f2eee2", r.box(1.0, 1.3, 2.6, 2.4))                    # the week's loads on a board, a calendar, keys
    for k in range(6):
        r.fill("#55504a", r.box(1.1, 1.45 + 0.15 * k, 2.5 - 0.2 * (k % 3), 1.5 + 0.15 * k), 0.8)
    r.fill("#f2eee2", r.box(3.4, 1.5, 4.0, 2.3))
    r.fill("#b03a2a", r.box(3.4, 2.05, 4.0, 2.3))
    for k in range(5):
        r.fill("#c9a23a", r.box(5.0 + 0.2 * k, 1.55, 5.08 + 0.2 * k, 1.8))
    r.fill("#d9863a", r.box(6.6, 1.0, 7.2, 2.1))
    ot.under(r, 0.5, 0.5)
    p["desk"] = r = ot.block(s, "desk", 2.0, 0.8, 40)
    r.fill("#8c603c")
    r.mottle(0.6, 0.2, 0.1)
    r.fill("#efeadc", r.box(0.3, 0.2, 0.8, 0.65))
    r.fill("#3a5a7a", r.oval(1.5, 0.45, 0.09, 0.09))
    p["booth"] = r = ot.block(s, "booth wall", 3.0, 2.7, 48)
    r.fill("#d8d0ba")
    r.mottle(0.9, 0.7, 0.07)
    r.fill("#2f5a46", r.box(0, 0, 3, 0.45))
    r.fill("#8d8a82", r.box(0.45, 1.05, 2.55, 2.15))
    op.pane(r, 0.55, 1.15, 1.47, 2.05, warm=0.6)
    op.pane(r, 1.53, 1.15, 2.45, 2.05, warm=0.6, seed_x=2)
    r.fill("#f2eee2", r.box(1.1, 0.6, 1.9, 0.92))
    op.weather(r, top=0.35, foot=0.4, runs=3)
    p["ceil"] = ot.flat(s, "ceiling", "#e4dece", 0.05)
    p["floorb"] = ot.flat(s, "floor boards", "#8a7458", 0.14)
    p["asphalt"] = r = ot.strip(s, "lane", 10.0, 7.0, 20)
    r.fill("#57565a")
    r.mottle(1.0, 1.0, 0.12, warm=False)
    for y in (1.6, 5.2):
        r.shade(r.box(0, y, 10, y + 0.7, 0.2), "#2a2422", 0.4)
    r.fill("#c9a24a", r.noise(0.15, 0.15) ** 7, 0.9)
    p["track"] = r = ot.strip(s, "ballast", 6.0, 3.0, 28)
    r.fill("#7a7064")
    r.mottle(0.18, 0.18, 0.28)
    for k in range(9):
        r.fill("#4a3528", r.box(k * 0.667 + 0.12, 0.3, k * 0.667 + 0.4, 2.7))
    r.shade(r.box(0, 0.9, 6, 2.1, 0.3), "#4a3020", 0.35)
    r.fill("#d0ac50", r.noise(0.15, 0.15) ** 7, 0.8)
    p["rail"] = ot.flat(s, "rail", "#6a5044", 0.12)
    p["steel"] = ot.flat(s, "steelwork", "#868d90", 0.12)
    p["dark"] = ot.flat(s, "dark", DARK, 0.1)
    p["yellow"] = ot.flat(s, "yellow", YELLOW, 0.12)
    p["sack"] = r = ot.block(s, "seed sacks", 1.6, 0.9, 40)
    r.fill("#c8b488")
    r.mottle(0.3, 0.2, 0.1)
    for y in (0.3, 0.6):
        r.shade(r.box(0, y, 1.6, y + 0.04), "#5a4020", 0.8)
    r.fill("#2f6a46", r.box(0.5, 0.65, 1.1, 0.82))
    return p


# ---------------------------------------------------------------- shapes
def bar(t, r, a, b, w):
    """A square bar from a to b (a spout, a conveyor, a strut): four faces."""
    import numpy as np
    a, b = np.array(a, float), np.array(b, float)
    d = b - a
    d /= np.linalg.norm(d)
    u = np.cross(d, (0, 1, 0) if abs(d[1]) < 0.9 else (1, 0, 0))
    u /= np.linalg.norm(u)
    v = np.cross(u, d)
    ring = [(-u - v), (u - v), (u + v), (-u + v)]
    for i in range(4):
        e, f = ring[i] * w / 2, ring[(i + 1) % 4] * w / 2
        pts = [tuple(a + f), tuple(a + e), tuple(b + e), tuple(b + f)]
        sh.shape(t, r, pts, [(0, 0), (0.9, 0), (0.9, 0.7), (0, 0.7)])


def silos(t, p, far):
    n = 5 if far else 12
    for i, (x, rad, h, turn) in enumerate(OLD):
        sh.round_wall(t, p["patched" if i in (0, 2) else "old"], x, SZ, rad, 0, h, n, turn=turn)
        if not far:
            sh.cap(t, p["slabtop"], x, SZ, rad, h, n, 0.5, turn=turn)
        elif i == 0:                                     # the one silo the gallery does not cover
            t.flat_up(x - 0.7 * rad, x + 0.7 * rad, SZ - 0.7 * rad, SZ + 0.7 * rad, h, p["slabtop"], whole=True)
    m = 5 if far else 10
    for x, rad, h, turn in NEW:
        sh.round_wall(t, p["bin"], x, SZ, rad, 0, h, m, turn=turn)
        sh.cap(t, p["cone"], x, SZ, rad + (0 if far else 0.2), h, m, rad * 0.45, turn=turn)


def head(t, p, far):
    x0, x1, z0, z1, H = HH
    t.face("south", x0, x1, 0, H, z1, p["head front"], whole=True)
    t.face("north", x0, x1, 0, H, z0, p["head front"], whole=True)
    t.face("east", z0, z1, 0, H, x1, p["head side"], whole=True)
    t.face("west", z0, z1, 0, H, x0, p["head side"], whole=True)
    xm, top = (x0 + x1) / 2, H + 2.4
    r = p["metal roof"]
    for a, b, flip in ((x0 - 0.35, xm, False), (x1 + 0.35, xm, True)):
        pts = [(a, H, z1 + 0.35), (a, H, z0 - 0.35), (b, top, z0 - 0.35), (b, top, z1 + 0.35)]
        if not flip:
            pts = [pts[1], pts[0], pts[3], pts[2]]
        sh.shape(t, r, pts, [(0, 0), (9.9, 0), (9.9, 5.4), (0, 5.4)])
    for z, pts in ((z1, [(x0, H, z1), (x1, H, z1), (xm, top, z1)]), (z0, [(x1, H, z0), (x0, H, z0), (xm, top, z0)])):
        sh.shape(t, p["gallery"], pts, [(0, 0), (9.4, 0), (4.7, 2.4)])


def gallery(t, p, far):
    t.box((-22.0, 27.3, SZ), (26.0, 3.0, 4.4), p["gallery"], sides="SN" if far else "SNW")
    t.flat_up(-35.2, -8.9, SZ - 2.5, SZ + 2.5, 28.95, p["metal roof"], whole=True)
    if far:
        return
    t.flat_up(-35.0, -9.0, SZ - 2.2, SZ + 2.2, 25.8, p["metal roof"], down=True, whole=True)
    t.box((-13.6, 30.2, SZ), (3.4, 2.4, 3.6), p["gallery"], sides="SNEWU", per={"U": p["metal roof"]})
    # the sign on the gallery's face, a blank panel
    t.box((-24.0, 27.4, SZ + 2.32), (8.0, 3.4, 0.16), p["sign"], sides="SEWUD", per={"E": p["dark"], "W": p["dark"], "U": p["dark"], "D": p["dark"]})
    # the legs that lift grain: casing up the front of the head house, spouts to the bins
    t.box((-1.6, 18.6, 3.15), (1.1, 37.2, 1.0), p["steel"], sides="SEW")
    t.box((-1.6, 37.6, 2.5), (1.6, 1.4, 2.4), p["steel"], sides="SNEWUD")
    bar(t, p["steel"], (0.4, 30.0, -1.6), (6.8, 18.4, SZ), 0.7)
    bar(t, p["steel"], (0.4, 33.0, -3.4), (18.6, 15.6, SZ - 0.6), 0.55)
    bar(t, p["steel"], (-9.0, 33.5, SZ), (-13.6, 31.4, SZ), 0.7)
    # rails round the gallery roof
    for z in (SZ - 2.45, SZ + 2.45):
        t.box((-22.1, 29.95, z), (26.2, 0.08, 0.08), p["dark"], sides="SNU")
        for k in range(6):
            t.box((-35.1 + 5.2 * k, 29.45, z), (0.08, 1.0, 0.08), p["dark"], sides="SNEW")


def shed(t, p, far):
    x0, x1, z0, z1 = SHED
    holes = [] if far else [(MID, DOORW, 0.0, DOORH)]
    for way, z in (("south", z1), ("north", z0)):
        for a, b, c, d in wall_pieces(x0, x1, 0, EAVE, holes):
            u = (lambda x: x - x0) if way == "south" else (lambda x: x1 - x)
            pts = [(a, c, z), (b, c, z), (b, d, z), (a, d, z)] if way == "south" else [(b, c, z), (a, c, z), (a, d, z), (b, d, z)]
            sh.shape(t, p["shed end"], pts, [(u(q[0]), q[1]) for q in pts])
        xm = (x0 + x1) / 2
        pts = [(x0, EAVE, z), (x1, EAVE, z), (xm, RIDGE, z)] if way == "south" else [(x1, EAVE, z), (x0, EAVE, z), (xm, RIDGE, z)]
        sh.shape(t, p["shed end"], pts, [(0, EAVE), (x1 - x0, EAVE), ((x1 - x0) / 2, RIDGE)])
    t.wall("west", x0, z0, z1, 0, EAVE, p["shed"])
    t.wall("east", x1, z0, z1, 0, EAVE, p["shed"])
    xm = (x0 + x1) / 2
    r = p["metal roof"]
    for a, flip in ((x0 - 0.4, False), (x1 + 0.4, True)):
        for u0, u1, v0, v1 in ((z0 - 0.4, z1 + 0.4, 0, 1),):
            pts = [(a, EAVE - 0.05, u0), (a, EAVE - 0.05, u1), (xm, RIDGE + 0.1, u1), (xm, RIDGE + 0.1, u0)]
            if flip:
                pts = [pts[1], pts[0], pts[3], pts[2]]
            sh.shape(t, r, pts, [(0, 0), (12, 0), (12, 7), (0, 7)])
            if not far:
                sh.shape(t, p["dark"], pts[::-1], [(0, 0), (0.9, 0), (0.9, 0.7), (0, 0.7)], 0.8)


def office(t, p, far):
    x0, x1, z0, z1 = OFF
    hole = [] if far else [OFFDOOR]
    t.wall("east", x1, z0, z1, 0, 3.2, p["brick"], hole)
    t.face("south", x0, x1, 0, 3.2, z1, p["brick"], A0=x0 - 0.4)
    t.face("north", x0, x1, 0, 3.2, z0, p["brick"], A1=x1 + 0.4)
    t.face("west", z0, z1, 0, 3.2, x0, p["brick"], whole=True)
    t.box(((x0 + x1) / 2, 3.32, (z0 + z1) / 2), (x1 - x0 + 0.4, 0.24, z1 - z0 + 0.4), p["steel"], sides="SNEWU", per={"U": p["metal roof"] if far else p["dark"]})
    if far:
        return
    t.box((43.6, 3.75, -10.6), (1.0, 0.6, 1.0), p["steel"], sides="SNEWU")


def booth(t, p, far):
    x0, x1, z0, z1 = BOOTH
    hole = [] if far else [BOOTHDOOR]
    t.face("south", x0, x1, 0, 2.7, z1, p["booth"], whole=True)
    t.face("north", x0, x1, 0, 2.7, z0, p["booth"], whole=True)
    t.face("west", z0, z1, 0, 2.7, x0, p["booth"], whole=True)
    t.wall("east", x1, z0, z1, 0, 2.7, p["booth"], hole)
    t.box(((x0 + x1) / 2 - 0.15, 2.82, (z0 + z1) / 2), (3.7, 0.24, 3.5), p["steel"], sides="SNEWU" if far else "SNEWUD")


def outside(t, p, far):
    silos(t, p, far)
    head(t, p, far)
    gallery(t, p, far)
    shed(t, p, far)
    if far:
        return
    office(t, p, far)
    booth(t, p, far)
    # the lane in off the highway, through the shed, and the siding behind
    t.flat_up(30.5, 37.5, 11.0, 17.0, 0.03, p["asphalt"], whole=True)
    t.flat_up(30.5, 37.5, -13.0, -9.0, 0.03, p["asphalt"], whole=True)
    t.flat_up(37.5, 41.4, 11.0, 15.0, 0.025, p["asphalt"], whole=True)
    t.flat_up(-44.0, 40.0, -17.6, -14.6, 0.04, p["track"])
    for z in (-16.85, -15.35):
        t.box((-2.0, 0.13, z), (84.0, 0.16, 0.10), p["rail"], sides="SNU")
    # the loading spout over the siding, on its own steel
    bar(t, p["steel"], (-5.0, 24.0, -6.6), (-5.0, 7.0, -15.4), 0.6)
    bar(t, p["steel"], (-5.0, 7.0, -15.4), (-5.0, 5.0, -16.1), 0.45)
    for x in (-8.0, -2.0):
        t.box((x, 3.6, -13.6), (0.24, 7.2, 0.24), p["steel"], sides="SNEW")
    t.box((-5.0, 7.25, -13.6), (6.4, 0.2, 0.24), p["steel"], sides="SNUD")
    # catwalk from the head house over to the first steel bin, a fan at its foot, the other bin's
    t.box((2.0, 16.4, SZ + 0.6), (3.2, 0.15, 1.2), p["dark"], sides="SNUD")
    for x, z in ((10.0, 3.4), (20.5, 3.0)):
        t.box((x, 0.55, z), (1.3, 1.1, 1.2), p["steel"], sides="SNEWU")
        bar(t, p["steel"], (x - 0.4, 0.5, z - 0.4), (x - 1.6, 0.5, z - 1.8), 0.6)
    # the probe arm at the booth, bollards, sacks and a pallet by the head house door
    t.box((40.9, 2.6, 13.6), (0.3, 5.2, 0.3), p["yellow"], sides="SNEW")
    bar(t, p["yellow"], (40.9, 5.1, 13.6), (35.6, 5.4, 13.6), 0.22)
    t.box((35.6, 4.7, 13.6), (0.14, 1.5, 0.14), p["steel"], sides="SNEW")
    for x, z in ((29.6, 11.8), (38.2, 11.8), (40.6, 15.6), (29.6, -9.8), (38.2, -9.8)):
        t.box((x, 0.6, z), (0.28, 1.2, 0.28), p["yellow"], sides="SNEWU")
    t.box((-3.4, 0.55, 3.6), (1.6, 0.9, 1.0), p["sack"], sides="SNEWU")
    t.box((-3.2, 1.2, 3.55), (1.3, 0.4, 0.8), p["sack"], sides="SNEWU")
    t.box((-3.4, 0.05, 3.6), (1.9, 0.1, 1.3), p["floorb"], sides="SNEWU")


def inside(t, p):
    x0, x1, z0, z1 = SHED
    t.wall("east", x0 + 0.25, z0, z1, 0, EAVE, p["inshed"])
    t.wall("west", x1 - 0.25, z0, z1, 0, EAVE, p["inshed"])
    for way, z in (("north", z1 - 0.25), ("south", z0 + 0.25)):
        t.wall(way, z, x0 + 0.25, x1 - 0.25, 0, EAVE, p["inshed"], [(MID, DOORW, 0.0, DOORH)])
    xm = (x0 + x1) / 2
    sh.shape(t, p["inshed"], [(x0, EAVE, z0 + 0.25), (x1, EAVE, z0 + 0.25), (xm, RIDGE, z0 + 0.25)], [(0, 3.4), (10, 3.4), (5, 6.0)], 0.7)
    sh.shape(t, p["inshed"], [(x1, EAVE, z1 - 0.25), (x0, EAVE, z1 - 0.25), (xm, RIDGE, z1 - 0.25)], [(0, 3.4), (10, 3.4), (5, 6.0)], 0.7)
    t.flat_up(x0 + 0.25, MID - DOORW / 2, z0, z1, FLOOR, p["asphalt"], whole=True)
    t.flat_up(MID + DOORW / 2, x1 - 0.25, z0, z1, FLOOR, p["asphalt"], whole=True)
    t.flat_up(MID - DOORW / 2, MID + DOORW / 2, z0, z1, FLOOR, p["grate"], whole=True)
    for z in (z0, z1 - 0.25):
        for way, x in (("east", MID - DOORW / 2), ("west", MID + DOORW / 2)):
            t.face(way, z, z + 0.25, 0, DOORH, x, p["yellow"], whole=True)
        t.flat_up(MID - DOORW / 2, MID + DOORW / 2, z, z + 0.25, DOORH, p["dark"], down=True, whole=True)
    bar(t, p["steel"], (29.0, 7.4, -1.0), (32.6, 4.4, 0.0), 0.5)          # the drop spout
    t.box((29.0, 0.55, 6.0), (1.2, 1.1, 2.2), p["steel"], sides="SEWNU")

    a, b, c, d = OFF
    t.wall("west", b - 0.25, c + 0.25, d - 0.25, FLOOR, 3.0, p["office in"], [OFFDOOR])
    t.face("east", c + 0.25, d - 0.25, FLOOR, 3.0, a + 0.1, p["office in"], whole=True)
    t.face("south", a + 0.1, b - 0.25, FLOOR, 3.0, c + 0.25, p["office in"], whole=True)
    t.face("north", a + 0.1, b - 0.25, FLOOR, 3.0, d - 0.25, p["office in"], whole=True)
    t.flat_up(a + 0.1, b - 0.25, c + 0.25, d - 0.25, FLOOR, p["floorb"], whole=True)
    t.flat_up(b - 0.25, b, OFFDOOR[0] - 0.55, OFFDOOR[0] + 0.55, FLOOR, p["floorb"], whole=True)
    t.flat_up(a + 0.1, b - 0.25, c + 0.25, d - 0.25, 3.0, p["ceil"], down=True, whole=True)
    jamb(t, p["dark"], b - 0.25, b, OFFDOOR)
    t.box((42.0, 0.76, -10.6), (1.0, 0.08, 2.0), p["desk"], sides="SNEWU")
    for z in (-11.5, -9.7):
        t.box((42.0, 0.38, z), (0.9, 0.72, 0.08), p["dark"], sides="SN")
    t.box((41.1, 0.45, -10.6), (0.5, 0.9, 0.5), p["dark"], sides="SNEWU")
    t.box((41.0, 0.9, -5.2), (0.6, 1.8, 0.9), p["steel"], sides="SNEWU")

    a, b, c, d = BOOTH
    t.face("east", c + 0.15, d - 0.15, FLOOR, 2.6, a + 0.15, p["office in"], whole=True)
    t.face("south", a + 0.15, b - 0.15, FLOOR, 2.6, c + 0.15, p["office in"], whole=True)
    t.face("north", a + 0.15, b - 0.15, FLOOR, 2.6, d - 0.15, p["office in"], whole=True)
    t.wall("west", b - 0.15, c + 0.15, d - 0.15, FLOOR, 2.6, p["office in"], [BOOTHDOOR])
    t.flat_up(a + 0.15, b, c + 0.15, d - 0.15, FLOOR, p["floorb"], whole=True)
    t.flat_up(a + 0.15, b - 0.15, c + 0.15, d - 0.15, 2.6, p["ceil"], down=True, whole=True)
    jamb(t, p["dark"], b - 0.15, b, BOOTHDOOR)
    t.box((41.9, 0.95, 12.9), (0.6, 0.08, 2.2), p["desk"], sides="SNEWUD")
    t.box((42.8, 0.3, 11.9), (0.45, 0.6, 0.45), p["dark"], sides="SNEWU")


def jamb(t, r, x0, x1, hole):
    z0, z1 = hole[0] - hole[1] / 2, hole[0] + hole[1] / 2
    t.face("south", x0, x1, 0, hole[3], z0, r, whole=True)
    t.face("north", x0, x1, 0, hole[3], z1, r, whole=True)
    t.flat_up(x0, x1, z0, z1, hole[3], r, down=True, whole=True)


def model(t, p, st, far):
    outside(t, p, far)
    if far:
        return
    t.inside()
    inside(t, p)


def walls():
    out = []
    for x, rad, h, _ in OLD + NEW:                             # two crossed boxes stand in for a round wall
        out += [(x - 0.92 * rad, x + 0.92 * rad, 0, h, SZ - 0.4 * rad, SZ + 0.4 * rad),
                (x - 0.4 * rad, x + 0.4 * rad, 0, h, SZ - 0.92 * rad, SZ + 0.92 * rad),
                (x - 0.7 * rad, x + 0.7 * rad, 0, h, SZ - 0.7 * rad, SZ + 0.7 * rad)]
    out += [(HH[0], HH[1], 0, HH[4], HH[2], HH[3]), (-35.2, -8.9, 25.8, 28.95, SZ - 2.5, SZ + 2.5), (-15.3, -11.9, 28.95, 31.4, SZ - 1.8, SZ + 1.8), (-2.15, -1.05, 0, 37.2, 2.65, 3.65)]
    x0, x1, z0, z1 = SHED
    out += [(x0, x0 + 0.25, 0, EAVE, z0, z1), (x1 - 0.25, x1, 0, EAVE, z0, z1)]
    for z in (z0, z1 - 0.25):
        out += [(a, b, c, d, z, z + 0.25) for a, b, c, d in wall_pieces(x0, x1, 0, EAVE, [(MID, DOORW, 0.0, DOORH)])]
    for (a, b, c, d), h, t, door in ((OFF, 3.2, 0.25, OFFDOOR), (BOOTH, 2.7, 0.15, BOOTHDOOR)):
        out += [(a, b, 0, h, c, c + t), (a, b, 0, h, d - t, d), (a, a + t, 0, h, c, d), (a, b, h, h + 0.2, c, d)]
        out += [(b - t, b, y0, y1, p0, p1) for p0, p1, y0, y1 in wall_pieces(c, d, 0, h, [door])]
    out += [(41.5, 42.5, 0, 0.8, -11.6, -9.6), (40.7, 41.3, 0, 1.8, -5.65, -4.75), (41.6, 42.2, 0, 1.0, 11.8, 14.0),
            (28.4, 29.6, 0, 1.1, 4.9, 7.1), (40.75, 41.05, 0, 5.2, 13.45, 13.75), (-4.2, -2.6, 0, 1.4, 3.1, 4.1),
            (9.35, 10.65, 0, 1.1, 2.8, 4.0), (19.85, 21.15, 0, 1.1, 2.4, 3.6)]
    out += [(x - 0.14, x + 0.14, 0, 1.2, z - 0.14, z + 0.14) for x, z in ((29.6, 11.8), (38.2, 11.8), (40.6, 15.6), (29.6, -9.8), (38.2, -9.8))]
    out += [(x - 0.12, x + 0.12, 0, 7.2, -13.72, -13.48) for x in (-8.0, -2.0)]
    return out


def pitched(b):
    """The two roofs that slope, as they are drawn (until 2026-12-23 a flat lid stood in for the shed's, and nothing for the
    head house's), and the shed's gables."""
    x0, x1, z0, z1, h = HH
    for a, c, eave, top, e0, e1 in ((x0 - 0.35, (x0 + x1) / 2, h, h + 2.4, z0 - 0.35, z1 + 0.35),
                                    (x1 + 0.35, (x0 + x1) / 2, h, h + 2.4, z0 - 0.35, z1 + 0.35),
                                    (SHED[0] - 0.4, MID, EAVE - 0.05, RIDGE + 0.1, SHED[2] - 0.4, SHED[3] + 0.4),
                                    (SHED[1] + 0.4, MID, EAVE - 0.05, RIDGE + 0.1, SHED[2] - 0.4, SHED[3] + 0.4)):
        edge, ys = [(c, e0), (a, e0), (a, e1), (c, e1)], [top, eave, eave, top]
        if a > c:
            edge, ys = edge[::-1], ys[::-1]
        b.slab(edge, 0, 0, b.first, solid=True, seen=False, top_y=ys, bottom_y=[y - 0.15 for y in ys])
    for z in (SHED[3], SHED[2] + 0.25):
        b.extrude([(MID, z), (MID, z - 0.25)], [(SHED[0] - MID, EAVE), (SHED[1] - MID, EAVE), (0.0, RIDGE)], b.first, solid=True, seen=False)


sys.modules["its own walls"] = sh.own_solid("oxgate_grain_elevator_painted", walls(), extra=pitched)
ot.build(__file__, "its own walls", {"": {"seed": 71}}, paint, model,
         "Oxgate's grain elevator, painted: four old concrete silos under a conveyor gallery, a 38 m head house, two newer "
         "steel bins, a drive-through tipping shed with its scale and grate, a sample booth with a probe arm, the staff office "
         "at the east end and a rail siding behind. Blank sign on the gallery.")
