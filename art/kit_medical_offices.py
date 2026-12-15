"""Midwest Kit: two-storey medical office plaza (`kit_medical_offices`, 80.00 x 36.00 m).

Built to the exact 80.00 x 36.00 m `medical` office rectangle repeated 3x north of Station Street
in `tools/plan_oxgate_crossroads.py` (z = 7603..7639; Station Street to South +Z, medical parking
lot to North -Z; no forecourt/lot).

Features:
  * Exact wall footprint: 80.00 x 36.00 m (two storeys, parapet 9.00 m, level zero-step 4 cm
    threshold for wheelchairs and patients).
  * Calm Midwest healthcare architecture: pale buff architectural brick, warm precast limestone
    spandrel bands, continuous bronze-framed ribbon windows on both storeys, and recessed 1.60 m
    sheltered entry vestibules on both South (+Z, Station St) and North (-Z, parking lot) with
    blank `sign_panel` boards (12.00 x 0.90 m).
  * Open 2.60 x 2.50 m front (+Z) and rear (-Z) level double doors opening straight into a bright
    walkable 24 x 35 m Patient Waiting Room & Check-In Atrium: terrazzo flooring, walnut check-in
    desk, 4 clusters of sage-teal patient chairs & side tables, planters, and clear 6+ m straight
    walkway between Station Street and the North parking lot. Upper storey & flanking clinic
    suites are closed shells.

Front faces +Z (Station Street); zero on ground at centre. Solid collider: `solid-colonly`.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "brick": "#b89f82",           # Calm warm tan-buff Midwest medical plaza brick
    "precast": "#e2ddd2",         # Clean pale architectural limestone spandrels & piers
    "bronze": "#4a4339",          # Bronze ribbon-window mullions & trim
    "teal": "#356668",            # Healthcare accent fascia stripe & waiting chairs
    "sign_panel": "#f5f2ea",      # Blank medical plaza sign panels
    "glass": "#223440",
    "concrete": "#92908a",
    "terrazzo": "#e3dfd6",        # Bright seamless patient-friendly terrazzo floor
    "carpet": "#66787a",          # Quiet waiting lounge carpet islands
    "walnut": "#6b4a30",          # Reception desk & occasional tables
    "plaster": "#f2eee6",
    "foliage": "#3d6b47",         # Indoor lobby planters
    "door": "#424a52",
    "roof": "#494c4f",
    "lamp_warm": "#fff3d6",
}

WX, WZ = 80.00, 36.00             # Exact 80.00 x 36.00 m Crossroads medical-office footprint
W, E = -WX / 2.0, WX / 2.0        # -40.00 .. +40.00
N, S = -WZ / 2.0, WZ / 2.0        # -18.00 .. +18.00
T = 0.36
FLOOR_Y = 0.04                    # Level zero-step wheelchair-accessible patient floor
F2_Y = 4.30
PARAPET_Y = 9.00


def _ribbon_x(b, m, x0, x1, z_face, sgn, y0, y1):
    cx, w, yc, h = (x0 + x1) / 2.0, x1 - x0, (y0 + y1) / 2.0, y1 - y0
    b.box((cx, yc, z_face + sgn * 0.02), (w, h, 0.08), m["glass"])
    b.box((cx, y0 - 0.08, z_face + sgn * 0.06), (w + 0.16, 0.14, 0.14), m["precast"])
    b.box((cx, y1 + 0.08, z_face + sgn * 0.06), (w + 0.16, 0.14, 0.14), m["precast"])
    steps = max(2, int(w // 2.80))
    for k in range(1, steps):
        b.box((x0 + w * k / steps, yc, z_face + sgn * 0.05), (0.08, h, 0.08), m["bronze"])


def _ribbon_z(b, m, z0, z1, x_face, sgn, y0, y1):
    cz, w, yc, h = (z0 + z1) / 2.0, z1 - z0, (y0 + y1) / 2.0, y1 - y0
    b.box((x_face + sgn * 0.02, yc, cz), (0.08, h, w), m["glass"])
    b.box((x_face + sgn * 0.06, y0 - 0.08, cz), (0.14, 0.14, w + 0.16), m["precast"])
    b.box((x_face + sgn * 0.06, y1 + 0.08, cz), (0.14, 0.14, w + 0.16), m["precast"])
    steps = max(2, int(w // 2.80))
    for k in range(1, steps):
        b.box((x_face + sgn * 0.05, yc, z0 + w * k / steps), (0.08, h, 0.08), m["bronze"])


def _waiting_group(b, m, cx, cz):
    """Patient waiting room seating cluster with carpet pad, 4 teal chairs & low magazine table."""
    b.box((cx, FLOOR_Y + 0.014, cz), (4.60, 0.014, 4.40), m["carpet"])
    for sx in (-1.35, 1.35):
        for sz in (-1.20, 1.20):
            b.box((cx + sx, FLOOR_Y + 0.42, cz + sz), (0.78, 0.84, 0.78), m["teal"], solid=True)
    b.box((cx, FLOOR_Y + 0.26, cz), (1.20, 0.46, 0.86), m["walnut"], solid=True)


def build():
    oc.reset()
    shiny = ("glass", "lamp_warm")
    m = {role: oc.mat(role, c, rough=0.26 if role in shiny else 0.88) for role, c in COLOURS.items()}
    b = Build("kit_medical_offices")
    b.first = m["brick"]

    # --- 1. Level Concrete Foundation (-0.45 .. +0.04 m) & Seamless Terrazzo Lobby Floor ---
    b.box((0.0, (FLOOR_Y - 0.45) / 2.0, 0.0), (WX, FLOOR_Y + 0.45, WZ), m["concrete"], solid=True)
    b.box((0.0, FLOOR_Y + 0.012, 0.0), (WX - 3.60, 0.024, WZ - 3.60), m["terrazzo"])

    # --- 2. Two-Storey Buff-Brick & Precast Shell with Recessed Sheltered Patient Entries ---
    # South (+Z, Station St) & North (-Z, Parking Lot): recessed 1.60 m sheltered level portals (OPEN 2.60 x 2.50 m!)
    for sgn, zf in ((1, S), (-1, N)):
        z_in = zf - sgn * 1.60
        b.wall("x", zf - sgn * (T / 2.0), W, -6.50, PARAPET_Y, m["brick"], thick=T, bottom=FLOOR_Y)
        b.wall("x", zf - sgn * (T / 2.0), 6.50, E, PARAPET_Y, m["brick"], thick=T, bottom=FLOOR_Y)
        b.wall("x", zf - sgn * (T / 2.0), -6.50, 6.50, PARAPET_Y, m["precast"], thick=T, bottom=3.95)
        b.box((0.0, 4.08, (z_in + zf) / 2.0), (13.00, 0.26, 1.60), m["precast"], solid=True)
        for cx in (-5.80, -2.50, 2.50, 5.80):
            b.box((cx, (FLOOR_Y + 3.95) / 2.0, zf - sgn * 0.30), (0.44, 3.95 - FLOOR_Y, 0.44), m["precast"], solid=True)
        b.wall("x", z_in - sgn * (T / 2.0), -6.70, 6.70, 4.05, m["precast"],
               gaps=[(-3.90, 2.20, 0.30, 3.40), (0.0, 2.60, FLOOR_Y, FLOOR_Y + 2.50),
                     (0.0, 2.60, FLOOR_Y + 2.62, 3.40), (3.90, 2.20, 0.30, 3.40)],
               thick=T, bottom=FLOOR_Y)
        for sx in (-3.90, 3.90):
            b.box((sx, 1.85, z_in - sgn * (T / 2.0)), (2.20, 3.10, 0.05), m["glass"])
            b.hit((sx, 1.85, z_in - sgn * (T / 2.0)), (2.20, 3.10, 0.12))
        b.box((0.0, 3.03, z_in - sgn * (T / 2.0)), (2.60, 0.74, 0.05), m["glass"])
        b.hit((0.0, 3.03, z_in - sgn * (T / 2.0)), (2.60, 0.74, 0.12))
        for ds in (-1, 1):
            b.box((ds * 1.24, FLOOR_Y + 1.22, z_in - sgn * (T + 0.56)), (0.06, 2.42, 1.08), m["door"])
        for cs in (-1, 1):
            b.wall("z", cs * (6.50 - T / 2.0), min(z_in, zf - sgn * T), max(z_in, zf - sgn * T),
                   4.05, m["precast"], thick=T, bottom=FLOOR_Y)
        # Healthcare teal trim stripe & BLANK `sign_panel` (12.00 x 0.90 m) on both street & parking fronts
        b.box((0.0, 4.18, zf + sgn * 0.03), (WX - 0.10, 0.24, 0.08), m["teal"])
        b.box((0.0, 4.92, zf + sgn * 0.05), (12.00, 0.90, 0.10), m["sign_panel"])
        b.box((0.0, 3.92, (z_in + zf) / 2.0), (4.60, 0.05, 0.45), m["lamp_warm"])
        # Continuous bronze-framed ribbon windows across both 2-storey office wings
        for y0, y1 in ((1.05, 3.45), (5.35, 7.65)):
            _ribbon_x(b, m, -38.00, -8.20, zf, sgn, y0, y1)
            _ribbon_x(b, m, 8.20, 38.00, zf, sgn, y0, y1)
        _ribbon_x(b, m, -5.20, 5.20, zf, sgn, 5.60, 7.65)

    # West (-40.00) & East (+40.00) End Walls with 2-storey ribbon windows
    for sgn, xf in ((-1, W), (1, E)):
        b.wall("z", xf - sgn * (T / 2.0), N + T, S - T, PARAPET_Y, m["brick"], thick=T, bottom=FLOOR_Y)
        for y0, y1 in ((1.05, 3.45), (5.35, 7.65)):
            _ribbon_z(b, m, -15.50, 15.50, xf, sgn, y0, y1)

    # Precast Coping & Closed Upper-Storey Slab / Roof Deck
    b.box((0.0, PARAPET_Y + 0.10, S - 0.18), (WX + 0.18, 0.20, 0.46), m["precast"])
    b.box((0.0, PARAPET_Y + 0.10, N + 0.18), (WX + 0.18, 0.20, 0.46), m["precast"])
    for xf in (W + 0.18, E - 0.18):
        b.box((xf, PARAPET_Y + 0.10, 0.0), (0.46, 0.20, WZ - 0.74), m["precast"])
    b.box((0.0, F2_Y, 0.0), (WX - 3.60, 0.30, WZ - 3.60), m["plaster"], solid=True)
    b.box((0.0, PARAPET_Y - 0.45, 0.0), (WX - 2 * T, 0.28, WZ - 2 * T), m["roof"], solid=True)

    # --- 3. Walkable Ground-Floor Patient Waiting Room & Check-In Atrium (x = -13..+13, z = -16.2..+16.2) ---
    # Closed flanking physician-suite blocks at West (x < -13.0) & East (x > +13.0) with shut suite doors
    for sgn in (-1, 1):
        b.wall("z", sgn * 13.00, N + T, S - T, F2_Y, m["plaster"], thick=0.24, bottom=FLOOR_Y)
        for dz in (-8.50, 0.00, 8.50):
            b.box((sgn * 12.86, FLOOR_Y + 1.15, dz), (0.06, 2.30, 1.40), m["walnut"])  # Shut physician suite doors
    # Walnut Patient Check-In & Reception Desk tucked cleanly East-center (x = +8.80, z = +1.50 -> 10+ m clear central route!)
    b.box((8.80, FLOOR_Y + 0.52, 1.50), (1.15, 1.04, 6.80), m["walnut"], solid=True)
    b.box((8.80, FLOOR_Y + 1.07, 1.50), (1.30, 0.06, 6.96), m["precast"])
    # 4 Patient Waiting Room Seating Clusters flanking West (-7.80) & East (+7.60 at N/S ends) -> wide 7.0 m clear center aisle!
    _waiting_group(b, m, -7.80, 7.20)
    _waiting_group(b, m, -7.80, -7.20)
    _waiting_group(b, m, 7.60, 9.60)
    _waiting_group(b, m, 7.60, -9.60)
    # Calm indoor planters beside North & South entry flanks
    for px in (-4.40, 4.40):
        for pz in (-13.50, 13.50):
            b.box((px, FLOOR_Y + 0.34, pz), (0.76, 0.68, 0.76), m["precast"], solid=True)
            b.box((px, FLOOR_Y + 0.92, pz), (0.86, 0.56, 0.86), m["foliage"])
    # Warm waiting-room ceiling lighting
    for lx in (-7.0, 0.0, 7.0):
        for lz in (-11.0, 0.0, 11.0):
            b.box((lx, F2_Y - 0.18, lz), (2.40, 0.06, 2.40), m["lamp_warm"])

    notes = (
        "Midwest kit two-storey medical office plaza (`kit_medical_offices`, exact 80.00 x 36.00 m "
        "Crossroads `medical` footprint repeated 3x north of Station Street in "
        "`tools/plan_oxgate_crossroads.py`; parapet 9.00 m; level 4 cm patient floor; no lot). "
        "Warm buff brick, precast limestone spandrels, healthcare teal fascia stripe, continuous "
        "bronze ribbon windows, and blank `sign_panel` boards (12.00 x 0.90 m) on both South "
        "(Station St) and North (parking) fronts. Recessed 1.60 m sheltered level portals with "
        "open 2.60 x 2.50 m double doors on +Z and -Z opening into a walkable 26 x 32 m Patient "
        "Waiting Room & Check-In Atrium with walnut reception desk, 4 teal waiting seating groups, "
        "planters, and a clear 7 m through-aisle; 2nd storey and side suites are closed shells. "
        "Front faces +Z; zero on ground. Solid collider: `solid-colonly`."
    )
    record = oc.export("kit_medical_offices", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("kit_medical_offices", record["size_m"], shots=(("front", 32, 16), ("back", 212, 16)), middle=bl((0.0, 4.2, 0.0)))


if __name__ == "__main__":
    build()
