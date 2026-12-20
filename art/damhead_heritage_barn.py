"""Standing List Round 23 (2/4, Damhead): 1894 Preserved Gambrel Barn (`damhead_heritage_barn`).

Design sheet: `staging/gemini/design_damhead_heritage_barn.md`.
Canonical lore (`docs/towns/damhead.md:46, 57, 61`): Preserved 1894 Hamilton-County red gambrel-roof
timber bank barn standing right beside `damhead_medical_office` along Damhead's greenway loop —
fieldstone foundation, heritage red board-and-batten siding with crisp white trim, 4-segment
standing-seam metal gambrel roof with projecting +Z hay-fork hood & twin white louvered ridge
cupolas, wide step-free open +Z/-Z walk-through portals with slid-open X-braced doors on steel
tracks, exposed oak bents & straw-stacked haylofts inside, plus manicured boxwood planters,
trailside bench & dressed Indiana-limestone heritage marker plaque (`sign_panel`).

Key dimensions:
  - Overall: ~15.00 m wide (x = -7.50..+7.50 m) x 20.60 m deep (z = -9.60..+11.00 m)
    x 12.60 m tall to twin white louvered cupola weathervanes.
  - Main barn body: 13.60 x 17.60 m (x = -6.80..+6.80 m, z = -8.80..+8.80 m), eaves y = 5.45 m,
    gambrel knee y = 8.95 m (x = +-4.45 m), ridge y = 10.65 m.
  - Step-free access: open 3.80 x 3.55 m +Z and -Z central walk-through barn portals.
  - Two parts: `damhead_heritage_barn` + `solid-colonly`.

Run with:  python3 art/build.py damhead_heritage_barn
Check:     python3 tools/model_holes.py damhead_heritage_barn
Writes mods/base/models/damhead_heritage_barn.glb and art/data/damhead_heritage_barn.json.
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
    "barn_red": "#8f2f27",       # restored heritage Midwest red vertical board-and-batten siding
    "trim_white": "#f2efe6",     # crisp painted white cornerboards, X-braces, windows & cupolas
    "stone": "#8b867b",          # coursed fieldstone lower barn foundation plinth
    "limestone": "#d7d0c0",      # dressed Indiana-limestone watertable, monument plinth & planters
    "roof_metal": "#3e444b",     # restored dark-slate standing-seam metal gambrel roof
    "roof_rib": "#2c3137",       # raised standing-seam metal roof ribs
    "oak": "#825d3c",            # interior heavy timber bents, stall rails & plank flooring
    "oak_dark": "#563d26",       # interior aisle sleepers & stall lower boards
    "straw": "#cfa95a",          # stacked golden hay bales visible in upper hayloft galleries
    "iron": "#292d32",           # sliding barn door overhead tracks, weathervanes & bronze trim
    "cedar": "#9d6c42",          # upscale trailside greenway bench slats
    "planter_leaf": "#3c633a",   # manicured Hamilton-County boxwood planters
    "paver": "#ded8cb",          # flush travertine greenway viewing apron (+Z)
    "glass": "#80a2ad",          # white-trimmed 6-pane stable & hayloft windows
    "lamp": "#f9e9af",           # warm hanging vintage enamel barn pendants
    "sign_panel": "#f4efe2",     # blank barn lintel & municipal limestone heritage plaque
}

HW = 6.80                        # 13.60 m wide barn (x = -6.80..+6.80 m)
HD = 8.80                        # 17.60 m deep barn (z = -8.80..+8.80 m)
WT = 0.34                        # heavy timber & stone wall thickness
Y_FOUND = 1.15                   # fieldstone foundation plinth height
Y_EAVE = 5.45                    # barn side wall eave height
KNEE_X, KNEE_Y = 4.45, 8.95      # classic Midwest gambrel roof break
Y_RIDGE = 10.65                  # gambrel roof peak height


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


def add_roof_slope_z(b, z0, z1, x_a, y_a, x_b, y_b, thick, mat):
    """Sloped gambrel roof panel spanning X from (x_a, y_a) to (x_b, y_b), extruded along Z."""
    dx, dy = x_b - x_a, y_b - y_a
    L = math.hypot(dx, dy)
    nx, ny = -dy / L * thick, dx / L * thick
    if ny < 0:
        nx, ny = -nx, -ny
    pts = [(x_a, y_a), (x_b, y_b), (x_b + nx, y_b + ny), (x_a + nx, y_a + ny)]
    add_prism_xy_z(b, pts, z0, z1, mat)


def add_diag_z(b, x0, y0, x1, y1, z, thick, mat):
    """Diagonal white X-brace bar on a barn door or interior knee brace in XY plane at fixed Z."""
    dx, dy = x1 - x0, y1 - y0
    L = math.hypot(dx, dy)
    nx, ny = -dy / L * (thick * 0.5), dx / L * (thick * 0.5)
    pts = [(x0 - nx, y0 - ny), (x1 - nx, y1 - ny), (x1 + nx, y1 + ny), (x0 + nx, y0 + ny)]
    add_prism_xy_z(b, pts, z - thick * 0.5, z + thick * 0.5, mat)


def add_barn_window_x(b, x_face, nx, cy, cz, m, w=1.08, h=1.24):
    """White-trimmed 6-pane stable window along east/west barn flanks."""
    b.box((x_face + nx * 0.025, cy, cz), (0.05, h, w), m["glass"])
    b.box((x_face + nx * 0.045, cy + h * 0.5 + 0.04, cz), (0.09, 0.10, w + 0.22), m["trim_white"])
    b.box((x_face + nx * 0.05, cy - h * 0.5 - 0.04, cz), (0.10, 0.09, w + 0.22), m["trim_white"])
    for sz in (-1.0, 1.0):
        b.box((x_face + nx * 0.04, cy, cz + sz * (w * 0.5 + 0.045)), (0.08, h + 0.08, 0.09), m["trim_white"])
    b.box((x_face + nx * 0.055, cy, cz), (0.04, 0.05, w), m["trim_white"])
    b.box((x_face + nx * 0.055, cy, cz), (0.04, h, 0.045), m["trim_white"])


def add_cupola(b, cz, m):
    """White-timber square louvered Midwest barn ridge cupola with dark pyramid cap & weathervane."""
    # Base plinth straddling gambrel ridge (y = 10.30..11.00 m)
    b.box((0.0, 10.75, cz), (1.76, 0.90, 1.76), m["trim_white"])
    b.box((0.0, 11.24, cz), (1.92, 0.09, 1.92), m["barn_red"])
    # Louvered lantern stage (y = 11.28..12.04 m)
    b.box((0.0, 11.66, cz), (1.52, 0.76, 1.52), m["trim_white"])
    b.box((0.0, 11.66, cz), (1.58, 0.52, 0.96), m["roof_metal"])
    b.box((0.0, 11.66, cz), (0.96, 0.52, 1.58), m["roof_metal"])
    # Pyramid standing-seam dark cap (y = 12.04..12.56 m) with shared vertices
    y0, y1 = 12.04, 12.58
    c_base = [(-0.98, -0.98), (0.98, -0.98), (0.98, 0.98), (-0.98, 0.98)]
    rb = [b.seen._v(*bl((dx, y0, cz + dz))) for dx, dz in c_base]
    vt = b.seen._v(*bl((0.0, y1, cz)))
    slot = b.seen._slot(m["roof_metal"])
    b.seen.bm.faces.new(list(reversed(rb))).material_index = slot
    for i in range(4):
        j = (i + 1) % 4
        b.seen.bm.faces.new([rb[i], rb[j], vt]).material_index = slot
    # Iron weathervane finial
    b.box((0.0, y1 + 0.18, cz), (0.05, 0.36, 0.05), m["iron"])
    b.box((0.0, y1 + 0.26, cz), (0.54, 0.05, 0.05), m["iron"])


def build():
    oc.reset()
    m = {}
    for role, col in COLOURS.items():
        if role in ("glass", "lamp"):
            rough = 0.20
        elif role in ("roof_metal", "roof_rib", "barn_red", "paver", "sign_panel"):
            rough = 0.48
        else:
            rough = 0.86
        m[role] = oc.mat(role, col, rough=rough)

    b = Build("damhead_heritage_barn", solid_name="solid-colonly")
    b.first = m["barn_red"]

    # --- 1. Flush Floor Slab & Greenway Travertine Viewing Apron (+Z) ---
    b.box((0.0, 0.03, 0.0), (HW * 2.0 + 0.16, 0.06, HD * 2.0 + 0.16), m["oak_dark"])
    b.box((0.0, 0.032, 0.0), (4.20, 0.064, HD * 2.0 + 0.20), m["paver"])       # clean central paved walk aisle
    b.box((0.0, 0.03, HD + 1.05), (HW * 2.0 + 0.40, 0.06, 2.10), m["paver"])   # front greenway viewing apron
    b.box((0.0, 0.03, -HD - 0.55), (5.20, 0.06, 1.10), m["paver"])             # rear trail landing
    b.hit((0.0, 0.03, 0.40), (HW * 2.0 + 0.50, 0.06, HD * 2.0 + 3.40))

    # --- 2. Fieldstone Plinth & Heritage Barn-Red Exterior Shell (Open +Z & -Z Portals) ---
    DOOR_W, DOOR_H = 3.80, 3.55

    # East & West flank walls (x = +-HW, z = -HD..+HD): fieldstone plinth + red timber + 4 stable windows each
    for sx_sign in (-1.0, 1.0):
        wx = sx_sign * (HW - WT * 0.5)
        b.box((wx, Y_FOUND * 0.5, 0.0), (WT + 0.04, Y_FOUND, HD * 2.0), m["stone"])
        b.box((sx_sign * (HW + 0.04), Y_FOUND + 0.04, 0.0), (0.14, 0.10, HD * 2.0 + 0.16), m["limestone"])
        b.box((wx, Y_FOUND + (Y_EAVE - Y_FOUND) * 0.5, 0.0), (WT, Y_EAVE - Y_FOUND, HD * 2.0), m["barn_red"])
        b.hit((wx, Y_EAVE * 0.5, 0.0), (WT + 0.06, Y_EAVE, HD * 2.0))
        # Crisp white cornerboards & horizontal eave fascia
        for cz in (-HD, HD):
            b.box((sx_sign * HW, Y_FOUND + (Y_EAVE - Y_FOUND) * 0.5, cz), (0.18, Y_EAVE - Y_FOUND, 0.18), m["trim_white"])
        # Four white-trimmed 6-pane stable windows along each flank
        for wz in (-6.00, -2.00, 2.00, 6.00):
            add_barn_window_x(b, sx_sign * HW, sx_sign, 2.75, wz, m)

    # Front (+Z) & Rear (-Z) gambrel end walls with wide open 3.80 x 3.55 m drive-through barn portals!
    for end_z, sgn in ((HD, 1.0), (-HD, -1.0)):
        wz = end_z - sgn * (WT * 0.5)
        # Flanking left & right wall wings beside open 3.80 m portal (x = 1.90..6.80 m)
        for sx_sign in (-1.0, 1.0):
            wing_w = HW - DOOR_W * 0.5  # 4.90 m
            wxc = sx_sign * (DOOR_W * 0.5 + wing_w * 0.5)
            b.box((wxc, Y_FOUND * 0.5, wz), (wing_w, Y_FOUND, WT + 0.04), m["stone"])
            b.box((wxc, Y_FOUND + 0.04, end_z + sgn * 0.04), (wing_w + 0.06, 0.10, 0.14), m["limestone"])
            b.box((wxc, Y_FOUND + (Y_EAVE - Y_FOUND) * 0.5, wz), (wing_w, Y_EAVE - Y_FOUND, WT), m["barn_red"])
            b.hit((wxc, Y_EAVE * 0.5, wz), (wing_w, Y_EAVE, WT + 0.06))
        # Header wall above open 3.80 x 3.55 m portal (y = 3.55..5.45 m)
        b.box((0.0, DOOR_H + (Y_EAVE - DOOR_H) * 0.5, wz), (DOOR_W + 0.04, Y_EAVE - DOOR_H, WT), m["barn_red"])
        # Airtight 5-vertex gambrel gable polygon above y = Y_EAVE (5.45 -> 8.95 -> 10.65 m)!
        gamb_pts = [(-HW, Y_EAVE), (HW, Y_EAVE), (KNEE_X, KNEE_Y), (0.0, Y_RIDGE), (-KNEE_X, KNEE_Y)]
        add_prism_xy_z(b, gamb_pts, wz - WT * 0.5, wz + WT * 0.5, m["barn_red"])

        # Crisp white portal casing + black steel sliding door track + paired slid-open X-braced barn doors!
        b.box((0.0, DOOR_H + 0.06, end_z + sgn * 0.04), (DOOR_W + 0.30, 0.14, 0.10), m["trim_white"])
        for sx_sign in (-1.0, 1.0):
            b.box((sx_sign * (DOOR_W * 0.5 + 0.07), DOOR_H * 0.5, end_z + sgn * 0.04), (0.14, DOOR_H, 0.10), m["trim_white"])
        # Overhead steel sliding barn-door rail spanning x = -4.20..+4.20 m
        b.box((0.0, DOOR_H + 0.24, end_z + sgn * 0.14), (8.60, 0.10, 0.10), m["iron"])
        # Two huge red-and-white X-braced sliding barn door leaves slid wide open (x = +-3.05 m)
        for sx_sign in (-1.0, 1.0):
            dcx = sx_sign * 3.05
            dz_face = end_z + sgn * 0.14
            b.box((dcx, DOOR_H * 0.5 + 0.03, dz_face), (2.02, DOOR_H - 0.04, 0.10), m["barn_red"])
            # Crisp white perimeter frame & X-braces on outer face of sliding barn door
            b.box((dcx, 0.10, dz_face + sgn * 0.045), (2.02, 0.12, 0.05), m["trim_white"])
            b.box((dcx, DOOR_H - 0.04, dz_face + sgn * 0.045), (2.02, 0.12, 0.05), m["trim_white"])
            b.box((dcx, DOOR_H * 0.5, dz_face + sgn * 0.045), (2.02, 0.10, 0.05), m["trim_white"])
            for ex in (-0.95, 0.95):
                b.box((dcx + ex, DOOR_H * 0.5 + 0.03, dz_face + sgn * 0.045), (0.12, DOOR_H - 0.04, 0.05), m["trim_white"])
            add_diag_z(b, dcx - 0.88, 0.16, dcx + 0.88, DOOR_H * 0.5 - 0.06, dz_face + sgn * 0.045, 0.09, m["trim_white"])
            add_diag_z(b, dcx + 0.88, 0.16, dcx - 0.88, DOOR_H * 0.5 - 0.06, dz_face + sgn * 0.045, 0.09, m["trim_white"])
            add_diag_z(b, dcx - 0.88, DOOR_H * 0.5 + 0.06, dcx + 0.88, DOOR_H - 0.10, dz_face + sgn * 0.045, 0.09, m["trim_white"])
            add_diag_z(b, dcx + 0.88, DOOR_H * 0.5 + 0.06, dcx - 0.88, DOOR_H - 0.10, dz_face + sgn * 0.045, 0.09, m["trim_white"])
            # Steel roller hangers hooking door top to overhead track
            for hx in (-0.65, 0.65):
                b.box((dcx + hx, DOOR_H + 0.10, dz_face + sgn * 0.05), (0.09, 0.34, 0.06), m["iron"])

        # Upper hayloft white-framed double hay-door & decorative cross-buck shutter (y = 6.20..8.30 m)
        b.box((0.0, 7.25, end_z + sgn * 0.05), (2.10, 2.15, 0.10), m["trim_white"])
        b.box((0.0, 7.25, end_z + sgn * 0.08), (1.82, 1.88, 0.06), m["barn_red"])
        b.box((0.0, 7.25, end_z + sgn * 0.10), (0.08, 1.88, 0.05), m["trim_white"])
        add_diag_z(b, -0.84, 6.38, 0.84, 8.12, end_z + sgn * 0.10, 0.08, m["trim_white"])
        add_diag_z(b, 0.84, 6.38, -0.84, 8.12, end_z + sgn * 0.10, 0.08, m["trim_white"])
        # Small upper hayloft 6-pane flanking gable windows (x = +-2.75 m, y = 6.90 m)
        for gx in (-2.75, 2.75):
            b.box((gx, 6.95, end_z + sgn * 0.03), (0.94, 1.06, 0.06), m["glass"])
            b.box((gx, 6.95, end_z + sgn * 0.05), (1.10, 0.07, 0.06), m["trim_white"])
            b.box((gx, 6.95, end_z + sgn * 0.05), (0.07, 1.18, 0.06), m["trim_white"])
            b.box((gx, 6.95 + 0.56, end_z + sgn * 0.05), (1.14, 0.09, 0.08), m["trim_white"])
            b.box((gx, 6.95 - 0.56, end_z + sgn * 0.05), (1.14, 0.09, 0.08), m["trim_white"])

    # --- 3. Four-Segment Standing-Seam Dark-Metal Gambrel Roof, Front Hay Hood & Twin White Cupolas ---
    OVER_Z = 0.52
    Z_R0, Z_R1 = -HD - OVER_Z, HD + OVER_Z
    # Lower steep slopes (eave overhang out to x = +-7.28 m)
    low_slope = (KNEE_Y - Y_EAVE) / (HW - KNEE_X)
    x_eave_out = HW + 0.46
    y_eave_out = Y_EAVE - low_slope * 0.46
    add_roof_slope_z(b, Z_R0, Z_R1, -x_eave_out, y_eave_out, -KNEE_X, KNEE_Y, 0.15, m["roof_metal"])
    add_roof_slope_z(b, Z_R0, Z_R1, KNEE_X, KNEE_Y, x_eave_out, y_eave_out, 0.15, m["roof_metal"])
    # Upper shallower gambrel slopes (-KNEE_X -> 0 -> +KNEE_X)
    add_roof_slope_z(b, Z_R0, Z_R1, -KNEE_X, KNEE_Y, 0.0, Y_RIDGE, 0.15, m["roof_metal"])
    add_roof_slope_z(b, Z_R0, Z_R1, 0.0, Y_RIDGE, KNEE_X, KNEE_Y, 0.15, m["roof_metal"])
    # Standing-seam roof ribs spaced every 1.85 m along Z
    for rz in (-8.4, -6.5, -4.6, -2.7, -0.8, 1.1, 3.0, 4.9, 6.8, 8.5):
        add_roof_slope_z(b, rz - 0.025, rz + 0.025, -x_eave_out, y_eave_out + 0.13, -KNEE_X, KNEE_Y + 0.13, 0.05, m["roof_rib"])
        add_roof_slope_z(b, rz - 0.025, rz + 0.025, KNEE_X, KNEE_Y + 0.13, x_eave_out, y_eave_out + 0.13, 0.05, m["roof_rib"])
        add_roof_slope_z(b, rz - 0.025, rz + 0.025, -KNEE_X, KNEE_Y + 0.13, 0.0, Y_RIDGE + 0.13, 0.05, m["roof_rib"])
        add_roof_slope_z(b, rz - 0.025, rz + 0.025, 0.0, Y_RIDGE + 0.13, KNEE_X, KNEE_Y + 0.13, 0.05, m["roof_rib"])
    # Ridge cap & projecting +Z triangular hay-fork hood peak (z = +8.80..+10.20 m)
    b.box((0.0, Y_RIDGE + 0.16, 0.0), (0.24, 0.12, Z_R1 - Z_R0 + 0.04), m["roof_rib"])
    add_roof_slope_z(b, HD, HD + 1.40, -2.10, Y_RIDGE - 0.80, 0.0, Y_RIDGE, 0.14, m["roof_metal"])
    add_roof_slope_z(b, HD, HD + 1.40, 0.0, Y_RIDGE, 2.10, Y_RIDGE - 0.80, 0.14, m["roof_metal"])
    b.box((0.0, Y_RIDGE - 0.35, HD + 0.72), (0.14, 0.16, 1.44), m["iron"])     # projecting hay-fork steel beam

    # Twin White-Timber Louvered Square Ridge Cupolas (z = -3.80 and +3.80 m)
    add_cupola(b, -3.80, m)
    add_cupola(b, 3.80, m)

    # --- 4. Restored Timber-Frame Interior (Oak Bents, Stalls, Hayloft Galleries & Straw Bales) ---
    for bz in (-4.40, 0.0, 4.40):
        for sx_sign in (-1.0, 1.0):
            # Heavy inner aisle oak columns (x = +-2.20 m) supporting hayloft gallery decks
            b.box((sx_sign * 2.25, 2.20, bz), (0.26, 4.40, 0.26), m["oak"])
            b.hit((sx_sign * 2.25, 2.20, bz), (0.30, 4.40, 0.30))
            add_diag_z(b, sx_sign * 2.25, 3.55, sx_sign * 1.35, 4.35, bz, 0.14, m["oak"])
        b.box((0.0, 4.45, bz), (HW * 2.0 - 0.70, 0.24, 0.24), m["oak"])
        # Warm hanging enamel barn pendant light down central walk aisle
        b.box((0.0, 4.10, bz), (0.05, 0.55, 0.05), m["iron"])
        b.box((0.0, 3.76, bz), (0.44, 0.18, 0.44), m["lamp"])

    # Side hayloft decks (x = +-2.25..+-6.45 m, y = 4.35 m), oak stall partitions & golden straw bales
    for sx_sign in (-1.0, 1.0):
        b.box((sx_sign * 4.35, 4.35, 0.0), (4.20, 0.18, HD * 2.0 - 0.70), m["oak"])
        # Oak horse-stall divider rails along outer bays
        b.box((sx_sign * 2.25, 0.85, 0.0), (0.14, 1.60, 14.20), m["oak_dark"])
        b.hit((sx_sign * 4.35, 0.85, 0.0), (4.20, 1.70, 14.40))
        # Stacked golden hayloft straw bales peeking over the loft edge
        for sz_b in (-5.20, -1.60, 2.20, 5.40):
            b.box((sx_sign * 3.80, 4.82, sz_b), (1.10, 0.72, 1.60), m["straw"])
            b.box((sx_sign * 4.20, 5.52, sz_b + 0.15), (0.95, 0.68, 1.40), m["straw"])

    # --- 5. Blank Barn Lintel Signboard & Hamilton-County Preservation Plaza Details (+Z) ---
    # Blank white-trimmed barn lintel signboard (`sign_panel`, 3.80 x 0.56 m) cleanly above sliding door track (y = 4.25 m)
    b.box((0.0, 4.34, HD + 0.05), (4.00, 0.70, 0.08), m["trim_white"])
    b.box((0.0, 4.34, HD + 0.095), (3.80, 0.56, 0.04), m["sign_panel"])

    # Front-west dressed Indiana-limestone municipal heritage marker monument (`sign_panel`, 1.10 x 0.72 m)
    HM_X, HM_Z = -5.15, HD + 1.25
    b.box((HM_X, 0.24, HM_Z), (1.56, 0.44, 0.54), m["limestone"])
    b.box((HM_X, 0.96, HM_Z), (1.30, 1.02, 0.34), m["limestone"])
    b.box((HM_X, 1.52, HM_Z), (1.42, 0.10, 0.42), m["iron"])
    b.box((HM_X, 1.00, HM_Z + 0.175), (1.10, 0.72, 0.04), m["sign_panel"])
    b.hit((HM_X, 0.80, HM_Z), (1.56, 1.60, 0.56))

    # Manicured boxwood planters & cedar-and-bronze greenway rest bench on front-east apron
    for px in (-6.50, 6.50):
        b.box((px, 0.30, HD + 1.15), (1.10, 0.56, 0.72), m["limestone"])
        b.box((px, 0.74, HD + 1.15), (0.94, 0.36, 0.56), m["planter_leaf"])
        b.hit((px, 0.46, HD + 1.15), (1.14, 0.92, 0.76))
    # Trailside cedar rest bench (front-east, x = +4.40, z = +10.05 m)
    b.box((4.40, 0.44, HD + 1.25), (1.96, 0.08, 0.54), m["cedar"])
    b.box((4.40, 0.78, HD + 1.02), (1.96, 0.44, 0.07), m["cedar"])
    for lx in (3.62, 5.18):
        b.box((lx, 0.22, HD + 1.25), (0.08, 0.44, 0.48), m["iron"])
    b.hit((4.40, 0.48, HD + 1.20), (2.00, 0.96, 0.62))

    # --- 6. Export & Previews ---
    notes = (
        "Standing List Round 23 (2/4): 1894 Damhead Preserved Greenway Gambrel Barn (`damhead_heritage_barn`, "
        "~15.00 x 20.60 x 12.60 m, +Z greenway trail front, 2 parts `damhead_heritage_barn` + `solid-colonly`, "
        "role `sign_panel`). Restored Hamilton-County heritage red gambrel-roof timber barn on a coursed "
        "fieldstone foundation beside `damhead_medical_office`: standing-seam dark-metal 4-segment gambrel "
        "roof with projecting +Z hay-fork hood & twin white louvered square ridge cupolas with weathervanes, "
        "wide step-free open +Z/-Z walk-through portals with slid-open red-and-white X-braced doors on steel "
        "tracks, exposed oak timber bents, stalls, straw-stacked haylofts & enamel barn pendants inside, "
        "plus flush travertine apron, boxwood planters, cedar trailside bench, blank lintel signboard & "
        "dressed Indiana-limestone municipal heritage marker plaque (`sign_panel`)."
    )
    record = oc.export("damhead_heritage_barn", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    oc.preview("damhead_heritage_barn", record["size_m"],
               shots=(("front", 32, 16), ("back", 212, 16)),
               middle=bl((0.0, 5.10, 0.40)))
    print(f"Built damhead_heritage_barn: {record['triangles']} tris, size_m={record['size_m']}")


if __name__ == "__main__":
    build()
