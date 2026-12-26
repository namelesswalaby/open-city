"""The county home, now about forty flats, painted: the 1890s poor farm's brick H with its porch and cupola.

Run with:  python3 art/build.py oxgate_county_home_flats_painted
Today's shape and solid (art/oxgate_county_home_flats.py). People live here: curtains that do not match, a window unit,
a flag towel, a grill and tomato pots on the new balconies, a notice board and a half finished puzzle downstairs.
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

W, E, N, S = -35.0, 35.0, -20.0, 20.0
CN, CS, T = -11.0, 11.0, 0.46
BASE, F2, F3, EAVE, RIDGE = 1.08, 4.88, 8.38, 11.88, 15.60
BRICK, LIME, LIME_D, CREAM, SASH, SLATE, COPPER = "#874234", "#cfc8ba", "#a69f92", "#e5dfd0", "#2b4236", "#3a4046", "#5c8c7a"
DOOR, REAR = (0.0, 2.40, BASE, BASE + 2.80), (0.0, 2.20, BASE, BASE + 2.60)
FLOORS = ((BASE + 0.80, 2.25), (F2 + 0.70, 2.00), (F3 + 0.70, 1.95))


def walls(r, y0=0.0):
    """Brick over the rusticated limestone basement; r's foot is y0 above the ground."""
    op.brick(r, BRICK, course=0.15, length=0.46, mortar="#b59c85", lively=0.4)
    r.mottle(4.0, 2.4, 0.13)
    if y0 < BASE:
        m = r.box(0, 0, r.mw, BASE - y0)
        r.fill(LIME, m)
        r.shade(m * r.noise(0.8, 0.4, 3), "#6a6458", 0.3)
        for y in (0.36, 0.72):
            r.shade(r.box(0, y - y0, r.mw, y - y0 + 0.05), "#5a5448", 0.7)
        for k in range(int(r.mw / 1.1) + 1):
            for j in range(3):
                x = 1.1 * k + 0.55 * (j % 2)
                r.shade(r.box(x, 0.36 * j - y0, x + 0.05, 0.36 * j + 0.36 - y0), "#5a5448", 0.55)
        r.shade((1 - op.ramp(r.Y, 0.0, 0.7)) * r.noise(0.9, 0.3), "#3a3426", 0.6)
        r.fill(LIME_D, r.box(0, BASE - 0.14 - y0, r.mw, BASE + 0.02 - y0))
        r.shade(r.box(0, BASE - 0.22 - y0, r.mw, BASE - 0.14 - y0), "#3a2c22", 0.55)
    for y in (F2 - 0.1, F3 - 0.1):
        r.fill("#642f24", r.box(0, y - y0, r.mw, y - y0 + 0.18), 0.85)
    r.shade(r.box(0, EAVE - 0.6 - y0, r.mw, r.mh) * op.ramp(r.Y, EAVE - 0.7 - y0, EAVE - y0), "#1c1410", 0.6)


def sash(r, c, y, h, i, w=1.40):
    """One tall sash window under its stone head; y: the sill, on the piece."""
    r.fill(LIME, r.box(c - w / 2 - 0.16, y + h + 0.02, c + w / 2 + 0.16, y + h + 0.27))
    r.fill(LIME, r.box(c - 0.14, y + h + 0.02, c + 0.14, y + h + 0.36))
    r.raised(c - w / 2 - 0.16, y + h + 0.02, c + w / 2 + 0.16, y + h + 0.27, 0.035)
    r.fill(CREAM, r.box(c - w / 2, y, c + w / 2, y + h))
    kind = (i * 7 + 3) % 11
    for y0, y1, b in ((y + 0.08, y + h / 2 - 0.03, 0.0), (y + h / 2 + 0.05, y + h - 0.08, (0.0, 0.5, 0.0, 0.9, 0.25)[i % 5])):
        r.fill(SASH, r.box(c - w / 2 + 0.05, y0 - 0.04, c + w / 2 - 0.05, y1 + 0.04))
        op.pane(r, c - w / 2 + 0.11, y0, c + w / 2 - 0.11, y1, b, seed_x=i * 1.3)
        r.fill(SASH, r.box(c - 0.025, y0, c + 0.025, y1))
    if kind in (1, 6):                                                          # curtains, no two flats alike
        col = ("#a8463a", "#d8b84a", "#5a7a9a", "#7a9a6a", "#e8e0cc")[i % 5]
        for s in (-1, 1):
            a = c + s * (w / 2 - 0.11)
            r.fill(col, r.poly([(a, y + 0.1), (a - s * 0.36, y + 0.1), (a - s * 0.12, y + h * 0.55), (a - s * 0.42, y + h - 0.1), (a, y + h - 0.1)]), 0.9)
    elif kind == 4:                                                             # a window unit and its rust
        r.fill("#cbc3b1", r.box(c - 0.38, y + 0.05, c + 0.38, y + 0.5))
        for k in range(4):
            r.fill("#6d675c", r.box(c - 0.32, y + 0.12 + 0.09 * k, c + 0.32, y + 0.16 + 0.09 * k))
        r.drip(c + 0.2, y - 0.2, 0.8, 0.16, "#8a4a24", 0.6)
    elif kind == 8:                                                             # a flower box
        r.fill("#6a4a30", r.box(c - 0.6, y, c + 0.6, y + 0.17))
        for k in range(6):
            r.fill(("#4a7a3a", "#c8402e", "#5a8a44")[k % 3], r.oval(c - 0.48 + 0.19 * k, y + 0.22, 0.13, 0.11))
    r.fill(LIME, r.box(c - w / 2 - 0.15, y - 0.18, c + w / 2 + 0.15, y - 0.02))
    r.shade(r.box(c - w / 2 - 0.1, y - 0.36, c + w / 2 + 0.1, y - 0.18), "#2a1a14", 0.45)
    r.drip(c - w / 2, y - 0.18, 0.5 + 0.13 * (i % 6), 0.12, "#3a241a", 0.45)
    r.drip(c + w / 2, y - 0.18, 0.4 + 0.11 * (i % 5), 0.09, "#d8c8b0", 0.3)


def cellar(r, c, y0, i):
    r.fill(LIME_D, r.box(c - 0.8, 0.84 - y0, c + 0.8, 0.96 - y0))
    r.fill("#1a1c1c", r.box(c - 0.68, 0.28 - y0, c + 0.68, 0.84 - y0))
    op.pane(r, c - 0.62, 0.32 - y0, c + 0.62, 0.80 - y0, lights=i % 3 == 0, seed_x=i)
    for k in range(4):
        r.fill("#2a2e30", r.box(c - 0.45 + 0.3 * k, 0.3 - y0, c - 0.42 + 0.3 * k, 0.82 - y0))


def patio(r, c, floor, i, y0=0.0):
    """The new glass doors cut through onto a balcony."""
    y = floor + 0.10 - y0
    r.fill("#b8a88c", r.box(c - 1.9, y, c + 1.9, y + 2.6), 0.5)                 # new brickwork round the cut
    r.fill("#3c4248", r.box(c - 1.72, y, c + 1.72, y + 2.42))
    for k in range(3):
        a = c - 1.64 + 1.11 * k
        op.pane(r, a, y + 0.08, a + 1.04, y + 2.34, (0.0, 0.35, 0.0, 0.6)[(i + k) % 4], seed_x=i + k)
    r.fill(("#c8504a", "#3f6a9a", "#d8b84a", "#e8e4d8")[i % 4], r.box(c - 1.55, y + 0.1, c - 0.95, y + 2.2), 0.55 if i % 2 else 0.0)
    r.fill("#8e969e", r.box(c - 1.95, y + 2.46, c + 1.95, y + 2.62))
    r.drip(c - 1.5, y - 0.2, 0.9, 0.2, "#3a241a", 0.4)


def elevation(s, name, length, to_u, spots, patios=(), y0=0.0, seed=0, px=24):
    """A whole wall from y0 to the eaves. spots: world places of windows along it; to_u: world place to metres on it."""
    r = ot.block(s, name, length, EAVE - y0, px)
    walls(r, y0)
    i = seed
    for where, floors, low in spots:
        c = to_u(where)
        for f in floors:
            y, h = FLOORS[f]
            sash(r, c, y - y0, h, i)
            i += 1
        if low:
            cellar(r, c, y0, i)
    for where, floor in patios:
        patio(r, to_u(where), floor, i, y0)
        i += 1
    return r


def paint(s, st):
    p = {}
    ALL, UP = (0, 1, 2), (1, 2)
    both = [(f) for f in (F2, F3)]
    # the two long outer sides (40 m): seen from west, left is north; from east, left is south
    p["west"] = elevation(s, "west side", 40.0, lambda z: z - N, [(z, ALL, True) for z in (-16, -10.5, -5, 0, 5, 10.5, 16)], seed=1, px=24)
    east = [(z, ALL, True) for z in (-16, -5, 5, 16)] + [(z, (0,), True) for z in (-10.5, 10.5)]
    p["east"] = elevation(s, "east side", 40.0, lambda z: S - z, east, [(z, f) for z in (-10.5, 0.0, 10.5) for f in both], seed=2, px=24)
    p["endw"] = elevation(s, "west front", 16.0, lambda dx: dx + 8.0, [(dx, ALL, True) for dx in (-4.2, 0.0, 4.2)], seed=5, px=28)
    p["ende"] = elevation(s, "east front", 16.0, lambda dx: dx + 8.0,
                          [(dx, (0,), True) for dx in (-4.2, 0.0, 4.2)] + [(dx, UP, False) for dx in (-4.8, 4.8)],
                          [(0.0, F2), (0.0, F3)], seed=3, px=28)
    r = p["rear"] = elevation(s, "wing rear", 16.0, lambda dx: dx + 8.0, [(dx, ALL, False) for dx in (-5.2, 5.2)], seed=4, px=26)
    for y in (BASE, F2, F3):                                                    # the fire doors, a red lamp over each
        c = 8.0 + 1.2
        r.fill(LIME, r.box(c - 0.7, y + 2.3, c + 0.7, y + 2.52))
        r.fill("#3c4248", r.box(c - 0.55, y, c + 0.55, y + 2.25))
        r.raised(c - 0.48, y + 0.1, c + 0.48, y + 2.18, 0.05, sunk=True)
        r.fill("#c8ccd0", r.box(c - 0.3, y + 1.05, c + 0.3, y + 1.12))
        r.fill("#e04a30", r.box(c - 0.12, y + 2.36, c + 0.12, y + 2.48))
    p["court"] = elevation(s, "court side", 9.0, lambda a: a, [(4.5, ALL, False)], seed=8, px=30)
    r = p["front"] = elevation(s, "middle front", 38.0, lambda x: x + 19.0,
                               [(x, ALL, True) for x in (-14, -9.5, -5, 5, 9.5, 14)] + [(0.0, UP, False)], seed=6, px=26)
    for c, hw, h in ((19.0, 1.2, 2.80),):
        r.fill(LIME, r.box(c - hw - 0.35, BASE, c + hw + 0.35, BASE + h + 0.2))
        r.fill(LIME, r.oval(c, BASE + h + 0.05, hw + 0.35, 0.55))
        r.raised(c - hw - 0.35, BASE, c + hw + 0.35, BASE + h + 0.2, 0.06)
    p["back"] = elevation(s, "middle back", 38.0, lambda x: 19.0 - x,
                          [(x, ALL, True) for x in (-14, -9.5, -5, 5, 9.5, 14)] + [(0.0, UP, False)], seed=9, px=22)

    p["cornice"] = r = ot.strip(s, "cornice", 8.0, 0.28, 56)
    r.fill(CREAM)
    r.mottle(1.0, 0.2, 0.1)
    for k in range(20):
        r.fill("#8a8272", r.box(0.4 * k, 0, 0.4 * k + 0.16, 0.13))
    p["slate"] = r = ot.strip(s, "slate", 8.0, 1.6, 48)
    op.shingles(r, SLATE, row=0.22, tab=0.34)
    r.mottle(2.5, 0.8, 0.2)
    p["slatetop"] = r = ot.block(s, "slate top", 8.0, 8.0, 16)
    op.shingles(r, SLATE, row=0.4, tab=0.5)
    r.mottle(2.5, 2.0, 0.18)
    r.fill("#5a7a4a", op.ramp(r.noise(1.8, 1.4, 3), 0.68, 0.9), 0.35)          # moss
    p["soffit"] = ot.flat(s, "soffit", "#b8b0a0", 0.12)
    p["cream"] = ot.flat(s, "cream", CREAM, 0.1)
    p["lime"] = r = ot.block(s, "limestone", 4.0, 1.08, 40)
    walls(r)
    p["step"] = r = ot.block(s, "step", 4.4, 0.34, 48)
    r.fill(LIME)
    r.mottle(0.9, 0.3, 0.16)
    r.shade(r.box(0, 0, 4.4, 0.05), "#4a4438", 0.6)
    r.fill(LIME_D, r.oval(2.2, 0.17, 0.8, 0.12, 0.4), 0.7)                     # worn by a century of boots
    p["riser"] = r = ot.block(s, "riser", 4.4, 0.18, 48)
    r.fill(LIME_D)
    r.light(r.box(0, 0.13, 4.4, 0.18), alpha=0.6)
    r.shade(r.box(0, 0, 4.4, 0.06), "#3a3428", 0.6)
    p["boards"] = r = ot.block(s, "porch boards", 17.0, 4.6, 24)
    r.fill("#8a6a48")
    for k in range(57):
        r.shade(r.box(0.3 * k, 0, 0.3 * k + 0.035, 4.6), "#2a1c10", 0.55)
    r.fill("#b09a78", r.oval(8.5, 2.3, 2.0, 2.0, 1.0), 0.5)
    r.mottle(2.0, 1.0, 0.14)
    p["porchsoffit"] = r = ot.block(s, "porch ceiling", 17.4, 5.0, 20)
    r.fill("#9ab4b8")
    for k in range(58):
        r.shade(r.box(0.3 * k, 0, 0.3 * k + 0.03, 5), "#3a4a50", 0.4)
    for x in (4.0, 8.7, 13.4):
        r.fill("#f5e3ba", r.oval(x, 2.5, 0.28, 0.28))
        op.glows(r, x - 0.25, 2.25, x + 0.25, 2.75)
    p["beam"] = r = ot.strip(s, "porch beam", 8.0, 0.36, 56)
    r.fill(CREAM)
    r.mottle(1.2, 0.3, 0.1)
    r.shade(r.box(0, 0.05, 8, 0.09), "#6a6252", 0.6)
    r.drip(2.0, 0.36, 0.3, 0.2, "#7a6a52", 0.4)
    r.drip(5.5, 0.36, 0.25, 0.14, "#7a6a52", 0.4)
    p["sign"] = r = ot.block(s, "sign", 6.8, 0.72, 48)
    r.fill("#e6e0d2")
    r.mottle(1.0, 0.3, 0.08)
    r.raised(0.07, 0.07, 6.73, 0.65, 0.04, sunk=True)
    r.fill(SASH, r.box(0.18, 0.15, 6.62, 0.19))
    r.fill(SASH, r.box(0.18, 0.53, 6.62, 0.57))
    for x in (1.0, 3.9, 5.8):
        r.drip(x, 0.66, 0.4, 0.12, "#8a7a5a", 0.35)
    p["column"] = r = ot.block(s, "column", 0.36, 3.52, 56)
    r.fill(CREAM)
    r.fill("#f8f4e8", r.box(0.08, 0, 0.14, 3.52))
    r.shade(r.box(0.26, 0, 0.36, 3.52), "#6a6252", 0.35)
    for y in (0.25, 3.2):
        r.fill("#c8c0ac", r.box(0, y, 0.36, y + 0.12))
    r.shade((1 - op.ramp(r.Y, 0, 0.6)) * r.noise(0.2, 0.2), "#5a4a36", 0.6)
    p["steel"] = ot.flat(s, "steel", "#8e969e", 0.16)
    p["dsteel"] = ot.flat(s, "dark steel", "#3c4248", 0.12)
    p["deck"] = r = ot.block(s, "balcony deck", 3.8, 1.3, 30)
    r.fill("#767a7e")
    r.mottle(0.8, 0.4, 0.16)
    for k in range(1, 19):
        r.shade(r.box(0.2 * k, 0, 0.2 * k + 0.03, 1.3), "#24282c", 0.5)
    p["grate"] = r = ot.block(s, "grating", 5.1, 1.95, 32)
    r.fill("#8e969e")
    for k in range(34):
        r.shade(r.box(0.15 * k, 0, 0.15 * k + 0.07, 1.95), "#1c2024", 0.6)
    r.fill("#8e969e", r.box(0, 0.93, 5.1, 1.01))
    r.drip(1.0, 1.9, 1.2, 0.3, "#8a4a24", 0.4)
    p["treads"] = r = ot.block(s, "stair treads", 0.9, 5.4, 36)
    r.fill("#2a2e32")
    for k in range(14):
        r.fill("#9aa2aa", r.box(0.06, 0.39 * k + 0.05, 0.84, 0.39 * k + 0.3))
    p["grill"] = r = ot.block(s, "grill", 0.8, 0.9, 40)
    r.fill("#24282a")
    r.fill("#8a2a20", r.box(0.05, 0.45, 0.75, 0.75))
    r.fill("#c8ccd0", r.box(0.25, 0.8, 0.55, 0.85))
    p["pots"] = r = ot.block(s, "pots", 1.4, 0.7, 40)
    r.fill("#4a7a3a")
    r.mottle(0.2, 0.2, 0.35)
    for x, y in ((0.3, 0.42), (0.75, 0.55), (1.1, 0.35), (0.55, 0.3)):
        r.fill("#c8402e", r.oval(x, y, 0.06, 0.06))
    r.fill("#a85a34", r.box(0, 0, 1.4, 0.22))
    p["towel"] = r = ot.block(s, "towel", 1.2, 0.8, 30)
    r.fill("#3a5a8a")
    r.fill("#f0ead8", r.box(0, 0.28, 1.2, 0.44))
    r.fill("#c8402e", r.box(0, 0.12, 1.2, 0.22))

    # the cupola
    p["cbase"] = r = ot.block(s, "cupola base", 5.6, 1.8, 30)
    op.brick(r, BRICK, course=0.15, length=0.46, mortar="#b59c85", lively=0.4)
    r.fill(LIME, r.box(0, 1.62, 5.6, 1.8))
    r.shade(r.box(0, 0, 5.6, 0.5), "#1c1410", 0.45)
    p["lantern"] = r = ot.block(s, "lantern", 4.6, 2.4, 40)
    r.fill(CREAM)
    r.mottle(1.0, 0.8, 0.1)
    r.fill("#c8c0ac", r.oval(2.3, 1.72, 1.45, 0.55))
    r.fill(SASH, r.box(1.0, 0.35, 3.6, 1.75))
    r.fill(SASH, r.oval(2.3, 1.72, 1.3, 0.42))
    for k in range(3):
        op.pane(r, 1.06 + 0.84 * k, 0.42, 1.82 + 0.84 * k, 1.75, seed_x=k)
    for x in (0.0, 4.2):
        r.fill("#f4eede", r.box(x, 0, x + 0.4, 2.4))
        r.shade(r.box(x + 0.3, 0, x + 0.4, 2.4), "#6a6252", 0.4)
    r.drip(1.4, 0.35, 0.3, 0.2, "#5c8c7a", 0.6)
    r.drip(3.3, 0.35, 0.3, 0.14, "#5c8c7a", 0.5)
    p["copper"] = r = ot.strip(s, "copper", 6.0, 0.9, 40)
    r.fill(COPPER)
    r.mottle(0.9, 0.5, 0.25)
    for k in range(10):
        r.shade(r.box(0.6 * k, 0, 0.6 * k + 0.05, 0.9), "#1c3a30", 0.6)
    r.fill("#7a5a3a", op.ramp(r.noise(0.5, 0.8, 3), 0.65, 0.9), 0.4)
    p["finial"] = ot.flat(s, "finial", "#2a2c2e", 0.1)

    # indoors
    p["ifront"] = r = ot.block(s, "inside front", 38.0, F2 - 0.24 - BASE, 26)
    hm.wall_in(r, "#ece6d9", "#7c4e2e", 1.0)
    for x in (-14, -9.5, -5, 5, 9.5, 14):
        ot.glazing(r, x + 19 - 0.68, 0.80, x + 19 + 0.68, 3.0, 2, SASH, day=True)
        for k in (-0.95, 0.72):
            r.fill("#732d2e", r.box(x + 19 + k, 0.55, x + 19 + k + 0.24, 3.15))
    hm.old(r, 0.6, 5)
    p["iend"] = r = ot.block(s, "inside end", 22.0 - 2 * T, F2 - 0.24 - BASE, 30)
    hm.wall_in(r, "#ece6d9", "#7c4e2e", 1.0)
    for c in (r.mw / 2 - 4.5, r.mw / 2 + 4.5):                                  # flat doors into the wings
        r.fill("#e5dfd0", r.box(c - 1.0, 0, c + 1.0, 2.62))
        r.fill("#4c2f1d", r.box(c - 0.9, 0, c + 0.9, 2.5))
        for a in (-0.78, 0.08):
            r.raised(c + a, 0.2, c + a + 0.7, 2.3, 0.06, sunk=True)
        r.fill("#c8a146", r.oval(c - 0.12, 1.1, 0.07, 0.07))
    hm.poster(r, 1.4, 1.3, 1.3, 1.6, "#efe6cc", "#5a4030")
    hm.poster(r, r.mw - 3.0, 1.5, 1.6, 1.1, "#d8e0cc", "#3a5a40")
    p["floor"] = r = ot.block(s, "floor", 38.0, 22.0 - 2 * T, 24)
    r.fill("#8a5c36")
    for k in range(84):
        r.shade(r.box(0, 0.25 * k, 38, 0.25 * k + 0.025), "#2a1c10", 0.5)
    r.mottle(3.0, 0.3, 0.18)
    r.fill("#732d2e", r.box(17.3, 1.0, 20.7, 19.1))
    r.fill("#c8a878", r.box(17.55, 1.0, 17.72, 19.1))
    r.fill("#c8a878", r.box(20.28, 1.0, 20.45, 19.1))
    r.shade(r.box(17.3, 1.0, 20.7, 19.1) * r.noise(0.7, 0.7, 3), "#2a1410", 0.35)
    r.fill("#3f5a6a", r.box(28.0, 9.0, 35.0, 14.0), 0.85)                      # the rug by the hearth
    p["ceil"] = r = ot.block(s, "ceiling", 38.0, 22.0 - 2 * T, 14)
    hm.ceiling(r, lamps=[(x + 19.0, z + 10.54, 2.4, 2.4) for x in (-10, 0, 10) for z in (-5, 4)])
    p["jamb"] = ot.flat(s, "jamb", LIME, 0.12)
    p["leaf"] = r = ot.block(s, "door leaf", 1.0, 2.72, 48)
    r.fill("#5a3820")
    r.mottle(0.1, 0.8, 0.2)
    for y in (0.2, 1.45):
        r.raised(0.14, y, 0.86, y + 1.05, 0.06, sunk=True)
    r.fill("#c8a146", r.oval(0.82, 1.3, 0.05, 0.05))
    p["mail"] = r = ot.block(s, "mailboxes", 6.8, 2.3, 56)
    r.fill("#472c1c")
    r.fill("#c8a146", r.box(0.3, 0.8, 6.5, 1.95))
    for i in range(10):
        for j in range(4):
            a, b = 0.34 + 0.615 * i, 0.83 + 0.28 * j
            r.raised(a, b, a + 0.56, b + 0.24, 0.025)
            r.fill("#3a2c14", r.box(a + 0.2, b + 0.14, a + 0.36, b + 0.17))
    r.fill("#e8e0cc", r.box(2.0, 0.68, 2.9, 0.8))                              # a parcel nobody has fetched
    r.fill("#b8905c", r.box(4.6, 0.68, 5.4, 1.0))
    p["board"] = r = ot.block(s, "notices", 4.2, 1.4, 56)
    r.fill("#472c1c")
    r.fill("#b08a58", r.box(0.15, 0.15, 4.05, 1.25))
    for k in range(9):
        x, y = 0.3 + 0.41 * k, float(r.rng.uniform(0.25, 0.65))
        r.fill(("#f0ead8", "#e8d060", "#a8c8d8", "#e8a8a0")[k % 4], r.box(x, y, x + 0.32, y + 0.42))
        r.fill("#c8402e", r.oval(x + 0.16, y + 0.38, 0.03, 0.03))
    p["hearth"] = r = ot.block(s, "hearth", 3.6, 2.8, 48)
    op.brick(r, "#642f24", course=0.12, length=0.36, mortar="#a8917c", lively=0.4)
    r.fill("#1a1210", r.box(1.0, 0.0, 2.6, 1.2))
    r.fill("#1a1210", r.oval(1.8, 1.2, 0.8, 0.25))
    r.fill("#e07a28", r.oval(1.8, 0.25, 0.5, 0.25, 0.3), 0.9)
    r.fill("#472c1c", r.box(0, 1.6, 3.6, 1.8))
    for x, c in ((0.3, "#5c8c7a"), (0.8, "#c8a146"), (2.9, "#e8e0cc")):
        r.fill(c, r.box(x, 1.8, x + 0.25, 2.2))
    p["sofa"] = r = ot.block(s, "sofa", 3.6, 0.84, 36)
    r.fill("#395266")
    r.mottle(0.4, 0.3, 0.14)
    for x in (1.2, 2.4):
        r.shade(r.box(x, 0.1, x + 0.05, 0.84), "#141c24", 0.6)
    r.fill("#d8b84a", r.box(0.2, 0.45, 0.75, 0.8))
    p["oak"] = ot.flat(s, "oak", "#7c4e2e", 0.22)
    p["puzzle"] = r = ot.block(s, "table top", 2.2, 1.2, 56)
    r.fill("#8a5c36")
    r.mottle(0.6, 0.1, 0.18)
    for _ in range(46):
        x, y = float(r.rng.uniform(0.5, 1.6)), float(r.rng.uniform(0.25, 0.95))
        r.fill(("#5a8ab0", "#8ab05a", "#d8c060", "#f0ead8")[int(r.rng.integers(4))], r.box(x, y, x + 0.08, y + 0.08))
    r.fill("#f0ead8", r.oval(1.9, 0.85, 0.11, 0.11))
    p["kitchen"] = r = ot.block(s, "kitchen", 6.4, 0.96, 44)
    r.fill("#e5dfd0")
    for k in range(8):
        r.raised(0.06 + 0.8 * k, 0.08, 0.74 + 0.8 * k, 0.86, 0.04, sunk=True)
        r.fill("#8a8272", r.box(0.55 + 0.8 * k, 0.55, 0.62 + 0.8 * k, 0.75))
    p["worktop"] = r = ot.block(s, "worktop", 1.05, 6.5, 36)
    r.fill("#cfc8ba")
    r.mottle(0.2, 0.2, 0.2)
    r.fill("#24282a", r.box(0.25, 1.0, 0.8, 1.55))                              # coffee maker, sink, cups
    r.fill("#8e969e", r.box(0.2, 3.0, 0.85, 3.9))
    for y in (2.0, 2.35, 4.6):
        r.fill("#c8402e", r.oval(0.55, y, 0.13, 0.13))
    return p


def stairs(t, p, cx):
    """The galvanized fire stair on a wing's north end."""
    zo, zm = N - 1.95, N - 0.975
    for sx in (-1, 1):
        for zc in (N - 0.14, zo + 0.10):
            t.box((cx + sx * 2.5, 4.9, zc), (0.14, 9.8, 0.14), p["steel"], sides="SNEW")
    for fy in (BASE, F2, F3):
        t.flat_up(cx - 2.55, cx + 2.55, zo, N, fy, p["grate"], whole=True)
        t.flat_up(cx - 2.55, cx + 2.55, zo, N, fy - 0.12, p["grate"], down=True, whole=True)
        t.face("north", cx - 2.55, cx + 2.55, fy - 0.12, fy, zo, p["steel"], whole=True, ground=False)
        for y in (fy + 1.02, fy + 0.52):
            t.box((cx, y, zo + 0.08), (5.1, 0.07, 0.07), p["steel"], sides="SNU")
    for y0, y1, d in ((0.0, BASE, 1), (BASE, F2, -1), (F2, F3, 1)):
        xa, xb = cx - d * 1.9, cx + d * 1.9
        za, zb = zo + 0.10, zo + 1.0
        pts = [(xa, y0, za), (xb, y1, za), (xb, y1, zb), (xa, y0, zb)]
        if d < 0:
            pts = [pts[3], pts[2], pts[1], pts[0]]
        r = p["treads"]
        uv = [(0, 0), (0, r.mh), (r.mw, r.mh), (r.mw, 0)]
        sh.shape(t, r, pts, uv if d > 0 else uv[::-1], 1.0)
        sh.shape(t, r, pts[::-1], (uv if d > 0 else uv[::-1])[::-1], 0.6)


def balcony(t, p, way, c, face, fy, i):
    """A new balcony off the east wing: c along the wall, face the wall's place."""
    out = face + 1.30
    if way == "east":
        xz = lambda a, d: (d, a)
        sides = ("south", "north")
    else:
        xz = lambda a, d: (a, d)
        sides = ("east", "west")
    x0, z0 = xz(c - 1.9, face)
    x1, z1 = xz(c + 1.9, out)
    t.flat_up(x0, x1, z0, z1, fy + 0.16, p["deck"], whole=True)
    t.flat_up(x0, x1, z0, z1, fy, p["dsteel"], down=True, whole=True)
    t.face(way, c - 1.9, c + 1.9, fy, fy + 0.16, out, p["dsteel"], whole=True, ground=False)
    t.face(sides[0], face, out, fy, fy + 0.16, c + 1.9, p["dsteel"], whole=True, ground=False)
    t.face(sides[1], face, out, fy, fy + 0.16, c - 1.9, p["dsteel"], whole=True, ground=False)

    def bar(a, y, d, la, h, ld, s="SNEWU"):
        x, z = xz(a, d)
        lx, lz = xz(la, ld)
        t.box((x, y, z), (lx, h, lz), p["dsteel"], sides=s)
    bar(c, fy + 1.08, out, 3.8, 0.07, 0.07)
    bar(c, fy + 0.62, out, 3.8, 0.04, 0.04)
    for s in (-1, 1):
        bar(c + s * 1.86, fy + 1.08, face + 0.65, 0.07, 0.07, 1.3)
    for a in (-1.86, -0.62, 0.62, 1.86):
        bar(c + a, fy + 0.6, out, 0.05, 0.96, 0.05, "SNEW")
    if i % 3 == 0:
        x, z = xz(c + 1.1, face + 0.6)
        t.box((x, fy + 0.6, z), (0.6, 0.9, 0.6), p["grill"], sides="SNEWU")
    elif i % 3 == 1:
        x, z = xz(c - 0.9, face + 0.9)
        t.box((x, fy + 0.5, z), (1.4 if way == "south" else 0.4, 0.68, 0.4 if way == "south" else 1.4), p["pots"], sides="SNEWU")
    if i % 4 == 1:
        t.face(way, c - 0.2, c + 1.0, fy + 0.35, fy + 1.12, out + 0.05, p["towel"], whole=True, ground=False)


def roof(t, p, cx, w, d, far):
    """The stepped hipped roof, tier for tier with the solid one."""
    y0, y1 = EAVE + 0.24, RIDGE
    tiers, dh = (1 if far else 5), (y1 - y0) / (1 if far else 5)
    for k in range(tiers):
        frac = k / 5.0 if not far else 0.3
        tw, td = max(1.6, w * (1 - frac * 0.72)), max(1.6, d * (1 - frac * 0.72))
        if w > d:
            tw = max(w - d * frac * 0.72, 2.4)
        else:
            td = max(d - w * frac * 0.72, 2.4)
        t.box((cx, y0 + (k + 0.5) * dh, 0.0), (tw, dh, td), p["slate"], sides="SNEWU", per={"U": p["slatetop"]})


def model(t, p, st, far):
    none = ()
    for way, at, r in (("west", W, p["west"]), ("east", E, p["east"])):
        t.face(way, N, S, 0.0, EAVE, at, r, whole=True)
    for cx, end in ((-27.0, p["endw"]), (27.0, p["ende"])):
        t.face("south", cx - 8, cx + 8, 0.0, EAVE, S, end, whole=True)
        t.face("north", cx - 8, cx + 8, 0.0, EAVE, N, p["rear"], whole=True)
        inner = -19.0 if cx < 0 else 19.0
        way = "east" if cx < 0 else "west"
        t.face(way, CS, S, 0.0, EAVE, inner, p["court"], whole=True)
        t.face(way, N, CN, 0.0, EAVE, inner, p["court"], whole=True)
        # cornice, its underside, the roof
        roof(t, p, cx, 16.7, 40.7, far)
        if far:
            continue
        for w_, at, a, b in (("south", 20.4, cx - 8.4, cx + 8.4), ("north", -20.4, cx - 8.4, cx + 8.4),
                             ("east", cx + 8.4, -20.4, 20.4), ("west", cx - 8.4, -20.4, 20.4)):
            t.face(w_, a, b, EAVE - 0.02, EAVE + 0.26, at, p["cornice"], ground=False)
        t.flat_up(cx - 8.4, cx + 8.4, -20.4, 20.4, EAVE - 0.02, p["soffit"], down=True, whole=True)
        t.flat_up(cx - 8.4, cx + 8.4, -20.4, 20.4, EAVE + 0.25, p["slatetop"], whole=True)
        stairs(t, p, cx)
    # the middle
    t.wall("south", CS, -19, 19, 0.0, EAVE, p["front"], none if far else [DOOR])
    t.wall("north", CN, -19, 19, 0.0, EAVE, p["back"], none if far else [REAR])
    for w_, at in (("south", 11.4), ("north", -11.4)):
        if not far:
            t.face(w_, -19.0, 19.0, EAVE - 0.02, EAVE + 0.26, at, p["cornice"], ground=False)
            t.flat_up(-19.0, 19.0, min(at, at / 11.4 * 11.0), max(at, at / 11.4 * 11.0), EAVE - 0.02, p["soffit"], down=True, whole=True)
    roof(t, p, 0.0, 38.6, 22.7, far)
    if far:                                                                    # the porch and the cupola as blocks
        t.box((0.0, 2.48, 13.3), (17.0, 4.96, 4.6), p["lime"], sides="SEW")
        t.box((0.0, 5.31, 13.30), (17.4, 0.70, 4.8), p["slate"], sides="SEWU", per={"U": p["slatetop"]})
        t.box((0.0, 17.55, 0.0), (5.0, 4.30, 5.0), p["lantern"], sides="SNEW")
        t.box((0.0, 20.7, 0.0), (3.4, 2.0, 3.4), p["copper"], sides="SNEWU")
        return
    # east balconies
    i = 0
    for z in (-10.5, 0.0, 10.5):
        for fy in (F2, F3):
            balcony(t, p, "east", z, E, fy, i)
            i += 1
    for fy in (F2, F3):
        balcony(t, p, "south", 27.0, S, fy, i)
        i += 1
    # the porch
    t.face("south", -8.5, 8.5, 0.0, BASE, 15.6, p["lime"])
    for way, x in (("west", -8.5), ("east", 8.5)):
        t.face(way, CS, 15.6, 0.0, BASE, x, p["lime"])
    t.flat_up(-8.5, 8.5, CS, 15.6, BASE, p["boards"], whole=True)
    for way, at, a, b in (("south", 15.8, -8.7, 8.7), ("east", 8.7, CS, 15.8), ("west", -8.7, CS, 15.8)):
        t.face(way, a, b, 4.60, 4.96, at, p["beam"], ground=False)
    t.flat_up(-8.7, 8.7, CS, 15.8, 4.60, p["porchsoffit"], down=True, whole=True)
    t.flat_up(-8.7, 8.7, CS, 15.8, 4.96, p["slatetop"], whole=True)
    t.box((0.0, 5.31, 13.30), (16.4, 0.70, 4.40), p["slate"], sides="SNEWU", per={"U": p["slatetop"]})
    t.face("south", -3.4, 3.4, 4.42, 5.14, 15.89, p["sign"], whole=True, ground=False)
    for px in (-8.1, -5.3, -2.5, 2.5, 5.3, 8.1):
        t.box((px, BASE + 1.76, 15.32), (0.36, 3.52, 0.36), p["column"], sides="SNEW")
    # steps front and back
    for k in range(6):
        y = (k + 1) * 0.18
        for way, w_, a, b, r in (("south", 2.2, 17.65 - k * 0.34, 17.31 - k * 0.34, 1), ("north", 2.1, -14.65 + k * 0.34, -14.31 + k * 0.34, -1)):
            t.face(way, -w_, w_, y - 0.18, y, a, p["riser"], whole=True, ground=False)
            t.flat_up(-w_, w_, min(a, b), max(a, b), y, p["step"], whole=True)
            for sx, face in ((w_, "east"), (-w_, "west")):
                t.face(face, min(a, b), max(a, b), 0.0, y, sx, p["lime"], whole=True)
    t.flat_up(-2.3, 2.3, -12.6, CN, BASE, p["step"], whole=True)
    for way, x in (("west", -2.3), ("east", 2.3)):
        t.face(way, -12.6, CN, 0.0, BASE, x, p["lime"], whole=True)
    for s in (-1, 1):
        t.box((s * 5.2, BASE + 0.92, 15.32), (5.4, 0.08, 0.10), p["cream"], sides="SNU")
        t.box((s * 8.1, BASE + 0.92, 13.2), (0.10, 0.08, 4.2), p["cream"], sides="EWU")
        for k in range(7):
            t.box((s * (2.95 + 0.73 * k), BASE + 0.45, 15.32), (0.07, 0.86, 0.06), p["cream"], sides="SN")
    # the cupola
    t.box((0.0, 16.30, 0.0), (5.6, 1.80, 5.6), p["cbase"], sides="SNEWU", per={"U": p["cream"]})
    t.box((0.0, 18.40, 0.0), (4.6, 2.40, 4.6), p["lantern"], sides="SNEW")
    t.box((0.0, 19.72, 0.0), (5.2, 0.24, 5.2), p["cream"], sides="SNEWUD")
    for y, w_, h in ((20.30, 4.2, 0.9), (21.10, 2.6, 0.8), (21.75, 1.1, 0.55)):
        t.box((0.0, y, 0.0), (w_, h, w_), p["copper"], sides="SNEWU")
    t.box((0.0, 22.35, 0.0), (0.14, 0.80, 0.14), p["finial"], sides="SNEW")
    cv.reveals(t, "south", CS, T, [DOOR], p["jamb"], y_from=BASE)
    cv.reveals(t, "north", CN, T, [REAR], p["jamb"], y_from=BASE)

    t.inside()
    a, b, c, d = -19.0, 19.0, CN + T, CS - T
    f, h = BASE + 0.024, F2 - 0.24
    t.wall("north", d, a, b, f, h, p["ifront"], [DOOR], Y0=BASE)
    t.wall("south", c, a, b, f, h, p["ifront"], [REAR], Y0=BASE)
    t.face("east", c, d, f, h, a, p["iend"], whole=True)
    t.face("west", c, d, f, h, b, p["iend"], whole=True)
    t.flat_up(a, b, c, d, f, p["floor"], whole=True)
    t.flat_up(a, b, c, d, h, p["ceil"], down=True, whole=True)
    for s in (-1, 1):
        for x, z0, z1, hh in ((s * 1.12, CS - T - 1.06, CS - T - 0.06, 2.72), (s * 1.02, CN + T + 0.06, CN + T + 0.98, 2.52)):
            for way, dx in (("east", 0.04), ("west", -0.04)):
                t.face(way, z0, z1, BASE, BASE + hh, x + dx, p["leaf"], whole=True)
    oak = {q: p["oak"] for q in "SNEWU"}
    t.box((-8.0, BASE + 1.15, 7.20), (6.8, 2.30, 0.55), p["oak"], sides="SNEWU", per={"N": p["mail"], "S": p["mail"]})
    t.box((-8.0, BASE + 0.65, 6.72), (6.4, 0.08, 0.45), p["oak"], sides="NEWU")
    t.box((8.0, BASE + 1.35, 7.20), (4.2, 1.40, 0.24), p["oak"], sides="SNEWU", per={"N": p["board"]})
    for x in (6.2, 9.8):
        t.box((x, BASE + 0.35, 7.20), (0.14, 0.70, 0.14), p["oak"], sides="SNEW")
    t.box((18.55, BASE + 1.40, -1.50), (0.85, 2.80, 3.60), p["hearth"], sides="SNWU", per={"S": p["oak"], "N": p["oak"], "U": p["oak"]})
    t.box((11.5, BASE + 0.25, -1.50), (1.10, 0.50, 3.60), p["sofa"], sides="SNEWU")
    t.box((11.08, BASE + 0.67, -1.50), (0.26, 0.34, 3.60), p["sofa"], sides="SNEWU")
    t.box((14.2, BASE + 0.52, -1.50), (1.00, 0.08, 2.20), p["oak"], sides="SNEWU")
    t.box((14.2, BASE + 0.24, -1.50), (0.7, 0.48, 1.8), p["oak"], sides="SNEW")
    for tz in (-5.5, 0.5):
        t.box((-11.5, BASE + 0.74, tz), (2.20, 0.08, 1.20), p["oak"], sides="SNEWU", per={"U": p["puzzle"]})
        for dx in (-0.95, 0.95):
            t.box((-11.5 + dx, BASE + 0.35, tz), (0.12, 0.70, 1.0), p["oak"], sides="SNEW")
    t.box((-18.52, BASE + 0.48, -3.0), (0.95, 0.96, 6.4), p["oak"], sides="SNE", per={"E": p["kitchen"]})
    t.box((-18.47, BASE + 0.99, -3.0), (1.05, 0.06, 6.5), p["oak"], sides="SNEU", per={"U": p["worktop"]})


ot.build(__file__, "oxgate_county_home_flats", {"": {"seed": 552}}, paint, model,
         "The county home turned into flats, painted: the 1890s brick H with its porch, cupola, stepped slate roofs, the "
         "east wing's new balconies and both fire stairs; the common room and mail hall walked in.")
