"""Standing List Round 10: Oxgate Rail Interlocking Signal Tower (`oxgate_signal_tower`).

Design sheet: staging/gemini/design_oxgate_signal_tower.md
1904 two-storey brick-and-clapboard Midwest railroad interlocking switch tower for Oxgate's
flat diamond crossing and rail yards (`docs/towns/oxgate.md:66-68, 284, 288`):
  * Ground floor (x = -2.40..+3.20, z = -2.10..+2.50, y = 0.04..3.50 m): stepped concrete
    plinth, dark-red brick walls, limestone water table & lintels, open 1.10 x 2.20 m east
    doorway into walkable concrete relay/locking room (steel relay & battery cabinets,
    mechanical locking-bed frame, maintainer's workbench).
  * Upper floor (y = 3.50..6.75 m): depot-ochre clapboard skirt over forest-green belt
    course, iron window-washer's catwalk ledge on +Z and -X, blank framed junction boards
    (`sign_panel`) on +Z and -X, and 360-deg railway-green panoramic observation windows with
    glazed upper transoms and open lower viewing casements revealing the walkable oak-floored
    cab inside (12-lever color-coded Armstrong interlocking frame, suspended blank track-diagram
    `sign_panel`, and wooden dispatch desk with lamp).
  * Steep bracketed overhanging hipped Welsh-slate roof (y = 6.75..9.00 m) with metal ridge
    cresting, twin ball finials, and a rear-west red-brick stove chimney rising to y = 9.85 m.
  * Walkable rear open-tread dark-steel stair (z = -3.45..-2.25) with ramp collider, handrails
    and grounded posts ascending to the y = 3.54 m upper steel landing and open cab door.
  * West trackside mechanical rod-run pipe-carrier tray, concrete relay box, and an 11.40 m
    dual-blade upper-quadrant semaphore signal mast with rear ladder and service platform.
  * Origin on ground at middle (y = 0.00 m), +Z trackside front, -Z rear stair side.
  * Blank `sign_panel` geometry only (zero text). 2 parts: `oxgate_signal_tower` + `solid-colonly`.

Run with:  python3 art/build.py oxgate_signal_tower
Writes mods/base/models/oxgate_signal_tower.glb and art/data/oxgate_signal_tower_*.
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
    "brick": "#874033",
    "brick_dark": "#632d23",
    "concrete": "#9a9790",
    "limestone": "#c6c0b3",
    "ochre": "#c9a462",
    "ochre_trim": "#ab8748",
    "rail_green": "#234031",
    "slate": "#373d45",
    "steel": "#31363d",
    "mast_grey": "#b8bcc0",
    "glass": "#3e5868",
    "floor_oak": "#8d6844",
    "plaster": "#e3dccb",
    "wood_desk": "#61442c",
    "cabinet": "#465059",
    "lever_red": "#b5332a",
    "lever_blue": "#2b5d8c",
    "lever_yellow": "#d4a62a",
    "white": "#ebe9e2",
    "brass": "#c89f3d",
    "lamp": "#f8e8b0",
    "lens_green": "#2eb85c",
    "lens_red": "#d9362b",
    "sign_panel": "#efeae0",
}


class TowerBuild(Build):
    """Thin Build subclass resolving material role names from dict."""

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

    def slab(self, outline, y0, y1, material, solid=False, seen=True, top_y=None, bottom_y=None):
        super().slab(outline, y0, y1, self._m(material), solid=solid, seen=seen, top_y=top_y, bottom_y=bottom_y)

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


def _ground_window(b, axis, fixed, center, y0, y1, width, wall_thick, sign_out=1.0):
    ym = 0.5 * (y0 + y1)
    h = y1 - y0
    f = 0.07
    if axis == "x":
        b.box((center, y1 + 0.10, fixed + sign_out * 0.03), (width + 0.28, 0.18, wall_thick + 0.08), "limestone", solid=False)
        b.box((center, y0 - 0.06, fixed + sign_out * 0.05), (width + 0.20, 0.11, wall_thick + 0.12), "limestone", solid=False)
        b.box((center, ym, fixed), (width - 0.08, h - 0.08, 0.04), "glass", solid=False)
        for sx in (-1, 1):
            b.box((center + sx * (width * 0.5 - f * 0.5), ym, fixed), (f, h, wall_thick * 0.52), "rail_green", solid=False)
        for sy in (y0 + f * 0.5, y1 - f * 0.5):
            b.box((center, sy, fixed), (width, f, wall_thick * 0.52), "rail_green", solid=False)
        b.box((center, ym, fixed), (0.045, h - 0.10, 0.07), "rail_green", solid=False)
        b.box((center, ym, fixed), (width - 0.10, 0.045, 0.07), "rail_green", solid=False)
    else:
        b.box((fixed + sign_out * 0.03, y1 + 0.10, center), (wall_thick + 0.08, 0.18, width + 0.28), "limestone", solid=False)
        b.box((fixed + sign_out * 0.05, y0 - 0.06, center), (wall_thick + 0.12, 0.11, width + 0.20), "limestone", solid=False)
        b.box((fixed, ym, center), (0.04, h - 0.08, width - 0.08), "glass", solid=False)
        for sz in (-1, 1):
            b.box((fixed, ym, center + sz * (width * 0.5 - f * 0.5)), (wall_thick * 0.52, h, f), "rail_green", solid=False)
        for sy in (y0 + f * 0.5, y1 - f * 0.5):
            b.box((fixed, sy, center), (wall_thick * 0.52, f, width), "rail_green", solid=False)
        b.box((fixed, ym, center), (0.07, h - 0.10, 0.045), "rail_green", solid=False)
        b.box((fixed, ym, center), (0.07, 0.045, width - 0.10), "rail_green", solid=False)


def _cab_window_bay(b, axis, fixed, a0, a1, y0, y1, wall_thick, sign_out=1.0, panes=2, open_lower=True):
    """Upper cab panoramic window bay with railway-green frame, glazed transom & optional open viewing casement."""
    am = 0.5 * (a0 + a1)
    w = a1 - a0
    h = y1 - y0
    ym = 0.5 * (y0 + y1)
    transom_y = y1 - 0.58
    f = 0.08
    if axis == "x":
        # Projecting timber sill & head trim
        b.box((am, y0 - 0.04, fixed + sign_out * 0.05), (w + 0.16, 0.09, wall_thick + 0.12), "rail_green", solid=False)
        b.box((am, y1 + 0.04, fixed + sign_out * 0.03), (w + 0.16, 0.09, wall_thick + 0.08), "rail_green", solid=False)
        # Side jambs & horizontal transom bar
        for sa in (a0 + f * 0.5, a1 - f * 0.5):
            b.box((sa, ym, fixed), (f, h, wall_thick * 0.72), "rail_green", solid=False)
        b.box((am, transom_y, fixed), (w, 0.07, wall_thick * 0.65), "rail_green", solid=False)
        # Vertical mullions
        for k in range(1, panes):
            mx = a0 + k * (w / panes)
            b.box((mx, ym, fixed), (0.06, h, wall_thick * 0.58), "rail_green", solid=False)
        # Glazed upper transom sash
        b.box((am, 0.5 * (transom_y + y1), fixed), (w - 0.10, y1 - transom_y - 0.06, 0.04), "glass", solid=False)
        if not open_lower:
            b.box((am, 0.5 * (y0 + transom_y), fixed), (w - 0.10, transom_y - y0 - 0.06, 0.04), "glass", solid=False)
    else:
        b.box((fixed + sign_out * 0.05, y0 - 0.04, am), (wall_thick + 0.12, 0.09, w + 0.16), "rail_green", solid=False)
        b.box((fixed + sign_out * 0.03, y1 + 0.04, am), (wall_thick + 0.08, 0.09, w + 0.16), "rail_green", solid=False)
        for sa in (a0 + f * 0.5, a1 - f * 0.5):
            b.box((fixed, ym, sa), (wall_thick * 0.72, h, f), "rail_green", solid=False)
        b.box((fixed, transom_y, am), (wall_thick * 0.65, 0.07, w), "rail_green", solid=False)
        for k in range(1, panes):
            mz = a0 + k * (w / panes)
            b.box((fixed, ym, mz), (wall_thick * 0.58, h, 0.06), "rail_green", solid=False)
        b.box((fixed, 0.5 * (transom_y + y1), am), (0.04, y1 - transom_y - 0.06, w - 0.10), "glass", solid=False)
        if not open_lower:
            b.box((fixed, 0.5 * (y0 + transom_y), am), (0.04, transom_y - y0 - 0.06, w - 0.10), "glass", solid=False)


def _steel_stair(b, x0, x1, zc, y0, y1, width=1.12, steps=15):
    """Walkable open-tread exterior steel stair rising along +X with continuous ramp collider."""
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
        material="steel",
        solid=True,
        seen=False,
        bottom_y=[max(0.0, y_left - 0.16), max(0.0, y_right - 0.16), max(0.0, y_right - 0.16), max(0.0, y_left - 0.16)],
        top_y=[y_left, y_right, y_right, y_left],
    )
    # Twin C-channel steel stringers
    for sz in (-width * 0.5 - 0.04, width * 0.5 + 0.04):
        b.beam((x0, y0 - 0.06, zc + sz), (x1, y1 - 0.06, zc + sz), 0.07, 0.22, "steel", solid=False)
    # Individual steel treads
    step_dx = dx / steps
    step_dy = dy / steps
    for i in range(steps):
        tx = x0 + (i + 0.5) * step_dx
        ty = y0 + (i + 0.85) * step_dy
        b.box((tx, ty, zc), (abs(step_dx) + 0.03, 0.045, width), "steel", solid=False)
    # Tubular steel handrails & stanchions
    for sz in (-width * 0.5 - 0.04, width * 0.5 + 0.04):
        b.beam((x0, y0 + 0.96, zc + sz), (x1, y1 + 0.96, zc + sz), 0.05, 0.05, "steel", solid=False)
        b.beam((x0, y0 + 0.50, zc + sz), (x1, y1 + 0.50, zc + sz), 0.04, 0.04, "steel", solid=False)
        for k in range(5):
            t = k / 4.0
            px = x0 + t * dx
            py = y0 + t * dy
            b.box((px, py + 0.50, zc + sz), (0.055, 1.00, 0.055), "steel", solid=False)
    # Mid-span grounded steel support bent
    px = x0 + 0.52 * dx
    py = y0 + 0.52 * dy - 0.08
    for sz in (-width * 0.5 - 0.04, width * 0.5 + 0.04):
        b.box((px, py * 0.5, zc + sz), (0.12, py, 0.12), "steel", solid=True)
    b.box((px, py - 0.08, zc), (0.12, 0.12, width + 0.18), "steel", solid=False)


def _semaphore_mast(b, mx, mz):
    """11.40 m dual-blade upper-quadrant railroad semaphore signal mast on stepped pedestal."""
    # Stepped concrete pedestal (y = 0.00..0.72 m)
    b.box((mx, 0.20, mz), (1.10, 0.40, 1.10), "concrete", solid=True)
    b.box((mx, 0.56, mz), (0.76, 0.32, 0.76), "concrete", solid=True)
    # Steel base collar & bolted flange
    b.box((mx, 0.78, mz), (0.46, 0.12, 0.46), "steel", solid=False)
    # Tapered painted-steel signal mast (y = 0.80..11.15 m)
    b.prism((mx, -mz, 0.80, 0.28, 0.28), (mx, -mz, 11.15, 0.15, 0.15), "mast_grey", solid=True)
    # Brass pinnacle finial at top (y = 11.15..11.40 m)
    b.box((mx, 11.24, mz), (0.20, 0.14, 0.20), "steel", solid=False)
    b.box((mx, 11.36, mz), (0.12, 0.12, 0.12), "brass", solid=False)

    # Rear (-Z) iron maintenance ladder from y = 0.40 to 9.45 m
    lz = mz - 0.26
    for sx in (-0.18, 0.18):
        b.box((mx + sx, 4.92, lz), (0.04, 9.04, 0.04), "steel", solid=False)
    for i in range(26):
        ry = 0.65 + i * 0.34
        b.box((mx, ry, lz), (0.36, 0.035, 0.035), "steel", solid=False)
    for by in (2.2, 4.8, 7.4, 9.2):
        b.box((mx, by, mz - 0.15), (0.36, 0.05, 0.24), "steel", solid=False)

    # Maintenance service platform at y = 7.35 m wrapping rear & west of mast
    b.box((mx, 7.35, mz - 0.22), (0.98, 0.06, 0.88), "steel", solid=False)
    for ry in (7.82, 8.26):
        b.box((mx, ry, mz - 0.64), (0.98, 0.04, 0.04), "steel", solid=False)
        b.box((mx - 0.47, ry, mz - 0.22), (0.04, 0.04, 0.86), "steel", solid=False)
        b.box((mx + 0.47, ry, mz - 0.22), (0.04, 0.04, 0.86), "steel", solid=False)
    for px, pz in ((mx - 0.47, mz - 0.64), (mx + 0.47, mz - 0.64), (mx - 0.47, mz + 0.18), (mx + 0.47, mz + 0.18)):
        b.box((px, 7.82, pz), (0.045, 0.92, 0.045), "steel", solid=False)

    # Signal lamp housings + spectacle castings + blades
    # 1) Upper Home Semaphore Blade (y = 9.95 m, angled 45 deg upper-quadrant clear/approach toward -X)
    uy = 9.95
    b.box((mx, uy, mz + 0.16), (0.36, 0.38, 0.18), "steel", solid=False)
    # Spectacle frame & glowing green/red lenses
    b.box((mx + 0.26, uy + 0.12, mz + 0.22), (0.28, 0.56, 0.06), "steel", solid=False)
    b.box((mx + 0.26, uy + 0.24, mz + 0.25), (0.14, 0.14, 0.05), "lens_green", solid=False)
    b.box((mx + 0.26, uy - 0.02, mz + 0.25), (0.14, 0.14, 0.05), "lens_red", solid=False)
    # Angled 45 deg upper-quadrant red blade extending toward -X and +Y
    blade_len = 1.55
    dx = -blade_len * math.cos(math.radians(40.0))
    dy = blade_len * math.sin(math.radians(40.0))
    b.beam((mx - 0.06, uy, mz + 0.22), (mx - 0.06 + dx, uy + dy, mz + 0.22), 0.05, 0.24, "lever_red", solid=False)
    # Crisp white vertical stripe near tip of upper blade
    s0 = 0.66
    s1 = 0.78
    b.beam(
        (mx - 0.06 + dx * s0, uy + dy * s0, mz + 0.23),
        (mx - 0.06 + dx * s1, uy + dy * s1, mz + 0.23),
        0.06,
        0.245,
        "white",
        solid=False,
    )

    # 2) Lower Diverging Semaphore Blade (y = 8.45 m, horizontal STOP red blade extending toward -X)
    ly = 8.45
    b.box((mx, ly, mz + 0.16), (0.36, 0.38, 0.18), "steel", solid=False)
    b.box((mx + 0.26, ly - 0.02, mz + 0.22), (0.28, 0.52, 0.06), "steel", solid=False)
    b.box((mx + 0.26, ly + 0.12, mz + 0.25), (0.14, 0.14, 0.05), "lens_red", solid=False)
    b.box((mx + 0.26, ly - 0.12, mz + 0.25), (0.14, 0.14, 0.05), "lens_green", solid=False)
    b.box((mx - 0.80, ly, mz + 0.22), (1.46, 0.23, 0.05), "lever_red", solid=False)
    b.box((mx - 1.18, ly, mz + 0.23), (0.18, 0.235, 0.06), "white", solid=False)


def build():
    oc.reset()
    shiny = ("glass", "brass", "lamp", "lens_green", "lens_red", "steel")
    mats = {k: oc.mat(k, v, rough=0.30 if k in shiny else 0.90) for k, v in COLOURS.items()}
    for role, col, strength in (
        ("glass", (0.45, 0.60, 0.70, 1.0), 0.14),
        ("lamp", (1.00, 0.92, 0.68, 1.0), 1.80),
        ("lens_green", (0.20, 0.95, 0.42, 1.0), 1.65),
        ("lens_red", (0.98, 0.22, 0.18, 1.0), 1.65),
    ):
        bsdf = mats[role].node_tree.nodes.get("Principled BSDF")
        for inp in ("Emission Color", "Emission"):
            if inp in bsdf.inputs:
                bsdf.inputs[inp].default_value = col
                break
        if "Emission Strength" in bsdf.inputs:
            bsdf.inputs["Emission Strength"].default_value = strength

    b = TowerBuild("oxgate_signal_tower", mats)

    FLOOR_Y = 0.04
    FLOOR2_Y = 3.54
    EAVE_Y = 6.75
    WT = 0.34
    UT = 0.24

    # Tower bounds: 5.60 m wide x 4.60 m deep, slightly shifted +X/+Z to balance west mast & rear stair
    TX0, TX1 = -2.40, 3.20
    TZ0, TZ1 = -2.10, 2.50
    TCX = 0.5 * (TX0 + TX1)  # +0.40
    TCZ = 0.5 * (TZ0 + TZ1)  # +0.20
    TW = TX1 - TX0           #  5.60
    TD = TZ1 - TZ0           #  4.60

    # ── 1. Concrete Foundation Pads & Aprons ──────────────────────────────────────
    b.box((TCX, 0.02, TCZ), (TW + 0.60, 0.04, TD + 0.60), "concrete", solid=True)
    # Rear stair concrete walkway pad
    b.box((-0.10, 0.02, -2.85), (5.80, 0.04, 1.60), "concrete", solid=True)
    # East ground-door stoop pad
    b.box((TX1 + 0.50, 0.02, 0.55), (1.00, 0.04, 1.80), "concrete", solid=True)

    # ── 2. Ground Floor: Brick Relay & Locking Room (y = 0.04..3.50 m) ────────────
    # Stepped concrete plinth band around perimeter (cut at east doorway)
    b.box((TCX, 0.24, TZ1 + 0.02), (TW + 0.14, 0.40, 0.10), "concrete", solid=False)
    b.box((TCX, 0.24, TZ0 - 0.02), (TW + 0.14, 0.40, 0.10), "concrete", solid=False)
    b.box((TX0 - 0.02, 0.24, TCZ), (0.10, 0.40, TD + 0.14), "concrete", solid=False)
    b.box((TCX, 0.48, TZ1 + 0.04), (TW + 0.18, 0.10, 0.12), "limestone", solid=False)
    b.box((TCX, 0.48, TZ0 - 0.04), (TW + 0.18, 0.10, 0.12), "limestone", solid=False)
    b.box((TX0 - 0.04, 0.48, TCZ), (0.12, 0.10, TD + 0.18), "limestone", solid=False)

    # Front (+Z) brick wall with two glazed industrial sash windows
    _wall_with_openings(
        b, "x", TZ1 - WT * 0.5, TX0, TX1, FLOOR_Y, FLOOR2_Y, WT, "brick",
        openings=[(-1.45, -0.25, 1.15, 2.55), (1.05, 2.25, 1.15, 2.55)],
    )
    # Rear (-Z) brick wall with one small service window west of landing
    _wall_with_openings(
        b, "x", TZ0 + WT * 0.5, TX0, TX1, FLOOR_Y, FLOOR2_Y, WT, "brick",
        openings=[(-1.40, -0.30, 1.45, 2.55)],
    )
    # West (-X) brick wall with centered trackside window
    _wall_with_openings(
        b, "z", TX0 + WT * 0.5, TZ0, TZ1, FLOOR_Y, FLOOR2_Y, WT, "brick",
        openings=[(-0.40, 0.80, 1.15, 2.55)],
    )
    # East (+X) brick wall with open 1.10 x 2.20 m ground doorway (z = 0.00..1.10)
    _wall_with_openings(
        b, "z", TX1 - WT * 0.5, TZ0, TZ1, FLOOR_Y, FLOOR2_Y, WT, "brick",
        openings=[(0.00, 1.10, FLOOR_Y, 2.24)],
    )

    # Ground windows
    _ground_window(b, "x", TZ1 - WT * 0.5, -0.85, 1.15, 2.55, 1.20, WT, sign_out=1.0)
    _ground_window(b, "x", TZ1 - WT * 0.5, 1.65, 1.15, 2.55, 1.20, WT, sign_out=1.0)
    _ground_window(b, "x", TZ0 + WT * 0.5, -0.85, 1.45, 2.55, 1.10, WT, sign_out=-1.0)
    _ground_window(b, "z", TX0 + WT * 0.5, 0.20, 1.15, 2.55, 1.20, WT, sign_out=-1.0)

    # East ground doorway trim, stone lintel, and open railway-green wood door pinned inward
    b.box((TX1 + 0.02, 2.34, 0.55), (WT + 0.08, 0.18, 1.42), "limestone", solid=False)
    for dz in (0.00, 1.10):
        b.box((TX1 - 0.14, 1.14, dz), (0.28, 2.20, 0.08), "rail_green", solid=False)
    b.box((TX1 - 0.62, 1.12, 1.18), (0.96, 2.16, 0.06), "rail_green", solid=False)
    b.box((TX1 - 0.62, 1.56, 1.18), (0.62, 0.78, 0.07), "glass", solid=False)

    # Walkable Ground Floor Interior: Relay cabinets, locking bed & workbench
    # Steel interlocking relay & battery cabinets along west interior wall
    for rz in (-1.35, -0.45, 0.45, 1.35):
        b.box((TX0 + 0.68, 1.14, rz), (0.56, 2.16, 0.78), "cabinet", solid=True)
        b.box((TX0 + 0.98, 1.45, rz), (0.04, 0.64, 0.56), "glass", solid=False)
    # Mechanical interlocking bed & vertical linkage rods rising into upper cab ceiling
    b.box((0.40, 2.55, 1.35), (3.80, 0.24, 0.42), "steel", solid=False)
    for i in range(10):
        lx = -1.35 + i * 0.39
        b.box((lx, 2.98, 1.35), (0.04, 1.05, 0.04), "steel", solid=False)
    # Maintainer's timber workbench along north (+Z) interior wall
    b.box((0.80, 0.86, 1.82), (2.40, 0.07, 0.70), "wood_desk", solid=True)
    for lx in (-0.30, 1.90):
        for lz in (1.52, 2.12):
            b.box((lx, 0.45, lz), (0.08, 0.82, 0.08), "steel", solid=False)
    b.box((0.35, 0.99, 1.82), (0.14, 0.20, 0.14), "brass", solid=False)
    b.box((1.35, 0.96, 1.82), (0.42, 0.14, 0.26), "lever_red", solid=False)

    # ── 3. Upper Floor Deck & Belt Course (y = 3.40..3.58 m) ──────────────────────
    b.box((TCX, 3.46, TCZ), (TW + 0.22, 0.18, TD + 0.22), "rail_green", solid=True)
    # Interior walkable oak floor of upper cab (top y = 3.54 m)
    b.box((TCX, 3.50, TCZ), (TW - 0.16, 0.08, TD - 0.16), "floor_oak", solid=True)

    # ── 4. Upper Floor: Ochre Clapboard Signalman's Cab (y = 3.54..6.75 m) ────────
    # Slight architectural flare / overhang of upper cab walls (width TW + 0.12, depth TD + 0.12)
    UX0, UX1 = TX0 - 0.06, TX1 + 0.06
    UZ0, UZ1 = TZ0 - 0.06, TZ1 + 0.06
    UW = UX1 - UX0  # 5.72
    UD = UZ1 - UZ0  # 4.72
    SILL_Y = 4.55
    HEAD_Y = 6.32

    # Front (+Z) upper wall: panoramic window opening across almost full width (x = -1.96..+2.76)
    _wall_with_openings(
        b, "x", UZ1 - UT * 0.5, UX0, UX1, FLOOR2_Y, EAVE_Y, UT, "ochre",
        openings=[(-1.96, 2.76, SILL_Y, HEAD_Y)],
    )
    # West (-X) upper wall: wide panoramic observation bay (z = -1.66..+2.06)
    _wall_with_openings(
        b, "z", UX0 + UT * 0.5, UZ0, UZ1, FLOOR2_Y, EAVE_Y, UT, "ochre",
        openings=[(-1.66, 2.06, SILL_Y, HEAD_Y)],
    )
    # East (+X) upper wall: wide panoramic observation bay (z = -1.66..+2.06)
    _wall_with_openings(
        b, "z", UX1 - UT * 0.5, UZ0, UZ1, FLOOR2_Y, EAVE_Y, UT, "ochre",
        openings=[(-1.66, 2.06, SILL_Y, HEAD_Y)],
    )
    # Rear (-Z) upper wall: observation bay west (-1.96..+1.30) + open upper cab door east (+1.85..+2.90, y = 3.54..5.70)
    _wall_with_openings(
        b, "x", UZ0 + UT * 0.5, UX0, UX1, FLOOR2_Y, EAVE_Y, UT, "ochre",
        openings=[
            (-1.96, 1.30, SILL_Y, HEAD_Y),
            (1.85, 2.90, FLOOR2_Y, 5.72),
        ],
    )

    # Railway-green corner trim boards & horizontal clapboard shadow ribs on lower skirt
    for cx in (UX0 + 0.04, UX1 - 0.04):
        for cz in (UZ0 + 0.04, UZ1 - 0.04):
            b.box((cx, 0.5 * (FLOOR2_Y + EAVE_Y), cz), (0.14, EAVE_Y - FLOOR2_Y, 0.14), "rail_green", solid=False)
    for ry in (3.78, 4.02, 4.26):
        b.box((TCX, ry, UZ1 + 0.02), (UW + 0.04, 0.04, 0.04), "ochre_trim", solid=False)
        b.box((UX0 - 0.02, ry, TCZ), (0.04, 0.04, UD + 0.04), "ochre_trim", solid=False)
        b.box((UX1 + 0.02, ry, TCZ), (0.04, 0.04, UD + 0.04), "ochre_trim", solid=False)

    # 360-deg panoramic railway-green observation windows (open lower casements on +Z, -X, +X so levers shine through!)
    _cab_window_bay(b, "x", UZ1 - UT * 0.5, -1.96, 2.76, SILL_Y, HEAD_Y, UT, sign_out=1.0, panes=4, open_lower=True)
    _cab_window_bay(b, "z", UX0 + UT * 0.5, -1.66, 2.06, SILL_Y, HEAD_Y, UT, sign_out=-1.0, panes=3, open_lower=True)
    _cab_window_bay(b, "z", UX1 - UT * 0.5, -1.66, 2.06, SILL_Y, HEAD_Y, UT, sign_out=1.0, panes=3, open_lower=True)
    _cab_window_bay(b, "x", UZ0 + UT * 0.5, -1.96, 1.30, SILL_Y, HEAD_Y, UT, sign_out=-1.0, panes=3, open_lower=False)

    # Upper cab door frame & open glazed railway-green wood door swung inside against east wall
    for dx in (1.85, 2.90):
        b.box((dx, 4.63, UZ0 + 0.12), (0.08, 2.18, 0.24), "rail_green", solid=False)
    b.box((2.375, 5.76, UZ0 + 0.12), (1.16, 0.09, 0.26), "rail_green", solid=False)
    # Transom glass above upper door
    b.box((2.375, 6.06, UZ0 + 0.12), (0.98, 0.44, 0.04), "glass", solid=False)
    # Open door leaf swung inward along east interior wall
    b.box((UX1 - 0.28, 4.62, UZ0 + 0.72), (0.06, 2.12, 0.94), "rail_green", solid=False)
    b.box((UX1 - 0.28, 5.06, UZ0 + 0.72), (0.07, 0.80, 0.62), "glass", solid=False)

    # Blank Trackside Junction Name Boards (sign_panel 1 on +Z, sign_panel 2 on -X)
    b.box((TCX, 3.96, UZ1 + 0.05), (2.52, 0.48, 0.06), "rail_green", solid=False)
    b.box((TCX, 3.96, UZ1 + 0.09), (2.40, 0.40, 0.04), "sign_panel", solid=False)
    b.box((UX0 - 0.05, 3.96, TCZ), (0.06, 0.48, 1.92), "rail_green", solid=False)
    b.box((UX0 - 0.09, 3.96, TCZ), (0.04, 0.40, 1.80), "sign_panel", solid=False)

    # Exterior iron window-washer's catwalk ledge on +Z and -X right below upper windows (y = 4.44 m)
    CAT_Y = 4.44
    # +Z catwalk grate & brackets (spaced cleanly outside the front sign_panel x = -0.86..+1.66)
    b.box((TCX - 0.20, CAT_Y, UZ1 + 0.24), (UW + 0.46, 0.06, 0.44), "steel", solid=False)
    # -X catwalk grate wrapping around front-west corner
    b.box((UX0 - 0.24, CAT_Y, TCZ + 0.20), (0.44, 0.06, UD + 0.46), "steel", solid=False)
    for bx in (-2.25, -1.05, 1.85, 2.95):
        b.beam((bx, CAT_Y - 0.40, UZ1), (bx, CAT_Y - 0.02, UZ1 + 0.40), 0.05, 0.05, "steel", solid=False)
    for bz in (-1.85, -0.95, 1.35, 2.25):
        b.beam((UX0, CAT_Y - 0.40, bz), (UX0 - 0.40, CAT_Y - 0.02, bz), 0.05, 0.05, "steel", solid=False)

    # ── 5. Walkable Upper Cab Interior: 12-Lever Armstrong Frame & Dispatch Desk ─
    # Steel quadrant rack running along front (+Z) observation bay (x = -1.65..+2.35, z = +1.35)
    b.box((0.35, 3.98, 1.35), (4.10, 0.88, 0.44), "steel", solid=True)
    b.box((0.35, 4.46, 1.35), (4.18, 0.08, 0.52), "limestone", solid=False)
    # 12 color-coded mechanical Armstrong switch/signal levers rising tall into the window zone!
    lever_roles = [
        "lever_red", "lever_red", "lever_yellow", "steel", "steel", "lever_blue",
        "lever_blue", "steel", "steel", "lever_yellow", "lever_red", "lever_red",
    ]
    for idx, role in enumerate(lever_roles):
        lx = -1.48 + idx * 0.33
        # Alternate pulled/normal lever angles so the frame reads authentically alive!
        pulled = idx in (1, 4, 6, 9, 10)
        z_top = 1.62 if pulled else 1.08
        b.beam((lx, 4.35, 1.35), (lx, 5.58, z_top), 0.045, 0.045, role, solid=False)
        # Polished brass grip handle at top of lever
        b.box((lx, 5.62, z_top), (0.055, 0.14, 0.07), "brass", solid=False)

    # Suspended blank overhead track-diagram board (`sign_panel` 3) above the lever frame
    b.box((0.35, 5.95, 1.35), (2.30, 0.72, 0.10), "steel", solid=False)
    b.box((0.35, 5.95, 1.29), (2.20, 0.64, 0.04), "sign_panel", solid=False)
    for sx in (-0.65, 1.35):
        b.box((sx, 6.45, 1.35), (0.05, 0.48, 0.05), "steel", solid=False)

    # Warm overhead industrial shade lamps inside cab ceiling
    for lx in (-0.70, 1.50):
        b.box((lx, 6.52, 0.25), (0.36, 0.10, 0.36), "rail_green", solid=False)
        b.box((lx, 6.44, 0.25), (0.20, 0.10, 0.20), "lamp", solid=False)

    # Wooden operator's telegraph/dispatch desk & swivel chair near rear-west window
    b.box((-1.30, 4.32, -0.95), (1.35, 0.07, 0.75), "wood_desk", solid=True)
    for lx in (-1.88, -0.72):
        for lz in (-1.26, -0.64):
            b.box((lx, 3.92, lz), (0.08, 0.76, 0.08), "wood_desk", solid=False)
    # Brass telegraph key & glowing desk lamp
    b.box((-1.05, 4.40, -0.92), (0.24, 0.08, 0.16), "brass", solid=False)
    b.box((-1.62, 4.54, -1.08), (0.14, 0.36, 0.14), "brass", solid=False)
    b.box((-1.62, 4.74, -1.08), (0.24, 0.10, 0.24), "lamp", solid=False)
    # Operator chair
    b.box((-1.30, 4.02, -0.22), (0.44, 0.06, 0.44), "wood_desk", solid=False)
    b.box((-1.30, 3.78, -0.22), (0.10, 0.46, 0.10), "steel", solid=False)
    b.box((-1.30, 4.28, -0.02), (0.42, 0.48, 0.06), "wood_desk", solid=False)

    # ── 6. Deep Overhanging Bracketed Hipped Welsh-Slate Roof (y = 6.75..9.00 m) ──
    # Interior ceiling slab + wide overhanging soffit box (7.00 x 6.00 m)
    ROOF_W, ROOF_D = UW + 1.28, UD + 1.28  # 7.00 x 6.00 m
    b.box((TCX, EAVE_Y + 0.06, TCZ), (ROOF_W, 0.14, ROOF_D), "rail_green", solid=True)
    # Decorative timber eaves brackets supporting the 0.64 m overhang on all 4 sides
    for bx in (-2.20, -0.90, 0.40, 1.70, 3.00):
        b.beam((bx, EAVE_Y - 0.56, UZ1), (bx, EAVE_Y, UZ1 + 0.54), 0.09, 0.11, "rail_green", solid=False)
        b.beam((bx, EAVE_Y - 0.56, UZ0), (bx, EAVE_Y, UZ0 - 0.54), 0.09, 0.11, "rail_green", solid=False)
    for bz in (-1.80, -0.45, 0.85, 2.20):
        b.beam((UX0, EAVE_Y - 0.56, bz), (UX0 - 0.54, EAVE_Y, bz), 0.09, 0.11, "rail_green", solid=False)
        b.beam((UX1, EAVE_Y - 0.56, bz), (UX1 + 0.54, EAVE_Y, bz), 0.09, 0.11, "rail_green", solid=False)

    # Smooth hipped Welsh-slate roof pyramid (prism tapering from 7.12 x 6.12 m at y=6.82 to 1.40 x 0.28 m ridge at y=9.02)
    b.prism((TCX, -TCZ, EAVE_Y + 0.07, ROOF_W + 0.12, ROOF_D + 0.12), (TCX, -TCZ, 9.02, 1.40, 0.28), "slate", solid=True)
    # Ornamental metal ridge cresting & twin cast-iron ball finials
    b.box((TCX, 9.10, TCZ), (1.56, 0.16, 0.14), "steel", solid=False)
    for fx in (TCX - 0.72, TCX + 0.72):
        b.box((fx, 9.34, TCZ), (0.06, 0.42, 0.06), "steel", solid=False)
        b.box((fx, 9.56, TCZ), (0.14, 0.14, 0.14), "brass", solid=False)

    # Red-brick potbelly-stove chimney rising cleanly out of rear-west hip slope (y = 7.20..9.85 m)
    b.box((-1.15, 8.55, -0.95), (0.72, 2.50, 0.72), "brick", solid=True)
    b.box((-1.15, 9.84, -0.95), (0.84, 0.12, 0.84), "limestone", solid=False)
    b.box((-1.15, 9.96, -0.95), (0.42, 0.16, 0.42), "brick_dark", solid=False)

    # ── 7. Walkable Rear Open-Tread Steel Stair & Upper Landing (z = -3.50..-2.10) ─
    _steel_stair(b, x0=-2.35, x1=1.70, zc=-2.85, y0=FLOOR_Y, y1=FLOOR2_Y, width=1.12, steps=15)

    # Upper steel-grating landing deck (x = +1.68..+3.22, z = -3.48..-2.10, y = 3.54 m)
    b.box((2.45, FLOOR2_Y - 0.06, -2.79), (1.56, 0.12, 1.38), "steel", solid=True)
    # Grounded corner steel columns under upper landing (down to y = 0.00 m)
    for px in (1.74, 3.16):
        b.box((px, 1.74, -3.42), (0.14, 3.48, 0.14), "steel", solid=True)
    b.beam((1.74, 0.25, -3.42), (3.16, 3.35, -3.42), 0.07, 0.07, "steel", solid=False)
    b.beam((3.16, 0.25, -3.42), (1.74, 3.35, -3.42), 0.07, 0.07, "steel", solid=False)
    b.beam((3.16, 0.25, -3.42), (3.16, 3.35, -2.18), 0.07, 0.07, "steel", solid=False)
    # Upper landing safety rails (south edge + east edge; west arrival & north doorway open!)
    for ry in (FLOOR2_Y + 0.50, FLOOR2_Y + 0.96):
        b.box((2.45, ry, -3.45), (1.50, 0.05, 0.05), "steel", solid=False)
        b.box((3.20, ry, -2.79), (0.05, 0.05, 1.34), "steel", solid=False)
    for px, pz in ((1.74, -3.45), (2.45, -3.45), (3.20, -3.45), (3.20, -2.79), (3.20, -2.16)):
        b.box((px, FLOOR2_Y + 0.50, pz), (0.06, 1.02, 0.06), "steel", solid=False)

    # ── 8. West Trackside Rod-Run Pipe-Carrier Tray, Relay Box & Semaphore Mast ───
    # Concrete pipe-carrier lead-out tray & 4 parallel steel switch rods emerging from tower front-west base
    b.box((-3.35, 0.09, 2.55), (2.30, 0.18, 0.72), "concrete", solid=True)
    for rz in (2.34, 2.48, 2.62, 2.76):
        b.box((-3.35, 0.22, rz), (2.48, 0.045, 0.045), "steel", solid=False)
    for rx in (-4.15, -3.35, -2.55):
        b.box((rx, 0.19, 2.55), (0.08, 0.08, 0.64), "steel", solid=False)

    # Concrete trackside signal relay / battery case beside the semaphore mast
    b.box((-4.20, 0.84, -0.75), (0.86, 1.68, 0.68), "concrete", solid=True)
    b.box((-4.20, 1.72, -0.75), (0.94, 0.10, 0.76), "limestone", solid=False)
    b.box((-4.20, 0.86, -0.40), (0.64, 1.24, 0.05), "steel", solid=False)

    # Towering 11.40 m Dual-Blade Upper-Quadrant Semaphore Signal Mast (clear of hip roof eave)
    _semaphore_mast(b, -4.35, 1.05)

    # ── Export & preview (hide solid-colonly before rendering previews) ──────────
    notes = (
        "1904 two-storey brick-and-ochre-clapboard Midwest railroad interlocking switch tower "
        "with walkable relay room, exterior steel stair, panoramic upper cab with 12 Armstrong "
        "levers, hipped Welsh-slate roof, and 11.40 m dual-blade semaphore signal mast."
    )
    record = oc.export(b.name, [b.seen, b.solid], notes=notes)
    col_obj = bpy.data.objects.get("solid-colonly")
    if col_obj is not None:
        col_obj.hide_render = True
        col_obj.hide_viewport = True
    oc.preview(b.name, record["size_m"])


if __name__ == "__main__":
    build()
