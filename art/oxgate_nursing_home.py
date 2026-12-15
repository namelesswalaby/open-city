"""Oxgate Medical Campus: Residential Nursing & Care Home (`oxgate_nursing_home`, 72.00 x 46.00 m, two storeys).

Built to the exact 72.00 x 46.00 m `nursing` rectangle east of Sixteenth Street in
`tools/plan_oxgate_crossroads.py` (x = -6036..-5964, z = 7790..7836; clinic parking lot to
North -Z, University Avenue to South +Z; no lot).

Features:
  * Exact footprint: 72.00 x 46.00 m in a warm residential H-plan: two two-storey resident-room
    wings (18.0 x 46.0 m West & East) linked by a bright central Commons & Day Room (36.0 x
    34.0 m) framing sheltered South (University Ave) and North (parking) arrival verandas;
    eaves 7.80 m, pitched weathered-shingle hipped roofs 11.20 m.
  * Distinct domestic Midwest warmth: soft rose-tan brick, cream trim & porch columns, shuttered
    residential windows, level zero-step 4 cm wheelchair thresholds, and blank `sign_panel`
    boards (9.00 x 0.80 m) over both South & North entry verandas.
  * Open 2.60 x 2.50 m level double doors on both South (+Z) and North (-Z) opening straight
    into a bright walkable 35 x 32 m Community Day Room with warm wood floors, brick hearth
    fireplace, upright piano, conversation sofas, 4 card/activity tables, nurse welcome desk,
    and wide 6+ m wheelchair-clear aisles; 2nd storey and resident wings are closed shells.

Front faces +Z (University Ave); zero on ground at centre. Solid collider: `solid-colonly`.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "brick": "#a86b58",           # Warm residential Midwest rose-tan brick
    "siding": "#ece6d8",          # Cream gable & upper residential trim panels
    "trim": "#f4f0e6",            # Crisp painted white porch columns, railings & cornice
    "shutter": "#425c4b",         # Calm sage-green residential shutters
    "roof": "#4f4b47",            # Warm charcoal-brown residential architectural shingles
    "sign_panel": "#f6f2e6",      # Blank porch frieze sign boards
    "glass": "#233642",
    "concrete": "#96948d",
    "wood_floor": "#b48d63",      # Warm residential oak day-room floor
    "carpet": "#6f7d6e",          # Soft sage lounge carpet pads
    "sofa": "#7d5544",            # Comfortable warm-terracotta armchairs & sofas
    "wood": "#6e482c",            # Activity tables, welcome desk, piano & mantel
    "plaster": "#f2ede3",
    "foliage": "#436e48",         # Veranda & day-room greenery planters
    "door": "#523725",
    "lamp_warm": "#fff2cf",
}

WX, WZ = 72.00, 46.00             # Exact 72.00 x 46.00 m `nursing` rectangle
W, E = -WX / 2.0, WX / 2.0        # -36.00 .. +36.00
N, S = -WZ / 2.0, WZ / 2.0        # -23.00 .. +23.00
WING_W, WING_E = -18.00, 18.00    # West wing -36..-18, Central Day Room -18..+18, East wing +18..+36
DAY_N, DAY_S = -17.00, 17.00      # Central Day Room recessed 6.00 m inside N/S wings for sheltered verandas!
T = 0.34
FLOOR_Y = 0.04                    # Level zero-step wheelchair-accessible floor throughout
F2_Y = 4.00
EAVE_Y = 7.80
RIDGE_Y = 11.20


def _res_win_x(b, m, x, z_face, sgn, y0, y1, w=1.70):
    yc, h = (y0 + y1) / 2.0, y1 - y0
    b.box((x, yc, z_face + sgn * 0.02), (w, h, 0.08), m["glass"])
    b.box((x, yc, z_face + sgn * 0.05), (w, 0.06, 0.06), m["trim"])
    b.box((x, yc, z_face + sgn * 0.05), (0.06, h, 0.06), m["trim"])
    b.box((x, y0 - 0.07, z_face + sgn * 0.06), (w + 0.22, 0.12, 0.14), m["trim"])
    for side in (-1, 1):
        b.box((x + side * (w / 2.0 + 0.30), yc, z_face + sgn * 0.04), (0.48, h, 0.06), m["shutter"])


def _res_win_z(b, m, z, x_face, sgn, y0, y1, w=1.70):
    yc, h = (y0 + y1) / 2.0, y1 - y0
    b.box((x_face + sgn * 0.02, yc, z), (0.08, h, w), m["glass"])
    b.box((x_face + sgn * 0.05, yc, z), (0.06, 0.06, w), m["trim"])
    b.box((x_face + sgn * 0.05, yc, z), (0.06, h, 0.06), m["trim"])
    b.box((x_face + sgn * 0.06, y0 - 0.07, z), (0.14, 0.12, w + 0.22), m["trim"])
    for side in (-1, 1):
        b.box((x_face + sgn * 0.04, yc, z + side * (w / 2.0 + 0.30)), (0.06, h, 0.48), m["shutter"])


def _activity_table(b, m, cx, cz):
    """Square card & puzzle activity table with 4 spaced armchairs."""
    b.box((cx, FLOOR_Y + 0.74, cz), (1.45, 0.08, 1.45), m["wood"], solid=True)
    b.box((cx, FLOOR_Y + 0.37, cz), (0.16, 0.72, 0.16), m["wood"], solid=True)
    for ox, oz in ((-1.05, 0.0), (1.05, 0.0), (0.0, -1.05), (0.0, 1.05)):
        b.box((cx + ox, FLOOR_Y + 0.42, cz + oz), (0.66, 0.84, 0.66), m["sofa"], solid=True)


def _hipped_roof(b, m, x0, x1, z0, z1, eave_y, ridge_y, ins=5.20):
    """Clean 4-slope hipped shingle roof slab over [x0..x1] x [z0..z1]."""
    w_t = (x1 - x0) / 2.0 - ins
    l_t = (z1 - z0) / 2.0 - ins
    cx, cz = (x0 + x1) / 2.0, (z0 + z1) / 2.0
    b.slab([(x0, z1), (x1, z1), (cx + w_t, cz + l_t), (cx - w_t, cz + l_t)], eave_y, ridge_y, m["roof"], solid=True,
           bottom_y=[eave_y - 0.12, eave_y - 0.12, ridge_y - 0.22, ridge_y - 0.22],
           top_y=[eave_y + 0.16, eave_y + 0.16, ridge_y, ridge_y])
    b.slab([(cx - w_t, cz - l_t), (cx + w_t, cz - l_t), (x1, z0), (x0, z0)], eave_y, ridge_y, m["roof"], solid=True,
           bottom_y=[ridge_y - 0.22, ridge_y - 0.22, eave_y - 0.12, eave_y - 0.12],
           top_y=[ridge_y, ridge_y, eave_y + 0.16, eave_y + 0.16])
    b.slab([(x1, z1), (x1, z0), (cx + w_t, cz - l_t), (cx + w_t, cz + l_t)], eave_y, ridge_y, m["roof"], solid=True,
           bottom_y=[eave_y - 0.12, eave_y - 0.12, ridge_y - 0.22, ridge_y - 0.22],
           top_y=[eave_y + 0.16, eave_y + 0.16, ridge_y, ridge_y])
    b.slab([(cx - w_t, cz + l_t), (cx - w_t, cz - l_t), (x0, z0), (x0, z1)], eave_y, ridge_y, m["roof"], solid=True,
           bottom_y=[ridge_y - 0.22, ridge_y - 0.22, eave_y - 0.12, eave_y - 0.12],
           top_y=[ridge_y, ridge_y, eave_y + 0.16, eave_y + 0.16])
    b.box((cx, ridge_y - 0.08, cz), (2 * w_t + 0.20, 0.22, 2 * l_t + 0.20), m["roof"], solid=True)


def build():
    oc.reset()
    shiny = ("glass", "lamp_warm")
    m = {role: oc.mat(role, c, rough=0.28 if role in shiny else 0.88) for role, c in COLOURS.items()}
    b = Build("oxgate_nursing_home")
    b.first = m["brick"]

    # --- 1. Level Concrete Foundation (-0.45 .. +0.04 m) & Warm Day-Room Oak Floor ---
    # H-plan foundation + sheltered level arrival veranda pads filling exact 72 x 46 m
    b.box((-27.00, (FLOOR_Y - 0.45) / 2.0, 0.0), (18.00, FLOOR_Y + 0.45, WZ), m["concrete"], solid=True)
    b.box((27.00, (FLOOR_Y - 0.45) / 2.0, 0.0), (18.00, FLOOR_Y + 0.45, WZ), m["concrete"], solid=True)
    b.box((0.0, (FLOOR_Y - 0.45) / 2.0, 0.0), (36.00, FLOOR_Y + 0.45, DAY_S - DAY_N + 7.20), m["concrete"], solid=True)
    b.box((0.0, FLOOR_Y + 0.012, 0.0), (35.40, 0.024, DAY_S - DAY_N - 0.60), m["wood_floor"])

    # --- 2. Flanking Two-Storey Resident Wings (West -36..-18 & East +18..+36, full 46 m depth) ---
    for sx, x0, x1 in ((-1, W, WING_W), (1, WING_E, E)):
        xc = (x0 + x1) / 2.0
        # Outer North/South end walls of wing
        for sgn, zf in ((1, S), (-1, N)):
            b.wall("x", zf - sgn * (T / 2.0), x0, x1, EAVE_Y, m["brick"], thick=T, bottom=FLOOR_Y)
            for ox in (-5.0, 0.0, 5.0):
                _res_win_x(b, m, xc + ox, zf, sgn, 0.95, 3.05)
                _res_win_x(b, m, xc + ox, zf, sgn, 4.65, 6.75)
        # Outer East/West long facade of wing
        xf_out = W if sx < 0 else E
        b.wall("z", xf_out - sx * (T / 2.0), N + T, S - T, EAVE_Y, m["brick"], thick=T, bottom=FLOOR_Y)
        for wz in (-18.0, -12.0, -6.0, 0.0, 6.0, 12.0, 18.0):
            _res_win_z(b, m, wz, xf_out, sx, 0.95, 3.05)
            _res_win_z(b, m, wz, xf_out, sx, 4.65, 6.75)
        # Courtyard-facing inner walls of wing (outside central Day Room, z = -23..-17 and +17..+23)
        xf_in = WING_W if sx < 0 else WING_E
        b.wall("z", xf_in + sx * (T / 2.0), N + T, DAY_N, EAVE_Y, m["brick"], thick=T, bottom=FLOOR_Y)
        b.wall("z", xf_in + sx * (T / 2.0), DAY_S, S - T, EAVE_Y, m["brick"], thick=T, bottom=FLOOR_Y)
        # Dividing walls between Day Room and closed resident-room wings (x = +-18.00) with shut double doors!
        b.wall("z", xf_in + sx * (T / 2.0), DAY_N, DAY_S, EAVE_Y, m["plaster"], thick=T, bottom=FLOOR_Y)
        b.box((xf_in - sx * 0.03, FLOOR_Y + 1.20, 0.0), (0.06, 2.40, 2.00), m["door"])
        # White cornice & hipped shingle roof over each wing
        b.box((xc, EAVE_Y + 0.12, 0.0), (18.50, 0.24, WZ + 0.50), m["trim"])
        _hipped_roof(b, m, x0 - 0.30, x1 + 0.30, N - 0.30, S + 0.30, EAVE_Y + 0.16, RIDGE_Y, ins=5.20)

    # --- 3. Central Commons & Sunlit Day Room Shell (x = -18..+18, z = -17..+17) + Sheltered Verandas ---
    for sgn, zf in ((1, DAY_S), (-1, DAY_N)):
        # Day-Room glazed facade with OPEN 2.60 x 2.50 m level double doors + broad sunlit picture windows!
        b.wall("x", zf - sgn * (T / 2.0), WING_W + T, WING_E - T, EAVE_Y, m["brick"],
               gaps=[(-10.50, 7.60, 0.45, 3.20), (0.0, 2.60, FLOOR_Y, FLOOR_Y + 2.50),
                     (0.0, 2.60, FLOOR_Y + 2.62, 3.30), (10.50, 7.60, 0.45, 3.20)],
               thick=T, bottom=FLOOR_Y)
        for wx in (-10.50, 10.50):
            b.box((wx, 1.825, zf - sgn * (T / 2.0)), (7.60, 2.75, 0.05), m["glass"])
            b.hit((wx, 1.825, zf - sgn * (T / 2.0)), (7.60, 2.75, 0.12))
            for mx in (-2.50, 0.0, 2.50):
                b.box((wx + mx, 1.825, zf + sgn * 0.02), (0.07, 2.75, 0.08), m["trim"])
            b.box((wx, 0.42, zf + sgn * 0.05), (7.76, 0.10, 0.14), m["trim"])
        b.box((0.0, 3.00, zf - sgn * (T / 2.0)), (2.60, 0.64, 0.05), m["glass"])
        b.hit((0.0, 3.00, zf - sgn * (T / 2.0)), (2.60, 0.64, 0.12))
        for ds in (-1, 1):
            b.box((ds * 1.24, FLOOR_Y + 1.22, zf - sgn * (T + 0.56)), (0.06, 2.42, 1.08), m["door"])
        for wx in (-12.5, -7.5, -2.5, 2.5, 7.5, 12.5):
            _res_win_x(b, m, wx, zf, sgn, 4.65, 6.75)

        # Sheltered Residential Arrival Porch Veranda projecting 3.60 m into the courtyard (strictly inside +-23 m!)
        z_porch = zf + sgn * 3.60
        for px in (-6.00, -2.40, 2.40, 6.00):
            b.box((px, (FLOOR_Y + 3.85) / 2.0, z_porch - sgn * 0.24), (0.34, 3.85 - FLOOR_Y, 0.34), m["trim"], solid=True)
            b.box((px, FLOOR_Y + 0.34, z_porch - sgn * 0.24), (0.48, 0.68, 0.48), m["brick"])
        b.box((0.0, 3.92, (zf + z_porch) / 2.0), (13.00, 0.24, 3.60), m["trim"], solid=True)
        b.gable((0.0, 4.04, (zf + z_porch) / 2.0), (13.00, 3.60), 1.65, m["siding"], ridge="z", ends=m["siding"], solid=True)
        b.box((0.0, 4.44, z_porch + sgn * 0.06), (5.20, 0.64, 0.10), m["sign_panel"])  # Blank porch sign tablet
        b.box((0.0, 3.76, (zf + z_porch) / 2.0), (3.40, 0.05, 0.42), m["lamp_warm"])

    # Central Day Room Ceiling Slab (2nd storey closed shell) & Hipped Shingle Roof
    b.box((0.0, F2_Y, 0.0), (35.40, 0.30, DAY_S - DAY_N - 0.60), m["plaster"], solid=True)
    b.box((0.0, EAVE_Y + 0.12, 0.0), (36.20, 0.24, DAY_S - DAY_N + 0.50), m["trim"])
    _hipped_roof(b, m, WING_W - 0.30, WING_E + 0.30, DAY_N - 0.30, DAY_S + 0.30, EAVE_Y + 0.16, RIDGE_Y - 0.30, ins=6.00)

    # --- 4. Walkable Community Day Room Interior (35 x 33 m Open Bright Hall!) ---
    # Brick Fireplace & Wood Mantel on West lounge wall (x = -17.30, z = +7.50, clear of West resident door!)
    b.box((-17.35, (FLOOR_Y + F2_Y) / 2.0, 7.50), (0.95, F2_Y - FLOOR_Y, 3.80), m["brick"], solid=True)
    b.box((-16.75, FLOOR_Y + 1.45, 7.50), (0.32, 0.16, 4.05), m["wood"])
    # Upright Piano tucked neatly against North-West wall (x = -17.15, z = -8.50)
    b.box((-17.15, FLOOR_Y + 0.68, -8.50), (0.72, 1.36, 1.65), m["wood"], solid=True)
    # Cozy Conversation Lounge Groups on West side (-10.5, +-7.5) with soft sage rugs
    for lz in (-7.50, 7.50):
        b.box((-10.20, FLOOR_Y + 0.014, lz), (6.20, 0.014, 5.40), m["carpet"])
        b.box((-10.20, FLOOR_Y + 0.38, lz - 1.65), (2.40, 0.68, 0.92), m["sofa"], solid=True)
        b.box((-10.20, FLOOR_Y + 0.38, lz + 1.65), (2.40, 0.68, 0.92), m["sofa"], solid=True)
        b.box((-10.20, FLOOR_Y + 0.28, lz), (1.45, 0.46, 0.85), m["wood"], solid=True)
    # 4 Square Card & Activity Tables on East side (+8.80, z = -10.5, -4.5, +4.5, +10.5) -> huge 10+ m clear central promenade!
    for tz in (-10.50, -4.50, 4.50, 10.50):
        _activity_table(b, m, 8.80, tz)
    # Nurse's Welcome & Concierge Desk tucked neatly East-center (x = +14.80, z = +6.50, clear of East wing door at 0.0!)
    b.box((14.80, FLOOR_Y + 0.50, 6.50), (1.15, 1.00, 4.20), m["wood"], solid=True)
    b.box((14.80, FLOOR_Y + 1.03, 6.50), (1.28, 0.06, 4.34), m["trim"])
    # Warm Day Room Ceiling Lights
    for lx in (-10.0, 0.0, 10.0):
        for lz in (-10.0, 0.0, 10.0):
            b.box((lx, F2_Y - 0.18, lz), (2.20, 0.06, 2.20), m["lamp_warm"])

    notes = (
        "Oxgate Medical Campus Residential Nursing Home (`oxgate_nursing_home`, exact 72.00 x "
        "46.00 m `nursing` footprint east of Sixteenth Street in `tools/plan_oxgate_crossroads.py`; "
        "two storeys, eaves 7.80 m, hipped shingle roofs 11.20 m; level 4 cm wheelchair floor; no "
        "lot). Warm rose-tan brick & cream trim H-plan with flanking 18 x 46 m resident wings "
        "framing sheltered South (University Ave) and North (parking) arrival verandas with blank "
        "`sign_panel` tablets (5.20 x 0.64 m). Open 2.60 x 2.50 m level double doors on both +Z "
        "and -Z open straight into a sunlit walkable 35 x 33 m Community Day Room with oak floors, "
        "brick fireplace, upright piano, conversation sofas, 4 card/activity tables, nurse welcome "
        "desk, and a clear 10 m wheelchair-friendly promenade; 2nd storey & resident wings are "
        "closed shells. Front faces +Z; zero on ground. Solid collider: `solid-colonly`."
    )
    record = oc.export("oxgate_nursing_home", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("oxgate_nursing_home", record["size_m"], shots=(("front", 32, 16), ("back", 212, 16)), middle=bl((0.0, 5.0, 0.0)))


if __name__ == "__main__":
    build()
