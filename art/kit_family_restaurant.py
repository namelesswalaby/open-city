"""Midwest Kit: gable-roofed sit-down family restaurant (`kit_family_restaurant`).

Built to the exact 14.00 x 20.00 m Crossroads main-drag footprint (`tools/plan_oxgate_crossroads.py`,
Main north & Main south: frontage 14 m along X, depth 20 m along Z; no forecourt/lot).

Features:
  * Exact footprint: 14.00 x 20.00 m (dining shell 14.00 x 18.20 m at z = -10.00 .. +8.20
    plus 1.80 m covered timber front entry porch at z = +8.20 .. +10.00; eaves 3.65 m,
    front-gable shingle roof 6.05 m).
  * Warm Midwest red-tan brick, cream siding gables, timber porch posts, blank front gable
    sign panel (`sign_panel`, 6.60 x 0.78 m), open 1.80 x 2.35 m front double doorway (+Z),
    and wide mullioned dining windows wrapping front, East and West walls.
  * Walkable hardwood-and-carpet dining hall: timber host stand just inside the right side
    of the entrance (3.20+ m clear entry lane), 8 generously spaced dining tables with chairs
    along the East & West windows leaving a 5.40 m clear central route to pass, rear wooden
    bakery/service counter, and open kitchen passage to a 1.15 x 2.15 m rear exit (-Z).

Front faces +Z; zero on ground at centre. Solid collider: `solid-colonly`.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "brick": "#9a503a",           # Warm Midwest supper-house brick
    "siding": "#ebe4d4",          # Cream gable-end clapboard panels
    "timber": "#543824",          # Dark oak porch posts, gable brackets & host stand
    "green": "#2b523e",           # Classic family-restaurant hunter-green trim & upholstery
    "roof": "#46423f",            # Dark weathered shingle front-gable roof
    "sign_panel": "#f5f0e2",      # Blank sign panel across front porch frieze
    "glass": "#253742",
    "trim": "#f2eee4",            # Crisp white window mullions & cornice fascia
    "concrete": "#929089",
    "wood_floor": "#a67d54",      # Warm hardwood dining hall floor
    "carpet": "#6b473a",          # Cozy dining zone carpet runner
    "plaster": "#efeae0",
    "table": "#7d5336",           # Solid oak dining tables
    "table_cloth": "#eee8dc",
    "chair": "#345946",
    "steel": "#788088",
    "door": "#4c3525",
    "lamp_warm": "#fff1cc",
    "dark": "#1d1f21",
}

WX, WZ = 14.00, 20.00             # Exact 14.00 x 20.00 m Crossroads footprint
W, E = -WX / 2.0, WX / 2.0        # -7.00 .. +7.00
N, S = -WZ / 2.0, WZ / 2.0        # -10.00 .. +10.00
FRONT_Z = 8.20                    # Front wall recessed 1.80 m under front-gable porch (to +10.00)
T = 0.28
FLOOR_Y = 0.08
EAVE_Y = 3.65
RIDGE_Y = 6.05


def _dining_table(b, m, cx, cz):
    """4-seat family restaurant table with crisp cloth top and opposing chairs."""
    b.box((cx, FLOOR_Y + 0.74, cz), (1.35, 0.08, 0.95), m["table"], solid=True)
    b.box((cx, FLOOR_Y + 0.79, cz), (1.28, 0.02, 0.88), m["table_cloth"])
    b.box((cx, FLOOR_Y + 0.37, cz), (0.14, 0.72, 0.14), m["timber"], solid=True)
    for sz in (-0.76, 0.76):
        b.box((cx, FLOOR_Y + 0.44, cz + sz), (0.90, 0.10, 0.44), m["chair"], solid=True)
        b.box((cx, FLOOR_Y + 0.72, cz + sz + (0.18 if sz > 0 else -0.18)), (0.90, 0.56, 0.10), m["chair"], solid=True)


def build():
    oc.reset()
    shiny = ("glass", "lamp_warm")
    m = {role: oc.mat(role, c, rough=0.28 if role in shiny else 0.88) for role, c in COLOURS.items()}
    b = Build("kit_family_restaurant")
    b.first = m["brick"]

    # --- 1. Concrete Foundation (-0.45 .. +0.08 m), Porch Deck & Warm Hardwood Floor ---
    b.box((0.0, (FLOOR_Y - 0.45) / 2.0, 0.0), (WX, FLOOR_Y + 0.45, WZ), m["concrete"], solid=True)
    b.box((0.0, FLOOR_Y + 0.014, (N + FRONT_Z) / 2.0), (WX - 2 * T, 0.028, FRONT_Z - N - 2 * T), m["wood_floor"])
    # Subtle warm central carpet aisle runner guiding straight down the wide 5.4 m center passage
    b.box((0.0, FLOOR_Y + 0.022, 1.00), (2.60, 0.012, 13.00), m["carpet"])

    # --- 2. Outer Brick Walls (y = 0.08 .. 3.65 m) ---
    # South Front Wall (z = +8.20): OPEN 1.80 x 2.35 m central double door + wide mullioned dining windows
    s_gaps = [
        (-4.00, 3.80, 0.85, 2.80),
        (0.00, 1.80, FLOOR_Y, FLOOR_Y + 2.35),
        (0.00, 1.80, FLOOR_Y + 2.45, 2.85),
        (4.00, 3.80, 0.85, 2.80),
    ]
    b.wall("x", FRONT_Z - T / 2.0, W, E, EAVE_Y, m["brick"], gaps=s_gaps, thick=T, bottom=FLOOR_Y)
    for wx in (-4.00, 4.00):
        b.box((wx, 1.825, FRONT_Z - T / 2.0), (3.80, 1.95, 0.05), m["glass"])
        b.hit((wx, 1.825, FRONT_Z - T / 2.0), (3.80, 1.95, 0.12))
        b.box((wx, 0.84, FRONT_Z + 0.02), (3.94, 0.09, 0.14), m["trim"])
        b.box((wx, 2.82, FRONT_Z + 0.02), (3.94, 0.09, 0.14), m["trim"])
        for mx in (-0.95, 0.95):
            b.box((wx + mx, 1.825, FRONT_Z - 0.02), (0.06, 1.95, 0.08), m["trim"])
    b.box((0.0, 2.66, FRONT_Z - T / 2.0), (1.80, 0.36, 0.05), m["glass"])
    b.hit((0.0, 2.66, FRONT_Z - T / 2.0), (1.80, 0.36, 0.12))
    for ds in (-1, 1):
        b.box((ds * 0.85, FLOOR_Y + 1.15, FRONT_Z - T - 0.45), (0.06, 2.28, 0.84), m["door"])

    # West (-7.00) & East (+7.00) Walls: 3 mullioned dining windows each!
    ew_win_zs = (4.60, 1.20, -2.20)
    for sgn, xf in ((-1, W), (1, E)):
        b.wall("z", xf - sgn * (T / 2.0), N, FRONT_Z - T, EAVE_Y, m["brick"],
               gaps=[(z, 2.40, 0.85, 2.80) for z in ew_win_zs], thick=T, bottom=FLOOR_Y)
        for wz in ew_win_zs:
            b.box((xf - sgn * (T / 2.0), 1.825, wz), (0.05, 1.95, 2.40), m["glass"])
            b.hit((xf - sgn * (T / 2.0), 1.825, wz), (0.12, 1.95, 2.40))
            b.box((xf + sgn * 0.02, 0.84, wz), (0.12, 0.09, 2.52), m["trim"])
            b.box((xf + sgn * 0.02, 2.82, wz), (0.12, 0.09, 2.52), m["trim"])

    # North Rear Alley Wall (-10.00): OPEN 1.15 x 2.15 m rear staff door (-4.40) + kitchen exhaust fan
    b.wall("x", N + T / 2.0, W + T, E - T, EAVE_Y, m["brick"],
           gaps=[(-4.40, 1.15, FLOOR_Y, FLOOR_Y + 2.15)], thick=T, bottom=FLOOR_Y)
    b.box((-4.40 - 0.52, FLOOR_Y + 1.05, N + T + 0.50), (0.06, 2.08, 0.94), m["door"])
    b.box((2.80, 2.45, N - 0.06), (1.30, 0.90, 0.14), m["steel"])

    # --- 3. Covered Front Porch Posts, Front-Gable Shingle Roof & Blank Gable Sign Panel ---
    for px in (-6.72, -2.35, 2.35, 6.72):
        b.box((px, (FLOOR_Y + EAVE_Y) / 2.0, S - 0.22), (0.24, EAVE_Y - FLOOR_Y, 0.24), m["timber"], solid=True)
        b.box((px, FLOOR_Y + 0.36, S - 0.22), (0.34, 0.72, 0.34), m["brick"])
    # Porch fascia beam & warm soffit lights
    b.box((0.0, EAVE_Y - 0.02, (FRONT_Z + S) / 2.0), (WX, 0.20, S - FRONT_Z), m["trim"], solid=True)
    b.box((0.0, EAVE_Y - 0.13, FRONT_Z + 0.90), (3.40, 0.04, 0.45), m["lamp_warm"])
    # Front-gable cream siding walls + overhanging pitched shingle roof (ridge along Z!)
    b.gable((0.0, EAVE_Y, 0.0), (WX, WZ), RIDGE_Y - EAVE_Y, m["siding"], ridge="z", ends=m["siding"], solid=True)
    ov_x, ov_z = 0.42, 0.36
    rise = RIDGE_Y - EAVE_Y
    y_tip = EAVE_Y - rise * (ov_x / (WX / 2.0))
    for sgn in (-1, 1):
        x_tip = sgn * (WX / 2.0 + ov_x)
        pts = [(0.0, N - ov_z), (x_tip, N - ov_z), (x_tip, S + ov_z), (0.0, S + ov_z)] if sgn == 1 else \
              [(x_tip, N - ov_z), (0.0, N - ov_z), (0.0, S + ov_z), (x_tip, S + ov_z)]
        tops = [RIDGE_Y + 0.16, y_tip + 0.16, y_tip + 0.16, RIDGE_Y + 0.16] if sgn == 1 else \
               [y_tip + 0.16, RIDGE_Y + 0.16, RIDGE_Y + 0.16, y_tip + 0.16]
        b.slab(pts, y_tip, RIDGE_Y + 0.16, m["roof"], solid=True, bottom_y=[t - 0.16 for t in tops], top_y=tops)
    b.box((0.0, RIDGE_Y + 0.18, 0.0), (0.22, 0.10, WZ + 2 * ov_z + 0.06), m["dark"])
    # Prominent BLANK SIGN PANEL (`sign_panel`, 6.60 x 0.78 m) framed cleanly inside the front gable!
    b.box((0.0, EAVE_Y + 0.48, S + 0.05), (6.60, 0.78, 0.10), m["sign_panel"])
    b.box((0.0, EAVE_Y + 0.04, S + 0.04), (WX - 0.10, 0.14, 0.08), m["green"])
    b.box((0.0, EAVE_Y + 0.91, S + 0.06), (6.80, 0.08, 0.12), m["green"])

    # --- 4. Walkable Dining Hall: Host Stand, 8 Spaced Tables & Wide Clear Central Passage ---
    # Timber Host Stand tucked cleanly right of the open front doors (x = +2.10, z = +6.35 -> 3.2+ m clear!)
    b.box((2.10, FLOOR_Y + 0.58, 6.35), (1.10, 1.16, 0.62), m["timber"], solid=True)
    b.box((2.10, FLOOR_Y + 1.18, 6.35), (1.20, 0.06, 0.70), m["table_cloth"])
    # 8 generously spaced dining tables along West (-4.75) & East (+4.75) -> huge 5.40 m clear center lane!
    for tz in (4.50, 1.50, -1.50, -4.50):
        _dining_table(b, m, -4.75, tz)
        _dining_table(b, m, 4.75, tz)

    # Rear Kitchen Partition Wall (z = -6.60) with OPEN 1.60 m service passage (-4.40) & cashier/pie counter!
    b.wall("x", -6.60, W + T, E - T, EAVE_Y, m["plaster"],
           gaps=[(-4.40, 1.60, FLOOR_Y, FLOOR_Y + 2.30), (1.40, 3.60, 1.10, 2.25)], thick=0.20, bottom=FLOOR_Y)
    b.box((1.40, FLOOR_Y + 0.52, -6.20), (4.20, 1.04, 0.76), m["timber"], solid=True)
    b.box((1.40, FLOOR_Y + 1.06, -6.20), (4.36, 0.06, 0.88), m["table_cloth"])
    # Kitchen stainless prep counter tucked on East side (leaving clear route to rear exit at x = -4.40!)
    b.box((2.20, FLOOR_Y + 0.46, -8.30), (5.80, 0.92, 1.60), m["steel"], solid=True)
    for lz in (-3.00, 1.00, 5.00):
        b.box((0.0, EAVE_Y - 0.06, lz), (2.40, 0.06, 0.55), m["lamp_warm"])

    notes = (
        "Midwest kit gable-roofed sit-down family restaurant (`kit_family_restaurant`, exact 14.00 x "
        "20.00 m Crossroads main-drag footprint repeated 2x in `tools/plan_oxgate_crossroads.py`; "
        "eaves 3.65 m, front-gable roof 6.05 m; no forecourt). Warm brick with 1.80 m covered timber "
        "front entry porch inside footprint, open 1.80 x 2.35 m front double doors (+Z), blank "
        "`sign_panel` (6.60 x 0.78 m) centered inside the front gable, walkable hardwood-and-carpet dining hall "
        "with timber host stand (3.20+ m clear entry lane), 8 spaced dining tables along East/West "
        "windows leaving a 5.40 m unobstructed central passage, rear pie/service counter, and open "
        "1.15 x 2.15 m rear staff door (-Z). Front faces +Z; zero on ground. Solid collider: `solid-colonly`."
    )
    record = oc.export("kit_family_restaurant", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("kit_family_restaurant", record["size_m"], shots=(("front", 32, 16), ("back", 212, 16)), middle=bl((0.0, 2.8, 0.0)))


if __name__ == "__main__":
    build()
