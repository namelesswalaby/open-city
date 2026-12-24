"""Standing List Round 11: Oxgate Rail Locomotive Engine House (`oxgate_engine_house`).

Design sheet: staging/gemini/design_oxgate_engine_house.md
1912 three-stall red-brick railroad locomotive engine house and east sand-drying tower for
Oxgate's rail yards (`docs/towns/oxgate.md:66-68, 284`):
  * 18.0 x 14.0 m dark-red brick engine hall (x = -10.8..+7.2, z = -7.2..+6.8, parapet
    y = 7.45 m) with concrete plinth, projecting brick pilasters, limestone coping & window
    sills, stepped front parapet carrying a blank `sign_panel`, raised glazed steel
    clerestory monitor roof, and three soaring tapered black-iron rooftop locomotive smoke
    jacks with flared rainwater hoods rising to y = 10.65 m.
  * Three 4.20 x 5.30 m locomotive stalls (cx = -7.8, -1.8, +4.2) with proud upper transoms:
    Stalls 1 & 2 have double timber-and-glass locomotive doors swung open outward revealing
    standard-gauge steel rails, safety-yellow bordered inspection trenches, wheel bumpers,
    overhead yellow steel hoist beam, glowing shop shades, oil drums & machinist's benches;
    Stall 3 has closed glazed locomotive doors; flush rear crew door on -Z.
  * Attached east brick sand-drying shed (x = +7.2..+11.2, z = -5.8..+0.4) with covered
    silica-sand bin & stove stack, plus an elevated 9.85 m octagonal steel locomotive sanding
    hopper tower on X-braced steel legs with access ladder and counterweighted sanding spout.
  * Origin on ground at middle (y = 0.00 m), +Z three-track yard lead front.
  * Blank `sign_panel` geometry only (zero text). 2 parts: `oxgate_engine_house` + `solid-colonly`.

Run with:  python3 art/build.py oxgate_engine_house
Writes mods/base/models/oxgate_engine_house.glb and art/data/oxgate_engine_house_*.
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
    "brick": "#863e32",
    "brick_dark": "#612b22",
    "concrete": "#97948d",
    "concrete_floor": "#7a7872",
    "limestone": "#c9c3b6",
    "slate": "#373d45",
    "steel": "#2e333a",
    "steel_light": "#565e68",
    "rail_green": "#234031",
    "wood": "#694d34",
    "tie_wood": "#4a3828",
    "safety_yellow": "#d8a422",
    "drum_red": "#9c3228",
    "drum_blue": "#2b5278",
    "sand": "#cfb98c",
    "glass": "#3d5563",
    "lamp": "#f9ebb4",
    "soot": "#1f1e1e",
    "sign_panel": "#efeae0",
}


class EngineHouseBuild(Build):
    def __init__(self, name, mats):
        super().__init__(name)
        self.mats = mats
        self.first = mats["brick"]

    def _m(self, mat):
        return self.mats[mat] if isinstance(mat, str) else mat

    def box(self, c, s, material, solid=False, seen=True):
        super().box(c, s, self._m(material), solid=solid, seen=seen)

    def beam(self, a, b, width, height, material, solid=False, seen=True):
        super().beam(a, b, width, height, self._m(material), solid=solid, seen=seen)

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


def _proud_factory_window(b, axis, face_coord, center, y0, y1, width, sign_out=1.0, cols=3, rows=4):
    """Proud black-steel multi-pane factory window mounted cleanly outside brick wall."""
    ym = 0.5 * (y0 + y1)
    h = y1 - y0
    out = face_coord + sign_out * 0.04
    out_m = face_coord + sign_out * 0.07
    if axis == "x":
        b.box((center, y0 - 0.07, out_m), (width + 0.28, 0.14, 0.16), "limestone", solid=False)
        b.box((center, y1 + 0.09, out_m), (width + 0.30, 0.18, 0.16), "limestone", solid=False)
        b.box((center, ym, out), (width, h, 0.05), "glass", solid=False)
        for sx in (-1, 1):
            b.box((center + sx * (width * 0.5 - 0.04), ym, out_m), (0.08, h, 0.06), "steel", solid=False)
        for sy in (y0 + 0.04, y1 - 0.04):
            b.box((center, sy, out_m), (width, 0.08, 0.06), "steel", solid=False)
        for ic in range(1, cols):
            mx = center - width * 0.5 + ic * (width / cols)
            b.box((mx, ym, out_m), (0.05, h, 0.06), "steel", solid=False)
        for ir in range(1, rows):
            my = y0 + ir * (h / rows)
            b.box((center, my, out_m), (width, 0.05, 0.06), "steel", solid=False)
    else:
        b.box((out_m, y0 - 0.07, center), (0.16, 0.14, width + 0.28), "limestone", solid=False)
        b.box((out_m, y1 + 0.09, center), (0.16, 0.18, width + 0.30), "limestone", solid=False)
        b.box((out, ym, center), (0.05, h, width), "glass", solid=False)
        for sz in (-1, 1):
            b.box((out_m, ym, center + sz * (width * 0.5 - 0.04)), (0.06, h, 0.08), "steel", solid=False)
        for sy in (y0 + 0.04, y1 - 0.04):
            b.box((out_m, sy, center), (0.06, 0.08, width), "steel", solid=False)
        for ic in range(1, cols):
            mz = center - width * 0.5 + ic * (width / cols)
            b.box((out_m, ym, mz), (0.06, h, 0.05), "steel", solid=False)
        for ir in range(1, rows):
            my = y0 + ir * (h / rows)
            b.box((out_m, my, center), (0.06, 0.05, width), "steel", solid=False)


def _smoke_jack(b, cx, cz, y_roof):
    """Iconic tapered black-iron rooftop railroad locomotive smoke jack with flared rain hood."""
    # Base roof flange
    b.box((cx, y_roof + 0.12, cz), (1.46, 0.24, 1.46), "steel", solid=True)
    # Tapered iron flue shaft (y_roof..y_roof+2.65)
    b.prism((cx, -cz, y_roof + 0.18, 1.18, 1.18), (cx, -cz, y_roof + 2.72, 0.62, 0.62), "steel", solid=True)
    # Four iron support struts holding the flared rainwater cap
    for sx in (-0.34, 0.34):
        for sz in (-0.34, 0.34):
            b.box((cx + sx, y_roof + 2.94, cz + sz), (0.06, 0.44, 0.06), "steel", solid=False)
    # Flared pyramidal black-iron hood cap
    b.prism((cx, -cz, y_roof + 3.06, 1.56, 1.56), (cx, -cz, y_roof + 3.42, 0.32, 0.32), "steel", solid=True)


def _locomotive_door_leaf(b, hinge_x, hinge_z, angle_deg, width=2.05, height=5.20):
    """Single heavy railway-green locomotive door leaf hinged at (hinge_x, hinge_z)."""
    rad = math.radians(angle_deg)
    ex = hinge_x + width * math.cos(rad)
    ez = hinge_z + width * math.sin(rad)
    # Lower timber panel (y = 0.06..2.80)
    b.beam((hinge_x, 1.43, hinge_z), (ex, 1.43, ez), 0.10, 2.74, "rail_green", solid=True)
    # Upper glazed sash panel (y = 2.80..5.20)
    b.beam((hinge_x, 4.00, hinge_z), (ex, 4.00, ez), 0.06, 2.30, "glass", solid=False)
    b.beam((hinge_x, 5.16, hinge_z), (ex, 5.16, ez), 0.11, 0.16, "rail_green", solid=True)
    b.beam((hinge_x, 2.84, hinge_z), (ex, 2.84, ez), 0.11, 0.16, "rail_green", solid=False)
    b.beam((hinge_x, 4.00, hinge_z), (ex, 4.00, ez), 0.11, 0.09, "rail_green", solid=False)
    # Vertical stiles at hinge, mid, and outer tip
    for t in (0.03, 0.50, 0.97):
        px = hinge_x + t * (ex - hinge_x)
        pz = hinge_z + t * (ez - hinge_z)
        b.box((px, 2.65, pz), (0.11, 5.20, 0.11), "rail_green", solid=False)


def _sand_tower(b, cx, cz):
    """Elevated 9.85 m octagonal steel locomotive sanding hopper tower on X-braced legs."""
    # Concrete footings & 4 steel legs (y = 0.00..5.80 m)
    off = 0.96
    for sx in (-off, off):
        for sz in (-off, off):
            b.box((cx + sx, 0.22, cz + sz), (0.44, 0.44, 0.44), "concrete", solid=True)
            b.box((cx + sx, 3.05, cz + sz), (0.16, 5.55, 0.16), "steel", solid=True)
    # Horizontal girts & X-bracing on all 4 sides
    for gy in (2.85, 5.65):
        b.box((cx, gy, cz + off), (off * 2, 0.12, 0.12), "steel", solid=False)
        b.box((cx, gy, cz - off), (off * 2, 0.12, 0.12), "steel", solid=False)
        b.box((cx - off, gy, cz), (0.12, 0.12, off * 2), "steel", solid=False)
        b.box((cx + off, gy, cz), (0.12, 0.12, off * 2), "steel", solid=False)
    for y0, y1 in ((0.44, 2.80), (2.90, 5.60)):
        b.beam((cx - off, y0, cz + off), (cx + off, y1, cz + off), 0.06, 0.06, "steel", solid=False)
        b.beam((cx + off, y0, cz + off), (cx - off, y1, cz + off), 0.06, 0.06, "steel", solid=False)
        b.beam((cx + off, y0, cz - off), (cx + off, y1, cz + off), 0.06, 0.06, "steel", solid=False)
        b.beam((cx + off, y0, cz + off), (cx + off, y1, cz - off), 0.06, 0.06, "steel", solid=False)
    # Conical steel hopper bottom (y = 4.65..5.85) + octagonal steel sand tank (y = 5.85..8.85) + conical cap (y = 8.85..9.85)
    b.oct_frustum(0.32, 1.38, 4.65, 5.85, "steel_light", solid=True, cx=cx, cz=cz)
    b.oct_frustum(1.38, 1.38, 5.85, 8.85, "steel_light", solid=True, cx=cx, cz=cz)
    b.oct_frustum(1.48, 0.18, 8.85, 9.85, "steel", solid=True, cx=cx, cz=cz)
    # Steel band hoops around tank
    for hy in (6.50, 7.60, 8.65):
        b.oct_frustum(1.42, 1.42, hy, hy + 0.08, "steel", solid=False, cx=cx, cz=cz)
    # Vertical steel access ladder on east (+X) side of tower
    lx = cx + off + 0.16
    for sz in (-0.18, 0.18):
        b.box((lx, 4.45, cz + sz), (0.04, 8.60, 0.04), "steel", solid=False)
    for i in range(24):
        b.box((lx, 0.55 + i * 0.34, cz), (0.035, 0.035, 0.36), "steel", solid=False)
    # Angled counterweighted locomotive sanding spout projecting toward +Z yard lead!
    b.beam((cx, 4.85, cz + 0.20), (cx, 3.85, cz + 2.35), 0.14, 0.14, "steel", solid=True)
    b.beam((cx, 7.40, cz + 1.15), (cx, 4.05, cz + 2.15), 0.04, 0.04, "steel", solid=False)
    b.box((cx, 4.25, cz + 1.85), (0.28, 0.28, 0.28), "safety_yellow", solid=False)


def build():
    oc.reset()
    shiny = ("glass", "lamp", "steel_light")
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

    b = EngineHouseBuild("oxgate_engine_house", mats)

    FLOOR_Y = 0.04
    ROOF_Y = 7.20
    PARAPET_Y = 7.65
    WT = 0.42

    # Main Engine Hall bounds: x = -10.80..+7.20 (18.0 m), z = -7.20..+6.80 (14.0 m)
    HX0, HX1 = -10.80, 7.20
    HZ0, HZ1 = -7.20, 6.80
    HCX = 0.5 * (HX0 + HX1)  # -1.80
    HCZ = 0.5 * (HZ0 + HZ1)  # -0.20
    HW = HX1 - HX0           # 18.00
    HD = HZ1 - HZ0           # 14.00
    STALL_XS = (-7.80, -1.80, 4.20)

    # ── 1. Concrete Shop Floor, Yard Lead Apron & Standard-Gauge Steel Rails ──────
    b.box((0.20, 0.02, 0.60), (22.6, 0.04, 16.0), "concrete_floor", solid=True)

    # Three standard-gauge (1.435 m) steel rail tracks running from rear interior out onto front yard lead!
    for sx in STALL_XS:
        for rx in (-0.72, 0.72):
            b.box((sx + rx, 0.08, 1.05), (0.09, 0.09, 15.0), "steel_light", solid=False)
        # Timber railroad cross-ties on front yard lead apron (z = +6.90..+8.40)
        for tz in (7.05, 7.50, 7.95, 8.40):
            b.box((sx, 0.05, tz), (2.40, 0.05, 0.20), "tie_wood", solid=False)
        # Safety-yellow bordered inspection pit markings & steel bumper stop inside Stalls 1 & 2
        if sx < 1.0:
            b.box((sx, 0.045, -0.40), (1.16, 0.02, 10.6), "soot", solid=False)
            for bx in (-1.05, 1.05):
                b.box((sx + bx, 0.05, -0.40), (0.12, 0.02, 10.6), "safety_yellow", solid=False)
            # Heavy steel wheel-stop bumping post at rear of track (z = -6.10)
            b.box((sx, 0.52, -6.10), (1.76, 0.96, 0.36), "safety_yellow", solid=True)
            b.box((sx, 0.52, -5.88), (1.80, 0.24, 0.14), "steel", solid=False)

    # ── 2. Red-Brick Engine Hall Walls (y = 0.04..7.45 m) ─────────────────────────
    # Front (+Z) wall: 3 huge 4.20 x 5.30 m locomotive stall openings (Stall 1 & 2 open; Stall 3 filled with closed doors)
    _wall_with_openings(
        b, "x", HZ1 - WT * 0.5, HX0, HX1, FLOOR_Y, PARAPET_Y, WT, "brick",
        openings=[
            (-9.90, -5.70, FLOOR_Y, 5.34),
            (-3.90, 0.30, FLOOR_Y, 5.34),
            (2.10, 6.30, FLOOR_Y, 5.34),
        ],
    )
    # Stepped center parapet pediment above Stall 2 carrying blank engine-house `sign_panel` 1
    b.box((HCX, 7.98, HZ1 - WT * 0.5), (7.40, 1.08, WT), "brick", solid=True)
    b.box((HCX, 8.56, HZ1 - WT * 0.5), (7.64, 0.16, WT + 0.14), "limestone", solid=True)

    # Rear (-Z) wall: flush open crew door (x = -1.10..+0.10, y = 0.04..2.30) + brick solid upper
    _wall_with_openings(
        b, "x", HZ0 + WT * 0.5, HX0, HX1, FLOOR_Y, PARAPET_Y, WT, "brick",
        openings=[(-1.10, 0.10, FLOOR_Y, 2.30)],
    )
    # West (-X) and East (+X) brick walls
    b.box((HX0 + WT * 0.5, 0.5 * (FLOOR_Y + PARAPET_Y), HCZ), (WT, PARAPET_Y - FLOOR_Y, HD), "brick", solid=True)
    b.box((HX1 - WT * 0.5, 0.5 * (FLOOR_Y + PARAPET_Y), HCZ), (WT, PARAPET_Y - FLOOR_Y, HD), "brick", solid=True)

    # Concrete plinth band + limestone roof parapet coping around hall
    b.box((HX0 - 0.03, 0.24, HCZ), (0.08, 0.42, HD + 0.12), "concrete", solid=False)
    b.box((HCX, 0.24, HZ0 - 0.03), (HW + 0.12, 0.42, 0.08), "concrete", solid=False)
    b.box((HCX, PARAPET_Y + 0.08, HZ1 - WT * 0.5), (HW + 0.24, 0.16, WT + 0.14), "limestone", solid=True)
    b.box((HCX, PARAPET_Y + 0.08, HZ0 + WT * 0.5), (HW + 0.24, 0.16, WT + 0.14), "limestone", solid=True)
    b.box((HX0 + WT * 0.5, PARAPET_Y + 0.08, HCZ), (WT + 0.14, 0.16, HD + 0.24), "limestone", solid=True)
    b.box((HX1 - WT * 0.5, PARAPET_Y + 0.08, HCZ), (WT + 0.14, 0.16, HD + 0.24), "limestone", solid=True)

    # Projecting brick pilasters on front, west, and rear elevations
    for px in (-10.55, -4.80, 1.20, 6.95):
        b.box((px, 3.80, HZ1 + 0.08), (0.56, 7.50, 0.18), "brick_dark", solid=False)
        b.box((px, 3.80, HZ0 - 0.08), (0.56, 7.50, 0.18), "brick_dark", solid=False)
    for pz in (-6.95, -3.55, -0.20, 3.15, 6.55):
        b.box((HX0 - 0.08, 3.80, pz), (0.18, 7.50, 0.56), "brick_dark", solid=False)

    # Heavy limestone lintels, keystones & proud steel transoms above all 3 locomotive stalls
    for sx in STALL_XS:
        b.box((sx, 5.48, HZ1 + 0.05), (4.68, 0.30, WT + 0.14), "limestone", solid=False)
        b.box((sx, 5.52, HZ1 + 0.10), (0.42, 0.44, 0.16), "limestone", solid=False)
        _proud_factory_window(b, "x", HZ1, sx, 5.82, 6.72, 3.80, sign_out=1.0, cols=5, rows=2)

    # Locomotive Stall Doors: Stalls 1 & 2 swung cleanly open outward (72 deg); Stall 3 closed glazed double doors!
    for sx in (-7.80, -1.80):
        # Left leaf hinged at sx - 2.10, swung open toward +Z / slightly -X (108 deg)
        _locomotive_door_leaf(b, sx - 2.08, HZ1 + 0.04, 106.0, width=2.02, height=5.20)
        # Right leaf hinged at sx + 2.10, swung open toward +Z / slightly +X (74 deg)
        _locomotive_door_leaf(b, sx + 2.08, HZ1 + 0.04, 74.0, width=2.02, height=5.20)
    # Stall 3 closed double locomotive doors (x = +2.10..+6.30, solid=True)
    b.box((4.20, 1.46, HZ1 - 0.16), (4.18, 2.84, 0.14), "rail_green", solid=True)
    b.box((4.20, 4.08, HZ1 - 0.16), (4.16, 2.40, 0.08), "glass", solid=True)
    for mx in (2.16, 3.18, 4.20, 5.22, 6.24):
        b.box((mx, 2.68, HZ1 - 0.12), (0.12, 5.28, 0.16), "rail_green", solid=False)
    for my in (2.88, 4.08, 5.24):
        b.box((4.20, my, HZ1 - 0.12), (4.18, 0.12, 0.16), "rail_green", solid=False)

    # Tall proud multi-pane factory windows on West (-X) and Rear (-Z) brick walls
    for wz in (-5.25, -1.88, 1.48, 4.85):
        _proud_factory_window(b, "z", HX0, wz, 1.45, 5.65, 2.20, sign_out=-1.0, cols=3, rows=5)
    for wx in (-7.80, 4.20):
        _proud_factory_window(b, "x", HZ0, wx, 1.45, 5.65, 3.20, sign_out=-1.0, cols=4, rows=5)
    _proud_factory_window(b, "x", HZ0, -1.80, 3.10, 5.65, 3.20, sign_out=-1.0, cols=4, rows=3)
    # Rear crew door lintel & open green door
    b.box((-0.50, 2.42, HZ0 - 0.04), (1.56, 0.22, WT + 0.10), "limestone", solid=False)
    b.box((-1.68, 1.16, HZ0 - 0.08), (1.10, 2.22, 0.08), "rail_green", solid=False)

    # ── 3. Clerestory Monitor Roof & Three Soaring Rooftop Smoke Jacks ────────────
    # Main flat concrete/slate roof deck
    b.box((HCX, ROOF_Y, HCZ), (HW - 0.20, 0.26, HD - 0.20), "slate", solid=True)
    # Raised Glazed Steel Clerestory Monitor Roof (14.4 x 4.6 m, y = 7.30..8.80 m)
    MON_Z = -1.60
    b.box((HCX, 8.02, MON_Z), (14.40, 1.42, 4.60), "steel", solid=True)
    # Proud clerestory glazing along both long faces (+Z and -Z) of monitor
    for sz in (-1, 1):
        b.box((HCX, 8.05, MON_Z + sz * 2.32), (13.80, 1.02, 0.06), "glass", solid=False)
        for mx in range(-8, 7, 2):
            b.box((mx + 0.20, 8.05, MON_Z + sz * 2.34), (0.08, 1.10, 0.08), "steel", solid=False)
    b.box((HCX, 8.80, MON_Z), (14.90, 0.18, 5.10), "slate", solid=True)

    # Three Iconic Tapered Black-Iron Rooftop Locomotive Smoke Jacks (over Stalls 1, 2, 3)
    for sx in STALL_XS:
        _smoke_jack(b, sx, 3.45, ROOF_Y)

    # ── 4. Walkable Shop Interior: Overhead Yellow Hoist Beam, Lamps, Drums & Benches ──
    # Interior steel roof-truss columns between stalls
    for px in (-4.80, 1.20):
        for pz in (-3.20, 2.60):
            b.box((px, 3.60, pz), (0.28, 7.12, 0.28), "steel", solid=True)
    # Safety-yellow overhead steel bridge crane beam spanning Stalls 1 & 2 (y = 5.95 m)
    b.box((-4.80, 5.95, 0.60), (11.80, 0.42, 0.34), "safety_yellow", solid=False)
    b.box((-4.80, 5.64, 0.60), (0.72, 0.36, 0.56), "steel", solid=False)
    # Warm glowing overhead industrial pendant lamps inside Stalls 1 & 2
    for sx in (-7.80, -1.80):
        for lz in (-2.50, 2.80):
            b.box((sx, 6.72, lz), (0.06, 0.72, 0.06), "steel", solid=False)
            b.box((sx, 6.32, lz), (0.56, 0.16, 0.56), "rail_green", solid=False)
            b.box((sx, 6.20, lz), (0.30, 0.14, 0.30), "lamp", solid=False)
    # Heavy machinist's workbenches & stacked oil drums along interior west wall
    b.box((-9.90, 0.88, -1.80), (0.90, 0.09, 4.20), "wood", solid=True)
    for lz in (-3.65, -1.80, 0.05):
        b.box((-9.90, 0.45, lz), (0.76, 0.82, 0.10), "steel", solid=False)
    for idx, (dz, col) in enumerate(((1.40, "drum_red"), (2.15, "drum_blue"), (2.90, "drum_red"))):
        b.box((-9.95, 0.50, dz), (0.58, 0.92, 0.58), col, solid=True)

    # ── 5. Attached East Brick Sand-Drying Shed & Elevated Steel Sand Tower ───────
    # Brick sand-drying shed (x = +7.20..+11.20, z = -5.80..+0.20, y = 0.04..3.85 m)
    SX0, SX1 = 7.20, 11.20
    SZ0, SZ1 = -5.80, 0.20
    SCX = 0.5 * (SX0 + SX1)  # 9.20
    SCZ = 0.5 * (SZ0 + SZ1)  # -2.80
    b.box((SCX, 1.94, SCZ), (4.00, 3.80, 6.00), "brick", solid=True)
    b.box((SCX, 3.92, SCZ), (4.18, 0.16, 6.18), "limestone", solid=False)
    b.box((SCX, 3.86, SCZ), (3.88, 0.14, 5.88), "slate", solid=True)
    b.hit((SCX, 3.86, SCZ), (4.00, 0.16, 6.00))              # (the whole of it, out to its edge)
    # Proud factory window on east wall & sand-dryer stove stack
    _proud_factory_window(b, "z", SX1, -2.80, 1.40, 3.05, 1.90, sign_out=1.0, cols=3, rows=3)
    b.prism((10.10, 4.20, 3.85, 0.46, 0.46), (10.10, 4.20, 5.65, 0.34, 0.34), "steel", solid=True)
    # Timber silica-sand storage bin along rear (-Z) of sand house
    b.box((SCX, 0.68, -6.55), (3.60, 1.28, 1.40), "wood", solid=True)
    b.box((SCX, 1.22, -6.55), (3.20, 0.30, 1.05), "sand", solid=False)

    # Elevated 9.85 m Octagonal Steel Locomotive Sanding Hopper Tower (x = +9.20, z = +2.85)
    _sand_tower(b, 9.20, 2.85)
    # Pneumatic steel sand-delivery pipe linking sand-drying shed up into the sanding tower!
    b.beam((9.20, 3.20, 0.20), (9.20, 7.60, 1.75), 0.14, 0.14, "steel", solid=True)

    # ── 6. Blank Sign Panels (Zero Text) ──────────────────────────────────────────
    # sign_panel 1: limestone-framed engine-house name tablet centered in stepped front parapet
    b.box((HCX, 7.98, HZ1 + 0.04), (5.64, 0.78, 0.08), "limestone", solid=False)
    b.box((HCX, 7.98, HZ1 + 0.09), (5.40, 0.62, 0.05), "sign_panel", solid=False)

    # sign_panel 2: framed yard shop notice board on front wall of east sand house (+Z)
    b.box((SCX, 2.45, SZ1 + 0.04), (1.76, 0.56, 0.06), "steel", solid=False)
    b.box((SCX, 2.45, SZ1 + 0.08), (1.60, 0.44, 0.04), "sign_panel", solid=False)

    # ── Export & preview (hide solid-colonly before rendering previews) ──────────
    notes = (
        "1912 three-stall red-brick Oxgate rail locomotive engine house with open Stall 1 & 2 "
        "locomotive doors, standard-gauge rails, inspection trenches, yellow hoist beam, raised "
        "clerestory monitor, three flared iron smoke jacks, east brick sand-drying shed, "
        "9.85 m elevated steel sanding tower, and blank sign panels."
    )
    record = oc.export(b.name, [b.seen, b.solid], notes=notes)
    col_obj = bpy.data.objects.get("solid-colonly")
    if col_obj is not None:
        col_obj.hide_render = True
        col_obj.hide_viewport = True
    oc.preview(b.name, record["size_m"])


if __name__ == "__main__":
    build()
