"""Standing List Round 8: Oxgate City & Intercity Bus Depot, 1954 (`oxgate_bus_depot`).

Design sheet: staging/gemini/design_oxgate_bus_depot.md
1954 Streamline-Moderne cream porcelain-enamel, cobalt-blue & tan-brick Midwest city and
intercity bus terminal (`docs/towns/oxgate.md:280`), scaled explicitly to `bus.glb`
(`2.94 x 11.45 x 3.31 m`):
  * `20.0 x 10.0 m` passenger terminal (`+Z` street front) with cantilevered front marquee,
    cobalt fascia stripe, chrome speed-ribs, wide street windows, and a `9.65 m` vertical
    Streamline corner blade fin tower.
  * `23.6 x 8.2 m` cantilevered rear steel coach-bay canopy (`-Z`) giving **4.65 m clear
    headroom** above the asphalt over 3 painted pull-through coach bays (`x = -7.2, 0.0, +7.2`)
    and a `2.70 m` wide boarding platform with yellow safety curb and 3 hanging bay signs.
  * Origin on ground at middle (y = 0.00 m), +Z street front, -Z bus concourse.
  * Step-free flush terrazzo floor (`FLOOR_Y = 0.04 m`): open 2.20 x 2.40 m street entrance
    and two open 1.80 x 2.35 m rear platform boarding doors. Walkable interior with west
    ticket/parcel counter & blank departures board, central chrome-and-teal waiting benches,
    2030 tap-to-ride transit kiosk, east lunch counter with 4 coral stools, vending & lockers.
  * Blank `sign_panel` faces only (zero text). 2 parts: `oxgate_bus_depot` + `solid-colonly`.

Run with:  python3 art/build.py oxgate_bus_depot
Writes mods/base/models/oxgate_bus_depot.glb and art/data/oxgate_bus_depot_*.
"""
import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build

COLOURS = {
    "enamel_cream": "#ebe5d6",
    "cobalt": "#214b7a",
    "cobalt_dark": "#183659",
    "brick_tan": "#b5956d",
    "chrome": "#c8cfd4",
    "steel_dark": "#38414a",
    "roof_tar": "#3c4044",
    "asphalt": "#494d52",
    "concrete": "#9c9a93",
    "terrazzo": "#d7d2c6",
    "plaster": "#ebe6da",
    "teal_bench": "#2e6f73",
    "coral": "#c75842",
    "yellow": "#d8a928",
    "glass": "#4e7082",
    "lamp": "#f7ebb8",
    "screen_teal": "#42baa8",
    "sign_panel": "#f3efe4",
}


def _seg(b, axis, fixed, a0, a1, y0, y1, thick, mat, solid=True):
    am = 0.5 * (a0 + a1)
    al = a1 - a0
    ym = 0.5 * (y0 + y1)
    yh = y1 - y0
    if al < 0.03 or yh < 0.03:
        return
    if axis == "x":
        b.box((am, ym, fixed), (al, yh, thick), mat, solid=solid)
    else:
        b.box((fixed, ym, am), (thick, yh, al), mat, solid=solid)


def _wall_with_openings(b, axis, fixed, lo, hi, y0, y1, thick, mat, openings, solid=True):
    ops = sorted(openings, key=lambda o: o[0])
    cur = lo
    for a0, a1, oy0, oy1 in ops:
        if a0 > cur + 0.01:
            _seg(b, axis, fixed, cur, a0, y0, y1, thick, mat, solid)
        if oy0 > y0 + 0.01:
            _seg(b, axis, fixed, a0, a1, y0, oy0, thick, mat, solid)
        if oy1 < y1 - 0.01:
            _seg(b, axis, fixed, a0, a1, oy1, y1, thick, mat, solid)
        cur = a1
    if hi > cur + 0.01:
        _seg(b, axis, fixed, cur, hi, y0, y1, thick, mat, solid)


def _ribbon_window(b, axis, fixed, center, y0, y1, width, thick, m, bays=3):
    """Mid-century brushed-aluminum ribbon window."""
    ym = 0.5 * (y0 + y1)
    yh = y1 - y0
    fw = 0.06
    fd = thick + 0.06
    if axis == "x":
        b.box((center, ym, fixed), (width - 0.08, yh - 0.08, 0.05), m["glass"], solid=True)
        b.box((center, y1 - fw / 2, fixed), (width, fw, fd), m["chrome"])
        b.box((center, y0 + fw / 2, fixed), (width, fw, fd), m["chrome"])
        b.box((center - width / 2 + fw / 2, ym, fixed), (fw, yh - 2 * fw, fd), m["chrome"])
        b.box((center + width / 2 - fw / 2, ym, fixed), (fw, yh - 2 * fw, fd), m["chrome"])
        for i in range(1, bays):
            px = center - width / 2 + width * i / bays
            b.box((px, ym, fixed), (0.05, yh - 2 * fw, fd - 0.02), m["chrome"])
    else:
        b.box((fixed, ym, center), (0.05, yh - 0.08, width - 0.08), m["glass"], solid=True)
        b.box((fixed, y1 - fw / 2, center), (fd, fw, width), m["chrome"])
        b.box((fixed, y0 + fw / 2, center), (fd, fw, width), m["chrome"])
        b.box((fixed, ym, center - width / 2 + fw / 2), (fd, yh - 2 * fw, fw), m["chrome"])
        b.box((fixed, ym, center + width / 2 - fw / 2), (fd, yh - 2 * fw, fw), m["chrome"])
        for i in range(1, bays):
            pz = center - width / 2 + width * i / bays
            b.box((fixed, ym, pz), (fd - 0.02, yh - 2 * fw, 0.05), m["chrome"])


def _door_frame(b, axis, fixed, center, y0, y1, width, thick, mat):
    ym = 0.5 * (y0 + y1)
    yh = y1 - y0
    jw = 0.08
    jd = thick + 0.08
    if axis == "x":
        b.box((center - width / 2 - jw / 2, ym, fixed), (jw, yh, jd), mat)
        b.box((center + width / 2 + jw / 2, ym, fixed), (jw, yh, jd), mat)
        b.box((center, y1 + jw / 2, fixed), (width + 2 * jw, jw, jd), mat)
    else:
        b.box((fixed, ym, center - width / 2 - jw / 2), (jd, yh, jw), mat)
        b.box((fixed, ym, center + width / 2 + jw / 2), (jd, yh, jw), mat)
        b.box((fixed, y1 + jw / 2, center), (jd, jw, width + 2 * jw), mat)


def _depot_bench(b, cx, cz, length, double_sided, m):
    """Grounded mid-century chrome-and-teal waiting bench with backrest stanchions."""
    for sx in (-length * 0.38, 0.0, length * 0.38):
        b.box((cx + sx, 0.22, cz), (0.06, 0.44, 0.96 if double_sided else 0.46), m["chrome"])
        b.box((cx + sx, 0.64, cz if double_sided else cz - 0.19), (0.055, 0.46, 0.06), m["chrome"])
    if double_sided:
        b.box((cx, 0.46, cz + 0.26), (length, 0.06, 0.42), m["teal_bench"], solid=True)
        b.box((cx, 0.46, cz - 0.26), (length, 0.06, 0.42), m["teal_bench"], solid=True)
        b.box((cx, 0.76, cz), (length, 0.34, 0.09), m["teal_bench"], solid=True)
    else:
        b.box((cx, 0.46, cz), (length, 0.06, 0.42), m["teal_bench"], solid=True)
        b.box((cx, 0.76, cz - 0.16), (length, 0.30, 0.055), m["teal_bench"])


def build():
    oc.reset()
    shiny = ("glass", "chrome", "lamp", "screen_teal", "enamel_cream", "cobalt")
    m = {k: oc.mat(k, v, rough=0.30 if k in shiny else 0.88) for k, v in COLOURS.items()}
    for role, col, strength in (
        ("glass", (0.42, 0.60, 0.70, 1.0), 0.16),
        ("lamp", (1.00, 0.93, 0.74, 1.0), 1.65),
        ("screen_teal", (0.28, 0.85, 0.76, 1.0), 1.30),
    ):
        bsdf = m[role].node_tree.nodes.get("Principled BSDF")
        for inp in ("Emission Color", "Emission"):
            if inp in bsdf.inputs:
                bsdf.inputs[inp].default_value = col
                break
        if "Emission Strength" in bsdf.inputs:
            bsdf.inputs["Emission Strength"].default_value = strength

    b = Build("oxgate_bus_depot")
    b.first = m["enamel_cream"]

    # ---- Layout constants (origin on ground at middle, +Z street front, -Z bus bays) ----
    T = 0.32
    FLOOR_Y = 0.04
    WAIN_Y = 0.95       # lower tan-brick wainscot band
    ROOF_Y = 4.65       # main ceiling / roof deck top
    PARA_Y = 5.45       # streamlined parapet crest

    # Main passenger terminal (+Z half): 20.0 x 10.0 m
    TX0, TX1 = -11.50, 8.50
    TCX = 0.5 * (TX0 + TX1)   # -1.50
    TZ0, TZ1 = -1.50, 8.50

    # Rear boarding platform & 3-bay bus apron (-Z half)
    PX0, PX1 = -11.50, 11.50
    PLAT_Z0, PLAT_Z1 = -4.20, -1.50
    BAY_Z0 = -10.60

    # ---- Ground Surfaces: Front Sidewalk, Interior Terrazzo, Rear Platform & Bus Apron ----
    # Front passenger sidewalk (+Z)
    b.box((TCX, 0.02, 9.75), (21.60, 0.04, 2.50), m["concrete"])
    # Flush interior terrazzo floor
    b.box((TCX, FLOOR_Y / 2, 0.5 * (TZ0 + TZ1)), (TX1 - TX0 - 0.10, FLOOR_Y, TZ1 - TZ0 - 0.10), m["terrazzo"])
    # Rear covered boarding platform (flush step-free 0.04 m deck with yellow tactile safety curb)
    b.box((0.0, 0.02, 0.5 * (PLAT_Z0 + PLAT_Z1)), (PX1 - PX0, 0.04, PLAT_Z1 - PLAT_Z0), m["concrete"])
    b.box((0.0, 0.045, PLAT_Z0 + 0.16), (PX1 - PX0, 0.036, 0.30), m["yellow"])
    # Rear drivable asphalt bus concourse pad (z = -10.60..-4.20)
    b.box((0.0, 0.02, 0.5 * (BAY_Z0 + PLAT_Z0)), (PX1 - PX0 + 1.40, 0.04, PLAT_Z0 - BAY_Z0), m["asphalt"])
    # Painted yellow bay divider stripes & precast concrete wheel stops for the 3 bus bays
    for bx in (-10.00, -3.60, 3.60, 10.00):
        b.box((bx, 0.044, -7.40), (0.14, 0.036, 5.80), m["yellow"])
    for bay_cx in (-7.20, 0.0, 7.20):
        b.box((bay_cx, 0.10, PLAT_Z0 - 0.45), (2.40, 0.16, 0.24), m["yellow"], solid=True)
    # Protective yellow steel corner bollards framing the platform ends
    for bx in (-11.20, 11.20):
        for bz in (-3.95, -2.05):
            b.box((bx, 0.50, bz), (0.16, 1.00, 0.16), m["yellow"], solid=True)

    # ---- TERMINAL WALLS (Lower Tan Brick 0..0.95 + Cream Porcelain Enamel 0.95..4.65) ----
    # Front South Wall (z = TZ1 - T/2): open 2.20 x 2.40 m center entrance + wide ribbon windows
    south_ops = [
        (-8.60, -3.40, WAIN_Y, 3.15),
        (TCX - 1.10, TCX + 1.10, FLOOR_Y, 2.44),
        (0.40, 7.20, WAIN_Y, 3.15),
    ]
    _wall_with_openings(b, "x", TZ1 - T / 2, TX0, TX1, FLOOR_Y, WAIN_Y, T, m["brick_tan"], [(TCX - 1.10, TCX + 1.10, FLOOR_Y, WAIN_Y)])
    _wall_with_openings(b, "x", TZ1 - T / 2, TX0, TX1, WAIN_Y, ROOF_Y, T, m["enamel_cream"], south_ops)
    _ribbon_window(b, "x", TZ1 - T / 2, -6.00, WAIN_Y, 3.15, 5.20, T, m, bays=4)
    _ribbon_window(b, "x", TZ1 - T / 2, 3.80, WAIN_Y, 3.15, 6.80, T, m, bays=5)
    _door_frame(b, "x", TZ1 - T / 2, TCX, FLOOR_Y, 2.44, 2.20, T, m["chrome"])
    # Transom window over street entrance
    _ribbon_window(b, "x", TZ1 - T / 2, TCX, 2.52, 3.15, 2.20, T, m, bays=2)

    # Rear North Wall (z = TZ0 + T/2): TWO open 1.80 x 2.35 m boarding doors + concourse glazing
    north_ops = [
        (-10.40, -7.80, WAIN_Y, 3.05),
        (-7.10, -5.30, FLOOR_Y, 2.39),      # West boarding door (Bays 1-2)
        (-4.40, 1.40, WAIN_Y, 3.05),
        (2.30, 4.10, FLOOR_Y, 2.39),        # East boarding door (Bays 2-3)
        (4.90, 7.60, WAIN_Y, 3.05),
    ]
    _wall_with_openings(b, "x", TZ0 + T / 2, TX0, TX1, FLOOR_Y, WAIN_Y, T, m["brick_tan"],
                        [(-7.10, -5.30, FLOOR_Y, WAIN_Y), (2.30, 4.10, FLOOR_Y, WAIN_Y)])
    _wall_with_openings(b, "x", TZ0 + T / 2, TX0, TX1, WAIN_Y, ROOF_Y, T, m["enamel_cream"], north_ops)
    _ribbon_window(b, "x", TZ0 + T / 2, -9.10, WAIN_Y, 3.05, 2.60, T, m, bays=2)
    _ribbon_window(b, "x", TZ0 + T / 2, -1.50, WAIN_Y, 3.05, 5.80, T, m, bays=4)
    _ribbon_window(b, "x", TZ0 + T / 2, 6.25, WAIN_Y, 3.05, 2.70, T, m, bays=2)
    _door_frame(b, "x", TZ0 + T / 2, -6.20, FLOOR_Y, 2.39, 1.80, T, m["chrome"])
    _door_frame(b, "x", TZ0 + T / 2, 3.20, FLOOR_Y, 2.39, 1.80, T, m["chrome"])

    # West & East Side Walls (tan brick lower, cream enamel upper, clerestory windows)
    side_ops = [(0.60, 6.40, 1.35, 3.15)]
    for sx in (TX0 + T / 2, TX1 - T / 2):
        _seg(b, "z", sx, TZ0, TZ1, FLOOR_Y, WAIN_Y, T, m["brick_tan"])
        _wall_with_openings(b, "z", sx, TZ0, TZ1, WAIN_Y, ROOF_Y, T, m["enamel_cream"], side_ops)
        _ribbon_window(b, "z", sx, 3.50, 1.35, 3.15, 5.80, T, m, bays=4)

    # ---- STREAMLINE MODERNE PARAPET, COBALT FASCIA BAND, CHROME SPEED-RIBS & ROOF ----
    # Main flat roof slab + interior ceiling lights
    b.box((TCX, ROOF_Y - 0.14, 0.5 * (TZ0 + TZ1)), (TX1 - TX0 - 0.10, 0.28, TZ1 - TZ0 - 0.10), m["roof_tar"], solid=True)
    # Continuous cobalt-blue upper fascia band wrapping all 4 walls (y = 4.65..5.35)
    b.box((TCX, 5.02, TZ1 - 0.18), (TX1 - TX0 + 0.12, 0.76, 0.40), m["cobalt"], solid=True)
    b.box((TCX, 5.02, TZ0 + 0.18), (TX1 - TX0 + 0.12, 0.76, 0.40), m["cobalt"], solid=True)
    b.box((TX0 + 0.18, 5.02, 0.5 * (TZ0 + TZ1)), (0.40, 0.76, TZ1 - TZ0 + 0.12), m["cobalt"], solid=True)
    b.box((TX1 - 0.18, 5.02, 0.5 * (TZ0 + TZ1)), (0.40, 0.76, TZ1 - TZ0 + 0.12), m["cobalt"], solid=True)
    # Chrome coping & twin horizontal Streamline speed-ribs wrapping front & sides
    for ry in (4.76, 5.08, 5.44):
        b.box((TCX, ry, TZ1 + 0.06), (TX1 - TX0 + 0.26, 0.08, 0.08), m["chrome"])
        b.box((TX0 - 0.06, ry, 0.5 * (TZ0 + TZ1)), (0.08, 0.08, TZ1 - TZ0 + 0.26), m["chrome"])
        b.box((TX1 + 0.06, ry, 0.5 * (TZ0 + TZ1)), (0.08, 0.08, TZ1 - TZ0 + 0.26), m["chrome"])
    # Rooftop HVAC penthouse tucked back cleanly clear of front parapet
    b.box((2.80, ROOF_Y + 0.55, 2.80), (4.40, 1.10, 3.00), m["steel_dark"], solid=True)
    b.box((2.80, ROOF_Y + 1.14, 2.80), (4.56, 0.08, 3.16), m["chrome"])

    # ---- FRONT CANTILEVERED STREAMLINE MARQUEE & 9.65 m CORNER BLADE FIN TOWER ----
    # Projecting front marquee over street entrance (x -5.20..+2.20, z +8.50..+10.80, y = 3.45..4.45)
    b.box((TCX, 3.92, 9.65), (7.60, 0.96, 2.30), m["cobalt"], solid=True)
    b.box((TCX, 3.46, 9.65), (7.68, 0.08, 2.36), m["chrome"])
    b.box((TCX, 4.38, 9.65), (7.68, 0.08, 2.36), m["chrome"])
    # Blank front marquee fascia `sign_panel` (6.60 x 0.78 m) + soffit entry lights
    b.box((TCX, 3.92, 10.83), (6.60, 0.78, 0.06), m["sign_panel"])
    for lx in (-3.60, -1.50, 0.60):
        b.box((lx, 3.40, 9.65), (1.10, 0.06, 0.36), m["lamp"])

    # Signature 1954 Vertical Streamline Blade Fin Tower rising cleanly above front entrance marquee!
    FX, FZ = TCX, 8.55
    b.box((FX, 7.05, FZ), (1.48, 4.80, 1.32), m["cobalt"], solid=True)
    # Stepped cream & chrome Streamline crown fins (y = 9.45..9.90)
    b.box((FX, 9.56, FZ), (1.12, 0.36, 1.48), m["enamel_cream"])
    b.box((FX, 9.82, FZ), (0.68, 0.20, 1.58), m["chrome"])
    # Vertical chrome speed-ribs running up both sides of the central blade tower
    for rx in (-0.68, 0.68):
        b.box((FX + rx, 7.05, FZ + 0.66), (0.09, 4.70, 0.09), m["chrome"])
        b.box((FX + rx, 7.05, FZ - 0.66), (0.09, 4.70, 0.09), m["chrome"])
    # Double-sided blank vertical blade `sign_panel` (0.96 x 3.60 m on +Z and -Z faces)
    b.box((FX, 7.20, FZ + 0.69), (0.96, 3.60, 0.06), m["sign_panel"])
    b.box((FX, 7.20, FZ - 0.69), (0.96, 3.60, 0.06), m["sign_panel"])
    # Decorative chrome side-fin wings anchoring the blade tower onto the parapet
    for sx in (-1.20, 1.20):
        b.box((FX + sx, 5.75, FZ), (0.96, 0.72, 0.62), m["cobalt_dark"])
        b.box((FX + sx, 6.14, FZ), (1.00, 0.08, 0.68), m["chrome"])

    # ---- REAR CANTILEVERED STEEL COACH CANOPY (-Z, 4.65 m CLEAR HEIGHT FOR bus.glb!) ----
    CAN_Y = 4.86        # canopy deck center (bottom at y = 4.66 m -> 1.35 m clear above bus.glb!)
    b.box((0.0, CAN_Y, -5.60), (23.60, 0.40, 8.20), m["steel_dark"], solid=True)
    b.box((0.0, CAN_Y + 0.04, -9.72), (23.68, 0.48, 0.10), m["cobalt"])
    b.box((0.0, CAN_Y + 0.28, -9.76), (23.74, 0.08, 0.08), m["chrome"])
    # Exposed transverse steel roof ribs on top of canopy & warm bay soffit lights underneath
    for cx in (-10.80, -3.60, 3.60, 10.80):
        # Four slim platform-edge steel H-columns seated cleanly on the platform curb (z = -3.60)
        b.box((cx, 2.34, -3.60), (0.28, 4.68, 0.28), m["cobalt_dark"], solid=True)
        b.box((cx, 0.28, -3.60), (0.42, 0.56, 0.42), m["yellow"], solid=True)  # hi-vis base bumper
        # Cantilever steel I-beam bracket extending out over the coach lanes
        b.beam((cx, 4.35, -3.60), (cx, 4.68, -9.40), 0.22, 0.22, m["steel_dark"])
    # Three hanging blank coach-bay gate signs (`sign_panel`, 1.20 x 0.36 m) + bay soffit lights
    for bay_cx in (-7.20, 0.0, 7.20):
        # Twin hanger rods from canopy underside (y = 4.66 -> 4.18)
        for rx in (-0.48, 0.48):
            b.box((bay_cx + rx, 4.44, -4.15), (0.05, 0.48, 0.05), m["chrome"])
        b.box((bay_cx, 4.02, -4.15), (1.30, 0.44, 0.09), m["cobalt"])
        b.box((bay_cx, 4.02, -4.21), (1.20, 0.36, 0.04), m["sign_panel"])
        b.box((bay_cx, 4.02, -4.09), (1.20, 0.36, 0.04), m["sign_panel"])
        # Warm coach-bay soffit strip light
        b.box((bay_cx, 4.63, -6.50), (2.40, 0.06, 0.32), m["lamp"])

    # ---- WALKABLE INTERIOR CONCOURSE ----
    # 1) West Ticket & Parcel Express Counter (x = -11.0..-8.2, z = +1.0..+6.4)
    b.box((-8.75, 0.54, 3.60), (0.76, 1.00, 4.80), m["cobalt"], solid=True)
    b.box((-8.75, 1.08, 3.60), (0.90, 0.08, 4.92), m["chrome"])
    # Glazed teller screen with two open ticket pass-throughs
    b.box((-8.75, 1.72, 3.60), (0.10, 1.20, 4.70), m["glass"])
    for tz in (1.25, 2.80, 4.40, 5.95):
        b.box((-8.75, 1.72, tz), (0.12, 1.24, 0.09), m["chrome"])
    # Parcel express floor scale beside ticket counter
    b.box((-8.75, 0.14, 0.55), (0.90, 0.20, 0.90), m["steel_dark"], solid=True)
    b.box((-9.12, 0.72, 0.55), (0.12, 1.28, 0.12), m["chrome"])
    # Blank wall-mounted departures & fares board (`sign_panel`, 3.20 x 0.88 m) on west inner wall
    b.box((TX0 + T + 0.05, 2.65, 3.60), (0.08, 1.00, 3.36), m["cobalt_dark"])
    b.box((TX0 + T + 0.10, 2.65, 3.60), (0.04, 0.88, 3.20), m["sign_panel"])

    # 2) Central Waiting Concourse: 3 double-sided chrome-and-teal waiting benches + 2030 transit kiosk
    for bz in (1.40, 4.10):
        _depot_bench(b, -3.20, bz, 3.10, True, m)
    _depot_bench(b, 1.60, 2.75, 2.80, True, m)
    # 2030 Tap-to-Ride Transit Card & Live Bus-ETA Kiosk (grounded near front concourse)
    b.box((-4.80, 0.96, 6.80), (0.68, 1.84, 0.44), m["cobalt_dark"], solid=True)
    b.box((-4.80, 1.22, 7.03), (0.50, 0.72, 0.05), m["screen_teal"])
    b.box((-4.80, 1.22, 6.57), (0.50, 0.72, 0.05), m["screen_teal"])

    # 3) East Corner Depot Lunch Counter (4 coral stools) + Baggage Lockers & Vending Machines
    b.box((5.40, 0.52, 5.20), (0.74, 0.96, 3.40), m["enamel_cream"], solid=True)
    b.box((5.40, 1.04, 5.20), (0.88, 0.08, 3.52), m["coral"])
    b.box((6.90, 0.56, 5.20), (0.72, 1.04, 3.40), m["chrome"], solid=True)     # back stainless prep line
    b.box((6.90, 1.34, 5.60), (0.36, 0.52, 0.36), m["chrome"])                  # coffee urn
    for sz in (3.95, 4.78, 5.62, 6.45):
        b.box((4.55, 0.36, sz), (0.10, 0.64, 0.10), m["chrome"])
        b.box((4.55, 0.70, sz), (0.36, 0.09, 0.36), m["coral"], solid=True)
    # Coin baggage locker bank & vending machine along NE interior wall (clear of east door)
    b.box((6.55, 1.02, 0.65), (2.40, 1.96, 0.56), m["cobalt"], solid=True)
    b.box((7.50, 0.98, 2.25), (0.76, 1.88, 0.96), m["coral"], solid=True)
    b.box((7.10, 1.18, 2.25), (0.06, 0.96, 0.62), m["lamp"])

    # Interior ceiling fluorescent light strips
    for lx in (-6.50, -1.50, 3.50):
        for lz in (1.50, 5.50):
            b.box((lx, ROOF_Y - 0.32, lz), (2.20, 0.08, 0.24), m["lamp"])

    # ---- EXTERIOR STREET WAITING BENCHES & TIMETABLE POST (+Z sidewalk) ----
    _depot_bench(b, -6.10, 9.65, 2.10, False, m)
    _depot_bench(b, 3.40, 9.65, 2.10, False, m)
    # Street-side route-map timetable post (`sign_panel`, 1.00 x 0.72 m)
    MX, MZ = 6.65, 9.85
    for sx in (-0.54, 0.54):
        b.box((MX + sx, 1.02, MZ), (0.08, 2.04, 0.08), m["steel_dark"], solid=True)
    b.box((MX, 1.48, MZ), (1.12, 0.84, 0.10), m["cobalt"], solid=True)
    b.box((MX, 1.48, MZ + 0.055), (1.00, 0.72, 0.04), m["sign_panel"])

    parts = [b.seen, b.solid]
    record = oc.export(
        b.name,
        parts,
        notes="Oxgate 1954 Streamline-Moderne city & intercity bus depot with 9.65 m blade tower and 3-bay 4.65 m clear coach canopy.",
    )
    col_obj = bpy.data.objects.get("solid-colonly")
    if col_obj is not None:
        col_obj.hide_render = True
        col_obj.hide_viewport = True
    oc.preview(b.name, record["size_m"])


if __name__ == "__main__":
    build()
