"""Standing List Round 23 (3/4, Stanehollow): 1872 Quarry Branch Railway Signal Box (`stanehollow_signal_box`).

Design sheet: `staging/gemini/design_stanehollow_signal_box.md`.
Canonical lore (`mods/base/lore/city.md:656-668`): Victorian quarry-stone and painted-timber
branch railway signal box controlling the junction between Station Street's branch depot and
the Old Hole quarry siding — coursed limestone lower locking room with quoins & trackside steel
point-rodding channels, walkable 18-step rear exterior timber stair (0.170 m risers) up to a
covered west entry porch & open cabin door, overhanging cream-and-railway-green panoramic glazed
upper cabin with a 10-lever color-coded mechanical interlocking frame inside, pitched Welsh-slate
roof with twin finials & brick stove chimney, and blank trackside/east box nameboards (`sign_panel`).

Key dimensions:
  - Overall: ~9.60 m wide (x = -5.10..+4.50 m) x 6.40 m deep (z = -3.60..+2.80 m)
    x 8.80 m tall to brick stove chimney pot.
  - Lower limestone locking room: 7.20 x 4.60 m (x = -3.60..+3.60 m, z = -2.30..+2.30 m), y = 0..3.06 m.
  - Upper overhanging timber cabin: 7.44 x 4.84 m (y = 3.06..5.85 m), Welsh-slate ridge y = 7.85 m.
  - Walkable stair: 18 steps (0.170 m rise x 0.28 m tread) along -Z up to covered -X cabin porch.
  - Two parts: `stanehollow_signal_box` + `solid-colonly`.

Run with:  python3 art/build.py stanehollow_signal_box
Check:     python3 tools/model_holes.py stanehollow_signal_box
Writes mods/base/models/stanehollow_signal_box.glb and art/data/stanehollow_signal_box.json.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "stone": "#878176",          # coursed grey Stanehollow quarry limestone locking room
    "stone_dark": "#625e55",     # plinth & under-rodding shadow
    "stone_dressed": "#b8b2a3",  # alternating corner quoins, lintels & window sills
    "cream": "#ece6d6",          # Victorian railway cream cabin waist, mullions & bargeboards
    "rail_green": "#224a38",     # heritage railway-green cabin framing, fascia & doors
    "slate": "#3b4249",          # heavy Welsh-slate pitched main & porch roofs
    "brick": "#8e4839",          # rear-east cabin stove chimney stack
    "timber": "#835f3e",         # walkable exterior stair treads, porch & cabin floorboards
    "timber_dark": "#523a25",    # stair stringers, block-instrument desk & corbel brackets
    "iron": "#282c31",           # trackside signal point rodding, lever rack, stove & rails
    "lever_red": "#b23128",      # home/stop mechanical signal levers
    "lever_yellow": "#d8a630",   # distant mechanical signal levers
    "lever_blue": "#2b5c8a",     # facing-point lock mechanical levers
    "glass": "#83a7b2",          # continuous panoramic wrap-around cabin glazing
    "lamp": "#f8e8ad",           # warm hanging cabin lamp & porch bulkhead light
    "sign_panel": "#f4efe2",     # blank railway-standard signal box nameboards
}

HW = 3.60                        # 7.20 m lower stone locking room length (x = -3.60..+3.60 m)
HD = 2.30                        # 4.60 m lower stone locking room depth (z = -2.30..+2.30 m)
Y_CAB = 3.06                     # upper signalman's cabin floor (18 x 0.170 m risers!)
CAB_HW = 3.74                    # slight Victorian timber overhang (+0.14 m all round)
CAB_HD = 2.44
Y_WAIST = 4.18                   # sill of continuous wrap-around panoramic cabin windows
Y_EAVE = 5.85                    # eaves of main Welsh-slate roof
Y_RIDGE = 7.80                   # main ridge peak


def add_prism_yz_x(b, pts_zy, x0, x1, mat):
    """Extrude a 2D (z, y) polygon along X from x0 to x1 (shared vertices)."""
    r0 = [b.seen._v(*bl((x0, py, pz))) for pz, py in pts_zy]
    r1 = [b.seen._v(*bl((x1, py, pz))) for pz, py in pts_zy]
    slot = b.seen._slot(mat)
    b.seen.bm.faces.new(list(reversed(r0))).material_index = slot
    b.seen.bm.faces.new(r1).material_index = slot
    n = len(pts_zy)
    for i in range(n):
        j = (i + 1) % n
        b.seen.bm.faces.new([r0[i], r0[j], r1[j], r1[i]]).material_index = slot


def add_prism_xy_z(b, pts_xy, z0, z1, mat):
    """Extrude a 2D (x, y) polygon along Z from z0 to z1 (shared vertices)."""
    r0 = [b.seen._v(*bl((px, py, z0))) for px, py in pts_xy]
    r1 = [b.seen._v(*bl((px, py, z1))) for px, py in pts_xy]
    slot = b.seen._slot(mat)
    b.seen.bm.faces.new(list(reversed(r0))).material_index = slot
    b.seen.bm.faces.new(r1).material_index = slot
    n = len(pts_xy)
    for i in range(n):
        j = (i + 1) % n
        b.seen.bm.faces.new([r0[i], r0[j], r1[j], r1[i]]).material_index = slot


def add_roof_slope_x(b, x0, x1, z_a, y_a, z_b, y_b, thick, mat):
    """Sloped Welsh-slate roof slab spanning Z from (z_a, y_a) to (z_b, y_b), extruded along X."""
    dz, dy = z_b - z_a, y_b - y_a
    L = math.hypot(dz, dy)
    nz, ny = -dy / L * thick, dz / L * thick
    if ny < 0:
        nz, ny = -nz, -ny
    pts = [(z_a, y_a), (z_b, y_b), (z_b + nz, y_b + ny), (z_a + nz, y_a + ny)]
    add_prism_yz_x(b, pts, x0, x1, mat)


def add_sloped_bar_x(b, x0, y0, x1, y1, z, thick, mat):
    """Sloped stair stringer or handrail bar in XY plane at fixed Z (shared vertices)."""
    dx, dy = x1 - x0, y1 - y0
    L = math.hypot(dx, dy)
    nx, ny = -dy / L * (thick * 0.5), dx / L * (thick * 0.5)
    pts = [(x0 - nx, y0 - ny), (x1 - nx, y1 - ny), (x1 + nx, y1 + ny), (x0 + nx, y0 + ny)]
    add_prism_xy_z(b, pts, z - thick * 0.5, z + thick * 0.5, mat)


def build():
    oc.reset()
    m = {}
    for role, col in COLOURS.items():
        if role in ("glass", "lamp"):
            rough = 0.18
        elif role in ("rail_green", "lever_red", "lever_yellow", "lever_blue", "sign_panel"):
            rough = 0.44
        else:
            rough = 0.86
        m[role] = oc.mat(role, col, rough=rough)

    b = Build("stanehollow_signal_box", solid_name="solid-colonly")
    b.first = m["stone"]

    # --- 1. Coursed Quarry-Limestone Lower Locking Room (y = 0.00..3.06 m) ---
    b.box((0.0, Y_CAB * 0.5, 0.0), (HW * 2.0, Y_CAB, HD * 2.0), m["stone"])
    b.box((0.0, 0.20, 0.0), (HW * 2.0 + 0.10, 0.40, HD * 2.0 + 0.10), m["stone_dark"])
    b.hit((0.0, Y_CAB * 0.5, 0.0), (HW * 2.0, Y_CAB, HD * 2.0))

    # Alternating dressed-limestone corner quoins on all 4 lower corners
    for cx, sx in ((-HW, -1.0), (HW, 1.0)):
        for cz, sz in ((-HD, -1.0), (HD, 1.0)):
            for k in range(6):
                qy = 0.54 + k * 0.44
                lx = 0.46 if (k % 2 == 0) else 0.26
                lz = 0.26 if (k % 2 == 0) else 0.46
                b.box((cx - sx * (lx * 0.5 - 0.03), qy, cz - sz * (lz * 0.5 - 0.03)),
                      (lx, 0.32, lz), m["stone_dressed"])

    # Trackside (+Z) Locking-Room Iron Signal Point-Rodding Channels & Small Barred Windows
    b.box((0.0, 0.36, HD + 0.28), (4.80, 0.16, 0.56), m["stone_dark"])
    for rx in (-1.90, -1.35, -0.80, -0.25, 0.30, 0.85, 1.40, 1.95):
        b.box((rx, 0.48, HD + 0.32), (0.05, 0.06, 0.68), m["iron"])     # steel mechanical point rods exiting box!
    b.box((0.0, 0.50, HD + 0.58), (4.50, 0.09, 0.12), m["iron"])        # roller crank guide trestle
    for wx in (-1.75, 1.75):
        b.box((wx, 1.92, HD + 0.025), (1.06, 0.88, 0.05), m["glass"])
        b.box((wx, 2.44, HD + 0.05), (1.36, 0.18, 0.12), m["stone_dressed"])
        b.box((wx, 1.42, HD + 0.06), (1.26, 0.12, 0.14), m["stone_dressed"])
        b.box((wx, 1.92, HD + 0.05), (0.045, 0.88, 0.04), m["cream"])
        b.box((wx, 1.92, HD + 0.05), (1.06, 0.045, 0.04), m["cream"])

    # Closed railway-green locking-room maintenance door on -Z east side (clear of stair bottom!)
    b.box((2.45, 1.04, -HD - 0.03), (0.98, 2.02, 0.07), m["rail_green"])
    b.box((2.45, 2.14, -HD - 0.05), (1.28, 0.20, 0.12), m["stone_dressed"])

    # --- 2. Overhanging Timber Signalman's Cabin Floor & Walkable Interior (y = 3.06..5.85 m) ---
    # Timber corbel brackets & overhanging cabin floor deck (y = 2.94..3.06 m)
    b.box((0.0, Y_CAB - 0.06, 0.0), (CAB_HW * 2.0, 0.12, CAB_HD * 2.0), m["timber"])
    b.hit((0.0, Y_CAB - 0.06, 0.0), (CAB_HW * 2.0, 0.12, CAB_HD * 2.0))
    for cx_b in (-3.2, -1.6, 0.0, 1.6, 3.2):
        for sz in (-1.0, 1.0):
            b.box((cx_b, Y_CAB - 0.22, sz * (HD + 0.08)), (0.14, 0.26, 0.22), m["timber_dark"])

    WT = 0.20
    WAIST_H = Y_WAIST - Y_CAB  # 1.12 m cream clapboard waist panels
    WIN_H = Y_EAVE - Y_WAIST - 0.24  # 1.43 m panoramic window band (y = 4.18..5.61 m)
    # Cabin corner posts & upper railway-green eave fascia beam
    for sx in (-1.0, 1.0):
        for sz in (-1.0, 1.0):
            b.box((sx * (CAB_HW - 0.10), Y_CAB + (Y_EAVE - Y_CAB) * 0.5, sz * (CAB_HD - 0.10)),
                  (0.22, Y_EAVE - Y_CAB, 0.22), m["rail_green"])
    b.box((0.0, Y_EAVE - 0.12, CAB_HD - 0.10), (CAB_HW * 2.0, 0.24, 0.20), m["rail_green"])
    b.box((0.0, Y_EAVE - 0.12, -CAB_HD + 0.10), (CAB_HW * 2.0, 0.24, 0.20), m["rail_green"])
    b.box((CAB_HW - 0.10, Y_EAVE - 0.12, 0.0), (0.20, 0.24, CAB_HD * 2.0), m["rail_green"])
    b.box((-CAB_HW + 0.10, Y_EAVE - 0.12, 0.0), (0.20, 0.24, CAB_HD * 2.0), m["rail_green"])

    # +Z Trackside Cabin Wall: cream waist + full-width panoramic 5-bay railway glazing!
    b.box((0.0, Y_CAB + WAIST_H * 0.5, CAB_HD - WT * 0.5), (CAB_HW * 2.0 - 0.20, WAIST_H, WT), m["cream"])
    b.box((0.0, Y_WAIST + 0.03, CAB_HD + 0.03), (CAB_HW * 2.0 + 0.08, 0.08, 0.16), m["rail_green"])  # windowsill
    b.box((0.0, Y_WAIST + WIN_H * 0.5, CAB_HD - 0.08), (CAB_HW * 2.0 - 0.40, WIN_H, 0.05), m["glass"])
    for mx in (-2.25, -0.75, 0.75, 2.25):
        b.box((mx, Y_WAIST + WIN_H * 0.5, CAB_HD - 0.06), (0.09, WIN_H, 0.12), m["cream"])
    b.box((0.0, Y_WAIST + WIN_H * 0.55, CAB_HD - 0.06), (CAB_HW * 2.0 - 0.40, 0.06, 0.09), m["cream"])
    b.hit((0.0, Y_CAB + 1.40, CAB_HD - WT * 0.5), (CAB_HW * 2.0, 2.80, WT + 0.04))

    # -Z Rear Cabin Wall: solid cream clapboard with 2 high rear windows
    b.box((0.0, Y_CAB + (Y_EAVE - Y_CAB) * 0.5, -CAB_HD + WT * 0.5),
          (CAB_HW * 2.0 - 0.20, Y_EAVE - Y_CAB, WT), m["cream"])
    for wx in (-1.65, 1.35):
        b.box((wx, Y_WAIST + 0.65, -CAB_HD - 0.02), (1.24, 1.12, 0.05), m["glass"])
        b.box((wx, Y_WAIST + 0.65, -CAB_HD - 0.04), (1.34, 0.06, 0.07), m["rail_green"])
        b.box((wx, Y_WAIST + 0.65, -CAB_HD - 0.04), (0.06, 1.18, 0.07), m["rail_green"])
    b.hit((0.0, Y_CAB + 1.40, -CAB_HD + WT * 0.5), (CAB_HW * 2.0, 2.80, WT + 0.04))

    # +X East Cabin End Wall: cream waist + full panoramic 3-bay end window overlooking the approaching track!
    b.box((CAB_HW - WT * 0.5, Y_CAB + WAIST_H * 0.5, 0.0), (WT, WAIST_H, CAB_HD * 2.0 - 0.20), m["cream"])
    b.box((CAB_HW + 0.03, Y_WAIST + 0.03, 0.0), (0.16, 0.08, CAB_HD * 2.0 + 0.08), m["rail_green"])
    b.box((CAB_HW - 0.08, Y_WAIST + WIN_H * 0.5, 0.0), (0.05, WIN_H, CAB_HD * 2.0 - 0.40), m["glass"])
    for mz in (-0.82, 0.82):
        b.box((CAB_HW - 0.06, Y_WAIST + WIN_H * 0.5, mz), (0.12, WIN_H, 0.09), m["cream"])
    b.box((CAB_HW - 0.06, Y_WAIST + WIN_H * 0.55, 0.0), (0.09, 0.06, CAB_HD * 2.0 - 0.40), m["cream"])
    b.hit((CAB_HW - WT * 0.5, Y_CAB + 1.40, 0.0), (WT + 0.04, 2.80, CAB_HD * 2.0))

    # -X West Cabin End Wall: OPEN 0.96 x 2.08 m cabin doorway at z = -1.35 m (off the west porch!) + front lookout window!
    # Doorway spans z = -1.83..-0.87 m; front window spans z = -0.60..+2.20 m
    b.box((-CAB_HW + WT * 0.5, Y_CAB + WAIST_H * 0.5, 0.78), (WT, WAIST_H, 3.30), m["cream"])
    b.box((-CAB_HW + WT * 0.5, Y_CAB + (Y_EAVE - Y_CAB) * 0.5, -2.14), (WT, Y_EAVE - Y_CAB, 0.60), m["cream"])
    b.box((-CAB_HW + WT * 0.5, Y_CAB + 2.08 + (Y_EAVE - (Y_CAB + 2.08)) * 0.5, -1.35),
          (WT, Y_EAVE - (Y_CAB + 2.08), 1.02), m["cream"])
    # Swung-open railway-green cabin door pinned inward inside cabin
    b.box((-CAB_HW + 0.56, Y_CAB + 1.02, -1.80), (0.86, 2.02, 0.06), m["rail_green"])
    # Panoramic front-west lookout window (z = -0.75..+2.20 m)
    b.box((-CAB_HW + 0.08, Y_WAIST + WIN_H * 0.5, 0.72), (0.05, WIN_H, 2.95), m["glass"])
    for mz in (-0.75, 0.72):
        b.box((-CAB_HW + 0.06, Y_WAIST + WIN_H * 0.5, mz), (0.12, WIN_H, 0.09), m["cream"])
    b.box((-CAB_HW + 0.06, Y_WAIST + WIN_H * 0.55, 0.72), (0.09, 0.06, 2.95), m["cream"])
    b.hit((-CAB_HW + WT * 0.5, Y_CAB + 1.40, 0.78), (WT + 0.04, 2.80, 3.30))

    # --- 3. Pitched Welsh-Slate Roof, Timber Gable Ends, Twin Victorian Finials & Brick Stove Chimney ---
    for gx in (-CAB_HW + 0.10, CAB_HW - 0.10):
        gable_pts = [(-CAB_HD, Y_EAVE), (CAB_HD, Y_EAVE), (0.0, Y_RIDGE)]
        add_prism_yz_x(b, gable_pts, gx - 0.10, gx + 0.10, m["cream"])
    OVER_X, OVER_Z = 0.42, 0.48
    slope_dy = (Y_RIDGE - Y_EAVE) / CAB_HD
    y_eave_out = Y_EAVE - slope_dy * OVER_Z
    add_roof_slope_x(b, -CAB_HW - OVER_X, CAB_HW + OVER_X, 0.0, Y_RIDGE, CAB_HD + OVER_Z, y_eave_out, 0.14, m["slate"])
    add_roof_slope_x(b, -CAB_HW - OVER_X, CAB_HW + OVER_X, -(CAB_HD + OVER_Z), y_eave_out, 0.0, Y_RIDGE, 0.14, m["slate"])
    b.box((0.0, Y_RIDGE + 0.14, 0.0), (CAB_HW * 2.0 + OVER_X * 2.0 + 0.04, 0.12, 0.22), m["slate"])
    # Crisp cream bargeboards & twin turned Victorian timber gable finials (top y = 8.55 m)
    for gx in (-CAB_HW - OVER_X + 0.05, CAB_HW + OVER_X - 0.05):
        add_roof_slope_x(b, gx - 0.04, gx + 0.04, 0.0, Y_RIDGE - 0.08, CAB_HD + OVER_Z, y_eave_out - 0.08, 0.14, m["cream"])
        add_roof_slope_x(b, gx - 0.04, gx + 0.04, -(CAB_HD + OVER_Z), y_eave_out - 0.08, 0.0, Y_RIDGE - 0.08, 0.14, m["cream"])
        b.box((gx, Y_RIDGE + 0.36, 0.0), (0.10, 0.78, 0.10), m["cream"])
        b.box((gx, Y_RIDGE + 0.72, 0.0), (0.16, 0.16, 0.16), m["rail_green"])

    # Slender Red-Brick Cabin Stove Chimney on Rear-East Corner (x = +3.10, z = -2.55, top y = 8.75 m)
    b.box((3.10, 4.30, -2.54), (0.64, 8.60, 0.56), m["brick"])
    b.box((3.10, 8.66, -2.54), (0.76, 0.12, 0.68), m["stone_dressed"])
    b.hit((3.10, 1.80, -2.54), (0.68, 3.60, 0.60))

    # --- 4. Walkable 18-Step Rear Timber Stair (-Z) & Covered West Entry Porch (-X) ---
    # 18 steps (0.170 m rise x 0.28 m tread = 5.04 m run from x = +1.44 down to -3.60 m, z = -3.48..-2.38 m)
    ST_Z0, ST_Z1 = -3.48, -2.38
    ST_ZC = (ST_Z0 + ST_Z1) * 0.5
    ST_W = ST_Z1 - ST_Z0  # 1.10 m clear stair width
    for i in range(18):
        ry = (i + 1) * 0.170
        sx1 = 1.44 - i * 0.28
        sx0 = sx1 - 0.28
        # Crisp plank tread & closed riser board
        b.box(((sx0 + sx1) * 0.5, ry - 0.03, ST_ZC), (0.30, 0.06, ST_W), m["timber"])
        b.hit(((sx0 + sx1) * 0.5, ry * 0.5, ST_ZC), (0.28, ry, ST_W))
    # Twin dark-timber stair stringer beams + support posts down to ground
    for sz_s in (ST_Z0 + 0.05, ST_Z1 - 0.05):
        add_sloped_bar_x(b, 1.44, 0.06, -3.60, Y_CAB - 0.06, sz_s, 0.22, m["timber_dark"])
    for px_s, py_s in ((-0.20, 1.00), (-1.90, 2.02), (-3.60, Y_CAB)):
        b.box((px_s, py_s * 0.5, ST_Z0 + 0.06), (0.14, py_s, 0.14), m["timber_dark"])
        b.box((px_s, 0.14, ST_Z0 + 0.06), (0.24, 0.28, 0.24), m["stone"])
    # Bilateral iron/timber handrails along stair (0.90 m above nosings)
    for sz_r in (ST_Z0 + 0.05, ST_Z1 - 0.05):
        add_sloped_bar_x(b, 1.44, 0.17 + 0.90, -3.60, Y_CAB + 0.90, sz_r, 0.055, m["iron"])
        for rx_p, ry_p in ((1.36, 0.17), (-0.30, 1.15), (-1.95, 2.15), (-3.60, Y_CAB)):
            b.box((rx_p, ry_p + 0.45, sz_r), (0.05, 0.90, 0.05), m["iron"])

    # Covered Upper Timber Entry Porch Landing at West End (x = -4.96..-3.60 m, z = -3.48..-0.72 m, y = 3.06 m)
    PR_X0, PR_X1 = -4.96, -3.60
    PR_Z0, PR_Z1 = -3.48, -0.72
    b.box(((PR_X0 + PR_X1) * 0.5, Y_CAB - 0.06, (PR_Z0 + PR_Z1) * 0.5),
          (PR_X1 - PR_X0, 0.12, PR_Z1 - PR_Z0), m["timber"])
    b.hit(((PR_X0 + PR_X1) * 0.5, Y_CAB - 0.06, (PR_Z0 + PR_Z1) * 0.5),
          (PR_X1 - PR_X0, 0.12, PR_Z1 - PR_Z0))
    # Two sturdy timber support posts rising from ground (y = 0) up to porch roof (y = 5.18 m)
    for pz_p in (PR_Z0 + 0.10, PR_Z1 - 0.10):
        b.box((PR_X0 + 0.10, 2.59, pz_p), (0.16, 5.18, 0.16), m["rail_green"])
        b.box((PR_X0 + 0.10, 0.18, pz_p), (0.28, 0.36, 0.28), m["stone"])
        b.hit((PR_X0 + 0.10, 1.60, pz_p), (0.26, 3.20, 0.26))
    # Porch guardrails along -X, -Z, and +Z edges (leaving stair entry at x = -3.60, z = -3.48..-2.38 open!)
    b.box((PR_X0 + 0.10, Y_CAB + 0.90, (PR_Z0 + PR_Z1) * 0.5), (0.06, 0.06, PR_Z1 - PR_Z0), m["iron"])
    b.box((PR_X0 + 0.10, Y_CAB + 0.48, (PR_Z0 + PR_Z1) * 0.5), (0.05, 0.05, PR_Z1 - PR_Z0), m["iron"])
    b.box(((PR_X0 + PR_X1) * 0.5, Y_CAB + 0.90, PR_Z0 + 0.06), (PR_X1 - PR_X0, 0.06, 0.06), m["iron"])
    b.box(((PR_X0 + PR_X1) * 0.5, Y_CAB + 0.90, PR_Z1 - 0.06), (PR_X1 - PR_X0, 0.06, 0.06), m["iron"])
    # Small pitched Welsh-slate porch canopy roof cleanly tucked under main roof eave (5.44 -> 5.14 m; 2.08 m+ headroom!)
    p_pts = [(PR_X1 + 0.04, 5.44), (PR_X0 - 0.18, 5.14), (PR_X0 - 0.18, 5.24), (PR_X1 + 0.04, 5.54)]
    add_prism_xy_z(b, p_pts, PR_Z0 - 0.14, PR_Z1 + 0.14, m["slate"])
    b.box((PR_X0 + 0.65, 5.06, -1.35), (0.24, 0.16, 0.24), m["lamp"])

    # --- 5. Signature Walkable Interior: 10-Lever Mechanical Interlocking Frame, Desk & Stove ---
    # Dark-iron quadrant lever frame along +Z trackside window (x = -2.30..+2.30 m, z = +1.35 m)
    b.box((0.0, Y_CAB + 0.44, 1.35), (4.60, 0.88, 0.54), m["iron"])
    LEVER_MATS = [m["lever_yellow"], m["lever_red"], m["lever_red"], m["iron"], m["lever_blue"],
                  m["iron"], m["lever_blue"], m["lever_red"], m["lever_red"], m["lever_yellow"]]
    for i, lmat in enumerate(LEVER_MATS):
        lx = -2.02 + i * 0.45
        b.box((lx, Y_CAB + 1.18, 1.35), (0.06, 0.72, 0.06), lmat)      # tall color-coded mechanical lever!
        b.box((lx, Y_CAB + 1.56, 1.35), (0.08, 0.12, 0.08), m["cream"])
    b.hit((0.0, Y_CAB + 0.60, 1.35), (4.68, 1.20, 0.60))

    # Signalman's oak block-instrument desk against rear wall + cast-iron potbelly stove in rear-east corner
    b.box((0.40, Y_CAB + 0.74, -1.78), (1.80, 0.08, 0.72), m["timber_dark"])
    for dx in (-0.78, 0.78):
        b.box((0.40 + dx, Y_CAB + 0.36, -1.78), (0.10, 0.72, 0.64), m["timber_dark"])
    b.box((0.40, Y_CAB + 1.02, -1.94), (0.46, 0.48, 0.28), m["timber"])  # brass-and-oak telegraph block instrument
    b.box((2.90, Y_CAB + 0.54, -1.80), (0.52, 1.04, 0.52), m["iron"])    # cast-iron potbelly cabin stove
    b.box((2.90, Y_CAB + 1.80, -1.80), (0.18, 1.60, 0.18), m["iron"])    # stovepipe into chimney flue
    b.box((0.0, Y_EAVE - 0.45, 0.0), (0.36, 0.20, 0.36), m["lamp"])      # warm hanging cabin lamp

    # --- 6. Blank Railway-Standard Box Nameboards (`sign_panel`) ---
    # Trackside +Z nameboard (`sign_panel`, 3.60 x 0.48 m) centered on cream cabin waist
    b.box((0.0, Y_CAB + 0.56, CAB_HD + 0.04), (3.78, 0.62, 0.07), m["rail_green"])
    b.box((0.0, Y_CAB + 0.56, CAB_HD + 0.08), (3.60, 0.48, 0.04), m["sign_panel"])
    # East +X approach small nameboard (`sign_panel`, 1.80 x 0.40 m)
    b.box((CAB_HW + 0.04, Y_CAB + 0.56, 0.0), (0.07, 0.52, 1.96), m["rail_green"])
    b.box((CAB_HW + 0.08, Y_CAB + 0.56, 0.0), (0.04, 0.40, 1.80), m["sign_panel"])

    # --- 7. Export & Previews ---
    notes = (
        "Standing List Round 23 (3/4): 1872 Stanehollow Quarry Branch Railway Signal Box "
        "(`stanehollow_signal_box`, ~9.60 x 6.40 x 8.80 m, +Z trackside front, 2 parts "
        "`stanehollow_signal_box` + `solid-colonly`, role `sign_panel`). Coursed quarry-limestone "
        "lower locking room with dressed quoins & trackside steel point-rodding channels; walkable "
        "18-step rear timber stair (0.170 m risers) up to a covered west entry porch & open cabin "
        "door; overhanging cream-and-railway-green panoramic glazed signal cabin containing a "
        "10-lever color-coded mechanical interlocking frame, telegraph block desk & cast-iron stove; "
        "pitched Welsh-slate roof with scalloped bargeboards, twin finials & brick chimney, plus "
        "blank trackside & east box nameboards (`sign_panel`)."
    )
    record = oc.export("stanehollow_signal_box", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    oc.preview("stanehollow_signal_box", record["size_m"],
               shots=(("front", 32, 16), ("back", 212, 16)),
               middle=bl((-0.40, 4.10, -0.30)))
    print(f"Built stanehollow_signal_box: {record['triangles']} tris, size_m={record['size_m']}")


if __name__ == "__main__":
    build()
