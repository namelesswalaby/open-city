"""Oxgate Landmark: University Old Main (70.00 x 60.00 m), four storeys of collegiate red brick
and Indiana limestone with a soaring central bell tower, wide flight of entrance steps facing down
the campus avenue, and a walkable oak-and-terrazzo Memorial Hall inside.

Run with:  python3 art/build.py oxgate_old_main
Writes mods/base/models/oxgate_old_main.glb and art/data/oxgate_old_main.json.

The university's founding 1880s Midwest Collegiate Gothic / Romanesque centerpiece:
  * Footprint: exact 70.00 m wide along X (-35.00 .. +35.00) by 60.00 m deep along Z (-30.00 .. +30.00)
    in a stately H-plan: two flanking four-storey academic wings (14.00 x 60.00 m each) framing a
    grand front forecourt and rear quad around a 42.00 x 26.00 m central hall spine.
  * Four storeys of deep collegiate red brick on a raised rusticated Indiana-limestone basement
    (1.44 m above grade), steep pitched dark-slate roofs (ridge 22.80 m), corner limestone quoins,
    keystoned collegiate windows, and a central 44.5 m brick-and-limestone clock/bell tower with
    four clock dials, corner pinnacles, louvered belfry, and steep slate spire with copper finial.
  * Grand front avenue entrance (+Z): wide 14 m flight of 8 walkable limestone steps flanked by
    stone cheek walls and bronze campus lamps rising to a limestone portal and open walk-in double
    doorway (3.40 x 3.40 m, swung-in oak `door` leaves) under a blank carved stone tablet.
  * Walkable Memorial Hall interior: terrazzo-and-oak entrance hall with limestone piers, floor
    medallion, oak archive cases, ceremonial staircase, and an open rear courtyard door down 8 steps.

Measured the game's way (art/lib/oc_game.py): +X east, +Y up, +Z south (front faces +Z down avenue).
Zero on ground at the centre of the 70.00 x 60.00 m footprint.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "brick": "#883c30",
    "brick_dark": "#652b22",
    "limestone": "#d4cdbe",
    "limestone_dark": "#b4ac9b",
    "limestone_light": "#e4dfd2",
    "slate": "#384048",
    "copper": "#4e8770",
    "bronze": "#3b3228",
    "brass": "#c8a045",
    "glass": "#22333d",
    "clock_face": "#f3ecd9",
    "sign_panel": "#e7e0d0",
    "terrazzo": "#dad4c7",
    "terrazzo_dark": "#6e685f",
    "oak": "#644127",
    "door": "#4f2d1c",
    "plaster": "#ebe5d8",
    "dark": "#1b1d1f",
}

WX, WZ = 70.00, 60.00
W, E = -WX / 2, WX / 2             # -35.00 .. +35.00
N, S = -WZ / 2, WZ / 2             # -30.00 .. +30.00
WING_W = 14.00
SPINE_W, SPINE_E = W + WING_W, E - WING_W     # -21.00 .. +21.00
SPINE_N, SPINE_S = -13.00, 13.00              # 26.00 m deep central spine
PORT_S = 19.60                                # Projecting central front entrance pavilion
T = 0.48

FLOOR_Y = 1.44                     # 8 risers x 0.18 m
FLOOR_YS = (1.44, 5.64, 9.64, 13.64, 17.64)   # 4 tall collegiate storeys -> eave 17.64 m
RIDGE_Y = 22.80


def _col_win_x(b, m, x, z_face, sgn, y0, y1, w=1.55, solid_glass=False):
    yc, h = (y0 + y1) / 2, y1 - y0
    b.box((x, yc, z_face + sgn * 0.03), (w, h, 0.08), m["glass"])
    if solid_glass:
        b.hit((x, yc, z_face - sgn * (T / 2)), (w, h, 0.14))
    b.box((x, y0 - 0.08, z_face + sgn * 0.08), (w + 0.28, 0.16, 0.18), m["limestone_light"])
    b.box((x, y1 + 0.12, z_face + sgn * 0.07), (w + 0.32, 0.24, 0.16), m["limestone_light"])
    b.box((x, yc, z_face + sgn * 0.06), (w, 0.06, 0.05), m["bronze"])
    b.box((x, yc, z_face + sgn * 0.06), (0.06, h, 0.05), m["bronze"])


def _col_win_z(b, m, z, x_face, sgn, y0, y1, w=1.55):
    yc, h = (y0 + y1) / 2, y1 - y0
    b.box((x_face + sgn * 0.03, yc, z), (0.08, h, w), m["glass"])
    b.box((x_face + sgn * 0.08, y0 - 0.08, z), (0.18, 0.16, w + 0.28), m["limestone_light"])
    b.box((x_face + sgn * 0.07, y1 + 0.12, z), (0.16, 0.24, w + 0.32), m["limestone_light"])
    b.box((x_face + sgn * 0.06, yc, z), (0.05, 0.06, w), m["bronze"])
    b.box((x_face + sgn * 0.06, yc, z), (0.05, h, 0.06), m["bronze"])


def _clock_dial(b, m, cx, cy, cz, axis, sgn, r=1.55):
    if axis == "z":
        b.box((cx, cy, cz + sgn * 0.05), (r * 2.15, r * 2.15, 0.12), m["bronze"])
        b.box((cx, cy, cz + sgn * 0.10), (r * 1.90, r * 1.90, 0.08), m["clock_face"])
        b.beam((cx, cy, cz + sgn * 0.16), (cx - sgn * r * 0.55, cy + r * 0.35, cz + sgn * 0.16), 0.13, 0.08, m["bronze"])
        b.beam((cx, cy, cz + sgn * 0.17), (cx + sgn * r * 0.68, cy + r * 0.44, cz + sgn * 0.17), 0.10, 0.08, m["bronze"])
    else:
        b.box((cx + sgn * 0.05, cy, cz), (0.12, r * 2.15, r * 2.15), m["bronze"])
        b.box((cx + sgn * 0.10, cy, cz), (0.08, r * 1.90, r * 1.90), m["clock_face"])
        b.beam((cx + sgn * 0.16, cy, cz), (cx + sgn * 0.16, cy + r * 0.35, cz - sgn * r * 0.55), 0.13, 0.08, m["bronze"])
        b.beam((cx + sgn * 0.17, cy, cz), (cx + sgn * 0.17, cy + r * 0.44, cz + sgn * r * 0.68), 0.10, 0.08, m["bronze"])


def build():
    oc.reset()
    shiny = ("glass", "brass", "terrazzo")
    m = {role: oc.mat(role, c, rough=0.28 if role in shiny else 0.87) for role, c in COLOURS.items()}
    b = Build("oxgate_old_main")
    b.first = m["brick"]

    # --- Flanking West & East Four-Storey Collegiate Academic Wings (14.00 x 60.00 m each!) ---
    for sgn, x0, x1 in ((-1, W, SPINE_W), (1, SPINE_E, E)):
        xm = (x0 + x1) / 2
        # Rusticated limestone basement (-0.50 .. +1.44 m)
        b.box((xm, (FLOOR_Y - 0.50) / 2, 0.0), (WING_W + 0.18, FLOOR_Y + 0.50, WZ + 0.18), m["limestone_dark"], solid=True)
        b.box((xm, FLOOR_Y - 0.06, 0.0), (WING_W + 0.34, 0.16, WZ + 0.34), m["limestone_light"])
        # Four-storey brick academic wing body (y = 1.44 .. 17.64 m)
        b.box((xm, (FLOOR_Y + FLOOR_YS[4]) / 2, 0.0), (WING_W, FLOOR_YS[4] - FLOOR_Y, WZ), m["brick"], solid=True)
        # Belt courses & overhanging limestone cornice
        for by in (FLOOR_YS[1], FLOOR_YS[3]):
            b.box((xm, by, 0.0), (WING_W + 0.28, 0.24, WZ + 0.28), m["limestone_light"])
        b.box((xm, FLOOR_YS[4], 0.0), (WING_W + 0.86, 0.44, WZ + 0.86), m["limestone_light"])
        # Steep pitched dark-slate roof running N-S along each 60 m wing (y = 17.64 .. 22.80 m)
        b.gable((xm, FLOOR_YS[4] + 0.16, 0.0), (WING_W + 0.80, WZ + 0.80), RIDGE_Y - FLOOR_YS[4],
                m["slate"], ridge="z", ends=m["brick"])
        # Limestone corner quoins on the four front/rear wing corners
        for sx in (x0 + 0.20, x1 - 0.20):
            for sz in (N + 0.20, S - 0.20):
                b.box((sx, (FLOOR_Y + FLOOR_YS[4]) / 2, sz), (0.62, FLOOR_YS[4] - FLOOR_Y, 0.62), m["limestone"])
        # Collegiate windows across all 4 storeys: front (+30) & rear (-30) gable ends + long outer/inner faces!
        end_xs = (xm - 3.60, xm, xm + 3.60)
        outer_zs = [-24.0 + k * 6.0 for k in range(9)]
        inner_zs = (-24.0, -18.5, 18.5, 24.0)
        for fi in range(4):
            wy0 = FLOOR_YS[fi] + 0.90
            wy1 = FLOOR_YS[fi] + 3.10
            for ux in end_xs:
                _col_win_x(b, m, ux, S, 1, wy0, wy1)
                _col_win_x(b, m, ux, N, -1, wy0, wy1)
            for uz in outer_zs:
                _col_win_z(b, m, uz, W if sgn == -1 else E, sgn, wy0, wy1)
            for uz in inner_zs:
                _col_win_z(b, m, uz, SPINE_W if sgn == -1 else SPINE_E, -sgn, wy0, wy1)
        # Tall collegiate brick chimneys rising cleanly from wing roofs
        for cz in (-18.0, 18.0):
            b.box((xm, 22.20, cz), (1.35, 5.20, 1.35), m["brick_dark"], solid=True)
            b.box((xm, 24.90, cz), (1.65, 0.28, 1.65), m["limestone_light"])

    # --- Central Four-Storey Main Spine (x = -21..+21, z = -13..+13) + Front Pavilion (z = +13..+19.6) ---
    # Limestone basement plinth & walkable Memorial Hall terrazzo floor!
    b.box((0.0, (FLOOR_Y - 0.50) / 2, 0.0), (SPINE_E - SPINE_W, FLOOR_Y + 0.50, SPINE_S - SPINE_N), m["limestone_dark"], solid=True)
    b.box((0.0, (FLOOR_Y - 0.50) / 2, (SPINE_S + PORT_S) / 2), (21.60, FLOOR_Y + 0.50, PORT_S - SPINE_S), m["limestone_dark"], solid=True)
    b.box((0.0, FLOOR_Y + 0.015, 0.0), (SPINE_E - SPINE_W - 0.80, 0.03, SPINE_S - SPINE_N - 0.80), m["terrazzo"])
    b.box((0.0, FLOOR_Y + 0.015, (SPINE_S + PORT_S) / 2), (20.60, 0.03, PORT_S - SPINE_S), m["terrazzo"])
    # Central Memorial Hall floor medallion inlay
    b.box((0.0, FLOOR_Y + 0.026, 3.00), (6.40, 0.016, 6.40), m["terrazzo_dark"])
    b.box((0.0, FLOOR_Y + 0.036, 3.00), (5.20, 0.016, 5.20), m["terrazzo"])
    b.box((0.0, FLOOR_Y + 0.044, 3.00), (2.20, 0.016, 2.20), m["brass"])

    # Ground-Floor Walkable Memorial Hall Exterior Walls (y = 1.44 .. 5.64 m)
    # Front Pavilion South Face (z = +19.60, x = -10.8 .. +10.8): HUGE open 3.40 x 3.40 m portal!
    b.wall("x", PORT_S - T / 2, -10.80, 10.80, FLOOR_YS[1], m["brick"],
           gaps=[(0.0, 3.40, FLOOR_Y, FLOOR_Y + 3.40), (-6.80, 1.80, 2.34, 4.54), (6.80, 1.80, 2.34, 4.54)],
           thick=T, bottom=FLOOR_Y)
    for ux in (-6.80, 6.80):
        _col_win_x(b, m, ux, PORT_S, 1, 2.34, 4.54, w=1.80, solid_glass=True)
    # Front Pavilion Side Cheeks (x = -10.8 & +10.8, z = +13.0 .. +19.6)
    for sgn in (-1, 1):
        b.box((sgn * (10.80 - T / 2), (FLOOR_Y + FLOOR_YS[1]) / 2, (SPINE_S + PORT_S) / 2),
              (T, FLOOR_YS[1] - FLOOR_Y, PORT_S - SPINE_S), m["brick"], solid=True)
    # Spine South Flanking Walls (z = +13.0, x = -21..-10.8 and +10.8..+21)
    for x0, x1, wx in ((SPINE_W, -10.80, -15.90), (10.80, SPINE_E, 15.90)):
        b.wall("x", SPINE_S - T / 2, x0, x1, FLOOR_YS[1], m["brick"],
               gaps=[(wx, 2.00, 2.34, 4.54)], thick=T, bottom=FLOOR_Y)
        _col_win_x(b, m, wx, SPINE_S, 1, 2.34, 4.54, w=2.00, solid_glass=True)
    # Spine North Rear Courtyard Wall (z = -13.0, x = -21..+21): OPEN 2.60 x 2.80 m rear quad door!
    n_spine_xs = (-16.0, -10.5, -5.5, 5.5, 10.5, 16.0)
    b.wall("x", SPINE_N + T / 2, SPINE_W, SPINE_E, FLOOR_YS[1], m["brick"],
           gaps=[(0.0, 2.60, FLOOR_Y, FLOOR_Y + 2.80)] + [(x, 1.65, 2.34, 4.54) for x in n_spine_xs],
           thick=T, bottom=FLOOR_Y)
    for ux in n_spine_xs:
        _col_win_x(b, m, ux, SPINE_N, -1, 2.34, 4.54, w=1.65, solid_glass=True)
    # Rear quad doorway limestone surround, swung-in oak `door` leaves & 8 walkable rear steps!
    b.box((0.0, FLOOR_Y + 2.94, SPINE_N - 0.08), (3.10, 0.30, 0.24), m["limestone_light"])
    for ds in (-1, 1):
        b.box((ds * 1.22, FLOOR_Y + 1.38, SPINE_N + T + 0.60), (0.08, 2.74, 1.12), m["door"])
    for k in range(8):
        st = FLOOR_Y - k * 0.18
        b.box((0.0, st / 2, SPINE_N - k * 0.34 - 0.17), (4.20, st, 0.34), m["limestone_light"], solid=True)

    # --- Monumental Front Avenue Entrance Portal & Wide 14 m Flight of 8 Limestone Steps (+Z!) ---
    # Portico landing pad (z = +19.60 .. +21.60) + 8 wide walkable stone steps (z = +21.60 .. +24.80!)
    b.box((0.0, (FLOOR_Y - 0.50) / 2, 20.60), (14.40, FLOOR_Y + 0.50, 2.00), m["limestone_dark"], solid=True)
    b.box((0.0, FLOOR_Y - 0.05, 20.60), (14.60, 0.12, 2.10), m["limestone_light"])
    for k in range(8):
        st = FLOOR_Y - k * 0.18
        b.box((0.0, st / 2, 21.60 + k * 0.40 + 0.20), (12.80, st, 0.40), m["limestone_light"], solid=True)
    # Grand stone stair cheek walls & tall bronze campus lamp standards
    for sx in (-6.90, 6.90):
        b.box((sx, 0.90, 23.20), (1.00, 1.80, 3.20), m["limestone_dark"], solid=True)
        b.box((sx, 1.88, 23.20), (1.16, 0.18, 3.36), m["limestone_light"])
        b.box((sx, 2.60, 24.30), (0.18, 1.26, 0.18), m["bronze"])
        b.box((sx, 3.40, 24.30), (0.42, 0.42, 0.42), m["clock_face"])
    # Carved Indiana-limestone collegiate entrance surround, blank university tablet & swung-in oak doors!
    b.box((-2.25, 3.90, PORT_S + 0.18), (1.10, 5.20, 0.48), m["limestone_light"], solid=True)
    b.box((2.25, 3.90, PORT_S + 0.18), (1.10, 5.20, 0.48), m["limestone_light"], solid=True)
    b.box((0.0, 5.25, PORT_S + 0.20), (6.40, 0.90, 0.54), m["limestone_light"], solid=True)
    b.box((0.0, 5.25, PORT_S + 0.46), (5.10, 0.56, 0.08), m["sign_panel"])       # BLANK carved tablet!
    for ds in (-1, 1):
        b.box((ds * 1.60, FLOOR_Y + 1.66, PORT_S - T - 0.78), (0.08, 3.30, 1.48), m["door"])

    # --- Upper Three Storeys of Main Spine & Front Pavilion (Floors 2-4, y = 5.64 .. 17.64 m) ---
    b.box((0.0, (FLOOR_YS[1] + FLOOR_YS[4]) / 2, 0.0), (SPINE_E - SPINE_W, FLOOR_YS[4] - FLOOR_YS[1], SPINE_S - SPINE_N),
          m["brick"], solid=True)
    b.box((0.0, (FLOOR_YS[1] + FLOOR_YS[4]) / 2, (SPINE_S + PORT_S) / 2), (21.60, FLOOR_YS[4] - FLOOR_YS[1], PORT_S - SPINE_S),
          m["brick"], solid=True)
    for by in (FLOOR_YS[1], FLOOR_YS[3]):
        b.box((0.0, by, 0.0), (SPINE_E - SPINE_W, 0.24, SPINE_S - SPINE_N + 0.28), m["limestone_light"])
        b.box((0.0, by, (SPINE_S + PORT_S) / 2), (21.90, 0.24, PORT_S - SPINE_S + 0.28), m["limestone_light"])
    b.box((0.0, FLOOR_YS[4], 0.0), (SPINE_E - SPINE_W, 0.44, SPINE_S - SPINE_N + 0.86), m["limestone_light"])
    b.box((0.0, FLOOR_YS[4], (SPINE_S + PORT_S) / 2), (22.40, 0.44, PORT_S - SPINE_S + 0.86), m["limestone_light"])
    # Upper windows on Spine & Front Pavilion (Floors 2, 3, 4)
    for fi in range(1, 4):
        wy0, wy1 = FLOOR_YS[fi] + 0.90, FLOOR_YS[fi] + 3.10
        for ux in (-6.80, -3.20, 0.0, 3.20, 6.80):
            _col_win_x(b, m, ux, PORT_S, 1, wy0, wy1)
        for ux in (-16.0, 16.0):
            _col_win_x(b, m, ux, SPINE_S, 1, wy0, wy1)
        for ux in n_spine_xs + (0.0,):
            _col_win_x(b, m, ux, SPINE_N, -1, wy0, wy1)
    # Steep Pitched Dark-Slate Spine Roof (extended into flanking wing roofs for clean slate valleys) & Front Cross-Gable
    b.gable((0.0, FLOOR_YS[4] + 0.16, 0.0), (SPINE_E - SPINE_W + 12.00, SPINE_S - SPINE_N + 0.80),
            RIDGE_Y - FLOOR_YS[4], m["slate"], ridge="x", ends=m["slate"])
    b.gable((0.0, FLOOR_YS[4] + 0.16, 10.50), (22.20, 18.80), 4.80, m["slate"], ridge="z", ends=m["limestone_light"])

    # --- Soaring Central Collegiate Clock & Bell Tower (y = 17.6 .. 44.5 m!) ---
    TOW_Z = 14.50
    TOW_W = 10.40
    # Main brick tower shaft with four limestone corner buttresses (y = 17.5 .. 33.8 m)
    b.box((0.0, 25.65, TOW_Z), (TOW_W, 16.30, TOW_W), m["brick"], solid=True)
    for sx in (-1, 1):
        for sz in (-1, 1):
            b.box((sx * 4.95, 26.20, TOW_Z + sz * 4.95), (1.30, 17.40, 1.30), m["limestone"])
            # Gothic corner limestone pinnacles crowning the four tower buttresses!
            b.seen.prism((sx * 4.95, -(TOW_Z + sz * 4.95), 34.90, 1.30, 1.30),
                         (sx * 4.95, -(TOW_Z + sz * 4.95), 37.80, 0.12, 0.12), m["limestone_light"])
    for ty in (24.00, 27.60, 33.60):
        b.box((0.0, ty, TOW_Z), (TOW_W + 0.90, 0.44, TOW_W + 0.90), m["limestone_light"])
    # Tall louvered belfry lancets (y = 24.4 .. 27.2 m) on all 4 faces
    for sgn in (-1, 1):
        for du in (-1.40, 1.40):
            b.box((du, 25.80, TOW_Z + sgn * 5.24), (1.40, 2.70, 0.14), m["bronze"])
            b.box((sgn * 5.24, 25.80, TOW_Z + du), (0.14, 2.70, 1.40), m["bronze"])
    # Four Illuminated Collegiate Clock Dials (y = 30.60 m)
    for sgn in (-1, 1):
        _clock_dial(b, m, 0.0, 30.60, TOW_Z + sgn * 5.20, "z", sgn, r=1.65)
        _clock_dial(b, m, sgn * 5.20, 30.60, TOW_Z, "x", sgn, r=1.65)
    # Steep Pyramidal Collegiate Slate Tower Spire & Verdigris Copper Finial (y = 33.8 .. 44.5 m!)
    b.seen.prism((0.0, -TOW_Z, 33.80, TOW_W + 0.60, TOW_W + 0.60), (0.0, -TOW_Z, 42.60, 0.42, 0.42), m["slate"])
    b.solid.prism((0.0, -TOW_Z, 33.80, TOW_W + 0.60, TOW_W + 0.60), (0.0, -TOW_Z, 42.60, 0.42, 0.42), b.first)
    b.seen.lathe((0.0, -TOW_Z), [(42.40, 0.48), (43.00, 0.22), (44.50, 0.0)], 8, m["copper"])

    # --- Walkable Grand Memorial Hall Interior (y = 1.44 .. 5.45 m) ---
    b.box((0.0, FLOOR_YS[1] - 0.18, 0.0), (SPINE_E - SPINE_W - 0.60, 0.36, SPINE_S - SPINE_N - 0.60), m["plaster"], solid=True)
    b.box((0.0, FLOOR_YS[1] - 0.18, (SPINE_S + PORT_S) / 2), (20.60, 0.36, PORT_S - SPINE_S), m["plaster"], solid=True)
    # Two rows of stately Indiana-limestone interior columns framing the grand nave
    for cx in (-5.60, 5.60):
        for cz in (-7.0, 0.0, 7.0, 14.0):
            b.box((cx, (FLOOR_Y + FLOOR_YS[1] - 0.36) / 2, cz), (0.68, FLOOR_YS[1] - 0.36 - FLOOR_Y, 0.68),
                  m["limestone_light"], solid=True)
    # Oak ceiling beams & oak archive display cases lining the outer hall bays
    for cz in (-7.0, 0.0, 7.0, 14.0):
        b.box((0.0, FLOOR_YS[1] - 0.50, cz), (20.00, 0.30, 0.36), m["oak"])
    for sx in (-12.50, 12.50):
        b.box((sx, FLOOR_Y + 0.54, 0.0), (1.20, 1.08, 7.20), m["oak"], solid=True)
        b.box((sx, FLOOR_Y + 1.42, 0.0), (1.06, 0.68, 6.90), m["glass"], solid=True)

    notes = (
        "Oxgate University Old Main (exact 70.00 x 60.00 m H-plan footprint; eaves 17.64 m, roofs "
        "22.80 m, central collegiate clock/bell tower spire 44.50 m). Four storeys of collegiate red "
        "brick on a raised Indiana-limestone basement with flanking academic wings, steep slate roofs, "
        "wide 14 m flight of 8 walkable limestone front steps facing down the campus avenue (+Z), "
        "carved blank stone tablet, open walk-in front portal (3.40 x 3.40 m, swung-in oak `door` "
        "leaves), walkable oak-and-terrazzo Memorial Hall with limestone piers and archive cases, and "
        "an open rear courtyard door (2.60 x 2.80 m) down 8 steps. Front faces +Z; zero on ground. "
        "Solid collider: `solid-colonly`."
    )
    parts = [b.seen, b.solid]
    record = oc.export("oxgate_old_main", parts, notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("oxgate_old_main", record["size_m"], shots=(("front", 28, 20), ("back", 208, 20)), middle=bl((0, 15.0, 0.0)))


if __name__ == "__main__":
    build()
