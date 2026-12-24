"""Midwest Kit: four-storey brick university dormitory (72.00 x 30.00 m), with an open walk-in
entrance at each end and one in the middle, walkable corridor & student commons lounge.

Run with:  python3 art/build.py kit_dormitory
Writes mods/base/models/kit_dormitory.glb and art/data/kit_dormitory.json.

A classic 1950s/1960s Midwest state-university plain brick residence hall designed to repeat around campus:
  * Footprint: 72.00 m wide along X (-36.00 .. +36.00) by 30.00 m deep along Z (-15.00 .. +15.00)
    in an H-bar layout: main four-storey brick residence bar (72.00 x 20.00 m) with projecting
    10.00 x 30.00 m end wings and a central main lobby pavilion (+Z).
  * Four storeys of plain warm campus brick (roof 13.70 m, limestone-coped parapet 14.40 m) on a
    concrete base, rhythmic dorm-room windows with limestone sills and aluminum mullions, concrete
    entrance canopies, blank stone hall-name tablet (`sign_panel`), and rooftop mechanical penthouses.
  * Entrances: open walk-in middle front entrance (+Z, 2.60 x 2.50 m), open walk-in West end
    entrance (-X, 2.00 x 2.40 m), open walk-in East end entrance (+X, 2.00 x 2.40 m), and open
    rear quad door (-Z, 2.00 x 2.40 m), all grade-level with swung-in `door` leaves.
  * Walkable ground floor: full-length 71 m terrazzo corridor connecting both end doors to the
    central student commons lounge, front desk, mailbox wall, and closed ground-floor room doors.

Measured the game's way (art/lib/oc_game.py): +X east, +Y up, +Z south (middle front faces +Z).
Zero on ground at the centre of the 72.00 x 30.00 m footprint.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "brick": "#95523f",
    "brick_dark": "#764031",
    "limestone": "#d4cdbe",
    "limestone_light": "#e3ded1",
    "concrete": "#95938b",
    "glass": "#243540",
    "aluminum": "#aeb5ba",
    "sign_panel": "#ece6d8",
    "roof": "#3f4347",
    "terrazzo": "#dad4c8",
    "plaster": "#ebe6da",
    "door": "#5c3b26",
    "oak": "#6e4b2e",
    "sofa": "#3d5866",
    "steel": "#4c5459",
    "dark": "#1b1d1f",
}

WX, WZ = 72.00, 30.00
W, E = -WX / 2, WX / 2             # -36.00 .. +36.00
N, S = -WZ / 2, WZ / 2             # -15.00 .. +15.00
WING_W = 10.00
BAR_W, BAR_E = W + WING_W, E - WING_W   # -26.00 .. +26.00
BAR_N, BAR_S = -10.00, 10.00            # 20.00 m deep main bar
LOB_W, LOB_E = -8.50, 8.50
LOB_S = 12.60                           # Central projecting front lobby pavilion
T = 0.36

FLOOR_Y = 0.10
FLOOR_YS = (0.10, 3.60, 6.95, 10.30, 13.65)   # 4 plain brick storeys -> roof 13.65 m
PARAPET_Y = 14.35


def _dorm_win_x(b, m, x, z_face, sgn, y0, y1, w=1.70, solid_glass=False):
    yc, h = (y0 + y1) / 2, y1 - y0
    b.box((x, yc, z_face + sgn * 0.03), (w, h, 0.07), m["glass"])
    if solid_glass:
        b.hit((x, yc, z_face - sgn * (T / 2)), (w, h, 0.14))
    b.box((x, y0 - 0.06, z_face + sgn * 0.07), (w + 0.18, 0.12, 0.16), m["limestone_light"])
    b.box((x, y1 + 0.06, z_face + sgn * 0.05), (w + 0.16, 0.12, 0.12), m["limestone"])
    b.box((x, yc, z_face + sgn * 0.06), (w, 0.05, 0.04), m["aluminum"])
    b.box((x, yc, z_face + sgn * 0.06), (0.05, h, 0.04), m["aluminum"])


def _dorm_win_z(b, m, z, x_face, sgn, y0, y1, w=1.70, solid_glass=False):
    yc, h = (y0 + y1) / 2, y1 - y0
    b.box((x_face + sgn * 0.03, yc, z), (0.07, h, w), m["glass"])
    if solid_glass:
        b.hit((x_face - sgn * (T / 2), yc, z), (0.14, h, w))
    b.box((x_face + sgn * 0.07, y0 - 0.06, z), (0.16, 0.12, w + 0.18), m["limestone_light"])
    b.box((x_face + sgn * 0.05, y1 + 0.06, z), (0.12, 0.12, w + 0.16), m["limestone"])
    b.box((x_face + sgn * 0.06, yc, z), (0.04, 0.05, w), m["aluminum"])
    b.box((x_face + sgn * 0.06, yc, z), (0.04, h, 0.05), m["aluminum"])


def build():
    oc.reset()
    shiny = ("glass", "aluminum", "terrazzo")
    m = {role: oc.mat(role, c, rough=0.30 if role in shiny else 0.89) for role, c in COLOURS.items()}
    b = Build("kit_dormitory")
    b.first = m["brick"]

    # --- Concrete Foundation Slabs (-0.45 .. +0.10 m) & Walkable Ground Terrazzo Floor ---
    b.box((0.0, (FLOOR_Y - 0.45) / 2, 0.0), (WX, FLOOR_Y + 0.45, BAR_S - BAR_N), m["concrete"], solid=True)
    for xm in (W + WING_W / 2, E - WING_W / 2):
        b.box((xm, (FLOOR_Y - 0.45) / 2, 0.0), (WING_W, FLOOR_Y + 0.45, WZ), m["concrete"], solid=True)
    b.box((0.0, (FLOOR_Y - 0.45) / 2, (BAR_S + LOB_S) / 2), (LOB_E - LOB_W, FLOOR_Y + 0.45, LOB_S - BAR_S), m["concrete"], solid=True)
    # Full-length walkable terrazzo corridor & central student commons floor
    b.box((0.0, FLOOR_Y + 0.015, 0.0), (WX - 0.80, 0.03, 4.20), m["terrazzo"])
    b.box((0.0, FLOOR_Y + 0.015, 6.20), (LOB_E - LOB_W - 0.80, 0.03, 12.00), m["terrazzo"])
    b.box((0.0, FLOOR_Y + 0.015, -5.00), (6.00, 0.03, 9.40), m["terrazzo"])

    # --- Ground Floor Exterior Walls (y = 0.10 .. 3.60 m): Open Doors at BOTH Ends + Middle Front/Rear! ---
    # West (-36.00) & East (+36.00) End Walls: OPEN 2.00 x 2.40 m end corridor entrance on each!
    for sgn, xf in ((-1, W), (1, E)):
        b.wall("z", xf - sgn * (T / 2), N, S, FLOOR_YS[1], m["brick"],
               gaps=[(0.0, 2.00, FLOOR_Y, FLOOR_Y + 2.40)] +
                    [(z, 1.70, 1.05, 2.75) for z in (-11.5, -6.5, 6.5, 11.5)],
               thick=T, bottom=FLOOR_Y)
        for uz in (-11.5, -6.5, 6.5, 11.5):
            _dorm_win_z(b, m, uz, xf, sgn, 1.05, 2.75, solid_glass=True)
        # End doorway cantilevered concrete canopy, limestone lintel & swung-in `door` leaves!
        b.box((xf + sgn * 0.90, FLOOR_Y + 2.66, 0.0), (1.80, 0.24, 3.60), m["limestone_light"], solid=True)
        b.box((xf + sgn * 0.05, FLOOR_Y + 2.48, 0.0), (0.14, 0.18, 2.30), m["limestone"])
        for ds in (-1, 1):
            b.box((xf - sgn * (T + 0.48), FLOOR_Y + 1.18, ds * 0.94), (0.90, 2.34, 0.06), m["door"])
        # End wing North (+15/-15) & inner cheek ground-floor solid masses (rooms off corridor!)
        xm = W + WING_W / 2 if sgn == -1 else E - WING_W / 2
        for sz, zc in ((-1, -8.50), (1, 8.50)):
            b.box((xm, (FLOOR_Y + FLOOR_YS[1]) / 2, zc), (WING_W - 0.40, FLOOR_YS[1] - FLOOR_Y, 12.60), m["brick"], solid=True)
            for ux in (xm - 2.40, xm + 2.40):
                _dorm_win_x(b, m, ux, S if sz == 1 else N, sz, 1.05, 2.75)

    # Central Main Lobby Pavilion (+Z = +12.60): OPEN 2.60 x 2.50 m middle main entrance!
    b.wall("x", LOB_S - T / 2, LOB_W, LOB_E, FLOOR_YS[1], m["brick"],
           gaps=[(0.0, 2.60, FLOOR_Y, FLOOR_Y + 2.50), (-5.20, 3.20, 0.85, 2.85), (5.20, 3.20, 0.85, 2.85)],
           thick=T, bottom=FLOOR_Y)
    for ux in (-5.20, 5.20):
        _dorm_win_x(b, m, ux, LOB_S, 1, 0.85, 2.85, w=3.20, solid_glass=True)
    for sgn in (-1, 1):
        b.box((sgn * (LOB_E - T / 2), (FLOOR_Y + FLOOR_YS[1]) / 2, (BAR_S + LOB_S) / 2),
              (T, FLOOR_YS[1] - FLOOR_Y, LOB_S - BAR_S), m["brick"], solid=True)
    # Middle front cantilevered entrance canopy, blank carved stone hall tablet & swung-in `door` leaves!
    b.box((0.0, FLOOR_Y + 2.78, LOB_S + 1.15), (6.40, 0.28, 2.30), m["limestone_light"], solid=True)
    for px in (-2.90, 2.90):
        b.box((px, (FLOOR_Y + 2.72) / 2, LOB_S + 2.10), (0.18, 2.72 - FLOOR_Y, 0.18), m["steel"], solid=True)
    b.box((0.0, FLOOR_Y + 3.22, LOB_S + 0.08), (5.20, 0.56, 0.12), m["sign_panel"])       # BLANK dorm name tablet!
    for ds in (-1, 1):
        b.box((ds * 1.22, FLOOR_Y + 1.22, LOB_S - T - 0.62), (0.07, 2.44, 1.18), m["door"])

    # Main Bar Ground-Floor Room Blocks flanking the central corridor & middle rear quad doorway (-Z = -10.00)!
    # South room blocks (x = -26..-8.5 & +8.5..+26, z = +2.2..+10.0)
    for x0, x1 in ((BAR_W, LOB_W), (LOB_E, BAR_E)):
        xm, ww = (x0 + x1) / 2, x1 - x0
        b.box((xm, (FLOOR_Y + FLOOR_YS[1]) / 2, 6.10), (ww, FLOOR_YS[1] - FLOOR_Y, 7.80), m["brick"], solid=True)
        for ux in (x0 + 3.0, x0 + 7.2, x0 + 11.4, x0 + 15.0):
            _dorm_win_x(b, m, ux, BAR_S, 1, 1.05, 2.75)
    # North room blocks flanking central rear quad passage (x = -26..-3.0 & +3.0..+26, z = -10.0..-2.2)
    for x0, x1 in ((BAR_W, -3.00), (3.00, BAR_E)):
        xm, ww = (x0 + x1) / 2, x1 - x0
        b.box((xm, (FLOOR_Y + FLOOR_YS[1]) / 2, -6.10), (ww, FLOOR_YS[1] - FLOOR_Y, 7.80), m["brick"], solid=True)
        n_count = 5
        step = ww / (n_count + 0.6)
        for k in range(n_count):
            ux = x0 + step * (k + 0.8)
            _dorm_win_x(b, m, ux, BAR_N, -1, 1.05, 2.75)
    # North rear central quad wall (x = -3.0..+3.0, z = -10.00): OPEN 2.00 x 2.40 m rear door!
    b.wall("x", BAR_N + T / 2, -3.00, 3.00, FLOOR_YS[1], m["brick"],
           gaps=[(0.0, 2.00, FLOOR_Y, FLOOR_Y + 2.40)], thick=T, bottom=FLOOR_Y)
    b.box((0.0, FLOOR_Y + 2.66, BAR_N - 0.85), (3.40, 0.24, 1.70), m["limestone_light"], solid=True)
    for ds in (-1, 1):
        b.box((ds * 0.94, FLOOR_Y + 1.18, BAR_N + T + 0.48), (0.06, 2.34, 0.90), m["door"])

    # --- Upper Three Plain-Brick Storeys (Floors 2, 3, 4, y = 3.60 .. 13.65 m) + Roofs & Parapets ---
    # Main bar upper floors (72 x 20 m) + end wings (10 x 30 m) + middle front pavilion (17 x 2.6 m)
    up_h = FLOOR_YS[4] - FLOOR_YS[1]
    up_ym = (FLOOR_YS[1] + FLOOR_YS[4]) / 2
    b.box((0.0, up_ym, 0.0), (WX, up_h, BAR_S - BAR_N), m["brick"], solid=True)
    for xm in (W + WING_W / 2, E - WING_W / 2):
        b.box((xm, up_ym, 0.0), (WING_W, up_h, WZ), m["brick"], solid=True)
    b.box((0.0, up_ym, (BAR_S + LOB_S) / 2), (LOB_E - LOB_W, up_h, LOB_S - BAR_S), m["brick"], solid=True)

    # Subtle limestone belt course at floor 2 & perimeter brick parapets with limestone coping (dark roof inside!)
    b.box((0.0, FLOOR_YS[1], 0.0), (WX + 0.20, 0.20, BAR_S - BAR_N + 0.20), m["limestone"])
    for xm in (W + WING_W / 2, E - WING_W / 2):
        b.box((xm, FLOOR_YS[1], 0.0), (WING_W + 0.20, 0.20, WZ + 0.20), m["limestone"])
    b.box((0.0, FLOOR_YS[1], (BAR_S + LOB_S) / 2), (LOB_E - LOB_W + 0.20, 0.20, LOB_S - BAR_S + 0.20), m["limestone"])

    # Upper rhythmic dorm windows on Floors 2, 3, 4 across ALL facades!
    bar_win_xs = (-23.0, -19.0, -15.0, -11.0, 11.0, 15.0, 19.0, 23.0)
    lob_win_xs = (-6.0, -2.0, 2.0, 6.0)
    end_win_zs = (-11.5, -6.5, 0.0, 6.5, 11.5)
    for fi in (1, 2, 3):
        wy0 = FLOOR_YS[fi] + 0.85
        wy1 = FLOOR_YS[fi] + 2.45
        for ux in bar_win_xs:
            _dorm_win_x(b, m, ux, BAR_S, 1, wy0, wy1)
            _dorm_win_x(b, m, ux, BAR_N, -1, wy0, wy1)
        for ux in lob_win_xs:
            _dorm_win_x(b, m, ux, LOB_S, 1, wy0, wy1)
            _dorm_win_x(b, m, ux, BAR_N, -1, wy0, wy1)
        for sgn, xf in ((-1, W), (1, E)):
            xm = W + WING_W / 2 if sgn == -1 else E - WING_W / 2
            for uz in end_win_zs:
                _dorm_win_z(b, m, uz, xf, sgn, wy0, wy1)
            for ux in (xm - 2.40, xm + 2.40):
                _dorm_win_x(b, m, ux, S, 1, wy0, wy1)
                _dorm_win_x(b, m, ux, N, -1, wy0, wy1)

    # Flat Built-Up Dark Roofs tucked neatly inside limestone-coped brick parapets (0.70 m parapet rise!)
    p_h = PARAPET_Y - FLOOR_YS[4]
    p_ym = (FLOOR_YS[4] + PARAPET_Y) / 2
    # Main bar dark roof & north/south parapet walls
    b.box((0.0, FLOOR_YS[4] + 0.12, 0.0), (WX - 0.72, 0.24, BAR_S - BAR_N - 0.72), m["roof"], solid=True)
    for sgn, zf in ((-1, BAR_N), (1, BAR_S)):
        b.box((0.0, p_ym, zf - sgn * 0.20), (BAR_E - BAR_W, p_h, 0.40), m["brick"])
        b.box((0.0, PARAPET_Y + 0.07, zf - sgn * 0.20), (BAR_E - BAR_W + 0.12, 0.14, 0.52), m["limestone_light"])
    # Lobby pavilion roof & parapet
    b.box((0.0, FLOOR_YS[4] + 0.12, (BAR_S + LOB_S) / 2), (LOB_E - LOB_W - 0.72, 0.24, LOB_S - BAR_S), m["roof"])
    b.hit((0.0, FLOOR_YS[4] + 0.12, (BAR_S - 0.36 + LOB_S) / 2), (LOB_E - LOB_W - 0.72, 0.24, LOB_S - BAR_S + 0.36))
    b.box((0.0, p_ym, LOB_S - 0.20), (LOB_E - LOB_W, p_h, 0.40), m["brick"])
    b.box((0.0, PARAPET_Y + 0.07, LOB_S - 0.20), (LOB_E - LOB_W + 0.16, 0.14, 0.52), m["limestone_light"])
    for sx in (LOB_W + 0.20, LOB_E - 0.20):
        b.box((sx, p_ym, (BAR_S + LOB_S) / 2), (0.40, p_h, LOB_S - BAR_S), m["brick"])
        b.box((sx, PARAPET_Y + 0.07, (BAR_S + LOB_S) / 2), (0.52, 0.14, LOB_S - BAR_S + 0.12), m["limestone_light"])
    # End wings dark roofs & perimeter parapets
    for sgn, x0, x1 in ((-1, W, BAR_W), (1, BAR_E, E)):
        xm = (x0 + x1) / 2
        b.box((xm, FLOOR_YS[4] + 0.12, 0.0), (WING_W - 0.72, 0.24, WZ - 0.72), m["roof"], solid=True)
        for zf in (N + 0.20, S - 0.20):
            b.box((xm, p_ym, zf), (WING_W, p_h, 0.40), m["brick"])
            b.box((xm, PARAPET_Y + 0.07, zf), (WING_W + 0.16, 0.14, 0.52), m["limestone_light"])
        for xf in (x0 + 0.20, x1 - 0.20):
            if xf == x1 - 0.20 and sgn == -1:
                for zc in (-12.50, 12.50):
                    b.box((xf, p_ym, zc), (0.40, p_h, 5.00), m["brick"])
                    b.box((xf, PARAPET_Y + 0.07, zc), (0.52, 0.14, 5.12), m["limestone_light"])
            elif xf == x0 + 0.20 and sgn == 1:
                for zc in (-12.50, 12.50):
                    b.box((xf, p_ym, zc), (0.40, p_h, 5.00), m["brick"])
                    b.box((xf, PARAPET_Y + 0.07, zc), (0.52, 0.14, 5.12), m["limestone_light"])
            else:
                b.box((xf, p_ym, 0.0), (0.40, p_h, WZ), m["brick"])
                b.box((xf, PARAPET_Y + 0.07, 0.0), (0.52, 0.14, WZ + 0.16), m["limestone_light"])
    # The parapets' solid, to the top of their coping (until 2026-12-23 they had none: a skid or a foot went through them).
    # The same outline as kit_dormitory_painted.py's copings, which wears this solid: open where the bar runs into the lobby and wings.
    o, i = 0.08, 0.4
    for x0, x1, z0, z1 in (
            (W - o, BAR_W + o, N - o, N + i), (W - o, BAR_W + o, S - i, S + o), (BAR_E - o, E + o, N - o, N + i), (BAR_E - o, E + o, S - i, S + o),
            (W - o, W + i, N + i, S - i), (E - i, E + o, N + i, S - i),
            (BAR_W - i, BAR_W + o, N + i, BAR_N + i), (BAR_W - i, BAR_W + o, BAR_S - i, S - i),
            (BAR_E - o, BAR_E + i, N + i, BAR_N + i), (BAR_E - o, BAR_E + i, BAR_S - i, S - i),
            (BAR_W + o, BAR_E - o, BAR_N - o, BAR_N + i), (BAR_W + o, LOB_W + i, BAR_S - i, BAR_S + o), (LOB_E - i, BAR_E - o, BAR_S - i, BAR_S + o),
            (LOB_W - o, LOB_E + o, LOB_S - i, LOB_S + o), (LOB_W - o, LOB_W + i, BAR_S + o, LOB_S - i), (LOB_E - i, LOB_E + o, BAR_S + o, LOB_S - i)):
        b.hit(((x0 + x1) / 2, (FLOOR_YS[4] + PARAPET_Y + 0.14) / 2, (z0 + z1) / 2), (x1 - x0, PARAPET_Y + 0.14 - FLOOR_YS[4], z1 - z0))
    # Two plain brick rooftop elevator/stair mechanical penthouses
    for px in (-22.0, 22.0):
        b.box((px, FLOOR_YS[4] + 1.50, 0.0), (5.40, 2.80, 4.60), m["brick_dark"], solid=True)
        b.box((px, FLOOR_YS[4] + 2.96, 0.0), (5.70, 0.18, 4.90), m["limestone_light"], solid=True)

    # --- Walkable Ground-Floor Corridor & Central Student Commons Interior ---
    b.box((0.0, FLOOR_YS[1] - 0.16, 0.0), (WX - 0.72, 0.32, 4.40), m["plaster"], solid=True)
    b.box((0.0, FLOOR_YS[1] - 0.16, 6.20), (LOB_E - LOB_W - 0.72, 0.32, 12.40), m["plaster"], solid=True)
    # Closed dorm-room doors spaced along the long central corridor walls (z = +-2.20)
    for dx in (-22.0, -16.0, -10.5, 10.5, 16.0, 22.0):
        for sgn in (-1, 1):
            b.box((dx, FLOOR_Y + 1.08, sgn * 2.16), (0.96, 2.16, 0.08), m["door"])
    # Front reception desk & student lounge sofas inside the middle commons lobby (clear of walkway!)
    b.box((-5.60, FLOOR_Y + 0.52, 5.60), (2.80, 1.04, 0.90), m["oak"], solid=True)
    b.box((5.20, FLOOR_Y + 0.36, 6.20), (2.40, 0.72, 0.92), m["sofa"], solid=True)
    b.box((5.20, FLOOR_Y + 0.36, 9.20), (2.40, 0.72, 0.92), m["sofa"], solid=True)

    notes = (
        "Midwest kit four-storey plain brick university dormitory (72.00 x 30.00 m H-bar footprint; "
        "parapet 14.35 m, rooftop stair penthouses 16.70 m). Warm campus brick on a concrete base with "
        "limestone sills and coping, four storeys of rhythmic dorm windows, blank stone hall-name "
        "tablet (`sign_panel`), and grade-level open walk-in entrances at BOTH ends (-X and +X, "
        "2.00 x 2.40 m), in the middle front (+Z, 2.60 x 2.50 m), and rear quad (-Z, 2.00 x 2.40 m), "
        "all connected by a walkable full-length 71 m terrazzo corridor and central student commons "
        "lounge. Front faces +Z; zero on ground. Solid collider: `solid-colonly`."
    )
    parts = [b.seen, b.solid]
    record = oc.export("kit_dormitory", parts, notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("kit_dormitory", record["size_m"], shots=(("front", 28, 18), ("back", 208, 18)), middle=bl((0, 7.0, 0.0)))


if __name__ == "__main__":
    build()
