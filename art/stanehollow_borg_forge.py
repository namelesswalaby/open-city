"""Standing List Round 11: Stanehollow Borg Forge & Wagon Works (`stanehollow_borg_forge`).

Design sheet: staging/gemini/design_stanehollow_borg_forge.md
1908 founding forge and quarry wagon works of Sven Borg beside the Old Hole in Stanehollow
(`mods/base/lore/city.md:183-195`):
  * 8.4 x 6.2 m coursed grey quarry-limestone forge hall (x = -6.2..+2.2, z = -3.6..+2.6)
    with alternating dressed stone quoins, Welsh-slate gable roof & louvered ridge smoke
    monitor, massive stepped west stone forge chimney tapering into an iron-banded red-brick
    flue (y = 8.80 m), wide open 3.20 x 2.85 m double wagon-bay doors pinned outward on
    wrought-iron strap hinges, and open rear service door.
  * Walkable flagged forge interior (`FLOOR_Y = 0.04 m`): massive stone-and-firebrick hearth
    with glowing coal fire bed, tapered iron smoke hood & hanging timber-and-leather bellows,
    cast-iron anvil on a heavy oak stump, slack tub, iron stock rack, and smith's workbench.
  * Open east timber-and-slate wagon-wright's lean-to shed (x = +2.2..+7.4, z = -2.8..+2.6)
    sheltering a half-built iron-banded oak quarry tub on timber trestles, spoked iron-tyred
    wagon wheels leaning against the stone wall, and a timber tyre-quenching trough & iron
    wheel rims in the cobbled front yard.
  * Blank `sign_panel` geometry only (zero text): front fascia board over the wagon bay and
    hanging wrought-iron trade sign on the front-east corner pier.
  * Origin on ground at middle (y = 0.00 m), +Z forge yard front.
  * 2 parts: `stanehollow_borg_forge` + `solid-colonly`.

Run with:  python3 art/build.py stanehollow_borg_forge
Writes mods/base/models/stanehollow_borg_forge.glb and art/data/stanehollow_borg_forge_*.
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
    "stone_dressed": "#b3afa4",
    "cobble": "#78756e",
    "firebrick": "#924532",
    "soot": "#222121",
    "coal_glow": "#e8541c",
    "slate": "#383e45",
    "timber": "#5d442f",
    "timber_dark": "#3d2d1f",
    "oak": "#866442",
    "iron": "#292d33",
    "iron_bright": "#5b626b",
    "leather": "#6e3e28",
    "water": "#335869",
    "glass": "#3e5563",
    "brass": "#c49b3c",
    "sign_panel": "#ece7dc",
}


class ForgeBuild(Build):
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


def _smithy_window(b, axis, fixed, center, y0, y1, width, wall_thick, sign_out=1.0):
    ym = 0.5 * (y0 + y1)
    h = y1 - y0
    f = 0.07
    if axis == "x":
        b.box((center, y1 + 0.11, fixed + sign_out * 0.03), (width + 0.32, 0.20, wall_thick + 0.08), "stone_dressed", solid=False)
        b.box((center, y0 - 0.06, fixed + sign_out * 0.05), (width + 0.22, 0.11, wall_thick + 0.12), "stone_dressed", solid=False)
        b.box((center, ym, fixed), (width - 0.08, h - 0.08, 0.04), "glass", solid=False)
        for sx in (-1, 1):
            b.box((center + sx * (width * 0.5 - f * 0.5), ym, fixed), (f, h, wall_thick * 0.50), "iron", solid=False)
        for sy in (y0 + f * 0.5, y1 - f * 0.5, ym):
            b.box((center, sy, fixed), (width, 0.055, wall_thick * 0.50), "iron", solid=False)
        for dx in (-width * 0.18, width * 0.18):
            b.box((center + dx, ym, fixed), (0.045, h - 0.08, 0.07), "iron", solid=False)
    else:
        b.box((fixed + sign_out * 0.03, y1 + 0.11, center), (wall_thick + 0.08, 0.20, width + 0.32), "stone_dressed", solid=False)
        b.box((fixed + sign_out * 0.05, y0 - 0.06, center), (wall_thick + 0.12, 0.11, width + 0.22), "stone_dressed", solid=False)
        b.box((fixed, ym, center), (0.04, h - 0.08, width - 0.08), "glass", solid=False)
        for sz in (-1, 1):
            b.box((fixed, ym, center + sz * (width * 0.5 - f * 0.5)), (wall_thick * 0.50, h, f), "iron", solid=False)
        for sy in (y0 + f * 0.5, y1 - f * 0.5, ym):
            b.box((fixed, sy, center), (wall_thick * 0.50, 0.055, width), "iron", solid=False)
        for dz in (-width * 0.18, width * 0.18):
            b.box((fixed, ym, center + dz), (0.07, h - 0.08, 0.045), "iron", solid=False)


def _wagon_wheel(b, x, y_center, z, radius=0.58, axis="x"):
    """Iron-tyred spoked oak quarry wagon wheel (axis='x' faces +/-X, axis='z' faces +/-Z)."""
    n_seg = 12
    for i in range(n_seg):
        a0 = 2.0 * math.pi * i / n_seg
        a1 = 2.0 * math.pi * (i + 1) / n_seg
        c0, s0 = math.cos(a0), math.sin(a0)
        c1, s1 = math.cos(a1), math.sin(a1)
        if axis == "x":
            p0 = (x, y_center + radius * s0, z + radius * c0)
            p1 = (x, y_center + radius * s1, z + radius * c1)
        else:
            p0 = (x + radius * c0, y_center + radius * s0, z)
            p1 = (x + radius * c1, y_center + radius * s1, z)
        b.beam(p0, p1, 0.08, 0.09, "iron", solid=False)
    # 6 oak spokes across diameter + iron hub
    for k in range(3):
        ang = math.pi * k / 3.0
        ca, sa = math.cos(ang), math.sin(ang)
        if axis == "x":
            b.beam((x, y_center - radius * 0.92 * sa, z - radius * 0.92 * ca), (x, y_center + radius * 0.92 * sa, z + radius * 0.92 * ca), 0.055, 0.055, "oak", solid=False)
        else:
            b.beam((x - radius * 0.92 * ca, y_center - radius * 0.92 * sa, z), (x + radius * 0.92 * ca, y_center + radius * 0.92 * sa, z), 0.055, 0.055, "oak", solid=False)
    b.box((x, y_center, z), (0.18 if axis == "x" else 0.16, 0.18, 0.16 if axis == "x" else 0.18), "iron", solid=False)


def _quarry_tub_on_trestles(b, cx, cz):
    """Half-built Sven Borg iron-banded oak quarry tub resting on two heavy timber trestles."""
    # Two stout timber carpenter trestles (y = 0.04..0.72 m)
    for sx in (-0.82, 0.82):
        b.box((cx + sx, 0.70, cz), (0.14, 0.14, 1.56), "timber_dark", solid=True)
        for sz in (-0.64, 0.64):
            b.beam((cx + sx, 0.70, cz + sz), (cx + sx, 0.04, cz + sz * 1.18), 0.10, 0.10, "timber", solid=False)
    # Heavy oak quarry tub body (2.30 x 1.36 x 0.92 m) sitting atop trestles (y = 0.77..1.69 m)
    b.box((cx, 0.84, cz), (2.30, 0.12, 1.36), "oak", solid=True)
    # Four thick oak side & end planks
    b.box((cx, 1.28, cz + 0.62), (2.30, 0.82, 0.11), "oak", solid=True)
    b.box((cx, 1.28, cz - 0.62), (2.30, 0.82, 0.11), "oak", solid=True)
    b.box((cx - 1.10, 1.28, cz), (0.11, 0.82, 1.26), "oak", solid=True)
    b.box((cx + 1.10, 1.28, cz), (0.11, 0.82, 1.26), "oak", solid=True)
    # Signature over-built Borg wrought-iron perimeter bands (hollow open-top rim!) & corner straps
    for by in (0.94, 1.32, 1.66):
        b.box((cx, by, cz + 0.66), (2.38, 0.07, 0.08), "iron", solid=False)
        b.box((cx, by, cz - 0.66), (2.38, 0.07, 0.08), "iron", solid=False)
        b.box((cx - 1.15, by, cz), (0.08, 0.07, 1.38), "iron", solid=False)
        b.box((cx + 1.15, by, cz), (0.08, 0.07, 1.38), "iron", solid=False)
    for sx in (-1.12, -0.45, 0.45, 1.12):
        for sz in (-0.66, 0.66):
            b.box((cx + sx, 1.28, cz + sz), (0.08, 0.86, 0.06), "iron", solid=False)
    # Small decorative brass builder's plate on front side (blank geometry)
    b.box((cx, 1.14, cz + 0.70), (0.28, 0.20, 0.04), "brass", solid=False)


def build():
    oc.reset()
    shiny = ("glass", "brass", "iron_bright", "water")
    mats = {k: oc.mat(k, v, rough=0.30 if k in shiny else 0.90) for k, v in COLOURS.items()}
    for role, col, strength in (
        ("glass", (0.44, 0.58, 0.68, 1.0), 0.14),
        ("coal_glow", (1.00, 0.34, 0.06, 1.0), 2.50),
    ):
        bsdf = mats[role].node_tree.nodes.get("Principled BSDF")
        for inp in ("Emission Color", "Emission"):
            if inp in bsdf.inputs:
                bsdf.inputs[inp].default_value = col
                break
        if "Emission Strength" in bsdf.inputs:
            bsdf.inputs["Emission Strength"].default_value = strength

    b = ForgeBuild("stanehollow_borg_forge", mats)

    FLOOR_Y = 0.04
    EAVE_Y = 3.85
    RIDGE_Y = 5.95
    WT = 0.38

    # Forge Hall bounds: x = -6.20..+2.20 (8.40 m), z = -3.60..+2.60 (6.20 m)
    FX0, FX1 = -6.20, 2.20
    FZ0, FZ1 = -3.60, 2.60
    FCX = 0.5 * (FX0 + FX1)  # -2.00
    FCZ = 0.5 * (FZ0 + FZ1)  # -0.50
    FW = FX1 - FX0           #  8.40
    FD = FZ1 - FZ0           #  6.20

    # East Wagon-Wright's Shed bounds: x = +2.20..+7.40 (5.20 m), z = -2.80..+2.60 (5.40 m)
    SX0, SX1 = 2.20, 7.40
    SZ0, SZ1 = -2.80, 2.60
    SCX = 0.5 * (SX0 + SX1)  # +4.80
    SCZ = 0.5 * (SZ0 + SZ1)  # -0.10

    # ── 1. Cobbled Forge Yard & Flagged Floor Pad ─────────────────────────────────
    b.box((0.50, 0.02, 0.55), (15.2, 0.04, 9.20), "cobble", solid=True)

    # ── 2. Coursed Quarry-Limestone Forge Hall Walls (y = 0.04..3.85 m) ──────────
    # Front (+Z) wall: wide open 3.20 x 2.85 m wagon-bay doors (x = -3.50..-0.30) + smithy window (+0.45..+1.55)
    _wall_with_openings(
        b, "x", FZ1 - WT * 0.5, FX0, FX1, FLOOR_Y, EAVE_Y, WT, "stone",
        openings=[
            (-3.50, -0.30, FLOOR_Y, 2.89),
            (0.45, 1.55, 1.10, 2.35),
        ],
    )
    # Rear (-Z) wall: open 1.20 x 2.20 m service door (x = -0.20..+1.00) + smithy window (-4.40..-3.00)
    _wall_with_openings(
        b, "x", FZ0 + WT * 0.5, FX0, FX1, FLOOR_Y, EAVE_Y, WT, "stone",
        openings=[
            (-4.40, -3.00, 1.15, 2.40),
            (-0.20, 1.00, FLOOR_Y, 2.24),
        ],
    )
    # West (-X) wall: solid stone backing behind massive interior forge hearth & exterior chimney
    b.box((FX0 + WT * 0.5, 0.5 * (FLOOR_Y + EAVE_Y), FCZ), (WT, EAVE_Y - FLOOR_Y, FD), "stone", solid=True)
    # East (+X) dividing wall between forge hall & wagon shed: wide open 2.20 x 2.60 m internal cart passage (z = -1.10..+1.10)
    _wall_with_openings(
        b, "z", FX1 - WT * 0.5, FZ0, FZ1, FLOOR_Y, EAVE_Y, WT, "stone",
        openings=[(-1.10, 1.10, FLOOR_Y, 2.64)],
    )

    # Alternating dressed limestone corner quoins on forge hall corners
    for iy in range(8):
        qy = 0.28 + iy * 0.45
        lx = 0.46 if iy % 2 == 0 else 0.28
        lz = 0.28 if iy % 2 == 0 else 0.46
        for sx, cx in ((-1, FX0), (1, FX1)):
            for sz, cz in ((-1, FZ0), (1, FZ1)):
                b.box((cx - sx * (lx * 0.5 - 0.02), qy, cz - sz * (lz * 0.5 - 0.02)), (lx, 0.36, lz), "stone_dressed", solid=False)

    # Smithy iron-mullioned windows
    _smithy_window(b, "x", FZ1 - WT * 0.5, 1.00, 1.10, 2.35, 1.10, WT, sign_out=1.0)
    _smithy_window(b, "x", FZ0 + WT * 0.5, -3.70, 1.15, 2.40, 1.40, WT, sign_out=-1.0)

    # Front (+Z) Wagon-Bay Lintel & Twin Heavy Oak Doors Pinned Outward on Wrought-Iron Strap Hinges
    b.box((-1.90, 3.02, FZ1 + 0.03), (3.80, 0.26, WT + 0.10), "stone_dressed", solid=False)
    for dx in (-3.50, -0.30):
        b.box((dx, 1.46, FZ1 - 0.14), (0.12, 2.84, 0.30), "timber_dark", solid=False)
    # Left door leaf pinned open against front wall (-5.12..-3.56)
    b.box((-4.34, 1.46, FZ1 + 0.07), (1.54, 2.80, 0.08), "timber", solid=False)
    for hy in (0.58, 1.46, 2.34):
        b.box((-4.15, hy, FZ1 + 0.13), (1.16, 0.08, 0.035), "iron", solid=False)
    # Right door leaf angled/pinned open slightly outward to stay clear of the east window (+0.45)
    b.beam((-0.26, 1.46, FZ1 + 0.04), (0.36, 1.46, FZ1 + 1.44), 0.08, 2.80, "timber", solid=True)
    for hy in (0.58, 1.46, 2.34):
        b.beam((-0.24, hy, FZ1 + 0.08), (0.28, hy, FZ1 + 1.24), 0.10, 0.08, "iron", solid=False)

    # Rear (-Z) service doorway lintel & open plank door
    b.box((0.40, 2.36, FZ0 - 0.02), (1.56, 0.22, WT + 0.08), "stone_dressed", solid=False)
    b.box((1.58, 1.14, FZ0 - 0.07), (1.14, 2.18, 0.07), "timber", solid=False)

    # ── 3. Forge Hall Roof: Flush Stone Gables, Split Welsh-Slate Slopes & Smoke Monitor ──
    b.gable((FCX, EAVE_Y, FCZ), (FW, FD), RIDGE_Y - EAVE_Y, "stone", ridge="x", ends="stone", solid=True)
    # Front (+Z) Welsh-slate slope (z = FCZ..FZ1+0.36)
    b.slab(
        [(FX0 - 0.24, FZ1 + 0.36), (FX1 + 0.24, FZ1 + 0.36), (FX1 + 0.24, FCZ), (FX0 - 0.24, FCZ)],
        y0=EAVE_Y - 0.10,
        y1=RIDGE_Y + 0.16,
        material="slate",
        solid=True,
        seen=True,
        bottom_y=[EAVE_Y - 0.10, EAVE_Y - 0.10, RIDGE_Y, RIDGE_Y],
        top_y=[EAVE_Y + 0.06, EAVE_Y + 0.06, RIDGE_Y + 0.16, RIDGE_Y + 0.16],
    )
    # Rear (-Z) Welsh-slate slope (z = FZ0-0.36..FCZ)
    b.slab(
        [(FX0 - 0.24, FCZ), (FX1 + 0.24, FCZ), (FX1 + 0.24, FZ0 - 0.36), (FX0 - 0.24, FZ0 - 0.36)],
        y0=EAVE_Y - 0.10,
        y1=RIDGE_Y + 0.16,
        material="slate",
        solid=True,
        seen=True,
        bottom_y=[RIDGE_Y, RIDGE_Y, EAVE_Y - 0.10, EAVE_Y - 0.10],
        top_y=[RIDGE_Y + 0.16, RIDGE_Y + 0.16, EAVE_Y + 0.06, EAVE_Y + 0.06],
    )
    # Stone ridge cap + iron gutters on +Z and -Z eaves
    b.box((FCX, RIDGE_Y + 0.18, FCZ), (FW + 0.56, 0.14, 0.24), "stone_dressed", solid=False)
    b.box((FCX, EAVE_Y - 0.10, FZ1 + 0.38), (FW + 0.54, 0.09, 0.10), "iron", solid=False)
    b.box((FCX, EAVE_Y - 0.10, FZ0 - 0.38), (FW + 0.54, 0.09, 0.10), "iron", solid=False)

    # Centered Louvered Timber-and-Slate Ridge Smoke Monitor (y = 5.65..6.88 m)
    b.box((FCX, 6.08, FCZ), (3.40, 0.86, 1.36), "timber_dark", solid=True)
    for lx in (-3.30, -2.65, -2.00, -1.35, -0.70):
        b.box((lx, 6.18, FCZ + 0.70), (0.46, 0.44, 0.05), "soot", solid=False)
        b.box((lx, 6.18, FCZ - 0.70), (0.46, 0.44, 0.05), "soot", solid=False)
    b.gable((FCX, 6.50, FCZ), (3.76, 1.72), 0.44, "slate", ridge="x", ends="timber_dark", solid=True)

    # ── 4. Massive West Stepped Stone & Iron-Banded Brick Forge Chimney (y = 0..8.80 m) ──
    CH_X, CH_Z = FX0 - 0.42, FCZ
    # Battered lower stone chimney breast (y = 0.00..4.55 m)
    b.prism((CH_X, -CH_Z, 0.00, 1.56, 2.50), (CH_X, -CH_Z, 4.55, 1.24, 1.76), "stone", solid=True)
    b.box((CH_X, 4.62, CH_Z), (1.36, 0.18, 1.88), "stone_dressed", solid=False)
    # Tapered iron-banded firebrick forge flue rising from y = 4.68 to 8.65 m
    b.prism((CH_X, -CH_Z, 4.68, 1.12, 1.32), (CH_X, -CH_Z, 8.65, 0.78, 0.88), "firebrick", solid=True)
    for hy, hw, hd in ((5.70, 1.08, 1.26), (6.80, 0.98, 1.12), (7.90, 0.88, 0.98)):
        b.box((CH_X, hy, CH_Z), (hw, 0.08, hd), "iron", solid=False)
    b.box((CH_X, 8.73, CH_Z), (0.94, 0.16, 1.04), "stone_dressed", solid=False)
    b.box((CH_X, 8.82, CH_Z), (0.50, 0.05, 0.56), "soot", solid=False)

    # ── 5. Walkable Forge Hall Interior: Glowing Coal Hearth, Bellows, Anvil & Bench ──
    # Stone & firebrick blacksmith forge hearth along interior west wall (x = -5.80..-4.30, z = -1.60..+0.60)
    b.box((-5.05, 0.48, FCZ), (1.50, 0.88, 2.20), "stone_dark", solid=True)
    b.box((-5.05, 0.96, FCZ), (1.58, 0.10, 2.28), "firebrick", solid=False)
    # Glowing red-orange blacksmith coal fire bed right on top of the hearth!
    b.box((-5.05, 1.06, FCZ), (0.86, 0.14, 0.96), "soot", solid=False)
    b.box((-5.05, 1.12, FCZ), (0.58, 0.12, 0.64), "coal_glow", solid=False)
    # Tapered black-iron smoke hood rising above hearth into chimney breast
    b.prism((-5.05, -FCZ, 1.98, 1.48, 2.12), (-5.45, -FCZ, 3.65, 0.72, 1.04), "iron", solid=True)
    # Hanging timber-and-leather blacksmith bellows beside the hearth (z = -2.25)
    b.box((-4.95, 1.55, -2.25), (1.24, 0.10, 0.88), "timber", solid=False)
    b.box((-4.95, 1.25, -2.25), (1.16, 0.46, 0.80), "leather", solid=False)
    b.box((-4.95, 1.00, -2.25), (1.24, 0.10, 0.88), "timber", solid=False)
    b.beam((-4.40, 1.95, -2.25), (-3.85, 1.25, -2.25), 0.06, 0.06, "iron", solid=False)

    # Heavy oak anvil stump & cast-iron horn anvil right in the center of the forge floor!
    AX, AZ = -2.45, -0.35
    b.box((AX, 0.36, AZ), (0.58, 0.64, 0.58), "timber_dark", solid=True)
    b.box((AX, 0.52, AZ), (0.62, 0.07, 0.62), "iron", solid=False)
    # Anvil base, waist, face, and tapered bick horn
    b.box((AX, 0.73, AZ), (0.48, 0.10, 0.28), "iron", solid=False)
    b.box((AX, 0.84, AZ), (0.34, 0.14, 0.20), "iron", solid=False)
    b.box((AX, 0.95, AZ), (0.56, 0.12, 0.22), "iron_bright", solid=False)
    b.box((AX + 0.40, 0.95, AZ), (0.28, 0.09, 0.12), "iron_bright", solid=False)

    # Water-filled timber slack tub beside anvil
    b.box((-3.30, 0.40, 0.55), (0.64, 0.72, 0.64), "timber", solid=True)
    b.box((-3.30, 0.68, 0.55), (0.54, 0.08, 0.54), "water", solid=False)
    for hy in (0.22, 0.58):
        b.box((-3.30, hy, 0.55), (0.68, 0.05, 0.68), "iron", solid=False)

    # Heavy smith's timber workbench & leg vise along rear-west interior wall
    b.box((-3.20, 0.86, -2.95), (2.40, 0.09, 0.76), "oak", solid=True)
    for lx in (-4.28, -2.12):
        for lz in (-3.25, -2.65):
            b.box((lx, 0.44, lz), (0.10, 0.80, 0.10), "timber_dark", solid=False)

    # ── 6. Open East Timber-and-Slate Wagon-Wright's Shed (x = +2.20..+7.40) ─────
    # Sloped-top limestone rear wall (-Z, z = -2.80..-2.46) matching lean-to roof underside flush!
    b.slab(
        [(SX0, SZ0 + 0.34), (SX1, SZ0 + 0.34), (SX1, SZ0), (SX0, SZ0)],
        y0=FLOOR_Y,
        y1=4.22,
        material="stone",
        solid=True,
        seen=True,
        bottom_y=[FLOOR_Y, FLOOR_Y, FLOOR_Y, FLOOR_Y],
        top_y=[4.20, 3.12, 3.12, 4.20],
    )
    # East timber post-and-board half wall (x = +7.30, y = 0.04..1.45 m) with open airy top
    b.box((SX1 - 0.08, 0.74, SCZ), (0.14, 1.40, 5.20), "timber", solid=True)
    # Three stout timber posts along east side (x = +7.30) + front eaves post (x = +4.80, z = +2.46)
    for pz in (SZ0 + 0.18, -0.10, SZ1 - 0.14):
        b.box((SX1 - 0.10, 0.18, pz), (0.34, 0.28, 0.34), "stone_dressed", solid=True)
        b.box((SX1 - 0.10, 1.72, pz), (0.22, 2.86, 0.22), "timber_dark", solid=True)
    # Mid-front post supporting lean-to front beam (leaving wide 2.4 m openings)
    b.box((4.80, 0.18, SZ1 - 0.14), (0.34, 0.28, 0.34), "stone_dressed", solid=True)
    b.box((4.80, 1.98, SZ1 - 0.14), (0.22, 3.36, 0.22), "timber_dark", solid=True)
    # East eave beam + sloped front header beam + knee braces
    b.box((SX1 - 0.10, 3.16, SCZ), (0.22, 0.24, 5.56), "timber_dark", solid=True)
    b.beam((FX1, 4.12, SZ1 - 0.14), (SX1 - 0.10, 3.16, SZ1 - 0.14), 0.22, 0.24, "timber_dark", solid=True)
    b.beam((4.80, 2.95, SZ1 - 0.14), (4.15, 3.72, SZ1 - 0.14), 0.11, 0.11, "timber", solid=False)
    b.beam((4.80, 2.95, SZ1 - 0.14), (5.45, 3.48, SZ1 - 0.14), 0.11, 0.11, "timber", solid=False)
    # Sloped Welsh-slate lean-to roof (x = +2.10..+7.65, z = -3.05..+2.85, sloping from y=4.34 at x=2.10 down to y=3.14 at x=7.65)
    b.slab(
        [(FX1 - 0.10, SZ1 + 0.25), (SX1 + 0.26, SZ1 + 0.25), (SX1 + 0.26, SZ0 - 0.25), (FX1 - 0.10, SZ0 - 0.25)],
        y0=3.08,
        y1=4.40,
        material="slate",
        solid=True,
        seen=True,
        bottom_y=[4.20, 3.08, 3.08, 4.20],
        top_y=[4.36, 3.24, 3.24, 4.36],
    )
    # Exposed sloped rafters under wagon-shed roof
    for rz in (-2.50, -1.25, 0.0, 1.25, 2.38):
        b.beam((FX1, 4.14, rz), (SX1 + 0.10, 3.06, rz), 0.10, 0.14, "timber", solid=False)

    # Half-built iron-banded Sven Borg quarry tub on timber trestles inside wagon shed!
    _quarry_tub_on_trestles(b, 4.75, 0.15)

    # Spoked iron-tyred wooden quarry wagon wheels leaning against rear stone wall & front yard
    _wagon_wheel(b, 3.45, 0.64, -2.26, radius=0.58, axis="z")
    _wagon_wheel(b, 4.85, 0.64, -2.26, radius=0.58, axis="z")
    _wagon_wheel(b, 6.20, 0.64, -2.26, radius=0.58, axis="z")

    # Front cobbled yard: water-filled timber tyre-quenching trough + stacked iron tyres!
    b.box((4.40, 0.42, 4.15), (2.20, 0.76, 0.86), "timber_dark", solid=True)
    b.box((4.40, 0.76, 4.15), (2.00, 0.08, 0.68), "water", solid=False)
    for tx in (3.55, 5.25):
        b.box((tx, 0.42, 4.15), (0.07, 0.78, 0.90), "iron", solid=False)
    # Stacked wrought-iron wagon wheel rims beside the quenching trough
    _wagon_wheel(b, 6.35, 0.62, 3.75, radius=0.56, axis="z")
    _wagon_wheel(b, 6.65, 0.62, 3.40, radius=0.56, axis="z")

    # ── 7. Blank Sign Panels (Zero Text) ──────────────────────────────────────────
    # sign_panel 1: wrought-iron-framed fascia board centered above +Z wagon-bay doorway
    b.box((-1.90, 3.48, FZ1 + 0.06), (3.54, 0.52, 0.06), "iron", solid=False)
    b.box((-1.90, 3.48, FZ1 + 0.10), (3.40, 0.44, 0.04), "sign_panel", solid=False)

    # sign_panel 2: hanging wrought-iron trade sign projecting from front-east stone corner pier
    b.box((FX1 + 0.04, 3.24, FZ1 + 0.62), (0.08, 0.08, 1.32), "iron", solid=False)
    b.beam((FX1 + 0.04, 2.75, FZ1 + 0.04), (FX1 + 0.04, 3.22, FZ1 + 0.68), 0.05, 0.05, "iron", solid=False)
    for sz in (FZ1 + 0.34, FZ1 + 1.00):
        b.box((FX1 + 0.04, 3.06, sz), (0.04, 0.30, 0.04), "iron", solid=False)
    b.box((FX1 + 0.04, 2.66, FZ1 + 0.68), (0.08, 0.72, 1.12), "iron", solid=False)
    b.box((FX1 + 0.04, 2.66, FZ1 + 0.68), (0.11, 0.62, 1.00), "sign_panel", solid=False)

    # ── Export & preview (hide solid-colonly before rendering previews) ──────────
    notes = (
        "1908 Stanehollow Borg Forge and Wagon Works: coursed quarry-limestone blacksmith hall "
        "with massive west stone-and-brick forge chimney, ridge smoke monitor, glowing coal "
        "hearth & anvil inside, open east timber wagon-wright's shed with iron-banded quarry "
        "tub on trestles, spoked wheels, quenching trough, and blank sign panels."
    )
    record = oc.export(b.name, [b.seen, b.solid], notes=notes)
    col_obj = bpy.data.objects.get("solid-colonly")
    if col_obj is not None:
        col_obj.hide_render = True
        col_obj.hide_viewport = True
    oc.preview(b.name, record["size_m"])


if __name__ == "__main__":
    build()
