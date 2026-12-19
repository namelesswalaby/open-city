"""Standing List Round 22 (1/4, Tolvermill): 1898 Harvest-Festival Green Pavilion (`mill_festival_pavilion`).

Design sheet: `staging/gemini/design_mill_festival_pavilion.md`.
Canonical lore (`mods/base/lore/city.md:592-598`): Open timber-frame village harvest-festival
and farmers'-market pavilion on Tolvermill Green beneath a barn-red standing-seam gable roof
and central louvered white-timber ridge cupola; heavy oak posts on creek-limestone pier footings,
exposed king-post roof trusses with warm festoon globe lights, four oak picnic tables along a
step-free flagstone promenade, enclosed east cream-timber cider & harvest serving booth with
propped-open green shutters, and blank festival fascia & booth menu boards (`sign_panel`).

Key dimensions:
  - Overall: ~17.40 m wide (x = -8.70..+8.70 m) x 10.20 m deep (z = -5.10..+5.10 m)
    x 6.65 m tall to central cupola finial.
  - Pavilion footprint: 16.40 x 8.80 m (x = -8.20..+8.20 m, z = -4.40..+4.40 m), eaves y = 3.30 m,
    ridge y = 5.55 m; open 4-bay picnic hall (x = -8.20..+4.60 m) + east serving booth (x = +4.60..+8.20 m).
  - Step-free access: open on +Z, -Z, and -X sides with 2.90 m clear bays & 2.60 m central aisle.
  - Two parts: `mill_festival_pavilion` + `solid-colonly`.

Run with:  python3 art/build.py mill_festival_pavilion
Writes mods/base/models/mill_festival_pavilion.glb and art/data/mill_festival_pavilion.json.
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
    "stone": "#8b867b",          # coursed creek-limestone pier footings
    "stone_cap": "#aba69a",      # dressed limestone pier caps
    "flags": "#979285",          # worn flagstone festival pavilion paving
    "oak": "#7e5a39",            # heavy chamfered timber posts, trusses, braces & picnic tables
    "oak_dark": "#543b24",       # aged cider barrels, serving counters & bench supports
    "clapboard": "#ede7d8",      # cream board-and-batten serving booth & cupola walls
    "green": "#284c39",          # heritage forest-green booth shutters, trim & sign frames
    "roof_red": "#8f342a",       # barn-red standing-seam metal pavilion gable roof
    "roof_rib": "#6f251d",       # raised standing-seam roof battens
    "wicker": "#c79f62",         # woven autumn harvest bushel baskets
    "iron": "#2b2f33",           # truss tie-plates, shutter struts & cupola finial
    "lamp": "#f9ebb2",           # warm festoon festival globe lights & booth lamp
    "sign_panel": "#f3eee2",     # blank front festival fascia & booth menu board
}

X0, X1 = -8.20, 8.20             # 16.40 m overall pavilion length
Z0, Z1 = -4.40, 4.40             # 8.80 m overall pavilion depth
Y_EAVE = 3.32                    # underside of eave beams (3.10 m clear headroom)
Y_RIDGE = 5.52                   # gable roof peak
BX_STALL = 4.60                  # west face of east cider/harvest serving booth (x = +4.60..+8.20)
POST_XS = (-8.00, -4.85, -1.70, 1.45, 4.60, 8.00)


def add_prism_yz_x(b, pts_zy, x0, x1, mat):
    """Extrude a 2D (z, y) polygon along X from x0 to x1."""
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
    """Extrude a 2D (x, y) polygon along Z from z0 to z1."""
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
    dz = z_b - z_a
    dy = y_b - y_a
    L = math.hypot(dz, dy)
    nz = -dy / L * thick
    ny = dz / L * thick
    if ny < 0:
        nz, ny = -nz, -ny
    pts = [(z_a, y_a), (z_b, y_b), (z_b + nz, y_b + ny), (z_a + nz, y_a + ny)]
    add_prism_yz_x(b, pts, x0, x1, mat)


def add_brace_x(b, x0, y0, x1, y1, z, thick, mat):
    """Diagonal timber knee brace in XY plane at fixed Z."""
    dx, dy = x1 - x0, y1 - y0
    L = math.hypot(dx, dy)
    nx = -dy / L * (thick * 0.5)
    ny = dx / L * (thick * 0.5)
    pts = [(x0 - nx, y0 - ny), (x1 - nx, y1 - ny), (x1 + nx, y1 + ny), (x0 + nx, y0 + ny)]
    add_prism_xy_z(b, pts, z - thick * 0.5, z + thick * 0.5, mat)


def add_brace_z(b, z0, y0, z1, y1, x, thick, mat):
    """Diagonal timber knee brace / truss chord in ZY plane at fixed X."""
    dz, dy = z1 - z0, y1 - y0
    L = math.hypot(dz, dy)
    nz = -dy / L * (thick * 0.5)
    ny = dz / L * (thick * 0.5)
    pts = [(z0 - nz, y0 - ny), (z1 - nz, y1 - ny), (z1 + nz, y1 + ny), (z0 + nz, y0 + ny)]
    add_prism_yz_x(b, pts, x - thick * 0.5, x + thick * 0.5, mat)


def add_picnic_table(b, cx, cz, m):
    """Sturdy 2.30 m weathered-oak communal harvest-festival picnic table with benches."""
    # Tabletop (y = 0.76 m)
    b.box((cx, 0.78, cz), (2.30, 0.08, 0.86), m["oak"])
    # Attached benches (y = 0.45 m)
    for sz in (-0.72, 0.72):
        b.box((cx, 0.46, cz + sz), (2.30, 0.07, 0.34), m["oak"])
    # A-frame cross leg trestles
    for lx in (-0.82, 0.82):
        b.box((cx + lx, 0.40, cz), (0.10, 0.72, 0.80), m["oak_dark"])
        b.box((cx + lx, 0.24, cz), (0.10, 0.12, 1.56), m["oak_dark"])
    b.hit((cx, 0.42, cz), (2.34, 0.84, 1.72))


def build():
    oc.reset()
    m = {}
    for role, col in COLOURS.items():
        if role in ("lamp",):
            rough = 0.18
        elif role in ("roof_red", "roof_rib", "green", "sign_panel"):
            rough = 0.45
        else:
            rough = 0.86
        m[role] = oc.mat(role, col, rough=rough)

    b = Build("mill_festival_pavilion", solid_name="solid-colonly")
    b.first = m["oak"]

    # --- 1. Step-Free Flagstone Pavilion Slab ---
    b.box((0.0, 0.03, 0.0), (X1 - X0 + 0.60, 0.06, Z1 - Z0 + 0.80), m["flags"])
    b.hit((0.0, 0.03, 0.0), (X1 - X0 + 0.60, 0.06, Z1 - Z0 + 0.80))

    # --- 2. Heavy Creek-Limestone Pier Footings, Oak Posts, Eave Beams & Diagonal Knee Braces ---
    for px in POST_XS:
        for pz in (Z0 + 0.26, Z1 - 0.26):
            # Skip stone pier base on enclosed booth interior-facing posts? Keep uniform outer limestone plinths!
            b.box((px, 0.38, pz), (0.56, 0.72, 0.56), m["stone"])
            b.box((px, 0.76, pz), (0.64, 0.09, 0.64), m["stone_cap"])
            # Heavy chamfered oak post rising from pier cap (y = 0.80) to eave beam (y = 3.32)
            b.box((px, 0.80 + (Y_EAVE - 0.80) * 0.5, pz), (0.26, Y_EAVE - 0.80, 0.26), m["oak"])
            b.hit((px, Y_EAVE * 0.5, pz), (0.58, Y_EAVE, 0.58))
            # Longitudinal diagonal knee braces along open bays (x = -8.00..+4.60 m)
            if px <= BX_STALL:
                if px > -8.00:
                    add_brace_x(b, px, Y_EAVE - 0.76, px - 0.76, Y_EAVE - 0.06, pz, 0.14, m["oak"])
                if px < BX_STALL:
                    add_brace_x(b, px, Y_EAVE - 0.76, px + 0.76, Y_EAVE - 0.06, pz, 0.14, m["oak"])
            # Transverse inward knee braces into roof truss tie-beams
            in_sgn = -1.0 if pz > 0 else 1.0
            add_brace_z(b, pz, Y_EAVE - 0.74, pz + in_sgn * 0.74, Y_EAVE - 0.06, px, 0.14, m["oak"])

    # Heavy longitudinal oak eave beams spanning full pavilion length along +Z and -Z
    for pz in (Z0 + 0.26, Z1 - 0.26):
        b.box((0.0, Y_EAVE + 0.12, pz), (X1 - X0 + 0.20, 0.26, 0.26), m["oak"])

    # --- 3. Exposed King-Post Oak Roof Trusses & Warm Festoon Festival Globe Lights ---
    for px in POST_XS:
        # Bottom tie chord spanning Z0..Z1
        b.box((px, Y_EAVE + 0.14, 0.0), (0.20, 0.22, Z1 - Z0 - 0.30), m["oak"])
        # Central king post rising from tie chord (y = 3.45) to ridge peak (y = 5.42)
        kp_h = (Y_RIDGE - 0.10) - (Y_EAVE + 0.22)
        b.box((px, Y_EAVE + 0.22 + kp_h * 0.5, 0.0), (0.18, kp_h, 0.18), m["oak"])
        # Iron king-post strap plate at tie-beam joint
        b.box((px, Y_EAVE + 0.24, 0.0), (0.22, 0.24, 0.24), m["iron"])
        # Diagonal king-post queen struts out to rafters
        for sz in (-1.0, 1.0):
            add_brace_z(b, 0.0, Y_EAVE + 0.45, sz * 1.95, Y_EAVE + 1.24, px, 0.13, m["oak"])
            add_brace_z(b, sz * (Z1 - 0.26), Y_EAVE + 0.22, 0.0, Y_RIDGE - 0.06, px, 0.16, m["oak"])

    # Closed vertical board-and-batten timber gable tympanum panels at West (-X) and East (+X) roof peaks
    for gx in (-8.00, 8.00):
        gable_pts = [(Z0 + 0.18, Y_EAVE + 0.20), (Z1 - 0.18, Y_EAVE + 0.20), (0.0, Y_RIDGE)]
        add_prism_yz_x(b, gable_pts, gx - 0.08, gx + 0.08, m["clapboard"])
        # Decorative green louver vent in each gable peak
        b.box((gx + (-0.09 if gx < 0 else 0.09), Y_EAVE + 1.18, 0.0), (0.06, 0.72, 0.92), m["green"])

    # Two warm rows of festoon festival globe lights strung lengthwise through the open picnic hall
    for lz in (-1.95, 1.95):
        b.box((-1.70, Y_EAVE + 0.02, lz), (12.60, 0.04, 0.04), m["iron"])
        for lx in (-6.95, -5.90, -3.80, -2.75, -0.65, 0.40, 2.50, 3.55):
            b.box((lx, Y_EAVE - 0.12, lz), (0.18, 0.18, 0.18), m["lamp"])

    # --- 4. Barn-Red Standing-Seam Gable Roof & Central White Louvered Ridge Cupola ---
    OVER_X = 0.50
    OVER_Z = 0.62
    slope_dy = (Y_RIDGE - (Y_EAVE + 0.22)) / (Z1 - 0.26)
    y_eave_out = (Y_EAVE + 0.22) - slope_dy * (OVER_Z + 0.26)
    add_roof_slope_x(b, X0 - OVER_X, X1 + OVER_X, 0.0, Y_RIDGE, Z1 + OVER_Z, y_eave_out, 0.14, m["roof_red"])
    add_roof_slope_x(b, X0 - OVER_X, X1 + OVER_X, -(Z1 + OVER_Z), y_eave_out, 0.0, Y_RIDGE, 0.14, m["roof_red"])
    # Standing-seam roof battens every 1.25 m
    for rx in (-8.0, -6.75, -5.5, -4.25, -3.0, -1.75, -0.5, 0.75, 2.0, 3.25, 4.5, 5.75, 7.0, 8.2):
        add_roof_slope_x(b, rx - 0.025, rx + 0.025, 0.0, Y_RIDGE + 0.12, Z1 + OVER_Z, y_eave_out + 0.12, 0.05, m["roof_rib"])
        add_roof_slope_x(b, rx - 0.025, rx + 0.025, -(Z1 + OVER_Z), y_eave_out + 0.12, 0.0, Y_RIDGE + 0.12, 0.05, m["roof_rib"])
    # Ridge cap & green eave fascia trim boards
    b.box((0.0, Y_RIDGE + 0.15, 0.0), (X1 - X0 + OVER_X * 2.0 + 0.06, 0.12, 0.24), m["roof_rib"])
    for fz in (-(Z1 + OVER_Z), Z1 + OVER_Z):
        b.box((0.0, y_eave_out + 0.04, fz), (X1 - X0 + OVER_X * 2.0, 0.22, 0.06), m["green"])

    # Central White-Timber Louvered Ridge Cupola (x = -1.70, centered over the open pavilion hall, top y = 6.65 m)
    CX = -1.70
    b.box((CX, Y_RIDGE + 0.16, 0.0), (1.72, 0.44, 1.72), m["clapboard"])
    b.box((CX, Y_RIDGE + 0.40, 0.0), (1.84, 0.08, 1.84), m["green"])
    b.box((CX, Y_RIDGE + 0.72, 0.0), (1.46, 0.62, 1.46), m["clapboard"])
    # Dark forest-green louvered vents on all 4 cupola faces
    b.box((CX, Y_RIDGE + 0.72, 0.0), (1.52, 0.44, 0.92), m["green"])
    b.box((CX, Y_RIDGE + 0.72, 0.0), (0.92, 0.44, 1.52), m["green"])
    # Pyramid barn-red cupola cap & iron weathervane mast
    cup_y0, cup_y1 = Y_RIDGE + 1.04, Y_RIDGE + 1.52
    c_base = [(-0.96, -0.96), (0.96, -0.96), (0.96, 0.96), (-0.96, 0.96)]
    r_b = [b.seen._v(*bl((CX + dx, cup_y0, dz))) for dx, dz in c_base]
    v_top = b.seen._v(*bl((CX, cup_y1, 0.0)))
    slot_red = b.seen._slot(m["roof_red"])
    b.seen.bm.faces.new(list(reversed(r_b))).material_index = slot_red
    for i in range(4):
        j = (i + 1) % 4
        b.seen.bm.faces.new([r_b[i], r_b[j], v_top]).material_index = slot_red
    b.box((CX, cup_y1 + 0.16, 0.0), (0.06, 0.34, 0.06), m["iron"])
    b.box((CX, cup_y1 + 0.24, 0.0), (0.48, 0.05, 0.05), m["iron"])

    # --- 5. East Enclosed Cream-Timber Cider & Harvest Serving Booth (x = +4.60..+8.00 m, z = -4.14..+4.14 m) ---
    SX0, SX1 = BX_STALL, 8.00   # 3.40 m wide booth
    SZ0, SZ1 = -4.14, 4.14      # 8.28 m deep booth tucked inside outer pier line
    S_H = Y_EAVE                # 3.32 m tall up to eave tie beam
    # Solid East (+X) timber wall
    b.box((SX1 - 0.10, S_H * 0.5, 0.0), (0.20, S_H, SZ1 - SZ0), m["clapboard"])
    b.hit((SX1 - 0.10, S_H * 0.5, 0.0), (0.24, S_H, SZ1 - SZ0))
    # Rear (-Z) booth wall with open attendant doorway (x = +5.75..+6.85 m, y = 0.06..2.22 m)
    b.box((5.18, S_H * 0.5, SZ0 + 0.10), (1.15, S_H, 0.20), m["clapboard"])
    b.box((7.42, S_H * 0.5, SZ0 + 0.10), (1.15, S_H, 0.20), m["clapboard"])
    b.box((6.30, 2.22 + (S_H - 2.22) * 0.5, SZ0 + 0.10), (1.14, S_H - 2.22, 0.20), m["clapboard"])
    b.box((5.82, 1.14, SZ0 + 0.58), (0.06, 2.12, 0.96), m["green"])  # swung-open booth door inside
    b.hit((5.18, S_H * 0.5, SZ0 + 0.10), (1.16, S_H, 0.24))
    b.hit((7.42, S_H * 0.5, SZ0 + 0.10), (1.16, S_H, 0.24))

    # Front (+Z) booth wall with wide green-shuttered serving hatch (x = +5.10..+7.50 m, y = 0.98..2.20 m)
    b.box(((SX0 + SX1) * 0.5, 0.50, SZ1 - 0.10), (SX1 - SX0, 0.96, 0.20), m["clapboard"])
    b.box(((SX0 + SX1) * 0.5, 2.76, SZ1 - 0.10), (SX1 - SX0, 1.12, 0.20), m["clapboard"])
    b.box((4.85, 1.59, SZ1 - 0.10), (0.50, 1.24, 0.20), m["clapboard"])
    b.box((7.75, 1.59, SZ1 - 0.10), (0.50, 1.24, 0.20), m["clapboard"])
    # Oak serving ledge & propped-open forest-green shutter awning on +Z hatch
    b.box((6.30, 0.98, SZ1 + 0.04), (2.56, 0.08, 0.44), m["oak_dark"])
    add_roof_slope_x(b, 5.06, 7.54, SZ1 - 0.04, 2.20, SZ1 + 0.96, 1.84, 0.06, m["green"])
    b.hit(((SX0 + SX1) * 0.5, 1.60, SZ1 - 0.10), (SX1 - SX0, 3.20, 0.26))

    # West (-X = +4.60 m) pavilion-facing booth wall with 4.20 m wide harvest/cider serving hatch (z = -2.10..+2.10 m)
    b.box((SX0 + 0.10, 0.50, 0.0), (0.20, 0.96, SZ1 - SZ0), m["clapboard"])
    b.box((SX0 + 0.10, 2.76, 0.0), (0.20, 1.12, SZ1 - SZ0), m["clapboard"])
    for ez in (-3.12, 3.12):
        b.box((SX0 + 0.10, 1.59, ez), (0.20, 1.24, 2.04), m["clapboard"])
    # Oak serving counter ledge & propped-open forest-green awning shutter facing west into pavilion
    b.box((SX0 - 0.06, 0.98, 0.0), (0.52, 0.08, 4.40), m["oak_dark"])
    sh_pts = [(SX0 + 0.04, 2.20), (SX0 - 0.98, 1.84), (SX0 - 0.96, 1.90), (SX0 + 0.06, 2.26)]
    add_prism_xy_z(b, sh_pts, -2.12, 2.12, m["green"])
    b.hit((SX0 + 0.10, 1.60, 0.0), (0.26, 3.20, SZ1 - SZ0))

    # Cider barrels & woven autumn bushel baskets sitting inside the booth behind the open serving hatch!
    for bz in (-1.30, -0.35):
        b.box((SX0 + 0.95, 0.56, bz), (0.56, 0.92, 0.56), m["oak_dark"])
        b.box((SX0 + 0.95, 0.78, bz), (0.60, 0.06, 0.60), m["iron"])
        b.box((SX0 + 0.95, 0.34, bz), (0.60, 0.06, 0.60), m["iron"])
    for bz in (0.75, 1.55):
        b.box((SX0 - 0.04, 1.20, bz), (0.42, 0.36, 0.46), m["wicker"])
    # Blank Booth Menu Board (`sign_panel`, 1.80 x 0.66 m) mounted above the west serving hatch
    b.box((SX0 - 0.02, 2.74, 0.0), (0.08, 0.78, 1.94), m["green"])
    b.box((SX0 - 0.06, 2.74, 0.0), (0.04, 0.66, 1.80), m["sign_panel"])

    # --- 6. Four Weathered-Oak Communal Harvest Picnic Tables (Clear 2.60 m Center Promenade) ---
    for tx in (-5.60, -1.60, 2.10):
        add_picnic_table(b, tx, -2.25, m)
        add_picnic_table(b, tx, 2.25, m)

    # --- 7. Prominent Blank Front Festival Fascia Signboard (`sign_panel`, 4.80 x 0.56 m) ---
    # Mounted cleanly on the outer +Z roof eave fascia edge (z = Z1 + OVER_Z + 0.05) clear of roof slope!
    SIGN_Z = Z1 + OVER_Z + 0.06
    SIGN_Y = y_eave_out + 0.36
    b.box((-1.70, SIGN_Y, SIGN_Z), (5.00, 0.70, 0.09), m["green"])
    b.box((-1.70, SIGN_Y, SIGN_Z + 0.045), (4.80, 0.56, 0.04), m["sign_panel"])
    # Short iron roof-edge stay struts anchoring the signboard top back to the roof slope
    for sx_st in (-3.80, -1.70, 0.40):
        b.box((sx_st, SIGN_Y + 0.14, SIGN_Z - 0.32), (0.05, 0.05, 0.62), m["iron"])

    # --- 8. Export & Previews ---
    notes = (
        "Standing List Round 22 (1/4): 1898 Tolvermill Green Harvest-Festival Pavilion "
        "(`mill_festival_pavilion`, ~17.40 x 10.20 x 6.65 m, +Z green front, 2 parts "
        "`mill_festival_pavilion` + `solid-colonly`, role `sign_panel`). Open timber-frame village "
        "harvest pavilion on creek-limestone pier footings & flush flagstone floor beneath a barn-red "
        "standing-seam gable roof and central white-timber louvered ridge cupola; exposed king-post "
        "oak trusses with warm festoon globe lights, six weathered-oak communal picnic tables along "
        "a clear central aisle, enclosed east cream-timber cider & harvest serving booth with "
        "propped-open green shutters, cider barrels & wicker baskets, and blank front festival fascia "
        "& booth menu `sign_panel`s."
    )
    record = oc.export("mill_festival_pavilion", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    oc.preview("mill_festival_pavilion", record["size_m"],
               shots=(("front", 32, 16), ("back", 212, 16)),
               middle=bl((0.0, 2.80, 0.0)))
    print(f"Built mill_festival_pavilion: {record['triangles']} tris, size_m={record['size_m']}")


if __name__ == "__main__":
    build()
