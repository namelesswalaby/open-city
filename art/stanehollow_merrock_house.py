"""Standing List Round 8: Merrock House, Stanehollow 1858 (`stanehollow_merrock_house`).

Design sheet: staging/gemini/design_stanehollow_merrock_house.md
1858 dressed quarry-limestone two-storey quarry-owner's house overlooking the Stanehollow
pit (`mods/base/lore/city.md:167, 658-660`):
  * `14.4 x 10.6 m` main ashlar stone block with pale limestone plinth, alternating quoins,
    mid-storey string course, dentil cornice, smooth hipped Welsh-slate roof, twin dressed
    stone chimneys with terracotta pots, and a centered slate-capped overlook belvedere cupola.
  * `4.6 x 2.2 m` 4-column dressed-limestone front Tuscan portico with roof balustrade (+Z),
    `2.2 x 5.2 m` projecting east bay study wing with roof balcony, and `10.0 x 2.6 m` rear
    flagged overlook terrace with stone parapet (-Z).
  * Origin on ground at middle (y = 0.00 m), +Z front driveway/gate, -Z pit overlook.
  * Step-free flush entry (`FLOOR_Y = 0.04 m`): open 1.50 x 2.45 m bottle-green front double
    doors, open 1.25 x 2.25 m rear terrace door, central hall with oak stair to closed upper
    floor, west hearth drawing room, and east quarry-ledger study with sample limestone blocks.
  * Blank `sign_panel` faces only (zero text): portico entablature stone tablet and west
    gate-wall plaque.
  * 2 parts: `stanehollow_merrock_house` + `solid-colonly`.

Run with:  python3 art/build.py stanehollow_merrock_house
Writes mods/base/models/stanehollow_merrock_house.glb and art/data/stanehollow_merrock_house_*.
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
    "stone": "#8d8b84",
    "stone_dressed": "#b7b3a9",
    "stone_dark": "#6b6963",
    "slate": "#383e45",
    "terracotta": "#a45740",
    "door_green": "#233c31",
    "trim_cream": "#ebe5d8",
    "glass": "#3d5563",
    "flags": "#838077",
    "floor_oak": "#8d6844",
    "walnut": "#4d3524",
    "plaster": "#e6e0d2",
    "sofa_burgundy": "#6b2d2b",
    "iron": "#292d33",
    "brass": "#c69e3d",
    "lamp": "#f7e8b6",
    "book_a": "#7d312c",
    "book_b": "#2d4f6b",
    "sign_panel": "#efeae0",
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


def _sash_window(b, axis, fixed, center, y0, y1, width, thick, m, proud_only=False):
    """Dressed-limestone sash window with projecting stone sill, lintel & cream sash bars."""
    ym = 0.5 * (y0 + y1)
    yh = y1 - y0
    fw = 0.065
    if proud_only:
        # Mounted cleanly on a closed upper-floor wall face (fixed is outer wall face + sign)
        sgn = 1.0 if fixed > 0 else -1.0
        if axis == "x":
            fz = fixed + sgn * 0.04
            b.box((center, ym, fz), (width - 0.12, yh - 0.12, 0.045), m["glass"])
            b.box((center, y1 - fw / 2, fz + sgn * 0.01), (width, fw, 0.07), m["trim_cream"])
            b.box((center, y0 + fw / 2, fz + sgn * 0.01), (width, fw, 0.07), m["trim_cream"])
            b.box((center - width / 2 + fw / 2, ym, fz + sgn * 0.01), (fw, yh - 2 * fw, 0.07), m["trim_cream"])
            b.box((center + width / 2 - fw / 2, ym, fz + sgn * 0.01), (fw, yh - 2 * fw, 0.07), m["trim_cream"])
            b.box((center, ym, fz + sgn * 0.025), (0.04, yh - 2 * fw, 0.04), m["trim_cream"])
            b.box((center, ym, fz + sgn * 0.025), (width - 2 * fw, 0.04, 0.04), m["trim_cream"])
            b.box((center, y0 - 0.055, fz + sgn * 0.03), (width + 0.22, 0.11, 0.14), m["stone_dressed"])
            b.box((center, y1 + 0.09, fz + sgn * 0.02), (width + 0.20, 0.18, 0.12), m["stone_dressed"])
        else:
            fx = fixed + sgn * 0.04
            b.box((fx, ym, center), (0.045, yh - 0.12, width - 0.12), m["glass"])
            b.box((fx + sgn * 0.01, y1 - fw / 2, center), (0.07, fw, width), m["trim_cream"])
            b.box((fx + sgn * 0.01, y0 + fw / 2, center), (0.07, fw, width), m["trim_cream"])
            b.box((fx + sgn * 0.01, ym, center - width / 2 + fw / 2), (0.07, yh - 2 * fw, fw), m["trim_cream"])
            b.box((fx + sgn * 0.01, ym, center + width / 2 - fw / 2), (0.07, yh - 2 * fw, fw), m["trim_cream"])
            b.box((fx + sgn * 0.025, ym, center), (0.04, yh - 2 * fw, 0.04), m["trim_cream"])
            b.box((fx + sgn * 0.025, ym, center), (0.04, 0.04, width - 2 * fw), m["trim_cream"])
            b.box((fx + sgn * 0.03, y0 - 0.055, center), (0.14, 0.11, width + 0.22), m["stone_dressed"])
            b.box((fx + sgn * 0.02, y1 + 0.09, center), (0.12, 0.18, width + 0.20), m["stone_dressed"])
        return

    fd = thick + 0.07
    if axis == "x":
        b.box((center, ym, fixed), (width - 0.10, yh - 0.10, 0.05), m["glass"], solid=True)
        b.box((center, y1 - fw / 2, fixed), (width, fw, fd), m["trim_cream"])
        b.box((center, y0 + fw / 2, fixed), (width, fw, fd), m["trim_cream"])
        b.box((center - width / 2 + fw / 2, ym, fixed), (fw, yh - 2 * fw, fd), m["trim_cream"])
        b.box((center + width / 2 - fw / 2, ym, fixed), (fw, yh - 2 * fw, fd), m["trim_cream"])
        b.box((center, ym, fixed), (0.04, yh - 2 * fw, 0.075), m["trim_cream"])
        b.box((center, ym, fixed), (width - 2 * fw, 0.04, 0.075), m["trim_cream"])
        b.box((center, y0 - 0.055, fixed), (width + 0.22, 0.11, fd + 0.10), m["stone_dressed"])
        b.box((center, y1 + 0.09, fixed), (width + 0.20, 0.18, fd + 0.08), m["stone_dressed"])
    else:
        b.box((fixed, ym, center), (0.05, yh - 0.10, width - 0.10), m["glass"], solid=True)
        b.box((fixed, y1 - fw / 2, center), (fd, fw, width), m["trim_cream"])
        b.box((fixed, y0 + fw / 2, center), (fd, fw, width), m["trim_cream"])
        b.box((fixed, ym, center - width / 2 + fw / 2), (fd, yh - 2 * fw, fw), m["trim_cream"])
        b.box((fixed, ym, center + width / 2 - fw / 2), (fd, yh - 2 * fw, fw), m["trim_cream"])
        b.box((fixed, ym, center), (0.075, yh - 2 * fw, 0.04), m["trim_cream"])
        b.box((fixed, ym, center), (0.075, 0.04, width - 2 * fw), m["trim_cream"])
        b.box((fixed, y0 - 0.055, center), (fd + 0.10, 0.11, width + 0.22), m["stone_dressed"])
        b.box((fixed, y1 + 0.09, center), (fd + 0.08, 0.18, width + 0.20), m["stone_dressed"])


def _quoins(b, cx, cz, y0, y1, m):
    y = y0 + 0.30
    idx = 0
    while y < y1 - 0.28:
        sx = 0.46 if (idx % 2 == 0) else 0.30
        sz = 0.30 if (idx % 2 == 0) else 0.46
        b.box((cx, y, cz), (sx, 0.32, sz), m["stone_dressed"])
        y += 0.72
        idx += 1


def build():
    oc.reset()
    shiny = ("glass", "brass", "lamp")
    m = {k: oc.mat(k, v, rough=0.30 if k in shiny else 0.90) for k, v in COLOURS.items()}
    for role, col, strength in (
        ("glass", (0.48, 0.62, 0.70, 1.0), 0.16),
        ("lamp", (1.00, 0.90, 0.66, 1.0), 1.65),
    ):
        bsdf = m[role].node_tree.nodes.get("Principled BSDF")
        for inp in ("Emission Color", "Emission"):
            if inp in bsdf.inputs:
                bsdf.inputs[inp].default_value = col
                break
        if "Emission Strength" in bsdf.inputs:
            bsdf.inputs["Emission Strength"].default_value = strength

    b = Build("stanehollow_merrock_house")
    b.first = m["stone"]

    # ---- Layout constants ----
    T = 0.44
    FLOOR_Y = 0.04
    PLINTH_H = 0.72
    FLOOR2_Y = 3.60
    EAVE_Y = 7.05
    RIDGE_Y = 9.85

    # Main 2-storey dressed stone manor block: 14.4 x 10.6 m
    MX0, MX1 = -7.20, 7.20
    MZ0, MZ1 = -5.30, 5.30

    # East Bay / Quarry-Ledger Study Wing: x +7.20..+9.40, z -2.60..+2.60
    BX1 = 9.40
    BZ0, BZ1 = -2.60, 2.60
    BAY_TOP = 3.75

    # Front Tuscan Stone Portico (+Z): x -2.30..+2.30, z +5.30..+7.50
    PX0, PX1 = -2.30, 2.30
    PZ1 = 7.50

    # ---- Ground Flagstone Aprons, Terrace & Interior Floors ----
    # Front driveway approach flags (+Z) & rear pit-overlook terrace (-Z)
    b.box((0.0, 0.02, 6.85), (5.00, 0.04, 3.10), m["flags"])
    b.box((0.0, 0.02, -6.60), (10.20, 0.04, 2.60), m["flags"])
    # Interior floors: flagged center hall, oak drawing room & study/bay
    b.box((0.0, FLOOR_Y / 2, 0.0), (4.80, FLOOR_Y, MZ1 - MZ0 - 0.16), m["flags"])
    b.box((-4.75, FLOOR_Y / 2, 0.0), (4.70, FLOOR_Y, MZ1 - MZ0 - 0.16), m["floor_oak"])
    b.box((4.75, FLOOR_Y / 2, 0.0), (4.70, FLOOR_Y, MZ1 - MZ0 - 0.16), m["floor_oak"])
    b.box((0.5 * (MX1 + BX1), FLOOR_Y / 2, 0.0), (BX1 - MX1 + 0.10, FLOOR_Y, BZ1 - BZ0 - 0.16), m["floor_oak"])

    # ---- GROUND FLOOR DRESSED STONE PLINTH (y = 0..0.72) ----
    # Front south plinth breaks at front door (-0.78..+0.78)
    b.box((0.5 * (MX0 - 0.78), PLINTH_H / 2, MZ1 - T / 2), (-0.78 - MX0 + 0.06, PLINTH_H, T + 0.08), m["stone_dressed"], solid=True)
    b.box((0.5 * (0.78 + MX1), PLINTH_H / 2, MZ1 - T / 2), (MX1 - 0.78 + 0.06, PLINTH_H, T + 0.08), m["stone_dressed"], solid=True)
    # Rear north plinth breaks at rear overlook door (-0.65..+0.65)
    b.box((0.5 * (MX0 - 0.65), PLINTH_H / 2, MZ0 + T / 2), (-0.65 - MX0 + 0.06, PLINTH_H, T + 0.08), m["stone_dressed"], solid=True)
    b.box((0.5 * (0.65 + MX1), PLINTH_H / 2, MZ0 + T / 2), (MX1 - 0.65 + 0.06, PLINTH_H, T + 0.08), m["stone_dressed"], solid=True)
    # West plinth continuous; east plinth wraps bay wing
    b.box((MX0 + T / 2, PLINTH_H / 2, 0.0), (T + 0.08, PLINTH_H, MZ1 - MZ0 + 0.08), m["stone_dressed"], solid=True)
    b.box((MX1 - T / 2, PLINTH_H / 2, 0.5 * (MZ0 + BZ0)), (T + 0.08, PLINTH_H, BZ0 - MZ0 + 0.06), m["stone_dressed"], solid=True)
    b.box((MX1 - T / 2, PLINTH_H / 2, 0.5 * (BZ1 + MZ1)), (T + 0.08, PLINTH_H, MZ1 - BZ1 + 0.06), m["stone_dressed"], solid=True)
    b.box((BX1 - T / 2, PLINTH_H / 2, 0.0), (T + 0.08, PLINTH_H, BZ1 - BZ0 + 0.08), m["stone_dressed"], solid=True)
    b.box((0.5 * (MX1 + BX1), PLINTH_H / 2, BZ0 + T / 2), (BX1 - MX1 + 0.06, PLINTH_H, T + 0.08), m["stone_dressed"], solid=True)
    b.box((0.5 * (MX1 + BX1), PLINTH_H / 2, BZ1 - T / 2), (BX1 - MX1 + 0.06, PLINTH_H, T + 0.08), m["stone_dressed"], solid=True)

    # ---- GROUND FLOOR WALKABLE EXTERIOR WALLS (y = 0.72..3.60) ----
    # South front wall: open 1.50 x 2.45 m double entry + 4 tall sash windows (2 west, 2 east)
    gf_south_ops = [
        (-5.90, -4.70, 1.05, 2.85),
        (-3.95, -2.75, 1.05, 2.85),
        (-0.75, 0.75, FLOOR_Y, 2.49),
        (2.75, 3.95, 1.05, 2.85),
        (4.70, 5.90, 1.05, 2.85),
    ]
    _wall_with_openings(b, "x", MZ1 - T / 2, MX0, MX1, PLINTH_H, FLOOR2_Y, T, m["stone"], gf_south_ops)
    for wx in (-5.30, -3.35, 3.35, 5.30):
        _sash_window(b, "x", MZ1 - T / 2, wx, 1.05, 2.85, 1.20, T, m)
    # Front bottle-green door surround + pinned-open double door leaves + fanlight transom bar
    b.box((-0.82, 1.28, MZ1 - T / 2), (0.14, 2.52, T + 0.08), m["stone_dressed"])
    b.box((0.82, 1.28, MZ1 - T / 2), (0.14, 2.52, T + 0.08), m["stone_dressed"])
    b.box((0.0, 2.60, MZ1 - T / 2), (1.92, 0.22, T + 0.14), m["stone_dressed"])
    b.box((-0.70, 1.24, MZ1 - 0.62), (0.06, 2.38, 0.72), m["door_green"])
    b.box((0.70, 1.24, MZ1 - 0.62), (0.06, 2.38, 0.72), m["door_green"])
    # Twin brass coach lanterns flanking the front door
    for lx in (-1.22, 1.22):
        b.box((lx, 2.15, MZ1 + 0.08), (0.14, 0.16, 0.16), m["iron"])
        b.box((lx, 2.10, MZ1 + 0.17), (0.16, 0.28, 0.16), m["lamp"])

    # North rear wall: open 1.25 x 2.25 m overlook terrace door + 4 tall sash windows
    gf_north_ops = [
        (-5.90, -4.70, 1.05, 2.85),
        (-3.95, -2.75, 1.05, 2.85),
        (-0.625, 0.625, FLOOR_Y, 2.29),
        (2.75, 3.95, 1.05, 2.85),
        (4.70, 5.90, 1.05, 2.85),
    ]
    _wall_with_openings(b, "x", MZ0 + T / 2, MX0, MX1, PLINTH_H, FLOOR2_Y, T, m["stone"], gf_north_ops)
    for wx in (-5.30, -3.35, 3.35, 5.30):
        _sash_window(b, "x", MZ0 + T / 2, wx, 1.05, 2.85, 1.20, T, m)
    b.box((-0.70, 1.18, MZ0 + T / 2), (0.14, 2.32, T + 0.08), m["stone_dressed"])
    b.box((0.70, 1.18, MZ0 + T / 2), (0.14, 2.32, T + 0.08), m["stone_dressed"])
    b.box((0.0, 2.40, MZ0 - 0.06), (1.76, 0.20, T + 0.30), m["stone_dressed"])

    # West ground-floor wall: 2 windows flanking the west hearth stack
    gf_west_ops = [(-3.75, -2.55, 1.05, 2.85), (2.55, 3.75, 1.05, 2.85)]
    _wall_with_openings(b, "z", MX0 + T / 2, MZ0, MZ1, PLINTH_H, FLOOR2_Y, T, m["stone"], gf_west_ops)
    for wz in (-3.15, 3.15):
        _sash_window(b, "z", MX0 + T / 2, wz, 1.05, 2.85, 1.20, T, m)

    # East ground-floor wall: wide open 3.80 m arch into East Bay Wing + flanking wall segments
    _seg(b, "z", MX1 - T / 2, MZ0, BZ0, PLINTH_H, FLOOR2_Y, T, m["stone"])
    _seg(b, "z", MX1 - T / 2, BZ1, MZ1, PLINTH_H, FLOOR2_Y, T, m["stone"])
    _seg(b, "z", MX1 - T / 2, BZ0, BZ1, 2.85, FLOOR2_Y, T, m["stone"])

    # East Bay Wing walls (x 7.20..9.40, z -2.60..+2.60): wide 3-sided quarry-overlook windows
    _wall_with_openings(b, "z", BX1 - T / 2, BZ0, BZ1, PLINTH_H, BAY_TOP, T, m["stone"], [(-1.60, 1.60, 0.95, 2.90)])
    _sash_window(b, "z", BX1 - T / 2, 0.0, 0.95, 2.90, 3.20, T, m)
    _wall_with_openings(b, "x", BZ1 - T / 2, MX1, BX1, PLINTH_H, BAY_TOP, T, m["stone"], [(7.70, 8.85, 0.95, 2.90)])
    _sash_window(b, "x", BZ1 - T / 2, 8.275, 0.95, 2.90, 1.15, T, m)
    _wall_with_openings(b, "x", BZ0 + T / 2, MX1, BX1, PLINTH_H, BAY_TOP, T, m["stone"], [(7.70, 8.85, 0.95, 2.90)])
    _sash_window(b, "x", BZ0 + T / 2, 8.275, 0.95, 2.90, 1.15, T, m)
    # Bay ceiling slab & dressed-stone roof balcony parapet (y = 3.75..4.65)
    b.box((0.5 * (MX1 + BX1), BAY_TOP + 0.08, 0.0), (BX1 - MX1 + 0.24, 0.20, BZ1 - BZ0 + 0.28), m["stone_dressed"], solid=True)
    b.box((BX1 - 0.14, BAY_TOP + 0.56, 0.0), (0.24, 0.78, BZ1 - BZ0), m["stone_dressed"])
    b.box((0.5 * (MX1 + BX1), BAY_TOP + 0.56, BZ1 - 0.14), (BX1 - MX1, 0.78, 0.24), m["stone_dressed"])
    b.box((0.5 * (MX1 + BX1), BAY_TOP + 0.56, BZ0 + 0.14), (BX1 - MX1, 0.78, 0.24), m["stone_dressed"])
    for cx, cz in ((BX1, BZ0), (BX1, BZ1)):
        _quoins(b, cx, cz, PLINTH_H, BAY_TOP, m)

    # ---- SECOND STOREY SOLID BLOCK (y = 3.60..7.05) + STRING COURSE & CORNICE ----
    # Ground-floor ceiling / second-floor slab
    b.box((0.0, FLOOR2_Y - 0.08, 0.0), (MX1 - MX0 - 0.20, 0.16, MZ1 - MZ0 - 0.20), m["plaster"], solid=True)
    # Dressed limestone string course wrapping the whole house at FLOOR2_Y
    b.box((0.0, FLOOR2_Y + 0.02, 0.0), (MX1 - MX0 + 0.24, 0.20, MZ1 - MZ0 + 0.24), m["stone_dressed"])
    # Second storey solid ashlar volume
    b.box((0.0, 0.5 * (FLOOR2_Y + EAVE_Y), 0.0), (MX1 - MX0, EAVE_Y - FLOOR2_Y, MZ1 - MZ0), m["stone"], solid=True)
    # Molded dressed-stone eaves cornice
    b.box((0.0, EAVE_Y - 0.08, 0.0), (MX1 - MX0 + 0.44, 0.24, MZ1 - MZ0 + 0.44), m["stone_dressed"])
    # Alternating dressed corner quoins up all 4 main corners
    for cx, cz in ((MX0, MZ0), (MX1, MZ0), (MX0, MZ1), (MX1, MZ1)):
        _quoins(b, cx, cz, PLINTH_H, EAVE_Y - 0.24, m)

    # Upper-storey symmetric 5-bay Georgian/Victorian sash windows (proud on solid upper walls)
    for wx in (-5.30, -3.35, 0.0, 3.35, 5.30):
        _sash_window(b, "x", MZ1, wx, 4.45, 6.20, 1.18, T, m, proud_only=True)
        _sash_window(b, "x", MZ0, wx, 4.45, 6.20, 1.18, T, m, proud_only=True)
    for wz in (-3.15, 0.0, 3.15):
        _sash_window(b, "z", MX0, wz, 4.45, 6.20, 1.18, T, m, proud_only=True)
        _sash_window(b, "z", MX1, wz, 4.45, 6.20, 1.18, T, m, proud_only=True)

    # ---- SMOOTH HIPPED WELSH-SLATE ROOF, TWIN CHIMNEYS & OVERLOOK BELVEDERE CUPOLA ----
    ov = 0.48
    # Watertight 4-sided hipped roof prism: base (15.36 x 11.56) -> ridge top (5.60 x 1.80)
    b.seen.prism(
        (0.0, 0.0, EAVE_Y + 0.02, (MX1 - MX0) + 2 * ov, (MZ1 - MZ0) + 2 * ov),
        (0.0, 0.0, RIDGE_Y, 5.60, 1.80),
        m["slate"],
    )
    b.solid.prism(
        (0.0, 0.0, EAVE_Y + 0.02, (MX1 - MX0) + 2 * ov, (MZ1 - MZ0) + 2 * ov),
        (0.0, 0.0, RIDGE_Y, 5.60, 1.80),
        b.first,
    )
    # Stone-curbed roof ridge deck
    b.box((0.0, RIDGE_Y + 0.04, 0.0), (5.72, 0.14, 1.92), m["stone_dressed"])

    # Centered Quarry-Overlook Belvedere Cupola (2.40 x 2.40 m, reaching 11.70 m)
    b.box((0.0, RIDGE_Y + 0.56, 0.0), (2.20, 0.94, 2.20), m["trim_cream"], solid=True)
    # Four glazed belvedere lookout windows
    for fz in (-1.12, 1.12):
        b.box((0.0, RIDGE_Y + 0.62, fz), (1.36, 0.58, 0.06), m["glass"])
    for fx in (-1.12, 1.12):
        b.box((fx, RIDGE_Y + 0.62, 0.0), (0.06, 0.58, 1.36), m["glass"])
    b.box((0.0, RIDGE_Y + 1.06, 0.0), (2.56, 0.14, 2.56), m["stone_dressed"])
    b.seen.prism((0.0, 0.0, RIDGE_Y + 1.13, 2.48, 2.48), (0.0, 0.0, RIDGE_Y + 1.72, 0.16, 0.16), m["slate"])
    b.box((0.0, RIDGE_Y + 1.80, 0.0), (0.14, 0.24, 0.14), m["brass"])

    # Twin Massive Dressed-Stone Chimneys (west & east) with 3 terracotta pots each
    for cx in (-5.65, 5.65):
        b.box((cx, 8.85, 0.0), (1.05, 3.60, 1.95), m["stone"], solid=True)
        b.box((cx, 10.68, 0.0), (1.24, 0.20, 2.14), m["stone_dressed"])
        for pz in (-0.56, 0.0, 0.56):
            b.box((cx, 11.02, pz), (0.28, 0.52, 0.28), m["terracotta"])

    # ---- FRONT DRESSED-LIMESTONE TUSCAN PORTICO (+Z: x -2.30..+2.30, z +5.30..+7.50) ----
    # 4 Tuscan stone columns on square pedestals
    for cx in (-2.00, -1.05, 1.05, 2.00):
        b.box((cx, 0.28, PZ1 - 0.26), (0.44, 0.56, 0.44), m["stone_dressed"], solid=True)
        b.box((cx, 1.92, PZ1 - 0.26), (0.30, 2.74, 0.30), m["stone_dressed"], solid=True)
        b.box((cx, 3.34, PZ1 - 0.26), (0.44, 0.16, 0.44), m["stone_dressed"])
    # Heavy dressed-stone portico entablature & roof deck
    b.box((0.0, 3.66, 0.5 * (MZ1 + PZ1)), (PX1 - PX0 + 0.28, 0.54, PZ1 - MZ1 + 0.24), m["stone_dressed"], solid=True)
    # Blank carved house-name stone tablet (`sign_panel`, 1.60 x 0.36 m) on portico frieze
    b.box((0.0, 3.66, PZ1 + 0.13), (1.72, 0.44, 0.05), m["stone_dark"])
    b.box((0.0, 3.66, PZ1 + 0.16), (1.60, 0.36, 0.04), m["sign_panel"])
    # Portico roof balustrade parapet (y = 3.93..4.68)
    b.box((0.0, 4.30, PZ1 - 0.12), (PX1 - PX0, 0.72, 0.22), m["stone_dressed"])
    b.box((PX0 + 0.12, 4.30, 0.5 * (MZ1 + PZ1)), (0.22, 0.72, PZ1 - MZ1), m["stone_dressed"])
    b.box((PX1 - 0.12, 4.30, 0.5 * (MZ1 + PZ1)), (0.22, 0.72, PZ1 - MZ1), m["stone_dressed"])
    for px in (PX0 + 0.12, PX1 - 0.12):
        b.box((px, 4.44, PZ1 - 0.12), (0.38, 1.00, 0.38), m["stone_dressed"])

    # ---- WALKABLE GROUND FLOOR INTERIOR ----
    # Interior hall partition walls (x = -2.40 and x = +2.40) with wide 2.00 x 2.60 m archways
    _wall_with_openings(b, "z", -2.40, MZ0 + T, MZ1 - T, FLOOR_Y, FLOOR2_Y, 0.24, m["plaster"], [(-0.40, 1.60, FLOOR_Y, 2.64)])
    _wall_with_openings(b, "z", 2.40, MZ0 + T, MZ1 - T, FLOOR_Y, FLOOR2_Y, 0.24, m["plaster"], [(-0.40, 1.60, FLOOR_Y, 2.64)])

    # Central Hall: straight oak staircase along west hall side (x = -2.05..-1.05, z = +0.80..-3.80)
    for st in range(12):
        sy = FLOOR_Y + (st + 1) * 0.26
        sz = 0.60 - st * 0.34
        b.box((-1.65, sy - 0.13, sz), (1.10, 0.26, 0.36), m["walnut"], solid=True)
    # Stair balustrade rail
    b.beam((-1.12, 1.05, 0.78), (-1.12, 3.85, -3.20), 0.08, 0.10, m["walnut"])
    b.box((-1.12, 0.58, 0.78), (0.14, 1.08, 0.14), m["walnut"])

    # West Drawing Room: carved quarry-stone fireplace, sofa, hearth table, 2 armchairs
    b.box((MX0 + T + 0.36, 1.15, 0.0), (0.72, 2.22, 2.10), m["stone_dressed"], solid=True)
    b.box((MX0 + T + 0.68, 0.65, 0.0), (0.14, 1.10, 1.05), m["iron"])        # hearth opening
    b.box((MX0 + T + 0.44, 1.56, 0.0), (0.86, 0.14, 2.30), m["walnut"])     # mantelpiece
    # Burgundy sofa facing west hearth + walnut coffee table
    b.box((-3.95, 0.42, 0.0), (0.84, 0.46, 2.10), m["sofa_burgundy"], solid=True)
    b.box((-3.62, 0.74, 0.0), (0.20, 0.60, 2.10), m["sofa_burgundy"])
    b.box((-5.15, 0.36, 0.0), (0.72, 0.44, 1.24), m["walnut"], solid=True)
    for az in (-1.55, 1.55):
        b.box((-4.95, 0.42, az), (0.76, 0.46, 0.78), m["sofa_burgundy"], solid=True)
        b.box((-4.95, 0.72, az + (0.30 if az > 0 else -0.30)), (0.76, 0.54, 0.18), m["sofa_burgundy"])

    # East Quarry-Ledger Study & Bay: oak drafting desk, sample limestone blocks, stocked bookcases
    b.box((7.25, 0.78, 0.0), (1.10, 0.08, 2.10), m["walnut"], solid=True)
    for dz in (-0.88, 0.88):
        b.box((7.25, 0.40, dz), (0.94, 0.72, 0.34), m["walnut"], solid=True)
    b.box((6.25, 0.45, 0.0), (0.48, 0.44, 0.48), m["walnut"])
    # Quarry sample limestone core blocks displayed on an oak plinth table
    b.box((4.65, 0.44, -2.55), (1.80, 0.80, 0.78), m["walnut"], solid=True)
    for sx, smat in ((4.15, m["stone"]), (4.65, m["stone_dressed"]), (5.15, m["stone_dark"])):
        b.box((sx, 1.00, -2.55), (0.32, 0.32, 0.32), smat)
    # Stocked study bookcase along north wall
    b.box((4.70, 1.08, MZ0 + T + 0.22), (2.20, 2.08, 0.40), m["walnut"], solid=True)
    for sy, bmat in ((0.60, m["book_a"]), (1.12, m["book_b"]), (1.64, m["book_a"])):
        b.box((4.70, sy, MZ0 + T + 0.24), (1.96, 0.32, 0.28), bmat)
    # Warm interior ceiling pendant lamps
    for lx, lz in ((0.0, 2.40), (0.0, -2.20), (-4.80, 0.0), (5.20, 0.0)):
        b.box((lx, FLOOR2_Y - 0.36, lz), (0.05, 0.42, 0.05), m["iron"])
        b.box((lx, FLOOR2_Y - 0.58, lz), (0.36, 0.18, 0.36), m["lamp"])

    # ---- EXTERIOR ESTATE GATE PIERS, FRONT WALLS & REAR OVERLOOK TERRACE PARAPET ----
    # Front estate gate piers & flanking low stone walls (+Z, z = +7.90)
    for side in (-1.0, 1.0):
        # Gate pier with cap & brass carriage lantern
        gx = side * 3.15
        b.box((gx, 0.92, 7.90), (0.72, 1.84, 0.72), m["stone_dressed"], solid=True)
        b.box((gx, 1.90, 7.90), (0.86, 0.16, 0.86), m["stone_dark"])
        b.box((gx, 2.16, 7.90), (0.24, 0.36, 0.24), m["lamp"])
        # Low flanking dressed-stone garden wall to outer corner pier
        b.box((side * 5.20, 0.56, 7.90), (3.40, 1.12, 0.42), m["stone"], solid=True)
        b.box((side * 5.20, 1.17, 7.90), (3.50, 0.12, 0.52), m["stone_dressed"])
        b.box((side * 7.05, 0.78, 7.90), (0.64, 1.56, 0.64), m["stone_dressed"], solid=True)
        b.box((side * 7.05, 1.62, 7.90), (0.76, 0.14, 0.76), m["stone_dark"])
    # Blank limestone gate-wall name plaque (`sign_panel`, 1.20 x 0.36 m) on front-west wall
    b.box((-5.20, 0.72, 8.13), (1.30, 0.46, 0.06), m["stone_dressed"])
    b.box((-5.20, 0.72, 8.17), (1.20, 0.36, 0.04), m["sign_panel"])

    # Rear pit-overlook terrace parapet wall (-Z, z = -7.90) + grounded stone bench
    b.box((0.0, 0.48, -7.90), (10.20, 0.96, 0.38), m["stone"], solid=True)
    b.box((0.0, 1.01, -7.90), (10.34, 0.12, 0.48), m["stone_dressed"])
    for px in (-5.00, -1.80, 1.80, 5.00):
        b.box((px, 0.62, -7.90), (0.52, 1.24, 0.52), m["stone_dressed"], solid=True)
        b.box((px, 1.29, -7.90), (0.62, 0.12, 0.62), m["stone_dark"])
    # Rear terrace carved stone garden bench
    b.box((-3.20, 0.46, -7.15), (1.70, 0.10, 0.48), m["stone_dressed"], solid=True)
    for sx in (-0.64, 0.64):
        b.box((-3.20 + sx, 0.22, -7.15), (0.18, 0.44, 0.42), m["stone_dark"])

    parts = [b.seen, b.solid]
    record = oc.export(
        b.name,
        parts,
        notes="Stanehollow 1858 Merrock House: dressed quarry-limestone manor with Tuscan portico, east bay wing, twin chimneys & belvedere cupola.",
    )
    col_obj = bpy.data.objects.get("solid-colonly")
    if col_obj is not None:
        col_obj.hide_render = True
        col_obj.hide_viewport = True
    oc.preview(b.name, record["size_m"])


if __name__ == "__main__":
    build()
