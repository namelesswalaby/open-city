"""Stanehollow 1873 Quarrymen's Institute & Reading Room (`stanehollow_institute`).

Standing List Round 16 — Stanehollow building (canonical lore `city.md:658, 661`):
- 14.8 x 9.6 m two-storey coursed grey quarry-limestone Victorian institute on Station
  Street with alternating dressed limestone corner quoins, stringcourse belt, tall
  multi-pane windows, split Welsh-slate gable roof, twin stone end chimneys (10.9 m),
  and a centered octagonal slate-roofed clock/ventilation cupola (12.4 m).
- Projecting dressed-limestone pedimented +Z front porch with blank carved stone frieze
  tablet, wrought-iron entry lanterns, and wall-mounted lecture notice board.
- Step-free open +Z/-Z doorways into a walkable oak-floored Reading Room & Recreation
  Hall with tall bookshelves, oak reading tables with green-shaded lamps, a green-baize
  billiard table, west fireplace hearth, and warm brass hanging lamps.
"""

import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))

import bpy
import oc_build as oc
from oc_game import Build

NAME = "stanehollow_institute"

COLOURS = {
    "apron": "#5c5d5a",
    "stone": "#7d807c",
    "stone_light": "#b5b4ab",
    "stone_dark": "#525552",
    "slate": "#2e333c",
    "slate_ridge": "#1e2229",
    "burgundy": "#5c1f24",
    "green": "#1d452e",
    "baize": "#216e3d",
    "cream": "#ebe5d5",
    "oak": "#734e2c",
    "oak_light": "#9c7348",
    "floor": "#664c34",
    "iron": "#1f2226",
    "brass": "#c9a145",
    "book_red": "#8f2c24",
    "book_blue": "#264670",
    "book_ochre": "#b58533",
    "glass": "#384f60",
    "lamp": "#ffefc2",
    "clock_face": "#f7f3e3",
    "sign_panel": "#f0eadc",
}


class InstituteBuild(Build):
    def __init__(self, name, mats):
        super().__init__(name)
        self._mats = mats
        self.first = mats["stone"]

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

    def gable_x(self, x_mid, thick, z0, z1, y0, y_peak, mat, solid=True):
        m = self._m(mat)
        zm = 0.5 * (z0 + z1)
        xa = x_mid - 0.5 * thick
        xb = x_mid + 0.5 * thick
        verts = [
            (xa, -z0, y0), (xa, -z1, y0), (xa, -zm, y_peak),
            (xb, -z0, y0), (xb, -z1, y0), (xb, -zm, y_peak),
        ]
        faces = [
            (0, 1, 2), (5, 4, 3),
            (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0),
        ]
        self._put(self.seen, verts, faces, m)
        if solid:
            self._put(self.solid, verts, faces, self.first)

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

    def roof_slope_z(self, x0, x1, z_a, y_a, z_b, y_b, thick, mat, solid=True):
        m = self._m(mat)
        if z_a > z_b:
            z_a, y_a, z_b, y_b = z_b, y_b, z_a, y_a
        verts = [
            (x0, -z_a, y_a - thick), (x1, -z_a, y_a - thick),
            (x1, -z_b, y_b - thick), (x0, -z_b, y_b - thick),
            (x0, -z_a, y_a),         (x1, -z_a, y_a),
            (x1, -z_b, y_b),         (x0, -z_b, y_b),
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
    y = y0 + 0.20
    idx = 0
    while y < y1 - 0.14:
        sx = 0.50 if idx % 2 == 0 else 0.30
        sz = 0.30 if idx % 2 == 0 else 0.50
        b.box((cx, y, cz), (sx, 0.30, sz), "stone_light", solid=False)
        y += 0.38
        idx += 1


def _win_z(b, cx, cy, z_face, sign_out=1.0, w=1.42, h=2.05):
    """Tall Victorian multi-pane reading-room window with proud non-coplanar glass."""
    out = z_face + sign_out * 0.03
    b.box((cx, cy, out), (w, h, 0.08), "burgundy", solid=False)
    b.box((cx, cy, out + sign_out * 0.036), (w - 0.14, h - 0.14, 0.04), "glass", solid=False)
    b.box((cx, cy, out + sign_out * 0.052), (0.05, h - 0.10, 0.04), "cream", solid=False)
    for dy in (-h * 0.18, h * 0.18):
        b.box((cx, cy + dy, out + sign_out * 0.052), (w - 0.10, 0.05, 0.04), "cream", solid=False)
    b.box((cx, cy - 0.5 * h - 0.07, out + sign_out * 0.04), (w + 0.24, 0.14, 0.18), "stone_light", solid=False)
    b.box((cx, cy + 0.5 * h + 0.09, out + sign_out * 0.04), (w + 0.26, 0.18, 0.16), "stone_light", solid=False)


def _win_x(b, x_face, cy, cz, sign_out=1.0, w=1.42, h=2.05):
    out = x_face + sign_out * 0.03
    b.box((out, cy, cz), (0.08, h, w), "burgundy", solid=False)
    b.box((out + sign_out * 0.036, cy, cz), (0.04, h - 0.14, w - 0.14), "glass", solid=False)
    b.box((out + sign_out * 0.052, cy, cz), (0.04, h - 0.10, 0.05), "cream", solid=False)
    for dy in (-h * 0.18, h * 0.18):
        b.box((out + sign_out * 0.052, cy + dy, cz), (0.04, 0.05, w - 0.10), "cream", solid=False)
    b.box((out + sign_out * 0.04, cy - 0.5 * h - 0.07, cz), (0.18, 0.14, w + 0.24), "stone_light", solid=False)
    b.box((out + sign_out * 0.04, cy + 0.5 * h + 0.09, cz), (0.16, 0.18, w + 0.26), "stone_light", solid=False)


def _bookshelf(b, cx, cz, along="z"):
    """Tall Victorian oak bookcase stocked with colorful book volumes."""
    if along == "z":
        b.box((cx, 1.24, cz), (0.42, 2.38, 2.40), "oak", solid=True)
        for i, sy in enumerate((0.46, 0.96, 1.46, 1.96)):
            bm = ("book_red", "book_blue", "book_ochre")[i % 3]
            b.box((cx, sy, cz), (0.46, 0.30, 2.16), bm, solid=False)
    else:
        b.box((cx, 1.24, cz), (2.40, 2.38, 0.42), "oak", solid=True)
        for i, sy in enumerate((0.46, 0.96, 1.46, 1.96)):
            bm = ("book_blue", "book_ochre", "book_red")[i % 3]
            b.box((cx, sy, cz), (2.16, 0.30, 0.46), bm, solid=False)


def _reading_table(b, cx, cz):
    """Long oak reading table with two classic green-shaded banker's lamps."""
    b.box((cx, 0.78, cz), (2.80, 0.09, 1.05), "oak_light", solid=True)
    for dx in (-1.18, 1.18):
        for dz in (-0.42, 0.42):
            b.box((cx + dx, 0.39, cz + dz), (0.10, 0.74, 0.10), "oak", solid=False)
    for dx in (-0.75, 0.75):
        b.box((cx + dx, 0.96, cz), (0.06, 0.28, 0.06), "brass", solid=False)
        b.box((cx + dx, 1.12, cz), (0.24, 0.12, 0.16), "green", solid=False)


def build():
    oc.reset()
    shiny = ("glass", "brass", "iron", "lamp", "clock_face")
    mats = {k: oc.mat(k, v, rough=0.30 if k in shiny else 0.90) for k, v in COLOURS.items()}
    for role, col, strength in (
        ("glass", (0.42, 0.56, 0.68, 1.0), 0.14),
        ("lamp", (1.00, 0.92, 0.68, 1.0), 2.00),
        ("clock_face", (0.98, 0.94, 0.80, 1.0), 0.75),
    ):
        bsdf = mats[role].node_tree.nodes.get("Principled BSDF")
        for inp in ("Emission Color", "Emission"):
            if inp in bsdf.inputs:
                bsdf.inputs[inp].default_value = col
                break
        if "Emission Strength" in bsdf.inputs:
            bsdf.inputs["Emission Strength"].default_value = strength

    b = InstituteBuild(NAME, mats)

    # Coordinates:
    # Main two-storey stone institute: X in [-7.40, +7.40] (14.8 m), Z in [-4.80, +4.80] (9.6 m), eave 7.20 m, ridge 9.95 m
    # Front pedimented stone porch: X in [-2.35, +2.35], Z in [+4.80, +6.45]
    MX0, MX1 = -7.40, 7.40
    MZ0, MZ1 = -4.80, 4.80
    WT = 0.38
    PLINTH_H = 0.85
    EAVE_Y = 7.20
    RIDGE_Y = 9.95

    # Ground apron & oak interior floor
    b.box((0.0, -0.06, 0.55), (16.40, 0.16, 12.60), "apron", solid=True)
    b.box((0.0, 0.02, 0.0), (MX1 - MX0 - 0.18, 0.06, MZ1 - MZ0 - 0.18), "floor", solid=True)

    # --- MAIN COURSED QUARRY-LIMESTONE WALLS ---
    # Front wall (+Z = +4.80) with open center double doors x in [-1.05, +1.05] (2.10 m wide, y = 0.04..2.54)
    FD0, FD1 = -1.05, 1.05
    FDH = 2.54
    for sx0, sx1 in ((MX0, FD0), (FD1, MX1)):
        w = sx1 - sx0
        cx = 0.5 * (sx0 + sx1)
        b.box((cx, PLINTH_H * 0.5, MZ1 - WT * 0.5), (w, PLINTH_H, WT), "stone_dark", solid=True)
        b.box((cx, PLINTH_H + (EAVE_Y - PLINTH_H) * 0.5, MZ1 - WT * 0.5), (w, EAVE_Y - PLINTH_H, WT), "stone", solid=True)
    b.box((0.0, FDH + (EAVE_Y - FDH) * 0.5, MZ1 - WT * 0.5), (FD1 - FD0, EAVE_Y - FDH, WT), "stone", solid=True)

    # Rear wall (-Z = -4.80) with open lane doorway x in [-0.70, +0.70] (1.40 m wide, y = 0.04..2.29)
    RD0, RD1 = -0.70, 0.70
    RDH = 2.29
    for sx0, sx1 in ((MX0, RD0), (RD1, MX1)):
        w = sx1 - sx0
        cx = 0.5 * (sx0 + sx1)
        b.box((cx, PLINTH_H * 0.5, MZ0 + WT * 0.5), (w, PLINTH_H, WT), "stone_dark", solid=True)
        b.box((cx, PLINTH_H + (EAVE_Y - PLINTH_H) * 0.5, MZ0 + WT * 0.5), (w, EAVE_Y - PLINTH_H, WT), "stone", solid=True)
    b.box((0.0, RDH + (EAVE_Y - RDH) * 0.5, MZ0 + WT * 0.5), (RD1 - RD0, EAVE_Y - RDH, WT), "stone", solid=True)
    b.box((0.0, RDH + 0.09, MZ0 - 0.04), (RD1 - RD0 + 0.34, 0.18, 0.16), "stone_light", solid=False)

    # West (-X = -7.40) & East (+X = +7.40) walls
    for x_w, sgn in ((MX0, -1.0), (MX1, 1.0)):
        xc = x_w - sgn * (WT * 0.5)
        b.box((xc, PLINTH_H * 0.5, 0.0), (WT, PLINTH_H, MZ1 - MZ0), "stone_dark", solid=True)
        b.box((xc, PLINTH_H + (EAVE_Y - PLINTH_H) * 0.5, 0.0), (WT, EAVE_Y - PLINTH_H, MZ1 - MZ0), "stone", solid=True)

    # Alternating pale-limestone corner quoins, mid-floor dressed stringcourse belt (y = 3.92) & eaves cornice
    for qx in (MX0 + 0.08, MX1 - 0.08):
        for qz in (MZ0 + 0.08, MZ1 - 0.08):
            _quoins(b, qx, qz, PLINTH_H, EAVE_Y - 0.10)
    b.box((0.0, 3.92, 0.0), (MX1 - MX0 + 0.20, 0.20, MZ1 - MZ0 + 0.20), "stone_light", solid=False)
    b.box((0.0, EAVE_Y - 0.12, 0.0), (MX1 - MX0 + 0.30, 0.24, MZ1 - MZ0 + 0.30), "stone_light", solid=False)

    # Tall Victorian windows on both storeys (+Z, -Z, -X, +X)
    for wx in (-5.35, -3.55, 5.35):
        _win_z(b, wx, 2.22, MZ1, sign_out=1.0, w=1.28, h=2.00)
    for wx in (-5.35, -2.75, 0.0, 2.75, 5.35):
        _win_z(b, wx, 5.55, MZ1, sign_out=1.0, w=1.28, h=1.95)
    for wx in (-5.35, -2.75, 2.75, 5.35):
        _win_z(b, wx, 2.22, MZ0, sign_out=-1.0, w=1.28, h=2.00)
    for wx in (-5.35, -2.75, 0.0, 2.75, 5.35):
        _win_z(b, wx, 5.55, MZ0, sign_out=-1.0, w=1.28, h=1.95)
    for x_w, sgn in ((MX0, -1.0), (MX1, 1.0)):
        for wz in (-2.60, 2.60):
            _win_x(b, x_w, 2.22, wz, sign_out=sgn, w=1.30, h=2.00)
            _win_x(b, x_w, 5.55, wz, sign_out=sgn, w=1.30, h=1.95)

    # Wall-mounted bottle-green framed lecture & institute notice case (`sign_panel`) on front wall east of porch (x = +3.55)!
    b.box((3.55, 1.85, MZ1 + 0.06), (1.46, 1.02, 0.09), "green", solid=False)
    b.box((3.55, 1.85, MZ1 + 0.11), (1.30, 0.86, 0.04), "sign_panel", solid=False)
    b.box((3.55, 2.40, MZ1 + 0.10), (1.60, 0.09, 0.22), "slate", solid=False)

    # --- PROJECTING DRESSED-LIMESTONE PEDIMENTED ENTRANCE PORCH (+Z = +4.80..+6.45) ---
    PZ1 = 6.45
    b.box((0.0, 0.04, 5.62), (4.80, 0.10, 1.72), "stone_light", solid=True)
    # Flanking dressed stone porch piers & side wing walls (leaving wide open front entry x in [-1.65, +1.65]!)
    for px in (-2.05, 2.05):
        b.box((px, 1.54, PZ1 - 0.30), (0.64, 3.00, 0.64), "stone_light", solid=True)
        b.box((px, 1.54, 5.42), (0.48, 3.00, 1.15), "stone", solid=True)
        # Wrought-iron glowing porch lantern mounted proudly on front pier face
        b.box((px, 2.38, PZ1 + 0.12), (0.14, 0.12, 0.22), "iron", solid=False)
        b.box((px, 2.24, PZ1 + 0.22), (0.20, 0.28, 0.20), "lamp", solid=False)
        b.box((px, 2.42, PZ1 + 0.22), (0.26, 0.08, 0.26), "iron", solid=False)
    # Porch entablature & blank carved-limestone frieze tablet (`sign_panel`, 3.50 x 0.44 m)!
    b.box((0.0, 3.36, 5.64), (4.90, 0.72, 1.78), "stone_light", solid=True)
    b.box((0.0, 3.36, PZ1 + 0.10), (3.66, 0.56, 0.08), "stone_dark", solid=False)
    b.box((0.0, 3.36, PZ1 + 0.145), (3.48, 0.42, 0.04), "sign_panel", solid=False)
    # Triangular stone pediment & split Welsh-slate porch roof (peak y = 4.62 m, neatly clear of 2F center window sill at y = 4.50!)
    # Wait: let's keep porch pediment peak at y = 4.38 m so the 2F center window sill (y = 4.50 m) sits cleanly above it!
    b.gable_z(-2.45, 2.45, PZ1 - 0.14, 0.32, 3.70, 4.38, "stone_light", solid=False)
    b.roof_slope_x(MZ1 - 0.05, PZ1 + 0.18, -2.58, 3.68, 0.0, 4.46, 0.15, "slate", solid=True)
    b.roof_slope_x(MZ1 - 0.05, PZ1 + 0.18, 0.0, 4.46, 2.58, 3.68, 0.15, "slate", solid=True)

    # --- GABLE ENDS, SPLIT WELSH-SLATE ROOF, TWIN CHIMNEYS & OCTAGONAL CLOCK CUPOLA ---
    b.gable_x(MX0 + WT * 0.5, WT, MZ0, MZ1, EAVE_Y, RIDGE_Y, "stone", solid=True)
    b.gable_x(MX1 - WT * 0.5, WT, MZ0, MZ1, EAVE_Y, RIDGE_Y, "stone", solid=True)
    # Split overhanging Welsh-slate gable slopes along X (x = -7.85..+7.85)
    RX0, RX1 = MX0 - 0.45, MX1 + 0.45
    slope = (RIDGE_Y - EAVE_Y) / (0.5 * (MZ1 - MZ0))
    drop = slope * 0.46
    b.roof_slope_z(RX0, RX1, 0.0, RIDGE_Y + 0.16, MZ1 + 0.46, EAVE_Y - drop + 0.16, 0.18, "slate", solid=True)
    b.roof_slope_z(RX0, RX1, MZ0 - 0.46, EAVE_Y - drop + 0.16, 0.0, RIDGE_Y + 0.16, 0.18, "slate", solid=True)
    b.box((0.0, RIDGE_Y + 0.15, 0.0), (RX1 - RX0 + 0.08, 0.16, 0.24), "slate_ridge", solid=False)

    # Twin dressed quarry-stone gable chimneys (-7.35 & +7.35 X, peak 10.92 m)
    for cx in (MX0 + 0.10, MX1 - 0.10):
        b.box((cx, 9.75, 0.0), (0.86, 1.90, 1.24), "stone", solid=True)
        b.box((cx, 10.74, 0.0), (1.00, 0.16, 1.38), "stone_light", solid=False)
        for dz in (-0.28, 0.28):
            b.frustum(cx, dz, 10.82, 11.04, 0.15, 0.12, "stone_dark", n=8, solid=False)

    # Centered Victorian clock & ventilation cupola rising cleanly from ridge (peak 12.42 m)
    b.box((0.0, 10.10, 0.0), (2.06, 0.90, 2.06), "stone_light", solid=True)
    # Four glowing round clock dials on +Z, -Z, -X, +X faces of square clock stage!
    for cz, sgn in ((1.06, 1.0), (-1.06, -1.0)):
        b.box((0.0, 10.16, cz), (0.94, 0.94, 0.06), "iron", solid=False)
        b.box((0.0, 10.16, cz + sgn * 0.03), (0.76, 0.76, 0.04), "clock_face", solid=False)
        b.box((0.0, 10.22, cz + sgn * 0.055), (0.06, 0.24, 0.03), "iron", solid=False)
        b.box((0.10, 10.16, cz + sgn * 0.055), (0.20, 0.06, 0.03), "iron", solid=False)
    for cx, sgn in ((-1.06, -1.0), (1.06, 1.0)):
        b.box((cx, 10.16, 0.0), (0.06, 0.94, 0.94), "iron", solid=False)
        b.box((cx + sgn * 0.03, 10.16, 0.0), (0.04, 0.76, 0.76), "clock_face", solid=False)
    # Open octagonal belfry/louver drum & steep slate spirelet
    b.box((0.0, 10.62, 0.0), (2.26, 0.14, 2.26), "stone_dark", solid=False)
    b.frustum(0.0, 0.0, 10.68, 11.38, 0.86, 0.86, "lamp", n=8, phase=math.pi / 8.0, solid=False)
    for k in range(8):
        phi = (2 * k + 1) * math.pi / 8.0
        b.box((0.92 * math.cos(phi), 11.04, -0.92 * math.sin(phi)), (0.11, 0.76, 0.11), "cream", solid=False)
    b.frustum(0.0, 0.0, 11.40, 12.18, 1.14, 0.14, "slate", n=8, phase=math.pi / 8.0, solid=True)
    b.box((0.0, 12.32, 0.0), (0.07, 0.36, 0.07), "brass", solid=False)

    # --- WALKABLE GROUND-FLOOR READING ROOM & RECREATION HALL ---
    # Tall oak bookshelves along West & East interior walls
    _bookshelf(b, MX0 + WT + 0.24, -2.50, along="z")
    _bookshelf(b, MX0 + WT + 0.24, 2.50, along="z")
    _bookshelf(b, MX1 - WT - 0.24, 2.50, along="z")
    # West stone fireplace hearth centered on West wall
    b.box((MX0 + WT + 0.32, 0.92, 0.0), (0.64, 1.78, 1.85), "stone_light", solid=True)
    b.box((MX0 + WT + 0.36, 0.56, 0.0), (0.62, 0.88, 1.05), "iron", solid=False)
    # Two long oak reading tables with green-shaded banker's lamps (west half)
    _reading_table(b, -3.55, 1.65)
    _reading_table(b, -3.55, -1.65)
    # Green-baize billiard/snooker table in rear-east bay (x = +3.85, z = -1.75)
    b.box((3.85, 0.84, -1.75), (2.75, 0.16, 1.48), "oak", solid=True)
    b.box((3.85, 0.93, -1.75), (2.52, 0.05, 1.24), "baize", solid=False)
    for dx in (-1.20, 0.0, 1.20):
        for dz in (-0.58, 0.58):
            b.box((3.85 + dx, 0.42, -1.75 + dz), (0.14, 0.78, 0.14), "oak", solid=False)
    # Three warm hanging brass reading-hall lamps
    for lx in (-3.60, 0.0, 3.60):
        b.box((lx, 3.30, 0.0), (0.05, 0.90, 0.05), "brass", solid=False)
        b.box((lx, 2.82, 0.0), (0.26, 0.26, 0.26), "lamp", solid=False)

    notes = (
        "1873 Stanehollow Quarrymen's Institute & Reading Room: canonical Station Street "
        "two-storey coursed grey quarry-limestone civic building with alternating pale-stone "
        "quoins, tall multi-pane Victorian windows, split Welsh-slate gable roof, twin stone "
        "end chimneys, and centered 4-faced clock cupola (12.4 m); projecting dressed-stone "
        "pedimented +Z porch with carved blank frieze tablet & iron lanterns; walkable oak "
        "Reading Room with bookshelves, reading tables & green-baize billiard table."
    )
    record = oc.export(b.name, [b.seen, b.solid], notes=notes)

    col = bpy.data.objects.get("solid-colonly")
    if col is not None:
        col.hide_render = True
        col.hide_viewport = True
    oc.preview(b.name, record["size_m"])


if __name__ == "__main__":
    build()
