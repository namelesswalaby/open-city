"""Oxgate Landmark: Carnegie Public Library (30.00 x 35.00 m), a century-old Midwest town
library of one tall storey on a raised rusticated basement, grand steps to its columned door,
and a sunlit oak reading room with circulation desk, banker's-lamp tables, and bookstacks.

Run with:  python3 art/build.py oxgate_library
Writes mods/base/models/oxgate_library.glb and art/data/oxgate_library.json.

A classic 1910s Midwest Carnegie Public Library:
  * Footprint: exact 30.00 m wide along X (-15.00 .. +15.00) by 35.00 m deep along Z (-17.50 .. +17.50),
    comprising a 30.00 x 28.50 m main library hall, a projecting 4-column Indiana-limestone
    entrance portico (+Z, z = +11.00 .. +14.00), and a grand 10-step stone staircase (+14.00 .. +17.50).
  * One soaring tall storey (6.40 m reading room height, eaves 8.20 m) in warm golden-buff brick
    with limestone quoins and tall arched multi-pane windows resting on a raised rusticated
    limestone basement (1.80 m above grade with basement half-windows).
  * Low hipped warm-terracotta/slate roof (12.20 m) crowned by a central copper-trimmed glazed
    reading-room skylight lantern (14.20 m), blank carved stone portico frieze (`sign_panel`),
    and an open walk-in oak entrance portal (2.60 x 3.20 m, swung-in `door` leaves).
  * Walkable Reading Room interior: oak floor, central circulation desk, four oak reading tables
    topped with classic green banker's lamps, and five walkable rows of colourful oak bookstacks.

Measured the game's way (art/lib/oc_game.py): +X east, +Y up, +Z south (portico & steps face +Z).
Zero on ground at the centre of the 30.00 x 35.00 m footprint.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "brick": "#b5865a",
    "brick_dark": "#8f6743",
    "limestone": "#d6cfc0",
    "limestone_dark": "#b2aa99",
    "limestone_light": "#e6e1d4",
    "roof": "#7c4738",
    "copper": "#4e8770",
    "bronze": "#3b3228",
    "brass": "#cfa546",
    "glass": "#23343e",
    "skylight": "#8ba4b0",
    "sign_panel": "#efe9db",
    "floor": "#845e3a",
    "oak": "#664326",
    "oak_dark": "#4c301a",
    "door": "#522f1d",
    "plaster": "#efeae0",
    "lamp_green": "#2a7846",
    "lamp_glow": "#f3e8be",
    "book_red": "#8f322c",
    "book_blue": "#315375",
    "book_green": "#356144",
    "book_ochre": "#b58636",
    "dark": "#1b1d1f",
}

WX, WZ = 30.00, 35.00
W, E = -WX / 2, WX / 2             # -15.00 .. +15.00
N, S = -WZ / 2, WZ / 2             # -17.50 .. +17.50
MAIN_S = 11.00                     # Main hall z = -17.50 .. +11.00 (28.50 m deep)
PORT_S = 14.00                     # 4-column portico edge (+ 3.50 m 10-step stairs = exact +17.50!)
T = 0.48

FLOOR_Y = 1.80                     # Raised Carnegie basement (10 risers x 0.18 m!)
EAVE_Y = 8.20                      # One grand soaring 6.40 m tall reading-room storey!
RIDGE_Y = 12.10


def _column(b, m, x, z, y0, y1, r=0.40, solid=True):
    b.box((x, y0 + 0.24, z), (r * 2.55, 0.48, r * 2.55), m["limestone_light"], solid=solid)
    prof = [(y0 + 0.48, r * 1.08), (y0 + 0.68, r * 1.00), (y1 - 0.52, r * 0.86), (y1 - 0.34, r * 1.08)]
    b.seen.lathe((x, -z), prof, 12, m["limestone_light"])
    if solid:
        b.hit((x, (y0 + y1) / 2, z), (r * 1.9, y1 - y0, r * 1.9))
    b.box((x, y1 - 0.18, z), (r * 2.65, 0.36, r * 2.65), m["limestone_light"], solid=solid)


def _tall_win_x(b, m, x, z_face, sgn, y0=2.85, y1=6.85, w=2.20):
    yc, h = (y0 + y1) / 2, y1 - y0
    b.box((x, yc, z_face - sgn * (T / 2)), (w, h, 0.06), m["glass"])
    b.hit((x, yc, z_face - sgn * (T / 2)), (w, h, 0.14))
    b.box((x, y0 - 0.09, z_face + sgn * 0.08), (w + 0.32, 0.18, 0.20), m["limestone_light"])
    # Stepped classical arched limestone hood + keystone
    b.box((x, y1 + 0.14, z_face + sgn * 0.07), (w + 0.36, 0.28, 0.18), m["limestone_light"])
    b.box((x, y1 + 0.32, z_face + sgn * 0.07), (w * 0.66, 0.18, 0.18), m["limestone_light"])
    b.box((x, y1 + 0.24, z_face + sgn * 0.11), (0.34, 0.42, 0.22), m["limestone_light"])
    for mx in (-w * 0.25, w * 0.25):
        b.box((x + mx, yc, z_face - sgn * 0.07), (0.06, h, 0.06), m["bronze"])
    for frac in (0.28, 0.56, 0.80):
        b.box((x, y0 + h * frac, z_face - sgn * 0.07), (w, 0.07, 0.06), m["bronze"])


def _tall_win_z(b, m, z, x_face, sgn, y0=2.85, y1=6.85, w=2.20):
    yc, h = (y0 + y1) / 2, y1 - y0
    b.box((x_face - sgn * (T / 2), yc, z), (0.06, h, w), m["glass"])
    b.hit((x_face - sgn * (T / 2), yc, z), (0.14, h, w))
    b.box((x_face + sgn * 0.08, y0 - 0.09, z), (0.20, 0.18, w + 0.32), m["limestone_light"])
    b.box((x_face + sgn * 0.07, y1 + 0.14, z), (0.18, 0.28, w + 0.36), m["limestone_light"])
    b.box((x_face + sgn * 0.07, y1 + 0.32, z), (0.18, 0.18, w * 0.66), m["limestone_light"])
    b.box((x_face + sgn * 0.11, y1 + 0.24, z), (0.22, 0.42, 0.34), m["limestone_light"])
    for mz in (-w * 0.25, w * 0.25):
        b.box((x_face - sgn * 0.07, yc, z + mz), (0.06, h, 0.06), m["bronze"])
    for frac in (0.28, 0.56, 0.80):
        b.box((x_face - sgn * 0.07, y0 + h * frac, z), (0.06, 0.07, w), m["bronze"])


def _reading_table(b, m, cx, cz):
    """Long dark-oak Carnegie library reading table with twin emerald banker's lamps & benches."""
    b.box((cx, FLOOR_Y + 0.75, cz), (4.60, 0.10, 1.35), m["oak"], solid=True)
    for lx in (-1.95, 1.95):
        b.box((cx + lx, FLOOR_Y + 0.36, cz), (0.14, 0.72, 1.05), m["oak_dark"], solid=True)
    # Classic brass-and-emerald-glass library banker's lamps along the table centerline
    for bx in (-1.15, 1.15):
        b.box((cx + bx, FLOOR_Y + 0.94, cz), (0.08, 0.32, 0.08), m["brass"])
        b.box((cx + bx, FLOOR_Y + 1.14, cz), (0.34, 0.14, 0.18), m["lamp_green"])
    # Reading benches on both sides
    for sgn in (-1, 1):
        b.box((cx, FLOOR_Y + 0.44, cz + sgn * 1.00), (4.20, 0.07, 0.38), m["oak_dark"], solid=True)
        for lx in (-1.75, 1.75):
            b.box((cx + lx, FLOOR_Y + 0.21, cz + sgn * 1.00), (0.10, 0.42, 0.34), m["oak_dark"])


def build():
    oc.reset()
    shiny = ("glass", "skylight", "brass", "lamp_green", "lamp_glow")
    m = {role: oc.mat(role, c, rough=0.26 if role in shiny else 0.87) for role, c in COLOURS.items()}
    b = Build("oxgate_library")
    b.first = m["brick"]

    # --- Raised Rusticated Indiana-Limestone Basement (-0.50 .. +1.80 m) & Oak Reading-Room Floor ---
    b.box((0.0, (FLOOR_Y - 0.50) / 2, (N + MAIN_S) / 2), (WX + 0.24, FLOOR_Y + 0.50, MAIN_S - N + 0.24),
          m["limestone_dark"], solid=True)
    b.box((0.0, FLOOR_Y - 0.06, (N + MAIN_S) / 2), (WX + 0.44, 0.18, MAIN_S - N + 0.44), m["limestone_light"])
    b.box((0.0, FLOOR_Y + 0.015, (N + MAIN_S) / 2), (WX - 2 * T, 0.03, MAIN_S - N - 2 * T), m["floor"])
    # Basement half-windows recessed along the raised stone plinth!
    for ux in (-11.0, -7.2, 7.2, 11.0):
        b.box((ux, 0.96, MAIN_S + 0.13), (1.70, 0.86, 0.06), m["glass"])
    for ux in (-10.5, -5.25, 0.0, 5.25, 10.5):
        b.box((ux, 0.96, N - 0.13), (1.70, 0.86, 0.06), m["glass"])
    for uz in (-13.0, -7.5, -2.0, 3.5, 8.0):
        b.box((W - 0.13, 0.96, uz), (0.06, 0.86, 1.70), m["glass"])
        b.box((E + 0.13, 0.96, uz), (0.06, 0.86, 1.70), m["glass"])

    # --- One Tall Main Reading-Room Brick Storey (y = 1.80 .. 8.20 m, 6.40 m high!) ---
    # South Portico Front Wall (z = +11.00): OPEN 2.60 x 3.20 m main entrance + 4 tall arched reading windows
    s_win_xs = (-11.0, -7.2, 7.2, 11.0)
    b.wall("x", MAIN_S - T / 2, W, E, EAVE_Y, m["brick"],
           gaps=[(0.0, 2.60, FLOOR_Y, FLOOR_Y + 3.20), (0.0, 2.60, FLOOR_Y + 3.45, FLOOR_Y + 4.45)] +
                [(x, 2.20, 2.85, 6.85) for x in s_win_xs],
           thick=T, bottom=FLOOR_Y)
    for ux in s_win_xs:
        _tall_win_x(b, m, ux, MAIN_S, 1)
    # Entrance limestone surround, glazed fanlight transom & swung-in oak `door` leaves!
    b.box((0.0, FLOOR_Y + 3.32, MAIN_S - 0.08), (2.80, 0.24, 0.24), m["bronze"], solid=True)
    b.box((0.0, FLOOR_Y + 3.95, MAIN_S - T / 2), (2.60, 1.00, 0.06), m["glass"])
    b.box((-1.56, FLOOR_Y + 2.35, MAIN_S + 0.08), (0.44, 4.70, 0.22), m["limestone_light"])
    b.box((1.56, FLOOR_Y + 2.35, MAIN_S + 0.08), (0.44, 4.70, 0.22), m["limestone_light"])
    b.box((0.0, FLOOR_Y + 4.75, MAIN_S + 0.10), (3.70, 0.36, 0.28), m["limestone_light"])
    for ds in (-1, 1):
        b.box((ds * 1.22, FLOOR_Y + 1.56, MAIN_S - T - 0.62), (0.08, 3.10, 1.16), m["door"])

    # West (-15.0) & East (+15.0) Walls: 5 tall sunlit reading-room windows each!
    ew_win_zs = (-13.0, -7.5, -2.0, 3.5, 8.0)
    for sgn, xf in ((-1, W), (1, E)):
        b.wall("z", xf - sgn * (T / 2), N, MAIN_S, EAVE_Y, m["brick"],
               gaps=[(z, 2.20, 2.85, 6.85) for z in ew_win_zs], thick=T, bottom=FLOOR_Y)
        for uz in ew_win_zs:
            _tall_win_z(b, m, uz, xf, sgn)

    # North Rear Wall (-17.50): 5 tall rear stack windows
    n_win_xs = (-10.5, -5.25, 0.0, 5.25, 10.5)
    b.wall("x", N + T / 2, W, E, EAVE_Y, m["brick"],
           gaps=[(x, 2.20, 2.85, 6.85) for x in n_win_xs], thick=T, bottom=FLOOR_Y)
    for ux in n_win_xs:
        _tall_win_x(b, m, ux, N, -1)

    # Limestone Corner Quoins & Classical Dentil Eave Cornice (y = 8.20 m)
    for sx in (-1, 1):
        for sz_at in (N + 0.28, MAIN_S - 0.28):
            for qy in [2.25 + k * 0.85 for k in range(7)]:
                b.box((sx * (E - 0.28), qy, sz_at), (0.66, 0.44, 0.66), m["limestone_light"])
    b.box((0.0, EAVE_Y, (N + MAIN_S) / 2), (WX + 1.20, 0.56, MAIN_S - N + 1.20), m["limestone_light"], solid=True)

    # --- Projecting Classical 4-Column Limestone Portico (+11.00 .. +14.00) & Grand 10-Step Stairs (+14.00 .. +17.50) ---
    b.box((0.0, (FLOOR_Y - 0.50) / 2, (MAIN_S + PORT_S) / 2), (11.60, FLOOR_Y + 0.50, PORT_S - MAIN_S), m["limestone_dark"], solid=True)
    b.box((0.0, FLOOR_Y - 0.04, (MAIN_S + PORT_S) / 2), (11.84, 0.12, PORT_S - MAIN_S + 0.14), m["limestone_light"])
    # 10 walkable limestone steps rising 0 -> 1.80 m (3.50 m run -> exact z = +17.50!)
    for k in range(10):
        st = FLOOR_Y - k * 0.18
        b.box((0.0, st / 2, PORT_S + k * 0.35 + 0.175), (8.60, st, 0.35), m["limestone_light"], solid=True)
    # Stone stair cheek walls & vintage Carnegie bronze globe lamps!
    for sx in (-4.85, 4.85):
        b.box((sx, 1.05, PORT_S + 1.75), (1.10, 2.10, 3.50), m["limestone_dark"], solid=True)
        b.box((sx, 2.18, PORT_S + 1.75), (1.26, 0.18, 3.66), m["limestone_light"])
        b.box((sx, 2.95, PORT_S + 2.90), (0.18, 1.38, 0.18), m["bronze"])
        b.box((sx, 3.80, PORT_S + 2.90), (0.44, 0.44, 0.44), m["lamp_glow"])
    # Four Fluted Limestone Ionic Columns supporting Entablature, BLANK Frieze & Pediment!
    for cx in (-4.80, -1.75, 1.75, 4.80):
        _column(b, m, cx, PORT_S - 0.48, FLOOR_Y, 7.65, r=0.40)
    b.box((0.0, 8.15, (MAIN_S + PORT_S) / 2 + 0.10), (12.00, 1.00, PORT_S - MAIN_S + 0.48), m["limestone_light"], solid=True)
    b.box((0.0, 8.15, PORT_S + 0.32), (8.80, 0.56, 0.10), m["sign_panel"])     # BLANK carved frieze ("PUBLIC LIBRARY")!
    b.box((0.0, 8.78, (MAIN_S + PORT_S) / 2 + 0.16), (12.80, 0.30, PORT_S - MAIN_S + 0.78), m["limestone_light"])
    b.gable((0.0, 8.93, (MAIN_S + PORT_S) / 2 + 0.10), (12.40, PORT_S - MAIN_S + 0.56), 2.35,
            m["limestone_light"], ridge="z", ends=m["limestone"])

    # --- Low-Pitched Warm Terracotta Hipped Roof & Central Reading-Room Skylight Lantern ---
    b.seen.prism((0.0, -(N + MAIN_S) / 2, EAVE_Y + 0.24, WX + 1.10, MAIN_S - N + 1.10),
                 (0.0, -(N + MAIN_S) / 2, RIDGE_Y, 10.60, 8.80), m["roof"])
    b.solid.prism((0.0, -(N + MAIN_S) / 2, EAVE_Y + 0.24, WX + 1.10, MAIN_S - N + 1.10),
                  (0.0, -(N + MAIN_S) / 2, RIDGE_Y, 10.60, 8.80), b.first)
    # Central copper-and-glass skylight lantern over the reading room (y = 11.9 .. 14.3 m)
    b.box((0.0, 12.50, -3.25), (9.60, 1.20, 7.80), m["copper"], solid=True)
    for sgn in (-1, 1):
        b.box((0.0, 12.55, -3.25 + sgn * 3.92), (8.60, 0.78, 0.06), m["skylight"])
        b.box((sgn * 4.82, 12.55, -3.25), (0.06, 0.78, 6.80), m["skylight"])
    b.seen.prism((0.0, 3.25, 13.10, 10.10, 8.30), (0.0, 3.25, 14.35, 3.20, 1.40), m["copper"])

    # --- Walkable Grand Carnegie Reading Room Interior (y = 1.80 .. 7.90 m) ---
    b.box((0.0, EAVE_Y - 0.20, (N + MAIN_S) / 2), (WX - 2 * T, 0.34, MAIN_S - N - 2 * T), m["plaster"], solid=True)
    # Coffered oak ceiling beams
    for cz in (-11.0, -4.5, 2.0, 7.5):
        b.box((0.0, EAVE_Y - 0.52, cz), (WX - 2 * T, 0.30, 0.38), m["oak"])
    # Central Oak Circulation Desk right inside the entrance (x = 0.0, z = +4.80)
    b.box((0.0, FLOOR_Y + 0.54, 4.80), (4.60, 1.08, 1.15), m["oak"], solid=True)
    b.box((0.0, FLOOR_Y + 1.12, 4.80), (4.80, 0.10, 1.30), m["oak_dark"], solid=True)
    # Four Sunlit Oak Reading Tables with Green Banker's Lamps in the East & West Reading Wings!
    for tx in (-9.60, 9.60):
        for tz in (1.20, 6.20):
            _reading_table(b, m, tx, tz)
    # Five Parallel Walkable Rows of Tall Oak Bookstacks in the Rear Stack Alcove (z = -14.8 .. -4.2)
    book_mats = (m["book_red"], m["book_blue"], m["book_green"], m["book_ochre"])
    for idx, sx in enumerate((-10.4, -5.2, 0.0, 5.2, 10.4)):
        b.box((sx, FLOOR_Y + 1.15, -9.80), (0.72, 2.30, 9.60), m["oak_dark"], solid=True)
        for k, by in enumerate((0.48, 0.96, 1.44, 1.92)):
            b.box((sx, FLOOR_Y + by, -9.80), (0.82, 0.30, 9.10), book_mats[(idx + k) % 4])

    notes = (
        "Oxgate Carnegie Public Library (exact 30.00 x 35.00 m footprint; eaves 8.20 m, hipped roof "
        "12.10 m, skylight lantern 14.35 m). Century-old Midwest town library of one soaring 6.40 m "
        "storey in golden-buff brick over a raised 1.80 m rusticated Indiana-limestone basement with "
        "half-windows, tall arched reading-room windows, 4-column classical limestone portico with "
        "blank frieze (`sign_panel`), 10 walkable stone front steps with bronze globe lamps, open "
        "2.60 x 3.20 m entrance, and walkable oak reading room with central circulation desk, four "
        "reading tables with green banker's lamps, and five walkable bookstack aisles. Front faces +Z; "
        "zero on ground. Solid collider: `solid-colonly`."
    )
    parts = [b.seen, b.solid]
    record = oc.export("oxgate_library", parts, notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("oxgate_library", record["size_m"], shots=(("front", 30, 18), ("back", 210, 18)), middle=bl((0, 6.8, 0.0)))


if __name__ == "__main__":
    build()
