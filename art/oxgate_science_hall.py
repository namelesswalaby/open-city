"""Oxgate University: Science & Natural Philosophy Hall (`oxgate_science_hall`, 72.00 x 78.00 m, three storeys).

Built to the exact 72.00 x 78.00 m `science` rectangle in `tools/plan_oxgate_university.py`
(x = -6936..-6864, z = 7664..7742; Elm campus walk to South +Z, Station Street to North -Z,
Eighth walk to West -X, Ninth walk to East +X).

Features:
  * Exact wall footprint: 72.00 x 78.00 m (three laboratory storeys: tall 5.04 m ground
    demonstration storey, closed 2nd & 3rd lab shell storeys, limestone parapet 15.20 m,
    rooftop fume-hood mechanical penthouse & exhaust stacks to 19.20 m).
  * Mid-century collegiate buff-tan brick & Indiana-limestone spandrels framing long continuous
    horizontal laboratory ribbon windows (24 m strips per wing on every storey with crisp
    aluminum mullions) — instantly recognisable from the street and distinct from Old Main,
    Student Union, and Campus Library.
  * Blank carved limestone `sign_panel` tablets (14.00 x 0.95 m South Elm walk, 10.00 x 0.85 m
    West Eighth walk) and 4 walk-aligned recessed entrances with 2 broad internal steps (open
    3.20 x 2.80 m South, 2.60 x 2.60 m North/West/East; zero exterior step projection).
  * Walkable ground floor: terrazzo Science Atrium with display cases opening into a spacious
    Public Demonstration Hall featuring an 8.4 m black slate-topped lab demonstration bench,
    glass safety shield, sliding twin chalkboards, and 6 stepped seating tiers (18 cm walkable
    risers) divided by a clear 3.40 m central stepped aisle. Upper 2 storeys are closed shells.

Front faces +Z (Elm walk); zero on ground at centre. Solid collider: `solid-colonly`.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "brick": "#a8704f",           # Warm mid-century collegiate buff-terracotta lab brick
    "limestone": "#d9d3c4",       # Indiana limestone continuous spandrel bands & coping
    "limestone_light": "#e8e2d5",
    "aluminum": "#aeb5bc",        # Continuous laboratory ribbon-window mullions & stacks
    "sign_panel": "#f0ebe0",      # Blank limestone entrance tablets
    "glass": "#203340",
    "terrazzo": "#ddd8cc",        # Walkable science atrium terrazzo floor
    "lab_floor": "#666b72",       # Chemical-resistant grey tiled demonstration hall floor
    "slate_top": "#232629",       # Black epoxy/slate chemistry demonstration benchtop
    "oak": "#755132",             # Lab bench cabinetry & lecture desks
    "seat_blue": "#314d69",       # Demonstration hall seating rows
    "chalkboard": "#234232",      # Sliding double laboratory chalkboards
    "brass": "#c29b42",           # Lab demonstration bench fixtures & taps
    "steel": "#6d757e",           # Rooftop fume penthouse louvers & exhaust stacks
    "plaster": "#f0ece2",
    "door": "#3b434b",
    "roof": "#474a4d",
    "lamp_cool": "#eef6ff",
}

WX, WZ = 72.00, 78.00             # Exact 72.00 x 78.00 m `science` rectangle
W, E = -WX / 2.0, WX / 2.0        # -36.00 .. +36.00
N, S = -WZ / 2.0, WZ / 2.0        # -39.00 .. +39.00
T = 0.44
FLOOR_Y = 0.36                    # 2 gentle 18 cm steps recessed strictly inside footprint
F2_Y = 5.40
PARAPET_Y = 15.20


def _ribbon_x(b, m, x0, x1, z_face, sgn, y0, y1):
    """Long continuous horizontal laboratory window ribbon along X with crisp vertical mullions."""
    cx, w, yc, h = (x0 + x1) / 2.0, x1 - x0, (y0 + y1) / 2.0, y1 - y0
    b.box((cx, yc, z_face + sgn * 0.02), (w, h, 0.08), m["glass"])
    b.box((cx, y0 - 0.09, z_face + sgn * 0.07), (w + 0.20, 0.18, 0.16), m["limestone_light"])
    b.box((cx, y1 + 0.09, z_face + sgn * 0.07), (w + 0.20, 0.18, 0.16), m["limestone_light"])
    steps = max(2, int(w // 2.80))
    for k in range(1, steps):
        mx = x0 + w * k / steps
        b.box((mx, yc, z_face + sgn * 0.06), (0.09, h, 0.08), m["aluminum"])


def _ribbon_z(b, m, z0, z1, x_face, sgn, y0, y1):
    """Long continuous horizontal laboratory window ribbon along Z with crisp vertical mullions."""
    cz, w, yc, h = (z0 + z1) / 2.0, z1 - z0, (y0 + y1) / 2.0, y1 - y0
    b.box((x_face + sgn * 0.02, yc, cz), (0.08, h, w), m["glass"])
    b.box((x_face + sgn * 0.07, y0 - 0.09, cz), (0.16, 0.18, w + 0.20), m["limestone_light"])
    b.box((x_face + sgn * 0.07, y1 + 0.09, cz), (0.16, 0.18, w + 0.20), m["limestone_light"])
    steps = max(2, int(w // 2.80))
    for k in range(1, steps):
        mz = z0 + w * k / steps
        b.box((x_face + sgn * 0.06, yc, mz), (0.08, h, 0.09), m["aluminum"])


def build():
    oc.reset()
    shiny = ("glass", "aluminum", "lamp_cool")
    m = {role: oc.mat(role, c, rough=0.26 if role in shiny else 0.88) for role, c in COLOURS.items()}
    b = Build("oxgate_science_hall")
    b.first = m["brick"]

    # --- 1. Limestone Plinth (-0.45 .. +0.36 m) & Recessed 2-Step Walk Entrances ---
    b.box((0.0, (FLOOR_Y - 0.45) / 2.0, 0.0), (WX - 3.60, FLOOR_Y + 0.45, WZ - 3.60), m["limestone"], solid=True)
    for sx in (-1, 1):
        b.box((sx * 21.00, (FLOOR_Y - 0.45) / 2.0, S - 0.90), (30.00, FLOOR_Y + 0.45, 1.80), m["limestone"], solid=True)
        b.box((sx * 21.00, (FLOOR_Y - 0.45) / 2.0, N + 0.90), (30.00, FLOOR_Y + 0.45, 1.80), m["limestone"], solid=True)
    for sgn, xf in ((-1, W), (1, E)):
        for sz in (-1, 1):
            b.box((xf - sgn * 0.90, (FLOOR_Y - 0.45) / 2.0, sz * 21.60), (1.80, FLOOR_Y + 0.45, 31.20), m["limestone"], solid=True)
    for sgn, zf in ((1, S), (-1, N)):
        b.box((0.0, (0.18 - 0.45) / 2.0, zf - sgn * 0.90), (12.00, 0.18 + 0.45, 1.80), m["limestone_light"], solid=True)
        b.box((0.0, 0.27, zf - sgn * 1.40), (12.00, 0.18, 0.80), m["limestone_light"], solid=True)
    for sgn, xf in ((-1, W), (1, E)):
        b.box((xf - sgn * 0.90, (0.18 - 0.45) / 2.0, 0.0), (1.80, 0.18 + 0.45, 12.00), m["limestone_light"], solid=True)
        b.box((xf - sgn * 1.40, 0.27, 0.0), (0.80, 0.18, 12.00), m["limestone_light"], solid=True)
    b.box((0.0, FLOOR_Y + 0.012, 0.0), (WX - 4.00, 0.024, WZ - 4.00), m["terrazzo"])

    # --- 2. Three-Storey Buff-Brick & Limestone Envelope with Long Horizontal Lab Ribbon Windows ---
    # South (+Z, Elm walk) & North (-Z, Station St) Walls
    for sgn, zf, dw in ((1, S, 3.20), (-1, N, 2.60)):
        z_in = zf - sgn * 1.80
        b.wall("x", zf - sgn * (T / 2.0), W, -6.00, PARAPET_Y, m["brick"], thick=T, bottom=FLOOR_Y)
        b.wall("x", zf - sgn * (T / 2.0), 6.00, E, PARAPET_Y, m["brick"], thick=T, bottom=FLOOR_Y)
        b.wall("x", zf - sgn * (T / 2.0), -6.00, 6.00, PARAPET_Y, m["limestone"], thick=T, bottom=4.60)
        b.box((0.0, 4.70, (z_in + zf) / 2.0), (12.00, 0.28, 1.80), m["limestone_light"], solid=True)
        for cx in (-5.40, -2.50, 2.50, 5.40):
            b.box((cx, 2.39, zf - sgn * 0.34), (0.48, 4.42, 0.48), m["limestone_light"], solid=True)
            b.box((cx, 0.27, zf - sgn * 0.34), (0.62, 0.18, 0.62), m["limestone"], solid=True)
        b.wall("x", z_in - sgn * (T / 2.0), -6.20, 6.20, 4.70, m["limestone"],
               gaps=[(0.0, dw, FLOOR_Y, FLOOR_Y + 2.80), (0.0, dw, FLOOR_Y + 2.92, 4.10)],
               thick=T, bottom=FLOOR_Y)
        b.box((0.0, 3.69, z_in - sgn * (T / 2.0)), (dw, 0.82, 0.06), m["glass"])
        b.hit((0.0, 3.69, z_in - sgn * (T / 2.0)), (dw, 0.82, 0.14))
        for ds in (-1, 1):
            b.box((ds * (dw / 2.0 - 0.08), FLOOR_Y + 1.38, z_in - sgn * (T + 0.62)), (0.08, 2.72, 1.18), m["door"])
        for cs in (-1, 1):
            b.wall("z", cs * (6.00 - T / 2.0), min(z_in, zf - sgn * T), max(z_in, zf - sgn * T),
                   4.70, m["limestone"], thick=T, bottom=FLOOR_Y)
        if sgn == 1:
            b.box((0.0, 5.55, zf + 0.06), (14.00, 0.95, 0.12), m["sign_panel"])
        b.box((0.0, 4.54, (z_in + zf) / 2.0), (5.00, 0.06, 0.50), m["lamp_cool"])
        # LONG CONTINUOUS HORIZONTAL RIBBON LAB WINDOWS on all 3 storeys (26 m long per wing!)
        for y0, y1 in ((1.45, 4.05), (6.30, 8.70), (10.70, 13.10)):
            _ribbon_x(b, m, -34.00, -8.00, zf, sgn, y0, y1)
            _ribbon_x(b, m, 8.00, 34.00, zf, sgn, y0, y1)
        for y0, y1 in ((6.60, 8.70), (10.70, 13.10)):
            _ribbon_x(b, m, -4.60, 4.60, zf, sgn, y0, y1)

    # West (-X, Eighth Walk) & East (+X, Ninth Walk) Walls
    for sgn, xf in ((-1, W), (1, E)):
        x_in = xf - sgn * 1.80
        b.wall("z", xf - sgn * (T / 2.0), N + T, -6.00, PARAPET_Y, m["brick"], thick=T, bottom=FLOOR_Y)
        b.wall("z", xf - sgn * (T / 2.0), 6.00, S - T, PARAPET_Y, m["brick"], thick=T, bottom=FLOOR_Y)
        b.wall("z", xf - sgn * (T / 2.0), -6.00, 6.00, PARAPET_Y, m["limestone"], thick=T, bottom=4.60)
        b.box(((x_in + xf) / 2.0, 4.70, 0.0), (1.80, 0.28, 12.00), m["limestone_light"], solid=True)
        for cz in (-5.40, -2.20, 2.20, 5.40):
            b.box((xf - sgn * 0.34, 2.39, cz), (0.48, 4.42, 0.48), m["limestone_light"], solid=True)
            b.box((xf - sgn * 0.34, 0.27, cz), (0.62, 0.18, 0.62), m["limestone"], solid=True)
        b.wall("z", x_in - sgn * (T / 2.0), -6.20, 6.20, 4.70, m["limestone"],
               gaps=[(0.0, 2.60, FLOOR_Y, FLOOR_Y + 2.60)], thick=T, bottom=FLOOR_Y)
        for ds in (-1, 1):
            b.box((x_in - sgn * (T + 0.56), FLOOR_Y + 1.28, ds * 1.22), (1.08, 2.52, 0.08), m["door"])
        for cs in (-1, 1):
            b.wall("x", cs * (6.00 - T / 2.0), min(x_in, xf - sgn * T), max(x_in, xf - sgn * T),
                   4.70, m["limestone"], thick=T, bottom=FLOOR_Y)
        if sgn == -1:
            b.box((xf - 0.06, 5.55, 0.0), (0.12, 0.85, 10.00), m["sign_panel"])
        for y0, y1 in ((1.45, 4.05), (6.30, 8.70), (10.70, 13.10)):
            _ribbon_z(b, m, -36.50, -8.50, xf, sgn, y0, y1)
            _ribbon_z(b, m, 8.50, 36.50, xf, sgn, y0, y1)
        for y0, y1 in ((6.60, 8.70), (10.70, 13.10)):
            _ribbon_z(b, m, -4.60, 4.60, xf, sgn, y0, y1)

    # Continuous Limestone Horizontal Spandrel Stringcourses & Parapet Coping
    for by in (5.20, 9.60, 14.00):
        b.box((0.0, by, S + 0.03), (WX + 0.14, 0.34, 0.14), m["limestone"])
        b.box((0.0, by, N - 0.03), (WX + 0.14, 0.34, 0.14), m["limestone"])
        for sgn, xf in ((-1, W), (1, E)):
            b.box((xf + sgn * 0.03, by, 0.0), (0.14, 0.34, WZ + 0.14), m["limestone"])
    b.box((0.0, PARAPET_Y + 0.12, S - 0.22), (WX + 0.24, 0.24, 0.56), m["limestone_light"])
    b.box((0.0, PARAPET_Y + 0.12, N + 0.22), (WX + 0.24, 0.24, 0.56), m["limestone_light"])
    for xf in (W + 0.22, E - 0.22):
        b.box((xf, PARAPET_Y + 0.12, 0.0), (0.56, 0.24, WZ - 0.90), m["limestone_light"])

    # --- 3. Closed Upper Storeys Slab, Roof Deck & Lab Fume-Hood Rooftop Penthouse ---
    b.box((0.0, F2_Y, 0.0), (WX - 4.00, 0.36, WZ - 4.00), m["plaster"], solid=True)
    b.box((0.0, PARAPET_Y - 0.55, 0.0), (WX - 2 * T, 0.34, WZ - 2 * T), m["roof"], solid=True)
    # Rooftop Mechanical & Fume-Hood Penthouse (26 x 18 m, y = 14.8 .. 17.8 m) + 4 silver exhaust stacks (to 19.2 m)
    b.box((0.0, 16.30, -8.00), (26.00, 3.00, 18.00), m["limestone"], solid=True)
    b.box((0.0, 16.50, 1.05), (18.00, 1.50, 0.14), m["steel"])
    b.box((0.0, 16.50, -17.05), (18.00, 1.50, 0.14), m["steel"])
    for sx in (-9.0, -3.0, 3.0, 9.0):
        b.box((sx, 18.50, -8.00), (1.10, 1.60, 1.10), m["aluminum"], solid=True)

    # --- 4. Walkable Ground-Floor Interior: Science Atrium & Public Demonstration Hall ---
    # Closed corner lab rooms framing wide East-West & North-South concourses + central Public Demo Hall!
    for sx in (-1, 1):
        for sz in (-1, 1):
            b.wall("z", sx * 19.00, sz * 21.00 if sz > 0 else N + T,
                   S - T if sz > 0 else sz * 21.00, F2_Y, m["plaster"], thick=0.28, bottom=FLOOR_Y)
            b.wall("x", sz * 21.00, sx * 19.00 if sx > 0 else W + T,
                   E - T if sx > 0 else sx * 19.00, F2_Y, m["plaster"], thick=0.28, bottom=FLOOR_Y)

    # Science Atrium Display Cases flanking the South entry hall (z = +29.50, leaving 12 m clear entry!)
    for dx in (-9.50, 9.50):
        b.box((dx, FLOOR_Y + 0.55, 29.50), (4.60, 1.10, 1.10), m["oak"], solid=True)
        b.box((dx, FLOOR_Y + 1.48, 29.50), (4.50, 0.78, 1.00), m["glass"])

    # Public Demonstration Hall Floor & Perimeter Enclosure (x = -17.0..+17.0, z = -19.0..+19.0):
    #   Entered cleanly from South Atrium via TWO wide 3.00 m open portals (x = +-10.0, z = +19.0)
    #   AND directly accessible from North, West & East walks!
    b.box((0.0, FLOOR_Y + 0.016, 0.0), (34.00, 0.020, 36.00), m["lab_floor"])
    # Demonstration Front Wall (z = -18.50) with wide twin sliding green chalkboards (14 m) & 2 side doors to North walk
    b.wall("x", -18.50, -18.80, 18.80, F2_Y, m["plaster"],
           gaps=[(-14.00, 2.60, FLOOR_Y, FLOOR_Y + 2.50), (14.00, 2.60, FLOOR_Y, FLOOR_Y + 2.50)],
           thick=0.26, bottom=FLOOR_Y)
    b.box((0.0, FLOOR_Y + 2.25, -18.30), (13.60, 2.10, 0.10), m["chalkboard"])
    b.box((0.0, FLOOR_Y + 1.16, -18.24), (13.80, 0.08, 0.18), m["oak"])
    # Raised Demonstration Platform & 8.40 m Black Slate-Topped Chemistry/Physics Lab Bench (z = -14.20)
    b.box((0.0, FLOOR_Y + 0.09, -14.80), (12.40, 0.18, 4.20), m["oak"], solid=True)
    b.box((0.0, FLOOR_Y + 0.62, -13.90), (8.40, 0.88, 1.15), m["oak"], solid=True)
    b.box((0.0, FLOOR_Y + 1.09, -13.90), (8.60, 0.08, 1.28), m["slate_top"])
    for fx in (-2.80, 0.0, 2.80):
        b.box((fx, FLOOR_Y + 1.32, -13.90), (0.14, 0.38, 0.14), m["brass"])
    b.box((0.0, FLOOR_Y + 1.56, -13.38), (3.40, 0.86, 0.05), m["glass"])  # Clear demonstration splash shield

    # 6 Stepped Public Demonstration Viewing Tiers rising gently Southward from z = -8.40 to +6.00 (+0.18 m/tier)
    # Split by a WIDE 3.40 m CLEAR STEPPED CENTRAL AISLE (x = -1.70..+1.70) + side stairs down to South Atrium!
    for k in range(6):
        tz = -7.20 + k * 2.40
        ty_top = FLOOR_Y + (k + 1) * 0.18
        th = ty_top - FLOOR_Y
        b.box((0.0, FLOOR_Y + th / 2.0, tz), (26.00, th, 2.40), m["lab_floor"], solid=True)
        for sx in (-1, 1):
            cx = sx * 7.10
            b.box((cx, ty_top + 0.72, tz - 0.65), (9.80, 0.08, 0.46), m["oak"], solid=True)
            b.box((cx, ty_top + 0.36, tz - 0.65), (9.60, 0.72, 0.14), m["oak"], solid=True)
            b.box((cx, ty_top + 0.44, tz + 0.30), (9.80, 0.82, 0.62), m["seat_blue"], solid=True)
    # 5 neat descending steps at South back of central aisle (z = +6.15 .. +7.65) connecting seamlessly to South Atrium!
    for s in range(5):
        sz = 6.15 + s * 0.32
        sy_top = FLOOR_Y + (5 - s) * 0.18
        sh = sy_top - FLOOR_Y
        b.box((0.0, FLOOR_Y + sh / 2.0, sz), (3.40, sh, 0.32), m["lab_floor"], solid=True)

    # Crisp cool-white laboratory ceiling light fixtures
    for lx in (-12.0, 0.0, 12.0):
        for lz in (-26.0, -12.0, 0.0, 12.0, 26.0):
            b.box((lx, F2_Y - 0.22, lz), (3.40, 0.08, 1.20), m["lamp_cool"])

    notes = (
        "Oxgate University Science Hall (`oxgate_science_hall`, exact 72.00 x 78.00 m `science` "
        "footprint from `tools/plan_oxgate_university.py`; three storeys, parapet 15.20 m, rooftop "
        "fume penthouse & exhaust stacks 19.20 m). Mid-century collegiate buff brick & Indiana "
        "limestone spandrels framing long 26 m continuous horizontal laboratory ribbon windows on "
        "all three storeys, with blank carved limestone `sign_panel` tablets (14.0 x 0.95 m South, "
        "10.0 x 0.85 m West). Four walk-aligned recessed entrances with 2 internal steps (open "
        "3.20 x 2.80 m South Elm walk, 2.60 x 2.60 m North/West/East). Walkable ground floor "
        "combines a terrazzo Science Atrium with display cases and a central Public Demonstration "
        "Hall featuring an 8.4 m black slate-topped chemistry bench, brass fixtures, twin chalkboards, "
        "and 6 stepped viewing tiers (18 cm risers) split by a clear 3.40 m stepped central aisle; "
        "upper 2 storeys are closed shells. Front faces +Z; zero on ground. Solid collider: `solid-colonly`."
    )
    record = oc.export("oxgate_science_hall", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("oxgate_science_hall", record["size_m"], shots=(("front", 32, 18), ("back", 212, 18)), middle=bl((0.0, 8.5, 0.0)))


if __name__ == "__main__":
    build()
