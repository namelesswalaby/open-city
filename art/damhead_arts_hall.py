"""Standing List Round 11: Damhead Performing Arts Hall (`damhead_arts_hall`).

Design sheet: staging/gemini/design_damhead_arts_hall.md
Flagship City Centre Neoclassical Indiana-limestone performing arts and concert hall
(`docs/towns/damhead.md:44, 48, 57, 104`):
  * 26.0 x 17.0 m Indiana-limestone main hall (parapet y = 11.80 m) with rusticated ground
    podium, monumental upper pilasters, bronze-framed gallery windows, dentil cornice, and
    continuous rooftop stone balustrade parapet; stepped rear stagehouse & backstage bay (-Z).
  * 18.8 x 3.4 m six-column classical front portico (+Z) with triangular pediment, blank
    frieze plaque (`sign_panel`), bronze & warm-lit marquee canopy with blank signboard
    (`sign_panel`), flanking illuminated playbill poster cases (`sign_panel`), limestone
    hedged planters, and four tall bronze civic globe lamps.
  * Soaring 12-sided Indiana-limestone acoustic rotunda drum (y = 11.40..13.85 m) with
    clerestory windows, 3-tier smooth verdigris-copper dome (y = 13.85..17.05 m), glowing
    bronze lantern cupola, and gilded spire finial reaching y = 18.65 m.
  * Step-free flush entry (`FLOOR_Y = 0.04 m`) via three open bronze portico doorways into
    a walkable grand marble lobby with curved walnut-and-brass box office, sweeping twin
    marble-and-brass dress-circle staircases (closed upper gallery), velvet-roped auditorium
    portals, warm overhead chandeliers, and interior blank playbill boards.
  * Origin on ground at middle (y = 0.00 m), +Z fountain-plaza portico front.
  * Blank `sign_panel` geometry only (zero text). 2 parts: `damhead_arts_hall` + `solid-colonly`.

Run with:  python3 art/build.py damhead_arts_hall
Writes mods/base/models/damhead_arts_hall.glb and art/data/damhead_arts_hall_*.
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
    "limestone": "#dfd8ca",
    "limestone_warm": "#cec6b5",
    "limestone_dark": "#a9a08f",
    "plaza": "#c4beb2",
    "marble_cream": "#ebe6da",
    "marble_warm": "#b88d6e",
    "copper": "#4f8676",
    "copper_dark": "#396458",
    "slate": "#3a4048",
    "bronze": "#3d3328",
    "brass": "#cfa542",
    "glass": "#3c5463",
    "walnut": "#543825",
    "velvet_red": "#7a2326",
    "hedge": "#385934",
    "lamp": "#faecb6",
    "sign_panel": "#f2ede2",
}


class HallBuild(Build):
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

    def slab(self, outline, y0, y1, material, solid=False, seen=True, top_y=None, bottom_y=None):
        super().slab(outline, y0, y1, self._m(material), solid=solid, seen=seen, top_y=top_y, bottom_y=bottom_y)

    def gable(self, c, s, rise, material, ridge="x", ends=None, solid=True):
        super().gable(c, s, rise, self._m(material), ridge=ridge, ends=self._m(ends) if ends else None, solid=solid)

    def ngon_frustum(self, n, r0, r1, y0, y1, material, solid=False, seen=True, cx=0.0, cz=0.0):
        """Watertight n-sided frustum (CCW in Blender XY)."""
        self.first = self.first or self._m(material)
        for part in self._parts(solid, seen):
            mat = self._m(material) if part is self.seen else self.first
            slot = part._slot(mat)
            lo = []
            hi = []
            for k in range(n):
                phi = (2 * k + 1) * math.pi / n
                c, s = math.cos(phi), math.sin(phi)
                lo.append(part._v(cx + r0 * c, -cz + r0 * s, y0))
                hi.append(part._v(cx + r1 * c, -cz + r1 * s, y1))
            for ring in (lo[::-1], hi):
                f = part.bm.faces.new(ring)
                f.material_index = slot
            for i in range(n):
                j = (i + 1) % n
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


def _proud_window(b, axis, face_coord, center, y0, y1, width, sign_out=1.0):
    """Proud bronze-framed classical concert-hall window mounted cleanly outside limestone wall."""
    ym = 0.5 * (y0 + y1)
    h = y1 - y0
    out = face_coord + sign_out * 0.04
    out_trim = face_coord + sign_out * 0.09
    if axis == "x":
        # Limestone sill, lintel & keystone
        b.box((center, y0 - 0.08, out_trim), (width + 0.36, 0.16, 0.22), "limestone_warm", solid=False)
        b.box((center, y1 + 0.12, out_trim), (width + 0.42, 0.24, 0.22), "limestone_warm", solid=False)
        b.box((center, y1 + 0.14, out_trim + sign_out * 0.05), (0.34, 0.36, 0.14), "limestone", solid=False)
        # Proud glass backing + bronze frame & grid mullions
        b.box((center, ym, out), (width, h, 0.05), "glass", solid=False)
        for sx in (-1, 1):
            b.box((center + sx * (width * 0.5 - 0.05), ym, out + sign_out * 0.025), (0.10, h, 0.07), "bronze", solid=False)
        for sy in (y0 + 0.05, y1 - 0.05, y0 + h * 0.34, y0 + h * 0.68):
            b.box((center, sy, out + sign_out * 0.025), (width, 0.08, 0.07), "bronze", solid=False)
        b.box((center, ym, out + sign_out * 0.025), (0.07, h, 0.07), "bronze", solid=False)
    else:
        b.box((out_trim, y0 - 0.08, center), (0.22, 0.16, width + 0.36), "limestone_warm", solid=False)
        b.box((out_trim, y1 + 0.12, center), (0.22, 0.24, width + 0.42), "limestone_warm", solid=False)
        b.box((out_trim + sign_out * 0.05, y1 + 0.14, center), (0.14, 0.36, 0.34), "limestone", solid=False)
        b.box((out, ym, center), (0.05, h, width), "glass", solid=False)
        for sz in (-1, 1):
            b.box((out + sign_out * 0.025, ym, center + sz * (width * 0.5 - 0.05)), (0.07, h, 0.10), "bronze", solid=False)
        for sy in (y0 + 0.05, y1 - 0.05, y0 + h * 0.34, y0 + h * 0.68):
            b.box((out + sign_out * 0.025, sy, center), (0.07, 0.08, width), "bronze", solid=False)
        b.box((out + sign_out * 0.025, ym, center), (0.07, h, 0.07), "bronze", solid=False)


def _civic_lamp(b, x, z):
    """Tall ornamental bronze civic globe lamp post."""
    b.box((x, 0.28, z), (0.42, 0.56, 0.42), "limestone_dark", solid=True)
    b.box((x, 2.05, z), (0.12, 3.05, 0.12), "bronze", solid=True)
    b.box((x, 3.56, z), (0.24, 0.12, 0.24), "brass", solid=False)
    b.box((x, 3.84, z), (0.42, 0.44, 0.42), "lamp", solid=False)
    b.box((x, 4.10, z), (0.26, 0.10, 0.26), "bronze", solid=False)


def build():
    oc.reset()
    shiny = ("glass", "brass", "lamp", "copper", "marble_cream")
    mats = {k: oc.mat(k, v, rough=0.28 if k in shiny else 0.90) for k, v in COLOURS.items()}
    for role, col, strength in (
        ("glass", (0.44, 0.60, 0.72, 1.0), 0.15),
        ("lamp", (1.00, 0.92, 0.66, 1.0), 1.85),
    ):
        bsdf = mats[role].node_tree.nodes.get("Principled BSDF")
        for inp in ("Emission Color", "Emission"):
            if inp in bsdf.inputs:
                bsdf.inputs[inp].default_value = col
                break
        if "Emission Strength" in bsdf.inputs:
            bsdf.inputs["Emission Strength"].default_value = strength

    b = HallBuild("damhead_arts_hall", mats)

    FLOOR_Y = 0.04
    EAVE_Y = 10.80
    PARAPET_Y = 11.75
    WT = 0.48

    # Main Hall Footprint: x = -13.0..+13.0 (26.0 m), z = -9.5..+7.5 (17.0 m)
    HX0, HX1 = -13.0, 13.0
    HZ0, HZ1 = -9.5, 7.5
    HCX = 0.0
    HCZ = 0.5 * (HZ0 + HZ1)  # -1.0
    HW = HX1 - HX0           # 26.0
    HD = HZ1 - HZ0           # 17.0

    # ── 1. Travertine Entrance Plaza & Flanking Landscaped Planters ───────────────
    b.box((0.0, 0.02, 1.40), (28.2, 0.04, 23.0), "plaza", solid=True)
    # Walkable patterned marble interior lobby floor (z = +0.5..+7.3)
    b.box((0.0, 0.03, 4.10), (25.2, 0.04, 6.80), "marble_cream", solid=True)
    for rx in (-6.5, 0.0, 6.5):
        b.box((rx, 0.042, 4.10), (3.4, 0.015, 4.40), "marble_warm", solid=False)

    # Twin front limestone planter beds flanking the grand portico steps (+Z)
    for sx in (-1, 1):
        px = sx * 11.2
        b.box((px, 0.36, 10.0), (4.6, 0.68, 2.8), "limestone_warm", solid=True)
        b.box((px, 0.72, 10.0), (4.76, 0.09, 2.96), "limestone", solid=False)
        b.box((px, 0.96, 10.0), (4.1, 0.52, 2.3), "hedge", solid=False)
    # Four tall bronze civic globe lamp posts framing the front plaza
    for lx, lz in ((-13.4, 11.9), (-8.8, 11.9), (8.8, 11.9), (13.4, 11.9)):
        _civic_lamp(b, lx, lz)

    # ── 2. Main Neoclassical Indiana-Limestone Hall Walls (y = 0.04..10.80 m) ────
    # Front (+Z) wall with 3 open bronze portico lobby doorways (center 2.40 m, flanking 1.60 m)
    _wall_with_openings(
        b, "x", HZ1 - WT * 0.5, HX0, HX1, FLOOR_Y, EAVE_Y, WT, "limestone",
        openings=[
            (-5.40, -3.80, FLOOR_Y, 2.90),
            (-1.20, 1.20, FLOOR_Y, 3.10),
            (3.80, 5.40, FLOOR_Y, 2.90),
        ],
    )
    # West (-X), East (+X), and Rear (-Z) solid limestone hall shells (walkable lobby ends at z = +0.50)
    b.box((HX0 + WT * 0.5, 0.5 * (FLOOR_Y + EAVE_Y), HCZ), (WT, EAVE_Y - FLOOR_Y, HD), "limestone", solid=True)
    b.box((HX1 - WT * 0.5, 0.5 * (FLOOR_Y + EAVE_Y), HCZ), (WT, EAVE_Y - FLOOR_Y, HD), "limestone", solid=True)
    b.box((0.0, 0.5 * (FLOOR_Y + EAVE_Y), HZ0 + WT * 0.5), (HW, EAVE_Y - FLOOR_Y, WT), "limestone", solid=True)

    # Rusticated stone podium band (y = 0.04..3.55 m) & belt course around side/rear/outer front wings
    for ry in (0.70, 1.45, 2.20, 2.95):
        b.box((HX0 - 0.04, ry, HCZ), (0.08, 0.08, HD + 0.10), "limestone_dark", solid=False)
        b.box((HX1 + 0.04, ry, HCZ), (0.08, 0.08, HD + 0.10), "limestone_dark", solid=False)
        b.box((0.0, ry, HZ0 - 0.04), (HW + 0.10, 0.08, 0.08), "limestone_dark", solid=False)
    # Horizontal belt course at y = 3.60 m
    b.box((0.0, 3.60, HCZ), (HW + 0.28, 0.22, HD + 0.28), "limestone_warm", solid=False)

    # Monumental upper limestone pilasters along +Z, -X, +X, -Z (y = 3.60..10.60 m)
    for px in (-12.5, -9.2, -6.2, -3.0, 3.0, 6.2, 9.2, 12.5):
        b.box((px, 7.10, HZ1 + 0.08), (0.68, 7.00, 0.20), "limestone_warm", solid=False)
        b.box((px, 10.42, HZ1 + 0.12), (0.86, 0.34, 0.28), "limestone", solid=False)
    for px in (-12.5, -8.4, -4.2, 0.0, 4.2, 8.4, 12.5):
        b.box((px, 7.10, HZ0 - 0.08), (0.68, 7.00, 0.20), "limestone_warm", solid=False)
        b.box((px, 10.42, HZ0 - 0.12), (0.86, 0.34, 0.28), "limestone", solid=False)
    for pz in (-9.0, -5.0, -1.0, 3.0, 7.0):
        for sx in (-1, 1):
            b.box((sx * (13.0 + 0.08), 7.10, pz), (0.20, 7.00, 0.68), "limestone_warm", solid=False)
            b.box((sx * (13.0 + 0.12), 10.42, pz), (0.28, 0.34, 0.86), "limestone", solid=False)

    # Proud bronze-framed concert hall gallery windows (upper level y = 4.60..9.20 m + ground side bays)
    for wx in (-10.85, -7.70, -4.60, 0.0, 4.60, 7.70, 10.85):
        _proud_window(b, "x", HZ1, wx, 5.10, 9.20, 1.85, sign_out=1.0)
    for wx in (-10.85, 10.85):
        _proud_window(b, "x", HZ1, wx, 0.90, 3.00, 1.85, sign_out=1.0)
    for wz in (-7.0, -3.0, 1.0, 5.0):
        _proud_window(b, "z", HX0, wz, 4.70, 9.20, 2.00, sign_out=-1.0)
        _proud_window(b, "z", HX1, wz, 4.70, 9.20, 2.00, sign_out=1.0)
        _proud_window(b, "z", HX0, wz, 0.95, 3.00, 1.90, sign_out=-1.0)
        _proud_window(b, "z", HX1, wz, 0.95, 3.00, 1.90, sign_out=1.0)
    # Rear (-Z) upper acoustic gallery blind windows + backstage loading bay canopy
    for wx in (-10.45, -6.30, 6.30, 10.45):
        _proud_window(b, "x", HZ0, wx, 5.20, 8.80, 1.80, sign_out=-1.0)
    # Rear stage-door & scenery loading dock bay (-Z center)
    b.box((0.0, 2.10, HZ0 - 0.05), (4.60, 3.90, 0.12), "bronze", solid=False)
    b.box((0.0, 4.18, HZ0 - 0.85), (5.40, 0.24, 1.70), "bronze", solid=True)
    b.box((-2.40, 2.05, HZ0 - 1.55), (0.18, 4.05, 0.18), "bronze", solid=True)
    b.box((2.40, 2.05, HZ0 - 1.55), (0.18, 4.05, 0.18), "bronze", solid=True)

    # Projecting classical cornice, dentil blocks & rooftop limestone balustrade parapet
    b.box((0.0, EAVE_Y, HCZ), (HW + 0.88, 0.44, HD + 0.88), "limestone_warm", solid=True)
    b.box((0.0, EAVE_Y + 0.28, HCZ), (HW + 1.12, 0.22, HD + 1.12), "limestone", solid=False)
    # Flat roof deck inside parapet
    b.box((0.0, EAVE_Y + 0.12, HCZ), (HW - 0.20, 0.26, HD - 0.20), "slate", solid=True)
    # Continuous perimeter stone parapet balustrade (y = 11.00..11.80 m)
    b.box((0.0, 11.40, HZ1 - 0.16), (HW + 0.16, 0.78, 0.36), "limestone", solid=True)
    b.box((0.0, 11.40, HZ0 + 0.16), (HW + 0.16, 0.78, 0.36), "limestone", solid=True)
    b.box((HX0 + 0.16, 11.40, HCZ), (0.36, 0.78, HD + 0.16), "limestone", solid=True)
    b.box((HX1 - 0.16, 11.40, HCZ), (0.36, 0.78, HD + 0.16), "limestone", solid=True)
    b.box((0.0, PARAPET_Y + 0.08, HZ1 - 0.16), (HW + 0.32, 0.14, 0.48), "limestone_warm", solid=False)
    b.box((0.0, PARAPET_Y + 0.08, HZ0 + 0.16), (HW + 0.32, 0.14, 0.48), "limestone_warm", solid=False)
    b.box((HX0 + 0.16, PARAPET_Y + 0.08, HCZ), (0.48, 0.14, HD + 0.32), "limestone_warm", solid=False)
    b.box((HX1 - 0.16, PARAPET_Y + 0.08, HCZ), (0.48, 0.14, HD + 0.32), "limestone_warm", solid=False)

    # Stepped rear acoustic fly-tower / stagehouse penthouse (z = -9.2..-4.2, y = 11.00..13.20 m)
    b.box((0.0, 12.10, -6.70), (14.4, 2.20, 4.80), "limestone_warm", solid=True)
    b.box((0.0, 13.28, -6.70), (14.8, 0.22, 5.10), "limestone", solid=False)

    # ── 3. Six-Column Classical Portico, Pediment & Bronze Marquee (+Z) ──────────
    PORT_Z = 10.45
    PORT_W = 18.80
    # Six monumental classical columns with a grand wider central bay (+/-3.55 m) clear of the marquee
    col_xs = (-8.50, -6.00, -3.55, 3.55, 6.00, 8.50)
    for cx in col_xs:
        b.box((cx, 0.42, PORT_Z), (1.14, 0.76, 1.14), "limestone_warm", solid=True)
        b.box((cx, 0.88, PORT_Z), (0.96, 0.18, 0.96), "limestone", solid=False)
        b.ngon_frustum(8, 0.43, 0.37, 0.96, 9.45, "limestone", solid=True, cx=cx, cz=PORT_Z)
        b.box((cx, 9.60, PORT_Z), (0.92, 0.30, 0.92), "limestone_warm", solid=False)
        b.box((cx, 9.84, PORT_Z), (1.12, 0.20, 1.12), "limestone", solid=False)

    # Portico entablature & architrave beam (y = 9.92..11.15 m, z = +7.40..+10.95)
    b.box((0.0, 10.54, 9.18), (PORT_W, 1.24, 3.56), "limestone", solid=True)
    b.box((0.0, 10.00, 9.18), (PORT_W + 0.24, 0.18, 3.74), "limestone_warm", solid=False)
    b.box((0.0, 11.16, 9.18), (PORT_W + 0.48, 0.24, 3.92), "limestone_warm", solid=False)

    # Blank Classical Pediment Frieze Plaque (sign_panel 1) cleanly proud on portico frieze
    b.box((0.0, 10.56, 10.99), (9.84, 0.84, 0.08), "limestone_warm", solid=False)
    b.box((0.0, 10.56, 11.04), (9.60, 0.72, 0.05), "sign_panel", solid=False)

    # Triangular classical portico pediment (flush Z with portico entablature, ridge along Z)
    b.gable((0.0, 11.24, 9.18), (PORT_W + 0.20, 3.60), 2.75, "slate", ridge="z", ends="limestone", solid=True)
    # Crisp limestone raking cornice trim along front pediment slopes
    b.beam((-PORT_W * 0.5 - 0.18, 11.24, 11.00), (0.0, 14.02, 11.00), 0.24, 0.28, "limestone_warm", solid=False)
    b.beam((PORT_W * 0.5 + 0.18, 11.24, 11.00), (0.0, 14.02, 11.00), 0.24, 0.28, "limestone_warm", solid=False)
    # Crisp vertical classical relief medallion centered on the pediment tympanum
    b.box((0.0, 12.25, 11.00), (1.30, 1.00, 0.12), "limestone_warm", solid=False)
    b.box((0.0, 12.25, 11.07), (0.86, 0.62, 0.08), "brass", solid=False)

    # Projecting Dark-Bronze & Warm-Lit Theatre Marquee Canopy gliding cleanly between central columns (x = -3.00..+3.00)
    b.box((0.0, 4.24, 9.65), (6.00, 0.68, 4.40), "bronze", solid=True)
    # Slim brass perimeter fascia edge trim only (keeping marquee roof crisp dark bronze)
    b.box((0.0, 4.58, 11.86), (6.12, 0.09, 0.09), "brass", solid=False)
    b.box((0.0, 3.90, 11.86), (6.12, 0.09, 0.09), "brass", solid=False)
    for sx in (-1, 1):
        b.box((sx * 3.02, 4.58, 9.65), (0.09, 0.09, 4.48), "brass", solid=False)
        b.box((sx * 3.02, 3.90, 9.65), (0.09, 0.09, 4.48), "brass", solid=False)
    # Warm glowing recessed soffit light panels underneath marquee
    for lx in (-1.75, 0.0, 1.75):
        b.box((lx, 3.88, 10.35), (1.35, 0.06, 1.40), "lamp", solid=False)
    # Blank Illuminated Marquee Signboard (sign_panel 2) proud on front & side marquee faces
    b.box((0.0, 4.24, 11.88), (5.20, 0.52, 0.05), "sign_panel", solid=False)
    for sx in (-1, 1):
        b.box((sx * 3.03, 4.24, 10.65), (0.05, 0.48, 2.00), "sign_panel", solid=False)

    # Exterior Illuminated Bronze Playbill Poster Cases flanking front doors (sign_panel 3 & 4)
    for sx in (-1, 1):
        px = sx * 2.55
        b.box((px, 1.85, HZ1 + 0.08), (1.36, 1.76, 0.14), "bronze", solid=False)
        b.box((px, 1.85, HZ1 + 0.16), (1.18, 1.56, 0.04), "sign_panel", solid=False)

    # Bronze doorway frames & pinned-open bronze-and-glass lobby doors
    for dx0, dx1, dy1 in ((-5.40, -3.80, 2.90), (-1.20, 1.20, 3.10), (3.80, 5.40, 2.90)):
        dm = 0.5 * (dx0 + dx1)
        dw = dx1 - dx0
        b.box((dx0, dy1 * 0.5, HZ1 - 0.20), (0.10, dy1, 0.42), "bronze", solid=False)
        b.box((dx1, dy1 * 0.5, HZ1 - 0.20), (0.10, dy1, 0.42), "bronze", solid=False)
        b.box((dm, dy1 + 0.08, HZ1 - 0.20), (dw + 0.24, 0.16, 0.46), "bronze", solid=False)

    # ── 4. Soaring 12-Sided Acoustic Rotunda Drum & Verdigris-Copper Dome ────────
    DOME_CZ = -0.20
    # Base limestone plinth 12-gon (y = 11.00..11.65 m)
    b.ngon_frustum(12, 7.65, 7.50, 11.00, 11.65, "limestone_warm", solid=True, cx=0.0, cz=DOME_CZ)
    # Flush 12-sided clerestory drum: lower limestone apron, continuous recessed glass band, upper frieze
    b.ngon_frustum(12, 7.20, 7.20, 11.65, 12.15, "limestone", solid=True, cx=0.0, cz=DOME_CZ)
    b.ngon_frustum(12, 7.05, 7.05, 12.15, 13.45, "glass", solid=True, cx=0.0, cz=DOME_CZ)
    b.ngon_frustum(12, 7.20, 7.20, 13.45, 13.85, "limestone", solid=True, cx=0.0, cz=DOME_CZ)
    # 12 crisp limestone drum piers separating the 12 flush clerestory window bays
    for k in range(12):
        phi = (2 * k + 1) * math.pi / 12.0
        px = 7.12 * math.cos(phi)
        pz = DOME_CZ - 7.12 * math.sin(phi)
        b.box((px, 12.80, pz), (0.62, 1.45, 0.62), "limestone_warm", solid=False)
    # Projecting drum cornice ring
    b.ngon_frustum(12, 7.55, 7.62, 13.78, 14.08, "limestone_warm", solid=True, cx=0.0, cz=DOME_CZ)

    # Smooth 3-tier hemispherical verdigris-copper acoustic dome (y = 14.05..17.15 m)
    b.ngon_frustum(12, 7.35, 6.20, 14.05, 15.20, "copper", solid=True, cx=0.0, cz=DOME_CZ)
    b.ngon_frustum(12, 6.20, 4.10, 15.20, 16.30, "copper_dark", solid=True, cx=0.0, cz=DOME_CZ)
    b.ngon_frustum(12, 4.10, 1.55, 16.30, 17.12, "copper", solid=True, cx=0.0, cz=DOME_CZ)
    # Glowing bronze acoustic lantern cupola & gilded spire finial (y = 17.10..18.68 m)
    b.ngon_frustum(12, 1.62, 1.62, 17.08, 17.24, "bronze", solid=False, cx=0.0, cz=DOME_CZ)
    b.ngon_frustum(12, 1.18, 1.18, 17.24, 17.90, "lamp", solid=True, cx=0.0, cz=DOME_CZ)
    for k in range(6):
        phi = k * math.pi / 3.0
        b.box((1.24 * math.cos(phi), 17.57, DOME_CZ - 1.24 * math.sin(phi)), (0.16, 0.68, 0.16), "bronze", solid=False)
    b.ngon_frustum(12, 1.48, 0.16, 17.88, 18.32, "copper_dark", solid=True, cx=0.0, cz=DOME_CZ)
    b.box((0.0, 18.48, DOME_CZ), (0.08, 0.40, 0.08), "brass", solid=False)
    b.box((0.0, 18.44, DOME_CZ), (0.24, 0.24, 0.24), "brass", solid=False)

    # ── 5. Walkable Grand Marble Lobby Interior (z = +0.50..+7.20 m) ─────────────
    # Solid auditorium rear dividing wall closing off the inner concert hall at z = +0.50 m
    b.box((0.0, 5.40, 0.50), (HW - 0.80, 10.72, 0.44), "limestone_warm", solid=True)
    # Dress-circle mezzanine overlook balcony spanning rear lobby wall (y = 4.20 m)
    b.box((0.0, 4.12, 1.80), (24.8, 0.24, 2.30), "marble_cream", solid=True)
    b.box((0.0, 4.72, 2.90), (24.8, 0.96, 0.16), "brass", solid=False)

    # Curved/faceted walnut-and-brass central Box Office & Concierge desk (z = +2.35)
    b.box((0.0, 0.58, 2.35), (4.60, 1.08, 1.10), "walnut", solid=True)
    b.box((0.0, 1.15, 2.35), (4.76, 0.08, 1.24), "marble_cream", solid=False)
    b.box((0.0, 1.28, 2.35), (4.40, 0.18, 0.08), "brass", solid=False)

    # Twin walnut auditorium portal surrounds with velvet stanchions on rear lobby wall (z = +0.76)
    for ax in (-5.60, 5.60):
        b.box((ax, 1.65, 0.76), (2.80, 3.20, 0.14), "walnut", solid=False)
        b.box((ax, 3.30, 0.80), (3.10, 0.22, 0.20), "brass", solid=False)
        for sx in (-1.35, 1.35):
            b.box((ax + sx, 0.48, 1.35), (0.09, 0.88, 0.09), "brass", solid=False)
        b.box((ax, 0.78, 1.35), (2.60, 0.06, 0.06), "velvet_red", solid=False)

    # Twin sweeping grand marble staircases at east/west lobby ends rising to closed dress circle
    for sx in (-1, 1):
        for i in range(10):
            sy = 0.20 + i * 0.38
            sz = 5.40 - i * 0.36
            b.box((sx * 10.4, sy * 0.5, sz), (2.20, sy, 0.40), "marble_cream", solid=(i < 2))
        b.beam((sx * 9.25, 1.05, 5.55), (sx * 9.25, 4.85, 2.10), 0.10, 0.12, "brass", solid=False)

    # Warm overhead circular brass lobby chandeliers
    for lx in (-6.0, 0.0, 6.0):
        b.box((lx, 9.20, 4.50), (0.08, 3.10, 0.08), "brass", solid=False)
        b.ngon_frustum(8, 1.15, 1.15, 7.55, 7.95, "lamp", solid=False, cx=lx, cz=4.50)
        b.ngon_frustum(8, 1.24, 1.24, 7.92, 8.04, "brass", solid=False, cx=lx, cz=4.50)

    # Interior blank playbill display boards on east/west lobby piers
    for sx in (-1, 1):
        b.box((sx * 12.46, 1.95, 4.60), (0.10, 1.80, 1.44), "bronze", solid=False)
        b.box((sx * 12.40, 1.95, 4.60), (0.04, 1.62, 1.26), "sign_panel", solid=False)

    # ── Export & preview (hide solid-colonly before rendering previews) ──────────
    notes = (
        "Flagship Damhead City Centre Neoclassical Indiana-limestone performing arts hall with "
        "six-column portico, triangular pediment, bronze theatre marquee, 12-sided limestone drum "
        "& verdigris-copper acoustic dome, walkable grand marble lobby, and blank sign panels."
    )
    record = oc.export(b.name, [b.seen, b.solid], notes=notes)
    col_obj = bpy.data.objects.get("solid-colonly")
    if col_obj is not None:
        col_obj.hide_render = True
        col_obj.hide_viewport = True
    oc.preview(b.name, record["size_m"])


if __name__ == "__main__":
    build()
