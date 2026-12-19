"""Standing List Round 12: Tolvermill Orchard Cider House (`mill_cider_house`).

Design sheet: staging/gemini/design_mill_cider_house.md
1868 weathered-cedar and sandstone-base orchard cider mill and autumn pressing shed for
Tolvermill (`mods/base/lore/city.md:585-595`):
  * 8.8 x 5.8 m cider press hall (x = -6.0..+2.8, z = -3.4..+2.4) over coursed sandstone
    plinth, weathered cedar board siding, split Welsh-slate gable roof & centered louvered
    ridge cupola with brass finial (y = 7.55 m).
  * 8.8 x 2.6 m front covered timber porch (+Z) with flagged sandstone apron, four posts &
    knee braces, blank fascia signboard (`sign_panel`), propped-open cider-jug sales hatch
    with amber cider jugs & blank price board (`sign_panel`), stacked slatted apple crates
    (red & golden apples), and oak cider casks on timber cradles.
  * Walkable pressing room (`FLOOR_Y = 0.04 m`) via open 2.00 x 2.35 m forest-green double
    doors (+Z) and rear receiving door (-Z): heavy twin-screw oak rack-and-cloth cider press
    with wooden hopper & iron screw rods, three iron-hooped oak fermenting vats, and counter.
  * Attached east open-fronted timber orchard crate shed (x = +2.8..+6.6, z = -2.8..+2.4)
    with flush sloped cedar rear wall, Welsh-slate lean-to roof, stacked harvest apple crates,
    and oak barrels.
  * Origin on ground at middle (y = 0.00 m), +Z porch front.
  * Blank `sign_panel` geometry only (zero text). 2 parts: `mill_cider_house` + `solid-colonly`.

Run with:  python3 art/build.py mill_cider_house
Writes mods/base/models/mill_cider_house.glb and art/data/mill_cider_house_*.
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
    "sandstone": "#b39a79",
    "sandstone_dark": "#877256",
    "flags": "#918674",
    "cedar": "#8d6443",
    "cedar_dark": "#63442b",
    "timber_dark": "#422f20",
    "oak": "#a37b4f",
    "crate_wood": "#ba976a",
    "green": "#244433",
    "cream": "#ece5d5",
    "slate": "#383e45",
    "iron": "#2c3036",
    "copper": "#a86238",
    "brass": "#c89f3d",
    "apple_red": "#ad2f28",
    "apple_gold": "#d8a832",
    "cider_amber": "#c77822",
    "cloth": "#dfd6c0",
    "glass": "#3e5563",
    "sign_panel": "#efeae0",
}


class CiderBuild(Build):
    def __init__(self, name, mats):
        super().__init__(name)
        self.mats = mats
        self.first = mats["cedar"]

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


def _mullion_window(b, axis, fixed, center, y0, y1, width, wall_thick, sign_out=1.0):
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


def _apple_crate(b, cx, y0, cz, apple_role="apple_red", solid=False):
    """Slatted wooden orchard crate brimming with apples."""
    b.box((cx, y0 + 0.18, cz), (0.62, 0.34, 0.44), "crate_wood", solid=solid)
    b.box((cx, y0 + 0.36, cz), (0.54, 0.10, 0.36), apple_role, solid=False)
    b.box((cx + 0.05, y0 + 0.42, cz - 0.02), (0.34, 0.08, 0.22), apple_role, solid=False)


def _cider_barrel(b, cx, y0, cz, upright=True, solid=False):
    """Iron-hooped oak cider barrel (upright or resting horizontally on cradle)."""
    if upright:
        b.oct_frustum(0.28, 0.32, y0, y0 + 0.44, "oak", solid=solid, cx=cx, cz=cz)
        b.oct_frustum(0.32, 0.28, y0 + 0.44, y0 + 0.88, "oak", solid=solid, cx=cx, cz=cz)
        for hy, hr in ((y0 + 0.14, 0.31), (y0 + 0.44, 0.335), (y0 + 0.74, 0.31)):
            b.oct_frustum(hr, hr, hy - 0.025, hy + 0.025, "iron", solid=False, cx=cx, cz=cz)
    else:
        # Timber cradle + horizontal cask along Z
        for sz in (-0.28, 0.28):
            b.box((cx, y0 + 0.10, cz + sz), (0.62, 0.18, 0.10), "timber_dark", solid=solid)
        b.box((cx, y0 + 0.44, cz), (0.58, 0.56, 0.86), "oak", solid=solid)
        for sz in (-0.30, 0.0, 0.30):
            b.box((cx, y0 + 0.44, cz + sz), (0.62, 0.60, 0.05), "iron", solid=False)
        b.box((cx, y0 + 0.36, cz + 0.46), (0.06, 0.06, 0.12), "brass", solid=False)


def _cider_press(b, cx, cz):
    """Centerpiece twin-screw heavy oak rack-and-cloth cider press inside the pressing hall."""
    # Massive oak bed frame & collecting tray (y = 0.04..0.85 m)
    b.box((cx, 0.42, cz), (2.40, 0.76, 1.56), "timber_dark", solid=True)
    b.box((cx, 0.84, cz), (2.56, 0.12, 1.70), "oak", solid=True)
    # Four tall stout upright press timbers rising to crosshead beam (y = 0.85..2.95 m)
    for sx in (-1.08, 1.08):
        for sz in (-0.64, 0.64):
            b.box((cx + sx, 1.88, cz + sz), (0.18, 2.10, 0.18), "timber_dark", solid=True)
    # Heavy twin overhead oak crosshead beams (y = 2.68..3.00 m)
    b.box((cx, 2.84, cz), (2.68, 0.34, 1.48), "timber_dark", solid=True)
    # Stacked linen press-cloth pomace "cheeses" & slatted oak racks inside bed (y = 0.90..1.92 m)
    for ly in range(5):
        py = 0.98 + ly * 0.19
        b.box((cx, py, cz), (1.42, 0.12, 1.18), "cloth", solid=False)
        b.box((cx, py + 0.08, cz), (1.52, 0.05, 1.26), "oak", solid=False)
    # Heavy timber platen plate + two vertical iron press screws & cast-iron handwheels!
    b.box((cx, 1.98, cz), (1.64, 0.12, 1.32), "timber_dark", solid=False)
    for sx in (-0.52, 0.52):
        b.box((cx + sx, 2.52, cz), (0.09, 1.12, 0.09), "iron", solid=False)
        b.box((cx + sx, 2.38, cz), (0.54, 0.06, 0.54), "iron", solid=False)
    # Sloped wooden apple grinding hopper mounted beside the press
    b.box((cx - 1.55, 1.35, cz - 0.15), (0.76, 0.72, 0.76), "crate_wood", solid=True)
    b.box((cx - 1.55, 1.72, cz - 0.15), (0.64, 0.10, 0.64), "apple_red", solid=False)


def build():
    oc.reset()
    shiny = ("glass", "brass", "copper", "cider_amber")
    mats = {k: oc.mat(k, v, rough=0.30 if k in shiny else 0.90) for k, v in COLOURS.items()}
    bsdf = mats["glass"].node_tree.nodes.get("Principled BSDF")
    for inp in ("Emission Color", "Emission"):
        if inp in bsdf.inputs:
            bsdf.inputs[inp].default_value = (0.44, 0.58, 0.68, 1.0)
            break
    if "Emission Strength" in bsdf.inputs:
        bsdf.inputs["Emission Strength"].default_value = 0.14

    b = CiderBuild("mill_cider_house", mats)

    FLOOR_Y = 0.04
    PLINTH_Y = 1.05
    EAVE_Y = 3.55
    RIDGE_Y = 5.85
    WT = 0.34

    # Main Cider Press Hall: x = -6.00..+2.80 (8.80 m), z = -3.40..+2.40 (5.80 m)
    HX0, HX1 = -6.00, 2.80
    HZ0, HZ1 = -3.40, 2.40
    HCX = 0.5 * (HX0 + HX1)  # -1.60
    HCZ = 0.5 * (HZ0 + HZ1)  # -0.50
    HW = HX1 - HX0           #  8.80
    HD = HZ1 - HZ0           #  5.80

    # East Orchard Crate Shed: x = +2.80..+6.60 (3.80 m), z = -2.80..+2.40 (5.20 m)
    SX0, SX1 = 2.80, 6.60
    SZ0, SZ1 = -2.80, 2.40
    SCX = 0.5 * (SX0 + SX1)  # +4.70
    SCZ = 0.5 * (SZ0 + SZ1)  # -0.20

    # ── 1. Flagged Sandstone Porch Apron & Floor Pad ──────────────────────────────
    b.box((-1.60, 0.02, 0.85), (9.20, 0.04, 8.70), "flags", solid=True)
    b.box((4.70, 0.02, -0.10), (4.20, 0.04, 5.80), "flags", solid=True)

    # ── 2. Main Cider Press Hall Walls: Sandstone Plinth + Weathered Cedar Boards ─
    # Front (+Z) wall: open 2.00 x 2.35 m double door (-4.40..-2.40) + cider-jug sales hatch (-0.40..+1.60, y = 1.05..2.18)
    _wall_with_openings(
        b, "x", HZ1 - WT * 0.5, HX0, HX1, FLOOR_Y, PLINTH_Y, WT, "sandstone",
        openings=[(-4.40, -2.40, FLOOR_Y, PLINTH_Y)],
    )
    _wall_with_openings(
        b, "x", HZ1 - WT * 0.5, HX0, HX1, PLINTH_Y, EAVE_Y, WT, "cedar",
        openings=[
            (-4.40, -2.40, PLINTH_Y, 2.39),
            (-0.40, 1.60, PLINTH_Y, 2.18),
        ],
    )
    # Rear (-Z) wall: open 1.25 x 2.20 m receiving door (x = -0.35..+0.90) + window (-4.40..-3.10)
    _wall_with_openings(
        b, "x", HZ0 + WT * 0.5, HX0, HX1, FLOOR_Y, PLINTH_Y, WT, "sandstone",
        openings=[(-0.35, 0.90, FLOOR_Y, PLINTH_Y)],
    )
    _wall_with_openings(
        b, "x", HZ0 + WT * 0.5, HX0, HX1, PLINTH_Y, EAVE_Y, WT, "cedar",
        openings=[
            (-4.40, -3.10, 1.25, 2.40),
            (-0.35, 0.90, PLINTH_Y, 2.24),
        ],
    )
    # West (-X) wall: sandstone plinth + cedar upper + two mullioned windows
    b.box((HX0 + WT * 0.5, 0.5 * (FLOOR_Y + PLINTH_Y), HCZ), (WT, PLINTH_Y - FLOOR_Y, HD), "sandstone", solid=True)
    _wall_with_openings(
        b, "z", HX0 + WT * 0.5, HZ0, HZ1, PLINTH_Y, EAVE_Y, WT, "cedar",
        openings=[(-2.10, -1.00, 1.25, 2.40), (0.10, 1.20, 1.25, 2.40)],
    )
    # East (+X) dividing wall: open 1.60 x 2.35 m orchard-crate passage (-1.00..+0.60)
    _wall_with_openings(
        b, "z", HX1 - WT * 0.5, HZ0, HZ1, FLOOR_Y, PLINTH_Y, WT, "sandstone",
        openings=[(-1.00, 0.60, FLOOR_Y, PLINTH_Y)],
    )
    _wall_with_openings(
        b, "z", HX1 - WT * 0.5, HZ0, HZ1, PLINTH_Y, EAVE_Y, WT, "cedar",
        openings=[(-1.00, 0.60, PLINTH_Y, 2.39)],
    )

    # Sandstone water-table ledge (split cleanly around rear receiving doorway x = -0.35..+0.90) & cream corner trim
    b.box((HX0 - 0.03, PLINTH_Y, HCZ), (0.08, 0.09, HD + 0.10), "sandstone_dark", solid=False)
    b.box((-3.20, PLINTH_Y, HZ0 - 0.03), (5.68, 0.09, 0.08), "sandstone_dark", solid=False)
    b.box((1.87, PLINTH_Y, HZ0 - 0.03), (1.96, 0.09, 0.08), "sandstone_dark", solid=False)
    for cx in (HX0 + 0.04, HX1 - 0.04):
        for cz in (HZ0 + 0.04, HZ1 - 0.04):
            b.box((cx, 0.5 * (PLINTH_Y + EAVE_Y), cz), (0.13, EAVE_Y - PLINTH_Y, 0.13), "cream", solid=False)

    # Windows
    _mullion_window(b, "x", HZ0 + WT * 0.5, -3.75, 1.25, 2.40, 1.30, WT, sign_out=-1.0)
    _mullion_window(b, "z", HX0 + WT * 0.5, -1.55, 1.25, 2.40, 1.10, WT, sign_out=-1.0)
    _mullion_window(b, "z", HX0 + WT * 0.5, 0.65, 1.25, 2.40, 1.10, WT, sign_out=-1.0)

    # Front (+Z) Open Forest-Green Double Doors & Propped-Open Cider-Jug Sales Hatch
    b.box((-3.40, 2.48, HZ1 + 0.02), (2.28, 0.14, WT + 0.08), "cream", solid=False)
    for dx in (-4.40, -2.40):
        b.box((dx, 1.22, HZ1 - 0.12), (0.09, 2.34, 0.28), "cream", solid=False)
    # Left & right leaves pinned flat open against front wall
    b.box((-4.94, 1.22, HZ1 + 0.06), (0.96, 2.30, 0.07), "green", solid=False)
    b.box((-1.86, 1.22, HZ1 + 0.06), (0.96, 2.30, 0.07), "green", solid=False)
    for hy in (0.60, 1.85):
        b.box((-4.82, hy, HZ1 + 0.11), (0.68, 0.06, 0.03), "iron", solid=False)
        b.box((-1.98, hy, HZ1 + 0.11), (0.68, 0.06, 0.03), "iron", solid=False)

    # Cider-jug sales hatch counter shelf, propped-open wooden shutter, and glowing amber cider jugs!
    b.box((0.60, 1.05, HZ1 + 0.14), (2.24, 0.09, 0.56), "oak", solid=True)
    # Propped-open green hatch shutter sloping outward above counter (y = 2.18..2.45)
    b.beam((0.60, 2.18, HZ1 + 0.04), (0.60, 2.44, HZ1 + 0.92), 2.04, 0.06, "green", solid=False)
    for sx in (-0.34, 1.54):
        b.beam((sx, 1.12, HZ1 + 0.34), (sx, 2.40, HZ1 + 0.84), 0.045, 0.045, "iron", solid=False)
    # Row of 5 amber glass cider jugs sitting on the hatch shelf!
    for jx in (-0.05, 0.25, 0.55, 0.95, 1.25):
        b.box((jx, 1.23, HZ1 + 0.24), (0.14, 0.26, 0.14), "cider_amber", solid=False)
        b.box((jx, 1.39, HZ1 + 0.24), (0.06, 0.08, 0.06), "cream", solid=False)

    # Rear (-Z) receiving door trim & open door
    b.box((0.28, 2.32, HZ0 - 0.02), (1.46, 0.14, WT + 0.08), "cream", solid=False)
    b.box((1.52, 1.14, HZ0 - 0.06), (1.16, 2.18, 0.07), "green", solid=False)

    # ── 3. Main Roof: Flush Cedar Gables, Split Welsh-Slate Slopes & Ridge Cupola ──
    b.gable((HCX, EAVE_Y, HCZ), (HW, HD), RIDGE_Y - EAVE_Y, "cedar", ridge="x", ends="cedar", solid=True)
    # Front (+Z) Welsh-slate slope
    b.slab(
        [(HX0 - 0.26, HZ1 + 0.32), (HX1 + 0.26, HZ1 + 0.32), (HX1 + 0.26, HCZ), (HX0 - 0.26, HCZ)],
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
        [(HX0 - 0.26, HCZ), (HX1 + 0.26, HCZ), (HX1 + 0.26, HZ0 - 0.32), (HX0 - 0.26, HZ0 - 0.32)],
        y0=EAVE_Y - 0.10,
        y1=RIDGE_Y + 0.16,
        material="slate",
        solid=True,
        seen=True,
        bottom_y=[RIDGE_Y, RIDGE_Y, EAVE_Y - 0.10, EAVE_Y - 0.10],
        top_y=[RIDGE_Y + 0.16, RIDGE_Y + 0.16, EAVE_Y + 0.06, EAVE_Y + 0.06],
    )
    b.box((HCX, RIDGE_Y + 0.17, HCZ), (HW + 0.56, 0.12, 0.22), "slate", solid=False)

    # Centered Louvered Cedar Ridge Cupola & Brass Finial (y = 5.50..7.55 m)
    b.box((HCX, 6.08, HCZ), (1.64, 1.10, 1.64), "cedar", solid=True)
    for sx in (-0.82, 0.82):
        for sz in (-0.82, 0.82):
            b.box((HCX + sx, 6.18, HCZ + sz), (0.12, 0.90, 0.12), "cream", solid=False)
    for sz in (-0.84, 0.84):
        b.box((HCX, 6.22, HCZ + sz), (1.16, 0.58, 0.05), "green", solid=False)
    for sx in (-0.84, 0.84):
        b.box((HCX + sx, 6.22, HCZ), (0.05, 0.58, 1.16), "green", solid=False)
    b.oct_frustum(1.30, 0.12, 6.62, 7.22, "slate", solid=True, cx=HCX, cz=HCZ)
    b.box((HCX, 7.38, HCZ), (0.06, 0.36, 0.06), "brass", solid=False)
    b.box((HCX, 7.42, HCZ), (0.20, 0.20, 0.20), "brass", solid=False)

    # ── 4. Front (+Z) Covered Timber Cider Porch (z = +2.40..+5.00) ──────────────
    POST_Z = 4.78
    for px in (-5.78, -2.96, -0.14, 2.58):
        b.box((px, 0.18, POST_Z), (0.32, 0.28, 0.32), "sandstone", solid=True)
        b.box((px, 1.62, POST_Z), (0.18, 2.64, 0.18), "timber_dark", solid=True)
        if px > -5.5:
            b.beam((px, 2.36, POST_Z), (px - 0.52, 2.90, POST_Z), 0.09, 0.09, "timber_dark", solid=False)
        if px < 2.2:
            b.beam((px, 2.36, POST_Z), (px + 0.52, 2.90, POST_Z), 0.09, 0.09, "timber_dark", solid=False)
    b.box((HCX, 2.96, POST_Z), (8.70, 0.20, 0.20), "timber_dark", solid=True)
    # Sloped Welsh-slate front porch roof (z = +2.35..+5.06, y = 3.55 down to 2.98 m)
    b.slab(
        [(HX0 - 0.24, 5.06), (HX1 + 0.24, 5.06), (HX1 + 0.24, HZ1 - 0.08), (HX0 - 0.24, HZ1 - 0.08)],
        y0=2.92,
        y1=3.64,
        material="slate",
        solid=True,
        seen=True,
        bottom_y=[2.96, 2.96, 3.52, 3.52],
        top_y=[3.10, 3.10, 3.66, 3.66],
    )
    # Porch harvest displays: apple crates & horizontal cider barrels on cradles!
    _apple_crate(b, -5.25, FLOOR_Y, 3.35, "apple_red", solid=True)
    _apple_crate(b, -5.25, FLOOR_Y + 0.36, 3.35, "apple_gold", solid=False)
    _apple_crate(b, -5.25, FLOOR_Y, 3.95, "apple_gold", solid=True)
    _cider_barrel(b, 2.15, FLOOR_Y, 3.65, upright=False, solid=True)
    _cider_barrel(b, 1.35, FLOOR_Y, 4.10, upright=True, solid=True)

    # ── 5. Walkable Pressing Hall Interior: Twin-Screw Cider Press & Oak Vats ────
    _cider_press(b, -2.85, -0.70)
    # Three copper-and-iron-hooped oak cider fermenting vats along east interior wall
    for vz in (-2.55, -1.65, 1.45):
        _cider_barrel(b, 1.95, FLOOR_Y, vz, upright=True, solid=True)
    # Interior counter table behind the front sales hatch
    b.box((0.60, 0.50, 1.65), (2.10, 0.92, 0.66), "oak", solid=True)

    # ── 6. Attached East Open Orchard Crate Shed (x = +2.80..+6.60) ──────────────
    # Flush sloped-top cedar rear wall (-Z, z = -2.80..-2.50) matching lean-to underside!
    b.slab(
        [(SX0, SZ0 + 0.30), (SX1, SZ0 + 0.30), (SX1, SZ0), (SX0, SZ0)],
        y0=FLOOR_Y,
        y1=3.92,
        material="cedar",
        solid=True,
        seen=True,
        bottom_y=[FLOOR_Y, FLOOR_Y, FLOOR_Y, FLOOR_Y],
        top_y=[3.92, 2.98, 2.98, 3.92],
    )
    # East timber posts on sandstone plinths (x = +6.48)
    for pz in (SZ0 + 0.16, -0.20, SZ1 - 0.14):
        b.box((SX1 - 0.12, 0.18, pz), (0.32, 0.28, 0.32), "sandstone", solid=True)
        b.box((SX1 - 0.12, 1.64, pz), (0.20, 2.70, 0.20), "timber_dark", solid=True)
    b.box((SX1 - 0.12, 3.00, SCZ), (0.20, 0.22, 5.44), "timber_dark", solid=True)
    b.beam((SX0, 3.90, SZ1 - 0.14), (SX1 - 0.12, 3.00, SZ1 - 0.14), 0.20, 0.22, "timber_dark", solid=True)
    # Sloped Welsh-slate lean-to roof (x = +2.70..+6.88, z = -3.05..+2.68)
    b.slab(
        [(SX0 - 0.10, SZ1 + 0.28), (SX1 + 0.28, SZ1 + 0.28), (SX1 + 0.28, SZ0 - 0.25), (SX0 - 0.10, SZ0 - 0.25)],
        y0=2.92,
        y1=4.12,
        material="slate",
        solid=True,
        seen=True,
        bottom_y=[3.96, 2.94, 2.94, 3.96],
        top_y=[4.12, 3.10, 3.10, 4.12],
    )
    # Stacked harvest apple crates & cider barrels inside east orchard shed
    for ix, cx in enumerate((3.55, 4.35, 5.15, 5.90)):
        role = "apple_red" if ix % 2 == 0 else "apple_gold"
        _apple_crate(b, cx, FLOOR_Y, -1.95, role, solid=True)
        _apple_crate(b, cx, FLOOR_Y + 0.36, -1.95, "apple_gold" if role == "apple_red" else "apple_red", solid=False)
        if ix < 3:
            _apple_crate(b, cx, FLOOR_Y + 0.72, -1.95, role, solid=False)
    for bz in (-0.80, 0.25, 1.30):
        _cider_barrel(b, 5.80, FLOOR_Y, bz, upright=True, solid=True)
    _apple_crate(b, 4.45, FLOOR_Y, 1.15, "apple_red", solid=True)
    _apple_crate(b, 4.45, FLOOR_Y + 0.36, 1.15, "apple_gold", solid=False)

    # ── 7. Blank Sign Panels (Zero Text) ──────────────────────────────────────────
    # sign_panel 1: forest-green-framed fascia board centered proudly on outer +Z porch eave
    b.box((HCX, 3.16, 5.09), (3.54, 0.50, 0.06), "green", solid=False)
    b.box((HCX, 3.16, 5.13), (3.40, 0.42, 0.04), "sign_panel", solid=False)

    # sign_panel 2: blank jug-price notice board mounted above propped-open sales hatch
    b.box((0.60, 2.74, HZ1 + 0.05), (1.60, 0.44, 0.05), "green", solid=False)
    b.box((0.60, 2.74, HZ1 + 0.08), (1.50, 0.36, 0.04), "sign_panel", solid=False)

    # ── Export & preview (hide solid-colonly before rendering previews) ──────────
    notes = (
        "1868 Tolvermill Orchard Cider House: sandstone-plinth and weathered-cedar pressing hall "
        "with louvered ridge cupola, covered timber front porch with propped-open cider-jug hatch, "
        "walkable twin-screw oak rack-and-cloth cider press & oak vats, attached east orchard "
        "crate shed bursting with apple crates & barrels, and blank sign panels."
    )
    record = oc.export(b.name, [b.seen, b.solid], notes=notes)
    col_obj = bpy.data.objects.get("solid-colonly")
    if col_obj is not None:
        col_obj.hide_render = True
        col_obj.hide_viewport = True
    oc.preview(b.name, record["size_m"])


if __name__ == "__main__":
    build()
