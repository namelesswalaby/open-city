"""Oxgate University: Main Campus Library (`oxgate_campus_library`, 72.00 x 78.00 m, three storeys).

Built to the exact 72.00 x 78.00 m `library` rectangle in `tools/plan_oxgate_university.py`
(x = -7036..-6964, z = 7664..7742; Elm campus walk to South +Z, Station Street to North -Z,
Seventh walk & Quad to West -X, Eighth walk to East +X).

Features:
  * Distinct from the small town Carnegie `oxgate_library` (30 x 35 m) and the red-brick Student
    Union: monumental three-storey Indiana-limestone collegiate research library (parapet 16.40 m,
    raised central clerestory roof monitor 19.40 m) with a recessed 6-column classical colonnade
    on the South front (+Z) and tall vertical bronze-framed stack windows on all four elevations.
  * Exact wall footprint: 72.00 x 78.00 m (all entry steps recessed strictly inside footprint).
  * Blank carved limestone `sign_panel` tablets (18.00 x 1.15 m on South Elm-walk entablature,
    11.00 x 0.90 m on West Quad entrance).
  * Walk-aligned open entrances with 3 broad recessed limestone steps (0.54 m):
    - South (+Z, Elm walk): recessed 6-column loggia with open 3.60 x 3.00 m main doors.
    - West (-X, Seventh walk / Quad): open 2.80 x 2.65 m double doors.
    - North (-Z, Station Street): open 2.40 x 2.50 m rear/book-return doors.
  * Walkable ground-floor Circulation Foyer & Grand Reference Reading Room: sweeping oak checkout
    desk, card catalog cabinets, 8 long oak reading tables with green banker's lamps, perimeter
    floor-to-ceiling oak bookshelves, and wide 6+ m central aisles. Upper two storeys are clean
    closed shells.

Front faces +Z (Elm walk); zero on ground at centre. Solid collider: `solid-colonly`.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "limestone": "#d9d2c3",       # Primary monumental Indiana limestone ashlar
    "limestone_dark": "#b8b09e",  # Rusticated basement & recessed shadow reveals
    "limestone_light": "#e8e2d5", # Columns, cornice & carved window surrounds
    "bronze": "#3b352c",          # Dark bronze vertical curtain-window mullions & grilles
    "sign_panel": "#efe9dc",      # Blank carved limestone entablature frieze
    "glass": "#21323d",
    "terrazzo": "#e0d9cb",        # Polished travertine/terrazzo library floor
    "oak": "#69452a",             # Grand checkout desk, reading tables & tall bookshelves
    "oak_dark": "#4e311d",
    "book_red": "#873930",
    "book_blue": "#2f4e6b",
    "book_green": "#365e44",
    "lamp_green": "#2b6e49",      # Classic green glass library table lamps
    "plaster": "#f0ebe0",
    "door": "#423226",
    "roof": "#46494c",
    "copper": "#4e8770",          # Verdigris clerestory roof cap
    "lamp_warm": "#fff1cc",
}

WX, WZ = 72.00, 78.00             # Exact 72.00 x 78.00 m `library` rectangle
W, E = -WX / 2.0, WX / 2.0        # -36.00 .. +36.00
N, S = -WZ / 2.0, WZ / 2.0        # -39.00 .. +39.00
T = 0.46
FLOOR_Y = 0.54                    # 3 broad 18 cm limestone steps recessed strictly inside footprint
F2_Y = 6.20                       # Tall 5.66 m ground-floor reading hall ceiling
PARAPET_Y = 16.40                 # 3 full storeys + carved classical attic parapet
MONITOR_Y = 19.40                 # Raised central reading-room roof clerestory


def _reading_table(b, m, cx, cz):
    """Long 6-seat oak library reading table with green glass reading lamps & chairs."""
    b.box((cx, FLOOR_Y + 0.76, cz), (4.60, 0.08, 1.35), m["oak"], solid=True)
    for ox in (-1.75, 1.75):
        b.box((cx + ox, FLOOR_Y + 0.38, cz), (0.16, 0.72, 1.00), m["oak_dark"], solid=True)
    for ox in (-1.20, 1.20):
        b.box((cx + ox, FLOOR_Y + 1.00, cz), (0.28, 0.40, 0.22), m["lamp_green"])
    for sz in (-0.95, 0.95):
        for ox in (-1.45, 0.0, 1.45):
            b.box((cx + ox, FLOOR_Y + 0.44, cz + sz), (0.48, 0.80, 0.46), m["oak_dark"], solid=True)


def _bookcase(b, m, cx, cz, axis="z", length=6.40):
    """Tall 2.40 m oak library bookstack filled with alternating book bands."""
    sx, sz = (0.58, length) if axis == "z" else (length, 0.58)
    b.box((cx, FLOOR_Y + 1.20, cz), (sx, 2.40, sz), m["oak"], solid=True)
    palette = ("book_red", "book_blue", "book_green")
    for k, ry in enumerate((0.46, 1.04, 1.62, 2.12)):
        bx, bz = (sx + 0.04, length - 0.30) if axis == "z" else (length - 0.30, sz + 0.04)
        b.box((cx, FLOOR_Y + ry, cz), (bx, 0.30, bz), m[palette[k % 3]])


def _tall_window_x(b, m, x, z_face, sgn):
    """Three-storey vertical bronze-and-glass library bay."""
    b.box((x, 8.20, z_face + sgn * 0.02), (2.40, 12.60, 0.08), m["glass"])
    for sp_y in (6.15, 10.55):
        b.box((x, sp_y, z_face + sgn * 0.05), (2.46, 0.78, 0.12), m["bronze"])
    b.box((x, 8.20, z_face + sgn * 0.05), (0.08, 12.60, 0.08), m["bronze"])
    b.box((x, 1.82, z_face + sgn * 0.08), (2.68, 0.18, 0.18), m["limestone_light"])
    b.box((x, 14.62, z_face + sgn * 0.08), (2.74, 0.24, 0.18), m["limestone_light"])


def _tall_window_z(b, m, z, x_face, sgn):
    b.box((x_face + sgn * 0.02, 8.20, z), (0.08, 12.60, 2.40), m["glass"])
    for sp_y in (6.15, 10.55):
        b.box((x_face + sgn * 0.05, sp_y, z), (0.12, 0.78, 2.46), m["bronze"])
    b.box((x_face + sgn * 0.05, 8.20, z), (0.08, 12.60, 0.08), m["bronze"])
    b.box((x_face + sgn * 0.08, 1.82, z), (0.18, 0.18, 2.68), m["limestone_light"])
    b.box((x_face + sgn * 0.08, 14.62, z), (0.18, 0.24, 2.74), m["limestone_light"])


def build():
    oc.reset()
    shiny = ("glass", "lamp_warm")
    m = {role: oc.mat(role, c, rough=0.28 if role in shiny else 0.88) for role, c in COLOURS.items()}
    b = Build("oxgate_campus_library")
    b.first = m["limestone"]

    # --- 1. Rusticated Limestone Plinth (-0.45 .. +0.54 m) & Recessed 3-Step Entrances ---
    # Core slab inset 2.40 m from S/N/W edges so 3 broad entry steps stay strictly INSIDE 72 x 78 m!
    b.box((0.0, (FLOOR_Y - 0.45) / 2.0, 0.0), (WX - 4.80, FLOOR_Y + 0.45, WZ - 4.80), m["limestone_dark"], solid=True)
    # Perimeter plinth blocks outside the 3 recessed entry bays (South -10..+10, North -5..+5, West -5..+5)
    for sx in (-1, 1):
        b.box((sx * 23.00, (FLOOR_Y - 0.45) / 2.0, S - 1.20), (26.00, FLOOR_Y + 0.45, 2.40), m["limestone_dark"], solid=True)
        b.box((sx * 20.50, (FLOOR_Y - 0.45) / 2.0, N + 1.20), (31.00, FLOOR_Y + 0.45, 2.40), m["limestone_dark"], solid=True)
    b.box((E - 1.20, (FLOOR_Y - 0.45) / 2.0, 0.0), (2.40, FLOOR_Y + 0.45, WZ - 4.80), m["limestone_dark"], solid=True)
    for sz in (-1, 1):
        b.box((W + 1.20, (FLOOR_Y - 0.45) / 2.0, sz * 20.80), (2.40, FLOOR_Y + 0.45, 31.60), m["limestone_dark"], solid=True)

    # 3 Broad Recessed Limestone Steps (18 cm risers, bottom grounded to -0.45 m) at S (+Z), N (-Z), and W (-X)
    # South Main Colonnade Stairs (width 20.00 m, inset 2.40 m)
    b.box((0.0, (0.18 - 0.45) / 2.0, S - 1.20), (20.00, 0.18 + 0.45, 2.40), m["limestone_light"], solid=True)
    b.box((0.0, 0.27, S - 1.55), (20.00, 0.18, 1.70), m["limestone_light"], solid=True)
    b.box((0.0, 0.45, S - 1.95), (20.00, 0.18, 0.90), m["limestone_light"], solid=True)
    # North Station Street Stairs (width 10.00 m)
    b.box((0.0, (0.18 - 0.45) / 2.0, N + 1.20), (10.00, 0.18 + 0.45, 2.40), m["limestone_light"], solid=True)
    b.box((0.0, 0.27, N + 1.55), (10.00, 0.18, 1.70), m["limestone_light"], solid=True)
    b.box((0.0, 0.45, N + 1.95), (10.00, 0.18, 0.90), m["limestone_light"], solid=True)
    # West Quad Walk Stairs (width 10.00 m)
    b.box((W + 1.20, (0.18 - 0.45) / 2.0, 0.0), (2.40, 0.18 + 0.45, 10.00), m["limestone_light"], solid=True)
    b.box((W + 1.55, 0.27, 0.0), (1.70, 0.18, 10.00), m["limestone_light"], solid=True)
    b.box((W + 1.95, 0.45, 0.0), (0.90, 0.18, 10.00), m["limestone_light"], solid=True)
    # Walkable Terrazzo Floor
    b.box((0.0, FLOOR_Y + 0.012, 0.0), (WX - 4.80, 0.024, WZ - 4.80), m["terrazzo"])

    # --- 2. Monumental Three-Storey Indiana Limestone Walls & Colonnade ---
    # South Main Front (+Z, Elm Walk):
    #   Recessed 20 m wide, 2.40 m deep monumental 6-column classical colonnade (-10..+10, y = 0.18..13.80 m!)
    b.wall("x", S - T / 2.0, W, -10.00, PARAPET_Y, m["limestone"], thick=T, bottom=FLOOR_Y)
    b.wall("x", S - T / 2.0, 10.00, E, PARAPET_Y, m["limestone"], thick=T, bottom=FLOOR_Y)
    # Monumental Entablature & Attic above 6-column colonnade (y = 13.60 .. PARAPET_Y) + BLANK `sign_panel` (18.0 x 1.15 m)
    b.wall("x", S - T / 2.0, -10.00, 10.00, PARAPET_Y, m["limestone"], thick=T, bottom=13.60)
    b.box((0.0, 13.75, S - 1.20), (20.00, 0.34, 2.40), m["limestone_light"], solid=True)
    b.box((0.0, 14.90, S + 0.06), (18.00, 1.15, 0.12), m["sign_panel"])
    # 6 Monumental Full-Height Classical Columns seated squarely on the 0.18 m step!
    for cx in (-8.80, -5.40, -2.40, 2.40, 5.40, 8.80):
        b.box((cx, 6.89, S - 0.56), (0.86, 13.42, 0.86), m["limestone_light"], solid=True)
        b.box((cx, 0.36, S - 0.56), (1.06, 0.36, 1.06), m["limestone"], solid=True)
        b.box((cx, 13.42, S - 0.56), (1.08, 0.36, 1.08), m["limestone"], solid=True)
    # Recessed South Colonnade Wall (z = S - 2.40): OPEN 3.60 x 3.00 m main portal + tall upper reading-hall glass!
    b.wall("x", S - 2.40 - T / 2.0, -10.20, 10.20, 13.80, m["limestone"],
           gaps=[(0.0, 3.60, FLOOR_Y, FLOOR_Y + 3.00), (0.0, 3.60, FLOOR_Y + 3.12, 4.90)],
           thick=T, bottom=FLOOR_Y)
    b.box((0.0, 4.28, S - 2.40 - T / 2.0), (3.60, 1.24, 0.06), m["glass"])
    b.hit((0.0, 4.28, S - 2.40 - T / 2.0), (3.60, 1.24, 0.14))
    for ds in (-1, 1):
        b.box((ds * 1.72, FLOOR_Y + 1.48, S - 2.40 - T - 0.72), (0.08, 2.92, 1.40), m["door"])
    for cs in (-1, 1):
        b.wall("z", cs * (10.00 - T / 2.0), S - 2.40, S - T, 13.80, m["limestone"], thick=T, bottom=FLOOR_Y)
    for wx in (-6.80, 6.80):
        _tall_window_x(b, m, wx, S - 2.40, 1)
    for wx in (-30.5, -24.5, -18.5, -13.5, 13.5, 18.5, 24.5, 30.5):
        _tall_window_x(b, m, wx, S, 1)

    # North Station Street Wall (-Z): recessed 10 m entry bay with OPEN 2.40 x 2.50 m rear double doors
    b.wall("x", N + T / 2.0, W, -5.00, PARAPET_Y, m["limestone"], thick=T, bottom=FLOOR_Y)
    b.wall("x", N + T / 2.0, 5.00, E, PARAPET_Y, m["limestone"], thick=T, bottom=FLOOR_Y)
    b.wall("x", N + T / 2.0, -5.00, 5.00, PARAPET_Y, m["limestone"], thick=T, bottom=5.00)
    b.box((0.0, 5.10, N + 1.20), (10.00, 0.28, 2.40), m["limestone_light"], solid=True)
    for cx in (-4.30, -2.00, 2.00, 4.30):
        b.box((cx, 2.59, N + 0.44), (0.54, 4.82, 0.54), m["limestone_light"], solid=True)
        b.box((cx, 0.32, N + 0.44), (0.68, 0.28, 0.68), m["limestone"], solid=True)
    b.wall("x", N + 2.40 + T / 2.0, -5.20, 5.20, 5.20, m["limestone"],
           gaps=[(0.0, 2.40, FLOOR_Y, FLOOR_Y + 2.50)], thick=T, bottom=FLOOR_Y)
    for ds in (-1, 1):
        b.box((ds * 1.14, FLOOR_Y + 1.22, N + 2.40 + T + 0.55), (0.08, 2.42, 1.06), m["door"])
    for cs in (-1, 1):
        b.wall("z", cs * (5.00 - T / 2.0), N + T, N + 2.40, 5.20, m["limestone"], thick=T, bottom=FLOOR_Y)
    for wx in (-30.5, -24.5, -18.5, -12.5, -7.8, 7.8, 12.5, 18.5, 24.5, 30.5):
        _tall_window_x(b, m, wx, N, -1)

    # West Quad Walk Wall (-X): recessed 10 m limestone portico with OPEN 2.80 x 2.65 m double doors + BLANK `sign_panel`
    b.wall("z", W + T / 2.0, N + T, -5.00, PARAPET_Y, m["limestone"], thick=T, bottom=FLOOR_Y)
    b.wall("z", W + T / 2.0, 5.00, S - T, PARAPET_Y, m["limestone"], thick=T, bottom=FLOOR_Y)
    b.wall("z", W + T / 2.0, -5.00, 5.00, PARAPET_Y, m["limestone"], thick=T, bottom=5.00)
    b.box((W + 1.20, 5.10, 0.0), (2.40, 0.28, 10.00), m["limestone_light"], solid=True)
    b.box((W - 0.06, 5.95, 0.0), (0.12, 0.90, 11.00), m["sign_panel"])
    for cz in (-4.30, -2.00, 2.00, 4.30):
        b.box((W + 0.44, 2.59, cz), (0.54, 4.82, 0.54), m["limestone_light"], solid=True)
        b.box((W + 0.44, 0.32, cz), (0.68, 0.28, 0.68), m["limestone"], solid=True)
    b.wall("z", W + 2.40 + T / 2.0, -5.20, 5.20, 5.20, m["limestone"],
           gaps=[(0.0, 2.80, FLOOR_Y, FLOOR_Y + 2.65)], thick=T, bottom=FLOOR_Y)
    for ds in (-1, 1):
        b.box((W + 2.40 + T + 0.62, FLOOR_Y + 1.30, ds * 1.32), (1.18, 2.58, 0.08), m["door"])
    for cs in (-1, 1):
        b.wall("x", cs * (5.00 - T / 2.0), W + T, W + 2.40, 5.20, m["limestone"], thick=T, bottom=FLOOR_Y)
    for wz in (-33.0, -27.0, -21.0, -15.0, -9.0, 9.0, 15.0, 21.0, 27.0, 33.0):
        _tall_window_z(b, m, wz, W, -1)

    # East Eighth Walk Wall (+X): full rhythmic three-storey vertical library windows
    b.wall("z", E - T / 2.0, N + T, S - T, PARAPET_Y, m["limestone"], thick=T, bottom=FLOOR_Y)
    for wz in (-33.0, -27.0, -21.0, -15.0, -9.0, -3.0, 3.0, 9.0, 15.0, 21.0, 27.0, 33.0):
        _tall_window_z(b, m, wz, E, 1)

    # Classical Limestone Cornice & Raised Clerestory Skylight Monitor
    b.box((0.0, PARAPET_Y + 0.18, S + 0.06), (WX + 0.38, 0.36, 0.38), m["limestone_light"])
    b.box((0.0, PARAPET_Y + 0.18, N - 0.06), (WX + 0.38, 0.36, 0.38), m["limestone_light"])
    for sgn, xf in ((-1, W), (1, E)):
        b.box((xf + sgn * 0.06, PARAPET_Y + 0.18, 0.0), (0.38, 0.36, WZ + 0.38), m["limestone_light"])
    # Second-floor slab (closed upper 2 storeys, tucked cleanly behind recessed 2.40 m porticos!) & roof deck
    b.box((0.0, F2_Y, 0.0), (WX - 5.20, 0.36, WZ - 5.20), m["plaster"], solid=True)
    b.box((0.0, PARAPET_Y - 0.50, 0.0), (WX - 2 * T, 0.34, WZ - 2 * T), m["roof"], solid=True)
    # Raised Central Clerestory Monitor (34 x 42 m, y = 15.90 .. 19.40 m) with copper hipped trim
    b.box((0.0, 17.45, 0.0), (34.00, 3.10, 42.00), m["limestone"], solid=True)
    b.box((0.0, 17.55, 0.0), (34.12, 1.55, 36.00), m["glass"])
    b.box((0.0, 17.55, 0.0), (28.00, 1.55, 42.12), m["glass"])
    b.box((0.0, 19.20, 0.0), (34.80, 0.42, 42.80), m["copper"], solid=True)

    # --- 3. Walkable Ground-Floor Interior: Circulation Foyer & Grand Reference Reading Room ---
    # Closed corner archival stack rooms framing the huge open Reading Room (44 x 52 m walkable core!)
    for sx in (-1, 1):
        for sz in (-1, 1):
            b.wall("z", sx * 22.00, sz * 25.00 if sz > 0 else N + T,
                   S - T if sz > 0 else sz * 25.00, F2_Y, m["plaster"], thick=0.28, bottom=FLOOR_Y)
            b.wall("x", sz * 25.00, sx * 22.00 if sx > 0 else W + T,
                   E - T if sx > 0 else sx * 22.00, F2_Y, m["plaster"], thick=0.28, bottom=FLOOR_Y)

    # Grand Reading Room Limestone Columns
    for cx in (-13.00, 13.00):
        for cz in (-15.00, 0.00, 15.00):
            b.box((cx, (FLOOR_Y + F2_Y) / 2.0, cz), (0.76, F2_Y - FLOOR_Y, 0.76), m["limestone_light"], solid=True)

    # Sweeping Oak Circulation & Checkout Desk offset East of the South entry axis (x = +10.50, z = +21.50 -> 7+ m clear entry!)
    b.box((10.50, FLOOR_Y + 0.54, 21.50), (8.40, 1.08, 1.15), m["oak"], solid=True)
    b.box((10.50, FLOOR_Y + 1.11, 21.50), (8.56, 0.06, 1.28), m["limestone_light"])
    b.box((14.20, FLOOR_Y + 0.54, 18.80), (1.05, 1.08, 4.40), m["oak"], solid=True)
    # Oak Card Catalog Cabinets flanking West of entry foyer (x = -11.50, z = +21.50)
    b.box((-11.50, FLOOR_Y + 0.68, 21.50), (5.40, 1.36, 0.90), m["oak_dark"], solid=True)

    # 8 Long Oak Reference Reading Tables (West & East wings of the Grand Reading Room; 6.4+ m central nave clear!)
    for rx in (-7.20, 7.20):
        for rz in (10.00, 4.00, -4.00, -10.00):
            _reading_table(b, m, rx, rz)

    # Tall Perimeter Oak Bookstacks lined with colorful books along West & East walls of the Reading Room
    for rz in (14.00, 7.00, -7.00, -14.00):
        _bookcase(b, m, -21.30, rz, axis="z", length=5.60)
        _bookcase(b, m, 21.30, rz, axis="z", length=5.60)
    for rx in (-15.00, -8.00, 8.00, 15.00):
        _bookcase(b, m, rx, -24.20, axis="x", length=5.60)

    # Warm overhead reading-hall lighting
    for lx in (-12.0, 0.0, 12.0):
        for lz in (-22.0, -10.0, 0.0, 10.0, 24.0):
            b.box((lx, F2_Y - 0.22, lz), (2.80, 0.08, 2.80), m["lamp_warm"])

    notes = (
        "Oxgate University Main Campus Library (`oxgate_campus_library`, exact 72.00 x 78.00 m "
        "`library` footprint from `tools/plan_oxgate_university.py`; three storeys, parapet 16.40 m, "
        "clerestory monitor 19.40 m). Monumental Indiana-limestone collegiate research library "
        "(distinct from `oxgate_library` and `oxgate_student_union`) with a recessed 6-column "
        "classical colonnade on the South front (+Z), vertical 3-storey bronze-framed stack windows, "
        "and blank carved limestone `sign_panel` tablets (18.00 x 1.15 m South, 11.00 x 0.90 m West). "
        "Three walk-aligned entrances with 3 recessed internal steps (zero exterior projection): "
        "open 3.60 x 3.00 m South (Elm walk), open 2.80 x 2.65 m West (Seventh walk / Quad), and "
        "open 2.40 x 2.50 m North (Station Street). Walkable ground floor features an oak checkout "
        "desk, card catalogs, 8 oak reading tables with green lamps, tall perimeter bookstacks, and "
        "6+ m clear central nave; upper two storeys are closed shells. Front faces +Z; zero on "
        "ground. Solid collider: `solid-colonly`."
    )
    record = oc.export("oxgate_campus_library", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("oxgate_campus_library", record["size_m"], shots=(("front", 32, 18), ("back", 212, 18)), middle=bl((0.0, 9.0, 0.0)))


if __name__ == "__main__":
    build()
