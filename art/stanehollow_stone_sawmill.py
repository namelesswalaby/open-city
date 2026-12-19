"""Standing List Round 13: Stanehollow Quarry Stone Sawmill (`stanehollow_stone_sawmill`).

Design sheet: staging/gemini/design_stanehollow_stone_sawmill.md
1884 Merrock Stone Company steam gang-saw stone-dressing mill for Stanehollow
(`mods/base/lore/city.md:167, 645-663`):
  * West brick steam-boiler & engine house (x = -8.2..-3.4, z = -4.2..+2.8): coursed quarry-
    stone plinth, dark-red brick walls with iron-mullioned windows & rear door, split Welsh-
    slate gable roof, towering 9.90 m tapered iron-banded red-brick boiler smokestack, and a
    2.6 m diameter cast-iron steam flywheel driving the pitman shaft into the cutting bay.
  * Open-sided heavy-timber gang-saw cutting mill (x = -3.4..+8.2, z = -4.2..+3.6): open +Z
    and +X bays on stout braced timber bents over dressed limestone plinths, solid coursed
    quarry-stone rear wall (-Z), split Welsh-slate gable roof & raised glazed clerestory
    daylight lantern (y = 6.10..7.25 m).
  * Walkable cutting floor (`FLOOR_Y = 0.04 m`): narrow-gauge steel trolley tracks running
    from east yard straight into a heavy-timber & cast-iron reciprocating multi-blade stone
    gang-saw frame mid-cut through a giant pale ashlar limestone block on an iron trolley,
    overhead timber sand-slurry hopper, yellow traveling bridge hoist beam, and yard stacks
    of freshly sawn limestone slabs on timber skids.
  * Origin on ground at middle (y = 0.00 m), +Z open cutting yard front.
  * Blank `sign_panel` geometry only (zero text). 2 parts: `stanehollow_stone_sawmill` + `solid-colonly`.

Run with:  python3 art/build.py stanehollow_stone_sawmill
Writes mods/base/models/stanehollow_stone_sawmill.glb and art/data/stanehollow_stone_sawmill_*.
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
    "ashlar_cut": "#d2cec2",
    "slurry": "#b8b4aa",
    "apron": "#7e7b74",
    "brick": "#883f32",
    "slate": "#383e45",
    "timber": "#664c34",
    "timber_dark": "#423020",
    "oak": "#8d6b47",
    "iron": "#282c32",
    "steel_blade": "#707882",
    "safety_yellow": "#d8a422",
    "glass": "#3e5766",
    "soot": "#202020",
    "sign_panel": "#f0ebe0",
}


class SawmillBuild(Build):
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


def _proud_window(b, axis, face_coord, center, y0, y1, width, sign_out=1.0):
    ym = 0.5 * (y0 + y1)
    h = y1 - y0
    out = face_coord + sign_out * 0.04
    out_m = face_coord + sign_out * 0.07
    if axis == "x":
        b.box((center, y0 - 0.07, out_m), (width + 0.26, 0.13, 0.14), "stone_dressed", solid=False)
        b.box((center, y1 + 0.09, out_m), (width + 0.28, 0.18, 0.14), "stone_dressed", solid=False)
        b.box((center, ym, out), (width, h, 0.05), "glass", solid=False)
        for sx in (-1, 1):
            b.box((center + sx * (width * 0.5 - 0.04), ym, out_m), (0.08, h, 0.06), "iron", solid=False)
        for sy in (y0 + 0.04, y1 - 0.04, ym):
            b.box((center, sy, out_m), (width, 0.06, 0.06), "iron", solid=False)
        b.box((center, ym, out_m), (0.05, h, 0.06), "iron", solid=False)
    else:
        b.box((out_m, y0 - 0.07, center), (0.14, 0.13, width + 0.26), "stone_dressed", solid=False)
        b.box((out_m, y1 + 0.09, center), (0.14, 0.18, width + 0.28), "stone_dressed", solid=False)
        b.box((out, ym, center), (0.05, h, width), "glass", solid=False)
        for sz in (-1, 1):
            b.box((out_m, ym, center + sz * (width * 0.5 - 0.04)), (0.06, h, 0.08), "iron", solid=False)
        for sy in (y0 + 0.04, y1 - 0.04, ym):
            b.box((out_m, sy, center), (0.06, 0.06, width), "iron", solid=False)
        b.box((out_m, ym, center), (0.06, h, 0.05), "iron", solid=False)


def _flywheel(b, x, yc, zc, radius=1.28):
    """Massive spoked cast-iron steam engine flywheel facing +/-X."""
    n = 16
    for i in range(n):
        a0 = 2.0 * math.pi * i / n
        a1 = 2.0 * math.pi * (i + 1) / n
        p0 = (x, yc + radius * math.sin(a0), zc + radius * math.cos(a0))
        p1 = (x, yc + radius * math.sin(a1), zc + radius * math.cos(a1))
        b.beam(p0, p1, 0.22, 0.18, "iron", solid=False)
    for k in range(3):
        ang = math.pi * k / 3.0
        ca, sa = math.cos(ang), math.sin(ang)
        b.beam((x, yc - radius * 0.90 * sa, zc - radius * 0.90 * ca), (x, yc + radius * 0.90 * sa, zc + radius * 0.90 * ca), 0.12, 0.12, "iron", solid=False)
    b.box((x, yc, zc), (0.36, 0.42, 0.42), "iron", solid=True)


def _gang_saw_machine(b, cx, cz):
    """Reciprocating multi-blade quarry stone gang-saw frame slicing a giant limestone block."""
    # Four massive corner timber-and-iron guide standards (y = 0.04..4.05 m)
    for sx in (-1.85, 1.85):
        for sz in (-1.35, 1.35):
            b.box((cx + sx, 0.18, cz + sz), (0.42, 0.28, 0.42), "stone_dressed", solid=True)
            b.box((cx + sx, 2.18, cz + sz), (0.28, 3.74, 0.28), "timber_dark", solid=True)
            # Threaded vertical iron lowering screws mounted on inside of each guide post
            b.box((cx + sx * 0.88, 2.20, cz + sz), (0.08, 3.40, 0.08), "steel_blade", solid=False)
    # Top heavy timber cross-gantry tying the 4 standards together (y = 3.95 m)
    for sz in (-1.35, 1.35):
        b.box((cx, 3.96, cz + sz), (4.10, 0.28, 0.26), "timber_dark", solid=True)
    for sx in (-1.85, 1.85):
        b.box((cx + sx, 3.96, cz), (0.26, 0.28, 2.98), "timber_dark", solid=True)

    # Overhead wooden sand-and-water abrasive slurry hopper perched atop gang-saw (y = 4.10..4.85 m)
    b.box((cx, 4.48, cz), (2.40, 0.72, 1.24), "oak", solid=False)
    b.box((cx, 4.86, cz), (2.10, 0.08, 1.00), "slurry", solid=False)

    # Iron narrow-gauge quarry block trolley parked on rails inside the saw bay
    b.box((cx, 0.24, cz), (2.90, 0.16, 1.65), "iron", solid=True)
    for sx in (-1.05, 1.05):
        for sz in (-0.68, 0.68):
            b.box((cx + sx, 0.16, cz + sz), (0.30, 0.30, 0.08), "iron", solid=False)
    # GIANT pale cut-limestone quarry block (2.60 x 1.45 x 1.45 m) being sliced into ashlar slabs!
    b.box((cx, 1.05, cz), (2.60, 1.44, 1.42), "ashlar_cut", solid=True)
    # Dark saw-kerf lines across top of block showing active multi-blade cuts!
    for kz in (-0.42, -0.14, 0.14, 0.42):
        b.box((cx, 1.78, cz + kz), (2.64, 0.04, 0.035), "soot", solid=False)

    # Suspended Reciprocating Steel Sash Frame & 5 Parallel Steel Gang-Saw Blades (y = 1.65..2.05 m)!
    b.box((cx - 1.65, 1.86, cz), (0.14, 0.22, 1.65), "iron", solid=False)
    b.box((cx + 1.65, 1.86, cz), (0.14, 0.22, 1.65), "iron", solid=False)
    for sz in (-0.78, 0.78):
        b.box((cx, 1.86, cz + sz), (3.42, 0.18, 0.12), "iron", solid=False)
    for kz in (-0.42, -0.14, 0.14, 0.42):
        b.box((cx, 1.76, cz + kz), (3.24, 0.20, 0.035), "steel_blade", solid=False)
    # Long iron pitman connecting rod linking the west flywheel crank straight into the gang-saw sash!
    b.beam((cx - 1.65, 1.86, cz), (-3.10, 1.86, cz), 0.12, 0.14, "iron", solid=False)


def build():
    oc.reset()
    shiny = ("glass", "steel_blade")
    mats = {k: oc.mat(k, v, rough=0.32 if k in shiny else 0.90) for k, v in COLOURS.items()}
    bsdf = mats["glass"].node_tree.nodes.get("Principled BSDF")
    for inp in ("Emission Color", "Emission"):
        if inp in bsdf.inputs:
            bsdf.inputs[inp].default_value = (0.44, 0.58, 0.68, 1.0)
            break
    if "Emission Strength" in bsdf.inputs:
        bsdf.inputs["Emission Strength"].default_value = 0.14

    b = SawmillBuild("stanehollow_stone_sawmill", mats)

    FLOOR_Y = 0.04
    EAVE_Y = 4.25
    RIDGE_Y = 6.35

    # ── 1. Quarry Yard Flagged Concrete Pad & Narrow-Gauge Block Trolley Rails ───
    b.box((0.0, 0.02, 0.35), (17.2, 0.04, 10.6), "apron", solid=True)
    # Narrow-gauge iron rails running straight from east yard (+8.4) into the gang-saw bay (-2.0)
    for rz in (-0.80 - 0.68, -0.80 + 0.68):
        b.box((3.20, 0.07, rz), (10.6, 0.07, 0.07), "iron", solid=False)
    for tx in range(-2, 9):
        b.box((float(tx), 0.05, -0.80), (0.18, 0.04, 1.86), "timber_dark", solid=False)

    # ── 2. West Brick Steam-Boiler & Engine House (x = -8.20..-3.40, z = -4.20..+2.80) ──
    BX0, BX1 = -8.20, -3.40
    BZ0, BZ1 = -4.20, 2.80
    BCX = 0.5 * (BX0 + BX1)  # -5.80
    BCZ = 0.5 * (BZ0 + BZ1)  # -0.70
    BW = BX1 - BX0           #  4.80
    BD = BZ1 - BZ0           #  7.00

    # Coursed quarry-stone plinth + dark-red brick engine-house body
    b.box((BCX, 0.54, BCZ), (BW, 1.00, BD), "stone", solid=True)
    b.box((BCX, 2.65, BCZ), (BW, EAVE_Y - 1.04, BD), "brick", solid=True)
    b.box((BCX, 1.06, BCZ), (BW + 0.12, 0.12, BD + 0.12), "stone_dressed", solid=False)
    # Proud iron-mullioned engine-house windows on +Z, -X, -Z
    _proud_window(b, "x", BZ1, BCX, 1.45, 2.95, 1.65, sign_out=1.0)
    _proud_window(b, "z", BX0, -2.10, 1.45, 2.95, 1.50, sign_out=-1.0)
    _proud_window(b, "z", BX0, 0.85, 1.45, 2.95, 1.50, sign_out=-1.0)
    _proud_window(b, "x", BZ0, -4.80, 1.55, 2.95, 1.30, sign_out=-1.0)
    # Rear boiler-house iron door on -Z
    b.box((-6.70, 1.18, BZ0 - 0.04), (1.16, 2.24, 0.09), "iron", solid=False)
    b.box((-6.70, 2.38, BZ0 - 0.05), (1.42, 0.18, 0.14), "stone_dressed", solid=False)

    # Split Welsh-slate gable roof on west boiler house (ridge along Z!)
    b.gable((BCX, EAVE_Y, BCZ), (BW, BD), 1.65, "brick", ridge="z", ends="brick", solid=True)
    b.slab(
        [(BX0 - 0.26, BZ1 + 0.28), (BCX, BZ1 + 0.28), (BCX, BZ0 - 0.28), (BX0 - 0.26, BZ0 - 0.28)],
        y0=EAVE_Y - 0.08,
        y1=EAVE_Y + 1.80,
        material="slate",
        solid=True,
        seen=True,
        bottom_y=[EAVE_Y - 0.08, EAVE_Y + 1.64, EAVE_Y + 1.64, EAVE_Y - 0.08],
        top_y=[EAVE_Y + 0.08, EAVE_Y + 1.80, EAVE_Y + 1.80, EAVE_Y + 0.08],
    )
    b.slab(
        [(BCX, BZ1 + 0.28), (BX1 + 0.20, BZ1 + 0.28), (BX1 + 0.20, BZ0 - 0.28), (BCX, BZ0 - 0.28)],
        y0=EAVE_Y - 0.08,
        y1=EAVE_Y + 1.80,
        material="slate",
        solid=True,
        seen=True,
        bottom_y=[EAVE_Y + 1.64, EAVE_Y - 0.08, EAVE_Y - 0.08, EAVE_Y + 1.64],
        top_y=[EAVE_Y + 1.80, EAVE_Y + 0.08, EAVE_Y + 0.08, EAVE_Y + 1.80],
    )

    # Towering 9.90 m Tapered Iron-Banded Red-Brick Steam-Boiler Smokestack (rear-west corner)
    STK_X, STK_Z = -7.65, -4.55
    b.box((STK_X, 1.30, STK_Z), (1.72, 2.52, 1.72), "stone", solid=True)
    b.box((STK_X, 2.60, STK_Z), (1.84, 0.18, 1.84), "stone_dressed", solid=False)
    b.prism((STK_X, -STK_Z, 2.66, 1.46, 1.46), (STK_X, -STK_Z, 9.75, 0.86, 0.86), "brick", solid=True)
    for hy, hw in ((4.30, 1.38), (6.10, 1.24), (7.90, 1.08), (9.35, 0.94)):
        b.box((STK_X, hy, STK_Z), (hw, 0.09, hw), "iron", solid=False)
    b.box((STK_X, 9.84, STK_Z), (1.04, 0.16, 1.04), "stone_dressed", solid=False)
    b.box((STK_X, 9.93, STK_Z), (0.56, 0.05, 0.56), "soot", solid=False)

    # Massive 2.56 m External Cast-Iron Steam Flywheel mounted against east boiler wall!
    _flywheel(b, -3.12, 1.86, -0.80, radius=1.28)
    b.box((-3.30, 1.86, -0.80), (0.48, 0.28, 0.28), "iron", solid=False)

    # ── 3. Open-Sided Heavy-Timber Gang-Saw Cutting Mill (x = -3.40..+8.20, z = -4.20..+3.60) ──
    MX0, MX1 = -3.40, 8.20
    MZ0, MZ1 = -4.20, 3.60
    MCX = 0.5 * (MX0 + MX1)  # +2.40
    MCZ = 0.5 * (MZ0 + MZ1)  # -0.30
    MW = MX1 - MX0           # 11.60
    MD = MZ1 - MZ0           #  7.80

    # Solid coursed grey quarry-limestone rear wall (-Z)
    b.box((MCX, 0.5 * (FLOOR_Y + EAVE_Y), MZ0 + 0.20), (MW, EAVE_Y - FLOOR_Y, 0.40), "stone", solid=True)
    # East rear corner dressed quoins
    for iy in range(9):
        qy = 0.28 + iy * 0.44
        lx = 0.46 if iy % 2 == 0 else 0.28
        lz = 0.28 if iy % 2 == 0 else 0.46
        b.box((MX1 - lx * 0.5 + 0.02, qy, MZ0 + lz * 0.5 - 0.02), (lx, 0.35, lz), "stone_dressed", solid=False)

    # Heavy braced timber posts along open +Z front & +X east cutting-bay perimeter
    for px in (-3.20, 0.50, 4.20, 7.95):
        b.box((px, 0.20, MZ1 - 0.18), (0.44, 0.34, 0.44), "stone_dressed", solid=True)
        b.box((px, 2.28, MZ1 - 0.18), (0.26, 3.84, 0.26), "timber_dark", solid=True)
        if px > -2.8:
            b.beam((px, 3.35, MZ1 - 0.18), (px - 0.78, 4.12, MZ1 - 0.18), 0.13, 0.13, "timber", solid=False)
        if px < 7.5:
            b.beam((px, 3.35, MZ1 - 0.18), (px + 0.78, 4.12, MZ1 - 0.18), 0.13, 0.13, "timber", solid=False)
        # Overhead tie beam spanning across cutting bay to rear stone wall
        b.box((px, 4.20, MCZ), (0.24, 0.28, MD), "timber_dark", solid=True)
    # Front continuous eaves beam & east gable tie
    b.box((MCX, 4.20, MZ1 - 0.18), (MW, 0.28, 0.26), "timber_dark", solid=True)
    # Split Welsh-slate gable roof & glazed steel clerestory monitor over cutting mill
    b.gable((MCX, EAVE_Y, MCZ), (MW, MD), RIDGE_Y - EAVE_Y, "timber", ridge="x", ends="timber", solid=True)
    b.slab(
        [(MX0 - 0.10, MZ1 + 0.34), (MX1 + 0.34, MZ1 + 0.34), (MX1 + 0.34, MCZ), (MX0 - 0.10, MCZ)],
        y0=EAVE_Y - 0.10,
        y1=RIDGE_Y + 0.16,
        material="slate",
        solid=True,
        seen=True,
        bottom_y=[EAVE_Y - 0.10, EAVE_Y - 0.10, RIDGE_Y, RIDGE_Y],
        top_y=[EAVE_Y + 0.08, EAVE_Y + 0.08, RIDGE_Y + 0.16, RIDGE_Y + 0.16],
    )
    b.slab(
        [(MX0 - 0.10, MCZ), (MX1 + 0.34, MCZ), (MX1 + 0.34, MZ0 - 0.34), (MX0 - 0.10, MZ0 - 0.34)],
        y0=EAVE_Y - 0.10,
        y1=RIDGE_Y + 0.16,
        material="slate",
        solid=True,
        seen=True,
        bottom_y=[RIDGE_Y, RIDGE_Y, EAVE_Y - 0.10, EAVE_Y - 0.10],
        top_y=[RIDGE_Y + 0.16, RIDGE_Y + 0.16, EAVE_Y + 0.08, EAVE_Y + 0.08],
    )
    # Raised Glazed Steel-and-Timber Clerestory Daylight Lantern (y = 6.00..7.28 m)
    b.box((MCX, 6.52, MCZ), (7.60, 1.04, 1.96), "timber_dark", solid=True)
    for sz in (-1, 1):
        b.box((MCX, 6.58, MCZ + sz * 1.00), (7.00, 0.62, 0.05), "glass", solid=False)
        for mx in (-0.8, 0.8, 2.4, 4.0, 5.6):
            b.box((mx, 6.58, MCZ + sz * 1.02), (0.07, 0.68, 0.07), "iron", solid=False)
    b.gable((MCX, 7.04, MCZ), (8.00, 2.40), 0.42, "slate", ridge="x", ends="timber_dark", solid=True)

    # Safety-yellow overhead traveling bridge hoist beam spanning east half of cutting shed (y = 3.88 m)
    b.box((5.20, 3.88, -0.30), (0.34, 0.36, 7.40), "safety_yellow", solid=False)
    b.box((5.20, 3.56, -0.80), (0.48, 0.34, 0.62), "iron", solid=False)

    # ── 4. Centerpiece Multi-Blade Stone Gang-Saw & Yard Stacks of Sawn Ashlar Slabs ──
    _gang_saw_machine(b, 0.85, -0.80)

    # Freshly sawn dressed limestone ashlar blocks & flagstone slabs stacked on timber skids!
    # Stack 1: inside east bay (+X)
    for ly in range(4):
        b.box((5.75, 0.18 + ly * 0.24, 1.65), (2.20, 0.18, 1.25), "ashlar_cut", solid=(ly == 0))
    # Stack 2: front-east yard apron (+Z) awaiting wagons
    for sx in (2.30, 4.60):
        b.box((sx, 0.10, 4.55), (1.70, 0.12, 1.10), "timber_dark", solid=True)
        b.box((sx, 0.48, 4.55), (1.56, 0.64, 0.96), "ashlar_cut", solid=True)
        if sx > 3.0:
            b.box((sx, 1.02, 4.55), (1.42, 0.44, 0.86), "stone_dressed", solid=False)

    # ── 5. Blank Sign Panels (Zero Text) ──────────────────────────────────────────
    # sign_panel 1: iron-framed fascia signboard mounted cleanly proud on the outer +Z roof eave (z = MZ1 + 0.34)
    b.box((MCX, 4.28, MZ1 + 0.38), (4.36, 0.54, 0.06), "iron", solid=False)
    b.box((MCX, 4.28, MZ1 + 0.42), (4.20, 0.46, 0.04), "sign_panel", solid=False)

    # sign_panel 2: timber yard-safety board mounted on +Z brick boiler-house wall
    b.box((BCX, 3.55, BZ1 + 0.04), (1.52, 0.50, 0.05), "timber_dark", solid=False)
    b.box((BCX, 3.55, BZ1 + 0.08), (1.40, 0.42, 0.04), "sign_panel", solid=False)

    # ── Export & preview (hide solid-colonly before rendering previews) ──────────
    notes = (
        "1884 Stanehollow Quarry Stone Sawmill: west brick steam-boiler house with 9.90 m tapered "
        "smokestack & 2.56 m cast-iron flywheel, open-sided heavy-timber cutting mill with glazed "
        "clerestory roof, reciprocating multi-blade stone gang-saw slicing a giant limestone block "
        "on rails, overhead hoist beam, stacked sawn ashlar slabs, and blank sign panels."
    )
    record = oc.export(b.name, [b.seen, b.solid], notes=notes)
    col_obj = bpy.data.objects.get("solid-colonly")
    if col_obj is not None:
        col_obj.hide_render = True
        col_obj.hide_viewport = True
    oc.preview(b.name, record["size_m"])


if __name__ == "__main__":
    build()
