"""Midwest Kit: three-storey brick Flatiron wedge building (25.00 x 30.00 m right-triangle plan)
for diagonal Market Road intersections, with entrance at the sharp prow.

Run with:  python3 art/build.py kit_flatiron
Writes mods/base/models/kit_flatiron.glb and art/data/kit_flatiron.json.

A classic 1900s Midwest wedge-shaped commercial block built where a diagonal avenue meets the grid:
  * Plan: right-angled triangle with blunted 3.60 m sharp prow at the south tip (+Z):
      - West street facade (-X, x = -12.50): 30.00 m long (z = -15.00 .. +15.00).
      - North street/alley facade (-Z, z = -15.00): 25.00 m long (x = -12.50 .. +12.50).
      - Sharp south prow (+Z, z = +15.00): 3.60 m wide (x = -12.50 .. -8.90), facing +Z.
      - Diagonal Market Road facade: 36.85 m long from (-8.90, +15.00) to (+12.50, -15.00).
  * Three storeys of russet-ochre brick with Indiana limestone belt courses, window sills, and
    keystoned lintels; wrapping bracketed `trim` cornice crowned by a stepped flatiron prow
    pediment crest (14.10 m) with limestone medallion.
  * Ground floor: open walk-in double entrance right at the sharp prow (2.00 x 2.44 m, swung-in
    `door` leaves inside), retail display windows and blank sign bands along both the West street
    and diagonal Market Road fronts, open rear delivery doorway on the North wall, and walkable
    columned wedge retail interior.
  * Game-painted roles: `trim` and `door` (brick, limestone, glass keep their own colour).

Measured the game's way (art/lib/oc_game.py): +X east, +Y up, +Z south (sharp prow faces +Z).
Zero on ground at the centre of the 25.00 x 30.00 m bounding box.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build, bl, wall_pieces

COLOURS = {
    # Fixed masonry / glazing / interior roles
    "brick": "#9d6347",
    "brick_dark": "#7a4b35",
    "limestone": "#d4cdbd",
    "glass": "#23323b",
    "transom": "#c89640",
    "sign_panel": "#ebe4d6",
    "roof": "#424649",
    "concrete": "#929088",
    "floor": "#826242",
    "tile": "#c7bfb0",
    "plaster": "#ebe6da",
    "counter": "#5c4129",
    "shelf": "#6b5540",
    "iron": "#282b2e",
    "dark": "#1d1f21",
    # Game-painted roles for shopfronts
    "trim": "#243642",
    "door": "#5c2620",
}

WX, WZ = 25.00, 30.00
W, E = -WX / 2, WX / 2             # -12.50 .. +12.50
N, S = -WZ / 2, WZ / 2             # -15.00 .. +15.00
PROW_W = 3.60
PROW_E = W + PROW_W                # -8.90
PROW_CX = (W + PROW_E) / 2         # -10.70
T = 0.34

FLOOR_Y = 0.08
FLOOR2_Y = 4.30
FLOOR3_Y = 7.80
ROOF_Y = 11.30
PARAPET_Y = 12.50

# Diagonal Market Road edge from C = (PROW_E, S) to D = (E, N)
C_PT = (PROW_E, S)
D_PT = (E, N)
DIAG_DX = D_PT[0] - C_PT[0]        # +21.40
DIAG_DZ = D_PT[1] - C_PT[1]        # -30.00
DIAG_LEN = math.hypot(DIAG_DX, DIAG_DZ)  # 36.8505 m
TX, TZ = DIAG_DX / DIAG_LEN, DIAG_DZ / DIAG_LEN
# Outward normal (southeast, pointing into Market Road)
NX, NZ = -TZ, TX                   # (+0.8141, +0.5807)


def _diag_pt(u, n):
    """Point along the diagonal Market Road face: u along C->D, n outward (+SE)."""
    return (C_PT[0] + TX * u + NX * n, C_PT[1] + TZ * u + NZ * n)


def _diag_box(b, u0, u1, y0, y1, n0, n1, mat, solid=False, seen=True):
    """Oriented box aligned to the diagonal Market Road wall (n0 < n1, u0 < u1, y0 < y1)."""
    outline = [_diag_pt(u0, n1), _diag_pt(u1, n1), _diag_pt(u1, n0), _diag_pt(u0, n0)]
    b.slab(outline, y0, y1, mat, solid=solid, seen=seen)


def _diag_wall(b, u_start, u_end, y_bot, y_top, mat, gaps=(), thick=T, solid=True):
    for p0, p1, y0, y1 in wall_pieces(u_start, u_end, y_bot, y_top, gaps):
        _diag_box(b, p0, p1, y0, y1, -thick, 0.0, mat, solid=solid)


def _inset_outline(d):
    """Inset the 4-corner wedge footprint by d metres from all four sides (CCW in Blender XY)."""
    # West: x = W + d; South prow: z = S - d; North: z = N + d
    # Diagonal shifted inward by d: NX*(x - PROW_E) + NZ*(z - S) = -d
    def diag_x(z):
        return PROW_E + (-d - NZ * (z - S)) / NX

    return [
        (W + d, S - d),
        (diag_x(S - d), S - d),
        (diag_x(N + d), N + d),
        (W + d, N + d),
    ]


def _outset_outline(d):
    """Outset the 4-corner wedge footprint cleanly by d metres on all four sides."""
    def diag_x(z):
        return PROW_E + (d - NZ * (z - S)) / NX

    return [
        (W - d, S + d),
        (diag_x(S + d), S + d),
        (diag_x(N - d), N - d),
        (W - d, N - d),
    ]


def _win_west(b, m, z, y0, y1):
    yc, h = (y0 + y1) / 2, y1 - y0
    b.box((W + T / 2, yc, z), (0.05, h, 1.40), m["glass"])
    b.hit((W + T / 2, yc, z), (0.12, h, 1.40))
    b.box((W - 0.05, y0 - 0.06, z), (0.16, 0.12, 1.62), m["limestone"])
    b.box((W - 0.04, y1 + 0.10, z), (0.14, 0.20, 1.66), m["limestone"])
    b.box((W - 0.07, y1 + 0.13, z), (0.16, 0.28, 0.26), m["limestone"])
    b.box((W + 0.05, yc, z), (0.05, 0.06, 1.40), m["trim"])
    b.box((W + 0.05, yc, z), (0.05, h, 0.06), m["trim"])


def _win_diag(b, m, u, y0, y1):
    yc, h = (y0 + y1) / 2, y1 - y0
    _diag_box(b, u - 0.70, u + 0.70, y0, y1, -T / 2 - 0.025, -T / 2 + 0.025, m["glass"])
    _diag_box(b, u - 0.70, u + 0.70, y0, y1, -T / 2 - 0.06, -T / 2 + 0.06, m["brick"], solid=True, seen=False)
    _diag_box(b, u - 0.81, u + 0.81, y0 - 0.12, y0, -0.02, 0.12, m["limestone"])
    _diag_box(b, u - 0.83, u + 0.83, y1, y1 + 0.20, -0.02, 0.10, m["limestone"])
    _diag_box(b, u - 0.13, u + 0.13, y1 - 0.01, y1 + 0.27, -0.02, 0.14, m["limestone"])
    _diag_box(b, u - 0.70, u + 0.70, yc - 0.03, yc + 0.03, -0.08, -0.02, m["trim"])
    _diag_box(b, u - 0.03, u + 0.03, y0, y1, -0.08, -0.02, m["trim"])


def build():
    oc.reset()
    shiny = ("glass", "transom")
    m = {role: oc.mat(role, c, rough=0.32 if role in shiny else 0.89) for role, c in COLOURS.items()}
    b = Build("kit_flatiron")
    b.first = m["brick"]

    # --- Triangular/trapezoidal foundation slab (-0.45 .. +0.08 m) & hardwood interior floor ---
    outer = _inset_outline(0.0)
    inner = _inset_outline(T)
    b.slab(outer, -0.45, FLOOR_Y, m["concrete"], solid=True)
    b.slab(inner, FLOOR_Y, FLOOR_Y + 0.024, m["floor"])
    # Terrazzo tile entry mat just inside the sharp prow doorway
    b.box((PROW_CX, FLOOR_Y + 0.015, S - 1.50), (2.40, 0.026, 2.40), m["tile"])

    # --- Ground floor: Sharp South Prow Entrance (+Z, x = -12.50 .. -8.90, z = +15.00) ---
    # Open 2.00 x 2.44 m double doorway centred at x = -10.70 framed in Indiana limestone
    b.wall("x", S - T / 2, W, PROW_E, FLOOR2_Y, m["brick"],
           gaps=[(PROW_CX, 2.00, FLOOR_Y, FLOOR_Y + 2.44), (PROW_CX, 2.00, 2.66, 3.36)], thick=T, bottom=FLOOR_Y)
    # Limestone entrance pilasters & carved lintel around prow doorway
    b.box((PROW_CX - 1.18, (FLOOR_Y + 3.50) / 2, S + 0.05), (0.34, 3.50 - FLOOR_Y, 0.16), m["limestone"], solid=True)
    b.box((PROW_CX + 1.18, (FLOOR_Y + 3.50) / 2, S + 0.05), (0.34, 3.50 - FLOOR_Y, 0.16), m["limestone"], solid=True)
    b.box((PROW_CX, 3.54, S + 0.06), (2.80, 0.24, 0.22), m["limestone"], solid=True)
    b.box((PROW_CX, 2.58, S - 0.06), (2.10, 0.14, 0.16), m["trim"])
    b.box((PROW_CX, 3.01, S - 0.16), (2.00, 0.70, 0.05), m["transom"])
    # Swung-in painted double `door` leaves folded cleanly inside prow vestibule
    b.box((PROW_CX - 0.94, FLOOR_Y + 1.20, S - T - 0.50), (0.06, 2.38, 0.92), m["door"])
    b.box((PROW_CX + 0.94, FLOOR_Y + 1.20, S - T - 0.50), (0.06, 2.38, 0.92), m["door"])
    # Prow storefront blank sign band above entrance
    b.box((PROW_CX, 3.96, S + 0.03), (PROW_W - 0.44, 0.42, 0.08), m["sign_panel"])

    # --- Ground floor: West Street Storefront (-X, z = -15.00 .. +15.00, 30.0 m) ---
    west_piers = ((14.62, 0.76), (10.10, 0.52), (5.50, 0.52), (0.90, 0.52), (-3.70, 0.52), (-8.30, 0.52), (-11.30, 0.56), (-14.55, 0.90))
    for pz, pw in west_piers:
        b.box((W + T / 2, (FLOOR_Y + FLOOR2_Y) / 2, pz), (T, FLOOR2_Y - FLOOR_Y, pw), m["brick"], solid=True)
    for wz, ww in ((12.30, 3.88), (7.80, 4.08), (3.20, 4.08), (-1.40, 4.08), (-6.00, 4.08)):
        b.box((W + 0.16, FLOOR_Y + 0.36, wz), (0.24, 0.72, ww), m["trim"], solid=True)
        b.box((W + 0.16, 1.90, wz), (0.05, 2.20, ww), m["glass"])
        b.hit((W + 0.16, 1.90, wz), (0.12, 2.20, ww))
        b.box((W + 0.16, 3.34, wz), (0.05, 0.56, ww), m["transom"])
        b.hit((W + 0.16, 3.34, wz), (0.12, 0.56, ww))
        b.box((W + 0.08, 3.02, wz), (0.14, 0.12, ww + 0.08), m["trim"])
        b.box((W + 0.09, 1.90, wz), (0.10, 2.22, 0.08), m["trim"])
    # Secondary retail window (-8.56 .. -11.02) and upstairs stair door (-11.58 .. -14.10)
    b.box((W + 0.16, FLOOR_Y + 0.36, -9.79), (0.24, 0.72, 2.46), m["trim"], solid=True)
    b.box((W + 0.16, 1.90, -9.79), (0.05, 2.20, 2.46), m["glass"])
    b.hit((W + 0.16, 1.90, -9.79), (0.12, 2.20, 2.46))
    b.box((W + 0.16, 3.34, -9.79), (0.05, 0.56, 2.46), m["transom"])
    b.box((W + 0.08, 3.02, -9.79), (0.14, 0.12, 2.52), m["trim"])
    # West upstairs stair door (shut painted double `door`)
    b.box((W + 0.18, FLOOR_Y + 1.20, -12.84), (0.12, 2.40, 2.52), m["door"], solid=True)
    b.box((W + 0.16, 3.12, -12.84), (0.05, 0.68, 2.52), m["glass"])
    b.box((W + 0.08, 2.52, -12.84), (0.16, 0.14, 2.60), m["trim"])
    b.box((W + 0.12, 1.28, -12.84), (0.08, 2.40, 0.08), m["trim"])
    # West storefront lintel & long blank sign panel
    b.box((W - 0.04, 3.68, 0.0), (0.26, 0.22, WZ), m["trim"], solid=True)
    b.box((W - 0.03, 3.98, 1.40), (0.08, 0.42, 24.40), m["sign_panel"])

    # --- Ground floor: Diagonal Market Road Storefront (C -> D, 36.85 m long!) ---
    # Brick piers along diagonal u in [0, 36.85]
    diag_piers = ((0.0, 1.10), (5.50, 6.04), (10.44, 10.98), (15.38, 15.92), (20.32, 20.86),
                  (25.26, 25.80), (30.20, 30.80), (33.40, 36.85))
    for u0, u1 in diag_piers:
        _diag_box(b, u0, u1, FLOOR_Y, FLOOR2_Y, -T, 0.0, m["brick"], solid=True)
    # 6 wide diagonal Market Road retail display windows
    for u0, u1 in ((1.10, 5.50), (6.04, 10.44), (10.98, 15.38), (15.92, 20.32), (20.86, 25.26), (25.80, 30.20)):
        um = (u0 + u1) / 2
        _diag_box(b, u0, u1, FLOOR_Y, FLOOR_Y + 0.72, -0.28, -0.04, m["trim"], solid=True)
        _diag_box(b, u0, u1, FLOOR_Y + 0.72, 3.00, -0.19, -0.14, m["glass"])
        _diag_box(b, u0, u1, FLOOR_Y + 0.72, 3.00, -0.22, -0.10, m["brick"], solid=True, seen=False)
        _diag_box(b, u0, u1, 3.06, 3.62, -0.19, -0.14, m["transom"])
        _diag_box(b, u0, u1, 3.06, 3.62, -0.22, -0.10, m["brick"], solid=True, seen=False)
        _diag_box(b, u0 - 0.04, u1 + 0.04, 2.96, 3.08, -0.15, -0.01, m["trim"])
        _diag_box(b, um - 0.04, um + 0.04, FLOOR_Y + 0.72, 3.00, -0.14, -0.04, m["trim"])
    # Secondary Market Road door (u = 30.80 .. 33.40, shut painted double `door`)
    _diag_box(b, 30.80, 33.40, FLOOR_Y, FLOOR_Y + 2.40, -0.24, -0.12, m["door"], solid=True)
    _diag_box(b, 30.80, 33.40, 2.60, 3.40, -0.19, -0.14, m["glass"])
    _diag_box(b, 30.76, 33.44, 2.46, 2.60, -0.16, -0.01, m["trim"])
    _diag_box(b, 32.06, 32.14, FLOOR_Y, FLOOR_Y + 2.40, -0.16, -0.08, m["trim"])
    # Diagonal storefront lintel & long blank sign panel
    _diag_box(b, 0.0, DIAG_LEN, 3.58, 3.80, -0.24, 0.06, m["trim"], solid=True)
    _diag_box(b, 1.00, 30.80, 3.77, 4.19, 0.00, 0.08, m["sign_panel"])

    # --- Wrapping Indiana Limestone Belt Courses (Floor 2 & Floor 3) ---
    for by, bh, bo in ((FLOOR2_Y, 0.24, 0.14), (FLOOR3_Y, 0.18, 0.10)):
        b.slab(_outset_outline(bo), by - bh / 2, by + bh / 2, m["limestone"])

    # --- Upper Storeys (Floors 2 & 3): Prow, West Street, and Diagonal Market Road ---
    west_zs = (12.20, 8.60, 5.00, 1.40, -2.20, -5.80, -9.40, -12.60)
    diag_us = (3.30, 6.60, 9.90, 13.20, 16.50, 19.80, 23.10, 26.40, 29.70, 33.00)
    for y_bot, y_top, wy0, wy1 in (
        (FLOOR2_Y, FLOOR3_Y, 5.05, 7.00),
        (FLOOR3_Y, PARAPET_Y, 8.55, 10.50),
    ):
        # Sharp South Prow (+Z): prominent paired window looking straight down the intersection
        b.wall("x", S - T / 2, W, PROW_E, y_top, m["brick"],
               gaps=[(PROW_CX, 1.80, wy0, wy1)], thick=T, bottom=y_bot)
        yc, h = (wy0 + wy1) / 2, wy1 - wy0
        b.box((PROW_CX, yc, S - T / 2), (1.80, h, 0.05), m["glass"])
        b.hit((PROW_CX, yc, S - T / 2), (1.80, h, 0.12))
        b.box((PROW_CX, wy0 - 0.06, S + 0.05), (2.06, 0.13, 0.16), m["limestone"])
        b.box((PROW_CX, wy1 + 0.11, S + 0.04), (2.10, 0.22, 0.14), m["limestone"])
        b.box((PROW_CX, wy1 + 0.14, S + 0.07), (0.30, 0.30, 0.16), m["limestone"])
        b.box((PROW_CX, yc, S - 0.05), (0.09, h, 0.06), m["trim"])
        b.box((PROW_CX, yc, S - 0.05), (1.80, 0.06, 0.05), m["trim"])

        # West Street (-X)
        b.wall("z", W + T / 2, N, S, y_top, m["brick"],
               gaps=[(z, 1.40, wy0, wy1) for z in west_zs], thick=T, bottom=y_bot)
        for uz in west_zs:
            _win_west(b, m, uz, wy0, wy1)

        # Diagonal Market Road (C -> D)
        _diag_wall(b, 0.0, DIAG_LEN, y_bot, y_top, m["brick"],
                   gaps=[(u, 1.40, wy0, wy1) for u in diag_us], thick=T)
        for uu in diag_us:
            _win_diag(b, m, uu, wy0, wy1)

    # --- Wrapping Bracketed `trim` Cornice & Tall Flatiron Prow Pediment Crest ---
    CO = 0.56
    # Outer cornice band wrapping West, South prow, and Diagonal Market Road (cut out inner roof well!)
    b.box((W - CO / 2 + 0.05, PARAPET_Y - 0.20, CO / 2), (CO + 0.12, 0.44, WZ + CO), m["trim"], solid=True)
    b.box((PROW_CX - 0.10, PARAPET_Y - 0.20, S + CO / 2 - 0.05), (PROW_W + CO * 1.4, 0.44, CO + 0.12), m["trim"], solid=True)
    _diag_box(b, -0.45, DIAG_LEN + 0.15, PARAPET_Y - 0.42, PARAPET_Y + 0.02, -0.06, CO, m["trim"], solid=True)
    # Lower cornice bed moulding
    b.box((W - 0.10, PARAPET_Y - 0.68, 0.10), (0.24, 0.14, WZ + 0.20), m["trim"])
    b.box((PROW_CX - 0.06, PARAPET_Y - 0.68, S + 0.10), (PROW_W + 0.36, 0.14, 0.24), m["trim"])
    _diag_box(b, -0.15, DIAG_LEN + 0.05, PARAPET_Y - 0.75, PARAPET_Y - 0.61, -0.02, 0.22, m["trim"])
    # Cornice brackets along West, Prow, and Diagonal Market Road
    for bz in [-14.20 + 1.00 * k for k in range(30)]:
        b.box((W - 0.20, PARAPET_Y - 0.52, bz), (0.30, 0.30, 0.14), m["trim"])
    for bx in (-12.00, -11.15, -10.30, -9.45):
        b.box((bx, PARAPET_Y - 0.52, S + 0.20), (0.14, 0.30, 0.30), m["trim"])
    for k in range(36):
        bu = 0.60 + 1.00 * k
        _diag_box(b, bu - 0.07, bu + 0.07, PARAPET_Y - 0.67, PARAPET_Y - 0.37, 0.02, 0.32, m["trim"])
    # Limestone parapet coping along West & Diagonal street parapets
    b.box((W + 0.16, PARAPET_Y + 0.07, 0.0), (0.44, 0.14, WZ), m["limestone"])
    _diag_box(b, 0.0, DIAG_LEN, PARAPET_Y, PARAPET_Y + 0.14, -0.38, 0.06, m["limestone"])
    # Signature Flatiron Prow Pediment Crest crowning the sharp tip (y = 12.50 .. 14.10 m)
    b.box((PROW_CX, PARAPET_Y + 0.58, S - 0.18), (PROW_W + 0.04, 1.16, 0.44), m["brick"], solid=True)
    b.box((PROW_CX, PARAPET_Y + 1.24, S - 0.14), (PROW_W + 0.34, 0.18, 0.56), m["limestone"])
    b.box((PROW_CX, PARAPET_Y + 1.44, S - 0.16), (2.20, 0.24, 0.46), m["brick"])
    b.box((PROW_CX, PARAPET_Y + 1.60, S - 0.14), (2.46, 0.14, 0.54), m["limestone"])
    # Limestone oculus medallion centered on prow pediment
    b.box((PROW_CX, PARAPET_Y + 0.60, S + 0.05), (0.72, 0.72, 0.10), m["limestone"])
    b.box((PROW_CX, PARAPET_Y + 0.60, S + 0.08), (0.42, 0.42, 0.08), m["brick_dark"])

    # --- North Street/Alley Facade (-Z = -15.00, 25.0 m wide): Open Rear Delivery Door + Windows ---
    b.wall("x", N + T / 2, W, E, FLOOR2_Y, m["brick_dark"],
           gaps=[(-6.00, 1.60, FLOOR_Y, FLOOR_Y + 2.30), (-1.20, 1.50, 1.25, 2.75), (3.60, 1.50, 1.25, 2.75), (8.00, 1.50, 1.25, 2.75)],
           thick=T, bottom=FLOOR_Y)
    b.box((-6.00, FLOOR_Y + 2.38, N - 0.02), (1.84, 0.16, 0.12), m["limestone"])
    b.box((-6.00 + 0.72, FLOOR_Y + 1.15, N + T + 0.68), (0.06, 2.26, 1.32), m["door"])
    b.box((-6.00, FLOOR_Y / 2, N - 0.50), (2.10, FLOOR_Y, 1.00), m["concrete"], solid=True)
    for wx in (-1.20, 3.60, 8.00):
        b.box((wx, 2.00, N + T / 2), (1.50, 1.50, 0.05), m["glass"])
        b.hit((wx, 2.00, N + T / 2), (1.50, 1.50, 0.12))
        b.box((wx, 1.19, N - 0.03), (1.66, 0.12, 0.10), m["limestone"])
        b.box((wx, 2.82, N - 0.03), (1.68, 0.14, 0.10), m["limestone"])
    north_xs = (-8.50, -4.25, 0.00, 4.25, 8.20)
    for y_bot, y_top, wy0, wy1 in (
        (FLOOR2_Y, FLOOR3_Y, 5.10, 6.90),
        (FLOOR3_Y, ROOF_Y + 0.60, 8.60, 10.40),
    ):
        b.wall("x", N + T / 2, W, E, y_top, m["brick_dark"],
               gaps=[(x, 1.30, wy0, wy1) for x in north_xs], thick=T, bottom=y_bot)
        for ux in north_xs:
            b.box((ux, (wy0 + wy1) / 2, N + T / 2), (1.30, wy1 - wy0, 0.05), m["glass"])
            b.hit((ux, (wy0 + wy1) / 2, N + T / 2), (1.30, wy1 - wy0, 0.12))
            b.box((ux, wy0 - 0.05, N - 0.03), (1.46, 0.10, 0.10), m["limestone"])
            b.box((ux, wy1 + 0.06, N - 0.03), (1.48, 0.12, 0.10), m["limestone"])
    # North brick parapet cap
    b.box((0.0, ROOF_Y + 0.65, N + T / 2), (WX, 0.12, T + 0.06), m["limestone"])

    # --- Floor Slabs, Triangular Flat Roof, and Walkable Wedge Retail Interior ---
    b.slab(inner, FLOOR2_Y - 0.28, FLOOR2_Y, m["plaster"], solid=True)
    b.slab(inner, ROOF_Y - 0.12, ROOF_Y + 0.12, m["roof"], solid=True)
    # Cast-iron structural columns placed cleanly inside the wedge floor plate
    col_pts = [(-8.60, 4.00), (-8.60, -2.50), (-8.60, -9.00), (-3.50, -2.50), (-3.50, -9.00), (2.00, -9.00)]
    for cx, cz in col_pts:
        b.box((cx, (FLOOR_Y + FLOOR2_Y - 0.28) / 2, cz), (0.24, FLOOR2_Y - 0.28 - FLOOR_Y, 0.24), m["iron"], solid=True)
    # Sales counter along west interior wall + merchandising islands well clear of prow walkway
    b.box((-10.80, FLOOR_Y + 0.48, 0.50), (0.95, 0.96, 8.00), m["counter"], solid=True)
    b.box((-6.20, FLOOR_Y + 0.82, -5.50), (0.90, 1.64, 5.20), m["shelf"], solid=True)
    b.box((-1.00, FLOOR_Y + 0.82, -6.50), (0.90, 1.64, 4.60), m["shelf"], solid=True)

    notes = (
        "Midwest kit three-storey brick Flatiron wedge commercial building (25.00 x 30.00 m right-triangle "
        "plan with blunted 3.60 m sharp prow at +Z; cornice 12.50 m, prow pediment crest 14.17 m). "
        "Open walk-in double entrance at the sharp prow (2.00 x 2.44 m with swung-in `door` leaves), "
        "full retail storefronts and blank sign bands along both the 30 m West street and 36.85 m diagonal "
        "Market Road facades, Indiana limestone belt courses and keystoned lintels, wrapping bracketed "
        "`trim` cornice, open rear North delivery door (1.60 x 2.30 m), and walkable wedge retail interior. "
        "Game-painted roles: `trim`, `door`. Sharp prow faces +Z; zero on ground. Solid collider: `solid-colonly`."
    )
    parts = [b.seen, b.solid]
    record = oc.export("kit_flatiron", parts, notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("kit_flatiron", record["size_m"], shots=(("front", -12, 18), ("back", 168, 18)), middle=bl((-3.5, 6.0, 0.0)))


if __name__ == "__main__":
    build()
