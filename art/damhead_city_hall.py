"""Standing List Round 14: Damhead City Hall (`damhead_city_hall`).

Design sheet: staging/gemini/design_damhead_city_hall.md
Carmel-inspired Neoclassical Indiana-limestone and red-brick municipal hall for Damhead's
City Centre fountain plaza (`docs/towns/damhead.md:44, 57`):
  * 22.8 x 12.0 m three-storey civic hall (x = -11.4..+11.4, z = -6.2..+5.8): rusticated
    Indiana-limestone ground floor (y = 0.04..4.00 m), warm red-brick upper council floors
    (y = 4.00..10.20 m) with monumental two-storey limestone pilasters & keystoned windows,
    projecting classical limestone cornice, and steep hipped dark-slate roof (y = 12.60 m).
  * Centered octagonal Indiana-limestone & gilded-gold-dome Civic Clock Lantern (y = 12.20..
    16.45 m) with four glowing 10:10 clock faces, open warm-lit lantern drum, two-tier gilded
    dome, and brass flagpole flying Damhead's navy-and-gold municipal banner.
  * Projecting four-column Indiana-limestone front loggia (+Z) carrying a classical entablature
    with blank frieze plaque (`sign_panel`) and triangular pediment, flanked by twin terraced
    limestone boxwood planters, four bronze civic globe lamp posts, and a front-east bronze
    civic notice kiosk (`sign_panel`).
  * Step-free open 2.20 x 2.85 m bronze double doors on both +Z and -Z into a walkable marble
    civic atrium (checkerboard marble floor, limestone & walnut City Clerk counter, twin
    marble staircases to closed council balcony, brass drum chandeliers, and blank agenda board).
  * Origin on ground at middle (y = 0.00 m), +Z fountain-plaza front.
  * Blank `sign_panel` geometry only (zero text). 2 parts: `damhead_city_hall` + `solid-colonly`.

Run with:  python3 art/build.py damhead_city_hall
Writes mods/base/models/damhead_city_hall.glb and art/data/damhead_city_hall_*.
"""
import math
import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build

COLOURS = {
    "limestone": "#e0d9cb",
    "limestone_warm": "#cdc5b3",
    "limestone_dark": "#a9a08f",
    "brick": "#8d3f33",
    "plaza": "#c2bcb0",
    "marble_cream": "#eee9dd",
    "marble_dark": "#565a5e",
    "slate": "#373e46",
    "gold_dome": "#cfa13a",
    "gold_dark": "#ad8228",
    "bronze": "#3a3228",
    "brass": "#d4a842",
    "walnut": "#543724",
    "navy": "#1e324b",
    "hedge": "#345932",
    "glass": "#3c5565",
    "lamp": "#faecb6",
    "clock_face": "#f7f3e8",
    "iron": "#292e35",
    "sign_panel": "#f2ede2",
}


class CityHallBuild(Build):
    def __init__(self, name, mats):
        super().__init__(name)
        self.mats = mats
        self.first = mats["limestone"]

    def _m(self, mat):
        return self.mats[mat] if isinstance(mat, str) else mat

    def box(self, c, s, material, solid=False, seen=True):
        super().box(c, s, self._m(material), solid=solid, seen=seen)

    def beam(self, a, b, width, height, material, solid=False, seen=True):
        super().beam(a, b, width, height, self._m(material), solid=solid, seen=seen)

    def gable(self, c, s, rise, material, ridge="x", ends=None, solid=True):
        super().gable(c, s, rise, self._m(material), ridge=ridge, ends=self._m(ends) if ends else None, solid=solid)

    def prism(self, bottom, top, material, solid=True):
        self.seen.prism(bottom, top, self._m(material))
        if solid and self.solid is not None:
            self.solid.prism(bottom, top, self.first)

    def oct_frustum(self, r0, r1, y0, y1, material, solid=False, seen=True, cx=0.0, cz=0.0):
        self.first = self.first or self._m(material)
        for part in self._parts(solid, seen):
            mat = self._m(material) if part is self.seen else self.first
            slot = part._slot(mat)
            lo = []
            hi = []
            for k in range(8):
                phi = (2 * k + 1) * math.pi / 8.0
                c, s = math.cos(phi), math.sin(phi)
                lo.append(part._v(cx + r0 * c, -cz + r0 * s, y0))
                hi.append(part._v(cx + r1 * c, -cz + r1 * s, y1))
            for ring in (lo[::-1], hi):
                f = part.bm.faces.new(ring)
                f.material_index = slot
            for i in range(8):
                j = (i + 1) % 8
                f = part.bm.faces.new((lo[i], lo[j], hi[j], hi[i]))
                f.material_index = slot


def _seg(b, axis, fixed, a0, a1, y0, y1, thick, mat, solid=True):
    am = 0.5 * (a0 + a1)
    al = a1 - a0
    ym = 0.5 * (y0 + y1)
    yh = y1 - y0
    if al < 0.03 or yh < 0.03:
        return
    if axis == "x":
        b.box((am, ym, fixed), (al, yh, thick), mat, solid=solid)
    else:
        b.box((fixed, ym, am), (thick, yh, al), mat, solid=solid)


def _wall_with_openings(b, axis, fixed, lo, hi, y0, y1, thick, mat, openings, solid=True):
    ops = sorted(openings, key=lambda o: o[0])
    cur = lo
    for a0, a1, oy0, oy1 in ops:
        if a0 > cur + 0.01:
            _seg(b, axis, fixed, cur, a0, y0, y1, thick, mat, solid)
        if oy0 > y0 + 0.01:
            _seg(b, axis, fixed, a0, a1, y0, oy0, thick, mat, solid)
        if oy1 < y1 - 0.01:
            _seg(b, axis, fixed, a0, a1, oy1, y1, thick, mat, solid)
        cur = a1
    if cur < hi - 0.01:
        _seg(b, axis, fixed, cur, hi, y0, y1, thick, mat, solid)


def _civic_window(b, axis, face_coord, center, y0, y1, width, sign_out=1.0):
    """Proud bronze-framed classical civic window with limestone sill, lintel & keystone."""
    ym = 0.5 * (y0 + y1)
    h = y1 - y0
    out = face_coord + sign_out * 0.04
    out_t = face_coord + sign_out * 0.07
    if axis == "x":
        b.box((center, y0 - 0.07, out_t), (width + 0.28, 0.14, 0.16), "limestone", solid=False)
        b.box((center, y1 + 0.10, out_t), (width + 0.34, 0.20, 0.16), "limestone", solid=False)
        b.box((center, y1 + 0.12, out_t + sign_out * 0.03), (0.28, 0.28, 0.10), "limestone_warm", solid=False)
        b.box((center, ym, out), (width, h, 0.05), "glass", solid=False)
        for sx in (-1, 1):
            b.box((center + sx * (width * 0.5 - 0.045), ym, out_t), (0.09, h, 0.06), "bronze", solid=False)
        for sy in (y0 + 0.045, y1 - 0.045, ym):
            b.box((center, sy, out_t), (width, 0.07, 0.06), "bronze", solid=False)
        b.box((center, ym, out_t), (0.06, h, 0.06), "bronze", solid=False)
    else:
        b.box((out_t, y0 - 0.07, center), (0.16, 0.14, width + 0.28), "limestone", solid=False)
        b.box((out_t, y1 + 0.10, center), (0.16, 0.20, width + 0.34), "limestone", solid=False)
        b.box((out_t + sign_out * 0.03, y1 + 0.12, center), (0.10, 0.28, 0.28), "limestone_warm", solid=False)
        b.box((out, ym, center), (0.05, h, width), "glass", solid=False)
        for sz in (-1, 1):
            b.box((out_t, ym, center + sz * (width * 0.5 - 0.045)), (0.06, h, 0.09), "bronze", solid=False)
        for sy in (y0 + 0.045, y1 - 0.045, ym):
            b.box((out_t, sy, center), (0.06, 0.07, width), "bronze", solid=False)
        b.box((out_t, ym, center), (0.06, h, 0.06), "bronze", solid=False)


def _civic_lamp(b, x, z):
    b.box((x, 0.28, z), (0.40, 0.56, 0.40), "limestone_dark", solid=True)
    b.box((x, 1.98, z), (0.11, 2.90, 0.11), "bronze", solid=True)
    b.box((x, 3.44, z), (0.22, 0.10, 0.22), "brass", solid=False)
    b.box((x, 3.70, z), (0.38, 0.40, 0.38), "lamp", solid=False)
    b.box((x, 3.94, z), (0.24, 0.09, 0.24), "bronze", solid=False)


def build():
    oc.reset()
    shiny = ("glass", "brass", "lamp", "gold_dome", "marble_cream")
    mats = {k: oc.mat(k, v, rough=0.26 if k in shiny else 0.90) for k, v in COLOURS.items()}
    for role, col, strength in (
        ("glass", (0.44, 0.60, 0.72, 1.0), 0.15),
        ("lamp", (1.00, 0.92, 0.66, 1.0), 1.90),
    ):
        bsdf = mats[role].node_tree.nodes.get("Principled BSDF")
        for inp in ("Emission Color", "Emission"):
            if inp in bsdf.inputs:
                bsdf.inputs[inp].default_value = col
                break
        if "Emission Strength" in bsdf.inputs:
            bsdf.inputs["Emission Strength"].default_value = strength

    b = CityHallBuild("damhead_city_hall", mats)

    FLOOR_Y = 0.04
    BASE_Y = 4.00
    EAVE_Y = 10.20
    RIDGE_Y = 12.60
    WT = 0.44

    # Main Hall Footprint: x = -11.40..+11.40 (22.8 m), z = -6.20..+5.80 (12.0 m)
    HX0, HX1 = -11.40, 11.40
    HZ0, HZ1 = -6.20, 5.80
    HCZ = 0.5 * (HZ0 + HZ1)  # -0.20
    HW = HX1 - HX0           # 22.80
    HD = HZ1 - HZ0           # 12.00

    # ── 1. Travertine Fountain-Plaza Apron & Walkable Marble Atrium Floor ─────────
    b.box((0.0, 0.02, 1.10), (24.8, 0.04, 17.6), "plaza", solid=True)
    b.box((0.0, 0.035, HCZ), (HW - 0.80, 0.03, HD - 0.80), "marble_cream", solid=True)
    # Decorative marble atrium carpet runner strip
    b.box((0.0, 0.042, HCZ), (3.40, 0.015, HD - 1.40), "marble_dark", solid=False)

    # ── 2. Ground Rusticated Limestone Base (y = 0.04..4.00 m) & Upper Red-Brick Floors (4.00..10.20 m) ─
    # Front (+Z) & Rear (-Z) walls: open 2.20 x 2.85 m walk-through civic doorways (-1.10..+1.10)
    _wall_with_openings(b, "x", HZ1 - WT * 0.5, HX0, HX1, FLOOR_Y, BASE_Y, WT, "limestone", openings=[(-1.10, 1.10, FLOOR_Y, 2.89)])
    _wall_with_openings(b, "x", HZ0 + WT * 0.5, HX0, HX1, FLOOR_Y, BASE_Y, WT, "limestone", openings=[(-1.10, 1.10, FLOOR_Y, 2.89)])
    b.box((HX0 + WT * 0.5, 0.5 * (FLOOR_Y + BASE_Y), HCZ), (WT, BASE_Y - FLOOR_Y, HD), "limestone", solid=True)
    b.box((HX1 - WT * 0.5, 0.5 * (FLOOR_Y + BASE_Y), HCZ), (WT, BASE_Y - FLOOR_Y, HD), "limestone", solid=True)

    # Rusticated horizontal stone joint courses along ground podium
    for ry in (0.95, 1.85, 2.75, 3.55):
        b.box((HX0 - 0.03, ry, HCZ), (0.08, 0.07, HD + 0.08), "limestone_dark", solid=False)
        b.box((HX1 + 0.03, ry, HCZ), (0.08, 0.07, HD + 0.08), "limestone_dark", solid=False)
    # Heavy limestone belt cornice at y = 4.00 m
    b.box((0.0, BASE_Y, HCZ), (HW + 0.36, 0.28, HD + 0.36), "limestone_warm", solid=False)

    # Upper red-brick council floors (y = 4.00..10.20 m)
    b.box((0.0, 0.5 * (BASE_Y + EAVE_Y), HZ1 - WT * 0.5), (HW, EAVE_Y - BASE_Y, WT), "brick", solid=True)
    b.box((0.0, 0.5 * (BASE_Y + EAVE_Y), HZ0 + WT * 0.5), (HW, EAVE_Y - BASE_Y, WT), "brick", solid=True)
    b.box((HX0 + WT * 0.5, 0.5 * (BASE_Y + EAVE_Y), HCZ), (WT, EAVE_Y - BASE_Y, HD), "brick", solid=True)
    b.box((HX1 - WT * 0.5, 0.5 * (BASE_Y + EAVE_Y), HCZ), (WT, EAVE_Y - BASE_Y, HD), "brick", solid=True)

    # Monumental two-storey Indiana-limestone pilasters framing upper brick elevations (y = 4.10..10.05 m)
    for px in (-11.00, -8.00, -5.00, -2.00, 2.00, 5.00, 8.00, 11.00):
        b.box((px, 7.08, HZ1 + 0.08), (0.60, 5.95, 0.20), "limestone", solid=False)
        b.box((px, 9.95, HZ1 + 0.12), (0.76, 0.28, 0.26), "limestone_warm", solid=False)
        b.box((px, 7.08, HZ0 - 0.08), (0.60, 5.95, 0.20), "limestone", solid=False)
        b.box((px, 9.95, HZ0 - 0.12), (0.76, 0.28, 0.26), "limestone_warm", solid=False)
    for pz in (-5.80, -2.10, 1.70, 5.40):
        for sx in (-1, 1):
            b.box((sx * (11.40 + 0.08), 7.08, pz), (0.20, 5.95, 0.60), "limestone", solid=False)
            b.box((sx * (11.40 + 0.12), 9.95, pz), (0.26, 0.28, 0.76), "limestone_warm", solid=False)

    # Proud bronze-framed ground & upper council-chamber windows
    for wx in (-9.50, -6.50, -3.50, 3.50, 6.50, 9.50):
        _civic_window(b, "x", HZ1, wx, 1.15, 3.05, 1.50, sign_out=1.0)
        _civic_window(b, "x", HZ0, wx, 1.15, 3.05, 1.50, sign_out=-1.0)
        _civic_window(b, "x", HZ1, wx, 4.70, 6.65, 1.50, sign_out=1.0)
        _civic_window(b, "x", HZ0, wx, 4.70, 6.65, 1.50, sign_out=-1.0)
        _civic_window(b, "x", HZ1, wx, 7.35, 9.25, 1.50, sign_out=1.0)
        _civic_window(b, "x", HZ0, wx, 7.35, 9.25, 1.50, sign_out=-1.0)
    # Center upper council-chamber tall window over front & rear entries
    _civic_window(b, "x", HZ1, 0.0, 4.75, 9.15, 2.20, sign_out=1.0)
    _civic_window(b, "x", HZ0, 0.0, 4.75, 9.15, 2.20, sign_out=-1.0)
    for wz in (-3.95, -0.20, 3.55):
        for sx in (-1, 1):
            _civic_window(b, "z", sx * 11.40, wz, 1.15, 3.05, 1.65, sign_out=sx)
            _civic_window(b, "z", sx * 11.40, wz, 4.70, 6.65, 1.65, sign_out=sx)
            _civic_window(b, "z", sx * 11.40, wz, 7.35, 9.25, 1.65, sign_out=sx)

    # Bronze doorway frames & pinned-open doors (+Z & -Z)
    for sz, fz in ((1.0, HZ1), (-1.0, HZ0)):
        b.box((0.0, 2.98, fz + sz * 0.04), (2.60, 0.22, WT + 0.10), "bronze", solid=False)
        for dx in (-1.10, 1.10):
            b.box((dx, 1.46, fz - sz * 0.14), (0.12, 2.86, 0.34), "bronze", solid=False)

    # ── 3. Classical Cornice, Hipped Dark-Slate Roof & Octagonal Gilded-Dome Lantern ─
    b.box((0.0, EAVE_Y + 0.10, HCZ), (HW + 0.96, 0.38, HD + 0.96), "limestone", solid=True)
    b.box((0.0, EAVE_Y + 0.34, HCZ), (HW + 1.16, 0.18, HD + 1.16), "limestone_warm", solid=False)
    # Steep hipped dark-slate roof prism (y = 10.28..12.60 m)
    b.prism((0.0, -HCZ, EAVE_Y + 0.22, HW + 0.88, HD + 0.88), (0.0, -HCZ, RIDGE_Y, 10.80, 0.45), "slate", solid=True)

    # Centered Octagonal Limestone & Gilded-Gold-Dome Civic Clock Lantern (y = 12.15..16.50 m)
    b.box((0.0, 12.82, HCZ), (3.40, 1.36, 3.40), "limestone", solid=True)
    b.box((0.0, 13.56, HCZ), (3.64, 0.18, 3.64), "limestone_warm", solid=False)
    # Four glowing 10:10 civic clock faces on +Z, -Z, +X, -X
    for sz in (-1, 1):
        b.box((0.0, 12.90, HCZ + sz * 1.73), (1.16, 1.16, 0.05), "clock_face", solid=False)
        b.box((0.0, 12.90, HCZ + sz * 1.76), (0.07, 0.42, 0.04), "iron", solid=False)
        b.box((0.18, 12.90, HCZ + sz * 1.76), (0.34, 0.06, 0.04), "iron", solid=False)
    for sx in (-1, 1):
        b.box((sx * 1.73, 12.90, HCZ), (0.05, 1.16, 1.16), "clock_face", solid=False)
        b.box((sx * 1.76, 12.90, HCZ), (0.04, 0.42, 0.07), "iron", solid=False)
    # Warm-lit octagonal open lantern drum (y = 13.64..14.72 m) with 8 limestone piers
    b.oct_frustum(1.42, 1.42, 13.64, 14.68, "lamp", solid=True, cx=0.0, cz=HCZ)
    for k in range(8):
        phi = (2 * k + 1) * math.pi / 8.0
        b.box((1.50 * math.cos(phi), 14.16, HCZ - 1.50 * math.sin(phi)), (0.20, 1.08, 0.20), "limestone", solid=False)
    b.oct_frustum(1.66, 1.66, 14.64, 14.80, "limestone_warm", solid=False, cx=0.0, cz=HCZ)
    # Two-tier smooth GILDED GOLD civic dome (y = 14.78..15.88 m) + brass flagpole & municipal banner!
    b.oct_frustum(1.56, 1.10, 14.78, 15.38, "gold_dome", solid=True, cx=0.0, cz=HCZ)
    b.oct_frustum(1.10, 0.22, 15.38, 15.88, "gold_dark", solid=True, cx=0.0, cz=HCZ)
    b.box((0.0, 16.52, HCZ), (0.07, 1.38, 0.07), "brass", solid=False)
    b.box((0.0, 17.22, HCZ), (0.18, 0.18, 0.18), "brass", solid=False)
    b.box((0.72, 16.82, HCZ), (1.36, 0.62, 0.04), "navy", solid=False)
    b.box((0.72, 16.82, HCZ), (1.38, 0.16, 0.05), "gold_dome", solid=False)

    # ── 4. Projecting Four-Column Limestone Front Loggia, Planters & Notice Kiosk (+Z) ──
    PORT_Z = 8.20
    PORT_W = 11.40
    for px in (-4.80, -1.85, 1.85, 4.80):
        b.box((px, 0.42, PORT_Z), (0.96, 0.76, 0.96), "limestone_warm", solid=True)
        b.oct_frustum(0.38, 0.33, 0.80, 9.05, "limestone", solid=True, cx=px, cz=PORT_Z)
        b.box((px, 9.22, PORT_Z), (0.92, 0.32, 0.92), "limestone_warm", solid=False)
    # Classical entablature & triangular pediment (flush Z with portico)
    b.box((0.0, 9.72, 7.10), (PORT_W, 0.96, 2.86), "limestone", solid=True)
    b.box((0.0, 10.22, 7.10), (PORT_W + 0.36, 0.20, 3.12), "limestone_warm", solid=False)
    b.gable((0.0, 10.30, 7.10), (PORT_W + 0.18, 2.88), 2.25, "slate", ridge="z", ends="limestone", solid=True)
    # Blank Civic Frieze Plaque (`sign_panel` 1) centered cleanly proud on portico entablature!
    b.box((0.0, 9.72, 8.56), (6.78, 0.72, 0.07), "limestone_warm", solid=False)
    b.box((0.0, 9.72, 8.61), (6.60, 0.60, 0.05), "sign_panel", solid=False)

    # Twin terraced limestone plaza planters with manicured boxwood hedges & 4 bronze globe lamps
    for sx in (-1, 1):
        b.box((sx * 8.65, 0.36, 7.55), (4.60, 0.66, 2.10), "limestone_warm", solid=True)
        b.box((sx * 8.65, 0.72, 7.55), (4.76, 0.08, 2.26), "limestone", solid=False)
        b.box((sx * 8.65, 0.94, 7.55), (4.10, 0.48, 1.65), "hedge", solid=False)
    for lx, lz in ((-11.6, 8.95), (-6.0, 8.95), (6.0, 8.95), (11.6, 8.95)):
        _civic_lamp(b, lx, lz)

    # Front-east Bronze Illuminated Civic Notice & Agenda Kiosk (`sign_panel` 2)
    KX, KZ = 8.65, 9.15
    for dx in (-0.72, 0.72):
        b.box((KX + dx, 1.05, KZ), (0.12, 2.04, 0.12), "bronze", solid=True)
    b.box((KX, 1.48, KZ), (1.64, 1.12, 0.12), "bronze", solid=True)
    b.box((KX, 1.48, KZ + 0.07), (1.48, 0.96, 0.04), "sign_panel", solid=False)
    b.box((KX, 2.10, KZ), (1.82, 0.12, 0.32), "bronze", solid=False)

    # ── 5. Walkable Marble Civic Atrium Interior (FLOOR_Y = 0.04 m) ──────────────
    # Curved/faceted limestone & walnut City Clerk service counter (west side of atrium)
    b.box((-5.60, 0.58, HCZ), (1.30, 1.08, 4.60), "walnut", solid=True)
    b.box((-5.60, 1.14, HCZ), (1.44, 0.09, 4.74), "limestone", solid=False)
    # Twin marble staircases along east interior wall rising to closed council gallery balcony
    b.box((8.80, 4.05, HCZ), (3.80, 0.24, 10.6), "marble_cream", solid=True)
    for i in range(9):
        sy = 0.22 + i * 0.40
        sz = 3.20 - i * 0.44
        b.box((7.90, sy * 0.5, sz), (2.00, sy, 0.46), "marble_cream", solid=(i < 2))
    # Hanging brass atrium drum chandeliers
    for lz in (-2.20, 1.80):
        b.box((0.0, 8.40, lz), (0.08, 3.20, 0.08), "brass", solid=False)
        b.oct_frustum(1.05, 1.05, 6.55, 6.95, "lamp", solid=False, cx=0.0, cz=lz)
    # Blank interior council-agenda board (`sign_panel` 3) on east pier
    b.box((10.90, 2.00, HCZ), (0.08, 1.22, 1.92), "bronze", solid=False)
    b.box((10.84, 2.00, HCZ), (0.04, 1.10, 1.78), "sign_panel", solid=False)

    # ── Export & preview (hide solid-colonly before rendering previews) ──────────
    notes = (
        "Damhead City Centre Neoclassical Municipal Hall: rusticated Indiana-limestone base, "
        "red-brick pilastered council floors, 4-column limestone pediment loggia & blank frieze "
        "plaque, octagonal clock lantern with gilded gold dome & municipal banner, plaza planters "
        "& notice kiosk, and walkable marble civic atrium with City Clerk counter."
    )
    record = oc.export(b.name, [b.seen, b.solid], notes=notes)
    col_obj = bpy.data.objects.get("solid-colonly")
    if col_obj is not None:
        col_obj.hide_render = True
        col_obj.hide_viewport = True
    oc.preview(b.name, record["size_m"])


if __name__ == "__main__":
    build()
