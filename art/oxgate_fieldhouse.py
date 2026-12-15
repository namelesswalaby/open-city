"""Oxgate University: Collegiate Fieldhouse (`oxgate_fieldhouse`, 90.00 x 39.00 m, two storeys).

Built to the exact 90.00 x 39.00 m `fieldhouse` rectangle in `tools/plan_oxgate_university.py`
(x = -7150..-7060, z = 7600..7639; Station Street to South +Z, Heating Plant to West -X,
Stadium & Grandstand immediately to East +X).

Features:
  * Exact wall footprint: 90.00 x 39.00 m (two-storey soaring Midwest brick fieldhouse, eave
    10.60 m, faceted steel-truss barrel-vaulted roof rising to 16.80 m along X).
  * Collegiate red brick with Indiana-limestone pilasters, tall mullioned arena clerestory
    windows along North & South, and a prominent blank carved limestone `sign_panel`
    (16.00 x 1.10 m) over the Station Street (+Z) facade.
  * Open, walk-aligned entrances strictly inside the footprint:
    - South (+Z, Station Street): twin open 3.20 x 2.80 m public spectator portals (-6.00, +6.00).
    - East (+X, facing Stadium): open 2.40 x 2.55 m athlete/stadium entrance.
    - North (-Z): open 2.40 x 2.55 m rear exit.
  * Walkable Arena & Changing Room Interior:
    - Clear 64 x 38 m open arena floor centered on a 32 x 18 m maple basketball court with
      crimson key lanes, center circle, cantilevered backboards, and 4-tier North bleachers.
    - Walkable West Changing Room entered via an open 2.20 x 2.45 m Changing Room doorway
      (x = -32.0) fitted with rows of steel athletic lockers and oak benches, plus East
      corridor straight out to the stadium.

Front faces +Z (Station Street); zero on ground at centre. Solid collider: `solid-colonly`.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "brick": "#8c4235",           # Oxgate University collegiate red brick
    "brick_dark": "#6b3127",      # Pilasters & end piers
    "limestone": "#d6cfc0",       # Plinth, portal surround, belt courses & coping
    "limestone_light": "#e6e0d3",
    "roof": "#42464a",            # Dark standing-seam barrel-vaulted fieldhouse roof
    "sign_panel": "#eee8db",      # Blank limestone fieldhouse name frieze
    "glass": "#22333d",
    "steel": "#454c54",           # Exposed interior roof trusses & window mullions
    "concrete": "#8e9092",        # Perimeter concourse & locker-room floor
    "maple": "#d1a872",           # Polished maple hardwood basketball court
    "court_line": "#f2efe6",      # Crisp painted court boundary & center lines
    "crimson": "#8a2b2b",         # Painted basketball key lanes & center circle
    "wood": "#755032",            # Spectator bleachers & locker benches
    "locker": "#3b5268",          # Steel athletic lockers in changing room
    "plaster": "#ece7dc",
    "door": "#4a2e1e",
    "lamp_cool": "#eef5ff",
    "rim": "#c84628",
}

WX, WZ = 90.00, 39.00             # Exact 90.00 x 39.00 m `fieldhouse` rectangle
W, E = -WX / 2.0, WX / 2.0        # -45.00 .. +45.00
N, S = -WZ / 2.0, WZ / 2.0        # -19.50 .. +19.50
T = 0.44
FLOOR_Y = 0.08
EAVE_Y = 10.60
CROWN_Y = 16.80


def _arena_win_x(b, m, x, z_face, sgn, y0=4.60, y1=9.50, w=4.40):
    yc, h = (y0 + y1) / 2.0, y1 - y0
    b.box((x, yc, z_face + sgn * 0.02), (w, h, 0.08), m["glass"])
    b.box((x, y0 - 0.10, z_face + sgn * 0.07), (w + 0.28, 0.18, 0.16), m["limestone_light"])
    b.box((x, y1 + 0.10, z_face + sgn * 0.07), (w + 0.30, 0.20, 0.16), m["limestone_light"])
    for ox in (-w / 3.0, 0.0, w / 3.0):
        b.box((x + ox, yc, z_face + sgn * 0.05), (0.07, h, 0.06), m["steel"])
    b.box((x, yc, z_face + sgn * 0.05), (w, 0.07, 0.06), m["steel"])


def _hoop(b, m, x_base, sgn):
    """Cantilevered basketball stanchion placed outside court baseline (court stays 100% clear!)."""
    # Base post outside baseline at x_base + sgn * 1.40; arm reaches inward to backboard at x_base
    px = x_base + sgn * 1.55
    b.box((px, FLOOR_Y + 1.90, 0.0), (0.28, 3.80, 0.28), m["steel"], solid=True)
    b.box((x_base + sgn * 0.78, FLOOR_Y + 3.65, 0.0), (1.60, 0.20, 0.20), m["steel"])
    b.box((x_base, FLOOR_Y + 3.55, 0.0), (0.08, 1.15, 1.85), m["glass"])
    b.box((x_base - sgn * 0.32, FLOOR_Y + 3.05, 0.0), (0.56, 0.06, 0.56), m["rim"])


def build():
    oc.reset()
    shiny = ("glass", "maple", "lamp_cool")
    m = {role: oc.mat(role, c, rough=0.26 if role in shiny else 0.88) for role, c in COLOURS.items()}
    b = Build("oxgate_fieldhouse")
    b.first = m["brick"]

    # --- 1. Concrete Foundation (-0.45 .. +0.08 m) & Polished Maple Basketball Court ---
    b.box((0.0, (FLOOR_Y - 0.45) / 2.0, 0.0), (WX, FLOOR_Y + 0.45, WZ), m["concrete"], solid=True)
    # Full-size collegiate maple hardwood court (32.0 x 18.0 m centered at z = +1.50, clear of North bleachers!)
    CY = 1.50
    b.box((0.0, FLOOR_Y + 0.012, CY), (34.00, 0.024, 20.00), m["maple"])
    # Crisp painted sidelines, baselines, center line & crimson keys
    b.box((0.0, FLOOR_Y + 0.020, CY + 9.00), (30.40, 0.012, 0.14), m["court_line"])
    b.box((0.0, FLOOR_Y + 0.020, CY - 9.00), (30.40, 0.012, 0.14), m["court_line"])
    b.box((-15.20, FLOOR_Y + 0.020, CY), (0.14, 0.012, 18.14), m["court_line"])
    b.box((15.20, FLOOR_Y + 0.020, CY), (0.14, 0.012, 18.14), m["court_line"])
    b.box((0.0, FLOOR_Y + 0.020, CY), (0.14, 0.012, 18.00), m["court_line"])
    b.box((0.0, FLOOR_Y + 0.019, CY), (3.60, 0.012, 3.60), m["crimson"])
    for sx in (-1, 1):
        b.box((sx * 12.20, FLOOR_Y + 0.019, CY), (6.00, 0.012, 4.40), m["crimson"])
    _hoop(b, m, -15.20, -1)
    _hoop(b, m, 15.20, 1)

    # --- 2. Outer Collegiate Brick Walls (y = 0.08 .. 10.60 m), Pilasters & Clerestory Windows ---
    # South Wall (+Z, Station Street): TWIN OPEN 3.20 x 2.80 m public entrances (-6.00, +6.00) under limestone portico!
    b.wall("x", S - T / 2.0, W, E, EAVE_Y, m["brick"],
           gaps=[(-6.00, 3.20, FLOOR_Y, FLOOR_Y + 2.80), (6.00, 3.20, FLOOR_Y, FLOOR_Y + 2.80)],
           thick=T, bottom=FLOOR_Y)
    for dx in (-6.00, 6.00):
        for ds in (-1, 1):
            b.box((dx + ds * 1.52, FLOOR_Y + 1.38, S - T - 0.62), (0.08, 2.72, 1.18), m["door"])
    # Central Limestone Entry Surround & BLANK `sign_panel` (16.00 x 1.10 m) over Station Street!
    b.box((0.0, 3.65, S + 0.04), (17.60, 0.36, 0.20), m["limestone_light"])
    b.box((0.0, 4.75, S + 0.06), (16.00, 1.10, 0.14), m["sign_panel"])
    for px in (-8.50, 0.00, 8.50):
        b.box((px, 1.90, S + 0.05), (0.76, 3.60, 0.22), m["limestone"])
    for wx in (-37.0, -29.0, -21.0, -13.5, 13.5, 21.0, 29.0, 37.0):
        _arena_win_x(b, m, wx, S, 1)
    _arena_win_x(b, m, -4.5, S, 1, 6.10, 9.50, 6.20)
    _arena_win_x(b, m, 4.5, S, 1, 6.10, 9.50, 6.20)

    # North Wall (-Z): OPEN 2.40 x 2.55 m rear exit (0.00) + rhythmic arena clerestory windows
    b.wall("x", N + T / 2.0, W, E, EAVE_Y, m["brick"],
           gaps=[(0.0, 2.40, FLOOR_Y, FLOOR_Y + 2.55)], thick=T, bottom=FLOOR_Y)
    for ds in (-1, 1):
        b.box((ds * 1.14, FLOOR_Y + 1.25, N + T + 0.52), (0.08, 2.48, 1.00), m["door"])
    for wx in (-37.0, -29.0, -21.0, -13.5, -5.5, 5.5, 13.5, 21.0, 29.0, 37.0):
        _arena_win_x(b, m, wx, N, -1)

    # West (-45.00) & East (+45.00, facing Stadium!) Brick End Walls (OPEN 2.40 x 2.55 m Stadium door on East!)
    b.wall("z", W + T / 2.0, N + T, S - T, EAVE_Y, m["brick"], thick=T, bottom=FLOOR_Y)
    b.wall("z", E - T / 2.0, N + T, S - T, EAVE_Y, m["brick"],
           gaps=[(0.0, 2.40, FLOOR_Y, FLOOR_Y + 2.55)], thick=T, bottom=FLOOR_Y)
    for ds in (-1, 1):
        b.box((E - T - 0.52, FLOOR_Y + 1.25, ds * 1.14), (1.00, 2.48, 0.08), m["door"])
    # Tall multi-bay arched/clerestory window groupings on West & East gable ends
    for sgn, xf in ((-1, W), (1, E)):
        for wz in (-11.0, -4.5, 4.5, 11.0):
            b.box((xf + sgn * 0.02, 7.20, wz), (0.08, 4.40, 3.20), m["glass"])
            b.box((xf + sgn * 0.07, 4.92, wz), (0.16, 0.16, 3.44), m["limestone_light"])
            b.box((xf + sgn * 0.07, 9.48, wz), (0.16, 0.18, 3.44), m["limestone_light"])

    # Rhythmic Vertical Brick Pilasters along South & North + Limestone Eave Cornice
    for px in (-44.5, -33.0, -25.0, -17.2, -9.8, 9.8, 17.2, 25.0, 33.0, 44.5):
        for sgn, zf in ((1, S), (-1, N)):
            b.box((px, EAVE_Y / 2.0, zf + sgn * 0.08), (0.90, EAVE_Y, 0.22), m["brick_dark"])
    b.box((0.0, EAVE_Y + 0.16, S + 0.05), (WX + 0.36, 0.32, 0.36), m["limestone_light"])
    b.box((0.0, EAVE_Y + 0.16, N - 0.05), (WX + 0.36, 0.32, 0.36), m["limestone_light"])

    # --- 3. Iconic Faceted Barrel-Vaulted Fieldhouse Roof (eave 10.60 -> crown 16.80 m!) ---
    # 3-segment arched cross-section along Z (z = -19.5 .. -11.5 .. -4.5 .. +4.5 .. +11.5 .. +19.5)
    # Heights: y(-19.5)=10.60, y(-11.5)=14.40, y(-4.5)=16.40, y(+4.5)=16.40, y(+11.5)=14.40, y(+19.5)=10.60
    prof = [(-19.80, 10.45), (-11.50, 14.45), (-4.50, 16.50), (4.50, 16.50), (11.50, 14.45), (19.80, 10.45)]
    ov_x = 0.45
    for (z0, y0), (z1, y1) in zip(prof, prof[1:]):
        pts = [(W - ov_x, z0), (E + ov_x, z0), (E + ov_x, z1), (W - ov_x, z1)]
        tops = [y0 + 0.28, y0 + 0.28, y1 + 0.28, y1 + 0.28]
        b.slab(pts, min(y0, y1), max(tops), m["roof"], solid=True, bottom_y=[t - 0.28 for t in tops], top_y=tops)
    # Brick arched gable end spandrels sealing West (-45.0) & East (+45.0) 100% flush to barrel vault!
    end_prof = [(-19.50, 10.60), (-11.50, 14.45), (-4.50, 16.50), (4.50, 16.50), (11.50, 14.45), (19.50, 10.60)]
    for x0, x1 in ((W, W + T), (E - T, E)):
        for (z0, y0), (z1, y1) in zip(end_prof, end_prof[1:]):
            pts = [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]
            b.slab(pts, EAVE_Y, max(y0, y1), m["brick"], solid=True,
                   bottom_y=[EAVE_Y, EAVE_Y, EAVE_Y, EAVE_Y], top_y=[y0, y0, y1, y1])
    for sgn, xf in ((-1, W), (1, E)):
        b.box((xf + sgn * 0.02, 12.75, 0.0), (0.08, 2.40, 14.00), m["glass"])
    # Exposed dark-steel interior roof bowstring trusses every 11 m across the arena!
    for tx in (-33.0, -22.0, -11.0, 0.0, 11.0, 22.0, 33.0):
        b.box((tx, EAVE_Y + 0.30, 0.0), (0.36, 0.42, WZ - 1.20), m["steel"])
        b.box((tx, EAVE_Y - 0.15, 0.0), (0.60, 0.14, 18.00), m["lamp_cool"])

    # --- 4. Walkable Arena Bleachers, West Changing Room & East Stadium Corridor ---
    # 4-Tier Wooden Spectator Bleachers along North Wall (x = -26..+26, z = -18.8..-14.6 -> court & aisles clear!)
    for k in range(4):
        bz = -15.00 - k * 0.95
        by_top = FLOOR_Y + (k + 1) * 0.42
        # Split cleanly around North rear exit (x = -3.0..+3.0 completely clear!)
        for sx in (-1, 1):
            b.box((sx * 15.50, FLOOR_Y + (by_top - FLOOR_Y) / 2.0, bz), (22.00, by_top - FLOOR_Y, 0.92), m["wood"], solid=True)

    # West Changing Room Wall (x = -32.00) with clearly framed OPEN 2.20 x 2.45 m Changing Room Entrance (z = 0.0)!
    b.wall("z", -32.00, N + T, S - T, 4.60, m["plaster"],
           gaps=[(0.0, 2.20, FLOOR_Y, FLOOR_Y + 2.45)], thick=0.28, bottom=FLOOR_Y)
    b.box((-38.30, 4.60, 0.0), (12.40, 0.24, WZ - 2 * T), m["plaster"], solid=True)  # Changing-room mezzanine ceiling
    # Inside Walkable West Changing Room (x = -44.5..-32.2): 4 rows of steel athletic lockers & oak changing benches!
    for lz in (-12.00, -5.50, 5.50, 12.00):
        b.box((-38.50, FLOOR_Y + 1.00, lz), (8.20, 2.00, 0.92), m["locker"], solid=True)
        b.box((-38.50, FLOOR_Y + 0.44, lz + (1.45 if lz < 0 else -1.45)), (7.20, 0.10, 0.46), m["wood"], solid=True)

    # East Athletic Equipment & Stadium Tunnel Wall (x = +32.00) with wide OPEN 2.80 x 2.60 m Stadium Passage (z = 0.0)!
    b.wall("z", 32.00, N + T, S - T, 4.60, m["plaster"],
           gaps=[(0.0, 2.80, FLOOR_Y, FLOOR_Y + 2.60)], thick=0.28, bottom=FLOOR_Y)
    b.box((38.30, 4.60, 0.0), (12.40, 0.24, WZ - 2 * T), m["plaster"], solid=True)
    # East Corridor walls guiding cleanly straight out to the East Stadium entrance (+45.00)
    b.wall("x", 3.60, 32.14, E - T, 4.60, m["plaster"], thick=0.24, bottom=FLOOR_Y)
    b.wall("x", -3.60, 32.14, E - T, 4.60, m["plaster"], thick=0.24, bottom=FLOOR_Y)

    notes = (
        "Oxgate University Collegiate Fieldhouse (`oxgate_fieldhouse`, exact 90.00 x 39.00 m "
        "`fieldhouse` footprint from `tools/plan_oxgate_university.py`; two-storey soaring brick "
        "arena, eave 10.60 m, faceted barrel-vaulted steel-truss roof 16.80 m). Collegiate red "
        "brick with limestone pilasters, tall mullioned clerestory windows, and blank carved "
        "limestone `sign_panel` (16.00 x 1.10 m) on the Station Street (+Z) facade. Open entrances: "
        "twin 3.20 x 2.80 m South (Station St) spectator doors, open 2.40 x 2.55 m East (Stadium) "
        "athlete corridor door, and open 2.40 x 2.55 m North exit. Walkable interior features a "
        "clear 64 x 38 m court arena with a 32 x 18 m maple basketball court, cantilevered hoops, "
        "4-tier North wooden bleachers, and an open 2.20 x 2.45 m West Changing Room entrance "
        "opening into a walkable locker room with steel lockers and oak benches. Front faces +Z "
        "(Station St); zero on ground. Solid collider: `solid-colonly`."
    )
    record = oc.export("oxgate_fieldhouse", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("oxgate_fieldhouse", record["size_m"], shots=(("front", 32, 18), ("back", 212, 18)), middle=bl((0.0, 8.0, 0.0)))


if __name__ == "__main__":
    build()
