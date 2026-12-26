"""Tolvermill Wendwater works bus shelter on the green, painted (`mill_works_shelter_painted` + `_far`).

Single painted-sheet material (`painted`, 1 image). Keeps the exact 4.0 x 2.0 m treated-timber
post-and-beam frame on its 4.36 x 2.36 m brushed concrete pad, backward-sloping corrugated metal
shed roof (with replacement galvanized east-rear sheet, rear gutter & west downspout), rear
shiplap windbreak (reserving the west bay clear for the game's interactive bench), partial side
windscreens with upper sightline windows, shift-bus schedule case, caged overhead bulkhead light,
and exact solid collision shape of `mill_works_shelter`.

Run with:  python3 art/build.py mill_works_shelter_painted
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

WX, WZ = 4.0, 2.0
PX = 1.98
PZ_BACK, PZ_FRONT = -0.96, 0.96
SIDE_Z1 = 0.30
PAD_W, PAD_D = WX + 0.36, WZ + 0.36

ROOF_X, ROOF_Z = 2.20, 1.20
Y_FRONT_U, Y_BACK_U = 2.54, 2.18
ROOF_THICK = 0.05


def roof_under_y(z_val):
    return Y_BACK_U + (Y_FRONT_U - Y_BACK_U) * (z_val - (-ROOF_Z)) / (2 * ROOF_Z)


def paint(s, st):
    p = {}

    # Concrete pad top (4.36 x 2.36 m)
    r = p["pad"] = s.place(260, 144, PAD_W, PAD_D, name="shelter concrete pad")
    r.fill("#9a958a")
    r.mottle(0.9, 0.7, 0.10)
    r.shade(r.box(PAD_W / 2 - 0.015, 0.06, PAD_W / 2 + 0.015, PAD_D - 0.06), "#5d5952", 0.45)
    r.shade(r.oval(1.3, 1.2, 0.9, 0.6, soft=0.5) + r.oval(3.1, 1.2, 0.8, 0.6, soft=0.5), op.SOOT, 0.22)

    p["footing"] = ot.flat(s, "pad footing", "#787368", 0.10, 48, 48, (1.0, 1.0))
    p["timber"] = yd.planks(s, "treated timber post", "#6a5138", 0.16, 2.4, 0.32, px=56)
    p["trim"] = ot.flat(s, "green shelter trim", "#476253", 0.05, 48, 48, (0.8, 0.8))
    p["galv"] = ot.flat(s, "galvanized steel", "#8d9598", 0.06, 48, 48, (0.8, 0.8))

    # Rear windbreak inside face (+Z facing street, 3.84 x 2.08 m)
    r = p["rear_in"] = s.place(320, 176, 3.84, 2.08, name="rear windbreak inside")
    r.fill("#cfc5ad")
    r.mottle(1.0, 0.6, 0.08)
    for y in np.arange(0.23, 2.02, 0.23):
        r.shade(r.box(0, float(y) - 0.012, 3.84, float(y)), "#6d6452", 0.45)
    # Splash-stained base kick-plank, newer east replacement plank, west backrest rub-rail
    r.fill("#867e6d", r.box(0, 0, 3.84, 0.24))
    r.fill("#dfd3b6", r.box(1.98, 0.47, 3.80, 0.70))
    r.fill("#476253", r.box(0.08, 0.78, 1.86, 0.90))
    # Weatherproof bus timetable case on +X standing bay (u = 1.92 + 1.02 = 2.94)
    tx = 2.94
    r.fill("#476253", r.box(tx - 0.31, 1.06, tx + 0.31, 1.82))
    r.fill("#8d9598", r.box(tx - 0.26, 1.11, tx + 0.26, 1.77))
    r.fill("#ece7da", r.box(tx - 0.22, 1.15, tx + 0.22, 1.73))
    r.fill("#283a30", sg.write(r, "WORKS BUS", "gothic", tx, 1.60, 0.062))
    for sy, hr in ((1.46, "05:40 AM"), (1.33, "01:40 PM"), (1.20, "09:40 PM")):
        r.fill("#dad4c4", r.box(tx - 0.18, sy - 0.02, tx + 0.18, sy + 0.07))
        r.fill("#222624", sg.write(r, hr, "gothic", tx, sy, 0.052))

    # Rear windbreak outer face (-Z)
    r = p["rear_out"] = s.place(256, 140, 3.84, 2.08, name="rear windbreak outside")
    r.fill("#cfc5ad")
    r.mottle(1.0, 0.6, 0.10)
    for y in np.arange(0.23, 2.02, 0.23):
        r.shade(r.box(0, float(y) - 0.012, 3.84, float(y)), "#6d6452", 0.45)
    r.fill("#867e6d", r.box(0, 0, 3.84, 0.28))
    r.fill("#dfd3b6", r.box(0.04, 0.47, 1.86, 0.70))

    # Partial side windscreen (1.16 x 2.08 m): waist boarding below, framed sightline glass above
    r = p["side_screen"] = s.place(116, 208, 1.16, 2.08, name="side sightline screen")
    r.fill("#cfc5ad")
    r.mottle(0.5, 0.5, 0.08)
    r.fill("#867e6d", r.box(0, 0, 1.16, 0.24))
    for y in (0.47, 0.70, 0.93):
        r.shade(r.box(0, y - 0.012, 1.16, y), "#6d6452", 0.45)
    r.fill("#476253", r.box(0, 1.00, 1.16, 2.08))
    op.pane(r, 0.06, 1.07, 1.10, 2.01, seed_x=1.4, warm=0.35, lights=False)
    r.fill("#476253", r.box(0.555, 1.06, 0.605, 2.02))

    # Corrugated metal roof top (4.40 x 2.45 m) with fresher galvanized east-rear replacement panel
    r = p["roof"] = s.place(308, 172, 2 * ROOF_X, 2.45, name="corrugated shelter roof")
    r.fill("#52585a")
    r.mottle(1.0, 0.8, 0.14)
    r.fill("#8d9598", r.box(2.20 + 0.72, 1.05, 2.20 + 1.84, 2.45), 0.92)
    for x in np.arange(0.14, 2 * ROOF_X, 0.14):
        r.shade(r.box(float(x), 0, float(x) + 0.025, 2.45), "#292d2e", 0.48)
        r.light(r.box(float(x) + 0.025, 0, float(x) + 0.05, 2.45), "#b4bcc0", 0.24)

    r = p["lamp"] = s.place(64, 24, 0.82, 0.16, name="caged bulkhead lamp")
    r.fill("#36393b")
    r.fill("#f7efd6", r.box(0.05, 0.03, 0.77, 0.13))
    for gx in (0.22, 0.41, 0.60):
        r.fill("#36393b", r.box(gx - 0.012, 0.02, gx + 0.012, 0.14))
    r.sheet.lamps.append((r, 0.05, 0.03, 0.77, 0.13))
    return p


def model(t, p, st, far):
    # Concrete pad footing
    t.box((0.0, -0.60, 0.0), (PAD_W, 1.20, PAD_D), p["footing"], sides="SNEWU", per={"U": p["pad"]})

    # Posts with galvanized steel base shoes
    posts = [
        (-PX, PZ_FRONT, 0.14), (PX, PZ_FRONT, 0.14),
        (-PX, PZ_BACK, 0.14), (0.0, PZ_BACK, 0.12), (PX, PZ_BACK, 0.14),
        (-PX, SIDE_Z1, 0.11), (PX, SIDE_Z1, 0.11),
    ]
    for px, pz, pw in posts:
        top_y = roof_under_y(pz) - 0.02
        t.box((px, 0.08, pz), (pw + 0.024, 0.16, pw + 0.024), p["galv"], sides="SNEWU")
        t.box((px, 0.5 * (0.16 + top_y), pz), (pw, top_y - 0.16, pw), p["timber"], sides="SNEW")

    # Front & rear header beams + side tie beams
    yf_beam = roof_under_y(PZ_FRONT) - 0.09
    yb_beam = roof_under_y(PZ_BACK) - 0.08
    t.box((0.0, yf_beam, PZ_FRONT), (2 * PX + 0.14, 0.13, 0.12), p["timber"], sides="SNEWUD")
    t.box((0.0, yb_beam, PZ_BACK), (2 * PX + 0.14, 0.12, 0.12), p["timber"], sides="SNEWUD")
    for sx in (-1, 1):
        yd.beam(t, p["timber"], (sx * PX, yb_beam, PZ_BACK), (sx * PX, yf_beam, PZ_FRONT), 0.11, 0.11)

    # Rear timber windbreak & partial side sightline windscreens
    t.box((0.0, 1.04, PZ_BACK), (3.84, 2.08, 0.06), p["timber"], sides="SNEWU",
          per={"S": p["rear_in"], "N": p["rear_out"]})
    sw_z0, sw_z1 = PZ_BACK + 0.07, SIDE_Z1 - 0.05
    for sx in (-1, 1):
        t.box((sx * PX, 1.04, 0.5 * (sw_z0 + sw_z1)), (0.06, 2.08, sw_z1 - sw_z0), p["timber"], sides="SNEWU",
              per={"E": p["side_screen"], "W": p["side_screen"]})

    # Backward-sloping corrugated metal shed roof (high front +Z -> low rear -Z)
    t.quad([(-ROOF_X, Y_FRONT_U + ROOF_THICK, ROOF_Z), (ROOF_X, Y_FRONT_U + ROOF_THICK, ROOF_Z),
            (ROOF_X, Y_BACK_U + ROOF_THICK, -ROOF_Z), (-ROOF_X, Y_BACK_U + ROOF_THICK, -ROOF_Z)],
           p["roof"].uv(), 0.98)
    t.quad([(ROOF_X, Y_FRONT_U, ROOF_Z), (-ROOF_X, Y_FRONT_U, ROOF_Z),
            (-ROOF_X, Y_BACK_U, -ROOF_Z), (ROOF_X, Y_BACK_U, -ROOF_Z)],
           p["timber"].uv(), 0.68)
    t.face("south", -ROOF_X, ROOF_X, Y_FRONT_U, Y_FRONT_U + ROOF_THICK, ROOF_Z, p["trim"], whole=True, ground=False)
    t.face("north", -ROOF_X, ROOF_X, Y_BACK_U, Y_BACK_U + ROOF_THICK, -ROOF_Z, p["galv"], whole=True, ground=False)
    for gx, sgn in ((-ROOF_X, -1), (ROOF_X, 1)):
        pts = [(gx, Y_BACK_U, -ROOF_Z), (gx, Y_FRONT_U, ROOF_Z),
               (gx, Y_FRONT_U + ROOF_THICK, ROOF_Z), (gx, Y_BACK_U + ROOF_THICK, -ROOF_Z)]
        if sgn > 0:
            pts = [pts[1], pts[0], pts[3], pts[2]]
        t.quad(pts, p["trim"].uv(), 0.88)

    if not far:
        # Upper corner knee braces, rear downpipe, and caged overhead bulkhead light
        for sx in (-1, 1):
            yd.beam(t, p["timber"], (sx * (PX - 0.05), 1.98, PZ_FRONT),
                    (sx * (PX - 0.42), yf_beam - 0.04, PZ_FRONT), 0.07, 0.07)
            yd.beam(t, p["timber"], (sx * PX, 1.98, PZ_FRONT - 0.05),
                    (sx * PX, yf_beam - 0.04, PZ_FRONT - 0.40), 0.07, 0.07)
        t.box((-PX - 0.07, 1.08, -ROOF_Z + 0.14), (0.06, 2.12, 0.06), p["galv"], sides="SNEWU")
        t.box((0.0, 2.31, -0.05), (0.86, 0.10, 0.16), p["galv"], sides="SNEWUD", per={"D": p["lamp"]})


sys.modules["mill_works_shelter"] = oh.Script(os.path.join(HERE, "mill_works_shelter.py"))
ot.build(
    __file__,
    "mill_works_shelter",
    {"": dict(seed=4705)},
    paint,
    model,
    "Tolvermill's 4.0 x 2.0 m Wendwater works bus shelter on the green, painted on one sheet.",
)
