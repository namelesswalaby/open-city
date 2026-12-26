"""Tolvermill 1898 Green Harvest-Festival Pavilion, painted (`mill_festival_pavilion_painted` + `_far`).

Single painted-sheet material (`painted`, 1 image). Keeps the exact 16.40 x 8.80 m open timber
pavilion on its step-free flagstone slab, 12 creek-limestone pier footings with heavy oak posts,
exposed king-post roof trusses & festoon globe lights, barn-red standing-seam gable roof with
central white louvered ridge cupola, 6 weathered-oak communal harvest picnic tables, enclosed east
cream-timber apple-cider & autumn-harvest serving booth (strictly American English & zero dairy),
and exact solid collision shape of `mill_festival_pavilion`.

Run with:  python3 art/build.py mill_festival_pavilion_painted
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.path.insert(0, HERE)

import numpy as np
import oc_painter as op
import oc_painter_signs as sg
import oc_shape as sh
import oc_trade as ot
import oc_yard as yd

X0, X1 = -8.20, 8.20
Z0, Z1 = -4.40, 4.40
Y_EAVE = 3.32
Y_RIDGE = 5.52
BX_STALL = 4.60
POST_XS = (-8.00, -4.85, -1.70, 1.45, 4.60, 8.00)
OVER_X, OVER_Z = 0.50, 0.62


def paint(s, st):
    p = {}

    # Worn creek-flagstone festival paving (wrapped strip, 3.6 x 3.6 m)
    r = p["flags"] = ot.strip(s, "flagstone paving", 3.6, 3.6, px=56)
    op.stone(r, "#979285")
    r.mottle(1.2, 1.2, 0.08)

    # Creek-limestone pier footings
    r = p["stone_pier"] = s.place(80, 96, 0.56, 0.72, name="limestone pier")
    op.stone(r, "#8b867b")
    ot.foot(r, 0.30)

    p["stone_cap"] = ot.flat(s, "limestone pier cap", "#aba69a", 0.07, 48, 48, (0.7, 0.7))
    p["oak"] = yd.planks(s, "heavy oak beam", "#7e5a39", 0.22, 3.0, 0.44, px=56)
    p["oak_dark"] = yd.planks(s, "aged dark oak", "#543b24", 0.18, 2.4, 0.36, px=52)
    p["green"] = ot.flat(s, "heritage green trim", "#284c39", 0.05, 48, 48, (0.8, 0.8))
    p["iron"] = ot.flat(s, "wrought iron", "#2b2f33", 0.06, 32, 32, (0.4, 0.4))
    p["wicker"] = ot.flat(s, "harvest bushel basket", "#c79f62", 0.12, 48, 48, (0.6, 0.6))

    # Barn-red standing-seam metal pavilion gable roof (wrapped strip, 4.0 x 3.2 m)
    r = p["roof_red"] = ot.strip(s, "barn red standing seam", 4.0, 3.2, px=60)
    r.fill("#8f342a")
    r.mottle(1.4, 1.2, 0.10)
    for x in np.arange(0.32, 4.0, 0.32):
        r.shade(r.box(float(x) - 0.02, 0, float(x), 3.2), "#541b14", 0.62)
        r.light(r.box(float(x), 0, float(x) + 0.028, 3.2), "#ba5448", 0.30)
    r.shade(op.ramp(r.noise(1.2, 1.6), 0.58, 0.88), op.SOOT, 0.24)

    r = p["roof_under"] = ot.strip(s, "pavilion roof decking", 3.2, 2.4, px=44)
    r.fill("#6e4f32")
    r.mottle(0.8, 0.6, 0.12)
    for y in np.arange(0.20, 2.4, 0.20):
        r.shade(r.box(0, float(y), 3.2, float(y) + 0.015), "#2e1f12", 0.65)

    # Cream vertical board-and-batten booth walls & gable tympanums
    r = p["booth_wall"] = ot.strip(s, "cream board and batten", 3.4, 3.32, px=56)
    r.fill("#ede7d8")
    r.mottle(1.0, 1.0, 0.07)
    for x in np.arange(0.24, 3.4, 0.24):
        r.shade(r.box(float(x), 0, float(x) + 0.018, 3.32), "#9c9482", 0.50)
        r.light(r.box(float(x) + 0.018, 0, float(x) + 0.04, 3.32), "#ffffff", 0.25)
    ot.foot(r, 0.22)

    r = p["gable"] = s.place(336, 96, 8.4, 2.1, name="pavilion gable")
    r.fill("#ede7d8")
    r.mottle(1.2, 0.7, 0.07)
    for x in np.arange(0.26, 8.4, 0.26):
        r.shade(r.box(float(x), 0, float(x) + 0.02, 2.1), "#9c9482", 0.48)
    r.fill("#284c39", r.box(3.74, 0.56, 4.66, 1.30))
    for ly in np.linspace(0.64, 1.20, 6):
        r.fill("#162b20", r.box(3.80, float(ly), 4.60, float(ly) + 0.04))

    r = p["cupola"] = s.place(128, 80, 1.46, 0.62, name="pavilion cupola louvers")
    r.fill("#ede7d8")
    r.fill("#284c39", r.box(0.24, 0.08, 1.22, 0.54))
    for ly in np.linspace(0.14, 0.48, 5):
        r.fill("#14261c", r.box(0.28, float(ly), 1.18, float(ly) + 0.03))

    # Front festival fascia signboard (5.00 x 0.70 m) & harvest booth menu board (1.94 x 0.78 m)
    r = p["front_sign"] = s.place(440, 64, 5.00, 0.70, name="harvest pavilion sign")
    sg.panel(r, "painted", "HARVEST PAVILION", "#284c39", sub="TOLVERMILL GREEN • EST. 1898", seed=1898)

    r = p["menu_sign"] = s.place(224, 88, 1.94, 0.78, name="cider booth menu")
    r.fill("#284c39")
    sg.frame_of(r, "#ede7d8", 0.045)
    r.fill("#f7f1df", sg.write(r, "ORCHARD CIDER & PIES", "gothic", 0.97, 0.48, 0.13, track=0.04))
    r.fill("#e8c872", sg.write(r, "HOT SPICED APPLE CIDER", "gothic", 0.97, 0.29, 0.095, track=0.04))
    r.fill("#ede7d8", sg.write(r, "ROAST CORN • BERRY PIE", "gothic", 0.97, 0.13, 0.09, track=0.04))

    r = p["lamp"] = s.place(32, 32, 0.20, 0.20, name="festoon globe lamp")
    r.fill("#f9ebb2")
    r.sheet.lamps.append((r, 0.02, 0.02, 0.18, 0.18))
    return p


def add_picnic_table(t, p, cx, cz, far):
    t.box((cx, 0.78, cz), (2.30, 0.08, 0.86), p["oak"], sides="SNEWUD")
    for sz in (-0.72, 0.72):
        t.box((cx, 0.46, cz + sz), (2.30, 0.07, 0.34), p["oak"], sides="SNEWUD")
    for lx in (-0.82, 0.82):
        t.box((cx + lx, 0.40, cz), (0.10, 0.72, 0.80), p["oak_dark"], sides="SNEW")
        if not far:
            t.box((cx + lx, 0.24, cz), (0.10, 0.12, 1.56), p["oak_dark"], sides="SNEWU")


def model(t, p, st, far):
    # 1. Step-free flagstone pavilion slab
    t.box((0.0, 0.03, 0.0), (X1 - X0 + 0.60, 0.06, Z1 - Z0 + 0.80), p["stone_cap"], sides="SNEWU",
          per={"U": p["flags"]})

    # 2. Twelve creek-limestone pier footings, chamfered oak posts & longitudinal eave beams
    for px in POST_XS:
        for pz in (Z0 + 0.26, Z1 - 0.26):
            t.box((px, 0.38, pz), (0.56, 0.72, 0.56), p["stone_pier"], sides="SNEWU")
            t.box((px, 0.76, pz), (0.64, 0.09, 0.64), p["stone_cap"], sides="SNEWUD")
            t.box((px, 0.80 + 0.5 * (Y_EAVE - 0.80), pz), (0.26, Y_EAVE - 0.80, 0.26), p["oak"], sides="SNEW")
    for pz in (Z0 + 0.26, Z1 - 0.26):
        t.box((0.0, Y_EAVE + 0.12, pz), (X1 - X0 + 0.20, 0.26, 0.26), p["oak"], sides="SNEWUD")

    # 3. Barn-red standing-seam gable roof & board-and-batten gable ends
    rx0, rx1 = X0 - OVER_X, X1 + OVER_X
    rz = Z1 + OVER_Z
    slope_dy = (Y_RIDGE - (Y_EAVE + 0.22)) / (Z1 - 0.26)
    y_eave_out = (Y_EAVE + 0.22) - slope_dy * (OVER_Z + 0.26)
    rt = 0.14
    slope_len = math.hypot(rz, Y_RIDGE - y_eave_out)
    uv_top = p["roof_red"].uv(0, 0, rx1 - rx0, slope_len)
    uv_bot = p["roof_under"].uv(0, 0, rx1 - rx0, slope_len)

    t.quad([(rx0, y_eave_out + rt, rz), (rx1, y_eave_out + rt, rz),
            (rx1, Y_RIDGE + rt, 0.0), (rx0, Y_RIDGE + rt, 0.0)], uv_top, 0.98)
    t.quad([(rx1, y_eave_out + rt, -rz), (rx0, y_eave_out + rt, -rz),
            (rx0, Y_RIDGE + rt, 0.0), (rx1, Y_RIDGE + rt, 0.0)], uv_top, 0.96)
    t.quad([(rx1, y_eave_out, rz), (rx0, y_eave_out, rz),
            (rx0, Y_RIDGE, 0.0), (rx1, Y_RIDGE, 0.0)], uv_bot, 0.68)
    t.quad([(rx0, y_eave_out, -rz), (rx1, y_eave_out, -rz),
            (rx1, Y_RIDGE, 0.0), (rx0, Y_RIDGE, 0.0)], uv_bot, 0.68)
    t.face("south", rx0, rx1, y_eave_out, y_eave_out + rt, rz, p["green"], whole=True, ground=False)
    t.face("north", rx0, rx1, y_eave_out, y_eave_out + rt, -rz, p["green"], whole=True, ground=False)
    t.box((0.0, Y_RIDGE + rt + 0.03, 0.0), (rx1 - rx0 + 0.06, 0.10, 0.24), p["roof_red"], sides="SNEWU")

    for gx in (-8.00, 8.00):
        sh.shape(t, p["gable"], [(gx, Y_EAVE + 0.20, -4.22), (gx, Y_EAVE + 0.20, 4.22), (gx, Y_RIDGE, 0.0)],
                 [(0, 0), (8.4, 0), (4.2, 2.1)])
        sh.shape(t, p["gable"], [(gx, Y_EAVE + 0.20, 4.22), (gx, Y_EAVE + 0.20, -4.22), (gx, Y_RIDGE, 0.0)],
                 [(0, 0), (8.4, 0), (4.2, 2.1)])

    # Central white-timber louvered ridge cupola (CX = -1.70, peak 6.65 m)
    cx = -1.70
    t.box((cx, Y_RIDGE + 0.18, 0.0), (1.72, 0.44, 1.72), p["booth_wall"], sides="SNEWU")
    t.box((cx, Y_RIDGE + 0.42, 0.0), (1.84, 0.08, 1.84), p["green"], sides="SNEWUD")
    t.box((cx, Y_RIDGE + 0.74, 0.0), (1.46, 0.62, 1.46), p["cupola"], sides="SNEW")
    sh.frustum(t, p["roof_red"], cx, 0.0, 1.92, 1.92, Y_RIDGE + 1.04, 0.08, 0.08, Y_RIDGE + 1.52,
               top=p["iron"], under=p["green"])
    t.box((cx, Y_RIDGE + 1.68, 0.0), (0.06, 0.34, 0.06), p["iron"], sides="SNEWU")

    # 4. Enclosed East Cider & Autumn Harvest Serving Booth (x = 4.60..8.00, z = -4.14..4.14)
    sx0, sx1, sz0, sz1, sh_h = BX_STALL, 8.00, -4.14, 4.14, Y_EAVE
    t.face("east", sz0, sz1, 0.06, sh_h, sx1, p["booth_wall"])
    if far:
        t.face("north", sx0, sx1, 0.06, sh_h, sz0, p["booth_wall"])
        t.face("south", sx0, sx1, 0.06, sh_h, sz1, p["booth_wall"])
        t.face("west", sz0, sz1, 0.06, sh_h, sx0, p["booth_wall"])
    else:
        t.wall("north", sz0, sx0, sx1, 0.06, sh_h, p["booth_wall"], [(6.30, 1.10, 0.06, 2.22)])
        t.wall("south", sz1, sx0, sx1, 0.06, sh_h, p["booth_wall"], [(6.30, 2.40, 0.98, 2.20)])
        t.wall("west", sx0, sz0, sz1, 0.06, sh_h, p["booth_wall"], [(0.0, 4.20, 0.98, 2.20)])
        # Interior faces of booth walls so serving hatches show a finished room inside
        t.face("west", sz0, sz1, 0.06, sh_h, sx1 - 0.18, p["booth_wall"])
        t.wall("south", sz0 + 0.18, sx0, sx1, 0.06, sh_h, p["booth_wall"], [(6.30, 1.10, 0.06, 2.22)])
        t.wall("north", sz1 - 0.18, sx0, sx1, 0.06, sh_h, p["booth_wall"], [(6.30, 2.40, 0.98, 2.20)])
        t.wall("east", sx0 + 0.18, sz0, sz1, 0.06, sh_h, p["booth_wall"], [(0.0, 4.20, 0.98, 2.20)])

    # Serving counters, propped-open green shutter awnings & booth menu board
    t.box((6.30, 0.98, sz1 + 0.04), (2.56, 0.08, 0.44), p["oak_dark"], sides="SNEWUD")
    t.box((sx0 - 0.06, 0.98, 0.0), (0.52, 0.08, 4.40), p["oak_dark"], sides="SNEWUD")
    t.box((6.30, 2.02, sz1 + 0.46), (2.48, 0.06, 1.00), p["green"], sides="SNEWUD")
    t.box((sx0 - 0.46, 2.02, 0.0), (1.00, 0.06, 4.24), p["green"], sides="SNEWUD")
    t.box((sx0 - 0.04, 2.74, 0.0), (0.08, 0.78, 1.94), p["green"], sides="SNEWUD", per={"W": p["menu_sign"]})

    # 5. Six communal harvest picnic tables & prominent front roof-edge fascia signboard
    for tx in (-5.60, -1.60, 2.10):
        add_picnic_table(t, p, tx, -2.25, far)
        add_picnic_table(t, p, tx, 2.25, far)

    sign_z = Z1 + OVER_Z + 0.06
    sign_y = y_eave_out + 0.36
    t.box((-1.70, sign_y, sign_z), (5.00, 0.70, 0.09), p["green"], sides="SNEWUD", per={"S": p["front_sign"]})

    if far:
        return

    # 6. Exposed king-post roof trusses, knee braces, cider barrels, harvest baskets & festoon globe lights
    for px in POST_XS:
        t.box((px, Y_EAVE + 0.14, 0.0), (0.20, 0.22, Z1 - Z0 - 0.30), p["oak"], sides="SNEWUD")
        kp_h = (Y_RIDGE - 0.10) - (Y_EAVE + 0.22)
        t.box((px, Y_EAVE + 0.22 + 0.5 * kp_h, 0.0), (0.18, kp_h, 0.18), p["oak"], sides="SNEW")
        for sz in (-1.0, 1.0):
            yd.beam(t, p["oak"], (px, Y_EAVE + 0.45, 0.0), (px, Y_EAVE + 1.24, sz * 1.95), 0.13, 0.13)
        for pz, in_sgn in ((Z0 + 0.26, 1.0), (Z1 - 0.26, -1.0)):
            yd.beam(t, p["oak"], (px, Y_EAVE - 0.74, pz), (px, Y_EAVE - 0.06, pz + in_sgn * 0.74), 0.14, 0.14)
            if px <= BX_STALL:
                if px > -8.00:
                    yd.beam(t, p["oak"], (px, Y_EAVE - 0.76, pz), (px - 0.76, Y_EAVE - 0.06, pz), 0.14, 0.14)
                if px < BX_STALL:
                    yd.beam(t, p["oak"], (px, Y_EAVE - 0.76, pz), (px + 0.76, Y_EAVE - 0.06, pz), 0.14, 0.14)

    for bz in (-1.30, -0.35):
        sh.round_wall(t, p["oak_dark"], sx0 + 0.95, bz, 0.28, 0.10, 0.98, 8)
        sh.cap(t, p["oak_dark"], sx0 + 0.95, bz, 0.28, 0.98, 8)
    for bz in (0.75, 1.55):
        t.box((sx0 - 0.04, 1.20, bz), (0.42, 0.36, 0.46), p["wicker"], sides="SNEWU")

    for lz in (-1.95, 1.95):
        for lx in (-6.95, -5.90, -3.80, -2.75, -0.65, 0.40, 2.50, 3.55):
            t.box((lx, Y_EAVE - 0.12, lz), (0.18, 0.18, 0.18), p["lamp"], sides="SNEWUD")


ot.build(
    __file__,
    "mill_festival_pavilion",
    {"": dict(seed=4706)},
    paint,
    model,
    "Tolvermill's 16.4 x 8.8 m 1898 Green Harvest-Festival Pavilion, painted on one sheet.",
)
