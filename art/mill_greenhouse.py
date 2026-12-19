"""Tolvermill 1864 Village Seed Nursery & Victorian Glasshouse (`mill_greenhouse`).

Standing List Round 17 — Tolvermill building:
- 4.8 x 6.2 m creek-stone plinth & cream clapboard potting/seed shop with split
  Welsh-slate gable roof, stepped west brick boiler chimney (6.05 m), open +Z shop
  door, and interior seed counter & cast-iron boiler stove.
- Attached 7.8 x 6.2 m Victorian white-timber & translucent-glass conservatory seated
  on a 0.86 m creek-stone kneewall with raised ridge ventilator sash, open walk-through
  +Z/-Z doors, flagstone aisle, and cedar potting benches packed with terracotta pots
  and lush green/flowering seedlings visible right through the glass.
- Front outdoor cedar nursery display bench, timber cold frame, and blank green-framed
  nursery signboards (`sign_panel`).
"""

import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))

import bpy
import oc_build as oc
from oc_game import Build

NAME = "mill_greenhouse"

COLOURS = {
    "apron": "#636058",
    "flagstone": "#7d7a72",
    "stone": "#878278",
    "stone_dark": "#5e5b53",
    "cream": "#ebe4d3",
    "cream_line": "#d1c9b6",
    "white": "#f5f3ec",
    "green": "#1e472f",
    "green_dark": "#132e1e",
    "slate": "#2e333c",
    "slate_ridge": "#1f232a",
    "brick": "#8c3d2d",
    "cedar": "#8f6239",
    "timber": "#453221",
    "soil": "#3d2c1e",
    "terracotta": "#b85633",
    "leaf": "#367332",
    "leaf_bright": "#55943c",
    "bloom_red": "#cc3b3b",
    "bloom_gold": "#e0b034",
    "bloom_lilac": "#8a5eb8",
    "iron": "#202327",
    "glass": "#3b5666",
    "glass_house": "#a8d4de",
    "lamp": "#ffefc2",
    "sign_panel": "#f2ede0",
}


class GreenhouseBuild(Build):
    def __init__(self, name, mats):
        super().__init__(name)
        self._mats = mats
        self.first = mats["cream"]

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


def _window_z(b, cx, cy, z_face, sign_out=1.0, w=1.18, h=1.28):
    out = z_face + sign_out * 0.03
    b.box((cx, cy, out), (w, h, 0.08), "green", solid=False)
    b.box((cx, cy, out + sign_out * 0.036), (w - 0.14, h - 0.14, 0.04), "glass", solid=False)
    b.box((cx, cy, out + sign_out * 0.054), (0.05, h - 0.10, 0.04), "white", solid=False)
    b.box((cx, cy, out + sign_out * 0.054), (w - 0.10, 0.05, 0.04), "white", solid=False)
    b.box((cx, cy - 0.5 * h - 0.06, out + sign_out * 0.04), (w + 0.18, 0.10, 0.16), "stone_dark", solid=False)


def _window_x(b, x_face, cy, cz, sign_out=-1.0, w=1.18, h=1.28):
    out = x_face + sign_out * 0.03
    b.box((out, cy, cz), (0.08, h, w), "green", solid=False)
    b.box((out + sign_out * 0.036, cy, cz), (0.04, h - 0.14, w - 0.14), "glass", solid=False)
    b.box((out + sign_out * 0.054, cy, cz), (0.04, h - 0.10, 0.05), "white", solid=False)
    b.box((out + sign_out * 0.054, cy, cz), (0.04, 0.05, w - 0.10), "white", solid=False)
    b.box((out + sign_out * 0.04, cy - 0.5 * h - 0.06, cz), (0.16, 0.10, w + 0.18), "stone_dark", solid=False)


def _potting_bench(b, cx, cz, w=2.30, d=1.10, bloom_seq=("bloom_red", "bloom_gold", "bloom_lilac")):
    """Raised cedar potting bench overflowing with terracotta pots & leafy/flowering starts."""
    b.box((cx, 0.80, cz), (w, 0.08, d), "cedar", solid=True)
    for dx in (-w * 0.44, w * 0.44):
        for dz in (-d * 0.42, d * 0.42):
            b.box((cx + dx, 0.40, cz + dz), (0.09, 0.76, 0.09), "timber", solid=False)
    # Lower slat shelf with terracotta pots
    b.box((cx, 0.28, cz), (w - 0.16, 0.05, d - 0.16), "cedar", solid=False)
    # Seedling trays & terracotta pots atop bench
    n_x = max(2, int(w / 0.58))
    for ix in range(n_x):
        px = cx - 0.5 * w + (ix + 0.5) * (w / n_x)
        for ir, dz in enumerate((-d * 0.22, d * 0.22)):
            b.box((px, 0.94, cz + dz), (0.24, 0.22, 0.24), "terracotta", solid=False)
            lm = "leaf" if (ix + ir) % 2 == 0 else "leaf_bright"
            b.box((px, 1.14, cz + dz), (0.34, 0.24, 0.34), lm, solid=False)
            if (ix + ir) % 2 == 1:
                bm = bloom_seq[(ix + ir) % len(bloom_seq)]
                b.box((px, 1.29, cz + dz), (0.20, 0.12, 0.20), bm, solid=False)


def build():
    oc.reset()
    shiny = ("glass", "glass_house", "iron", "lamp")
    mats = {k: oc.mat(k, v, rough=0.18 if k == "glass_house" else (0.32 if k in shiny else 0.90)) for k, v in COLOURS.items()}
    # Make conservatory glass_house translucent so interior greenery reads cleanly from outside!
    gh_mat = mats["glass_house"]
    gh_bsdf = gh_mat.node_tree.nodes.get("Principled BSDF")
    if gh_bsdf is not None and "Alpha" in gh_bsdf.inputs:
        gh_bsdf.inputs["Alpha"].default_value = 0.36
    if hasattr(gh_mat, "blend_method"):
        gh_mat.blend_method = "BLEND"

    for role, col, strength in (
        ("glass", (0.42, 0.56, 0.66, 1.0), 0.12),
        ("glass_house", (0.68, 0.86, 0.92, 1.0), 0.10),
        ("lamp", (1.00, 0.92, 0.66, 1.0), 1.90),
    ):
        bsdf = mats[role].node_tree.nodes.get("Principled BSDF")
        for inp in ("Emission Color", "Emission"):
            if inp in bsdf.inputs:
                bsdf.inputs[inp].default_value = col
                break
        if "Emission Strength" in bsdf.inputs:
            bsdf.inputs["Emission Strength"].default_value = strength

    b = GreenhouseBuild(NAME, mats)

    # Coordinates:
    # West Potting & Seed Shop: X in [-6.20, -1.40] (4.80 m), Z in [-3.10, +3.10] (6.20 m), eave 3.40 m, ridge 5.25 m
    # East Victorian Glasshouse Conservatory: X in [-1.40, +6.40] (7.80 m), Z in [-3.10, +3.10] (6.20 m), kneewall 0.86 m, eave 2.75 m, ridge 4.70 m
    SX0, SX1 = -6.20, -1.40
    GX0, GX1 = -1.40, 6.40
    Z0, Z1 = -3.10, 3.10
    WT = 0.28
    S_EAVE, S_RIDGE = 3.40, 5.25
    G_KNEE, G_EAVE, G_RIDGE = 0.86, 2.75, 4.70

    # Ground gravel apron & continuous interior flagstone floor
    b.box((0.0, -0.06, 0.45), (14.40, 0.16, 9.10), "apron", solid=True)
    b.box((0.10, 0.02, 0.0), (12.40, 0.06, 6.00), "flagstone", solid=True)

    # --- WEST POTTING & SEED SHOP ---
    # Front wall (+Z = +3.10) with open shop door x in [-4.50, -3.20] (1.30 m wide, y = 0.04..2.24)
    FD0, FD1 = -4.50, -3.20
    FDH = 2.24
    for ax0, ax1 in ((SX0, FD0), (FD1, SX1)):
        b.box((0.5 * (ax0 + ax1), 0.42, Z1 - WT * 0.5), (ax1 - ax0, 0.84, WT), "stone", solid=True)
        b.box((0.5 * (ax0 + ax1), 0.84 + (S_EAVE - 0.84) * 0.5, Z1 - WT * 0.5), (ax1 - ax0, S_EAVE - 0.84, WT), "cream", solid=True)
    b.box((0.5 * (FD0 + FD1), FDH + (S_EAVE - FDH) * 0.5, Z1 - WT * 0.5), (FD1 - FD0, S_EAVE - FDH, WT), "cream", solid=True)
    b.box((0.5 * (FD0 + FD1), FDH + 0.07, Z1 + 0.03), (FD1 - FD0 + 0.26, 0.14, 0.12), "green", solid=False)
    # Swung-open green shop door leaf (east side)
    b.box((FD1 + 0.56, 1.14, Z1 + 0.06), (1.06, 2.18, 0.07), "green", solid=False)
    # Front shop window west of door
    _window_z(b, -5.35, 1.88, Z1, sign_out=1.0, w=1.06, h=1.22)

    # Rear wall (-Z = -3.10) solid with two windows
    b.box((0.5 * (SX0 + SX1), 0.42, Z0 + WT * 0.5), (SX1 - SX0, 0.84, WT), "stone", solid=True)
    b.box((0.5 * (SX0 + SX1), 0.84 + (S_EAVE - 0.84) * 0.5, Z0 + WT * 0.5), (SX1 - SX0, S_EAVE - 0.84, WT), "cream", solid=True)
    _window_z(b, -4.80, 1.88, Z0, sign_out=-1.0, w=1.16, h=1.24)
    _window_z(b, -2.65, 1.88, Z0, sign_out=-1.0, w=1.16, h=1.24)

    # West wall (-X = -6.20) solid + East party wall (X = -1.40) with open passage (z in [-0.75, +0.75]) into glasshouse!
    b.box((SX0 + WT * 0.5, 0.42, 0.0), (WT, 0.84, Z1 - Z0), "stone", solid=True)
    b.box((SX0 + WT * 0.5, 0.84 + (S_EAVE - 0.84) * 0.5, 0.0), (WT, S_EAVE - 0.84, Z1 - Z0), "cream", solid=True)
    _window_x(b, SX0, 1.88, 1.80, sign_out=-1.0, w=1.10, h=1.22)
    _window_x(b, SX0, 1.88, -1.80, sign_out=-1.0, w=1.10, h=1.22)
    for sz0, sz1 in ((Z0 + WT, -0.75), (0.75, Z1 - WT)):
        b.box((SX1 - WT * 0.5, S_EAVE * 0.5, 0.5 * (sz0 + sz1)), (WT, S_EAVE, sz1 - sz0), "cream", solid=True)
    b.box((SX1 - WT * 0.5, 2.24 + (S_EAVE - 2.24) * 0.5, 0.0), (WT, S_EAVE - 2.24, 1.50), "cream", solid=True)

    # Shop gables & split Welsh-slate gable roof (N-S ridge along Z at x = -3.80 m)
    SMX = 0.5 * (SX0 + SX1)
    b.gable_z(SX0, SX1, Z1 - WT * 0.5, WT, S_EAVE, S_RIDGE, "cream", solid=True)
    b.gable_z(SX0, SX1, Z0 + WT * 0.5, WT, S_EAVE, S_RIDGE, "cream", solid=True)
    s_slope = (S_RIDGE - S_EAVE) / (0.5 * (SX1 - SX0))
    b.roof_slope_x(Z0 - 0.42, Z1 + 0.42, SX0 - 0.38, S_EAVE - s_slope * 0.38 + 0.16, SMX, S_RIDGE + 0.16, 0.16, "slate", solid=True)
    b.roof_slope_x(Z0 - 0.42, Z1 + 0.42, SMX, S_RIDGE + 0.16, SX1 + 0.38, S_EAVE - s_slope * 0.38 + 0.16, 0.16, "slate", solid=True)
    b.box((SMX, S_RIDGE + 0.15, 0.0), (0.22, 0.15, Z1 - Z0 + 0.90), "slate_ridge", solid=False)

    # Blank green-framed shop gable fascia signboard (`sign_panel`, 3.20 x 0.44 m) proudly on +Z shop gable!
    b.box((SMX, 3.62, Z1 + 0.06), (3.36, 0.56, 0.08), "green", solid=False)
    b.box((SMX, 3.62, Z1 + 0.105), (3.20, 0.42, 0.04), "sign_panel", solid=False)

    # Stepped west stone-and-brick greenhouse boiler chimney (6.05 m tall)
    CX = SX0 - 0.38
    b.box((CX, 1.15, 0.0), (0.82, 2.30, 1.24), "stone", solid=True)
    b.box((CX, 2.35, 0.0), (0.90, 0.12, 1.32), "stone_dark", solid=False)
    b.box((CX + 0.04, 4.10, 0.0), (0.64, 3.40, 0.88), "brick", solid=True)
    b.box((CX + 0.04, 5.86, 0.0), (0.78, 0.16, 1.02), "brick", solid=False)
    b.frustum(CX + 0.04, 0.0, 5.94, 6.12, 0.18, 0.15, "stone_dark", n=8, solid=False)

    # --- EAST VICTORIAN GLASSHOUSE CONSERVATORY (X in [-1.40, +6.40], Z in [-3.10, +3.10]) ---
    # Open walk-through glasshouse doorways centered at x = +2.50 (x in [+1.75, +3.25], 1.50 m wide) on BOTH +Z and -Z!
    GMX = 0.5 * (GX0 + GX1)  # +2.50 m
    GD0, GD1 = 1.75, 3.25
    # Low creek-stone kneewalls (0.86 m high) around +Z, -Z (broken at doorways!) and +X!
    for z_w, sgn in ((Z1, 1.0), (Z0, -1.0)):
        zc = z_w - sgn * 0.14
        for ax0, ax1 in ((GX0, GD0), (GD1, GX1)):
            b.box((0.5 * (ax0 + ax1), G_KNEE * 0.5, zc), (ax1 - ax0, G_KNEE, 0.28), "stone", solid=True)
            b.box((0.5 * (ax0 + ax1), G_KNEE + 0.04, zc), (ax1 - ax0 + 0.06, 0.09, 0.34), "stone_dark", solid=False)
            # Translucent glazed side panes & crisp white vertical mullions above kneewall!
            b.box((0.5 * (ax0 + ax1), G_KNEE + (G_EAVE - G_KNEE) * 0.5, zc), (ax1 - ax0 - 0.10, G_EAVE - G_KNEE - 0.06, 0.05), "glass_house", solid=False)
            cnt = 3
            for i in range(cnt + 1):
                mx = ax0 + i * (ax1 - ax0) / cnt
                b.box((mx, G_KNEE + (G_EAVE - G_KNEE) * 0.5, zc), (0.09, G_EAVE - G_KNEE, 0.12), "white", solid=True)
        # Door transom & white header beam across conservatory wall
        b.box((GMX, 2.28 + (G_EAVE - 2.28) * 0.5, zc), (GD1 - GD0, G_EAVE - 2.28, 0.08), "glass_house", solid=False)
        b.box((GMX, 2.30, zc), (GD1 - GD0 + 0.16, 0.10, 0.14), "white", solid=False)
        b.box((GMX, G_EAVE, zc), (GX1 - GX0 + 0.16, 0.14, 0.16), "white", solid=True)

    # East conservatory gable end (+X = +6.40): low stone kneewall + glazed mullions + glazed gable triangle!
    b.box((GX1 - 0.14, G_KNEE * 0.5, 0.0), (0.28, G_KNEE, Z1 - Z0), "stone", solid=True)
    b.box((GX1 - 0.14, G_KNEE + 0.04, 0.0), (0.34, 0.09, Z1 - Z0 + 0.06), "stone_dark", solid=False)
    b.box((GX1 - 0.14, G_KNEE + (G_EAVE - G_KNEE) * 0.5, 0.0), (0.05, G_EAVE - G_KNEE - 0.06, Z1 - Z0 - 0.12), "glass_house", solid=False)
    for mz in (-2.95, -1.97, -0.98, 0.0, 0.98, 1.97, 2.95):
        b.box((GX1 - 0.14, G_KNEE + (G_EAVE - G_KNEE) * 0.5, mz), (0.12, G_EAVE - G_KNEE, 0.09), "white", solid=True)
    b.box((GX1 - 0.14, G_EAVE, 0.0), (0.16, 0.14, Z1 - Z0 + 0.12), "white", solid=True)
    # Translucent glazed east gable triangle + white vertical gable mullions
    b.gable_x(GX1 - 0.14, 0.06, Z0 + 0.14, Z1 - 0.14, G_EAVE, G_RIDGE, "glass_house", solid=False)
    for mz, mh in ((-1.80, 0.72), (-0.90, 1.32), (0.0, 1.92), (0.90, 1.32), (1.80, 0.72)):
        b.box((GX1 - 0.14, G_EAVE + mh * 0.5, mz), (0.10, mh, 0.07), "white", solid=False)

    # Translucent glazed pitched conservatory roof slopes (E-W ridge along X from -1.40 to +6.40!)
    b.roof_slope_z(GX0 - 0.06, GX1 + 0.18, 0.0, G_RIDGE, Z1 + 0.12, G_EAVE - 0.06, 0.07, "glass_house", solid=True)
    b.roof_slope_z(GX0 - 0.06, GX1 + 0.18, Z0 - 0.12, G_EAVE - 0.06, 0.0, G_RIDGE, 0.07, "glass_house", solid=True)
    # Crisp white structural timber roof rafters & ridge ventilation sash!
    for rx in (-1.20, 0.05, 1.30, 2.55, 3.80, 5.05, 6.26):
        b.beam((rx, G_EAVE - 0.02, Z1 + 0.10), (rx, G_RIDGE + 0.04, 0.0), 0.10, 0.12, "white", solid=False)
        b.beam((rx, G_EAVE - 0.02, Z0 - 0.10), (rx, G_RIDGE + 0.04, 0.0), 0.10, 0.12, "white", solid=False)
    # Raised ridge ventilation lantern cap along conservatory crest
    b.box((GMX, G_RIDGE + 0.18, 0.0), (GX1 - GX0 + 0.24, 0.28, 0.42), "white", solid=False)
    b.box((GMX, G_RIDGE + 0.36, 0.0), (GX1 - GX0 + 0.36, 0.10, 0.64), "green", solid=False)

    # --- WALKABLE INTERIOR (POTTING SHOP + LUSH CONSERVATORY BENCHES) ---
    # Potting shop seed counter & cast-iron boiler stove
    b.box((-5.42, 0.48, 0.0), (0.64, 0.90, 0.64), "iron", solid=True)
    b.frustum(-5.42, 0.0, 0.94, 2.50, 0.09, 0.09, "iron", n=8, solid=False)
    b.box((-3.80, 0.48, -2.10), (2.60, 0.90, 0.80), "cedar", solid=True)
    b.box((-3.80, 0.96, -2.10), (2.72, 0.07, 0.90), "oak" if "oak" in COLOURS else "cream", solid=False)

    # Four lush potting benches inside glasshouse conservatory (clear of the wide x=+1.75..+3.25 central aisle!)
    _potting_bench(b, 0.25, 1.85, w=2.35, d=1.15)
    _potting_bench(b, 0.25, -1.85, w=2.35, d=1.15, bloom_seq=("bloom_gold", "bloom_lilac", "bloom_red"))
    _potting_bench(b, 4.75, 1.85, w=2.35, d=1.15, bloom_seq=("bloom_lilac", "bloom_red", "bloom_gold"))
    _potting_bench(b, 4.75, -1.85, w=2.35, d=1.15)

    # Warm hanging conservatory & shop lamps
    for lx in (-3.80, 0.40, 2.50, 4.60):
        b.box((lx, 3.20, 0.0), (0.04, 0.95, 0.04), "iron", solid=False)
        b.box((lx, 2.70, 0.0), (0.20, 0.20, 0.20), "lamp", solid=False)

    # --- FRONT OUTDOOR NURSERY BENCH, COLD FRAME & FREESTANDING SIGNBOARD ---
    _potting_bench(b, 4.65, Z1 + 0.88, w=2.05, d=0.95, bloom_seq=("bloom_red", "bloom_gold", "bloom_lilac"))
    # Low timber garden cold frame filled with dark soil & green sprouts in front-west yard
    b.box((-0.15, 0.26, Z1 + 0.92), (2.10, 0.48, 1.05), "cedar", solid=True)
    b.box((-0.15, 0.46, Z1 + 0.92), (1.92, 0.14, 0.88), "soil", solid=False)
    for dx in (-0.60, 0.0, 0.60):
        b.box((-0.15 + dx, 0.60, Z1 + 0.92), (0.36, 0.16, 0.36), "leaf_bright", solid=False)
    # Freestanding seasonal starts signboard (`sign_panel`) east of front glasshouse bench!
    NX, NZ = 6.45, Z1 + 1.02
    for dx in (-0.64, 0.64):
        b.box((NX + dx, 0.96, NZ), (0.09, 1.92, 0.09), "green", solid=True)
    b.box((NX, 1.40, NZ), (1.34, 0.86, 0.09), "green", solid=True)
    b.box((NX, 1.40, NZ + 0.05), (1.18, 0.72, 0.04), "sign_panel", solid=False)
    b.box((NX, 1.88, NZ), (1.52, 0.09, 0.26), "slate", solid=False)

    notes = (
        "1864 Tolvermill Village Seed Nursery & Victorian Glasshouse: creek-stone and cream "
        "clapboard potting shop with split Welsh-slate gable roof & brick boiler chimney "
        "(6.12 m), attached to a 7.8 x 6.2 m translucent Victorian white-timber glasshouse "
        "conservatory on a stone kneewall with ridge ventilator, walk-through +Z/-Z doors, "
        "cedar potting benches overflowing with terracotta flowerpots & blooming starts, "
        "outdoor cold frame, and blank green-framed nursery signboards."
    )
    record = oc.export(b.name, [b.seen, b.solid], notes=notes)

    col = bpy.data.objects.get("solid-colonly")
    if col is not None:
        col.hide_render = True
        col.hide_viewport = True
    oc.preview(b.name, record["size_m"])


if __name__ == "__main__":
    build()
