"""The painted nursing home: today's `oxgate_nursing_home` (72.0 x 46.0 m, two two-storey resident wings round a
walkable day room, verandas north and south, hipped roofs to 11.2 m) drawn the painted way.

People live here. The upstairs curtains are whatever each room brought from home: lace, a drape, a blind that
sticks, a cat, a lamp left on. One shutter has been replaced with the wrong green and one hangs by a hinge. The roof
has been patched twice and has moss on the north side. Staff smoke by the north door. Inside, the day room has the
hearth, the piano, two sofa corners, four card tables and the nurse's desk that today's has, where today's has them.
The porch sign boards stay blank. Same doorways, floor and solid shape as today's.

Run with:  python3 art/build.py oxgate_nursing_home_painted
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.path.insert(0, HERE)
import numpy as np
import oc_house as oh
import oc_painter as op
from kit_motor_court_painted import slope, wall
from oc_painter import NIGHT, SOOT, STAIN, Sheet, Skin, mix, ramp
from oxgate_hospital_painted import smokers

W, E, N, S, T = -36.0, 36.0, -23.0, 23.0, 0.34
WW, WE, DN, DS = -18.0, 18.0, -17.0, 17.0
Y0, F2, EAVE, RIDGE = 0.04, 4.00, 7.80, 11.20
FL, CEIL = 0.064, F2 - 0.15
BRICKC, CREAM, TRIM, SHUTTER, ROOFC = "#a86b58", "#ece6d8", "#f4f0e6", "#425c4b", "#57504a"
SOFA, WOOD, OAK, SAGE = "#8d5a45", "#6e482c", "#b48d63", "#6f7d6e"
ST = dict(trim=TRIM, sash="#e9e4d6", cloth="#e7ddc4")

HANGS = ("lace", "drape", "blind", "none", "roller", "lace", "blind:0.6", "drape")
LIFE = ((), ("plant",), (), ("lamp",), (), ("cat",), (), ())


def bricks(r, foot=True):
    op.brick(r, BRICKC, course=0.20, length=0.5)
    if foot:
        r.shade((1 - ramp(r.Y, 0.0, 1.0)) * (0.4 + 0.6 * r.noise(0.6, 0.3)), SOOT, 0.55)
    r.fill(TRIM, r.box(0, 7.30, r.mw, r.mh))                                 # the frieze board under the eaves
    r.shade(r.box(0, 7.18, r.mw, 7.30), SOOT, 0.45)


def house_window(r, cx, y0, n, shutters=True, wide=1.70, high=2.10, odd=None):
    """One resident's window, shutters and sill, its middle at cx."""
    x0 = cx - wide / 2
    if shutters:
        for side in (-1, 1):
            a = cx + side * (wide / 2 + 0.30) - 0.24
            col = "#6f9a6a" if odd == "green" and side == 1 else SHUTTER
            if odd == "hangs" and side == -1:
                m = r.poly([(a - 0.2, y0 - 0.2), (a + 0.26, y0 - 0.32), (a + 0.50, y0 + high - 0.3), (a + 0.04, y0 + high - 0.1)])
            else:
                m = r.box(a, y0, a + 0.48, y0 + high)
            r.shade(np.roll(m, 2, 1), NIGHT, 0.4)
            r.fill(col, m)
            r.shade(m * ((r.Y / 0.11) % 1 < 0.35), NIGHT, 0.4)
    q = r.cut(x0 - 0.13, y0 - 0.16, x0 + wide + 0.13, y0 + high + 0.18, "window %d" % n)
    oh.window(q, ST, HANGS[n % len(HANGS)], LIFE[(n * 3) % len(LIFE)], lights=2, glow=0.8 if n % 5 == 1 else 0.0)
    r.fill(mix(BRICKC, "#000000", 0.45), r.box(x0 - 0.2, y0 - 0.26, x0 + wide + 0.2, y0 - 0.16), 0.6)
    r.drip(x0 + 0.1, y0 - 0.26, 0.7, 0.14, STAIN, 0.3)


def picture_window(r, cx, wide=7.60):
    x0, x1, y0, y1 = cx - wide / 2, cx + wide / 2, 0.45 - Y0, 3.20 - Y0
    r.fill(TRIM, r.box(x0 - 0.14, y0 - 0.12, x1 + 0.14, y1 + 0.16))
    for i in range(3):
        a = x0 + i * wide / 3
        op.pane(r, a + 0.07, y0 + 0.06, a + wide / 3 - 0.07, y1 - 0.06, seed_x=cx + i * 2.3, warm=0.4)
        r.fill("#d9a0a0" if i == 1 else "#e9d9a8", r.oval(a + 0.6, y0 + 0.45, 0.28, 0.3))     # flowers on the sill
        r.fill("#5d8a45", r.oval(a + 0.6, y0 + 0.2, 0.34, 0.18))


def paint(st, png):
    s = Sheet(1024, 1024, ss=3, seed=st["seed"])
    p = {}
    h = EAVE - Y0
    n = 0
    for key in ("end_s", "end_n"):                                           # a wing's south and north ends, 18 m
        r = p[key] = s.place(288, 124, 18.0, h, name="wing end " + key[-1])
        bricks(r)
        for y in (0.95, 4.65):
            for ox in (-5.0, 0.0, 5.0):
                house_window(r, 9.0 + ox, y - Y0, n, odd="hangs" if n == 4 else "green" if n == 9 else None)
                n += 1
    for key in ("long_a", "long_b"):                                         # a wing's long side, u = 23 - 0.34 either way
        r = p[key] = s.place(544, 93, 45.32, h, name="wing side " + key[-1])
        bricks(r)
        for y in (0.95, 4.65):
            for z in (-18.0, -12.0, -6.0, 0.0, 6.0, 12.0, 18.0):
                house_window(r, z + 22.66, y - Y0, n, odd="green" if n in (17, 30) else None)
                n += 1
        for x in (8.0, 31.0):
            r.fill("#8c9296", r.box(x, 0, x + 0.16, 7.3))                    # a downpipe
            r.shade(r.oval(x + 0.1, 0.1, 0.8, 0.5), "#3d4a30", 0.45)
    r = p["stub"] = s.place(80, 124, 6.0, h, name="courtyard side")
    bricks(r)
    r.fill("#8c9296", r.box(0.4, 0, 0.56, 7.3))

    for key, north in (("day_s", False), ("day_n", True)):                   # u = x + 18
        r = p[key] = s.place(432, 94, 36.0, h, name="day room front " + key[-1])
        bricks(r)
        for x in (-10.5, 10.5):
            picture_window(r, 18.0 + x)
        r.fill(TRIM, r.box(16.55, 0, 19.45, 3.40))
        op.pane(r, 16.75, 2.62 - Y0, 19.25, 3.30 - Y0, warm=0.6)
        for x in (-12.5, -7.5, -2.5, 2.5, 7.5, 12.5):
            house_window(r, 18.0 + x, 4.65 - Y0, n, shutters=abs(x) != 2.5)
            n += 1
        if north:
            smokers(r, 20.2)

    r = p["shingle"] = s.place(192, 96, 16.0, 8.0, name="shingles")
    oh.roofing(r, ROOFC, row=0.3, tab=0.5, mend=2, moss=0.3)
    r = p["shingle_n"] = s.place(192, 96, 16.0, 8.0, name="shingles, north")
    oh.roofing(r, ROOFC, row=0.3, tab=0.5, mend=1, moss=1.0)
    r = p["deck"] = s.place(96, 96, 12.0, 12.0, name="roof deck")
    op.tar(r, 3.0)
    for x, y in ((3.0, 3.0), (8.0, 7.0)):
        r.fill("#9aa0a4", r.box(x, y, x + 1.2, y + 1.2))
        r.shade(r.box(x + 0.15, y + 0.15, x + 1.05, y + 1.05), NIGHT, 0.45)

    r = p["gable"] = s.place(160, 24, 13.0, 1.65, name="porch gable")
    r.fill(CREAM)
    r.shade((r.Y / 0.18) % 1 < 0.14, SOOT, 0.35)
    r.mottle(0.6, 0.3, 0.06)
    r = p["cornice"] = s.place(256, 8, 24.0, 0.24, name="cornice")
    r.fill(TRIM)
    r.shade(r.box(0, 0, 24.0, 0.07), SOOT, 0.45)
    r.shade(r.noise(1.5, 0.2) ** 2, STAIN, 0.3)
    p.update(oh.swatches(s, dict(trim=TRIM, brick=BRICKC, sign="#f6f2e6", concrete="#96948d", sofa=SOFA, wood=WOOD,
                                 carpet=SAGE, soffit="#ded8ca")))

    # ---------------- indoors
    h = CEIL - Y0

    def room_wall(key, name, px, mw, hang=()):
        r = p[key] = s.place(*px, mw, h, name=name)
        oh.papered(r, "#e4d7b8", stripe="#dccda9", dado="#8a6a4a", hang=hang)
        return r
    # north and south walls, seen from indoors
    for key, turn in (("in_s", True), ("in_n", False)):                      # u = 18 - x looking south, x + 18 looking north
        r = room_wall(key, "day room " + key[-1] + " wall", (432, 46), 36.0)
        for x in (-10.5, 10.5):
            u = 18.0 - x if turn else 18.0 + x
            r.fill("#e9e4d6", r.box(u - 3.95, 0.3, u + 3.95, 3.3))
            r.fill("#cfdcd8", r.box(u - 3.8, 0.41, u + 3.8, 3.16))
            r.fill("#93a878", r.box(u - 3.8, 0.41, u + 3.8, 1.3) * (0.7 + 0.3 * r.noise(0.6, 0.4)))
            for i in range(4):
                r.fill("#e9e4d6", r.box(u - 3.85 + i * 2.53, 0.41, u - 3.73 + i * 2.53, 3.16))
            oh.cloth(r, u - 4.2, 0.35, u - 3.4, 3.4, "flowers")
            oh.cloth(r, u + 3.4, 0.35, u + 4.2, 3.4, "flowers")
        r.fill("#e9e4d6", r.box(16.55, 0, 19.45, 3.40))
        r.fill("#cfdcd8", r.box(16.75, 2.58, 19.25, 3.26))
    # the two ends, each with a shut double door into its wing
    for key, hang in (("in_w", (("landscape", 8.0, 2.3), ("family", 12.5, 2.2), ("clock", 24.2, 3.0), ("family", 29.0, 2.1))),
                      ("in_e", (("mirror", 6.0, 2.0), ("landscape", 12.0, 2.3), ("clock", 19.5, 3.0)))):
        r = room_wall(key, "day room " + key[-1] + " end", (400, 46), 33.32, hang)
        u = 16.66
        r.fill("#e9e4d6", r.box(u - 1.12, 0, u + 1.12, 2.52))
        r.fill("#523725", r.box(u - 1.0, 0, u + 1.0, 2.40))
        r.fill("#2a1a10", r.box(u - 0.02, 0, u + 0.02, 2.40))
        for d in (-0.5, 0.5):
            r.fill("#cfdcd8", r.box(u + d - 0.2, 1.4, u + d + 0.2, 2.1))
        if key == "in_e":                                                    # the noticeboard behind the desk
            r.fill("#8a5d38", r.box(21.5, 1.3, 24.5, 2.6))
            for i in range(9):
                x, y = 21.65 + (i % 5) * 0.55, 1.45 + (i // 5) * 0.55
                r.fill(("#f3ead6", "#e8c53a", "#a9c4c0", "#e8b4a8")[i % 4], r.box(x, y, x + 0.42, y + 0.45))
    r = p["floor"] = s.place(160, 128, 9.0, 7.2, name="oak floor")
    oh.planks(r, OAK, 0.3, worn=0.7)
    r = p["ceil"] = s.place(96, 96, 10.0, 10.0, name="ceiling")
    op.plaster(r, "#f2ede3")
    r.fill("#c9c2ae", r.box(3.8, 3.8, 6.2, 6.2))
    r.fill("#fff2cf", r.box(4.0, 4.0, 6.0, 6.0))
    r = p["rug"] = s.place(72, 64, 6.2, 5.4, name="rug")
    r.fill(SAGE)
    r.fill("#c9b58a", r.box(0.3, 0.3, 5.9, 5.1) - r.box(0.5, 0.5, 5.7, 4.9))
    r.mottle(0.5, 0.5, 0.1)
    r = p["hearth"] = s.place(64, 64, 3.8, h, name="hearth")
    op.brick(r, "#9a5b47", course=0.2, length=0.45)
    r.fill("#2a2220", r.box(1.0, 0.1, 2.8, 1.15))
    r.fill("#e8873a", r.oval(1.9, 0.35, 0.5, 0.28))
    r.fill("#f7cf5a", r.oval(1.9, 0.30, 0.25, 0.17))
    r.shade(r.oval(1.9, 1.5, 0.8, 0.6), SOOT, 0.55)
    for i, c in enumerate(("#3c2616", "#d9cdb4", "#a5512f", "#3c2616")):
        r.fill(c, r.box(0.5 + i * 0.8, 1.55, 0.85 + i * 0.8, 1.95))
    r = p["piano"] = s.place(48, 40, 1.65, 1.36, name="piano")
    r.fill("#4a2d1c")
    r.fill("#f3ead6", r.box(0.08, 0.70, 1.57, 0.84))
    for i in range(20):
        r.fill("#1a1410", r.box(0.11 + i * 0.072, 0.75, 0.14 + i * 0.072, 0.84))
    r.fill("#e9e4d6", r.box(0.55, 0.92, 1.1, 1.2))                           # somebody's sheet music
    r = p["desk"] = s.place(64, 20, 4.2, 1.0, name="nurse desk")
    oh.planks(r, WOOD, 0.33)
    r = p["cards"] = s.place(24, 24, 1.45, 1.45, name="card table")
    r.fill("#3d6b47")
    r.fill(WOOD, r.box(0, 0, 1.45, 1.45) - r.box(0.1, 0.1, 1.35, 1.35))
    for i, (x, y) in enumerate(((0.35, 0.4), (0.55, 0.45), (0.9, 0.8), (0.75, 1.0), (1.0, 0.35))):
        r.fill("#f3ead6", r.box(x, y, x + 0.14, y + 0.2))
        r.fill("#c9473a" if i % 2 else "#1f2428", r.oval(x + 0.07, y + 0.1, 0.03, 0.035))
    r = p["leaf"] = s.place(24, 64, 1.08, 2.42, name="door leaf")
    r.fill("#523725")
    op.pane(r, 0.16, 0.9, 0.92, 2.2, lights=False)
    r.fill("#c9a54a", r.box(0.2, 1.0, 0.9, 1.07))
    s.save(png)
    return s, p


def roof(k, p, x0, x1, z0, z1, ridge, ins, far):
    """A hipped roof cut off flat, as today's: eaves at 8.12, the flat top at `ridge`."""
    y, cx, cz = EAVE + 0.32, (x0 + x1) / 2, (z0 + z1) / 2
    wt, lt = (x1 - x0) / 2 - ins, (z1 - z0) / 2 - ins
    a, b, c, d = (cx - wt, ridge, cz - lt), (cx + wt, ridge, cz - lt), (cx + wt, ridge, cz + lt), (cx - wt, ridge, cz + lt)
    n = lambda m: 1 if far else max(1, round(m / 14.0))
    slope(k, p["shingle"], [(x0, y, z1), (x1, y, z1), c, d], n(x1 - x0))
    slope(k, p["shingle_n"], [(x1, y, z0), (x0, y, z0), a, b], n(x1 - x0))
    slope(k, p["shingle"], [(x1, y, z1), (x1, y, z0), b, c], n(z1 - z0))
    slope(k, p["shingle"], [(x0, y, z0), (x0, y, z1), d, a], n(z1 - z0))
    k.up(cx - wt, cx + wt, cz - lt, cz + lt, ridge, p["deck"].uv())


def porch(k, p, sgn, far):
    """The veranda before a day room door: four columns, a flat ceiling, a gable with a blank board."""
    zf = DS * sgn
    out = zf + sgn * 3.60
    za, zb = sorted((zf, out))
    front, back = ("south", "north") if sgn > 0 else ("north", "south")
    trim, ct = p["trim"].uv(), p["concrete"].uv()
    for x in (-6.0, -2.4, 2.4, 6.0):
        z = out - sgn * 0.24
        k.box(x - 0.17, x + 0.17, Y0, 3.80, z - 0.17, z + 0.17, trim, ("S" if sgn > 0 else "N") if far else "SNEW")
        if not far:
            k.box(x - 0.24, x + 0.24, Y0, 0.72, z - 0.24, z + 0.24, p["brick"].uv(), "SNEWU")
    k.box(-6.5, 6.5, 3.80, 4.04, za, zb, trim, ("S" if sgn > 0 else "N") if far else (("S" if sgn > 0 else "N") + "EW"))
    if not far:
        k.down(-6.5, 6.5, za, zb, 3.80, p["soffit"].uv())
    top = 5.69
    u0, v0, u1, v1 = p["gable"].uv()
    a, b = (-6.5, 4.04), (6.5, 4.04)
    if sgn < 0:
        a, b = (6.5, 4.04), (-6.5, 4.04)
    k.quad_uv([(a[0], a[1], out), (b[0], b[1], out), (0.0, top, out), (0.0, top, out)], [(u0, v0), (u1, v0), ((u0 + u1) / 2, v1), ((u0 + u1) / 2, v1)])
    sh = p["shingle"]
    slope(k, sh, [(6.5, 4.04, zb), (6.5, 4.04, za), (0.0, top, za), (0.0, top, zb)], 1)
    slope(k, sh, [(-6.5, 4.04, za), (-6.5, 4.04, zb), (0.0, top, zb), (0.0, top, za)], 1)
    zs = sorted((out - sgn * 0.01, out + sgn * 0.11))
    k.box(-2.6, 2.6, 4.12, 4.76, zs[0], zs[1], p["sign"].uv(), ("S" if sgn > 0 else "N") + ("" if far else "EWUD"))


def model(s, p, st, far, hits):
    k = Skin(s)
    cn = p["cornice"].uv()
    door = [] if far else [(0.0, 2.6, Y0, Y0 + 2.50)]
    # ---------------- the two wings
    for sx in (-1, 1):
        x0, x1 = (W, WW) if sx < 0 else (WE, E)
        k.south(x0, x1, Y0, EAVE, S, p["end_s"].uv())
        k.north(x0, x1, Y0, EAVE, N, p["end_n"].uv())
        xo, xi = (W, WW - T) if sx < 0 else (E, WE + T)
        (k.west if sx < 0 else k.east)(N + T, S - T, Y0, EAVE, xo, p["long_a" if sx < 0 else "long_b"].uv())
        for y_ in ((N, N + T), (S - T, S)):                                  # the corners of the long side
            (k.west if sx < 0 else k.east)(y_[0], y_[1], Y0, EAVE, xo, p["brick"].uv())
        courtyard = WW if sx < 0 else WE
        for a, b in ((N, DN), (DS, S)):
            (k.east if sx < 0 else k.west)(a, b, Y0, EAVE, courtyard, p["stub"].uv())
        cx = (x0 + x1) / 2
        k.box(cx - 9.25, cx + 9.25, EAVE, EAVE + 0.24, N - 0.25, S + 0.25, cn, "SNEW" if far else "SNEWD")
        roof(k, p, x0 - 0.30, x1 + 0.30, N - 0.30, S + 0.30, RIDGE + 0.03, 5.20, far)
    # ---------------- the day room's two fronts and verandas
    wall(k, p["day_s"], "south", WW, WE, Y0, EAVE, DS, holes=door, low=0.74, high=0.96)
    wall(k, p["day_n"], "north", WW, WE, Y0, EAVE, DN, holes=door, low=0.74, high=0.96)
    for a, b, way in ((DS, DS + 0.25, "S"), (DN - 0.25, DN, "N")):
        k.box(-18.0, 18.0, EAVE, EAVE + 0.24, a, b, cn, way + ("" if far else "D"))
    roof(k, p, WW - 0.30, WE + 0.30, DN - 0.30, DS + 0.30, RIDGE - 0.27, 6.00, far)
    for sgn in (1, -1):
        porch(k, p, sgn, far)
    if far:
        oh.bake(k, strength=0.3, inset=2.0)
        return k
    # ---------------- at the foot
    ct = p["concrete"].uv()
    for sx in (-1, 1):
        x0, x1 = (W, WW) if sx < 0 else (WE, E)
        k.south(x0, x1, -0.45, Y0, S, ct)
        k.north(x0, x1, -0.45, Y0, N, ct)
        (k.west if sx < 0 else k.east)(N, S, -0.45, Y0, W if sx < 0 else E, ct)
        for a, b in ((N, -20.6), (20.6, S)):
            (k.east if sx < 0 else k.west)(a, b, -0.45, Y0, WW if sx < 0 else WE, ct)
    for a, b, way in ((DS, 20.6, "south"), (-20.6, DN, "north")):
        k.up(-18.0, 18.0, a, b, Y0, ct)
        getattr(k, way)(-18.0, 18.0, -0.45, Y0, b if way == "south" else a, ct)
    for zf, way in ((DS, "south"), (DN, "north")):
        oh.jambs(k, p["trim"].uv(), way, -1.3, 1.3, Y0, Y0 + 2.50, zf, T, sill=p["wood"].uv())

    # ---------------- the day room
    k.start_inside()
    x0, x1, zn, zs = WW, WE, DN + T, DS - T
    oh.floor(k, p["floor"], x0, x1, zn, zs, FL, big=12.0)
    oh.floor(k, p["ceil"], x0, x1, zn, zs, CEIL, big=12.0, down=True)
    wall(k, p["in_s"], "north", x0, x1, Y0, CEIL, zs, holes=door)
    wall(k, p["in_n"], "south", x0, x1, Y0, CEIL, zn, holes=door)
    wall(k, p["in_w"], "east", zn, zs, Y0, CEIL, x0)
    wall(k, p["in_e"], "west", zn, zs, Y0, CEIL, x1)
    for sgn in (1, -1):
        a, b = sorted((sgn * (DS - T - 0.02), sgn * (DS - T - 1.10)))
        for x in (-1.24, 1.24):
            oh.leaf(k, p["leaf"], "z", x, a, b, 0.05, 2.47, 0.03, a if sgn > 0 else b)

    wd, sf = p["wood"].uv(), p["sofa"].uv()
    # the hearth and its mantel, the piano
    k.box(-17.825, -16.875, Y0, CEIL, 5.60, 9.40, p["brick"].uv(), "SNE", uvs={"E": p["hearth"].uv()})
    k.box(-16.91, -16.59, Y0 + 1.37, Y0 + 1.53, 5.475, 9.525, wd, "SNEU")
    k.box(-17.51, -16.79, Y0, Y0 + 1.36, -9.325, -7.675, wd, "SNEU", uvs={"E": p["piano"].uv()})
    # two sofa corners
    for lz in (-7.5, 7.5):
        k.up(-13.3, -7.1, lz - 2.7, lz + 2.7, FL + 0.008, p["rug"].uv())
        for side in (-1, 1):
            z = lz + side * 1.65
            k.box(-11.4, -9.0, FL, Y0 + 0.45, z - 0.46, z + 0.46, sf, "SNEWU")
            a, b = sorted((z + side * 0.46, z + side * 0.18))
            k.box(-11.4, -9.0, Y0 + 0.45, Y0 + 0.72, a, b, sf, "SNEWU")
        k.box(-10.925, -9.475, FL, Y0 + 0.51, lz - 0.425, lz + 0.425, wd, "SNEWU")
    # four card tables and their chairs
    for tz in (-10.5, -4.5, 4.5, 10.5):
        k.box(8.075, 9.525, Y0 + 0.70, Y0 + 0.78, tz - 0.725, tz + 0.725, wd, "SNEWUD", uvs={"U": p["cards"].uv()})
        k.box(8.72, 8.88, FL, Y0 + 0.70, tz - 0.08, tz + 0.08, wd, "SNEW")
        for ox, oz in ((-1.05, 0.0), (1.05, 0.0), (0.0, -1.05), (0.0, 1.05)):
            x, z = 8.8 + ox, tz + oz
            k.box(x - 0.33, x + 0.33, FL, Y0 + 0.46, z - 0.33, z + 0.33, sf, "SNEWU")
            # the back, on the side away from the table
            bx = (x + 0.19 * (1 if ox > 0 else -1), x + 0.33 * (1 if ox > 0 else -1)) if ox else (x - 0.33, x + 0.33)
            bz = (z + 0.19 * (1 if oz > 0 else -1), z + 0.33 * (1 if oz > 0 else -1)) if oz else (z - 0.33, z + 0.33)
            k.box(min(bx), max(bx), Y0 + 0.46, Y0 + 0.84, min(bz), max(bz), sf, "SNEWU")
    # the nurse's desk
    k.box(14.225, 15.375, FL, Y0 + 1.00, 4.40, 8.60, wd, "SNEW", uvs={"W": p["desk"].uv()})
    k.box(14.16, 15.44, Y0 + 1.00, Y0 + 1.06, 4.33, 8.67, p["trim"].uv(), "SNEWU")

    def inside(q):
        if WW - 0.02 < q[0] < WE + 0.02 and DN + T - 0.02 < q[2] < DS - T + 0.02 and 0.0 < q[1] < CEIL + 0.01:
            return 0.96
        return None
    oh.bake(k, strength=0.4, inset=1.5, inside=inside)
    return k


if __name__ == "__main__":
    oh.houses(__file__, "oxgate_nursing_home", {"": dict(seed=4403)}, paint, model, "The painted nursing home.")
