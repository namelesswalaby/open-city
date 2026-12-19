"""Stanehollow 1879 Quarry Weighbridge & Scale House (`stanehollow_weighbridge`).

Standing List Round 15 — Stanehollow building:
- 5.6 x 6.4 m coursed grey quarry-limestone scale office with alternating dressed quoins,
  split Welsh-slate gable roof, stepped west brick coal-stove chimney (7.5 m), and
  projecting glazed east scale-clerk bay window overlooking the weigh platform.
- East covered drive-through lorry weighbridge: flush 4.20 x 9.20 m ribbed steel-and-oak
  scale deck (4.80 m clear headroom, 5.60 m clear width) under a high Welsh-slate timber
  canopy on three stone-and-timber east piers, with yellow safety curbs, crash bollards,
  and an overhead red/green scale-ready signal lamp box.
- Walk-through open +Z/-Z scale office housing a ticket counter, antique brass steelyard
  balance beam & circular scale dial stand, coal stove, and blank green-framed signboards.
"""

import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))

import bpy
import oc_build as oc
from oc_game import Build

NAME = "stanehollow_weighbridge"

COLOURS = {
    "apron": "#595957",
    "stone": "#7f817d",
    "stone_light": "#a3a49e",
    "stone_dark": "#565855",
    "slate": "#323740",
    "slate_ridge": "#23272e",
    "brick": "#853d2e",
    "green": "#224732",
    "green_dark": "#162e20",
    "cream": "#e8e3d5",
    "timber": "#453322",
    "oak": "#7a5b3b",
    "steel": "#3a4047",
    "steel_light": "#6b737d",
    "iron": "#1f2226",
    "yellow": "#d9a621",
    "brass": "#c9a145",
    "glass": "#384e5e",
    "signal_green": "#24cc54",
    "signal_red": "#cc2929",
    "lamp": "#ffebb3",
    "sign_panel": "#ede8da",
}


class WeighbridgeBuild(Build):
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

    def beam(self, a, b, w, h, mat, solid=True):
        return super().beam(a, b, w, h, self._m(mat), solid=solid)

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
            (0, 1, 2), (5, 4, 3),
            (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0),
        ]
        self._put(self.seen, verts, faces, m)
        if solid:
            self._put(self.solid, verts, faces, self.first)

    def roof_slope_x(self, z0, z1, x_a, y_a, x_b, y_b, thick, mat, solid=True):
        """Uniform-thickness sloped roof slab running along Z from (x_a, y_a) to (x_b, y_b)."""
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

    def frustum(self, cx, cz, y0, y1, r0, r1, mat, n=8, solid=True):
        m = self._m(mat)
        verts = []
        for y, r in ((y0, r0), (y1, r1)):
            for i in range(n):
                phi = 2.0 * math.pi * i / n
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


def _quoins_corner(b, cx, cz, y0, y1):
    """Alternating dressed limestone corner quoins from y0 to y1."""
    y = y0 + 0.16
    idx = 0
    while y < y1 - 0.10:
        sx = 0.44 if idx % 2 == 0 else 0.28
        sz = 0.28 if idx % 2 == 0 else 0.44
        b.box((cx, y, cz), (sx, 0.26, sz), "stone_light", solid=False)
        y += 0.34
        idx += 1


def _window_z(b, cx, cy, z_face, sign_out=1.0, w=1.18, h=1.28):
    out = z_face + sign_out * 0.03
    b.box((cx, cy, out), (w, h, 0.08), "green", solid=False)
    b.box((cx, cy, out + sign_out * 0.025), (w - 0.14, h - 0.14, 0.04), "glass", solid=False)
    b.box((cx, cy, out + sign_out * 0.04), (0.05, h - 0.10, 0.04), "cream", solid=False)
    b.box((cx, cy, out + sign_out * 0.04), (w - 0.10, 0.05, 0.04), "cream", solid=False)
    b.box((cx, cy - 0.5 * h - 0.06, out + sign_out * 0.04), (w + 0.22, 0.12, 0.16), "stone_light", solid=False)
    b.box((cx, cy + 0.5 * h + 0.07, out + sign_out * 0.03), (w + 0.22, 0.14, 0.12), "stone_light", solid=False)


def _window_x(b, x_face, cy, cz, sign_out=-1.0, w=1.18, h=1.28):
    out = x_face + sign_out * 0.03
    b.box((out, cy, cz), (0.08, h, w), "green", solid=False)
    b.box((out + sign_out * 0.025, cy, cz), (0.04, h - 0.14, w - 0.14), "glass", solid=False)
    b.box((out + sign_out * 0.04, cy, cz), (0.04, h - 0.10, 0.05), "cream", solid=False)
    b.box((out + sign_out * 0.04, cy, cz), (0.04, 0.05, w - 0.10), "cream", solid=False)
    b.box((out + sign_out * 0.04, cy - 0.5 * h - 0.06, cz), (0.16, 0.12, w + 0.22), "stone_light", solid=False)
    b.box((out + sign_out * 0.03, cy + 0.5 * h + 0.07, cz), (0.12, 0.14, w + 0.22), "stone_light", solid=False)


def build():
    oc.reset()
    shiny = ("glass", "steel_light", "brass", "lamp", "signal_green", "signal_red")
    mats = {k: oc.mat(k, v, rough=0.30 if k in shiny else 0.90) for k, v in COLOURS.items()}
    for role, col, strength in (
        ("glass", (0.42, 0.56, 0.66, 1.0), 0.14),
        ("lamp", (1.00, 0.92, 0.66, 1.0), 1.90),
        ("signal_green", (0.12, 0.95, 0.34, 1.0), 2.40),
        ("signal_red", (0.95, 0.18, 0.18, 1.0), 0.60),
    ):
        bsdf = mats[role].node_tree.nodes.get("Principled BSDF")
        for inp in ("Emission Color", "Emission"):
            if inp in bsdf.inputs:
                bsdf.inputs[inp].default_value = col
                break
        if "Emission Strength" in bsdf.inputs:
            bsdf.inputs["Emission Strength"].default_value = strength

    b = WeighbridgeBuild(NAME, mats)

    # Coordinates:
    # West stone scale house: X in [-6.80, -1.20] (5.60 m), Z in [-3.20, +3.20] (6.40 m), eave y = 3.80 m, ridge y = 5.65 m
    # East covered drive-through weighbridge: X in [-1.20, +6.60], weigh deck X in [+0.45, +4.65], Z in [-4.60, +4.60]
    OX0, OX1 = -6.80, -1.20
    OZ0, OZ1 = -3.20, 3.20
    WT = 0.34
    EAVE_Y = 3.80
    RIDGE_Y = 5.65

    # Ground quarry-road apron & scale-house flagstone floor
    b.box((0.0, -0.06, 0.0), (15.00, 0.16, 10.40), "apron", solid=True)
    b.box((-4.00, 0.02, 0.0), (5.50, 0.06, 6.30), "stone_dark", solid=True)

    # --- WEST COURSED QUARRY-LIMESTONE SCALE HOUSE ---
    # Front wall (+Z = +3.20) with open office door x in [-5.30, -4.10] (1.20 m wide, y=0.04..2.24)
    FD0, FD1 = -5.30, -4.10
    DH = 2.24
    for sx0, sx1 in ((OX0, FD0), (FD1, OX1)):
        b.box((0.5 * (sx0 + sx1), EAVE_Y * 0.5, OZ1 - WT * 0.5), (sx1 - sx0, EAVE_Y, WT), "stone", solid=True)
        b.box((0.5 * (sx0 + sx1), 0.35, OZ1 + 0.02), (sx1 - sx0, 0.70, 0.08), "stone_dark", solid=False)
    b.box((0.5 * (FD0 + FD1), DH + (EAVE_Y - DH) * 0.5, OZ1 - WT * 0.5), (FD1 - FD0, EAVE_Y - DH, WT), "stone", solid=True)
    b.box((0.5 * (FD0 + FD1), DH + 0.08, OZ1 + 0.03), (FD1 - FD0 + 0.28, 0.16, 0.14), "stone_light", solid=False)
    # Swung-open front bottle-green door leaf (swung outward west, clear of notice board on east!)
    b.box((FD0 - 0.56, 1.14, OZ1 + 0.06), (1.06, 2.18, 0.07), "green", solid=False)
    b.box((FD0 - 0.56, 1.14, OZ1 + 0.10), (0.86, 1.98, 0.03), "green_dark", solid=False)

    # Rear wall (-Z = -3.20) with open pit-side door x in [-5.25, -4.10] (1.15 m wide, y=0.04..2.20)
    RD0, RD1 = -5.25, -4.10
    RH = 2.20
    for sx0, sx1 in ((OX0, RD0), (RD1, OX1)):
        b.box((0.5 * (sx0 + sx1), EAVE_Y * 0.5, OZ0 + WT * 0.5), (sx1 - sx0, EAVE_Y, WT), "stone", solid=True)
        b.box((0.5 * (sx0 + sx1), 0.35, OZ0 - 0.02), (sx1 - sx0, 0.70, 0.08), "stone_dark", solid=False)
    b.box((0.5 * (RD0 + RD1), RH + (EAVE_Y - RH) * 0.5, OZ0 + WT * 0.5), (RD1 - RD0, EAVE_Y - RH, WT), "stone", solid=True)
    b.box((0.5 * (RD0 + RD1), RH + 0.08, OZ0 - 0.03), (RD1 - RD0 + 0.26, 0.16, 0.14), "stone_light", solid=False)
    b.box((RD0 - 0.54, 1.12, OZ0 - 0.06), (1.02, 2.14, 0.07), "green", solid=False)

    # West wall (-X = -6.80) solid + East wall (+X = -1.20) solid with projecting clerk's scale-viewing bay window!
    b.box((OX0 + WT * 0.5, EAVE_Y * 0.5, 0.0), (WT, EAVE_Y, OZ1 - OZ0), "stone", solid=True)
    b.box((OX0 - 0.02, 0.35, 0.0), (0.08, 0.70, OZ1 - OZ0), "stone_dark", solid=False)
    b.box((OX1 - WT * 0.5, EAVE_Y * 0.5, 0.0), (WT, EAVE_Y, OZ1 - OZ0), "stone", solid=True)
    b.box((OX1 + 0.02, 0.35, 0.0), (0.08, 0.70, OZ1 - OZ0), "stone_dark", solid=False)

    # Alternating dressed limestone corner quoins on all four office corners
    for qx in (OX0 + 0.08, OX1 - 0.08):
        for qz in (OZ0 + 0.08, OZ1 - 0.08):
            _quoins_corner(b, qx, qz, 0.65, EAVE_Y - 0.05)

    # Office windows
    _window_z(b, -2.55, 2.02, OZ0, sign_out=-1.0, w=1.22, h=1.30)
    _window_x(b, OX0, 2.02, 1.75, sign_out=-1.0, w=1.18, h=1.28)
    _window_x(b, OX0, 2.02, -1.75, sign_out=-1.0, w=1.18, h=1.28)

    # Projecting glazed scale-clerk bay window on East office wall (x = -1.20..-0.64, z = -1.55..+1.55)
    b.box((-0.92, 0.52, 0.0), (0.58, 0.96, 3.16), "stone_dark", solid=True)
    b.box((-0.92, 1.04, 0.0), (0.66, 0.12, 3.28), "stone_light", solid=False)
    b.box((-0.92, 1.88, 0.0), (0.54, 1.56, 3.04), "green", solid=True)
    # Large panoramic viewing glass on east, south, and north faces of bay
    b.box((-0.63, 1.88, 0.0), (0.05, 1.38, 2.82), "glass", solid=False)
    for mz in (-0.94, 0.0, 0.94):
        b.box((-0.60, 1.88, mz), (0.06, 1.44, 0.06), "cream", solid=False)
    for sz in (-1.53, 1.53):
        b.box((-0.92, 1.88, sz), (0.42, 1.38, 0.05), "glass", solid=False)
    # Small slate hipped bay roof cap
    b.box((-0.90, 2.74, 0.0), (0.74, 0.16, 3.36), "slate", solid=False)

    # Front quarry rate & tare notice board (`sign_panel`, 1.30 x 0.84 m) mounted on +Z office wall east of door!
    b.box((-2.58, 1.78, OZ1 + 0.05), (1.46, 0.98, 0.08), "green", solid=False)
    b.box((-2.58, 1.78, OZ1 + 0.095), (1.30, 0.82, 0.04), "sign_panel", solid=False)
    b.box((-2.58, 2.30, OZ1 + 0.10), (1.58, 0.09, 0.22), "slate", solid=False)

    # --- SCALE HOUSE GABLE WALLS & SPLIT WELSH-SLATE GABLE ROOF (N-S ridge along Z!) ---
    b.gable_z(OX0, OX1, OZ1 - WT * 0.5, WT, EAVE_Y, RIDGE_Y, "stone", solid=True)
    b.gable_z(OX0, OX1, OZ0 + WT * 0.5, WT, EAVE_Y, RIDGE_Y, "stone", solid=True)
    # Stone-framed attic vent in both gables
    for gz, sgn in ((OZ1 + 0.03, 1.0), (OZ0 - 0.03, -1.0)):
        b.box((-4.00, 4.55, gz), (0.64, 0.64, 0.08), "stone_light", solid=False)
        b.box((-4.00, 4.55, gz + sgn * 0.03), (0.44, 0.44, 0.04), "green_dark", solid=False)

    # Split Welsh-slate gable roof slopes along Z (z = -3.65..+3.65)
    RZ0, RZ1 = OZ0 - 0.45, OZ1 + 0.45
    o_slope = (RIDGE_Y - EAVE_Y) / (0.5 * (OX1 - OX0))
    o_drop = o_slope * 0.42
    b.roof_slope_x(RZ0, RZ1, OX0 - 0.42, EAVE_Y - o_drop + 0.16, -4.00, RIDGE_Y + 0.16, 0.18, "slate", solid=True)
    b.roof_slope_x(RZ0, RZ1, -4.00, RIDGE_Y + 0.16, OX1 + 0.42, EAVE_Y - o_drop + 0.16, 0.18, "slate", solid=True)
    b.box((-4.00, RIDGE_Y + 0.15, 0.0), (0.24, 0.16, RZ1 - RZ0 + 0.08), "slate_ridge", solid=False)

    # Stepped west stone-and-brick coal-stove chimney (7.50 m tall)
    CX = OX0 - 0.42
    b.box((CX, 1.45, 0.0), (0.90, 2.90, 1.36), "stone", solid=True)
    b.box((CX, 2.95, 0.0), (0.96, 0.12, 1.42), "stone_light", solid=False)
    b.box((CX + 0.04, 5.05, 0.0), (0.72, 4.10, 0.98), "brick", solid=True)
    b.box((CX + 0.04, 7.16, 0.0), (0.86, 0.16, 1.12), "brick", solid=False)
    b.box((CX + 0.04, 7.32, 0.0), (0.80, 0.16, 1.06), "stone_light", solid=False)
    b.frustum(CX + 0.04, 0.0, 7.38, 7.54, 0.20, 0.17, "brick", n=8, solid=False)

    # --- EAST DRIVE-THROUGH LORRY WEIGHBRIDGE & HIGH CLEAR-SPAN CANOPY ---
    # Flush heavy ribbed steel-and-oak weighbridge deck: X in [+0.45, +4.65] (4.20 m), Z in [-4.60, +4.60] (9.20 m)
    WX0, WX1 = 0.45, 4.65
    WZ0, WZ1 = -4.60, 4.60
    WMX = 0.5 * (WX0 + WX1)  # +2.55 m
    # Concrete scale-pit perimeter frame
    b.box((WMX, 0.025, 0.0), (4.60, 0.05, 9.56), "stone_light", solid=True)
    # Recessed dark steel weigh deck with oak plank infill strips
    b.box((WMX, 0.045, 0.0), (4.20, 0.05, 9.20), "steel", solid=True)
    for ox in (1.15, 2.55, 3.95):
        b.box((ox, 0.062, 0.0), (0.86, 0.03, 8.92), "oak", solid=False)
    # Crosswise steel checker-plate ribs at ends & midspan
    for rz in (-4.40, -2.20, 0.0, 2.20, 4.40):
        b.box((WMX, 0.068, rz), (4.18, 0.03, 0.14), "steel_light", solid=False)
    # Low yellow safety guide curbs flanking weigh deck (visual only so wide vehicles roll cleanly)
    for kx in (WX0 - 0.12, WX1 + 0.12):
        b.box((kx, 0.10, 0.0), (0.14, 0.14, 9.00), "yellow", solid=False)

    # Sturdy yellow-and-black steel crash bollards guarding the office bay window & east canopy piers
    for bx, bz in ((-0.25, 3.65), (-0.25, -3.65), (5.55, 4.10), (5.55, -4.10)):
        b.frustum(bx, bz, 0.0, 1.08, 0.13, 0.12, "yellow", n=8, solid=True)
        b.frustum(bx, bz, 0.82, 0.96, 0.132, 0.128, "iron", n=8, solid=False)

    # High clear-span weigh canopy spanning from scale house (-1.20) to east piers (+6.25), Z in [-4.50, +4.50]
    # Horizontal underside clearance >= 4.80 m!
    CX0, CX1 = OX1 - 0.12, 6.25
    CZ0, CZ1 = -4.55, 4.55
    CAN_Y = 4.92
    # Three heavy dressed quarry-stone & timber piers along east edge (x = +6.10 m)
    PX_E = 6.10
    for pz in (-4.05, 0.0, 4.05):
        b.box((PX_E, 0.68, pz), (0.68, 1.36, 0.68), "stone", solid=True)
        b.box((PX_E, 1.40, pz), (0.76, 0.12, 0.76), "stone_light", solid=False)
        b.box((PX_E, 3.22, pz), (0.34, 3.56, 0.34), "timber", solid=True)
        # Heavy diagonal knee braces up into canopy trusses
        b.beam((PX_E, 4.05, pz), (PX_E - 0.92, CAN_Y, pz), 0.14, 0.16, "timber", solid=False)
    # Two west-side timber wall-posts rising neatly beside scale-house east corners (x = -1.16) to carry high canopy beam!
    for pz in (-4.05, 4.05):
        b.box((-1.16, 0.68, pz), (0.52, 1.36, 0.52), "stone", solid=True)
        b.box((-1.16, 3.22, pz), (0.28, 3.56, 0.28), "timber", solid=True)
        b.beam((-1.16, 4.05, pz), (-0.28, CAN_Y, pz), 0.14, 0.16, "timber", solid=False)

    # Longitudinal canopy girders along west (-1.16) & east (+6.10) + three crosswise steel-tied king-post roof trusses!
    b.box((PX_E, CAN_Y + 0.10, 0.0), (0.32, 0.28, CZ1 - CZ0), "timber", solid=False)
    b.box((-1.16, CAN_Y + 0.10, 0.0), (0.30, 0.28, CZ1 - CZ0), "timber", solid=False)
    CAN_RIDGE = 6.32
    CAN_MID_X = 0.5 * (-1.16 + PX_E)  # +2.47 m
    for tz in (-4.05, 0.0, 4.05):
        # Tie beam strictly at y = 4.92..5.14 m (>= 4.80 m clear!)
        b.box((CAN_MID_X, CAN_Y + 0.10, tz), (PX_E - (-1.16) + 0.20, 0.22, 0.22), "timber", solid=True)
        # King post & struts
        b.box((CAN_MID_X, CAN_Y + 0.72, tz), (0.18, 1.18, 0.18), "timber", solid=False)
        b.beam((CAN_MID_X, CAN_Y + 0.22, tz), (CAN_MID_X - 1.50, CAN_Y + 0.72, tz), 0.12, 0.12, "timber", solid=False)
        b.beam((CAN_MID_X, CAN_Y + 0.22, tz), (CAN_MID_X + 1.50, CAN_Y + 0.72, tz), 0.12, 0.12, "timber", solid=False)

    # Split Welsh-slate gable canopy roof over weighbridge (N-S ridge at x = +2.47 m, z = -4.85..+4.85)
    c_slope = (CAN_RIDGE - (CAN_Y + 0.16)) / (PX_E - CAN_MID_X)
    c_drop = c_slope * 0.52
    b.roof_slope_x(CZ0 - 0.35, CZ1 + 0.35, -1.68, CAN_Y + 0.26 - c_drop, CAN_MID_X, CAN_RIDGE + 0.14, 0.18, "slate", solid=True)
    b.roof_slope_x(CZ0 - 0.35, CZ1 + 0.35, CAN_MID_X, CAN_RIDGE + 0.14, PX_E + 0.52, CAN_Y + 0.26 - c_drop, 0.18, "slate", solid=True)
    b.box((CAN_MID_X, CAN_RIDGE + 0.14, 0.0), (0.24, 0.16, CZ1 - CZ0 + 0.78), "slate_ridge", solid=False)
    # Crisp dark-green wooden gable pediments closing +Z and -Z canopy gables above tie beam!
    b.gable_z(-1.26, PX_E + 0.10, CZ1 - 0.12, 0.20, CAN_Y + 0.16, CAN_RIDGE + 0.04, "green", solid=False)
    b.gable_z(-1.26, PX_E + 0.10, CZ0 + 0.12, 0.20, CAN_Y + 0.16, CAN_RIDGE + 0.04, "green", solid=False)

    # Wide blank green-framed canopy fascia signboard (`sign_panel`, 4.10 x 0.44 m) seated cleanly on +Z canopy fascia clear below roof slopes!
    b.box((CAN_MID_X, CAN_Y + 0.22, CZ1 + 0.36), (4.26, 0.56, 0.10), "green_dark", solid=False)
    b.box((CAN_MID_X, CAN_Y + 0.22, CZ1 + 0.415), (4.10, 0.42, 0.04), "sign_panel", solid=False)

    # Overhead scale-ready traffic signal lamp box mounted on front-east canopy corner (clear of drive lane!)
    b.box((5.42, CAN_Y - 0.24, CZ1 - 0.12), (0.34, 0.64, 0.24), "iron", solid=False)
    b.box((5.42, CAN_Y - 0.10, CZ1 + 0.01), (0.18, 0.18, 0.05), "signal_red", solid=False)
    b.box((5.42, CAN_Y - 0.38, CZ1 + 0.01), (0.18, 0.18, 0.05), "signal_green", solid=False)

    # --- WALKABLE SCALE-HOUSE INTERIOR ---
    # Timber ticket & weighing desk along east bay window (x = -2.25..-1.40, z = -1.65..+1.65)
    b.box((-1.82, 0.84, 0.0), (0.86, 0.10, 3.25), "oak", solid=True)
    b.box((-2.20, 0.42, 0.0), (0.10, 0.80, 3.15), "timber", solid=False)
    # Antique brass-and-iron steelyard balance beam & tall circular weigh dial stand behind counter
    b.box((-1.92, 0.72, -1.10), (0.34, 1.38, 0.34), "iron", solid=True)
    b.frustum(-1.92, -1.10, 1.42, 1.78, 0.28, 0.28, "brass", n=10, solid=False)
    b.box((-1.92, 1.02, -0.35), (0.10, 0.10, 1.25), "brass", solid=False)
    # Cast-iron coal stove against west chimney wall (-6.00, z = 0.0)
    b.frustum(-5.98, 0.0, 0.06, 0.98, 0.30, 0.26, "iron", n=8, solid=True)
    b.frustum(-5.98, 0.0, 0.98, 2.35, 0.09, 0.09, "iron", n=8, solid=False)
    # Warm hanging shop lamp inside office + twin underside canopy floodlamps
    b.box((-3.85, 3.25, 0.0), (0.04, 0.80, 0.04), "iron", solid=False)
    b.box((-3.85, 2.82, 0.0), (0.20, 0.20, 0.20), "lamp", solid=False)
    for lz in (-2.00, 2.00):
        b.box((CAN_MID_X, CAN_Y - 0.06, lz), (0.32, 0.10, 0.32), "lamp", solid=False)

    notes = (
        "1879 Stanehollow Quarry Weighbridge & Scale House: coursed grey quarry-limestone "
        "scale office with dressed corner quoins, split Welsh-slate gable roof, west brick "
        "stove chimney (7.54 m), and projecting glazed clerk's bay window; attached east "
        "drive-through lorry weighbridge with flush 4.2 x 9.2 m steel-and-oak scale deck, "
        "4.8 m clear-span timber & Welsh-slate canopy on stone piers, overhead red/green "
        "scale-ready signal lamp, walkable scale office with brass steelyard stand, and "
        "blank green-framed fascia & quarry-rate signboards."
    )
    record = oc.export(b.name, [b.seen, b.solid], notes=notes)

    col = bpy.data.objects.get("solid-colonly")
    if col is not None:
        col.hide_render = True
        col.hide_viewport = True
    oc.preview(b.name, record["size_m"])


if __name__ == "__main__":
    build()
