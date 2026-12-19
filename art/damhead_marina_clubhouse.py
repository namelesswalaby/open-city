"""Standing List Round 12: Damhead Reservoir Marina Clubhouse (`damhead_marina_clubhouse`).

Design sheet: staging/gemini/design_damhead_marina_clubhouse.md
Lakeside yacht clubhouse and sunset overlook anchoring the marina end of Damhead's rail-trail
walk (`docs/towns/damhead.md:7, 33, 44, 57, 102, 106`):
  * 15.6 x 8.4 m two-storey clubhouse core (x = -7.8..+7.8, z = -4.2..+4.2): dressed
    Indiana-limestone ground floor (y = 0.04..3.50 m) with open 2.20 x 2.55 m walk-through
    glazed navy double doors on both +Z (trail plaza) and -Z (reservoir boardwalk); coastal
    slate-blue clapboard upper sunset lounge (y = 3.54..6.70 m) with crisp white trim, split
    charcoal-slate gable roof, and centered octagonal glowing Harbor Master's Lantern Cupola
    with verdigris-copper spire cap & brass weathervane (y = 10.75 m).
  * Front (+Z) covered cedar veranda with white columns, sloped slate roof & blank front
    fascia signboard (`sign_panel`); rear (-Z) lakeside boardwalk with timber fender bollards,
    iron mooring cleats, red-and-white life-ring post, and 8.6 m white marina flagpole flying
    a navy-and-gold burgee.
  * Walkable covered upper cedar sunset overlook terrace (-Z, y = 3.54 m) with white nautical
    baluster railings, 4 wooden sunset deck chairs, and blank waterfront signboard (`sign_panel`),
    reached via a walkable 1.35 m exterior east cedar staircase with ramp collider.
  * Walkable ground-floor Ship's Store & Harbor Master lobby (`FLOOR_Y = 0.04 m`): oak floor,
    L-shaped mahogany-and-marble counter with brass bell & blank slip board (`sign_panel`),
    nautical gear shelves (orange life vests & coiled dock lines), and lounge seating.
  * Origin on ground at middle (y = 0.00 m), +Z trail arrival front, -Z reservoir waterfront.
  * Blank `sign_panel` geometry only (zero text). 2 parts: `damhead_marina_clubhouse` + `solid-colonly`.

Run with:  python3 art/build.py damhead_marina_clubhouse
Writes mods/base/models/damhead_marina_clubhouse.glb and art/data/damhead_marina_clubhouse_*.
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
    "limestone": "#dcd5c7",
    "limestone_warm": "#c8c0af",
    "coastal_blue": "#5c7385",
    "coastal_dark": "#455969",
    "white": "#f1eee6",
    "navy": "#1f324a",
    "gold": "#d4a638",
    "cedar_deck": "#9a7652",
    "timber_dark": "#523d2a",
    "mahogany": "#5b3224",
    "marble": "#ece7dc",
    "slate": "#373e47",
    "copper": "#4d8575",
    "brass": "#cfa542",
    "iron": "#2b3036",
    "glass": "#3e596b",
    "lamp": "#faecb6",
    "buoy_red": "#c4352b",
    "vest_orange": "#d96b27",
    "rope": "#cbb996",
    "sign_panel": "#f2ede2",
}


class MarinaBuild(Build):
    def __init__(self, name, mats):
        super().__init__(name)
        self.mats = mats
        self.first = mats["limestone"]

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


def _proud_window(b, axis, face_coord, center, y0, y1, width, sign_out=1.0, cols=2):
    """Proud crisp white-trimmed maritime multi-pane window mounted outside wall face."""
    ym = 0.5 * (y0 + y1)
    h = y1 - y0
    out = face_coord + sign_out * 0.04
    out_t = face_coord + sign_out * 0.07
    if axis == "x":
        b.box((center, y0 - 0.06, out_t), (width + 0.24, 0.11, 0.14), "white", solid=False)
        b.box((center, y1 + 0.07, out_t), (width + 0.28, 0.14, 0.14), "white", solid=False)
        b.box((center, ym, out), (width, h, 0.05), "glass", solid=False)
        for sx in (-1, 1):
            b.box((center + sx * (width * 0.5 - 0.045), ym, out_t), (0.09, h, 0.06), "white", solid=False)
        for sy in (y0 + 0.045, y1 - 0.045, ym):
            b.box((center, sy, out_t), (width, 0.07, 0.06), "white", solid=False)
        for ic in range(1, cols):
            mx = center - width * 0.5 + ic * (width / cols)
            b.box((mx, ym, out_t), (0.055, h, 0.06), "white", solid=False)
    else:
        b.box((out_t, y0 - 0.06, center), (0.14, 0.11, width + 0.24), "white", solid=False)
        b.box((out_t, y1 + 0.07, center), (0.14, 0.14, width + 0.28), "white", solid=False)
        b.box((out, ym, center), (0.05, h, width), "glass", solid=False)
        for sz in (-1, 1):
            b.box((out_t, ym, center + sz * (width * 0.5 - 0.045)), (0.06, h, 0.09), "white", solid=False)
        for sy in (y0 + 0.045, y1 - 0.045, ym):
            b.box((out_t, sy, center), (0.06, 0.07, width), "white", solid=False)
        for ic in range(1, cols):
            mz = center - width * 0.5 + ic * (width / cols)
            b.box((out_t, ym, mz), (0.06, h, 0.055), "white", solid=False)


def _deck_chair(b, cx, y0, cz):
    """Wooden lakeside sunset Adirondack chair facing -Z (toward the reservoir)."""
    b.box((cx, y0 + 0.36, cz), (0.64, 0.06, 0.62), "white", solid=False)
    b.beam((cx, y0 + 0.36, cz + 0.24), (cx, y0 + 0.96, cz + 0.44), 0.60, 0.06, "white", solid=False)
    for sx in (-0.32, 0.32):
        b.box((cx + sx, y0 + 0.56, cz + 0.06), (0.10, 0.06, 0.72), "white", solid=False)
        b.box((cx + sx, y0 + 0.28, cz - 0.24), (0.07, 0.56, 0.07), "white", solid=False)
        b.box((cx + sx, y0 + 0.20, cz + 0.24), (0.07, 0.40, 0.07), "white", solid=False)


def _rail_segment(b, x0, z0, x1, z1, y0, h=0.96, solid=True):
    """White coastal veranda balustrade railing between (x0,z0) and (x1,z1)."""
    b.beam((x0, y0 + h, z0), (x1, y0 + h, z1), 0.09, 0.08, "white", solid=solid)
    b.beam((x0, y0 + 0.14, z0), (x1, y0 + 0.14, z1), 0.07, 0.07, "white", solid=solid)
    if solid:
        b.beam((x0, y0 + 0.54, z0), (x1, y0 + 0.54, z1), 0.08, 0.72, "white", solid=True, seen=False)
    dist = math.hypot(x1 - x0, z1 - z0)
    n = max(2, int(dist / 0.28))
    for i in range(1, n):
        t = i / float(n)
        bx = x0 + t * (x1 - x0)
        bz = z0 + t * (z1 - z0)
        b.box((bx, y0 + 0.54, bz), (0.045, 0.76, 0.045), "white", solid=False)


def _exterior_stair_z(b, xc, z0, z1, y0, y1, width=1.32, steps=15):
    """Walkable exterior east cedar staircase climbing along -Z (from z0,y0 to z1,y1)."""
    dz = z1 - z0
    dy = y1 - y0
    z_lo = min(z0, z1)
    z_hi = max(z0, z1)
    y_loz = y1 if z1 < z0 else y0
    y_hiz = y0 if z1 < z0 else y1
    outline = [(xc - width * 0.5, z_hi), (xc + width * 0.5, z_hi), (xc + width * 0.5, z_lo), (xc - width * 0.5, z_lo)]
    b.slab(
        outline,
        y0=0.0,
        y1=y1,
        material="cedar_deck",
        solid=True,
        seen=False,
        bottom_y=[max(0.0, y_hiz - 0.18), max(0.0, y_hiz - 0.18), max(0.0, y_loz - 0.18), max(0.0, y_loz - 0.18)],
        top_y=[y_hiz, y_hiz, y_loz, y_loz],
    )
    for sx in (-width * 0.5 - 0.05, width * 0.5 + 0.05):
        b.beam((xc + sx, y0 - 0.08, z0), (xc + sx, y1 - 0.08, z1), 0.10, 0.24, "white", solid=False)
    step_dz = dz / steps
    step_dy = dy / steps
    for i in range(steps):
        tz = z0 + (i + 0.5) * step_dz
        ty = y0 + (i + 0.85) * step_dy
        b.box((xc, ty, tz), (width, 0.06, abs(step_dz) + 0.04), "cedar_deck", solid=False)
    for sx in (-width * 0.5 - 0.05, width * 0.5 + 0.05):
        b.beam((xc + sx, y0 + 0.96, z0), (xc + sx, y1 + 0.96, z1), 0.07, 0.08, "white", solid=False)
        b.beam((xc + sx, y0 + 0.52, z0), (xc + sx, y1 + 0.52, z1), 0.05, 0.05, "white", solid=False)
        for k in range(5):
            t = k / 4.0
            pz = z0 + t * dz
            py = y0 + t * dy
            b.box((xc + sx, py + 0.50, pz), (0.08, 1.00, 0.08), "white", solid=False)
    # Grounded mid-span & top white posts under stair
    for t in (0.50, 1.0):
        pz = z0 + t * dz
        py = y0 + t * dy - 0.10
        for sx in (-width * 0.5 - 0.05, width * 0.5 + 0.05):
            b.box((xc + sx, py * 0.5, pz), (0.16, py, 0.16), "white", solid=True)
        b.box((xc, py - 0.08, pz), (width + 0.24, 0.16, 0.16), "white", solid=False)


def build():
    oc.reset()
    shiny = ("glass", "brass", "lamp", "copper", "marble")
    mats = {k: oc.mat(k, v, rough=0.28 if k in shiny else 0.90) for k, v in COLOURS.items()}
    for role, col, strength in (
        ("glass", (0.44, 0.60, 0.72, 1.0), 0.15),
        ("lamp", (1.00, 0.92, 0.66, 1.0), 1.90),
    ):
        bsdf = mats[role].node_tree.nodes.get("Principled BSDF")
        for inp in ("Emission Color", "Emission"):
            if inp in bsdf.inputs:
                bsdf.inputs[inp].default_value = col
                break
        if "Emission Strength" in bsdf.inputs:
            bsdf.inputs["Emission Strength"].default_value = strength

    b = MarinaBuild("damhead_marina_clubhouse", mats)

    FLOOR_Y = 0.04
    FLOOR2_Y = 3.54
    EAVE_Y = 6.72
    RIDGE_Y = 8.78
    WT = 0.36

    # Clubhouse Core: x = -7.80..+7.80 (15.6 m), z = -4.20..+4.20 (8.4 m)
    CX0, CX1 = -7.80, 7.80
    CZ0, CZ1 = -4.20, 4.20
    CW = CX1 - CX0  # 15.60
    CD = CZ1 - CZ0  #  8.40

    # ── 1. Cedar Boardwalk Promenade, Arrival Apron & Interior Oak Floor ──────────
    # Main ground boardwalk deck spanning front veranda (+Z to +6.9) through clubhouse to waterfront dock (-Z to -7.6)
    b.box((0.80, 0.02, -0.35), (19.6, 0.04, 14.6), "cedar_deck", solid=True)

    # ── 2. Ground Floor: Dressed Indiana Limestone Ship's Store (y = 0.04..3.50 m) ──
    # Front (+Z) limestone wall: open 2.20 x 2.55 m walk-through doorway centered (-1.10..+1.10)
    _wall_with_openings(
        b, "x", CZ1 - WT * 0.5, CX0, CX1, FLOOR_Y, FLOOR2_Y, WT, "limestone",
        openings=[(-1.10, 1.10, FLOOR_Y, 2.59)],
    )
    # Waterfront (-Z) limestone wall: matching open 2.20 x 2.55 m walk-through doorway centered (-1.10..+1.10)
    _wall_with_openings(
        b, "x", CZ0 + WT * 0.5, CX0, CX1, FLOOR_Y, FLOOR2_Y, WT, "limestone",
        openings=[(-1.10, 1.10, FLOOR_Y, 2.59)],
    )
    # West (-X) and East (+X) solid limestone walls
    b.box((CX0 + WT * 0.5, 0.5 * (FLOOR_Y + FLOOR2_Y), 0.0), (WT, FLOOR2_Y - FLOOR_Y, CD), "limestone", solid=True)
    b.box((CX1 - WT * 0.5, 0.5 * (FLOOR_Y + FLOOR2_Y), 0.0), (WT, FLOOR2_Y - FLOOR_Y, CD), "limestone", solid=True)

    # Proud white-trimmed storefront windows on all 4 ground elevations
    for wx in (-5.60, -3.10, 3.10, 5.60):
        _proud_window(b, "x", CZ1, wx, 0.85, 2.65, 1.80, sign_out=1.0, cols=2)
        _proud_window(b, "x", CZ0, wx, 0.85, 2.65, 1.80, sign_out=-1.0, cols=2)
    for wz in (-2.00, 2.00):
        _proud_window(b, "z", CX0, wz, 0.90, 2.65, 2.00, sign_out=-1.0, cols=2)
        _proud_window(b, "z", CX1, wz, 0.90, 2.65, 2.00, sign_out=1.0, cols=2)

    # Navy-trimmed walk-through double doorways (+Z & -Z) with leaves pinned inside
    for sz, fz in ((1.0, CZ1), (-1.0, CZ0)):
        b.box((0.0, 2.68, fz + sz * 0.03), (2.56, 0.18, WT + 0.08), "white", solid=False)
        for dx in (-1.10, 1.10):
            b.box((dx, 1.32, fz - sz * 0.14), (0.10, 2.56, 0.30), "white", solid=False)
        # Pinned-open glazed navy leaves inside jambs
        for sx in (-1, 1):
            b.box((sx * 1.18, 1.32, fz - sz * 0.72), (0.07, 2.50, 1.00), "navy", solid=False)

    # Walkable Ground Floor Interior: Harbor Master Counter, Nautical Gear & Seating
    # L-shaped mahogany-and-marble Harbor Master & Ship's Store counter (west side)
    b.box((-4.80, 0.56, -0.40), (3.40, 1.04, 0.86), "mahogany", solid=True)
    b.box((-4.80, 1.11, -0.40), (3.52, 0.08, 0.96), "marble", solid=False)
    b.box((-3.80, 1.24, -0.40), (0.22, 0.18, 0.22), "brass", solid=False)
    # Nautical gear shelf unit along east interior wall (orange life vests & coiled dock lines)
    b.box((6.70, 1.10, 0.0), (0.64, 2.12, 3.60), "mahogany", solid=True)
    for vz in (-1.20, -0.40, 0.40, 1.20):
        b.box((6.60, 1.48, vz), (0.42, 0.38, 0.44), "vest_orange", solid=False)
        b.box((6.60, 0.88, vz), (0.42, 0.20, 0.44), "rope", solid=False)
    # Interior blank harbor slip-status board on west wall behind counter
    b.box((-7.38, 1.95, 0.0), (0.08, 1.20, 2.20), "navy", solid=False)
    b.box((-7.32, 1.95, 0.0), (0.04, 1.06, 2.04), "sign_panel", solid=False)

    # ── 3. Front (+Z) Covered Cedar Veranda & Rear (-Z) Upper Sunset Overlook Deck ─
    # Front (+Z) covered veranda columns (z = +6.55, y = 0.04..3.32 m) + sloped slate porch roof
    for px in (-7.55, -4.60, -1.75, 1.75, 4.60, 7.55):
        b.box((px, 0.28, 6.55), (0.42, 0.48, 0.42), "limestone_warm", solid=True)
        b.box((px, 1.90, 6.55), (0.24, 2.80, 0.24), "white", solid=True)
        b.box((px, 3.30, 6.55), (0.36, 0.14, 0.36), "white", solid=False)
    b.box((0.0, 3.44, 6.55), (15.60, 0.26, 0.28), "white", solid=True)
    # Front veranda sloped charcoal-slate roof (z = +4.15..+6.88, y = 4.18 down to 3.48 m)
    b.slab(
        [(CX0 - 0.24, 6.88), (CX1 + 0.24, 6.88), (CX1 + 0.24, CZ1 - 0.08), (CX0 - 0.24, CZ1 - 0.08)],
        y0=3.44,
        y1=4.26,
        material="slate",
        solid=True,
        seen=True,
        bottom_y=[3.46, 3.46, 4.10, 4.10],
        top_y=[3.60, 3.60, 4.24, 4.24],
    )
    # Center front gable dormer/pediment accent over main entry steps (+Z, x = -2.60..+2.60)
    b.gable((0.0, 3.58, 5.52), (5.20, 2.72), 1.35, "slate", ridge="z", ends="white", solid=True)
    # Ground veranda railings flanking front central entry opening (-1.75..+1.75 open!)
    _rail_segment(b, -7.55, 6.55, -1.75, 6.55, FLOOR_Y, h=0.92, solid=True)
    _rail_segment(b, 1.75, 6.55, 7.55, 6.55, FLOOR_Y, h=0.92, solid=True)

    # Rear (-Z) Walkable Upper Sunset Overlook Terrace Floor (x = -7.80..+9.50, z = -6.80..-4.20, y = 3.54 m)
    # Plus east stair landing deck (x = +7.80..+9.50, z = -4.20..-2.35, y = 3.54 m)
    b.box((0.85, FLOOR2_Y - 0.08, -5.50), (17.30, 0.20, 2.66), "cedar_deck", solid=True)
    b.box((8.65, FLOOR2_Y - 0.08, -3.28), (1.76, 0.20, 1.88), "cedar_deck", solid=True)
    # White perimeter fascia trim around upper sunset deck
    b.box((0.85, FLOOR2_Y - 0.10, -6.84), (17.44, 0.26, 0.08), "white", solid=False)
    # Grounded columns supporting the rear upper sunset deck (z = -6.60)
    for px in (-7.55, -4.50, -1.50, 1.50, 4.50, 7.55, 9.35):
        b.box((px, 0.28, -6.60), (0.42, 0.48, 0.42), "limestone_warm", solid=True)
        b.box((px, 1.94, -6.60), (0.24, 2.88, 0.24), "white", solid=True)
    # Grounded east column under landing corner
    b.box((9.35, 1.72, -2.42), (0.22, 3.40, 0.22), "white", solid=True)

    # ── 4. Upper Floor: Coastal Slate-Blue Sunset Lounge (y = 3.54..6.72 m) ───────
    # Upper floor solid deck inside core
    b.box((0.0, FLOOR2_Y - 0.08, 0.0), (CW - 0.20, 0.18, CD - 0.20), "cedar_deck", solid=True)
    # Solid coastal-blue clapboard upper walls (with white corner pilasters & horizontal shadow bands)
    b.box((0.0, 0.5 * (FLOOR2_Y + EAVE_Y), CZ1 - WT * 0.5), (CW, EAVE_Y - FLOOR2_Y, WT), "coastal_blue", solid=True)
    b.box((0.0, 0.5 * (FLOOR2_Y + EAVE_Y), CZ0 + WT * 0.5), (CW, EAVE_Y - FLOOR2_Y, WT), "coastal_blue", solid=True)
    b.box((CX0 + WT * 0.5, 0.5 * (FLOOR2_Y + EAVE_Y), 0.0), (WT, EAVE_Y - FLOOR2_Y, CD), "coastal_blue", solid=True)
    b.box((CX1 - WT * 0.5, 0.5 * (FLOOR2_Y + EAVE_Y), 0.0), (WT, EAVE_Y - FLOOR2_Y, CD), "coastal_blue", solid=True)
    # White corner trim boards & mid-belt course
    for cx in (CX0 + 0.05, CX1 - 0.05):
        for cz in (CZ0 + 0.05, CZ1 - 0.05):
            b.box((cx, 0.5 * (FLOOR2_Y + EAVE_Y), cz), (0.18, EAVE_Y - FLOOR2_Y, 0.18), "white", solid=False)
    b.box((0.0, FLOOR2_Y + 0.04, 0.0), (CW + 0.16, 0.14, CD + 0.16), "white", solid=False)

    # Proud white-trimmed upper lounge windows on +Z, -Z, -X, +X
    for wx in (-5.60, -3.10, 3.10, 5.60):
        _proud_window(b, "x", CZ1, wx, 4.55, 6.15, 1.75, sign_out=1.0, cols=2)
    for wx in (-5.60, -2.80, 0.0, 2.80, 5.60):
        _proud_window(b, "x", CZ0, wx, 4.20, 6.15, 1.85, sign_out=-1.0, cols=2)
    for wz in (-1.90, 1.90):
        _proud_window(b, "z", CX0, wz, 4.45, 6.15, 1.90, sign_out=-1.0, cols=2)
        _proud_window(b, "z", CX1, wz, 4.45, 6.15, 1.90, sign_out=1.0, cols=2)

    # Upper Sunset Veranda (-Z) white columns, pitched shelter roof, railings & 4 sunset deck chairs!
    for px in (-7.55, -4.50, -1.50, 1.50, 4.50, 7.55, 9.35):
        b.box((px, 5.05, -6.60), (0.20, 2.98, 0.20), "white", solid=True)
    b.box((0.85, 6.56, -6.60), (17.30, 0.22, 0.22), "white", solid=True)
    # Sloped charcoal-slate upper sunset terrace roof (z = -6.96..-4.10, y = 6.72 down to 6.26 m)
    b.slab(
        [(CX0 - 0.24, CZ0 + 0.10), (9.65, CZ0 + 0.10), (9.65, -6.96), (CX0 - 0.24, -6.96)],
        y0=6.20,
        y1=6.88,
        material="slate",
        solid=True,
        seen=True,
        bottom_y=[6.72, 6.72, 6.24, 6.24],
        top_y=[6.86, 6.86, 6.38, 6.38],
    )
    # Continuous white nautical balustrade around upper sunset veranda & east landing (leaving stair arrival open!)
    _rail_segment(b, -7.65, -6.65, 9.40, -6.65, FLOOR2_Y, h=0.96, solid=True)
    _rail_segment(b, -7.65, -4.20, -7.65, -6.65, FLOOR2_Y, h=0.96, solid=True)
    _rail_segment(b, 9.40, -2.40, 9.40, -6.65, FLOOR2_Y, h=0.96, solid=True)
    # Four white wooden sunset Adirondack chairs facing out over Damhead Reservoir!
    for dx in (-5.60, -2.60, 1.80, 4.80):
        _deck_chair(b, dx, FLOOR2_Y, -5.45)

    # Walkable Exterior East Cedar Staircase ascending from arrival plaza (+Z) to upper sunset landing (-Z)
    _exterior_stair_z(b, xc=8.65, z0=3.15, z1=-2.40, y0=FLOOR_Y, y1=FLOOR2_Y, width=1.32, steps=15)

    # ── 5. Split Charcoal-Slate Gable Roof & Harbor Master's Lantern Cupola ───────
    b.gable((0.0, EAVE_Y, 0.0), (CW, CD), RIDGE_Y - EAVE_Y, "coastal_blue", ridge="x", ends="coastal_blue", solid=True)
    # Front (+Z) charcoal-slate roof slope
    b.slab(
        [(CX0 - 0.34, CZ1 + 0.38), (CX1 + 0.34, CZ1 + 0.38), (CX1 + 0.34, 0.0), (CX0 - 0.34, 0.0)],
        y0=EAVE_Y - 0.12,
        y1=RIDGE_Y + 0.18,
        material="slate",
        solid=True,
        seen=True,
        bottom_y=[EAVE_Y - 0.10, EAVE_Y - 0.10, RIDGE_Y, RIDGE_Y],
        top_y=[EAVE_Y + 0.08, EAVE_Y + 0.08, RIDGE_Y + 0.18, RIDGE_Y + 0.18],
    )
    # Rear (-Z) charcoal-slate roof slope
    b.slab(
        [(CX0 - 0.34, 0.0), (CX1 + 0.34, 0.0), (CX1 + 0.34, CZ0 - 0.38), (CX0 - 0.34, CZ0 - 0.38)],
        y0=EAVE_Y - 0.12,
        y1=RIDGE_Y + 0.18,
        material="slate",
        solid=True,
        seen=True,
        bottom_y=[RIDGE_Y, RIDGE_Y, EAVE_Y - 0.10, EAVE_Y - 0.10],
        top_y=[RIDGE_Y + 0.18, RIDGE_Y + 0.18, EAVE_Y + 0.08, EAVE_Y + 0.08],
    )
    b.box((0.0, RIDGE_Y + 0.19, 0.0), (CW + 0.72, 0.12, 0.24), "white", solid=False)

    # Iconic Centered Octagonal Glowing Harbor Master's Lantern Cupola (y = 8.35..10.78 m)
    b.oct_frustum(1.52, 1.52, 8.35, 8.95, "white", solid=True)
    b.oct_frustum(1.32, 1.32, 8.95, 9.75, "lamp", solid=True)
    for k in range(8):
        phi = (2 * k + 1) * math.pi / 8.0
        b.box((1.38 * math.cos(phi), 9.35, -1.38 * math.sin(phi)), (0.14, 0.84, 0.14), "white", solid=False)
    b.oct_frustum(1.58, 1.58, 9.72, 9.84, "white", solid=False)
    b.oct_frustum(1.66, 0.16, 9.84, 10.45, "copper", solid=True)
    b.box((0.0, 10.62, 0.0), (0.06, 0.40, 0.06), "brass", solid=False)
    b.box((0.0, 10.56, 0.0), (0.20, 0.20, 0.20), "brass", solid=False)
    b.box((0.0, 10.74, 0.0), (0.82, 0.06, 0.05), "brass", solid=False)

    # ── 6. Waterfront Promenade Dockside Bollards, Cleats, Life-Ring & Flagpole ──
    # Four timber fender bollards & iron mooring cleats along -Z reservoir edge (z = -7.42)
    for bx in (-6.60, -2.40, 2.40, 6.60):
        b.box((bx, 0.42, -7.42), (0.26, 0.78, 0.26), "timber_dark", solid=True)
        b.box((bx, 0.83, -7.42), (0.28, 0.06, 0.28), "brass", solid=False)
    for cx in (-4.50, 0.0, 4.50):
        b.box((cx, 0.10, -7.45), (0.46, 0.10, 0.14), "iron", solid=False)
        b.box((cx, 0.16, -7.45), (0.64, 0.06, 0.08), "iron", solid=False)

    # Red-and-white life-ring buoy mounted on timber dock post (x = -3.80, z = -7.30)
    b.box((-3.80, 0.72, -7.30), (0.14, 1.38, 0.14), "white", solid=True)
    b.box((-3.80, 1.05, -7.42), (0.58, 0.58, 0.10), "buoy_red", solid=False)
    b.box((-3.80, 1.05, -7.44), (0.28, 0.28, 0.12), "white", solid=False)
    b.box((-3.80, 1.05, -7.44), (0.60, 0.14, 0.11), "white", solid=False)
    b.box((-3.80, 1.05, -7.44), (0.14, 0.60, 0.11), "white", solid=False)

    # Tall white nautical marina flagpole with crossyard & navy-and-gold burgee (x = -8.45, z = -6.80)
    FX, FZ = -8.45, -6.80
    b.box((FX, 0.24, FZ), (0.64, 0.44, 0.64), "limestone_warm", solid=True)
    b.box((FX, 4.45, FZ), (0.12, 8.20, 0.12), "white", solid=True)
    b.box((FX, 6.65, FZ), (2.20, 0.07, 0.07), "white", solid=False)
    b.box((FX, 8.62, FZ), (0.18, 0.18, 0.18), "brass", solid=False)
    # Navy & gold burgee pennant flying from top of mast
    b.box((FX + 0.78, 8.05, FZ), (1.42, 0.68, 0.04), "navy", solid=False)
    b.box((FX + 0.78, 8.05, FZ), (1.44, 0.16, 0.05), "gold", solid=False)

    # ── 7. Blank Sign Panels (Zero Text) ──────────────────────────────────────────
    # sign_panel 1: navy-framed front portico gable fascia board (+Z)
    b.box((0.0, 3.68, 6.92), (4.54, 0.58, 0.06), "navy", solid=False)
    b.box((0.0, 3.68, 6.96), (4.40, 0.48, 0.04), "sign_panel", solid=False)

    # sign_panel 2: navy-framed waterfront fascia board on upper sunset veranda eave (-Z)
    b.box((0.0, 6.46, -6.99), (3.74, 0.52, 0.06), "navy", solid=False)
    b.box((0.0, 6.46, -7.03), (3.60, 0.44, 0.04), "sign_panel", solid=False)

    # sign_panel 3: harbor-weather notice board centered cleanly on pier between front door (+1.10) & window (+2.20)
    b.box((1.65, 1.82, CZ1 + 0.05), (0.86, 1.18, 0.06), "navy", solid=False)
    b.box((1.65, 1.82, CZ1 + 0.09), (0.76, 1.06, 0.04), "sign_panel", solid=False)

    # ── Export & preview (hide solid-colonly before rendering previews) ──────────
    notes = (
        "Damhead Reservoir Marina Clubhouse and Sunset Overlook: Indiana-limestone ground Ship's "
        "Store with walk-through doors, coastal slate-blue upper lounge, glowing octagonal Harbor "
        "Master's Lantern Cupola, walkable covered upper cedar sunset terrace with Adirondack "
        "chairs reached via exterior cedar stair, lakeside boardwalk, flagpole, and blank signs."
    )
    record = oc.export(b.name, [b.seen, b.solid], notes=notes)
    col_obj = bpy.data.objects.get("solid-colonly")
    if col_obj is not None:
        col_obj.hide_render = True
        col_obj.hide_viewport = True
    oc.preview(b.name, record["size_m"])


if __name__ == "__main__":
    build()
