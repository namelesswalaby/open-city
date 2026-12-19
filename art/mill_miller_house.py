"""Standing List Round 9: The Miller's House, Tolvermill 1812 (`mill_miller_house`).

Design sheet: staging/gemini/design_mill_miller_house.md
1812 Federal two-storey sandstone-and-clapboard house built by Tolvermill's founding miller
overlooking the millpond and green (`mods/base/lore/city.md:587-588, 598, 611`):
  * `11.2 x 8.6 m` main block: coursed warm-sandstone ground floor (matching the mill's stone
    base), pale-cream clapboard upper floor with forest-green louvered shutters, pitched
    dark-slate gable roof (`ridge = 8.65 m`), paired red-brick gable chimneys (`9.6 m`).
  * `8.4 x 1.8 m` covered front timber veranda (+Z) with 4 square columns, low front stone
    wall, weathered upright granite millstone display, and `4.6 x 2.8 m` rear kitchen &
    flour-sample ell (-Z).
  * Origin on ground at middle (y = 0.00 m), +Z front to the green, -Z rear yard.
  * Step-free flush entry (`FLOOR_Y = 0.04 m`): open 1.30 x 2.25 m front door, open
    1.15 x 2.15 m rear ell door, walkable ground floor (center stair hall, west hearth
    parlor, east miller's ledger & flour-sack office, rear kitchen ell).
  * Blank `sign_panel` faces only (zero text): porch date tablet, gatepost plaque & office
    water-rights map board. 2 parts: `mill_miller_house` + `solid-colonly`.

Run with:  python3 art/build.py mill_miller_house
Writes mods/base/models/mill_miller_house.glb and art/data/mill_miller_house_*.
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
    "sandstone": "#a99a82",
    "sandstone_light": "#c8bba5",
    "sandstone_dark": "#7f7360",
    "clapboard": "#ede6d6",
    "trim_white": "#f7f4ec",
    "shutter_green": "#2b4d3e",
    "slate": "#3a4048",
    "brick": "#8d4637",
    "terracotta": "#a85a40",
    "porch_wood": "#886a4c",
    "floor_oak": "#966f47",
    "walnut": "#523824",
    "plaster": "#ebe5d7",
    "rug_red": "#7c302b",
    "sack_linen": "#d9ceb6",
    "millstone": "#86827a",
    "glass": "#466270",
    "iron": "#2c3036",
    "lamp": "#f7e8b6",
    "sign_panel": "#f1ede2",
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


def _window(b, axis, fixed, center, y0, y1, width, thick, m, shutters=True, proud_only=False):
    """6-over-6 Federal sash window with optional forest-green flanking shutters."""
    ym = 0.5 * (y0 + y1)
    yh = y1 - y0
    fw = 0.06
    sw = 0.34
    if proud_only:
        sgn = 1.0 if fixed > 0 else -1.0
        if axis == "x":
            fz = fixed + sgn * 0.04
            b.box((center, ym, fz), (width - 0.10, yh - 0.10, 0.045), m["glass"])
            b.box((center, y1 - fw / 2, fz + sgn * 0.01), (width, fw, 0.07), m["trim_white"])
            b.box((center, y0 + fw / 2, fz + sgn * 0.01), (width, fw, 0.07), m["trim_white"])
            b.box((center - width / 2 + fw / 2, ym, fz + sgn * 0.01), (fw, yh - 2 * fw, 0.07), m["trim_white"])
            b.box((center + width / 2 - fw / 2, ym, fz + sgn * 0.01), (fw, yh - 2 * fw, 0.07), m["trim_white"])
            b.box((center, ym, fz + sgn * 0.025), (0.04, yh - 2 * fw, 0.04), m["trim_white"])
            b.box((center, ym, fz + sgn * 0.025), (width - 2 * fw, 0.04, 0.04), m["trim_white"])
            b.box((center, y0 - 0.045, fz + sgn * 0.02), (width + 0.16, 0.08, 0.12), m["trim_white"])
            if shutters:
                for side in (-1.0, 1.0):
                    b.box((center + side * (width / 2 + sw / 2 + 0.03), ym, fz + sgn * 0.02), (sw, yh, 0.05), m["shutter_green"])
        else:
            fx = fixed + sgn * 0.04
            b.box((fx, ym, center), (0.045, yh - 0.10, width - 0.10), m["glass"])
            b.box((fx + sgn * 0.01, y1 - fw / 2, center), (0.07, fw, width), m["trim_white"])
            b.box((fx + sgn * 0.01, y0 + fw / 2, center), (0.07, fw, width), m["trim_white"])
            b.box((fx + sgn * 0.01, ym, center - width / 2 + fw / 2), (0.07, yh - 2 * fw, fw), m["trim_white"])
            b.box((fx + sgn * 0.01, ym, center + width / 2 - fw / 2), (0.07, yh - 2 * fw, fw), m["trim_white"])
            b.box((fx + sgn * 0.025, ym, center), (0.04, yh - 2 * fw, 0.04), m["trim_white"])
            b.box((fx + sgn * 0.025, ym, center), (0.04, 0.04, width - 2 * fw), m["trim_white"])
            b.box((fx + sgn * 0.02, y0 - 0.045, center), (0.12, 0.08, width + 0.16), m["trim_white"])
            if shutters:
                for side in (-1.0, 1.0):
                    b.box((fx + sgn * 0.02, ym, center + side * (width / 2 + sw / 2 + 0.03)), (0.05, yh, sw), m["shutter_green"])
        return

    fd = thick + 0.06
    if axis == "x":
        b.box((center, ym, fixed), (width - 0.10, yh - 0.10, 0.05), m["glass"], solid=True)
        b.box((center, y1 - fw / 2, fixed), (width, fw, fd), m["trim_white"])
        b.box((center, y0 + fw / 2, fixed), (width, fw, fd), m["trim_white"])
        b.box((center - width / 2 + fw / 2, ym, fixed), (fw, yh - 2 * fw, fd), m["trim_white"])
        b.box((center + width / 2 - fw / 2, ym, fixed), (fw, yh - 2 * fw, fd), m["trim_white"])
        b.box((center, ym, fixed), (0.04, yh - 2 * fw, 0.075), m["trim_white"])
        b.box((center, ym, fixed), (width - 2 * fw, 0.04, 0.075), m["trim_white"])
        b.box((center, y0 - 0.05, fixed), (width + 0.18, 0.10, fd + 0.08), m["sandstone_light"])
        b.box((center, y1 + 0.08, fixed), (width + 0.16, 0.16, fd + 0.06), m["sandstone_light"])
        if shutters:
            sgn = 1.0 if fixed > 0 else -1.0
            for side in (-1.0, 1.0):
                b.box((center + side * (width / 2 + sw / 2 + 0.03), ym, fixed + sgn * (thick / 2 + 0.04)), (sw, yh, 0.05), m["shutter_green"])
    else:
        b.box((fixed, ym, center), (0.05, yh - 0.10, width - 0.10), m["glass"], solid=True)
        b.box((fixed, y1 - fw / 2, center), (fd, fw, width), m["trim_white"])
        b.box((fixed, y0 + fw / 2, center), (fd, fw, width), m["trim_white"])
        b.box((fixed, ym, center - width / 2 + fw / 2), (fd, yh - 2 * fw, fw), m["trim_white"])
        b.box((fixed, ym, center + width / 2 - fw / 2), (fd, yh - 2 * fw, fw), m["trim_white"])
        b.box((fixed, ym, center), (0.075, yh - 2 * fw, 0.04), m["trim_white"])
        b.box((fixed, ym, center), (0.075, 0.04, width - 2 * fw), m["trim_white"])
        b.box((fixed, y0 - 0.05, center), (fd + 0.08, 0.10, width + 0.18), m["sandstone_light"])
        b.box((fixed, y1 + 0.08, center), (fd + 0.06, 0.16, width + 0.16), m["sandstone_light"])
        if shutters:
            sgn = 1.0 if fixed > 0 else -1.0
            for side in (-1.0, 1.0):
                b.box((fixed + sgn * (thick / 2 + 0.04), ym, center + side * (width / 2 + sw / 2 + 0.03)), (0.05, yh, sw), m["shutter_green"])


def build():
    oc.reset()
    shiny = ("glass", "lamp")
    m = {k: oc.mat(k, v, rough=0.30 if k in shiny else 0.88) for k, v in COLOURS.items()}
    for role, col, strength in (
        ("glass", (0.45, 0.62, 0.70, 1.0), 0.16),
        ("lamp", (1.00, 0.90, 0.66, 1.0), 1.60),
    ):
        bsdf = m[role].node_tree.nodes.get("Principled BSDF")
        for inp in ("Emission Color", "Emission"):
            if inp in bsdf.inputs:
                bsdf.inputs[inp].default_value = col
                break
        if "Emission Strength" in bsdf.inputs:
            bsdf.inputs["Emission Strength"].default_value = strength

    b = Build("mill_miller_house")
    b.first = m["sandstone"]

    # ---- Dimensions ----
    T = 0.40
    FLOOR_Y = 0.04
    FLOOR2_Y = 3.25
    EAVE_Y = 6.20
    RIDGE_Y = 8.65

    # Main 2-storey house block: 11.2 x 8.6 m
    MX0, MX1 = -5.60, 5.60
    MZ0, MZ1 = -4.30, 4.30

    # Rear Kitchen & Flour-Sample Ell (-Z): x +0.60..+5.20, z -7.10..-4.30
    EX0, EX1 = 0.60, 5.20
    ECX = 0.5 * (EX0 + EX1)         # +2.90
    EZ0 = -7.10
    ELL_EAVE = 3.25
    ELL_RIDGE = 4.95

    # Front Covered Timber Veranda (+Z): x -4.20..+4.20, z +4.30..+6.10
    PX0, PX1 = -4.20, 4.20
    PZ1 = 6.10

    # ---- Flush Ground Aprons, Porch Deck & Interior Floors ----
    b.box((0.0, 0.02, 5.30), (8.60, 0.04, 2.00), m["porch_wood"])
    b.box((0.0, 0.02, 6.65), (2.40, 0.04, 0.90), m["sandstone_dark"])
    b.box((ECX, 0.02, EZ0 - 0.55), (2.20, 0.04, 1.10), m["sandstone_dark"])
    b.box((0.0, FLOOR_Y / 2, 0.0), (MX1 - MX0 - 0.14, FLOOR_Y, MZ1 - MZ0 - 0.14), m["floor_oak"])
    b.box((ECX, FLOOR_Y / 2, 0.5 * (EZ0 + MZ0)), (EX1 - EX0 - 0.14, FLOOR_Y, MZ0 - EZ0 + 0.14), m["floor_oak"])

    # ---- GROUND FLOOR COURSED SANDSTONE WALLS (y = 0..3.25) ----
    # Front South Wall (z = MZ1 - T/2): open 1.30 x 2.25 m front door + 4 shuttered windows
    gf_south = [
        (-4.55, -3.55, 0.95, 2.50),
        (-2.55, -1.55, 0.95, 2.50),
        (-0.65,  0.65, FLOOR_Y, 2.29),
        ( 1.55,  2.55, 0.95, 2.50),
        ( 3.55,  4.55, 0.95, 2.50),
    ]
    _wall_with_openings(b, "x", MZ1 - T / 2, MX0, MX1, 0.0, FLOOR2_Y, T, m["sandstone"], gf_south)
    for wx in (-4.05, -2.05, 2.05, 4.05):
        _window(b, "x", MZ1 - T / 2, wx, 0.95, 2.50, 1.00, T, m, shutters=True)
    # Front forest-green door jambs, pinned-open door leaf, stone lintel & blank date `sign_panel`
    b.box((-0.71, 1.16, MZ1 - T / 2), (0.12, 2.28, T + 0.08), m["shutter_green"])
    b.box((0.71, 1.16, MZ1 - T / 2), (0.12, 2.28, T + 0.08), m["shutter_green"])
    b.box((0.0, 2.38, MZ1 - T / 2), (1.66, 0.18, T + 0.10), m["sandstone_light"])
    b.box((-0.60, 1.15, MZ1 - 0.62), (0.06, 2.18, 0.80), m["shutter_green"])
    # Twin porch entry lanterns
    for lx in (-1.05, 1.05):
        b.box((lx, 1.98, MZ1 + 0.07), (0.12, 0.14, 0.14), m["iron"])
        b.box((lx, 1.94, MZ1 + 0.15), (0.14, 0.24, 0.14), m["lamp"])

    # Rear North Wall of main block (z = MZ0 + T/2): west parlor windows + open passage to rear ell
    gf_north = [
        (-4.30, -3.30, 0.95, 2.50),
        (-2.20, -1.20, 0.95, 2.50),
        (2.15, 3.65, FLOOR_Y, 2.34),         # open 1.50 m passage into rear kitchen/sample ell
    ]
    _wall_with_openings(b, "x", MZ0 + T / 2, MX0, MX1, 0.0, FLOOR2_Y, T, m["sandstone"], gf_north)
    for wx in (-3.80, -1.70):
        _window(b, "x", MZ0 + T / 2, wx, 0.95, 2.50, 1.00, T, m, shutters=True)

    # West & East sandstone side walls (flanking gable hearths)
    gf_side = [(-2.60, -1.60, 0.95, 2.50), (1.60, 2.60, 0.95, 2.50)]
    _wall_with_openings(b, "z", MX0 + T / 2, MZ0, MZ1, 0.0, FLOOR2_Y, T, m["sandstone"], gf_side)
    _wall_with_openings(b, "z", MX1 - T / 2, MZ0, MZ1, 0.0, FLOOR2_Y, T, m["sandstone"], gf_side)
    for wz in (-2.10, 2.10):
        _window(b, "z", MX0 + T / 2, wz, 0.95, 2.50, 1.00, T, m, shutters=False)
        _window(b, "z", MX1 - T / 2, wz, 0.95, 2.50, 1.00, T, m, shutters=False)

    # ---- SECOND STOREY CLAPBOARD BLOCK (y = 3.25..6.20), ROOF & TWIN BRICK CHIMNEYS ----
    b.box((0.0, FLOOR2_Y - 0.07, 0.0), (MX1 - MX0 - 0.24, 0.14, MZ1 - MZ0 - 0.24), m["plaster"], solid=True)
    # Dressed sandstone belt course separating 1812 stone base from upper clapboard floor
    b.box((0.0, FLOOR2_Y + 0.02, 0.0), (MX1 - MX0 + 0.18, 0.18, MZ1 - MZ0 + 0.18), m["sandstone_light"])
    b.box((0.0, 0.5 * (FLOOR2_Y + EAVE_Y), 0.0), (MX1 - MX0, EAVE_Y - FLOOR2_Y, MZ1 - MZ0), m["clapboard"], solid=True)
    # White corner trim boards on upper clapboard storey
    for cx in (MX0, MX1):
        for cz in (MZ0, MZ1):
            b.box((cx, 0.5 * (FLOOR2_Y + EAVE_Y), cz), (0.14, EAVE_Y - FLOOR2_Y, 0.14), m["trim_white"])
    # Symmetric 5-bay upper Federal shuttered sash windows (proud on solid upper walls)
    for wx in (-4.05, -2.05, 0.0, 2.05, 4.05):
        _window(b, "x", MZ1, wx, 4.05, 5.50, 0.96, T, m, shutters=True, proud_only=True)
        _window(b, "x", MZ0, wx, 4.05, 5.50, 0.96, T, m, shutters=True, proud_only=True)
    for wz in (-2.10, 2.10):
        _window(b, "z", MX0, wz, 4.05, 5.50, 0.96, T, m, shutters=False, proud_only=True)
        _window(b, "z", MX1, wz, 4.05, 5.50, 0.96, T, m, shutters=False, proud_only=True)

    # Main Pitched Welsh-Slate Gable Roof (ridge east-west along X) + White Rake Bargeboards
    b.gable((0.0, EAVE_Y, 0.0), (MX1 - MX0 + 0.72, MZ1 - MZ0 + 0.84), RIDGE_Y - EAVE_Y, m["slate"], ridge="x", ends=m["clapboard"], solid=True)
    b.box((0.0, RIDGE_Y + 0.08, 0.0), (MX1 - MX0 + 0.76, 0.14, 0.24), m["trim_white"])
    for gx in (MX0 - 0.36, MX1 + 0.36):
        b.beam((gx, EAVE_Y - 0.06, MZ0 - 0.42), (gx, RIDGE_Y + 0.04, 0.0), 0.12, 0.20, m["trim_white"])
        b.beam((gx, EAVE_Y - 0.06, MZ1 + 0.42), (gx, RIDGE_Y + 0.04, 0.0), 0.12, 0.20, m["trim_white"])

    # Paired Red-Brick Gable-End Chimneys (west & east) with stone caps & twin clay pots
    for chx in (-5.25, 5.25):
        b.box((chx, 7.65, 0.0), (0.82, 3.20, 1.38), m["brick"], solid=True)
        b.box((chx, 9.28, 0.0), (0.96, 0.16, 1.52), m["sandstone_light"])
        for pz in (-0.34, 0.34):
            b.box((chx, 9.52, pz), (0.24, 0.38, 0.24), m["terracotta"])

    # ---- FRONT COVERED TIMBER VERANDA (+Z: x -4.2..+4.2, z +4.3..+6.1) ----
    for px in (-4.00, -1.35, 1.35, 4.00):
        b.box((px, 0.26, PZ1 - 0.14), (0.28, 0.52, 0.28), m["sandstone_light"], solid=True)
        b.box((px, 1.65, PZ1 - 0.14), (0.18, 2.34, 0.18), m["trim_white"], solid=True)
    # Porch railings flanking the center entry (open between x = -1.35..+1.35!)
    for rx0, rx1 in ((-4.00, -1.35), (1.35, 4.00)):
        rxm = 0.5 * (rx0 + rx1)
        b.box((rxm, 0.88, PZ1 - 0.14), (rx1 - rx0, 0.08, 0.10), m["trim_white"], solid=True)
        b.box((rxm, 0.22, PZ1 - 0.14), (rx1 - rx0, 0.08, 0.10), m["trim_white"])
        for bx in (rx0 + 0.55, rx0 + 1.15, rx0 + 1.75, rx0 + 2.25):
            b.box((bx, 0.55, PZ1 - 0.14), (0.06, 0.62, 0.06), m["trim_white"])
    # Porch header beam + sloped dark-slate porch roof + blank carved date `sign_panel` cleanly below roof eave
    b.box((0.0, 2.76, PZ1 - 0.14), (PX1 - PX0 + 0.16, 0.22, 0.22), m["trim_white"], solid=True)
    b.beam((0.0, 3.62, MZ1 - 0.05), (0.0, 2.98, PZ1 + 0.32), PX1 - PX0 + 0.48, 0.16, m["slate"], solid=True)
    b.box((0.0, 2.74, PZ1 + 0.02), (1.22, 0.36, 0.06), m["shutter_green"])
    b.box((0.0, 2.74, PZ1 + 0.06), (1.10, 0.28, 0.04), m["sign_panel"])

    # ---- REAR KITCHEN & FLOUR-SAMPLE ELL (-Z: x +0.60..+5.20, z -7.10..-4.30) ----
    T_ELL = 0.30
    _wall_with_openings(b, "x", EZ0 + T_ELL / 2, EX0, EX1, 0.0, ELL_EAVE, T_ELL, m["sandstone"],
                        [(1.10, 1.95, 1.05, 2.30), (ECX - 0.575, ECX + 0.575, FLOOR_Y, 2.19)])
    _window(b, "x", EZ0 + T_ELL / 2, 1.525, 1.05, 2.30, 0.85, T_ELL, m, shutters=False)
    b.box((ECX - 0.62, 1.12, EZ0 + T_ELL / 2), (0.09, 2.16, T_ELL + 0.08), m["shutter_green"])
    b.box((ECX + 0.62, 1.12, EZ0 + T_ELL / 2), (0.09, 2.16, T_ELL + 0.08), m["shutter_green"])
    b.box((ECX, 2.32, EZ0 - 0.25), (1.70, 0.12, 0.72), m["slate"])
    _wall_with_openings(b, "z", EX0 + T_ELL / 2, EZ0, MZ0, 0.0, ELL_EAVE, T_ELL, m["sandstone"], [(-6.15, -5.25, 1.05, 2.30)])
    _window(b, "z", EX0 + T_ELL / 2, -5.70, 1.05, 2.30, 0.90, T_ELL, m, shutters=False)
    _wall_with_openings(b, "z", EX1 - T_ELL / 2, EZ0, MZ0, 0.0, ELL_EAVE, T_ELL, m["sandstone"], [(-6.15, -5.25, 1.05, 2.30)])
    _window(b, "z", EX1 - T_ELL / 2, -5.70, 1.05, 2.30, 0.90, T_ELL, m, shutters=False)
    b.gable((ECX, ELL_EAVE, 0.5 * (EZ0 + MZ0)), (EX1 - EX0 + 0.56, MZ0 - EZ0 + 0.50), ELL_RIDGE - ELL_EAVE, m["slate"], ridge="z", ends=m["clapboard"], solid=True)

    # ---- WALKABLE GROUND FLOOR INTERIOR ----
    # Hallway partitions (x = -1.55 and x = +1.55) with open 1.60 x 2.40 m room doorways
    _wall_with_openings(b, "z", -1.55, MZ0 + T, MZ1 - T, FLOOR_Y, FLOOR2_Y, 0.20, m["plaster"], [(0.20, 1.80, FLOOR_Y, 2.44)])
    _wall_with_openings(b, "z",  1.55, MZ0 + T, MZ1 - T, FLOOR_Y, FLOOR2_Y, 0.20, m["plaster"], [(0.20, 1.80, FLOOR_Y, 2.44)])
    # Central hall oak staircase rising north along west hall wall toward closed 2nd floor
    for st in range(11):
        sy = FLOOR_Y + (st + 1) * 0.26
        sz = 0.0 - st * 0.32
        b.box((-0.96, sy - 0.13, sz), (0.94, 0.26, 0.34), m["walnut"], solid=True)
    b.beam((-0.52, 0.98, 0.15), (-0.52, 3.25, -3.20), 0.07, 0.09, m["walnut"])

    # West Parlor: sandstone hearth, braided rug, oak settee & parlor table
    b.box((MX0 + T + 0.34, 1.05, 0.0), (0.66, 2.02, 1.90), m["sandstone_light"], solid=True)
    b.box((MX0 + T + 0.62, 0.56, 0.0), (0.14, 0.96, 0.92), m["iron"])
    b.box((MX0 + T + 0.40, 1.44, 0.0), (0.78, 0.12, 2.08), m["walnut"])
    b.box((-3.40, FLOOR_Y + 0.02, 0.0), (2.40, 0.036, 3.00), m["rug_red"])
    b.box((-2.50, 0.42, 0.0), (0.76, 0.44, 1.80), m["walnut"], solid=True)
    b.box((-2.20, 0.72, 0.0), (0.18, 0.56, 1.80), m["walnut"])
    b.box((-3.70, 0.40, 0.0), (0.68, 0.42, 1.10), m["walnut"], solid=True)

    # East Miller's Ledger & Flour-Sample Office: oak desk, stacked Tolvermill Flour sacks & map board
    b.box((3.65, 0.76, 1.50), (1.45, 0.08, 0.84), m["walnut"], solid=True)
    for dx in (-0.60, 0.60):
        b.box((3.65 + dx, 0.39, 1.50), (0.28, 0.68, 0.76), m["walnut"], solid=True)
    # Stacked linen sacks of Tolvermill Flour on a low wooden pallet
    b.box((4.45, 0.14, -1.65), (1.10, 0.18, 1.25), m["porch_wood"], solid=True)
    for sy in (0.34, 0.58, 0.82):
        b.box((4.45, sy, -1.90), (0.72, 0.22, 0.48), m["sack_linen"], solid=True)
        b.box((4.45, sy, -1.35), (0.72, 0.22, 0.48), m["sack_linen"], solid=True)
    # Blank wall-mounted water-rights map board (`sign_panel`, 1.30 x 0.85 m) on east wall
    b.box((MX1 - T - 0.04, 1.62, 0.0), (0.06, 0.96, 1.42), m["walnut"])
    b.box((MX1 - T - 0.08, 1.62, 0.0), (0.04, 0.85, 1.30), m["sign_panel"])
    # Rear kitchen ell counter along west ell wall
    b.box((EX0 + T_ELL + 0.36, 0.48, -5.65), (0.68, 0.88, 2.00), m["walnut"], solid=True)
    # Warm interior ceiling lamps
    for lx, lz in ((0.0, 2.20), (-3.50, 0.0), (3.50, 0.0), (ECX, -5.60)):
        b.box((lx, FLOOR2_Y - 0.28, lz), (0.05, 0.30, 0.05), m["iron"])
        b.box((lx, FLOOR2_Y - 0.46, lz), (0.30, 0.16, 0.30), m["lamp"])

    # ---- EXTERIOR GARDEN WALL, GATEPOST PLAQUE & UPRIGHT GRANITE MILLSTONE ----
    # Low sandstone front garden wing walls flanking the central walk (z = +6.45)
    for side in (-1.0, 1.0):
        b.box((side * 3.70, 0.38, 6.45), (3.40, 0.76, 0.34), m["sandstone"], solid=True)
        b.box((side * 3.70, 0.80, 6.45), (3.50, 0.10, 0.42), m["sandstone_light"])
        b.box((side * 1.88, 0.56, 6.45), (0.48, 1.12, 0.48), m["sandstone_light"], solid=True)
        b.box((side * 1.88, 1.16, 6.45), (0.56, 0.10, 0.56), m["sandstone_dark"])
    # Blank gatepost wooden plaque (`sign_panel`, 0.72 x 0.34 m) on west garden wall
    b.box((-2.85, 0.52, 6.65), (0.80, 0.42, 0.05), m["shutter_green"])
    b.box((-2.85, 0.52, 6.69), (0.72, 0.34, 0.04), m["sign_panel"])
    # Weathered upright granite millstone garden accent outside east porch corner (clear of railings)
    b.box((4.95, 0.14, 5.45), (1.22, 0.28, 0.48), m["sandstone_dark"], solid=True)   # stone cradle plinth
    b.box((4.95, 0.72, 5.45), (0.98, 0.98, 0.28), m["millstone"], solid=True)
    b.box((4.95, 0.72, 5.45), (1.12, 0.56, 0.28), m["millstone"])
    b.box((4.95, 0.72, 5.45), (0.56, 1.12, 0.28), m["millstone"])
    b.box((4.95, 0.72, 5.45), (0.26, 0.26, 0.34), m["iron"])                         # central millstone eye

    parts = [b.seen, b.solid]
    record = oc.export(
        b.name,
        parts,
        notes="Tolvermill 1812 Miller's House: two-storey sandstone & cream-clapboard Federal home with veranda, rear ell, twin brick chimneys & upright millstone.",
    )
    col_obj = bpy.data.objects.get("solid-colonly")
    if col_obj is not None:
        col_obj.hide_render = True
        col_obj.hide_viewport = True
    oc.preview(b.name, record["size_m"])


if __name__ == "__main__":
    build()
