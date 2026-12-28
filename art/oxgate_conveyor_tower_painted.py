"""The Beepis cereal works' covered-conveyor corner transfer tower, painted (8 x 8 m on the ground, 12 m high, closed).

Run with:  python3 art/build.py oxgate_conveyor_tower_painted
Sister of art/kit_conveyor_bridge.py and art/oxgate_conveyor_half_painted.py: corrugated galvanized-steel cladding in a
riveted dark-steel truss skeleton on a poured-concrete plinth, shallow pyramidal steel roof with rotary dust vent to
12.0 m, and two high conveyor openings matching kit_conveyor_bridge (3.00 m wide, 5.00 m floor height, 7.90 m side
height, 8.55 m ridge): the bridge enters the east (+X) wall at 40 degrees through a mitred receiving hood, turns inside,
and exits through a bolted steel flange on the opposite west (-X) wall into the mill.
"""
import math
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np

import oc_painter as op
import oc_shape as sh
import oc_trade as ot
import oc_yard as yd

H = 4.00                           # 8.00 x 8.00 m on the ground (-4.00 .. +4.00)
PLINTH_Y = 0.90
Y_FLOOR = 5.00                     # Exact kit_conveyor_bridge CLEAR_Y = 5.00 m
Y_TOP = 7.90                       # Exact kit_conveyor_bridge GALL_TOP_Y = 7.90 m
Y_RIDGE = 8.55                     # Exact kit_conveyor_bridge RIDGE_Y = 8.55 m
W_HALF = 1.50                      # Exact kit_conveyor_bridge WZ = 3.00 m (-1.50 .. +1.50)
EAVE_Y = 11.15
ROOF_Y = 11.72
VENT_TOP = 12.00                   # Total height 12.00 m

ANG = math.radians(40.0)           # Bridge enters +X wall at 40 degrees (Market Road crossing)
UX, UZ = math.cos(ANG), math.sin(ANG)
PX, PZ = -UZ, UX                   # Across-bridge unit vector (s in -1.50 .. +1.50)
T_MOUTH = 1.35                     # Projecting 40-degree collar mouth distance along bridge axis
Z_CUT = W_HALF / math.cos(ANG)     # +-1.958 m where the 3.00 m skewed gallery meets x = +4.00

STEEL = "#394348"
STEEL_DK = "#282f33"
GALV = "#8e969b"
GALV_RIB = "#747d82"
ROOF = "#5c6469"
CONCRETE = "#929088"
HAZARD = "#d4a42c"

BOXES = [
    (-H, H, -0.45, EAVE_Y, -H, H),
    (-2.80, 2.80, EAVE_Y, ROOF_Y, -2.80, 2.80),
    (3.70, 5.55, Y_FLOOR, Y_TOP + 0.30, -1.10, 1.95),
]
sys.modules["its own tower"] = sh.own_solid("oxgate_conveyor_tower_painted", BOXES)


def hood_pt(t_along, s_across):
    return (H + t_along * UX + s_across * PX, t_along * UZ + s_across * PZ)


def corrugated_sheet(r):
    r.fill(GALV)
    f = (r.X / 0.50) % 1.0
    r.shade(f < 0.20, "#4a545c", 0.35)
    r.light((f >= 0.20) & (f < 0.40), "#f4f6f0", 0.24)
    r.mottle(2.2, 1.2, 0.17)


def wired_pane(r, x0, y0, x1, y1, boarded=False):
    r.fill(STEEL_DK, r.box(x0 - 0.09, y0 - 0.09, x1 + 0.09, y1 + 0.09))
    if boarded:
        r.fill("#8a744e", r.box(x0, y0, x1, y1))
        r.fill("#4a3a24", r.line(x0 + 0.05, y0 + 0.05, x1 - 0.05, y1 - 0.05, 0.09))
        return
    r.fill("#243540", r.box(x0, y0, x1, y1))
    r.light(r.line(x0 + 0.15, y0 + 0.08, x0 + (x1 - x0) * 0.55, y1 - 0.08, 0.16, 0.10), alpha=0.25)
    xm, ym = (x0 + x1) / 2, (y0 + y1) / 2
    r.fill(STEEL_DK, r.box(xm - 0.03, y0, xm + 0.03, y1) + r.box(x0, ym - 0.03, x1, ym + 0.03))
    op.glows(r, x0, y0, x1, y1)


def tower_truss_frame(r, wide, high, seed_off=0):
    """Riveted dark-steel corner posts, horizontal girts, X-braces, rust drips and oat-dust stains."""
    # Horizontal steel girts aligning with plinth (0.90), conveyor floor (5.00), conveyor top (7.90), and eave
    for gy, gh in ((PLINTH_Y, 0.24), (2.95, 0.18), (Y_FLOOR, 0.26), (Y_TOP, 0.24), (high - 0.13, 0.26)):
        r.fill(STEEL, r.box(0, gy - gh / 2, wide, gy + gh / 2))
        r.shade(r.box(0, gy - gh / 2 - 0.08, wide, gy - gh / 2), "#15191d", 0.35)
    # Corner and center vertical steel columns
    for vx in (0.14, wide / 2, wide - 0.14):
        r.fill(STEEL, r.box(vx - 0.14, PLINTH_Y, vx + 0.14, high))
        r.light(r.box(vx - 0.12, PLINTH_Y, vx - 0.05, high), alpha=0.22)
        for ry in (1.15, 2.95, 5.00, 7.90, 9.60, high - 0.25):
            r.fill("#9aa4a8", r.oval(vx, ry, 0.035, 0.035))
    # Concrete base plinth (0 .. 0.90 m)
    r.fill(CONCRETE, r.box(0, 0, wide, PLINTH_Y))
    r.mottle(1.4, 0.5, 0.08)
    for jx in (2.0, 4.0, 6.0):
        r.shade(r.box(jx - 0.02, 0, jx + 0.02, PLINTH_Y), "#54524b", 0.55)
    r.fill("#aba89e", r.box(0, PLINTH_Y - 0.08, wide, PLINTH_Y))
    # Rust runs & spilled pale oat/flour dust around the transfer level
    for _ in range(9):
        rx = float(r.rng.uniform(0.3, wide - 0.3))
        ry = float(r.rng.uniform(3.2, high - 0.4))
        r.drip(rx, ry, float(r.rng.uniform(0.6, 2.0)), float(r.rng.uniform(0.07, 0.18)), "#7a4420", 0.48)
    r.fill("#e4e0d0", r.oval(wide * 0.5 + 0.4, 4.65, 1.9, 0.95, 0.9), 0.34)
    r.shade((1 - op.ramp(r.Y, 0.0, 1.6)) * (0.4 + 0.6 * r.noise(1.1, 0.8)), "#3a3228", 0.45)
    r.mottle(0.14, 0.14, 0.04)


def paint_diagonal_bays(r, y0, y1):
    for a, b in ((0.24, 3.88), (4.12, 7.76)):
        r.shade(r.line(a + 0.08, y0 - 0.08, b + 0.08, y1 - 0.08, 0.15), "#14181c", 0.32)
        r.fill(STEEL, r.line(a, y0, b, y1, 0.14) + r.line(a, y1, b, y0, 0.14))


def paint(s, st):
    p = {}

    # South (+Z) and North (-Z) 8.0 x 11.15 m closed tower walls
    for tag, has_door, boarded in (("south", True, False), ("north", False, True)):
        r = p[tag] = ot.block(s, "tower " + tag, 8.00, EAVE_Y, 34)
        corrugated_sheet(r)
        paint_diagonal_bays(r, 1.02, 2.86)
        paint_diagonal_bays(r, 3.04, 4.88)
        paint_diagonal_bays(r, 8.02, 10.96)
        for k, (x0, x1) in enumerate(((1.15, 2.85), (5.15, 6.85))):
            wired_pane(r, x0, 6.12, x1, 7.04, boarded=(boarded and k == 1))
            wired_pane(r, x0, 9.05, x1, 9.85, boarded=False)
        tower_truss_frame(r, 8.00, EAVE_Y)
        if has_door:
            # Closed & bolted steel cleanout/service hatch door at grade on South face
            r.fill(STEEL_DK, r.box(1.42, 0.12, 2.68, 2.28))
            r.fill("#414b52", r.box(1.50, 0.16, 2.60, 2.20))
            r.raised(1.58, 0.24, 2.52, 1.12, 0.04, sunk=True)
            r.raised(1.58, 1.24, 2.52, 2.10, 0.04, sunk=True)
            r.fill(HAZARD, r.box(1.42, 2.30, 2.68, 2.42))

    # East (+X) wall (bridge comes in at 40 degrees at y = 5.00 .. 7.90) & West (-X) mill-side wall
    for tag in ("east", "west"):
        r = p[tag] = ot.block(s, "tower " + tag, 8.00, EAVE_Y, 34)
        corrugated_sheet(r)
        paint_diagonal_bays(r, 1.02, 2.86)
        paint_diagonal_bays(r, 3.04, 4.88)
        paint_diagonal_bays(r, 8.02, 10.96)
        for x0, x1 in ((1.15, 2.85), (5.15, 6.85)):
            wired_pane(r, x0, 9.05, x1, 9.85)
        tower_truss_frame(r, 8.00, EAVE_Y)
        r.fill("#e4e0d0", r.oval(4.0, 4.35, 2.4, 1.1, 0.9), 0.45)

    # Projecting 40-degree bridge receiving hood sides (2.65 x 2.90 m, matching oxgate_conveyor_half_painted)
    r = p["hood"] = ot.block(s, "bridge hood side", 2.70, 2.90, 42)
    corrugated_sheet(r)
    r.fill(STEEL, r.box(0, 0, 2.70, 0.28) + r.box(0, 2.68, 2.70, 2.90) +
           r.box(0, 0, 0.16, 2.90) + r.box(2.52, 0, 2.70, 2.90))
    r.fill(STEEL, r.line(0.16, 0.28, 2.52, 2.68, 0.13))
    wired_pane(r, 0.72, 1.24, 1.98, 2.08)
    r.fill(HAZARD, r.box(0.18, 0.05, 2.50, 0.21))
    for k in range(7):
        hx = 0.24 + 0.34 * k
        r.fill("#1b1d1f", r.line(hx, 0.05, hx + 0.15, 0.21, 0.08), 0.85)

    # Recessed dark conveyor portal interior (rollers, belt, oat dust & rubber draft strips)
    r = p["portal"] = ot.block(s, "conveyor opening", 3.00, 3.55, 38)
    r.fill("#15181c")
    r.fill(STEEL, r.box(0.20, 0.12, 2.80, 0.74))
    for rx in np.arange(0.32, 2.68, 0.32):
        r.fill("#9aa4a8", r.box(rx, 0.46, rx + 0.18, 0.68))
    r.fill("#3b352d", r.box(0.36, 0.68, 2.64, 0.82))                              # loaded cereal conveyor belt
    r.fill("#d8ccb0", r.oval(1.50, 0.82, 0.95, 0.14), 0.7)
    for sx in np.arange(0.28, 2.70, 0.36):                                        # heavy rubber dust-curtain strips
        r.fill("#262b30", r.box(sx, 0.84, sx + 0.28, 2.82), 0.88)
        r.shade(r.box(sx + 0.26, 0.84, sx + 0.33, 2.82), "#0d0f12", 0.7)
    r.raised(0.06, 0.06, 2.94, 2.86, 0.06, sunk=True)

    # Roof sheets, underside deck, bolted steel connection flanges & rotary dust vent
    r = p["roof"] = ot.block(s, "tower roof", 8.40, 4.50, 26)
    r.fill(ROOF)
    for k in range(18):
        r.shade(r.box(0.48 * k, 0, 0.48 * k + 0.10, 4.50), "#1c2024", 0.45)
        r.light(r.box(0.48 * k + 0.10, 0, 0.48 * k + 0.16, 4.50), alpha=0.18)
    r.mottle(1.8, 1.0, 0.18)
    r.fill("#8a5a30", r.oval(2.6, 1.4, 1.1, 0.4, 0.8), 0.42)

    r = p["under"] = ot.block(s, "hood underside", 3.00, 2.80, 24)
    r.fill(STEEL_DK)
    r.mottle(1.0, 0.8, 0.2)
    r.fill(HAZARD, r.box(0.08, 0.08, 2.92, 0.34))
    for k in range(8):
        hx = 0.16 + 0.35 * k
        r.fill("#1b1d1f", r.line(hx, 0.08, hx + 0.16, 0.34, 0.09), 0.85)

    r = p["flange"] = yd.plain(s, "collar flange", STEEL_DK, 0.2, (3.16, 2.98), 26)
    for k in range(8):
        r.fill("#9aa4a8", r.oval(0.12, 0.18 + 0.38 * k, 0.045, 0.045))
        r.fill("#9aa4a8", r.oval(3.04, 0.18 + 0.38 * k, 0.045, 0.045))

    p["end"] = yd.plain(s, "gable rib", GALV_RIB, 0.2, (3.00, 0.70), 30)
    r = p["vent"] = yd.plain(s, "rotary vent", GALV, 0.2, (0.90, 0.55), 40)
    for k in range(4):
        r.fill("#3a4248", r.box(0.06, 0.08 + 0.11 * k, 0.84, 0.13 + 0.11 * k))
    return p


def add_east_40deg_hood(t, p, far):
    """Mitred 40-degree conveyor-bridge receiving hood on the +X wall matching kit_conveyor_bridge
    (floor y = 5.00 m, width 3.00 m, wall top y = 7.90 m, gable ridge y = 8.55 m)."""
    # Inner intersections with x = +4.00: t_in(s) = s * tan(40 deg)
    t_n = -W_HALF * math.tan(ANG)                                                 # -1.2586 at z = -1.958
    t_s = W_HALF * math.tan(ANG)                                                  # +1.2586 at z = +1.958
    in_n = hood_pt(t_n, -W_HALF)                                                  # (4.00, -1.958)
    in_s = hood_pt(t_s, W_HALF)                                                   # (4.00, +1.958)
    in_m = (H, 0.0)                                                               # (4.00, 0.00)
    out_n = hood_pt(T_MOUTH, -W_HALF)
    out_s = hood_pt(T_MOUTH, W_HALF)
    out_m = hood_pt(T_MOUTH, 0.0)

    len_n = T_MOUTH - t_n                                                         # ~2.61 m long north-east cheek
    # North-East & South-West hood side walls (two-sided at the open mouth reveal)
    yd.quad(t, p["hood"],
            [(out_n[0], Y_FLOOR, out_n[1]), (in_n[0], Y_FLOOR, in_n[1]),
             (in_n[0], Y_TOP, in_n[1]), (out_n[0], Y_TOP, out_n[1])],
            [(0, 0), (2.70, 0), (2.70, 2.90), (0, 2.90)], both=not far)
    in_s0 = hood_pt(0.0, W_HALF)
    yd.quad(t, p["hood"],
            [(in_s0[0], Y_FLOOR, in_s0[1]), (out_s[0], Y_FLOOR, out_s[1]),
             (out_s[0], Y_TOP, out_s[1]), (in_s0[0], Y_TOP, in_s0[1])],
            [(0, 0), (1.35, 0), (1.35, 2.90), (0, 2.90)], both=not far)

    # Underside steel deck strictly at y = 5.00 m (and upper reveal floor inside mouth)
    yd.quad(t, p["under"],
            [(in_n[0], Y_FLOOR, in_n[1]), (out_n[0], Y_FLOOR, out_n[1]),
             (out_s[0], Y_FLOOR, out_s[1]), (in_s0[0], Y_FLOOR, in_s0[1])],
            [(0, 0), (3.0, 0), (3.0, 2.8), (0, 2.8)], both=not far)

    # Shallow pitched hood roof matching kit_conveyor_bridge (7.90 -> 8.55 m ridge)
    yd.quad(t, p["roof"],
            [(out_n[0], Y_TOP, out_n[1]), (in_n[0], Y_TOP, in_n[1]),
             (in_m[0], Y_RIDGE, in_m[1]), (out_m[0], Y_RIDGE, out_m[1])],
            [(0, 0), (len_n, 0), (len_n, 1.65), (0, 1.65)], both=not far)
    yd.quad(t, p["roof"],
            [(in_s0[0], Y_TOP, in_s0[1]), (out_s[0], Y_TOP, out_s[1]),
             (out_m[0], Y_RIDGE, out_m[1]), (in_m[0], Y_RIDGE, in_m[1])],
            [(0, 0), (1.5, 0), (1.5, 1.65), (0, 1.65)], both=not far)

    # Recessed dark conveyor opening & gable pediment at the 40-degree mouth (facing +U = (+cos 40, +sin 40))
    m_n = hood_pt(T_MOUTH - (0.0 if far else 0.35), -W_HALF)
    m_s = hood_pt(T_MOUTH - (0.0 if far else 0.35), W_HALF)
    sh.shape(t, p["portal"],
             [(m_s[0], Y_FLOOR, m_s[1]), (m_n[0], Y_FLOOR, m_n[1]),
              (m_n[0], Y_TOP, m_n[1]), (m_s[0], Y_TOP, m_s[1])],
             [(0, 0), (3.00, 0), (3.00, 2.90), (0, 2.90)])
    sh.shape(t, p["end"],
             [(out_s[0], Y_TOP, out_s[1]), (out_n[0], Y_TOP, out_n[1]), (out_m[0], Y_RIDGE, out_m[1])],
             [(0, 0), (3.00, 0), (1.50, 0.65)])

    if far:
        return
    # Inner hood ceiling & floor reveal between mouth and recessed portal + bolted steel end flange strips
    t.flat_up(H - 0.98, H, -Z_CUT, Z_CUT, Y_FLOOR + 0.02, p["under"], whole=True)
    t.flat_up(H - 0.98, H, -Z_CUT, Z_CUT, Y_TOP - 0.02, p["under"], down=True, whole=True)
    for s0, s1 in ((-W_HALF - 0.10, -W_HALF + 0.04), (W_HALF - 0.04, W_HALF + 0.10)):
        fa, fb = hood_pt(T_MOUTH + 0.02, s1), hood_pt(T_MOUTH + 0.02, s0)
        sh.shape(t, p["flange"], [(fa[0], Y_FLOOR - 0.04, fa[1]), (fb[0], Y_FLOOR - 0.04, fb[1]),
                                  (fb[0], Y_TOP + 0.04, fb[1]), (fa[0], Y_TOP + 0.04, fa[1])],
                 [(0, 0), (0.16, 0), (0.16, 2.98), (0, 2.98)])


def add_west_mill_opening(t, p, far):
    """Opposite high opening on -X (x = -4.00) against the mill's wall, matching kit_conveyor_bridge
    (floor y = 5.00 m, width 3.00 m, wall top y = 7.90 m, ridge y = 8.55 m)."""
    if far:
        t.face("west", -W_HALF, W_HALF, Y_FLOOR, Y_TOP, -H - 0.04, p["portal"], whole=True, ground=False)
        return
    # Recessed 0.55 m conveyor vestibule in -X wall + bolted steel mill connection collar & gable hood
    rec = -H + 0.55
    t.face("west", -W_HALF, W_HALF, Y_FLOOR, Y_TOP, rec, p["portal"], whole=True, ground=False)
    t.face("south", rec, -H, Y_FLOOR, Y_TOP, -W_HALF, p["end"], whole=True, ground=False)
    t.face("north", rec, -H, Y_FLOOR, Y_TOP, W_HALF, p["end"], whole=True, ground=False)
    t.flat_up(rec, -H + 0.08, -W_HALF, W_HALF, Y_FLOOR, p["under"], whole=True)
    t.flat_up(rec, -H + 0.08, -W_HALF, W_HALF, Y_TOP, p["under"], down=True, whole=True)
    # Bolted steel connection flange & shallow pitched collar hood (7.90 -> 8.55 m) matching kit_conveyor_bridge
    for z0, z1 in ((-W_HALF - 0.10, -W_HALF), (W_HALF, W_HALF + 0.10)):
        t.box((-H - 0.05, (Y_FLOOR + Y_TOP) / 2, (z0 + z1) / 2), (0.12, 2.98, z1 - z0), p["flange"], sides="SNWUD")
    t.box((-H - 0.05, Y_FLOOR - 0.05, 0.0), (0.12, 0.12, 3.20), p["flange"], sides="SNWD")
    sh.shape(t, p["roof"], [(-H - 0.12, Y_TOP, -W_HALF - 0.10), (-H + 0.02, Y_TOP, -W_HALF - 0.10),
                            (-H + 0.02, Y_RIDGE, 0.0), (-H - 0.12, Y_RIDGE, 0.0)],
             [(0, 0), (0.2, 0), (0.2, 1.65), (0, 1.65)])
    sh.shape(t, p["roof"], [(-H + 0.02, Y_TOP, W_HALF + 0.10), (-H - 0.12, Y_TOP, W_HALF + 0.10),
                            (-H - 0.12, Y_RIDGE, 0.0), (-H + 0.02, Y_RIDGE, 0.0)],
             [(0, 0), (0.2, 0), (0.2, 1.65), (0, 1.65)])
    sh.shape(t, p["end"], [(-H - 0.10, Y_TOP, -W_HALF), (-H - 0.10, Y_TOP, W_HALF), (-H - 0.10, Y_RIDGE, 0.0)],
             [(0, 0), (3.00, 0), (1.50, 0.65)])


def model(t, p, st, far):
    # Four 8.0 x 11.15 m closed tower walls (holes cut high in +X and -X walls in near)
    t.face("south", -H, H, 0.0, EAVE_Y, H, p["south"], whole=True)
    t.face("north", -H, H, 0.0, EAVE_Y, -H, p["north"], whole=True)
    e_hole = () if far else [(0.0, 2 * Z_CUT, Y_FLOOR, Y_TOP)]
    w_hole = () if far else [(0.0, 2 * W_HALF, Y_FLOOR, Y_TOP)]
    t.wall("east", H, -H, H, 0.0, EAVE_Y, p["east"], e_hole)
    t.wall("west", -H, -H, H, 0.0, EAVE_Y, p["west"], w_hole)

    # High conveyor openings: 40-degree incoming bridge hood on +X, straight mill collar on -X
    add_east_40deg_hood(t, p, far)
    add_west_mill_opening(t, p, far)

    # Shallow pyramidal corrugated-steel roof (11.15 -> 11.72 m) & top rotary dust-collector vent (to 12.00 m)
    ov = 0.22
    a, b = -H - ov, H + ov
    for pts in (
        [(a, EAVE_Y, b), (b, EAVE_Y, b), (0.0, ROOF_Y, 0.0)],
        [(b, EAVE_Y, a), (a, EAVE_Y, a), (0.0, ROOF_Y, 0.0)],
        [(b, EAVE_Y, b), (b, EAVE_Y, a), (0.0, ROOF_Y, 0.0)],
        [(a, EAVE_Y, a), (a, EAVE_Y, b), (0.0, ROOF_Y, 0.0)],
    ):
        sh.shape(t, p["roof"], pts, [(0, 0), (8.44, 0), (4.22, 4.26)])
    if not far:
        t.flat_up(a, b, a, b, EAVE_Y, p["under"], down=True, whole=True)
    sh.round_wall(t, p["vent"], 0.0, 0.0, 0.48, ROOF_Y - 0.14, VENT_TOP - 0.10, 4 if far else 6)
    sh.cap(t, p["roof"], 0.0, 0.0, 0.56, VENT_TOP - 0.10, 4 if far else 6, peak=0.10)


ot.build(__file__, "its own tower", {"": {"seed": 883}}, paint, model,
         "The Beepis cereal works' covered-conveyor corner transfer tower, painted: 8 by 8 m closed galvanized-steel "
         "and riveted dark-steel truss tower 12 m high on a concrete plinth, with a 40-degree incoming conveyor-bridge "
         "hood on +X and a matching mill-wall conveyor flange on -X (3.00 m wide, 5.00 m floor, 7.90 to 8.55 m top).")
