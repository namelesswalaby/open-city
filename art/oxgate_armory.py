"""Oxgate 1916 Castellated Brick Municipal Armory (`oxgate_armory`).

Standing List Round 16 — Oxgate building:
- Castellated Midwest red-brick & Indiana-limestone headhouse flanked by twin square
  crenellated corner watch towers (11.6 m), rusticated limestone sally-port entrance
  (+Z, 3.60 x 3.40 m), carved blank civic name tablet, front-west ceremonial flagpole
  (12.6 m) flying a navy-and-gold civic pennant, and front-east bulletin kiosk.
- Attached clear-span buttressed brick Drill Hall (-Z) beneath a 3-segment dark-slate
  barrel-vault roof and raised glazed skylight ridge monitor (10.95 m), with a wide open
  rear drive-in motor bay (4.20 x 3.80 m) flanked by safety bollards.
- Walkable hardwood drill hall & terrazzo foyer with twin oak archive display cases,
  exposed steel roof trusses, and six hanging warm high-bay lamps.
"""

import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))

import bpy
import oc_build as oc
from oc_game import Build

NAME = "oxgate_armory"

COLOURS = {
    "apron": "#6e6c66",
    "terrazzo": "#a8a296",
    "hardwood": "#9e7344",
    "stone": "#d1c9b8",
    "stone_dark": "#a19888",
    "brick": "#8c3a2b",
    "brick_dark": "#69281d",
    "slate": "#2d323a",
    "slate_ridge": "#1e2228",
    "iron": "#22252a",
    "steel": "#454c54",
    "yellow": "#d9a621",
    "oak": "#6e4b2a",
    "navy": "#1c3354",
    "gold": "#d1a63f",
    "cream": "#ede7d8",
    "glass": "#3e586b",
    "lamp": "#ffefc2",
    "sign_panel": "#f2ede0",
}


class ArmoryBuild(Build):
    def __init__(self, name, mats):
        super().__init__(name)
        self._mats = mats
        self.first = mats["brick"]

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


def _win_z(b, cx, cy, z_face, sign_out=1.0, w=1.40, h=2.10):
    """Multi-pane armory window with strictly proud non-coplanar glass & limestone trim."""
    out = z_face + sign_out * 0.03
    b.box((cx, cy, out), (w, h, 0.08), "iron", solid=False)
    b.box((cx, cy, out + sign_out * 0.036), (w - 0.14, h - 0.14, 0.04), "glass", solid=False)
    b.box((cx, cy, out + sign_out * 0.054), (0.05, h - 0.10, 0.04), "cream", solid=False)
    for dy in (-h * 0.18, h * 0.18):
        b.box((cx, cy + dy, out + sign_out * 0.054), (w - 0.10, 0.05, 0.04), "cream", solid=False)
    b.box((cx, cy - 0.5 * h - 0.07, out + sign_out * 0.04), (w + 0.24, 0.14, 0.18), "stone", solid=False)
    b.box((cx, cy + 0.5 * h + 0.08, out + sign_out * 0.04), (w + 0.26, 0.16, 0.16), "stone", solid=False)


def _win_x(b, x_face, cy, cz, sign_out=1.0, w=2.00, h=2.70):
    out = x_face + sign_out * 0.03
    b.box((out, cy, cz), (0.08, h, w), "iron", solid=False)
    b.box((out + sign_out * 0.036, cy, cz), (0.04, h - 0.14, w - 0.14), "glass", solid=False)
    for dz in (-w * 0.18, w * 0.18):
        b.box((out + sign_out * 0.054, cy, cz + dz), (0.04, h - 0.10, 0.05), "cream", solid=False)
    for dy in (-h * 0.22, 0.0, h * 0.22):
        b.box((out + sign_out * 0.054, cy + dy, cz), (0.04, 0.05, w - 0.10), "cream", solid=False)
    b.box((out + sign_out * 0.04, cy - 0.5 * h - 0.07, cz), (0.18, 0.14, w + 0.24), "stone", solid=False)
    b.box((out + sign_out * 0.04, cy + 0.5 * h + 0.08, cz), (0.16, 0.16, w + 0.26), "stone", solid=False)


def _tower(b, cx, cz, w=3.20, d=3.40, h=11.00):
    """Square crenellated brick-and-limestone armory corner watch tower."""
    b.box((cx, 0.65, cz), (w + 0.12, 1.30, d + 0.12), "stone", solid=True)
    b.box((cx, 1.30 + (h - 1.30) * 0.5, cz), (w, h - 1.30, d), "brick", solid=True)
    # Stone stringcourse belts & corbelled machicolation cornice
    for by in (4.55, 8.20):
        b.box((cx, by, cz), (w + 0.18, 0.20, d + 0.18), "stone", solid=False)
    b.box((cx, h - 0.16, cz), (w + 0.34, 0.32, d + 0.34), "stone", solid=False)
    # Recessed tower roof cap
    b.box((cx, h - 0.10, cz), (w - 0.20, 0.20, d - 0.20), "slate", solid=True)
    # Crenellated corner & mid-side brick merlons topped with limestone caps (to h + 0.68 = 11.68 m)
    hx = 0.5 * w - 0.26
    hz = 0.5 * d - 0.26
    merlon_pts = [
        (-hx, -hz), (0.0, -hz), (hx, -hz),
        (-hx,  hz), (0.0,  hz), (hx,  hz),
        (-hx, 0.0), (hx, 0.0),
    ]
    for mx, mz in merlon_pts:
        b.box((cx + mx, h + 0.32, cz + mz), (0.64, 0.64, 0.64), "brick", solid=False)
        b.box((cx + mx, h + 0.68, cz + mz), (0.74, 0.12, 0.74), "stone", solid=False)
    # Narrow slit watch windows on front (+Z) and outer side
    _win_z(b, cx, 6.40, cz + 0.5 * d, sign_out=1.0, w=0.82, h=1.85)
    _win_z(b, cx, 2.85, cz + 0.5 * d, sign_out=1.0, w=0.82, h=1.70)
    sgn_side = -1.0 if cx < 0 else 1.0
    _win_x(b, cx + sgn_side * 0.5 * w, 6.40, cz, sign_out=sgn_side, w=0.90, h=1.85)
    _win_x(b, cx + sgn_side * 0.5 * w, 2.85, cz, sign_out=sgn_side, w=0.90, h=1.70)


def build():
    oc.reset()
    shiny = ("glass", "steel", "gold", "lamp")
    mats = {k: oc.mat(k, v, rough=0.30 if k in shiny else 0.90) for k, v in COLOURS.items()}
    for role, col, strength in (
        ("glass", (0.44, 0.60, 0.72, 1.0), 0.14),
        ("lamp", (1.00, 0.92, 0.68, 1.0), 2.00),
    ):
        bsdf = mats[role].node_tree.nodes.get("Principled BSDF")
        for inp in ("Emission Color", "Emission"):
            if inp in bsdf.inputs:
                bsdf.inputs[inp].default_value = col
                break
        if "Emission Strength" in bsdf.inputs:
            bsdf.inputs["Emission Strength"].default_value = strength

    b = ArmoryBuild(NAME, mats)

    # Coordinates:
    # Front crenellated headhouse: X in [-10.40, +10.40], Z in [+2.20, +7.60] (flanked by corner towers at x = ±8.80, z = +6.10)
    # Clear-span Drill Hall: X in [-9.20, +9.20] (18.4 m), Z in [-8.60, +2.20] (10.8 m)
    # Ground paved plaza: 22.40 x 19.20 m
    b.box((0.0, -0.06, 0.0), (22.40, 0.16, 19.20), "apron", solid=True)
    # Interior terrazzo foyer (+Z) & hardwood drill hall floor (-Z)
    b.box((0.0, 0.02, 4.90), (15.20, 0.06, 5.20), "terrazzo", solid=True)
    b.box((0.0, 0.02, -3.20), (18.00, 0.06, 10.60), "hardwood", solid=True)

    # --- TWIN CRENELLATED CORNER WATCH TOWERS (+Z = +6.10, X = ±8.80, peak 11.68 m) ---
    _tower(b, -8.80, 6.10, w=3.20, d=3.40, h=11.00)
    _tower(b,  8.80, 6.10, w=3.20, d=3.40, h=11.00)

    # --- CENTRAL CASTELLATED HEADHOUSE (X in [-7.20, +7.20], Z in [+2.20, +7.30], height 9.10 m) ---
    HZ_F = 7.30
    HZ_B = 2.20
    WT = 0.40
    HH = 9.10
    # Front wall (+Z = +7.30) with grand step-free sally-port portal x in [-1.85, +1.85] (3.70 m wide, y = 0.04..3.50)
    SP0, SP1 = -1.85, 1.85
    SPH = 3.50
    for sx0, sx1 in ((-7.20, SP0), (SP1, 7.20)):
        w = sx1 - sx0
        cx = 0.5 * (sx0 + sx1)
        b.box((cx, 0.65, HZ_F - WT * 0.5), (w, 1.30, WT), "stone", solid=True)
        b.box((cx, 1.30 + (HH - 1.30) * 0.5, HZ_F - WT * 0.5), (w, HH - 1.30, WT), "brick", solid=True)
    b.box((0.0, SPH + (HH - SPH) * 0.5, HZ_F - WT * 0.5), (SP1 - SP0, HH - SPH, WT), "brick", solid=True)
    # Rusticated Indiana-limestone sally-port piers, stepped arch lintel & central keystone
    for jx in (SP0 - 0.32, SP1 + 0.32):
        b.box((jx, SPH * 0.5, HZ_F + 0.08), (0.64, SPH, 0.28), "stone", solid=False)
    b.box((0.0, SPH + 0.28, HZ_F + 0.10), (SP1 - SP0 + 1.28, 0.56, 0.32), "stone", solid=False)
    b.box((0.0, SPH + 0.42, HZ_F + 0.14), (0.56, 0.72, 0.32), "stone", solid=False)
    # Blank carved Indiana-limestone civic name & crest frieze tablet (`sign_panel`, 5.20 x 0.78 m) proudly above sally port!
    b.box((0.0, 5.10, HZ_F + 0.09), (5.54, 1.02, 0.16), "stone", solid=False)
    b.box((0.0, 5.10, HZ_F + 0.175), (5.20, 0.74, 0.04), "sign_panel", solid=False)
    # Headhouse windows flanking portal & along 2nd floor
    for wx in (-4.85, 4.85):
        _win_z(b, wx, 2.75, HZ_F, sign_out=1.0, w=1.65, h=2.15)
        _win_z(b, wx, 6.75, HZ_F, sign_out=1.0, w=1.65, h=2.05)
    for wx in (-1.60, 1.60):
        _win_z(b, wx, 7.05, HZ_F, sign_out=1.0, w=1.40, h=1.85)
    # Headhouse cornice & crenellated battlements (to 9.75 m)
    b.box((0.0, HH - 0.16, HZ_F + 0.08), (14.40, 0.30, 0.48), "stone", solid=False)
    for mx in (-6.10, -4.58, -3.05, -1.52, 0.0, 1.52, 3.05, 4.58, 6.10):
        b.box((mx, HH + 0.28, HZ_F - 0.18), (0.86, 0.56, 0.42), "brick", solid=False)
        b.box((mx, HH + 0.60, HZ_F - 0.18), (0.96, 0.12, 0.50), "stone", solid=False)
    # Headhouse flat roof & side walls connecting towers to drill hall
    b.box((0.0, HH - 0.30, 4.75), (14.60, 0.24, 5.10), "slate", solid=True)
    for sx in (-8.80, 8.80):
        b.box((sx, 4.35, 3.30), (1.80, 8.70, 2.20), "brick", solid=True)
    # Open wide arch passage from foyer into drill hall along z = +2.20 (leaving x in [-4.5, +4.5] completely open!)
    for sx0, sx1 in ((-9.20, -4.50), (4.50, 9.20)):
        b.box((0.5 * (sx0 + sx1), 4.20, HZ_B), (sx1 - sx0, 8.40, 0.36), "brick", solid=True)

    # --- CLEAR-SPAN BUTTRESSED DRILL HALL (X in [-9.20, +9.20], Z in [-8.60, +2.20], eaves 7.20 m) ---
    DX0, DX1 = -9.20, 9.20
    DZ0, DZ1 = -8.60, 2.20
    DH = 7.20
    # West (-9.20) & East (+9.20) drill-hall walls with heavy brick pilasters & tall industrial windows
    for x_w, sgn in ((DX0, -1.0), (DX1, 1.0)):
        xc = x_w - sgn * (WT * 0.5)
        b.box((xc, 0.65, -3.20), (WT, 1.30, DZ1 - DZ0), "stone", solid=True)
        b.box((xc, 1.30 + (DH - 1.30) * 0.5, -3.20), (WT, DH - 1.30, DZ1 - DZ0), "brick", solid=True)
        b.box((x_w + sgn * 0.08, DH - 0.12, -3.20), (0.24, 0.24, DZ1 - DZ0 + 0.16), "stone", solid=False)
        for pz in (-8.40, -4.90, -1.40, 2.00):
            b.box((x_w + sgn * 0.10, DH * 0.5, pz), (0.28, DH, 0.56), "brick_dark", solid=False)
            b.box((x_w + sgn * 0.12, DH + 0.04, pz), (0.34, 0.16, 0.64), "stone", solid=False)
        for wz in (-6.65, -3.15, 0.30):
            _win_x(b, x_w, 4.15, wz, sign_out=sgn, w=2.20, h=3.40)

    # Rear drill-hall wall (-Z = -8.60) with wide open drive-in motor bay x in [-2.10, +2.10] (4.20 m wide, y = 0.04..3.84)
    MB0, MB1 = -2.10, 2.10
    MBH = 3.84
    for sx0, sx1 in ((DX0, MB0), (MB1, DX1)):
        w = sx1 - sx0
        cx = 0.5 * (sx0 + sx1)
        b.box((cx, 0.65, DZ0 + WT * 0.5), (w, 1.30, WT), "stone", solid=True)
        b.box((cx, 1.30 + (DH - 1.30) * 0.5, DZ0 + WT * 0.5), (w, DH - 1.30, WT), "brick", solid=True)
    b.box((0.0, MBH + (DH - MBH) * 0.5, DZ0 + WT * 0.5), (MB1 - MB0, DH - MBH, WT), "brick", solid=True)
    b.box((0.0, MBH + 0.16, DZ0 - 0.06), (MB1 - MB0 + 0.64, 0.32, 0.22), "stone", solid=False)
    for wx in (-5.65, 5.65):
        _win_z(b, wx, 4.15, DZ0, sign_out=-1.0, w=2.20, h=3.10)
    # Yellow steel crash bollards guarding the rear motor-bay jambs
    for bx in (MB0 - 0.35, MB1 + 0.35):
        b.frustum(bx, DZ0 - 0.36, 0.0, 1.06, 0.12, 0.11, "yellow", n=8, solid=True)

    # Close front (+Z = +2.20) end of barrel-vault drill hall seamlessly behind headhouse parapet!
    b.box((0.0, 9.15, DZ1 + 0.18), (14.40, 1.85, 0.36), "brick", solid=True)
    b.box((0.0, 9.55, DZ1 + 0.18), (8.60, 1.00, 0.36), "brick", solid=True)

    # Rear brick arch-crown parapet wall closing the ENTIRE 3-segment barrel vault airtight at z = -8.60!
    b.box((0.0, 7.95, DZ0 + WT * 0.5), (18.40, 1.55, WT), "brick", solid=True)
    b.box((0.0, 8.78, DZ0 + WT * 0.5), (18.56, 0.14, WT + 0.16), "stone", solid=False)
    b.box((0.0, 8.95, DZ0 + WT * 0.5), (13.20, 0.90, WT), "brick", solid=True)
    b.box((0.0, 9.46, DZ0 + WT * 0.5), (13.40, 0.14, WT + 0.16), "stone", solid=False)
    b.box((0.0, 9.76, DZ0 + WT * 0.5), (7.60, 0.68, WT), "brick", solid=True)
    b.box((0.0, 10.14, DZ0 + WT * 0.5), (7.84, 0.16, WT + 0.18), "stone", solid=False)

    # 3-segment dark-slate barrel-vault roof over Drill Hall (z = -8.40..+2.40) + raised glazed skylight monitor!
    # Lower steeper flank slopes (x = ±9.45 -> ±6.00, y = 7.15 -> 8.85)
    b.roof_slope_x(DZ0 + 0.15, DZ1 + 0.25, -9.45, 7.15, -5.95, 8.85, 0.18, "slate", solid=True)
    b.roof_slope_x(DZ0 + 0.15, DZ1 + 0.25,  5.95, 8.85,  9.45, 7.15, 0.18, "slate", solid=True)
    # Upper gentler vault slopes (x = ±6.05 -> 0.0, y = 8.82 -> 10.05)
    b.roof_slope_x(DZ0 + 0.15, DZ1 + 0.25, -6.05, 8.82,  0.0, 10.05, 0.18, "slate", solid=True)
    b.roof_slope_x(DZ0 + 0.15, DZ1 + 0.25,  0.0, 10.05,  6.05, 8.82, 0.18, "slate", solid=True)

    # Raised glazed ventilation skylight monitor along drill-hall spine (z = -7.20..+1.00, peak 10.95 m)
    b.box((0.0, 10.12, -3.10), (3.60, 1.15, 8.20), "brick_dark", solid=True)
    for mx, sgn in ((-1.83, -1.0), (1.83, 1.0)):
        b.box((mx, 10.22, -3.10), (0.06, 0.66, 7.60), "glass", solid=False)
        for mz in (-6.0, -4.0, -2.0, 0.0):
            b.box((mx + sgn * 0.03, 10.22, mz), (0.06, 0.72, 0.09), "cream", solid=False)
    b.roof_slope_x(-7.40, 1.20, -2.05, 10.68, 0.0, 11.08, 0.14, "slate", solid=True)
    b.roof_slope_x(-7.40, 1.20, 0.0, 11.08, 2.05, 10.68, 0.14, "slate", solid=True)
    b.box((0.0, 11.08, -3.10), (0.20, 0.12, 8.68), "slate_ridge", solid=False)

    # --- FRONT-WEST CEREMONIAL FLAGPOLE (12.6 m) & FRONT-EAST CIVIC BULLETIN KIOSK (`sign_panel`) ---
    FX, FZ = -5.40, 8.60
    b.box((FX, 0.36, FZ), (0.96, 0.72, 0.96), "stone", solid=True)
    b.box((FX, 0.76, FZ), (1.06, 0.10, 1.06), "stone_dark", solid=False)
    b.frustum(FX, FZ, 0.80, 12.45, 0.10, 0.05, "cream", n=8, solid=True)
    b.box((FX, 12.54, FZ), (0.18, 0.18, 0.18), "gold", solid=False)
    # Navy-and-gold civic pennant banner flying east from mast top
    b.box((FX + 0.92, 11.75, FZ), (1.76, 1.02, 0.05), "navy", solid=False)
    b.box((FX + 0.92, 11.75, FZ), (1.78, 0.24, 0.06), "gold", solid=False)

    KX, KZ = 6.35, 8.65
    for dx in (-0.78, 0.78):
        b.box((KX + dx, 1.05, KZ), (0.12, 2.10, 0.12), "iron", solid=True)
    b.box((KX, 1.48, KZ), (1.62, 1.04, 0.12), "stone_dark", solid=True)
    b.box((KX, 1.48, KZ + 0.065), (1.44, 0.86, 0.04), "sign_panel", solid=False)
    b.box((KX, 2.06, KZ), (1.88, 0.12, 0.36), "stone", solid=False)

    # --- WALKABLE INTERIOR (ARCHIVE CASES, STEEL ROOF TRUSSES & HANGING HIGH-BAY LAMPS) ---
    for cx in (-4.40, 4.40):
        b.box((cx, 0.56, 4.85), (1.90, 1.06, 0.76), "oak", solid=True)
        b.box((cx, 1.36, 4.85), (1.84, 0.54, 0.70), "glass", solid=False)
    for tz in (-6.20, -3.20, -0.20):
        b.box((0.0, 7.12, tz), (17.60, 0.22, 0.16), "steel", solid=False)
        for lx in (-4.20, 4.20):
            b.box((lx, 6.20, tz), (0.05, 1.72, 0.05), "iron", solid=False)
            b.frustum(lx, tz, 5.26, 5.42, 0.34, 0.12, "steel", n=8, solid=False)
            b.box((lx, 5.14, tz), (0.28, 0.28, 0.28), "lamp", solid=False)

    notes = (
        "1916 Oxgate Castellated Brick Municipal Armory: Midwest red-brick and Indiana-limestone "
        "fortress headhouse flanked by twin square crenellated watch towers (11.68 m), rusticated "
        "limestone sally-port entrance (+Z, 3.70 x 3.50 m), blank carved civic name tablet, "
        "front-west ceremonial flagpole (12.6 m) & front-east bulletin kiosk; buttressed brick "
        "clear-span Drill Hall beneath a 3-segment dark-slate barrel-vault roof and raised glazed "
        "skylight monitor, open rear drive-in motor bay with crash bollards, and walkable floor."
    )
    record = oc.export(b.name, [b.seen, b.solid], notes=notes)

    col = bpy.data.objects.get("solid-colonly")
    if col is not None:
        col.hide_render = True
        col.hide_viewport = True
    oc.preview(b.name, record["size_m"])


if __name__ == "__main__":
    build()
