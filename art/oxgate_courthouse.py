"""Oxgate Landmark: County Courthouse (50.00 x 36.00 m), three storeys of Indiana limestone
with four classical columned porticos, walk-in entrances on all four sides, and a central clock tower.

Run with:  python3 art/build.py oxgate_courthouse
Writes mods/base/models/oxgate_courthouse.glb and art/data/oxgate_courthouse.json.

Designed to stand in the middle of Oxgate's Courthouse Square green:
  * Exact 50.00 x 36.00 m overall footprint including all four projecting porticos and stone stairs
    (main three-storey limestone block 43.60 x 29.60 m, porticos projecting 1.40 m, 6-step civic
    stairs projecting 1.80 m to +-25.00 m along X and +-18.00 m along Z).
  * Rusticated limestone raised basement (y = 0 .. 1.08 m), three tall Indiana limestone storeys
    (cornice at 15.80 m, balustrade 16.90 m), hipped dark-slate roof (20.40 m), and central
    four-faced limestone clock tower with open belfry, hanging bronze bell, and verdigris copper
    cupola dome & brass finial rising to 39.2 m.
  * Walk-in entrances on ALL FOUR sides (+Z, -Z, +X, -X): 2.80 x 3.20 m open double doorways with
    swung-in mahogany `door` leaves leading straight through a marble-paved cross-hall and central
    eight-pier rotunda with county clerk counters and oak waiting benches.

Measured the game's way (art/lib/oc_game.py): +X east, +Y up, +Z south. Zero on ground at centre.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "limestone": "#d5cebf",
    "limestone_dark": "#b4ac9b",
    "limestone_light": "#e5e0d4",
    "slate": "#3d454d",
    "copper": "#4f8a73",
    "bronze": "#3a3228",
    "brass": "#caa042",
    "glass": "#243540",
    "clock_face": "#f3ecd9",
    "door": "#583022",
    "marble": "#dfd9cd",
    "marble_dark": "#6d675f",
    "oak": "#6c482c",
    "plaster": "#ebe6da",
    "dark": "#1c1e20",
}

BX, BZ = 43.60, 29.60              # Main masonry block
W, E = -BX / 2, BX / 2             # -21.80 .. +21.80
N, S = -BZ / 2, BZ / 2             # -14.80 .. +14.80
T = 0.50

FLOOR_Y = 1.08                     # 6 risers x 0.18 m
FLOOR2_Y = 6.08
FLOOR3_Y = 11.18
CORNICE_Y = 15.80
PARAPET_Y = 16.95
ROOF_TOP_Y = 20.40


def _column(b, m, x, z, y0, y1, r=0.34, solid=True):
    """Classical Indiana limestone column with square plinth, cylindrical shaft, and capital."""
    b.box((x, y0 + 0.22, z), (r * 2.55, 0.44, r * 2.55), m["limestone_light"], solid=solid)
    prof = [(y0 + 0.44, r * 1.10), (y0 + 0.62, r * 1.00), (y1 - 0.44, r * 0.88), (y1 - 0.26, r * 1.08)]
    b.seen.lathe((x, -z), prof, 12, m["limestone_light"])
    if solid:
        b.hit((x, (y0 + y1) / 2, z), (r * 1.9, y1 - y0, r * 1.9))
    b.box((x, y1 - 0.22, z), (r * 2.65, 0.44, r * 2.65), m["limestone_light"], solid=solid)


def _window_ns(b, m, x, z_face, sgn, y0, y1, w=1.65):
    """Tall courthouse window on North (sgn=-1) or South (sgn=+1) facade."""
    yc, h = (y0 + y1) / 2, y1 - y0
    z_in = z_face - sgn * (T / 2)
    b.box((x, yc, z_in), (w, h, 0.06), m["glass"])
    b.hit((x, yc, z_in), (w, h, 0.14))
    b.box((x, y0 - 0.08, z_face + sgn * 0.07), (w + 0.28, 0.16, 0.20), m["limestone_light"])
    b.box((x, y1 + 0.14, z_face + sgn * 0.06), (w + 0.34, 0.28, 0.18), m["limestone_light"])
    b.box((x, y1 + 0.18, z_face + sgn * 0.10), (0.34, 0.38, 0.22), m["limestone_light"])  # keystone
    b.box((x, yc, z_face - sgn * 0.08), (w, 0.07, 0.06), m["bronze"])
    b.box((x, yc, z_face - sgn * 0.08), (0.07, h, 0.06), m["bronze"])


def _window_ew(b, m, z, x_face, sgn, y0, y1, w=1.65):
    """Tall courthouse window on West (sgn=-1) or East (sgn=+1) facade."""
    yc, h = (y0 + y1) / 2, y1 - y0
    x_in = x_face - sgn * (T / 2)
    b.box((x_in, yc, z), (0.06, h, w), m["glass"])
    b.hit((x_in, yc, z), (0.14, h, w))
    b.box((x_face + sgn * 0.07, y0 - 0.08, z), (0.20, 0.16, w + 0.28), m["limestone_light"])
    b.box((x_face + sgn * 0.06, y1 + 0.14, z), (0.18, 0.28, w + 0.34), m["limestone_light"])
    b.box((x_face + sgn * 0.10, y1 + 0.18, z), (0.22, 0.38, 0.34), m["limestone_light"])  # keystone
    b.box((x_face - sgn * 0.08, yc, z), (0.06, 0.07, w), m["bronze"])
    b.box((x_face - sgn * 0.08, yc, z), (0.06, h, 0.07), m["bronze"])


def _clock_face(b, m, cx, cy, cz, axis, sgn, radius=1.55):
    """Circular clock dial with bronze bezel, 12 hour markers, and hands showing 10:10."""
    # Back dial disc (16-sided extruded thin slab)
    pts = []
    segs = 16
    for k in range(segs):
        ang = 2 * math.pi * k / segs
        u, v = math.cos(ang) * radius, math.sin(ang) * radius
        pts.append((u, v))
    # Build bezel ring & dial using thin boxes/prisms oriented to axis
    if axis == "z":
        b.box((cx, cy, cz + sgn * 0.04), (radius * 2.12, radius * 2.12, 0.12), m["bronze"])
        b.box((cx, cy, cz + sgn * 0.09), (radius * 1.88, radius * 1.88, 0.08), m["clock_face"])
        # Hands (10:10) + center boss
        b.beam((cx, cy, cz + sgn * 0.15), (cx - sgn * radius * 0.56, cy + radius * 0.34, cz + sgn * 0.15),
               0.14, 0.08, m["bronze"])
        b.beam((cx, cy, cz + sgn * 0.16), (cx + sgn * radius * 0.70, cy + radius * 0.44, cz + sgn * 0.16),
               0.10, 0.08, m["bronze"])
        b.box((cx, cy, cz + sgn * 0.17), (0.22, 0.22, 0.10), m["brass"])
        # 4 cardinal hour ticks
        for du, dv, sx, sy in ((0, radius * 0.78, 0.12, 0.28), (0, -radius * 0.78, 0.12, 0.28),
                               (radius * 0.78, 0, 0.28, 0.12), (-radius * 0.78, 0, 0.28, 0.12)):
            b.box((cx + du, cy + dv, cz + sgn * 0.14), (sx, sy, 0.06), m["bronze"])
    else:
        b.box((cx + sgn * 0.04, cy, cz), (0.12, radius * 2.12, radius * 2.12), m["bronze"])
        b.box((cx + sgn * 0.09, cy, cz), (0.08, radius * 1.88, radius * 1.88), m["clock_face"])
        b.beam((cx + sgn * 0.15, cy, cz), (cx + sgn * 0.15, cy + radius * 0.34, cz - sgn * radius * 0.56),
               0.14, 0.08, m["bronze"])
        b.beam((cx + sgn * 0.16, cy, cz), (cx + sgn * 0.16, cy + radius * 0.44, cz + sgn * radius * 0.70),
               0.10, 0.08, m["bronze"])
        b.box((cx + sgn * 0.17, cy, cz), (0.10, 0.22, 0.22), m["brass"])
        for du, dv, sz, sy in ((0, radius * 0.78, 0.12, 0.28), (0, -radius * 0.78, 0.12, 0.28),
                               (radius * 0.78, 0, 0.28, 0.12), (-radius * 0.78, 0, 0.28, 0.12)):
            b.box((cx + sgn * 0.14, cy + dv, cz + du), (0.06, sy, sz), m["bronze"])


def build():
    oc.reset()
    m = {role: oc.mat(role, c, rough=0.28 if role in ("glass", "brass", "marble") else 0.86)
         for role, c in COLOURS.items()}
    b = Build("oxgate_courthouse")
    b.first = m["limestone"]

    # --- Rusticated Indiana limestone raised plinth (-0.50 .. +1.08 m) & marble floor ---
    b.box((0.0, (FLOOR_Y - 0.50) / 2, 0.0), (BX + 0.40, FLOOR_Y + 0.50, BZ + 0.40), m["limestone_dark"], solid=True)
    b.box((0.0, FLOOR_Y + 0.015, 0.0), (BX - 2 * T, 0.03, BZ - 2 * T), m["marble"])
    # Cross-hall dark marble runner borders and central rotunda floor compass star
    b.box((0.0, FLOOR_Y + 0.022, 0.0), (BX - 2 * T, 0.02, 5.40), m["marble_dark"])
    b.box((0.0, FLOOR_Y + 0.024, 0.0), (BX - 2 * T, 0.02, 4.70), m["marble"])
    b.box((0.0, FLOOR_Y + 0.022, 0.0), (5.40, 0.02, BZ - 2 * T), m["marble_dark"])
    b.box((0.0, FLOOR_Y + 0.024, 0.0), (4.70, 0.02, BZ - 2 * T), m["marble"])
    b.box((0.0, FLOOR_Y + 0.028, 0.0), (6.60, 0.02, 6.60), m["marble_dark"])
    b.box((0.0, FLOOR_Y + 0.032, 0.0), (5.40, 0.02, 5.40), m["marble"])
    b.box((0.0, FLOOR_Y + 0.036, 0.0), (2.20, 0.02, 2.20), m["brass"])

    # --- Main Three-Storey Indiana Limestone Exterior Walls (4 sides, open door on each!) ---
    ns_win_xs = (-18.4, -14.8, -11.2, -7.6, 7.6, 11.2, 14.8, 18.4)
    ns_center_xs = (-3.6, 0.0, 3.6)
    ew_win_zs = (-11.2, -7.4, 7.4, 11.2)
    ew_center_zs = (-3.4, 0.0, 3.4)

    # Floor 1 (y = 1.08 .. 6.08): open 2.80 x 3.20 m entrance on all 4 sides + flanking windows
    for sgn, zf in ((-1, N), (1, S)):
        gaps_f1 = [(0.0, 2.80, FLOOR_Y, FLOOR_Y + 3.20), (0.0, 2.80, FLOOR_Y + 3.45, FLOOR_Y + 4.25)]
        gaps_f1 += [(x, 1.65, 2.15, 4.75) for x in ns_win_xs]
        gaps_f1 += [(x, 1.50, 2.15, 4.75) for x in (-3.6, 3.6)]
        b.wall("x", zf - sgn * (T / 2), W, E, FLOOR2_Y, m["limestone"], gaps=gaps_f1, thick=T, bottom=FLOOR_Y)
        for ux in ns_win_xs:
            _window_ns(b, m, ux, zf, sgn, 2.15, 4.75)
        for ux in (-3.6, 3.6):
            _window_ns(b, m, ux, zf, sgn, 2.15, 4.75, w=1.50)
        # Door transom glass, bronze header, limestone surround & swung-in mahogany `door` leaves
        b.box((0.0, FLOOR_Y + 3.85, zf - sgn * (T / 2)), (2.80, 0.80, 0.06), m["glass"])
        b.box((0.0, FLOOR_Y + 3.32, zf - sgn * 0.14), (3.00, 0.24, 0.30), m["bronze"])
        b.box((-1.58, FLOOR_Y + 2.15, zf + sgn * 0.06), (0.36, 4.30, 0.20), m["limestone_light"])
        b.box((1.58, FLOOR_Y + 2.15, zf + sgn * 0.06), (0.36, 4.30, 0.20), m["limestone_light"])
        b.box((0.0, FLOOR_Y + 4.42, zf + sgn * 0.08), (3.70, 0.34, 0.26), m["limestone_light"])
        for ds in (-1, 1):
            b.box((ds * 1.32, FLOOR_Y + 1.56, zf - sgn * (T + 0.64)), (0.08, 3.10, 1.22), m["door"])

    for sgn, xf in ((-1, W), (1, E)):
        gaps_f1 = [(0.0, 2.80, FLOOR_Y, FLOOR_Y + 3.20), (0.0, 2.80, FLOOR_Y + 3.45, FLOOR_Y + 4.25)]
        gaps_f1 += [(z, 1.65, 2.15, 4.75) for z in ew_win_zs]
        gaps_f1 += [(z, 1.50, 2.15, 4.75) for z in (-3.4, 3.4)]
        b.wall("z", xf - sgn * (T / 2), N, S, FLOOR2_Y, m["limestone"], gaps=gaps_f1, thick=T, bottom=FLOOR_Y)
        for uz in ew_win_zs:
            _window_ew(b, m, uz, xf, sgn, 2.15, 4.75)
        for uz in (-3.4, 3.4):
            _window_ew(b, m, uz, xf, sgn, 2.15, 4.75, w=1.50)
        b.box((xf - sgn * (T / 2), FLOOR_Y + 3.85, 0.0), (0.06, 0.80, 2.80), m["glass"])
        b.box((xf - sgn * 0.14, FLOOR_Y + 3.32, 0.0), (0.30, 0.24, 3.00), m["bronze"])
        b.box((xf + sgn * 0.06, FLOOR_Y + 2.15, -1.58), (0.20, 4.30, 0.36), m["limestone_light"])
        b.box((xf + sgn * 0.06, FLOOR_Y + 2.15, 1.58), (0.20, 4.30, 0.36), m["limestone_light"])
        b.box((xf + sgn * 0.08, FLOOR_Y + 4.42, 0.0), (0.26, 0.34, 3.70), m["limestone_light"])
        for ds in (-1, 1):
            b.box((xf - sgn * (T + 0.64), FLOOR_Y + 1.56, ds * 1.32), (1.22, 3.10, 0.08), m["door"])

    # Floors 2 & 3 (y = 6.08 .. 11.18 .. 15.80) on all 4 facades
    all_ns_xs = ns_win_xs + ns_center_xs
    all_ew_zs = ew_win_zs + ew_center_zs
    for y_bot, y_top, wy0, wy1 in (
        (FLOOR2_Y, FLOOR3_Y, 7.15, 10.05),
        (FLOOR3_Y, CORNICE_Y, 12.15, 14.55),
    ):
        for sgn, zf in ((-1, N), (1, S)):
            b.wall("x", zf - sgn * (T / 2), W, E, y_top, m["limestone"],
                   gaps=[(x, 1.65, wy0, wy1) for x in all_ns_xs], thick=T, bottom=y_bot)
            for ux in all_ns_xs:
                _window_ns(b, m, ux, zf, sgn, wy0, wy1)
        for sgn, xf in ((-1, W), (1, E)):
            b.wall("z", xf - sgn * (T / 2), N, S, y_top, m["limestone"],
                   gaps=[(z, 1.65, wy0, wy1) for z in all_ew_zs], thick=T, bottom=y_bot)
            for uz in all_ew_zs:
                _window_ew(b, m, uz, xf, sgn, wy0, wy1)

    # --- Corner Quoins, Belt Courses, Main Cornice & Stone Parapet Balustrade ---
    for sx in (-1, 1):
        for sz in (-1, 1):
            b.box((sx * (BX / 2 - 0.50), (FLOOR_Y + CORNICE_Y) / 2, sz * (BZ / 2 - 0.50)),
                  (1.24, CORNICE_Y - FLOOR_Y, 1.24), m["limestone_dark"])
    # Belt courses at floors 1, 2, 3 (projecting cleanly past walls to avoid any coplanar z-fighting)
    for by, bh, bo in ((FLOOR_Y + 0.10, 0.22, 0.30), (FLOOR2_Y, 0.30, 0.24), (FLOOR3_Y, 0.26, 0.20)):
        b.box((0.0, by, 0.0), (BX + 2 * bo, bh, BZ + 2 * bo), m["limestone_light"])
    # Bold overhanging classical limestone cornice (y = 15.30 .. 16.05) + perimeter parapet
    b.box((0.0, CORNICE_Y - 0.28, 0.0), (BX + 1.00, 0.32, BZ + 1.00), m["limestone_light"])
    b.box((0.0, CORNICE_Y + 0.05, 0.0), (BX + 1.50, 0.38, BZ + 1.50), m["limestone_light"], solid=True)
    # Stone parapet wall ringing the roof edge
    for sgn, zf in ((-1, N), (1, S)):
        b.box((0.0, (CORNICE_Y + 0.24 + PARAPET_Y) / 2, zf - sgn * 0.22), (BX + 0.20, PARAPET_Y - CORNICE_Y - 0.24, 0.44), m["limestone"])
        b.box((0.0, PARAPET_Y + 0.08, zf - sgn * 0.22), (BX + 0.40, 0.16, 0.60), m["limestone_light"])
    for sgn, xf in ((-1, W), (1, E)):
        b.box((xf - sgn * 0.22, (CORNICE_Y + 0.24 + PARAPET_Y) / 2, 0.0), (0.44, PARAPET_Y - CORNICE_Y - 0.24, BZ + 0.20), m["limestone"])
        b.box((xf - sgn * 0.22, PARAPET_Y + 0.08, 0.0), (0.60, 0.16, BZ + 0.40), m["limestone_light"])

    # --- Four Projecting Classical Columned Porticos & Walkable 6-Step Civic Stairs ---
    PORT_D = 1.40                  # Portico projection from main wall
    STAIR_STEPS = 6
    STEP_H = FLOOR_Y / STAIR_STEPS  # 0.18 m
    STEP_D = 0.30                  # 6 x 0.30 = 1.80 m -> total 1.40 + 1.80 = 3.20 m (exact 50 x 36 m!)

    # North (-Z) and South (+Z) Porticos (11.60 m wide)
    for sgn, zf in ((-1, N), (1, S)):
        pz_out = zf + sgn * PORT_D
        # Portico landing platform (-0.50 .. FLOOR_Y)
        b.box((0.0, (FLOOR_Y - 0.50) / 2, zf + sgn * (PORT_D / 2)), (11.60, FLOOR_Y + 0.50, PORT_D), m["limestone_dark"], solid=True)
        b.box((0.0, FLOOR_Y - 0.04, zf + sgn * (PORT_D / 2)), (11.80, 0.10, PORT_D + 0.10), m["limestone_light"])
        # 6 walkable stone steps (z = pz_out .. pz_out + sgn * 1.80 = +-18.00 exact!)
        for k in range(STAIR_STEPS):
            sh = FLOOR_Y - (k + 1) * STEP_H
            if sh < 0.01:
                sh = STEP_H
            step_top = FLOOR_Y - k * STEP_H
            sz_mid = pz_out + sgn * (k * STEP_D + STEP_D / 2)
            b.box((0.0, step_top / 2, sz_mid), (8.40, step_top, STEP_D), m["limestone_light"], solid=True)
        # Flanking stair cheek walls & bronze civic globe lamps
        for sx in (-4.55, 4.55):
            b.box((sx, 0.72, pz_out + sgn * 0.90), (0.70, 1.44, 1.80), m["limestone_dark"], solid=True)
            b.box((sx, 1.50, pz_out + sgn * 0.90), (0.82, 0.14, 1.92), m["limestone_light"])
            b.box((sx, 2.02, pz_out + sgn * 1.45), (0.14, 0.90, 0.14), m["bronze"])
            b.box((sx, 2.60, pz_out + sgn * 1.45), (0.34, 0.34, 0.34), m["clock_face"])
        # Four monumental limestone portico columns (rising 3 storeys to entablature y = 14.90)
        for cx in (-4.90, -1.75, 1.75, 4.90):
            _column(b, m, cx, pz_out - sgn * 0.34, FLOOR_Y, 14.90, r=0.38)
        # Portico entablature & classical triangular gable pediment
        b.box((0.0, 15.42, zf + sgn * (PORT_D / 2)), (11.80, 1.04, PORT_D + 0.40), m["limestone_light"], solid=True)
        b.box((0.0, 16.06, zf + sgn * (PORT_D / 2 + 0.10)), (12.40, 0.32, PORT_D + 0.70), m["limestone_light"])
        b.gable((0.0, 16.22, zf + sgn * (PORT_D / 2)), (12.00, PORT_D + 0.40), 2.35, m["limestone_light"], ridge="z", ends=m["limestone"])

    # West (-X) and East (+X) Porticos (10.60 m wide)
    for sgn, xf in ((-1, W), (1, E)):
        px_out = xf + sgn * PORT_D
        b.box((xf + sgn * (PORT_D / 2), (FLOOR_Y - 0.50) / 2, 0.0), (PORT_D, FLOOR_Y + 0.50, 10.60), m["limestone_dark"], solid=True)
        b.box((xf + sgn * (PORT_D / 2), FLOOR_Y - 0.04, 0.0), (PORT_D + 0.10, 0.10, 10.80), m["limestone_light"])
        # 6 walkable stone steps reaching +-25.00 exact!
        for k in range(STAIR_STEPS):
            step_top = FLOOR_Y - k * STEP_H
            sx_mid = px_out + sgn * (k * STEP_D + STEP_D / 2)
            b.box((sx_mid, step_top / 2, 0.0), (STEP_D, step_top, 7.60), m["limestone_light"], solid=True)
        for sz in (-4.15, 4.15):
            b.box((px_out + sgn * 0.90, 0.72, sz), (1.80, 1.44, 0.70), m["limestone_dark"], solid=True)
            b.box((px_out + sgn * 0.90, 1.50, sz), (1.92, 0.14, 0.82), m["limestone_light"])
            b.box((px_out + sgn * 1.45, 2.02, sz), (0.14, 0.90, 0.14), m["bronze"])
            b.box((px_out + sgn * 1.45, 2.60, sz), (0.34, 0.34, 0.34), m["clock_face"])
        for cz in (-4.40, -1.65, 1.65, 4.40):
            _column(b, m, px_out - sgn * 0.34, cz, FLOOR_Y, 14.90, r=0.38)
        b.box((xf + sgn * (PORT_D / 2), 15.42, 0.0), (PORT_D + 0.40, 1.04, 10.80), m["limestone_light"], solid=True)
        b.box((xf + sgn * (PORT_D / 2 + 0.10), 16.06, 0.0), (PORT_D + 0.70, 0.32, 11.40), m["limestone_light"])
        b.gable((xf + sgn * (PORT_D / 2), 16.22, 0.0), (PORT_D + 0.40, 11.00), 2.25, m["limestone_light"], ridge="x", ends=m["limestone"])

    # --- Hipped Dark-Slate Main Roof (16.10 .. 20.40 m) ---
    b.seen.prism((0.0, 0.0, 16.10, BX - 0.40, BZ - 0.40), (0.0, 0.0, ROOF_TOP_Y, 16.00, 11.60), m["slate"])
    b.solid.prism((0.0, 0.0, 16.10, BX - 0.40, BZ - 0.40), (0.0, 0.0, ROOF_TOP_Y, 16.00, 11.60), b.first)

    # --- Grand Central Four-Faced Clock Tower & Verdigris Copper Dome (y = 19.8 .. 39.2 m) ---
    # Stage 1: Square limestone tower drum (9.6 x 9.6 m, y = 19.6 .. 25.0 m)
    b.box((0.0, 22.30, 0.0), (9.60, 5.40, 9.60), m["limestone"], solid=True)
    for sx in (-1, 1):
        for sz in (-1, 1):
            b.box((sx * 4.50, 22.30, sz * 4.50), (0.90, 5.40, 0.90), m["limestone_light"])
    b.box((0.0, 25.12, 0.0), (10.30, 0.36, 10.30), m["limestone_light"])
    # Louvered vents on Stage 1
    for sgn in (-1, 1):
        b.box((0.0, 22.50, sgn * 4.82), (2.20, 2.60, 0.14), m["bronze"])
        b.box((sgn * 4.82, 22.50, 0.0), (0.14, 2.60, 2.20), m["bronze"])

    # Stage 2: Four-faced Clock Stage (8.2 x 8.2 m, y = 25.3 .. 30.3 m)
    b.box((0.0, 27.80, 0.0), (8.20, 5.00, 8.20), m["limestone"], solid=True)
    for sx in (-1, 1):
        for sz in (-1, 1):
            b.box((sx * 3.85, 27.80, sz * 3.85), (0.80, 5.00, 0.80), m["limestone_light"])
    # Four clock faces (+Z, -Z, +X, -X)
    for sgn in (-1, 1):
        _clock_face(b, m, 0.0, 27.85, sgn * 4.10, "z", sgn, radius=1.55)
        _clock_face(b, m, sgn * 4.10, 27.85, 0.0, "x", sgn, radius=1.55)
    # Clock-stage projecting cornice & 4 corner stone finials
    b.box((0.0, 30.48, 0.0), (9.20, 0.42, 9.20), m["limestone_light"])
    for sx in (-3.95, 3.95):
        for sz in (-3.95, 3.95):
            b.box((sx, 31.00, sz), (0.66, 0.64, 0.66), m["limestone_light"])
            b.seen.lathe((sx, -sz), [(31.32, 0.28), (31.57, 0.16), (31.87, 0.24), (32.22, 0.0)], 8, m["copper"])

    # Stage 3: Open Belfry Pavilion (5.8 x 5.8 m, y = 30.7 .. 34.5 m) with hanging bronze bell
    b.box((0.0, 30.88, 0.0), (6.20, 0.36, 6.20), m["limestone"])
    for sx in (-2.55, 2.55):
        for sz in (-2.55, 2.55):
            _column(b, m, sx, sz, 31.06, 34.30, r=0.28, solid=False)
    b.box((0.0, 34.52, 0.0), (6.60, 0.46, 6.60), m["limestone_light"])
    # Hanging bronze civic bell inside open belfry
    b.box((0.0, 34.10, 0.0), (1.80, 0.20, 0.22), m["bronze"])
    b.seen.lathe((0.0, 0.0),
                 [(32.15, 0.95), (32.37, 0.86), (33.10, 0.62), (33.60, 0.48), (33.90, 0.18), (34.10, 0.08)],
                 12, m["brass"])

    # Stage 4: Verdigris Copper Cupola Dome & Brass Finial Spire (y = 34.75 .. 39.85 m)
    dome_prof = [
        (34.75, 3.10), (35.35, 3.00), (36.10, 2.72), (36.95, 2.15),
        (37.70, 1.30), (38.20, 0.55), (38.45, 0.28), (39.00, 0.0),
    ]
    b.seen.lathe((0.0, 0.0), dome_prof, 16, m["copper"])
    b.seen.lathe((0.0, 0.0), [(38.60, 0.24), (38.82, 0.26), (39.05, 0.06), (39.85, 0.0)], 8, m["brass"])

    # --- Walkable Interior Ground Floor: Cross-Hall, Central Eight-Pier Rotunda & Clerk Counters ---
    b.box((0.0, FLOOR2_Y - 0.18, 0.0), (BX - 2 * T, 0.36, BZ - 2 * T), m["plaster"], solid=True)
    # 8 limestone rotunda piers framing the central square crossing
    for sx in (-3.80, 3.80):
        for sz in (-3.80, 3.80):
            b.box((sx, (FLOOR_Y + FLOOR2_Y - 0.36) / 2, sz), (0.76, FLOOR2_Y - 0.36 - FLOOR_Y, 0.76), m["limestone_light"], solid=True)
    for sx in (-12.00, 12.00):
        for sz in (-3.80, 3.80):
            b.box((sx, (FLOOR_Y + FLOOR2_Y - 0.36) / 2, sz), (0.64, FLOOR2_Y - 0.36 - FLOOR_Y, 0.64), m["limestone_light"], solid=True)
    # Corner quadrant county offices (Clerk, Recorder, Treasurer, Auditor) with open oak service counters
    for sx in (-1, 1):
        for sz in (-1, 1):
            # Oak service counter facing the main cross-hall
            b.box((sx * 11.50, FLOOR_Y + 0.54, sz * 6.80), (9.20, 1.08, 0.90), m["oak"], solid=True)
            # Waiting bench along the cross-hall edge (clear of the 4.7 m central walkways)
            b.box((sx * 16.50, FLOOR_Y + 0.26, sz * 3.10), (3.00, 0.52, 0.56), m["oak"], solid=True)
            b.box((sx * 16.50, FLOOR_Y + 0.68, sz * 3.34), (3.00, 0.46, 0.10), m["oak"])

    notes = (
        "Oxgate County Courthouse (exact 50.00 x 36.00 m overall footprint including four classical "
        "columned porticos and 6-step walkable limestone stairs; cornice 15.80 m, clock tower finial "
        "39.85 m). Three storeys of Indiana limestone on a rusticated plinth, hipped dark-slate roof, "
        "central four-faced clock tower with open belfry, hanging brass bell, and verdigris copper dome. "
        "Open walk-in double doorways (2.80 x 3.20 m) on all four sides (+Z, -Z, +X, -X) leading straight "
        "through a marble-paved cross-hall and central rotunda with county clerk counters and benches. "
        "Zero on ground at centre. Solid collider: `solid-colonly`."
    )
    parts = [b.seen, b.solid]
    record = oc.export("oxgate_courthouse", parts, notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("oxgate_courthouse", record["size_m"], shots=(("front", 32, 20), ("back", 212, 20)), middle=bl((0, 14.0, 0.0)))


if __name__ == "__main__":
    build()
