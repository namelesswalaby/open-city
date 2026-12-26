"""Tolvermill mothballed 1840s boarded frame cottage, painted (`mill_boarded_house_painted` + `_far`).

Single painted-sheet material (`painted`, 1 image). Closed exterior-only shell matching
`mill_boarded_house` (9 x 8 m main shell, eaves 3.95 m, ridge 6.52 m along X, north-east rear
lean-to, strapped west brick chimney, sagging shored front porch with cinder-block pier, steel
screw-jack prop & missing west rail, OSB-boarded windows, galvanized steel security door screens,
and tar-and-tarp patched roof). Keeps the exact solid collision shape of `mill_boarded_house`.

Run with:  python3 art/build.py mill_boarded_house_painted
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

WX, WZ = 9.0, 8.0
W, E, N, S = -WX / 2, WX / 2, -WZ / 2, WZ / 2
EAVES = 3.95
RISE = 2.45
Y_RIDGE = EAVES + RISE
SLOPE = RISE / (WZ / 2)
ROOF_X = WX / 2 + 0.22
ROOF_Z = WZ / 2 + 0.26
Y_EAVE = Y_RIDGE - SLOPE * ROOF_Z
ROOF_THICK = 0.12

LX0, LX1 = 0.20, 3.50
LZ = N - 1.35


def paint_vacant_clapboards(r, corners=True):
    r.fill("#bfb8a6")
    r.mottle(1.5, 0.9, 0.12)
    y = 0.26
    while y < r.mh - 0.05:
        r.shade(r.box(0, y - 0.015, r.mw, y), "#585449", 0.48)
        r.light(r.box(0, y, r.mw, y + 0.016), "#dad4c4", 0.18)
        y += 0.26
    # Peeling paint & damp base splash staining
    low = 1 - op.ramp(r.Y, 0.0, 1.1)
    r.shade(low * (0.45 + 0.55 * r.noise(0.6, 0.4)), "#49473d", 0.52)
    peel = op.ramp(r.noise(0.7, 0.25, 3), 0.70, 0.84)
    r.fill("#867f6f", peel, 0.55)
    if corners:
        r.fill("#48554e", r.box(0, 0, 0.16, r.mh) + r.box(r.mw - 0.16, 0, r.mw, r.mh))


def paint_boarded_win(r, cx, y0, y1, w, top_gap=0.0, steel_grate=False):
    r.fill("#48554e", r.box(cx - w / 2 - 0.07, y0 - 0.06, cx + w / 2 + 0.07, y1 + 0.07))
    r.fill("#1d2326", r.box(cx - w / 2, y0, cx + w / 2, y1))
    bh = (y1 - y0) - top_gap
    if steel_grate:
        r.fill("#8d9497", r.box(cx - w / 2 - 0.02, y0, cx + w / 2 + 0.02, y0 + bh))
        for by in (y0 + bh * 0.25, y0 + bh * 0.75):
            r.fill("#36393b", r.box(cx - w / 2 - 0.09, by - 0.04, cx + w / 2 + 0.09, by + 0.04))
    else:
        osb = r.box(cx - w / 2 - 0.02, y0, cx + w / 2 + 0.02, y0 + bh)
        r.fill("#be9e66", osb)
        r.shade(osb * r.noise(0.12, 0.08, 3), "#7d6238", 0.42)
        for by in (y0 + bh * 0.24, y0 + bh * 0.76):
            r.fill("#8c6d42", r.box(cx - w / 2 - 0.10, by - 0.045, cx + w / 2 + 0.10, by + 0.045))


def paint_security_door(r, cx, w, h):
    r.fill("#48554e", r.box(cx - w / 2 - 0.08, 0.0, cx + w / 2 + 0.08, h + 0.08))
    r.fill("#8d9497", r.box(cx - w / 2 - 0.02, 0.02, cx + w / 2 + 0.02, h))
    r.raised(cx - w / 2 - 0.02, 0.02, cx + w / 2 + 0.02, h, 0.025)
    for ry in (0.55, 1.72):
        r.fill("#36393b", r.box(cx - w / 2 - 0.08, ry - 0.04, cx + w / 2 + 0.08, ry + 0.04))
    r.fill("#36393b", r.box(cx + 0.34, 0.96, cx + 0.50, 1.14))
    # Corporate property warning plate (strict American English)
    r.fill("#e8e4da", r.box(cx - 0.24, 1.32, cx + 0.24, 1.62))
    r.fill("#c4622d", r.box(cx - 0.22, 1.52, cx + 0.22, 1.60))
    r.fill("#1d1e20", sg.write(r, "NO TRESPASSING", "gothic", cx, 1.41, 0.052))


def paint(s, st):
    p = {}

    # Front wall (+Z, 9.0 x 3.95 m)
    r = p["front"] = s.place(450, 198, WX, EAVES, name="boarded house front")
    paint_vacant_clapboards(r)
    # Cement-board & OSB repair patches + rusted gutter runoff streak on west corner
    r.fill("#959690", r.box(0.28, 0.34, 1.64, 0.88))
    r.fill("#be9e66", r.box(7.44, 0.34, 8.72, 0.90))
    r.drip(0.32, EAVES - 0.1, 3.6, 0.28, "#5d4332", 0.55)
    paint_boarded_win(r, 4.5 - 2.55, 0.80, 2.25, 1.50, top_gap=0.0)
    paint_boarded_win(r, 4.5 + 2.35, 0.85, 2.25, 1.35, top_gap=0.10)
    paint_security_door(r, 4.5, 1.32, 2.30)

    # Rear wall (-Z, 9.0 x 3.95 m; viewer at -Z sees +X on left -> x=-2.35 is u=4.5+2.35=6.85)
    r = p["back"] = s.place(420, 184, WX, EAVES, name="boarded house rear")
    paint_vacant_clapboards(r)
    r.fill("#be9e66", r.box(4.5 + 0.10, 0.38, 4.5 + 1.32, 1.30))
    paint_boarded_win(r, 4.5 + 2.35, 0.90, 2.20, 1.20, top_gap=0.08)

    # West wall (-X, 8.0 x 3.95 m; u = z + 4.0)
    r = p["west"] = s.place(400, 198, WZ, EAVES, name="boarded house west")
    paint_vacant_clapboards(r)
    paint_boarded_win(r, 1.55 + 4.0, 0.85, 2.22, 1.20, top_gap=0.0)
    paint_boarded_win(r, -2.65 + 4.0, 0.95, 2.15, 0.95, top_gap=0.11)

    # East wall (+X, 8.0 x 3.95 m; u = 4.0 - z)
    r = p["east"] = s.place(400, 198, WZ, EAVES, name="boarded house east")
    paint_vacant_clapboards(r)
    r.fill("#959690", r.box(3.80, 1.22, 5.28, 1.78))
    paint_boarded_win(r, 4.0 - 1.10, 1.35, 2.45, 1.05, top_gap=0.09)
    paint_boarded_win(r, 4.0 - (-2.25), 1.05, 2.20, 1.05, top_gap=0.0)
    # Pulled electric meter plate on east-rear corner (z = -3.32 -> u = 7.32)
    r.fill("#8d9497", r.box(7.18, 1.34, 7.46, 1.70))
    r.fill("#36393b", r.oval(7.32, 1.52, 0.08, 0.08))

    # Gable triangle (8.0 x 2.45 m) with galvanized steel bird-screened loft window
    r = p["gable"] = s.place(320, 112, WZ, RISE, name="boarded house gable")
    paint_vacant_clapboards(r, corners=False)
    paint_boarded_win(r, 4.0, 0.12, 1.25, 1.10, steel_grate=True)

    # Lean-to rear face (3.30 x 2.40 m) with bolted security door & lean-to side
    r = p["lean_back"] = s.place(198, 144, LX1 - LX0, 2.40, name="lean-to rear")
    paint_vacant_clapboards(r)
    # Viewer at -Z sees +X on left -> door at x=1.55 in [0.20..3.50] is u = 3.50 - 1.55 = 1.95
    paint_security_door(r, 3.50 - 1.55, 1.16, 2.15)

    r = p["lean_side"] = s.place(120, 160, 1.35, 2.94, name="lean-to side")
    paint_vacant_clapboards(r, corners=False)
    paint_boarded_win(r, 0.68, 1.05, 1.95, 0.68)

    # Patched shingle roof: front slope with battened blue-grey weather tarp; rear slope with black tar patch
    r = p["roof_front"] = s.place(380, 220, 2 * ROOF_X, 5.0, name="tarp patched front roof")
    oh.roofing(r, "#434644", row=0.20, tab=0.30, mend=2, moss=0.25, tarp=(1.30, 4.10, 0.90, 3.55))

    r = p["roof_back"] = s.place(380, 220, 2 * ROOF_X, 5.0, name="tar patched rear roof")
    oh.roofing(r, "#434644", row=0.20, tab=0.30, mend=3, moss=0.45)
    r.fill("#242628", r.box(1.60, 1.30, 3.80, 3.10), 0.88)

    # Neglected strapped red-brick chimney
    r = p["chimney"] = s.place(96, 320, 1.04, 6.75, name="strapped brick chimney")
    op.brick(r, "#78453a", lively=0.32)
    r.shade(op.ramp(r.Y, 4.5, 6.75) * (0.4 + 0.6 * r.noise(0.2, 0.3)), op.SOOT, 0.55)
    for sy in (5.62, 6.25):
        r.fill("#8d9497", r.box(0, sy, 1.04, sy + 0.07))

    p["porch_deck"] = yd.planks(s, "rotted porch deck", "#6f5941", 0.18, 3.40, 0.96, px=56)
    p["porch_deck"].fill("#be9e66", p["porch_deck"].box(1.05, 0.28, 1.98, 0.54))
    p["footing"] = ot.flat(s, "stone footing", "#726e64", 0.10, 64, 64, (1.2, 1.2))
    p["concrete"] = ot.flat(s, "cinder block", "#959690", 0.10, 48, 48, (0.6, 0.6))
    p["trim"] = ot.flat(s, "faded green trim", "#48554e", 0.06, 48, 48, (0.8, 0.8))
    p["steel"] = ot.flat(s, "galvanized jack", "#8d9497", 0.06, 32, 32, (0.4, 0.4))
    p["rust"] = ot.flat(s, "rusted gutter", "#694636", 0.10, 32, 32, (0.5, 0.5))
    return p


def model(t, p, st, far):
    # Main shell footing & 4 exterior walls
    t.box((0.0, -0.60, -0.06), (WX + 0.24, 1.20, WZ + 0.12), p["footing"], sides="SNEWU")
    t.face("south", W, E, 0.0, EAVES, S, p["front"], whole=True)
    t.face("north", W, E, 0.0, EAVES, N, p["back"], whole=True)
    t.face("west", N, S, 0.0, EAVES, W, p["west"], whole=True)
    t.face("east", N, S, 0.0, EAVES, E, p["east"], whole=True)

    # Side gables & steep tarp/tar-patched gable roof
    sh.shape(t, p["gable"], [(W, EAVES, -WZ / 2), (W, EAVES, WZ / 2), (W, Y_RIDGE, 0.0)],
             [(0, 0), (WZ, 0), (WZ / 2, RISE)])
    sh.shape(t, p["gable"], [(E, EAVES, WZ / 2), (E, EAVES, -WZ / 2), (E, Y_RIDGE, 0.0)],
             [(0, 0), (WZ, 0), (WZ / 2, RISE)])

    t.quad([(-ROOF_X, Y_EAVE + ROOF_THICK, ROOF_Z), (ROOF_X, Y_EAVE + ROOF_THICK, ROOF_Z),
            (ROOF_X, Y_RIDGE + ROOF_THICK, 0.0), (-ROOF_X, Y_RIDGE + ROOF_THICK, 0.0)], p["roof_front"].uv(), 0.98)
    t.quad([(ROOF_X, Y_EAVE + ROOF_THICK, -ROOF_Z), (-ROOF_X, Y_EAVE + ROOF_THICK, -ROOF_Z),
            (-ROOF_X, Y_RIDGE + ROOF_THICK, 0.0), (ROOF_X, Y_RIDGE + ROOF_THICK, 0.0)], p["roof_back"].uv(), 0.95)
    t.quad([(ROOF_X, Y_EAVE, ROOF_Z), (-ROOF_X, Y_EAVE, ROOF_Z),
            (-ROOF_X, Y_RIDGE, 0.0), (ROOF_X, Y_RIDGE, 0.0)], p["trim"].uv(), 0.65)
    t.quad([(-ROOF_X, Y_EAVE, -ROOF_Z), (ROOF_X, Y_EAVE, -ROOF_Z),
            (ROOF_X, Y_RIDGE, 0.0), (-ROOF_X, Y_RIDGE, 0.0)], p["trim"].uv(), 0.65)
    t.face("south", -ROOF_X, ROOF_X, Y_EAVE, Y_EAVE + ROOF_THICK, ROOF_Z, p["trim"], whole=True, ground=False)
    t.face("north", -ROOF_X, ROOF_X, Y_EAVE, Y_EAVE + ROOF_THICK, -ROOF_Z, p["trim"], whole=True, ground=False)

    # North-east rear lean-to (x = 0.20..3.50, z = -4.00..-5.35, sloped roof 2.94 -> 2.40 m)
    lxm, lw = 0.5 * (LX0 + LX1), LX1 - LX0
    t.box((lxm, -0.60, 0.5 * (N + LZ)), (lw + 0.16, 1.20, N - LZ + 0.12), p["footing"], sides="SNEWU")
    t.face("north", LX0, LX1, 0.0, 2.40, LZ, p["lean_back"], whole=True)
    sh.shape(t, p["lean_side"], [(LX0, 0.0, LZ), (LX0, 0.0, N), (LX0, 2.94, N), (LX0, 2.40, LZ)],
             [(0, 0), (1.35, 0), (1.35, 2.94), (0, 2.40)])
    sh.shape(t, p["lean_side"], [(LX1, 0.0, N), (LX1, 0.0, LZ), (LX1, 2.40, LZ), (LX1, 2.94, N)],
             [(0, 0), (1.35, 0), (1.35, 2.40), (0, 2.94)])
    t.quad([(LX1 + 0.10, 2.44, LZ - 0.15), (LX0 - 0.10, 2.44, LZ - 0.15),
            (LX0 - 0.10, 3.02, N), (LX1 + 0.10, 3.02, N)], p["roof_back"].uv(), 0.94)
    t.quad([(LX0 - 0.10, 2.36, LZ - 0.15), (LX1 + 0.10, 2.36, LZ - 0.15),
            (LX1 + 0.10, 2.94, N), (LX0 - 0.10, 2.94, N)], p["trim"].uv(), 0.65)

    # Strapped west brick chimney (-4.27, z = -1.15, y = 0..6.72)
    t.box((-4.27, 3.36, -1.15), (0.86, 6.72, 1.04), p["chimney"], sides="SNEWU")

    # Sagging front porch (+Z: x = -1.70..+1.70, z = 4.00..4.96)
    pz = S + 0.96
    t.box((0.28, -0.645, 0.5 * (S + pz)), (2.84, 1.09, 0.92), p["footing"], sides="SNEWU")
    t.box((-1.46, -0.34, pz - 0.22), (0.46, 0.48, 0.40), p["concrete"], sides="SNEWU")
    # Tilted porch deck & mono-pitch sagging porch roof
    sh.shape(t, p["porch_deck"], [(-1.70, -0.09, pz), (1.70, 0.02, pz), (1.70, 0.02, S), (-1.70, -0.01, S)],
             [(0, 0), (3.40, 0), (3.40, 0.96), (0, 0.96)])
    t.face("south", -1.70, 1.70, -0.16, 0.01, pz, p["trim"], whole=True)
    t.quad([(-1.78, 2.50, S + 0.98), (1.78, 2.64, S + 0.98), (1.78, 3.06, S), (-1.78, 3.00, S)], p["roof_back"].uv(), 0.94)
    t.quad([(1.78, 2.42, S + 0.98), (-1.78, 2.42, S + 0.98), (-1.78, 2.92, S), (1.78, 2.98, S)], p["trim"].uv(), 0.65)
    t.face("south", -1.78, 1.78, 2.44, 2.58, S + 0.98, p["trim"], whole=True, ground=False)

    # Plumb east porch post, leaning west post + galvanized screw-jack prop, east railing
    t.box((1.54, 1.28, pz - 0.10), (0.13, 2.52, 0.13), p["trim"], sides="SNEW")
    yd.beam(t, p["trim"], (-1.54, -0.08, pz - 0.08), (-1.59, 2.41, pz - 0.12), 0.13, 0.13)
    yd.beam(t, p["steel"], (-1.24, -0.04, pz - 0.12), (-1.24, 2.44, pz - 0.12), 0.08, 0.08)
    t.box((1.54, 0.48, 0.5 * (S + pz - 0.10)), (0.08, 0.84, pz - S - 0.16), p["trim"], sides="SNEWU")

    if not far:
        # Sagging rusted front gutter & kicked-out west downspout
        yd.beam(t, p["rust"], (ROOF_X - 0.04, Y_EAVE + 0.04, ROOF_Z + 0.04),
                (-ROOF_X + 0.06, Y_EAVE - 0.13, ROOF_Z + 0.07), 0.09, 0.08, ends=True)
        yd.beam(t, p["rust"], (-4.34, Y_EAVE - 0.16, ROOF_Z + 0.04), (-4.38, 0.18, S + 0.14), 0.07, 0.07, ends=True)


sys.modules["mill_boarded_house"] = oh.Script(os.path.join(HERE, "mill_boarded_house.py"))
ot.build(
    __file__,
    "mill_boarded_house",
    {"": dict(seed=4704)},
    paint,
    model,
    "Tolvermill's vacant 9 x 8 m 1840s boarded frame cottage with shored sagging porch, painted on one sheet.",
)
