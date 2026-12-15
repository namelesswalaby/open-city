"""Oxgate Landmark: Federal Post Office (54.00 x 54.00 m), two monumental storeys of limestone
in 1930s Stripped-Classical style with a broad 36 m flight of steps and a long hall of counters inside.

Run with:  python3 art/build.py oxgate_post_office
Writes mods/base/models/oxgate_post_office.glb and art/data/oxgate_post_office.json.

A classic 1930s Midwest PWA Stripped-Classical Federal Post Office & Mail Terminal:
  * Footprint: exact 54.00 x 54.00 m: two-storey front public building (54.00 x 28.00 m) fronted
    by a broad 36 m wide flight of 8 walkable granite steps (+Z, z = +22.50 .. +27.00), paired
    with a single-storey skylit rear mail-sorting wing (50.00 x 21.50 m) and covered mail-truck
    loading docks on the alley side (-Z).
  * Two monumental storeys of pale Indiana limestone on a polished grey-granite base (1.44 m),
    recessed 8-pier fluted square colonnade across the front (+Z), bold BLANK carved federal
    entablature frieze (`sign_panel`), stepped attic parapet (13.00 m), and twin classic blue
    steel curbside drop mailboxes at the foot of the broad steps.
  * Three wide open walk-in bronze portals (+Z, 2.60 x 3.20 m, swung-in `door` leaves) opening
    directly into a 50 m long walkable marble-and-terrazzo Postal Hall of Counters featuring a
    34 m marble service counter with 10 brass teller grilles, flanking walls of brass P.O. boxes,
    and three customer writing desks.

Measured the game's way (art/lib/oc_game.py): +X east, +Y up, +Z south (broad steps face +Z).
Zero on ground at the centre of the 54.00 x 54.00 m footprint.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "limestone": "#ddd8cc",
    "limestone_light": "#ece8de",
    "limestone_dark": "#bab4a6",
    "granite": "#878680",
    "granite_dark": "#5f5e59",
    "bronze": "#3c3329",
    "brass": "#cfa546",
    "glass": "#23343e",
    "skylight": "#8ba4b0",
    "sign_panel": "#f2ede0",
    "roof": "#3d4145",
    "marble": "#e4dfd4",
    "marble_dark": "#575550",
    "mahogany": "#583322",
    "door": "#4c2c1d",
    "plaster": "#efeae0",
    "mailbox": "#244c7a",
    "shutter": "#6c7378",
    "lamp": "#f3e8be",
    "dark": "#1b1d1f",
}

WX, WZ = 54.00, 54.00
W, E = -WX / 2, WX / 2             # -27.00 .. +27.00
N, S = -WZ / 2, WZ / 2             # -27.00 .. +27.00
FRONT_S = 22.50                    # Front facade (+ 4.50 m broad landing & 8 steps = exact +27.00!)
MID_N = -5.50                      # Back of 2-storey public hall block (54 x 28 m)
SORT_W, SORT_E = -25.00, 25.00     # Single-storey rear mail-sorting workroom wing (50 x 21.5 m)
T = 0.50

FLOOR_Y = 1.44                     # 8 risers x 0.18 m
FLOOR2_Y = 6.64
CORNICE_Y = 11.64
PARAPET_Y = 13.00
SORT_ROOF_Y = 6.80


def _po_win_x(b, m, x, z_face, sgn, y0, y1, w=2.10, solid_glass=False):
    yc, h = (y0 + y1) / 2, y1 - y0
    b.box((x, yc, z_face + sgn * 0.03), (w, h, 0.08), m["glass"])
    if solid_glass:
        b.hit((x, yc, z_face - sgn * (T / 2)), (w, h, 0.14))
    b.box((x, y0 - 0.08, z_face + sgn * 0.07), (w + 0.24, 0.16, 0.18), m["limestone_light"])
    b.box((x, y1 + 0.10, z_face + sgn * 0.06), (w + 0.26, 0.20, 0.16), m["limestone_light"])
    for mx in (-w * 0.25, w * 0.25):
        b.box((x + mx, yc, z_face + sgn * 0.06), (0.06, h, 0.05), m["bronze"])
    b.box((x, yc, z_face + sgn * 0.06), (w, 0.07, 0.05), m["bronze"])


def _po_win_z(b, m, z, x_face, sgn, y0, y1, w=2.10, solid_glass=False):
    yc, h = (y0 + y1) / 2, y1 - y0
    b.box((x_face + sgn * 0.03, yc, z), (0.08, h, w), m["glass"])
    if solid_glass:
        b.hit((x_face - sgn * (T / 2), yc, z), (0.14, h, w))
    b.box((x_face + sgn * 0.07, y0 - 0.08, z), (0.18, 0.16, w + 0.24), m["limestone_light"])
    b.box((x_face + sgn * 0.06, y1 + 0.10, z), (0.16, 0.20, w + 0.26), m["limestone_light"])
    for mz in (-w * 0.25, w * 0.25):
        b.box((x_face + sgn * 0.06, yc, z + mz), (0.05, h, 0.06), m["bronze"])
    b.box((x_face + sgn * 0.06, yc, z), (0.05, 0.07, w), m["bronze"])


def build():
    oc.reset()
    shiny = ("glass", "skylight", "brass", "marble", "lamp")
    m = {role: oc.mat(role, c, rough=0.26 if role in shiny else 0.87) for role, c in COLOURS.items()}
    b = Build("oxgate_post_office")
    b.first = m["limestone"]

    # --- Polished Granite Base Plinth (-0.50 .. +1.44 m) & Marble Public Postal Hall Floor ---
    b.box((0.0, (FLOOR_Y - 0.50) / 2, (MID_N + FRONT_S) / 2), (WX, FLOOR_Y + 0.50, FRONT_S - MID_N), m["granite"], solid=True)
    b.box((0.0, (FLOOR_Y - 0.50) / 2, (N + MID_N) / 2), (SORT_E - SORT_W, FLOOR_Y + 0.50, MID_N - N), m["granite"], solid=True)
    b.box((0.0, FLOOR_Y + 0.012, (10.0 + FRONT_S) / 2), (WX - 2 * T, 0.024, FRONT_S - 10.0 - T), m["marble"])
    # Dark marble decorative public hall border band
    b.box((0.0, FLOOR_Y + 0.024, 16.50), (44.00, 0.014, 7.60), m["marble_dark"])
    b.box((0.0, FLOOR_Y + 0.032, 16.50), (42.80, 0.014, 6.40), m["marble"])

    # --- Broad 36 m Wide Flight of 8 Walkable Granite Steps (+Z = +22.50 .. +27.00!) ---
    # Upper terrace landing (z = +22.50 .. +23.80) + 8 broad granite steps (z = +23.80 .. +27.00 exact!)
    b.box((0.0, (FLOOR_Y - 0.50) / 2, 23.15), (38.40, FLOOR_Y + 0.50, 1.30), m["granite"], solid=True)
    b.box((0.0, FLOOR_Y - 0.04, 23.15), (38.70, 0.10, 1.40), m["limestone_light"])
    for k in range(8):
        st = FLOOR_Y - k * 0.18
        b.box((0.0, st / 2, 23.80 + k * 0.40 + 0.20), (36.00, st, 0.40), m["limestone_light"], solid=True)
    # Monumental Stripped-Classical granite cheek walls, bronze lamps & twin blue curbside mailboxes!
    for sx in (-18.90, 18.90):
        b.box((sx, 0.90, 25.40), (1.80, 1.80, 3.20), m["granite_dark"], solid=True)
        b.box((sx, 1.88, 25.40), (1.96, 0.18, 3.36), m["limestone_light"])
        b.box((sx, 2.70, 26.25), (0.22, 1.44, 0.22), m["bronze"])
        b.box((sx, 3.58, 26.25), (0.48, 0.48, 0.48), m["lamp"])
    # Twin iconic blue steel street drop mailboxes beside the east side of the broad front steps
    for mx in (20.90, 22.05):
        b.box((mx, 0.62, 26.10), (0.64, 1.24, 0.64), m["mailbox"], solid=True)
        b.box((mx, 1.32, 26.10), (0.66, 0.22, 0.66), m["mailbox"])
        b.box((mx, 1.02, 26.44), (0.46, 0.16, 0.06), m["bronze"])

    # --- Front Two-Storey Public Hall Facade (+Z = +22.50, y = 1.44 .. 13.00 m) ---
    # Ground-floor wall with THREE wide open walk-in bronze portals (-6.0, 0.0, +6.0) + tall lobby windows
    s_doors = (-6.00, 0.0, 6.00)
    s_wings = (-22.0, -17.0, -11.5, 11.5, 17.0, 22.0)
    b.wall("x", FRONT_S - T / 2, W, E, FLOOR2_Y, m["limestone"],
           gaps=[(dx, 2.60, FLOOR_Y, FLOOR_Y + 3.20) for dx in s_doors] +
                [(x, 2.10, 2.45, 5.45) for x in s_wings],
           thick=T, bottom=FLOOR_Y)
    for ux in s_wings:
        _po_win_x(b, m, ux, FRONT_S, 1, 2.45, 5.45, solid_glass=True)
    for dx in s_doors:
        b.box((dx, FLOOR_Y + 3.38, FRONT_S + 0.08), (3.10, 0.36, 0.22), m["bronze"])
        b.box((dx, FLOOR_Y + 4.15, FRONT_S - T / 2), (2.60, 1.10, 0.06), m["glass"])
        for ds in (-1, 1):
            b.box((dx + ds * 1.22, FLOOR_Y + 1.56, FRONT_S - T - 0.62), (0.08, 3.10, 1.16), m["door"])

    # Side Ground-Floor Walls (West -27.0 & East +27.0, z = -5.5 .. +22.5)
    side_zs = (-1.5, 3.8, 9.2, 14.5, 19.2)
    for sgn, xf in ((-1, W), (1, E)):
        b.wall("z", xf - sgn * (T / 2), MID_N, FRONT_S, FLOOR2_Y, m["limestone"],
               gaps=[(z, 2.10, 2.45, 5.45) for z in side_zs], thick=T, bottom=FLOOR_Y)
        for uz in side_zs:
            _po_win_z(b, m, uz, xf, sgn, 2.45, 5.45, solid_glass=True)

    # Solid Back-of-Hall Wall behind counters (z = +10.0) & Floor-2 Upper Public Block (y = 6.64 .. 11.64)
    b.box((0.0, (FLOOR_Y + FLOOR2_Y) / 2, (MID_N + 10.0) / 2), (WX - 2 * T, FLOOR2_Y - FLOOR_Y, 10.0 - MID_N), m["limestone_dark"], solid=True)
    b.box((0.0, (FLOOR2_Y + CORNICE_Y) / 2, (MID_N + FRONT_S) / 2), (WX, CORNICE_Y - FLOOR2_Y, FRONT_S - MID_N), m["limestone"], solid=True)
    # Stripped-Classical Fluted Square Colonnade Piers rising 2 full storeys across the front (+Z = +22.50)!
    for px in (-14.4, -9.2, -3.0, 3.0, 9.2, 14.4):
        b.box((px, (FLOOR_Y + CORNICE_Y - 0.60) / 2, FRONT_S + 0.36), (1.35, CORNICE_Y - 0.60 - FLOOR_Y, 0.88), m["limestone_light"], solid=True)
    # Floor-2 monumental windows on all 4 faces of the 2-storey front block
    f2_ns_xs = (-22.0, -17.0, -11.8, -6.0, 0.0, 6.0, 11.8, 17.0, 22.0)
    for ux in f2_ns_xs:
        _po_win_x(b, m, ux, FRONT_S, 1, 7.60, 10.45, w=2.10)
        _po_win_x(b, m, ux, MID_N, -1, 7.60, 10.45, w=2.10)
    for uz in side_zs:
        _po_win_z(b, m, uz, W, -1, 7.60, 10.45, w=2.10)
        _po_win_z(b, m, uz, E, 1, 7.60, 10.45, w=2.10)

    # --- Stepped Federal Entablature, BLANK Carved Frieze (`sign_panel`), Parapet & Flat Roof ---
    b.box((0.0, CORNICE_Y - 0.15, (MID_N + FRONT_S) / 2), (WX + 1.10, 0.80, FRONT_S - MID_N + 1.10), m["limestone_light"], solid=True)
    b.box((0.0, CORNICE_Y - 0.10, FRONT_S + 0.58), (26.00, 0.72, 0.10), m["sign_panel"])   # BLANK federal frieze!
    # Stepped perimeter attic parapet (y = 11.64 .. 13.00 m) with dark flat roof tucked cleanly inside
    for zf in (MID_N + 0.34, FRONT_S - 0.34):
        b.box((0.0, (CORNICE_Y + 0.25 + PARAPET_Y) / 2, zf), (WX + 0.10, PARAPET_Y - CORNICE_Y - 0.25, 0.68), m["limestone"])
        b.box((0.0, PARAPET_Y + 0.10, zf), (WX + 0.30, 0.20, 0.84), m["limestone_light"])
    for xf in (W + 0.34, E - 0.34):
        b.box((xf, (CORNICE_Y + 0.25 + PARAPET_Y) / 2, (MID_N + FRONT_S) / 2), (0.68, PARAPET_Y - CORNICE_Y - 0.25, FRONT_S - MID_N), m["limestone"])
        b.box((xf, PARAPET_Y + 0.10, (MID_N + FRONT_S) / 2), (0.84, 0.20, FRONT_S - MID_N + 0.30), m["limestone_light"])
    # Central stepped front federal attic tablet crowning the portico
    b.box((0.0, PARAPET_Y + 0.52, FRONT_S - 0.34), (24.00, 0.90, 0.72), m["limestone_light"], solid=True)
    b.box((0.0, CORNICE_Y + 0.35, (MID_N + FRONT_S) / 2), (WX - 1.40, 0.24, FRONT_S - MID_N - 1.40), m["roof"], solid=True)

    # --- Single-Storey Rear Mail-Sorting Workroom Wing (-Z = -27.00 .. -5.50, 50 x 21.5 m) & Truck Docks ---
    b.box((0.0, (FLOOR_Y + SORT_ROOF_Y) / 2, (N + MID_N) / 2), (SORT_E - SORT_W, SORT_ROOF_Y - FLOOR_Y, MID_N - N), m["limestone"], solid=True)
    b.box((0.0, SORT_ROOF_Y + 0.16, (N + MID_N) / 2), (SORT_E - SORT_W - 1.20, 0.24, MID_N - N - 1.20), m["roof"])
    # Raised postal sorting-floor clerestory skylight monitor
    b.box((0.0, SORT_ROOF_Y + 1.05, -16.20), (30.00, 1.60, 7.60), m["limestone_dark"], solid=True)
    for sgn in (-1, 1):
        b.box((0.0, SORT_ROOF_Y + 1.12, -16.20 + sgn * 3.83), (28.00, 1.05, 0.08), m["skylight"])
    b.gable((0.0, SORT_ROOF_Y + 1.85, -16.20), (30.40, 8.20), 1.30, m["roof"], ridge="x", ends=m["limestone_dark"])
    # Rear Alley Mail-Truck Loading Dock Bays (-Z = -27.00): 4 overhead shutters under cantilevered steel canopy
    b.box((0.0, 5.10, N - 1.40), (34.00, 0.26, 2.80), m["granite_dark"], solid=True)
    for dx in (-12.0, -4.0, 4.0, 12.0):
        b.box((dx, FLOOR_Y + 1.65, N - 0.03), (3.40, 3.30, 0.12), m["shutter"])
        b.box((dx, FLOOR_Y + 3.40, N - 0.06), (3.70, 0.22, 0.18), m["limestone_light"])
    # Side high windows on sorting wing
    for sgn, xf in ((-1, SORT_W), (1, SORT_E)):
        for uz in (-22.0, -16.5, -11.0):
            _po_win_z(b, m, uz, xf, sgn, 3.20, 5.60, w=3.20)

    # --- Walkable Public Postal Hall of Counters Interior (x = -26..+26, z = +10.0..+22.0) ---
    b.box((0.0, FLOOR2_Y - 0.18, (10.0 + FRONT_S) / 2), (WX - 2 * T, 0.36, FRONT_S - 10.0), m["plaster"], solid=True)
    # 34 m long Marble & Mahogany Postal Service Counter along z = +11.60 with 10 Brass Teller Grilles!
    b.box((0.0, FLOOR_Y + 0.56, 11.60), (34.00, 1.12, 1.25), m["marble_dark"], solid=True)
    b.box((0.0, FLOOR_Y + 1.16, 11.60), (34.40, 0.10, 1.44), m["marble"], solid=True)
    # Overhead brass teller grille header & 10 teller window bays along the counter
    b.box((0.0, FLOOR_Y + 2.45, 12.16), (34.00, 0.22, 0.16), m["brass"])
    for k in range(11):
        gx = -17.0 + k * 3.40
        b.box((gx, FLOOR_Y + 1.82, 12.16), (0.14, 1.24, 0.14), m["brass"])
        if k < 10:
            # Subtle brass grille bars framing each service counter window
            b.box((gx + 1.70, FLOOR_Y + 2.24, 12.16), (3.20, 0.08, 0.08), m["brass"])
            b.box((gx + 1.70, FLOOR_Y + 1.75, 12.16), (0.48, 0.65, 0.06), m["bronze"])
    # Walls of gleaming Brass P.O. Boxes lining both the West (-26.0) and East (+26.0) lobby ends!
    for sgn in (-1, 1):
        b.box((sgn * 25.80, FLOOR_Y + 1.25, 15.80), (0.44, 2.50, 9.60), m["mahogany"], solid=True)
        b.box((sgn * 25.56, FLOOR_Y + 1.30, 15.80), (0.06, 1.90, 8.80), m["brass"])
    # Three Free-Standing Marble & Bronze Customer Writing Desks down the center of the public hall!
    for wx in (-10.50, 0.0, 10.50):
        b.box((wx, FLOOR_Y + 0.54, 16.80), (3.40, 1.08, 1.10), m["mahogany"], solid=True)
        b.box((wx, FLOOR_Y + 1.12, 16.80), (3.58, 0.10, 1.24), m["marble"], solid=True)
        b.box((wx, FLOOR_Y + 1.32, 16.80), (2.80, 0.30, 0.14), m["brass"])

    notes = (
        "Oxgate Federal Post Office (exact 54.00 x 54.00 m footprint; two-storey front parapet "
        "13.00 m, front attic crest 13.97 m). 1930s Midwest PWA Stripped-Classical pale Indiana-limestone "
        "building on a granite base with an 8-pier fluted square front colonnade, bold BLANK carved "
        "federal frieze (`sign_panel`), broad 36 m wide flight of 8 walkable granite steps with bronze "
        "lamps and twin blue curbside mailboxes, three open walk-in bronze portals (2.60 x 3.20 m) "
        "opening into a 50 m walkable marble Hall of Counters (34 m counter with 10 brass teller "
        "grilles, flanking brass P.O. box walls, 3 customer writing desks), and a skylit rear sorting "
        "wing with covered mail-truck docks. Front faces +Z; zero on ground. Solid collider: `solid-colonly`."
    )
    parts = [b.seen, b.solid]
    record = oc.export("oxgate_post_office", parts, notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("oxgate_post_office", record["size_m"], shots=(("front", 28, 18), ("back", 208, 18)), middle=bl((0, 7.0, 0.0)))


if __name__ == "__main__":
    build()
