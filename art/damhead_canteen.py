"""Damhead 1909 The Camp Canteen & Summer Dance Hall (`damhead_canteen`).

Standing List Round 17 — Damhead building (canonical lore `city.md:629-635`):
- 16.0 x 7.6 m weathered-cream & forest-green board-and-batten timber hall on 0.54 m
  fieldstone piers with split ribbed verdigris-tin gable roof, full-length raised
  glazed ridge ventilator monitor (7.75 m), and stepped west brick kitchen chimney.
- Deep 2.6 m shaded front timber veranda (+Z) strung with warm glowing festoon globe
  lights, broad 3-step front stairs, west 1:12 step-free timber access ramp, outdoor
  canteen tables, and blank forest-green framed veranda & Saturday-dance signboards.
- Wide straight walk-through +Z/-Z doors onto a walkable honey-pine dance floor housing
  a west oak mess/refreshment counter, raised east timber bandstand with upright piano
  and drum riser, exposed roof trusses, and warm tin-shaded hanging dance lamps.
"""

import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))

import bpy
import oc_build as oc
from oc_game import Build

NAME = "damhead_canteen"

COLOURS = {
    "apron": "#736f65",
    "stone": "#7d7a72",
    "stone_dark": "#595750",
    "cream": "#ede6d5",
    "cream_batten": "#d4ccb8",
    "green": "#1e4730",
    "green_dark": "#132e1f",
    "tin": "#4a786b",
    "tin_dark": "#365c52",
    "brick": "#8c3d2d",
    "pine": "#c49658",
    "deck": "#876946",
    "oak": "#6e4c2c",
    "timber": "#42301f",
    "piano": "#261d17",
    "ivory": "#f5f2e6",
    "iron": "#212428",
    "glass": "#3b5769",
    "lamp": "#ffefc0",
    "festoon": "#ffe28a",
    "sign_panel": "#f2ede0",
}


class CanteenBuild(Build):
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

    def sloped_ramp_z(self, x0, x1, z_lo, y_lo, z_hi, y_hi, mat, solid=True):
        m = self._m(mat)
        za, ya, zb, yb = (z_lo, y_lo, z_hi, y_hi) if z_lo < z_hi else (z_hi, y_hi, z_lo, y_lo)
        verts = [
            (x0, -za, 0.0), (x1, -za, 0.0), (x1, -zb, 0.0), (x0, -zb, 0.0),
            (x0, -za, ya),  (x1, -za, ya),  (x1, -zb, yb),  (x0, -zb, yb),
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


def _win_z(b, cx, cy, z_face, sign_out=1.0, w=1.45, h=1.55):
    out = z_face + sign_out * 0.03
    b.box((cx, cy, out), (w, h, 0.08), "green", solid=False)
    b.box((cx, cy, out + sign_out * 0.036), (w - 0.14, h - 0.14, 0.04), "glass", solid=False)
    b.box((cx, cy, out + sign_out * 0.054), (0.05, h - 0.10, 0.04), "cream", solid=False)
    b.box((cx, cy, out + sign_out * 0.054), (w - 0.10, 0.05, 0.04), "cream", solid=False)
    b.box((cx, cy - 0.5 * h - 0.05, out + sign_out * 0.04), (w + 0.16, 0.10, 0.14), "timber", solid=False)


def _win_x(b, x_face, cy, cz, sign_out=1.0, w=1.45, h=1.55):
    out = x_face + sign_out * 0.03
    b.box((out, cy, cz), (0.08, h, w), "green", solid=False)
    b.box((out + sign_out * 0.036, cy, cz), (0.04, h - 0.14, w - 0.14), "glass", solid=False)
    b.box((out + sign_out * 0.054, cy, cz), (0.04, h - 0.10, 0.05), "cream", solid=False)
    b.box((out + sign_out * 0.054, cy, cz), (0.04, 0.05, w - 0.10), "cream", solid=False)
    b.box((out + sign_out * 0.04, cy - 0.5 * h - 0.05, cz), (0.14, 0.10, w + 0.16), "timber", solid=False)


def _railing_x(b, x0, x1, cz, y0):
    if x1 - x0 < 0.25:
        return
    xm = 0.5 * (x0 + x1)
    w = x1 - x0
    b.box((xm, y0 + 0.14, cz), (w, 0.08, 0.09), "green", solid=True)
    b.box((xm, y0 + 0.92, cz), (w, 0.10, 0.12), "green", solid=True)
    cnt = max(2, int(w / 0.38))
    for i in range(cnt):
        bx = x0 + (i + 0.5) * (w / cnt)
        b.box((bx, y0 + 0.53, cz), (0.055, 0.72, 0.055), "cream", solid=False)


def _cafe_table(b, cx, cz, y0):
    b.box((cx, y0 + 0.74, cz), (1.08, 0.07, 1.08), "oak", solid=True)
    b.box((cx, y0 + 0.37, cz), (0.16, 0.70, 0.16), "timber", solid=False)
    b.box((cx, y0 + 0.06, cz), (0.64, 0.08, 0.64), "timber", solid=False)


def build():
    oc.reset()
    shiny = ("glass", "tin", "iron", "lamp", "festoon")
    mats = {k: oc.mat(k, v, rough=0.32 if k in shiny else 0.90) for k, v in COLOURS.items()}
    for role, col, strength in (
        ("glass", (0.44, 0.60, 0.72, 1.0), 0.14),
        ("lamp", (1.00, 0.92, 0.68, 1.0), 2.00),
        ("festoon", (1.00, 0.86, 0.48, 1.0), 2.50),
    ):
        bsdf = mats[role].node_tree.nodes.get("Principled BSDF")
        for inp in ("Emission Color", "Emission"):
            if inp in bsdf.inputs:
                bsdf.inputs[inp].default_value = col
                break
        if "Emission Strength" in bsdf.inputs:
            bsdf.inputs["Emission Strength"].default_value = strength

    b = CanteenBuild(NAME, mats)

    # Coordinates:
    # Main hall: X in [-8.00, +8.00] (16.0 m), Z in [-4.10, +3.50] (7.6 m), deck top y = 0.54 m, eave y = 4.25 m, ridge y = 6.45 m
    # Front veranda: X in [-8.00, +8.00], Z in [+3.50, +6.10] (2.60 m deep)
    # West 1:12 timber ramp: X in [-9.45, -8.00], climbing from Z = -2.40 (y=0.02) to Z = +4.08 (y=0.54) + top landing Z = +4.08..+5.90
    HX0, HX1 = -8.00, 8.00
    HZ0, HZ1 = -4.10, 3.50
    VZ1 = 6.10
    DECK_Y = 0.54
    WT = 0.28
    EAVE_Y = 4.25
    RIDGE_Y = 6.45
    HMZ = 0.5 * (HZ0 + HZ1)  # -0.30 m

    # Ground gravel/camp apron
    b.box((-0.55, -0.06, 0.95), (19.60, 0.16, 13.50), "apron", solid=True)

    # Fieldstone foundation piers & dark-timber under-skirt beneath raised 0.54 m hall + veranda
    b.box((0.0, DECK_Y * 0.5 - 0.04, 1.00), (15.85, DECK_Y - 0.08, 10.05), "stone_dark", solid=True)
    for px in (-7.85, -5.20, -2.60, 0.0, 2.60, 5.20, 7.85):
        for pz in (HZ0 + 0.20, HZ1, VZ1 - 0.18):
            b.box((px, DECK_Y * 0.5, pz), (0.48, DECK_Y, 0.48), "stone", solid=True)

    # Timber veranda deck & honey-pine dance floor inside hall
    b.box((0.0, DECK_Y - 0.04, 1.00), (16.06, 0.10, 10.22), "deck", solid=True)
    b.box((0.0, DECK_Y + 0.025, HMZ), (HX1 - HX0 - 0.20, 0.05, HZ1 - HZ0 - 0.20), "pine", solid=False)

    # --- FRONT BROAD 3-STEP VERANDA STAIRS (+Z) & REAR 3-STEP STAIRS (-Z) ---
    # Front stairs centered x in [-2.00, +2.00] (4.00 m wide)
    for i in range(3):
        sh = (3 - i) * 0.18
        zc = VZ1 + i * 0.36 + 0.18
        b.box((0.0, sh * 0.5, zc), (4.00, sh, 0.38), "deck", solid=True)
    for sx in (-2.08, 2.08):
        b.box((sx, DECK_Y + 0.45, VZ1 + 0.06), (0.10, 0.90, 0.10), "green", solid=False)
        b.box((sx, 0.18 + 0.45, VZ1 + 1.02), (0.10, 0.90, 0.10), "green", solid=False)
        b.beam((sx, DECK_Y + 0.88, VZ1 + 0.06), (sx, 0.18 + 0.88, VZ1 + 1.02), 0.08, 0.08, "green", solid=False)

    # Rear stairs centered x in [-1.10, +1.10] (2.20 m wide)
    for i in range(3):
        sh = (3 - i) * 0.18
        zc = HZ0 - i * 0.36 - 0.18
        b.box((0.0, sh * 0.5, zc), (2.20, sh, 0.38), "deck", solid=True)
    for sx in (-1.16, 1.16):
        b.box((sx, DECK_Y + 0.45, HZ0 - 0.06), (0.09, 0.90, 0.09), "green", solid=False)
        b.box((sx, 0.18 + 0.45, HZ0 - 1.02), (0.09, 0.90, 0.09), "green", solid=False)
        b.beam((sx, DECK_Y + 0.88, HZ0 - 0.06), (sx, 0.18 + 0.88, HZ0 - 1.02), 0.07, 0.07, "green", solid=False)

    # --- STEP-FREE WEST 1:12 TIMBER ACCESS RAMP (-X = -9.45..-8.00) ---
    RX0, RX1 = -9.45, HX0
    # Top landing at Z in [+4.15, +5.95] flush with veranda deck!
    b.box((0.5 * (RX0 + RX1), DECK_Y * 0.5, 5.05), (RX1 - RX0, DECK_Y, 1.80), "deck", solid=True)
    # 1:12 slope from Z = -2.33 (y=0.02) up to Z = +4.15 (y=0.54) -> run 6.48 m!
    b.sloped_ramp_z(RX0, RX1, -2.33, 0.02, 4.15, DECK_Y, "deck", solid=True)
    # Outer west ramp guardrail & south landing rail
    rx = RX0 + 0.08
    for pz, pyg in ((-2.25, 0.02), (0.95, 0.28), (4.15, DECK_Y), (5.88, DECK_Y)):
        b.box((rx, pyg + 0.46, pz), (0.08, 0.92, 0.08), "green", solid=False)
    b.beam((rx, 0.02 + 0.88, -2.25), (rx, DECK_Y + 0.88, 4.15), 0.07, 0.07, "green", solid=False)
    b.beam((rx, DECK_Y + 0.88, 4.15), (rx, DECK_Y + 0.88, 5.88), 0.07, 0.07, "green", solid=False)
    b.beam((rx, DECK_Y + 0.88, 5.88), (RX1 - 0.08, DECK_Y + 0.88, 5.88), 0.07, 0.07, "green", solid=False)

    # --- MAIN HALL WALLS ---
    # Front wall (+Z = +3.50) with wide open double dance-hall doors x in [-1.35, +1.35] (2.70 m wide, y = DECK_Y..DECK_Y+2.55)
    FD0, FD1 = -1.35, 1.35
    FDH = DECK_Y + 2.55
    for sx0, sx1 in ((HX0, FD0), (FD1, HX1)):
        b.box((0.5 * (sx0 + sx1), DECK_Y + (EAVE_Y - DECK_Y) * 0.5, HZ1 - WT * 0.5), (sx1 - sx0, EAVE_Y - DECK_Y, WT), "cream", solid=True)
    b.box((0.0, FDH + (EAVE_Y - FDH) * 0.5, HZ1 - WT * 0.5), (FD1 - FD0, EAVE_Y - FDH, WT), "cream", solid=True)
    b.box((0.0, FDH + 0.07, HZ1 + 0.03), (FD1 - FD0 + 0.30, 0.14, 0.12), "green", solid=False)
    # Swung-open forest-green double dance doors
    for sx in (FD0 - 0.68, FD1 + 0.68):
        b.box((sx, DECK_Y + 1.24, HZ1 + 0.06), (1.26, 2.46, 0.07), "green", solid=False)
        b.box((sx, DECK_Y + 1.24, HZ1 + 0.10), (1.04, 2.24, 0.03), "green_dark", solid=False)

    # Rear wall (-Z = -4.10) with open exit doors x in [-0.90, +0.90] (1.80 m wide, y = DECK_Y..DECK_Y+2.35)
    RD0, RD1 = -0.90, 0.90
    RDH = DECK_Y + 2.35
    for sx0, sx1 in ((HX0, RD0), (RD1, HX1)):
        b.box((0.5 * (sx0 + sx1), DECK_Y + (EAVE_Y - DECK_Y) * 0.5, HZ0 + WT * 0.5), (sx1 - sx0, EAVE_Y - DECK_Y, WT), "cream", solid=True)
    b.box((0.0, RDH + (EAVE_Y - RDH) * 0.5, HZ0 + WT * 0.5), (RD1 - RD0, EAVE_Y - RDH, WT), "cream", solid=True)
    b.box((0.0, RDH + 0.07, HZ0 - 0.03), (RD1 - RD0 + 0.28, 0.14, 0.12), "green", solid=False)

    # West (-8.00) & East (+8.00) hall walls
    for x_w, sgn in ((HX0, -1.0), (HX1, 1.0)):
        xc = x_w - sgn * (WT * 0.5)
        b.box((xc, DECK_Y + (EAVE_Y - DECK_Y) * 0.5, HMZ), (WT, EAVE_Y - DECK_Y, HZ1 - HZ0), "cream", solid=True)

    # Vertical board-and-batten ribs & forest-green corner trim boards
    for cx in (HX0 + 0.05, HX1 - 0.05):
        for cz in (HZ0 + 0.05, HZ1 - 0.05):
            b.box((cx, DECK_Y + (EAVE_Y - DECK_Y) * 0.5, cz), (0.16, EAVE_Y - DECK_Y, 0.16), "green", solid=False)

    # Windows (cleanly outboard of swung-open doors!)
    for wx in (-6.15, -3.70, 3.70, 6.15):
        _win_z(b, wx, DECK_Y + 1.88, HZ1, sign_out=1.0, w=1.42, h=1.55)
        _win_z(b, wx, DECK_Y + 1.88, HZ0, sign_out=-1.0, w=1.42, h=1.55)
    for x_w, sgn in ((HX0, -1.0), (HX1, 1.0)):
        for wz in (-2.15, 1.55):
            _win_x(b, x_w, DECK_Y + 1.88, wz, sign_out=sgn, w=1.40, h=1.55)

    # --- FRONT SHADED VERANDA, FESTOON STRING LIGHTS & OUTDOOR TABLES ---
    VP_Y1 = 3.56
    post_xs = (-7.82, -5.20, -2.35, 2.35, 5.20, 7.82)
    for px in post_xs:
        b.box((px, DECK_Y + (VP_Y1 - DECK_Y) * 0.5, VZ1 - 0.16), (0.18, VP_Y1 - DECK_Y, 0.18), "green", solid=True)
        # Diagonal timber brackets up to veranda beam
        b.beam((px, VP_Y1 - 0.52, VZ1 - 0.16), (px, VP_Y1 - 0.08, VZ1 - 0.62), 0.08, 0.08, "green", solid=False)
    # Veranda railings (open cleanly at central stairs -2.35..+2.35 and west ramp landing!)
    _railing_x(b, -7.68, -5.34, VZ1 - 0.16, DECK_Y)
    _railing_x(b, -5.06, -2.49, VZ1 - 0.16, DECK_Y)
    _railing_x(b,  2.49,  5.06, VZ1 - 0.16, DECK_Y)
    _railing_x(b,  5.34,  7.68, VZ1 - 0.16, DECK_Y)
    # East veranda end railing (west end left open onto ramp landing!)
    b.box((HX1 - 0.16, DECK_Y + 0.92, 4.78), (0.12, 0.10, 2.40), "green", solid=True)
    b.box((HX1 - 0.16, DECK_Y + 0.14, 4.78), (0.09, 0.08, 2.40), "green", solid=True)

    # Veranda header beam & glowing warm festoon globe string lights slung across front veranda!
    b.box((0.0, VP_Y1 + 0.08, VZ1 - 0.16), (16.10, 0.20, 0.20), "green", solid=False)
    b.box((0.0, VP_Y1 - 0.12, VZ1 - 0.04), (15.40, 0.04, 0.04), "iron", solid=False)
    for i in range(13):
        fx = -7.20 + i * 1.20
        b.box((fx, VP_Y1 - 0.24, VZ1 - 0.04), (0.14, 0.16, 0.14), "festoon", solid=False)

    # Shaded veranda tin roof slope (extending cleanly from main wall down over veranda!)
    b.roof_slope_z(HX0 - 0.36, HX1 + 0.36, HZ1 - 0.06, 4.18, VZ1 + 0.24, VP_Y1 + 0.08, 0.14, "tin", solid=True)

    # Blank forest-green framed veranda outer-eave fascia signboard (`sign_panel`, 5.20 x 0.56 m) proudly on outer eave!
    b.box((0.0, VP_Y1 + 0.24, VZ1 + 0.28), (5.42, 0.68, 0.09), "green_dark", solid=False)
    b.box((0.0, VP_Y1 + 0.24, VZ1 + 0.33), (5.20, 0.52, 0.04), "sign_panel", solid=False)

    # Three outdoor wooden canteen tables on the shaded front veranda
    for tx in (-6.45, -3.75, 5.25):
        _cafe_table(b, tx, 4.85, DECK_Y)

    # Freestanding timber Saturday-dance poster board (`sign_panel`) beside front-east stairs!
    KX, KZ = 3.85, VZ1 + 1.05
    for dx in (-0.74, 0.74):
        b.box((KX + dx, 0.98, KZ), (0.10, 1.96, 0.10), "green", solid=True)
    b.box((KX, 1.42, KZ), (1.52, 0.96, 0.10), "green", solid=True)
    b.box((KX, 1.42, KZ + 0.055), (1.36, 0.82, 0.04), "sign_panel", solid=False)
    b.box((KX, 1.95, KZ), (1.76, 0.10, 0.32), "tin", solid=False)

    # --- MAIN GABLE ENDS, SPLIT VERDIGRIS-TIN ROOF, GLAZED RIDGE MONITOR & WEST CHIMNEY ---
    b.gable_x(HX0 + WT * 0.5, WT, HZ0, HZ1, EAVE_Y, RIDGE_Y, "cream", solid=True)
    b.gable_x(HX1 - WT * 0.5, WT, HZ0, HZ1, EAVE_Y, RIDGE_Y, "cream", solid=True)
    slope = (RIDGE_Y - EAVE_Y) / (0.5 * (HZ1 - HZ0))
    b.roof_slope_z(HX0 - 0.44, HX1 + 0.44, HMZ, RIDGE_Y + 0.16, HZ1 + 0.40, EAVE_Y - slope * 0.40 + 0.16, 0.16, "tin", solid=True)
    b.roof_slope_z(HX0 - 0.44, HX1 + 0.44, HZ0 - 0.42, EAVE_Y - slope * 0.42 + 0.16, HMZ, RIDGE_Y + 0.16, 0.16, "tin", solid=True)

    # Full-length raised glazed timber ridge ventilator monitor (x = -5.80..+5.80, peak 7.75 m)
    b.box((0.0, 6.72, HMZ), (11.60, 1.15, 2.30), "green", solid=True)
    for mz, sgn in ((HMZ + 1.17, 1.0), (HMZ - 1.17, -1.0)):
        b.box((0.0, 6.92, mz), (11.00, 0.62, 0.05), "glass", solid=False)
        for mx in (-4.4, -2.2, 0.0, 2.2, 4.4):
            b.box((mx, 6.92, mz + sgn * 0.03), (0.09, 0.68, 0.06), "cream", solid=False)
    b.roof_slope_z(-6.05, 6.05, HMZ, 7.72, HMZ + 1.48, 7.26, 0.14, "tin_dark", solid=True)
    b.roof_slope_z(-6.05, 6.05, HMZ - 1.48, 7.26, HMZ, 7.72, 0.14, "tin_dark", solid=True)
    b.box((0.0, 7.74, HMZ), (12.20, 0.12, 0.22), "tin_dark", solid=False)

    # Stepped west brick mess-kitchen cookstove chimney (7.85 m tall, seated cleanly clear of west ramp!)
    CX = HX0 - 0.42
    b.box((CX, 1.45, -3.20), (0.86, 2.90, 1.24), "stone", solid=True)
    b.box((CX + 0.04, 5.25, -3.20), (0.68, 4.70, 0.92), "brick", solid=True)
    b.box((CX + 0.04, 7.66, -3.20), (0.84, 0.16, 1.08), "brick", solid=False)
    b.frustum(CX + 0.04, -3.20, 7.74, 7.90, 0.18, 0.15, "stone_dark", n=8, solid=False)

    # --- WALKABLE DANCE HALL & MESS INTERIOR ---
    # West oak dam-builders' mess & refreshment counter (x = -6.80..-5.75, z = -2.40..+1.80)
    b.box((-6.25, DECK_Y + 0.50, -0.30), (0.92, 0.96, 4.20), "oak", solid=True)
    b.box((-6.25, DECK_Y + 1.02, -0.30), (1.06, 0.08, 4.34), "cream", solid=False)
    # East raised timber bandstand corner (x = +4.65..+7.60, z = -3.65..-0.40, height 0.36 m above pine floor)
    b.box((6.12, DECK_Y + 0.20, -2.02), (2.95, 0.36, 3.25), "deck", solid=True)
    # Upright wooden dance-hall piano & ivory keyboard on bandstand!
    b.box((6.95, DECK_Y + 1.02, -2.15), (0.64, 1.28, 1.48), "piano", solid=True)
    b.box((6.56, DECK_Y + 1.08, -2.15), (0.28, 0.10, 1.32), "ivory", solid=False)
    # Drum riser cylinder beside piano
    b.frustum(5.65, -1.25, DECK_Y + 0.38, DECK_Y + 0.88, 0.36, 0.36, "cream", n=8, solid=False)

    # Exposed timber ceiling tie beams & four hanging tin-shaded dance-hall lamps
    for bx in (-4.80, -1.60, 1.60, 4.80):
        b.box((bx, EAVE_Y - 0.10, HMZ), (0.18, 0.22, HZ1 - HZ0 - 0.40), "timber", solid=False)
        b.box((bx, EAVE_Y - 0.62, HMZ), (0.04, 0.88, 0.04), "iron", solid=False)
        b.frustum(bx, HMZ, EAVE_Y - 1.12, EAVE_Y - 0.98, 0.30, 0.10, "green", n=8, solid=False)
        b.box((bx, EAVE_Y - 1.18, HMZ), (0.22, 0.22, 0.22), "lamp", solid=False)

    notes = (
        "1909 Damhead Camp Canteen & Summer Dance Hall (canonical lore `city.md:629-635`): "
        "16.0 x 7.6 m weathered-cream & forest-green board-and-batten timber hall on fieldstone "
        "piers with split verdigris-tin gable roof, full-length raised glazed ridge ventilator "
        "(7.75 m), and west brick kitchen chimney; deep shaded +Z veranda strung with glowing "
        "festoon lights, 3-step stairs, west 1:12 timber ramp, walkable honey-pine dance floor "
        "with west mess counter & east bandstand piano, and blank green-framed signboards."
    )
    record = oc.export(b.name, [b.seen, b.solid], notes=notes)

    col = bpy.data.objects.get("solid-colonly")
    if col is not None:
        col.hide_render = True
        col.hide_viewport = True
    oc.preview(b.name, record["size_m"])


if __name__ == "__main__":
    build()
