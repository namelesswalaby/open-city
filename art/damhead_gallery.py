"""Damhead Upper Street Fine Arts & Sculpture Gallery (`damhead_gallery`).

Standing List Round 16 — Damhead building:
- 11.2 x 10.4 m two-storey dressed Indiana-limestone & dark-bronze Upper Street gallery
  on a granite plinth with tall storefront display vitrines, cantilevered bronze entry
  canopy, classical stone cornice, and dual-bay north-light glazed rooftop skylight monitor.
- Attached east travertine-paved Sculpture Courtyard enclosed by low limestone & bronze
  walls, centered around a modernist abstract bronze sculpture on a stone plinth flanked
  by boxwood hedges, teak benches, and warm bronze bollard lamps.
- Step-free open +Z/-Z/+X doorways into a walkable white-walled oak-floored gallery
  displaying 6 framed color-field paintings, central sculpture plinth, oak reception desk,
  overhead track lights, and blank bronze-framed fascia & exhibition poster signboards.
"""

import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))

import bpy
import oc_build as oc
from oc_game import Build

NAME = "damhead_gallery"

COLOURS = {
    "apron": "#8c8880",
    "travertine": "#ded7c8",
    "stone": "#d6cfc0",
    "stone_dark": "#aba394",
    "granite": "#3b3c3e",
    "plaster": "#f2efe9",
    "oak": "#b8905c",
    "oak_dark": "#755532",
    "bronze": "#2e2720",
    "brass": "#c29944",
    "verdigris": "#4c7d6f",
    "roof": "#3a3d42",
    "glass": "#47667a",
    "hedge": "#2c5430",
    "art_blue": "#224b7a",
    "art_terra": "#bd4c31",
    "art_ochre": "#d49b35",
    "art_sage": "#4c7357",
    "lamp": "#fff0c4",
    "sign_panel": "#f5f1e6",
}


class GalleryBuild(Build):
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

    def prism_slope_z(self, x0, x1, y0, y_a, y_b, z0, z1, mat, solid=True):
        """Solid wedge prism along X sloping from (z0, y_a) to (z1, y_b) above flat y0."""
        m = self._m(mat)
        verts = [
            (x0, -z0, y0),  (x1, -z0, y0),  (x1, -z1, y0),  (x0, -z1, y0),
            (x0, -z0, y_a), (x1, -z0, y_a), (x1, -z1, y_b), (x0, -z1, y_b),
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


def _storefront_win_z(b, cx, cy, z_face, sign_out=1.0, w=2.90, h=2.70):
    """Tall bronze-mullioned gallery storefront vitrine mounted proudly on Z wall."""
    out = z_face + sign_out * 0.03
    b.box((cx, cy, out), (w, h, 0.08), "bronze", solid=False)
    b.box((cx, cy, out + sign_out * 0.038), (w - 0.16, h - 0.16, 0.04), "glass", solid=False)
    b.box((cx, cy, out + sign_out * 0.056), (0.05, h - 0.12, 0.04), "bronze", solid=False)
    b.box((cx, cy + h * 0.28, out + sign_out * 0.056), (w - 0.12, 0.05, 0.04), "bronze", solid=False)
    b.box((cx, cy - 0.5 * h - 0.06, out + sign_out * 0.04), (w + 0.18, 0.12, 0.16), "granite", solid=False)


def _upper_win_z(b, cx, cy, z_face, sign_out=1.0, w=1.80, h=2.15):
    out = z_face + sign_out * 0.03
    b.box((cx, cy, out), (w, h, 0.08), "bronze", solid=False)
    b.box((cx, cy, out + sign_out * 0.025), (w - 0.14, h - 0.14, 0.04), "glass", solid=False)
    b.box((cx, cy, out + sign_out * 0.04), (0.05, h - 0.10, 0.04), "bronze", solid=False)
    b.box((cx, cy, out + sign_out * 0.04), (w - 0.10, 0.05, 0.04), "bronze", solid=False)
    b.box((cx, cy - 0.5 * h - 0.07, out + sign_out * 0.04), (w + 0.24, 0.14, 0.18), "stone_dark", solid=False)
    b.box((cx, cy + 0.5 * h + 0.08, out + sign_out * 0.04), (w + 0.24, 0.16, 0.16), "stone_dark", solid=False)


def _upper_win_x(b, x_face, cy, cz, sign_out=1.0, w=1.85, h=2.15):
    out = x_face + sign_out * 0.03
    b.box((out, cy, cz), (0.08, h, w), "bronze", solid=False)
    b.box((out + sign_out * 0.025, cy, cz), (0.04, h - 0.14, w - 0.14), "glass", solid=False)
    b.box((out + sign_out * 0.04, cy, cz), (0.04, h - 0.10, 0.05), "bronze", solid=False)
    b.box((out + sign_out * 0.04, cy, cz), (0.04, 0.05, w - 0.10), "bronze", solid=False)
    b.box((out + sign_out * 0.04, cy - 0.5 * h - 0.07, cz), (0.18, 0.14, w + 0.24), "stone_dark", solid=False)
    b.box((out + sign_out * 0.04, cy + 0.5 * h + 0.08, cz), (0.16, 0.16, w + 0.24), "stone_dark", solid=False)


def _painting(b, cx, cy, cz, w, h, art_mat, axis="x", sign_in=1.0):
    """Framed geometric modern oil canvas mounted cleanly on interior gallery wall."""
    if axis == "x":
        b.box((cx + sign_in * 0.03, cy, cz), (0.06, h + 0.14, w + 0.14), "bronze", solid=False)
        b.box((cx + sign_in * 0.055, cy, cz), (0.03, h, w), art_mat, solid=False)
        b.box((cx + sign_in * 0.068, cy + h * 0.14, cz - w * 0.14), (0.03, h * 0.42, w * 0.42), "art_ochre" if art_mat != "art_ochre" else "art_blue", solid=False)
    else:
        b.box((cx, cy, cz + sign_in * 0.03), (w + 0.14, h + 0.14, 0.06), "bronze", solid=False)
        b.box((cx, cy, cz + sign_in * 0.055), (w, h, 0.03), art_mat, solid=False)
        b.box((cx - w * 0.14, cy + h * 0.14, cz + sign_in * 0.068), (w * 0.42, h * 0.42, 0.03), "art_ochre" if art_mat != "art_ochre" else "art_terra", solid=False)


def _bench(b, cx, cz, along="z"):
    if along == "z":
        b.box((cx, 0.48, cz), (0.56, 0.08, 1.85), "oak_dark", solid=True)
        for dz in (-0.72, 0.72):
            b.box((cx, 0.24, cz + dz), (0.48, 0.44, 0.10), "bronze", solid=False)
    else:
        b.box((cx, 0.48, cz), (1.85, 0.08, 0.56), "oak_dark", solid=True)
        for dx in (-0.72, 0.72):
            b.box((cx + dx, 0.24, cz), (0.10, 0.44, 0.48), "bronze", solid=False)


def build():
    oc.reset()
    shiny = ("glass", "granite", "bronze", "brass", "verdigris", "lamp")
    mats = {k: oc.mat(k, v, rough=0.28 if k in shiny else 0.88) for k, v in COLOURS.items()}
    for role, col, strength in (
        ("glass", (0.48, 0.65, 0.76, 1.0), 0.15),
        ("lamp", (1.00, 0.94, 0.72, 1.0), 2.10),
    ):
        bsdf = mats[role].node_tree.nodes.get("Principled BSDF")
        for inp in ("Emission Color", "Emission"):
            if inp in bsdf.inputs:
                bsdf.inputs[inp].default_value = col
                break
        if "Emission Strength" in bsdf.inputs:
            bsdf.inputs["Emission Strength"].default_value = strength

    b = GalleryBuild(NAME, mats)

    # Coordinates:
    # Main gallery hall: X in [-8.20, +3.00] (11.20 m), Z in [-5.40, +5.00] (10.40 m), height 7.45 m
    # East Sculpture Courtyard: X in [+3.00, +8.40] (5.40 m), Z in [-5.00, +4.80] (9.80 m)
    GX0, GX1 = -8.20, 3.00
    GZ0, GZ1 = -5.40, 5.00
    WT = 0.34
    H_PARAPET = 7.45
    GMX = 0.5 * (GX0 + GX1)  # -2.60 m

    # Ground Upper Street promenade apron, travertine sculpture court & pale-oak gallery floor
    b.box((0.10, -0.06, 0.0), (17.80, 0.16, 12.60), "apron", solid=True)
    b.box((GMX, 0.02, -0.20), (GX1 - GX0 - 0.16, 0.06, GZ1 - GZ0 - 0.16), "oak", solid=True)
    b.box((5.70, 0.03, -0.10), (5.60, 0.07, 10.00), "travertine", solid=True)

    # --- MAIN GALLERY WALLS (TWO-STOREY INDIANA LIMESTONE + GRANITE BASE) ---
    # Front wall (+Z = +5.00): centered double entrance x in [-3.70, -1.50] (2.20 m wide, y = 0.04..2.90)
    FD0, FD1 = -3.70, -1.50
    FDH = 2.90
    for sx0, sx1 in ((GX0, FD0), (FD1, GX1)):
        w = sx1 - sx0
        cx = 0.5 * (sx0 + sx1)
        b.box((cx, 0.42, GZ1 - WT * 0.5), (w, 0.84, WT), "granite", solid=True)
        b.box((cx, 0.84 + (H_PARAPET - 0.84) * 0.5, GZ1 - WT * 0.5), (w, H_PARAPET - 0.84, WT), "stone", solid=True)
    b.box((GMX, FDH + (H_PARAPET - FDH) * 0.5, GZ1 - WT * 0.5), (FD1 - FD0, H_PARAPET - FDH, WT), "stone", solid=True)
    # Bronze portal surround
    for jx in (FD0 - 0.08, FD1 + 0.08):
        b.box((jx, FDH * 0.5, GZ1 + 0.03), (0.16, FDH, 0.14), "bronze", solid=False)
    b.box((GMX, FDH + 0.08, GZ1 + 0.04), (FD1 - FD0 + 0.32, 0.16, 0.16), "bronze", solid=False)

    # Cantilevered bronze-and-glass Upper Street entry canopy (y = 3.08 m, projecting +1.35 m; tie-rods clear below sign!)
    b.box((GMX, 3.08, GZ1 + 0.68), (3.40, 0.14, 1.36), "bronze", solid=False)
    b.box((GMX, 3.16, GZ1 + 0.68), (3.16, 0.05, 1.14), "glass", solid=False)
    for tx in (GMX - 1.48, GMX + 1.48):
        b.beam((tx, 3.58, GZ1 + 0.04), (tx, 3.14, GZ1 + 1.24), 0.05, 0.05, "bronze", solid=False)

    # Blank bronze-framed limestone fascia signboard (`sign_panel`, 4.60 x 0.56 m) proudly above canopy!
    b.box((GMX, 4.02, GZ1 + 0.08), (4.82, 0.68, 0.12), "bronze", solid=False)
    b.box((GMX, 4.02, GZ1 + 0.145), (4.60, 0.52, 0.04), "sign_panel", solid=False)

    # Ground-floor tall display vitrines & 2nd-floor studio windows on +Z
    _storefront_win_z(b, -6.00, 2.02, GZ1, sign_out=1.0, w=2.95, h=2.45)
    _storefront_win_z(b, 0.80, 2.02, GZ1, sign_out=1.0, w=2.95, h=2.45)
    for wx in (-6.00, GMX, 0.80):
        _upper_win_z(b, wx, 5.72, GZ1, sign_out=1.0, w=1.90, h=1.95)

    # Rear wall (-Z = -5.40): open rear exit x in [-3.35, -1.85] (1.50 m wide, y = 0.04..2.44)
    RD0, RD1 = -3.35, -1.85
    RDH = 2.44
    for sx0, sx1 in ((GX0, RD0), (RD1, GX1)):
        w = sx1 - sx0
        cx = 0.5 * (sx0 + sx1)
        b.box((cx, 0.42, GZ0 + WT * 0.5), (w, 0.84, WT), "granite", solid=True)
        b.box((cx, 0.84 + (H_PARAPET - 0.84) * 0.5, GZ0 + WT * 0.5), (w, H_PARAPET - 0.84, WT), "stone", solid=True)
    b.box((GMX, RDH + (H_PARAPET - RDH) * 0.5, GZ0 + WT * 0.5), (RD1 - RD0, H_PARAPET - RDH, WT), "stone", solid=True)
    b.box((GMX, RDH + 0.08, GZ0 - 0.04), (RD1 - RD0 + 0.30, 0.16, 0.14), "bronze", solid=False)
    for wx in (-6.00, 0.80):
        _upper_win_z(b, wx, 2.25, GZ0, sign_out=-1.0, w=1.95, h=2.10)
        _upper_win_z(b, wx, 5.65, GZ0, sign_out=-1.0, w=1.95, h=1.95)
    _upper_win_z(b, GMX, 5.65, GZ0, sign_out=-1.0, w=1.95, h=1.95)

    # West wall (-X = -8.20) solid + East wall (+X = +3.00) with open courtyard doorway (z in [-1.00, +0.60], 1.60 m wide)!
    b.box((GX0 + WT * 0.5, 0.42, -0.20), (WT, 0.84, GZ1 - GZ0), "granite", solid=True)
    b.box((GX0 + WT * 0.5, 0.84 + (H_PARAPET - 0.84) * 0.5, -0.20), (WT, H_PARAPET - 0.84, GZ1 - GZ0), "stone", solid=True)
    for wz in (-3.00, 0.0, 3.00):
        _upper_win_x(b, GX0, 5.65, wz, sign_out=-1.0, w=1.80, h=1.95)
    for wz in (-2.60, 2.20):
        _upper_win_x(b, GX0, 2.25, wz, sign_out=-1.0, w=1.80, h=2.10)

    # East courtyard-facing wall (+X = +3.00)
    ED0, ED1 = -1.00, 0.60
    EDH = 2.50
    for sz0, sz1 in ((GZ0, ED0), (ED1, GZ1)):
        d = sz1 - sz0
        cz = 0.5 * (sz0 + sz1)
        b.box((GX1 - WT * 0.5, 0.42, cz), (WT, 0.84, d), "granite", solid=True)
        b.box((GX1 - WT * 0.5, 0.84 + (H_PARAPET - 0.84) * 0.5, cz), (WT, H_PARAPET - 0.84, d), "stone", solid=True)
    b.box((GX1 - WT * 0.5, EDH + (H_PARAPET - EDH) * 0.5, -0.20), (WT, H_PARAPET - EDH, ED1 - ED0), "stone", solid=True)
    b.box((GX1 + 0.04, EDH + 0.08, -0.20), (0.14, 0.16, ED1 - ED0 + 0.30), "bronze", solid=False)
    for wz in (-3.25, 2.85):
        _upper_win_x(b, GX1, 2.25, wz, sign_out=1.0, w=1.90, h=2.15)
    for wz in (-3.25, -0.20, 2.85):
        _upper_win_x(b, GX1, 5.65, wz, sign_out=1.0, w=1.90, h=1.95)

    # Classical Indiana-limestone stringcourse belt (y = 4.38 m) & projecting top cornice (y = 7.36 m)
    b.box((GMX, 4.40, -0.20), (GX1 - GX0 + 0.24, 0.22, GZ1 - GZ0 + 0.24), "stone_dark", solid=False)
    b.box((GMX, H_PARAPET - 0.14, -0.20), (GX1 - GX0 + 0.46, 0.32, GZ1 - GZ0 + 0.46), "stone", solid=False)
    b.box((GMX, H_PARAPET + 0.08, -0.20), (GX1 - GX0 + 0.56, 0.14, GZ1 - GZ0 + 0.56), "stone_dark", solid=False)

    # Flat dark roof slab inside parapet + DUAL-BAY NORTH-LIGHT GLAZED GALLERY SKYLIGHT MONITORS (to 9.48 m)!
    b.box((GMX, 7.12, -0.20), (GX1 - GX0 - 0.36, 0.24, GZ1 - GZ0 - 0.36), "roof", solid=True)
    for sz_m in (-2.55, 1.85):
        # Sawtooth north-light monitor: vertical glazed north (-Z) face, sloped bronze-clad south (+Z) back!
        b.prism_slope_z(GX0 + 1.15, GX1 - 1.15, 7.20, 9.42, 7.45, sz_m - 1.55, sz_m + 1.55, "bronze", solid=True)
        # Tall bright north-facing studio skylight glazing (-Z vertical face of wedge)
        b.box((GMX, 8.35, sz_m - 1.58), (GX1 - GX0 - 2.50, 1.88, 0.06), "glass", solid=False)
        for mx in (-6.10, -4.35, -2.60, -0.85, 0.90):
            b.box((mx, 8.35, sz_m - 1.61), (0.08, 1.94, 0.08), "bronze", solid=False)

    # --- EAST SCULPTURE COURTYARD (+X = +3.00..+8.40, Z = -5.00..+4.80) ---
    CX0, CX1 = GX1, 8.40
    CZ0, CZ1 = -5.00, 4.80
    CMX = 0.5 * (CX0 + CX1)  # +5.70 m
    # Low dressed limestone garden walls (height 0.92 m) with bronze picket rails above (to 1.52 m)
    # Front (+Z = +4.80) left & right piers leaving a wide 2.70 m open promenade gateway (x in [+4.35, +7.05])!
    for wx0, wx1 in ((CX0, 4.35), (7.05, CX1)):
        b.box((0.5 * (wx0 + wx1), 0.48, CZ1 - 0.16), (wx1 - wx0, 0.96, 0.32), "stone", solid=True)
        b.box((0.5 * (wx0 + wx1), 1.00, CZ1 - 0.16), (wx1 - wx0 + 0.08, 0.10, 0.40), "stone_dark", solid=False)
    for px in (4.35, 7.05, CX1 - 0.22):
        b.box((px, 0.85, CZ1 - 0.16), (0.44, 1.70, 0.44), "stone", solid=True)
        b.box((px, 1.75, CZ1 - 0.16), (0.52, 0.12, 0.52), "stone_dark", solid=False)
        b.box((px, 1.92, CZ1 - 0.16), (0.20, 0.24, 0.20), "lamp", solid=False)
    # East wall (+X = +8.40) & Rear wall (-Z = -5.00) solid low limestone walls + bronze top rails
    b.box((CX1 - 0.16, 0.48, -0.10), (0.32, 0.96, CZ1 - CZ0), "stone", solid=True)
    b.box((CX1 - 0.16, 1.00, -0.10), (0.40, 0.10, CZ1 - CZ0 + 0.08), "stone_dark", solid=False)
    b.box((CX1 - 0.16, 1.48, -0.10), (0.06, 0.06, CZ1 - CZ0 - 0.30), "bronze", solid=False)
    for pz in range(-4, 5):
        b.box((CX1 - 0.16, 1.24, float(pz)), (0.06, 0.46, 0.06), "bronze", solid=False)
    b.box((CMX, 0.48, CZ0 + 0.16), (CX1 - CX0, 0.96, 0.32), "stone", solid=True)
    b.box((CMX, 1.00, CZ0 + 0.16), (CX1 - CX0 + 0.08, 0.10, 0.40), "stone_dark", solid=False)
    b.box((CMX, 1.48, CZ0 + 0.16), (CX1 - CX0 - 0.30, 0.06, 0.06), "bronze", solid=False)

    # Centerpiece abstract modernist bronze sculpture on stepped limestone plinth (x = +5.75, z = -0.20)!
    SX, SZ = 5.75, -0.20
    b.box((SX, 0.14, SZ), (2.20, 0.24, 2.20), "stone_dark", solid=True)
    b.box((SX, 0.62, SZ), (1.36, 0.78, 1.36), "stone", solid=True)
    b.box((SX, 1.06, SZ), (1.46, 0.10, 1.46), "granite", solid=False)
    # Sculptural nested bronze & verdigris angular ring/arch rising to 3.45 m
    b.beam((SX - 0.46, 1.12, SZ), (SX - 0.12, 3.25, SZ + 0.18), 0.24, 0.24, "bronze", solid=False)
    b.beam((SX + 0.46, 1.12, SZ - 0.08), (SX + 0.14, 3.12, SZ - 0.16), 0.24, 0.24, "verdigris", solid=False)
    b.beam((SX - 0.12, 3.25, SZ + 0.18), (SX + 0.14, 3.12, SZ - 0.16), 0.26, 0.24, "brass", solid=False)
    b.beam((SX - 0.36, 1.95, SZ + 0.12), (SX + 0.36, 2.35, SZ - 0.12), 0.18, 0.18, "brass", solid=False)

    # Manicured courtyard boxwood hedges & teak gallery benches
    b.box((7.55, 0.48, -3.55), (0.86, 0.88, 1.85), "hedge", solid=True)
    b.box((7.55, 0.48, 3.25), (0.86, 0.88, 1.85), "hedge", solid=True)
    _bench(b, 7.45, -0.20, along="z")
    _bench(b, 5.75, -3.95, along="x")

    # Freestanding sleek bronze exhibition poster vitrine (`sign_panel`) beside courtyard gateway (+Z)!
    VX, VZ = 3.70, GZ1 + 0.52
    b.box((VX, 0.92, VZ), (1.28, 1.84, 0.14), "bronze", solid=True)
    b.box((VX, 1.04, VZ + 0.075), (1.10, 1.44, 0.04), "sign_panel", solid=False)
    b.box((VX, 1.86, VZ), (1.36, 0.08, 0.24), "brass", solid=False)

    # --- WALKABLE GALLERY INTERIOR ---
    # White plaster gallery lining walls & 6 framed color-field canvases!
    for idx, wz in enumerate((-2.85, 0.0, 2.85)):
        _painting(b, GX0 + WT, 2.08, wz, 1.65, 1.35, ("art_blue", "art_terra", "art_sage")[idx], axis="x", sign_in=1.0)
    _painting(b, -5.80, 2.08, GZ0 + WT, 1.85, 1.35, "art_ochre", axis="z", sign_in=1.0)
    _painting(b, 0.65, 2.08, GZ0 + WT, 1.85, 1.35, "art_blue", axis="z", sign_in=1.0)
    _painting(b, GX1 - WT, 2.08, -2.95, 1.65, 1.35, "art_terra", axis="x", sign_in=-1.0)

    # Central interior limestone sculpture plinth & minimalist oak reception desk
    b.box((-2.60, 0.56, -0.35), (1.10, 1.06, 1.10), "stone", solid=True)
    b.frustum(-2.60, -0.35, 1.10, 1.98, 0.26, 0.14, "brass", n=8, solid=False)
    b.box((0.95, 0.50, 2.85), (1.90, 0.94, 0.78), "oak_dark", solid=True)
    b.box((0.95, 1.00, 2.85), (2.02, 0.07, 0.88), "travertine", solid=False)

    # Ceiling track lighting rails & warm spotlights
    for tx in (-5.20, -2.60, 0.0):
        b.box((tx, 4.18, -0.20), (0.08, 0.08, 8.20), "bronze", solid=False)
        for tz in (-2.80, 0.0, 2.80):
            b.box((tx, 4.04, tz), (0.16, 0.18, 0.16), "lamp", solid=False)

    notes = (
        "Damhead Upper Street Fine Arts & Sculpture Gallery: two-storey dressed Indiana-limestone "
        "and dark-bronze gallery on a granite plinth with tall storefront vitrines, cantilevered "
        "bronze entry canopy, dual-bay north-light glazed rooftop skylights (9.48 m), open east "
        "travertine Sculpture Courtyard centered on an abstract bronze sculpture with hedges and "
        "benches, walkable oak-floored gallery interior with 6 framed color-field canvases, and "
        "blank bronze-framed fascia & exhibition poster signboards."
    )
    record = oc.export(b.name, [b.seen, b.solid], notes=notes)

    col = bpy.data.objects.get("solid-colonly")
    if col is not None:
        col.hide_render = True
        col.hide_viewport = True
    oc.preview(b.name, record["size_m"])


if __name__ == "__main__":
    build()
