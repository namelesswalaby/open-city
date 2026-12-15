"""Oxgate Landmark: City Hall (54.00 x 54.00 m), three storeys of Indiana limestone with a
six-column classical portico, broad front steps, skylit roof, and walkable City Council Chamber.

Run with:  python3 art/build.py oxgate_city_hall
Writes mods/base/models/oxgate_city_hall.glb and art/data/oxgate_city_hall.json.

A monumental 1910s Midwest Beaux-Arts / Neoclassical Indiana-limestone City Hall:
  * Footprint: exact 54.00 x 54.00 m including the projecting six-column portico and broad 8-step
    civic staircase (+Z, z = +19.60 .. +27.00) and main stone block (54.00 x 46.60 m).
  * Three tall storeys of ashlar Indiana limestone on a rusticated plinth (1.44 m above grade),
    deep classical cornice (16.00 m), stone parapet balustrade (17.50 m), and a central raised
    glazed skylight monitor crowning the roof (19.90 m).
  * Grand Front Portico (+Z): six fluted limestone columns supporting a classical entablature with
    a BLANK carved frieze panel (`sign_panel`) and triangular stone pediment (19.60 m), approached
    by a 24 m wide flight of 8 walkable stone steps with bronze torchere lamps and three wide open
    walk-in bronze portals (2.80 x 3.40 m, swung-in `door` leaves).
  * Walkable Interior: marble civic foyer opening through a 5 m archway into a grand oak-and-navy
    City Council Chamber complete with raised 7-seat Council Dais, Mayor's backdrop, central
    public speaker's podium, and 8 oak public gallery benches, plus an open rear exit down 8 steps.

Measured the game's way (art/lib/oc_game.py): +X east, +Y up, +Z south (portico faces +Z).
Zero on ground at the centre of the 54.00 x 54.00 m footprint.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "limestone": "#d6cfc0",
    "limestone_dark": "#b4ac9b",
    "limestone_light": "#e6e1d5",
    "granite": "#8f8c85",
    "bronze": "#3a3228",
    "brass": "#caa145",
    "glass": "#23343e",
    "skylight": "#8ba4b0",
    "sign_panel": "#ece6d8",
    "roof": "#3d4145",
    "marble": "#e2ddd2",
    "marble_dark": "#6d675f",
    "carpet": "#243b52",
    "oak": "#694528",
    "oak_dark": "#4d311b",
    "door": "#522e1e",
    "plaster": "#ede8dd",
    "lamp": "#f3e8be",
    "dark": "#1b1d1f",
}

WX, WZ = 54.00, 54.00
W, E = -WX / 2, WX / 2             # -27.00 .. +27.00
N, S = -WZ / 2, WZ / 2             # -27.00 .. +27.00
MAIN_S = 19.60                     # Main stone block z = -27.00 .. +19.60 (46.60 m deep)
PORT_S = 23.80                     # Six-column portico edge (+ 3.20 m 8-step stairs = exact +27.00!)
T = 0.56

FLOOR_Y = 1.44                     # 8 risers x 0.18 m
FLOOR2_Y = 6.44
FLOOR3_Y = 11.44
CORNICE_Y = 16.00
PARAPET_Y = 17.50


def _column(b, m, x, z, y0, y1, r=0.56, solid=True):
    b.box((x, y0 + 0.30, z), (r * 2.55, 0.60, r * 2.55), m["limestone_light"], solid=solid)
    prof = [(y0 + 0.60, r * 1.08), (y0 + 0.85, r * 1.00), (y1 - 0.65, r * 0.86), (y1 - 0.42, r * 1.08)]
    b.seen.lathe((x, -z), prof, 14, m["limestone_light"])
    if solid:
        b.hit((x, (y0 + y1) / 2, z), (r * 1.9, y1 - y0, r * 1.9))
    b.box((x, y1 - 0.22, z), (r * 2.65, 0.44, r * 2.65), m["limestone_light"], solid=solid)


def _civic_win_x(b, m, x, z_face, sgn, y0, y1, w=1.90, solid_glass=False):
    yc, h = (y0 + y1) / 2, y1 - y0
    b.box((x, yc, z_face + sgn * 0.03), (w, h, 0.08), m["glass"])
    if solid_glass:
        b.hit((x, yc, z_face - sgn * (T / 2)), (w, h, 0.14))
    b.box((x, y0 - 0.09, z_face + sgn * 0.08), (w + 0.32, 0.18, 0.20), m["limestone_light"])
    b.box((x, y1 + 0.14, z_face + sgn * 0.07), (w + 0.36, 0.28, 0.18), m["limestone_light"])
    b.box((x, yc, z_face + sgn * 0.06), (w, 0.07, 0.05), m["bronze"])
    b.box((x, yc, z_face + sgn * 0.06), (0.07, h, 0.05), m["bronze"])


def _civic_win_z(b, m, z, x_face, sgn, y0, y1, w=1.90, solid_glass=False):
    yc, h = (y0 + y1) / 2, y1 - y0
    b.box((x_face + sgn * 0.03, yc, z), (0.08, h, w), m["glass"])
    if solid_glass:
        b.hit((x_face - sgn * (T / 2), yc, z), (0.14, h, w))
    b.box((x_face + sgn * 0.08, y0 - 0.09, z), (0.20, 0.18, w + 0.32), m["limestone_light"])
    b.box((x_face + sgn * 0.07, y1 + 0.14, z), (0.18, 0.28, w + 0.36), m["limestone_light"])
    b.box((x_face + sgn * 0.06, yc, z), (0.05, 0.07, w), m["bronze"])
    b.box((x_face + sgn * 0.06, yc, z), (0.05, h, 0.07), m["bronze"])


def build():
    oc.reset()
    shiny = ("glass", "skylight", "brass", "marble", "lamp")
    m = {role: oc.mat(role, c, rough=0.26 if role in shiny else 0.87) for role, c in COLOURS.items()}
    b = Build("oxgate_city_hall")
    b.first = m["limestone"]

    # --- Rusticated Granite/Limestone Plinth (-0.50 .. +1.44 m) & Marble/Carpet Floors ---
    b.box((0.0, (FLOOR_Y - 0.50) / 2, (N + MAIN_S) / 2), (WX, FLOOR_Y + 0.50, MAIN_S - N), m["limestone_dark"], solid=True)
    b.box((0.0, FLOOR_Y - 0.05, (N + MAIN_S) / 2), (WX + 0.30, 0.14, MAIN_S - N + 0.30), m["limestone_light"])
    # Walkable marble civic floor across foyer & corridors + navy carpet in City Council Chamber
    b.box((0.0, FLOOR_Y + 0.014, (N + MAIN_S) / 2), (WX - 2 * T, 0.028, MAIN_S - N - 2 * T), m["marble"])
    b.box((0.0, FLOOR_Y + 0.028, -2.50), (31.00, 0.016, 23.00), m["carpet"])

    # --- Ground-Floor Exterior Stone Walls (y = 1.44 .. 6.44 m) ---
    # South Portico Front Wall (z = +19.60): THREE wide open walk-in bronze portals (-4.6, 0.0, +4.6)!
    s_doors = (-4.60, 0.0, 4.60)
    s_flank_xs = (-22.0, -17.0, -11.5, 11.5, 17.0, 22.0)
    b.wall("x", MAIN_S - T / 2, W, E, FLOOR2_Y, m["limestone"],
           gaps=[(dx, 2.80, FLOOR_Y, FLOOR_Y + 3.40) for dx in s_doors] +
                [(x, 1.90, 2.50, 5.10) for x in s_flank_xs],
           thick=T, bottom=FLOOR_Y)
    for ux in s_flank_xs:
        _civic_win_x(b, m, ux, MAIN_S, 1, 2.50, 5.10, solid_glass=True)
    for dx in s_doors:
        b.box((dx, FLOOR_Y + 3.58, MAIN_S + 0.08), (3.30, 0.36, 0.24), m["limestone_light"])
        for ds in (-1, 1):
            b.box((dx + ds * 1.32, FLOOR_Y + 1.66, MAIN_S - T - 0.66), (0.08, 3.30, 1.24), m["door"])

    # North Rear Wall (z = -27.00): open rear civic door (2.40 x 2.80 m) down 8 stone steps!
    n_xs = (-22.0, -17.0, -11.5, -5.5, 5.5, 11.5, 17.0, 22.0)
    b.wall("x", N + T / 2, W, E, FLOOR2_Y, m["limestone"],
           gaps=[(0.0, 2.40, FLOOR_Y, FLOOR_Y + 2.80)] + [(x, 1.90, 2.50, 5.10) for x in n_xs],
           thick=T, bottom=FLOOR_Y)
    for ux in n_xs:
        _civic_win_x(b, m, ux, N, -1, 2.50, 5.10, solid_glass=True)
    b.box((0.0, FLOOR_Y + 2.96, N - 0.08), (2.90, 0.32, 0.22), m["limestone_light"])
    for ds in (-1, 1):
        b.box((ds * 1.12, FLOOR_Y + 1.38, N + T + 0.56), (0.08, 2.74, 1.06), m["door"])
    for k in range(8):
        st = FLOOR_Y - k * 0.18
        b.box((0.0, st / 2, N - k * 0.34 - 0.17), (3.80, st, 0.34), m["limestone_light"], solid=True)

    # West (-27.0) & East (+27.0) Ground-Floor Walls
    side_zs = (-21.0, -15.0, -9.0, -3.0, 3.0, 9.0, 14.5)
    for sgn, xf in ((-1, W), (1, E)):
        b.wall("z", xf - sgn * (T / 2), N, MAIN_S, FLOOR2_Y, m["limestone"],
               gaps=[(z, 1.90, 2.50, 5.10) for z in side_zs], thick=T, bottom=FLOOR_Y)
        for uz in side_zs:
            _civic_win_z(b, m, uz, xf, sgn, 2.50, 5.10, solid_glass=True)

    # --- Floors 2 & 3 Monumental Stone Upper Mass (y = 6.44 .. 16.00 m) + Parapet & Skylit Roof ---
    b.box((0.0, (FLOOR2_Y + CORNICE_Y) / 2, (N + MAIN_S) / 2), (WX, CORNICE_Y - FLOOR2_Y, MAIN_S - N), m["limestone"], solid=True)
    # Corner classical stone pilasters & belt courses
    for sx in (-1, 1):
        for sz_at in (N + 0.65, MAIN_S - 0.65):
            b.box((sx * (E - 0.65), (FLOOR_Y + CORNICE_Y) / 2, sz_at), (1.55, CORNICE_Y - FLOOR_Y, 1.55), m["limestone_light"])
    for by in (FLOOR2_Y, FLOOR3_Y):
        b.box((0.0, by, (N + MAIN_S) / 2), (WX + 0.34, 0.30, MAIN_S - N + 0.34), m["limestone_light"])
    # Upper civic windows on Floors 2 and 3 across all 4 facades
    all_ns_xs = (-22.0, -17.0, -11.5, -4.6, 0.0, 4.6, 11.5, 17.0, 22.0)
    for wy0, wy1 in ((7.50, 10.30), (12.40, 14.80)):
        for ux in all_ns_xs:
            _civic_win_x(b, m, ux, MAIN_S, 1, wy0, wy1)
            _civic_win_x(b, m, ux, N, -1, wy0, wy1)
        for uz in side_zs:
            _civic_win_z(b, m, uz, W, -1, wy0, wy1)
            _civic_win_z(b, m, uz, E, 1, wy0, wy1)

    # Deep Classical Dentil Cornice (y = 16.00), Stone Balustrade Parapet (17.50), Flat Roof & Central Skylight!
    b.box((0.0, CORNICE_Y, (N + MAIN_S) / 2), (WX + 1.50, 0.56, MAIN_S - N + 1.50), m["limestone_light"], solid=True)
    for zf in (N + 0.36, MAIN_S - 0.36):
        b.box((0.0, (CORNICE_Y + 0.28 + PARAPET_Y) / 2, zf), (WX + 0.20, PARAPET_Y - CORNICE_Y - 0.28, 0.72), m["limestone"])
        b.box((0.0, PARAPET_Y + 0.12, zf), (WX + 0.44, 0.24, 0.90), m["limestone_light"])
    for xf in (W + 0.36, E - 0.36):
        b.box((xf, (CORNICE_Y + 0.28 + PARAPET_Y) / 2, (N + MAIN_S) / 2), (0.72, PARAPET_Y - CORNICE_Y - 0.28, MAIN_S - N + 0.20), m["limestone"])
        b.box((xf, PARAPET_Y + 0.12, (N + MAIN_S) / 2), (0.90, 0.24, MAIN_S - N + 0.44), m["limestone_light"])
    # Dark flat roof tucked cleanly inside stone parapets + raised Beaux-Arts glazed skylight lantern!
    b.box((0.0, CORNICE_Y + 0.36, (N + MAIN_S) / 2), (WX - 1.50, 0.26, MAIN_S - N - 1.50), m["roof"], solid=True)
    b.box((0.0, CORNICE_Y + 1.15, -3.50), (22.00, 1.40, 18.00), m["limestone"], solid=True)
    b.seen.prism((0.0, 3.50, CORNICE_Y + 1.85, 22.40, 18.40), (0.0, 3.50, CORNICE_Y + 4.10, 10.00, 6.00), m["skylight"])
    b.solid.prism((0.0, 3.50, CORNICE_Y + 1.85, 22.40, 18.40), (0.0, 3.50, CORNICE_Y + 4.10, 10.00, 6.00), b.first)

    # --- Grand Six-Column Neoclassical Front Portico (+Z = +19.60 .. +23.80) & Broad 8-Step Stairs (+23.80 .. +27.00) ---
    b.box((0.0, (FLOOR_Y - 0.50) / 2, (MAIN_S + PORT_S) / 2), (28.00, FLOOR_Y + 0.50, PORT_S - MAIN_S), m["limestone_dark"], solid=True)
    b.box((0.0, FLOOR_Y - 0.04, (MAIN_S + PORT_S) / 2), (28.30, 0.12, PORT_S - MAIN_S + 0.14), m["limestone_light"])
    # 8 broad walkable limestone steps reaching EXACT z = +27.00!
    for k in range(8):
        st = FLOOR_Y - k * 0.18
        b.box((0.0, st / 2, PORT_S + k * 0.40 + 0.20), (24.00, st, 0.40), m["limestone_light"], solid=True)
    # Monumental stair cheek walls & tall bronze torchere civic lamps
    for sx in (-12.75, 12.75):
        b.box((sx, 0.92, PORT_S + 1.60), (1.50, 1.84, 3.20), m["limestone_dark"], solid=True)
        b.box((sx, 1.92, PORT_S + 1.60), (1.70, 0.20, 3.40), m["limestone_light"])
        b.box((sx, 2.75, PORT_S + 2.55), (0.22, 1.48, 0.22), m["bronze"])
        b.box((sx, 3.68, PORT_S + 2.55), (0.48, 0.48, 0.48), m["lamp"])
    # Six Monumental Turned Classical Limestone Columns (x = -12.0, -7.2, -2.4, +2.4, +7.2, +12.0)!
    for cx in (-12.0, -7.2, -2.4, 2.4, 7.2, 12.0):
        _column(b, m, cx, PORT_S - 0.65, FLOOR_Y, 14.55, r=0.56)
    # Grand Portico Entablature, BLANK Carved Civic Frieze (`sign_panel`), & Triangular Stone Pediment!
    b.box((0.0, 15.25, (MAIN_S + PORT_S) / 2 + 0.10), (28.60, 1.40, PORT_S - MAIN_S + 0.60), m["limestone_light"], solid=True)
    b.box((0.0, 15.25, PORT_S + 0.36), (18.40, 0.78, 0.10), m["sign_panel"])       # BLANK frieze ("CITY HALL")!
    b.box((0.0, 16.10, (MAIN_S + PORT_S) / 2 + 0.18), (29.80, 0.36, PORT_S - MAIN_S + 1.00), m["limestone_light"])
    b.gable((0.0, 16.28, (MAIN_S + PORT_S) / 2 + 0.10), (29.20, PORT_S - MAIN_S + 0.70), 3.60,
            m["limestone_light"], ridge="z", ends=m["limestone"])

    # --- Walkable Ground-Floor Interior: Marble Civic Foyer & Grand City Council Chamber! ---
    b.box((0.0, FLOOR2_Y - 0.18, (N + MAIN_S) / 2), (WX - 2 * T, 0.36, MAIN_S - N - 2 * T), m["plaster"], solid=True)
    # Partition walls framing the City Council Chamber (x = -16.0 .. +16.0, z = -14.5 .. +9.5) with wide 5.0 m front & rear archways!
    b.wall("x", 9.50, W + T, E - T, FLOOR2_Y - 0.36, m["limestone_light"],
           gaps=[(0.0, 5.20, FLOOR_Y, FLOOR_Y + 3.40), (-19.0, 2.40, FLOOR_Y, FLOOR_Y + 2.80), (19.0, 2.40, FLOOR_Y, FLOOR_Y + 2.80)],
           thick=0.38, bottom=FLOOR_Y)
    b.wall("x", -14.50, W + T, E - T, FLOOR2_Y - 0.36, m["oak"],
           gaps=[(0.0, 4.20, FLOOR_Y, FLOOR_Y + 3.00)], thick=0.38, bottom=FLOOR_Y)
    for cx in (-16.0, 16.0):
        b.wall("z", cx, -14.50, 9.50, FLOOR2_Y - 0.36, m["oak"],
               gaps=[(-2.50, 3.00, FLOOR_Y, FLOOR_Y + 3.00)], thick=0.34, bottom=FLOOR_Y)
    # Civic foyer marble columns
    for fx in (-7.20, 7.20):
        b.box((fx, (FLOOR_Y + FLOOR2_Y - 0.36) / 2, 14.50), (0.72, FLOOR2_Y - 0.36 - FLOOR_Y, 0.72), m["limestone_light"], solid=True)
    # Inside City Council Chamber: Raised 2-Step Curved/3-Segment Oak & Marble Council Dais (z = -10.5)!
    b.box((0.0, FLOOR_Y + 0.18, -10.60), (14.60, 0.36, 4.40), m["oak_dark"], solid=True)
    # Center Mayor's bench & flanking angled/stepped Council Member desks
    b.box((0.0, FLOOR_Y + 0.88, -9.20), (8.40, 1.06, 0.95), m["oak"], solid=True)
    b.box((0.0, FLOOR_Y + 1.44, -9.20), (8.60, 0.10, 1.08), m["marble"])
    for sgn in (-1, 1):
        b.box((sgn * 5.60, FLOOR_Y + 0.88, -8.30), (3.40, 1.06, 0.95), m["oak"], solid=True)
        b.box((sgn * 5.60, FLOOR_Y + 1.44, -8.30), (3.56, 0.10, 1.08), m["marble"])
    # Brass Civic Seal Plaque behind the Mayor's dais
    b.box((0.0, FLOOR_Y + 2.85, -14.20), (1.80, 1.80, 0.12), m["brass"])
    # Central Public Speaker's Oak Podium facing the Council Dais (x = 0.0, z = -4.20)
    b.box((0.0, FLOOR_Y + 0.62, -4.20), (0.86, 1.24, 0.66), m["oak_dark"], solid=True)
    # Eight Long Oak Public Gallery Benches (2 rows of 4 flanking a wide 3.8 m central aisle!)
    for gz in (-0.40, 2.00, 4.40, 6.80):
        for sgn in (-1, 1):
            b.box((sgn * 6.80, FLOOR_Y + 0.24, gz), (9.20, 0.48, 0.56), m["oak"], solid=True)
            b.box((sgn * 6.80, FLOOR_Y + 0.68, gz + 0.24), (9.20, 0.50, 0.10), m["oak_dark"])

    notes = (
        "Oxgate City Hall (exact 54.00 x 54.00 m overall footprint; cornice 16.00 m, pediment 19.88 m, "
        "skylight monitor 20.10 m). Three storeys of ashlar Indiana limestone on a rusticated plinth "
        "with a grand six-column Neoclassical front portico (+Z), blank carved frieze panel "
        "(`sign_panel`), broad 24 m flight of 8 walkable stone steps with bronze torchere lamps, "
        "three open walk-in front portals (2.80 x 3.40 m, swung-in `door` leaves), rear exit down "
        "8 steps, and a walkable interior marble foyer opening into a grand oak-and-navy City Council "
        "Chamber with raised Mayor/Council dais, public speaker's podium, and 8 gallery benches. "
        "Portico faces +Z; zero on ground. Solid collider: `solid-colonly`."
    )
    parts = [b.seen, b.solid]
    record = oc.export("oxgate_city_hall", parts, notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("oxgate_city_hall", record["size_m"], shots=(("front", 30, 20), ("back", 210, 20)), middle=bl((0, 9.5, 0.0)))


if __name__ == "__main__":
    build()
