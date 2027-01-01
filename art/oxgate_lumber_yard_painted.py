"""Oxgate's lumber and coal yard, painted: the stacks, planks and gravel are pictures; sheds, bins and office are real.

Run with:  python3 art/build.py oxgate_lumber_yard_painted
Today's shape and solid (art/oxgate_lumber_yard.py), on art/lib/oc_trade.py. The third generation of one family has it:
trucks load in the yard behind the office.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import oc_painter as op
import oc_shape as sh
import oc_trade as ot

PINE, PLY, DARKW, SIDING, ROOF, COAL = "#cda46a", "#b98f5c", "#6e4e34", "#cfc5ac", "#7a7f80", "#2b282c"
DARK, YELLOW, CONC, STEEL = "#2c2b2e", "#d9a526", "#aba597", "#6e7478"
OT, FY, OH = 0.28, 0.12, 3.55
OX0, OX1, OZ0, OZ1 = 46.0, 68.0, -14.0, -3.0
DOOR = (57.0, 1.8, FY, FY + 2.30)
SHEDS = ((-46.5, -31.5, 44.0, 8), (2.5, -31.5, 44.0, 8), (52.5, -30.7, 33.0, 6))
HEAPS = ((-61.3, 3.15), (-52.0, 2.85), (-42.6, 3.30))


def gravel(r, ruts):
    r.fill("#968a76")
    r.mottle(9.0, 7.0, 0.13)
    r.mottle(0.5, 0.5, 0.12)
    for x0, y0, x1, y1 in ruts:
        for off in (-1.0, 1.0):
            r.shade(r.line(x0 + off, y0, x1 + off, y1, 0.6, 0.3), "#6a5440", 0.5)


def ends(r, board, deep, colour):
    """A bundle seen end on: rows of board ends on stickers."""
    r.fill(colour)
    y = 0.0
    row = 0
    while y < r.mh:
        x = -0.1 * (row % 3)
        while x < r.mw:
            w = board * float(r.rng.uniform(0.85, 1.15))
            tone = op.mix(colour, "#f2d8a0" if r.rng.random() < 0.5 else "#8a5c34", float(r.rng.uniform(0.05, 0.4)))
            r.fill(tone, r.box(x, y, x + w - 0.02, y + deep - 0.02))
            r.shade(r.oval(x + w / 2, y + deep / 2, w * 0.3, deep * 0.3, 0.6), "#7a5028", 0.35)
            x += w
        r.shade(r.box(0, y + deep - 0.025, r.mw, y + deep), "#3a2414", 0.85)
        y += deep
        row += 1


def paint(s, st):
    p = {}
    p["gravel"] = r = ot.block(s, "yard", 98.0, 76.0, 9)

    def X(x):
        return x + 70.5

    def Y(z):
        return 38.0 - z
    gravel(r, [(X(21.0), 0.0, X(21.0), Y(-22.0)), (X(21.0), Y(-18.0), X(-60.0), Y(-18.0)), (X(-60.0), Y(12.0), X(10.0), Y(12.0))])
    for x, pk in HEAPS:                                                          # the black round the bins
        r.shade(r.oval(X(x), Y(6.0), 5.5, 6.0, 0.9), "#2a2426", 0.65)
    r.shade(r.oval(X(-20), Y(-6), 9, 6, 0.9), "#6a5a48", 0.25)
    r.light(r.noise(0.25, 0.25) ** 5, "#e8d8a8", 0.5)
    p["apron"] = r = ot.block(s, "concrete yard", 36.6, 36.6, 12)
    r.fill(CONC)
    r.mottle(5.0, 5.0, 0.1)
    for k in range(1, 8):
        r.shade(r.box(4.5 * k, 0, 4.5 * k + 0.1, 36.6), "#5a5248", 0.6)
        r.shade(r.box(0, 4.5 * k, 36.6, 4.5 * k + 0.1), "#5a5248", 0.6)
    r.shade(r.oval(8, 20, 4, 9, 0.9), "#4a3c30", 0.35)
    r.light(r.noise(0.2, 0.2) ** 7, "#e8c890", 0.6)

    p["pineend"] = r = ot.block(s, "pine ends", 4.6, 1.9, 40)
    ends(r, 0.3, 0.16, PINE)
    for x in (0.6, 3.8):
        r.fill("#3a6a4a", r.box(x, 0, x + 0.1, 1.9))                              # the strapping
    p["plyend"] = r = ot.block(s, "ply edges", 4.4, 1.7, 40)
    ends(r, 1.3, 0.09, PLY)
    r.letters("34", 3.5, 0.6, 0.4, "#8a2a1a", alpha=0.8)
    p["planks"] = r = ot.block(s, "plank sides", 5.8, 1.9, 28)
    r.fill(PINE)
    r.mottle(2.0, 0.12, 0.12)
    y = 0.0
    while y < 1.9:
        r.shade(r.box(0, y, 5.8, y + 0.03), "#5a3a1c", 0.8)
        y += 0.16
    for x in (1.2, 4.4):
        r.fill("#e8e0cc", r.box(x, 0, x + 0.12, 1.9), 0.9)
    r.shade(1 - op.ramp(r.Y, 0, 0.5), "#5a3a1c", 0.5)
    p["wall"] = r = ot.strip(s, "shed boards", 11.0, 6.2, 22)
    r.fill("#8a6f54")
    r.mottle(1.0, 3.0, 0.09)
    x = 0.0
    while x < 11.0:
        r.shade(r.box(x, 0, x + 0.04, 6.2), "#2e2014", 0.7)
        if r.rng.random() < 0.18:
            r.light(r.box(x + 0.04, 0, x + 0.3, float(r.rng.uniform(2, 6))), "#e8c890", 0.3)
        x += 0.34
    r.fill("#5a4230", r.box(0, 2.6, 11, 2.8))
    r.shade((1 - op.ramp(r.Y, 0.0, 1.6)) * (0.4 + 0.6 * r.noise(0.8, 0.5)), "#4a3420", 0.6)
    r.drip(2.0, 6.2, 2.6, 0.3, "#4a3a2a", 0.5)
    r.drip(7.7, 6.2, 3.4, 0.4, "#4a3a2a", 0.4)
    p["roof"] = r = ot.strip(s, "tin roof", 11.0, 10.4, 18)
    r.fill(ROOF)
    r.mottle(2.5, 2.5, 0.09, warm=False)
    for k in range(30):
        x = 11.0 * k / 30
        r.shade(r.box(x, 0, x + 0.09, 10.4), "#4a4e52", 0.55)
        r.light(r.box(x + 0.09, 0, x + 0.17, 10.4), alpha=0.16)
    r.shade(r.oval(2.5, 3.0, 1.4, 2.6, 0.8), "#8a4a22", 0.6)
    r.shade(r.oval(8.2, 7.5, 0.9, 1.8, 0.8), "#8a4a22", 0.5)
    r.fill("#98a0a0", r.box(4.4, 0.0, 5.9, 4.0), 0.55)
    p["post"] = r = ot.flat(s, "timber", DARKW, 0.16)
    p["deck"] = r = ot.flat(s, "deck", "#8a6440", 0.18)
    p["bin"] = r = ot.block(s, "bin boards", 9.5, 2.9, 30)
    r.fill(DARKW)
    r.mottle(1.6, 0.4, 0.14)
    for k in range(1, 9):
        r.shade(r.box(0, 0.33 * k, 9.5, 0.33 * k + 0.045), "#1c120a", 0.8)
    r.shade((1 - op.ramp(r.Y, 0.3, 2.0)) * r.noise(0.9, 0.6), "#141012", 0.85)
    r.fill("#d8d0c0", r.box(4.2, 2.2, 5.3, 2.7), 0.8)
    r.letters("COAL", 4.75, 2.32, 0.28, DARK)
    p["coal"] = r = ot.block(s, "coal", 4.0, 4.0, 36)
    r.fill(COAL)
    r.mottle(0.9, 0.9, 0.18, warm=False)
    r.light(r.noise(0.16, 0.16) ** 4, "#8a92a8", 0.85)
    r.shade(r.noise(0.2, 0.2) ** 3, "#050406", 0.7)
    p["steel"] = ot.flat(s, "steel", STEEL, 0.14)
    p["yellow"] = ot.flat(s, "yellow", YELLOW, 0.14)
    p["dark"] = ot.flat(s, "dark", DARK, 0.1)
    p["conc"] = ot.flat(s, "concrete", CONC, 0.14)
    p["scale"] = r = ot.block(s, "scale deck", 4.2, 18.0, 16)
    r.fill("#777c80")
    r.mottle(0.8, 1.5, 0.12)
    for k in range(1, 3):
        r.shade(r.box(0, 6 * k, 4.2, 6 * k + 0.12), DARK, 0.8)
    for x in (0.8, 2.8):
        r.shade(r.box(x, 0, x + 0.6, 18, 0.2), "#4a3a28", 0.5)

    p["front"] = r = ot.block(s, "office front", 22.0, OH, 32)
    r.fill(SIDING)
    r.mottle(1.5, 1.0, 0.07)
    y = 0.22
    while y < OH:
        r.shade(r.box(0, y, 22, y + 0.035), "#6a5a44", 0.55)
        y += 0.2
    for x in (5.5 - 1.4, 16.5 - 1.4):
        r.fill("#35604a", r.box(x - 0.14, 0.82, x + 2.94, 2.58))
        ot.glazing(r, x, 0.95, x + 2.8, 2.45, panes=3, frame="#35604a")
        r.shade(r.box(x, 0.6, x + 2.8, 0.82), "#6a5a44", 0.4)
    r.fill("#35604a", r.box(9.96, 0, 12.04, 2.56))
    for x in (0.0, 21.8):
        r.fill("#35604a", r.box(x, 0, x + 0.2, OH))
    r.fill("#f2eee2", r.box(8.3, 1.2, 9.3, 2.0))                                 # opening hours
    for k in range(4):
        r.fill(DARK, r.box(8.45, 1.33 + 0.15 * k, 9.15, 1.38 + 0.15 * k), 0.75)
    op.weather(r, top=0.3, foot=0.4, runs=5)
    p["side"] = r = ot.block(s, "office side", 11.0, OH, 32)
    r.fill(SIDING)
    r.mottle(1.5, 1.0, 0.07)
    y = 0.22
    while y < OH:
        r.shade(r.box(0, y, 11, y + 0.035), "#6a5a44", 0.55)
        y += 0.2
    r.fill("#35604a", r.box(3.36, 0.82, 7.64, 2.58))
    ot.glazing(r, 3.5, 0.95, 7.5, 2.45, panes=4, frame="#35604a")
    r.fill("#8d9096", r.box(8.8, 1.0, 9.6, 1.9))
    op.weather(r, top=0.3, foot=0.4, runs=3)
    p["plain"] = r = ot.block(s, "office back", 11.0, OH, 24)
    r.fill(SIDING)
    r.mottle(1.5, 1.0, 0.09)
    y = 0.22
    while y < OH:
        r.shade(r.box(0, y, 11, y + 0.035), "#6a5a44", 0.55)
        y += 0.2
    op.weather(r, top=0.35, foot=0.5, runs=5)
    p["shingle"] = r = ot.block(s, "office roof", 22.6, 6.2, 18)
    op.shingles(r, "#4e4a48", row=0.3, tab=0.45)
    r.shade(r.oval(5, 2, 3, 1.6, 0.8), "#4a5a30", 0.4)
    r.fill("#6a625a", r.box(14, 3.0, 16.4, 4.4), 0.6)
    p["sign"] = r = ot.block(s, "yard sign", 10.2, 1.05, 40)
    r.fill("#24503c")
    r.fill("#ece4cc", r.box(0.12, 0.12, 10.08, 0.93))
    r.mottle(1.2, 0.4, 0.07)
    r.raised(0.24, 0.22, 9.96, 0.83, 0.05, sunk=True)
    for x in (0.9, 9.3):                                                        # a saw blade at each end
        r.fill("#8a8e92", r.oval(x, 0.52, 0.27, 0.27))
        r.fill("#ece4cc", r.oval(x, 0.52, 0.08, 0.08))
    p["inwall"] = r = ot.strip(s, "office inside", 11.0, OH, 28)
    r.fill("#c9a878")
    r.mottle(0.6, 2.0, 0.1)
    for k in range(37):
        r.shade(r.box(0.3 * k, 0, 0.3 * k + 0.02, OH), "#5a3a1c", 0.55)
    r.fill("#f2eee2", r.box(1.2, 1.4, 3.4, 2.7))                                 # the board of prices
    for k in range(7):
        r.fill(DARK, r.box(1.35, 1.55 + 0.15 * k, 2.4 + 0.15 * (k % 3), 1.6 + 0.15 * k), 0.75)
    r.fill("#4a6a8a", r.box(5.0, 1.8, 5.9, 2.5))                                 # grandfather's photograph
    r.fill("#c9b98a", r.box(5.1, 1.9, 5.8, 2.4))
    r.shade(r.oval(5.45, 2.1, 0.12, 0.18), "#5a4020", 0.8)
    r.fill("#d9863a", r.box(7.8, 1.0, 8.5, 2.2))
    r.fill("#e8d85a", r.box(7.8, 1.45, 8.5, 1.6))
    for k in range(4):
        r.fill(STEEL, r.line(9.2 + 0.4 * k, 1.5, 9.35 + 0.4 * k, 2.3, 0.07))
    ot.under(r, 0.5, 0.6)
    p["floor"] = r = ot.block(s, "office floor", 22.0, 11.0, 20)
    r.fill("#9a7a54")
    r.mottle(2.0, 0.3, 0.12)
    for k in range(1, 44):
        r.shade(r.box(0, 0.25 * k, 22, 0.25 * k + 0.02), "#3a2414", 0.6)
    r.shade(r.oval(11, 2, 2.0, 2.4, 0.9), "#4a3a2a", 0.45)
    p["counter"] = r = ot.block(s, "counter", 9.6, 1.04, 36)
    r.fill("#8c603c")
    r.mottle(1.0, 0.2, 0.1)
    for i in range(12):
        r.raised(0.1 + 0.79 * i, 0.12, 0.79 * i + 0.8, 0.82, 0.05, sunk=True)
    r.fill("#4a2c1a", r.box(0, 0.92, 9.6, 1.04))
    p["ceil"] = ot.flat(s, "ceiling", "#d8cdb4", 0.06)
    return p


def shed(t, p, far, cx, cz, sw, n):
    x0, x1, z0, z1 = cx - sw / 2, cx + sw / 2, cz - 4.8, cz + 4.8
    hb, hf = 5.12, 6.12
    t.face("north", x0, x1, 0, hb, z0 + 0.02, p["wall"])
    for x, way in ((x0, "west"), (x1, "east")):
        a, b = (x, 0, z0), (x, 0, z1)
        c, d = (x, hf, z1), (x, hb, z0)
        pts = [a, b, c, d] if way == "west" else [b, a, d, c]
        uv = [(0 if i in (0, 3) else 9.6, q[1]) for i, q in enumerate(pts)]
        sh.shape(t, p["wall"], pts, uv)
        if not far:
            # The open front lets you see the other side of each sloping end.
            inner = x + OT if way == "west" else x - OT
            sh.shape(t, p["wall"], [(inner, y, z) for _, y, z in reversed(pts)], uv[::-1])
    a, b = x0 - 0.4, x1 + 0.4
    wide = b - a
    for k in range(1 if far else int(math.ceil(wide / 11.0))):
        u0 = a + (0 if far else 11.0 * k)
        u1 = b if far else min(b, u0 + 11.0)
        du = 11.0 if far else u1 - u0
        sh.shape(t, p["roof"], [(u0, 6.35, z1 + 0.4), (u1, 6.35, z1 + 0.4), (u1, 5.35, z0 - 0.4), (u0, 5.35, z0 - 0.4)],
                 [(0, 0), (du, 0), (du, 10.4), (0, 10.4)])
    sh.shape(t, p["post"], [(a, 6.13, z1 + 0.4), (b, 6.13, z1 + 0.4), (b, 6.35, z1 + 0.4), (a, 6.35, z1 + 0.4)], [(0, 0), (1, 0), (1, 0.7), (0, 0.7)])
    sh.shape(t, p["deck"], [(a, 5.13, z0 - 0.4), (b, 5.13, z0 - 0.4), (b, 6.13, z1 + 0.4), (a, 6.13, z1 + 0.4)], [(0, 0), (1, 0), (1, 0.7), (0, 0.7)], 0.55)
    if far:
        t.face("south", x0 + 0.6, x1 - 0.6, 0, 4.35, cz + 2.9, p["planks"], whole=True)
        return
    t.face("south", x0, x1, 0, hb, z0 + 0.3, p["wall"])
    bay = (sw - 0.6) / n
    for i in range(n + 1):
        x = x0 + 0.3 + i * bay
        t.box((x, hf / 2, z1 - 0.18), (0.24, hf, 0.24), p["post"], sides="SNEW")
        t.box((x, 1.25, cz + 2.95), (0.18, 2.5, 0.18), p["post"], sides="SEW")
    t.box((cx, 2.55, cz), (sw - 0.6, 0.2, 6.2), p["deck"], sides="SUD")
    for i in range(n):
        x = x0 + 0.3 + (i + 0.5) * bay
        low, high = ("pineend", "plyend") if i % 2 == 0 else ("plyend", "pineend")
        h = (1.9, 1.7)
        for piece, wide_, y0, tall, long in ((low, bay - 0.9, 0.08, 1.9, 5.8), (high, bay - 1.1, 2.65, 1.7, 5.4)):
            t.box((x, y0 + tall / 2, cz), (wide_, tall, long), p[piece], sides="SNEWU", per={"E": p["planks"], "W": p["planks"], "U": p["planks"]})


def bins(t, p, far):
    t.box((-52.0, 1.45, -5.0), (28.6, 2.9, 0.36), p["bin"], sides="S" if far else "SNU", per={"U": p["post"]})
    for x in (-66.0, -56.7, -47.3, -38.0):
        t.box((x, 1.45, -0.5), (0.36, 2.9, 9.2), p["bin"], sides="SE" if far else "SEWU", per={"S": p["post"], "U": p["post"]})
        if not far:
            t.box((x, 1.45, 4.16), (0.42, 2.9, 0.32), p["steel"], sides="SNEWU")
    for x, peak in HEAPS:
        rings = ((0.08, 4.0), (1.35, 2.85), (2.35, 1.4), (peak, 0.25))
        if far:
            rings = ((0.08, 4.0), (peak, 0.25))
        n = 4 if far else 7
        cz = -1.1
        for (ya, ra), (yb, rb) in zip(rings, rings[1:]):
            for i in range(n):
                a, b = i * 2 * math.pi / n, (i + 1) * 2 * math.pi / n
                pts = [(x + ra * math.sin(a), ya, cz + ra * math.cos(a)), (x + ra * math.sin(b), ya, cz + ra * math.cos(b)),
                       (x + rb * math.sin(b), yb, cz + rb * math.cos(b)), (x + rb * math.sin(a), yb, cz + rb * math.cos(a))]
                k = i % 3 * 0.3
                sh.shape(t, p["coal"], pts, [(k, ya), (k + 3.2, ya), (k + 2.5, yb + 0.6), (k + 0.7, yb + 0.6)],
                         0.85 + 0.2 * max(0.0, math.cos((a + b) / 2 - 0.5)))


def office(t, p, far):
    cx, cz = (OX0 + OX1) / 2, (OZ0 + OZ1) / 2
    t.wall("south", OZ1, OX0, OX1, 0, OH, p["front"], [] if far else [DOOR])
    t.face("west", OZ0, OZ1, 0, OH, OX0, p["side"], whole=True)
    t.face("east", OZ0, OZ1, 0, OH, OX1, p["plain"], whole=True)
    t.face("north", OX0, OX1, 0, OH, OZ0, p["plain"])
    a, b, c, d, top = OX0 - 0.3, OX1 + 0.3, OZ0 - 0.3, OZ1 + 0.3, OH + 2.1
    sh.shape(t, p["shingle"], [(a, OH, d), (b, OH, d), (b, top, cz), (a, top, cz)], [(0, 0), (22.6, 0), (22.6, 6.2), (0, 6.2)])
    sh.shape(t, p["shingle"], [(b, OH, c), (a, OH, c), (a, top, cz), (b, top, cz)], [(0, 0), (22.6, 0), (22.6, 6.2), (0, 6.2)])
    for x, pts in ((OX0, [(OX0, OH, OZ0), (OX0, OH, OZ1), (OX0, top - 0.1, cz)]), (OX1, [(OX1, OH, OZ1), (OX1, OH, OZ0), (OX1, top - 0.1, cz)])):
        sh.shape(t, p["plain"], pts, [(0, 1.4), (11, 1.4), (5.5, 3.5)])
    t.box((cx, 3.7, OZ1 + 0.3), (10.2, 1.05, 0.12), p["sign"], sides="S" if far else "SNEWUD",
          per={"E": p["dark"], "W": p["dark"], "U": p["dark"], "D": p["dark"], "N": p["dark"]})


def outside(t, p, far):
    t.flat_up(-70.5, 27.5, -38.0, 38.0, 0.08, p["gravel"], whole=True)
    t.flat_up(34.2, 70.8, -37.3, -0.7, 0.08, p["apron"], whole=True)
    for cx, cz, sw, n in SHEDS:
        shed(t, p, far, cx, cz, sw, n)
    bins(t, p, far)
    office(t, p, far)
    t.box((21.0, 0.1, 16.0), (4.2, 0.14, 18.0), p["scale"], sides="U" if far else "SNEWU")
    for x in (-58.0, -48.0, -38.0):
        t.box((x, 0.88, 20.0), (5.4, 1.6, 2.8), p["planks"], sides="SU" if far else "SNEWU", per={"E": p["pineend"], "W": p["pineend"]})
    if far:
        return
    for dx in (-2.18, 2.18):
        t.box((21.0 + dx, 0.22, 16.0), (0.2, 0.26, 18.0), p["yellow"], sides="SNEWU")
    for dz in (-10.2, 10.2):
        t.box((21.0, 0.08, 16.0 + dz), (4.4, 0.12, 2.4), p["conc"], sides="SNEWU")
    # stickers between the loose stacks, sawhorses with a board half cut, a hand truck, offcuts in a barrel
    for x in (-60.0, -56.0, -50.0, -46.0, -40.0, -36.0):
        t.box((x, 1.73, 20.0), (0.14, 0.1, 3.0), p["post"], sides="SNEWU")
    for x in (41.0, 43.4):
        t.box((x, 0.82, -7.0), (0.12, 0.12, 1.1), p["deck"], sides="SNEWU")
        for z in (-7.45, -6.55):
            t.box((x, 0.42, z), (0.1, 0.76, 0.1), p["post"], sides="SNEW")
    t.box((42.2, 0.93, -7.0), (4.2, 0.08, 0.35), p["planks"], sides="SNEWU")
    t.box((44.6, 0.55, -2.0), (0.8, 0.95, 0.8), p["steel"], sides="SNEWU")
    for x, z, h in ((44.45, -2.1, 1.5), (44.75, -1.85, 1.25)):
        t.box((x, h / 2 + 0.5, z), (0.1, h, 0.14), p["planks"], sides="SNEWU")


def inside(t, p):
    a, b, c, d = OX0 + OT, OX1 - OT, OZ0 + OT, OZ1 - OT
    t.flat_up(a, b, c, d, FY, p["floor"], whole=True)
    t.flat_up(DOOR[0] - 0.9, DOOR[0] + 0.9, d, OZ1, FY, p["conc"], whole=True)
    t.flat_up(a, b, c, d, OH - 0.1, p["ceil"], down=True, whole=True)
    t.wall("north", d, a, b, FY, OH, p["inwall"], [DOOR])
    t.face("south", a, b, FY, OH, c, p["inwall"])
    t.face("east", c, d, FY, OH, a, p["inwall"])
    t.face("west", c, d, FY, OH, b, p["inwall"])
    t.face("east", d, OZ1, FY, DOOR[3], DOOR[0] - 0.9, p["post"], whole=True)
    t.face("west", d, OZ1, FY, DOOR[3], DOOR[0] + 0.9, p["post"], whole=True)
    t.flat_up(DOOR[0] - 0.9, DOOR[0] + 0.9, d, OZ1, DOOR[3], p["post"], down=True, whole=True)
    cx, cz = (OX0 + OX1) / 2, (OZ0 + OZ1) / 2
    t.box((cx, FY + 0.52, cz - 1.5), (9.6, 1.04, 0.85), p["counter"], sides="SNEWU", per={"U": p["post"]})
    t.box((cx + 3.2, FY + 1.25, cz - 1.5), (0.55, 0.42, 0.3), p["dark"], sides="SNEWU")
    for x, c_ in ((48.0, "pineend"), (65.5, "plyend")):                              # samples by the walls
        t.box((x, FY + 0.5, OZ0 + 1.0), (2.2, 1.0, 0.7), p[c_], sides="SEWU", per={"U": p["planks"]})


def model(t, p, st, far):
    outside(t, p, far)
    if far:
        return
    t.inside()
    inside(t, p)


# Solid as well as drawn: the board on its sawhorses, the barrel of offcuts, the two sample stacks in the office.
MORE = [((42.2, 0.505, -7.0), (4.2, 0.93, 0.35)), ((41.0, 0.46, -7.0), (0.12, 0.84, 1.1)), ((43.4, 0.46, -7.0), (0.12, 0.84, 1.1)),
        ((44.6, 0.55, -2.0), (0.8, 0.95, 0.8)), ((48.0, FY + 0.5, OZ0 + 1.0), (2.2, 1.0, 0.7)), ((65.5, FY + 0.5, OZ0 + 1.0), (2.2, 1.0, 0.7))]

ot.build(__file__, "oxgate_lumber_yard", {"": {"seed": 89}}, paint, model,
         "Oxgate's lumber and coal yard, painted: two 44 m and one 33 m open sheds of racked pine and ply, three coal bins with "
         "their heaps, loose stacks, the truck scale, and the walkable office with its counter and price board.",
         more=MORE)
