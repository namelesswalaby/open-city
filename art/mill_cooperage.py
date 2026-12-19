"""Tolvermill 1844 Creek-Bank Cooperage & Barrel Shop (`mill_cooperage`).

Standing List Round 15 — Tolvermill building:
- 8.0 x 5.4 m creek-stone plinth & weathered-ochre clapboard cooper's workshop
  with split Welsh-slate gable roof and stepped west brick stave-steaming chimney.
- Front shaded barrel-yard timber porch with finished iron-hooped oak barrels,
  stave rack, blank outer-eave fascia signboard & hanging wrought-iron trade sign.
- Open walk-through front double shop doors (+Z) and rear lane door (-Z) into a
  walkable cooper's floor (glowing brick cresset brazier, shaving horse, trussing
  workbench, barrel racks & hanging shop lamps).
- Attached east open-fronted timber & slate stave-drying shed with flush sloped
  rear wall and crisscrossed oak stave cribs.
"""

import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))

import bpy
import oc_build as oc
from oc_game import Build

NAME = "mill_cooperage"

COLOURS = {
    "apron": "#6e6b63",
    "stone": "#807a70",
    "stone_dark": "#5e5952",
    "ochre": "#b0874d",
    "ochre_line": "#8f6b3b",
    "green": "#294f38",
    "green_dark": "#1a3324",
    "cream": "#e0d9c7",
    "slate": "#363b45",
    "slate_ridge": "#262b33",
    "brick": "#8a4030",
    "oak": "#7d5936",
    "oak_light": "#a37d4f",
    "timber": "#473321",
    "floor": "#69543d",
    "iron": "#26292e",
    "glass": "#384d5c",
    "ember": "#f2661a",
    "lamp": "#fae09e",
    "sign_panel": "#e6dec9",
}


class CooperageBuild(Build):
    def __init__(self, name, mats):
        super().__init__(name)
        self._mats = mats
        self.first = mats["ochre"]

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

    def slab(self, pts, y0, y1, mat, solid=True):
        return super().slab(pts, y0, y1, self._m(mat), solid=solid)

    def beam(self, a, b, w, h, mat, solid=True):
        return super().beam(a, b, w, h, self._m(mat), solid=solid)

    def prism(self, x0, x1, y0, y1_a, y1_b, z0, z1, mat, solid=True):
        """Axis-aligned prism extruded along X with sloped top from z0 (y1_a) to z1 (y1_b)."""
        m = self._m(mat)
        verts = [
            (x0, -z0, y0), (x1, -z0, y0), (x1, -z1, y0), (x0, -z1, y0),
            (x0, -z0, y1_a), (x1, -z0, y1_a), (x1, -z1, y1_b), (x0, -z1, y1_b),
        ]
        faces = [
            (0, 3, 2, 1),  # bottom
            (4, 5, 6, 7),  # top
            (0, 1, 5, 4),  # z0 face
            (2, 3, 7, 6),  # z1 face
            (3, 0, 4, 7),  # x0 face
            (1, 2, 6, 5),  # x1 face
        ]
        self._put(self.seen, verts, faces, m)
        if solid:
            self._put(self.solid, verts, faces, self.first)

    def gable_z(self, x0, x1, z_mid, thick, y0, y_peak, mat, solid=True):
        """Triangular gable prism spanning x0..x1 centered at z_mid along Z."""
        m = self._m(mat)
        xm = 0.5 * (x0 + x1)
        za = z_mid - 0.5 * thick
        zb = z_mid + 0.5 * thick
        verts = [
            (x0, -za, y0), (x1, -za, y0), (xm, -za, y_peak),
            (x0, -zb, y0), (x1, -zb, y0), (xm, -zb, y_peak),
        ]
        faces = [
            (0, 1, 2),      # -Z side
            (5, 4, 3),      # +Z side
            (0, 3, 4, 1),   # bottom
            (1, 4, 5, 2),   # +X slope
            (2, 5, 3, 0),   # -X slope
        ]
        self._put(self.seen, verts, faces, m)
        if solid:
            self._put(self.solid, verts, faces, self.first)

    def gable_x(self, x_mid, thick, z0, z1, y0, y_peak, mat, solid=True):
        """Triangular gable prism spanning z0..z1 centered at x_mid along X."""
        m = self._m(mat)
        zm = 0.5 * (z0 + z1)
        xa = x_mid - 0.5 * thick
        xb = x_mid + 0.5 * thick
        verts = [
            (xa, -z0, y0), (xa, -z1, y0), (xa, -zm, y_peak),
            (xb, -z0, y0), (xb, -z1, y0), (xb, -zm, y_peak),
        ]
        faces = [
            (0, 1, 2),      # -X side
            (5, 4, 3),      # +X side
            (0, 3, 4, 1),   # bottom
            (1, 4, 5, 2),   # +Z slope
            (2, 5, 3, 0),   # -Z slope
        ]
        self._put(self.seen, verts, faces, m)
        if solid:
            self._put(self.solid, verts, faces, self.first)

    def frustum(self, cx, cz, y0, y1, r0, r1, mat, n=12, solid=True):
        """Closed vertical N-gon frustum with CCW Blender XY winding."""
        m = self._m(mat)
        verts = []
        for y, r in ((y0, r0), (y1, r1)):
            for i in range(n):
                phi = 2.0 * math.pi * i / n
                verts.append((cx + r * math.cos(phi), -cz + r * math.sin(phi), y))
        faces = []
        faces.append(tuple(range(n - 1, -1, -1)))
        faces.append(tuple(range(n, 2 * n)))
        for i in range(n):
            j = (i + 1) % n
            faces.append((i, j, n + j, n + i))
        self._put(self.seen, verts, faces, m)
        if solid:
            self._put(self.solid, verts, faces, self.first)


def _barrel(b, cx, cz, y0=0.04, h=0.88, r_end=0.25, r_mid=0.31, solid=True):
    """Belly-curved oak flour/cider barrel with four wrought-iron hoops."""
    ym = y0 + 0.5 * h
    b.frustum(cx, cz, y0, ym, r_end, r_mid, "oak", n=8, solid=solid)
    b.frustum(cx, cz, ym, y0 + h, r_mid, r_end, "oak", n=8, solid=False)
    for frac, r_h in ((0.08, r_end + 0.025), (0.32, r_mid + 0.012), (0.68, r_mid + 0.012), (0.92, r_end + 0.025)):
        yh = y0 + frac * h
        b.frustum(cx, cz, yh - 0.02, yh + 0.02, r_h, r_h, "iron", n=8, solid=False)


def _window_z(b, cx, cy, z_face, sign_out=1.0, w=1.22, h=1.32):
    """6-pane green-framed workshop window mounted proudly on a Z wall."""
    out = z_face + sign_out * 0.03
    b.box((cx, cy, out), (w, h, 0.08), "green", solid=False)
    b.box((cx, cy, out + sign_out * 0.022), (w - 0.14, h - 0.14, 0.04), "glass", solid=False)
    # Mullions
    b.box((cx, cy, out + sign_out * 0.035), (0.05, h - 0.10, 0.04), "cream", solid=False)
    for dy in (-h * 0.16, h * 0.16):
        b.box((cx, cy + dy, out + sign_out * 0.035), (w - 0.10, 0.05, 0.04), "cream", solid=False)
    # Stone sill & timber lintel
    b.box((cx, cy - 0.5 * h - 0.06, out + sign_out * 0.04), (w + 0.18, 0.11, 0.16), "stone_dark", solid=False)
    b.box((cx, cy + 0.5 * h + 0.06, out + sign_out * 0.03), (w + 0.14, 0.10, 0.12), "timber", solid=False)


def _window_x(b, x_face, cy, cz, sign_out=-1.0, w=1.18, h=1.28):
    """6-pane green-framed workshop window mounted proudly on an X wall."""
    out = x_face + sign_out * 0.03
    b.box((out, cy, cz), (0.08, h, w), "green", solid=False)
    b.box((out + sign_out * 0.022, cy, cz), (0.04, h - 0.14, w - 0.14), "glass", solid=False)
    b.box((out + sign_out * 0.035, cy, cz), (0.04, h - 0.10, 0.05), "cream", solid=False)
    for dy in (-h * 0.16, h * 0.16):
        b.box((out + sign_out * 0.035, cy + dy, cz), (0.04, 0.05, w - 0.10), "cream", solid=False)
    b.box((out + sign_out * 0.04, cy - 0.5 * h - 0.06, cz), (0.16, 0.11, w + 0.18), "stone_dark", solid=False)
    b.box((out + sign_out * 0.03, cy + 0.5 * h + 0.06, cz), (0.12, 0.10, w + 0.14), "timber", solid=False)


def _stave_crib(b, cx, cz, y0=0.04):
    """Crisscrossed air-drying stack of seasoned oak barrel staves."""
    for ly in range(6):
        y = y0 + 0.07 + ly * 0.18
        if ly % 2 == 0:
            for dz in (-0.42, -0.14, 0.14, 0.42):
                b.box((cx, y, cz + dz), (1.28, 0.11, 0.16), "oak_light" if ly % 4 == 0 else "oak", solid=(ly == 0))
        else:
            for dx in (-0.42, -0.14, 0.14, 0.42):
                b.box((cx + dx, y, cz), (0.16, 0.11, 1.24), "oak" if ly % 4 == 1 else "oak_light", solid=False)


def build():
    oc.reset()
    shiny = ("glass", "iron", "lamp")
    mats = {k: oc.mat(k, v, rough=0.32 if k in shiny else 0.90) for k, v in COLOURS.items()}
    for role, col, strength in (
        ("glass", (0.42, 0.56, 0.66, 1.0), 0.12),
        ("ember", (1.00, 0.42, 0.08, 1.0), 2.40),
        ("lamp", (1.00, 0.90, 0.64, 1.0), 1.85),
    ):
        bsdf = mats[role].node_tree.nodes.get("Principled BSDF")
        for inp in ("Emission Color", "Emission"):
            if inp in bsdf.inputs:
                bsdf.inputs[inp].default_value = col
                break
        if "Emission Strength" in bsdf.inputs:
            bsdf.inputs["Emission Strength"].default_value = strength

    b = CooperageBuild(NAME, mats)

    # Coordinates: main hall X in [-5.5, +2.5], Z in [-3.1, +2.3]; porch Z in [+2.3, +4.1]; east shed X in [+2.5, +6.1]
    MX0, MX1 = -5.50, 2.50
    MZ0, MZ1 = -3.10, 2.30
    WT = 0.28
    PLINTH_H = 0.82
    EAVE_Y = 3.95
    RIDGE_Y = 6.15

    # Ground apron & workshop plank floor
    b.box((0.25, -0.06, 0.55), (12.80, 0.16, 8.90), "apron", solid=True)
    b.box((-1.50, 0.02, -0.40), (7.90, 0.06, 5.30), "floor", solid=True)
    # Front stone-flagged barrel-yard porch deck
    b.box((-1.50, 0.04, 3.25), (7.90, 0.08, 1.90), "stone", solid=True)
    # East stave-shed gravel/stone pad
    b.box((4.30, 0.03, -0.40), (3.65, 0.07, 5.10), "stone_dark", solid=True)

    # --- MAIN WORKSHOP WALLS ---
    # Front wall (+Z = +2.30) with centered double door opening x in [-2.60, -0.40] (2.20 m wide, y=0.04..2.46)
    DX0, DX1 = -2.60, -0.40
    DH = 2.46
    for sx0, sx1 in ((MX0, DX0), (DX1, MX1)):
        w = sx1 - sx0
        cx = 0.5 * (sx0 + sx1)
        b.box((cx, PLINTH_H * 0.5, MZ1 - WT * 0.5), (w, PLINTH_H, WT), "stone", solid=True)
        b.box((cx, PLINTH_H + (EAVE_Y - PLINTH_H) * 0.5, MZ1 - WT * 0.5), (w, EAVE_Y - PLINTH_H, WT), "ochre", solid=True)
        # Water-table ledge strictly clear of doorway
        b.box((cx, PLINTH_H + 0.03, MZ1 + 0.02), (w + 0.04, 0.08, 0.08), "stone_dark", solid=False)
    # Front lintel above double doors
    b.box((0.5 * (DX0 + DX1), DH + (EAVE_Y - DH) * 0.5, MZ1 - WT * 0.5), (DX1 - DX0, EAVE_Y - DH, WT), "ochre", solid=True)
    b.box((0.5 * (DX0 + DX1), DH + 0.07, MZ1 + 0.03), (DX1 - DX0 + 0.28, 0.14, 0.14), "timber", solid=False)

    # Open swung-out bottle-green double workshop doors flanking front entrance
    for sx, flip in ((DX0 - 0.56, -1.0), (DX1 + 0.56, 1.0)):
        b.box((sx, 1.24, MZ1 + 0.06), (1.06, 2.38, 0.07), "green", solid=False)
        b.box((sx, 1.24, MZ1 + 0.10), (0.86, 2.18, 0.03), "green_dark", solid=False)
        b.beam((sx - 0.42 * flip, 0.22, MZ1 + 0.11), (sx + 0.42 * flip, 2.26, MZ1 + 0.11), 0.08, 0.05, "green", solid=False)
        for hy in (0.48, 1.98):
            b.box((sx - 0.30 * flip, hy, MZ1 + 0.12), (0.44, 0.06, 0.04), "iron", solid=False)

    # Rear wall (-Z = -3.10) with open lane door x in [-2.15, -0.85] (1.30 m wide, y=0.04..2.24)
    RX0, RX1 = -2.15, -0.85
    RH = 2.24
    for sx0, sx1 in ((MX0, RX0), (RX1, MX1)):
        w = sx1 - sx0
        cx = 0.5 * (sx0 + sx1)
        b.box((cx, PLINTH_H * 0.5, MZ0 + WT * 0.5), (w, PLINTH_H, WT), "stone", solid=True)
        b.box((cx, PLINTH_H + (EAVE_Y - PLINTH_H) * 0.5, MZ0 + WT * 0.5), (w, EAVE_Y - PLINTH_H, WT), "ochre", solid=True)
        b.box((cx, PLINTH_H + 0.03, MZ0 - 0.02), (w + 0.04, 0.08, 0.08), "stone_dark", solid=False)
    b.box((0.5 * (RX0 + RX1), RH + (EAVE_Y - RH) * 0.5, MZ0 + WT * 0.5), (RX1 - RX0, EAVE_Y - RH, WT), "ochre", solid=True)
    b.box((0.5 * (RX0 + RX1), RH + 0.06, MZ0 - 0.03), (RX1 - RX0 + 0.24, 0.12, 0.12), "timber", solid=False)
    # Swung-open rear lane door leaf
    b.box((RX1 + 0.62, 1.14, MZ0 - 0.06), (1.16, 2.16, 0.07), "green", solid=False)

    # West wall (-X = -5.50) & East wall (+X = +2.50, with internal opening into stave shed? Keep solid wall with service window & shed doorway)
    # West wall solid
    b.box((MX0 + WT * 0.5, PLINTH_H * 0.5, -0.40), (WT, PLINTH_H, MZ1 - MZ0), "stone", solid=True)
    b.box((MX0 + WT * 0.5, PLINTH_H + (EAVE_Y - PLINTH_H) * 0.5, -0.40), (WT, EAVE_Y - PLINTH_H, MZ1 - MZ0), "ochre", solid=True)
    b.box((MX0 - 0.02, PLINTH_H + 0.03, -0.40), (0.08, 0.08, MZ1 - MZ0 + 0.04), "stone_dark", solid=False)

    # East wall (+X = +2.50) with wide open passage (z in [-1.05, +0.45], 1.50 m wide, y=0.04..2.30) into east stave-drying shed!
    EZ0, EZ1 = -1.05, 0.45
    for sz0, sz1 in ((MZ0, EZ0), (EZ1, MZ1)):
        d = sz1 - sz0
        cz = 0.5 * (sz0 + sz1)
        b.box((MX1 - WT * 0.5, PLINTH_H * 0.5, cz), (WT, PLINTH_H, d), "stone", solid=True)
        b.box((MX1 - WT * 0.5, PLINTH_H + (EAVE_Y - PLINTH_H) * 0.5, cz), (WT, EAVE_Y - PLINTH_H, d), "ochre", solid=True)
    b.box((MX1 - WT * 0.5, 2.30 + (EAVE_Y - 2.30) * 0.5, 0.5 * (EZ0 + EZ1)), (WT, EAVE_Y - 2.30, EZ1 - EZ0), "ochre", solid=True)
    b.box((MX1 + 0.03, 2.36, 0.5 * (EZ0 + EZ1)), (0.12, 0.12, EZ1 - EZ0 + 0.24), "timber", solid=False)

    # Clapboard horizontal weatherboard strips along front, rear & west walls (broken at doors)
    for y_c in (1.18, 1.54, 1.90, 2.26, 2.62, 2.98, 3.34, 3.70):
        # Front wall
        if y_c > DH + 0.12:
            b.box((-1.50, y_c, MZ1 + 0.018), (MX1 - MX0 - 0.10, 0.04, 0.035), "ochre_line", solid=False)
        else:
            b.box((0.5 * (MX0 + DX0), y_c, MZ1 + 0.018), (DX0 - MX0 - 0.12, 0.04, 0.035), "ochre_line", solid=False)
            b.box((0.5 * (DX1 + MX1), y_c, MZ1 + 0.018), (MX1 - DX1 - 0.12, 0.04, 0.035), "ochre_line", solid=False)
        # Rear wall
        if y_c > RH + 0.12:
            b.box((-1.50, y_c, MZ0 - 0.018), (MX1 - MX0 - 0.10, 0.04, 0.035), "ochre_line", solid=False)
        else:
            b.box((0.5 * (MX0 + RX0), y_c, MZ0 - 0.018), (RX0 - MX0 - 0.12, 0.04, 0.035), "ochre_line", solid=False)
            b.box((0.5 * (RX1 + MX1), y_c, MZ0 - 0.018), (MX1 - RX1 - 0.12, 0.04, 0.035), "ochre_line", solid=False)
        # West wall
        b.box((MX0 - 0.018, y_c, -0.40), (0.035, 0.04, MZ1 - MZ0 - 0.10), "ochre_line", solid=False)

    # Corner vertical timber trim boards
    for cx in (MX0 + 0.04, MX1 - 0.04):
        for cz in (MZ0 + 0.04, MZ1 - 0.04):
            b.box((cx, EAVE_Y * 0.5, cz), (0.14, EAVE_Y, 0.14), "green_dark", solid=False)

    # Windows (spaced cleanly outboard of swung-open front & rear door leaves)
    _window_z(b, -4.42, 2.05, MZ1, sign_out=1.0, w=1.08, h=1.32)
    _window_z(b, 1.42, 2.05, MZ1, sign_out=1.0, w=1.08, h=1.32)
    _window_z(b, -4.05, 2.05, MZ0, sign_out=-1.0, w=1.18, h=1.32)
    _window_z(b, 1.28, 2.05, MZ0, sign_out=-1.0, w=1.14, h=1.32)
    _window_x(b, MX0, 2.15, 0.95, sign_out=-1.0, w=1.10, h=1.22)
    _window_x(b, MX0, 2.15, -1.75, sign_out=-1.0, w=1.10, h=1.22)

    # --- MAIN GABLE WALLS & SPLIT WELSH-SLATE GABLE ROOF (E-W ridge along X!) ---
    # Flush ochre gable triangles on West (x = -5.50) and East (x = +2.50)
    b.gable_x(MX0 + WT * 0.5, WT, MZ0, MZ1, EAVE_Y, RIDGE_Y, "ochre", solid=True)
    b.gable_x(MX1 - WT * 0.5, WT, MZ0, MZ1, EAVE_Y, RIDGE_Y, "ochre", solid=True)
    # Small louvered attic loft vents in both gables
    for gx, sgn in ((MX0 - 0.02, -1.0), (MX1 + 0.02, 1.0)):
        b.box((gx, 4.92, -0.40), (0.08, 0.66, 0.72), "green", solid=False)
        b.box((gx + sgn * 0.03, 4.92, -0.40), (0.04, 0.50, 0.56), "green_dark", solid=False)

    # Split overhanging Welsh-slate roof slopes (front slope z = -0.40..+2.75, rear slope z = -3.55..-0.40)
    RX_OV0, RX_OV1 = MX0 - 0.42, MX1 + 0.42
    slope = (RIDGE_Y - EAVE_Y) / (0.5 * (MZ1 - MZ0))
    eave_drop = slope * 0.45

    def roof_slope_z(x0, x1, z_a, y_a, z_b, y_b, thick, mat, solid=True):
        """Uniform-thickness sloped roof slab running along X from (z_a, y_a) to (z_b, y_b)."""
        m = b._m(mat)
        if z_a > z_b:
            z_a, y_a, z_b, y_b = z_b, y_b, z_a, y_a
        verts = [
            (x0, -z_a, y_a - thick), (x1, -z_a, y_a - thick),
            (x1, -z_b, y_b - thick), (x0, -z_b, y_b - thick),
            (x0, -z_a, y_a),         (x1, -z_a, y_a),
            (x1, -z_b, y_b),         (x0, -z_b, y_b),
        ]
        faces = [
            (0, 1, 2, 3),  # bottom (-Z)
            (7, 6, 5, 4),  # top (+Z)
            (0, 4, 5, 1),  # za side (+Y in Blender, -Z in game)
            (2, 6, 7, 3),  # zb side (-Y in Blender, +Z in game)
            (3, 7, 4, 0),  # x0 side (-X)
            (1, 5, 6, 2),  # x1 side (+X)
        ]
        b._put(b.seen, verts, faces, m)
        if solid:
            b._put(b.solid, verts, faces, b.first)

    def roof_slope_x(z0, z1, x_a, y_a, x_b, y_b, thick, mat, solid=True):
        """Uniform-thickness sloped roof slab running along Z from (x_a, y_a) to (x_b, y_b)."""
        m = b._m(mat)
        if x_a > x_b:
            x_a, y_a, x_b, y_b = x_b, y_b, x_a, y_a
        verts = [
            (x_a, -z0, y_a - thick), (x_b, -z0, y_b - thick),
            (x_b, -z1, y_b - thick), (x_a, -z1, y_a - thick),
            (x_a, -z0, y_a),         (x_b, -z0, y_b),
            (x_b, -z1, y_b),         (x_a, -z1, y_a),
        ]
        faces = [
            (0, 1, 2, 3),  # bottom (-Z)
            (7, 6, 5, 4),  # top (+Z)
            (0, 4, 5, 1),  # z0 side (+Y)
            (2, 6, 7, 3),  # z1 side (-Y)
            (3, 7, 4, 0),  # xa side (-X)
            (1, 5, 6, 2),  # xb side (+X)
        ]
        b._put(b.seen, verts, faces, m)
        if solid:
            b._put(b.solid, verts, faces, b.first)

    # Front & rear split slate roof slopes
    roof_slope_z(RX_OV0, RX_OV1, -0.40, RIDGE_Y + 0.16, MZ1 + 0.45, EAVE_Y - eave_drop + 0.16, 0.18, "slate", solid=True)
    roof_slope_z(RX_OV0, RX_OV1, MZ0 - 0.45, EAVE_Y - eave_drop + 0.16, -0.40, RIDGE_Y + 0.16, 0.18, "slate", solid=True)

    # Ridge cap along main roof
    b.box((-1.50, RIDGE_Y + 0.14, -0.40), (RX_OV1 - RX_OV0 + 0.06, 0.16, 0.22), "slate_ridge", solid=False)
    # Standing-seam / slate ribs on roof? Keep crisp & clean with ridge + verge fascia trims!
    for gx in (RX_OV0 + 0.05, RX_OV1 - 0.05):
        b.beam((gx, EAVE_Y - eave_drop - 0.02, MZ1 + 0.45), (gx, RIDGE_Y + 0.12, -0.40), 0.10, 0.16, "green_dark", solid=False)
        b.beam((gx, EAVE_Y - eave_drop - 0.02, MZ0 - 0.45), (gx, RIDGE_Y + 0.12, -0.40), 0.10, 0.16, "green_dark", solid=False)

    # --- STEPPED WEST BRICK & STONE STAVE-STEAMING CHIMNEY (7.55 m tall) ---
    CX = MX0 - 0.44
    b.box((CX, 1.35, -0.40), (0.96, 2.70, 1.48), "stone", solid=True)
    b.box((CX, 2.74, -0.40), (1.02, 0.12, 1.54), "stone_dark", solid=False)
    b.box((CX + 0.04, 4.95, -0.40), (0.76, 4.32, 1.04), "brick", solid=True)
    b.box((CX + 0.04, 7.18, -0.40), (0.90, 0.16, 1.18), "brick", solid=False)
    b.box((CX + 0.04, 7.34, -0.40), (0.84, 0.16, 1.12), "stone_dark", solid=False)
    b.frustum(CX + 0.04, -0.40, 7.40, 7.56, 0.22, 0.18, "brick", n=8, solid=False)

    # --- FRONT BARREL-YARD SHADED PORCH (+Z = +2.30..+4.18) ---
    PZ1 = 4.18
    P_Y_HIGH = 3.68
    P_Y_LOW = 2.94
    roof_slope_z(MX0 - 0.16, MX1 + 0.16, MZ1 - 0.04, P_Y_HIGH, PZ1 + 0.18, P_Y_LOW, 0.15, "slate", solid=True)
    # Porch fascia beam & four timber posts with diagonal knee braces (clear of double door!)
    b.box((-1.50, P_Y_LOW - 0.12, PZ1 - 0.08), (MX1 - MX0 + 0.16, 0.18, 0.16), "timber", solid=False)
    for px in (-5.20, -2.95, -0.05, 2.20):
        b.box((px, 0.16, PZ1 - 0.08), (0.28, 0.26, 0.28), "stone_dark", solid=True)
        b.box((px, 1.54, PZ1 - 0.08), (0.16, 2.66, 0.16), "timber", solid=True)
        # Side & front knee braces
        b.beam((px, 2.40, PZ1 - 0.08), (px, 2.86, PZ1 - 0.56), 0.09, 0.09, "timber", solid=False)
        for sgn in (-1.0, 1.0):
            if not (px == -5.20 and sgn < 0) and not (px == 2.20 and sgn > 0):
                b.beam((px, 2.44, PZ1 - 0.08), (px + sgn * 0.42, 2.82, PZ1 - 0.08), 0.08, 0.08, "timber", solid=False)

    # Blank outer-eave fascia signboard (`sign_panel`, 3.60 x 0.44 m) mounted proudly on front porch eave!
    b.box((-1.50, P_Y_LOW + 0.06, PZ1 + 0.21), (3.76, 0.54, 0.08), "green", solid=False)
    b.box((-1.50, P_Y_LOW + 0.06, PZ1 + 0.255), (3.58, 0.40, 0.04), "sign_panel", solid=False)

    # Hanging wrought-iron cooper's trade sign (`sign_panel`) projecting west of front-west porch corner
    b.box((-5.20, 2.48, PZ1 - 0.08), (0.18, 0.08, 0.18), "iron", solid=False)
    b.box((-5.80, 2.48, PZ1 - 0.08), (1.16, 0.06, 0.06), "iron", solid=False)
    b.beam((-5.22, 2.04, PZ1 - 0.08), (-5.66, 2.48, PZ1 - 0.08), 0.05, 0.05, "iron", solid=False)
    for hx in (-6.12, -5.52):
        b.box((hx, 2.34, PZ1 - 0.08), (0.04, 0.24, 0.04), "iron", solid=False)
    b.box((-5.82, 1.98, PZ1 - 0.08), (0.98, 0.56, 0.07), "green_dark", solid=False)
    b.box((-5.82, 1.98, PZ1 - 0.04), (0.86, 0.44, 0.04), "sign_panel", solid=False)
    b.box((-5.82, 1.98, PZ1 - 0.12), (0.86, 0.44, 0.04), "sign_panel", solid=False)

    # Porch displays: finished iron-hooped oak barrels & hoop rack (clear of doorway!)
    _barrel(b, -4.45, 3.25, y0=0.08, h=0.88, solid=True)
    _barrel(b, -3.72, 3.12, y0=0.08, h=0.88, solid=True)
    _barrel(b, -4.10, 3.18, y0=0.96, h=0.76, r_end=0.22, r_mid=0.27, solid=False)
    # East porch barrel & stave display
    _barrel(b, 1.45, 3.22, y0=0.08, h=0.88, solid=True)
    _barrel(b, 0.72, 3.10, y0=0.08, h=0.72, r_end=0.21, r_mid=0.26, solid=True)
    # Bundled iron hoops leaning beside east porch post
    for ih in range(3):
        b.frustum(2.05, 2.75 + ih * 0.09, 0.08, 0.14, 0.28, 0.28, "iron", n=10, solid=False)

    # --- ATTACHED EAST STAVE-DRYING SHED (+X = +2.50..+6.10, Z = -2.95..+2.15) ---
    SX0, SX1 = MX1, 6.10
    SZ0, SZ1 = -2.95, 2.15
    S_Y_HIGH = 3.74
    S_Y_LOW = 2.66
    # Sloped slate lean-to roof sloping down eastward
    roof_slope_x(SZ0 - 0.28, SZ1 + 0.30, SX0 - 0.05, S_Y_HIGH, SX1 + 0.32, S_Y_LOW, 0.15, "slate", solid=True)
    # Flush sloped rear wall (-Z = -2.95) matching exact underside of lean-to roof!
    # Slope in X: from SX0 (y = S_Y_HIGH - 0.15) to SX1 (y = S_Y_LOW - 0.15 + slope_x * 0.32)
    s_slope = (S_Y_HIGH - S_Y_LOW) / (SX1 + 0.32 - (SX0 - 0.05))
    y_rw_a = S_Y_HIGH - 0.14 - s_slope * 0.05
    y_rw_b = S_Y_HIGH - 0.14 - s_slope * (SX1 - SX0 + 0.05)
    # Use exact 8-vert sloped-top rear wall along Z0..Z0+0.24
    verts_rw = [
        (SX0, -(SZ0), 0.0),        (SX1, -(SZ0), 0.0),
        (SX1, -(SZ0 + 0.24), 0.0), (SX0, -(SZ0 + 0.24), 0.0),
        (SX0, -(SZ0), y_rw_a),     (SX1, -(SZ0), y_rw_b),
        (SX1, -(SZ0 + 0.24), y_rw_b), (SX0, -(SZ0 + 0.24), y_rw_a),
    ]
    faces_rw = [
        (0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1),
        (2, 6, 7, 3), (3, 7, 4, 0), (1, 5, 6, 2),
    ]
    b._put(b.seen, verts_rw, faces_rw, b._m("ochre"))
    b._put(b.solid, verts_rw, faces_rw, b.first)
    # Stone plinth band on rear of shed
    b.box((0.5 * (SX0 + SX1), PLINTH_H * 0.5, SZ0 + 0.12), (SX1 - SX0, PLINTH_H, 0.28), "stone", solid=False)

    # Three timber shed posts along east edge (x = SX1 - 0.14) + header beam
    b.box((SX1 - 0.14, y_rw_b - 0.06, 0.5 * (SZ0 + SZ1)), (0.16, 0.18, SZ1 - SZ0 + 0.10), "timber", solid=False)
    for pz in (SZ0 + 0.14, -0.40, SZ1 - 0.14):
        b.box((SX1 - 0.14, 0.16, pz), (0.28, 0.24, 0.28), "stone_dark", solid=True)
        b.box((SX1 - 0.14, y_rw_b * 0.5, pz), (0.16, y_rw_b, 0.16), "timber", solid=True)

    # Two crisscrossed oak stave drying cribs + spare barrels inside east drying shed
    _stave_crib(b, 4.45, 1.05, y0=0.06)
    _stave_crib(b, 4.45, -1.65, y0=0.06)
    _barrel(b, 3.25, -1.95, y0=0.06, h=0.88, solid=True)

    # --- WALKABLE COOPER'S SHOP INTERIOR ---
    # Glowing brick stave-steaming cresset brazier against west chimney wall
    b.box((-4.78, 0.48, -0.40), (0.86, 0.88, 1.24), "brick", solid=True)
    b.frustum(-4.72, -0.40, 0.92, 1.22, 0.28, 0.24, "iron", n=8, solid=False)
    b.frustum(-4.72, -0.40, 1.02, 1.26, 0.20, 0.14, "ember", n=8, solid=False)
    # Tapered iron smoke hood above cresset into chimney breast
    b.box((-4.85, 2.22, -0.40), (0.78, 0.52, 1.18), "iron", solid=False)

    # Cooper's trussing workbench along south-east interior wall (clear of doors!)
    b.box((1.22, 0.84, 1.55), (1.96, 0.10, 0.78), "oak_light", solid=True)
    for lx in (0.36, 2.08):
        for lz in (1.24, 1.86):
            b.box((lx, 0.42, lz), (0.10, 0.80, 0.10), "timber", solid=False)
    # Cooper's shaving horse in SW corner
    b.box((-3.90, 0.52, 1.32), (1.42, 0.12, 0.34), "oak", solid=True)
    for lx in (-4.42, -3.38):
        b.box((lx, 0.26, 1.32), (0.10, 0.48, 0.36), "timber", solid=False)
    # Interior finished oak barrels along north-east wall
    _barrel(b, 1.65, -2.28, y0=0.05, h=0.88, solid=True)
    _barrel(b, 0.92, -2.28, y0=0.05, h=0.88, solid=True)
    _barrel(b, 1.28, -2.28, y0=0.93, h=0.76, r_end=0.22, r_mid=0.27, solid=False)

    # Exposed timber ceiling tie beams & two warm hanging shop lamps
    for bx in (-3.60, -1.50, 0.60):
        b.box((bx, 3.84, -0.40), (0.18, 0.22, MZ1 - MZ0 - 0.40), "timber", solid=False)
    for lx in (-2.55, -0.45):
        b.box((lx, 3.44, -0.40), (0.04, 0.78, 0.04), "iron", solid=False)
        b.frustum(lx, -0.40, 2.98, 3.12, 0.24, 0.09, "green_dark", n=8, solid=False)
        b.box((lx, 2.92, -0.40), (0.14, 0.14, 0.14), "lamp", solid=False)

    notes = (
        "1844 Tolvermill Creek-Bank Cooperage & Barrel Shop: creek-stone plinth and "
        "weathered-ochre clapboard workshop with split Welsh-slate gable roof, stepped "
        "west brick stave-steaming chimney, shaded front barrel-yard porch with finished "
        "iron-hooped oak barrels & blank trade signs, walkable cooper's shop floor, and "
        "attached east timber stave-drying shed with crisscrossed oak stave cribs."
    )
    record = oc.export(b.name, [b.seen, b.solid], notes=notes)

    col = bpy.data.objects.get("solid-colonly")
    if col is not None:
        col.hide_render = True
        col.hide_viewport = True
    oc.preview(b.name, record["size_m"])


if __name__ == "__main__":
    build()
