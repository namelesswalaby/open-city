"""Standing List Round 13: Damhead Foothills Country Club (`damhead_country_club`).

Design sheet: staging/gemini/design_damhead_country_club.md
Georgian-Revival red-brick and Indiana-limestone golf clubhouse for Damhead's Foothills
course below the dam (`docs/towns/damhead.md:34, 110`):
  * 19.2 x 9.0 m two-storey Georgian red-brick clubhouse (x = -9.6..+9.6, z = -4.5..+4.5):
    limestone plinth, alternating limestone quoins, proud white Georgian sash windows with
    hunter-green louvered shutters, white dentil cornice, smooth hipped dark-slate roof,
    twin end brick chimneys, and a centered octagonal white Georgian Clock Cupola with
    verdigris-copper spire cap & gilded finial (y = 11.45 m).
  * Front (+Z) four-column classical white porte-cochere portico with triangular pediment &
    blank frieze signboard (`sign_panel`), manicured boxwood hedges, brass carriage lamps,
    and a front-west brick-and-limestone monument entry sign (`sign_panel`).
  * Walkable Trophy Foyer & Pro-Shop Lobby (`FLOOR_Y = 0.04 m`) via open 2.00 x 2.55 m
    walk-through double doors on both +Z and -Z: dark-oak floor, mahogany pro-shop counter,
    glass-and-brass golf trophy vitrine, leather club armchairs, and blank leaderboard.
  * Rear (-Z) 18th-green flagged limestone dining terrace with covered veranda loggia and
    three hunter-green octagonal patio umbrellas over wrought-iron cafe tables & chairs.
  * East (+X) covered white-columned golf-cart staging portico holding two parked cream-and-
    forest-green electric golf carts with roofs, windshields, and golf-bag racks.
  * Origin on ground at middle (y = 0.00 m), +Z member arrival front, -Z 18th-green terrace.
  * Blank `sign_panel` geometry only (zero text). 2 parts: `damhead_country_club` + `solid-colonly`.

Run with:  python3 art/build.py damhead_country_club
Writes mods/base/models/damhead_country_club.glb and art/data/damhead_country_club_*.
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
    "brick": "#8c3d32",
    "limestone": "#dfd8ca",
    "limestone_warm": "#c9c1b0",
    "flags": "#bcb6a8",
    "white": "#f2efe7",
    "hunter_green": "#1f4230",
    "hedge": "#345932",
    "slate": "#383e46",
    "copper": "#4e8676",
    "brass": "#cfa542",
    "mahogany": "#573222",
    "oak_floor": "#7a5838",
    "leather": "#693626",
    "cream_cart": "#ede7d6",
    "tyre": "#26292e",
    "iron": "#2c3138",
    "glass": "#3d5666",
    "lamp": "#faecb6",
    "clock_face": "#f7f3e8",
    "sign_panel": "#f2ede2",
}


class ClubBuild(Build):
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


def _georgian_window(b, axis, face_coord, center, y0, y1, width, sign_out=1.0, shutters=True):
    """Proud white-trimmed Georgian sash window with keystoned limestone lintel & hunter-green shutters."""
    ym = 0.5 * (y0 + y1)
    h = y1 - y0
    out = face_coord + sign_out * 0.04
    out_t = face_coord + sign_out * 0.07
    if axis == "x":
        b.box((center, y0 - 0.07, out_t), (width + 0.24, 0.12, 0.14), "limestone", solid=False)
        b.box((center, y1 + 0.10, out_t), (width + 0.30, 0.18, 0.14), "limestone", solid=False)
        b.box((center, y1 + 0.12, out_t + sign_out * 0.03), (0.24, 0.24, 0.08), "limestone_warm", solid=False)
        b.box((center, ym, out), (width, h, 0.05), "glass", solid=False)
        for sx in (-1, 1):
            b.box((center + sx * (width * 0.5 - 0.045), ym, out_t), (0.09, h, 0.06), "white", solid=False)
            if shutters:
                b.box((center + sx * (width * 0.5 + 0.24), ym, out + sign_out * 0.02), (0.42, h - 0.04, 0.06), "hunter_green", solid=False)
        for sy in (y0 + 0.045, y1 - 0.045, ym):
            b.box((center, sy, out_t), (width, 0.065, 0.06), "white", solid=False)
        b.box((center, ym, out_t), (0.055, h, 0.06), "white", solid=False)
    else:
        b.box((out_t, y0 - 0.07, center), (0.14, 0.12, width + 0.24), "limestone", solid=False)
        b.box((out_t, y1 + 0.10, center), (0.14, 0.18, width + 0.30), "limestone", solid=False)
        b.box((out_t + sign_out * 0.03, y1 + 0.12, center), (0.08, 0.24, 0.24), "limestone_warm", solid=False)
        b.box((out, ym, center), (0.05, h, width), "glass", solid=False)
        for sz in (-1, 1):
            b.box((out_t, ym, center + sz * (width * 0.5 - 0.045)), (0.06, h, 0.09), "white", solid=False)
            if shutters:
                b.box((out + sign_out * 0.02, ym, center + sz * (width * 0.5 + 0.24)), (0.06, h - 0.04, 0.42), "hunter_green", solid=False)
        for sy in (y0 + 0.045, y1 - 0.045, ym):
            b.box((out_t, sy, center), (0.06, 0.065, width), "white", solid=False)
        b.box((out_t, ym, center), (0.06, h, 0.055), "white", solid=False)


def _patio_umbrella_table(b, cx, cz):
    """Wrought-iron terrace cafe table with 4 chairs & hunter-green octagonal patio umbrella."""
    # Round table & central umbrella pole
    b.oct_frustum(0.62, 0.62, 0.72, 0.78, "white", solid=True, cx=cx, cz=cz)
    b.box((cx, 0.38, cz), (0.10, 0.70, 0.10), "iron", solid=True)
    b.box((cx, 0.07, cz), (0.56, 0.06, 0.56), "iron", solid=False)
    b.box((cx, 1.65, cz), (0.07, 1.85, 0.07), "oak_floor", solid=False)
    # Hunter-green octagonal patio umbrella canopy (y = 2.15..2.65 m)
    b.oct_frustum(1.38, 0.12, 2.18, 2.65, "hunter_green", solid=False, cx=cx, cz=cz)
    b.box((cx, 2.70, cz), (0.10, 0.12, 0.10), "brass", solid=False)
    # Four iron cafe chairs around table
    for dx, dz in ((-0.88, 0.0), (0.88, 0.0), (0.0, -0.88), (0.0, 0.88)):
        b.box((cx + dx, 0.45, cz + dz), (0.42, 0.05, 0.42), "iron", solid=False)
        b.box((cx + dx, 0.24, cz + dz), (0.36, 0.40, 0.36), "iron", solid=False)
        b.box((cx + dx * 1.20, 0.70, cz + dz * 1.20), (0.40 if dz else 0.05, 0.46, 0.05 if dz else 0.40), "iron", solid=False)


def _golf_cart(b, cx, cz):
    """Cream-and-hunter-green parked country club electric golf cart facing +Z."""
    # Four tyres
    for sx in (-0.54, 0.54):
        for sz in (-0.72, 0.72):
            b.box((cx + sx, 0.22, cz + sz), (0.16, 0.36, 0.36), "tyre", solid=False)
    # Lower chassis & cream hood/body
    b.box((cx, 0.42, cz), (1.06, 0.26, 2.10), "hunter_green", solid=True)
    b.box((cx, 0.68, cz + 0.62), (1.02, 0.34, 0.78), "cream_cart", solid=True)
    # Bench seat & backrest
    b.box((cx, 0.80, cz - 0.15), (0.98, 0.16, 0.56), "cream_cart", solid=False)
    b.box((cx, 1.12, cz - 0.38), (0.98, 0.34, 0.14), "cream_cart", solid=False)
    # Rear golf bag pair angled in the bag well!
    for sx, col in ((-0.22, "hunter_green"), (0.22, "leather")):
        b.box((cx + sx, 1.02, cz - 0.76), (0.28, 0.82, 0.28), col, solid=False)
        b.box((cx + sx, 1.48, cz - 0.76), (0.18, 0.16, 0.18), "brass", solid=False)
    # Four thin canopy struts, windshield & white sun canopy roof
    for sx in (-0.48, 0.48):
        b.box((cx + sx, 1.32, cz + 0.48), (0.05, 1.05, 0.05), "iron", solid=False)
        b.box((cx + sx, 1.32, cz - 0.82), (0.05, 1.05, 0.05), "iron", solid=False)
    b.box((cx, 1.34, cz + 0.48), (0.92, 0.64, 0.04), "glass", solid=False)
    b.box((cx, 1.86, cz - 0.15), (1.12, 0.08, 1.56), "white", solid=False)


def build():
    oc.reset()
    shiny = ("glass", "brass", "lamp", "copper")
    mats = {k: oc.mat(k, v, rough=0.28 if k in shiny else 0.90) for k, v in COLOURS.items()}
    for role, col, strength in (
        ("glass", (0.44, 0.60, 0.70, 1.0), 0.14),
        ("lamp", (1.00, 0.92, 0.66, 1.0), 1.90),
    ):
        bsdf = mats[role].node_tree.nodes.get("Principled BSDF")
        for inp in ("Emission Color", "Emission"):
            if inp in bsdf.inputs:
                bsdf.inputs[inp].default_value = col
                break
        if "Emission Strength" in bsdf.inputs:
            bsdf.inputs["Emission Strength"].default_value = strength

    b = ClubBuild("damhead_country_club", mats)

    FLOOR_Y = 0.04
    EAVE_Y = 7.10
    RIDGE_Y = 9.35
    WT = 0.40

    # Main Clubhouse Core: x = -9.60..+9.60 (19.2 m), z = -4.50..+4.50 (9.0 m)
    CX0, CX1 = -9.60, 9.60
    CZ0, CZ1 = -4.50, 4.50
    CW = CX1 - CX0  # 19.20
    CD = CZ1 - CZ0  #  9.00

    # ── 1. Flagged Limestone Arrival Pad, Rear 18th-Green Terrace & Oak Lobby Floor ─
    b.box((1.50, 0.02, 0.0), (25.2, 0.04, 17.2), "flags", solid=True)
    b.box((0.0, 0.035, 0.0), (CW - 0.70, 0.03, CD - 0.70), "oak_floor", solid=True)

    # ── 2. Georgian Red-Brick Two-Storey Clubhouse Walls (y = 0.04..7.10 m) ──────
    # Front (+Z) & Rear (-Z) walls: open 2.00 x 2.55 m walk-through double doors centered (-1.00..+1.00)
    _wall_with_openings(
        b, "x", CZ1 - WT * 0.5, CX0, CX1, FLOOR_Y, EAVE_Y, WT, "brick",
        openings=[(-1.00, 1.00, FLOOR_Y, 2.59)],
    )
    _wall_with_openings(
        b, "x", CZ0 + WT * 0.5, CX0, CX1, FLOOR_Y, EAVE_Y, WT, "brick",
        openings=[(-1.00, 1.00, FLOOR_Y, 2.59)],
    )
    b.box((CX0 + WT * 0.5, 0.5 * (FLOOR_Y + EAVE_Y), 0.0), (WT, EAVE_Y - FLOOR_Y, CD), "brick", solid=True)
    b.box((CX1 - WT * 0.5, 0.5 * (FLOOR_Y + EAVE_Y), 0.0), (WT, EAVE_Y - FLOOR_Y, CD), "brick", solid=True)

    # Limestone water-table plinth around perimeter (split cleanly around +/-Z centered doorways!)
    for sx in (-1, 1):
        b.box((sx * 5.30, 0.38, CZ1 + 0.02), (8.60, 0.68, 0.08), "limestone", solid=False)
        b.box((sx * 5.30, 0.38, CZ0 - 0.02), (8.60, 0.68, 0.08), "limestone", solid=False)
    b.box((CX0 - 0.02, 0.38, 0.0), (0.08, 0.68, CD + 0.08), "limestone", solid=False)
    b.box((CX1 + 0.02, 0.38, 0.0), (0.08, 0.68, CD + 0.08), "limestone", solid=False)

    # Alternating limestone corner quoins on all 4 corners (y = 0.72..6.95 m)
    for iy in range(13):
        qy = 0.96 + iy * 0.46
        lx = 0.48 if iy % 2 == 0 else 0.30
        lz = 0.30 if iy % 2 == 0 else 0.48
        for sx, cx in ((-1, CX0), (1, CX1)):
            for sz, cz in ((-1, CZ0), (1, CZ1)):
                b.box((cx - sx * (lx * 0.5 - 0.02), qy, cz - sz * (lz * 0.5 - 0.02)), (lx, 0.36, lz), "limestone", solid=False)

    # Proud Georgian sash windows with hunter-green shutters on +Z, -Z, and -X/+X elevations!
    for wx in (-7.40, -4.60, 4.60, 7.40):
        _georgian_window(b, "x", CZ1, wx, 1.05, 2.85, 1.25, sign_out=1.0, shutters=True)
        _georgian_window(b, "x", CZ0, wx, 1.05, 2.85, 1.25, sign_out=-1.0, shutters=True)
    for wx in (-7.40, -4.60, -1.80, 1.80, 4.60, 7.40):
        _georgian_window(b, "x", CZ1, wx, 4.15, 5.95, 1.25, sign_out=1.0, shutters=(abs(wx) > 2.5))
        _georgian_window(b, "x", CZ0, wx, 4.15, 5.95, 1.25, sign_out=-1.0, shutters=(abs(wx) > 2.5))
    for wz in (-2.20, 2.20):
        _georgian_window(b, "z", CX0, wz, 1.05, 2.85, 1.25, sign_out=-1.0, shutters=True)
        _georgian_window(b, "z", CX0, wz, 4.15, 5.95, 1.25, sign_out=-1.0, shutters=True)
        _georgian_window(b, "z", CX1, wz, 4.15, 5.95, 1.25, sign_out=1.0, shutters=True)

    # Classical white doorway surrounds, fanlight transoms & twin brass carriage lamps (+Z & -Z)
    for sz, fz in ((1.0, CZ1), (-1.0, CZ0)):
        b.box((0.0, 2.74, fz + sz * 0.04), (2.48, 0.24, WT + 0.10), "white", solid=False)
        for dx in (-1.06, 1.06):
            b.box((dx, 1.32, fz + sz * 0.04), (0.18, 2.56, WT + 0.08), "white", solid=False)
        # Pinned-open hunter-green double doors inside
        for sx in (-1, 1):
            b.box((sx * 1.12, 1.32, fz - sz * 0.68), (0.07, 2.50, 0.96), "hunter_green", solid=False)
            # Twin warm brass carriage lamps flanking entry
            b.box((sx * 1.65, 2.10, fz + sz * 0.14), (0.18, 0.34, 0.18), "lamp", solid=False)
            b.box((sx * 1.65, 2.30, fz + sz * 0.14), (0.24, 0.08, 0.24), "brass", solid=False)

    # ── 3. Hipped Dark-Slate Roof, Twin Brick Chimneys & Centered Georgian Clock Cupola ─
    b.box((0.0, EAVE_Y + 0.06, 0.0), (CW + 0.88, 0.28, CD + 0.88), "white", solid=True)
    # Smooth hipped dark-slate roof prism (y = 7.18..9.35 m)
    b.prism((0.0, 0.0, EAVE_Y + 0.12, CW + 0.96, CD + 0.96), (0.0, 0.0, RIDGE_Y, 10.60, 0.40), "slate", solid=True)
    # Twin symmetrical red-brick end chimneys with limestone caps (x = +/-8.60)
    for sx in (-1, 1):
        b.box((sx * 8.60, 8.65, 0.0), (1.06, 3.10, 1.48), "brick", solid=True)
        b.box((sx * 8.60, 10.25, 0.0), (1.22, 0.18, 1.64), "limestone", solid=False)
    # Centered Octagonal White Georgian Clock Cupola (y = 9.00..11.48 m)
    b.box((0.0, 9.45, 0.0), (2.24, 0.96, 2.24), "white", solid=True)
    # Four glowing clock faces on +Z, -Z, +X, -X of cupola base
    for sz in (-1, 1):
        b.box((0.0, 9.52, sz * 1.15), (0.92, 0.92, 0.05), "clock_face", solid=False)
        b.box((0.0, 9.52, sz * 1.18), (0.06, 0.34, 0.04), "iron", solid=False)
        b.box((0.14, 9.52, sz * 1.18), (0.28, 0.05, 0.04), "iron", solid=False)
    b.oct_frustum(1.06, 1.06, 9.90, 10.58, "lamp", solid=True)
    for k in range(8):
        phi = (2 * k + 1) * math.pi / 8.0
        b.box((1.12 * math.cos(phi), 10.24, -1.12 * math.sin(phi)), (0.14, 0.72, 0.14), "white", solid=False)
    b.oct_frustum(1.32, 0.14, 10.58, 11.18, "copper", solid=True)
    b.box((0.0, 11.34, 0.0), (0.07, 0.36, 0.07), "brass", solid=False)
    b.box((0.0, 11.32, 0.0), (0.22, 0.22, 0.22), "brass", solid=False)

    # ── 4. Front (+Z) Four-Column Porte-Cochere Portico, Hedges & Monument Sign ──
    PORT_Z = 7.85
    for px in (-3.60, -1.45, 1.45, 3.60):
        b.box((px, 0.34, PORT_Z), (0.64, 0.60, 0.64), "limestone", solid=True)
        b.oct_frustum(0.24, 0.21, 0.64, 6.20, "white", solid=True, cx=px, cz=PORT_Z)
        b.box((px, 6.32, PORT_Z), (0.58, 0.24, 0.58), "white", solid=False)
    # Portico entablature & triangular classical pediment
    b.box((0.0, 6.72, 6.25), (8.20, 0.72, 3.70), "white", solid=True)
    b.gable((0.0, 7.08, 6.25), (8.40, 3.76), 1.65, "slate", ridge="z", ends="white", solid=True)
    # Blank Frieze Signboard (`sign_panel` 1) centered cleanly on front portico entablature!
    b.box((0.0, 6.72, 8.13), (4.54, 0.58, 0.06), "hunter_green", solid=False)
    b.box((0.0, 6.72, 8.18), (4.40, 0.48, 0.04), "sign_panel", solid=False)

    # Manicured low boxwood hedges framing the front arrival lawn
    for sx in (-1, 1):
        b.box((sx * 6.80, 0.42, 5.45), (4.60, 0.76, 0.96), "hedge", solid=True)

    # Front-west Brick & Indiana-Limestone Country Club Monument Sign (`sign_panel` 2)
    MX, MZ = -7.65, 7.65
    b.box((MX, 0.62, MZ), (2.96, 1.16, 0.56), "brick", solid=True)
    b.box((MX, 1.24, MZ), (3.12, 0.14, 0.68), "limestone", solid=False)
    b.box((MX, 0.68, MZ + 0.30), (2.44, 0.74, 0.05), "sign_panel", solid=False)

    # ── 5. Rear (-Z) 18th-Green Covered Veranda Loggia & 3 Hunter-Green Umbrellas ─
    for px in (-9.20, -5.80, -2.40, 2.40, 5.80, 9.20):
        b.box((px, 0.28, -6.55), (0.44, 0.48, 0.44), "limestone", solid=True)
        b.box((px, 1.94, -6.55), (0.24, 2.86, 0.24), "white", solid=True)
    b.box((0.0, 3.48, -6.55), (19.00, 0.28, 0.28), "white", solid=True)
    b.slab(
        [(CX0 - 0.10, CZ0 + 0.10), (CX1 + 0.10, CZ0 + 0.10), (CX1 + 0.10, -6.82), (CX0 - 0.10, -6.82)],
        y0=3.44,
        y1=4.10,
        material="slate",
        solid=True,
        seen=True,
        bottom_y=[3.96, 3.96, 3.46, 3.46],
        top_y=[4.08, 4.08, 3.58, 3.58],
    )
    # Three hunter-green patio umbrellas & iron cafe tables along the sunlit 18th-green terrace edge!
    for ux in (-6.00, 0.0, 6.00):
        _patio_umbrella_table(b, ux, -7.25)

    # ── 6. East (+X) Covered Golf-Cart Staging Portico & Two Parked Golf Carts ───
    # White-columned flat-parapet cart shelter (x = +9.60..+13.10, z = -3.80..+3.80)
    for pz in (-3.60, 0.0, 3.60):
        b.box((12.95, 0.28, pz), (0.42, 0.48, 0.42), "limestone", solid=True)
        b.box((12.95, 1.88, pz), (0.24, 2.74, 0.24), "white", solid=True)
    b.box((11.35, 3.40, 0.0), (3.70, 0.34, 7.80), "white", solid=True)
    b.box((11.35, 3.66, 0.0), (3.56, 0.22, 7.66), "slate", solid=True)
    # Two parked cream-and-hunter-green electric golf carts ready for tee-off!
    _golf_cart(b, 11.40, 1.75)
    _golf_cart(b, 11.40, -1.75)

    # ── 7. Walkable Trophy Foyer & Pro-Shop Interior (FLOOR_Y = 0.04 m) ──────────
    # Mahogany Pro-Shop reception counter on east side
    b.box((5.60, 0.56, 0.0), (1.10, 1.04, 3.80), "mahogany", solid=True)
    b.box((5.60, 1.11, 0.0), (1.20, 0.08, 3.92), "limestone", solid=False)
    # Glass-and-brass golf trophy vitrine centered on west side of foyer
    b.box((-5.40, 0.45, 0.0), (1.30, 0.82, 2.40), "mahogany", solid=True)
    b.box((-5.40, 1.38, 0.0), (1.16, 1.04, 2.26), "glass", solid=False)
    for tz in (-0.65, 0.0, 0.65):
        b.box((-5.40, 1.24, tz), (0.22, 0.46, 0.22), "brass", solid=False)
    # Mahogany-framed blank tournament leaderboard (`sign_panel` 3) on interior east wall
    b.box((9.15, 2.05, 0.0), (0.08, 1.20, 1.72), "mahogany", solid=False)
    b.box((9.10, 2.05, 0.0), (0.04, 1.08, 1.58), "sign_panel", solid=False)

    # ── Export & preview (hide solid-colonly before rendering previews) ──────────
    notes = (
        "Damhead Foothills Golf and Country Club: Georgian-Revival red-brick and Indiana-limestone "
        "clubhouse with hunter-green shutters, 4-column porte-cochere pediment, centered octagonal "
        "clock cupola, walkable trophy foyer & pro-shop, rear 18th-green dining terrace with 3 "
        "hunter-green patio umbrellas, east golf-cart portico with 2 parked carts, and blank signs."
    )
    record = oc.export(b.name, [b.seen, b.solid], notes=notes)
    col_obj = bpy.data.objects.get("solid-colonly")
    if col_obj is not None:
        col_obj.hide_render = True
        col_obj.hide_viewport = True
    oc.preview(b.name, record["size_m"])


if __name__ == "__main__":
    build()
