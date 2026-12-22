"""Oxgate's limestone church, painted: the masonry, stained glass, rose window and organ pipes are pictures.

Run with:  python3 art/build.py oxgate_church_stone_painted
Today's shape and solid (art/oxgate_church_stone.py), on art/lib/oc_trade.py. A downtown congregation's: the notice
board stays blank, and whoever does the flowers has been in.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import oc_painter as op
import oc_shape as sh
import oc_trade as ot

STONE, LIGHT, MORTAR, SLATE, OAK, PEW = "#b3ab9a", "#d2cbb9", "#8b8376", "#454c55", "#523622", "#70492c"
W, E, N, S, T, F, EAVE, RISE = -10.0, 10.0, -13.0, 10.0, 0.48, 0.72, 7.4, 5.4
FL = F + 0.05
DX, DW, DH = -1.2, 2.6, 2.9
SIDE = (6.8, 1.6, F, F + 2.45)
WZS_W, WZS_E = (-9.8, -5.0, -0.4, 3.6), (-9.8, -5.0, -0.4, 3.4)
TX, TZ, TW = 9.0, 8.4, 5.8


def stone(r, w=0.85, h=0.36):
    r.blocks(STONE, w, h, 0.045, MORTAR, vary=0.06, tints=("#a0998a", "#c2b9a4", "#b8a890"), chance=0.35, lip=0.1)
    r.mottle(2.6, 2.0, 0.07)


def grime(r, runs=6):
    r.shade((1 - op.ramp(r.Y, 0.0, 2.2)) * (0.35 + 0.65 * r.noise(0.8, 0.6)), "#5a5038", 0.55)
    for _ in range(runs):
        r.drip(float(r.rng.uniform(0.1, 0.9) * r.mw), r.mh, float(r.rng.uniform(1.0, 3.5)), float(r.rng.uniform(0.15, 0.4)), "#5a5448", 0.35)


def stained(r, x0, x1, y0, y1, inside=False, gold=False):
    """A round-headed coloured window: frame, leaded quarries, one saint's worth of colour."""
    mid, half = (x0 + x1) / 2, (x1 - x0) / 2
    spring = y1 - half * 0.8

    def arch(grow):
        a = r.box(x0 - grow, y0 - grow, x1 + grow, spring)
        return (a + r.oval(mid, spring, half + grow, half * 0.8 + grow) * r.box(x0 - grow, spring, x1 + grow, y1 + grow + 0.1)).clip(0, 1)
    r.fill(LIGHT, arch(0.2))
    r.shade(arch(0.05), "#3a342c", 0.5)
    glass = arch(-0.02)
    cols = ("#c9952e", "#e0be62", "#d8a850", "#8f3234") if gold else ("#31608a", "#2a4a72", "#3a7a7a", "#8f3234", "#c99a3a")
    x = x0
    k = 0
    while x < x1:
        y = y0
        while y < y1:
            c = cols[int(r.rng.integers(len(cols)))] if r.rng.random() < 0.55 else cols[0]
            r.fill(c, r.box(x, y, x + 0.34, y + 0.4) * glass)
            y += 0.4
        x += 0.34
    r.fill("#c9a24a" if not gold else "#8f3234", r.oval(mid, y0 + (y1 - y0) * 0.62, half * 0.45, half * 0.6) * glass)
    r.fill("#e8dcc0", r.oval(mid, y0 + (y1 - y0) * 0.72, half * 0.18, half * 0.18) * glass)
    x = x0 + 0.34
    while x < x1:
        r.fill("#1c1c22", r.box(x, y0, x + 0.035, y1) * glass, 0.85)
        x += 0.34
    y = y0 + 0.4
    while y < y1:
        r.fill("#1c1c22", r.box(x0, y, x1, y + 0.035) * glass, 0.85)
        y += 0.4
    r.fill(LIGHT, r.box(mid - 0.06, y0, mid + 0.06, y1) * glass)
    r.fill(LIGHT, r.box(x0, y0 + 1.9, x1, y0 + 2.0) * glass)
    if inside:
        r.light(glass, "#fff0c0", 0.3)
    else:
        op.glows(r, x0, y0, x1, y1 - half * 0.4)
    r.fill(LIGHT, r.box(x0 - 0.25, y0 - 0.24, x1 + 0.25, y0))
    r.shade(r.box(x0 - 0.2, y0 - 0.4, x1 + 0.2, y0 - 0.24), "#4a4030", 0.45)


def paint(s, st):
    p = {}
    L, WIDE = S - N, E - W
    for name, zs, u in (("west", WZS_W, lambda z: z - N), ("east", WZS_E, lambda z: S - z)):
        p[name] = r = ot.block(s, name + " wall", L, EAVE, 26)
        stone(r)
        for z in zs:
            stained(r, u(z) - 1.05, u(z) + 1.05, F + 1.5, F + 5.3)
        r.fill(LIGHT, r.box(0, EAVE - 0.28, L, EAVE))
        grime(r)
        if name == "west":
            x = u(SIDE[0])
            r.fill(LIGHT, r.box(x - 1.05, 0, x + 1.05, F + 2.72))
    p["front"] = r = ot.block(s, "front", WIDE, EAVE + RISE, 30)
    stone(r)
    for x in (DX - 3.6, DX + 3.6):
        stained(r, x - W - 0.65, x - W + 0.65, F + 1.4, F + 4.4)
    cx, cy = DX - W, 8.2
    r.fill(LIGHT, r.oval(cx, cy, 2.32, 2.32))
    r.shade(r.oval(cx, cy, 2.06, 2.06), "#3a342c", 0.6)
    r.fill("#31608a", r.oval(cx, cy, 1.95, 1.95))
    for k in range(16):
        a = (k + 0.5) * math.pi / 8
        r.fill(("#3a7a7a", "#c99a3a", "#5a3a72", "#2a4a72")[k % 4], r.oval(cx + 1.6 * math.cos(a), cy + 1.6 * math.sin(a), 0.24, 0.24))
    r.fill("#8f3234", r.oval(cx, cy, 1.25, 1.25))
    for k in range(8):
        a = (k + 0.5) * math.pi / 4
        r.fill("#c99a3a", r.oval(cx + 0.9 * math.cos(a), cy + 0.9 * math.sin(a), 0.22, 0.22))
    r.fill("#e0be62", r.oval(cx, cy, 0.55, 0.55))
    for k in range(8):
        a = k * math.pi / 4
        r.fill(LIGHT, r.line(cx, cy, cx + 1.98 * math.cos(a), cy + 1.98 * math.sin(a), 0.1))
    r.fill(LIGHT, r.oval(cx, cy, 0.18, 0.18))
    op.glows(r, cx - 1.4, cy - 1.4, cx + 1.4, cy + 1.4)
    r.fill(LIGHT, r.box(cx - DW / 2 - 0.3, 0, cx + DW / 2 + 0.3, F + DH + 0.3))
    grime(r, 9)
    p["back"] = r = ot.block(s, "back", WIDE, EAVE + RISE, 22)
    stone(r)
    for x, w, top in ((-2.6, 1.6, 6.2), (0.0, 2.0, 6.6), (2.6, 1.6, 6.2)):
        stained(r, E - x - w / 2, E - x + w / 2, 2.4, top, gold=True)
    r.fill("#8d9096", r.box(16.0, 1.3, 17.2, 2.2))
    grime(r, 9)

    p["roof"] = r = ot.block(s, "slate roof", L + 0.96, 12.0, 24)
    op.shingles(r, SLATE, row=0.34, tab=0.42)
    r.mottle(3.0, 2.0, 0.08, warm=False)
    r.shade((1 - op.ramp(r.Y, 0.0, 3.0)) * op.ramp(r.noise(1.2, 0.8), 0.45, 0.8), "#4a5a2c", 0.55)
    r.fill("#6a707a", r.box(15.0, 5.0, 17.4, 6.7), 0.55)
    p["trim"] = r = ot.strip(s, "dressed stone", 8.0, 0.5, 40)
    r.fill(LIGHT)
    r.mottle(0.5, 0.3, 0.1)
    for k in range(8):
        r.shade(r.box(k, 0, k + 0.03, 0.5), "#5a5448", 0.7)
    r.shade(r.box(0, 0, 8, 0.08), "#4a4030", 0.45)
    p["dark"] = r = ot.block(s, "buttress", 0.82, 7.4, 36)
    stone(r, 0.5, 0.42)
    r.shade(r.box(0, 0, 0.82, 7.4), "#8a8070", 0.6)
    grime(r, 1)
    p["tower"] = r = ot.block(s, "tower face", TW, 22.8, 30)
    stone(r)
    r.fill(LIGHT, r.box(1.45, 16.2, 4.35, 21.2))
    r.fill("#272a30", r.box(1.65, 16.4, 4.15, 20.4) + r.oval(2.9, 20.4, 1.25, 0.6) * r.box(1.65, 20.4, 4.15, 21.0))
    for k in range(6):
        r.fill("#8a8578", r.box(1.65, 16.9 + 0.62 * k, 4.15, 17.05 + 0.62 * k))
        r.shade(r.box(1.65, 16.75 + 0.62 * k, 4.15, 16.9 + 0.62 * k), "#101014", 0.7)
    r.fill(LIGHT, r.box(2.84, 16.4, 2.96, 20.9))
    for y in (4.0, 10.5):
        r.fill(LIGHT, r.box(2.45, y - 0.12, 3.35, y + 1.9))
        r.fill("#22262e", r.box(2.62, y, 3.18, y + 1.7))
    r.fill(LIGHT, r.oval(2.9, 13.8, 0.85, 0.85))                                 # the clock, stopped at ten to two
    r.fill("#f2eee0", r.oval(2.9, 13.8, 0.68, 0.68))
    r.fill("#22222a", r.line(2.9, 13.8, 2.62, 14.1, 0.09))
    r.fill("#22222a", r.line(2.9, 13.8, 3.38, 14.2, 0.06))
    for y in (F, 7.4, 15.2, 22.4):
        r.fill(LIGHT, r.box(0, y - 0.16, TW, y + 0.16))
        r.shade(r.box(0, y - 0.45, TW, y - 0.16), "#4a4030", 0.4)
    grime(r, 7)
    p["cap"] = r = ot.flat(s, "merlons", "#c6bfae", 0.14)
    p["copper"] = r = ot.flat(s, "copper roof", "#5a8676", 0.16)
    p["plinth"] = r = ot.strip(s, "plinth", 12.0, 0.72, 36)
    stone(r, 1.2, 0.36)
    r.shade(r.box(0, 0, 12, 0.72), "#8a8070", 0.7)
    r.shade((1 - op.ramp(r.Y, 0.0, 0.3)), "#4a4020", 0.6)
    p["concrete"] = r = ot.flat(s, "concrete", "#a39f94", 0.14)
    p["step"] = ot.flat(s, "step stone", "#c2bbaa", 0.14)
    p["bronze"] = ot.flat(s, "bronze", "#6a5836", 0.14)
    p["door"] = r = ot.block(s, "oak door", 1.2, 2.8, 48)
    r.fill(OAK)
    r.mottle(0.1, 1.2, 0.14)
    for y in (0.2, 1.05, 1.9):
        r.raised(0.15, y, 1.05, y + 0.72, 0.05, sunk=True)
    r.fill("#c8a23f", r.oval(0.98, 1.0, 0.05, 0.05))
    p["notice"] = r = ot.block(s, "notice board", 2.06, 1.24, 80)
    r.fill(LIGHT)
    r.fill("#3a2a1c", r.box(0.1, 0.1, 1.96, 1.14))
    r.fill("#f0eadc", r.box(0.16, 0.16, 1.9, 1.08))
    r.fill("#c8a23f", r.box(0.95, 0.88, 1.11, 0.94))
    r.fill("#c8a23f", r.box(1.01, 0.8, 1.05, 1.02))

    for name, zs, u in (("in west", WZS_W, lambda z: (S - T) - z), ("in east", WZS_E, lambda z: z - (N + T))):
        p[name] = r = ot.block(s, name, L - 2 * T, EAVE - F, 26)
        r.fill("#ded5c0")
        r.mottle(1.8, 1.4, 0.06)
        for z in zs:
            stained(r, u(z) - 1.05, u(z) + 1.05, 1.5, 5.3, inside=True)
            r.light(r.oval(u(z), 0.6, 1.6, 1.0, 0.9), "#e8c060", 0.25)
        r.fill(PEW, r.box(0, 0, L, 1.2))
        for k in range(48):
            r.shade(r.box(0.46 * k, 0, 0.46 * k + 0.03, 1.2), "#20100a", 0.55)
        r.fill("#3a2416", r.box(0, 1.2, L, 1.32))
        ot.under(r, 0.5, 0.9)
    p["in end"] = r = ot.block(s, "in entrance end", WIDE - 2 * T, EAVE - F + RISE, 22)
    r.fill("#ded5c0")
    r.mottle(1.8, 1.4, 0.06)
    cx = (E - T) - DX                                                             # seen from the north: left is east
    r.fill("#31608a", r.oval(cx, 8.2 - F, 1.95, 1.95))
    r.fill("#c0444a", r.oval(cx, 8.2 - F, 1.25, 1.25))
    r.fill("#f0d070", r.oval(cx, 8.2 - F, 0.55, 0.55))
    for k in range(8):
        a = k * math.pi / 4
        r.fill("#6a6054", r.line(cx, 8.2 - F, cx + 2 * math.cos(a), 8.2 - F + 2 * math.sin(a), 0.1))
    r.fill(PEW, r.box(0, 0, WIDE, 1.2))
    p["altar end"] = r = ot.block(s, "altar end", WIDE - 2 * T, EAVE - F + RISE, 28)
    r.fill("#ded5c0")
    r.mottle(1.8, 1.4, 0.06)
    for x, w, top in ((-2.6, 1.6, 6.2), (0.0, 2.0, 6.6), (2.6, 1.6, 6.2)):
        u = x - (W + T)
        stained(r, u - w / 2, u + w / 2, 2.4 - F, top - F, inside=True, gold=True)
    for ox in (-5.4, 5.4):                                                        # the organ pipes
        u = ox - (W + T)
        r.fill("#4a2e1a", r.box(u - 1.7, 0, u + 1.7, 2.9))
        for k in range(-4, 5):
            h = 2.6 - abs(k) * 0.16
            r.fill("#c8a23f", r.box(u + 0.32 * k - 0.1, 2.4, u + 0.32 * k + 0.1, 2.4 + h))
            r.light(r.box(u + 0.32 * k - 0.06, 2.4, u + 0.32 * k - 0.01, 2.4 + h), alpha=0.5)
            r.fill("#3a2410", r.box(u + 0.32 * k - 0.05, 2.75, u + 0.32 * k + 0.05, 2.85))
    r.fill(PEW, r.box(0, 0, WIDE, 1.2))
    p["organ"] = r = ot.block(s, "organ", 3.2, 3.6, 60)
    r.fill("#4a2e1a")
    r.mottle(0.6, 0.6, 0.1)
    r.raised(0.15, 0.15, 3.05, 0.9, 0.06, sunk=True)
    for k in range(-4, 5):
        x, h = 1.6 + 0.32 * k, 2.4 - abs(k) * 0.16
        r.fill("#c8a23f", r.box(x - 0.1, 1.05, x + 0.1, 1.05 + h))
        r.light(r.box(x - 0.06, 1.05, x - 0.01, 1.05 + h), alpha=0.5)
        r.fill("#3a2410", r.box(x - 0.05, 1.4, x + 0.05, 1.5))
    p["ceiling"] = r = ot.block(s, "nave ceiling", L - 2 * T, 11.4, 16)
    r.fill("#8c6840")
    r.mottle(3.0, 0.4, 0.12)
    for k in range(int(11.4 / 0.4)):
        r.shade(r.box(0, 0.4 * k, L, 0.4 * k + 0.03), "#3a2414", 0.6)
    for k in range(6):
        r.fill("#4a2e1a", r.box(1.0 + 4.0 * k, 0, 1.35 + 4.0 * k, 11.4))
    p["floor"] = r = ot.block(s, "nave floor", WIDE - 2 * T, L - 2 * T, 18)
    r.fill("#8a6c48")
    r.mottle(0.2, 2.0, 0.1)
    for k in range(int((WIDE - 2 * T) / 0.3)):
        r.shade(r.box(0.3 * k, 0, 0.3 * k + 0.02, L), "#3a2414", 0.55)
    mid = -(W + T)
    r.fill("#8f3234", r.box(mid - 1.2, 1.2, mid + 1.2, L - 1.0))
    r.fill("#c9a24a", r.box(mid - 1.05, 1.2, mid - 0.95, L - 1.0))
    r.fill("#c9a24a", r.box(mid + 0.95, 1.2, mid + 1.05, L - 1.0))
    p["pew"] = r = ot.flat(s, "pew", PEW, 0.16)
    p["altar"] = r = ot.block(s, "altar cloth", 3.0, 1.08, 60)
    r.fill("#efe8d6")
    r.fill("#8f3234", r.box(1.1, 0.2, 1.9, 1.08))
    r.fill("#c9a24a", r.box(1.44, 0.45, 1.56, 0.95))
    r.fill("#c9a24a", r.box(1.3, 0.72, 1.7, 0.82))
    for x in (0.4, 2.6):                                                          # fresh flowers
        r.fill("#4a7a3a", r.oval(x, 0.9, 0.2, 0.16))
        for dx, dy in ((-0.08, 0.05), (0.09, 0.02), (0.0, 0.11)):
            r.fill("#e8c0d0", r.oval(x + dx, 0.9 + dy, 0.055, 0.055))
    return p


def gable_tri(t, r, z, south, x0, x1, y0, apex, v0):
    """The triangle over a wall; v0: the height on the piece that is y0."""
    xm = (x0 + x1) / 2
    wide = x1 - x0
    if south:
        sh.shape(t, r, [(x0, y0, z), (x1, y0, z), (xm, apex, z)], [(0, v0), (wide, v0), (wide / 2, v0 + apex - y0)])
    else:
        sh.shape(t, r, [(x1, y0, z), (x0, y0, z), (xm, apex, z)], [(0, v0), (wide, v0), (wide / 2, v0 + apex - y0)])


def holed(t, way, at, a0, a1, y0, y1, r, holes, u0):
    """A wall with doorways, showing piece r as one picture: u0(a) is where along r a point a lies, y0 its foot."""
    from oc_game import wall_pieces
    for p0, p1, q0, q1 in wall_pieces(a0, a1, y0, y1, holes):
        if way == "south":
            pts = [(p0, q0, at), (p1, q0, at), (p1, q1, at), (p0, q1, at)]
            ends = (p0, p1, p1, p0)
        elif way == "north":
            pts = [(p1, q0, at), (p0, q0, at), (p0, q1, at), (p1, q1, at)]
            ends = (p1, p0, p0, p1)
        elif way == "east":
            pts = [(at, q0, p1), (at, q0, p0), (at, q1, p0), (at, q1, p1)]
            ends = (p1, p0, p0, p1)
        else:
            pts = [(at, q0, p0), (at, q0, p1), (at, q1, p1), (at, q1, p0)]
            ends = (p0, p1, p1, p0)
        sh.shape(t, r, pts, [(u0(a), q[1] - y0) for a, q in zip(ends, pts)])


def roof(t, p, far):
    top, tip = EAVE + RISE + 0.24, EAVE - RISE * 0.055 + 0.24
    for x in (10.55, -10.55):
        pts = [(x, tip, S + 0.48), (x, tip, N - 0.48), (0, top, N - 0.48), (0, top, S + 0.48)]
        if x < 0:
            pts = [pts[1], pts[0], pts[3], pts[2]]
        sh.shape(t, p["roof"], pts, [(0, 0), (23.96, 0), (23.96, 12), (0, 12)])
        if not far:
            a, b = (x, tip, S + 0.48), (0, top, S + 0.48)
            q = [(a[0], tip - 0.3, a[2]), (0, top - 0.3, b[2]), b, a]
            if x > 0:
                q = [q[1], q[0], q[3], q[2]]
            sh.shape(t, p["trim"], q, [(0, 0), (8, 0), (8, 0.5), (0, 0.5)])


def tower(t, p, far):
    a, b, c, d = TX - TW / 2, TX + TW / 2, TZ - TW / 2, TZ + TW / 2
    for way, at, lo, hi in (("south", d, a, b), ("north", c, a, b), ("east", b, c, d), ("west", a, c, d)):
        t.face(way, lo, hi, 0, 22.8, at, p["tower"], whole=True)
    for sx in (-1, 1):
        for sz in (-1, 1):
            t.box((TX + sx * 2.8, 23.4, TZ + sz * 2.8), (1.1, 1.2, 1.1), p["cap"], sides="SNEW" if far else "SNEWU")
            if not far:
                t.box((TX + sx * 2.98, 11.4, TZ + sz * 2.98), (0.84, 22.8, 0.84), p["dark"], sides="SNEWU")
    t.flat_up(a, b, c, d, 22.85, p["copper"], whole=True)
    if far:
        return
    for off in (-1.45, 0.0, 1.45):
        for x, z, w, dp in ((TX + off, d - 0.18, 0.82, 0.42), (TX + off, c + 0.18, 0.82, 0.42), (b - 0.18, TZ + off, 0.42, 0.82), (a + 0.18, TZ + off, 0.42, 0.82)):
            t.box((x, 23.35, z), (w, 1.1, dp), p["cap"], sides="SNEWU")
    for y in (7.4, 15.2, 22.4):
        for way, at, lo, hi in (("south", d + 0.23, a - 0.23, b + 0.23), ("north", c - 0.23, a - 0.23, b + 0.23), ("east", b + 0.23, c - 0.23, d + 0.23), ("west", a - 0.23, c - 0.23, d + 0.23)):
            t.face(way, lo, hi, y - 0.15, y + 0.15, at, p["trim"], ground=False)


def rail(t, p, a, b, h=0.91):
    """A bronze handrail from a to b (feet): two rails and posts."""
    for y, w in ((h, 0.05), (h * 0.5, 0.04)):
        p0, p1 = (a[0], a[1] + y, a[2]), (b[0], b[1] + y, b[2])
        if abs(a[0] - b[0]) > abs(a[2] - b[2]):
            for z, flip in ((a[2] + w / 2, False), (a[2] - w / 2, True)):
                q = [(p0[0], p0[1] - w, z), (p1[0], p1[1] - w, z), (p1[0], p1[1], z), (p0[0], p0[1], z)]
                if (p1[0] < p0[0]) != flip:
                    q = [q[1], q[0], q[3], q[2]]
                sh.shape(t, p["bronze"], q, [(0, 0), (0.9, 0), (0.9, 0.7), (0, 0.7)])
        else:
            for x, flip in ((a[0] + w / 2, False), (a[0] - w / 2, True)):
                q = [(x, p0[1] - w, p0[2]), (x, p1[1] - w, p1[2]), (x, p1[1], p1[2]), (x, p0[1], p0[2])]
                if (p1[2] > p0[2]) != flip:
                    q = [q[1], q[0], q[3], q[2]]
                sh.shape(t, p["bronze"], q, [(0, 0), (0.9, 0), (0.9, 0.7), (0, 0.7)])
    n = max(2, int(round(math.hypot(b[0] - a[0], b[2] - a[2]) / 2.0)) + 1)
    for i in range(n):
        k = i / (n - 1)
        t.box((a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k + h / 2, a[2] + (b[2] - a[2]) * k), (0.06, h, 0.06), p["bronze"], sides="SNEW")


def outside(t, p, far):
    u_w = lambda z: z - N
    holed(t, "west", W, N, S, 0.0, EAVE, p["west"], [] if far else [SIDE], u_w)
    t.face("east", N, S, 0, EAVE, E, p["east"], whole=True)
    holed(t, "south", S, W, E, 0.0, EAVE, p["front"], [] if far else [(DX, DW, F, F + DH)], lambda x: x - W)
    gable_tri(t, p["front"], S, True, W, E, EAVE, EAVE + RISE, EAVE)
    holed(t, "north", N, W, E, 0.0, EAVE, p["back"], [], lambda x: E - x)
    gable_tri(t, p["back"], N, False, W, E, EAVE, EAVE + RISE, EAVE)
    roof(t, p, far)
    tower(t, p, far)
    t.box((DX, F + DH + 0.42, S + 0.72), (5.6, 0.62, 1.56), p["trim"], sides="SEW" if far else "SEWUD")
    for x in (DX - 2.45, DX + 2.45):
        t.box((x, F + (DH + 0.12) / 2, S + 1.25), (0.56, DH + 0.12, 0.56), p["step"], sides="SE" if far else "SNEW")
    if far:
        return
    for way, at, a, b in (("west", W - 0.26, N - 0.26, S + 0.26), ("east", E + 0.26, N - 0.26, S + 0.26), ("north", N - 0.26, W - 0.26, E + 0.26),
                          ("south", S + 0.26, W - 0.26, E + 0.26)):
        t.face(way, a, b, 0, F + 0.02, at, p["plinth"])
    for a, b, c, d in ((W - 0.26, E + 0.26, S, S + 0.26), (W - 0.26, E + 0.26, N - 0.26, N), (W - 0.26, W, N, S), (E, E + 0.26, N, S)):
        t.flat_up(a, b, c, d, F + 0.02, p["step"], whole=True)
    for z in (-11.8, -7.4, -2.7, 1.6, 5.2):
        for x, side in ((W - 0.28, "W"), (E + 0.28, "E")):
            t.box((x, 3.45, z), (0.56, 7.4, 0.82), p["dark"], sides="SN" + side)
            t.box((x + (-0.04 if side == "W" else 0.04), EAVE - 0.24, z), (0.64, 0.22, 0.92), p["step"], sides="SNU" + side)
    # the steps and their rails
    t.box((DX, F / 2, S + 0.875), (5.6, F, 1.75), p["step"], sides="SEWU")
    for k in range(3):
        y = F - (k + 1) * 0.18
        t.box((DX, y / 2, S + 1.75 + (k + 0.5) * 0.36), (4.16, y, 0.38), p["step"], sides="SEWU")
    for x in (DX - 2.0, DX + 2.0):
        rail(t, p, (x, F, S + 0.2), (x, F, S + 1.75))
        rail(t, p, (x, F, S + 1.75), (x, 0.18, S + 2.84))
    # the ramp to the west door
    t.box((W - 1.15, F / 2, 6.8), (2.3, F, 2.4), p["concrete"], sides="SNWU")
    x0, x1, z0, z1 = W - 2.25, W - 0.85, -3.04, 5.6
    sh.shape(t, p["concrete"], [(x0, 0.02, z0), (x0, F, z1), (x1, F, z1), (x1, 0.02, z0)], [(0, 0), (0, 0.7), (0.9, 0.7), (0.9, 0)])
    sh.shape(t, p["concrete"], [(x0, -0.15, z0), (x0, -0.15, z1), (x0, F, z1), (x0, 0.02, z0)], [(0, 0), (0.9, 0), (0.9, 0.7), (0, 0.7)])
    sh.shape(t, p["concrete"], [(x1, -0.15, z1), (x1, -0.15, z0), (x1, 0.02, z0), (x1, F, z1)], [(0, 0), (0.9, 0), (0.9, 0.7), (0, 0.7)])
    t.flat_up(x0, x1, z0 - 1.5, z0, 0.02, p["concrete"], whole=True)
    rail(t, p, (x0 + 0.08, 0.02, z0), (x0 + 0.08, F, z1))
    rail(t, p, (x1 - 0.08, 0.02, z0), (x1 - 0.08, F, z1))
    rail(t, p, (x1 - 0.08, F, z1), (W - 0.04, F, z1))
    rail(t, p, (x0 + 0.08, F, z1), (x0 + 0.08, F, 7.94))
    rail(t, p, (x0 + 0.08, F, 7.94), (W - 0.04, F, 7.94))
    # the notice board by the walk
    t.box((-7.6, 0.45, 12.1), (2.2, 0.9, 0.46), p["dark"], sides="SNEWU")
    t.box((-7.6, 1.54, 12.1), (2.06, 1.24, 0.24), p["notice"], sides="SNEW", per={"N": p["step"], "E": p["step"], "W": p["step"]})
    t.box((-7.6, 2.24, 12.1), (2.28, 0.16, 0.36), p["step"], sides="SNEWU")
    # the reveals of the two doorways
    for way, x in (("east", DX - DW / 2), ("west", DX + DW / 2)):
        t.face(way, S - T, S, F, F + DH, x, p["step"], whole=True)
    t.flat_up(DX - DW / 2, DX + DW / 2, S - T, S, F + DH, p["step"], down=True, whole=True)
    for way, z in (("south", SIDE[0] - 0.8), ("north", SIDE[0] + 0.8)):
        t.face(way, W, W + T, F, SIDE[3], z, p["step"], whole=True)
    t.flat_up(W, W + T, SIDE[0] - 0.8, SIDE[0] + 0.8, SIDE[3], p["step"], down=True, whole=True)


def inside(t, p):
    a, b, c, d = W + T, E - T, N + T, S - T
    t.flat_up(a, b, c, d, FL, p["floor"], whole=True)
    t.flat_up(DX - DW / 2, DX + DW / 2, d, S, FL, p["step"], whole=True)
    t.flat_up(a - T, a, SIDE[0] - 0.8, SIDE[0] + 0.8, FL, p["step"], whole=True)
    holed(t, "east", a, c, d, F, EAVE, p["in west"], [SIDE], lambda z: d - z)
    holed(t, "west", b, c, d, F, EAVE, p["in east"], [], lambda z: z - c)
    holed(t, "north", d, a, b, F, EAVE, p["in end"], [(DX, DW, F, F + DH)], lambda x: b - x)
    gable_tri(t, p["in end"], d, False, a, b, EAVE, EAVE + RISE - 0.3, EAVE - F)
    holed(t, "south", c, a, b, F, EAVE, p["altar end"], [], lambda x: x - a)
    gable_tri(t, p["altar end"], c, True, a, b, EAVE, EAVE + RISE - 0.3, EAVE - F)
    top = EAVE + RISE - 0.3
    for x in (a, b):                                                              # the boarded underside of the roof
        pts = [(x, EAVE, c), (x, EAVE, d), (0, top, d), (0, top, c)]
        if x > 0:
            pts = [pts[1], pts[0], pts[3], pts[2]]
        sh.shape(t, p["ceiling"], pts, [(0, 0), (22.04, 0), (22.04, 11.4), (0, 11.4)], 0.75)
    for z in (-9.6, -4.8, 0.0, 4.8):
        t.box((0, EAVE - 0.16, z), (20 - 2 * T, 0.32, 0.3), p["pew"], sides="SND")
    for row in range(7):
        z = -6.4 + row * 1.85
        for x, w in ((-8.1, 1.9), (-3.65, 4.3), (3.65, 4.3), (8.1, 1.9)):
            t.box((x, F + 0.45, z), (w, 0.08, 0.48), p["pew"], sides="SNU")
            t.box((x, F + 0.86, z + 0.22), (w, 0.48, 0.08), p["pew"], sides="SNEWU")
            t.face("south", x - w / 2, x + w / 2, FL, F + 0.41, z - 0.18, p["pew"], whole=True, light=0.45)
    ch = F + 0.54
    t.box((0, F + 0.27, -10.7), (20 - 2 * T, 0.54, 4.2), p["pew"], sides="SU", per={"U": p["pew"]})
    for k in range(2):
        y = 0.18 * (2 - k)
        t.box((0, F + y / 2, -8.4 + k * 0.36), (6.0, y, 0.38), p["step"], sides="SEWU")
    t.box((0, ch + 0.54, -11.1), (3.0, 1.08, 1.1), p["altar"], sides="SNEWU", per={"E": p["step"], "W": p["step"], "U": p["step"], "N": p["step"]})
    t.box((3.6, ch + 0.6, -9.5), (1.1, 1.2, 1.1), p["pew"], sides="SNEWU")
    for x in (-5.4, 5.4):
        t.box((x, ch + 1.8, -12.0), (3.2, 3.6, 0.6), p["organ"], sides="SEWU", per={"E": p["pew"], "W": p["pew"], "U": p["pew"]})
    for side, z in ((-1, d - 0.6), (1, d - 0.6)):
        t.box((DX + side * (DW / 2 - 0.08), F + DH / 2, z), (0.1, DH - 0.1, 1.18), p["door"], sides="EWSNU")


def model(t, p, st, far):
    outside(t, p, far)
    if far:
        return
    t.inside()
    inside(t, p)


ot.build(__file__, "oxgate_church_stone", {"": {"seed": 107}}, paint, model,
         "Oxgate's limestone church, painted: stained glass and a rose window, a 24 m battlemented tower with a stopped clock, "
         "the portico, steps and west ramp with their rails, a blank notice board, and the walkable nave with pews, altar and "
         "organ pipes.")
