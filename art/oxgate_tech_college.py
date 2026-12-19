"""Standing List Round 13: Oxgate Technical College Hall (`oxgate_tech_college`).

Design sheet: staging/gemini/design_oxgate_tech_college.md
1962 Mid-Century Modern trades, drafting, and engineering main hall for Oxgate's second
technical college out on the national road (`docs/towns/oxgate.md:85, 284`):
  * 14.8 x 9.8 m two-storey buff-brick academic wing (x = -12.0..+2.8, z = -5.6..+4.2,
    parapet y = 8.40 m): exposed concrete plinth, sweeping two-storey blue-tinted aluminum
    curtain-wall glazing on +Z and -Z articulated by nine vertical projecting limestone
    brise-soleil solar fins, cantilevered concrete roof slab, and louvered rooftop mechanical
    penthouse (y = 8.40..9.60 m).
  * Bold cantilevered concrete front entrance canopy (+Z, x = -1.8..+2.8, z = +4.2..+7.4) on
    slim twin steel columns carrying a blank bronze-framed institute fascia signboard
    (`sign_panel`), plus a front-west buff-brick campus monument sign (`sign_panel`), 5-loop
    steel bike rack, and two teak-and-steel campus benches.
  * Walkable terrazzo Student Commons & Drafting Lobby (`FLOOR_Y = 0.04 m`) via open 2.20 x
    2.55 m walk-through aluminum double doors on +Z and -Z: walnut reception desk, glass
    engineering display vitrine, two angled drafting tables, and blank campus directory board.
  * Attached east sawtooth-skylight trades & machine-shop wing (x = +2.8..+12.2, z = -5.6..+3.8,
    parapet y = 5.95 m): buff-brick hall topped by three north-light sawtooth skylight monitors
    (y = 5.95..7.55 m) with angled industrial glazing, wide open 3.80 x 3.40 m roll-up shop
    bay door revealing a teal industrial lathe & milling machine, red rolling tool chest, and
    heavy steel fabrication workbench.
  * Origin on ground at middle (y = 0.00 m), +Z national-road plaza front.
  * Blank `sign_panel` geometry only (zero text). 2 parts: `oxgate_tech_college` + `solid-colonly`.

Run with:  python3 art/build.py oxgate_tech_college
Writes mods/base/models/oxgate_tech_college.glb and art/data/oxgate_tech_college_*.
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
    "buff_brick": "#c7ab7c",
    "buff_dark": "#a68b5f",
    "concrete": "#d8d5cc",
    "concrete_dark": "#a9a69d",
    "limestone": "#e6e1d5",
    "plaza": "#b5b2aa",
    "terrazzo": "#e3dfd4",
    "shop_floor": "#7a7d80",
    "aluminum": "#b8bec4",
    "bronze": "#3d352c",
    "steel": "#2e343b",
    "glass_blue": "#3a627a",
    "spandrel_teal": "#2d4c5c",
    "slate": "#393f47",
    "walnut": "#593b26",
    "teak": "#9a6c40",
    "machine_teal": "#346e6b",
    "tool_red": "#b03028",
    "safety_yellow": "#dea822",
    "hedge": "#385b35",
    "lamp": "#faecb6",
    "sign_panel": "#f2ede2",
}


class TechCollegeBuild(Build):
    def __init__(self, name, mats):
        super().__init__(name)
        self.mats = mats
        self.first = mats["buff_brick"]

    def _m(self, mat):
        return self.mats[mat] if isinstance(mat, str) else mat

    def box(self, c, s, material, solid=False, seen=True):
        super().box(c, s, self._m(material), solid=solid, seen=seen)

    def beam(self, a, b, width, height, material, solid=False, seen=True):
        super().beam(a, b, width, height, self._m(material), solid=solid, seen=seen)

    def slab(self, outline, y0, y1, material, solid=False, seen=True, top_y=None, bottom_y=None):
        super().slab(outline, y0, y1, self._m(material), solid=solid, seen=seen, top_y=top_y, bottom_y=bottom_y)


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


def _curtain_wall(b, face_z, x0, x1, y0, y1, sign_out=1.0, bays=6):
    """Mid-Century aluminum & blue-glass curtain wall with teal mid-storey spandrel & limestone brise-soleil fins."""
    w = x1 - x0
    xc = 0.5 * (x0 + x1)
    ym = 0.5 * (y0 + y1)
    h = y1 - y0
    out = face_z + sign_out * 0.04
    out_m = face_z + sign_out * 0.07
    # Glass backing (proud of brick wall)
    b.box((xc, ym, out), (w, h, 0.05), "glass_blue", solid=False)
    # Mid-storey solid teal enameled spandrel band (y = 3.55..4.65 m)
    b.box((xc, 4.10, out_m), (w + 0.04, 1.10, 0.07), "spandrel_teal", solid=False)
    # Horizontal aluminum transoms
    for hy in (y0 + 0.05, 2.85, 3.54, 4.66, 6.40, y1 - 0.05):
        b.box((xc, hy, out_m + sign_out * 0.02), (w + 0.06, 0.08, 0.07), "aluminum", solid=False)
    # Vertical aluminum mullions + bold projecting vertical limestone brise-soleil solar fins!
    for i in range(bays + 1):
        fx = x0 + i * (w / bays)
        b.box((fx, ym, out_m + sign_out * 0.02), (0.08, h, 0.08), "aluminum", solid=False)
        # Projecting vertical limestone solar fin (0.52 m deep!)
        b.box((fx, ym, face_z + sign_out * 0.30), (0.16, h + 0.24, 0.56), "limestone", solid=False)


def _campus_bench(b, cx, cz):
    """Mid-Century teak-slat and black-steel campus plaza bench."""
    b.box((cx, 0.45, cz), (1.85, 0.08, 0.52), "teak", solid=True)
    b.box((cx, 0.78, cz - 0.22), (1.85, 0.28, 0.06), "teak", solid=False)
    for sx in (-0.74, 0.74):
        b.box((cx + sx, 0.24, cz), (0.08, 0.44, 0.48), "steel", solid=False)


def _bike_rack(b, cx, cz):
    """Five-loop black-steel campus bicycle rack."""
    b.box((cx, 0.06, cz), (2.40, 0.05, 0.56), "steel", solid=False)
    for i in range(5):
        bx = cx - 0.96 + i * 0.48
        b.box((bx, 0.42, cz - 0.22), (0.05, 0.72, 0.05), "steel", solid=False)
        b.box((bx, 0.42, cz + 0.22), (0.05, 0.72, 0.05), "steel", solid=False)
        b.box((bx, 0.78, cz), (0.05, 0.05, 0.48), "steel", solid=False)


def _sawtooth_skylight(b, cx, z0, z1, y_roof):
    """North-light industrial sawtooth skylight monitor along X (glazed vertical north -Z face, sloped metal +Z roof)."""
    # Sloped triangular sawtooth roof slab: top_y = y_roof+1.52 at z0 (-Z vertical glass), y_roof+0.12 at z1 (+Z)
    x0, x1 = cx - 4.30, cx + 4.30
    b.slab(
        [(x0, z1), (x1, z1), (x1, z0), (x0, z0)],
        y0=y_roof,
        y1=y_roof + 1.56,
        material="slate",
        solid=True,
        seen=True,
        bottom_y=[y_roof, y_roof, y_roof, y_roof],
        top_y=[y_roof + 0.14, y_roof + 0.14, y_roof + 1.54, y_roof + 1.54],
    )
    # Vertical north-facing (-Z) blue industrial glass skylight strip!
    b.box((cx, y_roof + 0.80, z0 - 0.03), (8.20, 1.24, 0.06), "glass_blue", solid=False)
    for mx in (-3.2, -1.6, 0.0, 1.6, 3.2):
        b.box((cx + mx, y_roof + 0.80, z0 - 0.05), (0.07, 1.30, 0.07), "steel", solid=False)


def build():
    oc.reset()
    shiny = ("glass_blue", "aluminum", "lamp")
    mats = {k: oc.mat(k, v, rough=0.28 if k in shiny else 0.90) for k, v in COLOURS.items()}
    for role, col, strength in (
        ("glass_blue", (0.38, 0.62, 0.78, 1.0), 0.16),
        ("lamp", (1.00, 0.92, 0.66, 1.0), 1.85),
    ):
        bsdf = mats[role].node_tree.nodes.get("Principled BSDF")
        for inp in ("Emission Color", "Emission"):
            if inp in bsdf.inputs:
                bsdf.inputs[inp].default_value = col
                break
        if "Emission Strength" in bsdf.inputs:
            bsdf.inputs["Emission Strength"].default_value = strength

    b = TechCollegeBuild("oxgate_tech_college", mats)

    FLOOR_Y = 0.04
    ACAD_H = 8.40
    SHOP_H = 5.95
    WT = 0.38

    # Academic Wing: x = -12.00..+2.80 (14.8 m), z = -5.60..+4.20 (9.8 m)
    AX0, AX1 = -12.00, 2.80
    AZ0, AZ1 = -5.60, 4.20
    ACX = 0.5 * (AX0 + AX1)  # -4.60
    ACZ = 0.5 * (AZ0 + AZ1)  # -0.70
    AW = AX1 - AX0           # 14.80
    AD = AZ1 - AZ0           #  9.80

    # East Trades & Machine-Shop Wing: x = +2.80..+12.20 (9.4 m), z = -5.60..+3.80 (9.4 m)
    SX0, SX1 = 2.80, 12.20
    SZ0, SZ1 = -5.60, 3.80
    SCX = 0.5 * (SX0 + SX1)  # +7.50
    SCZ = 0.5 * (SZ0 + SZ1)  # -0.90
    SW = SX1 - SX0           #  9.40
    SD = SZ1 - SZ0           #  9.40

    # ── 1. Campus Plaza, Terrazzo Commons Floor & Concrete Shop Floor ─────────────
    b.box((0.10, 0.02, 0.90), (25.2, 0.04, 15.6), "plaza", solid=True)
    # Walkable terrazzo floor inside Student Commons (x = -2.20..+2.60, z = -5.30..+3.90)
    b.box((0.20, 0.035, -0.70), (4.80, 0.03, 9.20), "terrazzo", solid=True)
    # Walkable dark-concrete shop floor inside east trades bay
    b.box((SCX, 0.035, SCZ), (SW - 0.50, 0.03, SD - 0.50), "shop_floor", solid=True)

    # ── 2. Two-Storey Mid-Century Academic Wing (x = -12.00..+2.80, y = 0.04..8.40 m) ──
    # Concrete base plinth band
    b.box((AX0 - 0.03, 0.28, ACZ), (0.08, 0.50, AD + 0.10), "concrete_dark", solid=False)
    # Front (+Z) buff-brick wall: open 2.20 x 2.60 m Student Commons doorway (x = -0.60..+1.60)
    _wall_with_openings(
        b, "x", AZ1 - WT * 0.5, AX0, AX1, FLOOR_Y, ACAD_H, WT, "buff_brick",
        openings=[(-0.60, 1.60, FLOOR_Y, 2.64)],
    )
    # Rear (-Z) buff-brick wall: matching open 2.20 x 2.60 m campus courtyard doorway (x = -0.60..+1.60)
    _wall_with_openings(
        b, "x", AZ0 + WT * 0.5, AX0, AX1, FLOOR_Y, ACAD_H, WT, "buff_brick",
        openings=[(-0.60, 1.60, FLOOR_Y, 2.64)],
    )
    # West (-X) buff-brick end wall & East (+X) dividing wall (with internal door into trades shop!)
    b.box((AX0 + WT * 0.5, 0.5 * (FLOOR_Y + ACAD_H), ACZ), (WT, ACAD_H - FLOOR_Y, AD), "buff_brick", solid=True)
    _wall_with_openings(
        b, "z", AX1 - WT * 0.5, AZ0, AZ1, FLOOR_Y, ACAD_H, WT, "buff_brick",
        openings=[(-1.60, -0.20, FLOOR_Y, 2.50)],
    )
    # Inner west partition closing off classrooms west of the walkable Student Commons (x = -2.20)
    b.box((-2.20, 4.20, ACZ), (0.30, ACAD_H - 0.20, AD - 0.60), "concrete", solid=True)

    # Sweeping Mid-Century Aluminum Curtain Walls with 9 Vertical Limestone Brise-Soleil Fins!
    _curtain_wall(b, AZ1, -11.00, -1.80, 0.85, 7.85, sign_out=1.0, bays=6)
    _curtain_wall(b, AZ0, -11.00, -1.80, 0.85, 7.85, sign_out=-1.0, bays=6)
    # Upper-storey ribbon curtain wall above the front & rear Student Commons entrance (x = -1.40..+2.20, y = 4.55..7.85)
    for sz, fz in ((1.0, AZ1), (-1.0, AZ0)):
        b.box((0.40, 6.20, fz + sz * 0.04), (3.60, 3.20, 0.05), "glass_blue", solid=False)
        for mx in (-1.40, -0.20, 1.00, 2.20):
            b.box((mx, 6.20, fz + sz * 0.07), (0.09, 3.26, 0.08), "aluminum", solid=False)
        for my in (4.60, 6.20, 7.80):
            b.box((0.40, my, fz + sz * 0.07), (3.68, 0.09, 0.08), "aluminum", solid=False)

    # Crisp Cantilevered Concrete Roof Slab Fascia & Louvered Rooftop Mechanical Penthouse
    b.box((ACX, ACAD_H + 0.14, ACZ), (AW + 0.72, 0.34, AD + 0.72), "concrete", solid=True)
    b.box((ACX, ACAD_H + 0.16, ACZ), (AW + 0.10, 0.20, AD + 0.10), "slate", solid=False)
    # Rooftop mechanical penthouse (y = 8.40..9.65 m)
    b.box((-5.40, 9.02, -1.10), (5.60, 1.24, 3.60), "concrete_dark", solid=True)
    b.box((-5.40, 9.05, 0.72), (4.20, 0.72, 0.05), "steel", solid=False)
    b.box((-5.40, 9.05, -2.92), (4.20, 0.72, 0.05), "steel", solid=False)

    # ── 3. Cantilevered Concrete Front Entrance Canopy, Plaza & Monument Sign (+Z) ──
    # Bold floating-profile concrete wing canopy (x = -2.20..+3.20, z = +4.15..+7.35, y = 3.35..3.95 m)
    b.box((0.50, 3.66, 5.75), (5.80, 0.56, 3.25), "concrete", solid=True)
    # Slim twin bronze-steel supporting columns near outer edge
    for cx in (-1.75, 2.75):
        b.box((cx, 1.72, 7.05), (0.18, 3.36, 0.18), "bronze", solid=True)
    # Warm glowing recessed soffit light strips under canopy
    for lx in (-0.65, 1.65):
        b.box((lx, 3.36, 5.85), (1.35, 0.05, 0.65), "lamp", solid=False)
    # Aluminum glazed entrance doorway surrounds (+Z & -Z)
    for sz, fz in ((1.0, AZ1), (-1.0, AZ0)):
        b.box((0.50, 2.72, fz + sz * 0.03), (2.44, 0.16, WT + 0.08), "aluminum", solid=False)
        for dx in (-0.60, 1.60):
            b.box((dx, 1.34, fz - sz * 0.12), (0.09, 2.60, 0.28), "aluminum", solid=False)

    # Blank Institute Fascia Signboard (`sign_panel` 1) centered proudly on +Z concrete canopy!
    b.box((0.50, 3.68, 7.40), (5.56, 0.64, 0.07), "bronze", solid=False)
    b.box((0.50, 3.68, 7.45), (5.40, 0.52, 0.04), "sign_panel", solid=False)

    # Front-west Mid-Century Buff-Brick & Concrete Campus Monument Sign (`sign_panel` 2)
    MX, MZ = -8.40, 6.75
    b.box((MX, 0.72, MZ), (3.80, 1.36, 0.58), "buff_brick", solid=True)
    b.box((MX, 1.44, MZ), (3.98, 0.14, 0.72), "concrete", solid=False)
    b.box((MX, 0.80, MZ + 0.31), (3.24, 0.86, 0.05), "sign_panel", solid=False)
    # Low manicured hedge behind monument sign
    b.box((MX, 0.42, 5.40), (4.60, 0.76, 0.90), "hedge", solid=True)
    # Campus plaza teak benches & 5-loop steel bike rack
    _campus_bench(b, -4.60, 5.85)
    _bike_rack(b, -4.60, 7.45)

    # ── 4. Walkable Terrazzo Student Commons Interior (x = -2.0..+2.6) ───────────
    # Cantilevered walnut reception desk on west interior wall
    b.box((-1.35, 0.54, 1.10), (0.86, 1.00, 2.40), "walnut", solid=True)
    b.box((-1.35, 1.06, 1.10), (0.98, 0.08, 2.52), "limestone", solid=False)
    # Glass engineering display vitrine & angled drafting table
    b.box((1.95, 0.48, -2.50), (0.95, 0.88, 1.85), "walnut", solid=True)
    b.box((1.95, 1.35, -2.50), (0.84, 0.88, 1.74), "glass_blue", solid=False)
    # Blank campus directory board (`sign_panel` 3) on interior west wall
    b.box((-2.02, 1.92, -2.20), (0.08, 1.12, 1.62), "bronze", solid=False)
    b.box((-1.96, 1.92, -2.20), (0.04, 1.00, 1.50), "sign_panel", solid=False)

    # ── 5. Attached East Sawtooth-Skylight Trades & Machine-Shop Wing (x = +2.8..+12.2) ──
    # Front (+Z) buff-brick wall with wide open 3.80 x 3.40 m roll-up trades bay (x = +5.60..+9.40)!
    _wall_with_openings(
        b, "x", SZ1 - WT * 0.5, SX0, SX1, FLOOR_Y, SHOP_H, WT, "buff_brick",
        openings=[(5.60, 9.40, FLOOR_Y, 3.44)],
    )
    # East (+X) & Rear (-Z) solid buff-brick trades hall walls with industrial ribbon windows
    b.box((SX1 - WT * 0.5, 0.5 * (FLOOR_Y + SHOP_H), SCZ), (WT, SHOP_H - FLOOR_Y, SD), "buff_brick", solid=True)
    b.box((SCX, 0.5 * (FLOOR_Y + SHOP_H), SZ0 + WT * 0.5), (SW, SHOP_H - FLOOR_Y, WT), "buff_brick", solid=True)
    # Concrete parapet coping around trades shop wing
    b.box((SCX, SHOP_H + 0.10, SCZ), (SW + 0.36, 0.24, SD + 0.36), "concrete", solid=True)
    b.box((SCX, SHOP_H + 0.08, SCZ), (SW - 0.10, 0.20, SD - 0.10), "slate", solid=True)
    # Industrial horizontal ribbon windows on east (+X) & rear (-Z) shop walls
    b.box((SX1 + 0.04, 4.15, SCZ), (0.05, 1.40, 7.20), "glass_blue", solid=False)
    b.box((SX1 + 0.06, 4.15, SCZ), (0.07, 0.08, 7.30), "steel", solid=False)
    b.box((SCX, 4.15, SZ0 - 0.04), (7.20, 1.40, 0.05), "glass_blue", solid=False)
    b.box((SCX, 4.15, SZ0 - 0.06), (7.30, 0.08, 0.07), "steel", solid=False)

    # Open Roll-Up Trades Bay Header, Safety-Yellow Guard Bollards & Rolled-Up Door Box
    b.box((7.50, 3.56, SZ1 + 0.04), (4.20, 0.24, WT + 0.10), "steel", solid=False)
    b.box((7.50, 3.30, SZ1 - 0.35), (3.80, 0.34, 0.36), "aluminum", solid=False)
    for bx in (5.30, 9.70):
        b.box((bx, 0.54, SZ1 + 0.36), (0.16, 1.00, 0.16), "safety_yellow", solid=True)

    # Three Iconic North-Light Sawtooth Skylight Monitors atop the Trades Wing (y = 5.95..7.55 m)!
    _sawtooth_skylight(b, SCX, -4.90, -2.35, SHOP_H)
    _sawtooth_skylight(b, SCX, -2.15, 0.40, SHOP_H)
    _sawtooth_skylight(b, SCX, 0.60, 3.15, SHOP_H)

    # Walkable Machine Shop Interior: Teal Industrial Lathe, Red Rolling Tool Chest & Fabrication Bench
    # Teal heavy industrial engine lathe centered inside bay
    b.box((6.20, 0.62, -1.80), (2.40, 1.16, 0.92), "machine_teal", solid=True)
    b.box((5.35, 1.38, -1.80), (0.72, 0.64, 0.86), "machine_teal", solid=False)
    b.box((6.55, 1.28, -1.80), (1.65, 0.18, 0.28), "aluminum", solid=False)
    # Red rolling mechanics' tool chest & heavy steel fabrication workbench along east shop wall
    b.box((10.95, 0.68, 0.65), (0.76, 1.28, 1.35), "tool_red", solid=True)
    b.box((10.95, 0.88, -2.40), (0.96, 0.09, 3.60), "steel", solid=True)
    for lz in (-3.95, -2.40, -0.85):
        b.box((10.95, 0.45, lz), (0.82, 0.82, 0.10), "steel", solid=False)

    # ── Export & preview (hide solid-colonly before rendering previews) ──────────
    notes = (
        "1962 Mid-Century Modern Oxgate Technical College Hall: two-storey buff-brick academic "
        "wing with blue curtain wall & 9 vertical limestone brise-soleil fins, cantilevered "
        "concrete entrance canopy, front-west brick monument sign, walkable terrazzo Student "
        "Commons, and attached east sawtooth-skylight trades & machine-shop wing with open bay."
    )
    record = oc.export(b.name, [b.seen, b.solid], notes=notes)
    col_obj = bpy.data.objects.get("solid-colonly")
    if col_obj is not None:
        col_obj.hide_render = True
        col_obj.hide_viewport = True
    oc.preview(b.name, record["size_m"])


if __name__ == "__main__":
    build()
