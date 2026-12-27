"""The painted Oxgate Beepis Cereal Works wedge-shaped packaging hall: today's `oxgate_beepis_packaging`
(213.5 x 249.1 x 13.2 m right-triangle wedge between Market Road and Mill Street) drawn the painted way on `oc_trade`
and `oc_shape`.

Warm red-brick industrial hall with tall steel-sash factory windows along Mill Street (+X) and Market Road, ten
saw-tooth north-light roof monitors glowing at night, eight lorry loading-dock doors with concrete apron, rubber
bumpers and cantilevered steel canopies across the wide South (+Z) end, the elevated steel conveyor-bridge collar
square to the Market Road diagonal (`z = -68.4`), and blank cream fascia boards on East and South.

Run with:  python3 art/build.py oxgate_beepis_packaging_painted
"""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import oc_painter as op
import oc_shape as sh
import oc_trade as ot

BRICK, BRICK_DARK, MORTAR = "#8d493b", "#6b352b", "#9a6658"
CONCRETE, LIMESTONE, ROOF, SAW_ROOF = "#9c9990", "#cac4b6", "#42474c", "#51575d"
STEEL, STEEL_LIGHT, STEEL_DARK = "#495057", "#848c94", "#2c3136"
DOOR, BUMPER, PANEL = "#3e464d", "#202224", "#eee8da"

X_E = 107.5
X_W = -107.5
Z_N = -129.1
Z_S = 129.1
Z_WALL_S = 126.4
Z_NOSE = -120.0
H_WALL = 9.00
H_PARA = 9.92


def diag_x(z):
    t = (z - Z_N) / (Z_S - Z_N)
    return X_E - (X_E - X_W) * t


def brick_base(r):
    r.blocks(BRICK, 0.48, 0.18, 0.024, MORTAR, vary=0.045,
             tints=("#824235", "#975042", "#7d3e32", "#914c3e"), chance=0.34, lip=0.04)
    r.mottle(2.2, 1.4, 0.075)


def paint_bay_strip(r, mode):
    """16.0 m wide x 9.92 m high repeating factory wall strip.
    Pilasters sit at u = 0/16; bay center is u = 8.0.
    mode == 'window': tall Mill Street / Market Road factory window band (10.60 x 4.40 m, y = 3.20..7.60).
    mode == 'dock': South lorry dock roll-up door (3.80 x 3.70 m, y = 1.10..4.80) + transom window + bumpers."""
    brick_base(r)
    # Concrete plinth (0.0 .. 1.00 m), dark brick parapet (9.00 .. 9.76 m) & limestone coping (9.76 .. 9.92 m)
    r.fill(CONCRETE, r.box(0, 0, 16.0, 1.00))
    for jx in (4.0, 8.0, 12.0):
        r.shade(r.box(jx - 0.025, 0, jx + 0.025, 1.00), "#5b5850", 0.55)
    r.fill(BRICK_DARK, r.box(0, H_WALL, 16.0, 9.76))
    r.fill(LIMESTONE, r.box(0, 9.76, 16.0, H_PARA))
    r.shade(r.box(0, H_WALL - 0.20, 16.0, H_WALL), "#2b1611", 0.44)

    # Brick pilasters at u = 0..0.46 and 15.54..16.0
    for px0, px1 in ((0.0, 0.46), (15.54, 16.0)):
        r.fill(BRICK_DARK, r.box(px0, 1.00, px1, H_WALL), 0.72)
    r.light(r.box(0.46, 1.00, 0.54, H_WALL), "#d8a892", 0.18)
    r.shade(r.box(15.42, 1.00, 15.54, H_WALL), "#2b1510", 0.42)

    if mode == "window":
        # Tall 10.60 x 4.40 m steel-sash factory window centered at u = 8.0 (y = 3.20..7.60) + limestone sill
        r.fill(LIMESTONE, r.box(2.58, 3.00, 13.42, 3.20))
        r.shade(r.box(2.64, 2.82, 13.36, 3.00), "#3c2c22", 0.44)
        ot.glazing(r, 2.70, 3.20, 13.30, 7.60, panes=6, frame=STEEL_DARK, lit=True)
        for ty in (4.66, 6.12):
            r.fill(STEEL_DARK, r.box(2.70, ty - 0.04, 13.30, ty + 0.04))
    else:
        # Lorry loading dock door centered at u = 8.0 (3.80 m wide, y = 1.10..4.80) + canopy shadow + upper sash
        r.shade(r.box(5.25, 4.55, 10.75, 5.08), "#1a1412", 0.56)
        r.fill(STEEL_DARK, r.box(5.98, 1.08, 10.02, 4.88))
        r.fill(DOOR, r.box(6.10, 1.10, 9.90, 4.80))
        for ry in np.arange(1.46, 4.76, 0.46):
            r.shade(r.box(6.12, ry - 0.03, 9.88, ry + 0.01), "#1d2227", 0.65)
            r.light(r.box(6.12, ry + 0.01, 9.88, ry + 0.04), "#8c969f", 0.24)
        for vx in (7.05, 8.45):
            op.pane(r, vx, 2.55, vx + 0.50, 2.88, lights=False)
        for bx in (5.84, 10.16):
            r.fill(BUMPER, r.box(bx - 0.14, 0.86, bx + 0.14, 1.42))
        # High clerestory transom above canopy (y = 6.20..7.90)
        r.fill(LIMESTONE, r.box(4.60, 6.04, 11.40, 6.20))
        ot.glazing(r, 4.70, 6.20, 11.30, 7.90, panes=4, frame=STEEL_DARK, lit=True)

    r.shade((1 - op.ramp(r.Y, 0.0, 2.0)) * (0.4 + 0.6 * r.noise(1.5, 0.8)), "#382a20", 0.48)
    r.shade(op.ramp(r.Y, H_WALL - 1.1, H_PARA) * (0.45 + 0.55 * r.noise(1.6, 0.6)), op.SOOT, 0.32)
    for dx in (2.1, 7.4, 12.9):
        r.drip(dx, H_PARA - 0.14, float(r.rng.uniform(1.0, 3.2)), 0.22, "#44352c", 0.30)
    r.mottle(0.18, 0.18, 0.022, warm=False)


def paint(s, st):
    p = {}
    p["win_strip"] = r = ot.strip(s, "mill street window wall", 16.0, H_PARA, px=54)
    paint_bay_strip(r, mode="window")
    p["dock_strip"] = r = ot.strip(s, "south lorry dock wall", 16.0, H_PARA, px=54)
    paint_bay_strip(r, mode="dock")

    # Saw-tooth north-light vertical glazed clerestory face (16.0 m repeating x 3.40 m high)
    p["saw_glass"] = r = ot.strip(s, "sawtooth north glazing", 16.0, 3.40, px=54)
    r.fill(STEEL)
    for k in range(int(16.0 / 0.34)):
        r.shade(r.box(k * 0.34, 0, k * 0.34 + 0.12, 3.40), "#272c31", 0.32)
    ot.glazing(r, 0.35, 0.42, 15.65, 3.08, panes=6, frame=STEEL_DARK, lit=True)
    r.shade(r.box(0, 3.08, 16.0, 3.40), "#1b1f24", 0.50)

    # Saw-tooth sloped standing-seam metal roof (16.0 m repeating x 18.3 m slope)
    p["saw_roof"] = r = ot.block(s, "sawtooth sloped roof", 16.0, 18.3, px=10)
    r.fill(SAW_ROOF)
    r.mottle(2.5, 3.0, 0.11, warm=False)
    for sx in np.arange(0.8, 16.0, 0.8):
        r.shade(r.box(sx - 0.04, 0, sx + 0.03, 18.3), "#2c3136", 0.42)
    r.shade(1 - op.ramp(r.Y, 0.0, 2.5), "#262a2e", 0.35)

    p["saw_cheek"] = r = ot.block(s, "sawtooth end cheek", 18.0, 3.40, px=12)
    r.fill(SAW_ROOF)
    r.mottle(1.8, 0.8, 0.10, warm=False)
    for k in range(int(18.0 / 0.40)):
        r.shade(r.box(k * 0.40, 0, k * 0.40 + 0.14, 3.40), "#2f343a", 0.34)

    # Conveyor bridge portal backing (3.80 x 4.30 m): dark industrial opening with conveyor belt rollers & dust flap
    p["portal"] = r = ot.block(s, "conveyor collar portal", 3.80, 4.30, px=28)
    r.fill("#16191d")
    r.fill(STEEL, r.box(0.30, 0.15, 3.50, 0.85))
    for rx in np.arange(0.45, 3.40, 0.35):
        r.fill(STEEL_LIGHT, r.box(rx, 0.52, rx + 0.18, 0.78))
    # Heavy rubber draft strips inside conveyor opening
    for sx in np.arange(0.42, 3.35, 0.42):
        r.fill("#282d33", r.box(sx, 0.90, sx + 0.34, 3.85), 0.85)
    r.raised(0.08, 0.08, 3.72, 4.22, 0.06, sunk=True)

    # Blank cream industrial sign panel (26.0 x 2.00 m): zero words
    p["sign"] = r = ot.block(s, "blank sign panel", 26.0, 2.00, px=18)
    r.fill(PANEL)
    r.mottle(2.2, 0.5, 0.07)
    r.fill(STEEL_DARK, r.box(0, 0, 26.0, 0.11) + r.box(0, 1.89, 26.0, 2.00)
           + r.box(0, 0, 0.12, 2.00) + r.box(25.88, 0, 26.0, 2.00))
    r.raised(0.24, 0.20, 25.76, 1.80, 0.05, sunk=True)
    for bx in (0.55, 8.8, 17.2, 25.45):
        for by in (0.30, 1.70):
            r.fill(STEEL, r.oval(bx, by, 0.06, 0.06))
            r.drip(bx, by - 0.06, 0.28, 0.06, op.RUST, 0.35)

    p["plain_nose"] = r = ot.block(s, "blunted north nose", 7.6, H_PARA, px=18)
    brick_base(r)
    r.fill(CONCRETE, r.box(0, 0, 7.6, 1.00))
    r.fill(BRICK_DARK, r.box(0, H_WALL, 7.6, 9.76))
    r.fill(LIMESTONE, r.box(0, 9.76, 7.6, H_PARA))
    r.shade(1 - op.ramp(r.Y, 0.0, 1.8), "#382a20", 0.45)

    p["apron"] = r = ot.strip(s, "dock concrete apron", 16.0, 1.10, px=24)
    r.fill(CONCRETE)
    r.mottle(1.5, 0.4, 0.12, warm=False)
    r.fill("#c59c32", r.box(0, 0.96, 16.0, 1.10), 0.72)
    r.shade(1 - op.ramp(r.Y, 0.0, 0.45), "#3b352d", 0.50)

    p["roof"] = r = ot.block(s, "flat tar roof", 36.0, 36.0, px=5)
    r.fill(ROOF)
    r.mottle(4.5, 4.5, 0.14, warm=False)

    p["limestone"] = ot.flat(s, "limestone coping", LIMESTONE, 0.10)
    p["steel_l"] = ot.flat(s, "collar steel", STEEL_LIGHT, 0.10)
    p["steel_d"] = ot.flat(s, "dark steel", STEEL_DARK, 0.10)
    p["conc_f"] = ot.flat(s, "plain concrete", CONCRETE, 0.12)
    return p


def add_rot_slab(t, r, poly4, y0, y1, far=False, r_front=None):
    """Extrude a 4-corner horizontal polygon [p0, p1, p2, p3] (ordered so p0->p1 is along tangent, p1->p2 outward)
    from y0 to y1."""
    # poly4 = [(x0,z0), (x1,z1), (x2,z2), (x3,z3)] where 0-1 is inner, 3-2 is outer, 1-2 is SW side, 3-0 is NE side
    # Check top face (+Y): [(x3,y1,z3), (x2,y1,z2), (x1,y1,z1), (x0,y1,z0)]
    # In Market Road collar: tx < 0, tz > 0; nx < 0, nz < 0.
    # (p2 - p3) = (u1-u0)*(tx, tz), (p0 - p3) = (v0-v1)*(nx, nz).
    # Cross product Y = dx1*dz2 - dz1*dx2: let's compute dynamically and flip if Y < 0 so winding is ALWAYS outward!
    def emit(pts, piece, mw=1.0, mh=0.7):
        sh.shape(t, piece, pts, [(0, 0), (mw, 0), (mw, mh), (0, mh)])

    cx = sum(q[0] for q in poly4) / 4.0
    cz = sum(q[1] for q in poly4) / 4.0
    cy = (y0 + y1) / 2.0

    def outward_quad(a, b, ya, yb, piece, mw=1.0, mh=0.7):
        pts = [(a[0], ya, a[1]), (b[0], ya, b[1]), (b[0], yb, b[1]), (a[0], yb, a[1])]
        p0, p1, p3 = np.array(pts[0]), np.array(pts[1]), np.array(pts[3])
        n = np.cross(p1 - p0, p3 - p0)
        mid = np.array([(a[0] + b[0]) / 2.0 - cx, (ya + yb) / 2.0 - cy, (a[1] + b[1]) / 2.0 - cz])
        if np.dot(n, mid) < 0:
            pts = [pts[1], pts[0], pts[3], pts[2]]
        emit(pts, piece, mw, mh)

    # Outer face (2-3), SW face (1-2), NE face (3-0)
    w_front = math.hypot(poly4[2][0] - poly4[3][0], poly4[2][1] - poly4[3][1])
    w_side = math.hypot(poly4[2][0] - poly4[1][0], poly4[2][1] - poly4[1][1])
    outward_quad(poly4[3], poly4[2], y0, y1, r_front or r, w_front if r_front else 1.0, (y1 - y0) if r_front else 0.7)
    outward_quad(poly4[1], poly4[2], y0, y1, r, min(1.0, w_side), 0.7)
    outward_quad(poly4[3], poly4[0], y0, y1, r, min(1.0, w_side), 0.7)
    # Top & bottom faces
    top = [(q[0], y1, q[1]) for q in poly4]
    if np.cross(np.array(top[1]) - np.array(top[0]), np.array(top[3]) - np.array(top[0]))[1] < 0:
        top = top[::-1]
    emit(top, r)
    if not far:
        bot = [(q[0], y0, q[1]) for q in poly4]
        if np.cross(np.array(bot[1]) - np.array(bot[0]), np.array(bot[3]) - np.array(bot[0]))[1] > 0:
            bot = bot[::-1]
        emit(bot, r)


def model(t, p, st, far):
    x_nose = diag_x(Z_NOSE)
    x_sw = diag_x(Z_WALL_S)

    # 1. Four outer walls of the blunted wedge (0.0 .. H_PARA) & flat roof deck
    t.face("east", Z_NOSE, Z_WALL_S, 0.0, H_PARA, X_E, p["win_strip"], A1=122.0)
    # South wall split at pilasters -63 and +65 so the 8 dock doors sit at -55, -39, -23, -7, 9, 25, 41, 57
    t.face("south", x_sw, -63.0, 0.0, H_PARA, Z_WALL_S, p["win_strip"], A0=-95.0)
    t.face("south", -63.0, 65.0, 0.0, H_PARA, Z_WALL_S, p["dock_strip"], A0=-63.0)
    t.face("south", 65.0, X_E, 0.0, H_PARA, Z_WALL_S, p["win_strip"], A0=65.0)
    t.face("north", x_nose, X_E, 0.0, H_PARA, Z_NOSE, p["plain_nose"], whole=True)
    # Hypotenuse wall along Market Road (facing NW: left is NE nose, right is SW corner)
    L_hyp = math.hypot(x_sw - x_nose, Z_WALL_S - Z_NOSE)
    sh.shape(t, p["win_strip"],
             [(x_nose, 0.0, Z_NOSE), (x_sw, 0.0, Z_WALL_S), (x_sw, H_PARA, Z_WALL_S), (x_nose, H_PARA, Z_NOSE)],
             [(0.0, 0.0), (L_hyp, 0.0), (L_hyp, H_PARA), (0.0, H_PARA)])

    y_rf = H_PARA if far else 9.30
    sh.shape(t, p["roof"],
             [(x_sw, y_rf, Z_WALL_S), (X_E, y_rf, Z_WALL_S), (X_E, y_rf, Z_NOSE), (x_nose, y_rf, Z_NOSE)],
             [(0, 0), (36, 0), (36, 36), (0, 36)], 1.0)
    if not far:
        t.flat_up(X_E - 0.68, X_E, Z_NOSE, Z_WALL_S, H_PARA, p["limestone"], whole=True)
        t.flat_up(x_sw, X_E, Z_WALL_S - 0.68, Z_WALL_S, H_PARA, p["limestone"], whole=True)
        t.flat_up(x_nose, X_E, Z_NOSE, Z_NOSE + 0.60, H_PARA, p["limestone"], whole=True)
        tx_h, tz_h = (x_sw - x_nose) / L_hyp, (Z_WALL_S - Z_NOSE) / L_hyp
        ix, iz = tz_h * 0.68, -tx_h * 0.68   # inward SE perpendicular (+X, +Z)
        sh.shape(t, p["limestone"],
                 [(x_sw, H_PARA, Z_WALL_S), (x_sw + ix, H_PARA, Z_WALL_S + iz),
                  (x_nose + ix, H_PARA, Z_NOSE + iz), (x_nose, H_PARA, Z_NOSE)],
                 [(0, 0), (1, 0), (1, 0.7), (0, 0.7)], 1.0)

    # 2. Ten saw-tooth north-light roof monitors stepping inside the wedge
    BAY_D = 18.0
    for i in range(11):
        z0 = -86.0 + i * 19.2
        z1 = z0 + BAY_D
        if z1 > Z_WALL_S - 5.0:
            break
        xa = diag_x(z0) + 5.5
        xb = X_E - 4.0
        if xb - xa < 12.0:
            continue
        yb, yt, yl = H_WALL + 0.25, H_WALL + 3.65, H_WALL + 0.45
        # North vertical glazed face (facing -Z)
        t.face("north", xa, xb, yb, yt, z0, p["saw_glass"])
        # Sloped saw-tooth roof from (z0, yt) down to (z1, yl), facing Up-South (+Y, +Z)
        sh.shape(t, p["saw_roof"],
                 [(xa, yl, z1), (xb, yl, z1), (xb, yt, z0), (xa, yt, z0)],
                 [(0, 0), (16.0, 0), (16.0, 18.3), (0, 18.3)], 0.98)
        # East (+X) and West (-X) trapezoidal cheeks
        sh.shape(t, p["saw_cheek"],
                 [(xb, yb, z1), (xb, yb, z0), (xb, yt, z0), (xb, yl, z1)],
                 [(0, 0), (18.0, 0), (18.0, 3.40), (0, 0.20)], 0.90)
        sh.shape(t, p["saw_cheek"],
                 [(xa, yb, z0), (xa, yb, z1), (xa, yl, z1), (xa, yt, z0)],
                 [(0, 0), (18.0, 0), (18.0, 0.20), (0, 3.40)], 0.90)
        if not far:
            t.face("south", xa, xb, yb, yl, z1, p["steel_d"], whole=True, ground=False)

    # 3. South loading-dock apron, 8 steel canopies & 2 blank cream sign panels
    t.box((10.0, 0.55, Z_WALL_S + 1.15), (168.0, 1.10, 2.30), p["apron"],
          sides="SEWU", per={"U": p["conc_f"], "E": p["conc_f"], "W": p["conc_f"]})
    if not far:
        for dx in (-55, -39, -23, -7, 9, 25, 41, 57):
            t.box((dx, 5.05, Z_WALL_S + 1.15), (5.40, 0.24, 2.30), p["steel_d"], sides="SEWU")
        t.box((X_E + 0.42, 8.20, 0.0), (0.16, 1.90, 26.0), p["sign"], sides="SNWUD".replace("W", "E"),
              per={"S": p["steel_d"], "N": p["steel_d"], "U": p["steel_d"], "D": p["steel_d"]})
        t.box((14.0, 7.60, Z_WALL_S + 0.42), (28.0, 2.00, 0.16), p["sign"], sides="SEWUD",
              per={"E": p["steel_d"], "W": p["steel_d"], "U": p["steel_d"], "D": p["steel_d"]})

    # 4. Elevated Conveyor Bridge Collar square to the Market Road diagonal (z = -68.4, y = 4.76..9.54)
    CZ = -68.4
    CX = diag_x(CZ)
    dx_w, dz_w = X_W - X_E, Z_S - Z_N
    L_w = math.hypot(dx_w, dz_w)
    tx, tz = dx_w / L_w, dz_w / L_w
    nx, nz = -tz, tx

    def rot_rect(u0, u1, v0, v1):
        return [
            (CX + u0 * tx + v0 * nx, CZ + u0 * tz + v0 * nz),
            (CX + u1 * tx + v0 * nx, CZ + u1 * tz + v0 * nz),
            (CX + u1 * tx + v1 * nx, CZ + u1 * tz + v1 * nz),
            (CX + u0 * tx + v1 * nx, CZ + u0 * tz + v1 * nz),
        ]

    if far:
        add_rot_slab(t, p["steel_l"], rot_rect(-2.14, 2.14, -0.04, 0.95), 4.76, 9.54, far=True, r_front=p["portal"])
    else:
        add_rot_slab(t, p["steel_l"], rot_rect(-2.14, 2.14, -0.06, 0.95), 4.76, 5.00)
        add_rot_slab(t, p["steel_l"], rot_rect(-2.14, 2.14, -0.06, 0.95), 9.30, 9.54)
        add_rot_slab(t, p["steel_l"], rot_rect(-2.14, -1.90, -0.06, 0.95), 5.00, 9.30)
        add_rot_slab(t, p["steel_l"], rot_rect(1.90, 2.14, -0.06, 0.95), 5.00, 9.30)
        # Recessed dark conveyor portal backing on hypotenuse face
        pb = rot_rect(-1.90, 1.90, 0.08, 0.10)
        sh.shape(t, p["portal"],
                 [(pb[3][0], 5.00, pb[3][1]), (pb[2][0], 5.00, pb[2][1]),
                  (pb[2][0], 9.30, pb[2][1]), (pb[3][0], 9.30, pb[3][1])],
                 [(0, 0), (3.80, 0), (3.80, 4.30), (0, 4.30)], 0.85)


ot.build(
    __file__,
    "oxgate_beepis_packaging",
    {"": {"seed": 7307}},
    paint,
    model,
    "Painted Oxgate Beepis Cereal Works wedge-shaped packaging hall: right-triangle brick hall between Market Road and "
    "Mill Street with ten saw-tooth north-light roof monitors, eight South lorry dock doors with apron and canopies, "
    "elevated steel conveyor-bridge collar on Market Road, and blank sign panels.",
)
