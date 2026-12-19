"""Standing List Round 10: Stanehollow Quarry Lime Kiln (`stanehollow_lime_kiln`).

Design sheet: staging/gemini/design_stanehollow_lime_kiln.md
1864 twin-pot battered quarry-limestone draw kiln and attached lime-packer's shed
(`mods/base/lore/city.md:645-672`):
  * Twin-pot quarry-limestone draw kiln (x = -6.2..+0.8, z = -3.8..+1.8): massive lower stone
    piers framing two deep firebrick-lined arched draw-eyes (1.40 m wide x 2.50 m crown) with
    iron draw grates, spilled quicklime mounds, and iron tie-rod star plates; battered
    limestone prism stack tapering from y = 3.10 to 6.20 m; dressed stone coping, dry-stone
    charging parapet with twin recessed brick pot mouths, iron quarry tipping tub, and a
    rear-west tapered firebrick draft chimney with iron hoops rising to y = 9.45 m.
  * Front timber-and-slate draw-shed canopy (x = -6.4..+1.0, z = +1.8..+4.9): flagged apron,
    four timber posts on stone plinths with knee braces, pitched Welsh-slate lean-to roof
    keeping rain off drawn quicklime, quarry wheelbarrow, sack scale, and blank fascia sign.
  * Walkable east quarry-stone lime-packer's shed (x = +0.8..+6.4, z = -2.0..+2.8): open
    1.60 x 2.35 m weathered timber double doors, flagged floor (y = 0.04 m), stacked canvas
    lime sacks on duckboards, tally desk, mullioned windows, and blank door notice board.
  * Walkable rear two-flight timber trestle charging stair (z = -5.0..-2.6): ascending from
    ground level (x = +6.4) via a y = 3.10 m mid-landing to the y = 6.20 m kiln charging deck.
  * Origin on ground at middle (y = 0.00 m), +Z front draw-shed apron, -Z quarry bank side.
  * Blank `sign_panel` geometry only (zero text). 2 parts: `stanehollow_lime_kiln` + `solid-colonly`.

Run with:  python3 art/build.py stanehollow_lime_kiln
Writes mods/base/models/stanehollow_lime_kiln.glb and art/data/stanehollow_lime_kiln_*.
"""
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
    "flags": "#7e7c74",
    "firebrick": "#8f4532",
    "brick_soot": "#4d2f27",
    "soot": "#242222",
    "ember_ash": "#5e5752",
    "lime_white": "#eae6da",
    "slate": "#383e45",
    "timber": "#5a4431",
    "timber_dark": "#3d2e21",
    "plank": "#7d6449",
    "iron": "#2b2f35",
    "rust": "#6e3f2c",
    "sack": "#c7b99b",
    "glass": "#3e5563",
    "trim_cream": "#e5dfd1",
    "brass": "#c49c3d",
    "sign_panel": "#ece7dc",
}


class KilnBuild(Build):
    """Thin Build subclass that resolves material role names via a dict."""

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


def _shed_window(b, axis, fixed, center, y0, y1, width, wall_thick, sign_out=1.0):
    ym = 0.5 * (y0 + y1)
    h = y1 - y0
    f = 0.07
    if axis == "x":
        b.box((center, y1 + 0.10, fixed + sign_out * 0.03), (width + 0.30, 0.18, wall_thick + 0.08), "stone_dressed", solid=False)
        b.box((center, y0 - 0.06, fixed + sign_out * 0.05), (width + 0.22, 0.11, wall_thick + 0.12), "stone_dressed", solid=False)
        b.box((center, ym, fixed), (width - 0.10, h - 0.10, 0.04), "glass", solid=False)
        for sx in (-1, 1):
            b.box((center + sx * (width * 0.5 - f * 0.5), ym, fixed), (f, h, wall_thick * 0.5), "timber_dark", solid=False)
        for sy in (y0 + f * 0.5, y1 - f * 0.5):
            b.box((center, sy, fixed), (width, f, wall_thick * 0.5), "timber_dark", solid=False)
        b.box((center, ym, fixed), (0.045, h - 0.12, 0.07), "timber_dark", solid=False)
        b.box((center, ym, fixed), (width - 0.12, 0.045, 0.07), "timber_dark", solid=False)
    else:
        b.box((fixed + sign_out * 0.03, y1 + 0.10, center), (wall_thick + 0.08, 0.18, width + 0.30), "stone_dressed", solid=False)
        b.box((fixed + sign_out * 0.05, y0 - 0.06, center), (wall_thick + 0.12, 0.11, width + 0.22), "stone_dressed", solid=False)
        b.box((fixed, ym, center), (0.04, h - 0.10, width - 0.10), "glass", solid=False)
        for sz in (-1, 1):
            b.box((fixed, ym, center + sz * (width * 0.5 - f * 0.5)), (wall_thick * 0.5, h, f), "timber_dark", solid=False)
        for sy in (y0 + f * 0.5, y1 - f * 0.5):
            b.box((fixed, sy, center), (wall_thick * 0.5, f, width), "timber_dark", solid=False)
        b.box((fixed, ym, center), (0.07, h - 0.12, 0.045), "timber_dark", solid=False)
        b.box((fixed, ym, center), (0.07, 0.045, width - 0.12), "timber_dark", solid=False)


def _draw_eye(b, cx, z_front, z_back):
    """Build a brick-lined arched draw-eye recess (clear width 1.40 m, height 2.50 m)."""
    eye_w = 1.40
    depth = z_front - z_back
    zm = 0.5 * (z_front + z_back)
    for sx in (-1, 1):
        b.box((cx + sx * (eye_w * 0.5 - 0.06), 1.05, zm), (0.12, 2.02, depth), "firebrick", solid=True)
    b.box((cx, 1.30, z_back + 0.08), (eye_w, 2.52, 0.16), "brick_soot", solid=True)
    b.box((cx, 0.72, z_back + 0.20), (0.86, 1.05, 0.18), "soot", solid=False)
    b.box((cx, 1.24, z_back + 0.28), (0.94, 0.08, 0.09), "iron", solid=False)
    b.box((cx, 0.42, z_back + 0.28), (0.94, 0.08, 0.09), "iron", solid=False)
    for i in range(6):
        bx = cx - 0.35 + i * 0.14
        b.box((bx, 0.83, z_back + 0.28), (0.04, 0.82, 0.045), "iron", solid=False)
    steps = [
        (0.58, 0.16, 1.98, 2.18),
        (0.42, 0.20, 2.16, 2.36),
        (0.22, 0.24, 2.34, 2.52),
    ]
    for dx, sw, y0, y1 in steps:
        ym = 0.5 * (y0 + y1)
        yh = y1 - y0
        for sx in (-1, 1):
            b.box((cx + sx * dx, ym, zm), (sw, yh, depth + 0.04), "firebrick", solid=True)
    b.box((cx, 2.48, zm), (0.28, 0.24, depth + 0.06), "firebrick", solid=True)
    b.box((cx, 2.84, zm), (eye_w + 0.04, 0.52, depth), "stone", solid=True)
    b.box((cx, 2.74, z_front + 0.03), (eye_w + 0.32, 0.22, 0.10), "stone_dressed", solid=False)
    b.box((cx, 0.14, z_back + 0.65), (0.92, 0.20, 0.72), "ember_ash", solid=False)
    b.box((cx + 0.08, 0.13, z_front - 0.55), (0.76, 0.18, 0.78), "lime_white", solid=False)
    b.box((cx - 0.04, 0.24, z_front - 0.58), (0.48, 0.12, 0.48), "lime_white", solid=False)


def _wheelbarrow(b, x, z):
    """Iron-banded wooden quarry wheelbarrow heaped with pale lime."""
    b.box((x + 0.78, 0.24, z), (0.44, 0.44, 0.07), "iron", solid=False)
    b.box((x + 0.78, 0.24, z), (0.24, 0.24, 0.09), "timber_dark", solid=False)
    for sz in (-0.28, 0.28):
        b.box((x - 0.02, 0.42, z + sz), (1.68, 0.07, 0.06), "timber", solid=False)
        b.box((x - 0.46, 0.23, z + sz), (0.07, 0.38, 0.07), "iron", solid=False)
    b.box((x + 0.06, 0.58, z), (0.86, 0.36, 0.62), "plank", solid=True)
    for sx in (-0.34, 0.46):
        b.box((x + sx, 0.58, z), (0.05, 0.38, 0.66), "iron", solid=False)
    b.box((x + 0.06, 0.80, z), (0.72, 0.16, 0.50), "lime_white", solid=False)
    b.box((x + 0.04, 0.90, z), (0.46, 0.12, 0.34), "lime_white", solid=False)


def _sack_stack(b, x0, z0, cols, rows, layers):
    """Timber duckboard pallet stacked with pale canvas lime sacks."""
    w = cols * 0.58 + 0.16
    d = rows * 0.42 + 0.16
    cx = x0 + w * 0.5
    cz = z0 + d * 0.5
    b.box((cx, 0.10, cz), (w, 0.12, d), "timber_dark", solid=True)
    for ly in range(layers):
        y = 0.27 + ly * 0.22
        c_cnt = max(1, cols - (1 if ly == layers - 1 and cols > 2 else 0))
        for ic in range(c_cnt):
            for ir in range(rows):
                sx = x0 + 0.36 + ic * 0.56 + (0.04 if ly % 2 else 0.0)
                sz = z0 + 0.28 + ir * 0.40
                b.box((sx, y, sz), (0.50, 0.20, 0.34), "sack", solid=(ly == 0))


def _tipping_tub(b, cx, y_base, cz):
    """Narrow-gauge iron quarry tipping tub on short rails at the upper kiln deck."""
    for sz in (-0.34, 0.34):
        b.box((cx, y_base + 0.03, cz + sz), (1.80, 0.06, 0.06), "iron", solid=False)
    b.box((cx, y_base + 0.22, cz), (1.10, 0.08, 0.72), "iron", solid=False)
    for sx in (-0.36, 0.36):
        for sz in (-0.34, 0.34):
            b.box((cx + sx, y_base + 0.14, cz + sz), (0.24, 0.24, 0.06), "iron", solid=False)
    b.box((cx, y_base + 0.58, cz), (1.16, 0.62, 0.86), "rust", solid=True)
    b.box((cx, y_base + 0.90, cz), (1.22, 0.07, 0.92), "iron", solid=False)
    b.box((cx, y_base + 0.95, cz), (0.98, 0.14, 0.72), "stone_dressed", solid=False)
    b.box((cx - 0.08, y_base + 1.04, cz + 0.05), (0.62, 0.12, 0.44), "stone", solid=False)


def _stair_flight(b, x0, x1, zc, y0, y1, width=1.18, steps=12):
    """Walkable timber trestle stair flight along X (from x0,y0 to x1,y1) with ramp collider."""
    dx = x1 - x0
    dy = y1 - y0
    r_lo = min(x0, x1)
    r_hi = max(x0, x1)
    z_lo = zc - width * 0.5
    z_hi = zc + width * 0.5
    y_left = y0 if x0 < x1 else y1
    y_right = y1 if x0 < x1 else y0
    outline = [(r_lo, z_hi), (r_hi, z_hi), (r_hi, z_lo), (r_lo, z_lo)]
    b.slab(
        outline,
        y0=0.0,
        y1=1.0,
        material="timber",
        solid=True,
        seen=False,
        bottom_y=[max(0.0, y_left - 0.18), max(0.0, y_right - 0.18), max(0.0, y_right - 0.18), max(0.0, y_left - 0.18)],
        top_y=[y_left, y_right, y_right, y_left],
    )
    for sz in (-width * 0.5 - 0.04, width * 0.5 + 0.04):
        b.beam((x0, y0 - 0.08, zc + sz), (x1, y1 - 0.08, zc + sz), 0.10, 0.22, "timber_dark", solid=False)
    step_dx = dx / steps
    step_dy = dy / steps
    tread_len = abs(step_dx) + 0.04
    for i in range(steps):
        tx = x0 + (i + 0.5) * step_dx
        ty = y0 + (i + 0.85) * step_dy
        b.box((tx, ty, zc), (tread_len, 0.06, width), "plank", solid=False)
    for sz in (-width * 0.5 - 0.04, width * 0.5 + 0.04):
        b.beam((x0, y0 + 0.96, zc + sz), (x1, y1 + 0.96, zc + sz), 0.07, 0.08, "timber", solid=False)
        b.beam((x0, y0 + 0.52, zc + sz), (x1, y1 + 0.52, zc + sz), 0.05, 0.06, "timber", solid=False)
        for k in range(5):
            t = k / 4.0
            px = x0 + t * dx
            py = y0 + t * dy
            b.box((px, py + 0.50, zc + sz), (0.08, 1.00, 0.08), "timber_dark", solid=False)
    for t in (0.33, 0.67, 1.0):
        px = x0 + t * dx
        py = y0 + t * dy - 0.10
        if py > 0.35:
            for sz in (-width * 0.5 - 0.04, width * 0.5 + 0.04):
                b.box((px, py * 0.5, zc + sz), (0.16, py, 0.16), "timber_dark", solid=True)
            b.box((px, py - 0.10, zc), (0.16, 0.16, width + 0.24), "timber_dark", solid=False)
            if py > 1.80:
                b.box((px, py * 0.5, zc), (0.12, 0.14, width + 0.20), "timber_dark", solid=False)
                b.beam((px, 0.25, zc - width * 0.5), (px, py - 0.25, zc + width * 0.5), 0.09, 0.09, "timber", solid=False)
                b.beam((px, 0.25, zc + width * 0.5), (px, py - 0.25, zc - width * 0.5), 0.09, 0.09, "timber", solid=False)


def build():
    oc.reset()
    shiny = ("glass", "brass", "iron")
    mats = {k: oc.mat(k, v, rough=0.35 if k in shiny else 0.90) for k, v in COLOURS.items()}
    bsdf = mats["glass"].node_tree.nodes.get("Principled BSDF")
    for inp in ("Emission Color", "Emission"):
        if inp in bsdf.inputs:
            bsdf.inputs[inp].default_value = (0.45, 0.58, 0.66, 1.0)
            break
    if "Emission Strength" in bsdf.inputs:
        bsdf.inputs["Emission Strength"].default_value = 0.14

    b = KilnBuild("stanehollow_lime_kiln", mats)
    FLOOR_Y = 0.04

    # ── 1. Flagged Limestone Apron & Ground Pads ──────────────────────────────────
    b.box((-2.70, 0.02, 0.45), (7.60, 0.04, 9.00), "flags", solid=True)
    b.box((3.60, 0.02, 0.70), (5.80, 0.04, 5.60), "flags", solid=True)
    b.box((6.50, 0.02, -3.40), (1.40, 0.04, 1.80), "stone_dark", solid=True)

    # ── 2. Twin-Pot Draw Kiln Lower Masonry Base (y = 0.04..3.10 m) ───────────────
    KILN_X0, KILN_X1 = -6.20, 0.80
    KILN_Z0, KILN_Z1 = -3.80, 1.80
    KILN_CX = 0.5 * (KILN_X0 + KILN_X1)
    KILN_CZ = 0.5 * (KILN_Z0 + KILN_Z1)
    KILN_W = KILN_X1 - KILN_X0
    KILN_D = KILN_Z1 - KILN_Z0

    for x0, x1 in ((-6.20, -4.80), (-3.40, -2.00), (-0.60, 0.80)):
        b.box((0.5 * (x0 + x1), 1.57, KILN_CZ), (x1 - x0, 3.06, KILN_D), "stone", solid=True)
        b.box((0.5 * (x0 + x1), 0.24, KILN_Z1 + 0.03), (x1 - x0 + 0.08, 0.40, 0.10), "stone_dark", solid=False)

    b.box((-2.70, 1.57, -2.20), (4.20, 3.06, 3.20), "stone", solid=True)
    _draw_eye(b, -4.10, KILN_Z1, -0.60)
    _draw_eye(b, -1.30, KILN_Z1, -0.60)

    b.box((KILN_CX, 3.12, KILN_CZ), (KILN_W + 0.16, 0.20, KILN_D + 0.16), "stone_dressed", solid=False)

    for iy in range(7):
        qy = 0.30 + iy * 0.42
        long_x = 0.46 if iy % 2 == 0 else 0.28
        long_z = 0.28 if iy % 2 == 0 else 0.46
        b.box((KILN_X0 + long_x * 0.5 - 0.02, qy, KILN_Z1 - long_z * 0.5 + 0.02), (long_x, 0.34, long_z), "stone_dressed", solid=False)
        b.box((KILN_X0 + long_x * 0.5 - 0.02, qy, KILN_Z0 + long_z * 0.5 - 0.02), (long_x, 0.34, long_z), "stone_dressed", solid=False)

    for tx in (-5.50, -2.70, 0.10):
        b.box((tx, 2.96, KILN_Z1 + 0.05), (0.34, 0.09, 0.06), "iron", solid=False)
        b.box((tx, 2.96, KILN_Z1 + 0.05), (0.09, 0.34, 0.06), "iron", solid=False)
        b.box((tx, 2.96, KILN_Z0 - 0.05), (0.34, 0.09, 0.06), "iron", solid=False)
        b.box((tx, 2.96, KILN_Z0 - 0.05), (0.09, 0.34, 0.06), "iron", solid=False)
    for tz in (-2.50, 0.50):
        b.box((KILN_X0 - 0.05, 2.96, tz), (0.06, 0.34, 0.09), "iron", solid=False)
        b.box((KILN_X0 - 0.05, 2.96, tz), (0.06, 0.09, 0.34), "iron", solid=False)

    b.beam((-2.70, 0.06, KILN_Z1 + 0.42), (-2.30, 2.25, KILN_Z1 + 0.06), 0.045, 0.045, "iron", solid=False)
    b.box((-2.70, 0.08, KILN_Z1 + 0.42), (0.28, 0.08, 0.10), "iron", solid=False)

    # ── 3. Battered Quarry-Limestone Kiln Stack (y = 3.10..6.20 m) ────────────────
    b.prism((KILN_CX, -KILN_CZ, 3.10, KILN_W, KILN_D), (KILN_CX, -KILN_CZ, 6.20, 5.60, 4.40), "stone", solid=True)

    b.box((KILN_CX, 4.95, KILN_CZ), (6.22, 0.10, 4.94), "iron", solid=False)
    for tx in (-4.40, -1.00):
        b.box((tx, 4.95, KILN_CZ + 2.50), (0.30, 0.30, 0.06), "iron", solid=False)
        b.box((tx, 4.95, KILN_CZ - 2.50), (0.30, 0.30, 0.06), "iron", solid=False)

    b.box((KILN_CX, 6.32, KILN_CZ), (5.84, 0.24, 4.64), "stone_dressed", solid=True)

    # Dry-stone charging parapet rim (y = 6.44..7.24 m)
    b.box((KILN_CX, 6.84, 1.03), (5.60, 0.80, 0.34), "stone", solid=True)
    b.box((KILN_CX, 7.28, 1.03), (5.68, 0.09, 0.40), "stone_dressed", solid=False)
    b.box((-5.33, 6.84, KILN_CZ), (0.34, 0.80, 4.40), "stone", solid=True)
    b.box((-5.33, 7.28, KILN_CZ), (0.40, 0.09, 4.48), "stone_dressed", solid=False)
    b.box((-0.07, 6.84, KILN_CZ), (0.34, 0.80, 4.40), "stone", solid=True)
    b.box((-0.07, 7.28, KILN_CZ), (0.40, 0.09, 4.48), "stone_dressed", solid=False)
    b.box((-4.55, 6.84, -3.03), (1.90, 0.80, 0.34), "stone", solid=True)
    b.box((-4.55, 7.28, -3.03), (1.98, 0.09, 0.40), "stone_dressed", solid=False)
    b.box((-0.95, 6.84, -3.03), (2.10, 0.80, 0.34), "stone", solid=True)
    b.box((-0.95, 7.28, -3.03), (2.18, 0.09, 0.40), "stone_dressed", solid=False)

    for pcx in (-3.95, -1.45):
        pcz = -0.65
        b.box((pcx, 6.62, pcz + 0.68), (1.66, 0.36, 0.28), "firebrick", solid=True)
        b.box((pcx, 6.62, pcz - 0.68), (1.66, 0.36, 0.28), "firebrick", solid=True)
        b.box((pcx - 0.68, 6.62, pcz), (0.28, 0.36, 1.10), "firebrick", solid=True)
        b.box((pcx + 0.68, 6.62, pcz), (0.28, 0.36, 1.10), "firebrick", solid=True)
        b.box((pcx, 6.52, pcz), (1.10, 0.14, 1.10), "soot", solid=False)
        b.box((pcx + 0.08, 6.60, pcz - 0.05), (0.72, 0.10, 0.68), "ember_ash", solid=False)

    _tipping_tub(b, -1.65, 6.44, -2.15)

    # ── 4. Rear-West Tapered Firebrick Draft Chimney (y = 6.20..9.45 m) ───────────
    CHIM_X, CHIM_Z = -4.55, -2.35
    b.prism((CHIM_X, -CHIM_Z, 6.20, 1.32, 1.32), (CHIM_X, -CHIM_Z, 9.45, 0.86, 0.86), "firebrick", solid=True)
    for hy, hw in ((7.10, 1.22), (8.00, 1.10), (8.88, 0.98)):
        b.box((CHIM_X, hy, CHIM_Z), (hw, 0.08, hw), "iron", solid=False)
    b.box((CHIM_X, 9.51, CHIM_Z), (1.02, 0.14, 1.02), "stone_dressed", solid=False)
    b.box((CHIM_X, 9.59, CHIM_Z), (0.56, 0.05, 0.56), "soot", solid=False)

    # ── 5. Front Timber-and-Slate Draw-Shed Canopy (z = +1.80..+4.90) ─────────────
    POST_Z = 4.62
    for px in (-6.02, -3.72, -1.42, 0.62):
        b.box((px, 0.18, POST_Z), (0.36, 0.28, 0.36), "stone_dressed", solid=True)
        b.box((px, 1.77, POST_Z), (0.22, 2.90, 0.22), "timber_dark", solid=True)
        if px > -5.5:
            b.beam((px, 2.55, POST_Z), (px - 0.58, 3.16, POST_Z), 0.12, 0.12, "timber", solid=False)
        if px < 0.2:
            b.beam((px, 2.55, POST_Z), (px + 0.58, 3.16, POST_Z), 0.12, 0.12, "timber", solid=False)
        b.box((px, 3.22, 3.22), (0.18, 0.20, 2.86), "timber", solid=False)

    b.box((-2.70, 3.24, POST_Z), (7.20, 0.24, 0.22), "timber_dark", solid=True)
    b.box((-2.70, 4.18, 1.78), (7.20, 0.22, 0.18), "timber_dark", solid=False)

    shed_outline = [(-6.40, 4.95), (0.96, 4.95), (0.96, 1.62), (-6.40, 1.62)]
    b.slab(
        shed_outline,
        y0=3.10,
        y1=4.40,
        material="slate",
        solid=True,
        seen=True,
        bottom_y=[3.18, 3.18, 4.24, 4.24],
        top_y=[3.32, 3.32, 4.40, 4.40],
    )
    for rx in (-6.02, -4.87, -3.72, -2.57, -1.42, -0.27, 0.62):
        b.beam((rx, 4.20, 1.72), (rx, 3.16, 4.86), 0.10, 0.14, "timber", solid=False)
    b.box((-2.72, 3.25, 4.95), (7.40, 0.18, 0.06), "timber_dark", solid=False)
    b.box((-2.72, 3.16, 5.00), (7.44, 0.09, 0.10), "iron", solid=False)
    b.box((-6.14, 1.62, 4.78), (0.08, 3.10, 0.08), "iron", solid=False)

    # Blank painted-timber fascia sign_panel centered on front draw-shed eave
    b.box((-2.70, 3.36, 4.99), (2.72, 0.42, 0.06), "timber_dark", solid=False)
    b.box((-2.70, 3.36, 5.03), (2.60, 0.34, 0.04), "sign_panel", solid=False)

    _wheelbarrow(b, -4.45, 3.55)
    b.box((-0.15, 0.12, 3.25), (0.82, 0.16, 0.78), "timber_dark", solid=True)
    b.box((-0.15, 0.22, 3.25), (0.70, 0.05, 0.66), "iron", solid=False)
    b.box((-0.52, 0.66, 3.25), (0.09, 1.00, 0.10), "iron", solid=False)
    b.box((-0.44, 1.12, 3.25), (0.28, 0.07, 0.08), "brass", solid=False)
    b.box((-0.15, 0.36, 3.25), (0.50, 0.22, 0.36), "sack", solid=False)

    # ── 6. Walkable East Quarry-Stone Lime-Packer's Shed (x = +0.8..+6.4, z = -2.0..+2.8) ──
    SX0, SX1 = 0.80, 6.40
    SZ0, SZ1 = -2.00, 2.80
    SCX = 0.5 * (SX0 + SX1)
    SCZ = 0.5 * (SZ0 + SZ1)
    SW = SX1 - SX0
    SD = SZ1 - SZ0
    SEAVE = 3.30
    WT = 0.34

    _wall_with_openings(
        b, "x", SZ1 - WT * 0.5, SX0, SX1, FLOOR_Y, SEAVE, WT, "stone",
        openings=[
            (2.10, 3.70, FLOOR_Y, 2.39),
            (4.65, 5.55, 1.05, 2.15),
        ],
    )
    _wall_with_openings(
        b, "z", SX1 - WT * 0.5, SZ0, SZ1, FLOOR_Y, SEAVE, WT, "stone",
        openings=[(-0.35, 0.75, 1.05, 2.15)],
    )
    b.box((SCX, 0.5 * (FLOOR_Y + SEAVE), SZ0 + WT * 0.5), (SW, SEAVE - FLOOR_Y, WT), "stone", solid=True)
    b.box((SX0 + WT * 0.5, 0.5 * (FLOOR_Y + SEAVE), 2.30), (WT, SEAVE - FLOOR_Y, 1.00), "stone", solid=True)
    b.box((SX0 + 0.08, 0.5 * (FLOOR_Y + SEAVE), -0.10), (0.16, SEAVE - FLOOR_Y, 3.80), "stone_dark", solid=True)

    for iy in range(7):
        qy = 0.28 + iy * 0.44
        lx = 0.42 if iy % 2 == 0 else 0.26
        lz = 0.26 if iy % 2 == 0 else 0.42
        b.box((SX1 - lx * 0.5 + 0.02, qy, SZ1 - lz * 0.5 + 0.02), (lx, 0.34, lz), "stone_dressed", solid=False)
        b.box((SX1 - lx * 0.5 + 0.02, qy, SZ0 + lz * 0.5 - 0.02), (lx, 0.34, lz), "stone_dressed", solid=False)

    b.box((2.90, 2.50, SZ1 + 0.02), (2.00, 0.22, WT + 0.08), "stone_dressed", solid=False)
    for dx in (2.10, 3.70):
        b.box((dx, 1.22, SZ1 - 0.12), (0.10, 2.34, 0.26), "timber_dark", solid=False)
    b.box((1.67, 1.22, SZ1 + 0.06), (0.76, 2.30, 0.07), "plank", solid=False)
    for hy in (0.55, 1.88):
        b.box((1.78, hy, SZ1 + 0.11), (0.56, 0.07, 0.03), "iron", solid=False)
    b.box((4.12, 1.22, SZ1 + 0.06), (0.76, 2.30, 0.07), "plank", solid=False)
    for hy in (0.55, 1.88):
        b.box((4.01, hy, SZ1 + 0.11), (0.56, 0.07, 0.03), "iron", solid=False)

    _shed_window(b, "x", SZ1 - WT * 0.5, 5.10, 1.05, 2.15, 0.90, WT, sign_out=1.0)
    _shed_window(b, "z", SX1 - WT * 0.5, 0.20, 1.05, 2.15, 1.10, WT, sign_out=1.0)

    b.box((5.10, 2.74, SZ1 + 0.04), (1.03, 0.40, 0.05), "timber_dark", solid=False)
    b.box((5.10, 2.74, SZ1 + 0.07), (0.95, 0.32, 0.04), "sign_panel", solid=False)

    b.gable((SCX, SEAVE, SCZ), (SW, SD), 1.38, "stone", ridge="x", ends="stone", solid=True)
    # Overhanging Welsh-slate roof slabs on +Z and -Z slopes (leaving crisp quarry-stone gable end visible)
    eave_y = SEAVE - 0.06
    ridge_y = SEAVE + 1.42
    # Front (+Z) roof slope: z = SCZ..SZ1+0.26
    b.slab(
        [(SX0 - 0.06, SZ1 + 0.26), (SX1 + 0.24, SZ1 + 0.26), (SX1 + 0.24, SCZ), (SX0 - 0.06, SCZ)],
        y0=eave_y,
        y1=ridge_y,
        material="slate",
        solid=True,
        seen=True,
        bottom_y=[eave_y, eave_y, ridge_y - 0.14, ridge_y - 0.14],
        top_y=[eave_y + 0.14, eave_y + 0.14, ridge_y, ridge_y],
    )
    # Rear (-Z) roof slope: z = SZ0-0.26..SCZ
    b.slab(
        [(SX0 - 0.06, SCZ), (SX1 + 0.24, SCZ), (SX1 + 0.24, SZ0 - 0.26), (SX0 - 0.06, SZ0 - 0.26)],
        y0=eave_y,
        y1=ridge_y,
        material="slate",
        solid=True,
        seen=True,
        bottom_y=[ridge_y - 0.14, ridge_y - 0.14, eave_y, eave_y],
        top_y=[ridge_y, ridge_y, eave_y + 0.14, eave_y + 0.14],
    )
    b.box((SCX + 0.09, ridge_y + 0.04, SCZ), (SW + 0.34, 0.12, 0.22), "stone_dressed", solid=False)
    b.box((SCX + 0.09, SEAVE - 0.10, SZ1 + 0.28), (SW + 0.34, 0.09, 0.10), "iron", solid=False)
    b.box((SCX + 0.09, SEAVE - 0.10, SZ0 - 0.28), (SW + 0.34, 0.09, 0.10), "iron", solid=False)

    _sack_stack(b, 1.25, -1.55, cols=4, rows=2, layers=4)
    _sack_stack(b, 3.95, -1.55, cols=3, rows=2, layers=3)
    b.box((5.45, 0.84, 0.30), (0.80, 0.07, 1.35), "plank", solid=True)
    for lx in (5.12, 5.78):
        for lz in (-0.30, 0.90):
            b.box((lx, 0.43, lz), (0.08, 0.78, 0.08), "timber_dark", solid=False)
    b.box((5.42, 0.90, 0.45), (0.42, 0.05, 0.32), "trim_cream", solid=False)
    b.box((5.58, 1.04, -0.05), (0.14, 0.32, 0.14), "brass", solid=False)
    b.box((4.78, 0.52, 0.30), (0.36, 0.06, 0.36), "plank", solid=False)
    for lx in (4.65, 4.91):
        for lz in (0.17, 0.43):
            b.box((lx, 0.28, lz), (0.06, 0.48, 0.06), "timber_dark", solid=False)

    # ── 7. Walkable Rear Two-Flight Timber Trestle Charging Stair (z = -5.0..-2.6) ─
    _stair_flight(b, x0=6.40, x1=1.40, zc=-3.40, y0=FLOOR_Y, y1=3.10, width=1.18, steps=13)

    b.box((0.72, 3.02, -4.00), (1.50, 0.16, 2.55), "plank", solid=True)
    for px in (0.08, 1.38):
        for pz in (-5.18, -2.82):
            b.box((px, 1.50, pz), (0.18, 3.00, 0.18), "timber_dark", solid=True)
    b.beam((0.08, 0.30, -5.18), (1.38, 2.85, -5.18), 0.10, 0.10, "timber", solid=False)
    b.beam((1.38, 0.30, -5.18), (0.08, 2.85, -5.18), 0.10, 0.10, "timber", solid=False)
    b.beam((1.38, 0.30, -5.18), (1.38, 2.85, -2.82), 0.10, 0.10, "timber", solid=False)
    for ry in (3.62, 4.06):
        b.box((0.73, ry, -5.22), (1.36, 0.07, 0.07), "timber", solid=False)
        b.box((1.42, ry, -4.61), (0.07, 0.07, 1.24), "timber", solid=False)
        b.box((0.73, ry, -2.78), (1.36, 0.07, 0.07), "timber", solid=False)
    for px, pz in ((0.08, -5.22), (1.42, -5.22), (1.42, -4.02), (0.08, -2.78), (1.42, -2.78)):
        b.box((px, 3.60, pz), (0.09, 1.04, 0.09), "timber_dark", solid=False)

    _stair_flight(b, x0=0.05, x1=-4.55, zc=-4.62, y0=3.10, y1=6.24, width=1.18, steps=14)

    b.box((-5.10, 6.16, -4.22), (1.26, 0.16, 2.08), "plank", solid=True)
    b.box((-3.28, 6.16, -3.55), (2.60, 0.16, 1.04), "plank", solid=True)

    for px, pz in ((-5.64, -5.18), (-4.56, -5.18), (-5.64, -3.96), (-2.12, -3.96)):
        b.box((px, 3.08, pz), (0.18, 6.16, 0.18), "timber_dark", solid=True)
    for ty in (2.10, 4.10):
        b.box((-5.10, ty, -5.18), (1.20, 0.14, 0.14), "timber_dark", solid=False)
        b.box((-5.64, ty, -4.57), (0.14, 0.14, 1.24), "timber_dark", solid=False)
        b.box((-3.34, ty, -3.96), (2.52, 0.14, 0.14), "timber_dark", solid=False)
    b.beam((-5.64, 0.30, -5.18), (-4.56, 4.10, -5.18), 0.10, 0.10, "timber", solid=False)
    b.beam((-4.56, 0.30, -5.18), (-5.64, 4.10, -5.18), 0.10, 0.10, "timber", solid=False)
    b.beam((-5.64, 4.10, -5.18), (-4.56, 6.05, -5.18), 0.10, 0.10, "timber", solid=False)
    b.beam((-5.64, 0.30, -5.18), (-5.64, 4.10, -3.96), 0.10, 0.10, "timber", solid=False)
    b.beam((-5.64, 4.10, -5.18), (-5.64, 6.05, -3.96), 0.10, 0.10, "timber", solid=False)

    for ry in (6.76, 7.20):
        b.box((-5.68, ry, -4.22), (0.07, 0.07, 2.02), "timber", solid=False)
        b.box((-5.10, ry, -5.22), (1.20, 0.07, 0.07), "timber", solid=False)
        b.box((-3.30, ry, -4.02), (2.56, 0.07, 0.07), "timber", solid=False)
        b.box((-2.02, ry, -3.55), (0.07, 0.07, 0.96), "timber", solid=False)
        b.box((-5.10, ry, -3.22), (1.20, 0.07, 0.07), "timber", solid=False)
    for px, pz in ((-5.68, -5.22), (-4.52, -5.22), (-5.68, -3.22), (-4.52, -4.02), (-3.28, -4.02), (-2.02, -4.02), (-2.02, -3.08)):
        b.box((px, 6.72, pz), (0.09, 1.04, 0.09), "timber_dark", solid=False)

    # ── Export & preview (hide solid-colonly before rendering previews) ──────────
    notes = (
        "1864 twin-pot battered quarry-limestone draw kiln, timber-and-slate draw-shed canopy, "
        "walkable lime-packer's shed, and walkable two-flight rear timber trestle charging stair."
    )
    record = oc.export(b.name, [b.seen, b.solid], notes=notes)
    col_obj = bpy.data.objects.get("solid-colonly")
    if col_obj is not None:
        col_obj.hide_render = True
        col_obj.hide_viewport = True
    oc.preview(b.name, record["size_m"])


if __name__ == "__main__":
    build()
