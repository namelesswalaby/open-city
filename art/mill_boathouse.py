"""Tolvermill 1852 Mill-Pond Skiff & Boathouse (`mill_boathouse`).

Standing List Round 16 — Tolvermill building:
- 8.4 x 7.0 m weathered-sage vertical board-and-batten timber boathouse on sandstone
  river piers with split Welsh-slate gable roof, louvered timber ridge cupola (~7.4 m),
  and projecting +Z tackle-loft hoist beam.
- Twin open water-side boat slips (-Z) over a calm mill-pond basin holding two moored
  cedar-plank skiffs beside a walkable U-shaped interior timber catwalk.
- Step-free +Z double creek-lane doors under a bracketed slate rain hood, attached east
  cedar landing dock on timber pilings with mooring cleats & oar rack, and blank signs.
"""

import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))

import bpy
import oc_build as oc
from oc_game import Build

NAME = "mill_boathouse"

COLOURS = {
    "water": "#264754",
    "bank": "#57554d",
    "stone": "#857f73",
    "stone_dark": "#5e5a50",
    "sage": "#5d7362",
    "sage_dark": "#435447",
    "cream": "#ebe5d5",
    "navy": "#1f3247",
    "slate": "#2e343d",
    "slate_ridge": "#1f242b",
    "cedar": "#8c5f38",
    "deck": "#755a3e",
    "timber": "#423020",
    "skiff_red": "#8f3229",
    "skiff_white": "#e8e3d8",
    "buoy_orange": "#d95626",
    "iron": "#222529",
    "glass": "#385161",
    "lamp": "#ffebb8",
    "sign_panel": "#f0eadc",
}


class BoathouseBuild(Build):
    def __init__(self, name, mats):
        super().__init__(name)
        self._mats = mats
        self.first = mats["sage"]

    def _m(self, mat):
        return self._mats[mat] if isinstance(mat, str) else mat

    def _put(self, part, verts, faces, mat):
        if part is None:
            return
        slot = part._slot(mat)
        vs = [part._v(x, y, z) for (x, y, z) in verts]
        for f_idx in faces:
            f = part.bm.faces.new(tuple(vs[i] for i in f_idx))
            f.material_index = slot

    def box(self, c, s, mat, solid=True):
        return super().box(c, s, self._m(mat), solid=solid)

    def beam(self, a, b, w, h, mat, solid=True):
        return super().beam(a, b, w, h, self._m(mat), solid=solid)

    def gable_z(self, x0, x1, z_mid, thick, y0, y_peak, mat, solid=True):
        m = self._m(mat)
        xm = 0.5 * (x0 + x1)
        za = z_mid - 0.5 * thick
        zb = z_mid + 0.5 * thick
        verts = [
            (x0, -za, y0), (x1, -za, y0), (xm, -za, y_peak),
            (x0, -zb, y0), (x1, -zb, y0), (xm, -zb, y_peak),
        ]
        faces = [
            (0, 1, 2), (5, 4, 3),
            (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0),
        ]
        self._put(self.seen, verts, faces, m)
        if solid:
            self._put(self.solid, verts, faces, self.first)

    def roof_slope_x(self, z0, z1, x_a, y_a, x_b, y_b, thick, mat, solid=True):
        m = self._m(mat)
        if x_a > x_b:
            x_a, y_a, x_b, y_b = x_b, y_b, x_a, y_a
        verts = [
            (x_a, -z0, y_a - thick), (x_b, -z0, y_b - thick),
            (x_b, -z1, y_b - thick), (x_a, -z1, y_a - thick),
            (x_a, -z0, y_a),         (x_b, -z0, y_b),
            (x_b, -z1, y_b),         (x_a, -z1, y_a),
        ]
        faces = [
            (0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1),
            (2, 6, 7, 3), (3, 7, 4, 0), (1, 5, 6, 2),
        ]
        self._put(self.seen, verts, faces, m)
        if solid:
            self._put(self.solid, verts, faces, self.first)

    def frustum(self, cx, cz, y0, y1, r0, r1, mat, n=8, phase=0.0, solid=True):
        m = self._m(mat)
        verts = []
        for y, r in ((y0, r0), (y1, r1)):
            for i in range(n):
                phi = phase + 2.0 * math.pi * i / n
                verts.append((cx + r * math.cos(phi), -cz + r * math.sin(phi), y))
        faces = [
            tuple(range(n - 1, -1, -1)),
            tuple(range(n, 2 * n)),
        ]
        for i in range(n):
            j = (i + 1) % n
            faces.append((i, j, n + j, n + i))
        self._put(self.seen, verts, faces, m)
        if solid:
            self._put(self.solid, verts, faces, self.first)


def _skiff(b, cx, cz, hull_mat="cedar", trim_mat="skiff_white"):
    """Wooden mill-pond fishing skiff moored in slip (pointing toward -Z pond)."""
    # Main tapered hull body
    b.box((cx, 0.22, cz), (1.32, 0.36, 3.60), hull_mat, solid=True)
    # Tapered bow (-Z) and stern (+Z) blocks
    b.box((cx, 0.24, cz - 2.10), (0.86, 0.34, 0.72), hull_mat, solid=False)
    b.box((cx, 0.26, cz - 2.58), (0.42, 0.32, 0.34), hull_mat, solid=False)
    b.box((cx, 0.24, cz + 2.04), (1.02, 0.34, 0.56), hull_mat, solid=False)
    # Gunwale trim rails & three cedar bench thwarts
    for dx in (-0.64, 0.64):
        b.box((cx + dx, 0.43, cz), (0.07, 0.08, 3.64), trim_mat, solid=False)
    for dz in (-1.10, 0.0, 1.10):
        b.box((cx, 0.34, cz + dz), (1.22, 0.06, 0.28), "deck", solid=False)
    # Pair of wooden oars resting cleanly across thwarts
    for dx in (-0.34, 0.34):
        b.box((cx + dx, 0.40, cz + 0.10), (0.06, 0.05, 2.30), "cedar", solid=False)
        b.box((cx + dx, 0.40, cz - 1.15), (0.14, 0.04, 0.46), "cream", solid=False)


def _window_z(b, cx, cy, z_face, sign_out=1.0, w=1.12, h=1.24):
    out = z_face + sign_out * 0.03
    b.box((cx, cy, out), (w, h, 0.08), "cream", solid=False)
    b.box((cx, cy, out + sign_out * 0.025), (w - 0.14, h - 0.14, 0.04), "glass", solid=False)
    b.box((cx, cy, out + sign_out * 0.04), (0.05, h - 0.10, 0.04), "cream", solid=False)
    b.box((cx, cy, out + sign_out * 0.04), (w - 0.10, 0.05, 0.04), "cream", solid=False)
    b.box((cx, cy - 0.5 * h - 0.05, out + sign_out * 0.04), (w + 0.16, 0.09, 0.14), "timber", solid=False)


def _window_x(b, x_face, cy, cz, sign_out=-1.0, w=1.18, h=1.24):
    out = x_face + sign_out * 0.03
    b.box((out, cy, cz), (0.08, h, w), "cream", solid=False)
    b.box((out + sign_out * 0.025, cy, cz), (0.04, h - 0.14, w - 0.14), "glass", solid=False)
    b.box((out + sign_out * 0.04, cy, cz), (0.04, h - 0.10, 0.05), "cream", solid=False)
    b.box((out + sign_out * 0.04, cy, cz), (0.04, 0.05, w - 0.10), "cream", solid=False)
    b.box((out + sign_out * 0.04, cy - 0.5 * h - 0.05, cz), (0.14, 0.09, w + 0.16), "timber", solid=False)


def build():
    oc.reset()
    shiny = ("water", "glass", "iron", "lamp")
    mats = {k: oc.mat(k, v, rough=0.22 if k == "water" else (0.32 if k in shiny else 0.90)) for k, v in COLOURS.items()}
    for role, col, strength in (
        ("glass", (0.44, 0.58, 0.68, 1.0), 0.14),
        ("lamp", (1.00, 0.91, 0.66, 1.0), 1.90),
    ):
        bsdf = mats[role].node_tree.nodes.get("Principled BSDF")
        for inp in ("Emission Color", "Emission"):
            if inp in bsdf.inputs:
                bsdf.inputs[inp].default_value = col
                break
        if "Emission Strength" in bsdf.inputs:
            bsdf.inputs["Emission Strength"].default_value = strength

    b = BoathouseBuild(NAME, mats)

    # Coordinates:
    # Main boathouse: X in [-4.20, +4.20] (8.40 m), Z in [-4.20, +2.80] (7.00 m), deck y = 0.24 m, eave y = 3.65 m, ridge y = 6.10 m
    # East landing dock: X in [+4.20, +6.15], Z in [-4.20, +2.80]
    # Front gravel bank apron: Z in [+2.80, +4.95]; Pond water basin under slips & dock: Z in [-5.15, +2.80]
    BX0, BX1 = -4.20, 4.20
    BZ0, BZ1 = -4.20, 2.80
    WT = 0.26
    DECK_Y = 0.24
    EAVE_Y = 3.65
    RIDGE_Y = 6.10

    # Ground bank (+Z half) & calm pond water basin (-Z half)
    b.box((0.95, -0.05, 3.88), (11.50, 0.14, 2.15), "bank", solid=True)
    b.box((0.95, 0.02, -1.25), (11.50, 0.08, 8.15), "water", solid=True)

    # Dressed sandstone bank retaining wall along z = +2.80 & corner river piers
    b.box((0.95, 0.14, BZ1), (11.40, 0.32, 0.36), "stone", solid=True)
    for px in (BX0 + 0.25, 0.0, BX1 - 0.25):
        for pz in (BZ0 + 0.25, -0.70, BZ1 - 0.20):
            b.box((px, 0.14, pz), (0.52, 0.32, 0.52), "stone_dark", solid=True)

    # Walkable U-shaped interior timber catwalk (y = 0.24 m) around twin boat slips!
    # Rear/front cross deck (+Z side of interior, z = +0.85..+2.80)
    b.box((0.0, DECK_Y - 0.04, 1.82), (BX1 - BX0 - 0.20, 0.10, 1.95), "deck", solid=True)
    # West side catwalk, center finger pier (x = -0.35..+0.35), and East side catwalk
    b.box((BX0 + 0.58, DECK_Y - 0.04, -1.65), (0.92, 0.10, 5.10), "deck", solid=True)
    b.box((0.0, DECK_Y - 0.04, -1.65), (0.76, 0.10, 5.10), "deck", solid=True)
    b.box((BX1 - 0.58, DECK_Y - 0.04, -1.65), (0.92, 0.10, 5.10), "deck", solid=True)

    # Gentle timber threshold plank ramp at +Z front double door seated flush into threshold
    b.box((0.0, 0.12, BZ1 + 0.44), (2.70, 0.16, 0.96), "deck", solid=True)

    # Two moored cedar-plank skiffs resting calmly in the West (-1.85) and East (+1.85) slips!
    _skiff(b, -1.88, -2.05, hull_mat="cedar", trim_mat="skiff_white")
    _skiff(b, 1.88, -1.80, hull_mat="skiff_red", trim_mat="cream")

    # --- MAIN BOATHOUSE WALLS ---
    # Front wall (+Z = +2.80) with centered open double doors x in [-1.05, +1.05] (2.10 m wide, y = DECK_Y..2.59)
    FD0, FD1 = -1.05, 1.05
    FDH = 2.59
    for sx0, sx1 in ((BX0, FD0), (FD1, BX1)):
        b.box((0.5 * (sx0 + sx1), DECK_Y + (EAVE_Y - DECK_Y) * 0.5, BZ1 - WT * 0.5), (sx1 - sx0, EAVE_Y - DECK_Y, WT), "sage", solid=True)
    b.box((0.0, FDH + (EAVE_Y - FDH) * 0.5, BZ1 - WT * 0.5), (FD1 - FD0, EAVE_Y - FDH, WT), "sage", solid=True)
    b.box((0.0, FDH + 0.07, BZ1 + 0.03), (FD1 - FD0 + 0.26, 0.14, 0.12), "cream", solid=False)
    # Swung-open cream-trimmed navy double doors flanking front doorway
    for sx in (FD0 - 0.54, FD1 + 0.54):
        b.box((sx, 1.40, BZ1 + 0.06), (0.98, 2.30, 0.07), "navy", solid=False)
        b.box((sx, 1.40, BZ1 + 0.10), (0.80, 2.12, 0.03), "sage_dark", solid=False)
    # Small bracketed slate rain hood above front double doors
    b.box((0.0, FDH + 0.24, BZ1 + 0.50), (2.96, 0.12, 0.96), "slate", solid=False)
    for hx in (-1.34, 1.34):
        b.beam((hx, FDH - 0.30, BZ1 + 0.04), (hx, FDH + 0.18, BZ1 + 0.84), 0.08, 0.08, "timber", solid=False)

    # Water-side rear wall (-Z = -4.20) with TWO wide open boat-slip portals!
    # West slip x in [-3.25, -0.55], East slip x in [+0.55, +3.25], height y = 0.0..2.75 m!
    SLIP_H = 2.75
    for sx0, sx1 in ((BX0, -3.25), (-0.55, 0.55), (3.25, BX1)):
        b.box((0.5 * (sx0 + sx1), DECK_Y + (EAVE_Y - DECK_Y) * 0.5, BZ0 + WT * 0.5), (sx1 - sx0, EAVE_Y - DECK_Y, WT), "sage", solid=True)
    b.box((0.0, SLIP_H + (EAVE_Y - SLIP_H) * 0.5, BZ0 + WT * 0.5), (BX1 - BX0, EAVE_Y - SLIP_H, WT), "sage", solid=True)
    # Cream slip lintel beam across water portals
    b.box((0.0, SLIP_H + 0.07, BZ0 - 0.03), (7.10, 0.14, 0.12), "cream", solid=False)

    # West wall (-X = -4.20) solid + East wall (+X = +4.20) with open side dock doorway (z in [+0.65, +1.85], 1.20 m wide)!
    b.box((BX0 + WT * 0.5, DECK_Y + (EAVE_Y - DECK_Y) * 0.5, -0.70), (WT, EAVE_Y - DECK_Y, BZ1 - BZ0), "sage", solid=True)
    for sz0, sz1 in ((BZ0, 0.65), (1.85, BZ1)):
        b.box((BX1 - WT * 0.5, DECK_Y + (EAVE_Y - DECK_Y) * 0.5, 0.5 * (sz0 + sz1)), (WT, EAVE_Y - DECK_Y, sz1 - sz0), "sage", solid=True)
    b.box((BX1 - WT * 0.5, 2.48 + (EAVE_Y - 2.48) * 0.5, 1.25), (WT, EAVE_Y - 2.48, 1.20), "sage", solid=True)
    b.box((BX1 + 0.03, 2.54, 1.25), (0.12, 0.12, 1.44), "cream", solid=False)

    # Vertical board-and-batten timber battens along side walls & corner trim boards
    for bz in (-3.60, -2.70, -1.80, -0.90, 0.0, 0.90, 1.80):
        b.box((BX0 - 0.018, 1.95, bz), (0.035, EAVE_Y - DECK_Y - 0.10, 0.05), "sage_dark", solid=False)
        if not (0.55 <= bz <= 1.95):
            b.box((BX1 + 0.018, 1.95, bz), (0.035, EAVE_Y - DECK_Y - 0.10, 0.05), "sage_dark", solid=False)
    for cx in (BX0 + 0.04, BX1 - 0.04):
        for cz in (BZ0 + 0.04, BZ1 - 0.04):
            b.box((cx, EAVE_Y * 0.5 + 0.08, cz), (0.15, EAVE_Y - 0.12, 0.15), "cream", solid=False)

    # Windows (cleanly outboard of swung-open doors!)
    _window_z(b, -3.05, 1.92, BZ1, sign_out=1.0, w=1.08, h=1.22)
    _window_z(b, 3.05, 1.92, BZ1, sign_out=1.0, w=1.08, h=1.22)
    _window_x(b, BX0, 1.92, -2.45, sign_out=-1.0, w=1.18, h=1.22)
    _window_x(b, BX0, 1.92, 0.85, sign_out=-1.0, w=1.18, h=1.22)
    _window_x(b, BX1, 1.92, -2.10, sign_out=1.0, w=1.24, h=1.22)

    # --- GABLE ENDS, TACKLE-LOFT HOIST, SPLIT WELSH-SLATE ROOF & RIDGE CUPOLA ---
    b.gable_z(BX0, BX1, BZ1 - WT * 0.5, WT, EAVE_Y, RIDGE_Y, "sage", solid=True)
    b.gable_z(BX0, BX1, BZ0 + WT * 0.5, WT, EAVE_Y, RIDGE_Y, "sage", solid=True)
    # Front tackle-loft double hatch & projecting timber hoist beam under +Z peak
    b.box((0.0, 4.78, BZ1 + 0.04), (1.28, 1.12, 0.08), "cream", solid=False)
    b.box((0.0, 4.78, BZ1 + 0.07), (1.10, 0.96, 0.04), "navy", solid=False)
    b.box((0.0, 4.78, BZ1 + 0.09), (0.05, 0.96, 0.04), "cream", solid=False)
    b.box((0.0, 5.58, BZ1 + 0.45), (0.16, 0.16, 1.10), "timber", solid=False)
    b.box((0.0, 5.36, BZ1 + 0.86), (0.08, 0.30, 0.18), "iron", solid=False)
    # Rear gable small window
    b.box((0.0, 4.72, BZ0 - 0.04), (1.10, 0.94, 0.08), "cream", solid=False)
    b.box((0.0, 4.72, BZ0 - 0.07), (0.94, 0.78, 0.04), "glass", solid=False)

    # Blank front gable fascia signboard (`sign_panel`, 3.40 x 0.44 m) mounted cleanly above rain hood & below loft hatch!
    b.box((0.0, 3.68, BZ1 + 0.06), (3.58, 0.58, 0.09), "navy", solid=False)
    b.box((0.0, 3.68, BZ1 + 0.11), (3.40, 0.44, 0.04), "sign_panel", solid=False)

    # Split Welsh-slate gable roof slopes along Z (z = -4.65..+3.28)
    RZ0, RZ1 = BZ0 - 0.46, BZ1 + 0.48
    slope = (RIDGE_Y - EAVE_Y) / (0.5 * (BX1 - BX0))
    drop = slope * 0.44
    b.roof_slope_x(RZ0, RZ1, BX0 - 0.44, EAVE_Y - drop + 0.16, 0.0, RIDGE_Y + 0.16, 0.18, "slate", solid=True)
    b.roof_slope_x(RZ0, RZ1, 0.0, RIDGE_Y + 0.16, BX1 + 0.44, EAVE_Y - drop + 0.16, 0.18, "slate", solid=True)
    b.box((0.0, RIDGE_Y + 0.15, -0.70), (0.24, 0.16, RZ1 - RZ0 + 0.08), "slate_ridge", solid=False)

    # Centered square louvered timber ridge ventilator cupola (peak 7.42 m)
    CZ_C = -0.70
    b.box((0.0, 6.26, CZ_C), (1.26, 0.56, 1.26), "cream", solid=True)
    b.box((0.0, 6.68, CZ_C), (1.06, 0.48, 1.06), "navy", solid=False)
    for k in range(4):
        sx = -0.50 if k in (0, 3) else 0.50
        sz = -0.50 if k in (0, 1) else 0.50
        b.box((sx, 6.68, CZ_C + sz), (0.12, 0.56, 0.12), "cream", solid=False)
    b.frustum(0.0, CZ_C, 6.94, 7.36, 0.90, 0.10, "slate", n=4, phase=math.pi / 4.0, solid=True)
    b.box((0.0, 7.42, CZ_C), (0.06, 0.24, 0.06), "iron", solid=False)

    # --- EAST CEDAR LANDING DOCK ON TIMBER PILINGS (+X = +4.20..+6.15, Z = -4.20..+2.80) ---
    DX0, DX1 = BX1, 6.15
    b.box((0.5 * (DX0 + DX1), DECK_Y - 0.04, -0.70), (DX1 - DX0, 0.10, BZ1 - BZ0), "cedar", solid=True)
    # Round timber dock pilings rising proudly as mooring bollards along east edge!
    for pz in (-3.95, -1.60, 0.70, 2.55):
        b.frustum(DX1 - 0.16, pz, -0.05, 0.96, 0.13, 0.12, "timber", n=8, solid=True)
        b.frustum(DX1 - 0.16, pz, 0.94, 1.00, 0.14, 0.10, "cream", n=8, solid=False)
    # Wooden lakeside tackle bench & hanging orange lifebuoy on east wall
    b.box((BX1 + 0.50, 0.54, -0.55), (0.58, 0.08, 1.65), "deck", solid=True)
    for dz in (-1.20, 0.10):
        b.box((BX1 + 0.50, 0.38, dz), (0.48, 0.28, 0.10), "timber", solid=False)
    b.box((BX1 + 0.06, 1.68, -0.20), (0.08, 0.56, 0.56), "buoy_orange", solid=False)
    b.box((BX1 + 0.08, 1.68, -0.20), (0.06, 0.26, 0.26), "sage", solid=False)

    # Freestanding timber pond-rules notice board (`sign_panel`) beside east dock lane approach
    NX, NZ = 5.20, BZ1 + 0.85
    for dx in (-0.64, 0.64):
        b.box((NX + dx, 0.98, NZ), (0.10, 1.96, 0.10), "timber", solid=True)
    b.box((NX, 1.42, NZ), (1.32, 0.86, 0.09), "navy", solid=True)
    b.box((NX, 1.42, NZ + 0.05), (1.16, 0.72, 0.04), "sign_panel", solid=False)
    b.box((NX, 1.90, NZ), (1.52, 0.09, 0.28), "slate", solid=False)

    # Interior tackle bench & hanging marine lamps
    b.box((-2.85, 0.78, 2.05), (1.75, 0.10, 0.66), "deck", solid=True)
    for lx in (-3.55, -2.15):
        b.box((lx, 0.50, 2.05), (0.10, 0.52, 0.58), "timber", solid=False)
    for lz in (-2.00, 1.20):
        b.box((0.0, 3.25, lz), (0.04, 0.72, 0.04), "iron", solid=False)
        b.box((0.0, 2.84, lz), (0.20, 0.20, 0.20), "lamp", solid=False)

    notes = (
        "1852 Tolvermill Mill-Pond Skiff & Boathouse: weathered-sage board-and-batten timber "
        "boathouse on sandstone river piers with split Welsh-slate gable roof, louvered "
        "ridge cupola (7.42 m), projecting +Z tackle-loft hoist beam, twin open -Z water "
        "boat slips holding two moored cedar-plank skiffs beside a walkable U-shaped interior "
        "catwalk, east cedar landing dock on timber pilings, and blank gable & dock signs."
    )
    record = oc.export(b.name, [b.seen, b.solid], notes=notes)

    col = bpy.data.objects.get("solid-colonly")
    if col is not None:
        col.hide_render = True
        col.hide_viewport = True
    oc.preview(b.name, record["size_m"])


if __name__ == "__main__":
    build()
