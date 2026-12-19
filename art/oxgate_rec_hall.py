"""Oxgate 1924 Brick Civic Gymnasium & Community Rec Hall (`oxgate_rec_hall`).

Standing List Round 17 — Oxgate building:
- 21.2 x 13.6 m Georgian-Revival Midwest red-brick & Indiana-limestone neighborhood
  civic recreation hall with alternating limestone corner quoins, tall double-height
  keystoned gymnasium windows, sweeping hipped dark-slate roof, and central white &
  verdigris-copper octagonal Georgian cupola lantern (12.4 m).
- Four-column dressed Indiana-limestone front pediment portico (+Z) with blank carved
  frieze tablet, bronze globe lamps, boxwood planters, west steel bike rack, and east
  community schedule signboard (`sign_panel`).
- Step-free open +Z/-Z doorways onto a walkable maple basketball court with painted
  green key lanes, twin glass-backboard hoops with orange rims, three-tier oak bleachers,
  check-in desk, and warm hanging gym high-bay lamps.
"""

import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))

import bpy
import oc_build as oc
from oc_game import Build

NAME = "oxgate_rec_hall"

COLOURS = {
    "apron": "#78756e",
    "maple": "#c79a58",
    "court_green": "#22593a",
    "court_line": "#f0eadc",
    "stone": "#d6cfc0",
    "stone_dark": "#a69e8e",
    "brick": "#8f3b2b",
    "slate": "#2c313a",
    "copper": "#4c8274",
    "copper_dark": "#366357",
    "white": "#f2efe6",
    "bronze": "#2b251f",
    "gold": "#cca245",
    "oak": "#7a5430",
    "hoop_orange": "#db4e1f",
    "iron": "#212429",
    "hedge": "#2e5731",
    "glass": "#436075",
    "lamp": "#ffefc2",
    "sign_panel": "#f2ede0",
}


class RecHallBuild(Build):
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

    def hip_frustum(self, x0, x1, z0, z1, y0, tx0, tx1, tz0, tz1, y1, mat, solid=True):
        m = self._m(mat)
        verts = [
            (x0, -z0, y0), (x1, -z0, y0), (x1, -z1, y0), (x0, -z1, y0),
            (tx0, -tz0, y1), (tx1, -tz0, y1), (tx1, -tz1, y1), (tx0, -tz1, y1),
        ]
        faces = [
            (0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1),
            (2, 6, 7, 3), (3, 7, 4, 0), (1, 5, 6, 2),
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


def _quoins(b, cx, cz, y0, y1):
    y = y0 + 0.22
    idx = 0
    while y < y1 - 0.16:
        sx = 0.56 if idx % 2 == 0 else 0.34
        sz = 0.34 if idx % 2 == 0 else 0.56
        b.box((cx, y, cz), (sx, 0.32, sz), "stone", solid=False)
        y += 0.42
        idx += 1


def _gym_win_z(b, cx, cy, z_face, sign_out=1.0, w=2.05, h=3.65):
    """Tall Georgian-Revival double-height gym window with proud non-coplanar glass."""
    out = z_face + sign_out * 0.03
    b.box((cx, cy, out), (w, h, 0.08), "white", solid=False)
    b.box((cx, cy, out + sign_out * 0.036), (w - 0.16, h - 0.16, 0.04), "glass", solid=False)
    for dx in (-w * 0.18, w * 0.18):
        b.box((cx + dx, cy, out + sign_out * 0.054), (0.05, h - 0.12, 0.04), "white", solid=False)
    for dy in (-h * 0.28, 0.0, h * 0.28):
        b.box((cx, cy + dy, out + sign_out * 0.054), (w - 0.12, 0.05, 0.04), "white", solid=False)
    b.box((cx, cy - 0.5 * h - 0.08, out + sign_out * 0.04), (w + 0.28, 0.16, 0.20), "stone", solid=False)
    b.box((cx, cy + 0.5 * h + 0.10, out + sign_out * 0.04), (w + 0.28, 0.20, 0.18), "stone", solid=False)
    b.box((cx, cy + 0.5 * h + 0.14, out + sign_out * 0.07), (0.28, 0.34, 0.18), "stone", solid=False)


def _gym_win_x(b, x_face, cy, cz, sign_out=1.0, w=2.05, h=3.65):
    out = x_face + sign_out * 0.03
    b.box((out, cy, cz), (0.08, h, w), "white", solid=False)
    b.box((out + sign_out * 0.036, cy, cz), (0.04, h - 0.16, w - 0.16), "glass", solid=False)
    for dz in (-w * 0.18, w * 0.18):
        b.box((out + sign_out * 0.054, cy, cz + dz), (0.04, h - 0.12, 0.05), "white", solid=False)
    for dy in (-h * 0.28, 0.0, h * 0.28):
        b.box((out + sign_out * 0.054, cy + dy, cz), (0.04, 0.05, w - 0.12), "white", solid=False)
    b.box((out + sign_out * 0.04, cy - 0.5 * h - 0.08, cz), (0.20, 0.16, w + 0.28), "stone", solid=False)
    b.box((out + sign_out * 0.04, cy + 0.5 * h + 0.10, cz), (0.18, 0.20, w + 0.28), "stone", solid=False)
    b.box((out + sign_out * 0.07, cy + 0.5 * h + 0.14, cz), (0.18, 0.34, 0.28), "stone", solid=False)


def _hoop(b, x_wall, sign_in=1.0):
    """Suspended glass basketball backboard & orange rim projecting from end wall."""
    bx = x_wall + sign_in * 1.15
    # Wall steel mounting brace
    b.box((x_wall + sign_in * 0.58, 3.55, 0.0), (1.14, 0.12, 0.12), "iron", solid=False)
    # Backboard
    b.box((bx, 3.55, 0.0), (0.08, 1.12, 1.82), "white", solid=False)
    b.box((bx + sign_in * 0.03, 3.55, 0.0), (0.04, 0.96, 1.66), "glass", solid=False)
    # Orange rim & net silhouette
    b.frustum(bx + sign_in * 0.32, 0.0, 3.04, 3.10, 0.24, 0.24, "hoop_orange", n=8, solid=False)
    b.frustum(bx + sign_in * 0.32, 0.0, 2.74, 3.04, 0.16, 0.22, "white", n=8, solid=False)


def _bleachers(b, cx, cz):
    """Three-tier varnished oak spectator bleachers along north gym wall."""
    for i in range(3):
        by = 0.42 + i * 0.44
        bz = cz + (2 - i) * 0.56
        b.box((cx, by, bz), (5.80, 0.10, 0.48), "oak", solid=True)
        for dx in (-2.55, 0.0, 2.55):
            b.box((cx + dx, by * 0.5, bz), (0.12, by, 0.40), "iron", solid=False)


def build():
    oc.reset()
    shiny = ("glass", "copper", "gold", "bronze", "lamp")
    mats = {k: oc.mat(k, v, rough=0.30 if k in shiny else 0.90) for k, v in COLOURS.items()}
    for role, col, strength in (
        ("glass", (0.46, 0.62, 0.74, 1.0), 0.14),
        ("lamp", (1.00, 0.92, 0.68, 1.0), 2.00),
    ):
        bsdf = mats[role].node_tree.nodes.get("Principled BSDF")
        for inp in ("Emission Color", "Emission"):
            if inp in bsdf.inputs:
                bsdf.inputs[inp].default_value = col
                break
        if "Emission Strength" in bsdf.inputs:
            bsdf.inputs["Emission Strength"].default_value = strength

    b = RecHallBuild(NAME, mats)

    # Coordinates:
    # Main brick hall: X in [-10.60, +10.60] (21.2 m), Z in [-6.80, +6.80] (13.6 m), eave 8.10 m
    # Front 4-column stone portico: X in [-3.40, +3.40], Z in [+6.80, +9.05]
    MX0, MX1 = -10.60, 10.60
    MZ0, MZ1 = -6.80, 6.80
    WT = 0.40
    PLINTH_H = 1.05
    EAVE_Y = 8.10

    # Ground civic plaza & maple gymnasium court floor
    b.box((0.0, -0.06, 0.90), (22.80, 0.16, 17.60), "apron", solid=True)
    b.box((0.0, 0.02, 0.0), (MX1 - MX0 - 0.18, 0.06, MZ1 - MZ0 - 0.18), "maple", solid=True)
    # Painted forest-green basketball key lanes & cream center-court circle on floor!
    for kx in (-7.20, 7.20):
        b.box((kx, 0.056, 0.0), (3.80, 0.02, 3.20), "court_green", solid=False)
    b.frustum(0.0, 0.0, 0.04, 0.062, 1.65, 1.65, "court_green", n=12, solid=False)
    b.box((0.0, 0.062, 0.0), (0.10, 0.02, 10.20), "court_line", solid=False)

    # --- MAIN GEORGIAN-REVIVAL RED-BRICK WALLS ---
    # Front wall (+Z = +6.80): wide open double doorway x in [-1.35, +1.35] (2.70 m wide, y = 0.04..2.84)
    FD0, FD1 = -1.35, 1.35
    FDH = 2.84
    for sx0, sx1 in ((MX0, FD0), (FD1, MX1)):
        w = sx1 - sx0
        cx = 0.5 * (sx0 + sx1)
        b.box((cx, PLINTH_H * 0.5, MZ1 - WT * 0.5), (w, PLINTH_H, WT), "stone", solid=True)
        b.box((cx, PLINTH_H + (EAVE_Y - PLINTH_H) * 0.5, MZ1 - WT * 0.5), (w, EAVE_Y - PLINTH_H, WT), "brick", solid=True)
        b.box((cx, PLINTH_H + 0.04, MZ1 + 0.04), (w + 0.06, 0.12, 0.12), "stone_dark", solid=False)
    b.box((0.0, FDH + (EAVE_Y - FDH) * 0.5, MZ1 - WT * 0.5), (FD1 - FD0, EAVE_Y - FDH, WT), "brick", solid=True)
    b.box((0.0, FDH + 0.12, MZ1 + 0.04), (FD1 - FD0 + 0.36, 0.24, 0.16), "stone", solid=False)

    # Rear wall (-Z = -6.80): open park exit x in [-1.10, +1.10] (2.20 m wide, y = 0.04..2.54)
    RD0, RD1 = -1.10, 1.10
    RDH = 2.54
    for sx0, sx1 in ((MX0, RD0), (RD1, MX1)):
        w = sx1 - sx0
        cx = 0.5 * (sx0 + sx1)
        b.box((cx, PLINTH_H * 0.5, MZ0 + WT * 0.5), (w, PLINTH_H, WT), "stone", solid=True)
        b.box((cx, PLINTH_H + (EAVE_Y - PLINTH_H) * 0.5, MZ0 + WT * 0.5), (w, EAVE_Y - PLINTH_H, WT), "brick", solid=True)
        b.box((cx, PLINTH_H + 0.04, MZ0 - 0.04), (w + 0.06, 0.12, 0.12), "stone_dark", solid=False)
    b.box((0.0, RDH + (EAVE_Y - RDH) * 0.5, MZ0 + WT * 0.5), (RD1 - RD0, EAVE_Y - RDH, WT), "brick", solid=True)
    b.box((0.0, RDH + 0.12, MZ0 - 0.04), (RD1 - RD0 + 0.36, 0.24, 0.16), "stone", solid=False)

    # West (-10.60) & East (+10.60) brick walls
    for x_w, sgn in ((MX0, -1.0), (MX1, 1.0)):
        xc = x_w - sgn * (WT * 0.5)
        b.box((xc, PLINTH_H * 0.5, 0.0), (WT, PLINTH_H, MZ1 - MZ0), "stone", solid=True)
        b.box((xc, PLINTH_H + (EAVE_Y - PLINTH_H) * 0.5, 0.0), (WT, EAVE_Y - PLINTH_H, MZ1 - MZ0), "brick", solid=True)
        b.box((x_w + sgn * 0.04, PLINTH_H + 0.04, 0.0), (0.12, 0.12, MZ1 - MZ0 + 0.06), "stone_dark", solid=False)

    # Alternating dressed Indiana-limestone corner quoins & classical eaves cornice
    for qx in (MX0 + 0.08, MX1 - 0.08):
        for qz in (MZ0 + 0.08, MZ1 - 0.08):
            _quoins(b, qx, qz, PLINTH_H, EAVE_Y - 0.20)
    b.box((0.0, EAVE_Y - 0.16, 0.0), (MX1 - MX0 + 0.44, 0.34, MZ1 - MZ0 + 0.44), "stone", solid=False)
    b.box((0.0, EAVE_Y + 0.08, 0.0), (MX1 - MX0 + 0.56, 0.16, MZ1 - MZ0 + 0.56), "stone_dark", solid=False)

    # Tall Georgian double-height gymnasium windows across all four facades!
    for wx in (-7.90, -5.05, 5.05, 7.90):
        _gym_win_z(b, wx, 4.45, MZ1, sign_out=1.0, w=2.00, h=3.80)
        _gym_win_z(b, wx, 4.45, MZ0, sign_out=-1.0, w=2.00, h=3.80)
    # Upper fanlight/center window on rear above park exit
    _gym_win_z(b, 0.0, 5.20, MZ0, sign_out=-1.0, w=2.10, h=2.55)
    for x_w, sgn in ((MX0, -1.0), (MX1, 1.0)):
        for wz in (-3.60, 0.0, 3.60):
            _gym_win_x(b, x_w, 4.55, wz, sign_out=sgn, w=2.10, h=3.60)

    # --- FOUR-COLUMN INDIANA-LIMESTONE FRONT PEDIMENT PORTICO (+Z = +6.80..+9.05) ---
    PZ1 = 9.05
    b.box((0.0, 0.04, 7.92), (7.10, 0.10, 2.35), "stone", solid=True)
    # Four classical stone columns rising to entablature at y = 4.60 m!
    for px in (-3.05, -1.55, 1.55, 3.05):
        b.box((px, 0.24, PZ1 - 0.30), (0.58, 0.40, 0.58), "stone_dark", solid=True)
        b.frustum(px, PZ1 - 0.30, 0.44, 4.42, 0.22, 0.19, "stone", n=8, phase=math.pi / 8.0, solid=True)
        b.box((px, 4.50, PZ1 - 0.30), (0.58, 0.18, 0.58), "stone", solid=False)
    # Twin glowing bronze porch globe lamps mounted on outer columns' front plinths
    for lx in (-3.05, 3.05):
        b.box((lx, 2.55, PZ1 + 0.04), (0.14, 0.12, 0.22), "bronze", solid=False)
        b.box((lx, 2.74, PZ1 + 0.14), (0.24, 0.26, 0.24), "lamp", solid=False)
    # Classical stone portico entablature, blank carved frieze plaque (`sign_panel`), triangular pediment & slate roof!
    b.box((0.0, 4.98, 7.92), (7.00, 0.80, 2.35), "stone", solid=True)
    b.box((0.0, 4.98, PZ1 + 0.08), (4.82, 0.66, 0.08), "stone_dark", solid=False)
    b.box((0.0, 4.98, PZ1 + 0.125), (4.60, 0.50, 0.04), "sign_panel", solid=False)
    b.gable_z(-3.55, 3.55, PZ1 - 0.14, 0.34, 5.38, 6.72, "stone", solid=False)
    b.roof_slope_x(MZ1 - 0.05, PZ1 + 0.16, -3.72, 5.34, 0.0, 6.84, 0.16, "slate", solid=True)
    b.roof_slope_x(MZ1 - 0.05, PZ1 + 0.16, 0.0, 6.84, 3.72, 5.34, 0.16, "slate", solid=True)

    # --- SWEEPING HIPPED DARK-SLATE ROOF & CENTRAL OCTAGONAL GEORGIAN CUPOLA LANTERN (12.4 m) ---
    b.hip_frustum(MX0 - 0.52, MX1 + 0.52, MZ0 - 0.52, MZ1 + 0.52, EAVE_Y + 0.06, -5.80, 5.80, -1.40, 1.40, 10.25, "slate", solid=True)
    b.box((0.0, 10.30, 0.0), (11.70, 0.12, 2.86), "slate", solid=False)

    # Centered white-and-verdigris-copper Georgian octagonal cupola lantern
    b.box((0.0, 10.48, 0.0), (2.40, 0.64, 2.40), "white", solid=True)
    b.box((0.0, 10.84, 0.0), (2.62, 0.12, 2.62), "stone_dark", solid=False)
    b.frustum(0.0, 0.0, 10.88, 11.72, 0.96, 0.96, "lamp", n=8, phase=math.pi / 8.0, solid=False)
    for k in range(8):
        phi = (2 * k + 1) * math.pi / 8.0
        b.box((1.02 * math.cos(phi), 11.30, -1.02 * math.sin(phi)), (0.12, 0.88, 0.12), "white", solid=False)
    b.frustum(0.0, 0.0, 11.72, 12.18, 1.18, 0.52, "copper", n=8, phase=math.pi / 8.0, solid=True)
    b.frustum(0.0, 0.0, 12.18, 12.38, 0.52, 0.12, "copper_dark", n=8, phase=math.pi / 8.0, solid=False)
    b.box((0.0, 12.50, 0.0), (0.07, 0.34, 0.07), "gold", solid=False)

    # --- FRONT PLAZA ACCENTS (PLANTERS, BIKE RACK, COMMUNITY SCHEDULE KIOSK) ---
    for px in (-4.45, 4.45):
        b.box((px, 0.36, MZ1 + 1.05), (1.12, 0.72, 0.92), "stone", solid=True)
        b.box((px, 0.86, MZ1 + 1.05), (0.96, 0.48, 0.76), "hedge", solid=False)
    # 5-loop steel bike rack on west front plaza (x = -7.80, z = MZ1 + 1.55)
    b.box((-7.80, 0.06, MZ1 + 1.55), (2.80, 0.05, 0.64), "iron", solid=False)
    for bx in (-8.80, -8.30, -7.80, -7.30, -6.80):
        b.box((bx, 0.42, MZ1 + 1.28), (0.05, 0.72, 0.05), "iron", solid=False)
        b.box((bx, 0.42, MZ1 + 1.82), (0.05, 0.72, 0.05), "iron", solid=False)
        b.box((bx, 0.78, MZ1 + 1.55), (0.05, 0.05, 0.58), "iron", solid=False)
    # Freestanding brick-and-stone community schedule notice kiosk (`sign_panel`) on east plaza (clear of windows!)
    KX, KZ = 7.90, MZ1 + 1.65
    for dx in (-0.78, 0.78):
        b.box((KX + dx, 1.05, KZ), (0.20, 2.10, 0.20), "brick", solid=True)
    b.box((KX, 1.48, KZ), (1.62, 1.02, 0.12), "stone_dark", solid=True)
    b.box((KX, 1.48, KZ + 0.065), (1.44, 0.86, 0.04), "sign_panel", solid=False)
    b.box((KX, 2.08, KZ), (1.96, 0.14, 0.42), "stone", solid=False)

    # --- WALKABLE COMMUNITY BASKETBALL GYMNASIUM INTERIOR ---
    _hoop(b, MX0 + WT, sign_in=1.0)
    _hoop(b, MX1 - WT, sign_in=-1.0)
    _bleachers(b, -5.60, MZ0 + WT + 0.45)
    _bleachers(b,  5.60, MZ0 + WT + 0.45)
    # Front lobby check-in desk (east of front entrance, clear of doorway!)
    b.box((3.25, 0.50, MZ1 - WT - 0.85), (2.20, 0.94, 0.76), "oak", solid=True)
    b.box((3.25, 1.00, MZ1 - WT - 0.85), (2.32, 0.07, 0.86), "stone", solid=False)
    # Six warm hanging gym high-bay lamps
    for lx in (-5.80, 0.0, 5.80):
        for lz in (-2.40, 2.40):
            b.box((lx, 7.15, lz), (0.05, 1.75, 0.05), "iron", solid=False)
            b.frustum(lx, lz, 6.20, 6.36, 0.34, 0.12, "white", n=8, solid=False)
            b.box((lx, 6.08, lz), (0.28, 0.28, 0.28), "lamp", solid=False)

    notes = (
        "1924 Oxgate Brick Civic Gymnasium & Community Rec Hall: 21.2 x 13.6 m Georgian-Revival "
        "Midwest red-brick & Indiana-limestone neighborhood rec hall with corner quoins, tall "
        "double-height keystoned gym windows, sweeping hipped slate roof & central white-and-"
        "copper octagonal cupola lantern (12.5 m); 4-column stone pediment portico with blank "
        "frieze tablet, planters, bike rack & community schedule kiosk; walkable maple basketball "
        "court with painted green lanes, twin glass-backboard hoops, bleachers & high-bay lamps."
    )
    record = oc.export(b.name, [b.seen, b.solid], notes=notes)

    col = bpy.data.objects.get("solid-colonly")
    if col is not None:
        col.hide_render = True
        col.hide_viewport = True
    oc.preview(b.name, record["size_m"])


if __name__ == "__main__":
    build()
