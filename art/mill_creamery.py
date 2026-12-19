"""Standing List Round 13: Tolvermill Village Creamery (`mill_creamery`).

Design sheet: staging/gemini/design_mill_creamery.md
1898 cooperative village dairy creamery and attached ice-house for Tolvermill
(`mods/base/lore/city.md:585-595`):
  * 8.8 x 5.8 m creamery butter hall (x = -6.2..+2.6, z = -3.4..+2.4): coursed warm
    sandstone base (y = 0.04..1.15 m), crisp white clapboard upper walls with forest-green
    corner trim & dairy windows, split Welsh-slate gable roof with galvanized roof ventilator,
    and a rear-west tapered red-brick steam-boiler chimney rising to y = 8.60 m.
  * Covered front (+Z) timber milk-can receiving dock (x = -6.2..0.0, z = +2.4..+4.8,
    y = 0.72 m) with gentle west ramp, Welsh-slate canopy on forest-green timber posts,
    gleaming galvanized 10-gallon steel milk cans, butter crates, and blank fascia `sign_panel`.
  * Walkable tiled creamery interior (`FLOOR_Y = 0.04 m`) via open 1.40 x 2.30 m front retail
    doorway (+Z, x = +0.6..+2.0) and rear door (-Z): massive horizontal oak barrel butter
    churn on cast-iron A-frames, stainless cream-separating vats, and marble packing counter.
  * Attached east insulated cedar ice-house wing (x = +2.6..+6.8, z = -2.8..+2.2) with thick
    iron-strapped cold-storage door, split slate gable roof, and projecting east gable
    ice-hoist beam & iron pulley.
  * Origin on ground at middle (y = 0.00 m), +Z receiving dock front.
  * Blank `sign_panel` geometry only (zero text). 2 parts: `mill_creamery` + `solid-colonly`.

Run with:  python3 art/build.py mill_creamery
Writes mods/base/models/mill_creamery.glb and art/data/mill_creamery_*.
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
    "sandstone": "#b59d7c",
    "sandstone_dark": "#8a7558",
    "apron": "#8a867e",
    "tile_floor": "#dcd8cf",
    "white": "#f0ece2",
    "green": "#234433",
    "cedar": "#855e3e",
    "timber": "#634831",
    "timber_dark": "#402e1f",
    "oak": "#a37b4f",
    "crate_wood": "#c2a072",
    "brick": "#8c4234",
    "slate": "#383e45",
    "galv": "#c2c8ce",
    "galv_dark": "#8f979f",
    "iron": "#2b3036",
    "marble": "#eeeae0",
    "butter_gold": "#e2bf4a",
    "glass": "#3e5766",
    "sign_panel": "#f2ede2",
}


class CreameryBuild(Build):
    def __init__(self, name, mats):
        super().__init__(name)
        self.mats = mats
        self.first = mats["white"]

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


def _dairy_window(b, axis, fixed, center, y0, y1, width, wall_thick, sign_out=1.0):
    ym = 0.5 * (y0 + y1)
    h = y1 - y0
    f = 0.07
    if axis == "x":
        b.box((center, y1 + 0.07, fixed + sign_out * 0.04), (width + 0.24, 0.12, wall_thick + 0.08), "green", solid=False)
        b.box((center, y0 - 0.05, fixed + sign_out * 0.05), (width + 0.20, 0.09, wall_thick + 0.12), "green", solid=False)
        b.box((center, ym, fixed), (width - 0.08, h - 0.08, 0.04), "glass", solid=False)
        for sx in (-1, 1):
            b.box((center + sx * (width * 0.5 - f * 0.5), ym, fixed), (f, h, wall_thick * 0.55), "green", solid=False)
        for sy in (y0 + f * 0.5, y1 - f * 0.5, ym):
            b.box((center, sy, fixed), (width, 0.05, wall_thick * 0.55), "green", solid=False)
        b.box((center, ym, fixed), (0.045, h - 0.10, 0.07), "green", solid=False)
    else:
        b.box((fixed + sign_out * 0.04, y1 + 0.07, center), (wall_thick + 0.08, 0.12, width + 0.24), "green", solid=False)
        b.box((fixed + sign_out * 0.05, y0 - 0.05, center), (wall_thick + 0.12, 0.09, width + 0.20), "green", solid=False)
        b.box((fixed, ym, center), (0.04, h - 0.08, width - 0.08), "glass", solid=False)
        for sz in (-1, 1):
            b.box((fixed, ym, center + sz * (width * 0.5 - f * 0.5)), (wall_thick * 0.55, h, f), "green", solid=False)
        for sy in (y0 + f * 0.5, y1 - f * 0.5, ym):
            b.box((fixed, sy, center), (wall_thick * 0.55, 0.05, width), "green", solid=False)
        b.box((fixed, ym, center), (0.07, h - 0.10, 0.045), "green", solid=False)


def _milk_can(b, cx, y0, cz):
    """Gleaming galvanized 10-gallon steel dairy milk can."""
    b.oct_frustum(0.16, 0.16, y0, y0 + 0.44, "galv", solid=False, cx=cx, cz=cz)
    b.oct_frustum(0.16, 0.09, y0 + 0.44, y0 + 0.56, "galv_dark", solid=False, cx=cx, cz=cz)
    b.oct_frustum(0.11, 0.11, y0 + 0.56, y0 + 0.64, "galv", solid=False, cx=cx, cz=cz)


def _butter_churn(b, cx, cz):
    """Horizontal oak cylindrical barrel butter churn on cast-iron A-frame stands."""
    for sx in (-0.98, 0.98):
        b.beam((cx + sx, 0.04, cz - 0.58), (cx + sx, 1.38, cz), 0.09, 0.09, "iron", solid=True)
        b.beam((cx + sx, 0.04, cz + 0.58), (cx + sx, 1.38, cz), 0.09, 0.09, "iron", solid=True)
        b.box((cx + sx, 0.48, cz), (0.09, 0.09, 0.90), "iron", solid=False)
    # Horizontal oak churn drum (1.76 m long x 1.12 m tall) with iron bands & drive pulley
    b.box((cx, 1.35, cz), (1.76, 1.08, 1.08), "oak", solid=True)
    for sx in (-0.72, -0.24, 0.24, 0.72):
        b.box((cx + sx, 1.35, cz), (0.06, 1.14, 1.14), "iron", solid=False)
    # Iron drive wheel at west end of churn shaft
    b.box((cx - 1.16, 1.35, cz), (0.10, 0.86, 0.86), "iron", solid=False)


def build():
    oc.reset()
    shiny = ("glass", "galv", "marble")
    mats = {k: oc.mat(k, v, rough=0.28 if k in shiny else 0.90) for k, v in COLOURS.items()}
    bsdf = mats["glass"].node_tree.nodes.get("Principled BSDF")
    for inp in ("Emission Color", "Emission"):
        if inp in bsdf.inputs:
            bsdf.inputs[inp].default_value = (0.44, 0.58, 0.68, 1.0)
            break
    if "Emission Strength" in bsdf.inputs:
        bsdf.inputs["Emission Strength"].default_value = 0.14

    b = CreameryBuild("mill_creamery", mats)

    FLOOR_Y = 0.04
    PLINTH_Y = 1.12
    EAVE_Y = 3.65
    RIDGE_Y = 5.95
    WT = 0.34

    # Main Creamery Butter Hall: x = -6.20..+2.60 (8.80 m), z = -3.40..+2.40 (5.80 m)
    HX0, HX1 = -6.20, 2.60
    HZ0, HZ1 = -3.40, 2.40
    HCX = 0.5 * (HX0 + HX1)  # -1.80
    HCZ = 0.5 * (HZ0 + HZ1)  # -0.50
    HW = HX1 - HX0           #  8.80
    HD = HZ1 - HZ0           #  5.80

    # East Cedar Ice-House Wing: x = +2.60..+6.80 (4.20 m), z = -2.80..+2.20 (5.00 m)
    IX0, IX1 = 2.60, 6.80
    IZ0, IZ1 = -2.80, 2.20
    ICX = 0.5 * (IX0 + IX1)  # +4.70
    ICZ = 0.5 * (IZ0 + IZ1)  # -0.30
    IW = IX1 - IX0           #  4.20
    ID = IZ1 - IZ0           #  5.00
    IEAVE = 3.45
    IRIDGE = 4.95

    # ── 1. Ground Apron & Interior Tiled Floor ────────────────────────────────────
    b.box((0.20, 0.02, 0.75), (14.4, 0.04, 9.00), "apron", solid=True)
    b.box((HCX, 0.035, HCZ), (HW - 0.50, 0.03, HD - 0.50), "tile_floor", solid=True)

    # ── 2. Main Creamery Walls: Sandstone Plinth + Crisp White Clapboard ──────────
    # Front (+Z) wall: open 1.40 x 2.30 m retail doorway (x = +0.60..+2.00) + dock receiving window (-4.20..-2.60)
    _wall_with_openings(
        b, "x", HZ1 - WT * 0.5, HX0, HX1, FLOOR_Y, PLINTH_Y, WT, "sandstone",
        openings=[(0.60, 2.00, FLOOR_Y, PLINTH_Y)],
    )
    _wall_with_openings(
        b, "x", HZ1 - WT * 0.5, HX0, HX1, PLINTH_Y, EAVE_Y, WT, "white",
        openings=[
            (-4.20, -2.60, 1.45, 2.60),
            (0.60, 2.00, PLINTH_Y, 2.34),
        ],
    )
    # Rear (-Z) wall: open 1.25 x 2.20 m rear service door (x = -0.25..+1.00) + dairy window (-4.40..-2.80)
    _wall_with_openings(
        b, "x", HZ0 + WT * 0.5, HX0, HX1, FLOOR_Y, PLINTH_Y, WT, "sandstone",
        openings=[(-0.25, 1.00, FLOOR_Y, PLINTH_Y)],
    )
    _wall_with_openings(
        b, "x", HZ0 + WT * 0.5, HX0, HX1, PLINTH_Y, EAVE_Y, WT, "white",
        openings=[
            (-4.40, -2.80, 1.35, 2.55),
            (-0.25, 1.00, PLINTH_Y, 2.24),
        ],
    )
    # West (-X) wall: sandstone plinth + white clapboard + twin dairy windows
    b.box((HX0 + WT * 0.5, 0.5 * (FLOOR_Y + PLINTH_Y), HCZ), (WT, PLINTH_Y - FLOOR_Y, HD), "sandstone", solid=True)
    _wall_with_openings(
        b, "z", HX0 + WT * 0.5, HZ0, HZ1, PLINTH_Y, EAVE_Y, WT, "white",
        openings=[(-2.15, -1.05, 1.35, 2.55), (0.05, 1.15, 1.35, 2.55)],
    )
    # East (+X) dividing wall against ice-house
    b.box((HX1 - WT * 0.5, 0.5 * (FLOOR_Y + EAVE_Y), HCZ), (WT, EAVE_Y - FLOOR_Y, HD), "white", solid=True)

    # Sandstone water-table strip (split cleanly around rear door x = -0.25..+1.00!) & forest-green corner trim
    b.box((HX0 - 0.03, PLINTH_Y, HCZ), (0.08, 0.09, HD + 0.10), "sandstone_dark", solid=False)
    b.box((-3.25, PLINTH_Y, HZ0 - 0.03), (5.98, 0.09, 0.08), "sandstone_dark", solid=False)
    b.box((1.82, PLINTH_Y, HZ0 - 0.03), (1.64, 0.09, 0.08), "sandstone_dark", solid=False)
    for cx in (HX0 + 0.04, HX1 - 0.04):
        for cz in (HZ0 + 0.04, HZ1 - 0.04):
            b.box((cx, 0.5 * (PLINTH_Y + EAVE_Y), cz), (0.14, EAVE_Y - PLINTH_Y, 0.14), "green", solid=False)

    # Dairy windows
    _dairy_window(b, "x", HZ1 - WT * 0.5, -3.40, 1.45, 2.60, 1.60, WT, sign_out=1.0)
    _dairy_window(b, "x", HZ0 + WT * 0.5, -3.60, 1.35, 2.55, 1.60, WT, sign_out=-1.0)
    _dairy_window(b, "z", HX0 + WT * 0.5, -1.60, 1.35, 2.55, 1.10, WT, sign_out=-1.0)
    _dairy_window(b, "z", HX0 + WT * 0.5, 0.60, 1.35, 2.55, 1.10, WT, sign_out=-1.0)

    # Front (+Z) & Rear (-Z) forest-green doorway trim & open pinned doors
    b.box((1.30, 2.42, HZ1 + 0.02), (1.66, 0.14, WT + 0.08), "green", solid=False)
    for dx in (0.60, 2.00):
        b.box((dx, 1.19, HZ1 - 0.12), (0.08, 2.30, 0.28), "green", solid=False)
    b.box((2.10, 1.19, HZ1 - 0.72), (0.07, 2.26, 1.16), "green", solid=False)

    b.box((0.375, 2.32, HZ0 - 0.02), (1.46, 0.14, WT + 0.08), "green", solid=False)
    b.box((1.58, 1.14, HZ0 - 0.07), (1.14, 2.18, 0.07), "green", solid=False)

    # ── 3. Split Welsh-Slate Gable Roof, Galvanized Ventilator & Brick Boiler Stack ─
    b.gable((HCX, EAVE_Y, HCZ), (HW, HD), RIDGE_Y - EAVE_Y, "white", ridge="x", ends="white", solid=True)
    # Front (+Z) Welsh-slate slope
    b.slab(
        [(HX0 - 0.28, HZ1 + 0.34), (HX1 + 0.28, HZ1 + 0.34), (HX1 + 0.28, HCZ), (HX0 - 0.28, HCZ)],
        y0=EAVE_Y - 0.10,
        y1=RIDGE_Y + 0.16,
        material="slate",
        solid=True,
        seen=True,
        bottom_y=[EAVE_Y - 0.10, EAVE_Y - 0.10, RIDGE_Y, RIDGE_Y],
        top_y=[EAVE_Y + 0.06, EAVE_Y + 0.06, RIDGE_Y + 0.16, RIDGE_Y + 0.16],
    )
    # Rear (-Z) Welsh-slate slope
    b.slab(
        [(HX0 - 0.28, HCZ), (HX1 + 0.28, HCZ), (HX1 + 0.28, HZ0 - 0.34), (HX0 - 0.28, HZ0 - 0.34)],
        y0=EAVE_Y - 0.10,
        y1=RIDGE_Y + 0.16,
        material="slate",
        solid=True,
        seen=True,
        bottom_y=[RIDGE_Y, RIDGE_Y, EAVE_Y - 0.10, EAVE_Y - 0.10],
        top_y=[RIDGE_Y + 0.16, RIDGE_Y + 0.16, EAVE_Y + 0.06, EAVE_Y + 0.06],
    )
    b.box((HCX, RIDGE_Y + 0.17, HCZ), (HW + 0.60, 0.12, 0.22), "white", solid=False)

    # Shiny galvanized-steel dairy ridge ventilator dome (centered at HCX = -1.80)
    b.box((HCX, 6.18, HCZ), (0.86, 0.64, 0.86), "galv_dark", solid=False)
    b.oct_frustum(0.42, 0.42, 6.48, 6.86, "galv", solid=False, cx=HCX, cz=HCZ)
    b.oct_frustum(0.66, 0.10, 6.84, 7.22, "galv", solid=False, cx=HCX, cz=HCZ)

    # Rear-west tapered red-brick steam-boiler chimney (x = -5.45, z = -3.65, y = 0.00..8.60 m)
    CH_X, CH_Z = -5.45, -3.72
    b.prism((CH_X, -CH_Z, 0.00, 1.18, 1.18), (CH_X, -CH_Z, 8.55, 0.72, 0.72), "brick", solid=True)
    b.box((CH_X, 8.62, CH_Z), (0.84, 0.14, 0.84), "sandstone", solid=False)

    # ── 4. Covered Front (+Z) Timber Milk-Can Receiving Dock (x = -6.20..0.00) ───
    DOCK_Y = 0.72
    # Raised heavy-timber receiving platform (x = -5.20..0.00, z = +2.40..+4.75, y = 0.04..0.72)
    b.box((-2.60, DOCK_Y * 0.5, 3.58), (5.20, DOCK_Y, 2.36), "timber", solid=True)
    b.box((-2.60, DOCK_Y - 0.03, 3.58), (5.28, 0.08, 2.44), "oak", solid=False)
    # Gentle sloped timber access ramp on west end of dock (x = -6.45..-5.20, z = +2.60..+4.55)
    b.slab(
        [(-6.45, 4.55), (-5.20, 4.55), (-5.20, 2.60), (-6.45, 2.60)],
        y0=0.0,
        y1=DOCK_Y,
        material="oak",
        solid=True,
        seen=True,
        bottom_y=[0.0, 0.0, 0.0, 0.0],
        top_y=[0.04, DOCK_Y, DOCK_Y, 0.04],
    )
    # Four forest-green timber canopy posts rising from dock corners & retail stoop (z = +4.65)
    for px in (-5.05, -2.60, -0.15, 2.45):
        y_bot = DOCK_Y if px < 0.0 else FLOOR_Y
        if px > 0.0:
            b.box((px, 0.18, 4.65), (0.30, 0.28, 0.30), "sandstone", solid=True)
            y_bot = 0.32
        h = 3.04 - y_bot
        b.box((px, y_bot + h * 0.5, 4.65), (0.18, h, 0.18), "green", solid=True)
        if px > -4.8:
            b.beam((px, 2.48, 4.65), (px - 0.48, 2.98, 4.65), 0.08, 0.08, "green", solid=False)
        if px < 2.2:
            b.beam((px, 2.48, 4.65), (px + 0.48, 2.98, 4.65), 0.08, 0.08, "green", solid=False)
    b.box((-1.30, 3.06, 4.65), (7.80, 0.20, 0.20), "green", solid=True)
    # Sloped Welsh-slate canopy covering both the milk-can dock & front retail doorway (x = -5.40..+2.75)
    b.slab(
        [(-5.40, 4.95), (2.75, 4.95), (2.75, HZ1 - 0.08), (-5.40, HZ1 - 0.08)],
        y0=2.98,
        y1=3.70,
        material="slate",
        solid=True,
        seen=True,
        bottom_y=[3.04, 3.04, 3.58, 3.58],
        top_y=[3.18, 3.18, 3.72, 3.72],
    )
    # Row of 7 gleaming galvanized steel 10-gallon milk cans & butter crates sitting on the receiving dock!
    for mx, mz in ((-4.55, 3.85), (-4.12, 3.92), (-3.70, 3.80), (-3.28, 3.95), (-2.10, 4.10), (-1.68, 4.02), (-1.25, 4.12)):
        _milk_can(b, mx, DOCK_Y, mz)
    b.box((-0.65, DOCK_Y + 0.20, 3.15), (0.68, 0.36, 0.46), "crate_wood", solid=True)
    b.box((-0.65, DOCK_Y + 0.54, 3.15), (0.62, 0.32, 0.42), "crate_wood", solid=False)

    # ── 5. Walkable Creamery Interior: Oak Barrel Butter Churn, Vats & Marble Counter ──
    _butter_churn(b, -3.55, -0.85)
    # Two stainless cream-separating vats along rear-west interior
    for vx in (-1.35, -0.35):
        b.oct_frustum(0.42, 0.42, FLOOR_Y, 1.15, "galv", solid=True, cx=vx, cz=-1.95)
        b.oct_frustum(0.45, 0.45, 1.14, 1.20, "galv_dark", solid=False, cx=vx, cz=-1.95)
    # Marble-topped butter-packing & retail counter beside east interior wall
    b.box((1.45, 0.50, -0.50), (0.92, 0.90, 2.80), "white", solid=True)
    b.box((1.45, 0.98, -0.50), (1.02, 0.08, 2.90), "marble", solid=False)
    for bz in (-1.20, -0.55, 0.10):
        b.box((1.45, 1.10, bz), (0.28, 0.16, 0.42), "butter_gold", solid=False)

    # ── 6. Attached East Insulated Cedar Ice-House Wing (x = +2.60..+6.80) ───────
    b.box((ICX, 0.5 * (FLOOR_Y + IEAVE), ICZ), (IW, IEAVE - FLOOR_Y, ID), "cedar", solid=True)
    b.box((ICX, 0.5 * (FLOOR_Y + 0.85), ICZ), (IW + 0.08, 0.82, ID + 0.08), "sandstone", solid=False)
    # Heavy thick iron-strapped insulated cold-storage door on +Z face (x = +4.00..+5.40)
    b.box((4.70, 1.24, IZ1 + 0.05), (1.38, 2.32, 0.12), "timber_dark", solid=False)
    for hy in (0.58, 1.88):
        b.box((4.70, hy, IZ1 + 0.13), (1.14, 0.08, 0.04), "iron", solid=False)
    b.box((5.24, 1.18, IZ1 + 0.14), (0.10, 0.32, 0.07), "iron", solid=False)
    # Split Welsh-slate gable roof on east ice-house (flush cedar east gable visible!)
    b.gable((ICX, IEAVE, ICZ), (IW, ID), IRIDGE - IEAVE, "cedar", ridge="x", ends="cedar", solid=True)
    b.slab(
        [(IX0 - 0.10, IZ1 + 0.28), (IX1 + 0.26, IZ1 + 0.28), (IX1 + 0.26, ICZ), (IX0 - 0.10, ICZ)],
        y0=IEAVE - 0.08,
        y1=IRIDGE + 0.14,
        material="slate",
        solid=True,
        seen=True,
        bottom_y=[IEAVE - 0.08, IEAVE - 0.08, IRIDGE, IRIDGE],
        top_y=[IEAVE + 0.06, IEAVE + 0.06, IRIDGE + 0.14, IRIDGE + 0.14],
    )
    b.slab(
        [(IX0 - 0.10, ICZ), (IX1 + 0.26, ICZ), (IX1 + 0.26, IZ0 - 0.28), (IX0 - 0.10, IZ0 - 0.28)],
        y0=IEAVE - 0.08,
        y1=IRIDGE + 0.14,
        material="slate",
        solid=True,
        seen=True,
        bottom_y=[IRIDGE, IRIDGE, IEAVE - 0.08, IEAVE - 0.08],
        top_y=[IRIDGE + 0.14, IRIDGE + 0.14, IEAVE + 0.06, IEAVE + 0.06],
    )
    # Projecting east gable ice-block hoist beam & iron pulley + upper shuttered ice hatch!
    b.box((IX1 + 0.45, IRIDGE - 0.24, ICZ), (1.20, 0.18, 0.18), "timber_dark", solid=False)
    b.box((IX1 + 0.85, IRIDGE - 0.48, ICZ), (0.14, 0.30, 0.30), "iron", solid=False)
    b.box((IX1 + 0.04, 3.65, ICZ), (0.08, 1.10, 1.05), "timber_dark", solid=False)

    # ── 7. Blank Sign Panels (Zero Text) ──────────────────────────────────────────
    # sign_panel 1: forest-green-framed fascia board centered proudly on +Z receiving canopy eave
    b.box((-1.30, 3.24, 4.98), (3.74, 0.52, 0.06), "green", solid=False)
    b.box((-1.30, 3.24, 5.02), (3.60, 0.44, 0.04), "sign_panel", solid=False)

    # sign_panel 2: blank dairy-hours plaque centered above +Z retail doorway
    b.box((1.30, 2.74, HZ1 + 0.05), (1.40, 0.48, 0.05), "green", solid=False)
    b.box((1.30, 2.74, HZ1 + 0.09), (1.30, 0.40, 0.04), "sign_panel", solid=False)

    # ── Export & preview (hide solid-colonly before rendering previews) ──────────
    notes = (
        "1898 Tolvermill Village Creamery and Ice-House: sandstone-plinth and white-clapboard "
        "butter hall with galvanized roof ventilator, brick boiler chimney, covered front timber "
        "milk-can receiving dock with 10-gallon steel milk cans, walkable oak barrel butter churn "
        "& marble counter, attached east cedar ice-house with hoist beam, and blank sign panels."
    )
    record = oc.export(b.name, [b.seen, b.solid], notes=notes)
    col_obj = bpy.data.objects.get("solid-colonly")
    if col_obj is not None:
        col_obj.hide_render = True
        col_obj.hide_viewport = True
    oc.preview(b.name, record["size_m"])


if __name__ == "__main__":
    build()
