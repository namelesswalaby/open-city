"""Standing List Round 14: Stanehollow Stone Bakehouse (`stanehollow_bakehouse`).

Design sheet: staging/gemini/design_stanehollow_bakehouse.md
1866 quarry-limestone village bakehouse with projecting wood-fired beehive peel-oven vault
for Stanehollow (`mods/base/lore/city.md:647-663`):
  * 7.8 x 5.6 m coursed grey quarry-limestone bakehouse cottage (x = -4.6..+3.2, z = -2.8..+2.8)
    with alternating dressed stone quoins, split Welsh-slate gable roof, projecting cream
    timber bakery bow window (+Z) displaying golden crusty loaves under a terracotta awning,
    blank bottle-green-framed fascia board (`sign_panel`), and hanging iron baker's trade
    sign (`sign_panel`).
  * Signature projecting rear (-Z) octagonal stone-and-brick wood-fired beehive peel-oven
    dome (x = -0.8, z = -4.0, y = 0.04..3.75 m) with tapered stone-and-brick oven chimney
    rising to y = 8.25 m.
  * Walkable flagged bakehouse interior (`FLOOR_Y = 0.04 m`) via open 1.25 x 2.25 m bottle-
    green shop door (+Z) and east wood-shed door (+X): oak bread counter, loaf racks, flour-
    dusted kneading trough, long wooden bread peel, and glowing brick-arched oven mouth.
  * Attached east open-fronted timber-and-slate cordwood & flour shed (x = +3.2..+6.0) with
    flush sloped stone rear wall, stacked split oak cordwood logs, and linen flour sacks.
  * Origin on ground at middle (y = 0.00 m), +Z village street front, -Z beehive oven rear.
  * Blank `sign_panel` geometry only (zero text). 2 parts: `stanehollow_bakehouse` + `solid-colonly`.

Run with:  python3 art/build.py stanehollow_bakehouse
Writes mods/base/models/stanehollow_bakehouse.glb and art/data/stanehollow_bakehouse_*.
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
    "stone": "#8b8982",
    "stone_dark": "#696761",
    "stone_dressed": "#b7b3a8",
    "flags": "#7e7c74",
    "brick": "#924532",
    "soot": "#222121",
    "oven_glow": "#f26a1b",
    "slate": "#383e45",
    "terracotta": "#a8563c",
    "green": "#234031",
    "cream": "#efe8d8",
    "timber": "#664b33",
    "timber_dark": "#423020",
    "oak": "#a37b4f",
    "firewood": "#7c5c3c",
    "firewood_cut": "#c8aa7a",
    "bread_crust": "#c47d34",
    "flour_white": "#f0ece0",
    "sack": "#d2c7ae",
    "iron": "#282c32",
    "glass": "#3e5665",
    "sign_panel": "#f0ebe0",
}


class BakehouseBuild(Build):
    def __init__(self, name, mats):
        super().__init__(name)
        self.mats = mats
        self.first = mats["stone"]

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


def _stone_window(b, axis, fixed, center, y0, y1, width, wall_thick, sign_out=1.0):
    ym = 0.5 * (y0 + y1)
    h = y1 - y0
    f = 0.07
    if axis == "x":
        b.box((center, y1 + 0.10, fixed + sign_out * 0.03), (width + 0.30, 0.18, wall_thick + 0.08), "stone_dressed", solid=False)
        b.box((center, y0 - 0.06, fixed + sign_out * 0.05), (width + 0.22, 0.11, wall_thick + 0.12), "stone_dressed", solid=False)
        b.box((center, ym, fixed), (width - 0.08, h - 0.08, 0.04), "glass", solid=False)
        for sx in (-1, 1):
            b.box((center + sx * (width * 0.5 - f * 0.5), ym, fixed), (f, h, wall_thick * 0.55), "cream", solid=False)
        for sy in (y0 + f * 0.5, y1 - f * 0.5, ym):
            b.box((center, sy, fixed), (width, 0.05, wall_thick * 0.55), "cream", solid=False)
        b.box((center, ym, fixed), (0.045, h - 0.08, 0.07), "cream", solid=False)
    else:
        b.box((fixed + sign_out * 0.03, y1 + 0.10, center), (wall_thick + 0.08, 0.18, width + 0.30), "stone_dressed", solid=False)
        b.box((fixed + sign_out * 0.05, y0 - 0.06, center), (wall_thick + 0.12, 0.11, width + 0.22), "stone_dressed", solid=False)
        b.box((fixed, ym, center), (0.04, h - 0.08, width - 0.08), "glass", solid=False)
        for sz in (-1, 1):
            b.box((fixed, ym, center + sz * (width * 0.5 - f * 0.5)), (wall_thick * 0.55, h, f), "cream", solid=False)
        for sy in (y0 + f * 0.5, y1 - f * 0.5, ym):
            b.box((fixed, sy, center), (wall_thick * 0.55, 0.05, width), "cream", solid=False)
        b.box((fixed, ym, center), (0.07, h - 0.08, 0.045), "cream", solid=False)


def _cordwood_stack(b, x0, zc, cols=5, layers=4):
    """Stacked seasoned split oak cordwood logs feeding the bake-oven."""
    for ly in range(layers):
        for ic in range(cols):
            lx = x0 + ic * 0.26 + (0.08 if ly % 2 else 0.0)
            ly_pos = 0.16 + ly * 0.22
            b.box((lx, ly_pos, zc), (0.22, 0.20, 0.96), "firewood", solid=(ly == 0))
            b.box((lx, ly_pos, zc + 0.49), (0.18, 0.16, 0.03), "firewood_cut", solid=False)


def build():
    oc.reset()
    shiny = ("glass",)
    mats = {k: oc.mat(k, v, rough=0.30 if k in shiny else 0.90) for k, v in COLOURS.items()}
    for role, col, strength in (
        ("glass", (0.44, 0.58, 0.68, 1.0), 0.14),
        ("oven_glow", (1.00, 0.42, 0.08, 1.0), 2.40),
    ):
        bsdf = mats[role].node_tree.nodes.get("Principled BSDF")
        for inp in ("Emission Color", "Emission"):
            if inp in bsdf.inputs:
                bsdf.inputs[inp].default_value = col
                break
        if "Emission Strength" in bsdf.inputs:
            bsdf.inputs["Emission Strength"].default_value = strength

    b = BakehouseBuild("stanehollow_bakehouse", mats)

    FLOOR_Y = 0.04
    EAVE_Y = 3.55
    RIDGE_Y = 5.65
    WT = 0.36

    # Main Quarry-Stone Bakehouse Cottage: x = -4.60..+3.20 (7.80 m), z = -2.80..+2.80 (5.60 m)
    BX0, BX1 = -4.60, 3.20
    BZ0, BZ1 = -2.80, 2.80
    BCX = 0.5 * (BX0 + BX1)  # -0.70
    BCZ = 0.5 * (BZ0 + BZ1)  #  0.00
    BW = BX1 - BX0           #  7.80
    BD = BZ1 - BZ0           #  5.60

    # East Cordwood & Flour Shed: x = +3.20..+6.00 (2.80 m), z = -2.40..+2.20 (4.60 m)
    SX0, SX1 = 3.20, 6.00
    SZ0, SZ1 = -2.40, 2.20
    SCX = 0.5 * (SX0 + SX1)  # +4.60
    SCZ = 0.5 * (SZ0 + SZ1)  # -0.10

    # ── 1. Flagged Limestone Street Apron & Yard Pad ──────────────────────────────
    b.box((0.60, 0.02, -0.35), (12.2, 0.04, 9.60), "flags", solid=True)

    # ── 2. Coursed Quarry-Limestone Bakehouse Walls (y = 0.04..3.55 m) ───────────
    # Front (+Z) wall: bakery display bow window (-3.70..-1.10, y=0.95..2.35) + open 1.25 x 2.25 m shop door (+0.60..+1.85)
    _wall_with_openings(
        b, "x", BZ1 - WT * 0.5, BX0, BX1, FLOOR_Y, EAVE_Y, WT, "stone",
        openings=[
            (-3.70, -1.10, 0.95, 2.35),
            (0.60, 1.85, FLOOR_Y, 2.29),
        ],
    )
    # Rear (-Z) wall: solid stone backing behind brick-arched interior oven mouth & exterior beehive dome
    b.box((BCX, 0.5 * (FLOOR_Y + EAVE_Y), BZ0 + WT * 0.5), (BW, EAVE_Y - FLOOR_Y, WT), "stone", solid=True)
    # West (-X) gable wall: stone-lintel bakehouse window
    _wall_with_openings(
        b, "z", BX0 + WT * 0.5, BZ0, BZ1, FLOOR_Y, EAVE_Y, WT, "stone",
        openings=[(-0.65, 0.65, 1.15, 2.30)],
    )
    # East (+X) dividing wall: open 1.10 x 2.15 m door into east cordwood & flour shed (-0.95..+0.15)
    _wall_with_openings(
        b, "z", BX1 - WT * 0.5, BZ0, BZ1, FLOOR_Y, EAVE_Y, WT, "stone",
        openings=[(-0.95, 0.15, FLOOR_Y, 2.19)],
    )

    # Alternating dressed limestone corner quoins on all 4 corners
    for iy in range(8):
        qy = 0.28 + iy * 0.43
        lx = 0.44 if iy % 2 == 0 else 0.26
        lz = 0.26 if iy % 2 == 0 else 0.44
        for sx, cx in ((-1, BX0), (1, BX1)):
            for sz, cz in ((-1, BZ0), (1, BZ1)):
                b.box((cx - sx * (lx * 0.5 - 0.02), qy, cz - sz * (lz * 0.5 - 0.02)), (lx, 0.34, lz), "stone_dressed", solid=False)

    # West gable window
    _stone_window(b, "z", BX0 + WT * 0.5, 0.0, 1.15, 2.30, 1.30, WT, sign_out=-1.0)

    # Front (+Z) Projecting Cream Bakery Display Bow Window with Golden Crusty Loaves & Terracotta Awning!
    WX = -2.40
    # Stone apron sill & projecting oak bakery window display shelf
    b.box((WX, 0.50, BZ1 + 0.18), (2.72, 0.90, 0.44), "stone_dressed", solid=True)
    b.box((WX, 0.98, BZ1 + 0.20), (2.82, 0.09, 0.50), "cream", solid=False)
    # Three-sided open-view wooden mullion frame + interior display shelf lined with crusty loaves!
    for dx in (-1.32, -0.44, 0.44, 1.32):
        b.box((WX + dx, 1.66, BZ1 + 0.38), (0.08, 1.36, 0.08), "cream", solid=False)
    b.box((WX, 2.34, BZ1 + 0.22), (2.84, 0.12, 0.52), "cream", solid=False)
    # Crusty golden bread loaves displayed cleanly on the window shelf behind the mullions!
    for lx in (-0.98, -0.58, -0.18, 0.22, 0.62, 1.00):
        b.box((WX + lx, 1.12, BZ1 + 0.14), (0.30, 0.18, 0.22), "bread_crust", solid=False)
    b.box((WX, 1.48, BZ1 + 0.08), (2.30, 0.05, 0.28), "oak", solid=False)
    for lx in (-0.80, -0.25, 0.30, 0.85):
        b.box((WX + lx, 1.60, BZ1 + 0.08), (0.32, 0.18, 0.22), "bread_crust", solid=False)
    # Sloped terracotta-tiled shop awning sheltering the bow window (y = 2.40..2.75)
    b.slab(
        [(-3.90, BZ1 + 0.72), (-0.90, BZ1 + 0.72), (-0.90, BZ1 - 0.04), (-3.90, BZ1 - 0.04)],
        y0=2.36,
        y1=2.84,
        material="terracotta",
        solid=True,
        seen=True,
        bottom_y=[2.36, 2.36, 2.72, 2.72],
        top_y=[2.48, 2.48, 2.84, 2.84],
    )

    # Front (+Z) Open Bottle-Green Shop Doorway
    b.box((1.225, 2.38, BZ1 + 0.03), (1.60, 0.20, WT + 0.08), "stone_dressed", solid=False)
    for dx in (0.60, 1.85):
        b.box((dx, 1.16, BZ1 - 0.14), (0.09, 2.25, 0.28), "green", solid=False)
    # Open shop door pinned inside against east wall
    b.box((1.94, 1.16, BZ1 - 0.72), (0.07, 2.20, 1.12), "green", solid=False)

    # ── 3. Split Welsh-Slate Gable Roof (x = -4.60..+3.20) ────────────────────────
    b.gable((BCX, EAVE_Y, BCZ), (BW, BD), RIDGE_Y - EAVE_Y, "stone", ridge="x", ends="stone", solid=True)
    b.slab(
        [(BX0 - 0.28, BZ1 + 0.34), (BX1 + 0.28, BZ1 + 0.34), (BX1 + 0.28, BCZ), (BX0 - 0.28, BCZ)],
        y0=EAVE_Y - 0.10,
        y1=RIDGE_Y + 0.16,
        material="slate",
        solid=True,
        seen=True,
        bottom_y=[EAVE_Y - 0.10, EAVE_Y - 0.10, RIDGE_Y, RIDGE_Y],
        top_y=[EAVE_Y + 0.06, EAVE_Y + 0.06, RIDGE_Y + 0.16, RIDGE_Y + 0.16],
    )
    b.slab(
        [(BX0 - 0.28, BCZ), (BX1 + 0.28, BCZ), (BX1 + 0.28, BZ0 - 0.34), (BX0 - 0.28, BZ0 - 0.34)],
        y0=EAVE_Y - 0.10,
        y1=RIDGE_Y + 0.16,
        material="slate",
        solid=True,
        seen=True,
        bottom_y=[RIDGE_Y, RIDGE_Y, EAVE_Y - 0.10, EAVE_Y - 0.10],
        top_y=[RIDGE_Y + 0.16, RIDGE_Y + 0.16, EAVE_Y + 0.06, EAVE_Y + 0.06],
    )
    b.box((BCX, RIDGE_Y + 0.18, BCZ), (BW + 0.60, 0.14, 0.24), "stone_dressed", solid=False)

    # ── 4. Signature Projecting Rear (-Z) Stone Beehive Peel-Oven Dome & Chimney ──
    OV_X, OV_Z = -0.80, -3.55
    # Heavy octagonal quarry-stone oven plinth & drum (R = 1.85 m, y = 0.04..2.25 m)
    b.oct_frustum(1.92, 1.85, 0.04, 2.25, "stone", solid=True, cx=OV_X, cz=OV_Z)
    b.oct_frustum(1.96, 1.96, 2.22, 2.36, "stone_dressed", solid=False, cx=OV_X, cz=OV_Z)
    # Stepped octagonal dome-vaulted stone & slate beehive bake-oven crown (y = 2.36..3.85 m)!
    b.oct_frustum(1.86, 1.48, 2.36, 3.05, "brick", solid=True, cx=OV_X, cz=OV_Z)
    b.oct_frustum(1.56, 0.72, 3.05, 3.72, "slate", solid=True, cx=OV_X, cz=OV_Z)
    # Tall tapered stone-and-red-brick bake-oven chimney rising right behind the rear wall (y = 0..8.25 m)
    CH_X, CH_Z = -0.80, -2.95
    b.prism((CH_X, -CH_Z, 3.40, 1.18, 1.04), (CH_X, -CH_Z, 8.12, 0.76, 0.72), "brick", solid=True)
    for hy, hw in ((4.90, 1.08), (6.40, 0.94), (7.65, 0.84)):
        b.box((CH_X, hy, CH_Z), (hw, 0.08, hw), "iron", solid=False)
    b.box((CH_X, 8.20, CH_Z), (0.92, 0.16, 0.88), "stone_dressed", solid=False)
    b.box((CH_X, 8.29, CH_Z), (0.48, 0.05, 0.46), "soot", solid=False)

    # ── 5. Walkable Bakehouse Interior: Glowing Peel-Oven Mouth, Kneading Trough & Counter ──
    # Brick-arched glowing wood-fired oven mouth set into rear interior wall (-Z)
    b.box((-0.80, 1.25, -2.28), (2.20, 2.40, 0.42), "brick", solid=True)
    b.box((-0.80, 1.24, -2.04), (0.92, 0.74, 0.12), "soot", solid=False)
    b.box((-0.80, 1.18, -2.00), (0.68, 0.42, 0.10), "oven_glow", solid=False)
    b.box((-0.80, 0.84, -1.94), (1.16, 0.12, 0.36), "stone_dressed", solid=False)
    # Long wooden baker's bread peel leaning beside the oven mouth
    b.beam((0.45, 0.06, -1.85), (0.20, 2.25, -2.02), 0.05, 0.05, "oak", solid=False)
    b.box((0.45, 0.24, -1.85), (0.36, 0.44, 0.04), "oak", solid=False)
    # Flour-dusted heavy oak kneading trough & bread counter
    b.box((-2.85, 0.56, -0.45), (1.85, 0.96, 0.88), "oak", solid=True)
    b.box((-2.85, 1.06, -0.45), (1.72, 0.05, 0.74), "flour_white", solid=False)
    b.box((-1.05, 0.52, 0.95), (2.20, 0.96, 0.72), "oak", solid=True)
    for lx in (-1.70, -1.15, -0.55):
        b.box((lx, 1.10, 0.95), (0.34, 0.18, 0.24), "bread_crust", solid=False)

    # ── 6. Attached East Timber-and-Slate Cordwood & Flour Shed (x = +3.20..+6.00) ─
    # Flush sloped-top quarry-stone rear wall (-Z) matching lean-to roof underside!
    b.slab(
        [(SX0, SZ0 + 0.30), (SX1, SZ0 + 0.30), (SX1, SZ0), (SX0, SZ0)],
        y0=FLOOR_Y,
        y1=3.75,
        material="stone",
        solid=True,
        seen=True,
        bottom_y=[FLOOR_Y, FLOOR_Y, FLOOR_Y, FLOOR_Y],
        top_y=[3.72, 2.86, 2.86, 3.72],
    )
    for pz in (SZ0 + 0.16, -0.10, SZ1 - 0.14):
        b.box((SX1 - 0.12, 0.18, pz), (0.30, 0.28, 0.30), "stone_dressed", solid=True)
        b.box((SX1 - 0.12, 1.58, pz), (0.18, 2.58, 0.18), "timber_dark", solid=True)
    b.box((SX1 - 0.12, 2.88, SCZ), (0.18, 0.20, 4.84), "timber_dark", solid=True)
    b.beam((SX0, 3.70, SZ1 - 0.14), (SX1 - 0.12, 2.88, SZ1 - 0.14), 0.18, 0.20, "timber_dark", solid=True)
    b.slab(
        [(SX0 - 0.10, SZ1 + 0.26), (SX1 + 0.26, SZ1 + 0.26), (SX1 + 0.26, SZ0 - 0.24), (SX0 - 0.10, SZ0 - 0.24)],
        y0=2.82,
        y1=3.92,
        material="slate",
        solid=True,
        seen=True,
        bottom_y=[3.76, 2.84, 2.84, 3.76],
        top_y=[3.90, 2.98, 2.98, 3.90],
    )
    # Stacked split oak cordwood logs & linen flour sacks inside east wood shed!
    _cordwood_stack(b, 3.65, -1.50, cols=6, layers=5)
    b.box((4.85, 0.10, 0.85), (1.24, 0.12, 1.00), "timber_dark", solid=True)
    for ly in range(3):
        b.box((4.55, 0.28 + ly * 0.22, 0.85), (0.52, 0.20, 0.36), "sack", solid=(ly == 0))
        b.box((5.15, 0.28 + ly * 0.22, 0.85), (0.52, 0.20, 0.36), "sack", solid=(ly == 0))

    # ── 7. Blank Sign Panels (Zero Text) ──────────────────────────────────────────
    # sign_panel 1: bottle-green-framed fascia signboard centered proudly above +Z shop awning & door
    b.box((-0.70, 3.14, BZ1 + 0.05), (3.24, 0.50, 0.06), "green", solid=False)
    b.box((-0.70, 3.14, BZ1 + 0.09), (3.10, 0.42, 0.04), "sign_panel", solid=False)

    # sign_panel 2: hanging wrought-iron baker's trade sign projecting from front-west stone corner
    b.box((BX0 - 0.04, 3.02, BZ1 + 0.56), (0.07, 0.07, 1.14), "iron", solid=False)
    b.beam((BX0 - 0.04, 2.58, BZ1 + 0.04), (BX0 - 0.04, 3.00, BZ1 + 0.62), 0.045, 0.045, "iron", solid=False)
    b.box((BX0 - 0.04, 2.48, BZ1 + 0.60), (0.08, 0.64, 0.98), "iron", solid=False)
    b.box((BX0 - 0.04, 2.48, BZ1 + 0.60), (0.11, 0.54, 0.88), "sign_panel", solid=False)

    # ── Export & preview (hide solid-colonly before rendering previews) ──────────
    notes = (
        "1866 Stanehollow Stone Bakehouse: coursed quarry-limestone village bakehouse with "
        "projecting cream bakery bow window full of golden loaves under terracotta awning, "
        "signature rear octagonal stone-and-brick wood-fired beehive peel-oven vault & 8.29 m "
        "brick chimney, walkable glowing oven mouth & kneading trough, east cordwood & flour "
        "shed, and blank shop fascia & hanging trade sign panels."
    )
    record = oc.export(b.name, [b.seen, b.solid], notes=notes)
    col_obj = bpy.data.objects.get("solid-colonly")
    if col_obj is not None:
        col_obj.hide_render = True
        col_obj.hide_viewport = True
    oc.preview(b.name, record["size_m"])


if __name__ == "__main__":
    build()
