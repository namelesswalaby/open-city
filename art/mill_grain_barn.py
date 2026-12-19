"""Standing List Round 10: Tolvermill Grain Receiving Barn & Flour Shed (`mill_grain_barn`).

Design sheet: staging/gemini/design_mill_grain_barn.md
1842 sandstone-base & barn-red vertical-board grain barn and covered flour-loading shed for
Tolvermill's independent grist mill (`mods/base/lore/city.md:585-588, 592`):
  * `10.0 x 9.2 m` timber barn over a coursed sandstone plinth with pitched galvanized-slate
    gable roof (`ridge = 7.45 m`), projecting front hoist hood & iron pulley, centered
    louvered ridge cupola (`8.8 m`), and a `2.8 x 7.6 m` east covered flour-loading lean-to.
  * Straight drive-through `3.80 x 3.80 m` front & rear sliding barn doors (rolled open on
    iron tracks), walkable plank alley, west slatted grain cribs, platform sack scale, and
    stacked linen sacks of Tolvermill Flour.
  * Origin on ground at middle (y = 0.00 m), +Z mill-lane front, -Z rear exit.
  * Blank `sign_panel` faces only (zero text). 2 parts: `mill_grain_barn` + `solid-colonly`.

Run with:  python3 art/build.py mill_grain_barn
Writes mods/base/models/mill_grain_barn.glb and art/data/mill_grain_barn_*.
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
    "sandstone": "#a49680",
    "sandstone_dark": "#7c715e",
    "barn_red": "#88352b",
    "barn_red_dark": "#64241c",
    "trim_cream": "#efe9dc",
    "roof_metal": "#495159",
    "timber": "#785738",
    "timber_dark": "#4c3622",
    "floor_plank": "#8c6d4a",
    "grain_gold": "#cfa64c",
    "sack_linen": "#ddd2ba",
    "iron": "#2c3036",
    "brass": "#c69e3d",
    "glass": "#496370",
    "concrete": "#98948c",
    "lamp": "#f7e8b6",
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


def _barn_window(b, axis, fixed, center, y0, y1, width, thick, m):
    ym = 0.5 * (y0 + y1)
    yh = y1 - y0
    fw = 0.06
    fd = thick + 0.06
    if axis == "x":
        b.box((center, ym, fixed), (width - 0.08, yh - 0.08, 0.045), m["glass"], solid=True)
        b.box((center, y1 - fw / 2, fixed), (width, fw, fd), m["trim_cream"])
        b.box((center, y0 + fw / 2, fixed), (width, fw, fd), m["trim_cream"])
        b.box((center - width / 2 + fw / 2, ym, fixed), (fw, yh - 2 * fw, fd), m["trim_cream"])
        b.box((center + width / 2 - fw / 2, ym, fixed), (fw, yh - 2 * fw, fd), m["trim_cream"])
        b.box((center, ym, fixed), (0.04, yh - 2 * fw, 0.07), m["trim_cream"])
        b.box((center, ym, fixed), (width - 2 * fw, 0.04, 0.07), m["trim_cream"])
    else:
        b.box((fixed, ym, center), (0.045, yh - 0.08, width - 0.08), m["glass"], solid=True)
        b.box((fixed, y1 - fw / 2, center), (fd, fw, width), m["trim_cream"])
        b.box((fixed, y0 + fw / 2, center), (fd, fw, width), m["trim_cream"])
        b.box((fixed, ym, center - width / 2 + fw / 2), (fd, yh - 2 * fw, fw), m["trim_cream"])
        b.box((fixed, ym, center + width / 2 - fw / 2), (fd, yh - 2 * fw, fw), m["trim_cream"])
        b.box((fixed, ym, center), (0.07, yh - 2 * fw, 0.04), m["trim_cream"])
        b.box((fixed, ym, center), (0.07, 0.04, width - 2 * fw), m["trim_cream"])


def build():
    oc.reset()
    shiny = ("glass", "brass", "lamp")
    m = {k: oc.mat(k, v, rough=0.32 if k in shiny else 0.90) for k, v in COLOURS.items()}
    for role, col, strength in (
        ("lamp", (1.00, 0.90, 0.65, 1.0), 1.65),
        ("glass", (0.45, 0.62, 0.70, 1.0), 0.14),
    ):
        bsdf = m[role].node_tree.nodes.get("Principled BSDF")
        for inp in ("Emission Color", "Emission"):
            if inp in bsdf.inputs:
                bsdf.inputs[inp].default_value = col
                break
        if "Emission Strength" in bsdf.inputs:
            bsdf.inputs["Emission Strength"].default_value = strength

    b = Build("mill_grain_barn")
    b.first = m["barn_red"]

    # ---- Layout Constants ----
    T = 0.30
    FLOOR_Y = 0.04
    PLINTH_H = 0.85
    EAVE_Y = 4.65
    RIDGE_Y = 7.45

    # Main Grain Barn: X: -5.80..+4.20 (10.0 m, center -0.80), Z: -4.60..+4.60 (9.20 m)
    BX0, BX1 = -5.80, 4.20
    BCX = 0.5 * (BX0 + BX1)         # -0.80
    BZ0, BZ1 = -4.60, 4.60
    DOOR_X = -1.60                  # drive-through wagon bay centered at x = -1.60 (width 3.80 m)

    # East Covered Bagged-Flour Loading Lean-To: X: +4.20..+7.00, Z: -3.80..+3.80
    LX1 = 7.00
    LZ0, LZ1 = -3.80, 3.80
    DOCK_H = 0.78

    # ---- Ground Aprons & Plank Barn Floor ----
    b.box((DOOR_X, 0.02, BZ1 + 0.50), (4.80, 0.04, 1.00), m["concrete"])
    b.box((DOOR_X, 0.02, BZ0 - 0.50), (4.80, 0.04, 1.00), m["concrete"])
    b.box((BCX, FLOOR_Y / 2, 0.0), (BX1 - BX0 - 0.14, FLOOR_Y, BZ1 - BZ0 - 0.14), m["floor_plank"])

    # ---- 1. COURSED SANDSTONE PLINTH (y = 0..0.85, breaks cleanly at drive-through & east door) ----
    b.box((BX0 + T / 2, PLINTH_H / 2, 0.0), (T + 0.08, PLINTH_H, BZ1 - BZ0 + 0.08), m["sandstone"], solid=True)
    # Front & rear plinth break at wagon bay (DOOR_X - 1.90 .. DOOR_X + 1.90 -> -3.50 .. +0.30)
    for fz in (BZ1 - T / 2, BZ0 + T / 2):
        b.box((0.5 * (BX0 - 3.50), PLINTH_H / 2, fz), (-3.50 - BX0 + 0.06, PLINTH_H, T + 0.08), m["sandstone"], solid=True)
        b.box((0.5 * (0.30 + BX1), PLINTH_H / 2, fz), (BX1 - 0.30 + 0.06, PLINTH_H, T + 0.08), m["sandstone"], solid=True)
    # East plinth breaks at step-free side passage (z = +2.10..+3.40)
    b.box((BX1 - T / 2, PLINTH_H / 2, 0.5 * (BZ0 + 2.10)), (T + 0.08, PLINTH_H, 2.10 - BZ0 + 0.06), m["sandstone"], solid=True)
    b.box((BX1 - T / 2, PLINTH_H / 2, 0.5 * (3.40 + BZ1)), (T + 0.08, PLINTH_H, BZ1 - 3.40 + 0.06), m["sandstone"], solid=True)

    # ---- 2. BARN-RED BOARD-AND-BATTEN WALLS & SLIDING WAGON DOORS ----
    # Front (+Z) & Rear (-Z) walls: open 3.80 x 3.80 m drive-through wagon bay + east window
    fb_ops = [
        (DOOR_X - 1.90, DOOR_X + 1.90, FLOOR_Y, 3.84),
        (1.65, 2.85, 1.55, 2.75),
    ]
    _wall_with_openings(b, "x", BZ1 - T / 2, BX0, BX1, PLINTH_H, EAVE_Y, T, m["barn_red"], fb_ops)
    _wall_with_openings(b, "x", BZ0 + T / 2, BX0, BX1, PLINTH_H, EAVE_Y, T, m["barn_red"], fb_ops)
    _barn_window(b, "x", BZ1 - T / 2, 2.25, 1.55, 2.75, 1.20, T, m)
    _barn_window(b, "x", BZ0 + T / 2, 2.25, 1.55, 2.75, 1.20, T, m)

    # Cream wagon-door jamb trim, iron overhead slider tracks & rolled-open cross-braced barn doors!
    for fz, sgn in ((BZ1, 1.0), (BZ0, -1.0)):
        b.box((DOOR_X - 1.95, 1.94, fz - sgn * T / 2), (0.12, 3.84, T + 0.08), m["trim_cream"])
        b.box((DOOR_X + 1.95, 1.94, fz - sgn * T / 2), (0.12, 3.84, T + 0.08), m["trim_cream"])
        b.box((DOOR_X, 3.92, fz - sgn * T / 2), (4.06, 0.14, T + 0.08), m["trim_cream"])
        # Overhead black iron sliding-door rail & two open door leaves parked cleanly outside jambs
        b.box((DOOR_X + 0.20, 4.02, fz + sgn * 0.12), (7.60, 0.10, 0.08), m["iron"])
        # West leaf rolled west (x = -4.60), East leaf rolled east (x = +1.35)
        for dx in (-4.60, 1.35):
            b.box((dx, 1.95, fz + sgn * 0.10), (1.92, 3.74, 0.09), m["barn_red_dark"])
            b.box((dx, 3.74, fz + sgn * 0.15), (1.92, 0.12, 0.05), m["trim_cream"])
            b.box((dx, 0.22, fz + sgn * 0.15), (1.92, 0.12, 0.05), m["trim_cream"])
            b.beam((dx - 0.85, 0.28, fz + sgn * 0.15), (dx + 0.85, 3.68, fz + sgn * 0.15), 0.10, 0.05, m["trim_cream"])
            b.beam((dx + 0.85, 0.28, fz + sgn * 0.15), (dx - 0.85, 3.68, fz + sgn * 0.15), 0.10, 0.05, m["trim_cream"])

    # West wall: 3 high barn windows above interior grain cribs
    w_ops = [(-3.00, -1.90, 2.35, 3.45), (-0.55, 0.55, 2.35, 3.45), (1.90, 3.00, 2.35, 3.45)]
    _wall_with_openings(b, "z", BX0 + T / 2, BZ0, BZ1, PLINTH_H, EAVE_Y, T, m["barn_red"], w_ops)
    for wz in (-2.45, 0.0, 2.45):
        _barn_window(b, "z", BX0 + T / 2, wz, 2.35, 3.45, 1.10, T, m)

    # East wall: loading hatch onto the 0.78 m dock (z = -2.2..-0.4) + step-free side door (z = +2.1..+3.4)
    e_ops = [
        (-2.20, -0.40, DOCK_H, 2.85),   # wide bagged-flour dock loading portal
        ( 2.10,  3.40, FLOOR_Y, 2.24),  # step-free east side doorway
    ]
    _wall_with_openings(b, "z", BX1 - T / 2, BZ0, BZ1, PLINTH_H, EAVE_Y, T, m["barn_red"], e_ops)
    b.box((BX1 - T / 2, 1.14, 2.06), (T + 0.06, 2.22, 0.09), m["trim_cream"])
    b.box((BX1 - T / 2, 1.14, 3.44), (T + 0.06, 2.22, 0.09), m["trim_cream"])
    b.box((BX1 - T / 2, 2.29, 2.75), (T + 0.06, 0.10, 1.48), m["trim_cream"])

    # Cream corner trim boards & vertical timber batten accents
    for cx in (BX0, BX1):
        for cz in (BZ0, BZ1):
            b.box((cx, 0.5 * (PLINTH_H + EAVE_Y), cz), (0.16, EAVE_Y - PLINTH_H, 0.16), m["trim_cream"])

    # ---- 3. GABLE ROOF, FRONT GRAIN-HOIST HOOD, BLANK `sign_panel` & LOUVERED CUPOLA ----
    # Flush gable prism (Z: -4.60..+4.60) so front loft door & fascia `sign_panel` sit cleanly proud!
    b.gable((BCX, EAVE_Y, 0.0), (BX1 - BX0 + 0.80, BZ1 - BZ0), RIDGE_Y - EAVE_Y, m["roof_metal"], ridge="z", ends=m["barn_red"], solid=True)
    b.box((BCX, RIDGE_Y + 0.08, 0.0), (0.28, 0.14, BZ1 - BZ0 + 0.48), m["trim_cream"])
    for fz in (BZ1 + 0.08, BZ0 - 0.08):
        b.beam((BX0 - 0.40, EAVE_Y - 0.08, fz), (BCX, RIDGE_Y + 0.04, fz), 0.14, 0.22, m["trim_cream"])
        b.beam((BX1 + 0.40, EAVE_Y - 0.08, fz), (BCX, RIDGE_Y + 0.04, fz), 0.14, 0.22, m["trim_cream"])
    # Front grain-hoist projecting peak hood & iron trolley pulley beam (+Z at BCX)
    b.beam((BCX, RIDGE_Y - 0.35, BZ1 - 0.10), (BCX, RIDGE_Y - 0.35, BZ1 + 1.35), 0.20, 0.20, m["timber_dark"])
    b.box((BCX, RIDGE_Y - 0.62, BZ1 + 1.15), (0.18, 0.34, 0.34), m["iron"])         # iron hoist pulley wheel
    # Front loft loading door (shut, cream-framed) & blank barn fascia `sign_panel` (4.60 x 0.62 m)
    b.box((BCX, 5.78, BZ1 + 0.05), (1.45, 1.35, 0.08), m["barn_red_dark"])
    b.box((BCX, 5.78, BZ1 + 0.10), (1.56, 0.10, 0.05), m["trim_cream"])
    b.box((BCX, 4.48, BZ1 + 0.05), (4.76, 0.74, 0.07), m["trim_cream"])
    b.box((BCX, 4.48, BZ1 + 0.09), (4.60, 0.62, 0.04), m["sign_panel"])
    # Centered louvered ridge cupola with pyramidal cap & brass finial (8.80 m!)
    b.box((BCX, RIDGE_Y + 0.36, 0.0), (1.50, 0.92, 1.50), m["barn_red"], solid=True)
    b.box((BCX, RIDGE_Y + 0.46, 0.0), (1.58, 0.56, 1.04), m["iron"])
    b.box((BCX, RIDGE_Y + 0.46, 0.0), (1.04, 0.56, 1.58), m["iron"])
    b.box((BCX, RIDGE_Y + 0.86, 0.0), (1.72, 0.12, 1.72), m["trim_cream"])
    b.seen.prism((BCX, 0.0, RIDGE_Y + 0.92, 1.66, 1.66), (BCX, 0.0, RIDGE_Y + 1.58, 0.16, 0.16), m["roof_metal"])
    b.box((BCX, RIDGE_Y + 1.82, 0.0), (0.06, 0.48, 0.06), m["brass"])

    # ---- 4. EAST COVERED BAGGED-FLOUR LOADING LEAN-TO & TIMBER DOCK (X +4.2..+7.0) ----
    # Raised 0.78 m timber truck-height loading dock (z = -3.8..+1.6, leaving +1.6..+3.8 flush for east door!)
    b.box((5.55, DOCK_H / 2, -1.10), (2.70, DOCK_H, 5.40), m["timber"], solid=True)
    b.box((5.55, DOCK_H + 0.04, -1.10), (2.80, 0.08, 5.50), m["floor_plank"])
    # 3 timber dock steps at south end of dock (z = +1.6..+2.3)
    for st in range(3):
        b.box((5.95, 0.13 + st * 0.25, 2.25 - st * 0.28), (1.10, 0.24, 0.30), m["timber_dark"], solid=True)
    # Three timber lean-to posts & sloped metal shed roof
    for pz in (-3.65, 0.0, 3.65):
        b.box((LX1 - 0.18, 1.58, pz), (0.20, 3.16, 0.20), m["timber_dark"], solid=True)
    b.beam((BX1 - 0.05, 4.18, 0.0), (LX1 + 0.34, 3.04, 0.0), LZ1 - LZ0 + 0.76, 0.14, m["roof_metal"], solid=True)
    # Blank east dock grain-price chalkboard (`sign_panel`, 1.20 x 0.72 m) mounted on east barn wall
    b.box((BX1 + 0.04, 1.95, 0.55), (0.06, 0.84, 1.32), m["timber_dark"])
    b.box((BX1 + 0.08, 1.95, 0.55), (0.04, 0.72, 1.20), m["sign_panel"])
    # Stacked linen sacks of Tolvermill Flour waiting on the covered loading dock
    for sz in (-2.90, -1.85):
        for sy in (DOCK_H + 0.18, DOCK_H + 0.42, DOCK_H + 0.66):
            b.box((6.10, sy, sz), (0.84, 0.22, 0.56), m["sack_linen"], solid=True)

    # ---- 5. WALKABLE INTERIOR: GRAIN CRIBS, SACK SCALE & FLOUR PALLETS ----
    # Exposed overhead heavy-timber tie-beams & warm hanging barn lamps
    for tz in (-2.40, 0.0, 2.40):
        b.box((BCX, EAVE_Y - 0.16, tz), (BX1 - BX0 - 0.50, 0.20, 0.20), m["timber_dark"])
        b.box((DOOR_X, EAVE_Y - 0.42, tz), (0.05, 0.36, 0.05), m["iron"])
        b.box((DOOR_X, EAVE_Y - 0.62, tz), (0.28, 0.14, 0.28), m["lamp"])
    # West slatted wooden wheat/corn grain cribs (x = -5.4..-3.9, clear of wagon drive-through!)
    for gz in (-2.30, 1.40):
        b.box((-4.65, 0.78, gz), (1.40, 1.48, 3.10), m["timber"], solid=True)
        b.box((-4.65, 1.56, gz), (1.24, 0.16, 2.90), m["grain_gold"])          # visible golden grain top
    # East interior platform sack scale & stacked Tolvermill Flour pallets (x = +1.5..+3.6)
    b.box((1.95, 0.16, 0.20), (1.10, 0.24, 1.10), m["iron"], solid=True)
    b.box((2.42, 0.86, 0.20), (0.14, 1.45, 0.14), m["iron"])
    b.box((2.15, 1.42, 0.20), (0.56, 0.10, 0.08), m["brass"])                  # brass balance beam
    for pz in (-2.60, -1.20):
        b.box((2.65, 0.12, pz), (1.20, 0.16, 1.10), m["timber_dark"], solid=True)
        for sy in (0.32, 0.56, 0.80):
            b.box((2.65, sy, pz), (1.02, 0.22, 0.86), m["sack_linen"], solid=True)

    parts = [b.seen, b.solid]
    record = oc.export(
        b.name,
        parts,
        notes="Tolvermill 1842 Grain Receiving Barn & Flour Shed: drive-through sliding barn doors, sandstone plinth, hoist hood, cupola, covered east flour dock & grain cribs.",
    )
    col_obj = bpy.data.objects.get("solid-colonly")
    if col_obj is not None:
        col_obj.hide_render = True
        col_obj.hide_viewport = True
    oc.preview(b.name, record["size_m"])


if __name__ == "__main__":
    build()
