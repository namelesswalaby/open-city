"""Oxgate's farm machinery dealer, painted: ribbed steel, the workshop's tools and the parts shelves are pictures.

Run with:  python3 art/build.py oxgate_implement_dealer_painted
Today's shape and solid (art/oxgate_implement_dealer.py), on art/lib/oc_trade.py. A firm from Port Accord owns it:
tractors stand on the grass, parts are at the back. The roof sign stays blank, as today's.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import oc_painter as op
import oc_trade as ot

CREAM, GREEN, YELLOW, ROOF, DARK, CONC = "#dcd5c4", "#2f6038", "#d8a828", "#7b8289", "#33383c", "#a29d93"
FL, EAVE, CEIL, T = 0.06, 5.8, 3.4, 0.34
W, E, N, S = -15.0, 15.0, -10.0, 10.0
BAYS = [(-9.0, 4.8, FL, FL + 4.6), (-1.5, 4.8, FL, FL + 4.6)]
SHOP = (9.5, 2.2, FL, FL + 2.5)
BACK = (-12.0, 1.2, FL, FL + 2.25)
PASS = (4.0, 1.4, FL, FL + 2.3)                              # in the partition at x = 4: middle z


def ribbed(r, green_foot=True):
    r.fill(CREAM)
    r.mottle(2.0, 1.6, 0.06)
    x = 0.0
    while x < r.mw:
        r.shade(r.box(x, 0, x + 0.06, r.mh), "#7a746a", 0.5)
        r.light(r.box(x + 0.06, 0, x + 0.13, r.mh), alpha=0.18)
        x += 0.45
    if green_foot:
        r.fill(GREEN, r.box(0, 0, r.mw, 1.3), 0.93)
        r.fill(YELLOW, r.box(0, 1.3, r.mw, 1.42))
    r.fill(GREEN, r.box(0, EAVE - 0.43, r.mw, EAVE))
    r.fill(YELLOW, r.box(0, EAVE - 0.54, r.mw, EAVE - 0.43))
    r.shade((1 - op.ramp(r.Y, 0.0, 1.4)) * (0.35 + 0.65 * r.noise(0.7, 0.45)), "#6a4c30", 0.65)


def paint(s, st):
    p = {}
    p["front"] = r = ot.block(s, "front", 30.0, EAVE, 32)
    ribbed(r)
    for mid, w, _, head in BAYS:
        x = mid - W
        r.fill(DARK, r.box(x - w / 2 - 0.14, 0, x + w / 2 + 0.14, head + 0.14))
        r.shade(r.box(x - w / 2 - 0.6, head + 0.3, x + w / 2 + 0.6, head + 0.6), "#4a3a2a", 0.3)
    for a in (4.3, 10.9):                                                       # the showroom glass, either side of its door
        x = a - W
        r.fill(GREEN, r.box(x - 0.06, 0, x + 3.86, 0.62))
        ot.glazing(r, x, 0.65, x + 3.8, 2.7, panes=3, frame="#4a4e50")
    r.fill("#c2c4c0", r.box(SHOP[0] - W - 1.2, 0, SHOP[0] - W + 1.2, 2.66))
    r.fill("#f2eee2", r.box(12.6, 1.6, 13.4, 2.5))                               # a seed-drill poster by the bays
    r.fill(GREEN, r.box(12.68, 2.15, 13.32, 2.42))
    r.fill(DARK, r.oval(12.85, 1.85, 0.15, 0.15))
    r.fill(DARK, r.oval(13.18, 1.8, 0.09, 0.09))
    for x, y in ((1.0, 5.2), (13.0, 5.2), (23.4, 4.6), (28.6, 5.0)):
        r.drip(x, y, 2.4, 0.3, "#8a5030", 0.45)
    p["back"] = r = ot.block(s, "back", 30.0, EAVE, 24)
    ribbed(r)
    r.fill(DARK, r.box(E - BACK[0] - 0.72, 0, E - BACK[0] + 0.72, BACK[3] + 0.12))
    for x, y in ((4.0, 5.2), (11.0, 4.4), (19.0, 5.3), (25.0, 3.6)):
        r.drip(x, y, 3.0, 0.45, "#8a5030", 0.55)
    r.fill("#b9b2a0", r.box(21.0, 1.5, 24.0, 3.9), 0.85)                         # one sheet replaced, not matched
    p["west"] = r = ot.block(s, "west wall", 20.0, EAVE, 24)
    ribbed(r)
    for x, y in ((3.0, 5.2), (13.0, 4.0), (17.5, 5.3)):
        r.drip(x, y, 2.8, 0.4, "#8a5030", 0.5)
    p["east"] = r = ot.block(s, "east wall", 20.0, EAVE, 32)                      # seen from the east: left is south
    ribbed(r)
    r.fill(GREEN, r.box(0.4, 0, 11.6, 0.62))
    ot.glazing(r, 0.55, 0.65, 11.45, 2.7, panes=7, frame="#4a4e50")
    r.drip(15.0, 5.2, 3.0, 0.4, "#8a5030", 0.5)

    p["roof"] = r = ot.strip(s, "roof", 10.0, 7.0, 18)
    r.fill(ROOF)
    r.mottle(2.5, 2.0, 0.08, warm=False)
    x = 0.0
    while x < 10.0:
        r.shade(r.box(x, 0, x + 0.08, 7.0), "#4a4e54", 0.55)
        r.light(r.box(x + 0.08, 0, x + 0.16, 7.0), alpha=0.16)
        x += 0.5
    r.shade(r.oval(2.8, 3.0, 1.0, 2.2, 0.8), "#8a4a24", 0.45)
    r.shade(r.oval(8.0, 5.5, 1.5, 0.8, 0.8), "#8a4a24", 0.3)
    p["sign"] = r = ot.block(s, "roof sign", 16.0, 1.65, 40)
    r.fill(GREEN)
    r.fill("#ece6d2", r.box(0.6, 0.17, 15.4, 1.48))
    r.mottle(1.6, 0.6, 0.06)
    r.fill(YELLOW, r.box(0.6, 0.17, 15.4, 0.34))
    r.raised(0.75, 0.42, 15.25, 1.36, 0.06, sunk=True)
    for x in (1.45, 14.55):                                                      # a cog at each end
        for k in range(8):
            a = k * math.pi / 4
            r.fill(GREEN, r.line(x, 0.9, x + 0.38 * math.cos(a), 0.9 + 0.38 * math.sin(a), 0.11))
        r.fill(GREEN, r.oval(x, 0.9, 0.27, 0.27))
        r.fill("#ece6d2", r.oval(x, 0.9, 0.09, 0.09))
    r.drip(9.0, 1.45, 1.1, 0.2, alpha=0.4)

    p["inshop"] = r = ot.strip(s, "workshop wall", 9.0, EAVE, 30)
    r.fill("#c9c2ae")
    r.mottle(1.5, 1.2, 0.07)
    r.fill(GREEN, r.box(0, 0, 9, 1.0), 0.85)
    for x in (0.0, 4.5):
        r.fill("#8a4a30", r.box(x, 0, x + 0.18, EAVE))
    r.fill("#8a6a48", r.box(1.0, 1.3, 3.8, 3.0))                                 # the tool board, each with its outline
    for k, (x, h) in enumerate(((1.3, 1.1), (1.7, 0.9), (2.1, 0.7))):
        r.fill(DARK, r.line(x, 2.7, x, 2.7 - h, 0.07))
        r.fill(DARK, r.oval(x, 2.72, 0.12, 0.12))
    r.fill(DARK, r.line(2.6, 2.6, 2.6, 1.6, 0.05))
    r.fill("#b03a2a", r.box(2.45, 2.55, 2.85, 2.8))
    r.fill("#c9a85a", r.oval(3.3, 2.2, 0.35, 0.35))
    r.fill("#8a6a48", r.oval(3.3, 2.2, 0.2, 0.2))
    r.fill("#d9863a", r.box(5.4, 1.0, 6.1, 2.2))
    r.fill("#e8d85a", r.box(5.4, 1.45, 6.1, 1.6))
    r.fill("#f2eee2", r.box(6.8, 1.5, 7.5, 2.4))
    r.fill("#b03a2a", r.box(6.8, 2.15, 7.5, 2.4))
    r.shade((1 - op.ramp(r.Y, 0.0, 1.8)) * (0.4 + 0.6 * r.noise(0.5, 0.4)), "#3a2a20", 0.55)
    ot.under(r, 0.6, 1.4)
    p["slab"] = r = ot.block(s, "shop floor", 30.0, 20.0, 18)
    r.fill(CONC)
    r.mottle(3.0, 2.5, 0.1)
    for k in range(1, 6):
        r.shade(r.box(5 * k, 0, 5 * k + 0.06, 20), "#5a5248", 0.6)
    for x, y in ((6.0, 9.0), (13.0, 12.0), (7.5, 4.0), (12.0, 7.0)):
        r.shade(r.oval(x, y, float(r.rng.uniform(0.5, 1.3)), float(r.rng.uniform(0.5, 1.0)), 0.8), "#2a2420", 0.6)
    for mid, w, _, _ in BAYS:
        for x in (mid - W - w / 2 + 0.15, mid - W + w / 2 - 0.3):
            r.fill(YELLOW, r.box(x, 2.0, x + 0.15, 20.0), 0.7)
    p["racks"] = r = ot.block(s, "parts racks", 16.0, 2.4, 40)
    r.fill("#3e454b")
    for row in range(4):
        y = 0.1 + 0.58 * row
        r.fill("#8a9096", r.box(0, y - 0.07, 16, y))
        x = 0.1
        while x < 15.7:
            w = float(r.rng.uniform(0.25, 0.8))
            kind = int(r.rng.integers(4))
            h = float(r.rng.uniform(0.2, 0.46))
            if kind == 0:
                r.fill("#b08a5a", r.box(x, y, x + w - 0.06, y + h))
                r.fill("#e8e2d0", r.box(x + 0.05, y + 0.06, x + min(w - 0.1, 0.3), y + 0.15))
            elif kind == 1:
                r.fill("#151416", r.oval(x + 0.23, y + 0.23, 0.22, 0.22))
                r.fill("#6a7076", r.oval(x + 0.23, y + 0.23, 0.08, 0.08))
                w = 0.52
            elif kind == 2:
                for k in range(3):
                    r.fill((GREEN, YELLOW, "#a83a28")[int(r.rng.integers(3))], r.box(x + 0.14 * k, y, x + 0.14 * k + 0.11, y + 0.3))
                w = 0.46
            else:
                r.fill("#9aa0a4", r.line(x, y + 0.08, x + w - 0.1, y + 0.3, 0.07))
            x += w
    for x in range(9):
        r.fill("#23282c", r.box(2 * x - 0.05, 0, 2 * x + 0.05, 2.4))
    p["show"] = r = ot.strip(s, "showroom wall", 9.0, CEIL, 34)
    r.fill("#e6ded0")
    r.mottle(1.4, 1.0, 0.05)
    r.fill("#8c603c", r.box(0, 0, 9, 0.9))
    r.fill(GREEN, r.box(0, 0.9, 9, 1.0))
    r.fill("#f2eee2", r.box(0.8, 1.4, 2.6, 2.7))                                 # a parts diagram
    for k in range(5):
        r.fill("#55504a", r.oval(1.1 + 0.33 * k, 2.0 + 0.2 * (k % 2), 0.13, 0.13))
        r.fill("#f2eee2", r.oval(1.1 + 0.33 * k, 2.0 + 0.2 * (k % 2), 0.06, 0.06))
    r.fill("#8a9096", r.box(3.6, 1.2, 6.4, 2.8))
    for row in range(3):
        for k in range(8):
            r.fill((GREEN, YELLOW, "#a83a28", "#e8e2d0")[int(r.rng.integers(4))], r.box(3.75 + 0.32 * k, 1.35 + 0.5 * row, 3.98 + 0.32 * k, 1.66 + 0.5 * row))
    r.fill("#4a6a8a", r.box(7.2, 1.7, 8.2, 2.5))
    r.fill("#8ab06a", r.box(7.28, 1.78, 8.12, 2.05))
    r.fill(GREEN, r.box(7.5, 2.0, 7.85, 2.2))
    ot.under(r, 0.45, 0.5)
    p["counter"] = r = ot.block(s, "counter", 7.2, 1.0, 40)
    r.fill(GREEN)
    r.mottle(0.9, 0.2, 0.08)
    r.fill(YELLOW, r.box(0, 0.7, 7.2, 0.8))
    for k in range(1, 6):
        r.shade(r.box(1.2 * k, 0, 1.2 * k + 0.03, 1.0), "#0a1a0c", 0.6)
    p["wood"] = ot.flat(s, "counter top", "#8c603c", 0.14)
    p["ceil"] = r = ot.block(s, "ceiling", 10.8, 11.8, 14)
    r.fill("#e2dccc")
    r.mottle(2.0, 2.0, 0.05)
    for x in (3.0, 7.8):
        for y in (3.0, 8.5):
            r.light(r.oval(x, y, 1.6, 1.4, 0.9), "#fff0c8", 0.6)
            r.fill("#fff8e0", r.box(x - 0.9, y - 0.18, x + 0.9, y + 0.18))
    p["drum"] = r = ot.strip(s, "door drum", 5.0, 0.3, 60)
    r.fill("#4a545c")
    for k in range(4):
        r.shade(r.box(0, 0.07 * k, 5, 0.07 * k + 0.025), DARK, 0.7)
    p["green"] = ot.flat(s, "green", GREEN, 0.1)
    p["yellow"] = ot.flat(s, "yellow", YELLOW, 0.14)
    p["dark"] = ot.flat(s, "steelwork", DARK, 0.1)
    p["conc"] = ot.flat(s, "kerb", "#bab6ae", 0.14)
    return p


HX, HZ, FOOT, RIDGE = 15.3, 10.3, EAVE + 0.36, EAVE + 1.93      # the slope, which touches the corners of today's steps and is never under them
STEPS = 20                                                    # the solid under it: boxes, each half a step over the slope at its edge and half under at its top's
RISES = [((0, (EAVE + 0.3 + FOOT + (RIDGE - FOOT) * (i + .5) / STEPS) / 2, 0), (2 * HX, FOOT + (RIDGE - FOOT) * (i + .5) / STEPS - EAVE - 0.3, 2 * HZ * (1 - i / STEPS))) for i in range(STEPS)]
SIDE_LIGHT = 0.86                                            # a gable's end, in the shade of its own roof edge


def jambs_z(t, r, hole, z0, z1):
    """The reveal of a doorway through a wall that runs along x."""
    a, b, head = hole[0] - hole[1] / 2, hole[0] + hole[1] / 2, hole[3]
    t.face("east", z0, z1, FL, head, a, r, whole=True)
    t.face("west", z0, z1, FL, head, b, r, whole=True)
    t.flat_up(a, b, z0, z1, head, r, down=True, whole=True)


def outside(t, p, far):
    t.wall("south", S, W, E, 0, EAVE, p["front"], [] if far else BAYS + [SHOP])
    t.wall("north", N, W, E, 0, EAVE, p["back"], [] if far else [BACK])
    t.face("west", N, S, 0, EAVE, W, p["west"], whole=True)
    t.face("east", N, S, 0, EAVE, E, p["east"], whole=True)
    # the roof: one low gable over today's three solid steps, and RISES more between them to stand on
    hx, hz, foot, ridge = HX, HZ, FOOT, RIDGE
    for way, at, half in (("south", hz, hx), ("north", -hz, hx), ("east", hx, hz), ("west", -hx, hz)):
        t.face(way, -half, half, EAVE, foot, at, p["green"], whole=True, ground=False)
    for side in (1, -1):
        rows = 1 if far else 2
        for i in range(rows):
            f0, f1 = i / rows, (i + 1) / rows
            z0, z1, y0, y1 = side * hz * (1 - f0), side * hz * (1 - f1), foot + (ridge - foot) * f0, foot + (ridge - foot) * f1
            t.quad([(-side * hx, y0, z0), (side * hx, y0, z0), (side * hx, y1, z1), (-side * hx, y1, z1)],
                   p["roof"].uv(0, 0, 2 * hx, p["roof"].mh), 1.0 if side > 0 else 0.92)
        x = side * (hx - 0.15)
        t.quad([(x, foot, side * hz), (x, foot, -side * hz), (x, ridge, -side * 0.02), (x, ridge, side * 0.02)], p["green"].uv(), SIDE_LIGHT)
    # the sign on its struts
    t.box((3.0, 7.35, S + 0.12), (16.0, 1.65, 0.14), p["sign"], sides="S" if far else "SNEWUD",
          per={"N": p["dark"], "E": p["green"], "W": p["green"], "U": p["green"], "D": p["green"]})
    t.box((9.5, FL + 3.1, S + 0.55), (11.2, 0.26, 1.1), p["green"], sides="SEWUD")
    if far:
        return
    t.face("south", 3.9, 15.1, 3.09, 3.23, S + 1.12, p["yellow"], whole=True, ground=False)
    for x in (-4.5, -0.5, 3.5, 7.5, 10.5):
        t.box((x, 7.05, S + 0.05), (0.14, 2.15, 0.14), p["dark"], sides="SNEW")
        t.box((x, 6.75, S - 0.6), (0.1, 0.12, 1.35), p["dark"], sides="EWU")
    for bx in (-9.0, -1.5):
        t.box((bx, FL + 4.7, S + 0.04), (5.1, 0.22, 0.16), p["green"], sides="SEWUD")
        t.box((bx, FL + 4.46, S - T - 0.18), (4.8, 0.3, 0.28), p["drum"], sides="SND")
        for side in (-1, 1):
            t.box((bx + side * 2.66, FL + 0.55, S + 0.18), (0.2, 1.1, 0.2), p["yellow"], sides="SNEWU")
    for hole in BAYS + [SHOP]:
        jambs_z(t, p["dark"], hole, S - T, S)
    jambs_z(t, p["dark"], BACK, N, N + T)
    # the floor's edge and today's kerb round the grass where the tractors stand
    t.flat_up(W, E, S - T, S, FL, p["conc"], whole=True)
    for c, size in (((5.8, 0.08, 15.0), (4.6, 0.16, 0.24)), ((14.45, 0.08, 15.0), (7.1, 0.16, 0.24)),
                    ((18.0, 0.08, 6.0), (0.24, 0.16, 18.24)), ((3.62, 0.08, 12.6), (0.24, 0.16, 4.8))):
        t.box(c, size, p["conc"], sides="SNEWU")


def inside(t, p):
    a, b, c, d = W + T, E - T, N + T, S - T
    t.flat_up(a, b, c, d, FL, p["slab"], whole=True)
    t.flat_up(BACK[0] - 0.6, BACK[0] + 0.6, N, c, FL, p["conc"], whole=True)
    # the tall workshop
    t.wall("north", d, a, 3.9, FL, EAVE, p["inshop"], BAYS)
    t.wall("south", c, a, b, FL, EAVE, p["inshop"], [BACK])
    t.face("east", c, d, FL, EAVE, a, p["inshop"])
    t.face("west", c, -2.0, FL, EAVE, b, p["inshop"])
    t.face("north", 3.89, b, CEIL + 0.17, EAVE, d, p["inshop"])                  # over the showroom's lid, seen from the shop floor
    t.face("west", -2.0, d, CEIL + 0.17, EAVE, b, p["inshop"])
    t.flat_up(a, b, c, d, EAVE - 0.05, p["roof"], light=0.7, down=True)
    for x in (-9.0, -1.5):
        t.flat_up(x - 0.6, x + 0.6, -6.0, 6.0, EAVE - 0.2, p["ceil"], down=True, whole=True)
    t.box((-3.9, FL + 1.2, N + 0.7), (13.8, 2.4, 0.7), p["racks"], sides="SEWU", per={"E": p["dark"], "W": p["dark"], "U": p["dark"]})
    t.box((-13.4, FL + 0.9, 2.0), (1.0, 0.1, 3.0), p["wood"], sides="SNEWUD")    # the bench and its vice
    for z in (0.7, 3.3):
        t.box((-13.4, FL + 0.43, z), (0.9, 0.86, 0.1), p["dark"], sides="SNE")
    t.box((-13.1, FL + 1.08, 3.0), (0.3, 0.26, 0.4), p["green"], sides="SNEWU")
    t.box((2.8, FL + 0.5, -6.0), (0.9, 1.0, 1.4), p["yellow"], sides="SNEWU")

    # the showroom and parts counter in the south-east corner
    hole_side = (4.0, 1.4, FL, FL + 2.3)
    for way, x, y1 in (("west", 3.89, CEIL + 0.17), ("east", 4.11, CEIL)):
        t.wall(way, x, -2.11, d, FL, y1, p["show"], [hole_side])
    for z, way in ((3.3, "south"), (4.7, "north")):
        t.face(way, 3.89, 4.11, FL, FL + 2.3, z, p["dark"], whole=True)
    t.flat_up(3.89, 4.11, 3.3, 4.7, FL + 2.3, p["dark"], down=True, whole=True)
    t.wall("south", -1.89, 4.11, b, FL, CEIL, p["show"])
    t.wall("north", -2.11, 3.89, b, FL, EAVE, p["inshop"])
    t.wall("north", d, 4.11, b, FL, CEIL, p["show"], [SHOP])
    t.face("west", -1.89, d, FL, CEIL, b, p["show"])
    t.flat_up(4.11, b, -1.89, d, CEIL, p["ceil"], down=True, whole=True)
    t.flat_up(3.9, b, -2.1, d, CEIL + 0.17, p["conc"], whole=True)
    t.box((9.75, FL + 0.5, 0.2), (7.2, 1.0, 0.9), p["counter"], sides="SNEWU", per={"U": p["wood"]})
    t.box((8.2, FL + 1.22, 0.2), (0.5, 0.4, 0.35), p["dark"], sides="SNEWU")
    t.box((12.6, FL + 1.12, 0.3), (0.6, 0.2, 0.5), p["yellow"], sides="SNEWU")
    for x in (8.52, 10.48):
        t.box((x, FL + 1.22, S - T - 0.48), (0.07, 2.44, 0.9), p["dark"], sides="EWSNU")


def model(t, p, st, far):
    outside(t, p, far)
    if far:
        return
    t.inside()
    inside(t, p)


ot.build(__file__, "oxgate_implement_dealer", {"": {"seed": 97}}, paint, model,
         "Oxgate's farm machinery dealer, painted: a 30 x 20 m ribbed steel shed with two tall service doors open on the workshop, "
         "its tool boards, parts racks and bench, the glazed showroom with its parts counter, and a blank roof sign on struts.", more=RISES)
