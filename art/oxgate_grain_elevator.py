"""Standing List Round 12: Oxgate Beepis Grain Elevator (`oxgate_grain_elevator`).

Design sheet: staging/gemini/design_oxgate_grain_elevator.md
Monumental Midwest slip-formed concrete grain elevator complex for Oxgate's Beepis cereal
works (`docs/towns/oxgate.md:70, 284, 288`: "trucks turn in off the highway, stop at a small
sampling booth, then the scale, unload under cover and leave by their own way; the staff walk
in from the street behind"):
  * Six 12-sided slip-formed pale-concrete cylindrical grain silos (y = 0.00..21.40 m,
    2 rows of 3 bins joined by interstitial concrete walls) topped by a continuous concrete
    conveyor gallery (y = 21.40..23.60 m) carrying a monumental blank highway `sign_panel`
    (11.6 x 1.80 m) and a soaring galvanized-steel Elevator Leg Headhouse Tower rising to
    y = 26.85 m with angled steel gravity grain-distributor spouts & exterior caged steel ladder.
  * Semi-capable straight drive-through covered grain truck dump & scale shed (x = +4.4..+11.0,
    z = -6.8..+6.8, 5.00 m clear width x 5.10 m clear height) with recessed iron dump grate
    bordered in safety yellow, west weighmaster's glass control alcove, glowing bay lights,
    and blank portal clearance signboard (`sign_panel`).
  * Walkable highway grain-sampling booth (x = +3.1..+5.1, z = +7.4..+9.6) beside the +Z
    truck approach lane, protected by safety-yellow bollards, with open staff door, operator
    window, safety-yellow pneumatic overhead grain-probe arm extending over the truck lane,
    and blank lane-instruction `sign_panel`.
  * Trackside (-Z) steel railcar loadout weather canopy, long angled telescoping grain-loading
    spout, and rear staff office entrance vestibule.
  * Origin on ground at middle (y = 0.00 m), +Z highway truck approach, -Z railroad siding.
  * Blank `sign_panel` geometry only (zero text). 2 parts: `oxgate_grain_elevator` + `solid-colonly`.

Run with:  python3 art/build.py oxgate_grain_elevator
Writes mods/base/models/oxgate_grain_elevator.glb and art/data/oxgate_grain_elevator_*.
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
    "concrete": "#d8d4ca",
    "concrete_dark": "#b5b0a5",
    "apron": "#8a8780",
    "asphalt": "#4b4d52",
    "galv": "#aeb4ba",
    "galv_dark": "#848c94",
    "steel": "#2f353c",
    "brick": "#874033",
    "safety_yellow": "#e0a922",
    "glass": "#3e5766",
    "lamp": "#faecb6",
    "grate": "#222529",
    "sign_panel": "#f2ede2",
}


class ElevatorBuild(Build):
    def __init__(self, name, mats):
        super().__init__(name)
        self.mats = mats
        self.first = mats["concrete"]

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

    def ngon_frustum(self, n, r0, r1, y0, y1, material, solid=False, seen=True, cx=0.0, cz=0.0):
        self.first = self.first or self._m(material)
        for part in self._parts(solid, seen):
            mat = self._m(material) if part is self.seen else self.first
            slot = part._slot(mat)
            lo = []
            hi = []
            for k in range(n):
                phi = (2 * k + 1) * math.pi / n
                c, s = math.cos(phi), math.sin(phi)
                lo.append(part._v(cx + r0 * c, -cz + r0 * s, y0))
                hi.append(part._v(cx + r1 * c, -cz + r1 * s, y1))
            for ring in (lo[::-1], hi):
                f = part.bm.faces.new(ring)
                f.material_index = slot
            for i in range(n):
                j = (i + 1) % n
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


def build():
    oc.reset()
    shiny = ("glass", "lamp", "galv")
    mats = {k: oc.mat(k, v, rough=0.32 if k in shiny else 0.90) for k, v in COLOURS.items()}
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

    b = ElevatorBuild("oxgate_grain_elevator", mats)

    FLOOR_Y = 0.04
    SILO_H = 21.40

    # ── 1. Ground Concrete Apron & Drive-Through Grain Truck Lane ────────────────
    # Main concrete base slab under silos + staff walk + sampling booth
    b.box((0.80, 0.02, 0.60), (22.8, 0.04, 19.2), "apron", solid=True)
    # Dark asphalt straight semi drive-through lane running through east dump shed (x = +5.60..+10.60, z = -9.0..+10.2)
    b.box((8.10, 0.03, 0.60), (5.00, 0.03, 19.2), "asphalt", solid=False)

    # ── 2. Six-Bin Slip-Formed Concrete Silo Bank (y = 0.04..21.40 m) ────────────
    silo_xs = (-7.20, -2.60, 2.00)
    silo_zs = (-3.05, 1.55)
    for sx in silo_xs:
        for sz in silo_zs:
            # Stepped concrete ring foundation + 12-sided cylindrical concrete bin
            b.ngon_frustum(12, 2.48, 2.44, 0.04, 0.85, "concrete_dark", solid=True, cx=sx, cz=sz)
            b.ngon_frustum(12, 2.38, 2.38, 0.85, SILO_H, "concrete", solid=True, cx=sx, cz=sz)
    # Interstitial concrete pocket core tying all 6 bins into one solid Midwest grain battery
    b.box((-2.60, SILO_H * 0.5, -0.75), (9.20, SILO_H, 4.60), "concrete_dark", solid=True)
    # Concrete cap slab spanning all 6 silos (y = 21.25..21.55 m)
    b.box((-2.60, SILO_H, -0.75), (14.4, 0.36, 9.60), "concrete_dark", solid=True)

    # Continuous Upper Conveyor Gallery House atop the Silo Bank (y = 21.55..23.75 m)
    b.box((-2.60, 22.65, -0.75), (13.6, 2.20, 6.20), "concrete", solid=True)
    b.box((-2.60, 23.82, -0.75), (13.9, 0.18, 6.50), "concrete_dark", solid=False)
    # Industrial gallery strip windows along +Z and -Z sides of top gallery (proud of concrete)
    for wx in (-7.20, -4.90, -2.60, -0.30):
        b.box((wx, 22.70, -3.89), (1.40, 0.72, 0.06), "glass", solid=False)
        b.box((wx, 22.70, -3.91), (1.46, 0.08, 0.08), "steel", solid=False)
    # Perimeter steel catwalk safety railing + grounded stanchion posts around silo roof deck (y = 21.55..22.60 m)
    for ry in (22.05, 22.55):
        b.box((-2.60, ry, 3.95), (14.2, 0.06, 0.06), "steel", solid=False)
        b.box((-2.60, ry, -5.45), (14.2, 0.06, 0.06), "steel", solid=False)
        b.box((-9.70, ry, -0.75), (0.06, 0.06, 9.40), "steel", solid=False)
        b.box((4.50, ry, -0.75), (0.06, 0.06, 9.40), "steel", solid=False)
    for px in (-9.70, -6.15, -2.60, 0.95, 4.50):
        b.box((px, 22.08, 3.95), (0.06, 1.06, 0.06), "steel", solid=False)
        b.box((px, 22.08, -5.45), (0.06, 1.06, 0.06), "steel", solid=False)
    for pz in (-3.10, -0.75, 1.60):
        b.box((-9.70, 22.08, pz), (0.06, 1.06, 0.06), "steel", solid=False)
        b.box((4.50, 22.08, pz), (0.06, 1.06, 0.06), "steel", solid=False)

    # Monumental Blank Highway-Facing Signboard (`sign_panel` 1) high on the +Z upper gallery face!
    b.box((-2.60, 22.68, 2.38), (11.84, 1.96, 0.12), "steel", solid=False)
    b.box((-2.60, 22.68, 2.46), (11.60, 1.80, 0.06), "sign_panel", solid=False)

    # Soaring Galvanized Corrugated-Steel Elevator Leg Headhouse Tower (x = +2.00, y = 21.55..26.90 m)
    HH_X, HH_Z = 2.00, -0.75
    b.box((HH_X, 24.40, HH_Z), (4.60, 5.40, 4.80), "galv", solid=True)
    b.gable((HH_X, 27.08, HH_Z), (4.90, 5.10), 1.15, "galv_dark", ridge="z", ends="galv", solid=True)
    # Proud high headhouse windows on +Z and -Z faces
    for sz in (-1, 1):
        b.box((HH_X, 25.45, HH_Z + sz * 2.43), (2.40, 1.05, 0.06), "glass", solid=False)
        b.box((HH_X, 25.45, HH_Z + sz * 2.46), (2.46, 0.08, 0.08), "steel", solid=False)

    # Angled Steel Gravity Grain-Distributor Spouts radiating from headhouse into gallery & truck pit!
    b.beam((HH_X - 2.10, 26.20, HH_Z), (-4.20, 23.60, HH_Z), 0.34, 0.34, "galv_dark", solid=False)
    b.beam((HH_X - 2.10, 25.80, HH_Z + 0.80), (-7.20, 23.60, HH_Z + 0.80), 0.30, 0.30, "galv_dark", solid=False)
    # Vertical galvanized grain-leg bucket elevator casing rising from east dump pit straight into headhouse!
    b.box((4.45, 13.50, 0.40), (1.10, 25.80, 1.10), "galv_dark", solid=True)
    b.beam((4.45, 25.80, 0.40), (HH_X + 1.80, 26.40, HH_Z), 0.56, 0.56, "galv", solid=False)

    # Exterior Caged Steel Inspection Ladder climbing full west (-X) silo wall (y = 0.40..21.80 m)
    LX = -9.68
    for sz in (-0.20, 0.20):
        b.box((LX, 11.10, -0.75 + sz), (0.05, 21.40, 0.05), "steel", solid=False)
    for hy in range(3, 22, 2):
        b.box((LX - 0.34, float(hy), -0.75), (0.68, 0.06, 0.72), "steel", solid=False)
    for sz in (-0.36, 0.36):
        b.box((LX - 0.66, 12.20, -0.75 + sz), (0.04, 19.20, 0.04), "steel", solid=False)

    # ── 3. Covered Semi-Capable Drive-Through Truck Dump & Scale Shed (x = +4.4..+11.1) ──
    # Unobstructed 5.00 m clear lane: x = +5.60..+10.60, clear height = 5.10 m, straight through Z = -6.80..+6.80!
    SH_X0, SH_X1 = 4.45, 11.10
    SH_Z0, SH_Z1 = -6.80, 6.80
    SH_EAVE = 5.45
    SH_RIDGE = 7.15
    # East solid galvanized shed wall (x = +10.85, thickness 0.30 -> clear inside to +10.70!)
    b.box((10.95, 2.74, 0.0), (0.30, SH_EAVE - FLOOR_Y, 13.60), "galv", solid=True)
    # Concrete bumper curb along east inner wall
    b.box((10.72, 0.22, 0.0), (0.18, 0.38, 13.40), "safety_yellow", solid=True)
    # West wall / weighmaster's scale-house control alcove (x = +4.45..+5.55, clear of x = +5.60 truck lane!)
    b.box((4.95, 2.74, 0.0), (1.00, SH_EAVE - FLOOR_Y, 13.60), "galv_dark", solid=True)
    # Weighmaster's glass control window looking east right over the recessed grain-dump pit!
    b.box((5.48, 1.85, 0.60), (0.08, 1.35, 3.20), "glass", solid=False)
    b.box((5.52, 1.85, 0.60), (0.08, 0.08, 3.28), "steel", solid=False)
    # Front (+Z) & Rear (-Z) overhead portal spandrel beams above the 5.10 m clear semi drive-through!
    for pz in (SH_Z1 - 0.16, SH_Z0 + 0.16):
        b.box((8.10, 5.32, pz), (5.70, 0.42, 0.32), "steel", solid=True)
        # Safety-yellow overhead clearance hazard bar at y = 5.12 m
        b.box((8.10, 5.12, pz + (0.17 if pz > 0 else -0.17)), (5.40, 0.14, 0.06), "safety_yellow", solid=False)
    # Pitched Galvanized Gable Roof spanning the entire dump shed (ridge along Z!)
    b.gable((7.78, SH_EAVE, 0.0), (6.95, 13.90), SH_RIDGE - SH_EAVE, "galv_dark", ridge="z", ends="galv", solid=True)

    # Recessed Iron Truck-Dump Grate Pit & Weigh Scale Deck inside lane (x = +6.25..+9.95, z = -1.60..+2.40)
    b.box((8.10, 0.048, 0.40), (3.40, 0.025, 3.80), "grate", solid=False)
    for gx in (-1.35, -0.81, -0.27, 0.27, 0.81, 1.35):
        b.box((8.10 + gx, 0.055, 0.40), (0.06, 0.02, 3.70), "steel", solid=False)
    for gz in (-1.52, 2.32):
        b.box((8.10, 0.052, gz), (3.60, 0.02, 0.14), "safety_yellow", solid=False)
    # Warm glowing overhead industrial bay lamps inside dump shed ceiling
    for lz in (-3.60, 0.40, 4.40):
        b.box((8.10, 5.26, lz), (0.64, 0.12, 0.64), "lamp", solid=False)

    # Blank Truck-Dump Portal Signboard (`sign_panel` 2) centered proudly outside +Z shed gable (z = +6.95)!
    b.box((7.95, 5.92, 6.99), (4.56, 0.64, 0.07), "steel", solid=False)
    b.box((7.95, 5.92, 7.04), (4.40, 0.52, 0.04), "sign_panel", solid=False)

    # ── 4. Walkable Highway Grain-Sampling Booth & Pneumatic Probe Arm (+Z) ──────
    # Positioned beside the +Z truck approach lane (x = +3.10..+5.10, z = +7.40..+9.60)
    BX0, BX1 = 3.10, 5.10
    BZ0, BZ1 = 7.40, 9.60
    BCX = 0.5 * (BX0 + BX1)  # 4.10
    BCZ = 0.5 * (BZ0 + BZ1)  # 8.50
    BT = 0.20
    BH = 3.10
    # West wall: open 0.95 x 2.15 m staff door (z = 8.05..9.00)
    _wall_with_openings(b, "z", BX0 + BT * 0.5, BZ0, BZ1, FLOOR_Y, BH, BT, "brick", openings=[(8.05, 9.00, FLOOR_Y, 2.19)])
    # East wall facing truck lane: wide probe-operator window (z = 7.75..9.25, y = 1.15..2.35)
    _wall_with_openings(b, "z", BX1 - BT * 0.5, BZ0, BZ1, FLOOR_Y, BH, BT, "brick", openings=[(7.75, 9.25, 1.15, 2.35)])
    # Front (+Z) & Rear (-Z) brick walls
    b.box((BCX, 0.5 * (FLOOR_Y + BH), BZ1 - BT * 0.5), (2.00, BH - FLOOR_Y, BT), "brick", solid=True)
    b.box((BCX, 0.5 * (FLOOR_Y + BH), BZ0 + BT * 0.5), (2.00, BH - FLOOR_Y, BT), "brick", solid=True)
    # Operator glass window & interior sampling desk
    b.box((BX1 - BT * 0.5, 1.75, BCZ), (0.04, 1.16, 1.46), "glass", solid=False)
    b.box((BCX + 0.35, 0.92, BCZ), (0.65, 0.08, 1.60), "galv", solid=True)
    # Overhanging steel sampling booth roof
    b.box((BCX, BH + 0.10, BCZ), (2.40, 0.20, 2.60), "galv_dark", solid=True)
    # Safety-yellow steel bollards protecting the sampling booth from grain semis
    for bz in (7.45, 8.50, 9.55):
        b.box((5.35, 0.56, bz), (0.16, 1.04, 0.16), "safety_yellow", solid=True)

    # Signature Overhead Safety-Yellow Mechanical Pneumatic Grain-Probe Arm projecting over truck lane!
    b.box((4.85, 3.85, BCZ), (0.28, 1.35, 0.28), "safety_yellow", solid=True)
    b.beam((4.85, 4.45, BCZ), (7.65, 4.85, BCZ), 0.18, 0.22, "safety_yellow", solid=False)
    # Vertical stainless probe sampling tube poised cleanly at y = 3.55..4.85 above truck hopper!
    b.box((7.55, 4.20, BCZ), (0.10, 1.30, 0.10), "galv", solid=False)

    # Blank Lane-Instruction Signboard (`sign_panel` 3) on front (+Z) face of sampling booth
    b.box((BCX, 2.62, BZ1 + 0.04), (1.52, 0.52, 0.05), "steel", solid=False)
    b.box((BCX, 2.62, BZ1 + 0.08), (1.40, 0.42, 0.04), "sign_panel", solid=False)

    # ── 5. Trackside (-Z) Railcar Loadout Canopy, Telescoping Spout & Rear Staff Door ──
    # Steel trackside weather canopy over rail siding (-Z, x = -5.20..+0.40, z = -8.40..-5.35)
    b.box((-2.40, 5.55, -6.95), (5.80, 0.22, 3.20), "galv_dark", solid=True)
    for bx in (-4.90, 0.10):
        b.beam((bx, 5.50, -8.35), (bx, 3.60, -5.45), 0.16, 0.16, "steel", solid=False)
    # Long angled galvanized telescoping railcar grain-loading spout descending from silo face!
    b.beam((-2.60, 11.40, -5.35), (-2.60, 4.85, -8.10), 0.42, 0.42, "galv", solid=False)
    b.box((-2.60, 4.65, -8.10), (0.52, 0.48, 0.52), "safety_yellow", solid=False)
    b.beam((-2.60, 13.20, -5.35), (-2.60, 5.15, -7.95), 0.05, 0.05, "steel", solid=False)

    # Rear (-Z) Brick Staff Entrance Vestibule at base of west silo (per docs/towns/oxgate.md:70)
    b.box((-7.20, 1.65, -6.20), (3.20, 3.22, 2.00), "brick", solid=True)
    b.box((-7.20, 3.34, -6.20), (3.44, 0.16, 2.24), "concrete_dark", solid=False)
    # Recessed staff door frame & canopy on -Z vestibule face
    b.box((-7.20, 1.18, -7.24), (1.12, 2.20, 0.08), "steel", solid=False)
    b.box((-7.20, 1.65, -7.26), (0.64, 0.72, 0.06), "glass", solid=False)
    b.box((-7.20, 2.52, -7.65), (1.80, 0.12, 0.90), "galv_dark", solid=False)

    # ── Export & preview (hide solid-colonly before rendering previews) ──────────
    notes = (
        "Oxgate Beepis Grain Elevator: six 12-sided slip-formed concrete silos with upper conveyor "
        "gallery, monumental highway signboard, 26.85 m galvanized headhouse & gravity spouts, "
        "semi-capable straight drive-through truck dump & scale shed, walkable highway sampling "
        "booth with yellow pneumatic grain probe, trackside railcar loadout spout, and rear staff office."
    )
    record = oc.export(b.name, [b.seen, b.solid], notes=notes)
    col_obj = bpy.data.objects.get("solid-colonly")
    if col_obj is not None:
        col_obj.hide_render = True
        col_obj.hide_viewport = True
    oc.preview(b.name, record["size_m"])


if __name__ == "__main__":
    build()
