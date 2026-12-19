"""Standing List Round 8: Damhead Church, 1822 Upper Street (`damhead_church`).

Design sheet: staging/gemini/design_damhead_church.md
1822 Federal / early-Midwest historic red-brick and dressed Indiana-limestone church for
Damhead's Upper Street (`11.6 x 17.6 m` nave + `4.6 x 4.6 m` engaged front bell tower rising
through a white timber louvered lantern to an `18.9 m` verdigris-copper steeple).

  * Origin on ground at middle (y = 0.00 m), +Z Upper Street front, -Z churchyard/lake rear.
  * Step-free entry throughout nave (`FLOOR_Y = 0.04 m`): open 1.80 x 2.55 m tower double
    doors, open 2.00 x 2.80 m inner vestibule-to-nave arch, and open 1.20 x 2.25 m rear NE
    churchyard door. Two broad steps ascend to the raised 0.40 m chancel.
  * Walkable sanctuary: burgundy center runner, 14 walnut pews (7 per side), keystoned warm
    amber-lit arched side windows, raised chancel with altar/cloth/brass cross, pulpit,
    lectern, walnut & brass pipe organ case, oak tie-beams, and 6 brass chandeliers.
  * Blank `sign_panel` faces only (zero text): limestone tower date/name tablet above front
    pediment and front-west glazed churchyard notice board.
  * 2 parts: `damhead_church` + `solid-colonly`.

Run with:  python3 art/build.py damhead_church
Writes mods/base/models/damhead_church.glb, art/data/damhead_church_{front,back}.png & .json.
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
    "brick": "#8d4336",
    "limestone": "#d6cfc0",
    "limestone_dark": "#a9a190",
    "slate": "#363c44",
    "trim_white": "#f2eee4",
    "copper": "#4e7c6d",
    "door_navy": "#243546",
    "floor_oak": "#8c6642",
    "walnut": "#4f3422",
    "plaster": "#ece6d8",
    "runner": "#7d2927",
    "cloth": "#f4f0e6",
    "brass": "#c8a040",
    "iron": "#2b2f35",
    "glass_amber": "#d8c494",
    "louver_dark": "#2c343a",
    "lamp": "#f8e9b8",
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


def _tall_window(b, axis, fixed, center, y0, y1, width, thick, m):
    """Tall Federal keystoned sanctuary window with limestone sill, architrave & warm glass."""
    ym = 0.5 * (y0 + y1)
    yh = y1 - y0
    fw = 0.08
    fd = thick + 0.08
    if axis == "x":
        b.box((center, ym, fixed), (width - 0.12, yh - 0.12, 0.055), m["glass_amber"], solid=True)
        b.box((center, y1 - fw / 2, fixed), (width, fw, fd), m["trim_white"])
        b.box((center, y0 + fw / 2, fixed), (width, fw, fd), m["trim_white"])
        b.box((center - width / 2 + fw / 2, ym, fixed), (fw, yh - 2 * fw, fd), m["trim_white"])
        b.box((center + width / 2 - fw / 2, ym, fixed), (fw, yh - 2 * fw, fd), m["trim_white"])
        b.box((center, ym, fixed), (0.045, yh - 2 * fw, 0.08), m["trim_white"])
        b.box((center, y0 + yh * 0.42, fixed), (width - 2 * fw, 0.045, 0.08), m["trim_white"])
        b.box((center, y0 + yh * 0.74, fixed), (width - 2 * fw, 0.045, 0.08), m["trim_white"])
        # Dressed limestone sill & stepped keystone lintel
        b.box((center, y0 - 0.06, fixed), (width + 0.24, 0.12, fd + 0.10), m["limestone"])
        b.box((center, y1 + 0.09, fixed), (width + 0.22, 0.18, fd + 0.08), m["limestone"])
        b.box((center, y1 + 0.14, fixed), (0.26, 0.28, fd + 0.14), m["limestone"])
    else:
        b.box((fixed, ym, center), (0.055, yh - 0.12, width - 0.12), m["glass_amber"], solid=True)
        b.box((fixed, y1 - fw / 2, center), (fd, fw, width), m["trim_white"])
        b.box((fixed, y0 + fw / 2, center), (fd, fw, width), m["trim_white"])
        b.box((fixed, ym, center - width / 2 + fw / 2), (fd, yh - 2 * fw, fw), m["trim_white"])
        b.box((fixed, ym, center + width / 2 - fw / 2), (fd, yh - 2 * fw, fw), m["trim_white"])
        b.box((fixed, ym, center), (0.08, yh - 2 * fw, 0.045), m["trim_white"])
        b.box((fixed, y0 + yh * 0.42, center), (0.08, 0.045, width - 2 * fw), m["trim_white"])
        b.box((fixed, y0 + yh * 0.74, center), (0.08, 0.045, width - 2 * fw), m["trim_white"])
        b.box((fixed, y0 - 0.06, center), (fd + 0.10, 0.12, width + 0.24), m["limestone"])
        b.box((fixed, y1 + 0.09, center), (fd + 0.08, 0.18, width + 0.22), m["limestone"])
        b.box((fixed, y1 + 0.14, center), (fd + 0.14, 0.28, 0.26), m["limestone"])


def _quoins(b, cx, cz, y0, y1, m):
    """Alternating dressed Indiana-limestone corner quoins along a vertical building corner."""
    y = y0 + 0.28
    idx = 0
    while y < y1 - 0.24:
        sx = 0.44 if (idx % 2 == 0) else 0.28
        sz = 0.28 if (idx % 2 == 0) else 0.44
        b.box((cx, y, cz), (sx, 0.30, sz), m["limestone"])
        y += 0.68
        idx += 1


def build():
    oc.reset()
    shiny = ("glass_amber", "brass", "lamp", "copper")
    m = {k: oc.mat(k, v, rough=0.34 if k in shiny else 0.88) for k, v in COLOURS.items()}
    # Warm sunlit glow on sanctuary amber glass and chandeliers
    for role, col, strength in (
        ("glass_amber", (0.95, 0.84, 0.56, 1.0), 0.55),
        ("lamp", (1.00, 0.90, 0.65, 1.0), 1.80),
    ):
        bsdf = m[role].node_tree.nodes.get("Principled BSDF")
        for inp in ("Emission Color", "Emission"):
            if inp in bsdf.inputs:
                bsdf.inputs[inp].default_value = col
                break
        if "Emission Strength" in bsdf.inputs:
            bsdf.inputs["Emission Strength"].default_value = strength

    b = Build("damhead_church")
    b.first = m["brick"]

    # ---- Dimensions ----
    T = 0.40
    FLOOR_Y = 0.04
    PLINTH_H = 0.85
    EAVE_Y = 6.40
    RIDGE_Y = 9.80

    # Nave: 11.60 x 17.60 m
    NX0, NX1 = -5.80, 5.80
    NZ0, NZ1 = -9.60, 8.00

    # Engaged Front Bell Tower: 4.60 x 4.60 m (projects 2.80 m south of nave)
    TX0, TX1 = -2.30, 2.30
    TZ0, TZ1 = 6.20, 10.80
    TOWER_BRICK_TOP = 12.60

    # ---- Flush Ground Aprons & Interior Floors ----
    # Front Upper Street entry walk & forecourt (non-overlapping tiles)
    b.box((0.0, 0.02, 11.05), (5.20, 0.04, 1.20), m["limestone_dark"])
    b.box((-4.25, 0.02, 9.25), (3.40, 0.04, 2.50), m["limestone_dark"])
    b.box((4.25, 0.02, 9.25), (3.40, 0.04, 2.50), m["limestone_dark"])
    # Rear churchyard vestry door pad (-Z)
    b.box((3.60, 0.02, NZ0 - 0.65), (2.40, 0.04, 1.30), m["limestone_dark"])

    # Nave & vestibule oak plank floor
    b.box((0.0, FLOOR_Y / 2, 0.5 * (NZ0 + NZ1)), (NX1 - NX0 - 0.12, FLOOR_Y, NZ1 - NZ0 - 0.12), m["floor_oak"])
    b.box((0.0, FLOOR_Y / 2, 0.5 * (NZ1 + TZ1)), (TX1 - TX0 - 0.12, FLOOR_Y, TZ1 - NZ1 + 0.30), m["floor_oak"])
    # Burgundy aisle runner down the nave center
    b.box((0.0, FLOOR_Y + 0.02, 0.25), (1.70, 0.036, 12.60), m["runner"])

    # ---- DRESSED LIMESTONE BASE PLINTH (y = 0..0.85 m) ----
    b.box((NX0 + T / 2, PLINTH_H / 2, 0.5 * (NZ0 + NZ1)), (T + 0.10, PLINTH_H, NZ1 - NZ0 + 0.10), m["limestone"], solid=True)
    b.box((NX1 - T / 2, PLINTH_H / 2, 0.5 * (NZ0 + NZ1)), (T + 0.10, PLINTH_H, NZ1 - NZ0 + 0.10), m["limestone"], solid=True)
    # Rear north plinth splits at NE vestry door (x = 3.00..4.20)
    b.box((0.5 * (NX0 + 2.98), PLINTH_H / 2, NZ0 + T / 2), (2.98 - NX0 + 0.06, PLINTH_H, T + 0.10), m["limestone"], solid=True)
    b.box((0.5 * (4.22 + NX1), PLINTH_H / 2, NZ0 + T / 2), (NX1 - 4.22 + 0.06, PLINTH_H, T + 0.10), m["limestone"], solid=True)
    # South nave plinth flanking the tower
    b.box((0.5 * (NX0 + TX0), PLINTH_H / 2, NZ1 - T / 2), (TX0 - NX0 + 0.08, PLINTH_H, T + 0.10), m["limestone"], solid=True)
    b.box((0.5 * (TX1 + NX1), PLINTH_H / 2, NZ1 - T / 2), (NX1 - TX1 + 0.08, PLINTH_H, T + 0.10), m["limestone"], solid=True)
    # Tower plinth (splits at front double door x = -0.92..+0.92)
    b.box((TX0 + T / 2, PLINTH_H / 2, 0.5 * (NZ1 + TZ1)), (T + 0.10, PLINTH_H, TZ1 - NZ1 + 0.10), m["limestone"], solid=True)
    b.box((TX1 - T / 2, PLINTH_H / 2, 0.5 * (NZ1 + TZ1)), (T + 0.10, PLINTH_H, TZ1 - NZ1 + 0.10), m["limestone"], solid=True)
    b.box((0.5 * (TX0 - 0.92), PLINTH_H / 2, TZ1 - T / 2), (-0.92 - TX0 + 0.06, PLINTH_H, T + 0.10), m["limestone"], solid=True)
    b.box((0.5 * (0.92 + TX1), PLINTH_H / 2, TZ1 - T / 2), (TX1 - 0.92 + 0.06, PLINTH_H, T + 0.10), m["limestone"], solid=True)
    # Continuous watertable cap ledge along nave sides
    for sx in (NX0 - 0.06, NX1 + 0.06):
        b.box((sx, PLINTH_H + 0.04, 0.5 * (NZ0 + NZ1)), (0.14, 0.09, NZ1 - NZ0 + 0.22), m["limestone"])

    # ---- NAVE BRICK WALLS ----
    # West & East long walls: 4 tall sanctuary windows each
    win_zs = (-6.60, -2.80, 1.00, 4.80)
    side_ops = [(z - 0.72, z + 0.72, 1.55, 4.95) for z in win_zs]
    _wall_with_openings(b, "z", NX0 + T / 2, NZ0, NZ1, PLINTH_H, EAVE_Y, T, m["brick"], side_ops)
    _wall_with_openings(b, "z", NX1 - T / 2, NZ0, NZ1, PLINTH_H, EAVE_Y, T, m["brick"], side_ops)
    for z in win_zs:
        _tall_window(b, "z", NX0 + T / 2, z, 1.55, 4.95, 1.44, T, m)
        _tall_window(b, "z", NX1 - T / 2, z, 1.55, 4.95, 1.44, T, m)

    # North chancel wall (z = NZ0 + T/2): central tall chancel window + NE rear vestry door
    north_ops = [
        (-0.85, 0.85, 2.35, 5.25),          # high chancel window above pipe organ / altar
        (3.00, 4.20, FLOOR_Y, 2.29),        # open step-free rear churchyard door
    ]
    _wall_with_openings(b, "x", NZ0 + T / 2, NX0, NX1, PLINTH_H, EAVE_Y, T, m["brick"], north_ops)
    _tall_window(b, "x", NZ0 + T / 2, 0.0, 2.35, 5.25, 1.70, T, m)
    # Rear door jambs & limestone hood
    b.box((2.96, 1.16, NZ0 + T / 2), (0.09, 2.25, T + 0.08), m["door_navy"])
    b.box((4.24, 1.16, NZ0 + T / 2), (0.09, 2.25, T + 0.08), m["door_navy"])
    b.box((3.60, 2.38, NZ0 - 0.10), (1.60, 0.16, T + 0.42), m["limestone"])

    # South nave wall (z = NZ1 - T/2): open inner archway into tower vestibule + flanking windows
    south_ops = [
        (-4.70, -3.50, 1.65, 4.75),
        (-1.00, 1.00, FLOOR_Y, 2.84),       # wide open vestibule-to-nave archway
        (3.50, 4.70, 1.65, 4.75),
    ]
    _wall_with_openings(b, "x", NZ1 - T / 2, NX0, NX1, PLINTH_H, EAVE_Y, T, m["brick"], south_ops)
    # Fill inner vestibule cheek walls from FLOOR_Y to PLINTH_H
    _seg(b, "x", NZ1 - T / 2, TX0 + T, -1.00, FLOOR_Y, PLINTH_H, T, m["plaster"])
    _seg(b, "x", NZ1 - T / 2, 1.00, TX1 - T, FLOOR_Y, PLINTH_H, T, m["plaster"])
    _tall_window(b, "x", NZ1 - T / 2, -4.10, 1.65, 4.75, 1.20, T, m)
    _tall_window(b, "x", NZ1 - T / 2, 4.10, 1.65, 4.75, 1.20, T, m)
    b.box((-1.05, 1.44, NZ1 - T / 2), (0.10, 2.80, T + 0.06), m["trim_white"])
    b.box((1.05, 1.44, NZ1 - T / 2), (0.10, 2.80, T + 0.06), m["trim_white"])
    b.box((0.0, 2.89, NZ1 - T / 2), (2.20, 0.12, T + 0.06), m["trim_white"])

    # Nave limestone corner quoins & eaves cornice band
    for cx, cz in ((NX0, NZ0), (NX1, NZ0), (NX0, NZ1), (NX1, NZ1)):
        _quoins(b, cx, cz, PLINTH_H, EAVE_Y, m)
    for sx in (NX0 - 0.12, NX1 + 0.12):
        b.box((sx, EAVE_Y - 0.12, 0.5 * (NZ0 + NZ1)), (0.28, 0.24, NZ1 - NZ0 + 0.36), m["limestone"])

    # Nave gables (north & south) + round limestone gable oculus on rear north gable
    b.gable((0.0, EAVE_Y, NZ0 + T / 2), (NX1 - NX0, T), RIDGE_Y - EAVE_Y, m["brick"], ridge="z", ends=m["brick"], solid=True)
    b.gable((0.0, EAVE_Y, NZ1 - T / 2), (NX1 - NX0, T), RIDGE_Y - EAVE_Y, m["brick"], ridge="z", ends=m["brick"], solid=True)
    b.box((0.0, EAVE_Y + 1.45, NZ0 - 0.04), (1.10, 1.10, 0.12), m["limestone"])
    b.box((0.0, EAVE_Y + 1.45, NZ0 - 0.08), (0.76, 0.76, 0.07), m["glass_amber"])

    # Nave flat plaster ceiling + exposed oak tie-beams & 6 hanging brass chandeliers
    b.box((0.0, EAVE_Y - 0.10, 0.5 * (NZ0 + NZ1)), (NX1 - NX0 - 0.36, 0.14, NZ1 - NZ0 - 0.36), m["plaster"])
    for tz in (-5.60, -2.00, 1.60, 5.20):
        b.box((0.0, EAVE_Y - 0.28, tz), (NX1 - NX0 - 0.72, 0.22, 0.20), m["walnut"])
    for cz in (-4.40, -0.20, 4.00):
        for cx in (-2.50, 2.50):
            b.box((cx, EAVE_Y - 1.10, cz), (0.045, 1.85, 0.045), m["iron"])
            b.box((cx, EAVE_Y - 2.02, cz), (0.56, 0.08, 0.56), m["brass"])
            b.box((cx, EAVE_Y - 1.92, cz), (0.42, 0.18, 0.42), m["lamp"])

    # Nave pitched Welsh-slate gable roof (solid=True slopes) + limestone gable coping
    ov_x, ov_z = 0.46, 0.40
    z_mid = 0.5 * (NZ0 + NZ1)
    roof_len = (NZ1 - NZ0) + 2 * ov_z
    b.beam((NX0 - ov_x, EAVE_Y - 0.18, z_mid), (0.0, RIDGE_Y + 0.10, z_mid), roof_len, 0.20, m["slate"], solid=True)
    b.beam((NX1 + ov_x, EAVE_Y - 0.18, z_mid), (0.0, RIDGE_Y + 0.10, z_mid), roof_len, 0.20, m["slate"], solid=True)
    b.box((0.0, RIDGE_Y + 0.20, z_mid), (0.28, 0.16, roof_len + 0.04), m["limestone"])
    for bz in (NZ0 - ov_z + 0.06, NZ1 + ov_z - 0.06):
        b.beam((NX0 - ov_x, EAVE_Y - 0.14, bz), (0.0, RIDGE_Y + 0.14, bz), 0.16, 0.24, m["limestone"])
        b.beam((NX1 + ov_x, EAVE_Y - 0.14, bz), (0.0, RIDGE_Y + 0.14, bz), 0.16, 0.24, m["limestone"])

    # ---- ENGAGED FRONT BELL TOWER (x -2.30..+2.30, z +6.20..+10.80) ----
    # Vestibule lower tower walls (y = 0.85..6.40) + solid upper shaft (y = 6.40..12.60)
    t_front_ops = [(-0.90, 0.90, FLOOR_Y, 2.59)]
    _wall_with_openings(b, "x", TZ1 - T / 2, TX0, TX1, PLINTH_H, EAVE_Y, T, m["brick"], t_front_ops)
    # Tower side walls (z = NZ1..TZ1) with side vestibule windows
    t_side_ops = [(8.85, 9.75, 1.65, 3.35)]
    _wall_with_openings(b, "z", TX0 + T / 2, NZ1, TZ1, PLINTH_H, EAVE_Y, T, m["brick"], t_side_ops)
    _wall_with_openings(b, "z", TX1 - T / 2, NZ1, TZ1, PLINTH_H, EAVE_Y, T, m["brick"], t_side_ops)
    _tall_window(b, "z", TX0 + T / 2, 9.30, 1.65, 3.35, 0.90, T, m)
    _tall_window(b, "z", TX1 - T / 2, 9.30, 1.65, 3.35, 0.90, T, m)
    # Vestibule ceiling at y = 4.20 m
    b.box((0.0, 4.20, 0.5 * (NZ1 + TZ1)), (TX1 - TX0 - 0.30, 0.18, TZ1 - NZ1 + 0.10), m["plaster"], solid=True)

    # Classical limestone entrance portal surround & pinned-open navy double doors
    b.box((-1.06, 1.38, TZ1 + 0.06), (0.28, 2.72, 0.24), m["limestone"])
    b.box((1.06, 1.38, TZ1 + 0.06), (0.28, 2.72, 0.24), m["limestone"])
    b.box((0.0, 2.84, TZ1 + 0.10), (2.68, 0.24, 0.32), m["limestone"])
    # Pediment cap over entrance
    b.gable((0.0, 2.96, TZ1 + 0.10), (2.68, 0.32), 0.58, m["limestone"], ridge="z", ends=m["limestone"], solid=False)
    # Open navy double doors folded back neatly against vestibule interior jambs
    b.box((-0.86, 1.30, TZ1 - 0.65), (0.07, 2.48, 0.86), m["door_navy"])
    b.box((0.86, 1.30, TZ1 - 0.65), (0.07, 2.48, 0.86), m["door_navy"])
    # Twin brass wall lanterns flanking the tower portal
    for lx in (-1.52, 1.52):
        b.box((lx, 2.25, TZ1 + 0.09), (0.14, 0.16, 0.16), m["iron"])
        b.box((lx, 2.20, TZ1 + 0.18), (0.16, 0.28, 0.16), m["lamp"])

    # Blank carved limestone date/name tablet (`sign_panel`, 2.10 x 0.44 m) proudly above portal pediment
    b.box((0.0, 4.18, TZ1 + 0.05), (2.28, 0.58, 0.08), m["limestone"])
    b.box((0.0, 4.18, TZ1 + 0.095), (2.10, 0.44, 0.045), m["sign_panel"])
    # Upper front tower gallery window cleanly mounted on tower front face (zero brick bleed)
    gw_y0, gw_y1, gw_w = 5.05, 6.85, 1.24
    gw_ym, gw_yh = 0.5 * (gw_y0 + gw_y1), gw_y1 - gw_y0
    b.box((0.0, gw_ym, TZ1 + 0.045), (gw_w - 0.14, gw_yh - 0.14, 0.05), m["glass_amber"])
    b.box((0.0, gw_y1 - 0.04, TZ1 + 0.055), (gw_w, 0.08, 0.09), m["trim_white"])
    b.box((0.0, gw_y0 + 0.04, TZ1 + 0.055), (gw_w, 0.08, 0.09), m["trim_white"])
    b.box((-gw_w / 2 + 0.04, gw_ym, TZ1 + 0.055), (0.08, gw_yh - 0.16, 0.09), m["trim_white"])
    b.box((gw_w / 2 - 0.04, gw_ym, TZ1 + 0.055), (0.08, gw_yh - 0.16, 0.09), m["trim_white"])
    b.box((0.0, gw_ym, TZ1 + 0.075), (0.045, gw_yh - 0.16, 0.045), m["trim_white"])
    b.box((0.0, gw_ym, TZ1 + 0.075), (gw_w - 0.16, 0.045, 0.045), m["trim_white"])
    b.box((0.0, gw_y0 - 0.06, TZ1 + 0.07), (gw_w + 0.24, 0.12, 0.16), m["limestone"])
    b.box((0.0, gw_y1 + 0.09, TZ1 + 0.06), (gw_w + 0.22, 0.18, 0.14), m["limestone"])
    b.box((0.0, gw_y1 + 0.14, TZ1 + 0.09), (0.26, 0.28, 0.18), m["limestone"])

    # Upper brick bell-tower shaft (y = 6.40..12.60 m, solid mass above vestibule)
    t_cz = 0.5 * (TZ0 + TZ1)
    b.box((0.0, 0.5 * (EAVE_Y + TOWER_BRICK_TOP), t_cz), (TX1 - TX0, TOWER_BRICK_TOP - EAVE_Y, TZ1 - TZ0), m["brick"], solid=True)
    # Limestone quoins up all 4 corners of the tower
    for cx, cz in ((TX0, TZ1), (TX1, TZ1)):
        _quoins(b, cx, cz, PLINTH_H, TOWER_BRICK_TOP - 0.30, m)
    for cx, cz in ((TX0, TZ0), (TX1, TZ0)):
        _quoins(b, cx, cz, RIDGE_Y - 0.40, TOWER_BRICK_TOP - 0.30, m)
    # Mid-tower limestone belt course (y = 9.40) & top cornice (y = 12.60)
    b.box((0.0, 9.45, t_cz), (TX1 - TX0 + 0.24, 0.24, TZ1 - TZ0 + 0.24), m["limestone"])
    b.box((0.0, TOWER_BRICK_TOP, t_cz), (TX1 - TX0 + 0.44, 0.34, TZ1 - TZ0 + 0.44), m["limestone"])
    # Tall louvered belfry openings on all 4 upper brick tower faces (y = 9.9..12.0)
    for fz in (TZ1 + 0.03, TZ0 - 0.03):
        b.box((0.0, 10.95, fz), (1.36, 2.04, 0.07), m["limestone"])
        b.box((0.0, 10.95, fz + (0.035 if fz > t_cz else -0.035)), (1.10, 1.82, 0.05), m["louver_dark"])
    for fx in (TX0 - 0.03, TX1 + 0.03):
        b.box((fx, 10.95, t_cz), (0.07, 2.04, 1.36), m["limestone"])
        b.box((fx + (-0.035 if fx < 0 else 0.035), 10.95, t_cz), (0.05, 1.82, 1.10), m["louver_dark"])

    # ---- WHITE TIMBER BELFRY LANTERN & VERDIGRIS-COPPER STEEPLE (y = 12.75..18.90 m) ----
    # Stepped white timber drum base
    b.box((0.0, 13.08, t_cz), (3.40, 0.66, 3.40), m["trim_white"], solid=True)
    b.box((0.0, 13.48, t_cz), (3.58, 0.14, 3.58), m["trim_white"])
    # Open 8-post / corner-pier white timber lantern stage with hanging bronze bell visible inside!
    for sx in (-1.22, 1.22):
        for sz in (-1.22, 1.22):
            b.box((sx, 14.32, t_cz + sz), (0.30, 1.56, 0.30), m["trim_white"])
    # Lantern corner railings & hanging bronze church bell
    b.box((0.0, 13.78, t_cz + 1.22), (2.16, 0.44, 0.08), m["trim_white"])
    b.box((0.0, 13.78, t_cz - 1.22), (2.16, 0.44, 0.08), m["trim_white"])
    b.box((-1.22, 13.78, t_cz), (0.08, 0.44, 2.16), m["trim_white"])
    b.box((1.22, 13.78, t_cz), (0.08, 0.44, 2.16), m["trim_white"])
    b.box((0.0, 14.48, t_cz), (0.58, 0.52, 0.58), m["brass"])
    b.box((0.0, 14.16, t_cz), (0.80, 0.24, 0.80), m["brass"])
    # Lantern upper cornice & smooth tapered verdigris-copper spire (clean watertight prism!)
    b.box((0.0, 15.18, t_cz), (3.24, 0.22, 3.24), m["trim_white"])
    b.seen.prism((0.0, -t_cz, 15.29, 2.72, 2.72), (0.0, -t_cz, 18.42, 0.14, 0.14), m["copper"])
    b.solid.prism((0.0, -t_cz, 15.29, 2.72, 2.72), (0.0, -t_cz, 18.42, 0.14, 0.14), b.first)
    # Brass spire cross/finial orb reaching 18.96 m
    b.box((0.0, 18.68, t_cz), (0.07, 0.56, 0.07), m["brass"])
    b.box((0.0, 18.70, t_cz), (0.36, 0.07, 0.07), m["brass"])
    b.box((0.0, 18.46, t_cz), (0.20, 0.20, 0.20), m["brass"])

    # ---- WALKABLE SANCTUARY INTERIOR ----
    # Raised chancel platform (z = -9.20..-6.00, top y = 0.40 m) + 2 broad center steps
    b.box((0.0, 0.20, -7.60), (NX1 - NX0 - 0.82, 0.40, 3.20), m["floor_oak"], solid=True)
    b.box((0.0, 0.20, -5.96), (NX1 - NX0 - 0.82, 0.40, 0.10), m["limestone"])
    b.box((0.0, 0.13, -5.66), (4.00, 0.22, 0.52), m["limestone"], solid=True)
    b.box((0.0, 0.07, -5.24), (4.00, 0.10, 0.36), m["limestone"], solid=True)

    # Communion table / altar with cloth & brass cross
    b.box((0.0, 0.86, -7.65), (2.20, 0.92, 0.95), m["walnut"], solid=True)
    b.box((0.0, 1.35, -7.65), (2.28, 0.08, 1.02), m["cloth"])
    b.box((0.0, 1.78, -7.75), (0.07, 0.78, 0.07), m["brass"])
    b.box((0.0, 1.96, -7.75), (0.44, 0.07, 0.07), m["brass"])

    # West walnut pulpit & east lectern
    b.box((-3.30, 0.96, -6.55), (1.05, 1.12, 0.92), m["walnut"], solid=True)
    b.box((-3.30, 1.56, -6.55), (1.16, 0.10, 1.00), m["walnut"])
    b.box((3.25, 0.94, -6.55), (0.64, 1.08, 0.56), m["walnut"], solid=True)
    b.box((3.25, 1.52, -6.55), (0.72, 0.08, 0.62), m["brass"])

    # North-wall walnut & brass pipe-organ case (under central chancel window, clear of NE door)
    b.box((0.0, 1.25, -8.85), (3.80, 1.70, 0.66), m["walnut"], solid=True)
    for px in (-1.45, -1.05, -0.65, -0.25, 0.25, 0.65, 1.05, 1.45):
        ph = 1.75 - 0.28 * abs(px)
        b.box((px, 2.10 + ph / 2, -8.70), (0.14, ph, 0.14), m["brass"])

    # 14 dark-walnut pews (7 rows each side, clear 2.10 m center aisle & 1.05 m side walks)
    for side in (-1.0, 1.0):
        px = side * 2.85
        for row in range(7):
            pz = -3.80 + row * 1.48
            b.box((px, 0.45, pz), (3.50, 0.08, 0.46), m["walnut"], solid=True)
            b.box((px, 0.74, pz + 0.22), (3.50, 0.54, 0.07), m["walnut"])
            for ex in (-1.70, 1.70):
                b.box((px + ex, 0.48, pz + 0.03), (0.09, 0.88, 0.52), m["walnut"])

    # ---- EXTERIOR UPPER STREET CHURCHYARD WALLS, NOTICE BOARD & BENCH ----
    # Low dressed-limestone wing walls with corner piers flanking front walk
    for side in (-1.0, 1.0):
        b.box((side * 4.15, 0.44, 10.65), (3.10, 0.88, 0.36), m["limestone"], solid=True)
        b.box((side * 4.15, 0.92, 10.65), (3.22, 0.10, 0.46), m["limestone_dark"])
        for pier_x in (side * 2.55, side * 5.72):
            b.box((pier_x, 0.62, 10.65), (0.56, 1.24, 0.56), m["limestone"], solid=True)
            b.box((pier_x, 1.29, 10.65), (0.68, 0.12, 0.68), m["limestone_dark"])

    # Front-west glazed oak & limestone churchyard notice board (`sign_panel`, 1.45 x 0.85 m)
    NXB, NZB = -4.20, 9.60
    for sx in (-0.80, 0.80):
        b.box((NXB + sx, 1.05, NZB), (0.14, 2.10, 0.14), m["walnut"], solid=True)
    b.box((NXB, 1.46, NZB), (1.62, 1.00, 0.12), m["walnut"], solid=True)
    b.box((NXB, 1.46, NZB + 0.065), (1.45, 0.85, 0.04), m["sign_panel"])
    b.box((NXB, 2.04, NZB), (1.84, 0.14, 0.36), m["copper"])

    # Front-east grounded oak-and-iron churchyard bench (solid backrest stanchions)
    BX, BZ = 4.20, 9.60
    for sx in (-0.68, 0.68):
        b.box((BX + sx, 0.23, BZ), (0.06, 0.46, 0.42), m["iron"])
        b.box((BX + sx, 0.66, BZ - 0.18), (0.055, 0.44, 0.055), m["iron"])
    b.box((BX, 0.48, BZ), (1.72, 0.06, 0.40), m["walnut"], solid=True)
    b.box((BX, 0.78, BZ - 0.15), (1.72, 0.26, 0.05), m["walnut"])

    parts = [b.seen, b.solid]
    record = oc.export(
        b.name,
        parts,
        notes="Damhead 1822 historic brick-and-limestone Upper Street church with bell tower and copper steeple.",
    )
    col_obj = bpy.data.objects.get("solid-colonly")
    if col_obj is not None:
        col_obj.hide_render = True
        col_obj.hide_viewport = True
    oc.preview(b.name, record["size_m"])


if __name__ == "__main__":
    build()
