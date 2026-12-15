"""Oxgate University: President's House / Administrative Offices (`oxgate_president_house`, 36.00 x 55.00 m, two storeys).

Built to the exact 36.00 x 55.00 m `president` rectangle in `tools/plan_oxgate_university.py`
(x = -7236..-7200, z = 7775..7830; Quad & Elm walk to North -Z, University Avenue to South +Z,
Sixth Street to West -X, Old Main immediately to East +X).

Features:
  * Exact footprint: 36.00 x 55.00 m (grand historic two-storey Georgian-Revival brick mansion
    36.00 x 37.00 m at z = -14.0..+23.0, plus a 4.50 m deep white-columned front portico porch
    at z = +23.0..+27.5 inside the South footprint, and a 29.00 x 13.50 m two-storey rear garden
    office wing at z = -27.5..-14.0 facing the Quad).
  * Warm heritage brick, crisp white wood cornice & porch columns, hunter-green wooden window
    shutters, steep hipped dark-slate roofs with twin brick chimneys, and a blank `sign_panel`
    (5.40 x 0.65 m) on the front porch frieze.
  * Walk-aligned open entrances with 3 broad steps strictly inside the footprint (zero exterior
    projection):
    - South (+Z, University Ave): 4.50 m deep white-columned porch with open 2.20 x 2.55 m front
      reception doors.
    - North (-Z, Quad / Elm walk): open 2.00 x 2.45 m rear garden walk doors.
  * Walkable ground-floor interior: hardwood Reception Hall right inside the porch doors with
    mahogany reception desk, crimson rug, visitor waiting chairs, panelled parlor office doors,
    and clear straight corridor through to the North Quad garden exit. Second storey is a closed
    shell.

Front faces +Z (University Ave); zero on ground at centre. Solid collider: `solid-colonly`.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "brick": "#92493b",           # Warm historic Georgian-Revival heritage brick
    "limestone": "#d9d3c4",       # Foundation plinth, window sills & porch steps
    "trim": "#f3efe6",            # Crisp painted white Georgian columns, porch & cornice
    "shutter": "#2a4c3b",         # Classic Midwest hunter-green residential shutters
    "slate": "#384048",           # Steep hipped dark-slate roof
    "sign_panel": "#f5f1e6",      # Blank reception frieze sign tablet
    "glass": "#21333e",
    "oak_floor": "#946b45",       # Polished residential oak floorboards
    "rug": "#7a3030",             # Oriental reception hall rug
    "mahogany": "#573220",        # Reception desk, wainscot, front doors & side tables
    "chair": "#345443",           # Upholstered visitor waiting armchairs
    "plaster": "#f1ece2",
    "door": "#4c2a1a",
    "roof": "#46494c",
    "lamp_warm": "#fff1cc",
}

WX, WZ = 36.00, 55.00             # Exact 36.00 x 55.00 m `president` rectangle
W, E = -WX / 2.0, WX / 2.0        # -18.00 .. +18.00
N, S = -WZ / 2.0, WZ / 2.0        # -27.50 .. +27.50
FRONT_Z = 23.00                   # Mansion front wall set back 4.50 m behind deep columned porch!
WING_Z = -14.00                   # Rear 2-storey garden office wing (-27.50 .. -14.00)
WING_W, WING_E = -14.50, 14.50
T = 0.38
FLOOR_Y = 0.54                    # 3 broad 18 cm limestone porch steps strictly inside footprint
F2_Y = 4.60
EAVE_Y = 8.80
RIDGE_Y = 13.80


def _shuttered_win_x(b, m, x, z_face, sgn, y0, y1, w=1.70):
    yc, h = (y0 + y1) / 2.0, y1 - y0
    b.box((x, yc, z_face + sgn * 0.02), (w, h, 0.08), m["glass"])
    b.box((x, yc, z_face + sgn * 0.05), (w, 0.06, 0.06), m["trim"])
    b.box((x, yc, z_face + sgn * 0.05), (0.06, h, 0.06), m["trim"])
    b.box((x, y0 - 0.08, z_face + sgn * 0.07), (w + 0.24, 0.14, 0.16), m["limestone"])
    b.box((x, y1 + 0.10, z_face + sgn * 0.07), (w + 0.26, 0.18, 0.16), m["limestone"])
    for side in (-1, 1):
        b.box((x + side * (w / 2.0 + 0.34), yc, z_face + sgn * 0.04), (0.56, h, 0.06), m["shutter"])


def _shuttered_win_z(b, m, z, x_face, sgn, y0, y1, w=1.70):
    yc, h = (y0 + y1) / 2.0, y1 - y0
    b.box((x_face + sgn * 0.02, yc, z), (0.08, h, w), m["glass"])
    b.box((x_face + sgn * 0.05, yc, z), (0.06, 0.06, w), m["trim"])
    b.box((x_face + sgn * 0.05, yc, z), (0.06, h, 0.06), m["trim"])
    b.box((x_face + sgn * 0.07, y0 - 0.08, z), (0.16, 0.14, w + 0.24), m["limestone"])
    b.box((x_face + sgn * 0.07, y1 + 0.10, z), (0.16, 0.18, w + 0.26), m["limestone"])
    for side in (-1, 1):
        b.box((x_face + sgn * 0.04, yc, z + side * (w / 2.0 + 0.34)), (0.06, h, 0.56), m["shutter"])


def build():
    oc.reset()
    shiny = ("glass", "lamp_warm")
    m = {role: oc.mat(role, c, rough=0.28 if role in shiny else 0.88) for role, c in COLOURS.items()}
    b = Build("oxgate_president_house")
    b.first = m["brick"]

    # --- 1. Limestone Base Plinth (-0.45 .. +0.54 m), Deep Porch Deck & Recessed 3-Step Stairs ---
    # Main mansion base (-18..+18, -14..+23)
    b.box((0.0, (FLOOR_Y - 0.45) / 2.0, (WING_Z + FRONT_Z) / 2.0), (WX, FLOOR_Y + 0.45, FRONT_Z - WING_Z), m["limestone"], solid=True)
    # Rear garden office wing base (-14.5..+14.5, -25.5..-14.0) + recessed North Quad 3-step stair (-27.5..-25.5)
    b.box((0.0, (FLOOR_Y - 0.45) / 2.0, (N + 2.00 + WING_Z) / 2.0), (WING_E - WING_W, FLOOR_Y + 0.45, WING_Z - (N + 2.00)), m["limestone"], solid=True)
    for sx in (-1, 1):
        b.box((sx * 9.50, (FLOOR_Y - 0.45) / 2.0, N + 1.00), (10.00, FLOOR_Y + 0.45, 2.00), m["limestone"], solid=True)
    b.box((0.0, (0.18 - 0.45) / 2.0, N + 1.00), (9.00, 0.18 + 0.45, 2.00), m["limestone"], solid=True)
    b.box((0.0, 0.27, N + 1.35), (9.00, 0.18, 1.30), m["limestone"], solid=True)
    b.box((0.0, 0.45, N + 1.70), (9.00, 0.18, 0.60), m["limestone"], solid=True)
    # Deep South Front Porch Deck (z = +23.0 .. +27.5, width 24.0 m centered, with 3 recessed central steps at +25.5..+27.5!)
    b.box((0.0, (FLOOR_Y - 0.45) / 2.0, 24.25), (24.00, FLOOR_Y + 0.45, 2.50), m["limestone"], solid=True)
    for sx in (-1, 1):
        b.box((sx * 8.25, (FLOOR_Y - 0.45) / 2.0, 26.50), (7.50, FLOOR_Y + 0.45, 2.00), m["limestone"], solid=True)
    b.box((0.0, (0.18 - 0.45) / 2.0, 26.50), (9.00, 0.18 + 0.45, 2.00), m["limestone"], solid=True)
    b.box((0.0, 0.27, 26.15), (9.00, 0.18, 1.30), m["limestone"], solid=True)
    b.box((0.0, 0.45, 25.80), (9.00, 0.18, 0.60), m["limestone"], solid=True)
    # Warm Residential Oak Floors
    b.box((0.0, FLOOR_Y + 0.012, (WING_Z + FRONT_Z) / 2.0), (WX - 2 * T, 0.024, FRONT_Z - WING_Z - 2 * T), m["oak_floor"])
    b.box((0.0, FLOOR_Y + 0.012, (N + 2.00 + WING_Z) / 2.0), (WING_E - WING_W - 2 * T, 0.024, WING_Z - N - 2.20), m["oak_floor"])
    b.box((0.0, FLOOR_Y + 0.020, 14.50), (8.20, 0.014, 11.50), m["rug"])

    # --- 2. Main Historic Two-Storey Mansion Shell (-18..+18, -14..+23) ---
    # South Front Facade (z = +23.00): OPEN 2.20 x 2.55 m mahogany double reception doors + fanlight + shuttered windows!
    b.wall("x", FRONT_Z - T / 2.0, W, E, EAVE_Y, m["brick"],
           gaps=[(0.0, 2.20, FLOOR_Y, FLOOR_Y + 2.55), (0.0, 2.20, FLOOR_Y + 2.68, 3.85)],
           thick=T, bottom=FLOOR_Y)
    b.box((0.0, 3.54, FRONT_Z - T / 2.0), (2.20, 0.62, 0.06), m["glass"])
    b.hit((0.0, 3.54, FRONT_Z - T / 2.0), (2.20, 0.62, 0.14))
    b.box((0.0, 3.96, FRONT_Z + 0.06), (3.10, 0.24, 0.18), m["trim"])
    for ds in (-1, 1):
        b.box((ds * 1.04, FLOOR_Y + 1.25, FRONT_Z - T - 0.50), (0.07, 2.48, 0.96), m["door"])
    for wx in (-14.2, -9.2, -4.6, 4.6, 9.2, 14.2):
        _shuttered_win_x(b, m, wx, FRONT_Z, 1, 1.45, 3.70)
        _shuttered_win_x(b, m, wx, FRONT_Z, 1, 5.45, 7.65)
    _shuttered_win_x(b, m, 0.0, FRONT_Z, 1, 5.45, 7.65, 2.00)

    # Grand Two-Storey White-Columned Front Portico Porch (x = -12..+12, z = +23.0..+27.5, inside exact footprint!)
    for px in (-11.2, -7.2, -3.6, 3.6, 7.2, 11.2):
        col_bot = FLOOR_Y if abs(px) > 4.5 else 0.18
        col_h = (EAVE_Y - 0.45) - col_bot
        b.box((px, col_bot + col_h / 2.0, S - 0.50), (0.52, col_h, 0.52), m["trim"], solid=True)
        b.box((px, col_bot + 0.14, S - 0.50), (0.68, 0.28, 0.68), m["limestone"], solid=True)
        b.box((px, EAVE_Y - 0.56, S - 0.50), (0.70, 0.24, 0.70), m["trim"])
    # White porch railings flanking the central steps (x = -11.2..-4.5 and +4.5..+11.2)
    for sx in (-1, 1):
        b.box((sx * 7.85, FLOOR_Y + 0.88, S - 0.50), (6.70, 0.08, 0.12), m["trim"], solid=True)
        b.box((sx * 7.85, FLOOR_Y + 0.44, S - 0.50), (6.50, 0.78, 0.06), m["trim"])
        b.box((sx * 11.20, FLOOR_Y + 0.88, 25.00), (0.12, 0.08, 4.00), m["trim"], solid=True)
    # Porch Entablature, Soffit Ceiling, Pediment & BLANK `sign_panel` (5.40 x 0.65 m)!
    b.box((0.0, EAVE_Y - 0.10, (FRONT_Z + S) / 2.0), (24.40, 0.72, S - FRONT_Z + 0.20), m["trim"], solid=True)
    b.box((0.0, EAVE_Y - 0.06, S + 0.12), (5.40, 0.65, 0.10), m["sign_panel"])
    b.box((0.0, EAVE_Y - 0.48, (FRONT_Z + S) / 2.0), (3.60, 0.05, 0.45), m["lamp_warm"])
    # Classical Porch Front-Gable Pediment roof cap
    b.gable((0.0, EAVE_Y + 0.26, (FRONT_Z + S) / 2.0), (24.00, S - FRONT_Z), 2.40, m["trim"], ridge="z", ends=m["trim"], solid=True)

    # West (-18.00) & East (+18.00) Main Mansion Brick Walls
    for sgn, xf in ((-1, W), (1, E)):
        b.wall("z", xf - sgn * (T / 2.0), WING_Z + T, FRONT_Z - T, EAVE_Y, m["brick"], thick=T, bottom=FLOOR_Y)
        for wz in (-9.5, -3.5, 2.5, 8.5, 14.5, 19.0):
            _shuttered_win_z(b, m, wz, xf, sgn, 1.45, 3.70)
            _shuttered_win_z(b, m, wz, xf, sgn, 5.45, 7.65)
    # North Shoulder Walls of Main Mansion connecting to narrower Rear Wing (z = -14.00)
    b.wall("x", WING_Z + T / 2.0, W, WING_W, EAVE_Y, m["brick"], thick=T, bottom=FLOOR_Y)
    b.wall("x", WING_Z + T / 2.0, WING_E, E, EAVE_Y, m["brick"], thick=T, bottom=FLOOR_Y)

    # --- 3. Rear Two-Storey Garden Office Wing (x = -14.5..+14.5, z = -27.5..-14.0) ---
    # North Quad Wall (z = -25.50, recessed 2.00 m for 3 internal steps): OPEN 2.00 x 2.45 m Quad door!
    b.wall("x", N + 2.00 + T / 2.0, WING_W, WING_E, EAVE_Y - 0.60, m["brick"],
           gaps=[(0.0, 2.00, FLOOR_Y, FLOOR_Y + 2.45)], thick=T, bottom=FLOOR_Y)
    for ds in (-1, 1):
        b.box((ds * 0.94, FLOOR_Y + 1.20, N + 2.00 + T + 0.46), (0.07, 2.38, 0.88), m["door"])
    for wx in (-10.5, -5.8, 5.8, 10.5):
        _shuttered_win_x(b, m, wx, N + 2.00, -1, 1.45, 3.60)
        _shuttered_win_x(b, m, wx, N + 2.00, -1, 5.25, 7.25)
    _shuttered_win_x(b, m, 0.0, N + 2.00, -1, 5.25, 7.25)
    for sgn, xf in ((-1, WING_W), (1, WING_E)):
        b.wall("z", xf - sgn * (T / 2.0), N + 2.00 + T, WING_Z, EAVE_Y - 0.60, m["brick"], thick=T, bottom=FLOOR_Y)
        for wz in (-22.0, -17.5):
            _shuttered_win_z(b, m, wz, xf, sgn, 1.45, 3.60)
            _shuttered_win_z(b, m, wz, xf, sgn, 5.25, 7.25)

    # --- 4. White Wood Cornice, Second-Floor Ceiling Slab, Hipped Slate Roofs & Twin Brick Chimneys ---
    b.box((0.0, F2_Y, (WING_Z + FRONT_Z) / 2.0), (WX - 2 * T, 0.30, FRONT_Z - WING_Z - 2 * T), m["plaster"], solid=True)
    b.box((0.0, F2_Y, (N + 2.00 + WING_Z) / 2.0), (WING_E - WING_W - 2 * T, 0.30, WING_Z - N - 2.40), m["plaster"], solid=True)
    # Main Mansion Cornice & Hipped Slate Roof (eave 8.80 -> ridge 13.80 m)
    b.box((0.0, EAVE_Y + 0.14, (WING_Z + FRONT_Z) / 2.0), (WX + 0.56, 0.28, FRONT_Z - WING_Z + 0.56), m["trim"])
    b.box((0.0, EAVE_Y + 0.16, (WING_Z + FRONT_Z) / 2.0), (WX - 0.20, 0.24, FRONT_Z - WING_Z - 0.20), m["roof"], solid=True)
    ins = 8.50
    w_t, n_t, s_t = WX / 2.0 - ins, WING_Z + ins, FRONT_Z - ins
    b.slab([(W, FRONT_Z), (E, FRONT_Z), (w_t, s_t), (-w_t, s_t)], EAVE_Y + 0.18, RIDGE_Y, m["slate"], solid=True,
           bottom_y=[EAVE_Y + 0.10, EAVE_Y + 0.10, RIDGE_Y - 0.20, RIDGE_Y - 0.20],
           top_y=[EAVE_Y + 0.30, EAVE_Y + 0.30, RIDGE_Y, RIDGE_Y])
    b.slab([(-w_t, n_t), (w_t, n_t), (E, WING_Z), (W, WING_Z)], EAVE_Y + 0.18, RIDGE_Y, m["slate"], solid=True,
           bottom_y=[RIDGE_Y - 0.20, RIDGE_Y - 0.20, EAVE_Y + 0.10, EAVE_Y + 0.10],
           top_y=[RIDGE_Y, RIDGE_Y, EAVE_Y + 0.30, EAVE_Y + 0.30])
    b.slab([(E, FRONT_Z), (E, WING_Z), (w_t, n_t), (w_t, s_t)], EAVE_Y + 0.18, RIDGE_Y, m["slate"], solid=True,
           bottom_y=[EAVE_Y + 0.10, EAVE_Y + 0.10, RIDGE_Y - 0.20, RIDGE_Y - 0.20],
           top_y=[EAVE_Y + 0.30, EAVE_Y + 0.30, RIDGE_Y, RIDGE_Y])
    b.slab([(-w_t, s_t), (-w_t, n_t), (W, WING_Z), (W, FRONT_Z)], EAVE_Y + 0.18, RIDGE_Y, m["slate"], solid=True,
           bottom_y=[RIDGE_Y - 0.20, RIDGE_Y - 0.20, EAVE_Y + 0.10, EAVE_Y + 0.10],
           top_y=[RIDGE_Y, RIDGE_Y, EAVE_Y + 0.30, EAVE_Y + 0.30])
    b.box((0.0, RIDGE_Y - 0.08, (n_t + s_t) / 2.0), (2 * w_t + 0.20, 0.22, s_t - n_t + 0.20), m["roof"], solid=True)
    # Twin tall Georgian Brick Chimneys (x = +-11.0, z = +4.5)
    for sx in (-1, 1):
        b.box((sx * 11.20, 13.60, 4.50), (1.80, 4.80, 2.20), m["brick"], solid=True)
        b.box((sx * 11.20, 16.08, 4.50), (2.04, 0.20, 2.44), m["limestone"])
    # Rear Wing Cornice & Lower Hipped Slate Roof
    w_eave = EAVE_Y - 0.60
    b.box((0.0, w_eave + 0.14, (N + 2.00 + WING_Z) / 2.0), (WING_E - WING_W + 0.48, 0.24, WING_Z - (N + 2.00) + 0.48), m["trim"])
    b.box((0.0, w_eave + 0.90, (N + 2.00 + WING_Z) / 2.0), (WING_E - WING_W - 0.60, 1.40, WING_Z - (N + 2.00) - 0.60), m["slate"], solid=True)

    # --- 5. Walkable Ground-Floor Interior: Historic Reception Hall & Administrative Hallway ---
    # Flanking closed Parlor Administrative Offices framing a broad 14.0 m Reception Hall & 5.2 m Rear Corridor!
    for sx in (-1, 1):
        b.wall("z", sx * 7.20, 4.00, FRONT_Z - T, F2_Y, m["plaster"], thick=0.22, bottom=FLOOR_Y)
        b.wall("x", 4.00, sx * 7.20 if sx > 0 else W + T, E - T if sx > 0 else sx * 7.20, F2_Y, m["plaster"], thick=0.22, bottom=FLOOR_Y)
        b.wall("z", sx * 2.80, N + 2.00 + T, 4.00, F2_Y, m["plaster"], thick=0.22, bottom=FLOOR_Y)
    # Mahogany Reception Desk offset cleanly East inside Reception Hall (x = +3.80, z = +16.20 -> 5+ m clear entry!)
    b.box((3.80, FLOOR_Y + 0.54, 16.20), (3.80, 1.08, 1.05), m["mahogany"], solid=True)
    b.box((3.80, FLOOR_Y + 1.11, 16.20), (3.96, 0.06, 1.18), m["limestone"])
    # Visitor Waiting Seating Group on West side of Reception Hall (x = -4.60, z = +14.50)
    for cz in (16.40, 12.60):
        b.box((-4.60, FLOOR_Y + 0.42, cz), (0.95, 0.84, 0.95), m["chair"], solid=True)
    b.box((-4.60, FLOOR_Y + 0.28, 14.50), (0.85, 0.52, 1.40), m["mahogany"], solid=True)
    # Warm Reception Hall & Corridor Ceiling Fixtures
    for lz in (18.0, 11.0, 4.0, -5.0, -15.0, -22.0):
        b.box((0.0, F2_Y - 0.20, lz), (1.60, 0.08, 1.60), m["lamp_warm"])

    notes = (
        "Oxgate University President's House & Administrative Offices (`oxgate_president_house`, exact "
        "36.00 x 55.00 m `president` footprint from `tools/plan_oxgate_university.py`; two storeys, "
        "eaves 8.80 m, hipped slate roof 13.80 m, brick chimneys 16.18 m). Historic Georgian-Revival "
        "heritage brick mansion with white columned 4.50 m deep front portico porch (recessed inside "
        "the South University Ave footprint), hunter-green window shutters, blank `sign_panel` "
        "(5.40 x 0.65 m) on porch frieze, and a 2-storey rear garden office wing facing the Quad. "
        "Open 2.20 x 2.55 m South reception doors & open 2.00 x 2.45 m North Quad exit with 3 broad "
        "internal limestone steps. Walkable ground floor includes an oak-floored Reception Hall with "
        "mahogany reception desk, oriental rug, visitor seating, and straight corridor to the Quad; "
        "2nd storey is a closed shell. Front faces +Z; zero on ground. Solid collider: `solid-colonly`."
    )
    record = oc.export("oxgate_president_house", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("oxgate_president_house", record["size_m"], shots=(("front", 32, 18), ("back", 212, 18)), middle=bl((0.0, 6.5, 0.0)))


if __name__ == "__main__":
    build()
