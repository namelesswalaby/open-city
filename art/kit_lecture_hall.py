"""Oxgate University: Repeatable Academic Lecture Hall (`kit_lecture_hall`, 72.00 x 32.00 m, three storeys).

Built to the exact 72.00 x 32.00 m `lecture` rectangle repeated twice in
`tools/plan_oxgate_university.py` (x = -6936..-6864, z = 7758..7790 & 7804..7836; Eighth walk
to West -X, Ninth walk to East +X, campus walks/plaza to North -Z & South +Z).

Features:
  * Exact wall footprint: 72.00 x 32.00 m (three collegiate storeys: tall 5.04 m ground lecture
    storey, closed 2nd & 3rd academic shell storeys, stone cornice 14.60 m, hipped slate roof
    17.80 m; all entry steps recessed strictly inside footprint).
  * Collegiate red brick & Indiana limestone matching Oxgate University's campus family, with
    blank carved limestone `sign_panel` tablets (10.00 x 0.85 m) above both South (+Z) and
    North (-Z) portals.
  * Walk-aligned open entrances with 2 broad internal steps:
    - South (+Z) & North (-Z): open 3.00 x 2.70 m portals opening straight into a bright 12 m
      central terrazzo lobby.
    - West (-X, Eighth walk) & East (+X, Ninth walk): open 2.40 x 2.55 m walk entrances.
  * Walkable Raked Auditorium (East wing, x = +6..+35): entered at floor level via two wide
    2.40 x 2.50 m lobby portals; features a lecturer's dais, oak podium, and 9 m green chalkboard
    against x = +6.3, facing 8 raked seating tiers (18 cm walkable risers from 0.36 m to 1.80 m)
    divided by a broad 3.20 m clear stepped central aisle and perimeter walkways. Upper two
    storeys are closed shells.

Front faces +Z; zero on ground at centre. Solid collider: `solid-colonly`.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "brick": "#8c4235",           # Oxgate University collegiate red brick
    "limestone": "#d6cfc0",       # Indiana limestone plinth, porticos & cornice
    "limestone_light": "#e5dfd2",
    "slate": "#384048",           # Dark hipped slate roof
    "sign_panel": "#ece6d8",      # Blank carved limestone name tablets
    "glass": "#22333d",
    "bronze": "#3e352b",
    "terrazzo": "#dbd4c6",        # Walkable foyer & corridor floor
    "aud_floor": "#545860",       # Acoustic charcoal stepped auditorium floor
    "oak": "#6e492c",             # Lecture desk ledges, podium & wainscoting
    "seat_red": "#7d3530",        # Upholstered auditorium seating rows
    "chalkboard": "#234232",      # Wide green slate university chalkboard
    "plaster": "#efeae0",
    "door": "#4d2f1e",
    "roof": "#44474a",
    "lamp_warm": "#fff1cc",
}

WX, WZ = 72.00, 32.00             # Exact 72.00 x 32.00 m `lecture` rectangle
W, E = -WX / 2.0, WX / 2.0        # -36.00 .. +36.00
N, S = -WZ / 2.0, WZ / 2.0        # -16.00 .. +16.00
T = 0.42
FLOOR_Y = 0.36                    # 2 broad 18 cm steps recessed inside each entrance
F2_Y = 5.40
EAVE_Y = 14.60
RIDGE_Y = 17.80


def _win_x(b, m, x, z_face, sgn, y0, y1, w=2.10):
    yc, h = (y0 + y1) / 2.0, y1 - y0
    b.box((x, yc, z_face + sgn * 0.02), (w, h, 0.08), m["glass"])
    b.box((x, y0 - 0.08, z_face + sgn * 0.07), (w + 0.28, 0.16, 0.16), m["limestone_light"])
    b.box((x, y1 + 0.10, z_face + sgn * 0.07), (w + 0.32, 0.20, 0.16), m["limestone_light"])
    b.box((x, yc, z_face + sgn * 0.05), (0.07, h, 0.06), m["bronze"])


def _win_z(b, m, z, x_face, sgn, y0, y1, w=2.10):
    yc, h = (y0 + y1) / 2.0, y1 - y0
    b.box((x_face + sgn * 0.02, yc, z), (0.08, h, w), m["glass"])
    b.box((x_face + sgn * 0.07, y0 - 0.08, z), (0.16, 0.16, w + 0.28), m["limestone_light"])
    b.box((x_face + sgn * 0.07, y1 + 0.10, z), (0.16, 0.20, w + 0.32), m["limestone_light"])
    b.box((x_face + sgn * 0.05, yc, z), (0.06, h, 0.07), m["bronze"])


def build():
    oc.reset()
    shiny = ("glass", "lamp_warm")
    m = {role: oc.mat(role, c, rough=0.28 if role in shiny else 0.88) for role, c in COLOURS.items()}
    b = Build("kit_lecture_hall")
    b.first = m["brick"]

    # --- 1. Limestone Base Plinth (-0.45 .. +0.36 m) & Recessed 2-Step Walk Entrances ---
    b.box((0.0, (FLOOR_Y - 0.45) / 2.0, 0.0), (WX - 3.20, FLOOR_Y + 0.45, WZ - 3.20), m["limestone"], solid=True)
    for sx in (-1, 1):
        b.box((sx * 20.50, (FLOOR_Y - 0.45) / 2.0, S - 0.80), (31.00, FLOOR_Y + 0.45, 1.60), m["limestone"], solid=True)
        b.box((sx * 20.50, (FLOOR_Y - 0.45) / 2.0, N + 0.80), (31.00, FLOOR_Y + 0.45, 1.60), m["limestone"], solid=True)
    for sgn, xf in ((-1, W), (1, E)):
        for sz in (-1, 1):
            b.box((xf - sgn * 0.80, (FLOOR_Y - 0.45) / 2.0, sz * 10.20), (1.60, FLOOR_Y + 0.45, 11.60), m["limestone"], solid=True)
    # Recessed 2-step limestone stairs grounded cleanly to -0.45 m
    for sgn, zf in ((1, S), (-1, N)):
        b.box((0.0, (0.18 - 0.45) / 2.0, zf - sgn * 0.80), (10.00, 0.18 + 0.45, 1.60), m["limestone_light"], solid=True)
        b.box((0.0, 0.27, zf - sgn * 1.25), (10.00, 0.18, 0.70), m["limestone_light"], solid=True)
    for sgn, xf in ((-1, W), (1, E)):
        b.box((xf - sgn * 0.80, (0.18 - 0.45) / 2.0, 0.0), (1.60, 0.18 + 0.45, 8.80), m["limestone_light"], solid=True)
        b.box((xf - sgn * 1.25, 0.27, 0.0), (0.70, 0.18, 8.80), m["limestone_light"], solid=True)
    b.box((0.0, FLOOR_Y + 0.012, 0.0), (WX - 3.60, 0.024, WZ - 3.60), m["terrazzo"])

    # --- 2. Three-Storey Collegiate Brick & Limestone Outer Walls ---
    ns_win_xs = (-31.0, -25.5, -20.0, -14.5, -9.0, 9.0, 14.5, 20.0, 25.5, 31.0)
    for sgn, zf in ((1, S), (-1, N)):
        z_in = zf - sgn * 1.60
        b.wall("x", zf - sgn * (T / 2.0), W, -5.00, EAVE_Y, m["brick"], thick=T, bottom=FLOOR_Y)
        b.wall("x", zf - sgn * (T / 2.0), 5.00, E, EAVE_Y, m["brick"], thick=T, bottom=FLOOR_Y)
        b.wall("x", zf - sgn * (T / 2.0), -5.00, 5.00, EAVE_Y, m["limestone"], thick=T, bottom=4.60)
        b.box((0.0, 4.70, (z_in + zf) / 2.0), (10.00, 0.28, 1.60), m["limestone"], solid=True)
        for cx in (-4.40, -2.10, 2.10, 4.40):
            b.box((cx, 2.39, zf - sgn * 0.32), (0.46, 4.42, 0.46), m["limestone_light"], solid=True)
            b.box((cx, 0.27, zf - sgn * 0.32), (0.60, 0.18, 0.60), m["limestone"], solid=True)
        b.wall("x", z_in - sgn * (T / 2.0), -5.20, 5.20, 4.70, m["limestone"],
               gaps=[(0.0, 3.00, FLOOR_Y, FLOOR_Y + 2.70), (0.0, 3.00, FLOOR_Y + 2.82, 4.05)],
               thick=T, bottom=FLOOR_Y)
        b.box((0.0, 3.62, z_in - sgn * (T / 2.0)), (3.00, 0.86, 0.06), m["glass"])
        b.hit((0.0, 3.62, z_in - sgn * (T / 2.0)), (3.00, 0.86, 0.14))
        for ds in (-1, 1):
            b.box((ds * 1.42, FLOOR_Y + 1.32, z_in - sgn * (T + 0.60)), (0.08, 2.62, 1.16), m["door"])
        for cs in (-1, 1):
            b.wall("z", cs * (5.00 - T / 2.0), min(z_in, zf - sgn * T), max(z_in, zf - sgn * T),
                   4.70, m["limestone"], thick=T, bottom=FLOOR_Y)
        # BLANK carved stone `sign_panel` (10.00 x 0.85 m) above both North & South entrances
        b.box((0.0, 5.45, zf + sgn * 0.06), (10.00, 0.85, 0.12), m["sign_panel"])
        b.box((0.0, 4.54, (z_in + zf) / 2.0), (4.40, 0.06, 0.45), m["lamp_warm"])
        # Three storeys of rhythmic collegiate windows
        for wx in ns_win_xs:
            _win_x(b, m, wx, zf, sgn, 1.35, 4.20, 2.10)
            _win_x(b, m, wx, zf, sgn, 6.20, 8.85, 2.10)
            _win_x(b, m, wx, zf, sgn, 10.40, 13.05, 2.10)
        for wx in (-3.00, 0.0, 3.00):
            _win_x(b, m, wx, zf, sgn, 6.40, 8.85, 1.80)
            _win_x(b, m, wx, zf, sgn, 10.40, 13.05, 1.80)

    # West (-X) & East (+X) Walk Entrances (OPEN 2.40 x 2.55 m double doors)
    for sgn, xf in ((-1, W), (1, E)):
        x_in = xf - sgn * 1.60
        b.wall("z", xf - sgn * (T / 2.0), N + T, -4.40, EAVE_Y, m["brick"], thick=T, bottom=FLOOR_Y)
        b.wall("z", xf - sgn * (T / 2.0), 4.40, S - T, EAVE_Y, m["brick"], thick=T, bottom=FLOOR_Y)
        b.wall("z", xf - sgn * (T / 2.0), -4.40, 4.40, EAVE_Y, m["limestone"], thick=T, bottom=4.60)
        b.box(((x_in + xf) / 2.0, 4.70, 0.0), (1.60, 0.28, 8.80), m["limestone"], solid=True)
        for cz in (-3.80, -1.80, 1.80, 3.80):
            b.box((xf - sgn * 0.32, 2.39, cz), (0.46, 4.42, 0.46), m["limestone_light"], solid=True)
            b.box((xf - sgn * 0.32, 0.27, cz), (0.60, 0.18, 0.60), m["limestone"], solid=True)
        b.wall("z", x_in - sgn * (T / 2.0), -4.60, 4.60, 4.70, m["limestone"],
               gaps=[(0.0, 2.40, FLOOR_Y, FLOOR_Y + 2.55)], thick=T, bottom=FLOOR_Y)
        for ds in (-1, 1):
            b.box((x_in - sgn * (T + 0.52), FLOOR_Y + 1.25, ds * 1.14), (1.00, 2.48, 0.08), m["door"])
        for cs in (-1, 1):
            b.wall("x", cs * (4.40 - T / 2.0), min(x_in, xf - sgn * T), max(x_in, xf - sgn * T),
                   4.70, m["limestone"], thick=T, bottom=FLOOR_Y)
        for wz in (-11.0, -7.0, 7.0, 11.0):
            _win_z(b, m, wz, xf, sgn, 1.35, 4.20, 2.10)
            _win_z(b, m, wz, xf, sgn, 6.20, 8.85, 2.10)
            _win_z(b, m, wz, xf, sgn, 10.40, 13.05, 2.10)
        for wz in (-2.40, 2.40):
            _win_z(b, m, wz, xf, sgn, 6.20, 8.85, 1.80)
            _win_z(b, m, wz, xf, sgn, 10.40, 13.05, 1.80)

    # Belt Course & Stone Cornice
    for by in (5.32, 9.55):
        b.box((0.0, by, S + 0.03), (WX + 0.14, 0.22, 0.14), m["limestone_light"])
        b.box((0.0, by, N - 0.03), (WX + 0.14, 0.22, 0.14), m["limestone_light"])
        for sgn, xf in ((-1, W), (1, E)):
            b.box((xf + sgn * 0.03, by, 0.0), (0.14, 0.22, WZ + 0.14), m["limestone_light"])
    b.box((0.0, EAVE_Y + 0.14, S + 0.05), (WX + 0.34, 0.34, 0.30), m["limestone_light"])
    b.box((0.0, EAVE_Y + 0.14, N - 0.05), (WX + 0.34, 0.34, 0.30), m["limestone_light"])
    for sgn, xf in ((-1, W), (1, E)):
        b.box((xf + sgn * 0.05, EAVE_Y + 0.14, 0.0), (0.30, 0.34, WZ + 0.34), m["limestone_light"])

    # Second-floor slab (closed upper 2 storeys) & Hipped Slate Roof
    b.box((0.0, F2_Y, 0.0), (WX - 3.60, 0.34, WZ - 3.60), m["plaster"], solid=True)
    b.box((0.0, EAVE_Y + 0.18, 0.0), (WX - 0.30, 0.28, WZ - 0.30), m["roof"], solid=True)
    inset = 9.00
    w_top, l_top = WX / 2.0 - inset, WZ / 2.0 - inset
    b.slab([(W, S), (E, S), (w_top, l_top), (-w_top, l_top)], EAVE_Y + 0.20, RIDGE_Y, m["slate"], solid=True,
           bottom_y=[EAVE_Y + 0.10, EAVE_Y + 0.10, RIDGE_Y - 0.20, RIDGE_Y - 0.20],
           top_y=[EAVE_Y + 0.30, EAVE_Y + 0.30, RIDGE_Y, RIDGE_Y])
    b.slab([(-w_top, -l_top), (w_top, -l_top), (E, N), (W, N)], EAVE_Y + 0.20, RIDGE_Y, m["slate"], solid=True,
           bottom_y=[RIDGE_Y - 0.20, RIDGE_Y - 0.20, EAVE_Y + 0.10, EAVE_Y + 0.10],
           top_y=[RIDGE_Y, RIDGE_Y, EAVE_Y + 0.30, EAVE_Y + 0.30])
    b.slab([(E, S), (E, N), (w_top, -l_top), (w_top, l_top)], EAVE_Y + 0.20, RIDGE_Y, m["slate"], solid=True,
           bottom_y=[EAVE_Y + 0.10, EAVE_Y + 0.10, RIDGE_Y - 0.20, RIDGE_Y - 0.20],
           top_y=[EAVE_Y + 0.30, EAVE_Y + 0.30, RIDGE_Y, RIDGE_Y])
    b.slab([(-w_top, l_top), (-w_top, -l_top), (W, N), (W, S)], EAVE_Y + 0.20, RIDGE_Y, m["slate"], solid=True,
           bottom_y=[RIDGE_Y - 0.20, RIDGE_Y - 0.20, EAVE_Y + 0.10, EAVE_Y + 0.10],
           top_y=[RIDGE_Y, RIDGE_Y, EAVE_Y + 0.30, EAVE_Y + 0.30])
    b.box((0.0, RIDGE_Y - 0.10, 0.0), (2 * w_top + 0.20, 0.22, 2 * l_top + 0.20), m["roof"], solid=True)

    # --- 3. Walkable Ground-Floor Interior: Central Lobby, West Hallway & Raked East Auditorium ---
    # West Wing Corridor Walls (x = -34.0 .. -6.0): clean 5.2 m wide corridor to West walk door (-36.0)
    b.wall("x", 2.60, W + 2.00, -6.00, F2_Y, m["plaster"], thick=0.24, bottom=FLOOR_Y)
    b.wall("x", -2.60, W + 2.00, -6.00, F2_Y, m["plaster"], thick=0.24, bottom=FLOOR_Y)
    b.wall("z", -6.00, N + T, -2.60, F2_Y, m["plaster"], thick=0.24, bottom=FLOOR_Y)
    b.wall("z", -6.00, 2.60, S - T, F2_Y, m["plaster"], thick=0.24, bottom=FLOOR_Y)

    # Auditorium Dividing Wall (x = +6.00) with TWO WIDE OPEN 2.40 x 2.50 m entry portals (z = -10.50 & +10.50)!
    b.wall("z", 6.00, N + T, S - T, F2_Y, m["plaster"],
           gaps=[(-10.50, 2.40, FLOOR_Y, FLOOR_Y + 2.50), (10.50, 2.40, FLOOR_Y, FLOOR_Y + 2.50)],
           thick=0.28, bottom=FLOOR_Y)
    # Lecturer's Chalkboard Wall, Raised Dais (18 cm step) & Oak Podium on West side of Auditorium (x = +6.3..+10.5)
    b.box((6.20, FLOOR_Y + 2.10, 0.0), (0.10, 2.00, 10.60), m["chalkboard"])
    b.box((6.24, FLOOR_Y + 1.06, 0.0), (0.18, 0.08, 10.80), m["oak"])
    b.box((8.00, FLOOR_Y + 0.09, 0.0), (3.60, 0.18, 11.40), m["oak"], solid=True)
    b.box((9.10, FLOOR_Y + 0.78, 0.0), (0.72, 1.20, 1.15), m["oak"], solid=True)

    # 8 Walkable Raked Seating Tiers climbing from x = +12.60 to +31.80 (each tier 2.40 m deep, +0.18 m riser!)
    # Split by a WIDE 3.20 m CLEAR STEPPED CENTRAL AISLE (z = -1.60 .. +1.60) + East rear landing to East door!
    for k in range(8):
        tx = 13.80 + k * 2.40
        ty_top = FLOOR_Y + (k + 1) * 0.18
        tier_h = ty_top - FLOOR_Y
        # Full-width solid stepped concrete/acoustic tier floor (player walks effortlessly up the central aisle!)
        b.box((tx, FLOOR_Y + tier_h / 2.0, 0.0), (2.40, tier_h, WZ - 2.60), m["aud_floor"], solid=True)
        # Flanking North & South fixed lecture desk rails & upholstered seats (leaving z = -1.60..+1.60 & outer 1.8 m clear!)
        for sz in (-1, 1):
            cz = sz * 7.20
            # Continuous oak writing desk ledge facing West toward chalkboard
            b.box((tx - 0.65, ty_top + 0.72, cz), (0.48, 0.08, 10.20), m["oak"], solid=True)
            b.box((tx - 0.65, ty_top + 0.36, cz), (0.14, 0.72, 10.00), m["oak"], solid=True)
            # Row of upholstered crimson lecture seating behind the desk
            b.box((tx + 0.30, ty_top + 0.44, cz), (0.64, 0.82, 10.20), m["seat_red"], solid=True)
    # East back-of-hall stepped return down from top tier (y = 1.80 m) toward East walk entrance (+36.0)
    # Walkable side corridor along x = +33.60 stays at FLOOR_Y with 8 clean steps along the inner North/South walls?
    # Simpler: put an 8-step grand rear stair (width 2.40 m) along z = 0 from x = +33.0 down to +34.4? Wait:
    # 8 steps at 0.30 m tread = 2.40 m! Let's check: top tier ends at x = 13.80 + 7*2.40 + 1.20 = 31.80!
    # From x = 31.80 to East inner wall (34.40) is 2.60 m! Let's descend 7 neat steps of 0.30 m tread from 31.80 to 33.90
    # right on the East centerline so you can walk straight through the East door (+36.0) right UP into the top of the hall!
    for s in range(7):
        sx = 31.95 + s * 0.30
        sy_top = FLOOR_Y + (7 - s) * 0.18
        sh = sy_top - FLOOR_Y
        b.box((sx, FLOOR_Y + sh / 2.0, 0.0), (0.30, sh, 3.20), m["aud_floor"], solid=True)

    # Warm overhead foyer & auditorium light strips
    for lx in (-20.0, 0.0, 14.0, 22.0, 30.0):
        for lz in (-8.0, 0.0, 8.0):
            if lx >= 0.0 or lz == 0.0:
                b.box((lx, F2_Y - 0.22, lz), (2.60, 0.08, 1.40), m["lamp_warm"])

    notes = (
        "Oxgate University repeatable academic lecture hall (`kit_lecture_hall`, exact 72.00 x 32.00 m "
        "`lecture` footprint repeated 2x in `tools/plan_oxgate_university.py`; three storeys, cornice "
        "14.60 m, hipped slate roof 17.80 m). Collegiate red brick & Indiana limestone with blank "
        "carved `sign_panel` tablets (10.00 x 0.85 m) above South (+Z) and North (-Z) portals. Four "
        "walk-aligned recessed entrances with 2 internal steps (zero exterior projection): open 3.00 x "
        "2.70 m South/North portals into a 12 m central terrazzo lobby and open 2.40 x 2.55 m West/East "
        "walk doors. Walkable East Raked Auditorium (entered at grade via twin 2.40 x 2.50 m lobby "
        "doors) features a lecturer's dais, oak podium, 9 m green chalkboard, 8 raked seating tiers "
        "(18 cm walkable risers) with continuous oak desk ledges & crimson seating split by a clear "
        "3.20 m stepped central aisle connecting through to the East walk entrance; upper two storeys "
        "are closed shells. Front faces +Z; zero on ground. Solid collider: `solid-colonly`."
    )
    record = oc.export("kit_lecture_hall", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("kit_lecture_hall", record["size_m"], shots=(("front", 32, 18), ("back", 212, 18)), middle=bl((0.0, 8.0, 0.0)))


if __name__ == "__main__":
    build()
