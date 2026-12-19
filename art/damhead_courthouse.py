"""Standing List Round 9: Damhead Historic County Courthouse, 1878 (`damhead_courthouse`).

Design sheet: staging/gemini/design_damhead_courthouse.md
1878 Second-Empire / Classical Indiana-limestone and heritage-red-brick county-seat courthouse
for Damhead's Upper Street Courthouse Green (`docs/towns/damhead.md:7, 44, 57, 76, 104`):
  * `25.0 x 17.0 m` two-storey cruciform block (`26.4 x 22.8 m` with projecting pavilions and
    4-column front Tuscan/Classical limestone portico), rusticated limestone ground storey,
    red-brick upper courtroom storey with limestone pilasters & corner quoins, and smooth
    hipped Welsh-slate roof (`ridge = 13.0 m`).
  * Soaring central `6.2 x 6.2 m` limestone clock tower with 4 clock faces, open bell lantern
    holding a bronze bell, smooth tapered verdigris-copper cupola dome, and `26.8 m` brass
    flagpole flying the navy-and-gold county flag.
  * Origin on ground at middle (y = 0.00 m), +Z Upper Street front, -Z concert green rear.
  * Step-free cross-axial marble rotunda (`FLOOR_Y = 0.04 m`): open 2.40 x 2.85 m front
    portico double doors & open 2.00 x 2.65 m rear concert-green doors, west Drowned Valley
    museum vitrines, east ceremonial reception desk & walnut stair to closed upper courtroom.
  * Blank `sign_panel` faces only (zero text): portico frieze, green notice board & museum
    exhibit panels. 2 parts: `damhead_courthouse` + `solid-colonly`.

Run with:  python3 art/build.py damhead_courthouse
Writes mods/base/models/damhead_courthouse.glb and art/data/damhead_courthouse_*.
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
    "limestone": "#d5cec0",
    "limestone_dark": "#a9a090",
    "brick": "#8d4335",
    "slate": "#363c44",
    "copper": "#4c7d6e",
    "bronze": "#4a3f34",
    "walnut": "#513624",
    "marble": "#e5e0d4",
    "marble_dark": "#b8b0a0",
    "plaster": "#ece6d8",
    "glass": "#496574",
    "clock_face": "#f4efe2",
    "brass": "#c8a040",
    "flag_navy": "#233d5c",
    "flag_gold": "#ddb03a",
    "iron": "#2a2e34",
    "lamp": "#f8eab8",
    "sign_panel": "#f2eee2",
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


def _civic_window(b, axis, fixed, center, y0, y1, width, thick, m, proud_only=False):
    """Tall Classical keystoned courthouse window with limestone sill, architrave & muntins."""
    ym = 0.5 * (y0 + y1)
    yh = y1 - y0
    fw = 0.08
    if proud_only:
        sgn = 1.0 if fixed > 0 else -1.0
        if axis == "x":
            fz = fixed + sgn * 0.045
            b.box((center, ym, fz), (width - 0.14, yh - 0.14, 0.05), m["glass"])
            b.box((center, y1 - fw / 2, fz + sgn * 0.01), (width, fw, 0.08), m["marble"])
            b.box((center, y0 + fw / 2, fz + sgn * 0.01), (width, fw, 0.08), m["marble"])
            b.box((center - width / 2 + fw / 2, ym, fz + sgn * 0.01), (fw, yh - 2 * fw, 0.08), m["marble"])
            b.box((center + width / 2 - fw / 2, ym, fz + sgn * 0.01), (fw, yh - 2 * fw, 0.08), m["marble"])
            b.box((center, ym, fz + sgn * 0.03), (0.045, yh - 2 * fw, 0.045), m["marble"])
            b.box((center, ym, fz + sgn * 0.03), (width - 2 * fw, 0.045, 0.045), m["marble"])
            b.box((center, y0 - 0.07, fz + sgn * 0.04), (width + 0.28, 0.14, 0.16), m["limestone"])
            b.box((center, y1 + 0.12, fz + sgn * 0.04), (width + 0.26, 0.22, 0.16), m["limestone"])
            b.box((center, y1 + 0.18, fz + sgn * 0.07), (0.30, 0.32, 0.20), m["limestone"])
        else:
            fx = fixed + sgn * 0.045
            b.box((fx, ym, center), (0.05, yh - 0.14, width - 0.14), m["glass"])
            b.box((fx + sgn * 0.01, y1 - fw / 2, center), (0.08, fw, width), m["marble"])
            b.box((fx + sgn * 0.01, y0 + fw / 2, center), (0.08, fw, width), m["marble"])
            b.box((fx + sgn * 0.01, ym, center - width / 2 + fw / 2), (0.08, yh - 2 * fw, fw), m["marble"])
            b.box((fx + sgn * 0.01, ym, center + width / 2 - fw / 2), (0.08, yh - 2 * fw, fw), m["marble"])
            b.box((fx + sgn * 0.03, ym, center), (0.045, yh - 2 * fw, 0.045), m["marble"])
            b.box((fx + sgn * 0.03, ym, center), (0.045, 0.045, width - 2 * fw), m["marble"])
            b.box((fx + sgn * 0.04, y0 - 0.07, center), (0.16, 0.14, width + 0.28), m["limestone"])
            b.box((fx + sgn * 0.04, y1 + 0.12, center), (0.16, 0.22, width + 0.26), m["limestone"])
            b.box((fx + sgn * 0.07, y1 + 0.18, center), (0.20, 0.32, 0.30), m["limestone"])
        return

    fd = thick + 0.08
    if axis == "x":
        b.box((center, ym, fixed), (width - 0.12, yh - 0.12, 0.055), m["glass"], solid=True)
        b.box((center, y1 - fw / 2, fixed), (width, fw, fd), m["marble"])
        b.box((center, y0 + fw / 2, fixed), (width, fw, fd), m["marble"])
        b.box((center - width / 2 + fw / 2, ym, fixed), (fw, yh - 2 * fw, fd), m["marble"])
        b.box((center + width / 2 - fw / 2, ym, fixed), (fw, yh - 2 * fw, fd), m["marble"])
        b.box((center, ym, fixed), (0.045, yh - 2 * fw, 0.08), m["marble"])
        b.box((center, ym, fixed), (width - 2 * fw, 0.045, 0.08), m["marble"])
        b.box((center, y0 - 0.07, fixed), (width + 0.26, 0.14, fd + 0.10), m["limestone_dark"])
        b.box((center, y1 + 0.10, fixed), (width + 0.24, 0.20, fd + 0.08), m["limestone_dark"])
    else:
        b.box((fixed, ym, center), (0.055, yh - 0.12, width - 0.12), m["glass"], solid=True)
        b.box((fixed, y1 - fw / 2, center), (fd, fw, width), m["marble"])
        b.box((fixed, y0 + fw / 2, center), (fd, fw, width), m["marble"])
        b.box((fixed, ym, center - width / 2 + fw / 2), (fd, yh - 2 * fw, fw), m["marble"])
        b.box((fixed, ym, center + width / 2 - fw / 2), (fd, yh - 2 * fw, fw), m["marble"])
        b.box((fixed, ym, center), (0.08, yh - 2 * fw, 0.045), m["marble"])
        b.box((fixed, ym, center), (0.08, 0.045, width - 2 * fw), m["marble"])
        b.box((fixed, y0 - 0.07, center), (fd + 0.10, 0.14, width + 0.26), m["limestone_dark"])
        b.box((fixed, y1 + 0.10, center), (fd + 0.08, 0.20, width + 0.24), m["limestone_dark"])


def _clock_medallion(b, axis, at, cy, sgn, m):
    """Dressed-limestone clock face with glowing cream dial and dark hands at 10:10."""
    if axis == "x":
        b.box((0.0, cy, at), (2.26, 2.26, 0.14), m["limestone_dark"])
        b.box((0.0, cy, at + sgn * 0.06), (1.88, 1.88, 0.07), m["clock_face"])
        # Hour hand (toward 10) & minute hand (toward 2)
        b.beam((0.0, cy, at + sgn * 0.11), (-0.48, cy + 0.30, at + sgn * 0.11), 0.09, 0.05, m["iron"])
        b.beam((0.0, cy, at + sgn * 0.11), ( 0.62, cy + 0.44, at + sgn * 0.11), 0.07, 0.05, m["iron"])
        b.box((0.0, cy, at + sgn * 0.12), (0.16, 0.16, 0.06), m["brass"])
    else:
        b.box((at, cy, 0.0), (0.14, 2.26, 2.26), m["limestone_dark"])
        b.box((at + sgn * 0.06, cy, 0.0), (0.07, 1.88, 1.88), m["clock_face"])
        b.beam((at + sgn * 0.11, cy, 0.0), (at + sgn * 0.11, cy + 0.30, -0.48), 0.09, 0.05, m["iron"])
        b.beam((at + sgn * 0.11, cy, 0.0), (at + sgn * 0.11, cy + 0.44,  0.62), 0.07, 0.05, m["iron"])
        b.box((at + sgn * 0.12, cy, 0.0), (0.06, 0.16, 0.16), m["brass"])


def build():
    oc.reset()
    shiny = ("glass", "brass", "copper", "lamp", "clock_face", "marble")
    m = {k: oc.mat(k, v, rough=0.30 if k in shiny else 0.86) for k, v in COLOURS.items()}
    for role, col, strength in (
        ("lamp", (1.00, 0.92, 0.70, 1.0), 1.80),
        ("clock_face", (0.98, 0.94, 0.82, 1.0), 0.50),
        ("glass", (0.45, 0.62, 0.72, 1.0), 0.16),
    ):
        bsdf = m[role].node_tree.nodes.get("Principled BSDF")
        for inp in ("Emission Color", "Emission"):
            if inp in bsdf.inputs:
                bsdf.inputs[inp].default_value = col
                break
        if "Emission Strength" in bsdf.inputs:
            bsdf.inputs["Emission Strength"].default_value = strength

    b = Build("damhead_courthouse")
    b.first = m["limestone"]

    # ---- County-Seat Courthouse Dimensions ----
    T = 0.50
    FLOOR_Y = 0.04
    FLOOR2_Y = 4.40
    EAVE_Y = 9.40
    RIDGE_Y = 13.00

    # Main 2-storey block: 25.0 x 17.0 m
    MX0, MX1 = -12.50, 12.50
    MZ0, MZ1 = -8.50, 8.50

    # Front 4-column classical portico (+Z): x -5.2..+5.2, z +8.5..+11.3
    PX0, PX1 = -5.20, 5.20
    PZ1 = 11.30

    # ---- Flush Plazas & Interior Marble Rotunda Floor ----
    b.box((0.0, 0.02, 10.25), (22.0, 0.04, 3.50), m["limestone_dark"])
    b.box((0.0, 0.02, -9.65), (8.00, 0.04, 2.30), m["limestone_dark"])
    b.box((0.0, FLOOR_Y / 2, 0.0), (MX1 - MX0 - 0.16, FLOOR_Y, MZ1 - MZ0 - 0.16), m["marble"])
    # Cross-axial darker marble border bands in the rotunda
    b.box((0.0, FLOOR_Y + 0.018, 0.0), (3.40, 0.036, MZ1 - MZ0 - 0.60), m["marble_dark"])
    b.box((0.0, FLOOR_Y + 0.018, 0.0), (MX1 - MX0 - 0.60, 0.036, 3.00), m["marble_dark"])

    # ---- GROUND FLOOR RUSTICATED INDIANA-LIMESTONE WALLS (y = 0..4.40) ----
    # Front South Wall (z = MZ1 - T/2): open 2.40 x 2.85 m bronze-framed double entry + 4 windows
    gf_south = [
        (-10.60, -9.10, 1.25, 3.45),
        ( -7.60, -6.10, 1.25, 3.45),
        ( -1.20,  1.20, FLOOR_Y, 2.89),
        (  6.10,  7.60, 1.25, 3.45),
        (  9.10, 10.60, 1.25, 3.45),
    ]
    _wall_with_openings(b, "x", MZ1 - T / 2, MX0, MX1, 0.0, FLOOR2_Y, T, m["limestone"], gf_south)
    for wx in (-9.85, -6.85, 6.85, 9.85):
        _civic_window(b, "x", MZ1 - T / 2, wx, 1.25, 3.45, 1.50, T, m)
    # Bronze-framed front double doorway + pinned-open bronze leaves + transom
    b.box((-1.30, 1.48, MZ1 - T / 2), (0.18, 2.90, T + 0.12), m["bronze"])
    b.box(( 1.30, 1.48, MZ1 - T / 2), (0.18, 2.90, T + 0.12), m["bronze"])
    b.box(( 0.00, 3.00, MZ1 - T / 2), (2.96, 0.24, T + 0.14), m["bronze"])
    b.box((-1.15, 1.42, MZ1 - 0.80), (0.07, 2.78, 1.05), m["bronze"])
    b.box(( 1.15, 1.42, MZ1 - 0.80), (0.07, 2.78, 1.05), m["bronze"])

    # Rear North Wall (z = MZ0 + T/2): open 2.00 x 2.65 m concert-green door + 4 windows
    gf_north = [
        (-10.60, -9.10, 1.25, 3.45),
        ( -7.60, -6.10, 1.25, 3.45),
        ( -1.00,  1.00, FLOOR_Y, 2.69),
        (  6.10,  7.60, 1.25, 3.45),
        (  9.10, 10.60, 1.25, 3.45),
    ]
    _wall_with_openings(b, "x", MZ0 + T / 2, MX0, MX1, 0.0, FLOOR2_Y, T, m["limestone"], gf_north)
    for wx in (-9.85, -6.85, 6.85, 9.85):
        _civic_window(b, "x", MZ0 + T / 2, wx, 1.25, 3.45, 1.50, T, m)
    b.box((-1.10, 1.38, MZ0 + T / 2), (0.18, 2.72, T + 0.10), m["bronze"])
    b.box(( 1.10, 1.38, MZ0 + T / 2), (0.18, 2.72, T + 0.10), m["bronze"])
    b.box(( 0.00, 2.86, MZ0 - 0.22), (3.40, 0.28, 0.96), m["limestone_dark"])

    # West & East Ground-Floor Limestone Walls (3 tall civic windows each)
    gf_side = [(-5.90, -4.40, 1.25, 3.45), (-0.75, 0.75, 1.25, 3.45), (4.40, 5.90, 1.25, 3.45)]
    _wall_with_openings(b, "z", MX0 + T / 2, MZ0, MZ1, 0.0, FLOOR2_Y, T, m["limestone"], gf_side)
    _wall_with_openings(b, "z", MX1 - T / 2, MZ0, MZ1, 0.0, FLOOR2_Y, T, m["limestone"], gf_side)
    for wz in (-5.15, 0.0, 5.15):
        _civic_window(b, "z", MX0 + T / 2, wz, 1.25, 3.45, 1.50, T, m)
        _civic_window(b, "z", MX1 - T / 2, wz, 1.25, 3.45, 1.50, T, m)

    # ---- UPPER COURTROOM STOREY (HERITAGE RED BRICK + LIMESTONE PILASTERS & CORNICE) ----
    b.box((0.0, FLOOR2_Y - 0.10, 0.0), (MX1 - MX0 - 0.30, 0.20, MZ1 - MZ0 - 0.30), m["plaster"], solid=True)
    # Continuous dressed-limestone belt course between ground & upper storeys
    b.box((0.0, FLOOR2_Y + 0.08, 0.0), (MX1 - MX0 + 0.36, 0.32, MZ1 - MZ0 + 0.36), m["limestone_dark"])
    # Solid upper brick courtroom storey (y = 4.40..9.40)
    b.box((0.0, 0.5 * (FLOOR2_Y + EAVE_Y), 0.0), (MX1 - MX0, EAVE_Y - FLOOR2_Y, MZ1 - MZ0), m["brick"], solid=True)
    # Dressed limestone corner pilasters & intermediate wall pilasters framing upper bays
    for px in (-12.50, -5.20, 5.20, 12.50):
        for pz in (MZ0, MZ1):
            b.box((px, 0.5 * (FLOOR2_Y + EAVE_Y), pz), (0.86, EAVE_Y - FLOOR2_Y, 0.44), m["limestone"])
    for pz in (-8.50, -2.60, 2.60, 8.50):
        for px in (MX0, MX1):
            b.box((px, 0.5 * (FLOOR2_Y + EAVE_Y), pz), (0.44, EAVE_Y - FLOOR2_Y, 0.86), m["limestone"])
    # Bold projecting classical limestone eaves cornice wrapping the entire courthouse
    b.box((0.0, EAVE_Y + 0.14, 0.0), (MX1 - MX0 + 0.80, 0.44, MZ1 - MZ0 + 0.80), m["limestone"])
    b.box((0.0, EAVE_Y + 0.42, 0.0), (MX1 - MX0 + 0.96, 0.16, MZ1 - MZ0 + 0.96), m["limestone_dark"])

    # Upper-storey tall keystoned courtroom windows on all 4 facades
    for wx in (-9.85, -6.85, 6.85, 9.85):
        _civic_window(b, "x", MZ1, wx, 5.35, 8.25, 1.50, T, m, proud_only=True)
        _civic_window(b, "x", MZ0, wx, 5.35, 8.25, 1.50, T, m, proud_only=True)
    for wx in (-2.40, 0.0, 2.40):
        _civic_window(b, "x", MZ1, wx, 5.45, 8.15, 1.36, T, m, proud_only=True)
        _civic_window(b, "x", MZ0, wx, 5.45, 8.15, 1.36, T, m, proud_only=True)
    for wz in (-5.15, 0.0, 5.15):
        _civic_window(b, "z", MX0, wz, 5.35, 8.25, 1.50, T, m, proud_only=True)
        _civic_window(b, "z", MX1, wz, 5.35, 8.25, 1.50, T, m, proud_only=True)

    # ---- FRONT 4-COLUMN CLASSICAL LIMESTONE PORTICO (+Z: x -5.2..+5.2, z +8.5..+11.3) ----
    # Four monumental 2-storey limestone columns rising straight from plaza plinths to y = 8.70
    for cx in (-4.40, -1.75, 1.75, 4.40):
        b.box((cx, 0.55, PZ1 - 0.55), (1.05, 1.10, 1.05), m["limestone_dark"], solid=True)
        b.box((cx, 4.75, PZ1 - 0.55), (0.72, 7.30, 0.72), m["limestone"], solid=True)
        b.box((cx, 8.55, PZ1 - 0.55), (1.04, 0.34, 1.04), m["limestone_dark"])
    # Portico entablature deck & blank carved courthouse name frieze (`sign_panel`, 6.80 x 0.72 m)
    b.box((0.0, 9.25, 0.5 * (MZ1 + PZ1)), (PX1 - PX0 + 0.50, 1.10, PZ1 - MZ1 + 0.30), m["limestone"], solid=True)
    b.box((0.0, 9.22, PZ1 + 0.22), (7.00, 0.84, 0.06), m["limestone_dark"])
    b.box((0.0, 9.22, PZ1 + 0.26), (6.80, 0.72, 0.04), m["sign_panel"])
    # Triangular Classical limestone pediment over the portico (y = 9.80..12.15)
    b.gable((0.0, 9.80, 0.5 * (MZ1 + PZ1)), (PX1 - PX0 + 0.70, PZ1 - MZ1 + 0.40), 2.35, m["slate"], ridge="z", ends=m["limestone"], solid=True)
    # Crisp pediment rake cornice
    b.beam((PX0 - 0.35, 9.78, PZ1 + 0.24), (0.0, 12.18, PZ1 + 0.24), 0.22, 0.28, m["limestone_dark"])
    b.beam((PX1 + 0.35, 9.78, PZ1 + 0.24), (0.0, 12.18, PZ1 + 0.24), 0.22, 0.28, m["limestone_dark"])

    # ---- SMOOTH HIPPED WELSH-SLATE ROOF (y = 9.50..13.00) ----
    b.seen.prism((0.0, 0.0, EAVE_Y + 0.16, 25.8, 17.8), (0.0, 0.0, RIDGE_Y, 13.4, 7.6), m["slate"])
    b.solid.prism((0.0, 0.0, EAVE_Y + 0.16, 25.8, 17.8), (0.0, 0.0, RIDGE_Y, 13.4, 7.6), b.first)
    b.box((0.0, RIDGE_Y + 0.06, 0.0), (13.6, 0.18, 7.8), m["limestone"])

    # ---- SOARING CENTRAL 4-FACED CLOCK TOWER, COPPER CUPOLA & COUNTY FLAGPOLE (y = 12.8..26.8 m) ----
    # Square dressed-limestone clock stage (6.2 x 6.2 m, y = 12.6..17.6 m)
    b.box((0.0, 15.10, 0.0), (6.20, 5.00, 6.20), m["limestone"], solid=True)
    for sx in (-3.00, 3.00):
        for sz in (-3.00, 3.00):
            b.box((sx, 15.10, sz), (0.68, 5.10, 0.68), m["limestone_dark"])
    # Four proud clock faces (10:10) on N, S, E, W faces at y = 15.35
    _clock_medallion(b, "x",  3.12, 15.35,  1.0, m)
    _clock_medallion(b, "x", -3.12, 15.35, -1.0, m)
    _clock_medallion(b, "z",  3.12, 15.35,  1.0, m)
    _clock_medallion(b, "z", -3.12, 15.35, -1.0, m)
    # Clock tower cornice (y = 17.6..18.1)
    b.box((0.0, 17.82, 0.0), (6.90, 0.44, 6.90), m["limestone_dark"])

    # Open limestone bell lantern (4.2 x 4.2 m, y = 18.0..20.5) holding a bronze courthouse bell
    for sx in (-1.75, 1.75):
        for sz in (-1.75, 1.75):
            b.box((sx, 19.25, sz), (0.52, 2.50, 0.52), m["limestone"])
    b.box((0.0, 19.55, 0.0), (0.86, 0.80, 0.86), m["brass"])
    b.box((0.0, 19.08, 0.0), (1.16, 0.34, 1.16), m["brass"])
    b.box((0.0, 20.62, 0.0), (4.90, 0.32, 4.90), m["limestone"])

    # Smooth tapered verdigris-copper dome cupola (2 stacked prisms forming a graceful bell dome!)
    b.seen.prism((0.0, 0.0, 20.78, 4.30, 4.30), (0.0, 0.0, 22.35, 2.65, 2.65), m["copper"])
    b.seen.prism((0.0, 0.0, 22.35, 2.65, 2.65), (0.0, 0.0, 23.55, 0.45, 0.45), m["copper"])
    b.box((0.0, 23.75, 0.0), (0.50, 0.44, 0.50), m["brass"])
    # Tall brass county flagpole rising to 26.8 m flying the navy-and-gold county flag!
    b.box((0.0, 25.35, 0.0), (0.10, 2.90, 0.10), m["brass"])
    b.box((0.0, 26.82, 0.0), (0.24, 0.24, 0.24), m["brass"])
    # Fluttering county flag (navy field with gold horizontal center stripe)
    b.box((0.96, 26.15, 0.0), (1.80, 1.04, 0.05), m["flag_navy"])
    b.box((0.96, 26.15, 0.0), (1.82, 0.26, 0.065), m["flag_gold"])

    # ---- WALKABLE GROUND FLOOR MARBLE ROTUNDA, MUSEUM GALLERY & CEREMONY HALL ----
    # Four interior limestone rotunda piers framing the grand cross-axis hall
    for sx in (-3.20, 3.20):
        for sz in (-2.80, 2.80):
            b.box((sx, 2.18, sz), (0.68, 4.28, 0.68), m["limestone"], solid=True)
    # Suspended brass rotunda & gallery chandeliers
    for lx, lz in ((0.0, 0.0), (-7.8, 0.0), (7.8, 0.0), (0.0, 5.2), (0.0, -5.2)):
        b.box((lx, FLOOR2_Y - 0.65, lz), (0.06, 1.10, 0.06), m["iron"])
        b.box((lx, FLOOR2_Y - 1.20, lz), (0.85, 0.10, 0.85), m["brass"])
        b.box((lx, FLOOR2_Y - 1.08, lz), (0.65, 0.20, 0.65), m["lamp"])

    # West Wing: Drowned Lower Street & 1913 Dam Museum Gallery (twin oak-and-glass vitrines + wall exhibits)
    for vz in (-3.40, 3.40):
        b.box((-8.20, 0.46, vz), (2.80, 0.84, 1.25), m["walnut"], solid=True)
        b.box((-8.20, 1.20, vz), (2.68, 0.66, 1.12), m["glass"])
        b.box((-8.20, 1.02, vz), (1.40, 0.24, 0.56), m["limestone_dark"])  # miniature dam/mill model inside
    for ez in (-2.60, 2.60):
        b.box((MX0 + T + 0.05, 1.95, ez), (0.07, 1.18, 1.96), m["walnut"])
        b.box((MX0 + T + 0.10, 1.95, ez), (0.04, 1.05, 1.80), m["sign_panel"])

    # East Wing: Wedding & Records Reception Desk + Grand Walnut Ceremonial Staircase
    b.box((7.20, 0.54, 4.20), (3.20, 1.00, 0.90), m["walnut"], solid=True)
    b.box((7.20, 1.06, 4.20), (3.32, 0.08, 1.02), m["marble"])
    # Ceremonial straight walnut stair along north-east hall wall rising to closed upper courtroom floor
    for st in range(14):
        sy = FLOOR_Y + (st + 1) * 0.28
        sx = 4.60 + st * 0.42
        b.box((sx, sy - 0.14, -5.60), (0.44, 0.28, 2.10), m["walnut"], solid=True)
    b.beam((4.40, 1.10, -4.55), (10.20, 4.30, -4.55), 0.10, 0.12, m["walnut"])

    # ---- EXTERIOR COURTHOUSE GREEN LAMP POSTS, NOTICE BOARD & BENCH ----
    # Twin bronze civic globe lamp posts flanking the front portico
    for lx in (-6.40, 6.40):
        b.box((lx, 0.35, 10.65), (0.46, 0.70, 0.46), m["limestone_dark"], solid=True)
        b.box((lx, 1.85, 10.65), (0.14, 2.40, 0.14), m["bronze"], solid=True)
        b.box((lx, 3.22, 10.65), (0.40, 0.40, 0.40), m["lamp"])

    # Front-west Courthouse Green events notice cabinet (`sign_panel`, 1.60 x 0.90 m)
    NX, NZ = -8.90, 10.45
    for sx in (-0.88, 0.88):
        b.box((NX + sx, 1.10, NZ), (0.14, 2.20, 0.14), m["bronze"], solid=True)
    b.box((NX, 1.52, NZ), (1.76, 1.06, 0.14), m["bronze"], solid=True)
    b.box((NX, 1.52, NZ + 0.075), (1.60, 0.90, 0.04), m["sign_panel"])
    b.box((NX, 2.14, NZ), (2.00, 0.14, 0.38), m["copper"])

    # Front-east grounded limestone-and-oak bench (with solid iron backrest stanchions)
    BX, BZ = 8.90, 10.45
    for sx in (-0.75, 0.75):
        b.box((BX + sx, 0.24, BZ), (0.10, 0.48, 0.44), m["iron"])
        b.box((BX + sx, 0.68, BZ - 0.19), (0.06, 0.46, 0.06), m["iron"])
    b.box((BX, 0.49, BZ), (1.90, 0.07, 0.44), m["walnut"], solid=True)
    b.box((BX, 0.80, BZ - 0.16), (1.90, 0.26, 0.055), m["walnut"])

    parts = [b.seen, b.solid]
    record = oc.export(
        b.name,
        parts,
        notes="Damhead 1878 Historic County Courthouse: 25x17m limestone & brick civic landmark with 4-column portico, 4-faced clock tower, copper cupola & county flag.",
    )
    col_obj = bpy.data.objects.get("solid-colonly")
    if col_obj is not None:
        col_obj.hide_render = True
        col_obj.hide_viewport = True
    oc.preview(b.name, record["size_m"])


if __name__ == "__main__":
    build()
