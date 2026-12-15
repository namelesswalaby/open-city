"""Oxgate University: Central Steam & Heating Plant (`oxgate_heating_plant`, 59.00 x 39.00 m, two storeys).

Built to the exact 59.00 x 39.00 m `heating` rectangle in `tools/plan_oxgate_university.py`
(x = -7239..-7180, z = 7600..7639; coal yard immediately to North -Z at 7562..7596 by the second
railroad, Station Street to South +Z).

Features:
  * Exact wall footprint: 59.00 x 39.00 m (soaring two-storey industrial brick boiler & turbine
    hall, parapet 12.60 m, glazed roof monitor 15.80 m, and an integral tapered brick chimney
    stack rising inside the NW corner to 36.00 m with a pale stone band near the crown).
  * Weathered industrial collegiate brick with rhythmic vertical brick pilasters, limestone
    plinth & parapet coping, towering steel-sash multi-pane factory windows (3.8 x 7.4 m), and
    a blank carved limestone `sign_panel` (9.50 x 0.85 m) over the Station Street entrance.
  * Wide open entrances to BOTH the Coal Yard (-Z) and Station Street (+Z):
    - North (-Z, Coal Yard): two open 4.40 x 4.20 m coal-hopper service bays (-12.00, +12.00)
      plus an open 1.80 x 2.40 m engineer door (0.00).
    - South (+Z, Station Street): open 2.40 x 2.60 m main plant doors (0.00) + open 4.20 x
      4.00 m equipment service bay (+18.00).
  * Walkable concrete Boiler & Steam Hall interior: wide 8 m clear central aisle straight from
    Station Street to the Coal Yard, 3 massive coal-fired boilers with steel headers & breeching,
    a green steam-turbine generator on a plinth, and an engineer's control switchboard console.

Front faces +Z (Station Street); Coal Yard faces -Z. Zero on ground at centre. Solid collider:
`solid-colonly`.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "brick": "#803b30",           # Deep weathered industrial university brick
    "brick_dark": "#632d24",      # Pilasters & chimney base
    "limestone": "#cfc8b8",       # Plinth, sills, coping & stack band
    "sign_panel": "#eae4d6",      # Blank limestone plant tablet
    "glass": "#22333d",
    "steel_sash": "#333a42",      # Dark industrial steel factory window mullions
    "concrete": "#848688",        # Heavy industrial turbine-hall floor
    "boiler_iron": "#393e45",     # Cast-iron coal boilers & breeching
    "pipe_cream": "#cfc6b4",      # Insulated overhead steam headers
    "turbine_green": "#2f5c4b",   # Classic machinery-enamel steam turbine
    "panel_grey": "#5b646e",      # Engineer control switchboard cabinet
    "gauge": "#dce4e8",
    "coal": "#1c1e20",            # Coal bunker pile accent inside North hopper bay
    "door": "#3b434b",
    "roof": "#424548",
    "lamp_warm": "#ffefc4",
}

WX, WZ = 59.00, 39.00             # Exact 59.00 x 39.00 m `heating` rectangle
W, E = -WX / 2.0, WX / 2.0        # -29.50 .. +29.50
N, S = -WZ / 2.0, WZ / 2.0        # -19.50 .. +19.50
T = 0.44
FLOOR_Y = 0.06
CEIL_Y = 11.40
PARAPET_Y = 12.60


def _factory_win_x(b, m, x, z_face, sgn, y0=2.40, y1=9.80, w=3.80):
    yc, h = (y0 + y1) / 2.0, y1 - y0
    b.box((x, yc, z_face + sgn * 0.02), (w, h, 0.08), m["glass"])
    b.box((x, y0 - 0.10, z_face + sgn * 0.07), (w + 0.28, 0.18, 0.18), m["limestone"])
    b.box((x, y1 + 0.12, z_face + sgn * 0.07), (w + 0.30, 0.22, 0.18), m["limestone"])
    for ox in (-w / 4.0, 0.0, w / 4.0):
        b.box((x + ox, yc, z_face + sgn * 0.05), (0.07, h, 0.06), m["steel_sash"])
    for gy in (y0 + h * 0.25, y0 + h * 0.50, y0 + h * 0.75):
        b.box((x, gy, z_face + sgn * 0.05), (w, 0.07, 0.06), m["steel_sash"])


def _factory_win_z(b, m, z, x_face, sgn, y0=2.40, y1=9.80, w=3.80):
    yc, h = (y0 + y1) / 2.0, y1 - y0
    b.box((x_face + sgn * 0.02, yc, z), (0.08, h, w), m["glass"])
    b.box((x_face + sgn * 0.07, y0 - 0.10, z), (0.18, 0.18, w + 0.28), m["limestone"])
    b.box((x_face + sgn * 0.07, y1 + 0.12, z), (0.18, 0.22, w + 0.30), m["limestone"])
    for oz in (-w / 4.0, 0.0, w / 4.0):
        b.box((x_face + sgn * 0.05, yc, z + oz), (0.06, h, 0.07), m["steel_sash"])
    for gy in (y0 + h * 0.25, y0 + h * 0.50, y0 + h * 0.75):
        b.box((x_face + sgn * 0.05, gy, z), (0.06, 0.07, w), m["steel_sash"])


def _boiler_unit(b, m, cx, cz):
    """Massive brick-and-iron university coal-fired steam boiler with overhead steam drum."""
    b.box((cx, FLOOR_Y + 2.40, cz), (6.20, 4.80, 7.60), m["boiler_iron"], solid=True)
    b.box((cx, FLOOR_Y + 5.60, cz), (2.40, 1.80, 6.80), m["pipe_cream"], solid=True)
    b.box((cx, FLOOR_Y + 7.60, cz - 1.60), (1.40, 2.60, 1.40), m["steel_sash"])


def build():
    oc.reset()
    shiny = ("glass", "lamp_warm")
    m = {role: oc.mat(role, c, rough=0.28 if role in shiny else 0.88) for role, c in COLOURS.items()}
    b = Build("oxgate_heating_plant")
    b.first = m["brick"]

    # --- 1. Concrete Industrial Floor Slab (-0.45 .. +0.06 m) ---
    b.box((0.0, (FLOOR_Y - 0.45) / 2.0, 0.0), (WX, FLOOR_Y + 0.45, WZ), m["concrete"], solid=True)

    # --- 2. Outer Industrial Brick Walls (y = 0.06 .. 12.60 m), Pilasters & Tall Factory Windows ---
    # South Wall (+Z, Station Street): OPEN 2.40 x 2.60 m plant entry (0.00) + OPEN 4.20 x 4.00 m equipment bay (+18.00)
    b.wall("x", S - T / 2.0, W, E, PARAPET_Y, m["brick"],
           gaps=[(0.0, 2.40, FLOOR_Y, FLOOR_Y + 2.60), (18.00, 4.20, FLOOR_Y, FLOOR_Y + 4.00)],
           thick=T, bottom=FLOOR_Y)
    for ds in (-1, 1):
        b.box((ds * 1.14, FLOOR_Y + 1.28, S - T - 0.54), (0.07, 2.52, 1.02), m["door"])
    # Equipment bay steel header & rolled-up overhead shutter
    b.box((18.00, FLOOR_Y + 4.08, S + 0.04), (4.50, 0.22, 0.14), m["steel_sash"])
    b.box((18.00, FLOOR_Y + 3.80, S - T - 0.18), (4.20, 0.42, 0.30), m["door"])
    # Limestone portal surround & BLANK `sign_panel` (9.50 x 0.85 m) above Station Street entrance
    b.box((0.0, 3.30, S + 0.06), (9.50, 0.85, 0.14), m["sign_panel"])
    b.box((0.0, 2.78, S + 0.04), (3.20, 0.22, 0.16), m["limestone"])
    for wx in (-24.0, -16.5, -9.0, 9.0, 25.0):
        _factory_win_x(b, m, wx, S, 1)
    _factory_win_x(b, m, 0.0, S, 1, 4.60, 9.80, 4.60)
    _factory_win_x(b, m, 18.0, S, 1, 5.20, 9.80, 4.20)

    # North Wall (-Z, Coal Yard facing second railroad!):
    #   TWO OPEN 4.40 x 4.20 m coal-hopper / truck bays (-12.00 & +12.00) + OPEN 1.80 x 2.40 m engineer door (0.00)!
    b.wall("x", N + T / 2.0, W, E, PARAPET_Y, m["brick"],
           gaps=[(-12.00, 4.40, FLOOR_Y, FLOOR_Y + 4.20),
                 (0.00, 1.80, FLOOR_Y, FLOOR_Y + 2.40),
                 (12.00, 4.40, FLOOR_Y, FLOOR_Y + 4.20)],
           thick=T, bottom=FLOOR_Y)
    for bx in (-12.00, 12.00):
        b.box((bx, FLOOR_Y + 4.28, N - 0.04), (4.70, 0.22, 0.14), m["steel_sash"])
        b.box((bx, FLOOR_Y + 4.00, N + T + 0.18), (4.40, 0.42, 0.30), m["door"])
        _factory_win_x(b, m, bx, N, -1, 5.40, 9.80, 4.40)
    for ds in (-1, 1):
        b.box((ds * 0.84, FLOOR_Y + 1.18, N + T + 0.46), (0.06, 2.32, 0.88), m["door"])
    for wx in (-22.5, 22.5):
        _factory_win_x(b, m, wx, N, -1)
    _factory_win_x(b, m, 0.0, N, -1, 4.20, 9.80, 3.60)

    # West (-29.50) & East (+29.50) Brick End Walls with tall industrial windows
    for sgn, xf in ((-1, W), (1, E)):
        b.wall("z", xf - sgn * (T / 2.0), N + T, S - T, PARAPET_Y, m["brick"], thick=T, bottom=FLOOR_Y)
        for wz in (-13.0, -4.5, 4.5, 13.0):
            _factory_win_z(b, m, wz, xf, sgn)

    # Rhythmic Vertical Brick Pilasters along all 4 walls + Limestone Parapet Coping
    for px in (-29.0, -20.2, -12.8, -5.2, 5.2, 13.0, 21.6, 29.0):
        for sgn, zf in ((1, S), (-1, N)):
            if not (sgn == -1 and abs(abs(px) - 12.8) < 1.5):
                b.box((px, PARAPET_Y / 2.0, zf + sgn * 0.08), (0.86, PARAPET_Y, 0.20), m["brick_dark"])
    for pz in (-19.0, -8.8, 0.0, 8.8, 19.0):
        for sgn, xf in ((-1, W), (1, E)):
            b.box((xf + sgn * 0.08, PARAPET_Y / 2.0, pz), (0.20, PARAPET_Y, 0.86), m["brick_dark"])
    # Parapet limestone coping (4 perimeter strips)
    b.box((0.0, PARAPET_Y + 0.12, S - 0.22), (WX + 0.28, 0.24, 0.56), m["limestone"])
    b.box((0.0, PARAPET_Y + 0.12, N + 0.22), (WX + 0.28, 0.24, 0.56), m["limestone"])
    for xf in (W + 0.22, E - 0.22):
        b.box((xf, PARAPET_Y + 0.12, 0.0), (0.56, 0.24, WZ - 0.88), m["limestone"])

    # --- 3. Roof Deck, Glazed Clerestory Monitor & Tapered Brick Smokestack (36.0 m!) ---
    b.box((0.0, CEIL_Y + 0.18, 0.0), (WX - 2 * T, 0.34, WZ - 2 * T), m["roof"], solid=True)
    # Clerestory Boiler-Hall Monitor (42 x 12 m, y = 11.6 .. 15.8 m)
    b.box((0.0, 13.70, 0.0), (42.00, 4.20, 12.00), m["brick"], solid=True)
    b.box((0.0, 13.90, 6.04), (36.00, 2.20, 0.08), m["glass"])
    b.box((0.0, 13.90, -6.04), (36.00, 2.20, 0.08), m["glass"])
    b.box((0.0, 15.88, 0.0), (42.60, 0.28, 12.60), m["limestone"])
    # Iconic Stepped/Tapered Brick Heating-Plant Smokestack (NW corner x = -23.0, z = -13.0, y = 0..36.0 m!)
    sx, sz = -23.00, -13.00
    b.box((sx, 7.00, sz), (5.20, 14.00, 5.20), m["brick_dark"], solid=True)
    b.box((sx, 18.00, sz), (4.40, 8.00, 4.40), m["brick"], solid=True)
    b.box((sx, 25.50, sz), (3.80, 7.00, 3.80), m["brick"], solid=True)
    b.box((sx, 31.00, sz), (3.40, 4.00, 3.40), m["brick"], solid=True)
    b.box((sx, 33.40, sz), (3.56, 1.30, 3.56), m["limestone"])          # Blank pale collar band
    b.box((sx, 35.00, sz), (3.20, 2.00, 3.20), m["brick_dark"], solid=True)
    b.box((sx, 36.15, sz), (3.55, 0.30, 3.55), m["limestone"])

    # --- 4. Walkable Boiler & Steam Turbine Hall Interior ---
    # 3 Massive Coal-Fired Boilers along the North-West & Center-East (keeping central x = -3..+3 & bays clear!)
    _boiler_unit(b, m, -18.50, -3.50)
    _boiler_unit(b, m, -6.50, -7.50)
    _boiler_unit(b, m, 22.50, -7.50)
    # Overhead insulated steam distribution header running East-West at y = 7.40 m (high above floor!)
    b.box((0.0, 7.40, -1.50), (54.00, 0.72, 0.72), m["pipe_cream"])
    # Green Steam-Turbine Generator on a concrete plinth (SW floor, clear of South entry!)
    b.box((-18.50, FLOOR_Y + 0.45, 9.50), (8.20, 0.90, 4.20), m["concrete"], solid=True)
    b.box((-18.50, FLOOR_Y + 1.80, 9.50), (7.40, 1.80, 2.80), m["turbine_green"], solid=True)
    # Engineer Control Switchboard Console tucked West of Station Street entrance (x = -7.8, z = +13.2 -> 6+ m clear!)
    b.box((-7.80, FLOOR_Y + 1.15, 13.20), (5.20, 2.30, 1.05), m["panel_grey"], solid=True)
    b.box((-7.80, FLOOR_Y + 1.55, 12.64), (4.60, 0.85, 0.08), m["gauge"])
    # Low coal chute hopper beside NW coal door (tucked cleanly at x = -16.2, z = -15.2 -> bay clear!)
    b.box((-16.20, FLOOR_Y + 0.80, -15.20), (2.40, 1.60, 3.20), m["coal"], solid=True)

    # High-bay warm industrial ceiling lights
    for lx in (-18.0, 0.0, 18.0):
        for lz in (-10.0, 0.0, 10.0):
            b.box((lx, CEIL_Y - 0.30, lz), (2.20, 0.14, 2.20), m["lamp_warm"])

    notes = (
        "Oxgate University Central Steam & Heating Plant (`oxgate_heating_plant`, exact 59.00 x "
        "39.00 m `heating` footprint from `tools/plan_oxgate_university.py`; two-storey industrial "
        "brick hall, parapet 12.60 m, glazed clerestory monitor 15.80 m, tapered NW brick stack "
        "36.00 m). Weathered collegiate brick with pilasters, limestone coping, tall steel-sash "
        "factory windows, and blank `sign_panel` (9.50 x 0.85 m) above Station Street (+Z). Open "
        "entrances to BOTH Coal Yard (-Z: two 4.40 x 4.20 m coal-hopper bays + 1.80 x 2.40 m "
        "engineer door) and Station Street (+Z: 2.40 x 2.60 m main door + 4.20 x 4.00 m equipment "
        "bay). Walkable concrete boiler & turbine hall with clear 8 m central through-route, 3 "
        "coal-fired boilers with steam headers, green turbine generator, and control switchboard. "
        "Front faces +Z (Station St); Coal Yard faces -Z. Zero on ground. Solid collider: `solid-colonly`."
    )
    record = oc.export("oxgate_heating_plant", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("oxgate_heating_plant", record["size_m"], shots=(("front", 32, 18), ("back", 212, 18)), middle=bl((0.0, 11.0, 0.0)))


if __name__ == "__main__":
    build()
