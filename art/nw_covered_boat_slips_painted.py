"""NW waterside asset: 4-slip timber-roofed wharf dock (`nw_covered_boat_slips_painted` + `_far`).

Single painted-sheet material (`painted`, 1 image).
Game axes: shore along X, shoreward header wharf at +Z (z = +2.00..+4.80 m), four covered boat
slips opening toward -Z water (z = -4.80..+2.00 m), water surface at y = 0.00 m, deck top at
`y = 0.90 m`.
Features:
  * 16.40 m wide shoreward wharf header on 6 coursed red-brick masonry pier pilings (down to
    y = -5.50 m with stone caps and mossy waterline staining).
  * 5 finger piers (1.00 m wide x 6.80 m long) on 15 treated-timber pilings dividing 4 clear
    2.85 m x 6.80 m slips sized for river skiffs and motorboats, fitted with white dock bumpers
    and cast-iron mooring cleats.
  * 10 heavy timber posts (eaves y = 3.70 m, 3.70 m boat clearance above water) with knee braces
    and exposed king-post trusses carrying a pitched cedar-shingle gable roof (ridge y = 5.45 m),
    American slip plaques (`SLIP 1`..`SLIP 4`), marine dock boxes, life ring, and warm bulkhead
    lamps.

Run with:  python3 art/build.py nw_covered_boat_slips_painted
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.path.insert(0, HERE)

import numpy as np
import oc_painter as op
import oc_painter_signs as sg
import oc_shape as sh
import oc_trade as ot
import oc_yard as yd

DECK_Y = 0.90
BED_Y = -5.50
EAVE_Y = 3.70
RIDGE_Y = 5.45

WHARF_X0, WHARF_X1 = -8.20, 8.20
WHARF_Z0, WHARF_Z1 = 2.00, 4.80
SLIP_Z0 = -4.80

FINGER_XS = (-7.70, -3.85, 0.00, 3.85, 7.70)
FINGER_W = 1.00

ROOF_X0, ROOF_X1 = -8.60, 8.60
ROOF_Z = 5.15
ROOF_THICK = 0.14


def make_solid(b):
    for c, s in solid_boxes():
        b.hit(c, s)
    slope = (RIDGE_Y - EAVE_Y) / 4.20
    y_edge = RIDGE_Y - slope * ROOF_Z
    b.slab(
        [(ROOF_X0, 0.0), (ROOF_X1, 0.0), (ROOF_X1, ROOF_Z), (ROOF_X0, ROOF_Z)],
        y_edge, RIDGE_Y + ROOF_THICK, b.first, solid=True, seen=False,
        bottom_y=[RIDGE_Y, RIDGE_Y, y_edge, y_edge],
        top_y=[RIDGE_Y + ROOF_THICK, RIDGE_Y + ROOF_THICK, y_edge + ROOF_THICK, y_edge + ROOF_THICK],
    )
    b.slab(
        [(ROOF_X0, -ROOF_Z), (ROOF_X1, -ROOF_Z), (ROOF_X1, 0.0), (ROOF_X0, 0.0)],
        y_edge, RIDGE_Y + ROOF_THICK, b.first, solid=True, seen=False,
        bottom_y=[y_edge, y_edge, RIDGE_Y, RIDGE_Y],
        top_y=[y_edge + ROOF_THICK, y_edge + ROOF_THICK, RIDGE_Y + ROOF_THICK, RIDGE_Y + ROOF_THICK],
    )


def solid_boxes():
    boxes = [
        # Shoreward header wharf deck (16.40 x 2.80 m, top at DECK_Y = 0.90 m)
        ((0.0, DECK_Y - 0.12, 0.5 * (WHARF_Z0 + WHARF_Z1)), (WHARF_X1 - WHARF_X0, 0.24, WHARF_Z1 - WHARF_Z0)),
    ]
    # Five walkable finger piers (1.00 x 6.80 m, top at DECK_Y = 0.90 m)
    f_len = WHARF_Z0 - SLIP_Z0
    f_zc = 0.5 * (SLIP_Z0 + WHARF_Z0)
    for fx in FINGER_XS:
        boxes.append(((fx, DECK_Y - 0.12, f_zc), (FINGER_W, 0.24, f_len)))
        # Three treated timber pilings under each finger pier
        for pz in (-4.40, -1.60, 1.20):
            boxes.append(((fx, 0.5 * (BED_Y + 1.22), pz), (0.30, 1.22 - BED_Y, 0.30)))
        # Two heavy timber roof posts per finger alignment
        for pz in (-4.20, 4.20):
            boxes.append(((fx, 0.5 * (DECK_Y + EAVE_Y), pz), (0.26, EAVE_Y - DECK_Y, 0.26)))
    # Six coursed red-brick masonry pier pilings under the shoreward wharf header
    for bx in (-7.70, -4.60, -1.55, 1.55, 4.60, 7.70):
        for bz in (2.45, 4.35):
            boxes.append(((bx, 0.5 * (BED_Y + 0.68), bz), (0.72, 0.68 - BED_Y, 0.72)))
    # Two timber dock gear lockers on the header wharf
    for lx in (-5.75, 5.75):
        boxes.append(((lx, DECK_Y + 0.28, 4.25), (1.35, 0.56, 0.58)))
    return boxes


def paint(s, st):
    p = {}

    # Wharf & finger plank deck strip (wrapped, 3.2 x 3.2 m)
    r = p["deck"] = ot.strip(s, "wharf timber deck", 3.2, 3.2, px=64)
    r.fill("#866b4e")
    r.mottle(0.9, 0.9, 0.14)
    r.mottle(0.45, 0.05, 0.12)
    plank = 0.16
    y = 0.0
    idx = 0
    while y < 3.20 - 1e-4:
        tone = ("#917456", "#7d6246", "#987c5d", "#755b40")[idx % 4]
        r.fill(tone, r.box(0, y + 0.008, 3.20, min(3.20, y + plank - 0.008)), 0.45)
        r.shade(r.box(0, y, 3.20, y + 0.014), "#271b10", 0.78)
        r.light(r.box(0, y + 0.015, 3.20, y + 0.028), "#c7b194", 0.20)
        for nx in np.arange(0.32, 3.20, 0.80):
            r.fill("#363532", r.oval(float(nx), y + 0.05, 0.014, 0.014))
            r.fill("#363532", r.oval(float(nx), min(3.18, y + plank - 0.05), 0.014, 0.014))
        y += plank
        idx += 1

    # Coursed red-brick piling with mossy waterline & wet silt base (0.72 m wide x 6.18 m tall)
    bh = 0.68 - BED_Y
    wl = -BED_Y
    r = p["brick_pier"] = s.place(96, 320, 0.72, bh, name="brick wharf piling")
    op.brick(r, "#8c4a3a", lively=0.32)
    r.shade(1 - op.ramp(r.Y, wl - 1.4, wl + 0.08), "#1c221b", 0.65)
    algae = np.exp(-((r.Y - (wl - 0.05)) / 0.26) ** 2) * (0.5 + 0.5 * r.noise(0.10, 0.14))
    r.fill("#3b522e", algae, 0.80)
    r.light(np.exp(-((r.Y - (wl + 0.22)) / 0.09) ** 2) * np.ones_like(r.X), "#d4cdba", 0.26)
    r.fill("#b8b2a2", r.box(0, bh - 0.14, 0.72, bh))  # dressed stone pier cap

    # Treated timber piling (0.30 m x 6.72 m)
    th = 1.22 - BED_Y
    r = p["timber_pile"] = s.place(48, 320, 0.30, th, name="timber slip piling")
    r.fill("#58402b")
    r.mottle(0.07, 1.0, 0.16)
    r.shade(1 - op.ramp(r.Y, wl - 1.3, wl + 0.05), "#1a2219", 0.68)
    r.fill("#3b522e", np.exp(-((r.Y - (wl - 0.04)) / 0.24) ** 2) * (0.55 + 0.45 * r.noise(0.08, 0.15)), 0.78)
    r.light(np.exp(-((r.Y - (wl + 0.20)) / 0.08) ** 2) * np.ones_like(r.X), "#cfc8b4", 0.26)
    r.fill("#2e3338", r.box(0, th - 0.08, 0.30, th))

    # Dock skirt / stringer with white marine rub-bumper strip
    r = p["skirt"] = s.place(320, 32, 6.80, 0.24, name="slip bumper skirt")
    r.fill("#664b33")
    r.mottle(1.2, 0.08, 0.14)
    r.fill("#e6e3da", r.box(0, 0.09, 6.80, 0.17), 0.90)
    r.shade(r.box(0, 0.07, 6.80, 0.09), "#221810", 0.65)
    for bx in np.linspace(0.3, 6.5, 14):
        r.fill("#5a5f64", r.oval(float(bx), 0.13, 0.018, 0.018))

    # Heavy timber posts, beams & trusses
    p["timber"] = yd.planks(s, "heavy timber beam", "#755538", 0.24, 3.2, 0.48, px=56)
    p["timber_dark"] = yd.planks(s, "dark timber brace", "#593f28", 0.18, 2.4, 0.36, px=48)

    # Cedar-shingle pitched roof (wrapped strip, 4.0 x 3.0 m)
    r = p["roof"] = ot.strip(s, "cedar shingle roof", 4.0, 3.0, px=64)
    op.shingles(r, "#59483b", 0.22, 0.30)
    r.shade(op.ramp(r.noise(1.4, 1.8), 0.52, 0.86), "#2e3628", 0.35)
    r.fill("#5d6e3f", op.ramp(r.noise(0.8, 0.5, 3), 0.66, 0.86) * (1 - 0.6 * op.ramp(r.Y, 0, 3.0)), 0.42)

    r = p["soffit"] = ot.strip(s, "timber roof underside", 3.2, 2.4, px=44)
    r.fill("#6f5237")
    r.mottle(0.8, 0.6, 0.12)
    for y in np.arange(0.20, 2.40, 0.20):
        r.shade(r.box(0, float(y), 3.2, float(y) + 0.016), "#2c1e12", 0.65)

    # Board-and-batten gable end planks
    r = p["gable"] = s.place(256, 96, 8.4, 1.8, name="gable board and batten")
    r.fill("#7b5b3d")
    r.mottle(1.2, 0.6, 0.14)
    for x in np.arange(0.22, 8.4, 0.22):
        r.shade(r.box(float(x), 0, float(x) + 0.02, 1.8), "#332214", 0.65)
        r.light(r.box(float(x) + 0.02, 0, float(x) + 0.05, 1.8), "#a68463", 0.22)
    # Louvered gable peak vent
    r.fill("#3d4d42", r.box(3.75, 0.55, 4.65, 1.25))
    for vy in np.linspace(0.63, 1.15, 6):
        r.fill("#1d241f", r.box(3.82, float(vy), 4.58, float(vy) + 0.04))

    # Slip number plaques (`SLIP 1`..`SLIP 4`) + Wharf title board (`WHARF SLIPS • NO WAKE`)
    for idx in range(1, 5):
        r = p[f"slip_{idx}"] = s.place(112, 40, 1.10, 0.36, name=f"slip {idx} plaque")
        r.fill("#22382c")
        sg.frame_of(r, "#e8e2d2", 0.03)
        m = sg.write(r, f"SLIP {idx}", "gothic", 0.55, 0.09, 0.18, track=0.06)
        r.fill("#f5efe0", m)

    r = p["wharf_sign"] = s.place(256, 48, 3.20, 0.48, name="wharf header sign")
    r.fill("#22382c")
    sg.frame_of(r, "#e8e2d2", 0.035)
    r.fill("#f5efe0", sg.write(r, "COVERED BOAT SLIPS • NO WAKE", "gothic", 1.60, 0.14, 0.20, track=0.05))

    # Marine dock locker chest, orange ring buoy, cast-iron cleats, and caged bulkhead lamp
    r = p["locker"] = s.place(128, 64, 1.35, 0.56, name="dock gear locker")
    r.fill("#d9d4c7")
    r.mottle(0.4, 0.25, 0.08)
    r.raised(0.05, 0.06, 1.30, 0.48, 0.03)
    r.fill("#2e3338", r.box(0.60, 0.36, 0.75, 0.46))
    r.fill("#22382c", sg.write(r, "LIFE JACKETS & LINES", "gothic", 0.675, 0.18, 0.09, track=0.04))

    r = p["buoy"] = s.place(64, 64, 0.56, 0.56, name="life ring buoy")
    r.fill("#755538")
    ring = np.clip(r.oval(0.28, 0.28, 0.25, 0.25) - r.oval(0.28, 0.28, 0.13, 0.13), 0, 1)
    r.fill("#d95326", ring)
    for band in (r.box(0.24, 0.02, 0.32, 0.54), r.box(0.02, 0.24, 0.54, 0.32)):
        r.fill("#f4f0e6", ring * band)

    r = p["lamp"] = s.place(36, 36, 0.24, 0.24, name="marine bulkhead lamp")
    r.fill("#2b2f33")
    r.fill("#" if False else "#ffebb5", r.oval(0.12, 0.12, 0.09, 0.09))
    r.sheet.lamps.append((r, 0.03, 0.03, 0.21, 0.21))

    p["iron"] = ot.flat(s, "cast iron", "#25292e", 0.08, 32, 32, (0.4, 0.4))
    p["stone_cap"] = ot.flat(s, "stone pier cap", "#b8b2a2", 0.08, 32, 32, (0.7, 0.7))
    return p


def add_cleat(t, p, cx, y, cz):
    t.box((cx, y + 0.02, cz), (0.12, 0.04, 0.22), p["iron"], sides="SNEWU")
    t.box((cx, y + 0.085, cz), (0.08, 0.04, 0.36), p["iron"], sides="SNEWUD")


def add_pitched_roof(t, p, far):
    slope = (RIDGE_Y - EAVE_Y) / 4.20
    y_edge = RIDGE_Y - slope * ROOF_Z
    for sgn in (-1.0, 1.0):
        z_in, y_in = 0.0, RIDGE_Y
        z_out, y_out = sgn * ROOF_Z, y_edge
        # Top shingle face (pts: bottom-left, bottom-right, top-right, top-left as seen from above/outward)
        if sgn < 0:  # -Z north-facing slope (viewer at -Z looking +Z: left is +X, right is -X)
            top_pts = [(ROOF_X1, y_out + ROOF_THICK, z_out), (ROOF_X0, y_out + ROOF_THICK, z_out),
                       (ROOF_X0, y_in + ROOF_THICK, z_in), (ROOF_X1, y_in + ROOF_THICK, z_in)]
            bot_pts = [(ROOF_X0, y_out, z_out), (ROOF_X1, y_out, z_out),
                       (ROOF_X1, y_in, z_in), (ROOF_X0, y_in, z_in)]
            eave_way = "north"
        else:        # +Z south-facing slope (viewer at +Z looking -Z: left is -X, right is +X)
            top_pts = [(ROOF_X0, y_out + ROOF_THICK, z_out), (ROOF_X1, y_out + ROOF_THICK, z_out),
                       (ROOF_X1, y_in + ROOF_THICK, z_in), (ROOF_X0, y_in + ROOF_THICK, z_in)]
            bot_pts = [(ROOF_X1, y_out, z_out), (ROOF_X0, y_out, z_out),
                       (ROOF_X0, y_in, z_in), (ROOF_X1, y_in, z_in)]
            eave_way = "south"
        uv_top = p["roof"].uv(0, 0, ROOF_X1 - ROOF_X0, math.hypot(ROOF_Z, RIDGE_Y - y_edge))
        uv_bot = p["soffit"].uv(0, 0, ROOF_X1 - ROOF_X0, math.hypot(ROOF_Z, RIDGE_Y - y_edge))
        t.quad(top_pts, uv_top, 1.0)
        t.quad(bot_pts, uv_bot, 0.72)
        t.face(eave_way, ROOF_X0, ROOF_X1, y_out, y_out + ROOF_THICK, z_out, p["timber_dark"], whole=True, ground=False)
        # Gable rake edges at west & east ends
        for gx, out_x in ((ROOF_X0, -1), (ROOF_X1, 1)):
            if (out_x < 0 and sgn > 0) or (out_x > 0 and sgn < 0):
                pts = [(gx, y_in, z_in), (gx, y_out, z_out), (gx, y_out + ROOF_THICK, z_out), (gx, y_in + ROOF_THICK, z_in)]
            else:
                pts = [(gx, y_out, z_out), (gx, y_in, z_in), (gx, y_in + ROOF_THICK, z_in), (gx, y_out + ROOF_THICK, z_out)]
            t.quad(pts, p["timber_dark"].uv(), 0.88)

    # Ridge cap beam
    t.box((0.0, RIDGE_Y + ROOF_THICK + 0.03, 0.0), (ROOF_X1 - ROOF_X0 + 0.06, 0.08, 0.24), p["timber_dark"], sides="SNEWU")

    # Board-and-batten gable tympanum triangles at x = ±7.70 m (3-vertex triangles, no duplicate corners)
    for gx in (-7.70, 7.70):
        sh.shape(t, p["gable"], [
            (gx, EAVE_Y, -4.20), (gx, EAVE_Y, 4.20), (gx, RIDGE_Y, 0.0)
        ], [(0.0, 0.0), (8.4, 0.0), (4.2, 1.75)])
        sh.shape(t, p["gable"], [
            (gx, EAVE_Y, 4.20), (gx, EAVE_Y, -4.20), (gx, RIDGE_Y, 0.0)
        ], [(0.0, 0.0), (8.4, 0.0), (4.2, 1.75)])


def model(t, p, st, far):
    # 1. Shoreward header wharf deck (z = +2.00..+4.80, x = -8.20..+8.20, top y = 0.90)
    t.box((0.0, DECK_Y - 0.12, 0.5 * (WHARF_Z0 + WHARF_Z1)),
          (WHARF_X1 - WHARF_X0, 0.24, WHARF_Z1 - WHARF_Z0),
          p["skirt"], sides="SNEWUD", per={"U": p["deck"], "D": p["timber_dark"]})

    # 2. Six coursed red-brick masonry pier pilings under shoreward wharf header
    bh = 0.68 - BED_Y
    bcy = 0.5 * (BED_Y + 0.68)
    for bx in (-7.70, -4.60, -1.55, 1.55, 4.60, 7.70):
        for bz in (2.45, 4.35):
            t.box((bx, bcy, bz), (0.72, bh, 0.72), p["brick_pier"], sides="SNEWU", per={"U": p["stone_cap"]})

    # 3. Five finger piers (x = -7.70, -3.85, 0.0, +3.85, +7.70, z = -4.80..+2.00, top y = 0.90)
    f_len = WHARF_Z0 - SLIP_Z0
    f_zc = 0.5 * (SLIP_Z0 + WHARF_Z0)
    th = 1.22 - BED_Y
    tcy = 0.5 * (BED_Y + 1.22)
    for fx in FINGER_XS:
        t.box((fx, DECK_Y - 0.12, f_zc), (FINGER_W, 0.24, f_len),
              p["skirt"], sides="SNEWUD", per={"U": p["deck"], "D": p["timber_dark"]})
        # Three treated-timber pilings per finger pier
        for pz in (-4.40, -1.60, 1.20):
            t.box((fx, tcy, pz), (0.30, th, 0.30), p["timber_pile"], sides="SNEWU", per={"U": p["iron"]})
        # Heavy timber roof posts rising from DECK_Y (0.90) to EAVE_Y (3.70)
        for pz in (-4.20, 4.20):
            t.box((fx, 0.5 * (DECK_Y + EAVE_Y), pz), (0.24, EAVE_Y - DECK_Y, 0.24), p["timber"], sides="SNEW")

    # 4. Longitudinal eave beams & transverse tie beams
    for pz in (-4.20, 4.20):
        t.box((0.0, EAVE_Y - 0.11, pz), (16.20, 0.22, 0.24), p["timber"], sides="SNEWUD")
    for fx in FINGER_XS:
        t.box((fx, EAVE_Y - 0.10, 0.0), (0.20, 0.20, 8.40), p["timber"], sides="SNEWUD")

    # 5. Pitched cedar-shingle gable roof
    add_pitched_roof(t, p, far)

    # 6. Slip number plaques (`SLIP 1`..`SLIP 4`) hung below waterward (-Z) eave beam + wharf sign below +Z eave beam
    slip_mids = (-5.775, -1.925, 1.925, 5.775)
    for idx, sx in enumerate(slip_mids, start=1):
        t.box((sx, EAVE_Y - 0.36, -4.22), (1.10, 0.36, 0.06), p["timber_dark"], sides="SNEWUD",
              per={"N": p[f"slip_{idx}"]})
    t.box((0.0, EAVE_Y - 0.42, 4.22), (3.20, 0.48, 0.06), p["timber_dark"], sides="SNEWUD",
          per={"S": p["wharf_sign"]})

    if far:
        return

    # 7. Near-detail knee braces, king-post truss struts, cleats, gear lockers, life buoy & bulkhead lamps
    for fx in FINGER_XS:
        # King post & diagonal rafters inside open roof hall
        kp_h = RIDGE_Y - EAVE_Y
        t.box((fx, EAVE_Y + 0.5 * kp_h, 0.0), (0.16, kp_h, 0.16), p["timber_dark"], sides="SNEW")
        for sgn in (-1.0, 1.0):
            yd.beam(t, p["timber_dark"], (fx, EAVE_Y + 0.18, 0.0), (fx, EAVE_Y + 0.85, sgn * 2.10), 0.11, 0.11)
        for pz, in_sgn in ((-4.20, 1.0), (4.20, -1.0)):
            yd.beam(t, p["timber_dark"], (fx, EAVE_Y - 0.80, pz), (fx, EAVE_Y - 0.14, pz + in_sgn * 0.72), 0.11, 0.11)
        if fx > FINGER_XS[0]:
            for pz in (-4.20, 4.20):
                yd.beam(t, p["timber_dark"], (fx, EAVE_Y - 0.76, pz), (fx - 0.72, EAVE_Y - 0.14, pz), 0.11, 0.11)
        if fx < FINGER_XS[-1]:
            for pz in (-4.20, 4.20):
                yd.beam(t, p["timber_dark"], (fx, EAVE_Y - 0.76, pz), (fx + 0.72, EAVE_Y - 0.14, pz), 0.11, 0.11)

        # Sub-deck sway bracing & mooring cleats along finger edges
        yd.beam(t, p["timber_dark"], (fx, -0.35, -4.40), (fx, DECK_Y - 0.24, -1.60), 0.10, 0.07)
        for cz in (-3.60, -0.60):
            if fx < FINGER_XS[-1]:
                add_cleat(t, p, fx + 0.38, DECK_Y, cz)
            if fx > FINGER_XS[0]:
                add_cleat(t, p, fx - 0.38, DECK_Y, cz)

    # Marine dock lockers on shoreward header wharf
    for lx in (-5.75, 5.75):
        t.box((lx, DECK_Y + 0.28, 4.25), (1.35, 0.56, 0.58), p["locker"], sides="SNEWU")

    # Life ring buoy mounted on central post & 5 warm bulkhead lights along underside of tie beams
    t.box((0.0, DECK_Y + 1.45, 4.04), (0.52, 0.52, 0.08), p["buoy"], sides="SNEWUD")
    for fx in FINGER_XS:
        t.box((fx, EAVE_Y - 0.24, 1.85), (0.22, 0.10, 0.22), p["lamp"], sides="SNEWD")


sys.modules["its own walls"] = sh.own_solid("_own_solid", [], extra=make_solid)
ot.build(
    __file__,
    "its own walls",
    {"": dict(seed=4602)},
    paint,
    model,
    "NW 4-slip timber-roofed wharf dock (16.4 x 10.3 m, deck y = 0.9 m above water y = 0) on "
    "coursed red-brick wharf piers and treated-timber slip pilings down to -5.5 m.",
)
