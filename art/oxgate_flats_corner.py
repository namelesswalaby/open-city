"""Oxgate Bottom Road Grocery & Laundromat — River Flats Corner (staging/gemini/design_oxgate_flats_corner.md).

A 12.0 x 10.0 m single-storey Midwest brick-and-concrete-block corner commercial block
housing Bottom Road Market (west half) and 24-hour Flats Wash (east half) for Oxgate's
River Flats (docs/towns/oxgate.md, item 41).

Run with:  python3 art/build.py oxgate_flats_corner
Writes mods/base/models/oxgate_flats_corner.glb and art/data/oxgate_flats_corner.json.

Conventions (art/lib/oc_build.py):
  * Metres, origin on the ground at building footprint centre (0, 0, 0), front faces +Z in Godot (-Y in Blender).
  * Completely step-free flush grade entry through twin 1.40 x 2.30 m Bottom Road doorways (+Z),
    an internal 1.20 x 2.20 m pass-through door, and a 1.10 x 2.20 m rear alley stock door (-Z).
  * Role material `sign_panel` on both split parapet sign faces; 2 parts (`oxgate_flats_corner`, `solid-colonly`).
  * Minimum part thickness >= 0.04 m (above 3 cm rule).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True

import oc_build as oc
from oc_game import Build, bl

W = 12.0          # x in [-6.0, +6.0]
D = 10.0          # z in [-5.0, +5.0]
T = 0.30          # outer wall thickness
INNER = 0.16      # central dividing wall thickness
FLOOR_Y = 0.04    # concrete floor top (flush sidewalk entry)
CEIL_Y = 3.60     # interior ceiling underside
ROOF_Y = 4.06     # flat tar-and-gravel roof deck top
PARAPET_Y = 4.60  # parapet brick top (coping 4.60..4.70 m)


def build():
    oc.reset()
    m = {
        "brick": oc.mat("brick", "#9a5543", rough=0.86),
        "block": oc.mat("block", "#b8b2a2", rough=0.88),
        "coping": oc.mat("coping", "#cfc8b8", rough=0.82),
        "plinth": oc.mat("plinth", "#6e6b64", rough=0.90),
        "tar_roof": oc.mat("tar_roof", "#3a3d40", rough=0.92),
        "canopy": oc.mat("canopy", "#3c444c", rough=0.58),
        "trim_dark": oc.mat("trim_dark", "#2a2e33", rough=0.55),
        "glass": oc.mat("glass", "#2e4452", rough=0.18),
        "floor": oc.mat("floor", "#8f8b82", rough=0.84),
        "plaster": oc.mat("plaster", "#e6e1d3", rough=0.85),
        "wood": oc.mat("wood", "#6b4f35", rough=0.78),
        "steel": oc.mat("steel", "#adb4ba", rough=0.40),
        "hvac": oc.mat("hvac", "#82888e", rough=0.55),
        "crate": oc.mat("crate", "#9e774c", rough=0.85),
        "bollard": oc.mat("bollard", "#d4a62a", rough=0.50),
        "sign_grocery": oc.mat("sign_grocery", "#d6a336", rough=0.65),
        "sign_wash": oc.mat("sign_wash", "#2f788a", rough=0.65),
        "kiosk_body": oc.mat("kiosk_body", "#42505c", rough=0.55),
        "led_cyan": oc.mat("led_cyan", "#36c9c2", rough=0.25),
        "lamp": oc.mat("lamp", "#f2efe4", rough=0.30),
        "sign_panel": oc.mat("sign_panel", "#f0ece0", rough=0.82),
    }

    b = Build("oxgate_flats_corner")
    b.first = m["brick"]
    hw, hd = W / 2.0, D / 2.0  # 6.0, 5.0

    # --- 1. Footing skirt, flush concrete floor, ceiling, and flat tar roof deck ---
    b.box((0.0, -0.25, 0.0), (W + 0.08, 0.50, D + 0.08), m["plinth"], solid=True)
    b.box((0.0, FLOOR_Y / 2.0, 0.0), (W - 0.12, FLOOR_Y, D - 0.12), m["floor"], solid=True)
    b.box((0.0, 3.66, 0.0), (W - 0.28, 0.12, D - 0.28), m["plaster"], solid=True)
    b.box((0.0, 3.89, 0.0), (W - 0.28, 0.34, D - 0.28), m["tar_roof"], solid=True)

    # --- 2. Outer walls (brick on +Z front & +X corner street; painted block on -X & -Z) ---
    front_gaps = [
        (-4.30, 1.40, 0.00, 2.30),
        (-1.80, 3.20, 0.65, 2.65),
        (+1.60, 1.40, 0.00, 2.30),
        (+4.00, 3.00, 0.65, 2.65),
    ]
    b.wall("x", hd - T / 2.0, -hw, hw, PARAPET_Y, m["brick"], gaps=front_gaps, thick=T)

    east_gaps = [
        (+2.20, 2.80, 0.85, 2.65),
    ]
    b.wall("z", +hw - T / 2.0, -hd + T, hd - T, PARAPET_Y, m["brick"], gaps=east_gaps, thick=T)

    b.wall("z", -hw + T / 2.0, -hd + T, hd - T, PARAPET_Y, m["block"], thick=T)
    rear_gaps = [
        (-4.40, 1.10, 0.00, 2.20),
    ]
    b.wall("x", -hd + T / 2.0, -hw, hw, PARAPET_Y, m["block"], gaps=rear_gaps, thick=T)

    # Limestone parapet coping capping all four walls cleanly (y = 4.60..4.70 m)
    b.box((0.0, PARAPET_Y + 0.05, hd - T / 2.0), (W + 0.14, 0.10, T + 0.12), m["coping"], solid=True)
    b.box((0.0, PARAPET_Y + 0.05, -hd + T / 2.0), (W + 0.14, 0.10, T + 0.12), m["coping"], solid=True)
    b.box((-hw + T / 2.0, PARAPET_Y + 0.05, 0.0), (T + 0.12, 0.10, D - 2 * T), m["coping"], solid=True)
    b.box((+hw - T / 2.0, PARAPET_Y + 0.05, 0.0), (T + 0.12, 0.10, D - 2 * T), m["coping"], solid=True)

    # --- 3. Glazing, door frames, cantilevered front canopy, and corner bollards ---
    for wx, ww in ((-1.80, 3.20), (+4.00, 3.00)):
        b.box((wx, 0.61, hd + 0.04), (ww + 0.16, 0.08, 0.14), m["coping"], solid=True)
        b.box((wx, 1.65, hd - 0.15), (ww - 0.04, 1.96, 0.05), m["glass"], solid=True)
        b.box((wx, 1.65, hd - 0.11), (0.06, 1.98, 0.08), m["trim_dark"])
    b.box((hw + 0.04, 0.81, +2.20), (0.14, 0.08, 2.96), m["coping"], solid=True)
    b.box((hw - 0.15, 1.75, +2.20), (0.05, 1.76, 2.76), m["glass"], solid=True)
    b.box((hw - 0.11, 1.75, +2.20), (0.08, 1.78, 0.06), m["trim_dark"])

    for dx in (-4.30, +1.60):
        b.box((dx - 0.73, 1.15, hd + 0.02), (0.07, 2.30, 0.10), m["trim_dark"])
        b.box((dx + 0.73, 1.15, hd + 0.02), (0.07, 2.30, 0.10), m["trim_dark"])
        b.box((dx, 2.34, hd + 0.02), (1.56, 0.09, 0.10), m["trim_dark"])
        b.box((dx, 0.02, hd - 0.05), (1.42, 0.04, 0.36), m["plinth"], solid=True)
    b.box((-4.40, 2.25, -hd - 0.02), (1.26, 0.10, 0.10), m["trim_dark"])
    b.box((-4.40, 0.02, -hd + 0.05), (1.12, 0.04, 0.36), m["plinth"], solid=True)

    # Cantilevered flat metal front canopy (z = +5.00..+6.10, y = 2.86..3.04 m, zero posts!)
    b.box((0.0, 2.95, hd + 0.55), (W + 0.16, 0.18, 1.10), m["canopy"], solid=True)

    for bx in (+5.80, +6.30):
        b.box((bx, 0.46, hd + 0.42), (0.14, 0.92, 0.14), m["bollard"], solid=True)

    # --- 4. Split blank `sign_panel`s on front brick parapet (ochre grocery frame west, teal wash frame east) ---
    b.box((-2.75, 3.85, hd + 0.05), (5.26, 0.68, 0.06), m["sign_grocery"])
    b.box((-2.75, 3.85, hd + 0.09), (5.00, 0.50, 0.04), m["sign_panel"])
    b.box((+2.75, 3.85, hd + 0.05), (5.26, 0.68, 0.06), m["sign_wash"])
    b.box((+2.75, 3.85, hd + 0.09), (5.00, 0.50, 0.04), m["sign_panel"])

    # --- 5. Rooftop HVAC unit and twin galvanized dryer exhaust hoods (grounded on ROOF_Y = 4.06) ---
    b.box((-2.40, ROOF_Y + 0.425, -1.20), (1.80, 0.85, 1.30), m["hvac"], solid=True)
    for vz in (-1.60, +0.40):
        b.box((+4.40, ROOF_Y + 0.36, vz), (0.52, 0.72, 0.52), m["steel"], solid=True)
        b.box((+4.40, ROOF_Y + 0.75, vz), (0.64, 0.08, 0.64), m["hvac"])

    # --- 6. Walkable interior: central divider + Grocery (west) + Laundromat (east) ---
    b.wall("z", 0.0, -hd + T, hd - T, CEIL_Y, m["plaster"], gaps=[(+1.40, 1.20, 0.04, 2.24)], thick=INNER, bottom=FLOOR_Y)

    # WEST HALF: Bottom Road Market
    b.box((-4.72, FLOOR_Y + 0.48, +2.35), (1.76, 0.96, 0.68), m["wood"], solid=True)
    b.box((-4.72, FLOOR_Y + 0.99, +2.35), (1.82, 0.06, 0.74), m["coping"], solid=True)
    for gx in (-3.45, -1.55):
        b.box((gx, FLOOR_Y + 0.74, -0.60), (0.76, 1.48, 3.80), m["wood"], solid=True)
    b.box((-1.80, FLOOR_Y + 1.02, -4.28), (2.40, 2.04, 0.78), m["steel"], solid=True)
    b.box((-1.80, FLOOR_Y + 1.08, -3.87), (2.16, 1.56, 0.05), m["glass"])
    b.box((-3.30, FLOOR_Y + 0.30, -4.28), (0.64, 0.60, 0.64), m["crate"], solid=True)
    b.box((-3.30, FLOOR_Y + 0.90, -4.28), (0.60, 0.60, 0.60), m["crate"], solid=True)

    # EAST HALF: Flats Wash (24-hour laundromat)
    for i in range(6):
        wz = -3.95 + i * 0.80
        b.box((+5.22, FLOOR_Y + 0.56, wz), (0.86, 1.12, 0.72), m["steel"], solid=True)
        b.seen.disc(bl((+4.76, FLOOR_Y + 0.62, wz)), 0.24, 0.05, m["trim_dark"], axis="x", sides=8)
    b.box((+2.70, FLOOR_Y + 0.44, +0.30), (1.10, 0.88, 2.40), m["wood"], solid=True)
    b.box((+2.70, FLOOR_Y + 0.91, +0.30), (1.16, 0.06, 2.48), m["coping"], solid=True)
    b.box((+4.00, FLOOR_Y + 0.42, +4.25), (2.00, 0.06, 0.44), m["wood"], solid=True)
    for lx in (+3.15, +4.85):
        b.box((lx, FLOOR_Y + 0.21, +4.25), (0.08, 0.42, 0.40), m["trim_dark"], solid=True)
    b.box((+0.48, FLOOR_Y + 0.92, -3.50), (0.76, 1.84, 0.96), m["kiosk_body"], solid=True)
    b.box((+0.88, FLOOR_Y + 1.32, -3.50), (0.05, 0.36, 0.52), m["led_cyan"])

    for lx in (-3.00, +3.00):
        for lz in (-1.80, +1.80):
            b.box((lx, CEIL_Y - 0.05, lz), (1.40, 0.08, 0.24), m["lamp"])

    notes = (
        "Oxgate River Flats Bottom Road Grocery & Laundromat (`oxgate_flats_corner`): 12.0 x 10.0 m "
        "single-storey brick-and-block corner block with 4.60 m parapet, 1.10 m cantilevered front "
        "canopy, step-free twin 1.40 x 2.30 m front doors, 1.20 x 2.20 m interior pass-through, and "
        "1.10 x 2.20 m rear alley stock door. West half: Bottom Road Market (ochre-framed blank "
        "`sign_panel`); east half: 24-hour Flats Wash (teal-framed blank `sign_panel`, six front-load "
        "machines, folding table, and 2030 tap-to-wash/water-refill kiosk). Origin on ground at centre; "
        "+Z front; `solid-colonly`."
    )
    return b.done(notes)


if __name__ == "__main__":
    build()
