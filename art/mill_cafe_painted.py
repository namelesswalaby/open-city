"""Tolvermill village shift cafe across from the green, painted (`mill_cafe_painted` + `_far`).

Single painted-sheet material (`painted`, 1 image). Keeps the exact 7.0 x 8.0 m one-storey cream
clapboard & forest-green trim shell, shallow side-gable roof (ridge 4.35 m along X), rooftop
kitchen exhaust vent, bracketed front metal porch canopy, open front door (0, 1.56 x 2.35 m) and
rear service door (2.45, 1.05 x 2.25 m), walkable `inside` room (service counter with fruit-pie
case, register & twin coffee urns, kitchen partition with pass window & chalkboard menu, rear
cooking griddle & hood, two -X booths, +X window counter bar & 3 stools, 3 pendant lamps), and
exact solid collision shape of `mill_cafe`. Strictly American English & zero dairy.

Run with:  python3 art/build.py mill_cafe_painted
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.path.insert(0, HERE)

import numpy as np
import oc_house as oh
import oc_painter as op
import oc_painter_signs as sg
import oc_shape as sh
import oc_trade as ot
import oc_yard as yd

WX, WZ = 7.0, 8.0
W, E, N, S = -WX / 2, WX / 2, -WZ / 2, WZ / 2
T = 0.20
GF = 3.00
EAVES = 3.20
RISE = 1.15
Y_RIDGE = EAVES + RISE
ROOF_X = WX / 2 + 0.20
ROOF_Z = WZ / 2 + 0.25
Y_EAVE = Y_RIDGE - RISE * (ROOF_Z / (WZ / 2))
ROOF_THICK = 0.08

FRONT_DOOR = [(0.0, 1.56, 0.0, 2.35)]
BACK_DOOR = [(2.45, 1.05, 0.0, 2.25)]
PASS_HOLE = [(-0.25, 2.20, 1.02, 2.05)]
LIGHTS = ((0.0, 2.65, 1.65), (-0.15, 2.65, -1.15), (-0.50, 2.65, -3.05))


def paint_clapboards(r, corners=True):
    r.fill("#e6dbc1")
    r.mottle(1.4, 0.8, 0.07)
    y = 0.24
    while y < r.mh - 0.05:
        r.shade(r.box(0, y - 0.014, r.mw, y), "#6c5f48", 0.42)
        r.light(r.box(0, y, r.mw, y + 0.018), "#faf5e8", 0.24)
        y += 0.24
    if corners:
        r.fill("#486b58", r.box(0, 0, 0.16, r.mh) + r.box(r.mw - 0.16, 0, r.mw, r.mh))
    ot.foot(r, 0.26)
    ot.under(r, 0.34, 0.30)


def paint_win(r, cx, y0, y1, w, mullion=True):
    r.fill("#486b58", r.box(cx - w / 2 - 0.07, y0 - 0.06, cx + w / 2 + 0.07, y1 + 0.08))
    op.pane(r, cx - w / 2 + 0.04, y0 + 0.04, cx + w / 2 - 0.04, y1 - 0.04, seed_x=cx + y0, warm=0.68, lights=True)
    if mullion:
        r.fill("#486b58", r.box(cx - 0.025, y0 + 0.04, cx + 0.025, y1 - 0.04))


def paint(s, st):
    p = {}

    # Front wall (+Z, 7.0 x 3.20 m)
    r = p["front"] = s.place(420, 192, WX, EAVES, name="cafe front wall")
    paint_clapboards(r)
    for ux, tag in ((3.5 - 2.05, "HOT COFFEE"), (3.5 + 2.05, "OPEN 5 AM")):
        paint_win(r, ux, 0.80, 2.35, 1.80, mullion=True)
        r.fill("#f6efe0", r.box(ux - 0.44, 0.94, ux + 0.44, 1.24))
        r.fill("#314b3d", sg.write(r, tag, "gothic", ux, 1.04, sg.fitted(tag, "gothic", 0.78, 0.11)))
    # Front doorway casing & forest-green cafe signboard above canopy (y = 2.71..3.03, clear of eave)
    r.fill("#486b58", r.box(3.5 - 0.88, 0.0, 3.5 + 0.88, 2.45))
    r.fill("#292119", r.box(3.5 - 0.78, 0.0, 3.5 + 0.78, 2.35))
    r.fill("#314b3d", r.box(3.5 - 1.72, 2.71, 3.5 + 1.72, 3.03))
    r.raised(3.5 - 1.72, 2.71, 3.5 + 1.72, 3.03, 0.025)
    r.fill("#f5eedc", sg.write(r, "GREEN SIDE CAFE", "gothic", 3.5, 2.80, 0.16, track=0.06))

    # Rear wall (-Z, 7.0 x 3.20 m; viewer at -Z sees +X on left -> BACK_DOOR x=2.45 is u=3.5-2.45=1.05, win x=-2.25 is u=5.75)
    r = p["back"] = s.place(360, 168, WX, EAVES, name="cafe rear wall")
    paint_clapboards(r)
    paint_win(r, 3.5 - (-2.25), 1.15, 2.15, 1.10, mullion=False)
    r.fill("#486b58", r.box(1.05 - 0.62, 0.0, 1.05 + 0.62, 2.35))
    r.fill("#292119", r.box(1.05 - 0.525, 0.0, 1.05 + 0.525, 2.25))

    # West wall (-X, 8.0 x 3.20 m; booth windows at z = 2.77, 0.79 and kitchen win at z = -2.85 -> u = z + 4.0)
    r = p["west"] = s.place(400, 168, WZ, EAVES, name="cafe west wall")
    paint_clapboards(r)
    for gz in (2.77, 0.79):
        paint_win(r, gz + 4.0, 0.82, 2.25, 1.16, mullion=True)
    paint_win(r, -2.85 + 4.0, 1.20, 2.15, 0.90, mullion=False)

    # East wall (+X, 8.0 x 3.20 m; viewer at +X sees +Z on left -> u = 4.0 - z)
    r = p["east"] = s.place(400, 168, WZ, EAVES, name="cafe east wall")
    paint_clapboards(r)
    paint_win(r, 4.0 - 1.10, 1.05, 2.25, 1.40, mullion=True)
    paint_win(r, 4.0 - (-1.65), 1.20, 2.15, 0.95, mullion=False)

    # Gable triangle (8.0 x 1.15 m) with green louver vent
    r = p["gable"] = s.place(320, 64, WZ, RISE, name="cafe side gable")
    paint_clapboards(r, corners=False)
    r.fill("#486b58", r.box(3.72, 0.30, 4.28, 0.74))
    r.fill("#1d2420", r.box(3.78, 0.36, 4.22, 0.68))

    r = p["roof"] = ot.strip(s, "standing seam roof", 3.6, 2.6, px=52)
    r.fill("#4f5450")
    r.mottle(1.0, 1.0, 0.12)
    for x in np.arange(0.24, 3.6, 0.24):
        r.shade(r.box(float(x), 0, float(x) + 0.025, 2.6), "#282b29", 0.48)

    p["footing"] = ot.flat(s, "concrete footing", "#7a756a", 0.10, 64, 64, (1.2, 1.2))
    p["trim"] = ot.flat(s, "forest green trim", "#486b58", 0.05, 48, 48, (0.8, 0.8))
    p["steel"] = ot.flat(s, "stainless steel", "#9aa0a2", 0.06, 48, 48, (0.8, 0.8))
    p["iron"] = ot.flat(s, "dark iron", "#36393b", 0.06, 48, 48, (0.6, 0.6))

    # ---------------- Indoors ----------------
    p["floor"] = yd.planks(s, "cafe wood floor", "#876746", 0.22, 3.0, 2.2, px=56)
    p["ceil"] = yd.planks(s, "cafe ceiling", "#ebe4d2", 0.26, 3.0, 2.2, px=44)
    p["timber"] = yd.planks(s, "table timber", "#6d5034", 0.20, 2.0, 0.8, px=52)
    p["seat"] = ot.flat(s, "oxblood booth vinyl", "#7c3b2e", 0.06, 48, 48, (0.8, 0.8))

    r = p["in_wall"] = ot.strip(s, "cafe indoor wall", 3.6, GF, px=44)
    r.fill("#eee7d5")
    r.mottle(1.0, 1.0, 0.05)
    r.fill("#556e5d", r.box(0, 0, 3.6, 0.92))
    r.fill("#6d5034", r.box(0, 0.92, 3.6, 0.97))

    # Kitchen partition wall with chalkboard menu above pass (strictly zero dairy!)
    r = p["partition"] = s.place(320, 180, 5.35, GF, name="kitchen pass wall")
    r.fill("#eee7d5")
    r.fill("#556e5d", r.box(0, 0, 5.35, 0.92))
    # Chalkboard centered over PASS x = -0.25 -> u = -0.25 - (-3.30) = 3.05 (viewer facing -Z? Wait: facing north -Z sees -X on left!)
    # Check `t.wall("north", -2.35, IW, C_X1, ...)`: north is in TURNED, so left edge of piece is at A1 = C_X1 = 2.05!
    # Therefore x = -0.25 maps to u = 2.05 - (-0.25) = 2.30!
    cx = 2.30
    r.fill("#486b58", r.box(cx - 1.18, 2.24, cx + 1.18, 2.82))
    r.fill("#1e2220", r.box(cx - 1.10, 2.30, cx + 1.10, 2.76))
    r.fill("#f4efe0", sg.write(r, "HOT COFFEE • EGGS & TOAST", "gothic", cx, 2.56, 0.10, track=0.04))
    r.fill("#e8c56b", sg.write(r, "APPLE PIE • CHILI • SOUP", "gothic", cx, 2.38, 0.10, track=0.04))

    r = p["counter"] = s.place(260, 64, 5.35, 0.98, name="cafe service counter")
    r.fill("#556e5d")
    r.mottle(1.0, 0.35, 0.07)
    for i in range(6):
        r.raised(0.12 + i * 0.87, 0.16, 0.86 + i * 0.87, 0.86, 0.03)
    r.fill("#1b1a18", r.box(0, 0, 5.35, 0.12))

    r = p["pie_case"] = s.place(96, 48, 1.08, 0.44, name="fruit pie glass case")
    r.fill("#36393b")
    r.fill("#5b7882", r.box(0.04, 0.04, 1.04, 0.40), 0.75)
    for px in (0.22, 0.54, 0.86):
        r.fill("#c99648", r.oval(px, 0.14, 0.12, 0.05))
        r.fill("#c99648", r.oval(px, 0.30, 0.12, 0.05))

    r = p["lamp"] = s.place(36, 36, 0.32, 0.20, name="cafe pendant lamp")
    r.fill("#fff2c6")
    r.sheet.lamps.append((r, 0.03, 0.03, 0.29, 0.17))
    return p


def add_gable_roof(t, p):
    # Side-facing gable roof (ridge along X at z = 0)
    for gx, sgn in ((W, -1), (E, 1)):
        pts = [(gx, EAVES, -WZ / 2), (gx, EAVES, WZ / 2), (gx, Y_RIDGE, 0.0)]
        if sgn > 0:
            pts = [(gx, EAVES, WZ / 2), (gx, EAVES, -WZ / 2), (gx, Y_RIDGE, 0.0)]
        sh.shape(t, p["gable"], pts, [(0, 0), (WZ, 0), (WZ / 2, RISE)])

    slope_len = math.hypot(ROOF_Z, Y_RIDGE - Y_EAVE)
    uv = p["roof"].uv(0, 0, 2 * ROOF_X, slope_len)
    # South (+Z) & North (-Z) roof slopes + undersides + eave edges
    t.quad([(-ROOF_X, Y_EAVE + ROOF_THICK, ROOF_Z), (ROOF_X, Y_EAVE + ROOF_THICK, ROOF_Z),
            (ROOF_X, Y_RIDGE + ROOF_THICK, 0.0), (-ROOF_X, Y_RIDGE + ROOF_THICK, 0.0)], uv, 0.98)
    t.quad([(ROOF_X, Y_EAVE + ROOF_THICK, -ROOF_Z), (-ROOF_X, Y_EAVE + ROOF_THICK, -ROOF_Z),
            (-ROOF_X, Y_RIDGE + ROOF_THICK, 0.0), (ROOF_X, Y_RIDGE + ROOF_THICK, 0.0)], uv, 0.96)
    t.quad([(ROOF_X, Y_EAVE, ROOF_Z), (-ROOF_X, Y_EAVE, ROOF_Z),
            (-ROOF_X, Y_RIDGE, 0.0), (ROOF_X, Y_RIDGE, 0.0)], uv, 0.66)
    t.quad([(-ROOF_X, Y_EAVE, -ROOF_Z), (ROOF_X, Y_EAVE, -ROOF_Z),
            (ROOF_X, Y_RIDGE, 0.0), (-ROOF_X, Y_RIDGE, 0.0)], uv, 0.66)
    t.face("south", -ROOF_X, ROOF_X, Y_EAVE, Y_EAVE + ROOF_THICK, ROOF_Z, p["trim"], whole=True, ground=False)
    t.face("north", -ROOF_X, ROOF_X, Y_EAVE, Y_EAVE + ROOF_THICK, -ROOF_Z, p["trim"], whole=True, ground=False)


def model(t, p, st, far):
    # Footing
    t.box((0.0, -0.60, 0.0), (WX + 0.24, 1.20, WZ + 0.24), p["footing"], sides="SNEWU")

    if far:
        t.face("south", W, E, 0.0, EAVES, S, p["front"], whole=True)
        t.face("north", W, E, 0.0, EAVES, N, p["back"], whole=True)
    else:
        t.wall("south", S, W, E, 0.0, EAVES, p["front"], FRONT_DOOR)
        t.wall("north", N, W, E, 0.0, EAVES, p["back"], BACK_DOOR)
        for mid, dw, dh, zf, z_in in ((0.0, 1.56, 2.35, S, S - T), (2.45, 1.05, 2.25, N + T, N)):
            t.face("east", z_in, zf, 0.0, dh, mid - dw / 2, p["trim"], whole=True, ground=False)
            t.face("west", z_in, zf, 0.0, dh, mid + dw / 2, p["trim"], whole=True, ground=False)
            t.flat_up(mid - dw / 2, mid + dw / 2, z_in, zf, dh, p["trim"], down=True, whole=True)

    t.face("west", N, S, 0.0, EAVES, W, p["west"], whole=True)
    t.face("east", N, S, 0.0, EAVES, E, p["east"], whole=True)

    add_gable_roof(t, p)

    # Rooftop stainless kitchen exhaust vent & front/rear door canopies
    t.box((-0.35, 3.96, -3.15), (0.36, 0.92, 0.36), p["steel"], sides="SNEWU")
    t.box((0.0, 2.60, S + 0.43), (2.72, 0.14, 0.86), p["trim"], sides="SNEWUD", per={"U": p["roof"]})
    t.box((2.45, 2.45, N - 0.225), (1.44, 0.12, 0.45), p["trim"], sides="SNEWUD", per={"U": p["roof"]})

    if far:
        return

    # Pinned-open rear service door leaf outside
    t.box((2.45 - 1.05 - 0.06, 1.10, N - 0.045), (0.98, 2.18, 0.05), p["trim"], sides="SNEWU")

    # Walkable `inside` room
    t.inside()
    iw, ie, in_, is_ = W + T, E - T, N + T, S - T
    t.flat_up(iw, ie, in_, is_, 0.02, p["floor"])
    t.flat_up(iw, ie, in_, is_, GF, p["ceil"], down=True)
    t.wall("south", in_, iw, ie, 0.0, GF, p["in_wall"], BACK_DOOR)
    t.wall("north", is_, iw, ie, 0.0, GF, p["in_wall"], FRONT_DOOR)
    t.face("east", in_, is_, 0.0, GF, iw, p["in_wall"])
    t.face("west", in_, is_, 0.0, GF, ie, p["in_wall"])

    # Service counter, glass pie case, register & twin stainless coffee urns
    t.box((-0.625, 0.50, -1.28), (5.35, 1.00, 0.68), p["counter"], sides="SNEWU", per={"U": p["timber"]})
    t.box((-0.75, 1.26, -1.20), (1.08, 0.44, 0.42), p["pie_case"], sides="SNEWU")
    t.box((0.50, 1.16, -1.16), (0.38, 0.26, 0.34), p["iron"], sides="SNEWU")
    for ux in (1.32, 1.72):
        sh.round_wall(t, p["steel"], ux, -1.30, 0.13, 1.02, 1.48, 8)
        sh.cap(t, p["steel"], ux, -1.30, 0.13, 1.48, 8)

    # Kitchen partition wall (z = -2.35) with framed pass opening & rear stainless cooking line
    t.wall("north", -2.27, iw, 2.05, 0.0, GF, p["partition"], PASS_HOLE)
    t.wall("south", -2.43, iw, 2.05, 0.0, GF, p["in_wall"], PASS_HOLE)
    t.face("west", -2.43, -2.27, 0.0, GF, 2.05, p["trim"], whole=True)
    t.flat_up(-1.35, 0.85, -2.50, -2.18, 1.04, p["steel"], whole=True)
    t.box((-1.25, 0.46, -3.48), (4.10, 0.92, 0.64), p["steel"], sides="SNEWU", per={"U": p["iron"]})
    t.box((-0.35, 2.12, -3.40), (1.56, 0.34, 0.72), p["steel"], sides="SNEWUD")

    # Two -X dining booths & tables
    bxm, bw = 0.5 * (iw - 1.60), -1.60 - iw
    t.box((bxm, 0.40, 3.53), (bw, 0.80, 0.52), p["seat"], sides="SNEWU")
    t.box((bxm, 0.54, 1.78), (bw, 1.08, 1.00), p["seat"], sides="SNEWU")
    t.box((bxm, 0.54, 0.03), (bw, 1.08, 0.52), p["seat"], sides="SNEWU")
    for tz in (2.77, 0.79):
        t.box((bxm + 0.03, 0.73, tz), (bw - 0.08, 0.06, 0.62), p["timber"], sides="SNEWUD")
        t.box((bxm + 0.03, 0.36, tz), (0.12, 0.70, 0.12), p["iron"], sides="SNEW")

    # Front +X window bar & 3 round stools + 3 pendant ceiling lamps
    t.box((2.18, 0.94, is_ - 0.21), (2.12, 0.06, 0.42), p["timber"], sides="SNEWUD")
    for sx in (1.20, 3.16):
        t.box((sx, 0.46, is_ - 0.20), (0.08, 0.92, 0.36), p["trim"], sides="SNEW")
    for sx in (1.48, 2.18, 2.88):
        sh.round_wall(t, p["iron"], sx, is_ - 0.78, 0.06, 0.02, 0.65, 6)
        sh.round_wall(t, p["seat"], sx, is_ - 0.78, 0.18, 0.65, 0.72, 8)
        sh.cap(t, p["seat"], sx, is_ - 0.78, 0.18, 0.72, 8)

    for lx, ly, lz in LIGHTS:
        t.box((lx, 0.5 * (ly + GF), lz), (0.03, GF - ly, 0.03), p["iron"], sides="SNEW")
        t.box((lx, ly, lz), (0.30, 0.12, 0.30), p["lamp"], sides="SNEWUD")


sys.modules["mill_cafe"] = oh.Script(os.path.join(HERE, "mill_cafe.py"))
ot.build(
    __file__,
    "mill_cafe",
    {"": dict(seed=4703)},
    paint,
    model,
    "Tolvermill's 7 x 8 m shift-worker village cafe across from the green, painted on one sheet.",
)
