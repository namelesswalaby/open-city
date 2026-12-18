"""Standing List Round 5: Stanehollow Feed & Seed Mill (`stanehollow_feed_mill`).

Design sheet: staging/gemini/design_stanehollow_feed_mill.md
Compact 10.0 x 8.5 m Midwest quarry-country feed & seed mill (+Z Station Street front,
-Z rear gravel delivery yard):
  * Barn-red vertical board-and-batten timber hall (8.2 x 6.7 m) over a Stanehollow
    quarry-stone plinth and hillside footing skirt, corrugated galvanized gable roof
    with a front hay-hoist gable dormer, projecting timber hoist beam, and iron pulley.
  * Step-free covered front porch (8.2 x 1.8 m, flush y = 0.04 m concrete slab) on four
    cream timber posts with stone pier bases, prominent blank fascia `sign_panel`,
    framed farm-swap notice `sign_panel`, open 1.60 x 2.25 m sliding barn doorway,
    and open 2.20 x 2.35 m rear loading doorway.
  * East concrete pad (1.8 x 6.7 m inside the 10.0 m footprint) carrying an elevated
    galvanized bulk-feed hopper bin on steel legs with conical discharge boot, slide-gate
    lever, ladder, and angled auger tube entering the east wall, plus a sheltered mineral
    salt-block & woven-wire fencing rack.
  * Walkable interior: cast-iron platform sack scale, stacked 50-lb feed-sack pallets,
    galvanized bulk-grain scoop bins, worn-oak weigh-ticket counter, seed-packet shelving,
    interior auger catch chute, and a 2030 county soil-probe charging & readout cradle.

Run with Blender (or move to art/ and run `python3 art/build.py stanehollow_feed_mill`).
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
for candidate in (
    os.path.join(HERE, "lib"),
    os.path.join(HERE, "..", "..", "art", "lib"),
):
    if os.path.isdir(candidate) and candidate not in sys.path:
        sys.path.insert(0, candidate)
sys.dont_write_bytecode = True

import bmesh
from mathutils import Vector
import oc_build as oc
from oc_game import Build, bl


COLOURS = {
    "stone_plinth": "#858782",
    "stone_trim": "#6a6c67",
    "concrete": "#99968e",
    "concrete_dark": "#74726b",
    "barn_red": "#8b2d22",
    "barn_red_dark": "#732219",
    "cream_trim": "#ebe4d4",
    "roof_galv": "#8d9399",
    "roof_dark": "#5c6268",
    "silo_steel": "#a6adb3",
    "silo_ring": "#7d848a",
    "iron": "#31353a",
    "brass": "#c59b46",
    "oak_worn": "#7a5434",
    "cedar": "#9c7148",
    "pallet_wood": "#b09369",
    "interior_ceil": "#b89b72",
    "glass": "#3e5563",
    "sack_tan": "#c7b28a",
    "sack_cream": "#dcd2bc",
    "sack_sage": "#6f8564",
    "salt_pink": "#d9a594",
    "wire_galv": "#9aa2a8",
    "truck_red": "#a83226",
    "slate_tech": "#3a444d",
    "screen_teal": "#2ec4b6",
    "lamp_amber": "#ffcf7a",
    "sign_panel": "#f0ece0",
}


def add_frustum(b, p0, p1, r0, r1, segs, mat, solid=False):
    """Build a watertight cylinder/frustum between two game points (x, y, z).
    When solid=True, adds a slightly inset collider to b.solid so oc.preview never z-fights.
    """
    b0 = Vector(bl(p0))
    b1 = Vector(bl(p1))
    dv = b1 - b0
    if dv.length < 1e-4:
        return
    z_ax = dv.normalized()
    up = Vector((0, 0, 1)) if abs(z_ax.z) < 0.95 else Vector((1, 0, 0))
    x_ax = up.cross(z_ax).normalized()
    y_ax = z_ax.cross(x_ax).normalized()

    def _emit(part, rad0, rad1, n_seg, m_use, end_inset=0.0):
        p_a = b0 + z_ax * end_inset
        p_b = b1 - z_ax * end_inset
        ring0, ring1 = [], []
        for i in range(n_seg):
            ang = 2.0 * math.pi * i / n_seg
            d = x_ax * math.cos(ang) + y_ax * math.sin(ang)
            ring0.append(part._v(*(p_a + d * rad0)))
            ring1.append(part._v(*(p_b + d * rad1)))
        slot = part._slot(m_use)
        faces = [
            part.bm.faces.new(ring0[::-1]),
            part.bm.faces.new(ring1),
        ]
        for i in range(n_seg):
            j = (i + 1) % n_seg
            faces.append(part.bm.faces.new((ring0[i], ring0[j], ring1[j], ring1[i])))
        bmesh.ops.recalc_face_normals(part.bm, faces=faces)
        for f in faces:
            f.material_index = slot

    _emit(b.seen, r0, r1, segs, mat)
    if solid and b.solid is not None:
        _emit(b.solid, max(0.02, r0 - 0.03), max(0.02, r1 - 0.03), min(segs, 6), b.first, end_inset=0.025)


def add_window_4pane(b, cx, cy, cz, w, h, wall_t, axis, mat_trim, mat_glass):
    """Crisp 4-pane cream-trimmed timber window in 4 boxes (48 tris)."""
    d_frame = wall_t + 0.04
    d_glass = wall_t + 0.065
    d_mul = wall_t + 0.085
    if axis == "z":
        b.box((cx, cy, cz), (w, h, d_frame), mat_trim)
        b.box((cx, cy, cz), (w - 0.14, h - 0.14, d_glass), mat_glass)
        b.box((cx, cy, cz), (w - 0.12, 0.042, d_mul), mat_trim)
        b.box((cx, cy, cz), (0.042, h - 0.12, d_mul), mat_trim)
    else:
        b.box((cx, cy, cz), (d_frame, h, w), mat_trim)
        b.box((cx, cy, cz), (d_glass, h - 0.14, w - 0.14), mat_glass)
        b.box((cx, cy, cz), (d_mul, 0.042, w - 0.12), mat_trim)
        b.box((cx, cy, cz), (d_mul, h - 0.12, 0.042), mat_trim)


def add_sack_stack(b, cx, cz, y0, layers, mats):
    """Build a crisp pallet stack of alternating 50-lb feed sacks (12 tris/layer)."""
    sh = 0.175
    for ly in range(layers):
        yc = y0 + sh * (ly + 0.5)
        w, d = (0.66, 0.56) if ly % 2 == 0 else (0.58, 0.64)
        b.box((cx, yc, cz), (w, sh - 0.012, d), mats[ly % len(mats)])


def build():
    oc.reset()
    shiny = ("roof_galv", "roof_dark", "silo_steel", "silo_ring", "iron", "brass",
             "wire_galv", "glass", "screen_teal", "lamp_amber", "truck_red")
    m = {k: oc.mat(k, v, rough=0.36 if k in shiny else 0.86) for k, v in COLOURS.items()}

    b = Build("stanehollow_feed_mill")
    b.first = m["barn_red"]

    # Footprint: 10.00 m wide (-5.00..+5.00) x 8.50 m deep (-4.25..+4.25)
    X0, X1 = -5.00, 3.20            # Main hall: 8.20 m wide, center XC = -0.90
    XC = -0.90
    Z_BACK, Z_FRONT = -4.25, 2.45   # Main hall: 6.70 m deep, center ZC = -0.90
    ZC = -0.90
    Z_PORCH = 4.25                  # Covered porch: 1.80 m deep (2.45..4.25)
    X_PAD1 = 5.00                   # East bin/fencing pad: 1.80 m wide (3.20..5.00)

    WT = 0.26
    FLOOR_Y = 0.04
    PLINTH_Y = 0.85
    EAVE_Y = 3.85
    RIDGE_Y = 5.85
    CEIL_Y = 3.66

    # --- 1. Hillside Footing Skirt, Flush Concrete Slabs, & Interior Ceiling ---
    b.box((0.0, -0.275, 0.0), (10.00, 0.55, 8.50), m["stone_trim"], solid=True)
    b.box((XC, FLOOR_Y / 2.0, 0.0), (X1 - X0, FLOOR_Y, Z_PORCH - Z_BACK), m["concrete"], solid=True)
    b.box((0.5 * (X1 + X_PAD1), 0.03, ZC), (X_PAD1 - X1, 0.06, Z_FRONT - Z_BACK), m["concrete_dark"], solid=True)
    b.box((XC, CEIL_Y + 0.04, ZC), ((X1 - X0) - WT * 1.8, 0.08, (Z_FRONT - Z_BACK) - WT * 1.8), m["interior_ceil"])

    # --- 2. Outer Walls (Quarry-Stone Plinth + Water Table + Barn-Red Timber) ---
    z_fw = Z_FRONT - WT / 2.0
    z_rw = Z_BACK + WT / 2.0
    x_ww = X0 + WT / 2.0
    x_ew = X1 - WT / 2.0

    # Front wall (+Z): door (-0.90, 1.60 x 2.25), west win (-3.92, 1.04 x 1.08), east win (+2.12, 1.04 x 1.08)
    front_door_gap = [(XC, 1.60, FLOOR_Y, FLOOR_Y + 2.25)]
    front_all_gaps = [
        (XC, 1.60, FLOOR_Y, FLOOR_Y + 2.25),
        (-3.92, 1.04, 0.96, 2.04),
        (2.12, 1.04, 0.96, 2.04),
    ]
    b.wall("x", z_fw, X0, X1, PLINTH_Y, m["stone_plinth"], gaps=front_door_gap, thick=WT, bottom=FLOOR_Y, solid=True)
    b.wall("x", z_fw, X0, X1, EAVE_Y, m["barn_red"], gaps=front_all_gaps, thick=WT, bottom=PLINTH_Y, solid=True)
    b.box((-3.36, PLINTH_Y + 0.03, Z_FRONT + 0.01), (3.32, 0.06, 0.08), m["stone_trim"])
    b.box((1.56, PLINTH_Y + 0.03, Z_FRONT + 0.01), (3.32, 0.06, 0.08), m["stone_trim"])

    # Rear wall (-Z): loading bay (-0.90, 2.20 x 2.35), west win (-3.56, 1.04 x 1.08), east win (+1.76, 1.04 x 1.08)
    rear_door_gap = [(XC, 2.20, FLOOR_Y, FLOOR_Y + 2.35)]
    rear_all_gaps = [
        (XC, 2.20, FLOOR_Y, FLOOR_Y + 2.35),
        (-3.56, 1.04, 0.96, 2.04),
        (1.76, 1.04, 0.96, 2.04),
    ]
    b.wall("x", z_rw, X0, X1, PLINTH_Y, m["stone_plinth"], gaps=rear_door_gap, thick=WT, bottom=FLOOR_Y, solid=True)
    b.wall("x", z_rw, X0, X1, EAVE_Y, m["barn_red"], gaps=rear_all_gaps, thick=WT, bottom=PLINTH_Y, solid=True)
    b.box((-3.51, PLINTH_Y + 0.03, Z_BACK - 0.01), (3.02, 0.06, 0.08), m["stone_trim"])
    b.box((1.71, PLINTH_Y + 0.03, Z_BACK - 0.01), (3.02, 0.06, 0.08), m["stone_trim"])

    # West wall (-X): two windows at z = -2.36 and z = +0.54
    z_s0, z_s1 = Z_BACK + WT, Z_FRONT - WT
    west_gaps = [(-2.36, 1.04, 0.96, 2.04), (0.54, 1.04, 0.96, 2.04)]
    b.wall("z", x_ww, z_s0, z_s1, PLINTH_Y, m["stone_plinth"], thick=WT, bottom=FLOOR_Y, solid=True)
    b.wall("z", x_ww, z_s0, z_s1, EAVE_Y, m["barn_red"], gaps=west_gaps, thick=WT, bottom=PLINTH_Y, solid=True)
    b.box((X0 - 0.01, PLINTH_Y + 0.03, ZC), (0.08, 0.06, Z_FRONT - Z_BACK + 0.04), m["stone_trim"])

    # East wall (+X): clerestory window at z = +0.94 (clear of silo auger at z = -2.10)
    east_gaps = [(0.94, 1.04, 1.25, 2.15)]
    b.wall("z", x_ew, z_s0, z_s1, PLINTH_Y, m["stone_plinth"], thick=WT, bottom=FLOOR_Y, solid=True)
    b.wall("z", x_ew, z_s0, z_s1, EAVE_Y, m["barn_red"], gaps=east_gaps, thick=WT, bottom=PLINTH_Y, solid=True)
    b.box((X1 + 0.01, PLINTH_Y + 0.03, ZC), (0.08, 0.06, Z_FRONT - Z_BACK + 0.04), m["stone_trim"])

    # Exterior cream corner trim boards & key vertical board-and-batten ribs
    bh = EAVE_Y - (PLINTH_Y + 0.06)
    by = 0.5 * (PLINTH_Y + 0.06 + EAVE_Y)
    for cx in (X0, X1):
        for cz in (Z_BACK, Z_FRONT):
            sx = -0.02 if cx == X0 else 0.02
            sz = -0.02 if cz == Z_BACK else 0.02
            b.box((cx + sx, by, cz + sz), (0.14, bh, 0.14), m["cream_trim"])
    for bx in (-3.14, -2.74, 0.90, 2.86):
        b.box((bx, by, Z_FRONT + 0.02), (0.055, bh, 0.04), m["barn_red_dark"])
    for bx in (-2.60, 0.72):
        b.box((bx, by, Z_BACK - 0.02), (0.055, bh, 0.04), m["barn_red_dark"])
    for bz in (-1.35, -0.45):
        b.box((X0 - 0.02, by, bz), (0.04, bh, 0.055), m["barn_red_dark"])
    for bz in (-1.30, -0.30):
        b.box((X1 + 0.02, by, bz), (0.04, bh, 0.055), m["barn_red_dark"])

    # Crisp 4-pane cream-trimmed windows
    add_window_4pane(b, -3.92, 1.50, z_fw, 1.04, 1.08, WT, "z", m["cream_trim"], m["glass"])
    add_window_4pane(b, 2.12, 1.50, z_fw, 1.04, 1.08, WT, "z", m["cream_trim"], m["glass"])
    add_window_4pane(b, -3.56, 1.50, z_rw, 1.04, 1.08, WT, "z", m["cream_trim"], m["glass"])
    add_window_4pane(b, 1.76, 1.50, z_rw, 1.04, 1.08, WT, "z", m["cream_trim"], m["glass"])
    add_window_4pane(b, x_ww, 1.50, -2.36, 1.04, 1.08, WT, "x", m["cream_trim"], m["glass"])
    add_window_4pane(b, x_ww, 1.50, 0.54, 1.04, 1.08, WT, "x", m["cream_trim"], m["glass"])
    add_window_4pane(b, x_ew, 1.70, 0.94, 1.04, 0.90, WT, "x", m["cream_trim"], m["glass"])

    # Doorway exterior cream casing trim (proud on outside face only — zero jamb z-fighting)
    b.box((-1.74, 1.165, Z_FRONT + 0.02), (0.08, 2.25, 0.04), m["cream_trim"])
    b.box((-0.06, 1.165, Z_FRONT + 0.02), (0.08, 2.25, 0.04), m["cream_trim"])
    b.box((XC, 2.33, Z_FRONT + 0.02), (1.76, 0.08, 0.04), m["cream_trim"])
    b.box((-2.04, 1.215, Z_BACK - 0.02), (0.08, 2.35, 0.04), m["cream_trim"])
    b.box((0.24, 1.215, Z_BACK - 0.02), (0.08, 2.35, 0.04), m["cream_trim"])
    b.box((XC, 2.43, Z_BACK - 0.02), (2.36, 0.08, 0.04), m["cream_trim"])

    # Overhead barn-door steel rail + twin open leaves parked clear of door & windows
    b.box((XC, 2.40, Z_FRONT + 0.06), (3.44, 0.06, 0.06), m["iron"])
    for dx in (-2.14, 0.34):
        b.box((dx, 1.19, Z_FRONT + 0.06), (0.76, 2.22, 0.055), m["barn_red_dark"])
        for ry in (0.12, 1.19, 2.26):
            b.box((dx, ry, Z_FRONT + 0.085), (0.76, 0.07, 0.04), m["cream_trim"])
        b.box((dx, 2.34, Z_FRONT + 0.09), (0.28, 0.16, 0.045), m["iron"])

    # Blank community farm-swap notice board (`sign_panel`) east of right sliding door
    b.box((1.16, 1.50, Z_FRONT + 0.03), (0.68, 0.86, 0.05), m["oak_worn"])
    b.box((1.16, 1.50, Z_FRONT + 0.052), (0.58, 0.76, 0.04), m["sign_panel"])

    # Twin iron porch lamps flanking entrance
    for lx in (-2.10, 0.30):
        b.box((lx, 2.62, Z_FRONT + 0.16), (0.20, 0.08, 0.20), m["iron"])
        b.box((lx, 2.55, Z_FRONT + 0.16), (0.10, 0.09, 0.10), m["lamp_amber"])

    # --- 3. Main Gable Roof, Attic Vents, & Front Hoist Gable Dormer ---
    b.gable((XC, EAVE_Y, ZC), (X1 - X0, Z_FRONT - Z_BACK), RIDGE_Y - EAVE_Y,
            m["roof_galv"], ridge="x", ends=m["barn_red"], solid=True)

    slope = (RIDGE_Y - EAVE_Y) / (Z_FRONT - ZC)
    z_ov0, z_ov1 = Z_BACK - 0.28, Z_FRONT + 0.28
    y_ov = EAVE_Y - 0.28 * slope
    rt = 0.11
    b.slab([(X0 - 0.28, ZC), (X1 + 0.28, ZC), (X1 + 0.28, z_ov1), (X0 - 0.28, z_ov1)],
           y_ov, RIDGE_Y + rt, m["roof_galv"], solid=False,
           bottom_y=[RIDGE_Y, RIDGE_Y, y_ov, y_ov],
           top_y=[RIDGE_Y + rt, RIDGE_Y + rt, y_ov + rt, y_ov + rt])
    b.slab([(X0 - 0.28, z_ov0), (X1 + 0.28, z_ov0), (X1 + 0.28, ZC), (X0 - 0.28, ZC)],
           y_ov, RIDGE_Y + rt, m["roof_galv"], solid=False,
           bottom_y=[y_ov, y_ov, RIDGE_Y, RIDGE_Y],
           top_y=[y_ov + rt, y_ov + rt, RIDGE_Y + rt, RIDGE_Y + rt])
    b.box((XC, RIDGE_Y + rt + 0.035, ZC), ((X1 - X0) + 0.62, 0.09, 0.20), m["roof_dark"])

    # Standing-seam galvanized roof ribs
    for rx in (-4.40, -3.00, -1.60, -0.20, 1.20, 2.60):
        b.beam((rx, RIDGE_Y + rt + 0.02, ZC), (rx, y_ov + rt + 0.02, z_ov0), 0.045, 0.045, m["roof_dark"])
        if rx < -2.35 or rx > 0.55:
            b.beam((rx, RIDGE_Y + rt + 0.02, ZC), (rx, y_ov + rt + 0.02, z_ov1), 0.045, 0.045, m["roof_dark"])

    # West & East gable louver vents
    for gx in (X0 - 0.02, X1 + 0.02):
        b.box((gx, 4.78, ZC), (0.06, 0.58, 0.58), m["cream_trim"])
        b.box((gx + (-0.015 if gx < 0 else 0.015), 4.78, ZC), (0.04, 0.46, 0.46), m["iron"])

    # Front hoist gable dormer (centered on XC = -0.90, width 2.60 m: -2.20..+0.40)
    dx0, dx1 = XC - 1.30, XC + 1.30
    d_eave, d_ridge = 4.95, 5.92
    b.box((XC, 0.5 * (EAVE_Y + d_eave), 0.5 * (ZC + Z_FRONT)), (dx1 - dx0, d_eave - EAVE_Y, Z_FRONT - ZC), m["barn_red"], solid=True)
    b.gable((XC, d_eave, 0.5 * (ZC + Z_FRONT)), (dx1 - dx0, Z_FRONT - ZC), d_ridge - d_eave,
            m["roof_galv"], ridge="z", ends=m["barn_red"], solid=True)
    d_slope = (d_ridge - d_eave) / 1.30
    dx_ov0, dx_ov1 = dx0 - 0.24, dx1 + 0.24
    dy_ov = d_eave - 0.24 * d_slope
    z_d1 = Z_FRONT + 0.58
    b.slab([(dx_ov0, ZC), (XC, ZC), (XC, z_d1), (dx_ov0, z_d1)],
           dy_ov, d_ridge + 0.10, m["roof_galv"], solid=False,
           bottom_y=[dy_ov, d_ridge, d_ridge, dy_ov],
           top_y=[dy_ov + 0.10, d_ridge + 0.10, d_ridge + 0.10, dy_ov + 0.10])
    b.slab([(XC, ZC), (dx_ov1, ZC), (dx_ov1, z_d1), (XC, z_d1)],
           dy_ov, d_ridge + 0.10, m["roof_galv"], solid=False,
           bottom_y=[d_ridge, dy_ov, dy_ov, d_ridge],
           top_y=[d_ridge + 0.10, dy_ov + 0.10, dy_ov + 0.10, d_ridge + 0.10])
    b.box((XC, d_ridge + 0.13, 0.5 * (ZC + z_d1)), (0.18, 0.08, (z_d1 - ZC) + 0.06), m["roof_dark"])

    # Dormer loft hay-doors, projecting timber hoist beam, & cast-iron pulley
    b.box((XC, 4.46, Z_FRONT + 0.035), (1.12, 1.20, 0.06), m["cream_trim"])
    b.box((XC, 4.46, Z_FRONT + 0.055), (0.98, 1.06, 0.05), m["barn_red_dark"])
    b.box((XC, 4.46, Z_FRONT + 0.07), (0.045, 1.06, 0.04), m["cream_trim"])
    b.box((XC, 5.42, Z_FRONT + 0.44), (0.16, 0.16, 0.94), m["oak_worn"])
    b.box((XC, 5.26, Z_FRONT + 0.78), (0.08, 0.22, 0.08), m["iron"])
    add_frustum(b, (XC - 0.035, 5.10, Z_FRONT + 0.78), (XC + 0.035, 5.10, Z_FRONT + 0.78), 0.14, 0.14, 8, m["iron"])
    b.box((XC, 4.62, Z_FRONT + 0.78), (0.04, 0.66, 0.04), m["sack_tan"])

    # --- 4. Covered Front Porch (+Z), Posts, Lean-To Roof, & Main Blank Fascia Sign ---
    for px in (-4.84, -2.15, 0.35, 3.04):
        b.box((px, 0.25, Z_PORCH - 0.15), (0.28, 0.42, 0.28), m["stone_plinth"], solid=True)
        b.box((px, 1.57, Z_PORCH - 0.15), (0.16, 2.22, 0.16), m["cream_trim"], solid=True)

    b.box((XC, 2.74, Z_PORCH - 0.15), (X1 - X0, 0.18, 0.18), m["cream_trim"], solid=True)
    b.slab([(X0 - 0.16, Z_FRONT - 0.04), (X1 + 0.16, Z_FRONT - 0.04),
            (X1 + 0.16, Z_PORCH + 0.14), (X0 - 0.16, Z_PORCH + 0.14)],
           2.82, 3.46, m["roof_galv"], solid=True,
           bottom_y=[3.36, 3.36, 2.82, 2.82],
           top_y=[3.46, 3.46, 2.92, 2.92])
    b.box((XC, 2.85, Z_PORCH + 0.14), ((X1 - X0) + 0.34, 0.14, 0.05), m["cream_trim"])
    b.box((XC, 3.04, Z_PORCH + 0.16), (4.72, 0.62, 0.055), m["cream_trim"])
    b.box((XC, 3.04, Z_PORCH + 0.19), (4.56, 0.50, 0.045), m["sign_panel"])

    # --- 5. East-Side Galvanized Bulk-Feed Hopper Bin, Auger Tube, & Fencing Rack ---
    bx_silo, bz_silo = 4.10, -2.10
    leg_r = 0.72
    leg_pts = []
    for k in range(4):
        ang = math.radians(45 + 90 * k)
        lx = bx_silo + leg_r * math.cos(ang)
        lz = bz_silo + leg_r * math.sin(ang)
        leg_pts.append((lx, lz))
        b.box((lx, 0.90, lz), (0.08, 1.68, 0.08), m["iron"], solid=True)
    for k in range(4):
        p0, p1 = leg_pts[k], leg_pts[(k + 1) % 4]
        b.beam((p0[0], 0.65, p0[1]), (p1[0], 0.65, p1[1]), 0.045, 0.045, m["iron"])

    # Conical hopper, boot, red slide-gate lever, ribbed cylinder drum (10-seg), conical cap
    add_frustum(b, (bx_silo, 0.92, bz_silo), (bx_silo, 1.72, bz_silo), 0.16, 0.86, 10, m["silo_steel"], solid=False)
    b.box((bx_silo, 0.80, bz_silo), (0.28, 0.24, 0.28), m["iron"], solid=True)
    b.box((bx_silo, 0.82, bz_silo + 0.24), (0.05, 0.05, 0.28), m["truck_red"])
    add_frustum(b, (bx_silo, 1.72, bz_silo), (bx_silo, 4.30, bz_silo), 0.86, 0.86, 10, m["silo_steel"], solid=True)
    for ry in (2.56, 3.44):
        add_frustum(b, (bx_silo, ry - 0.025, bz_silo), (bx_silo, ry + 0.025, bz_silo), 0.895, 0.895, 10, m["silo_ring"])
    add_frustum(b, (bx_silo, 4.30, bz_silo), (bx_silo, 4.98, bz_silo), 0.91, 0.15, 10, m["silo_steel"], solid=False)
    add_frustum(b, (bx_silo, 4.98, bz_silo), (bx_silo, 5.10, bz_silo), 0.16, 0.16, 8, m["silo_ring"])

    # Front steel maintenance ladder on bin
    lz_lad = bz_silo + 0.91
    b.box((bx_silo - 0.18, 2.38, lz_lad), (0.04, 3.85, 0.04), m["iron"])
    b.box((bx_silo + 0.18, 2.38, lz_lad), (0.04, 3.85, 0.04), m["iron"])
    for rung_i in range(6):
        b.box((bx_silo, 0.82 + rung_i * 0.62, lz_lad), (0.36, 0.036, 0.036), m["iron"])

    # Galvanized auger pipe entering east wall
    add_frustum(b, (bx_silo - 0.10, 0.86, bz_silo), (X1 - 0.04, 2.40, bz_silo), 0.075, 0.075, 6, m["silo_steel"])
    b.box((X1 + 0.02, 2.40, bz_silo), (0.10, 0.30, 0.30), m["iron"])

    # East salt-block pallet, woven-wire fencing rolls, & cantilevered rain hood
    b.box((4.08, 0.12, 1.05), (1.24, 0.12, 1.56), m["pallet_wood"], solid=True)
    b.box((3.82, 0.30, 0.68), (0.50, 0.24, 0.48), m["salt_pink"])
    b.box((3.84, 0.54, 0.68), (0.28, 0.24, 0.28), m["salt_pink"])
    for fx, fz in ((3.78, 1.48), (4.30, 1.48), (4.36, 0.72)):
        add_frustum(b, (fx, 0.18, fz), (fx, 1.18, fz), 0.21, 0.21, 8, m["wire_galv"], solid=True)
    b.slab([(X1 - 0.02, 0.08), (4.86, 0.08), (4.86, 2.08), (X1 - 0.02, 2.08)],
           2.52, 2.95, m["roof_galv"], solid=False,
           bottom_y=[2.86, 2.52, 2.52, 2.86],
           top_y=[2.95, 2.61, 2.61, 2.95])
    for bz_br in (0.18, 1.96):
        b.beam((X1 + 0.02, 2.22, bz_br), (4.48, 2.62, bz_br), 0.08, 0.08, m["oak_worn"])

    # --- 6. Front Porch Props (Feed Pallet, Hand Truck, Cedar Bench with Stanchions) ---
    b.box((-3.55, 0.10, 3.18), (1.38, 0.12, 0.88), m["pallet_wood"], solid=True)
    add_sack_stack(b, -3.90, 3.18, 0.16, 3, (m["sack_tan"], m["sack_cream"], m["sack_sage"]))
    add_sack_stack(b, -3.20, 3.18, 0.16, 2, (m["sack_cream"], m["sack_tan"]))

    # Red two-wheel steel hand truck leaning cleanly beside west porch pier
    b.box((-2.60, 0.08, 2.88), (0.44, 0.04, 0.26), m["truck_red"], solid=True)
    for hx in (-2.78, -2.42):
        b.beam((hx, 0.10, 2.76), (hx, 1.26, 2.58), 0.04, 0.04, m["truck_red"])
        add_frustum(b, (hx - 0.03, 0.14, 2.70), (hx + 0.03, 0.14, 2.70), 0.11, 0.11, 6, m["iron"])
    for hy, hz in ((0.55, 2.69), (1.05, 2.62)):
        b.box((-2.60, hy, hz), (0.38, 0.04, 0.04), m["truck_red"])

    # East porch grounded cedar waiting bench with vertical backrest stanchions
    bx_b, bz_b = 1.85, 3.18
    for lx in (bx_b - 0.68, bx_b + 0.68):
        b.box((lx, 0.24, bz_b), (0.07, 0.40, 0.44), m["iron"], solid=True)
        b.box((lx, 0.66, bz_b - 0.20), (0.06, 0.48, 0.06), m["iron"])
    b.box((bx_b, 0.46, bz_b), (1.62, 0.05, 0.40), m["cedar"], solid=True)
    b.box((bx_b, 0.76, bz_b - 0.16), (1.62, 0.28, 0.05), m["cedar"])

    # --- 7. Interior Fixtures & Three Usable Things ---
    b.box((-4.08, 0.10, -2.00), (1.15, 0.12, 2.10), m["pallet_wood"], solid=True)
    add_sack_stack(b, -4.08, -2.55, 0.16, 3, (m["sack_tan"], m["sack_sage"], m["sack_cream"]))
    add_sack_stack(b, -4.08, -1.45, 0.16, 3, (m["sack_cream"], m["sack_tan"], m["sack_sage"]))

    b.box((-4.08, 0.10, 0.65), (1.15, 0.12, 1.85), m["pallet_wood"], solid=True)
    add_sack_stack(b, -4.08, 0.15, 0.16, 3, (m["sack_sage"], m["sack_tan"], m["sack_cream"]))
    add_sack_stack(b, -4.08, 1.12, 0.16, 2, (m["sack_tan"], m["sack_cream"]))

    # Three galvanized bulk-grain scoop bins along NW interior wall
    for gx in (-3.45, -2.85, -2.25):
        b.box((gx, 0.50, -3.58), (0.52, 0.92, 0.56), m["silo_steel"], solid=True)
        b.box((gx, 0.99, -3.58), (0.56, 0.06, 0.60), m["silo_ring"])

    # USABLE #1: Cast-iron platform sack scale (-2.55, +0.95)
    sx, sz = -2.55, 0.95
    b.box((sx, 0.11, sz), (0.84, 0.14, 0.86), m["iron"], solid=True)
    b.box((sx, 0.19, sz), (0.74, 0.04, 0.76), m["oak_worn"])
    b.box((sx - 0.34, 0.78, sz), (0.10, 1.24, 0.12), m["iron"], solid=True)
    b.box((sx - 0.24, 1.38, sz), (0.44, 0.08, 0.16), m["iron"])
    b.box((sx - 0.14, 1.38, sz + 0.09), (0.46, 0.045, 0.04), m["brass"])
    b.box((sx + 0.04, 0.29, sz), (0.48, 0.16, 0.34), m["sack_tan"])

    # East worn-oak order & weigh-ticket counter (+1.40, +0.20)
    b.box((1.40, 0.49, 0.20), (0.68, 0.90, 2.30), m["oak_worn"], solid=True)
    b.box((1.40, 0.96, 0.20), (0.76, 0.06, 2.38), m["cedar"])
    b.box((1.42, 1.12, 0.85), (0.38, 0.26, 0.42), m["iron"])
    b.box((1.36, 1.01, -0.35), (0.32, 0.04, 0.44), m["sign_panel"])

    # East wall pine seed-packet & barn-supply shelving
    for sz_post in (-1.35, 1.55):
        b.box((2.64, 1.06, sz_post), (0.42, 2.04, 0.06), m["oak_worn"], solid=True)
    for sy in (0.44, 1.10, 1.76):
        b.box((2.64, sy, 0.10), (0.42, 0.05, 2.94), m["pallet_wood"])
    for sy in (0.62, 1.28):
        b.box((2.64, sy, -0.55), (0.32, 0.26, 0.95), m["sack_sage"])
        b.box((2.64, sy, 0.78), (0.32, 0.26, 0.95), m["truck_red"])

    # USABLE #2 (interior spout): Bulk-feed auger discharge spout & catch bin
    b.box((2.74, 2.25, -2.10), (0.36, 0.42, 0.36), m["silo_steel"], solid=True)
    b.beam((2.68, 2.05, -2.10), (2.54, 1.38, -2.10), 0.16, 0.16, m["silo_steel"])
    b.box((2.54, 0.48, -2.10), (0.58, 0.88, 0.58), m["oak_worn"], solid=True)

    # USABLE #3 (One Note Different, 2030): County Soil-Probe Charging & Readout Cradle
    px_c, pz_c = 1.78, -3.55
    b.box((px_c, 0.54, pz_c), (0.82, 1.00, 0.46), m["slate_tech"], solid=True)
    b.box((px_c, 1.18, pz_c - 0.12), (0.78, 0.34, 0.18), m["slate_tech"])
    b.box((px_c, 1.18, pz_c - 0.02), (0.64, 0.22, 0.04), m["screen_teal"])
    for i in range(3):
        prx = px_c - 0.22 + i * 0.22
        b.box((prx, 1.38, pz_c + 0.10), (0.042, 0.62, 0.042), m["silo_steel"])
        b.box((prx, 1.71, pz_c + 0.10), (0.06, 0.06, 0.06), m["truck_red"])

    # Interior overhead hanging barn lamps
    for lz in (-2.20, 0.50):
        b.box((XC, 3.00, lz), (0.32, 0.08, 0.32), m["iron"])
        b.box((XC, 2.93, lz), (0.12, 0.09, 0.12), m["lamp_amber"])

    notes = (
        "Stanehollow Feed & Seed Mill (`stanehollow_feed_mill`, 10.0 x 8.5 m, +Z Station Street): "
        "barn-red vertical board-and-batten timber hall over Stanehollow quarry-stone plinth and "
        "hillside footing skirt, galvanized corrugated gable roof with front hay-hoist gable dormer, "
        "timber hoist beam and cast-iron pulley, step-free covered front porch with blank fascia "
        "`sign_panel` and community notice board, open 1.60 x 2.25 m front sliding barn doorway and "
        "open 2.20 x 2.35 m rear loading bay, east-side elevated galvanized bulk-feed hopper bin with "
        "auger tube, ladder, and salt-block/fencing rack, plus walkable interior (cast-iron platform "
        "sack scale, bulk grain scoop bins, feed-sack pallets, oak counter, seed shelving, and 2030 "
        "county soil-probe charging cradle). `solid-colonly` covers walls, roof, bin & fixtures."
    )
    return b.done(notes)


if __name__ == "__main__":
    build()
