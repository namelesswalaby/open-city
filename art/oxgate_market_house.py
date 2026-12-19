"""Oxgate 1894 Municipal Brick Market House (`oxgate_market_house`).

Standing List Round 15 — Oxgate building:
- 12.2 x 21.6 m Midwest red-brick & Indiana-limestone public farmers' market hall
  with stepped limestone-coped gable parapets, stone-ringed gable oculi, split dark-slate
  gable roof, raised full-length glazed clerestory monitor, and central octagonal
  verdigris-copper market bell cupola with hanging bronze bell (~13.0 m).
- Wide step-free walk-through grand portals (+Z and -Z, 4.20 x 3.80 m) plus side mid-bay
  entrances (-X/+X) opening onto a bright stone-flagged market aisle lined by 6 timber
  produce/provisions stalls with green-and-cream awnings & hanging iron globe lamps.
- Continuous cantilevered iron-and-slate outdoor side market awnings sheltering farm-produce
  crate tables on both flanks, and blank carved-limestone market frieze plaques & notice kiosk.
"""

import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))

import bpy
import oc_build as oc
from oc_game import Build

NAME = "oxgate_market_house"

COLOURS = {
    "apron": "#73706a",
    "floor": "#948f85",
    "stone": "#d1c9b8",
    "stone_dark": "#a69e8e",
    "brick": "#8f3b2b",
    "brick_dark": "#6e2b1f",
    "slate": "#2e333b",
    "slate_ridge": "#1f2329",
    "copper": "#4b8274",
    "copper_dark": "#366357",
    "bronze": "#b88a3b",
    "iron": "#212429",
    "green": "#1e4d34",
    "cream": "#f0eadc",
    "oak": "#7c5734",
    "crate": "#b08956",
    "apple": "#bf3426",
    "squash": "#d97a21",
    "greens": "#397335",
    "glass": "#425f73",
    "lamp": "#ffefc2",
    "sign_panel": "#f2ede0",
}


class MarketHouseBuild(Build):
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


def _tall_window_x(b, x_face, cy, cz, sign_out=1.0, w=1.75, h=2.55):
    """Arched-header Midwest brick market window mounted proudly on X wall."""
    out = x_face + sign_out * 0.03
    b.box((out, cy, cz), (0.08, h, w), "iron", solid=False)
    b.box((out + sign_out * 0.025, cy, cz), (0.04, h - 0.14, w - 0.14), "glass", solid=False)
    for dz in (-w * 0.16, w * 0.16):
        b.box((out + sign_out * 0.04, cy, cz + dz), (0.04, h - 0.12, 0.05), "cream", solid=False)
    for dy in (-h * 0.25, 0.0, h * 0.25):
        b.box((out + sign_out * 0.04, cy + dy, cz), (0.04, 0.05, w - 0.12), "cream", solid=False)
    b.box((out + sign_out * 0.04, cy - 0.5 * h - 0.07, cz), (0.18, 0.14, w + 0.24), "stone", solid=False)
    b.box((out + sign_out * 0.04, cy + 0.5 * h + 0.09, cz), (0.16, 0.18, w + 0.24), "stone", solid=False)
    # Keystone
    b.box((out + sign_out * 0.06, cy + 0.5 * h + 0.13, cz), (0.18, 0.28, 0.24), "stone", solid=False)


def _tall_window_z(b, cx, cy, z_face, sign_out=1.0, w=1.60, h=2.45):
    out = z_face + sign_out * 0.03
    b.box((cx, cy, out), (w, h, 0.08), "iron", solid=False)
    b.box((cx, cy, out + sign_out * 0.025), (w - 0.14, h - 0.14, 0.04), "glass", solid=False)
    for dx in (-w * 0.16, w * 0.16):
        b.box((cx + dx, cy, out + sign_out * 0.04), (0.05, h - 0.12, 0.04), "cream", solid=False)
    for dy in (-h * 0.25, 0.0, h * 0.25):
        b.box((cx, cy + dy, out + sign_out * 0.04), (w - 0.12, 0.05, 0.04), "cream", solid=False)
    b.box((cx, cy - 0.5 * h - 0.07, out + sign_out * 0.04), (w + 0.24, 0.14, 0.18), "stone", solid=False)
    b.box((cx, cy + 0.5 * h + 0.09, out + sign_out * 0.04), (w + 0.24, 0.18, 0.16), "stone", solid=False)
    b.box((cx, cy + 0.5 * h + 0.13, out + sign_out * 0.06), (0.24, 0.28, 0.18), "stone", solid=False)


def _produce_table(b, cx, cz, produce_mat="apple"):
    """Outdoor market farm-produce timber table with wooden crates of fresh produce."""
    b.box((cx, 0.78, cz), (1.08, 0.08, 2.35), "oak", solid=True)
    for dz in (-0.98, 0.98):
        b.box((cx, 0.39, cz + dz), (0.94, 0.74, 0.10), "oak", solid=False)
    for i, dz in enumerate((-0.72, 0.0, 0.72)):
        pm = ("apple", "squash", "greens")[(i + (0 if produce_mat == "apple" else 1)) % 3]
        b.box((cx, 0.96, cz + dz), (0.72, 0.28, 0.56), "crate", solid=False)
        b.box((cx, 1.13, cz + dz), (0.62, 0.12, 0.46), pm, solid=False)


def _interior_stall(b, x_wall, cz, sign_in=1.0):
    """Interior timber merchant stall with striped green/cream canopy & display counter."""
    cx = x_wall + sign_in * 1.45
    # Counter facing central aisle
    b.box((cx + sign_in * 0.55, 0.48, cz), (0.78, 0.92, 3.60), "oak", solid=True)
    b.box((cx + sign_in * 0.55, 0.97, cz), (0.88, 0.07, 3.72), "cream", solid=False)
    # Corner timber stall posts & striped green/cream canopy valance
    for dz in (-1.75, 1.75):
        b.box((cx + sign_in * 0.85, 1.42, cz + dz), (0.10, 2.76, 0.10), "oak", solid=False)
    for is_i, dz in enumerate((-1.32, -0.44, 0.44, 1.32)):
        b.box((cx + sign_in * 0.15, 2.78, cz + dz), (1.76, 0.14, 0.86), "green" if is_i % 2 == 0 else "cream", solid=False)
    # Colorful produce crates atop stall counter
    for idx, dz in enumerate((-1.10, 0.0, 1.10)):
        pm = ("apple", "greens", "squash")[idx % 3]
        b.box((cx + sign_in * 0.55, 1.12, cz + dz), (0.56, 0.22, 0.64), "crate", solid=False)
        b.box((cx + sign_in * 0.55, 1.26, cz + dz), (0.46, 0.10, 0.54), pm, solid=False)


def build():
    oc.reset()
    shiny = ("glass", "copper", "bronze", "lamp")
    mats = {k: oc.mat(k, v, rough=0.30 if k in shiny else 0.90) for k, v in COLOURS.items()}
    for role, col, strength in (
        ("glass", (0.45, 0.62, 0.74, 1.0), 0.14),
        ("lamp", (1.00, 0.92, 0.68, 1.0), 2.00),
    ):
        bsdf = mats[role].node_tree.nodes.get("Principled BSDF")
        for inp in ("Emission Color", "Emission"):
            if inp in bsdf.inputs:
                bsdf.inputs[inp].default_value = col
                break
        if "Emission Strength" in bsdf.inputs:
            bsdf.inputs["Emission Strength"].default_value = strength

    b = MarketHouseBuild(NAME, mats)

    # Main brick market nave: X in [-6.10, +6.10] (12.2 m), Z in [-10.80, +10.80] (21.6 m)
    # Side cantilevered awnings: X out to ±8.25 m
    HX0, HX1 = -6.10, 6.10
    HZ0, HZ1 = -10.80, 10.80
    WT = 0.36
    PLINTH_H = 1.05
    EAVE_Y = 6.40
    RIDGE_Y = 9.55

    # Ground paved market plaza & interior stone-flagged floor
    b.box((0.0, -0.06, 0.0), (17.20, 0.16, 23.60), "apron", solid=True)
    b.box((0.0, 0.02, 0.0), (HX1 - HX0 - 0.16, 0.06, HZ1 - HZ0 - 0.16), "floor", solid=True)

    # --- FRONT (+Z = +10.80) & REAR (-Z = -10.80) GRAND PORTAL WALLS ---
    # Wide open step-free walk-through portals x in [-2.10, +2.10] (4.20 m wide, y = 0.04..3.84)
    PX0, PX1 = -2.10, 2.10
    PH = 3.84
    for z_w, sgn in ((HZ1, 1.0), (HZ0, -1.0)):
        zc = z_w - sgn * (WT * 0.5)
        for sx0, sx1 in ((HX0, PX0), (PX1, HX1)):
            w = sx1 - sx0
            cx = 0.5 * (sx0 + sx1)
            b.box((cx, PLINTH_H * 0.5, zc), (w, PLINTH_H, WT), "stone", solid=True)
            b.box((cx, PLINTH_H + (EAVE_Y - PLINTH_H) * 0.5, zc), (w, EAVE_Y - PLINTH_H, WT), "brick", solid=True)
            # Stone water-table strictly clear of portal
            b.box((cx, PLINTH_H + 0.04, z_w + sgn * 0.04), (w + 0.06, 0.12, 0.12), "stone_dark", solid=False)
        # Wall above grand portal
        b.box((0.0, PH + (EAVE_Y - PH) * 0.5, zc), (PX1 - PX0, EAVE_Y - PH, WT), "brick", solid=True)
        # Rusticated Indiana-limestone portal jamb piers, arch lintel & keystone
        for jx in (PX0 - 0.24, PX1 + 0.24):
            b.box((jx, PH * 0.5, z_w + sgn * 0.06), (0.48, PH, 0.22), "stone", solid=False)
        b.box((0.0, PH + 0.22, z_w + sgn * 0.07), (PX1 - PX0 + 0.96, 0.44, 0.24), "stone", solid=False)
        b.box((0.0, PH + 0.34, z_w + sgn * 0.10), (0.44, 0.58, 0.24), "stone", solid=False)

        # Flanking tall windows on +Z and -Z facades
        _tall_window_z(b, -4.15, 2.85, z_w, sign_out=sgn, w=1.60, h=2.55)
        _tall_window_z(b, 4.15, 2.85, z_w, sign_out=sgn, w=1.60, h=2.55)

        # Blank carved Indiana-limestone market frieze plaque (`sign_panel`, 4.80 x 0.72 m) proudly above portal!
        b.box((0.0, 5.15, z_w + sgn * 0.08), (5.16, 0.96, 0.14), "stone", solid=False)
        b.box((0.0, 5.15, z_w + sgn * 0.16), (4.80, 0.68, 0.04), "sign_panel", solid=False)

        # Brick gable & stepped limestone-coped parapet crown above EAVE_Y!
        b.gable_z(HX0, HX1, zc, WT, EAVE_Y, RIDGE_Y, "brick", solid=True)
        # Stepped parapet blocks & limestone coping caps rising symmetrically up both slopes
        for step_x, step_y in ((5.80, 6.75), (4.40, 7.55), (2.95, 8.35), (1.45, 9.15), (0.0, 9.85)):
            if step_x == 0.0:
                b.box((0.0, step_y, zc), (2.10, 0.76, WT + 0.06), "brick", solid=False)
                b.box((0.0, step_y + 0.44, zc), (2.30, 0.14, WT + 0.18), "stone", solid=False)
            else:
                for sx in (-step_x, step_x):
                    b.box((sx, step_y, zc), (1.42, 0.74, WT + 0.06), "brick", solid=False)
                    b.box((sx, step_y + 0.42, zc), (1.58, 0.14, WT + 0.18), "stone", solid=False)
        # Circular limestone-ringed gable oculus window centered at y = 7.65 m
        b.box((0.0, 7.65, z_w + sgn * 0.06), (1.46, 1.46, 0.12), "stone", solid=False)
        b.box((0.0, 7.65, z_w + sgn * 0.10), (1.06, 1.06, 0.06), "glass", solid=False)
        b.box((0.0, 7.65, z_w + sgn * 0.12), (1.06, 0.06, 0.04), "cream", solid=False)
        b.box((0.0, 7.65, z_w + sgn * 0.12), (0.06, 1.06, 0.04), "cream", solid=False)

    # --- WEST (-X = -6.10) & EAST (+X = +6.10) FLANK WALLS WITH MID-BAY SIDE DOORS ---
    # Side doorway centered at z in [-0.85, +0.85] (1.70 m wide, y = 0.04..2.44)
    SD0, SD1 = -0.85, 0.85
    SDH = 2.44
    for x_w, sgn in ((HX0, -1.0), (HX1, 1.0)):
        xc = x_w - sgn * (WT * 0.5)
        for sz0, sz1 in ((HZ0, SD0), (SD1, HZ1)):
            d = sz1 - sz0
            cz = 0.5 * (sz0 + sz1)
            b.box((xc, PLINTH_H * 0.5, cz), (WT, PLINTH_H, d), "stone", solid=True)
            b.box((xc, PLINTH_H + (EAVE_Y - PLINTH_H) * 0.5, cz), (WT, EAVE_Y - PLINTH_H, d), "brick", solid=True)
            b.box((x_w + sgn * 0.04, PLINTH_H + 0.04, cz), (0.12, 0.12, d + 0.04), "stone_dark", solid=False)
        b.box((xc, SDH + (EAVE_Y - SDH) * 0.5, 0.0), (WT, EAVE_Y - SDH, SD1 - SD0), "brick", solid=True)
        b.box((x_w + sgn * 0.05, SDH + 0.12, 0.0), (0.16, 0.24, SD1 - SD0 + 0.36), "stone", solid=False)
        # Brick pilasters dividing the flank into 5 rhythmic bays + upper stone cornice band
        for pz in (-10.60, -6.40, -2.10, 2.10, 6.40, 10.60):
            b.box((x_w + sgn * 0.06, EAVE_Y * 0.5, pz), (0.20, EAVE_Y, 0.44), "brick_dark", solid=False)
        b.box((x_w + sgn * 0.08, EAVE_Y - 0.12, 0.0), (0.24, 0.24, HZ1 - HZ0 + 0.24), "stone", solid=False)
        # Tall upper market clerestory windows above side awnings (y = 4.95 m, clean above awning attachment at y = 3.65!)
        for wz in (-8.50, -4.25, 0.0, 4.25, 8.50):
            _tall_window_x(b, x_w, 4.95, wz, sign_out=sgn, w=2.10, h=1.80)

    # --- CANTILEVERED IRON-AND-SLATE OUTDOOR SIDE MARKET AWNINGS (-X AND +X) ---
    for x_w, sgn in ((HX0, -1.0), (HX1, 1.0)):
        x_out = x_w + sgn * 2.15
        # Sloped slate awning from wall (y = 3.58) out to edge (y = 2.86)
        b.roof_slope_x(HZ0 + 0.45, HZ1 - 0.45, x_w, 3.58, x_out, 2.86, 0.12, "slate", solid=True)
        b.box((x_out - sgn * 0.05, 2.74, 0.0), (0.10, 0.14, HZ1 - HZ0 - 0.85), "green", solid=False)
        # Wrought-iron diagonal suspension tie-rods anchored cleanly between wall pilasters
        for tz in (-10.10, -6.40, -2.10, 2.10, 6.40, 10.10):
            b.beam((x_w + sgn * 0.06, 4.55, tz), (x_out - sgn * 0.12, 2.92, tz), 0.06, 0.06, "iron", solid=False)
            b.beam((x_w + sgn * 0.06, 2.86, tz), (x_out - sgn * 0.12, 2.86, tz), 0.06, 0.06, "iron", solid=False)
        # Four outdoor farm-produce display tables under each side awning (strictly clear of mid-bay side door!)
        for idx, tz in enumerate((-8.30, -4.25, 4.25, 8.30)):
            _produce_table(b, x_w + sgn * 1.15, tz, produce_mat="apple" if idx % 2 == 0 else "squash")

    # --- SPLIT DARK-SLATE NAVE ROOF, GLAZED CLERESTORY MONITOR & OCTAGONAL BELL CUPOLA ---
    # Split slate roof slopes cleanly seated behind stepped end parapets (z = -10.55..+10.55)
    b.roof_slope_x(HZ0 + 0.25, HZ1 - 0.25, HX0 - 0.35, EAVE_Y + 0.02, 0.0, RIDGE_Y + 0.12, 0.18, "slate", solid=True)
    b.roof_slope_x(HZ0 + 0.25, HZ1 - 0.25, 0.0, RIDGE_Y + 0.12, HX1 + 0.35, EAVE_Y + 0.02, 0.18, "slate", solid=True)

    # Raised full-length glazed ventilation clerestory monitor along nave ridge (z = -8.40..+8.40, x = -1.75..+1.75)
    b.box((0.0, 9.65, 0.0), (3.40, 1.35, 16.80), "brick_dark", solid=True)
    for mx, sgn in ((-1.72, -1.0), (1.72, 1.0)):
        b.box((mx, 9.85, 0.0), (0.06, 0.78, 16.10), "glass", solid=False)
        for mz in range(-7, 8, 2):
            b.box((mx + sgn * 0.03, 9.85, float(mz)), (0.06, 0.84, 0.10), "cream", solid=False)
    # Monitor pitched slate cap
    b.roof_slope_x(-8.65, 8.65, -2.05, 10.38, 0.0, 10.95, 0.14, "slate", solid=True)
    b.roof_slope_x(-8.65, 8.65, 0.0, 10.95, 2.05, 10.38, 0.14, "slate", solid=True)
    b.box((0.0, 10.96, 0.0), (0.20, 0.14, 17.40), "slate_ridge", solid=False)

    # Central octagonal verdigris-copper market bell cupola with hanging bronze bell (~13.0 m)
    b.box((0.0, 10.88, 0.0), (2.28, 0.60, 2.28), "stone", solid=True)
    # Open 8-post bronze-bell belfry drum
    for k in range(8):
        phi = (2 * k + 1) * math.pi / 8.0
        px = 0.92 * math.cos(phi)
        pz = -0.92 * math.sin(phi)
        b.box((px, 11.65, pz), (0.12, 1.02, 0.12), "cream", solid=False)
    # Hanging bronze market bell inside open cupola
    b.box((0.0, 11.98, 0.0), (0.10, 0.24, 0.10), "iron", solid=False)
    b.frustum(0.0, 0.0, 11.42, 11.88, 0.36, 0.16, "bronze", n=8, solid=False)
    # Octagonal copper cupola dome & brass finial
    b.frustum(0.0, 0.0, 12.14, 12.66, 1.18, 0.56, "copper", n=8, phase=math.pi / 8.0, solid=True)
    b.frustum(0.0, 0.0, 12.66, 12.88, 0.56, 0.12, "copper_dark", n=8, phase=math.pi / 8.0, solid=False)
    b.box((0.0, 13.00, 0.0), (0.07, 0.34, 0.07), "bronze", solid=False)

    # --- FREESTANDING FRONT-EAST MARKET-HOURS NOTICE KIOSK (`sign_panel`) ---
    KX, KZ = 7.05, HZ1 + 0.55
    for dx in (-0.78, 0.78):
        b.box((KX + dx, 1.05, KZ), (0.10, 2.10, 0.10), "iron", solid=True)
    b.box((KX, 1.48, KZ), (1.60, 1.02, 0.10), "green", solid=True)
    b.box((KX, 1.48, KZ + 0.055), (1.44, 0.86, 0.04), "sign_panel", solid=False)
    b.box((KX, 2.05, KZ), (1.84, 0.10, 0.34), "copper", solid=False)

    # --- WALKABLE INTERIOR MARKET HALL (6 MERCHANT STALLS + HANGING GLOBE LAMPS) ---
    for sz in (-6.80, -2.50, 5.40):
        _interior_stall(b, HX0 + WT, sz, sign_in=1.0)
        _interior_stall(b, HX1 - WT, sz, sign_in=-1.0)

    # Exposed iron-tie ceiling trusses & four suspended warm globe lamps along central aisle
    for tz in (-7.20, -2.40, 2.40, 7.20):
        b.box((0.0, 6.28, tz), (HX1 - HX0 - 0.60, 0.16, 0.14), "iron", solid=False)
        b.box((0.0, 5.46, tz), (0.04, 1.56, 0.04), "iron", solid=False)
        b.frustum(0.0, tz, 4.64, 4.78, 0.28, 0.10, "iron", n=8, solid=False)
        b.box((0.0, 4.52, tz), (0.28, 0.28, 0.28), "lamp", solid=False)

    notes = (
        "1894 Oxgate Municipal Brick Market House: 12.2 x 21.6 m Midwest red-brick and "
        "Indiana-limestone covered farmers' market hall with stepped stone-coped gable "
        "parapets, gable oculi, split dark-slate nave roof, raised glazed clerestory "
        "monitor, and central octagonal copper bell cupola with hanging bronze bell (13.0 m); "
        "wide open step-free +Z/-Z portals into a walkable stone-flagged promenade lined by "
        "6 timber produce stalls with striped green-and-cream awnings, cantilevered outdoor "
        "side market canopies with produce crate tables, and blank limestone frieze plaques."
    )
    record = oc.export(b.name, [b.seen, b.solid], notes=notes)

    col = bpy.data.objects.get("solid-colonly")
    if col is not None:
        col.hide_render = True
        col.hide_viewport = True
    oc.preview(b.name, record["size_m"])


if __name__ == "__main__":
    build()
