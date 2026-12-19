"""Stanehollow 1954 Quarry Stone Crusher & Screening Tower (`stanehollow_crusher_house`).

Standing List Round 17 — Stanehollow building (canonical lore `city.md:667`):
- Heavy poured-concrete drive-through aggregate bunker base with TWO unobstructed
  3.90 x 4.45 m truck loading lanes beneath tapered steel clamshell hopper chutes
  and guarded by yellow-and-black steel crash bollards.
- Towering two-tier corrugated galvanized-steel & dark-iron crusher & screening tower
  (13.45 m peak) with exterior steel safety catwalks, twin rear dust-cyclone collectors,
  and flashing amber top warning beacon.
- West grounded rock dump hopper filled with limestone rubble feeding an inclined steel
  truss conveyor gallery on grounded steel A-frame bents up into the crusher penthouse.
- East walkable coursed quarry-stone operator control cabin with viewing window, lever
  console, and blank yellow-and-black safety & aggregate grade signboards (`sign_panel`).
"""

import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))

import bpy
import oc_build as oc
from oc_game import Build

NAME = "stanehollow_crusher_house"

COLOURS = {
    "apron": "#595957",
    "concrete": "#91918c",
    "concrete_dark": "#6b6b67",
    "stone": "#7d7f7b",
    "stone_dark": "#575956",
    "limestone": "#b8b7ad",
    "galv": "#969ea6",
    "galv_dark": "#6d757d",
    "rust": "#754732",
    "steel": "#343a40",
    "iron": "#1f2226",
    "yellow": "#dea81f",
    "green": "#214732",
    "glass": "#3b5263",
    "belt": "#242629",
    "beacon": "#f59c1a",
    "lamp": "#ffefc2",
    "sign_panel": "#f0eadc",
}


class CrusherBuild(Build):
    def __init__(self, name, mats):
        super().__init__(name)
        self._mats = mats
        self.first = mats["concrete"]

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


def _dust_cyclone(b, cx, cz, y_bot=5.30):
    """Industrial steel dust-cyclone collector funnel mounted cleanly on rear wall."""
    b.frustum(cx, cz, y_bot, y_bot + 1.55, 0.22, 0.72, "galv_dark", n=8, solid=False)
    b.frustum(cx, cz, y_bot + 1.55, y_bot + 3.05, 0.72, 0.72, "galv", n=8, solid=False)
    b.frustum(cx, cz, y_bot + 3.05, y_bot + 3.65, 0.32, 0.32, "steel", n=8, solid=False)
    # Wall mounting brackets + intake duct into screen tower
    b.box((cx, y_bot + 2.35, cz + 0.65), (0.62, 0.56, 0.90), "steel", solid=False)
    b.box((cx, y_bot + 1.00, cz + 0.45), (0.14, 0.14, 0.75), "iron", solid=False)


def build():
    oc.reset()
    shiny = ("glass", "galv", "steel", "lamp", "beacon")
    mats = {k: oc.mat(k, v, rough=0.34 if k in shiny else 0.90) for k, v in COLOURS.items()}
    for role, col, strength in (
        ("glass", (0.42, 0.56, 0.66, 1.0), 0.14),
        ("lamp", (1.00, 0.92, 0.68, 1.0), 2.00),
        ("beacon", (1.00, 0.62, 0.08, 1.0), 2.60),
    ):
        bsdf = mats[role].node_tree.nodes.get("Principled BSDF")
        for inp in ("Emission Color", "Emission"):
            if inp in bsdf.inputs:
                bsdf.inputs[inp].default_value = col
                break
        if "Emission Strength" in bsdf.inputs:
            bsdf.inputs["Emission Strength"].default_value = strength

    b = CrusherBuild(NAME, mats)

    # Coordinates:
    # Concrete drive-through bunker piers: X at -4.85, 0.0, +4.85 -> TWO clear 4.00 m wide truck bays (-4.45..-0.45 & +0.45..+4.45), Z in [-3.40, +3.40]
    # Clear headroom under clamshell hopper funnels >= 4.45 m!
    # West primary rock hopper & inclined steel conveyor: X in [-8.70, -3.20]
    # East stone operator control cabin: X in [+5.45, +8.45], Z in [-2.20, +2.20]
    b.box((0.0, -0.06, 0.0), (17.80, 0.16, 10.20), "apron", solid=True)

    # --- CONCRETE DRIVE-THROUGH AGGREGATE BUNKER BASE ---
    PIER_H = 5.10
    for px in (-4.85, 0.0, 4.85):
        b.box((px, PIER_H * 0.5, 0.0), (0.82, PIER_H, 6.80), "concrete", solid=True)
        b.box((px, 0.42, 0.0), (0.94, 0.84, 6.96), "concrete_dark", solid=False)
        # Yellow-and-black steel crash bollards guarding front (+Z) & rear (-Z) ends of each pier!
        for bz in (-3.85, 3.85):
            b.frustum(px, bz, 0.0, 1.12, 0.15, 0.14, "yellow", n=8, solid=True)
            b.frustum(px, bz, 0.84, 0.98, 0.155, 0.15, "iron", n=8, solid=False)

    # Heavy concrete & steel transfer deck slab spanning all three piers at y = 5.10..5.55 m
    b.box((0.0, 5.32, 0.0), (10.70, 0.48, 7.10), "concrete_dark", solid=True)
    # Tapered steel aggregate discharge hoppers & clamshell gates centered over BOTH drive lanes (bottom at y = 4.48 m!)
    for hx in (-2.42, 2.42):
        b.frustum(hx, 0.0, 4.54, 5.18, 0.58, 1.55, "steel", n=4, phase=math.pi / 4.0, solid=False)
        b.box((hx, 4.48, 0.0), (0.88, 0.14, 0.88), "rust", solid=False)
        # Overhead warm bay floodlight inside each drive-through lane
        b.box((hx, 4.98, 2.60), (0.34, 0.10, 0.34), "lamp", solid=False)
        b.box((hx, 4.98, -2.60), (0.34, 0.10, 0.34), "lamp", solid=False)

    # Wide blank yellow-and-black framed overhead bunker fascia signboard (`sign_panel`, 5.20 x 0.60 m) on +Z!
    b.box((0.0, 5.42, 3.62), (5.44, 0.76, 0.10), "yellow", solid=False)
    b.box((0.0, 5.42, 3.66), (5.30, 0.64, 0.04), "iron", solid=False)
    b.box((0.0, 5.42, 3.685), (5.16, 0.52, 0.04), "sign_panel", solid=False)

    # --- TWO-TIER GALVANIZED STEEL CRUSHER & VIBRATING-SCREEN TOWER (y = 5.55..13.45 m) ---
    # Lower storage bin tier: X in [-4.85, +4.85], Z in [-3.10, +3.10], y = 5.55..9.35 m
    b.box((0.0, 7.45, 0.0), (9.70, 3.80, 6.20), "galv", solid=True)
    # Horizontal steel structural stiffener girts around storage bin
    for gy in (6.45, 7.45, 8.45, 9.25):
        b.box((0.0, gy, 0.0), (9.86, 0.12, 6.36), "steel", solid=False)
    # Corrugated weathered-rust accent panel strips on front/rear bins
    for rx in (-3.20, 0.0, 3.20):
        b.box((rx, 7.45, 3.12), (1.35, 3.45, 0.05), "galv_dark", solid=False)
        b.box((rx, 7.45, -3.12), (1.35, 3.45, 0.05), "galv_dark", solid=False)

    # Upper jaw-crusher & vibrating screen penthouse: X in [-3.50, +3.50], Z in [-2.65, +2.65], y = 9.35..12.35 m
    b.box((0.0, 10.85, 0.0), (7.00, 3.00, 5.30), "galv_dark", solid=True)
    # Upper screen-house industrial windows on +Z and -Z (proud non-coplanar glass!)
    for cz, sgn in ((2.65, 1.0), (-2.65, -1.0)):
        for wx in (-1.85, 1.85):
            b.box((wx, 11.10, cz + sgn * 0.03), (1.56, 1.12, 0.08), "iron", solid=False)
            b.box((wx, 11.10, cz + sgn * 0.068), (1.40, 0.96, 0.04), "glass", solid=False)
            b.box((wx, 11.10, cz + sgn * 0.086), (0.05, 0.96, 0.04), "steel", solid=False)
    # Upper gable ends & split corrugated gable roof (E-W ridge along X, peak 13.45 m!)
    b.gable_x(-3.36, 0.28, -2.65, 2.65, 12.35, 13.45, "galv_dark", solid=True)
    b.gable_x( 3.36, 0.28, -2.65, 2.65, 12.35, 13.45, "galv_dark", solid=True)
    b.roof_slope_z(-3.85, 3.85, 0.0, 13.52, 2.95, 12.28, 0.14, "steel", solid=True)
    b.roof_slope_z(-3.85, 3.85, -2.95, 12.28, 0.0, 13.52, 0.14, "steel", solid=True)
    # Top amber quarry warning beacon mast at ridge center
    b.box((0.0, 13.72, 0.0), (0.08, 0.44, 0.08), "iron", solid=False)
    b.box((0.0, 13.98, 0.0), (0.22, 0.22, 0.22), "beacon", solid=False)

    # Exterior wrap-around steel inspection catwalk at y = 9.35 m around upper penthouse + safety handrails!
    b.box((0.0, 9.35, 3.65), (9.80, 0.12, 1.10), "steel", solid=False)
    b.box((0.0, 10.35, 4.16), (9.80, 0.06, 0.06), "yellow", solid=False)
    b.box((0.0, 9.85, 4.16), (9.80, 0.05, 0.05), "yellow", solid=False)
    for rx in (-4.82, -2.41, 0.0, 2.41, 4.82):
        b.box((rx, 9.86, 4.16), (0.06, 1.04, 0.06), "yellow", solid=False)
    # Exterior vertical steel safety cage ladder climbing east bunker face from cabin roof to catwalk
    for lz in (2.35, 2.85):
        b.box((5.02, 7.20, lz), (0.06, 4.40, 0.06), "iron", solid=False)
    for ly in range(11):
        b.box((5.02, 5.20 + ly * 0.40, 2.60), (0.05, 0.05, 0.50), "yellow", solid=False)

    # Twin rear industrial steel dust-cyclone collectors mounted cleanly on -Z wall!
    _dust_cyclone(b, -2.25, -3.95, y_bot=5.65)
    _dust_cyclone(b,  2.25, -3.95, y_bot=5.65)

    # --- WEST PRIMARY ROCK DUMP HOPPER & INCLINED STEEL FEED CONVEYOR (-8.70..-3.40 X) ---
    # Grounded concrete & steel primary dump hopper at X in [-8.65, -6.55], Z in [-1.60, +1.60]
    b.box((-7.60, 1.05, 0.0), (2.10, 2.10, 3.10), "concrete", solid=True)
    b.frustum(-7.60, 0.0, 2.10, 3.30, 1.15, 1.55, "rust", n=4, phase=math.pi / 4.0, solid=True)
    # Faceted pale quarry-limestone rubble chunks piled in top of hopper!
    b.box((-7.60, 3.22, 0.0), (1.75, 0.42, 1.75), "limestone", solid=False)
    b.box((-7.85, 3.50, -0.25), (0.72, 0.46, 0.68), "stone", solid=False)
    b.box((-7.25, 3.48, 0.30), (0.68, 0.42, 0.74), "limestone", solid=False)
    # Inclined steel conveyor gallery climbing from hopper (-7.10, y=2.60) straight into crusher house (-3.40, y=10.60)
    # Wait: let's keep slope realistic ~35 deg from (-7.40, y=2.85) to (-3.30, y=9.95)!
    A_PT = (-7.40, 2.90, 0.0)
    B_PT = (-3.25, 10.15, 0.0)
    for dz in (-0.58, 0.58):
        b.beam((A_PT[0], A_PT[1], dz), (B_PT[0], B_PT[1], dz), 0.14, 0.24, "steel", solid=False)
        b.beam((A_PT[0], A_PT[1] + 0.72, dz), (B_PT[0], B_PT[1] + 0.72, dz), 0.10, 0.12, "steel", solid=False)
    # Conveyor belt deck & curved galvanized weather hood along inclined gallery
    b.beam((A_PT[0], A_PT[1] + 0.16, 0.0), (B_PT[0], B_PT[1] + 0.16, 0.0), 1.04, 0.16, "belt", solid=True)
    b.beam((A_PT[0], A_PT[1] + 0.88, 0.0), (B_PT[0], B_PT[1] + 0.88, 0.0), 1.24, 0.22, "galv", solid=False)
    # Grounded steel A-frame trestle bent supporting conveyor mid-span at x = -5.85 m!
    TX = -5.85
    TY = 2.90 + (10.15 - 2.90) * ((TX - (-7.40)) / (-3.25 - (-7.40)))  # ~5.61 m
    for dz in (-0.64, 0.64):
        b.box((TX, 0.24, dz * 1.35), (0.42, 0.48, 0.42), "concrete_dark", solid=True)
        b.beam((TX, 0.42, dz * 1.35), (TX, TY, dz), 0.14, 0.14, "steel", solid=True)
    b.box((TX, TY * 0.5, 0.0), (0.12, 0.14, 1.50), "steel", solid=False)

    # --- EAST WALKABLE QUARRY-STONE OPERATOR CONTROL CABIN (+5.45..+8.45 X, -2.20..+2.20 Z) ---
    CX0, CX1 = 5.45, 8.45
    CZ0, CZ1 = -2.20, 2.20
    CWT = 0.28
    CH_W, CH_E = 3.65, 3.05
    b.box((0.5 * (CX0 + CX1), 0.02, 0.0), (CX1 - CX0 - 0.12, 0.06, CZ1 - CZ0 - 0.12), "concrete", solid=True)
    # Front wall (+Z = +2.20) with open cabin door x in [+5.90, +7.05] (1.15 m wide, y = 0.04..2.18)
    b.box((5.68, 1.45, CZ1 - CWT * 0.5), (0.46, 2.90, CWT), "stone", solid=True)
    b.box((7.75, 1.45, CZ1 - CWT * 0.5), (1.40, 2.90, CWT), "stone", solid=True)
    b.box((6.48, 2.54, CZ1 - CWT * 0.5), (1.15, 0.72, CWT), "stone", solid=True)
    # Rear wall (-Z = -2.20) & East wall (+X = +8.45) & West wall (+X = +5.45)
    b.box((0.5 * (CX0 + CX1), 1.45, CZ0 + CWT * 0.5), (CX1 - CX0, 2.90, CWT), "stone", solid=True)
    b.box((CX1 - CWT * 0.5, 1.46, 0.0), (CWT, 2.92, CZ1 - CZ0), "stone", solid=True)
    b.box((CX0 + CWT * 0.5, 1.72, 0.0), (CWT, 3.44, CZ1 - CZ0), "stone", solid=True)
    # Sloped corrugated tin roof on operator cabin (sloping east cleanly over walls!)
    b.roof_slope_x(CZ0 - 0.24, CZ1 + 0.24, CX0 - 0.14, CH_W, CX1 + 0.30, CH_E, 0.14, "galv_dark", solid=True)
    # Seal upper triangular cabin walls strictly flush under the sloped roof underside (zero poke-through!)
    c_slope = (CH_W - CH_E) / ((CX1 + 0.30) - (CX0 - 0.14))
    y_cab_w = CH_W - 0.15 - c_slope * 0.14
    y_cab_e = CH_W - 0.15 - c_slope * (CX1 - CX0 + 0.14)
    for cz_a, cz_b in ((CZ0, CZ0 + CWT), (CZ1 - CWT, CZ1)):
        verts_c = [
            (CX0, -cz_a, 2.86), (CX1, -cz_a, 2.86), (CX1, -cz_b, 2.86), (CX0, -cz_b, 2.86),
            (CX0, -cz_a, y_cab_w), (CX1, -cz_a, y_cab_e), (CX1, -cz_b, y_cab_e), (CX0, -cz_b, y_cab_w),
        ]
        faces_c = [
            (0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1),
            (2, 6, 7, 3), (3, 7, 4, 0), (1, 5, 6, 2),
        ]
        b._put(b.seen, verts_c, faces_c, b._m("stone"))
    # Operator viewing window on West cabin wall (+5.45) facing loading chutes & East window
    for wx_f, sgn in ((CX0, -1.0), (CX1, 1.0)):
        b.box((wx_f + sgn * 0.03, 1.75, 0.0), (0.08, 1.15, 1.95), "iron", solid=False)
        b.box((wx_f + sgn * 0.068, 1.75, 0.0), (0.04, 0.99, 1.79), "glass", solid=False)
    # Blank safety & stone-grade signboard (`sign_panel`, 1.16 x 0.78 m) on east side of cabin +Z front wall!
    b.box((7.76, 1.75, CZ1 + 0.05), (1.26, 0.88, 0.08), "yellow", solid=False)
    b.box((7.76, 1.75, CZ1 + 0.095), (1.14, 0.76, 0.04), "sign_panel", solid=False)
    # Interior steel chute-lever operator console & cabin lamp
    b.box((6.15, 0.55, -0.20), (0.76, 1.02, 1.85), "steel", solid=True)
    for lz in (-0.55, -0.15, 0.25):
        b.box((6.15, 1.24, lz), (0.06, 0.38, 0.06), "yellow", solid=False)
    b.box((7.00, 2.72, 0.0), (0.20, 0.20, 0.20), "lamp", solid=False)

    notes = (
        "1954 Stanehollow Quarry Stone Crusher & Screening Tower (canonical lore `city.md:667`): "
        "heavy poured-concrete drive-through aggregate bunker with two clear 4.0 x 4.45 m truck "
        "loading lanes beneath steel clamshell chutes & crash bollards, two-tier corrugated "
        "galvanized-steel screening & jaw-crusher tower (13.98 m beacon) with exterior catwalk "
        "and twin rear dust cyclones, west limestone dump hopper & inclined truss feed conveyor, "
        "walkable east quarry-stone operator control cabin, and blank yellow-framed signboards."
    )
    record = oc.export(b.name, [b.seen, b.solid], notes=notes)

    col = bpy.data.objects.get("solid-colonly")
    if col is not None:
        col.hide_render = True
        col.hide_viewport = True
    oc.preview(b.name, record["size_m"])


if __name__ == "__main__":
    build()
