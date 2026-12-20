"""Standing List Round 23 (1/4, Tolvermill): 1842 Creek-Side Timber Sawmill (`mill_sawmill`).

Design sheet: `staging/gemini/design_mill_sawmill.md`.
Canonical lore (`mods/base/lore/city.md:585-604`): Water-powered heavy-timber lumber sawmill
on coursed creek-limestone piers downstream of the Tolvermill falls, featuring an open saw deck
(y = 0.68 m), west log-skid rollway stacked with pine logs, rail-mounted timber carriage &
1.35 m circular steel head-saw blade with overhead drive pulley, enclosed rear-east millwright's
tally cubby, east stickered golden-pine lumber drying stacks, front 4-step stair + rear 1:12
lumber-cart ramp, raised ridge louver monitor, and blank outer-eave mill signboard (`sign_panel`).

Key dimensions:
  - Overall: ~18.60 m wide (x = -9.30..+9.30 m) x 11.40 m deep (z = -5.70..+5.70 m)
    x 7.25 m tall to raised ridge monitor peak.
  - Main open shed: 12.40 x 8.40 m (x = -6.80..+5.60 m, z = -4.20..+4.20 m), saw deck y = 0.68 m,
    eaves y = 4.10 m, ridge y = 6.35 m.
  - Access: front 4-step timber stair (4 x 0.170 m risers) + rear 1:12 plank ramp (8.16 m run).
  - Two parts: `mill_sawmill` + `solid-colonly`.

Run with:  python3 art/build.py mill_sawmill
Check:     python3 tools/model_holes.py mill_sawmill
Writes mods/base/models/mill_sawmill.glb and art/data/mill_sawmill.json.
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
    "stone": "#8a857a",          # coursed creek-limestone piers & drying-yard sleepers
    "stone_cap": "#aba598",      # dressed stone pier caps
    "timber": "#7f5d3d",         # weathered heavy oak posts, trusses, braces & saw deck planks
    "timber_dark": "#523a25",    # tally office board-and-batten siding, carriage frame & rails
    "pine_fresh": "#d8b474",     # freshly sawn golden-pine lumber stacks & cant on carriage
    "log_bark": "#634c38",       # felled rough-bark pine logs on west rollway skids
    "roof_tin": "#7f878d",       # weathered galvanized-tin gable roof & monitor cap
    "roof_rib": "#656d73",       # standing-seam roof battens
    "steel": "#32373d",          # carriage tracks, drive wheel, saw husk & iron tie straps
    "steel_blade": "#c6ced4",    # bright gleaming 1.35 m circular head-saw steel blade
    "green": "#2b4d3a",          # heritage mill-green sign frame & tally office trim
    "glass": "#84a5b0",          # tally office lookout window
    "lamp": "#f8e8ad",           # warm hanging enamel shop lamps
    "sign_panel": "#f2ede0",     # blank outer-eave mill signboard
}

X0, X1 = -6.80, 5.60             # 12.40 m main open sawmill shed length
XC = (X0 + X1) * 0.5             # -0.60 m
Z0, Z1 = -4.20, 4.20             # 8.40 m main shed depth
Y_DECK = 0.68                    # heavy plank saw deck height (4 x 0.170 m risers)
Y_EAVE = 4.10                    # timber eave beam height
Y_RIDGE = 6.35                   # main gable ridge height
POST_XS = (-6.60, -3.55, -0.50, 2.55, 5.40)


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
    """Sloped roof slab spanning Z from (z_a, y_a) to (z_b, y_b), extruded along X."""
    dz, dy = z_b - z_a, y_b - y_a
    L = math.hypot(dz, dy)
    nz, ny = -dy / L * thick, dz / L * thick
    if ny < 0:
        nz, ny = -nz, -ny
    pts = [(z_a, y_a), (z_b, y_b), (z_b + nz, y_b + ny), (z_a + nz, y_a + ny)]
    add_prism_yz_x(b, pts, x0, x1, mat)


def add_bar_x(b, x0, y0, x1, y1, z, thick, mat):
    """Sloped beam/brace/rail in XY plane at fixed Z."""
    dx, dy = x1 - x0, y1 - y0
    L = math.hypot(dx, dy)
    nx, ny = -dy / L * (thick * 0.5), dx / L * (thick * 0.5)
    pts = [(x0 - nx, y0 - ny), (x1 - nx, y1 - ny), (x1 + nx, y1 + ny), (x0 + nx, y0 + ny)]
    add_prism_xy_z(b, pts, z - thick * 0.5, z + thick * 0.5, mat)


def add_bar_z(b, z0, y0, z1, y1, x, thick, mat):
    """Sloped beam/brace/rail in ZY plane at fixed X."""
    dz, dy = z1 - z0, y1 - y0
    L = math.hypot(dz, dy)
    nz, ny = -dy / L * (thick * 0.5), dz / L * (thick * 0.5)
    pts = [(z0 - nz, y0 - ny), (z1 - nz, y1 - ny), (z1 + nz, y1 + ny), (z0 + nz, y0 + ny)]
    add_prism_yz_x(b, pts, x - thick * 0.5, x + thick * 0.5, mat)


def add_oct_disc_z(b, cx, cy, cz, radius, thick, mat):
    """Octagonal circular-saw blade or drive flywheel in XY plane at fixed Z (shared vertices)."""
    pts = [(cx + math.cos(i * math.tau / 12.0) * radius,
            cy + math.sin(i * math.tau / 12.0) * radius) for i in range(12)]
    add_prism_xy_z(b, pts, cz - thick * 0.5, cz + thick * 0.5, mat)


def add_log(b, cx, cy, cz, radius, length_z, mat):
    """8-sided felled pine log running along Z (shared vertices)."""
    pts = [(cx + math.cos(i * math.tau / 8.0) * radius,
            cy + math.sin(i * math.tau / 8.0) * radius) for i in range(8)]
    add_prism_xy_z(b, pts, cz - length_z * 0.5, cz + length_z * 0.5, mat)


def add_lumber_stack(b, cx, cz, sx, sz, n_tiers, m):
    """Stickered golden-pine lumber drying stack resting on two stone sleepers."""
    for dx in (-sx * 0.34, sx * 0.34):
        b.box((cx + dx, 0.14, cz), (0.28, 0.28, sz - 0.16), m["stone"])
    for k in range(n_tiers):
        yk = 0.36 + k * 0.22
        b.box((cx, yk, cz), (sx, 0.14, sz), m["pine_fresh"])
        if k < n_tiers - 1:
            for dx in (-sx * 0.36, 0.0, sx * 0.36):
                b.box((cx + dx, yk + 0.11, cz), (0.08, 0.08, sz - 0.08), m["timber_dark"])
    b.hit((cx, (0.36 + n_tiers * 0.22) * 0.5, cz), (sx + 0.04, 0.36 + n_tiers * 0.22, sz + 0.04))


def build():
    oc.reset()
    m = {}
    for role, col in COLOURS.items():
        if role in ("glass", "lamp", "steel_blade"):
            rough = 0.20
        elif role in ("roof_tin", "roof_rib", "steel", "green", "sign_panel"):
            rough = 0.48
        else:
            rough = 0.86
        m[role] = oc.mat(role, col, rough=rough)

    b = Build("mill_sawmill", solid_name="solid-colonly")
    b.first = m["timber"]

    # --- 1. Creek-Limestone Pier Footings & Heavy Plank Saw Deck (y = 0.68 m) ---
    for px in POST_XS:
        for pz in (Z0 + 0.28, 0.0, Z1 - 0.28):
            b.box((px, (Y_DECK - 0.14) * 0.5, pz), (0.56, Y_DECK - 0.14, 0.56), m["stone"])
            b.box((px, Y_DECK - 0.12, pz), (0.64, 0.08, 0.64), m["stone_cap"])
    # Heavy oak floor joists & plank deck (y = 0.54..0.68 m)
    b.box((XC, Y_DECK - 0.07, 0.0), (X1 - X0 + 0.16, 0.14, Z1 - Z0 + 0.16), m["timber"])
    b.hit((XC, Y_DECK * 0.5, 0.0), (X1 - X0 + 0.16, Y_DECK, Z1 - Z0 + 0.16))

    # --- 2. Open Heavy-Timber Post Frame, Diagonal Braces & King-Post Roof Trusses ---
    for px in POST_XS:
        for pz in (Z0 + 0.28, Z1 - 0.28):
            b.box((px, Y_DECK + (Y_EAVE - Y_DECK) * 0.5, pz), (0.26, Y_EAVE - Y_DECK, 0.26), m["timber"])
            b.hit((px, Y_DECK + (Y_EAVE - Y_DECK) * 0.5, pz), (0.30, Y_EAVE - Y_DECK, 0.30))
            if px > POST_XS[0]:
                add_bar_x(b, px, Y_EAVE - 0.78, px - 0.76, Y_EAVE - 0.06, pz, 0.14, m["timber"])
            if px < POST_XS[-1]:
                add_bar_x(b, px, Y_EAVE - 0.78, px + 0.76, Y_EAVE - 0.06, pz, 0.14, m["timber"])
            in_sgn = -1.0 if pz > 0 else 1.0
            add_bar_z(b, pz, Y_EAVE - 0.76, pz + in_sgn * 0.74, Y_EAVE - 0.06, px, 0.14, m["timber"])
        # King-post roof truss spanning Z0..Z1
        b.box((px, Y_EAVE + 0.12, 0.0), (0.20, 0.22, Z1 - Z0 - 0.30), m["timber"])
        kp_h = (Y_RIDGE - 0.08) - (Y_EAVE + 0.20)
        b.box((px, Y_EAVE + 0.20 + kp_h * 0.5, 0.0), (0.18, kp_h, 0.18), m["timber"])
        for sz in (-1.0, 1.0):
            add_bar_z(b, 0.0, Y_EAVE + 0.45, sz * 1.90, Y_EAVE + 1.24, px, 0.12, m["timber"])
            add_bar_z(b, sz * (Z1 - 0.28), Y_EAVE + 0.20, 0.0, Y_RIDGE - 0.06, px, 0.16, m["timber"])

    for pz in (Z0 + 0.28, Z1 - 0.28):
        b.box((XC, Y_EAVE + 0.12, pz), (X1 - X0 + 0.20, 0.24, 0.24), m["timber"])

    # Closed board-and-batten timber gable peak triangles at West (-X) and East (+X) ends
    for gx in (-6.60, 5.40):
        gable_pts = [(Z0 + 0.16, Y_EAVE + 0.20), (Z1 - 0.16, Y_EAVE + 0.20), (0.0, Y_RIDGE)]
        add_prism_yz_x(b, gable_pts, gx - 0.08, gx + 0.08, m["timber_dark"])

    # --- 3. Weathered Galvanized-Tin Gable Roof & Raised Ridge Sawdust Monitor ---
    OVER_X = 0.50
    OVER_Z = 0.58
    slope_dy = (Y_RIDGE - (Y_EAVE + 0.20)) / (Z1 - 0.28)
    y_eave_out = (Y_EAVE + 0.20) - slope_dy * (OVER_Z + 0.28)
    add_roof_slope_x(b, X0 - OVER_X, X1 + OVER_X, 0.0, Y_RIDGE, Z1 + OVER_Z, y_eave_out, 0.12, m["roof_tin"])
    add_roof_slope_x(b, X0 - OVER_X, X1 + OVER_X, -(Z1 + OVER_Z), y_eave_out, 0.0, Y_RIDGE, 0.12, m["roof_tin"])
    for rx in (-6.8, -5.5, -4.2, -2.9, -1.6, -0.3, 1.0, 2.3, 3.6, 4.9, 5.8):
        add_roof_slope_x(b, rx - 0.025, rx + 0.025, 0.0, Y_RIDGE + 0.10, Z1 + OVER_Z, y_eave_out + 0.10, 0.045, m["roof_rib"])
        add_roof_slope_x(b, rx - 0.025, rx + 0.025, -(Z1 + OVER_Z), y_eave_out + 0.10, 0.0, Y_RIDGE + 0.10, 0.045, m["roof_rib"])

    # Raised louvered ridge monitor (x = -4.20..+2.80 m, y = 6.35..7.25 m) venting sawdust & heat
    MON_X0, MON_X1 = -4.20, 2.80
    b.box(((MON_X0 + MON_X1) * 0.5, Y_RIDGE + 0.26, 0.0), (MON_X1 - MON_X0, 0.76, 1.54), m["timber_dark"])
    for sz in (-0.80, 0.80):
        b.box(((MON_X0 + MON_X1) * 0.5, Y_RIDGE + 0.34, sz), (MON_X1 - MON_X0 - 0.24, 0.42, 0.06), m["green"])
    add_roof_slope_x(b, MON_X0 - 0.24, MON_X1 + 0.24, 0.0, Y_RIDGE + 0.90, 1.06, Y_RIDGE + 0.58, 0.09, m["roof_tin"])
    add_roof_slope_x(b, MON_X0 - 0.24, MON_X1 + 0.24, -1.06, Y_RIDGE + 0.58, 0.0, Y_RIDGE + 0.90, 0.09, m["roof_tin"])

    # --- 4. West Log-Skid Rollway & Felled Pine Logs (-X, x = -9.20..-6.60 m) ---
    # Three heavy angled oak skid beams sloping from ground (-9.20, y = 0.05) up to saw deck (-6.60, y = 0.68)
    for sz in (-2.20, 0.0, 2.20):
        add_bar_x(b, -9.20, 0.10, -6.60, Y_DECK - 0.04, sz, 0.18, m["timber"])
        b.box((-9.05, 0.08, sz), (0.32, 0.16, 0.32), m["stone"])
    # Three freshly felled debarked/rough-bark pine logs lined up ready on the rollway!
    for lx, ly, rad in ((-8.65, 0.44, 0.28), (-7.95, 0.60, 0.26), (-7.25, 0.78, 0.29)):
        add_log(b, lx, ly, 0.0, rad, 5.10, m["log_bark"])
    b.hit((-8.00, 0.52, 0.0), (2.40, 1.04, 5.20))

    # --- 5. Iconic Circular Head-Saw Bench, Rail-Mounted Log Carriage & Squared Pine Cant ---
    # Twin steel carriage rails spanning x = -6.20..+2.20 m at z = +0.10 and +1.50 m
    for rz in (0.10, 1.50):
        b.box((-2.00, Y_DECK + 0.06, rz), (8.40, 0.10, 0.10), m["steel"])
    # Heavy oak log carriage chassis riding on rails (x = -4.50..-0.20 m) holding a squared golden-pine cant!
    b.box((-2.35, Y_DECK + 0.26, 0.80), (4.20, 0.22, 1.56), m["timber_dark"])
    for kx in (-3.80, -2.35, -0.90):
        b.box((kx, Y_DECK + 0.62, 1.32), (0.16, 0.56, 0.20), m["steel"])    # carriage headblocks
    b.box((-2.35, Y_DECK + 0.62, 0.68), (4.60, 0.46, 0.52), m["pine_fresh"])  # freshly squared golden-pine cant!
    # Head-saw timber husk & gleaming 1.35 m diameter circular steel saw blade (x = -0.35, z = -0.18)
    b.box((-0.35, Y_DECK + 0.46, -0.78), (1.76, 0.88, 0.94), m["timber_dark"])
    b.box((-0.35, Y_DECK + 0.90, -0.78), (1.84, 0.08, 1.02), m["steel"])
    add_oct_disc_z(b, -0.35, Y_DECK + 0.84, -0.14, 0.68, 0.045, m["steel_blade"])  # 1.36 m gleaming circular saw!
    add_oct_disc_z(b, -0.35, Y_DECK + 0.84, -0.14, 0.14, 0.08, m["steel"])         # arbor hub collar
    # Overhead steel drive pulley wheel & vertical drive belt
    add_oct_disc_z(b, -0.35, Y_EAVE - 0.42, -0.78, 0.46, 0.16, m["steel"])
    b.box((-0.35, (Y_DECK + 0.90 + Y_EAVE - 0.42) * 0.5, -0.78), (0.22, Y_EAVE - Y_DECK - 1.32, 0.06), m["timber_dark"])
    b.hit((-2.10, Y_DECK + 0.56, 0.25), (4.90, 1.12, 2.40))

    # --- 6. Enclosed Rear-East Millwright's Tally Office Cubby (x = +2.60..+5.30 m, z = -3.96..-1.40 m) ---
    OF_X0, OF_X1 = 2.60, 5.30
    OF_Z0, OF_Z1 = -3.96, -1.40
    OF_H = 2.68
    # Back (-Z), East (+X), and West (-X) timber walls
    b.box(((OF_X0 + OF_X1) * 0.5, Y_DECK + OF_H * 0.5, OF_Z0 + 0.08), (OF_X1 - OF_X0, OF_H, 0.16), m["timber_dark"])
    b.box((OF_X1 - 0.08, Y_DECK + OF_H * 0.5, (OF_Z0 + OF_Z1) * 0.5), (0.16, OF_H, OF_Z1 - OF_Z0), m["timber_dark"])
    b.box((OF_X0 + 0.08, Y_DECK + OF_H * 0.5, (OF_Z0 + OF_Z1) * 0.5), (0.16, OF_H, OF_Z1 - OF_Z0), m["timber_dark"])
    # Lookout window on west wall overlooking the head-saw carriage
    b.box((OF_X0 - 0.01, Y_DECK + 1.54, -2.68), (0.06, 0.96, 1.16), m["glass"])
    b.box((OF_X0 - 0.02, Y_DECK + 1.04, -2.68), (0.12, 0.08, 1.28), m["green"])
    # Front (+Z) cubby wall with open 0.96 x 2.08 m doorway on east half
    b.box((3.30, Y_DECK + OF_H * 0.5, OF_Z1 - 0.08), (1.40, OF_H, 0.16), m["timber_dark"])
    b.box((4.50, Y_DECK + 2.08 + (OF_H - 2.08) * 0.5, OF_Z1 - 0.08), (1.04, OF_H - 2.08, 0.16), m["timber_dark"])
    b.box((5.14, Y_DECK + OF_H * 0.5, OF_Z1 - 0.08), (0.32, OF_H, 0.16), m["timber_dark"])
    # Flat ceiling cap over tally cubby + interior tally desk
    b.box(((OF_X0 + OF_X1) * 0.5, Y_DECK + OF_H + 0.06, (OF_Z0 + OF_Z1) * 0.5),
          (OF_X1 - OF_X0 + 0.10, 0.12, OF_Z1 - OF_Z0 + 0.10), m["timber"])
    b.box((3.20, Y_DECK + 0.78, -2.68), (0.68, 0.08, 1.46), m["pine_fresh"])
    b.hit(((OF_X0 + OF_X1) * 0.5, Y_DECK + OF_H * 0.5, (OF_Z0 + OF_Z1) * 0.5),
          (OF_X1 - OF_X0, OF_H, OF_Z1 - OF_Z0))

    # Hanging warm enamel workshop lamps over saw carriage & off-bearing deck
    for lx in (-3.20, 0.80, 3.80):
        b.box((lx, Y_EAVE - 0.35, 1.40), (0.05, 0.70, 0.05), m["steel"])
        b.box((lx, Y_EAVE - 0.74, 1.40), (0.40, 0.18, 0.40), m["lamp"])

    # --- 7. Front 4-Step Timber Stair (+Z) & Rear 1:12 Lumber-Cart Ramp (-Z) ---
    # Front 4-step stair (4 x 0.170 m risers, 0.30 m treads, x = +2.80..+4.30 m, z = +4.20..+5.40 m)
    ST_XC, ST_W = 3.55, 1.50
    for i in range(4):
        sh = (4 - i) * 0.170
        sz0 = Z1 + i * 0.30
        b.box((ST_XC, sh * 0.5, sz0 + 0.15), (ST_W, sh, 0.30), m["timber"])
        b.hit((ST_XC, sh * 0.5, sz0 + 0.15), (ST_W, sh, 0.30))
    for rx in (ST_XC - ST_W * 0.5 + 0.05, ST_XC + ST_W * 0.5 - 0.05):
        b.box((rx, Y_DECK + 0.45, Z1 + 0.04), (0.05, 0.90, 0.05), m["steel"])
        b.box((rx, 0.17 + 0.45, Z1 + 1.12), (0.05, 0.90, 0.05), m["steel"])
        add_bar_z(b, Z1 + 0.04, Y_DECK + 0.90, Z1 + 1.14, 0.17 + 0.90, rx, 0.05, m["steel"])

    # Rear 1:12 timber lumber-cart ramp (-Z, z = -5.60..-4.20 m, x = -3.80 (y=0.04) up to +4.10 (y=0.68) -> 7.90 m run = 1:12.3!)
    RZ0, RZ1 = Z0 - 1.40, Z0
    RX_BOT, RX_TOP = -3.80, 4.10
    rmp_pts = [(RX_BOT, 0.0), (RX_TOP, 0.0), (RX_TOP, Y_DECK), (RX_BOT, 0.04)]
    add_prism_xy_z(b, rmp_pts, RZ0, RZ1, m["timber"])
    # Rear upper landing connecting ramp smoothly onto east rear saw deck (x = +4.10..+5.60 m)
    b.box((4.85, Y_DECK * 0.5, (RZ0 + RZ1) * 0.5), (1.50, Y_DECK, RZ1 - RZ0), m["timber"])
    b.hit((4.85, Y_DECK * 0.5, (RZ0 + RZ1) * 0.5), (1.50, Y_DECK, RZ1 - RZ0))
    # Walkable ramp stepped colliders (8 slices)
    for i in range(8):
        t0, t1 = i / 8.0, (i + 1) / 8.0
        sx0 = RX_BOT + (RX_TOP - RX_BOT) * t0
        sx1 = RX_BOT + (RX_TOP - RX_BOT) * t1
        sy = 0.04 + (Y_DECK - 0.04) * ((t0 + t1) * 0.5)
        b.hit(((sx0 + sx1) * 0.5, sy * 0.5, (RZ0 + RZ1) * 0.5), (sx1 - sx0 + 0.02, sy, RZ1 - RZ0))
    # Timber safety rail along outer -Z ramp edge
    for rx in (RX_BOT, -1.80, 0.20, 2.20, RX_TOP, 5.54):
        t = max(0.0, min(1.0, (rx - RX_BOT) / (RX_TOP - RX_BOT)))
        yr = 0.04 + (Y_DECK - 0.04) * t
        b.box((rx, yr + 0.46, RZ0 + 0.06), (0.07, 0.92, 0.07), m["timber_dark"])
    add_bar_x(b, RX_BOT, 0.04 + 0.90, RX_TOP, Y_DECK + 0.90, RZ0 + 0.06, 0.07, m["timber_dark"])
    b.box((4.85, Y_DECK + 0.90, RZ0 + 0.06), (1.50, 0.07, 0.07), m["timber_dark"])

    # Sawdust collection hopper bin tucked cleanly at rear-west (-Z, x = -6.40..-4.30 m)
    b.box((-5.35, 0.68, Z0 - 0.72), (1.90, 1.36, 1.24), m["timber_dark"])
    b.box((-5.35, 1.38, Z0 - 0.72), (1.72, 0.16, 1.06), m["pine_fresh"])  # golden sawdust mound
    b.hit((-5.35, 0.72, Z0 - 0.72), (1.94, 1.44, 1.28))

    # --- 8. East Stickered Golden-Pine Lumber Drying Yard (+X, x = +6.10..+9.00 m) ---
    add_lumber_stack(b, 7.55, 1.85, 2.70, 1.65, 5, m)
    add_lumber_stack(b, 7.55, -1.45, 2.70, 1.65, 4, m)

    # --- 9. Blank Outer-Eave Mill Signboard (`sign_panel`, 4.20 x 0.56 m) ---
    SIGN_Z = Z1 + OVER_Z + 0.06
    SIGN_Y = y_eave_out + 0.36
    b.box((XC, SIGN_Y, SIGN_Z), (4.40, 0.70, 0.09), m["green"])
    b.box((XC, SIGN_Y, SIGN_Z + 0.045), (4.20, 0.56, 0.04), m["sign_panel"])
    for sx_st in (XC - 1.85, XC, XC + 1.85):
        b.box((sx_st, SIGN_Y + 0.14, SIGN_Z - 0.32), (0.05, 0.05, 0.62), m["steel"])

    # --- 10. Export & Previews ---
    notes = (
        "Standing List Round 23 (1/4): 1842 Tolvermill Creek-Side Timber Sawmill (`mill_sawmill`, "
        "~18.60 x 11.40 x 7.25 m, +Z open saw-bay front, 2 parts `mill_sawmill` + `solid-colonly`, "
        "role `sign_panel`). Heavy-timber water-powered lumber sawmill on creek-limestone piers "
        "with a 0.68 m plank saw deck, weathered galvanized-tin gable roof & raised ridge louver "
        "monitor, west log-skid rollway stacked with 3 pine logs, steel-railed oak carriage holding "
        "a squared golden-pine cant past a gleaming 1.36 m circular steel head-saw blade & overhead "
        "drive wheel, enclosed rear-east tally office cubby, front 4-step stair + rear 1:12 plank "
        "ramp, rear sawdust bin, east stickered lumber drying stacks & blank outer-eave `sign_panel`."
    )
    record = oc.export("mill_sawmill", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    oc.preview("mill_sawmill", record["size_m"],
               shots=(("front", 32, 16), ("back", 212, 16)),
               middle=bl((0.0, 2.90, 0.0)))
    print(f"Built mill_sawmill: {record['triangles']} tris, size_m={record['size_m']}")


if __name__ == "__main__":
    build()
