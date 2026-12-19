"""Standing List Round 8: Tolvermill Village Schoolroom 1852 / 2008 (`mill_schoolroom`).

Design sheet: staging/gemini/design_mill_schoolroom.md
1852 white-clapboard one-room village schoolhouse behind Tolvermill Church (`7.2 x 9.0 m`
with projecting `3.6 x 1.6 m` gabled cloakroom porch, open louvered ridge bellcote with bronze
school bell, and NW brick stove chimney), joined cleanly on the east by a recessed `6.2 x 7.2 m`
2008 vertical-cedar & glass classroom addition under a dark standing-seam shed roof so forty
pupils fit without altering the 1852 silhouette.

  * Origin on ground at middle (y = 0.00 m), +Z front to the church lane, -Z rear playground.
  * Step-free flush timber floor (y = 0.04 m) throughout: open 1.35 x 2.25 m front porch door,
    open 1.50 x 2.30 m inner schoolroom doorway, open 2.40 x 2.50 m passage linking the 1852
    and 2008 rooms, and open 1.20 x 2.20 m rear yard door under a steel rain hood.
  * Blank `sign_panel` role faces only (zero text): porch gable date/name tablet, freestanding
    front-east covered notice kiosk, and 2008 wing front plaque.
  * 2 parts: `mill_schoolroom` + `solid-colonly`.

Run with:  python3 art/build.py mill_schoolroom
Writes mods/base/models/mill_schoolroom.glb, art/data/mill_schoolroom_{front,back}.png & .json.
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
    "boards": "#e9e3d6",
    "trim": "#faf7f0",
    "stone": "#7d786e",
    "cedar": "#9d683f",
    "cedar_dark": "#72492a",
    "slate": "#383f47",
    "seam_roof": "#2f434a",
    "door_green": "#264b3b",
    "brick_chimney": "#8e4637",
    "floor_oak": "#9f764b",
    "floor_modern": "#b99c72",
    "plaster": "#ebe6da",
    "chalkboard": "#254436",
    "desk_wood": "#7c5534",
    "birch": "#c9ad84",
    "iron": "#2c3036",
    "brass": "#c89e3c",
    "concrete": "#98948b",
    "glass": "#4b6978",
    "lamp": "#f6e7b8",
    "book_a": "#8c352f",
    "book_b": "#2f5778",
    "book_c": "#466e46",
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
    """Build a solid wall with rectangular openings cleanly (zero overlaps, closed boxes)."""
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


def _window(b, axis, fixed, center, y0, y1, width, thick, m, cross_v=1, cross_h=1, sill=True):
    """Crisp framed glazed window with perimeter trim, mullions, and optional stone sill."""
    ym = 0.5 * (y0 + y1)
    yh = y1 - y0
    fw = 0.06
    fd = thick + 0.06
    if axis == "x":
        b.box((center, ym, fixed), (width - 0.08, yh - 0.08, 0.05), m["glass"], solid=True)
        b.box((center, y1 - fw / 2, fixed), (width, fw, fd), m["trim"])
        b.box((center, y0 + fw / 2, fixed), (width, fw, fd), m["trim"])
        b.box((center - width / 2 + fw / 2, ym, fixed), (fw, yh - 2 * fw, fd), m["trim"])
        b.box((center + width / 2 - fw / 2, ym, fixed), (fw, yh - 2 * fw, fd), m["trim"])
        for i in range(1, cross_v + 1):
            px = center - width / 2 + width * i / (cross_v + 1)
            b.box((px, ym, fixed), (0.04, yh - 2 * fw, 0.07), m["trim"])
        for j in range(1, cross_h + 1):
            py = y0 + yh * j / (cross_h + 1)
            b.box((center, py, fixed), (width - 2 * fw, 0.04, 0.07), m["trim"])
        if sill:
            b.box((center, y0 - 0.035, fixed), (width + 0.14, 0.07, fd + 0.08), m["stone"])
    else:
        b.box((fixed, ym, center), (0.05, yh - 0.08, width - 0.08), m["glass"], solid=True)
        b.box((fixed, y1 - fw / 2, center), (fd, fw, width), m["trim"])
        b.box((fixed, y0 + fw / 2, center), (fd, fw, width), m["trim"])
        b.box((fixed, ym, center - width / 2 + fw / 2), (fd, yh - 2 * fw, fw), m["trim"])
        b.box((fixed, ym, center + width / 2 - fw / 2), (fd, yh - 2 * fw, fw), m["trim"])
        for i in range(1, cross_v + 1):
            pz = center - width / 2 + width * i / (cross_v + 1)
            b.box((fixed, ym, pz), (0.07, yh - 2 * fw, 0.04), m["trim"])
        for j in range(1, cross_h + 1):
            py = y0 + yh * j / (cross_h + 1)
            b.box((fixed, py, center), (0.07, 0.04, width - 2 * fw), m["trim"])
        if sill:
            b.box((fixed, y0 - 0.035, center), (fd + 0.08, 0.07, width + 0.14), m["stone"])


def _door_frame(b, axis, fixed, center, y0, y1, width, thick, mat):
    """Wrap-around solid door jambs + header clear of wall faces."""
    ym = 0.5 * (y0 + y1)
    yh = y1 - y0
    jw = 0.08
    jd = thick + 0.07
    if axis == "x":
        b.box((center - width / 2 - jw / 2, ym, fixed), (jw, yh, jd), mat)
        b.box((center + width / 2 + jw / 2, ym, fixed), (jw, yh, jd), mat)
        b.box((center, y1 + jw / 2, fixed), (width + 2 * jw, jw, jd), mat)
    else:
        b.box((fixed, ym, center - width / 2 - jw / 2), (jd, yh, jw), mat)
        b.box((fixed, ym, center + width / 2 + jw / 2), (jd, yh, jw), mat)
        b.box((fixed, y1 + jw / 2, center), (jd, jw, width + 2 * jw), mat)


def _gable_wall(b, x0, x1, z_c, z_thick, y_base, y_peak, mat):
    """Closed triangular gable prism along Z using oc_game's watertight gable helper."""
    xm = 0.5 * (x0 + x1)
    b.gable((xm, y_base, z_c), (x1 - x0, z_thick), y_peak - y_base, mat, ridge="z", ends=mat, solid=True)


def _bench(b, cx, cz, length, facing_z, m):
    """Grounded oak waiting bench with solid iron leg frames and backrest stanchions."""
    sgn = 1.0 if facing_z >= 0 else -1.0
    seat_y = 0.45
    for sx in (-length * 0.38, length * 0.38):
        b.box((cx + sx, seat_y / 2, cz), (0.06, seat_y, 0.42), m["iron"])
        b.box((cx + sx, 0.66, cz - sgn * 0.18), (0.055, 0.44, 0.055), m["iron"])
    b.box((cx, seat_y + 0.025, cz), (length, 0.05, 0.38), m["desk_wood"], solid=True)
    b.box((cx, 0.76, cz - sgn * 0.15), (length, 0.24, 0.05), m["desk_wood"])


def build():
    oc.reset()
    shiny = ("glass", "brass", "lamp")
    m = {k: oc.mat(k, v, rough=0.30 if k in shiny else 0.88) for k, v in COLOURS.items()}
    # Subtle daylight sheen on glass & warm glow on lamps
    for role, col, strength in (
        ("glass", (0.45, 0.62, 0.70, 1.0), 0.18),
        ("lamp", (1.00, 0.90, 0.68, 1.0), 1.60),
    ):
        bsdf = m[role].node_tree.nodes.get("Principled BSDF")
        for inp in ("Emission Color", "Emission"):
            if inp in bsdf.inputs:
                bsdf.inputs[inp].default_value = col
                break
        if "Emission Strength" in bsdf.inputs:
            bsdf.inputs["Emission Strength"].default_value = strength

    b = Build("mill_schoolroom")
    b.first = m["boards"]

    # ---- Layout constants (game coords: +X east, +Y up, +Z south/front) ----
    T = 0.28
    FLOOR_Y = 0.04
    PLINTH_H = 0.52

    # 1852 Historic Schoolroom (West Wing)
    OX0, OX1 = -6.80, 0.40          # 7.20 m wide, center x = -3.20
    OCX = 0.5 * (OX0 + OX1)
    OZ0, OZ1 = -4.80, 4.20          # 9.00 m deep
    OEAVE = 3.80
    ORIDGE = 6.10

    # Front 1852 Cloakroom Porch
    PX0, PX1 = OCX - 1.80, OCX + 1.80   # -5.00 .. -1.40 (3.60 m wide)
    PZ1 = 5.80                          # projects 1.60 m south of OZ1
    PEAVE = 3.10
    PRIDGE = 4.30

    # 2008 Modern Classroom Addition (East Wing)
    NX0, NX1 = 0.40, 6.60           # 6.20 m wide, center x = +3.50
    NCX = 0.5 * (NX0 + NX1)
    NZ0, NZ1 = -4.60, 2.60          # 7.20 m deep (recessed 1.60 m behind historic front)
    NEAVE_W = 4.20                  # higher clerestory side along x = 0.40
    NEAVE_E = 3.25                  # east eave along x = 6.60

    # ---- Ground aprons & flush interior floors (non-overlapping tiles) ----
    b.box((-4.10, 0.02, 5.425), (5.40, 0.04, 2.45), m["concrete"])
    b.box((2.65, 0.02, 4.10), (8.10, 0.04, 3.00), m["concrete"])
    b.box((NCX, 0.02, NZ0 - 0.55), (2.40, 0.04, 1.10), m["concrete"])

    b.box((OCX, FLOOR_Y / 2, 0.5 * (OZ0 + OZ1)), (OX1 - OX0 - 0.04, FLOOR_Y, OZ1 - OZ0 - 0.04), m["floor_oak"])
    b.box((OCX, FLOOR_Y / 2, 0.5 * (OZ1 + PZ1)), (PX1 - PX0 - 0.04, FLOOR_Y, PZ1 - OZ1 + 0.08), m["floor_oak"])
    b.box((NCX, FLOOR_Y / 2, 0.5 * (NZ0 + NZ1)), (NX1 - NX0 + 0.04, FLOOR_Y, NZ1 - NZ0 - 0.04), m["floor_modern"])

    # ---- 1852 HISTORIC SCHOOLROOM WALLS ----
    # Stone plinth course around exterior perimeter
    b.box((OX0 + T / 2, PLINTH_H / 2, 0.5 * (OZ0 + OZ1)), (T + 0.06, PLINTH_H, OZ1 - OZ0 + 0.06), m["stone"], solid=True)
    b.box((OCX, PLINTH_H / 2, OZ0 + T / 2), (OX1 - OX0 + 0.06, PLINTH_H, T + 0.06), m["stone"], solid=True)
    b.box((0.5 * (OX0 + PX0), PLINTH_H / 2, OZ1 - T / 2), (PX0 - OX0 + 0.04, PLINTH_H, T + 0.06), m["stone"], solid=True)
    b.box((0.5 * (PX1 + OX1), PLINTH_H / 2, OZ1 - T / 2), (OX1 - PX1 + 0.04, PLINTH_H, T + 0.06), m["stone"], solid=True)
    b.box((PX0 + T / 2, PLINTH_H / 2, 0.5 * (OZ1 + PZ1)), (T + 0.06, PLINTH_H, PZ1 - OZ1 + 0.04), m["stone"], solid=True)
    b.box((PX1 - T / 2, PLINTH_H / 2, 0.5 * (OZ1 + PZ1)), (T + 0.06, PLINTH_H, PZ1 - OZ1 + 0.04), m["stone"], solid=True)
    b.box((0.5 * (PX0 + (OCX - 0.70)), PLINTH_H / 2, PZ1 - T / 2), ((OCX - 0.70) - PX0 + 0.04, PLINTH_H, T + 0.06), m["stone"], solid=True)
    b.box((0.5 * ((OCX + 0.70) + PX1), PLINTH_H / 2, PZ1 - T / 2), (PX1 - (OCX + 0.70) + 0.04, PLINTH_H, T + 0.06), m["stone"], solid=True)

    # West wall (x = OX0 + T/2): 3 tall historic 6-pane windows
    w_zs = (-2.70, -0.30, 2.10)
    west_ops = [(z - 0.65, z + 0.65, 1.05, 3.05) for z in w_zs]
    _wall_with_openings(b, "z", OX0 + T / 2, OZ0, OZ1, PLINTH_H, OEAVE, T, m["boards"], west_ops)
    for z in w_zs:
        _window(b, "z", OX0 + T / 2, z, 1.05, 3.05, 1.30, T, m, cross_v=1, cross_h=2)

    # North wall of 1852 room (z = OZ0 + T/2)
    north_ops = [(-5.85, -4.95, 1.65, 2.95), (-1.45, -0.55, 1.65, 2.95)]
    _wall_with_openings(b, "x", OZ0 + T / 2, OX0, OX1, PLINTH_H, OEAVE, T, m["boards"], north_ops)
    for wx in (-5.40, -1.00):
        _window(b, "x", OZ0 + T / 2, wx, 1.65, 2.95, 0.90, T, m, cross_v=1, cross_h=1)

    # South wall of 1852 room (z = OZ1 - T/2)
    south_ops = [
        (-6.25, -5.35, 1.05, 2.95),
        (OCX - 0.75, OCX + 0.75, FLOOR_Y, 2.34),
        (-1.05, -0.15, 1.05, 2.95),
    ]
    _wall_with_openings(b, "x", OZ1 - T / 2, OX0, OX1, PLINTH_H, OEAVE, T, m["boards"], south_ops)
    _seg(b, "x", OZ1 - T / 2, PX0 + T, OCX - 0.75, FLOOR_Y, PLINTH_H, T, m["plaster"])
    _seg(b, "x", OZ1 - T / 2, OCX + 0.75, PX1 - T, FLOOR_Y, PLINTH_H, T, m["plaster"])
    _window(b, "x", OZ1 - T / 2, -5.80, 1.05, 2.95, 0.90, T, m, cross_v=1, cross_h=2)
    _window(b, "x", OZ1 - T / 2, -0.60, 1.05, 2.95, 0.90, T, m, cross_v=1, cross_h=2)
    _door_frame(b, "x", OZ1 - T / 2, OCX, FLOOR_Y, 2.34, 1.50, T, m["door_green"])

    # East shared wall of 1852 room (x = OX1 - T/2)
    east_ops = [
        (-1.60, 0.80, FLOOR_Y, 2.54),
        (3.00, 3.80, 1.15, 2.85),
    ]
    _wall_with_openings(b, "z", OX1 - T / 2, OZ0, OZ1, FLOOR_Y, OEAVE, T, m["boards"], east_ops)
    _window(b, "z", OX1 - T / 2, 3.40, 1.15, 2.85, 0.80, T, m, cross_v=1, cross_h=1)
    _door_frame(b, "z", OX1 - T / 2, -0.40, FLOOR_Y, 2.54, 2.40, T, m["desk_wood"])

    # Corner trim boards on 1852 schoolroom
    for cx, cz in ((OX0, OZ0), (OX0, OZ1), (OX1, OZ0), (OX1, OZ1)):
        b.box((cx, 0.5 * (PLINTH_H + OEAVE), cz), (0.14, OEAVE - PLINTH_H, 0.14), m["trim"])

    # 1852 Gable triangles (front +Z and rear -Z) & flat ceiling inside
    _gable_wall(b, OX0, OX1, OZ1 - T / 2, T, OEAVE, ORIDGE, m["boards"])
    _gable_wall(b, OX0, OX1, OZ0 + T / 2, T, OEAVE, ORIDGE, m["boards"])
    for gz in (OZ1 + 0.04, OZ0 - 0.04):
        b.box((OCX, OEAVE + 1.05, gz), (0.64, 0.64, 0.08), m["trim"])
        b.box((OCX, OEAVE + 1.05, gz + (0.025 if gz > 0 else -0.025)), (0.48, 0.48, 0.05), m["door_green"])

    # Flat white plaster ceiling inside 1852 room + exposed tie-beams & schoolhouse lamps
    b.box((OCX, OEAVE - 0.06, 0.5 * (OZ0 + OZ1)), (OX1 - OX0 - 0.20, 0.12, OZ1 - OZ0 - 0.20), m["plaster"])
    for tz in (-2.70, -0.30, 2.10):
        b.box((OCX, OEAVE - 0.20, tz), (OX1 - OX0 - 0.44, 0.16, 0.16), m["desk_wood"])
        b.box((OCX, OEAVE - 0.48, tz), (0.045, 0.44, 0.045), m["iron"])
        b.box((OCX, OEAVE - 0.74, tz), (0.24, 0.20, 0.24), m["lamp"])

    # 1852 Pitched Welsh-slate gable roof (matching solid=True roof slabs, zero box collider!)
    ov_x, ov_z = 0.42, 0.40
    roof_z = (OZ1 - OZ0) + 2 * ov_z
    z_mid_old = 0.5 * (OZ0 + OZ1)
    b.beam((OX0 - ov_x, OEAVE - 0.14, z_mid_old), (OCX, ORIDGE + 0.08, z_mid_old), roof_z, 0.16, m["slate"], solid=True)
    b.beam((OX1 + ov_x, OEAVE - 0.14, z_mid_old), (OCX, ORIDGE + 0.08, z_mid_old), roof_z, 0.16, m["slate"], solid=True)
    b.box((OCX, ORIDGE + 0.16, z_mid_old), (0.22, 0.14, roof_z + 0.04), m["trim"])
    for bz in (OZ1 + ov_z - 0.04, OZ0 - ov_z + 0.04):
        b.beam((OX0 - ov_x, OEAVE - 0.16, bz), (OCX, ORIDGE + 0.06, bz), 0.10, 0.20, m["trim"])
        b.beam((OX1 + ov_x, OEAVE - 0.16, bz), (OCX, ORIDGE + 0.06, bz), 0.10, 0.20, m["trim"])

    # ---- 1852 FRONT CLOAKROOM PORCH (Z: 4.20 .. 5.80) ----
    _wall_with_openings(b, "z", PX0 + T / 2, OZ1, PZ1, PLINTH_H, PEAVE, T, m["boards"], [(4.70, 5.30, 1.35, 2.35)])
    _window(b, "z", PX0 + T / 2, 5.00, 1.35, 2.35, 0.60, T, m, cross_v=0, cross_h=1, sill=False)
    _wall_with_openings(b, "z", PX1 - T / 2, OZ1, PZ1, PLINTH_H, PEAVE, T, m["boards"], [(4.70, 5.30, 1.35, 2.35)])
    _window(b, "z", PX1 - T / 2, 5.00, 1.35, 2.35, 0.60, T, m, cross_v=0, cross_h=1, sill=False)
    porch_f_ops = [(OCX - 0.675, OCX + 0.675, FLOOR_Y, 2.29)]
    _wall_with_openings(b, "x", PZ1 - T / 2, PX0, PX1, PLINTH_H, PEAVE, T, m["boards"], porch_f_ops)
    _door_frame(b, "x", PZ1 - T / 2, OCX, FLOOR_Y, 2.29, 1.35, T, m["door_green"])
    b.box((OCX - 0.60, 1.15, PZ1 - 0.55), (0.06, 2.18, 0.76), m["door_green"])
    for lx in (OCX - 0.96, OCX + 0.96):
        b.box((lx, 2.02, PZ1 + 0.06), (0.12, 0.14, 0.12), m["iron"])
        b.box((lx, 1.98, PZ1 + 0.13), (0.14, 0.22, 0.14), m["lamp"])
    for px in (PX0, PX1):
        b.box((px, 0.5 * (PLINTH_H + PEAVE), PZ1), (0.12, PEAVE - PLINTH_H, 0.12), m["trim"])
    _gable_wall(b, PX0, PX1, PZ1 - T / 2, T, PEAVE, PRIDGE, m["boards"])
    b.box((OCX, PEAVE - 0.05, 0.5 * (OZ1 + PZ1)), (PX1 - PX0 - 0.20, 0.10, PZ1 - OZ1), m["plaster"])
    # Blank porch gable name/date tablet (`sign_panel`, 1.60 x 0.42 m) cleanly centered under porch ridge
    b.box((OCX, PEAVE + 0.12, PZ1 + 0.03), (1.72, 0.50, 0.06), m["door_green"])
    b.box((OCX, PEAVE + 0.12, PZ1 + 0.065), (1.60, 0.42, 0.04), m["sign_panel"])
    p_ov_x, p_ov_z = 0.30, 0.28
    p_zmid = 0.5 * (OZ1 + PZ1 + p_ov_z)
    p_zlen = (PZ1 - OZ1) + p_ov_z + 0.35
    b.beam((PX0 - p_ov_x, PEAVE - 0.10, p_zmid), (OCX, PRIDGE + 0.06, p_zmid), p_zlen, 0.14, m["slate"], solid=True)
    b.beam((PX1 + p_ov_x, PEAVE - 0.10, p_zmid), (OCX, PRIDGE + 0.06, p_zmid), p_zlen, 0.14, m["slate"], solid=True)
    b.box((OCX, PRIDGE + 0.12, p_zmid), (0.18, 0.11, p_zlen), m["trim"])
    b.beam((PX0 - p_ov_x, PEAVE - 0.12, PZ1 + p_ov_z - 0.03), (OCX, PRIDGE + 0.04, PZ1 + p_ov_z - 0.03), 0.09, 0.16, m["trim"])
    b.beam((PX1 + p_ov_x, PEAVE - 0.12, PZ1 + p_ov_z - 0.03), (OCX, PRIDGE + 0.04, PZ1 + p_ov_z - 0.03), 0.09, 0.16, m["trim"])

    # ---- 1852 OPEN WOODEN BELFRY CUPOLA & BRONZE SCHOOL BELL ----
    BCZ = 2.45
    b.box((OCX, ORIDGE - 0.08, BCZ), (1.36, 0.72, 1.36), m["boards"])
    b.box((OCX, ORIDGE + 0.32, BCZ), (1.48, 0.12, 1.48), m["trim"])
    for sx in (-0.54, 0.54):
        for sz in (-0.54, 0.54):
            b.box((OCX + sx, ORIDGE + 0.88, BCZ + sz), (0.12, 1.04, 0.12), m["trim"])
    b.box((OCX, ORIDGE + 0.48, BCZ + 0.54), (1.04, 0.22, 0.06), m["door_green"])
    b.box((OCX, ORIDGE + 0.48, BCZ - 0.54), (1.04, 0.22, 0.06), m["door_green"])
    b.box((OCX - 0.54, ORIDGE + 0.48, BCZ), (0.06, 0.22, 1.04), m["door_green"])
    b.box((OCX + 0.54, ORIDGE + 0.48, BCZ), (0.06, 0.22, 1.04), m["door_green"])
    b.box((OCX, ORIDGE + 1.24, BCZ), (0.96, 0.08, 0.08), m["iron"])
    b.box((OCX, ORIDGE + 1.05, BCZ), (0.30, 0.26, 0.30), m["brass"])
    b.box((OCX, ORIDGE + 0.87, BCZ), (0.44, 0.16, 0.44), m["brass"])
    b.box((OCX, ORIDGE + 0.78, BCZ), (0.08, 0.10, 0.08), m["iron"])
    b.box((OCX, ORIDGE + 1.42, BCZ), (1.56, 0.12, 1.56), m["trim"])
    b.box((OCX, ORIDGE + 1.58, BCZ), (1.28, 0.22, 1.28), m["slate"])
    b.box((OCX, ORIDGE + 1.78, BCZ), (0.82, 0.22, 0.82), m["slate"])
    b.box((OCX, ORIDGE + 1.96, BCZ), (0.38, 0.18, 0.38), m["slate"])
    b.box((OCX, ORIDGE + 2.22, BCZ), (0.055, 0.44, 0.055), m["brass"])
    b.box((OCX, ORIDGE + 2.28, BCZ), (0.14, 0.14, 0.14), m["brass"])

    # ---- 1852 NW BRICK STOVE CHIMNEY ----
    CHX, CHZ = -5.75, -4.15
    b.box((CHX, 3.30, CHZ), (0.68, 6.60, 0.68), m["brick_chimney"], solid=True)
    b.box((CHX, 6.65, CHZ), (0.80, 0.14, 0.80), m["stone"])
    b.box((CHX, 6.84, CHZ), (0.34, 0.28, 0.34), m["brick_chimney"])

    # ---- 2008 MODERN CLASSROOM ADDITION (EAST WING: x 0.40..6.60, z -4.60..2.60) ----
    NPL = 0.38
    b.box((NCX, NPL / 2, NZ1 - T / 2), (NX1 - NX0 + 0.04, NPL, T + 0.04), m["concrete"], solid=True)
    b.box((NX1 - T / 2, NPL / 2, 0.5 * (NZ0 + NZ1)), (T + 0.04, NPL, NZ1 - NZ0 + 0.04), m["concrete"], solid=True)
    b.box((0.5 * (NX0 + (NCX - 0.64)), NPL / 2, NZ0 + T / 2), ((NCX - 0.64) - NX0, NPL, T + 0.04), m["concrete"], solid=True)
    b.box((0.5 * ((NCX + 0.64) + NX1), NPL / 2, NZ0 + T / 2), (NX1 - (NCX + 0.64), NPL, T + 0.04), m["concrete"], solid=True)

    # South wall of 2008 wing (z = NZ1 - T/2)
    n_south_ops = [(1.25, 3.15, 0.88, 2.55), (3.85, 5.75, 0.88, 2.55)]
    _wall_with_openings(b, "x", NZ1 - T / 2, NX0, NX1, NPL, NEAVE_E, T, m["cedar"], n_south_ops)
    _window(b, "x", NZ1 - T / 2, 2.20, 0.88, 2.55, 1.90, T, m, cross_v=2, cross_h=1, sill=False)
    _window(b, "x", NZ1 - T / 2, 4.80, 0.88, 2.55, 1.90, T, m, cross_v=2, cross_h=1, sill=False)
    # Sloped top spandrels on south & north walls of 2008 shed roof
    b.slab(
        [(NX0, NZ1 - T), (NX1, NZ1 - T), (NX1, NZ1), (NX0, NZ1)],
        NEAVE_E - 0.04, NEAVE_W, m["cedar"], solid=True,
        bottom_y=[NEAVE_E - 0.04] * 4,
        top_y=[NEAVE_W, NEAVE_E, NEAVE_E, NEAVE_W],
    )
    b.slab(
        [(NX0, NZ0), (NX1, NZ0), (NX1, NZ0 + T), (NX0, NZ0 + T)],
        NEAVE_E - 0.04, NEAVE_W, m["cedar"], solid=True,
        bottom_y=[NEAVE_E - 0.04] * 4,
        top_y=[NEAVE_W, NEAVE_E, NEAVE_E, NEAVE_W],
    )
    for bx in (0.78, 3.50, 6.22):
        b.box((bx, 0.5 * (NPL + NEAVE_E), NZ1 + 0.025), (0.06, NEAVE_E - NPL, 0.05), m["cedar_dark"])
    # Blank 2008 wing front plaque (`sign_panel`, 1.20 x 0.34 m)
    b.box((2.20, 2.98, NZ1 + 0.03), (1.30, 0.42, 0.055), m["seam_roof"])
    b.box((2.20, 2.98, NZ1 + 0.06), (1.20, 0.34, 0.04), m["sign_panel"])

    # East wall of 2008 wing (x = NX1 - T/2)
    n_east_ops = [(-3.40, -1.50, 0.88, 2.55), (-0.50, 1.40, 0.88, 2.55)]
    _wall_with_openings(b, "z", NX1 - T / 2, NZ0, NZ1, NPL, NEAVE_E, T, m["cedar"], n_east_ops)
    _window(b, "z", NX1 - T / 2, -2.45, 0.88, 2.55, 1.90, T, m, cross_v=2, cross_h=1, sill=False)
    _window(b, "z", NX1 - T / 2, 0.45, 0.88, 2.55, 1.90, T, m, cross_v=2, cross_h=1, sill=False)
    for bz in (-4.10, -1.00, 2.10):
        b.box((NX1 + 0.025, 0.5 * (NPL + NEAVE_E), bz), (0.05, NEAVE_E - NPL, 0.06), m["cedar_dark"])

    # North rear wall of 2008 wing (z = NZ0 + T/2)
    n_north_ops = [
        (1.10, 2.30, 1.05, 2.45),
        (NCX - 0.60, NCX + 0.60, FLOOR_Y, 2.24),
        (4.70, 5.90, 1.05, 2.45),
    ]
    _wall_with_openings(b, "x", NZ0 + T / 2, NX0, NX1, NPL, NEAVE_E, T, m["cedar"], n_north_ops)
    _window(b, "x", NZ0 + T / 2, 1.70, 1.05, 2.45, 1.20, T, m, cross_v=1, cross_h=1, sill=False)
    _window(b, "x", NZ0 + T / 2, 5.30, 1.05, 2.45, 1.20, T, m, cross_v=1, cross_h=1, sill=False)
    _door_frame(b, "x", NZ0 + T / 2, NCX, FLOOR_Y, 2.24, 1.20, T, m["seam_roof"])
    b.box((NCX, 2.48, NZ0 - 0.55), (1.85, 0.10, 1.10), m["seam_roof"], solid=True)
    for sx in (-0.82, 0.82):
        b.beam((NCX + sx, 2.08, NZ0 - 0.04), (NCX + sx, 2.44, NZ0 - 0.96), 0.06, 0.06, m["iron"])
    b.box((NCX, 2.38, NZ0 - 0.45), (0.20, 0.08, 0.20), m["lamp"])

    # 2008 Wing dark standing-seam shed roof (solid=True matches slope cleanly!)
    n_zmid = 0.5 * (NZ0 + NZ1)
    n_zlen = (NZ1 - NZ0) + 0.72
    b.beam((NX0 - 0.08, NEAVE_W + 0.08, n_zmid), (NX1 + 0.44, NEAVE_E - 0.06, n_zmid), n_zlen, 0.16, m["seam_roof"], solid=True)
    for rz in (-4.10, -2.50, -0.90, 0.70, 2.30):
        b.beam((NX0 - 0.06, NEAVE_W + 0.18, rz), (NX1 + 0.42, NEAVE_E + 0.04, rz), 0.05, 0.06, m["iron"])
    for bz in (-2.50, 0.50):
        b.beam((NX0 + 0.16, NEAVE_W - 0.28, bz), (NX1 - 0.16, NEAVE_E - 0.28, bz), 0.14, 0.16, m["cedar_dark"])
        b.box((NCX, 3.22, bz), (2.20, 0.07, 0.14), m["lamp"])

    # ---- WALKABLE INTERIOR FURNISHINGS ----
    # 1) 1852 Historic Room: north chalkboard, teacher's desk, 6 paired pupil desks, cloakroom bench
    b.box((OCX, 1.68, OZ0 + T + 0.04), (3.30, 1.32, 0.06), m["desk_wood"])
    b.box((OCX, 1.68, OZ0 + T + 0.075), (3.12, 1.16, 0.04), m["chalkboard"])
    b.box((OCX, 1.04, OZ0 + T + 0.11), (3.30, 0.06, 0.12), m["desk_wood"])
    b.box((OCX - 0.10, 0.76, -3.35), (1.50, 0.07, 0.78), m["desk_wood"], solid=True)
    for dx in (-0.64, 0.64):
        b.box((OCX - 0.10 + dx, 0.39, -3.35), (0.36, 0.70, 0.68), m["desk_wood"], solid=True)
    b.box((OCX - 0.10, 0.44, -3.98), (0.44, 0.42, 0.42), m["desk_wood"])
    b.box((OCX - 0.10, 0.72, -4.16), (0.44, 0.42, 0.06), m["desk_wood"])

    # 6 classic pupil desks with attached benches (clean 1.40 m center aisle)
    for col_x in (-5.10, -1.65):
        for row_z in (-1.55, 0.15, 1.85):
            b.box((col_x, 0.66, row_z - 0.16), (1.28, 0.16, 0.46), m["desk_wood"], solid=True)
            for lx in (-0.54, 0.54):
                b.box((col_x + lx, 0.32, row_z + 0.06), (0.06, 0.56, 0.80), m["iron"])
            b.box((col_x, 0.44, row_z + 0.30), (1.26, 0.05, 0.30), m["desk_wood"], solid=True)
            b.box((col_x, 0.66, row_z + 0.43), (1.26, 0.24, 0.045), m["desk_wood"])

    # Coat-hook cubby bench inside front porch
    b.box((PX1 - T - 0.22, 0.26, 5.00), (0.38, 0.44, 1.10), m["desk_wood"], solid=True)
    b.box((PX1 - T - 0.06, 1.35, 5.00), (0.06, 0.14, 1.10), m["desk_wood"])

    # 2) 2008 Classroom Wing: 2 group tables with stools, stocked birch bookcases, blank pinboard
    for tz in (-2.05, 0.65):
        b.box((NCX, 0.68, tz), (2.20, 0.07, 1.10), m["birch"], solid=True)
        for lx in (-0.98, 0.98):
            b.box((NCX + lx, 0.36, tz), (0.06, 0.64, 0.94), m["iron"])
        for sx in (-0.58, 0.58):
            for sz in (-0.72, 0.72):
                b.box((NCX + sx, 0.24, tz + sz), (0.32, 0.40, 0.32), m["birch"])

    for bz in (-1.00, 1.95):
        b.box((NX1 - T - 0.22, 0.74, bz), (0.36, 1.40, 1.12), m["birch"], solid=True)
        for sy, bmat in ((0.38, m["book_a"]), (0.76, m["book_b"]), (1.14, m["book_c"])):
            b.box((NX1 - T - 0.24, sy, bz), (0.26, 0.26, 0.92), bmat)

    b.box((NX0 + 0.04, 1.62, -3.10), (0.05, 1.15, 2.00), m["cedar_dark"])
    b.box((NX0 + 0.065, 1.62, -3.10), (0.04, 1.02, 1.86), m["sign_panel"])

    # ---- EXTERIOR STREET & YARD DETAILS (+Z front) ----
    _bench(b, -5.85, 5.05, 1.60, +1.0, m)

    # Covered freestanding timber school notice kiosk (blank `sign_panel`, 1.16 x 0.68 m)
    KX, KZ = 2.45, 4.65
    for sx in (-0.64, 0.64):
        b.box((KX + sx, 1.05, KZ), (0.11, 2.10, 0.11), m["cedar_dark"], solid=True)
    b.box((KX, 1.42, KZ), (1.32, 0.82, 0.10), m["door_green"], solid=True)
    b.box((KX, 1.42, KZ + 0.055), (1.16, 0.68, 0.04), m["sign_panel"])
    b.beam((KX, 2.06, KZ + 0.34), (KX, 2.26, KZ), 1.68, 0.09, m["seam_roof"])
    b.beam((KX, 2.06, KZ - 0.34), (KX, 2.26, KZ), 1.68, 0.09, m["seam_roof"])

    # 4-loop children's bike rack grounded on front-east concrete pad
    RX, RZ = 4.95, 4.55
    b.box((RX, 0.06, RZ - 0.24), (2.40, 0.05, 0.06), m["iron"])
    b.box((RX, 0.06, RZ + 0.24), (2.40, 0.05, 0.06), m["iron"])
    for ix in range(4):
        ux = RX - 0.96 + ix * 0.64
        b.box((ux, 0.38, RZ - 0.24), (0.05, 0.64, 0.05), m["door_green"])
        b.box((ux, 0.38, RZ + 0.24), (0.05, 0.64, 0.05), m["door_green"])
        b.box((ux, 0.68, RZ), (0.05, 0.05, 0.53), m["door_green"], solid=True)

    # Export GLB with both visual + solid-colonly, then hide solid-colonly before preview PNGs
    parts = [b.seen, b.solid]
    record = oc.export(
        b.name,
        parts,
        notes="Tolvermill 1852 village schoolroom with 2008 cedar-and-glass east classroom wing.",
    )
    col_obj = bpy.data.objects.get("solid-colonly")
    if col_obj is not None:
        col_obj.hide_render = True
        col_obj.hide_viewport = True
    oc.preview(b.name, record["size_m"])


if __name__ == "__main__":
    build()
