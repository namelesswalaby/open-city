"""Oxgate University: Student Dining Hall (`oxgate_dining_hall`, 72.00 x 34.00 m, two storeys).

Built to the exact 72.00 x 34.00 m `dining` rectangle in `tools/plan_oxgate_university.py`
(x = -6836..-6764, z = 7802..7836; dormitories immediately to North -Z, University Avenue to
South +Z, Ninth campus walk to West -X, Tenth Street vehicular street to East +X).

Features:
  * Exact wall footprint: 72.00 x 34.00 m (two collegiate storeys: tall 5.16 m dining hall,
    closed 2nd-storey banquet shell, limestone cornice 10.40 m, hipped dark-slate roof 14.00 m).
  * Collegiate red brick & Indiana limestone matching Oxgate University's dormitories and campus
    halls, tall multi-pane refectory windows, and blank carved limestone `sign_panel` tablets
    (11.00 x 0.90 m) on both North (dorm-facing) and South (University Ave) facades.
  * Walk-aligned student entrances & Tenth Street service entrance (zero exterior step projection):
    - North (-Z, Dorm courtyard) & South (+Z, University Ave): open 3.20 x 2.70 m double doors.
    - West (-X, Ninth walk): open 2.80 x 2.60 m student walk doors.
    - East (+X, Tenth Street): open 3.20 x 2.90 m food-delivery service bay + open 1.40 x 2.25 m
      kitchen staff door.
  * Walkable ground floor: quarry-tiled Cafeteria Dining Room with 12 long oak refectory tables
    & benches, wide 5+ m aisles, 16 m stainless cafeteria serving line with glass sneeze guard,
    tray slide, cashier podium, blank menu boards, and open East service kitchen. Second storey
    is a closed shell.

Front faces +Z (University Ave); zero on ground at centre. Solid collider: `solid-colonly`.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "brick": "#8c4235",           # Oxgate University collegiate red brick
    "limestone": "#d6cfc0",       # Indiana limestone base, portals & cornice
    "limestone_light": "#e5dfd2",
    "slate": "#384048",           # Dark hipped slate roof
    "sign_panel": "#ece6d8",      # Blank carved stone name tablets
    "glass": "#22333d",
    "bronze": "#3e352b",
    "quarry_tile": "#c7b8a3",     # Warm dining-commons quarry tile floor
    "kitchen_tile": "#969a9e",    # Easy-clean grey kitchen & service floor
    "oak": "#6e492c",             # Refectory tables, benches & cashier counter
    "steel": "#98a1aa",           # Stainless cafeteria serving line & kitchen prep
    "menu_board": "#272a2e",      # Blank cafeteria menu boards
    "plaster": "#f0ebe0",
    "door": "#4d2f1e",
    "steel_door": "#444c54",
    "roof": "#44474a",
    "lamp_warm": "#fff1cc",
    "lamp_cool": "#eef5ff",
}

WX, WZ = 72.00, 34.00             # Exact 72.00 x 34.00 m `dining` rectangle
W, E = -WX / 2.0, WX / 2.0        # -36.00 .. +36.00
N, S = -WZ / 2.0, WZ / 2.0        # -17.00 .. +17.00
T = 0.42
FLOOR_Y = 0.18                    # Single crisp 18 cm step recessed inside student portals; roll-in East dock
F2_Y = 5.40
EAVE_Y = 10.40
RIDGE_Y = 14.00


def _refectory_table(b, m, cx, cz):
    """Long collegiate dining table with flanking oak benches."""
    b.box((cx, FLOOR_Y + 0.76, cz), (4.20, 0.08, 1.10), m["oak"], solid=True)
    for ox in (-1.55, 1.55):
        b.box((cx + ox, FLOOR_Y + 0.38, cz), (0.14, 0.72, 0.85), m["oak"], solid=True)
    for sz in (-0.82, 0.82):
        b.box((cx, FLOOR_Y + 0.44, cz + sz), (3.80, 0.08, 0.36), m["oak"], solid=True)
        for ox in (-1.40, 1.40):
            b.box((cx + ox, FLOOR_Y + 0.22, cz + sz), (0.12, 0.40, 0.32), m["oak"], solid=True)


def _win_x(b, m, x, z_face, sgn, y0, y1, w=2.30):
    yc, h = (y0 + y1) / 2.0, y1 - y0
    b.box((x, yc, z_face + sgn * 0.02), (w, h, 0.08), m["glass"])
    b.box((x, y0 - 0.08, z_face + sgn * 0.07), (w + 0.28, 0.16, 0.16), m["limestone_light"])
    b.box((x, y1 + 0.10, z_face + sgn * 0.07), (w + 0.32, 0.20, 0.16), m["limestone_light"])
    b.box((x, yc, z_face + sgn * 0.05), (0.07, h, 0.06), m["bronze"])


def _win_z(b, m, z, x_face, sgn, y0, y1, w=2.20):
    yc, h = (y0 + y1) / 2.0, y1 - y0
    b.box((x_face + sgn * 0.02, yc, z), (0.08, h, w), m["glass"])
    b.box((x_face + sgn * 0.07, y0 - 0.08, z), (0.16, 0.16, w + 0.28), m["limestone_light"])
    b.box((x_face + sgn * 0.07, y1 + 0.10, z), (0.16, 0.20, w + 0.32), m["limestone_light"])
    b.box((x_face + sgn * 0.05, yc, z), (0.06, h, 0.07), m["bronze"])


def build():
    oc.reset()
    shiny = ("glass", "steel", "lamp_warm", "lamp_cool")
    m = {role: oc.mat(role, c, rough=0.28 if role in shiny else 0.88) for role, c in COLOURS.items()}
    b = Build("oxgate_dining_hall")
    b.first = m["brick"]

    # --- 1. Limestone Base Plinth (-0.45 .. +0.18 m) & Quarry-Tile / Kitchen Flooring ---
    b.box((0.0, (FLOOR_Y - 0.45) / 2.0, 0.0), (WX, FLOOR_Y + 0.45, WZ), m["limestone"], solid=True)
    b.box((-7.00, FLOOR_Y + 0.012, 0.0), (56.00, 0.024, WZ - 2.40), m["quarry_tile"])
    b.box((28.00, FLOOR_Y + 0.012, 0.0), (14.50, 0.024, WZ - 1.20), m["kitchen_tile"])

    # --- 2. Outer Collegiate Brick Walls (y = 0.18 .. 10.40 m) & Walk-Aligned Portals ---
    # North (-Z, Dorms) & South (+Z, University Ave): recessed 1.40 m limestone portals with OPEN 3.20 x 2.70 m doors!
    # Portals centered at x = -8.00 (centered on the main Dining Hall, leaving East 16 m for the kitchen!)
    PORT_X = -8.00
    ns_win_xs = (-31.0, -25.0, -19.0, 3.0, 9.0, 15.0, 21.0, 27.0, 32.0)
    for sgn, zf in ((1, S), (-1, N)):
        z_in = zf - sgn * 1.40
        b.wall("x", zf - sgn * (T / 2.0), W, PORT_X - 5.00, EAVE_Y, m["brick"], thick=T, bottom=FLOOR_Y)
        b.wall("x", zf - sgn * (T / 2.0), PORT_X + 5.00, E, EAVE_Y, m["brick"], thick=T, bottom=FLOOR_Y)
        b.wall("x", zf - sgn * (T / 2.0), PORT_X - 5.00, PORT_X + 5.00, EAVE_Y, m["limestone"], thick=T, bottom=4.50)
        b.box((PORT_X, 4.60, (z_in + zf) / 2.0), (10.00, 0.26, 1.40), m["limestone_light"], solid=True)
        for ox in (-4.40, -2.10, 2.10, 4.40):
            b.box((PORT_X + ox, 2.34, zf - sgn * 0.30), (0.46, 4.32, 0.46), m["limestone_light"], solid=True)
            b.box((PORT_X + ox, FLOOR_Y + 0.09, zf - sgn * 0.30), (0.60, 0.18, 0.60), m["limestone"], solid=True)
        b.wall("x", z_in - sgn * (T / 2.0), PORT_X - 5.20, PORT_X + 5.20, 4.60, m["limestone"],
               gaps=[(PORT_X, 3.20, FLOOR_Y, FLOOR_Y + 2.70), (PORT_X, 3.20, FLOOR_Y + 2.82, 4.00)],
               thick=T, bottom=FLOOR_Y)
        b.box((PORT_X, 3.50, z_in - sgn * (T / 2.0)), (3.20, 0.96, 0.06), m["glass"])
        b.hit((PORT_X, 3.50, z_in - sgn * (T / 2.0)), (3.20, 0.96, 0.14))
        for ds in (-1, 1):
            b.box((PORT_X + ds * 1.52, FLOOR_Y + 1.32, z_in - sgn * (T + 0.62)), (0.08, 2.62, 1.20), m["door"])
        for cs in (-1, 1):
            b.wall("z", PORT_X + cs * (5.00 - T / 2.0), min(z_in, zf - sgn * T), max(z_in, zf - sgn * T),
                   4.60, m["limestone"], thick=T, bottom=FLOOR_Y)
        # BLANK carved stone `sign_panel` (11.00 x 0.90 m) on both North (dorm) & South (University Ave)
        b.box((PORT_X, 5.45, zf + sgn * 0.06), (11.00, 0.90, 0.12), m["sign_panel"])
        b.box((PORT_X, 4.44, (z_in + zf) / 2.0), (4.40, 0.06, 0.45), m["lamp_warm"])
        for wx in ns_win_xs:
            _win_x(b, m, wx, zf, sgn, 1.15, 4.25, 2.40 if wx < 18.0 else 1.80)
            _win_x(b, m, wx, zf, sgn, 6.20, 8.95, 2.10)
        for ox in (-3.00, 0.0, 3.00):
            _win_x(b, m, PORT_X + ox, zf, sgn, 6.45, 8.95, 1.80)

    # West Wall (-X, Ninth Campus Walk): recessed 1.40 m portal with OPEN 2.80 x 2.60 m student doors!
    x_in_w = W + 1.40
    b.wall("z", W + T / 2.0, N + T, -4.60, EAVE_Y, m["brick"], thick=T, bottom=FLOOR_Y)
    b.wall("z", W + T / 2.0, 4.60, S - T, EAVE_Y, m["brick"], thick=T, bottom=FLOOR_Y)
    b.wall("z", W + T / 2.0, -4.60, 4.60, EAVE_Y, m["limestone"], thick=T, bottom=4.50)
    b.box(((x_in_w + W) / 2.0, 4.60, 0.0), (1.40, 0.26, 9.20), m["limestone_light"], solid=True)
    for cz in (-4.00, -1.90, 1.90, 4.00):
        b.box((W + 0.30, 2.34, cz), (0.46, 4.32, 0.46), m["limestone_light"], solid=True)
        b.box((W + 0.30, FLOOR_Y + 0.09, cz), (0.60, 0.18, 0.60), m["limestone"], solid=True)
    b.wall("z", x_in_w + T / 2.0, -4.80, 4.80, 4.60, m["limestone"],
           gaps=[(0.0, 2.80, FLOOR_Y, FLOOR_Y + 2.60)], thick=T, bottom=FLOOR_Y)
    for ds in (-1, 1):
        b.box((x_in_w + T + 0.56, FLOOR_Y + 1.28, ds * 1.32), (1.08, 2.52, 0.08), m["door"])
    for cs in (-1, 1):
        b.wall("x", cs * (4.60 - T / 2.0), W + T, x_in_w, 4.60, m["limestone"], thick=T, bottom=FLOOR_Y)
    for wz in (-12.0, -7.8, 7.8, 12.0):
        _win_z(b, m, wz, W, -1, 1.15, 4.25, 2.30)
        _win_z(b, m, wz, W, -1, 6.20, 8.95, 2.10)
    for wz in (-2.40, 2.40):
        _win_z(b, m, wz, W, -1, 6.20, 8.95, 1.80)

    # East Wall (+X, Tenth Street Service & Delivery Entrance!):
    #   OPEN 3.20 x 2.90 m food-delivery bay (-4.50) + OPEN 1.40 x 2.25 m kitchen staff door (+4.50) + exhaust louver
    b.wall("z", E - T / 2.0, N + T, S - T, EAVE_Y, m["brick"],
           gaps=[(-4.50, 3.20, FLOOR_Y, FLOOR_Y + 2.90), (4.50, 1.40, FLOOR_Y, FLOOR_Y + 2.25)],
           thick=T, bottom=FLOOR_Y)
    b.box((E + 0.04, FLOOR_Y + 2.96, -4.50), (0.14, 0.16, 3.44), m["steel"])
    b.box((E - T - 0.16, FLOOR_Y + 2.74, -4.50), (0.28, 0.34, 3.20), m["steel_door"])
    for bs in (-1.85, 1.85):
        b.box((E + 0.06, FLOOR_Y + 0.65, -4.50 + bs), (0.14, 0.90, 0.24), m["bronze"])
    b.box((E - T - 0.52, FLOOR_Y + 1.10, 4.50 - 0.64), (0.98, 2.18, 0.06), m["steel_door"])
    for wz in (-11.5, -4.5, 4.5, 11.5):
        _win_z(b, m, wz, E, 1, 6.20, 8.95, 2.10)

    # Belt Course, Stone Cornice & Hipped Slate Roof
    b.box((0.0, 5.32, S + 0.03), (WX + 0.14, 0.24, 0.14), m["limestone_light"])
    b.box((0.0, 5.32, N - 0.03), (WX + 0.14, 0.24, 0.14), m["limestone_light"])
    for sgn, xf in ((-1, W), (1, E)):
        b.box((xf + sgn * 0.03, 5.32, 0.0), (0.14, 0.24, WZ + 0.14), m["limestone_light"])
    b.box((0.0, EAVE_Y + 0.14, S + 0.05), (WX + 0.34, 0.34, 0.30), m["limestone_light"])
    b.box((0.0, EAVE_Y + 0.14, N - 0.05), (WX + 0.34, 0.34, 0.30), m["limestone_light"])
    for sgn, xf in ((-1, W), (1, E)):
        b.box((xf + sgn * 0.05, EAVE_Y + 0.14, 0.0), (0.30, 0.34, WZ + 0.34), m["limestone_light"])
    b.box((0.0, F2_Y, 0.0), (WX - 3.20, 0.34, WZ - 3.20), m["plaster"], solid=True)
    b.box((0.0, EAVE_Y + 0.18, 0.0), (WX - 0.30, 0.28, WZ - 0.30), m["roof"], solid=True)
    inset = 9.50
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

    # --- 3. Walkable Ground-Floor Interior: Cafeteria Dining Hall, Serving Line & Service Kitchen ---
    # 12 Long Oak Refectory Tables arranged cleanly in 4 banks leaving WIDE 6.0 m central aisles!
    # Main North-South aisle aligned on PORT_X = -8.00 (-12..-4 completely clear!); East-West aisle on z = 0 (-3..+3 clear!)
    for tx in (-26.50, -18.50, 1.50, 9.50):
        for tz in (-10.50, -5.80, 5.80, 10.50):
            if tx > -22.0 or abs(tz) > 6.5:
                _refectory_table(b, m, tx, tz)

    # Cafeteria Stainless Serving Line (x = +17.80, z = -9.50 .. +9.50) + Glass Sneeze Guard & Cashier Podium!
    b.box((17.80, FLOOR_Y + 0.46, 0.0), (1.20, 0.92, 17.50), m["steel"], solid=True)
    b.box((17.08, FLOOR_Y + 0.84, 0.0), (0.34, 0.06, 17.50), m["steel"])  # Tray slide rail
    b.box((17.42, FLOOR_Y + 1.24, 0.0), (0.06, 0.64, 16.40), m["glass"])  # Sneeze guard
    b.box((16.80, FLOOR_Y + 0.50, 10.60), (1.20, 1.00, 1.60), m["oak"], solid=True)  # Cashier stand

    # Kitchen Dividing Wall (x = +21.50) with TWO OPEN 2.20 x 2.35 m service passages (-11.50, +11.50) & blank menu boards!
    b.wall("z", 21.50, N + T, S - T, F2_Y, m["plaster"],
           gaps=[(-11.50, 2.20, FLOOR_Y, FLOOR_Y + 2.35), (11.50, 2.20, FLOOR_Y, FLOOR_Y + 2.35)],
           thick=0.26, bottom=FLOOR_Y)
    for mz in (-4.80, 4.80):
        b.box((21.32, FLOOR_Y + 2.45, mz), (0.10, 1.15, 7.20), m["menu_board"])  # Blank menu boards
    # Stainless Kitchen Prep Islands (x = +27.50, clear wide delivery lane to East Tenth St service bay!)
    for kz in (-10.50, 10.50):
        b.box((27.50, FLOOR_Y + 0.46, kz), (5.80, 0.92, 1.50), m["steel"], solid=True)

    # Ceiling Lights
    for lx in (-24.0, -8.0, 6.0, 18.0, 28.0):
        for lz in (-9.0, 0.0, 9.0):
            b.box((lx, F2_Y - 0.22, lz), (3.00, 0.08, 1.20), m["lamp_cool"] if lx > 20.0 else m["lamp_warm"])

    notes = (
        "Oxgate University Student Dining Hall (`oxgate_dining_hall`, exact 72.00 x 34.00 m `dining` "
        "footprint from `tools/plan_oxgate_university.py`; two storeys, cornice 10.40 m, hipped "
        "slate roof 14.00 m). Collegiate red brick & Indiana limestone with blank carved `sign_panel` "
        "tablets (11.00 x 0.90 m) on North (dorm courtyard) and South (University Ave) facades. "
        "Walk-aligned entrances: open 3.20 x 2.70 m North & South recessed portals, open 2.80 x "
        "2.60 m West (Ninth walk) doors, and an East (Tenth Street) service wing with an open "
        "3.20 x 2.90 m food-delivery bay and open 1.40 x 2.25 m kitchen staff door. Walkable ground "
        "floor features a quarry-tile cafeteria with 12 oak refectory tables, 6 m clear aisles, "
        "17.5 m stainless serving line with sneeze guard, cashier stand, blank menu boards, and "
        "open service kitchen; 2nd storey is a closed shell. Front faces +Z; zero on ground. Solid "
        "collider: `solid-colonly`."
    )
    record = oc.export("oxgate_dining_hall", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("oxgate_dining_hall", record["size_m"], shots=(("front", 32, 18), ("back", 212, 18)), middle=bl((0.0, 6.5, 0.0)))


if __name__ == "__main__":
    build()
