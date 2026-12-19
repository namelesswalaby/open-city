"""Damhead 1931 Lakefront Promenade Pavilion (`damhead_pavilion`).

Standing List Round 15 — Damhead building:
- White-painted 1931 lakefront resort pavilion on a 0.72 m dressed Indiana-limestone
  plinth with wrap-around 2.40 m shaded colonnaded veranda & spindle balustrades.
- Sweeping verdigris-copper hipped roof crowned by a glazed white octagonal clerestory
  cupola lantern, copper dome, and brass weather finial (~11.2 m).
- Broad 4-step limestone stairs (+Z Promenade & -Z Sunset Overlook) plus an east 1:12
  step-free access ramp with bronze handrails leading straight through wide open portals.
- Walkable maple dance & concert floor with raised west oak band alcove, east lakeside
  refreshment counter, hanging brass globe chandeliers, and blank navy-and-gold signs.
"""

import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))

import bpy
import oc_build as oc
from oc_game import Build

NAME = "damhead_pavilion"

COLOURS = {
    "apron": "#8a867d",
    "stone": "#d6cfc2",
    "stone_dark": "#ada596",
    "white": "#f2efe8",
    "white_shade": "#dcd8ce",
    "navy": "#1c2d45",
    "gold": "#c9a24b",
    "copper": "#4f8578",
    "copper_dark": "#39665b",
    "maple": "#c79b5e",
    "oak": "#7a5332",
    "deck": "#8c7b66",
    "bronze": "#2e2822",
    "glass": "#49697d",
    "lamp": "#fff0bd",
    "hedge": "#2f5732",
    "sign_panel": "#f5f1e6",
}


class PavilionBuild(Build):
    def __init__(self, name, mats):
        super().__init__(name)
        self._mats = mats
        self.first = mats["white"]

    def _m(self, mat):
        return self._mats[mat] if isinstance(mat, str) else mat

    def _put(self, part, verts, faces, mat):
        if part is None:
            return
        slot = part._slot(mat)
        vs = [part._v(x, y, z) for (x, y, z) in verts]
        for f_idx in faces:
            f = part.bm.faces.new(tuple(vs[i] for i in f_idx))
            f.material_index = slot

    def box(self, c, s, mat, solid=True):
        return super().box(c, s, self._m(mat), solid=solid)

    def beam(self, a, b, w, h, mat, solid=True):
        return super().beam(a, b, w, h, self._m(mat), solid=solid)

    def hip_frustum(self, x0, x1, z0, z1, y0, tx0, tx1, tz0, tz1, y1, mat, solid=True):
        """Closed rectangular hipped roof frustum with outward Blender winding."""
        m = self._m(mat)
        # Blender coords: (x, -z, y). z0 < z1 => -z0 > -z1.
        verts = [
            (x0, -z0, y0), (x1, -z0, y0), (x1, -z1, y0), (x0, -z1, y0),
            (tx0, -tz0, y1), (tx1, -tz0, y1), (tx1, -tz1, y1), (tx0, -tz1, y1),
        ]
        faces = [
            (0, 1, 2, 3),  # bottom (-Z)
            (7, 6, 5, 4),  # top (+Z)
            (0, 4, 5, 1),  # -Z slope (+Y in Blender)
            (2, 6, 7, 3),  # +Z slope (-Y in Blender)
            (3, 7, 4, 0),  # -X slope
            (1, 5, 6, 2),  # +X slope
        ]
        self._put(self.seen, verts, faces, m)
        if solid:
            self._put(self.solid, verts, faces, self.first)

    def ngon_frustum(self, cx, cz, y0, y1, r0, r1, mat, n=8, phase=0.0, solid=True):
        """Closed vertical N-gon frustum with CCW Blender XY winding."""
        m = self._m(mat)
        verts = []
        for y, r in ((y0, r0), (y1, r1)):
            for i in range(n):
                phi = phase + 2.0 * math.pi * i / n
                verts.append((cx + r * math.cos(phi), -cz + r * math.sin(phi), y))
        faces = [
            tuple(range(n - 1, -1, -1)),
            tuple(range(n, 2 * n)),
        ]
        for i in range(n):
            j = (i + 1) % n
            faces.append((i, j, n + j, n + i))
        self._put(self.seen, verts, faces, m)
        if solid:
            self._put(self.solid, verts, faces, self.first)

    def sloped_ramp_z(self, x0, x1, z_lo, y_lo, z_hi, y_hi, mat, solid=True):
        """Solid wedge ramp climbing from (z_lo, y_lo) to (z_hi, y_hi) grounded at y=0."""
        m = self._m(mat)
        za, ya, zb, yb = (z_lo, y_lo, z_hi, y_hi) if z_lo < z_hi else (z_hi, y_hi, z_lo, y_lo)
        verts = [
            (x0, -za, 0.0), (x1, -za, 0.0), (x1, -zb, 0.0), (x0, -zb, 0.0),
            (x0, -za, ya),  (x1, -za, ya),  (x1, -zb, yb),  (x0, -zb, yb),
        ]
        faces = [
            (0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1),
            (2, 6, 7, 3), (3, 7, 4, 0), (1, 5, 6, 2),
        ]
        self._put(self.seen, verts, faces, m)
        if solid:
            self._put(self.solid, verts, faces, self.first)


def _column(b, cx, cz, y0, y1):
    """Turned white resort veranda column on stone plinth block with cap & base."""
    b.box((cx, y0 + 0.14, cz), (0.34, 0.28, 0.34), "stone_dark", solid=True)
    b.box((cx, y0 + 0.33, cz), (0.30, 0.10, 0.30), "white", solid=False)
    b.ngon_frustum(cx, cz, y0 + 0.38, y1 - 0.14, 0.13, 0.11, "white", n=8, phase=math.pi / 8.0, solid=True)
    b.box((cx, y1 - 0.07, cz), (0.34, 0.14, 0.34), "white", solid=False)


def _balustrade_x(b, x0, x1, cz, y0):
    """White resort spindle balustrade along X from x0 to x1."""
    if x1 - x0 < 0.25:
        return
    xm = 0.5 * (x0 + x1)
    w = x1 - x0
    b.box((xm, y0 + 0.12, cz), (w, 0.08, 0.10), "white", solid=True)
    b.box((xm, y0 + 0.94, cz), (w, 0.10, 0.14), "white", solid=True)
    cnt = max(2, int(w / 0.34))
    for i in range(cnt):
        bx = x0 + (i + 0.5) * (w / cnt)
        b.box((bx, y0 + 0.53, cz), (0.055, 0.74, 0.055), "white_shade", solid=False)


def _balustrade_z(b, cx, z0, z1, y0):
    """White resort spindle balustrade along Z from z0 to z1."""
    if z1 - z0 < 0.25:
        return
    zm = 0.5 * (z0 + z1)
    d = z1 - z0
    b.box((cx, y0 + 0.12, zm), (0.10, 0.08, d), "white", solid=True)
    b.box((cx, y0 + 0.94, zm), (0.14, 0.10, d), "white", solid=True)
    cnt = max(2, int(d / 0.34))
    for i in range(cnt):
        bz = z0 + (i + 0.5) * (d / cnt)
        b.box((cx, y0 + 0.53, bz), (0.055, 0.74, 0.055), "white_shade", solid=False)


def _french_window_z(b, cx, cy, z_face, sign_out=1.0, w=2.05, h=2.70):
    """Tall resort multi-pane glazed window bay on pavilion Z wall."""
    out = z_face + sign_out * 0.03
    b.box((cx, cy, out), (w, h, 0.08), "white", solid=False)
    b.box((cx, cy, out + sign_out * 0.025), (w - 0.16, h - 0.16, 0.04), "glass", solid=False)
    # Crisp white French mullions
    for dx in (-w * 0.16, w * 0.16):
        b.box((cx + dx, cy, out + sign_out * 0.04), (0.05, h - 0.12, 0.04), "white", solid=False)
    for dy in (-h * 0.25, 0.0, h * 0.25):
        b.box((cx, cy + dy, out + sign_out * 0.04), (w - 0.12, 0.05, 0.04), "white", solid=False)
    b.box((cx, cy + 0.5 * h + 0.08, out + sign_out * 0.04), (w + 0.18, 0.12, 0.14), "navy", solid=False)


def _french_window_x(b, x_face, cy, cz, sign_out=1.0, w=2.05, h=2.70):
    """Tall resort multi-pane glazed window bay on pavilion X wall."""
    out = x_face + sign_out * 0.03
    b.box((out, cy, cz), (0.08, h, w), "white", solid=False)
    b.box((out + sign_out * 0.025, cy, cz), (0.04, h - 0.16, w - 0.16), "glass", solid=False)
    for dz in (-w * 0.16, w * 0.16):
        b.box((out + sign_out * 0.04, cy, cz + dz), (0.04, h - 0.12, 0.05), "white", solid=False)
    for dy in (-h * 0.25, 0.0, h * 0.25):
        b.box((out + sign_out * 0.04, cy + dy, cz), (0.04, 0.05, w - 0.12), "white", solid=False)
    b.box((out + sign_out * 0.04, cy + 0.5 * h + 0.08, cz), (0.14, 0.12, w + 0.18), "navy", solid=False)


def build():
    oc.reset()
    shiny = ("glass", "gold", "copper", "bronze", "lamp")
    mats = {k: oc.mat(k, v, rough=0.30 if k in shiny else 0.88) for k, v in COLOURS.items()}
    for role, col, strength in (
        ("glass", (0.46, 0.62, 0.74, 1.0), 0.15),
        ("lamp", (1.00, 0.93, 0.70, 1.0), 2.10),
    ):
        bsdf = mats[role].node_tree.nodes.get("Principled BSDF")
        for inp in ("Emission Color", "Emission"):
            if inp in bsdf.inputs:
                bsdf.inputs[inp].default_value = col
                break
        if "Emission Strength" in bsdf.inputs:
            bsdf.inputs["Emission Strength"].default_value = strength

    b = PavilionBuild(NAME, mats)

    # Footprint coordinates:
    # Veranda plinth: X in [-9.60, +9.60] (19.2 m), Z in [-6.10, +6.10] (12.2 m), deck top y = 0.72 m
    # Pavilion hall walls: X in [-7.20, +7.20] (14.4 m), Z in [-3.70, +3.70] (7.4 m), eave y = 5.15 m
    # East 1:12 access ramp: X in [+9.60, +11.10], climbing from Z = +4.84 (y=0.0) to Z = -3.80 (y=0.72) + top landing Z = -5.60..-3.80
    VX0, VX1 = -9.60, 9.60
    VZ0, VZ1 = -6.10, 6.10
    PY = 0.72

    HX0, HX1 = -7.20, 7.20
    HZ0, HZ1 = -3.70, 3.70
    WT = 0.28
    EAVE_Y = 5.15

    # Ground promenade apron
    b.box((0.55, -0.06, 0.0), (22.60, 0.16, 15.60), "apron", solid=True)

    # Raised dressed Indiana-limestone veranda plinth & wood veranda decking
    b.box((0.0, PY * 0.5, 0.0), (VX1 - VX0, PY, VZ1 - VZ0), "stone", solid=True)
    b.box((0.0, PY - 0.03, 0.0), (VX1 - VX0 + 0.16, 0.10, VZ1 - VZ0 + 0.16), "stone_dark", solid=False)
    b.box((0.0, PY + 0.02, 0.0), (VX1 - VX0 - 0.24, 0.04, VZ1 - VZ0 - 0.24), "deck", solid=False)
    # Honey-varnished maple dance floor inside hall
    b.box((0.0, PY + 0.045, 0.0), (HX1 - HX0 - 0.20, 0.04, HZ1 - HZ0 - 0.20), "maple", solid=False)

    # --- BROAD 4-STEP LIMESTONE STAIRCASES ON +Z (Promenade) AND -Z (Lakefront) ---
    SW = 5.00
    for sgn in (1.0, -1.0):
        z_base = sgn * VZ1
        for i in range(4):
            step_h = (4 - i) * 0.18
            step_d = 0.38
            zc = z_base + sgn * (i * step_d + 0.5 * step_d)
            b.box((0.0, step_h * 0.5, zc), (SW, step_h, step_d + 0.02), "stone", solid=True)
            b.box((0.0, step_h + 0.015, zc), (SW + 0.04, 0.03, step_d + 0.04), "stone_dark", solid=False)
        # Flanking low stone stair cheek walls & bronze handrails
        for sx in (-SW * 0.5 - 0.14, SW * 0.5 + 0.14):
            b.box((sx, 0.36, z_base + sgn * 0.78), (0.24, 0.72, 1.56), "stone_dark", solid=True)
            # Bronze handrail posts & sloped rail
            b.box((sx, PY + 0.45, z_base + sgn * 0.08), (0.06, 0.90, 0.06), "bronze", solid=False)
            b.box((sx, 0.18 + 0.45, z_base + sgn * 1.48), (0.06, 0.90, 0.06), "bronze", solid=False)
            b.beam((sx, PY + 0.88, z_base + sgn * 0.08), (sx, 0.18 + 0.88, z_base + sgn * 1.48), 0.06, 0.06, "bronze", solid=False)
            # Warm globe lamp atop outer stone pier
            b.box((sx, 0.82, z_base + sgn * 1.48), (0.14, 0.18, 0.14), "bronze", solid=False)
            b.box((sx, 0.98, z_base + sgn * 1.48), (0.22, 0.22, 0.22), "lamp", solid=False)

    # --- STEP-FREE EAST 1:12 ACCESS RAMP (+X = +9.60..+11.15) ---
    RX0, RX1 = VX1, VX1 + 1.55
    # Top level landing Z in [-5.80, -4.00] flush with veranda deck y = 0.72
    b.box((0.5 * (RX0 + RX1), PY * 0.5, -4.90), (RX1 - RX0, PY, 1.80), "stone", solid=True)
    b.box((0.5 * (RX0 + RX1), PY + 0.02, -4.90), (RX1 - RX0 - 0.12, 0.04, 1.68), "deck", solid=False)
    # 1:12 slope climbing from Z = +4.64 (y=0.02) to Z = -4.00 (y=0.72) -> run = 8.64 m, rise = 0.72 m
    b.sloped_ramp_z(RX0, RX1, -4.00, PY, 4.64, 0.02, "stone", solid=True)
    # Continuous outer east bronze guardrail & inner rail along ramp + top landing north rail
    for rx in (RX1 - 0.08,):
        for pz, py_g in ((-5.72, PY), (-4.00, PY), (-1.12, 0.48), (1.76, 0.24), (4.56, 0.02)):
            b.box((rx, py_g + 0.46, pz), (0.06, 0.92, 0.06), "bronze", solid=False)
        b.beam((rx, PY + 0.90, -5.72), (rx, PY + 0.90, -4.00), 0.06, 0.06, "bronze", solid=False)
        b.beam((rx, PY + 0.90, -4.00), (rx, 0.02 + 0.90, 4.56), 0.06, 0.06, "bronze", solid=False)
        b.beam((rx, PY + 0.46, -4.00), (rx, 0.02 + 0.46, 4.56), 0.04, 0.04, "bronze", solid=False)
    # Guardrail closing North edge of top landing
    b.beam((RX0 + 0.06, PY + 0.90, -5.72), (RX1 - 0.08, PY + 0.90, -5.72), 0.06, 0.06, "bronze", solid=False)
    b.box((RX0 + 0.06, PY + 0.46, -5.72), (0.06, 0.92, 0.06), "bronze", solid=False)

    # --- WRAP-AROUND SHADED VERANDA COLONNADE & SPINDLE BALUSTRADES ---
    COL_Y1 = 4.68
    # Front (+Z = +5.82) & Rear (-Z = -5.82) columns at 6 bays
    col_xs = (-9.32, -6.10, -2.75, 2.75, 6.10, 9.32)
    for cz in (VZ1 - 0.28, VZ0 + 0.28):
        for cx in col_xs:
            _column(b, cx, cz, PY, COL_Y1)
        # Balustrades between outer bays, open cleanly at central stairs (-2.75..+2.75)!
        _balustrade_x(b, -9.16, -6.26, cz, PY)
        _balustrade_x(b, -5.94, -2.91, cz, PY)
        _balustrade_x(b, 2.91, 5.94, cz, PY)
        _balustrade_x(b, 6.26, 9.16, cz, PY)

    # West (-X = -9.32) & East (+X = +9.32) side columns & balustrades
    side_zs = (-2.95, 0.0, 2.95)
    for cx, is_east in ((VX0 + 0.28, False), (VX1 - 0.28, True)):
        for cz in side_zs:
            _column(b, cx, cz, PY, COL_Y1)
        # Leave North-East bay (-5.66..-3.11) OPEN onto the east ramp top landing!
        if not is_east:
            _balustrade_z(b, cx, -5.66, -3.11, PY)
        _balustrade_z(b, cx, -2.79, -0.16, PY)
        _balustrade_z(b, cx, 0.16, 2.79, PY)
        _balustrade_z(b, cx, 3.11, 5.66, PY)

    # Continuous white resort veranda entablature beam & navy trim band all around
    for cz in (VZ1 - 0.28, VZ0 + 0.28):
        b.box((0.0, COL_Y1 + 0.22, cz), (VX1 - VX0 - 0.18, 0.44, 0.36), "white", solid=False)
        b.box((0.0, COL_Y1 + 0.46, cz), (VX1 - VX0 + 0.04, 0.10, 0.44), "navy", solid=False)
    for cx in (VX0 + 0.28, VX1 - 0.28):
        b.box((cx, COL_Y1 + 0.22, 0.0), (0.36, 0.44, VZ1 - VZ0 - 0.18), "white", solid=False)
        b.box((cx, COL_Y1 + 0.46, 0.0), (0.44, 0.10, VZ1 - VZ0 + 0.04), "navy", solid=False)

    # Veranda veranda ceiling soffit
    b.box((0.0, COL_Y1 + 0.42, 0.0), (VX1 - VX0 - 0.30, 0.12, VZ1 - VZ0 - 0.30), "white_shade", solid=False)

    # --- PAVILION HALL WALLS (WIDE STRAIGHT WALK-THROUGH PORTALS ON +Z AND -Z!) ---
    # Front (+Z = +3.70) & Rear (-Z = -3.70) walls: wide open portal x in [-2.20, +2.20] (4.40 m wide, y=PY..PY+3.35)
    PX0, PX1 = -2.20, 2.20
    PH = PY + 3.35
    for z_w, sgn in ((HZ1, 1.0), (HZ0, -1.0)):
        zc = z_w - sgn * (WT * 0.5)
        for sx0, sx1 in ((HX0, PX0), (PX1, HX1)):
            b.box((0.5 * (sx0 + sx1), PY + (EAVE_Y - PY) * 0.5, zc), (sx1 - sx0, EAVE_Y - PY, WT), "white", solid=True)
        # Transom lintel above wide portal
        b.box((0.0, PH + (EAVE_Y - PH) * 0.5, zc), (PX1 - PX0, EAVE_Y - PH, WT), "white", solid=True)
        b.box((0.0, PH + 0.08, z_w + sgn * 0.04), (PX1 - PX0 + 0.34, 0.16, 0.14), "navy", solid=False)
        # Flanking tall French resort windows
        _french_window_z(b, -4.75, PY + 1.85, z_w, sign_out=sgn, w=2.30, h=2.75)
        _french_window_z(b, 4.75, PY + 1.85, z_w, sign_out=sgn, w=2.30, h=2.75)

    # West (-X = -7.20) & East (+X = +7.20) hall walls with side double doorway on East (z in [-1.00, +1.00])!
    # West wall solid behind acoustic band shell with two flanking high clerestory windows
    b.box((HX0 + WT * 0.5, PY + (EAVE_Y - PY) * 0.5, 0.0), (WT, EAVE_Y - PY, HZ1 - HZ0), "white", solid=True)
    _french_window_x(b, HX0, PY + 2.35, -2.05, sign_out=-1.0, w=1.65, h=1.80)
    _french_window_x(b, HX0, PY + 2.35, 2.05, sign_out=-1.0, w=1.65, h=1.80)
    # East wall with open 1.90 m side doorway into pavilion hall (z in [-0.95, +0.95]) for ramp users!
    for sz0, sz1 in ((HZ0, -0.95), (0.95, HZ1)):
        b.box((HX1 - WT * 0.5, PY + (EAVE_Y - PY) * 0.5, 0.5 * (sz0 + sz1)), (WT, EAVE_Y - PY, sz1 - sz0), "white", solid=True)
    b.box((HX1 - WT * 0.5, PH + (EAVE_Y - PH) * 0.5, 0.0), (WT, EAVE_Y - PH, 1.90), "white", solid=True)
    b.box((HX1 + 0.04, PH + 0.08, 0.0), (0.14, 0.16, 2.20), "navy", solid=False)
    _french_window_x(b, HX1, PY + 1.85, -2.25, sign_out=1.0, w=1.65, h=2.60)
    _french_window_x(b, HX1, PY + 1.85, 2.25, sign_out=1.0, w=1.65, h=2.60)

    # --- SWEEPING TWO-TIER VERDIGRIS-COPPER HIPPED ROOF ---
    # Lower veranda skirt hip roof: covers entire veranda out to ±10.25 X, ±6.75 Z!
    b.hip_frustum(-10.25, 10.25, -6.75, 6.75, 5.10, -7.45, 7.45, -3.95, 3.95, 6.25, "copper", solid=True)
    # Crisp white fascia cornice under outer roof eave
    b.box((0.0, 5.06, 6.45), (20.10, 0.16, 0.16), "white", solid=False)
    b.box((0.0, 5.06, -6.45), (20.10, 0.16, 0.16), "white", solid=False)
    b.box((-9.95, 5.06, 0.0), (0.16, 0.16, 13.06), "white", solid=False)
    b.box((9.95, 5.06, 0.0), (0.16, 0.16, 13.06), "white", solid=False)
    # Upper steep pavilion hall hip roof rising to cupola platform (y = 8.15 m)
    b.hip_frustum(-7.55, 7.55, -4.05, 4.05, 6.20, -2.45, 2.45, -1.65, 1.65, 8.18, "copper_dark", solid=True)
    # Decorative copper ridge cresting bar along upper deck
    b.box((0.0, 8.24, 0.0), (5.00, 0.14, 3.38), "copper", solid=False)

    # --- CENTRAL GLAZED OCTAGONAL CLERESTORY CUPOLA LANTERN (peak 11.20 m) ---
    b.box((0.0, 8.48, 0.0), (3.10, 0.50, 3.10), "white", solid=True)
    b.box((0.0, 8.76, 0.0), (3.32, 0.12, 3.32), "navy", solid=False)
    # Glowing glazed octagonal lantern core + 8 white corner mullions
    b.ngon_frustum(0.0, 0.0, 8.80, 9.88, 1.24, 1.24, "lamp", n=8, phase=math.pi / 8.0, solid=False)
    for k in range(8):
        phi = (2 * k + 1) * math.pi / 8.0
        mx = 1.32 * math.cos(phi)
        mz = -1.32 * math.sin(phi)
        b.box((mx, 9.34, mz), (0.14, 1.12, 0.14), "white", solid=False)
    # Octagonal cupola cornice, copper dome & gold weather finial
    b.ngon_frustum(0.0, 0.0, 9.88, 10.02, 1.56, 1.52, "white", n=8, phase=math.pi / 8.0, solid=False)
    b.ngon_frustum(0.0, 0.0, 10.02, 10.58, 1.48, 0.72, "copper", n=8, phase=math.pi / 8.0, solid=True)
    b.ngon_frustum(0.0, 0.0, 10.58, 10.86, 0.72, 0.14, "copper_dark", n=8, phase=math.pi / 8.0, solid=False)
    b.box((0.0, 11.02, 0.0), (0.08, 0.40, 0.08), "gold", solid=False)
    b.box((0.0, 11.12, 0.0), (0.20, 0.20, 0.20), "gold", solid=False)

    # --- BLANK PROMENADE SIGNS (`sign_panel`, ZERO TEXT) ---
    # 1. Centered front veranda fascia signboard (mounted proudly on outer +Z entablature/eave!)
    b.box((0.0, 4.92, VZ1 + 0.44), (5.44, 0.68, 0.10), "navy", solid=False)
    b.box((0.0, 4.92, VZ1 + 0.49), (5.26, 0.56, 0.04), "gold", solid=False)
    b.box((0.0, 4.92, VZ1 + 0.515), (5.12, 0.46, 0.04), "sign_panel", solid=False)

    # 2. Freestanding lakeside concert/event schedule kiosk beside front-east Promenade (clear of planter!)
    KX, KZ = 5.85, 7.00
    for dx in (-0.86, 0.86):
        b.box((KX + dx, 1.05, KZ), (0.12, 2.10, 0.12), "navy", solid=True)
    b.box((KX, 1.48, KZ), (1.76, 1.12, 0.12), "navy", solid=True)
    b.box((KX, 1.48, KZ + 0.065), (1.60, 0.96, 0.04), "sign_panel", solid=False)
    b.box((KX, 2.12, KZ), (2.06, 0.12, 0.44), "copper", solid=False)

    # Twin symmetrical boxwood planters flanking front promenade stairs
    for px in (-3.85, 3.85):
        b.box((px, 0.34, VZ1 + 0.82), (1.06, 0.68, 0.86), "stone", solid=True)
        b.box((px, 0.82, VZ1 + 0.82), (0.90, 0.46, 0.70), "hedge", solid=False)

    # --- WALKABLE PAVILION HALL INTERIOR ---
    # West raised oak acoustic band stage (-6.85..-4.55 X, -2.55..+2.55 Z, height 0.42 m above maple floor)
    b.box((-5.70, PY + 0.24, 0.0), (2.30, 0.42, 5.10), "oak", solid=True)
    b.box((-6.78, PY + 1.95, 0.0), (0.18, 3.00, 4.80), "oak", solid=False)
    b.box((-6.68, PY + 3.45, 0.0), (0.48, 0.12, 4.90), "gold", solid=False)
    # Three brass music stands on stage
    for mz in (-1.35, 0.0, 1.35):
        b.box((-5.20, PY + 0.92, mz), (0.05, 0.96, 0.05), "bronze", solid=False)
        b.box((-5.16, PY + 1.38, mz), (0.06, 0.32, 0.46), "gold", solid=False)

    # East corner lakeside refreshment counter (x = +5.30..+6.80, z = +1.70..+3.30, clear of east ramp door!)
    b.box((6.05, PY + 0.52, 2.50), (1.45, 0.96, 1.45), "navy", solid=True)
    b.box((6.05, PY + 1.03, 2.50), (1.58, 0.08, 1.58), "stone", solid=False)

    # Three suspended warm-glow brass globe chandeliers along central hall axis
    for lx in (-2.80, 0.0, 2.80):
        b.box((lx, 4.38, 0.0), (0.05, 1.38, 0.05), "gold", solid=False)
        b.ngon_frustum(lx, 0.0, 3.62, 3.74, 0.48, 0.48, "gold", n=8, solid=False)
        b.box((lx, 3.48, 0.0), (0.34, 0.34, 0.34), "lamp", solid=False)

    notes = (
        "1931 Damhead Lakefront Promenade Pavilion: white-painted resort pavilion on a "
        "0.72 m dressed Indiana-limestone plinth with wrap-around colonnaded veranda, "
        "sweeping verdigris-copper hipped roof, glazed octagonal cupola lantern (11.2 m), "
        "broad +Z Promenade & -Z Sunset Overlook limestone stairs plus east 1:12 access "
        "ramp, walkable maple dance/concert floor with oak band stage & refreshment bar, "
        "and blank navy-and-gold fascia & lakeside event schedule signboards."
    )
    record = oc.export(b.name, [b.seen, b.solid], notes=notes)

    col = bpy.data.objects.get("solid-colonly")
    if col is not None:
        col.hide_render = True
        col.hide_viewport = True
    oc.preview(b.name, record["size_m"])


if __name__ == "__main__":
    build()
