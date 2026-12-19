"""Standing List Round 14: Oxgate County Fairgrounds Livestock Barn (`oxgate_fair_barn`).

Design sheet: staging/gemini/design_oxgate_fair_barn.md
1928 Midwest County Fairgrounds white-and-green gambrel-roof livestock show barn and open
cattle wash-rack pavilion (`docs/towns/oxgate.md:84, 284`):
  * 16.8 x 11.6 m white-board & hunter-green gambrel-roof livestock pavilion (x = -11.4..+5.4,
    z = -5.8..+5.8): concrete stem-wall base, white horizontal siding with forest-green corner
    trim & stall ventilation windows, classic two-pitch Midwest gambrel roof in dark standing-
    seam slate-grey metal (ridge y = 9.05 m along Z), twin gleaming galvanized aero-vane roof
    cupolas (y = 10.65 m), and blank header signboards (`sign_panel`) on both +Z & -Z gables.
  * Straight walk-through 4.20 x 3.80 m show-aisle portals on both +Z and -Z with cross-braced
    forest-green sliding barn doors rolled wide open on black overhead steel tracks.
  * Walkable concrete center show aisle flanked on west & east by six heavy timber livestock
    show stalls with oak rail partitions, golden straw bedding, wooden feed troughs, blue/red
    prize-ribbon placards, and glowing overhead barn pendant lamps.
  * Attached east open-sided cattle wash-rack & judging warm-up pavilion (x = +5.4..+11.8,
    z = -4.8..+4.8): white timber post-and-brace lean-to, twin galvanized pipe tie/wash rails,
    stainless wash trough, stacked golden square hay bales on pallets, and freestanding blank
    4-H schedule & champion-ribbon notice board (`sign_panel`).
  * Origin on ground at middle (y = 0.00 m), +Z midway show-aisle front.
  * Blank `sign_panel` geometry only (zero text). 2 parts: `oxgate_fair_barn` + `solid-colonly`.

Run with:  python3 art/build.py oxgate_fair_barn
Writes mods/base/models/oxgate_fair_barn.glb and art/data/oxgate_fair_barn_*.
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
    "white": "#f0ece2",
    "green": "#1f4733",
    "green_dark": "#163425",
    "concrete": "#9c9991",
    "apron": "#8a8780",
    "slate": "#394048",
    "galv": "#c2c8ce",
    "galv_dark": "#8d959e",
    "steel": "#2a2f35",
    "oak": "#9a7349",
    "timber_dark": "#4e3925",
    "straw": "#d8b44c",
    "hay_dark": "#b89234",
    "ribbon_blue": "#275896",
    "ribbon_red": "#b5332a",
    "glass": "#3e5766",
    "lamp": "#faecb6",
    "sign_panel": "#f2ede2",
}


class FairBarnBuild(Build):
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


def _barn_cupola(b, cx, cz, y_ridge):
    """Gleaming galvanized steel Midwest fairgrounds aero-vane roof cupola."""
    b.box((cx, y_ridge + 0.25, cz), (1.16, 0.72, 1.16), "galv_dark", solid=False)
    b.oct_frustum(0.60, 0.60, y_ridge + 0.58, y_ridge + 1.10, "galv", solid=False, cx=cx, cz=cz)
    b.oct_frustum(0.84, 0.14, y_ridge + 1.08, y_ridge + 1.54, "galv", solid=False, cx=cx, cz=cz)
    b.box((cx, y_ridge + 1.66, cz), (0.06, 0.34, 0.06), "steel", solid=False)
    b.box((cx, y_ridge + 1.72, cz), (0.16, 0.16, 0.16), "galv", solid=False)


def _sliding_barn_door(b, cx, z_face, sign_out=1.0, w=2.18, h=3.75):
    """Cross-braced forest-green sliding barn door leaf mounted proud on overhead black steel track."""
    dz = z_face + sign_out * 0.09
    b.box((cx, h * 0.5 + 0.04, dz), (w, h, 0.08), "green", solid=False)
    # Crisp white X-brace & perimeter frame trim on outer face!
    out = dz + sign_out * 0.045
    for sx in (-w * 0.46, w * 0.46):
        b.box((cx + sx, h * 0.5 + 0.04, out), (0.12, h, 0.04), "white", solid=False)
    for sy in (0.12, h * 0.5 + 0.04, h - 0.04):
        b.box((cx, sy, out), (w, 0.12, 0.04), "white", solid=False)
    b.beam((cx - w * 0.42, 0.18, out), (cx + w * 0.42, h * 0.5, out), 0.09, 0.09, "white", solid=False)
    b.beam((cx + w * 0.42, 0.18, out), (cx - w * 0.42, h * 0.5, out), 0.09, 0.09, "white", solid=False)


def _hay_bale_stack(b, cx, cz):
    """Timber pallet stacked neatly with golden square fairgrounds hay bales."""
    b.box((cx, 0.10, cz), (2.20, 0.12, 1.30), "timber_dark", solid=True)
    for ly in range(3):
        y = 0.34 + ly * 0.40
        cnt = 2 if ly < 2 else 1
        rows = (-0.30, 0.30) if ly < 2 else (0.0,)
        for ix in range(cnt):
            bx = cx + (-0.52 + ix * 1.04 if cnt == 2 else 0.0)
            for ir, dz in enumerate(rows):
                mat = "straw" if (ix + ly + ir) % 2 == 0 else "hay_dark"
                b.box((bx, y, cz + dz), (0.96, 0.38, 0.54), mat, solid=(ly == 0))


def build():
    oc.reset()
    shiny = ("glass", "galv", "lamp")
    mats = {k: oc.mat(k, v, rough=0.30 if k in shiny else 0.90) for k, v in COLOURS.items()}
    for role, col, strength in (
        ("glass", (0.44, 0.58, 0.68, 1.0), 0.14),
        ("lamp", (1.00, 0.92, 0.66, 1.0), 1.85),
    ):
        bsdf = mats[role].node_tree.nodes.get("Principled BSDF")
        for inp in ("Emission Color", "Emission"):
            if inp in bsdf.inputs:
                bsdf.inputs[inp].default_value = col
                break
        if "Emission Strength" in bsdf.inputs:
            bsdf.inputs["Emission Strength"].default_value = strength

    b = FairBarnBuild("oxgate_fair_barn", mats)

    FLOOR_Y = 0.04
    STEM_Y = 0.85
    EAVE_Y = 3.90
    MID_Y = 6.85
    RIDGE_Y = 9.05
    WT = 0.36

    # Main Gambrel Livestock Barn: x = -11.40..+5.40 (16.80 m), z = -5.80..+5.80 (11.60 m)
    BX0, BX1 = -11.40, 5.40
    BZ0, BZ1 = -5.80, 5.80
    BCX = 0.5 * (BX0 + BX1)  # -3.00
    BW = BX1 - BX0           # 16.80
    BD = BZ1 - BZ0           # 11.60

    # East Cattle Wash-Rack & Warm-Up Pavilion: x = +5.40..+11.80 (6.40 m), z = -4.80..+4.80 (9.60 m)
    EX0, EX1 = 5.40, 11.80
    EZ0, EZ1 = -4.80, 4.80
    ECX = 0.5 * (EX0 + EX1)  # +8.60

    # ── 1. Brushed Concrete Fairgrounds Apron & Show-Aisle Pad ────────────────────
    b.box((0.20, 0.02, 0.0), (24.4, 0.04, 15.2), "apron", solid=True)
    # Bright center show-aisle concrete runner (x = -5.10..-0.90)
    b.box((BCX, 0.036, 0.0), (4.20, 0.02, 14.8), "concrete", solid=False)

    # ── 2. White-Board & Concrete-Stem Livestock Barn Walls (y = 0.04..3.90 m) ───
    # Front (+Z) & Rear (-Z) gable walls: wide open 4.20 x 3.80 m walk-through show portals (x = -5.10..-0.90)!
    for fz in (BZ1 - WT * 0.5, BZ0 + WT * 0.5):
        _wall_with_openings(b, "x", fz, BX0, BX1, FLOOR_Y, STEM_Y, WT, "concrete", openings=[(-5.10, -0.90, FLOOR_Y, STEM_Y)])
        _wall_with_openings(b, "x", fz, BX0, BX1, STEM_Y, EAVE_Y, WT, "white", openings=[(-5.10, -0.90, STEM_Y, 3.84)])
    # West (-X) & East (+X) side walls (east wall has open 2.40 x 2.80 m cattle passage to wash rack!)
    b.box((BX0 + WT * 0.5, 0.5 * (FLOOR_Y + STEM_Y), 0.0), (WT, STEM_Y - FLOOR_Y, BD), "concrete", solid=True)
    b.box((BX0 + WT * 0.5, 0.5 * (STEM_Y + EAVE_Y), 0.0), (WT, EAVE_Y - STEM_Y, BD), "white", solid=True)
    _wall_with_openings(b, "z", BX1 - WT * 0.5, BZ0, BZ1, FLOOR_Y, STEM_Y, WT, "concrete", openings=[(-1.20, 1.20, FLOOR_Y, STEM_Y)])
    _wall_with_openings(b, "z", BX1 - WT * 0.5, BZ0, BZ1, STEM_Y, EAVE_Y, WT, "white", openings=[(-1.20, 1.20, STEM_Y, 2.84)])

    # Forest-green corner trim pilasters & horizontal fascia belt
    for cx in (BX0 + 0.04, BX1 - 0.04):
        for cz in (BZ0 + 0.04, BZ1 - 0.04):
            b.box((cx, 0.5 * (FLOOR_Y + EAVE_Y), cz), (0.18, EAVE_Y - FLOOR_Y, 0.18), "green", solid=False)

    # Continuous ribbon of proud green-framed stall ventilation windows along West (-X) & East (+X) walls!
    for wz in (-4.10, -2.10, 0.0, 2.10, 4.10):
        b.box((BX0 - 0.04, 2.55, wz), (0.05, 0.96, 1.44), "glass", solid=False)
        b.box((BX0 - 0.07, 2.55, wz), (0.06, 1.06, 0.09), "green", solid=False)
        b.box((BX0 - 0.07, 2.05, wz), (0.07, 0.09, 1.56), "green", solid=False)
        b.box((BX0 - 0.07, 3.05, wz), (0.07, 0.09, 1.56), "green", solid=False)
    for wz in (-3.70, 3.70):
        b.box((BX1 + 0.04, 2.55, wz), (0.05, 0.96, 1.60), "glass", solid=False)
        b.box((BX1 + 0.07, 2.05, wz), (0.07, 0.09, 1.72), "green", solid=False)
        b.box((BX1 + 0.07, 3.05, wz), (0.07, 0.09, 1.72), "green", solid=False)

    # Overhead black steel sliding-door tracks & forest-green cross-braced barn doors rolled WIDE OPEN on +Z & -Z!
    for sz, fz in ((1.0, BZ1), (-1.0, BZ0)):
        b.box((BCX, 3.88, fz + sz * 0.12), (9.20, 0.14, 0.12), "steel", solid=False)
        _sliding_barn_door(b, -6.35, fz, sign_out=sz, w=2.18, h=3.75)
        _sliding_barn_door(b, 0.35, fz, sign_out=sz, w=2.18, h=3.75)

    # ── 3. Classic Two-Pitch Midwest Gambrel Roof & Twin Galvanized Cupolas ──────
    # Lower gambrel flush white end-wall prism (x = -11.4..+5.4 -> -8.8..+2.8, y = 3.90..6.85)
    b.prism((BCX, 0.0, EAVE_Y, BW, BD), (BCX, 0.0, MID_Y, 11.60, BD), "white", solid=True)
    # Upper gambrel flush white gable triangle (x = -8.8..+2.8 -> ridge at -3.0, y = 6.85..9.05)
    b.gable((BCX, MID_Y, 0.0), (11.60, BD), RIDGE_Y - MID_Y, "white", ridge="z", ends="white", solid=True)

    # Four overhanging standing-seam dark-slate gambrel roof slabs (leaving crisp white gambrel gable ends!)
    # 1) West lower steep slope (x = -11.80..-8.76, y = 3.65..6.90)
    b.slab(
        [(-11.80, BZ1 + 0.36), (-8.76, BZ1 + 0.36), (-8.76, BZ0 - 0.36), (-11.80, BZ0 - 0.36)],
        y0=3.55,
        y1=7.02,
        material="slate",
        solid=True,
        seen=True,
        bottom_y=[3.55, 6.84, 6.84, 3.55],
        top_y=[3.72, 7.00, 7.00, 3.72],
    )
    # 2) East lower steep slope (x = +2.76..+5.80, y = 6.90..3.65)
    b.slab(
        [(2.76, BZ1 + 0.36), (5.80, BZ1 + 0.36), (5.80, BZ0 - 0.36), (2.76, BZ0 - 0.36)],
        y0=3.55,
        y1=7.02,
        material="slate",
        solid=True,
        seen=True,
        bottom_y=[6.84, 3.55, 3.55, 6.84],
        top_y=[7.00, 3.72, 3.72, 7.00],
    )
    # 3) West upper shallow slope (x = -8.84..-3.00, y = 6.84..9.15)
    b.slab(
        [(-8.84, BZ1 + 0.36), (BCX, BZ1 + 0.36), (BCX, BZ0 - 0.36), (-8.84, BZ0 - 0.36)],
        y0=6.80,
        y1=9.24,
        material="slate",
        solid=True,
        seen=True,
        bottom_y=[6.84, RIDGE_Y, RIDGE_Y, 6.84],
        top_y=[7.00, RIDGE_Y + 0.16, RIDGE_Y + 0.16, 7.00],
    )
    # 4) East upper shallow slope (x = -3.00..+2.84, y = 9.15..6.84)
    b.slab(
        [(BCX, BZ1 + 0.36), (2.84, BZ1 + 0.36), (2.84, BZ0 - 0.36), (BCX, BZ0 - 0.36)],
        y0=6.80,
        y1=9.24,
        material="slate",
        solid=True,
        seen=True,
        bottom_y=[RIDGE_Y, 6.84, 6.84, RIDGE_Y],
        top_y=[RIDGE_Y + 0.16, 7.00, 7.00, RIDGE_Y + 0.16],
    )
    # Ridge cap & twin gleaming galvanized steel aero-vane roof cupolas!
    b.box((BCX, RIDGE_Y + 0.18, 0.0), (0.24, 0.14, BD + 0.76), "galv_dark", solid=False)
    _barn_cupola(b, BCX, -2.55, RIDGE_Y)
    _barn_cupola(b, BCX, 2.55, RIDGE_Y)

    # Upper gambrel hay-loft ventilation louvers on both +Z & -Z gables (above signboards!)
    for sz, fz in ((1.0, BZ1), (-1.0, BZ0)):
        b.box((BCX, 6.75, fz + sz * 0.04), (1.80, 1.40, 0.08), "green_dark", solid=False)
        b.box((BCX, 6.75, fz + sz * 0.07), (1.92, 0.12, 0.08), "white", solid=False)
        b.box((BCX, 7.45, fz + sz * 0.07), (1.92, 0.12, 0.08), "white", solid=False)
        b.box((BCX, 6.05, fz + sz * 0.07), (1.92, 0.12, 0.08), "white", solid=False)

    # ── 4. Walkable Interior: Six Golden-Straw Livestock Show Stalls & Prize Ribbons ─
    # Six heavy oak timber show stalls flanking center aisle (3 on west x=-10.8..-5.3, 3 on east x=-0.7..+4.8)
    for side_x, inner_x, outer_x in ((-8.05, -5.35, -10.85), (2.05, -0.65, 4.85)):
        # Golden straw bedding floor inside pens
        b.box((side_x, 0.09, 0.0), (5.20, 0.10, 10.6), "straw", solid=False)
        # Four oak rail stall partitions dividing into 3 deep pens (z = -5.2, -1.75, +1.75, +5.2)
        for pz in (-5.10, -1.70, 1.70, 5.10):
            for ry in (0.42, 0.84, 1.24):
                b.box((side_x, ry, pz), (5.40, 0.10, 0.08), "oak", solid=(ry > 1.0))
            b.box((inner_x, 0.72, pz), (0.16, 1.38, 0.16), "timber_dark", solid=True)
        # Aisle-side front stall rails with blue & red county-fair prize-ribbon placards!
        for idx, cz in enumerate((-3.40, 0.0, 3.40)):
            if side_x > 0 and idx == 1:
                continue  # leave middle east stall open to wash-rack passage!
            for ry in (0.42, 0.84, 1.24):
                b.box((inner_x, ry, cz), (0.08, 0.10, 3.15), "oak", solid=(ry > 1.0))
            # Prize ribbon placard on aisle post
            b.box((inner_x + (0.10 if side_x < 0 else -0.10), 1.48, cz), (0.05, 0.34, 0.24), "ribbon_blue" if idx % 2 == 0 else "ribbon_red", solid=False)
    # Warm glowing overhead industrial barn pendant lamps down center show aisle
    for lz in (-3.20, 0.0, 3.20):
        b.box((BCX, 7.60, lz), (0.07, 2.20, 0.07), "steel", solid=False)
        b.box((BCX, 6.45, lz), (0.58, 0.16, 0.58), "green", solid=False)
        b.box((BCX, 6.32, lz), (0.32, 0.14, 0.32), "lamp", solid=False)

    # ── 5. Attached East Open Cattle Wash-Rack & Judging Warm-Up Pavilion (x = +5.4..+11.8) ──
    for pz in (EZ0 + 0.18, -1.60, 1.60, EZ1 - 0.18):
        b.box((EX1 - 0.16, 0.18, pz), (0.36, 0.28, 0.36), "concrete", solid=True)
        b.box((EX1 - 0.16, 1.68, pz), (0.20, 2.74, 0.20), "white", solid=True)
        if pz < EZ1 - 0.5:
            b.beam((EX1 - 0.16, 2.46, pz), (EX1 - 0.16, 2.98, pz + 0.62), 0.09, 0.09, "green", solid=False)
    b.box((EX1 - 0.16, 3.06, 0.0), (0.22, 0.22, 9.60), "white", solid=True)
    # Sloped standing-seam slate lean-to roof over east wash pavilion
    b.slab(
        [(EX0 - 0.10, EZ1 + 0.30), (EX1 + 0.30, EZ1 + 0.30), (EX1 + 0.30, EZ0 - 0.30), (EX0 - 0.10, EZ0 - 0.30)],
        y0=2.98,
        y1=4.22,
        material="slate",
        solid=True,
        seen=True,
        bottom_y=[4.06, 3.02, 3.02, 4.06],
        top_y=[4.22, 3.18, 3.18, 4.22],
    )
    # Twin galvanized pipe cattle tie/wash rails + stainless wash trough + stacked golden hay bales!
    for tx in (7.40, 9.80):
        for pz in (-3.60, -1.20, 1.20):
            b.box((tx, 0.58, pz), (0.09, 1.12, 0.09), "galv_dark", solid=True)
        b.box((tx, 1.06, -1.20), (0.08, 0.08, 4.95), "galv", solid=True)
    # Stainless livestock wash/watering trough
    b.box((6.55, 0.42, 3.45), (1.60, 0.72, 0.78), "galv", solid=True)
    # Stacked golden square hay bales on pallet at east-front corner
    _hay_bale_stack(b, 9.85, 3.10)

    # ── 6. Blank Sign Panels (Zero Text) ──────────────────────────────────────────
    # sign_panel 1: forest-green-framed county-fair header board centered proudly on +Z gambrel gable
    b.box((BCX, 4.82, BZ1 + 0.05), (5.56, 0.74, 0.07), "green", solid=False)
    b.box((BCX, 4.82, BZ1 + 0.10), (5.40, 0.62, 0.04), "sign_panel", solid=False)

    # sign_panel 2: matching blank header board centered on -Z rear gambrel gable
    b.box((BCX, 4.82, BZ0 - 0.05), (4.76, 0.66, 0.07), "green", solid=False)
    b.box((BCX, 4.82, BZ0 - 0.10), (4.60, 0.54, 0.04), "sign_panel", solid=False)

    # sign_panel 3: freestanding 4-H judging schedule & champion-ribbon board beside front-east wash pavilion
    NX, NZ = 8.40, 6.25
    for dx in (-0.88, 0.88):
        b.box((NX + dx, 1.02, NZ), (0.11, 1.98, 0.11), "green", solid=True)
    b.box((NX, 1.48, NZ), (1.96, 1.14, 0.10), "green", solid=True)
    b.box((NX, 1.48, NZ + 0.06), (1.80, 1.00, 0.04), "sign_panel", solid=False)
    b.box((NX, 2.10, NZ), (2.14, 0.10, 0.30), "slate", solid=False)

    # ── Export & preview (hide solid-colonly before rendering previews) ──────────
    notes = (
        "1928 Oxgate County Fairgrounds Livestock Show Barn: white-and-green two-pitch gambrel "
        "pavilion with twin galvanized aero-vane cupolas, straight walk-through sliding barn doors "
        "revealing 6 golden-straw timber livestock stalls & prize ribbons, attached east open "
        "cattle wash-rack pavilion with tie rails & stacked hay bales, and blank fair signboards."
    )
    record = oc.export(b.name, [b.seen, b.solid], notes=notes)
    col_obj = bpy.data.objects.get("solid-colonly")
    if col_obj is not None:
        col_obj.hide_render = True
        col_obj.hide_viewport = True
    oc.preview(b.name, record["size_m"])


if __name__ == "__main__":
    build()
