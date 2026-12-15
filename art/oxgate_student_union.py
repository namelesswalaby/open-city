"""Oxgate University: Student Union (`oxgate_student_union`, 72.00 x 78.00 m, two storeys).

Built to the exact 72.00 x 78.00 m `union` rectangle in `tools/plan_oxgate_university.py`
(x = -7036..-6964, z = 7758..7836; Elm campus walk to North -Z, University Ave to South +Z,
Seventh & Eighth campus walks to West -X and East +X).

Features:
  * Exact wall footprint: 72.00 x 78.00 m (two tall collegiate storeys: ground 5.04 m, upper
    shell 4.40 m, stone cornice 10.60 m, hipped slate roof 14.80 m, central copper lantern 18.60 m).
  * Matches Oxgate University's collegiate red-brick & Indiana-limestone family (`oxgate_old_main`),
    with blank carved limestone `sign_panel` boards (11.00 x 0.95 m) above both North & South
    entrances and tall multi-pane windows along all four facades.
  * Four open, walk-aligned entrances with 2 broad limestone steps recessed inside the footprint
    (zero exterior step projection):
    - South (+Z, University Ave) & North (-Z, Elm walk): open 3.20 x 2.80 m double portals.
    - West (-X, Seventh walk) & East (+X, Eighth walk): open 2.80 x 2.65 m double portals.
  * Walkable ground-floor Commons Lounge & Lunch Counter: wide intersecting terrazzo concourses
    meeting in an expansive central lounge with seating clusters, study tables, brick fireplace
    hearth, and an East-side lunch counter with 10 stools and blank menu board. Second storey is
    a clean architectural shell.

Front faces +Z (University Avenue); zero on ground at centre. Solid collider: `solid-colonly`.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "brick": "#8c4235",           # Oxgate University collegiate red brick
    "limestone": "#d6cfc0",       # Indiana limestone plinth, porticos, sills & cornice
    "limestone_light": "#e5dfd2",
    "slate": "#384048",           # Dark hipped collegiate slate roof
    "copper": "#4e8770",          # Verdigris copper lantern dome
    "sign_panel": "#ece6d8",      # Blank carved limestone name tablets
    "glass": "#22333d",
    "bronze": "#3e352b",
    "terrazzo": "#dbd4c6",        # Walkable campus concourse floor
    "oak": "#69452a",             # Lounge wainscoting, study tables & lunch counter
    "rug": "#6f3a32",             # Collegiate crimson lounge rugs
    "leather": "#5c3b29",         # Tufted student-union lounge chairs & sofas
    "plaster": "#efeae0",
    "steel": "#778088",           # Lunch counter kitchen hood & trim
    "menu_board": "#2a2d30",      # Blank lunch counter menu board
    "door": "#4d2f1e",
    "lamp_warm": "#fff1cc",
    "roof": "#44474a",
}

WX, WZ = 72.00, 78.00             # Exact 72.00 x 78.00 m `union` rectangle
W, E = -WX / 2.0, WX / 2.0        # -36.00 .. +36.00
N, S = -WZ / 2.0, WZ / 2.0        # -39.00 .. +39.00
T = 0.44
FLOOR_Y = 0.36                    # 2 gentle 18 cm steps recessed inside each doorway
F2_Y = 5.40
EAVE_Y = 10.60
RIDGE_Y = 14.80


def _lounge_cluster(b, m, cx, cz):
    """Student union lounge seating group: rug, sofa, two armchairs & oak coffee table."""
    b.box((cx, FLOOR_Y + 0.014, cz), (6.40, 0.014, 5.20), m["rug"])
    b.box((cx, FLOOR_Y + 0.38, cz - 1.65), (2.60, 0.68, 0.96), m["leather"], solid=True)
    b.box((cx, FLOOR_Y + 0.38, cz + 1.65), (2.60, 0.68, 0.96), m["leather"], solid=True)
    b.box((cx - 2.20, FLOOR_Y + 0.38, cz), (0.96, 0.68, 1.15), m["leather"], solid=True)
    b.box((cx + 2.20, FLOOR_Y + 0.38, cz), (0.96, 0.68, 1.15), m["leather"], solid=True)
    b.box((cx, FLOOR_Y + 0.28, cz), (1.70, 0.46, 0.92), m["oak"], solid=True)


def _study_table(b, m, cx, cz):
    """Long oak collegiate study table with benches."""
    b.box((cx, FLOOR_Y + 0.76, cz), (3.40, 0.08, 1.15), m["oak"], solid=True)
    for sx in (-1.20, 1.20):
        b.box((cx + sx, FLOOR_Y + 0.38, cz), (0.14, 0.72, 0.85), m["oak"], solid=True)
    for sz in (-0.84, 0.84):
        b.box((cx, FLOOR_Y + 0.44, cz + sz), (2.80, 0.08, 0.38), m["oak"], solid=True)


def _window_bay_x(b, m, x, z_face, sgn, y0, y1, w=2.20):
    yc, h = (y0 + y1) / 2.0, y1 - y0
    b.box((x, yc, z_face + sgn * 0.02), (w, h, 0.08), m["glass"])
    b.box((x, y0 - 0.09, z_face + sgn * 0.07), (w + 0.30, 0.16, 0.16), m["limestone_light"])
    b.box((x, y1 + 0.11, z_face + sgn * 0.07), (w + 0.34, 0.22, 0.16), m["limestone_light"])
    b.box((x, yc, z_face + sgn * 0.05), (0.07, h, 0.06), m["bronze"])


def _window_bay_z(b, m, z, x_face, sgn, y0, y1, w=2.20):
    yc, h = (y0 + y1) / 2.0, y1 - y0
    b.box((x_face + sgn * 0.02, yc, z), (0.08, h, w), m["glass"])
    b.box((x_face + sgn * 0.07, y0 - 0.09, z), (0.16, 0.16, w + 0.30), m["limestone_light"])
    b.box((x_face + sgn * 0.07, y1 + 0.11, z), (0.16, 0.22, w + 0.34), m["limestone_light"])
    b.box((x_face + sgn * 0.05, yc, z), (0.06, h, 0.07), m["bronze"])


def build():
    oc.reset()
    shiny = ("glass", "lamp_warm")
    m = {role: oc.mat(role, c, rough=0.28 if role in shiny else 0.88) for role, c in COLOURS.items()}
    b = Build("oxgate_student_union")
    b.first = m["brick"]

    # --- 1. Limestone Base Plinth (-0.45 .. +0.36 m) & Terrazzo Concourse Floor ---
    # Recess 1.80 m entry vestibules at N, S, W, E so 2 broad walkable steps stay strictly INSIDE 72 x 78 m!
    b.box((0.0, (FLOOR_Y - 0.45) / 2.0, 0.0), (WX - 3.60, FLOOR_Y + 0.45, WZ - 3.60), m["limestone"], solid=True)
    # Four corner base pads filling exact 72 x 78 m footprint outside the 4 recessed entry aprons
    for sx in (-1, 1):
        b.box((sx * 20.50, (FLOOR_Y - 0.45) / 2.0, S - 0.90), (31.00, FLOOR_Y + 0.45, 1.80), m["limestone"], solid=True)
        b.box((sx * 20.50, (FLOOR_Y - 0.45) / 2.0, N + 0.90), (31.00, FLOOR_Y + 0.45, 1.80), m["limestone"], solid=True)
        b.box((sx * (E - 0.90), (FLOOR_Y - 0.45) / 2.0, 22.00), (1.80, FLOOR_Y + 0.45, 34.00), m["limestone"], solid=True)
        b.box((sx * (E - 0.90), (FLOOR_Y - 0.45) / 2.0, -22.00), (1.80, FLOOR_Y + 0.45, 34.00), m["limestone"], solid=True)
    # Broad 2-step limestone stairs recessed into all 4 walk entrances (flush to 72 x 78 m edge!)
    for sgn, z_edge in ((1, S), (-1, N)):
        b.box((0.0, (0.18 - 0.45) / 2.0, z_edge - sgn * 0.90), (10.00, 0.18 + 0.45, 1.80), m["limestone_light"], solid=True)
        b.box((0.0, 0.27, z_edge - sgn * 1.45), (10.00, 0.18, 0.70), m["limestone_light"], solid=True)
    for sgn, x_edge in ((1, E), (-1, W)):
        b.box((x_edge - sgn * 0.90, (0.18 - 0.45) / 2.0, 0.0), (1.80, 0.18 + 0.45, 10.00), m["limestone_light"], solid=True)
        b.box((x_edge - sgn * 1.45, 0.27, 0.0), (0.70, 0.18, 10.00), m["limestone_light"], solid=True)
    # Main ground-floor terrazzo slab
    b.box((0.0, FLOOR_Y + 0.012, 0.0), (WX - 4.00, 0.024, WZ - 4.00), m["terrazzo"])

    # --- 2. Outer Collegiate Brick Walls (y = 0.36 .. 10.60 m) & Recessed Porticos ---
    # South (+Z, University Ave) & North (-Z, Elm Walk) Walls:
    #   Recessed central portico bay (-5.00 .. +5.00, inset 1.80 m) with OPEN 3.20 x 2.80 m double doors
    ns_win_xs = (-31.0, -25.0, -19.0, -13.0, -8.5, 8.5, 13.0, 19.0, 25.0, 31.0)
    for sgn, zf in ((1, S), (-1, N)):
        z_in = zf - sgn * 1.80
        # Flanking main brick walls (-36..-5 and +5..+36)
        b.wall("x", zf - sgn * (T / 2.0), W, -5.00, EAVE_Y, m["brick"], thick=T, bottom=FLOOR_Y)
        b.wall("x", zf - sgn * (T / 2.0), 5.00, E, EAVE_Y, m["brick"], thick=T, bottom=FLOOR_Y)
        # Upper portico lintel & entablature flush to zf (y = 4.60 .. EAVE_Y) + 4 limestone columns!
        b.wall("x", zf - sgn * (T / 2.0), -5.00, 5.00, EAVE_Y, m["limestone"], thick=T, bottom=4.60)
        b.box((0.0, 4.70, (z_in + zf) / 2.0), (10.00, 0.28, 1.80), m["limestone"], solid=True)
        for cx in (-4.40, -2.20, 2.20, 4.40):
            b.box((cx, 2.39, zf - sgn * 0.34), (0.48, 4.42, 0.48), m["limestone_light"], solid=True)
            b.box((cx, 0.27, zf - sgn * 0.34), (0.62, 0.18, 0.62), m["limestone"], solid=True)
        # Recessed portico wall with OPEN 3.20 x 2.80 m doorway & transom glass
        b.wall("x", z_in - sgn * (T / 2.0), -5.20, 5.20, 4.70, m["limestone"],
               gaps=[(0.0, 3.20, FLOOR_Y, FLOOR_Y + 2.80), (0.0, 3.20, FLOOR_Y + 2.92, 4.10)],
               thick=T, bottom=FLOOR_Y)
        b.box((0.0, 3.69, z_in - sgn * (T / 2.0)), (3.20, 0.82, 0.06), m["glass"])
        b.hit((0.0, 3.69, z_in - sgn * (T / 2.0)), (3.20, 0.82, 0.14))
        for ds in (-1, 1):
            b.box((ds * 1.52, FLOOR_Y + 1.38, z_in - sgn * (T + 0.65)), (0.08, 2.72, 1.24), m["door"])
        # Portico cheek returns
        for cs in (-1, 1):
            b.wall("z", cs * (5.00 - T / 2.0), min(z_in, zf - sgn * T), max(z_in, zf - sgn * T),
                   4.70, m["limestone"], thick=T, bottom=FLOOR_Y)
        # BLANK carved stone `sign_panel` (11.00 x 0.95 m) above portico!
        b.box((0.0, 5.55, zf + sgn * 0.06), (11.00, 0.95, 0.12), m["sign_panel"])
        b.box((0.0, 4.54, (z_in + zf) / 2.0), (4.60, 0.06, 0.50), m["lamp_warm"])
        # Rhythmic 2-storey collegiate windows across both wings + 3 tall upper hall windows over portico
        for wx in ns_win_xs:
            _window_bay_x(b, m, wx, zf, sgn, 1.35, 4.25, 2.30)
            _window_bay_x(b, m, wx, zf, sgn, 6.20, 9.10, 2.30)
        for wx in (-3.20, 0.0, 3.20):
            _window_bay_x(b, m, wx, zf, sgn, 6.45, 9.15, 2.00)

    # West (-X, Seventh Walk) & East (+X, Eighth Walk) Walls:
    #   Recessed central walk entrance (-5.00 .. +5.00, inset 1.80 m) with OPEN 2.80 x 2.65 m double doors
    ew_win_zs = (-33.0, -27.0, -21.0, -15.0, -9.0, 9.0, 15.0, 21.0, 27.0, 33.0)
    for sgn, xf in ((-1, W), (1, E)):
        x_in = xf - sgn * 1.80
        b.wall("z", xf - sgn * (T / 2.0), N + T, -5.00, EAVE_Y, m["brick"], thick=T, bottom=FLOOR_Y)
        b.wall("z", xf - sgn * (T / 2.0), 5.00, S - T, EAVE_Y, m["brick"], thick=T, bottom=FLOOR_Y)
        b.wall("z", xf - sgn * (T / 2.0), -5.00, 5.00, EAVE_Y, m["limestone"], thick=T, bottom=4.60)
        b.box(((x_in + xf) / 2.0, 4.70, 0.0), (1.80, 0.28, 10.00), m["limestone"], solid=True)
        for cz in (-4.40, -2.00, 2.00, 4.40):
            b.box((xf - sgn * 0.34, 2.39, cz), (0.48, 4.42, 0.48), m["limestone_light"], solid=True)
            b.box((xf - sgn * 0.34, 0.27, cz), (0.62, 0.18, 0.62), m["limestone"], solid=True)
        b.wall("z", x_in - sgn * (T / 2.0), -5.20, 5.20, 4.70, m["limestone"],
               gaps=[(0.0, 2.80, FLOOR_Y, FLOOR_Y + 2.65), (0.0, 2.80, FLOOR_Y + 2.77, 4.00)],
               thick=T, bottom=FLOOR_Y)
        b.box((x_in - sgn * (T / 2.0), 3.56, 0.0), (0.06, 0.86, 2.80), m["glass"])
        b.hit((x_in - sgn * (T / 2.0), 3.56, 0.0), (0.14, 0.86, 2.80))
        for ds in (-1, 1):
            b.box((x_in - sgn * (T + 0.58), FLOOR_Y + 1.30, ds * 1.32), (1.10, 2.58, 0.08), m["door"])
        for cs in (-1, 1):
            b.wall("x", cs * (5.00 - T / 2.0), min(x_in, xf - sgn * T), max(x_in, xf - sgn * T),
                   4.70, m["limestone"], thick=T, bottom=FLOOR_Y)
        for wz in ew_win_zs:
            _window_bay_z(b, m, wz, xf, sgn, 1.35, 4.25, 2.30)
            _window_bay_z(b, m, wz, xf, sgn, 6.20, 9.10, 2.30)
        for wz in (-3.00, 0.0, 3.00):
            _window_bay_z(b, m, wz, xf, sgn, 6.45, 9.15, 1.90)

    # Limestone Belt Course (y = 5.35) & Main Cornice Band (y = EAVE_Y)
    b.box((0.0, 5.32, S + 0.03), (WX + 0.14, 0.24, 0.14), m["limestone_light"])
    b.box((0.0, 5.32, N - 0.03), (WX + 0.14, 0.24, 0.14), m["limestone_light"])
    for sgn, xf in ((-1, W), (1, E)):
        b.box((xf + sgn * 0.03, 5.32, 0.0), (0.14, 0.24, WZ + 0.14), m["limestone_light"])
    b.box((0.0, EAVE_Y + 0.14, S + 0.05), (WX + 0.34, 0.34, 0.30), m["limestone_light"])
    b.box((0.0, EAVE_Y + 0.14, N - 0.05), (WX + 0.34, 0.34, 0.30), m["limestone_light"])
    for sgn, xf in ((-1, W), (1, E)):
        b.box((xf + sgn * 0.05, EAVE_Y + 0.14, 0.0), (0.30, 0.34, WZ + 0.34), m["limestone_light"])

    # --- 3. Second-Storey Floor/Ceiling Slab, Hipped Slate Roof & Central Copper Cupola ---
    b.box((0.0, F2_Y, 0.0), (WX - 2 * T, 0.34, WZ - 2 * T), m["plaster"], solid=True)
    # Hipped collegiate dark slate roof (4 sloped faces around a central flat mechanical deck)
    b.box((0.0, EAVE_Y + 0.20, 0.0), (WX - 0.30, 0.30, WZ - 0.30), m["roof"], solid=True)
    # Sloped hipped slate skirts (inset 12.0 m from eaves -> ridge plateau 48 x 54 m at y = 14.80 m)
    inset = 12.00
    w_top, l_top = WX / 2.0 - inset, WZ / 2.0 - inset
    b.slab([(W, S), (E, S), (w_top, l_top), (-w_top, l_top)], EAVE_Y + 0.22, RIDGE_Y, m["slate"], solid=True,
           bottom_y=[EAVE_Y + 0.10, EAVE_Y + 0.10, RIDGE_Y - 0.20, RIDGE_Y - 0.20],
           top_y=[EAVE_Y + 0.32, EAVE_Y + 0.32, RIDGE_Y, RIDGE_Y])
    b.slab([(-w_top, -l_top), (w_top, -l_top), (E, N), (W, N)], EAVE_Y + 0.22, RIDGE_Y, m["slate"], solid=True,
           bottom_y=[RIDGE_Y - 0.20, RIDGE_Y - 0.20, EAVE_Y + 0.10, EAVE_Y + 0.10],
           top_y=[RIDGE_Y, RIDGE_Y, EAVE_Y + 0.32, EAVE_Y + 0.32])
    b.slab([(E, S), (E, N), (w_top, -l_top), (w_top, l_top)], EAVE_Y + 0.22, RIDGE_Y, m["slate"], solid=True,
           bottom_y=[EAVE_Y + 0.10, EAVE_Y + 0.10, RIDGE_Y - 0.20, RIDGE_Y - 0.20],
           top_y=[EAVE_Y + 0.32, EAVE_Y + 0.32, RIDGE_Y, RIDGE_Y])
    b.slab([(-w_top, l_top), (-w_top, -l_top), (W, N), (W, S)], EAVE_Y + 0.22, RIDGE_Y, m["slate"], solid=True,
           bottom_y=[RIDGE_Y - 0.20, RIDGE_Y - 0.20, EAVE_Y + 0.10, EAVE_Y + 0.10],
           top_y=[RIDGE_Y, RIDGE_Y, EAVE_Y + 0.32, EAVE_Y + 0.32])
    b.box((0.0, RIDGE_Y - 0.10, 0.0), (2 * w_top + 0.20, 0.22, 2 * l_top + 0.20), m["roof"], solid=True)
    # Central Collegiate Limestone & Verdigris Copper Lantern Cupola (14.80 .. 18.60 m)
    b.box((0.0, RIDGE_Y + 1.10, 0.0), (6.40, 2.20, 6.40), m["limestone"], solid=True)
    b.box((0.0, RIDGE_Y + 1.25, 0.0), (6.52, 1.30, 4.20), m["glass"])
    b.box((0.0, RIDGE_Y + 1.25, 0.0), (4.20, 1.30, 6.52), m["glass"])
    b.box((0.0, RIDGE_Y + 2.40, 0.0), (6.80, 0.34, 6.80), m["limestone_light"])
    b.box((0.0, RIDGE_Y + 3.05, 0.0), (5.20, 0.95, 5.20), m["copper"])
    b.box((0.0, RIDGE_Y + 3.65, 0.0), (3.00, 0.45, 3.00), m["copper"])

    # --- 4. Walkable Ground-Floor Interior: Cross Concourses, Central Lounge & Lunch Counter ---
    # 4 Corner Enclosure Walls framing the huge walkable Cross-Concourse & Central Commons Lounge
    # Leaves wide 10.0 m clear North-South & East-West concourses AND a 38 x 42 m central Commons!
    for sx in (-1, 1):
        for sz in (-1, 1):
            # Inner corner walls of closed bookstore/office/kitchen corner blocks (x = +-19..+-35.5, z = +-21..+-38.5)
            b.wall("z", sx * 19.00, sz * 21.00 if sz > 0 else N + T,
                   S - T if sz > 0 else sz * 21.00, F2_Y, m["plaster"], thick=0.28, bottom=FLOOR_Y)
            b.wall("x", sz * 21.00, sx * 19.00 if sx > 0 else W + T,
                   E - T if sx > 0 else sx * 19.00, F2_Y, m["plaster"], thick=0.28, bottom=FLOOR_Y)

    # Grand Commons Columns framing the central lounge (clear of all 4 concourses!)
    for cx in (-11.00, 11.00):
        for cz in (-13.00, 13.00):
            b.box((cx, (FLOOR_Y + F2_Y) / 2.0, cz), (0.72, F2_Y - FLOOR_Y, 0.72), m["limestone"], solid=True)

    # 4 Student Lounge Seating Clusters (NW, SW, N-mid, S-mid) leaving huge 9.0+ m cross-concourses clear!
    _lounge_cluster(b, m, -11.50, 7.20)
    _lounge_cluster(b, m, -11.50, -7.20)
    _study_table(b, m, -22.50, 11.00)
    _study_table(b, m, -22.50, -11.00)
    # Brick Fireplace Hearth & Oak Mantel against West-North Commons pier (x = -18.50, z = -15.50)
    b.box((-18.40, (FLOOR_Y + F2_Y) / 2.0, -15.50), (1.10, F2_Y - FLOOR_Y, 4.40), m["brick"], solid=True)
    b.box((-17.75, FLOOR_Y + 1.55, -15.50), (0.36, 0.20, 4.65), m["oak"])

    # East-Side Campus Lunch Counter & Grille (x = +19.50 .. +33.00, z = -15.00 .. +15.00):
    #   Long oak lunch counter along x = +23.50 (facing West into Commons), 10 stools, back kitchen wall & blank menu board!
    b.wall("z", 27.20, -16.50, 16.50, F2_Y, m["plaster"],
           gaps=[(0.0, 4.20, FLOOR_Y, FLOOR_Y + 2.60)], thick=0.24, bottom=FLOOR_Y)
    # Two counter wings leaving a wide 4.20 m passage straight to the East walk entrance (+36.00)!
    for sz in (-1, 1):
        cz = sz * 8.60
        b.box((22.60, FLOOR_Y + 0.50, cz), (1.05, 1.00, 10.40), m["oak"], solid=True)
        b.box((22.60, FLOOR_Y + 1.03, cz), (1.22, 0.06, 10.56), m["limestone_light"])
        b.box((26.50, FLOOR_Y + 0.46, cz), (1.10, 0.92, 9.60), m["steel"], solid=True)
        b.box((27.02, FLOOR_Y + 2.45, cz), (0.10, 1.15, 7.20), m["menu_board"])  # Blank menu board
        for k in range(-2, 3):
            b.box((21.55, FLOOR_Y + 0.36, cz + k * 1.90), (0.44, 0.72, 0.44), m["leather"], solid=True)
    # Cafe seating tables near the Lunch Counter (x = +14.50, z = +-9.00, clear of East-West concourse!)
    _study_table(b, m, 14.50, 8.80)
    _study_table(b, m, 14.50, -8.80)

    # Warm overhead concourse & lounge ceiling fixtures
    for lx in (-22.0, -10.0, 0.0, 10.0, 22.0):
        for lz in (-26.0, -10.0, 0.0, 10.0, 26.0):
            if abs(lx) < 18.0 or abs(lz) < 18.0:
                b.box((lx, F2_Y - 0.22, lz), (2.40, 0.08, 2.40), m["lamp_warm"])

    notes = (
        "Oxgate University Student Union (`oxgate_student_union`, exact 72.00 x 78.00 m `union` "
        "footprint from `tools/plan_oxgate_university.py`; two storeys, cornice 10.60 m, hipped "
        "slate roof 14.80 m, copper lantern 18.60 m). Collegiate red brick and Indiana limestone "
        "matching `oxgate_old_main`, with blank carved stone `sign_panel` boards (11.00 x 0.95 m) "
        "above North & South porticos. Four walk-aligned recessed entrances with 2 broad internal "
        "steps (no exterior projection): open 3.20 x 2.80 m double doors on South (University Ave) "
        "and North (Elm walk), open 2.80 x 2.65 m double doors on West (Seventh walk) and East "
        "(Eighth walk). Walkable ground-floor terrazzo cross-concourses open into a central Student "
        "Commons Lounge (seating clusters, study tables, fireplace hearth) and an East-side Campus "
        "Lunch Counter with 10 stools and blank menu boards; upper storey is a closed shell. Front "
        "faces +Z; zero on ground. Solid collider: `solid-colonly`."
    )
    record = oc.export("oxgate_student_union", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("oxgate_student_union", record["size_m"], shots=(("front", 32, 18), ("back", 212, 18)), middle=bl((0.0, 7.5, 0.0)))


if __name__ == "__main__":
    build()
