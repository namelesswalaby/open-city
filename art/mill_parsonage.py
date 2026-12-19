"""Standing List Round 21 (1/4, Tolvermill): 1838 Glebe Parsonage & Study (`mill_parsonage`).

Design sheet: `staging/gemini/design_mill_parsonage.md`.
Canonical lore (`mods/base/lore/city.md:592-605`): Two-storey Federal-Revival white-clapboard
village parsonage on a coursed creek-limestone plinth standing between Tolvermill Church (1834)
and the glebe land, featuring a symmetrical 5-bay green-shuttered front, pedimented Georgian
fanlight portico, twin brick end chimneys, east columned study veranda, rear 1:12 timber ramp,
walkable center-hall parlor & pastor's study, and blank parish notice board (`sign_panel`).

Key dimensions:
  - Overall: ~14.00 m wide (x = -6.70..+7.30 m) x 10.60 m deep (z = -5.40..+5.20 m)
    x 9.00 m tall to twin brick chimney pots.
  - Main block: 11.20 x 8.40 m (x = -6.40..+4.80 m, z = -4.20..+4.20 m), ground floor y = 0.68 m,
    eaves y = 6.18 m, slate gable ridge y = 8.38 m.
  - East study veranda: x = +4.80..+7.20 m, z = -3.40..+3.40 m under standing-seam shed roof.
  - Access: front 4-step limestone stair (0.170 m risers) to open +Z doorway (1.24 x 2.24 m);
    rear 4-step stone stair + full 1:12 timber ramp along -Z to open -Z doorway (1.20 x 2.20 m).
  - Two parts: `mill_parsonage` + `solid-colonly`.

Run with:  python3 art/build.py mill_parsonage
Writes mods/base/models/mill_parsonage.glb and art/data/mill_parsonage.json.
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
    "clapboard": "#ede8dc",      # warm off-white painted Federal clapboard siding
    "trim": "#f6f3eb",           # crisp white cornerboards, cornice, columns & balusters
    "shutter_green": "#264736",  # deep heritage bottle-green shutters, door leaf & sign frame
    "stone": "#8f8b80",          # coursed creek-limestone foundation plinth & front/rear steps
    "stone_cap": "#aba69a",      # dressed limestone watertable & step nosings
    "brick": "#8d4739",          # warm red-brick end chimneys & parlor fireplace hearth
    "slate": "#3d444c",          # dark slate gable roof & veranda standing-seam shed roof
    "porch_deck": "#6a7175",     # painted slate-grey porch & ramp decking boards
    "floor_pine": "#b58b5b",     # interior varnished honey-pine floor planks
    "oak": "#69482e",            # pastor's writing desk, bookshelves, parlor furniture & mantle
    "rug": "#7d3832",            # woven burgundy parlor hearth rug
    "iron": "#292d31",           # wrought-iron stoop handrails & chimney flues
    "glass": "#83a7b2",          # 6-over-6 multipane windows & Georgian fanlight
    "lamp": "#f8e8ac",           # portico entry lantern & study desk lamp
    "sign_panel": "#f2ede0",     # blank parish notice board beside front stoop
}

# Main house coordinates (centered at XC = -0.80 so east veranda balances overall model near x = 0)
X0, X1 = -6.40, 4.80             # 11.20 m wide main block
XC = (X0 + X1) * 0.5             # -0.80 m symmetry axis of the 5-bay house
Z0, Z1 = -4.20, 4.20             # 8.40 m deep main block
WT = 0.28                        # exterior frame wall thickness
Y_FL = 0.68                      # ground floor & porch deck height (4 x 0.170 m risers)
Y_EAVE = 6.18                    # two-storey cornice eave height (5.50 m wall above plinth)
Y_RIDGE = 8.42                   # gable roof ridge height

# 5-bay symmetrical window/door X positions (2.05 m bay spacing around XC = -0.80)
BAYS = (XC - 4.10, XC - 2.05, XC, XC + 2.05, XC + 4.10)  # -4.90, -2.85, -0.80, +1.25, +3.30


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


def add_roof_slope_z(b, z0, z1, x_a, y_a, x_b, y_b, thick, mat):
    """Sloped roof slab spanning X from (x_a, y_a) to (x_b, y_b), extruded along Z."""
    dx = x_b - x_a
    dy = y_b - y_a
    L = math.hypot(dx, dy)
    nx = -dy / L * thick
    ny = dx / L * thick
    if ny < 0:
        nx, ny = -nx, -ny
    pts = [(x_a, y_a), (x_b, y_b), (x_b + nx, y_b + ny), (x_a + nx, y_a + ny)]
    add_prism_xy_z(b, pts, z0, z1, mat)


def add_sloped_bar_x(b, x0, y0, x1, y1, z, thick, mat):
    """Sloped handrail bar running in XY at fixed Z."""
    dx = x1 - x0
    dy = y1 - y0
    L = math.hypot(dx, dy)
    nx = -dy / L * (thick * 0.5)
    ny = dx / L * (thick * 0.5)
    pts = [(x0 - nx, y0 - ny), (x1 - nx, y1 - ny), (x1 + nx, y1 + ny), (x0 + nx, y0 + ny)]
    add_prism_xy_z(b, pts, z - thick * 0.5, z + thick * 0.5, mat)


def add_sloped_bar_z(b, z0, y0, z1, y1, x, thick, mat):
    """Sloped handrail bar running in ZY at fixed X."""
    dz = z1 - z0
    dy = y1 - y0
    L = math.hypot(dz, dy)
    nz = -dy / L * (thick * 0.5)
    ny = dz / L * (thick * 0.5)
    pts = [(z0 - nz, y0 - ny), (z1 - nz, y1 - ny), (z1 + nz, y1 + ny), (z0 + nz, y0 + ny)]
    add_prism_yz_x(b, pts, x - thick * 0.5, x + thick * 0.5, mat)


def add_federal_window(b, cx, cy, z_face, normal_z, m, w=0.90, h=1.46, shutters=True):
    """6-over-6 Federal sash window with white casing, lintel, sill & heritage bottle-green shutters."""
    nz = normal_z
    b.box((cx, cy, z_face + nz * 0.025), (w, h, 0.05), m["glass"])
    # White Federal casing, projecting sill & moulded lintel cap
    b.box((cx, cy - h * 0.5 - 0.04, z_face + nz * 0.06), (w + 0.20, 0.08, 0.12), m["trim"])
    b.box((cx, cy + h * 0.5 + 0.06, z_face + nz * 0.06), (w + 0.24, 0.12, 0.12), m["trim"])
    for sx in (-1.0, 1.0):
        b.box((cx + sx * (w * 0.5 + 0.045), cy, z_face + nz * 0.04), (0.09, h + 0.08, 0.08), m["trim"])
    # Sash meeting rail & muntins
    b.box((cx, cy, z_face + nz * 0.055), (w, 0.055, 0.04), m["trim"])
    b.box((cx, cy, z_face + nz * 0.055), (0.04, h, 0.04), m["trim"])
    if shutters:
        sw = 0.36
        for sx in (-1.0, 1.0):
            b.box((cx + sx * (w * 0.5 + 0.09 + sw * 0.5), cy, z_face + nz * 0.045),
                  (sw, h, 0.05), m["shutter_green"])


def add_side_window(b, x_face, normal_x, cy, cz, m, w=0.96, h=1.46, shutters=True):
    """Side-wall 6-over-6 Federal window on -X or +X gable facade."""
    nx = normal_x
    b.box((x_face + nx * 0.025, cy, cz), (0.05, h, w), m["glass"])
    b.box((x_face + nx * 0.06, cy - h * 0.5 - 0.04, cz), (0.12, 0.08, w + 0.22), m["trim"])
    b.box((x_face + nx * 0.06, cy + h * 0.5 + 0.06, cz), (0.12, 0.12, w + 0.24), m["trim"])
    for sz in (-1.0, 1.0):
        b.box((x_face + nx * 0.04, cy, cz + sz * (w * 0.5 + 0.045)), (0.08, h + 0.08, 0.09), m["trim"])
    b.box((x_face + nx * 0.055, cy, cz), (0.04, 0.055, w), m["trim"])
    b.box((x_face + nx * 0.055, cy, cz), (0.04, h, 0.04), m["trim"])
    if shutters:
        sw = w * 0.42
        for sz in (-1.0, 1.0):
            b.box((x_face + nx * 0.045, cy, cz + sz * (w * 0.5 + 0.09 + sw * 0.5)),
                  (0.05, h, sw), m["shutter_green"])


def add_balustrade(b, x0, x1, z0, z1, y_base, h, m):
    """White Federal spindle balustrade between (x0, z0) and (x1, z1)."""
    dx, dz = x1 - x0, z1 - z0
    L = math.hypot(dx, dz)
    # Top & bottom rails
    if abs(dx) >= abs(dz):
        b.box(((x0 + x1) * 0.5, y_base + h - 0.04, z0), (L, 0.08, 0.08), m["trim"])
        b.box(((x0 + x1) * 0.5, y_base + 0.10, z0), (L, 0.06, 0.07), m["trim"])
        b.hit(((x0 + x1) * 0.5, y_base + h * 0.5, z0), (L, h, 0.12))
    else:
        b.box((x0, y_base + h - 0.04, (z0 + z1) * 0.5), (0.08, 0.08, L), m["trim"])
        b.box((x0, y_base + 0.10, (z0 + z1) * 0.5), (0.07, 0.06, L), m["trim"])
        b.hit((x0, y_base + h * 0.5, (z0 + z1) * 0.5), (0.12, h, L))
    n_sp = max(2, int(round(L / 0.28)))
    for i in range(1, n_sp):
        t = i / n_sp
        px = x0 + dx * t
        pz = z0 + dz * t
        b.box((px, y_base + h * 0.5, pz), (0.04, h - 0.14, 0.04), m["trim"])


def build():
    oc.reset()
    m = {}
    for role, col in COLOURS.items():
        if role in ("glass", "lamp"):
            rough = 0.20
        elif role in ("floor_pine", "shutter_green", "sign_panel"):
            rough = 0.45
        else:
            rough = 0.85
        m[role] = oc.mat(role, col, rough=rough)

    b = Build("mill_parsonage", solid_name="solid-colonly")
    b.first = m["clapboard"]

    # --- 1. Coursed Creek-Limestone Foundation Plinth & Ground Floor ---
    b.box((XC, Y_FL * 0.5, 0.0), (X1 - X0 + 0.08, Y_FL, Z1 - Z0 + 0.08), m["stone"])
    b.box((XC, Y_FL - 0.03, 0.0), (X1 - X0 + 0.14, 0.08, Z1 - Z0 + 0.14), m["stone_cap"])
    # Interior varnished honey-pine floor slab (flush on top of foundation)
    b.box((XC, Y_FL - 0.015, 0.0), (X1 - X0 - WT * 2.0 + 0.04, 0.04, Z1 - Z0 - WT * 2.0 + 0.04), m["floor_pine"])
    b.hit((XC, Y_FL * 0.5, 0.0), (X1 - X0 + 0.10, Y_FL, Z1 - Z0 + 0.10))

    # --- 2. Two-Storey White Clapboard Exterior Shell (Open +Z and -Z Center Doorways) ---
    WALL_H = Y_EAVE - Y_FL  # 5.50 m
    DOOR_W = 1.28           # 1.28 m wide open walk-in front/back doorways
    DOOR_H = 2.26           # 2.26 m tall open doorway

    # Front (+Z) & Rear (-Z) walls with central open doorways at x = XC = -0.80
    for wz, sgn in ((Z1 - WT * 0.5, 1.0), (Z0 + WT * 0.5, -1.0)):
        # Left wing (X0 .. XC - DOOR_W/2) & Right wing (XC + DOOR_W/2 .. X1)
        left_x0, left_x1 = X0, XC - DOOR_W * 0.5
        right_x0, right_x1 = XC + DOOR_W * 0.5, X1
        b.box(((left_x0 + left_x1) * 0.5, Y_FL + WALL_H * 0.5, wz), (left_x1 - left_x0, WALL_H, WT), m["clapboard"])
        b.box(((right_x0 + right_x1) * 0.5, Y_FL + WALL_H * 0.5, wz), (right_x1 - right_x0, WALL_H, WT), m["clapboard"])
        # Header & 2nd floor above the open doorway
        hdr_h = WALL_H - DOOR_H
        b.box((XC, Y_FL + DOOR_H + hdr_h * 0.5, wz), (DOOR_W + 0.04, hdr_h, WT), m["clapboard"])
        b.hit(((left_x0 + left_x1) * 0.5, Y_FL + WALL_H * 0.5, wz), (left_x1 - left_x0, WALL_H, WT + 0.04))
        b.hit(((right_x0 + right_x1) * 0.5, Y_FL + WALL_H * 0.5, wz), (right_x1 - right_x0, WALL_H, WT + 0.04))
        # White doorway casing & swung-open bottle-green paneled door leaf pinned inside hall
        b.box((XC, Y_FL + DOOR_H + 0.05, wz + sgn * 0.04), (DOOR_W + 0.24, 0.10, WT + 0.08), m["trim"])
        for dx_s in (-1.0, 1.0):
            b.box((XC + dx_s * (DOOR_W * 0.5 + 0.05), Y_FL + DOOR_H * 0.5, wz + sgn * 0.04),
                  (0.10, DOOR_H, WT + 0.08), m["trim"])
        # Swung-open door leaf tucked flat against interior jamb
        b.box((XC + DOOR_W * 0.5 - 0.08, Y_FL + DOOR_H * 0.5 - 0.02, wz - sgn * 0.58),
              (0.06, DOOR_H - 0.06, 1.04), m["shutter_green"])

    # West (-X) & East (+X) solid walls + closed triangular gable attic ends
    for wx in (X0 + WT * 0.5, X1 - WT * 0.5):
        b.box((wx, Y_FL + WALL_H * 0.5, 0.0), (WT, WALL_H, Z1 - Z0), m["clapboard"])
        b.hit((wx, Y_FL + WALL_H * 0.5, 0.0), (WT + 0.04, WALL_H, Z1 - Z0))
        # Airtight triangular gable attic wall (y = Y_EAVE..Y_RIDGE)
        gable_pts = [(Z0, Y_EAVE), (Z1, Y_EAVE), (0.0, Y_RIDGE)]
        add_prism_yz_x(b, gable_pts, wx - WT * 0.5, wx + WT * 0.5, m["clapboard"])

    # Classic Federal white cornerboard pilasters & deep eave frieze cornice
    for cx in (X0, X1):
        for cz in (Z0, Z1):
            b.box((cx, Y_FL + WALL_H * 0.5, cz), (0.20, WALL_H, 0.20), m["trim"])
    for wz in (Z0 - 0.06, Z1 + 0.06):
        b.box((XC, Y_EAVE - 0.14, wz), (X1 - X0 + 0.24, 0.28, 0.14), m["trim"])
    for wx in (X0 - 0.06, X1 + 0.06):
        b.box((wx, Y_EAVE - 0.14, 0.0), (0.14, 0.28, Z1 - Z0 + 0.24), m["trim"])

    # 2nd-floor ceiling / interior floor divider slab (closes view upward inside)
    b.box((XC, Y_FL + 2.86, 0.0), (X1 - X0 - 0.30, 0.16, Z1 - Z0 - 0.30), m["trim"])

    # --- 3. Symmetrical 5-Bay Front & Rear Federal Windows + Side Gable Windows ---
    Y_W1 = Y_FL + 1.56    # 1st-floor window center (y = 2.24 m)
    Y_W2 = Y_FL + 4.22    # 2nd-floor window center (y = 4.90 m)
    # Front (+Z): 4 ground-floor windows + 5 second-floor windows (center bay over portico)
    for bx in BAYS:
        add_federal_window(b, bx, Y_W2, Z1, 1.0, m, shutters=True)
        if abs(bx - XC) > 0.1:
            add_federal_window(b, bx, Y_W1, Z1, 1.0, m, shutters=True)
    # Rear (-Z): 4 ground-floor windows + 5 second-floor windows
    for bx in BAYS:
        add_federal_window(b, bx, Y_W2, Z0, -1.0, m, shutters=True)
        if abs(bx - XC) > 0.1:
            add_federal_window(b, bx, Y_W1, Z0, -1.0, m, shutters=True)
    # West (-X) & East (+X) gable facades: paired windows flanking the central brick chimneys + attic oculus/louvers
    for wx, nx in ((X0, -1.0), (X1, 1.0)):
        for wz in (-2.45, 2.45):
            add_side_window(b, wx, nx, Y_W1, wz, m, shutters=True)
            add_side_window(b, wx, nx, Y_W2, wz, m, shutters=True)
        # Small white louvered gable attic vent flanking chimney
        for vz in (-1.35, 1.35):
            b.box((wx + nx * 0.04, Y_EAVE + 0.85, vz), (0.08, 0.72, 0.48), m["trim"])
            b.box((wx + nx * 0.06, Y_EAVE + 0.85, vz), (0.06, 0.56, 0.34), m["shutter_green"])

    # --- 4. Dark Welsh-Slate Gable Roof & Twin Corbelled Red-Brick End Chimneys ---
    OVER_X = 0.34
    OVER_Z = 0.42
    # Slope from ridge (z=0, y=Y_RIDGE) down to +Z and -Z eaves (z=+-4.62)
    slope_dy = (Y_RIDGE - Y_EAVE) / (Z1 - 0.0)
    y_eave_out = Y_EAVE - slope_dy * OVER_Z
    add_roof_slope_x(b, X0 - OVER_X, X1 + OVER_X, 0.0, Y_RIDGE, Z1 + OVER_Z, y_eave_out, 0.16, m["slate"])
    add_roof_slope_x(b, X0 - OVER_X, X1 + OVER_X, -(Z1 + OVER_Z), y_eave_out, 0.0, Y_RIDGE, 0.16, m["slate"])
    # Ridge cap beam & crisp white raking gable bargeboards
    b.box((XC, Y_RIDGE + 0.15, 0.0), (X1 - X0 + OVER_X * 2.0 + 0.04, 0.12, 0.22), m["slate"])
    for gx in (X0 - OVER_X + 0.04, X1 + OVER_X - 0.04):
        add_roof_slope_x(b, gx - 0.04, gx + 0.04, 0.0, Y_RIDGE - 0.08, Z1 + OVER_Z, y_eave_out - 0.08, 0.14, m["trim"])
        add_roof_slope_x(b, gx - 0.04, gx + 0.04, -(Z1 + OVER_Z), y_eave_out - 0.08, 0.0, Y_RIDGE - 0.08, 0.14, m["trim"])

    # Twin exterior corbelled red-brick end chimneys (west x = X0-0.24, east x = X1+0.24) rising to y = 9.00 m
    for cx_ch in (X0 - 0.22, X1 + 0.22):
        # Lower broad chimney breast (y = 0..4.20 m) tapering to upper shaft (y = 4.20..8.68 m)
        b.box((cx_ch, 2.10, 0.0), (0.64, 4.20, 1.48), m["brick"])
        b.box((cx_ch, 6.44, 0.0), (0.52, 4.48, 1.12), m["brick"])
        # Corbelled brick cap & limestone coping + twin iron chimney pots (top y = 9.00 m)
        b.box((cx_ch, 8.66, 0.0), (0.64, 0.14, 1.26), m["brick"])
        b.box((cx_ch, 8.76, 0.0), (0.68, 0.08, 1.30), m["stone_cap"])
        for pz in (-0.28, 0.28):
            b.box((cx_ch, 8.90, pz), (0.20, 0.20, 0.20), m["iron"])
        b.hit((cx_ch, 2.20, 0.0), (0.68, 4.40, 1.52))

    # --- 5. Front Pedimented Georgian Portico, Fanlight, 4-Step Stone Stoop & Parish Notice Board (+Z) ---
    ST_X0, ST_X1 = XC - 1.35, XC + 1.35   # 2.70 m wide portico stoop
    ST_Z0, ST_Z1 = Z1, Z1 + 1.45          # 1.45 m deep stoop landing (z = +4.20..+5.65 m)
    b.box((XC, Y_FL * 0.5, (ST_Z0 + ST_Z1) * 0.5), (ST_X1 - ST_X0, Y_FL, ST_Z1 - ST_Z0), m["stone"])
    b.box((XC, Y_FL - 0.03, (ST_Z0 + ST_Z1) * 0.5), (ST_X1 - ST_X0 + 0.08, 0.08, ST_Z1 - ST_Z0 + 0.06), m["stone_cap"])
    b.hit((XC, Y_FL * 0.5, (ST_Z0 + ST_Z1) * 0.5), (ST_X1 - ST_X0, Y_FL, ST_Z1 - ST_Z0))

    # 4-step front limestone stair (4 x 0.170 m risers, 0.30 m treads, z = +5.65..+6.85 m -> wait keep compact!)
    # Shift stoop slightly tighter: ST_Z1 = Z1 + 1.15 (z = 5.35), 4 steps z = 5.35..6.55 -> compact & graceful!
    # Actually let's use 4 steps of 0.28 m tread starting at ST_Z1 (total projection 2.57 m from front wall):
    for i in range(4):
        sh = (4 - i) * 0.170
        sz0 = ST_Z1 + i * 0.28
        sz1 = sz0 + 0.28
        b.box((XC, sh * 0.5, (sz0 + sz1) * 0.5), (2.10, sh, 0.28), m["stone"])
        b.box((XC, sh - 0.025, (sz0 + sz1) * 0.5 + 0.01), (2.14, 0.05, 0.30), m["stone_cap"])
        b.hit((XC, sh * 0.5, (sz0 + sz1) * 0.5), (2.10, sh, 0.28))

    # Wrought-iron front stoop handrails flanking the 4-step stair
    for rx in (XC - 1.00, XC + 1.00):
        b.box((rx, Y_FL + 0.46, ST_Z1 - 0.04), (0.045, 0.92, 0.045), m["iron"])
        b.box((rx, 0.17 + 0.46, ST_Z1 + 1.04), (0.045, 0.92, 0.045), m["iron"])
        add_sloped_bar_z(b, ST_Z1 - 0.04, Y_FL + 0.90, ST_Z1 + 1.06, 0.17 + 0.90, rx, 0.045, m["iron"])

    # Twin fluted white Georgian portico columns, entablature & triangular pediment roof (clears 2nd-floor sill at y=4.13 m)
    PORT_Y_TOP = Y_FL + 2.54  # 3.22 m
    for cx_col in (ST_X0 + 0.20, ST_X1 - 0.20):
        b.box((cx_col, Y_FL + 0.10, ST_Z1 - 0.18), (0.28, 0.20, 0.28), m["trim"])
        b.box((cx_col, Y_FL + 1.27, ST_Z1 - 0.18), (0.20, 2.20, 0.20), m["trim"])
        b.box((cx_col, PORT_Y_TOP - 0.08, ST_Z1 - 0.18), (0.28, 0.16, 0.28), m["trim"])
        b.hit((cx_col, Y_FL + 1.27, ST_Z1 - 0.18), (0.28, 2.54, 0.28))
    # Portico entablature frieze & triangular pediment tympanum (peak y = 3.98 m, 0.15 m clear below 2nd-floor sill)
    b.box((XC, PORT_Y_TOP + 0.10, (ST_Z0 + ST_Z1) * 0.5), (ST_X1 - ST_X0 + 0.10, 0.20, ST_Z1 - ST_Z0 + 0.08), m["trim"])
    ped_pts = [(ST_X0 - 0.10, PORT_Y_TOP + 0.20), (ST_X1 + 0.10, PORT_Y_TOP + 0.20), (XC, PORT_Y_TOP + 0.72)]
    add_prism_xy_z(b, ped_pts, ST_Z0, ST_Z1 + 0.04, m["trim"])
    add_roof_slope_z(b, ST_Z0 - 0.04, ST_Z1 + 0.16, ST_X0 - 0.20, PORT_Y_TOP + 0.16, XC, PORT_Y_TOP + 0.76, 0.09, m["slate"])
    add_roof_slope_z(b, ST_Z0 - 0.04, ST_Z1 + 0.16, XC, PORT_Y_TOP + 0.76, ST_X1 + 0.20, PORT_Y_TOP + 0.16, 0.09, m["slate"])
    # Semicircular Federal fanlight over front doorway + hanging portico lantern
    fan_pts = [(XC - 0.58, Y_FL + 2.30), (XC - 0.40, Y_FL + 2.52), (XC, Y_FL + 2.60),
               (XC + 0.40, Y_FL + 2.52), (XC + 0.58, Y_FL + 2.30)]
    add_prism_xy_z(b, fan_pts, Z1 - 0.02, Z1 + 0.06, m["glass"])
    b.box((XC, PORT_Y_TOP - 0.18, Z1 + 0.72), (0.05, 0.20, 0.05), m["iron"])
    b.box((XC, PORT_Y_TOP - 0.36, Z1 + 0.72), (0.18, 0.22, 0.18), m["lamp"])

    # Freestanding Parish Notice Board (`sign_panel`, 0.78 x 0.56 m) west of front stoop
    NB_X, NB_Z = -4.05, Z1 + 1.05
    for px in (NB_X - 0.44, NB_X + 0.44):
        b.box((px, 0.86, NB_Z), (0.08, 1.72, 0.08), m["trim"])
    b.box((NB_X, 1.38, NB_Z), (0.94, 0.70, 0.08), m["shutter_green"])
    b.box((NB_X, 1.76, NB_Z), (1.06, 0.08, 0.20), m["slate"])  # mini weather hood
    b.box((NB_X, 1.38, NB_Z + 0.042), (0.78, 0.56, 0.04), m["sign_panel"])

    # --- 6. East Columned Study Veranda (+X, x = +4.80..+7.20 m, z = -3.40..+3.40 m) ---
    VX0, VX1 = X1, X1 + 2.40      # +4.80..+7.20 m
    VZ0, VZ1 = -3.40, 3.40        # 6.80 m long side porch
    # Stone piers + painted slate-grey timber deck (y = 0.68 m)
    b.box(((VX0 + VX1) * 0.5, Y_FL - 0.06, 0.0), (VX1 - VX0, 0.12, VZ1 - VZ0), m["porch_deck"])
    b.box(((VX0 + VX1) * 0.5, (Y_FL - 0.12) * 0.5, 0.0), (VX1 - VX0 - 0.12, Y_FL - 0.12, VZ1 - VZ0 - 0.12), m["stone"])
    b.hit(((VX0 + VX1) * 0.5, Y_FL * 0.5, 0.0), (VX1 - VX0, Y_FL, VZ1 - VZ0))
    # Four white square veranda columns + beam + standing-seam tin shed roof (y = 3.55 -> 3.05 m)
    VP_H = 2.40  # top of columns y = 3.08 m
    for vz_p in (-3.28, -1.10, 1.10, 3.28):
        b.box((VX1 - 0.12, Y_FL + VP_H * 0.5, vz_p), (0.16, VP_H, 0.16), m["trim"])
        b.hit((VX1 - 0.12, Y_FL + VP_H * 0.5, vz_p), (0.20, VP_H, 0.20))
    b.box((VX1 - 0.12, Y_FL + VP_H + 0.08, 0.0), (0.18, 0.18, VZ1 - VZ0), m["trim"])
    add_roof_slope_z(b, VZ0 - 0.18, VZ1 + 0.18, VX0 - 0.04, Y_FL + VP_H + 0.62, VX1 + 0.26, Y_FL + VP_H + 0.08, 0.10, m["slate"])
    # White spindle balustrades wrapping +Z, +X, and -Z edges of the study veranda
    add_balustrade(b, VX0, VX1 - 0.12, VZ1 - 0.10, VZ1 - 0.10, Y_FL, 0.92, m)
    add_balustrade(b, VX1 - 0.12, VX1 - 0.12, VZ0 + 0.10, VZ1 - 0.10, Y_FL, 0.92, m)
    add_balustrade(b, VX0, VX1 - 0.12, VZ0 + 0.10, VZ0 + 0.10, Y_FL, 0.92, m)
    # Two wooden porch chairs facing east toward the church green
    for cz in (-1.65, 1.65):
        b.box((VX0 + 1.00, Y_FL + 0.44, cz), (0.58, 0.06, 0.58), m["oak"])
        b.box((VX0 + 0.74, Y_FL + 0.78, cz), (0.06, 0.68, 0.56), m["oak"])
        for lx in (-0.24, 0.24):
            for lz in (-0.24, 0.24):
                b.box((VX0 + 1.00 + lx, Y_FL + 0.22, cz + lz), (0.06, 0.44, 0.06), m["oak"])

    # --- 7. Rear Garden Landing, 4-Step Stone Stair & Full 1:12 Timber Access Ramp (-Z) ---
    RL_Z0, RL_Z1 = Z0 - 1.40, Z0    # rear landing z = -5.60..-4.20 m (1.40 m clear depth)
    RL_X0, RL_X1 = XC - 1.30, XC + 0.90  # x = -2.10..+0.10 m (2.20 m wide upper landing)
    b.box(((RL_X0 + RL_X1) * 0.5, Y_FL * 0.5, (RL_Z0 + RL_Z1) * 0.5),
          (RL_X1 - RL_X0, Y_FL, RL_Z1 - RL_Z0), m["stone"])
    b.box(((RL_X0 + RL_X1) * 0.5, Y_FL - 0.03, (RL_Z0 + RL_Z1) * 0.5),
          (RL_X1 - RL_X0 + 0.06, 0.08, RL_Z1 - RL_Z0 + 0.06), m["porch_deck"])
    b.hit(((RL_X0 + RL_X1) * 0.5, Y_FL * 0.5, (RL_Z0 + RL_Z1) * 0.5),
          (RL_X1 - RL_X0, Y_FL, RL_Z1 - RL_Z0))
    # Rear awning hood over kitchen doorway with diagonal timber knee brackets
    add_roof_slope_x(b, XC - 1.05, XC + 1.05, Z0 - 1.05, Y_FL + 2.48, Z0, Y_FL + 2.84, 0.09, m["slate"])
    for bx_k in (XC - 0.86, XC + 0.86):
        add_sloped_bar_z(b, Z0, Y_FL + 2.02, Z0 - 0.84, Y_FL + 2.54, bx_k, 0.07, m["trim"])

    # 4-step stone stair descending west (-X) from rear landing (x = -3.22..-2.10 m)
    for i in range(4):
        sh = (4 - i) * 0.170
        sx1 = RL_X0 - i * 0.28
        sx0 = sx1 - 0.28
        b.box(((sx0 + sx1) * 0.5, sh * 0.5, (RL_Z0 + RL_Z1) * 0.5), (0.28, sh, RL_Z1 - RL_Z0 - 0.12), m["stone"])
        b.box(((sx0 + sx1) * 0.5, sh - 0.025, (RL_Z0 + RL_Z1) * 0.5), (0.30, 0.05, RL_Z1 - RL_Z0 - 0.08), m["stone_cap"])
        b.hit(((sx0 + sx1) * 0.5, sh * 0.5, (RL_Z0 + RL_Z1) * 0.5), (0.28, sh, RL_Z1 - RL_Z0 - 0.12))
    # West stair handrails
    for rz in (RL_Z0 + 0.10, RL_Z1 - 0.10):
        b.box((RL_X0, Y_FL + 0.45, rz), (0.045, 0.90, 0.045), m["iron"])
        b.box((RL_X0 - 1.06, 0.17 + 0.45, rz), (0.045, 0.90, 0.045), m["iron"])
        add_sloped_bar_x(b, RL_X0, Y_FL + 0.90, RL_X0 - 1.08, 0.17 + 0.90, rz, 0.045, m["iron"])

    # Full 1:12 timber access ramp running east along -Z from x = +0.10 (y = 0.68) down to x = +6.90 (y = 0.00 -> wait 8.16 m!)
    # 0.68 * 12 = 8.16 m -> if we start at RL_X1 = +0.10, +0.10 + 8.16 = +8.26 m; let's adjust RL_X1 = -0.96 so ramp runs x = -0.96..+7.20 m (flush with east veranda line +7.20 m!)
    # Check: door is at XC = -0.80 (-1.44..-0.16), so RL_X1 = +0.10 is needed to clear the doorway!
    # At 0.68 m rise over 7.10 m (x = +0.10..+7.20 m) slope is 9.5%; wait let's keep strict <= 1:12 (8.33%)!
    # Easy: make ramp run from x = +0.10 (y = 0.68) to x = +7.30 (y = 0.04 ground apron) -> 0.64 / 7.20 = 1:11.25, OR extend to x = +7.80 -> 0.64 / 7.70 = 1:12.03 (exact 1:12!)!
    RMP_X0, RMP_X1 = RL_X1, RL_X1 + 7.70   # +0.10..+7.80 m (7.70 m run for 0.64 m rise = exact 1:12)
    rmp_pts = [(RMP_X0, 0.0), (RMP_X1, 0.0), (RMP_X1, 0.04), (RMP_X0, Y_FL)]
    add_prism_xy_z(b, rmp_pts, RL_Z0, RL_Z1, m["porch_deck"])
    # Walkable ramp stepped collision boxes (8 slices of 0.08 m)
    for i in range(8):
        t0, t1 = i / 8.0, (i + 1) / 8.0
        sx0 = RMP_X0 + (RMP_X1 - RMP_X0) * t0
        sx1 = RMP_X0 + (RMP_X1 - RMP_X0) * t1
        sy = Y_FL - (Y_FL - 0.04) * ((t0 + t1) * 0.5)
        b.hit(((sx0 + sx1) * 0.5, sy * 0.5, (RL_Z0 + RL_Z1) * 0.5), (sx1 - sx0 + 0.02, sy, RL_Z1 - RL_Z0))
    # Rear landing & sloped ramp white timber guardrails
    add_balustrade(b, RL_X0, RL_X1, RL_Z0 + 0.06, RL_Z0 + 0.06, Y_FL, 0.90, m)
    for rx in (RMP_X0, RMP_X0 + 1.92, RMP_X0 + 3.85, RMP_X0 + 5.78, RMP_X1):
        t = (rx - RMP_X0) / (RMP_X1 - RMP_X0)
        yr = Y_FL - (Y_FL - 0.04) * t
        b.box((rx, yr + 0.45, RL_Z0 + 0.06), (0.06, 0.90, 0.06), m["trim"])
        if rx > X1:
            b.box((rx, yr + 0.45, RL_Z1 - 0.06), (0.06, 0.90, 0.06), m["trim"])
    add_sloped_bar_x(b, RMP_X0, Y_FL + 0.90, RMP_X1, 0.04 + 0.90, RL_Z0 + 0.06, 0.06, m["trim"])
    add_sloped_bar_x(b, RMP_X0, Y_FL + 0.48, RMP_X1, 0.04 + 0.48, RL_Z0 + 0.06, 0.045, m["trim"])
    # Inner ramp rail where ramp clears house wall (x = +4.80..+7.80 m)
    add_sloped_bar_x(b, X1, Y_FL - (Y_FL - 0.04) * ((X1 - RMP_X0) / (RMP_X1 - RMP_X0)) + 0.90,
                     RMP_X1, 0.04 + 0.90, RL_Z1 - 0.06, 0.06, m["trim"])

    # --- 8. Walkable Ground-Floor Interior: Center Hall, West Parlor & East Pastor's Study ---
    # West parlor brick fireplace hearth & oak mantle against west wall (x = X0+0.36, z = 0)
    b.box((X0 + 0.42, Y_FL + 0.72, 0.0), (0.56, 1.44, 1.84), m["brick"])
    b.box((X0 + 0.46, Y_FL + 1.48, 0.0), (0.66, 0.10, 2.04), m["oak"])
    # Woven burgundy hearth rug & parlor settee + coffee table
    b.box((X0 + 2.40, Y_FL + 0.015, 0.0), (2.20, 0.032, 3.00), m["rug"])
    b.box((X0 + 2.85, Y_FL + 0.42, 0.0), (0.84, 0.44, 1.88), m["oak"])
    b.box((X0 + 3.22, Y_FL + 0.74, 0.0), (0.14, 0.56, 1.88), m["oak"])
    b.hit((X0 + 2.90, Y_FL + 0.50, 0.0), (0.90, 1.00, 1.90))

    # East pastor's study: built-in floor-to-ceiling timber bookshelves, oak writing desk & brass lamp
    b.box((X1 - 0.42, Y_FL + 1.32, -2.10), (0.44, 2.60, 2.80), m["oak"])
    b.box((X1 - 2.10, Y_FL + 0.74, 0.40), (1.46, 0.08, 0.84), m["oak"])
    for dx in (-0.62, 0.62):
        b.box((X1 - 2.10 + dx, Y_FL + 0.36, 0.40), (0.12, 0.72, 0.76), m["oak"])
    b.box((X1 - 1.75, Y_FL + 0.94, 0.25), (0.20, 0.32, 0.20), m["lamp"])  # warm study desk lamp
    b.hit((X1 - 2.10, Y_FL + 0.40, 0.40), (1.50, 0.80, 0.88))

    # --- 9. Export & Previews ---
    notes = (
        "Standing List Round 21 (1/4): 1838 Tolvermill Glebe Parsonage & Study (`mill_parsonage`, "
        "~14.20 x 11.40 x 9.00 m, +Z 5-bay Federal front, 2 parts `mill_parsonage` + `solid-colonly`, "
        "role `sign_panel`). Two-storey off-white Federal clapboard village parsonage on a coursed "
        "creek-limestone plinth with bottle-green louvered shutters, pedimented Georgian columned "
        "portico & fanlight over an open walk-in +Z doorway, twin corbelled red-brick end chimneys "
        "through a Welsh-slate gable roof, east columned study veranda with porch chairs, rear 4-step "
        "stone stair + full 1:12 timber ramp to open -Z garden doorway, walkable center-hall parlor "
        "(brick hearth & rug) and pastor's study (bookshelves, oak desk & lamp), and blank front "
        "parish notice board (`sign_panel`)."
    )
    record = oc.export("mill_parsonage", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    oc.preview("mill_parsonage", record["size_m"],
               shots=(("front", 32, 16), ("back", 212, 16)),
               middle=bl((0.20, 3.80, 0.0)))
    print(f"Built mill_parsonage: {record['triangles']} tris, size_m={record['size_m']}")


if __name__ == "__main__":
    build()
