"""Standing List Round 14: Tolvermill Village Smithy & Wheelwright (`mill_smithy`).

Design sheet: staging/gemini/design_mill_smithy.md
1838 creek-valley village blacksmith, farrier, and wheelwright shop for Tolvermill
(`mods/base/lore/city.md:585-595`):
  * 8.4 x 5.4 m sandstone-plinth and barn-red vertical-board smithy hall (x = -5.4..+3.0,
    z = -3.2..+2.2): split Welsh-slate gable roof, stepped sandstone-and-brick west forge
    hearth chimney rising to y = 7.45 m, wide open 2.60 x 2.55 m double plank forge doors
    pinned outward on iron hinges, and open rear lane door (-Z).
  * 8.4 x 2.5 m open front timber shoeing porch (+Z) on sandstone plinths with knee braces,
    sloped Welsh-slate porch roof carrying a blank iron-framed fascia signboard (`sign_panel`),
    hanging wrought-iron trade sign (`sign_panel`), oak hitching rail, water-filled timber
    horse trough, farrier's shoeing box, and spoked oak farm-wagon wheels.
  * Walkable forge & wheelwright interior (`FLOOR_Y = 0.04 m`): brick blacksmith hearth with
    glowing red-orange coal fire & tapered iron smoke hood, cast-iron horn anvil on oak block,
    timber slack tub, and oak wheelwright's workbench.
  * Attached east open-fronted timber & iron-rack lean-to (x = +3.0..+6.0, z = -2.6..+2.2)
    with flush sloped barn-red rear wall, stacked oak wheel timbers, and wooden farm-wagon
    axle assembly resting on sawhorses.
  * Origin on ground at middle (y = 0.00 m), +Z shoeing-porch front.
  * Blank `sign_panel` geometry only (zero text). 2 parts: `mill_smithy` + `solid-colonly`.

Run with:  python3 art/build.py mill_smithy
Writes mods/base/models/mill_smithy.glb and art/data/mill_smithy_*.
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
    "flags": "#8d8476",
    "barn_red": "#8b3329",
    "barn_red_dark": "#6b251d",
    "cream": "#ece5d5",
    "brick": "#924532",
    "soot": "#222121",
    "coal_glow": "#eb581a",
    "slate": "#383e45",
    "timber": "#664a32",
    "timber_dark": "#402e1f",
    "oak": "#9a744b",
    "iron": "#282c32",
    "iron_bright": "#626a73",
    "water": "#345b6d",
    "glass": "#3e5766",
    "sign_panel": "#f0ebe0",
}


class SmithyBuild(Build):
    def __init__(self, name, mats):
        super().__init__(name)
        self.mats = mats
        self.first = mats["barn_red"]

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


def _shop_window(b, axis, fixed, center, y0, y1, width, wall_thick, sign_out=1.0):
    ym = 0.5 * (y0 + y1)
    h = y1 - y0
    f = 0.07
    if axis == "x":
        b.box((center, y1 + 0.07, fixed + sign_out * 0.04), (width + 0.24, 0.12, wall_thick + 0.08), "cream", solid=False)
        b.box((center, y0 - 0.05, fixed + sign_out * 0.05), (width + 0.20, 0.09, wall_thick + 0.12), "cream", solid=False)
        b.box((center, ym, fixed), (width - 0.08, h - 0.08, 0.04), "glass", solid=False)
        for sx in (-1, 1):
            b.box((center + sx * (width * 0.5 - f * 0.5), ym, fixed), (f, h, wall_thick * 0.55), "cream", solid=False)
        for sy in (y0 + f * 0.5, y1 - f * 0.5, ym):
            b.box((center, sy, fixed), (width, 0.05, wall_thick * 0.55), "cream", solid=False)
        b.box((center, ym, fixed), (0.045, h - 0.10, 0.07), "cream", solid=False)
    else:
        b.box((fixed + sign_out * 0.04, y1 + 0.07, center), (wall_thick + 0.08, 0.12, width + 0.24), "cream", solid=False)
        b.box((fixed + sign_out * 0.05, y0 - 0.05, center), (wall_thick + 0.12, 0.09, width + 0.20), "cream", solid=False)
        b.box((fixed, ym, center), (0.04, h - 0.08, width - 0.08), "glass", solid=False)
        for sz in (-1, 1):
            b.box((fixed, ym, center + sz * (width * 0.5 - f * 0.5)), (wall_thick * 0.55, h, f), "cream", solid=False)
        for sy in (y0 + f * 0.5, y1 - f * 0.5, ym):
            b.box((fixed, sy, center), (wall_thick * 0.55, 0.05, width), "cream", solid=False)
        b.box((fixed, ym, center), (0.07, h - 0.10, 0.045), "cream", solid=False)


def _wagon_wheel(b, x, yc, z, radius=0.56, axis="z"):
    """Iron-tyred spoked oak farm-wagon wheel."""
    n = 12
    for i in range(n):
        a0 = 2.0 * math.pi * i / n
        a1 = 2.0 * math.pi * (i + 1) / n
        if axis == "z":
            p0 = (x + radius * math.cos(a0), yc + radius * math.sin(a0), z)
            p1 = (x + radius * math.cos(a1), yc + radius * math.sin(a1), z)
        else:
            p0 = (x, yc + radius * math.sin(a0), z + radius * math.cos(a0))
            p1 = (x, yc + radius * math.sin(a1), z + radius * math.cos(a1))
        b.beam(p0, p1, 0.075, 0.085, "iron", solid=False)
    for k in range(3):
        ang = math.pi * k / 3.0
        ca, sa = math.cos(ang), math.sin(ang)
        if axis == "z":
            b.beam((x - radius * 0.92 * ca, yc - radius * 0.92 * sa, z), (x + radius * 0.92 * ca, yc + radius * 0.92 * sa, z), 0.05, 0.05, "oak", solid=False)
        else:
            b.beam((x, yc - radius * 0.92 * sa, z - radius * 0.92 * ca), (x, yc + radius * 0.92 * sa, z + radius * 0.92 * ca), 0.05, 0.05, "oak", solid=False)
    b.box((x, yc, z), (0.16, 0.16, 0.16), "iron", solid=False)


def build():
    oc.reset()
    shiny = ("glass", "iron_bright", "water")
    mats = {k: oc.mat(k, v, rough=0.30 if k in shiny else 0.90) for k, v in COLOURS.items()}
    for role, col, strength in (
        ("glass", (0.44, 0.58, 0.68, 1.0), 0.14),
        ("coal_glow", (1.00, 0.35, 0.06, 1.0), 2.50),
    ):
        bsdf = mats[role].node_tree.nodes.get("Principled BSDF")
        for inp in ("Emission Color", "Emission"):
            if inp in bsdf.inputs:
                bsdf.inputs[inp].default_value = col
                break
        if "Emission Strength" in bsdf.inputs:
            bsdf.inputs["Emission Strength"].default_value = strength

    b = SmithyBuild("mill_smithy", mats)

    FLOOR_Y = 0.04
    PLINTH_Y = 1.22
    EAVE_Y = 3.55
    RIDGE_Y = 5.65
    WT = 0.34

    # Main Smithy Hall: x = -5.40..+3.00 (8.40 m), z = -3.20..+2.20 (5.40 m)
    HX0, HX1 = -5.40, 3.00
    HZ0, HZ1 = -3.20, 2.20
    HCX = 0.5 * (HX0 + HX1)  # -1.20
    HCZ = 0.5 * (HZ0 + HZ1)  # -0.50
    HW = HX1 - HX0           #  8.40
    HD = HZ1 - HZ0           #  5.40

    # East Wheelwright Timber & Axle Lean-To: x = +3.00..+6.00 (3.00 m), z = -2.60..+2.20 (4.80 m)
    SX0, SX1 = 3.00, 6.00
    SZ0, SZ1 = -2.60, 2.20
    SCX = 0.5 * (SX0 + SX1)  # +4.50
    SCZ = 0.5 * (SZ0 + SZ1)  # -0.20

    # ── 1. Flagged Sandstone Apron & Yard Pad ─────────────────────────────────────
    b.box((0.20, 0.02, 0.85), (12.6, 0.04, 8.80), "flags", solid=True)

    # ── 2. Sandstone Plinth & Barn-Red Smithy Walls (y = 0.04..3.55 m) ───────────
    # Front (+Z) wall: wide open 2.60 x 2.55 m double doorway (x = -3.40..-0.80) + front shop window (+0.60..+1.90)
    _wall_with_openings(
        b, "x", HZ1 - WT * 0.5, HX0, HX1, FLOOR_Y, PLINTH_Y, WT, "sandstone",
        openings=[(-3.40, -0.80, FLOOR_Y, PLINTH_Y)],
    )
    _wall_with_openings(
        b, "x", HZ1 - WT * 0.5, HX0, HX1, PLINTH_Y, EAVE_Y, WT, "barn_red",
        openings=[
            (-3.40, -0.80, PLINTH_Y, 2.59),
            (0.60, 1.90, 1.35, 2.50),
        ],
    )
    # Rear (-Z) wall: open 1.20 x 2.20 m rear lane door (x = +0.50..+1.70) + rear shop window (-3.40..-2.00)
    _wall_with_openings(
        b, "x", HZ0 + WT * 0.5, HX0, HX1, FLOOR_Y, PLINTH_Y, WT, "sandstone",
        openings=[(0.50, 1.70, FLOOR_Y, PLINTH_Y)],
    )
    _wall_with_openings(
        b, "x", HZ0 + WT * 0.5, HX0, HX1, PLINTH_Y, EAVE_Y, WT, "barn_red",
        openings=[
            (-3.40, -2.00, 1.35, 2.50),
            (0.50, 1.70, PLINTH_Y, 2.24),
        ],
    )
    # West (-X) wall: solid sandstone plinth + barn-red upper backing forge hearth
    b.box((HX0 + WT * 0.5, 0.5 * (FLOOR_Y + PLINTH_Y), HCZ), (WT, PLINTH_Y - FLOOR_Y, HD), "sandstone", solid=True)
    b.box((HX0 + WT * 0.5, 0.5 * (PLINTH_Y + EAVE_Y), HCZ), (WT, EAVE_Y - PLINTH_Y, HD), "barn_red", solid=True)
    # East (+X) dividing wall: open 1.50 x 2.35 m timber passage into east lean-to (-0.95..+0.55)
    _wall_with_openings(
        b, "z", HX1 - WT * 0.5, HZ0, HZ1, FLOOR_Y, PLINTH_Y, WT, "sandstone",
        openings=[(-0.95, 0.55, FLOOR_Y, PLINTH_Y)],
    )
    _wall_with_openings(
        b, "z", HX1 - WT * 0.5, HZ0, HZ1, PLINTH_Y, EAVE_Y, WT, "barn_red",
        openings=[(-0.95, 0.55, PLINTH_Y, 2.39)],
    )

    # Sandstone water-table strip (split cleanly around rear door!) & cream corner trim boards
    b.box((HX0 - 0.03, PLINTH_Y, HCZ), (0.08, 0.09, HD + 0.10), "sandstone_dark", solid=False)
    b.box((-2.45, PLINTH_Y, HZ0 - 0.03), (5.92, 0.09, 0.08), "sandstone_dark", solid=False)
    b.box((2.36, PLINTH_Y, HZ0 - 0.03), (1.34, 0.09, 0.08), "sandstone_dark", solid=False)
    for cx in (HX0 + 0.04, HX1 - 0.04):
        for cz in (HZ0 + 0.04, HZ1 - 0.04):
            b.box((cx, 0.5 * (PLINTH_Y + EAVE_Y), cz), (0.14, EAVE_Y - PLINTH_Y, 0.14), "cream", solid=False)

    # Windows
    _shop_window(b, "x", HZ1 - WT * 0.5, 1.25, 1.35, 2.50, 1.30, WT, sign_out=1.0)
    _shop_window(b, "x", HZ0 + WT * 0.5, -2.70, 1.35, 2.50, 1.40, WT, sign_out=-1.0)

    # Front (+Z) Open Double Cross-Braced Barn-Red Forge Doors & Rear Door
    b.box((-2.10, 2.68, HZ1 + 0.02), (2.92, 0.16, WT + 0.08), "cream", solid=False)
    for dx in (-3.40, -0.80):
        b.box((dx, 1.32, HZ1 - 0.12), (0.10, 2.55, 0.28), "cream", solid=False)
    # Left leaf pinned flat open against front wall (-4.72..-3.46)
    b.box((-4.09, 1.32, HZ1 + 0.06), (1.24, 2.50, 0.07), "barn_red_dark", solid=False)
    for hy in (0.62, 1.98):
        b.box((-3.94, hy, HZ1 + 0.11), (0.90, 0.07, 0.03), "iron", solid=False)
    # Right leaf pinned flat open (-0.74..+0.48, cleanly clear of window at +0.60!)
    b.box((-0.13, 1.32, HZ1 + 0.06), (1.20, 2.50, 0.07), "barn_red_dark", solid=False)
    for hy in (0.62, 1.98):
        b.box((-0.28, hy, HZ1 + 0.11), (0.90, 0.07, 0.03), "iron", solid=False)
    # Rear door trim & open door
    b.box((1.10, 2.32, HZ0 - 0.02), (1.42, 0.14, WT + 0.08), "cream", solid=False)
    b.box((2.32, 1.14, HZ0 - 0.06), (1.12, 2.18, 0.07), "barn_red_dark", solid=False)

    # ── 3. Split Welsh-Slate Gable Roof & Stepped West Sandstone/Brick Forge Chimney ─
    b.gable((HCX, EAVE_Y, HCZ), (HW, HD), RIDGE_Y - EAVE_Y, "barn_red", ridge="x", ends="barn_red", solid=True)
    b.slab(
        [(HX0 - 0.26, HZ1 + 0.30), (HX1 + 0.26, HZ1 + 0.30), (HX1 + 0.26, HCZ), (HX0 - 0.26, HCZ)],
        y0=EAVE_Y - 0.10,
        y1=RIDGE_Y + 0.16,
        material="slate",
        solid=True,
        seen=True,
        bottom_y=[EAVE_Y - 0.10, EAVE_Y - 0.10, RIDGE_Y, RIDGE_Y],
        top_y=[EAVE_Y + 0.06, EAVE_Y + 0.06, RIDGE_Y + 0.16, RIDGE_Y + 0.16],
    )
    b.slab(
        [(HX0 - 0.26, HCZ), (HX1 + 0.26, HCZ), (HX1 + 0.26, HZ0 - 0.30), (HX0 - 0.26, HZ0 - 0.30)],
        y0=EAVE_Y - 0.10,
        y1=RIDGE_Y + 0.16,
        material="slate",
        solid=True,
        seen=True,
        bottom_y=[RIDGE_Y, RIDGE_Y, EAVE_Y - 0.10, EAVE_Y - 0.10],
        top_y=[RIDGE_Y + 0.16, RIDGE_Y + 0.16, EAVE_Y + 0.06, EAVE_Y + 0.06],
    )
    b.box((HCX, RIDGE_Y + 0.17, HCZ), (HW + 0.56, 0.12, 0.22), "slate", solid=False)

    # Stepped west sandstone & tapered red-brick forge chimney (x = -5.75, z = -0.50, y = 0.00..7.45 m)
    CH_X, CH_Z = HX0 - 0.34, HCZ
    b.prism((CH_X, -CH_Z, 0.00, 1.32, 1.90), (CH_X, -CH_Z, 3.85, 1.08, 1.46), "sandstone", solid=True)
    b.box((CH_X, 3.92, CH_Z), (1.18, 0.16, 1.56), "sandstone_dark", solid=False)
    b.prism((CH_X, -CH_Z, 3.98, 0.96, 1.12), (CH_X, -CH_Z, 7.35, 0.72, 0.80), "brick", solid=True)
    b.box((CH_X, 7.42, CH_Z), (0.86, 0.14, 0.94), "sandstone", solid=False)
    b.box((CH_X, 7.50, CH_Z), (0.46, 0.05, 0.50), "soot", solid=False)

    # ── 4. Open Front (+Z) Timber Farrier & Shoeing Porch (z = +2.20..+4.75) ─────
    POST_Z = 4.55
    for px in (-5.20, -2.55, 0.10, 2.80):
        b.box((px, 0.18, POST_Z), (0.32, 0.28, 0.32), "sandstone", solid=True)
        b.box((px, 1.62, POST_Z), (0.18, 2.64, 0.18), "timber_dark", solid=True)
        if px > -4.8:
            b.beam((px, 2.38, POST_Z), (px - 0.48, 2.90, POST_Z), 0.09, 0.09, "timber_dark", solid=False)
        if px < 2.4:
            b.beam((px, 2.38, POST_Z), (px + 0.48, 2.90, POST_Z), 0.09, 0.09, "timber_dark", solid=False)
    b.box((HCX, 2.96, POST_Z), (8.30, 0.20, 0.20), "timber_dark", solid=True)
    # Sloped Welsh-slate porch roof (z = +2.15..+4.86)
    b.slab(
        [(HX0 - 0.24, 4.86), (HX1 + 0.24, 4.86), (HX1 + 0.24, HZ1 - 0.08), (HX0 - 0.24, HZ1 - 0.08)],
        y0=2.92,
        y1=3.64,
        material="slate",
        solid=True,
        seen=True,
        bottom_y=[2.96, 2.96, 3.52, 3.52],
        top_y=[3.10, 3.10, 3.66, 3.66],
    )
    # Oak horse hitching rail at front-west porch edge + water-filled timber horse trough + spoked wagon wheels!
    for hx in (-5.05, -2.75):
        b.box((hx, 0.56, 5.05), (0.12, 1.04, 0.12), "timber_dark", solid=True)
    b.box((-3.90, 1.02, 5.05), (2.42, 0.10, 0.10), "oak", solid=True)
    # Water-filled timber horse trough beside front-east porch bay
    b.box((1.55, 0.36, 3.70), (1.70, 0.64, 0.68), "timber_dark", solid=True)
    b.box((1.55, 0.64, 3.70), (1.52, 0.07, 0.52), "water", solid=False)
    # Spoked wooden farm-wagon wheels leaning beside the porch & smithy front wall
    _wagon_wheel(b, -4.45, 0.60, 2.55, radius=0.56, axis="z")
    _wagon_wheel(b, 0.65, 0.60, 2.55, radius=0.56, axis="z")

    # ── 5. Walkable Forge & Wheelwright Interior (FLOOR_Y = 0.04 m) ──────────────
    # Brick blacksmith forge hearth with glowing coal fire bed & tapered iron smoke hood
    b.box((-4.35, 0.48, HCZ), (1.36, 0.88, 1.96), "brick", solid=True)
    b.box((-4.35, 0.98, HCZ), (0.76, 0.12, 0.86), "soot", solid=False)
    b.box((-4.35, 1.04, HCZ), (0.52, 0.11, 0.58), "coal_glow", solid=False)
    b.prism((-4.35, -HCZ, 1.95, 1.32, 1.88), (-4.75, -HCZ, 3.45, 0.66, 0.92), "iron", solid=True)
    # Cast-iron horn anvil on oak block right inside front forge doorway!
    AX, AZ = -2.25, -0.35
    b.box((AX, 0.36, AZ), (0.54, 0.64, 0.54), "timber_dark", solid=True)
    b.box((AX, 0.74, AZ), (0.44, 0.10, 0.24), "iron", solid=False)
    b.box((AX, 0.86, AZ), (0.52, 0.12, 0.20), "iron_bright", solid=False)
    b.box((AX + 0.36, 0.86, AZ), (0.26, 0.08, 0.11), "iron_bright", solid=False)
    # Water-filled oak slack tub beside anvil + rear wheelwright bench
    b.box((-3.00, 0.38, 0.50), (0.58, 0.68, 0.58), "timber", solid=True)
    b.box((-3.00, 0.66, 0.50), (0.48, 0.07, 0.48), "water", solid=False)
    b.box((-1.60, 0.86, -2.55), (2.40, 0.09, 0.74), "oak", solid=True)
    for lx in (-2.68, -0.52):
        for lz in (-2.84, -2.26):
            b.box((lx, 0.44, lz), (0.09, 0.80, 0.09), "timber_dark", solid=False)

    # ── 6. Attached East Wheelwright Timber & Axle Lean-To (x = +3.00..+6.00) ────
    # Flush sloped-top barn-red rear wall (-Z) matching lean-to underside!
    b.slab(
        [(SX0, SZ0 + 0.28), (SX1, SZ0 + 0.28), (SX1, SZ0), (SX0, SZ0)],
        y0=FLOOR_Y,
        y1=3.85,
        material="barn_red",
        solid=True,
        seen=True,
        bottom_y=[FLOOR_Y, FLOOR_Y, FLOOR_Y, FLOOR_Y],
        top_y=[3.82, 2.94, 2.94, 3.82],
    )
    for pz in (SZ0 + 0.16, -0.20, SZ1 - 0.14):
        b.box((SX1 - 0.12, 0.18, pz), (0.30, 0.28, 0.30), "sandstone", solid=True)
        b.box((SX1 - 0.12, 1.62, pz), (0.18, 2.64, 0.18), "timber_dark", solid=True)
    b.box((SX1 - 0.12, 2.96, SCZ), (0.18, 0.20, 5.04), "timber_dark", solid=True)
    b.beam((SX0, 3.80, SZ1 - 0.14), (SX1 - 0.12, 2.96, SZ1 - 0.14), 0.18, 0.20, "timber_dark", solid=True)
    b.slab(
        [(SX0 - 0.10, SZ1 + 0.26), (SX1 + 0.26, SZ1 + 0.26), (SX1 + 0.26, SZ0 - 0.24), (SX0 - 0.10, SZ0 - 0.24)],
        y0=2.88,
        y1=4.02,
        material="slate",
        solid=True,
        seen=True,
        bottom_y=[3.86, 2.90, 2.90, 3.86],
        top_y=[4.00, 3.04, 3.04, 4.00],
    )
    # Wooden farm-wagon axle & twin spoked wheels resting on oak sawhorses inside east lean-to!
    for sz in (-0.85, 0.85):
        b.box((4.45, 0.62, sz), (1.60, 0.10, 0.12), "timber_dark", solid=True)
        b.box((4.45, 0.32, sz), (1.30, 0.56, 0.08), "timber", solid=False)
    b.box((4.45, 0.78, 0.0), (0.14, 0.14, 2.15), "oak", solid=False)
    _wagon_wheel(b, 4.45, 0.78, 1.15, radius=0.52, axis="z")
    _wagon_wheel(b, 4.45, 0.78, -1.15, radius=0.52, axis="z")

    # ── 7. Blank Sign Panels (Zero Text) ──────────────────────────────────────────
    # sign_panel 1: iron-framed fascia signboard centered proudly on outer +Z porch eave
    b.box((HCX, 3.16, 4.90), (3.34, 0.50, 0.06), "iron", solid=False)
    b.box((HCX, 3.16, 4.94), (3.20, 0.42, 0.04), "sign_panel", solid=False)

    # sign_panel 2: hanging wrought-iron trade sign projecting from front-east porch post
    b.box((2.80, 2.66, 5.14), (0.07, 0.07, 1.12), "iron", solid=False)
    b.beam((2.80, 2.25, 4.62), (2.80, 2.64, 5.20), 0.045, 0.045, "iron", solid=False)
    b.box((2.80, 2.12, 5.18), (0.08, 0.66, 1.04), "iron", solid=False)
    b.box((2.80, 2.12, 5.18), (0.11, 0.56, 0.94), "sign_panel", solid=False)

    # ── Export & preview (hide solid-colonly before rendering previews) ──────────
    notes = (
        "1838 Tolvermill Village Smithy and Wheelwright: sandstone-plinth and barn-red timber "
        "blacksmith hall with stepped brick hearth chimney, open front timber shoeing porch "
        "with hitching rail, horse trough & spoked wagon wheels, glowing coal forge & anvil "
        "inside, east wheelwright timber lean-to with wagon axle, and blank sign panels."
    )
    record = oc.export(b.name, [b.seen, b.solid], notes=notes)
    col_obj = bpy.data.objects.get("solid-colonly")
    if col_obj is not None:
        col_obj.hide_render = True
        col_obj.hide_viewport = True
    oc.preview(b.name, record["size_m"])


if __name__ == "__main__":
    build()
