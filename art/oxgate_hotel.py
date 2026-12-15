"""Oxgate Landmark: Grand Station Hotel (40.00 x 30.00 m, eight storeys), Beaux-Arts limestone
base and buff-brick guestroom wings with a canopy over its door and a walkable grand hotel lobby.

Run with:  python3 art/build.py oxgate_hotel
Writes mods/base/models/oxgate_hotel.glb and art/data/oxgate_hotel.json.

A classic 1910s/1920s Midwest railway grand hotel standing across from Union Station:
  * Footprint: 40.00 m wide along X (-20.00 .. +20.00) by 30.00 m deep along Z (-15.00 .. +15.00),
    plus a 3.20 m cantilevered iron-and-glass entrance canopy over the sidewalk (+Z) carrying a
    BLANK cream valance panel (`sign_panel`).
  * Eight storeys (~31.8 m parapet, 35.8 m rooftop blank sign truss):
      - Floors 1-2 (y = 0.08 .. 8.00 m): rusticated Indiana-limestone grand base with tall
        lobby and dining-room windows and an open walk-in front portal (3.40 x 3.20 m).
      - Floors 3-7 (y = 8.00 .. 26.00 m): warm buff-brick U-plan guestroom wings framing a
        recessed central front light-court above the lobby roof.
      - Floor 8 (y = 26.00 .. 31.80 m): Indiana-limestone crown attic storey with deep bracketed
        Beaux-Arts cornice, parapet balustrade, rooftop penthouse, and a classic steel-trussed
        BLANK rooftop hotel sign frame facing +Z.
  * Walkable grand hotel lobby: marble floor with burgundy carpet runner, limestone columns,
    mahogany-and-brass front reception desk, east lounge seating, and shut brass elevators.

Measured the game's way (art/lib/oc_game.py): +X east, +Y up, +Z south (front canopy faces +Z).
Zero on ground at the centre of the 40.00 x 30.00 m footprint.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "limestone": "#d6cfc0",
    "limestone_light": "#e5e0d4",
    "limestone_dark": "#b4ac9c",
    "brick": "#b0825d",
    "brick_dark": "#8c6546",
    "canopy": "#214a3e",
    "brass": "#cfa446",
    "bronze": "#3d3328",
    "iron": "#292d30",
    "glass": "#23343e",
    "sign_panel": "#f2ece0",
    "roof": "#3d4145",
    "marble": "#e2ddd2",
    "carpet": "#7a2229",
    "mahogany": "#563020",
    "plaster": "#ede8dd",
    "door": "#4c281c",
    "sofa": "#2d4c46",
    "dark": "#1b1d1f",
}

WX, WZ = 40.00, 30.00
W, E = -WX / 2, WX / 2             # -20.00 .. +20.00
N, S = -WZ / 2, WZ / 2             # -15.00 .. +15.00
COURT_W, COURT_E = -7.50, 7.50     # Front light court above floor 2 (x = -7.5..+7.5, z = +6.0..+15.0)
COURT_Z = 6.00
T = 0.46

FLOOR_Y = 0.08
LOBBY_CEIL_Y = 4.90
BASE_TOP_Y = 8.00                  # Top of 2-storey limestone base
SHAFT_TOP_Y = 26.00                # Top of 5 buff-brick guestroom storeys (5 x 3.60 m)
F8_TOP_Y = 30.40                   # Top of 8th limestone crown storey
PARAPET_Y = 31.60


def _h_win_x(b, m, x, z_face, sgn, y0, y1, w=1.55, solid_glass=False):
    yc, h = (y0 + y1) / 2, y1 - y0
    b.box((x, yc, z_face + sgn * 0.03), (w, h, 0.08), m["glass"])
    if solid_glass:
        b.hit((x, yc, z_face - sgn * (T / 2)), (w, h, 0.14))
    b.box((x, y0 - 0.07, z_face + sgn * 0.07), (w + 0.24, 0.14, 0.16), m["limestone_light"])
    b.box((x, y1 + 0.09, z_face + sgn * 0.06), (w + 0.26, 0.18, 0.14), m["limestone_light"])
    b.box((x, yc, z_face + sgn * 0.06), (w, 0.05, 0.04), m["bronze"])
    b.box((x, yc, z_face + sgn * 0.06), (0.05, h, 0.04), m["bronze"])


def _h_win_z(b, m, z, x_face, sgn, y0, y1, w=1.55, solid_glass=False):
    yc, h = (y0 + y1) / 2, y1 - y0
    b.box((x_face + sgn * 0.03, yc, z), (0.08, h, w), m["glass"])
    if solid_glass:
        b.hit((x_face - sgn * (T / 2), yc, z), (0.14, h, w))
    b.box((x_face + sgn * 0.07, y0 - 0.07, z), (0.16, 0.14, w + 0.24), m["limestone_light"])
    b.box((x_face + sgn * 0.06, y1 + 0.09, z), (0.14, 0.18, w + 0.26), m["limestone_light"])
    b.box((x_face + sgn * 0.06, yc, z), (0.04, 0.05, w), m["bronze"])
    b.box((x_face + sgn * 0.06, yc, z), (0.04, h, 0.05), m["bronze"])


def build():
    oc.reset()
    shiny = ("glass", "brass", "marble")
    m = {role: oc.mat(role, c, rough=0.26 if role in shiny else 0.87) for role, c in COLOURS.items()}
    b = Build("oxgate_hotel")
    b.first = m["limestone"]

    # --- Foundation Slab (-0.50 .. +0.08 m) & Grand Marble Lobby Floor with Burgundy Carpet Runner ---
    b.box((0.0, (FLOOR_Y - 0.50) / 2, 0.0), (WX, FLOOR_Y + 0.50, WZ), m["limestone_dark"], solid=True)
    b.box((0.0, FLOOR_Y + 0.010, 0.0), (WX - 2 * T, 0.020, WZ - 2 * T), m["marble"])
    b.box((0.0, FLOOR_Y + 0.028, 2.00), (4.20, 0.016, 24.00), m["carpet"])
    b.box((10.50, FLOOR_Y + 0.028, 1.00), (8.40, 0.016, 12.00), m["carpet"])

    # --- Floors 1-2 Grand Rusticated Indiana-Limestone Base (y = 0.08 .. 8.00 m, 40 x 30 m) ---
    # South Main Street Front (+Z = +15.00): OPEN 3.40 x 3.20 m entrance + tall arched lobby windows
    s_bays = (-16.2, -12.0, -7.8, 7.8, 12.0, 16.2)
    b.wall("x", S - T / 2, W, E, LOBBY_CEIL_Y, m["limestone"],
           gaps=[(0.0, 3.40, FLOOR_Y, FLOOR_Y + 3.20)] + [(x, 2.10, 1.05, 3.85) for x in s_bays],
           thick=T, bottom=FLOOR_Y)
    for ux in s_bays:
        _h_win_x(b, m, ux, S, 1, 1.05, 3.85, w=2.10, solid_glass=True)
    # Swung-in mahogany-and-brass double `door` leaves inside the open main entrance
    for ds in (-1, 1):
        b.box((ds * 1.62, FLOOR_Y + 1.58, S - T - 0.78), (0.08, 3.12, 1.48), m["door"])
    # Grand Hotel Entrance Canopy over the sidewalk (+Z = +15.00 .. +18.20, y = 3.55 .. 4.45 m!)
    b.box((0.0, 3.98, S + 1.60), (9.20, 0.86, 3.20), m["canopy"], solid=True)
    b.box((0.0, 4.44, S + 1.60), (9.44, 0.14, 3.36), m["brass"])
    b.box((0.0, 3.54, S + 1.60), (9.44, 0.12, 3.36), m["brass"])
    b.box((0.0, 3.98, S + 3.23), (8.20, 0.54, 0.08), m["sign_panel"])         # BLANK canopy valance!
    for rx in (-3.60, 3.60):
        b.beam((rx, 6.20, S), (rx, 4.44, S + 2.85), 0.10, 0.10, m["iron"])

    # West (-20.0), East (+20.0), and North (-15.0) Ground-Floor Lobby Walls
    ew_bays = (-10.5, -5.25, 0.0, 5.25, 10.5)
    for sgn, xf in ((-1, W), (1, E)):
        b.wall("z", xf - sgn * (T / 2), N, S, LOBBY_CEIL_Y, m["limestone"],
               gaps=[(z, 2.10, 1.05, 3.85) for z in ew_bays], thick=T, bottom=FLOOR_Y)
        for uz in ew_bays:
            _h_win_z(b, m, uz, xf, sgn, 1.05, 3.85, w=2.10, solid_glass=True)
    b.wall("x", N + T / 2, W, E, LOBBY_CEIL_Y, m["limestone_dark"],
           gaps=[(x, 1.80, 1.40, 3.60) for x in (-15.0, -10.5, 10.5, 15.0)], thick=T, bottom=FLOOR_Y)
    for ux in (-15.0, -10.5, 10.5, 15.0):
        _h_win_x(b, m, ux, N, -1, 1.40, 3.60, w=1.80, solid_glass=True)

    # Floor 2 Mezzanine Limestone Solid Ring (y = 4.90 .. 8.00 m, full 40 x 30 m footprint)
    b.box((0.0, (LOBBY_CEIL_Y + BASE_TOP_Y) / 2, 0.0), (WX, BASE_TOP_Y - LOBBY_CEIL_Y, WZ), m["limestone"], solid=True)
    for ux in (-16.2, -12.0, -7.8, -3.8, 0.0, 3.8, 7.8, 12.0, 16.2):
        _h_win_x(b, m, ux, S, 1, 5.55, 7.25, w=1.65)
        _h_win_x(b, m, ux, N, -1, 5.55, 7.25, w=1.65)
    for uz in ew_bays:
        _h_win_z(b, m, uz, W, -1, 5.55, 7.25, w=1.75)
        _h_win_z(b, m, uz, E, 1, 5.55, 7.25, w=1.75)
    # Bold Limestone Belt Course capping the 2-storey base (y = 8.00 m) & court roof
    b.box((0.0, BASE_TOP_Y, 0.0), (WX + 0.64, 0.44, WZ + 0.64), m["limestone_light"], solid=True)
    b.box((0.0, BASE_TOP_Y + 0.24, (COURT_Z + S) / 2), (COURT_E - COURT_W, 0.14, S - COURT_Z), m["roof"])

    # --- Floors 3-7 Buff-Brick U-Plan Guestroom Shaft (5 storeys x 3.60 m = y 8.00 .. 26.00 m) ---
    # Rear spine (40.0 x 21.0 m, z = -15.0 .. +6.0) + two flanking front wings (12.5 x 9.0 m, z = +6.0 .. +15.0)!
    sh_h = SHAFT_TOP_Y - BASE_TOP_Y
    sh_ym = (BASE_TOP_Y + SHAFT_TOP_Y) / 2
    b.box((0.0, sh_ym, (N + COURT_Z) / 2), (WX, sh_h, COURT_Z - N), m["brick"], solid=True)
    for xm in ((W + COURT_W) / 2, (COURT_E + E) / 2):
        b.box((xm, sh_ym, (COURT_Z + S) / 2), (COURT_W - W, sh_h, S - COURT_Z), m["brick"], solid=True)

    # Rhythmic Guestroom Windows across Floors 3, 4, 5, 6, 7 (5 floors!)
    wing_front_xs = (-17.2, -13.8, -10.4, 10.4, 13.8, 17.2)
    court_xs = (-4.5, 0.0, 4.5)
    back_xs = (-16.8, -12.6, -8.4, -4.2, 0.0, 4.2, 8.4, 12.6, 16.8)
    side_zs = (-11.6, -7.0, -2.4, 2.2, 6.8, 11.4)
    for k in range(5):
        wy0 = BASE_TOP_Y + k * 3.60 + 0.85
        wy1 = wy0 + 1.95
        for ux in wing_front_xs:
            _h_win_x(b, m, ux, S, 1, wy0, wy1, w=1.45)
        for ux in court_xs:
            _h_win_x(b, m, ux, COURT_Z, 1, wy0, wy1, w=1.55)
        for ux in back_xs:
            _h_win_x(b, m, ux, N, -1, wy0, wy1, w=1.45)
        for uz in side_zs:
            _h_win_z(b, m, uz, W, -1, wy0, wy1, w=1.45)
            _h_win_z(b, m, uz, E, 1, wy0, wy1, w=1.45)
        for cz in (8.80, 12.20):
            _h_win_z(b, m, cz, COURT_W, 1, wy0, wy1, w=1.35)
            _h_win_z(b, m, cz, COURT_E, -1, wy0, wy1, w=1.35)

    # --- Floor 8 Indiana-Limestone Crown Attic Storey (y = 26.00 .. 31.60 m), Cornice & Rooftop Sign Frame ---
    f8_h = F8_TOP_Y - SHAFT_TOP_Y
    f8_ym = (SHAFT_TOP_Y + F8_TOP_Y) / 2
    b.box((0.0, SHAFT_TOP_Y, (N + COURT_Z) / 2), (WX + 0.44, 0.34, COURT_Z - N + 0.44), m["limestone_light"])
    b.box((0.0, f8_ym, (N + COURT_Z) / 2), (WX, f8_h, COURT_Z - N), m["limestone"], solid=True)
    for xm in ((W + COURT_W) / 2, (COURT_E + E) / 2):
        b.box((xm, SHAFT_TOP_Y, (COURT_Z + S) / 2), (COURT_W - W + 0.44, 0.34, S - COURT_Z + 0.44), m["limestone_light"])
        b.box((xm, f8_ym, (COURT_Z + S) / 2), (COURT_W - W, f8_h, S - COURT_Z), m["limestone"], solid=True)
    # Taller Floor-8 Ballroom Crown Windows
    for ux in wing_front_xs:
        _h_win_x(b, m, ux, S, 1, 26.85, 29.35, w=1.55)
    for ux in court_xs:
        _h_win_x(b, m, ux, COURT_Z, 1, 26.85, 29.35, w=1.65)
    for ux in back_xs:
        _h_win_x(b, m, ux, N, -1, 26.85, 29.35, w=1.55)
    for uz in side_zs:
        _h_win_z(b, m, uz, W, -1, 26.85, 29.35, w=1.55)
        _h_win_z(b, m, uz, E, 1, 26.85, 29.35, w=1.55)
    for cz in (8.80, 12.20):
        _h_win_z(b, m, cz, COURT_W, 1, 26.85, 29.35, w=1.45)
        _h_win_z(b, m, cz, COURT_E, -1, 26.85, 29.35, w=1.45)
    # Deep Overhanging Beaux-Arts Crown Cornice & Flat Dark Roof inside Parapets!
    b.box((0.0, F8_TOP_Y, (N + COURT_Z) / 2), (WX + 1.20, 0.50, COURT_Z - N + 1.20), m["limestone_light"], solid=True)
    b.box((0.0, F8_TOP_Y + 0.30, (N + COURT_Z) / 2), (WX - 0.80, 0.24, COURT_Z - N - 0.80), m["roof"])
    for xm in ((W + COURT_W) / 2, (COURT_E + E) / 2):
        b.box((xm, F8_TOP_Y, (COURT_Z + S) / 2), (COURT_W - W + 1.20, 0.50, S - COURT_Z + 1.20), m["limestone_light"], solid=True)
        b.box((xm, F8_TOP_Y + 0.30, (COURT_Z + S) / 2), (COURT_W - W - 0.80, 0.24, S - COURT_Z - 0.80), m["roof"])
    # Rooftop elevator penthouse & classic steel-trussed BLANK rooftop hotel sign board facing Union Station!
    b.box((0.0, F8_TOP_Y + 1.75, -6.50), (10.40, 3.00, 7.60), m["limestone"], solid=True)
    b.box((0.0, F8_TOP_Y + 3.35, -6.50), (10.90, 0.24, 8.10), m["limestone_light"])
    # Steel-framed blank hotel sign panel on the front roof edge (facing +Z, y = 32.0 .. 35.2 m)
    b.box((0.0, 33.70, COURT_Z - 0.40), (16.40, 2.70, 0.24), m["iron"], solid=True)
    b.box((0.0, 33.70, COURT_Z - 0.24), (15.60, 2.20, 0.10), m["sign_panel"])
    for sx in (-6.8, -2.2, 2.2, 6.8):
        b.box((sx, 31.80, COURT_Z - 0.40), (0.20, 3.00, 0.20), m["iron"])
        b.beam((sx, 30.60, COURT_Z - 2.60), (sx, 34.40, COURT_Z - 0.45), 0.12, 0.12, m["iron"])

    # --- Walkable Grand Hotel Lobby Interior (y = 0.08 .. 4.75 m) ---
    b.box((0.0, LOBBY_CEIL_Y - 0.16, 0.0), (WX - 2 * T, 0.32, WZ - 2 * T), m["plaster"], solid=True)
    # Two rows of stately limestone lobby columns framing the central grand hall
    for cx in (-5.60, 5.60):
        for cz in (-7.5, -1.5, 4.5, 10.5):
            b.box((cx, (FLOOR_Y + LOBBY_CEIL_Y - 0.32) / 2, cz), (0.64, LOBBY_CEIL_Y - 0.32 - FLOOR_Y, 0.64),
                  m["limestone_light"], solid=True)
    # Mahogany & brass Hotel Front Reception Desk along the west lobby bay (x = -11.5)
    b.box((-11.60, FLOOR_Y + 0.56, 1.50), (1.15, 1.12, 11.00), m["mahogany"], solid=True)
    b.box((-11.60, FLOOR_Y + 1.16, 1.50), (1.30, 0.10, 11.20), m["marble"], solid=True)
    # East lobby lounge sofas & mahogany coffee tables
    for lz in (-2.0, 4.0):
        b.box((10.50, FLOOR_Y + 0.38, lz - 1.40), (3.20, 0.76, 0.96), m["sofa"], solid=True)
        b.box((10.50, FLOOR_Y + 0.38, lz + 1.40), (3.20, 0.76, 0.96), m["sofa"], solid=True)
        b.box((10.50, FLOOR_Y + 0.26, lz), (1.80, 0.52, 0.96), m["mahogany"], solid=True)
    # Shut brass hotel elevator bank on the north rear lobby wall (x = -3.4, 0.0, +3.4)
    for ex in (-3.60, 0.0, 3.60):
        b.box((ex, FLOOR_Y + 1.35, N + T + 0.12), (1.60, 2.70, 0.20), m["brass"], solid=True)
        b.box((ex, FLOOR_Y + 1.35, N + T + 0.24), (0.06, 2.64, 0.06), m["dark"])

    notes = (
        "Oxgate Grand Station Hotel (40.00 x 30.00 m footprint plus 3.20 m cantilevered entrance "
        "canopy; cornice 30.40 m, rooftop blank sign frame 35.10 m). Eight-storey 1910s/20s Midwest "
        "Beaux-Arts railway hotel with a two-storey Indiana-limestone base, five buff-brick U-plan "
        "guestroom storeys around a central front light-court, limestone 8th-floor crown storey, "
        "deep cornice, and blank valance canopy + rooftop sign truss. Open walk-in main portal "
        "(3.40 x 3.20 m, swung-in `door` leaves) opening into a walkable marble-and-carpet grand "
        "lobby with columns, mahogany reception desk, lounge seating, and shut brass elevators. "
        "Front faces +Z; zero on ground. Solid collider: `solid-colonly`."
    )
    parts = [b.seen, b.solid]
    record = oc.export("oxgate_hotel", parts, notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("oxgate_hotel", record["size_m"], shots=(("front", 30, 18), ("back", 210, 18)), middle=bl((0, 16.0, 0.0)))


if __name__ == "__main__":
    build()
