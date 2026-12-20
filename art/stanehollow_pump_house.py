"""Standing List Round 24 (3/4, Stanehollow): 1864 Quarry Steam Drainage Pump House (`stanehollow_pump_house`).

Design sheet: `staging/gemini/design_stanehollow_pump_house.md`.
Canonical lore (`mods/base/lore/city.md:647-671`): Victorian quarry-limestone steam pumping
engine house on Stanehollow's deep pit rim — tall dressed-quoin stone engine hall under a
Welsh-slate gable roof, attached east coal boiler lean-to & outdoor coal bunker, towering
13.6 m tapered stone-and-brick boiler smokestack tied in by a stone flue, twin cast-iron
discharge pump pipes pouring into a front stone water-outfall trough, walkable open +Z/-Z
engine hall housing a 3.2 m crimson spoked cast-iron steam flywheel & cylinder, and blank
carved stone tablet (`sign_panel`).

Key dimensions:
  - Overall: ~14.80 m wide (x = -7.40..+7.40 m) x 11.40 m deep (z = -4.60..+6.80 m)
    x 13.70 m tall to brick boiler smokestack cap & lightning rod.
  - Engine house: 7.40 x 7.40 m (x = -4.20..+3.20 m, z = -4.20..+3.20 m), eaves y = 6.40 m,
    Welsh-slate ridge y = 8.75 m.
  - East boiler lean-to: x = +3.20..+7.20 m, z = -4.00..+2.60 m; West stack at (-5.85, -2.10).
  - Step-free access: open 1.40 x 2.40 m +Z front doorway & open 1.40 x 2.30 m -Z rear doorway.
  - Two parts: `stanehollow_pump_house` + `solid-colonly`.

Run with:  python3 art/build.py stanehollow_pump_house
Check:     python3 tools/model_holes.py stanehollow_pump_house
Writes mods/base/models/stanehollow_pump_house.glb and art/data/stanehollow_pump_house.json.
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
    "stone": "#878175",          # coursed grey Stanehollow quarry limestone walls & stack base
    "stone_dark": "#625d54",     # plinth shadow & stone outfall channel interior
    "stone_dressed": "#b8b2a3",  # pale dressed-limestone quoins, lintels, engine bed & cornice
    "flags": "#918c81",          # worn quarry-stone flagstone engine floor & apron
    "brick": "#8d4738",          # tall tapered red-brick boiler smokestack shaft
    "slate": "#3b4249",          # heavy Welsh-slate pitched main & boiler lean-to roofs
    "iron": "#282c31",           # cast-iron pump pipes, steam cylinder, rails & boiler front
    "engine_red": "#a32e26",     # gleaming Victorian crimson-painted cast-iron flywheel & trim
    "brass": "#cfa242",          # steam pressure manifold, governor & safety valve
    "coal": "#1f2124",           # heaped dark quarry boiler coal in exterior bunker
    "water": "#467d8a",          # pumped quarry drainage water flowing in stone outfall trough
    "timber_dark": "#503924",    # coal bunker timber plank walls & upper hoist beam
    "green": "#264a38",          # swung-open doors & tall Victorian engine-house window frames
    "glass": "#80a2ad",          # tall multi-pane industrial engine hall windows
    "lamp": "#f8e8ad",           # warm hanging enamel engine-room lamps
    "sign_panel": "#ece6d8",     # blank carved limestone engine-house date/company tablet
}

X0, X1 = -4.20, 3.20             # 7.40 m wide main tall engine house
XC = (X0 + X1) * 0.5             # -0.50 m
Z0, Z1 = -4.20, 3.20             # 7.40 m deep engine house
ZC = (Z0 + Z1) * 0.5             # -0.50 m
WT = 0.42                        # heavy quarry-stone engine-house walls
Y_EAVE = 6.40                    # tall steam-engine hall eave height
Y_RIDGE = 8.75                   # Welsh-slate gable ridge height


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


def add_frustum_y(b, cx, cz, y0, hw0, y1, hw1, mat):
    """Tapered square masonry chimney shaft from y0 (half-width hw0) to y1 (hw1), shared vertices."""
    c0 = [(-hw0, -hw0), (hw0, -hw0), (hw0, hw0), (-hw0, hw0)]
    c1 = [(-hw1, -hw1), (hw1, -hw1), (hw1, hw1), (-hw1, hw1)]
    r0 = [b.seen._v(*bl((cx + dx, y0, cz + dz))) for dx, dz in c0]
    r1 = [b.seen._v(*bl((cx + dx, y1, cz + dz))) for dx, dz in c1]
    slot = b.seen._slot(mat)
    b.seen.bm.faces.new(list(reversed(r0))).material_index = slot
    b.seen.bm.faces.new(r1).material_index = slot
    for i in range(4):
        j = (i + 1) % 4
        b.seen.bm.faces.new([r0[i], r0[j], r1[j], r1[i]]).material_index = slot


def add_roof_slope_z(b, z0, z1, x_a, y_a, x_b, y_b, thick, mat):
    """Sloped Welsh-slate roof panel spanning X from (x_a, y_a) to (x_b, y_b), extruded along Z."""
    dx, dy = x_b - x_a, y_b - y_a
    L = math.hypot(dx, dy)
    nx, ny = -dy / L * thick, dx / L * thick
    if ny < 0:
        nx, ny = -nx, -ny
    pts = [(x_a, y_a), (x_b, y_b), (x_b + nx, y_b + ny), (x_a + nx, y_a + ny)]
    add_prism_xy_z(b, pts, z0, z1, mat)


def add_tall_engine_win_z(b, cx, cy, z_face, nz, m, w=1.18, h=2.45):
    """Tall Victorian industrial engine-house window on +Z/-Z with dressed lintel & 3x4 panes."""
    b.box((cx, cy, z_face + nz * 0.025), (w, h, 0.05), m["glass"])
    b.box((cx, cy + h * 0.5 + 0.13, z_face + nz * 0.06), (w + 0.36, 0.26, 0.16), m["stone_dressed"])
    b.box((cx, cy - h * 0.5 - 0.08, z_face + nz * 0.08), (w + 0.28, 0.16, 0.18), m["stone_dressed"])
    for sx in (-1.0, 1.0):
        b.box((cx + sx * (w * 0.5 + 0.03), cy, z_face + nz * 0.04), (0.07, h + 0.04, 0.08), m["green"])
    b.box((cx, cy, z_face + nz * 0.055), (0.05, h, 0.04), m["green"])
    for my in (-0.65, 0.0, 0.65):
        b.box((cx, cy + my, z_face + nz * 0.055), (w, 0.05, 0.04), m["green"])


def add_tall_engine_win_x(b, x_face, nx, cy, cz, m, w=1.18, h=2.45):
    """Tall Victorian industrial engine-house window on -X/+X."""
    b.box((x_face + nx * 0.025, cy, cz), (0.05, h, w), m["glass"])
    b.box((x_face + nx * 0.06, cy + h * 0.5 + 0.13, cz), (0.16, 0.26, w + 0.36), m["stone_dressed"])
    b.box((x_face + nx * 0.08, cy - h * 0.5 - 0.08, cz), (0.18, 0.16, w + 0.28), m["stone_dressed"])
    for sz in (-1.0, 1.0):
        b.box((x_face + nx * 0.04, cy, cz + sz * (w * 0.5 + 0.03)), (0.08, h + 0.04, 0.07), m["green"])
    b.box((x_face + nx * 0.055, cy, cz), (0.04, h, 0.05), m["green"])
    for my in (-0.65, 0.0, 0.65):
        b.box((x_face + nx * 0.055, cy + my, cz), (0.04, 0.05, w), m["green"])


def add_flywheel(b, cx, cy, cz, radius, m):
    """Gleaming 3.20 m diameter crimson-painted spoked cast-iron steam flywheel in ZY plane at X=cx."""
    rim_t = 0.22
    rim_w = 0.28
    n_seg = 12
    for i in range(n_seg):
        a0 = (i / n_seg) * math.tau
        a1 = ((i + 1) / n_seg) * math.tau
        pts = [
            (cz + math.cos(a0) * (radius - rim_t), cy + math.sin(a0) * (radius - rim_t)),
            (cz + math.cos(a1) * (radius - rim_t), cy + math.sin(a1) * (radius - rim_t)),
            (cz + math.cos(a1) * radius, cy + math.sin(a1) * radius),
            (cz + math.cos(a0) * radius, cy + math.sin(a0) * radius),
        ]
        add_prism_yz_x(b, pts, cx - rim_w * 0.5, cx + rim_w * 0.5, m["engine_red"])
    # Heavy cast-iron hub & 6 crossing red spokes
    b.box((cx, cy, cz), (0.42, 0.52, 0.52), m["iron"])
    b.box((cx, cy, cz), (0.16, radius * 1.84, 0.14), m["engine_red"])
    b.box((cx, cy, cz), (0.16, 0.14, radius * 1.84), m["engine_red"])


def build():
    oc.reset()
    m = {}
    for role, col in COLOURS.items():
        if role in ("glass", "lamp", "water", "brass"):
            rough = 0.18
        elif role in ("engine_red", "iron", "green", "sign_panel"):
            rough = 0.44
        else:
            rough = 0.88
        m[role] = oc.mat(role, col, rough=rough)

    b = Build("stanehollow_pump_house", solid_name="solid-colonly")
    b.first = m["stone"]

    # --- 1. Flush Quarry-Stone Flagstone Floor & Pit-Rim Work Apron ---
    b.box((0.0, 0.03, 0.40), (14.40, 0.06, 10.60), m["flags"])
    b.hit((0.0, 0.03, 0.40), (14.40, 0.06, 10.60))

    # --- 2. Tall Coursed Quarry-Limestone Engine House (x = -4.20..+3.20 m, z = -4.20..+3.20 m) ---
    # Open +Z and -Z doorways aligned at x = -2.20 m (1.40 m wide x 2.40 m tall)
    DX, DW, DH = -2.20, 1.40, 2.40
    for end_z, sgn in ((Z1, 1.0), (Z0, -1.0)):
        wz = end_z - sgn * (WT * 0.5)
        lx0, lx1 = X0, DX - DW * 0.5        # -4.20..-2.90 m
        rx0, rx1 = DX + DW * 0.5, X1        # -1.50..+3.20 m
        b.box(((lx0 + lx1) * 0.5, Y_EAVE * 0.5, wz), (lx1 - lx0, Y_EAVE, WT), m["stone"])
        b.box(((rx0 + rx1) * 0.5, Y_EAVE * 0.5, wz), (rx1 - rx0, Y_EAVE, WT), m["stone"])
        b.box((DX, DH + (Y_EAVE - DH) * 0.5, wz), (DW + 0.04, Y_EAVE - DH, WT), m["stone"])
        # Airtight triangular stone gable end above y = Y_EAVE (6.40..8.75 m)
        g_pts = [(X0, Y_EAVE), (X1, Y_EAVE), (XC, Y_RIDGE)]
        add_prism_xy_z(b, g_pts, wz - WT * 0.5, wz + WT * 0.5, m["stone"])
        # Heavy dressed-limestone doorway lintel & jambs + swung-open dark-green plank door inside
        b.box((DX, DH + 0.14, end_z + sgn * 0.05), (DW + 0.44, 0.28, 0.16), m["stone_dressed"])
        b.box((DX - DW * 0.5 + 0.08, DH * 0.5, end_z - sgn * 0.72), (0.07, DH - 0.06, 1.24), m["green"])
        b.hit(((lx0 + lx1) * 0.5, Y_EAVE * 0.5, wz), (lx1 - lx0, Y_EAVE, WT + 0.06))
        b.hit(((rx0 + rx1) * 0.5, Y_EAVE * 0.5, wz), (rx1 - rx0, Y_EAVE, WT + 0.06))

    # West (-X) and East (+X) heavy limestone side walls
    for wx in (X0 + WT * 0.5, X1 - WT * 0.5):
        b.box((wx, Y_EAVE * 0.5, ZC), (WT, Y_EAVE, Z1 - Z0), m["stone"])
        b.hit((wx, Y_EAVE * 0.5, ZC), (WT + 0.06, Y_EAVE, Z1 - Z0))

    # Alternating dressed-limestone corner quoins on all 4 tall engine-house corners
    for cx, sx in ((X0, -1.0), (X1, 1.0)):
        for cz, sz in ((Z0, -1.0), (Z1, 1.0)):
            for k in range(13):
                qy = 0.28 + k * 0.48
                lx = 0.52 if (k % 2 == 0) else 0.30
                lz = 0.30 if (k % 2 == 0) else 0.52
                b.box((cx - sx * (lx * 0.5 - 0.03), qy, cz - sz * (lz * 0.5 - 0.03)),
                      (lx, 0.36, lz), m["stone_dressed"])

    # Tall Victorian industrial engine-house windows on +Z, -Z, -X, and upper +X (above boiler lean-to!)
    add_tall_engine_win_z(b, 0.90, 4.10, Z1, 1.0, m)
    add_tall_engine_win_z(b, 0.90, 4.10, Z0, -1.0, m)
    add_tall_engine_win_z(b, -2.20, 4.45, Z0, -1.0, m, w=1.06, h=1.80)
    add_tall_engine_win_x(b, X0, -1.0, 4.10, 0.95, m)
    # Upper circular/square gable ventilation oculus & projecting steel engine-hoist beam on +Z gable peak
    b.box((XC, 7.25, Z1 + 0.04), (0.94, 0.94, 0.10), m["stone_dressed"])
    b.box((XC, 7.25, Z1 + 0.06), (0.68, 0.68, 0.08), m["iron"])
    b.box((XC, 6.20, Z1 + 0.68), (0.24, 0.24, 1.48), m["timber_dark"])     # heavy projecting hoist jib beam

    # Blank Carved Dressed-Limestone Company/Date Tablet (`sign_panel`, 1.84 x 0.52 m) centered cleanly over +Z door
    b.box((DX, 4.60, Z1 + 0.05), (2.08, 0.68, 0.10), m["stone_dressed"])
    b.box((DX, 4.60, Z1 + 0.10), (1.84, 0.52, 0.04), m["sign_panel"])

    # Welsh-Slate Main Gable Roof spanning X0..X1 (ridge running Z0..Z1!)
    OVER_X, OVER_Z = 0.42, 0.36
    slope_x = (Y_RIDGE - Y_EAVE) / ((X1 - X0) * 0.5)
    y_eave_out = Y_EAVE - slope_x * OVER_X
    add_roof_slope_z(b, Z0 - OVER_Z, Z1 + OVER_Z, X0 - OVER_X, y_eave_out, XC, Y_RIDGE, 0.16, m["slate"])
    add_roof_slope_z(b, Z0 - OVER_Z, Z1 + OVER_Z, XC, Y_RIDGE, X1 + OVER_X, y_eave_out, 0.16, m["slate"])
    b.box((XC, Y_RIDGE + 0.15, ZC), (0.24, 0.12, Z1 - Z0 + OVER_Z * 2.0 + 0.04), m["stone_dressed"])

    # --- 3. Attached East Coal Boiler Lean-To (x = +3.20..+7.10 m, z = -4.00..+2.60 m) & Coal Bunker ---
    BL_X1 = 7.10
    BL_Z0, BL_Z1 = -4.00, 2.60
    BL_H_OUT, BL_H_IN = 3.25, 4.55
    b.box(((X1 + BL_X1) * 0.5, BL_H_OUT * 0.5, (BL_Z0 + BL_Z1) * 0.5),
          (BL_X1 - X1, BL_H_OUT, BL_Z1 - BL_Z0), m["stone"])
    # Airtight sloped gable wedges closing +Z and -Z faces of boiler lean-to up to shed roof!
    for end_z in (BL_Z0 + 0.18, BL_Z1 - 0.18):
        tri = [(X1, BL_H_OUT), (BL_X1, BL_H_OUT), (X1, BL_H_IN)]
        add_prism_xy_z(b, tri, end_z - 0.18, end_z + 0.18, m["stone"])
    add_roof_slope_z(b, BL_Z0 - 0.24, BL_Z1 + 0.24, X1 - 0.06, BL_H_IN + 0.04, BL_X1 + 0.34, BL_H_OUT - 0.08, 0.12, m["slate"])
    # Cast-iron boiler furnace stoking hatch & small shuttered window on +Z boiler front
    b.box((5.15, 1.24, BL_Z1 + 0.04), (1.36, 1.96, 0.08), m["iron"])
    b.box((5.15, 2.34, BL_Z1 + 0.06), (1.64, 0.22, 0.14), m["stone_dressed"])
    b.hit(((X1 + BL_X1) * 0.5, 2.00, (BL_Z0 + BL_Z1) * 0.5), (BL_X1 - X1, 4.00, BL_Z1 - BL_Z0))

    # Exterior Timber-Walled Coal Bunker heaped with dark quarry coal (+Z of boiler lean-to, z = +2.80..+4.20 m)
    CB_X, CB_Z = 5.15, 3.65
    b.box((CB_X, 0.56, CB_Z + 0.56), (2.80, 1.06, 0.14), m["timber_dark"])
    for sx in (-1.34, 1.34):
        b.box((CB_X + sx, 0.56, CB_Z), (0.14, 1.06, 1.26), m["timber_dark"])
    b.box((CB_X, 0.52, CB_Z), (2.54, 0.94, 1.04), m["coal"])
    b.box((CB_X, 1.06, CB_Z - 0.10), (2.10, 0.38, 0.78), m["coal"])       # mounded dark coal heap!
    b.hit((CB_X, 0.62, CB_Z), (2.84, 1.24, 1.32))

    # --- 4. Towering 13.60 m Tapered Stone-and-Brick Boiler Smokestack (West, x = -5.85, z = -2.10 m) ---
    STK_X, STK_Z = -5.85, -2.10
    # Heavy stone flue breech connecting engine/boiler house to smokestack base
    b.box((-4.95, 1.15, STK_Z), (1.60, 2.24, 1.56), m["stone"])
    # Square coursed quarry-limestone pedestal base (y = 0.00..4.50 m, 2.28 x 2.28 m)
    b.box((STK_X, 2.25, STK_Z), (2.28, 4.50, 2.28), m["stone"])
    b.box((STK_X, 4.58, STK_Z), (2.52, 0.22, 2.52), m["stone_dressed"])
    # Tall tapered square red-brick chimney shaft (y = 4.65..12.85 m, tapering 0.94 -> 0.60 half-width!)
    add_frustum_y(b, STK_X, STK_Z, 4.65, 0.94, 12.85, 0.60, m["brick"])
    # Ornate corbelled red-brick & dressed-limestone flared chimney crown (y = 12.85..13.45 m) + lightning rod
    b.box((STK_X, 12.96, STK_Z), (1.46, 0.24, 1.46), m["brick"])
    b.box((STK_X, 13.20, STK_Z), (1.64, 0.24, 1.64), m["stone_dressed"])
    b.box((STK_X, 13.38, STK_Z), (1.36, 0.18, 1.36), m["iron"])           # cast-iron chimney flue collar
    b.box((STK_X + 0.62, 13.56, STK_Z), (0.05, 0.48, 0.05), m["iron"])    # lightning-rod spike
    b.hit((STK_X, 2.40, STK_Z), (2.34, 4.80, 2.34))

    # --- 5. Exterior Pit-Rim Cast-Iron Discharge Pump Pipes & Stone Outfall Trough (+Z) ---
    # Coursed-stone drainage water outfall trough running along front-east pit rim (x = -0.50..+3.10 m, z = +4.10..+5.70 m)
    TR_X0, TR_X1 = -0.50, 3.10
    TR_XC = (TR_X0 + TR_X1) * 0.5
    TR_Z0, TR_Z1 = 4.15, 5.65
    TR_ZC = (TR_Z0 + TR_Z1) * 0.5
    b.box((TR_XC, 0.42, TR_Z0 + 0.14), (TR_X1 - TR_X0, 0.78, 0.28), m["stone"])
    b.box((TR_XC, 0.42, TR_Z1 - 0.14), (TR_X1 - TR_X0, 0.78, 0.28), m["stone"])
    for sx in (TR_X0 + 0.14, TR_X1 - 0.14):
        b.box((sx, 0.42, TR_ZC), (0.28, 0.78, TR_Z1 - TR_Z0), m["stone"])
    b.box((TR_XC, 0.84, TR_Z0 + 0.14), (TR_X1 - TR_X0 + 0.08, 0.08, 0.34), m["stone_dressed"])
    b.box((TR_XC, 0.84, TR_Z1 - 0.14), (TR_X1 - TR_X0 + 0.08, 0.08, 0.34), m["stone_dressed"])
    b.box((TR_XC, 0.56, TR_ZC), (TR_X1 - TR_X0 - 0.54, 0.22, (TR_Z1 - TR_Z0) - 0.54), m["water"])
    b.hit((TR_XC, 0.44, TR_ZC), (TR_X1 - TR_X0, 0.88, TR_Z1 - TR_Z0))

    # Twin heavy flanged cast-iron pump discharge pipes emerging from front wall (+Z) down into outfall trough!
    for px_p in (0.45, 1.55):
        b.box((px_p, 1.85, Z1 + 0.86), (0.34, 0.34, 1.80), m["iron"])     # horizontal discharge main exiting wall
        b.box((px_p, 1.85, Z1 + 0.08), (0.50, 0.50, 0.14), m["iron"])     # bolted wall collar flange
        b.box((px_p, 1.85, Z1 + 1.66), (0.44, 0.44, 0.44), m["iron"])     # 90-deg cast-iron elbow bend
        b.box((px_p, 1.24, Z1 + 1.66), (0.32, 1.18, 0.32), m["iron"])     # vertical outfall spout into trough!
        b.box((px_p, 0.86, Z1 + 1.66), (0.42, 0.10, 0.42), m["iron"])     # flanged outlet mouth

    # --- 6. Walkable Steam Pumping Engine Hall Interior (3.20 m Crimson Flywheel & Steam Cylinder) ---
    # Heavy dressed-limestone engine bed on east half of hall (leaving west x = -2.20 walk-through wide open!)
    b.box((0.95, 0.44, -0.50), (2.70, 0.82, 4.60), m["stone_dressed"])
    b.hit((0.95, 0.90, -0.50), (2.80, 1.80, 4.70))
    # Gleaming 3.20 m diameter crimson spoked cast-iron steam flywheel spinning cleanly over the engine bed!
    add_flywheel(b, 0.18, 1.85, -0.50, 1.58, m)
    # Vertical dark-iron steam cylinder, connecting crank & brass governor/pressure manifold beside flywheel
    b.box((1.45, 1.95, -1.65), (1.10, 2.20, 1.10), m["iron"])
    b.box((1.45, 3.12, -1.65), (1.22, 0.16, 1.22), m["brass"])
    b.box((1.45, 1.70, 0.55), (0.76, 1.72, 0.76), m["iron"])              # vertical pump ram cylinder
    b.box((1.45, 2.66, 0.55), (0.38, 0.44, 0.38), m["brass"])             # brass steam valve chest
    # Protective iron safety railing separating the walkable west aisle from the spinning flywheel
    b.box((-0.55, 0.96, -0.50), (0.06, 0.06, 4.60), m["iron"])
    for rz in (-2.75, -0.50, 1.75):
        b.box((-0.55, 0.50, rz), (0.06, 0.96, 0.06), m["iron"])
    # Warm hanging enamel engine-room lamps
    for lz in (-1.90, 1.10):
        b.box((-1.60, 5.40, lz), (0.05, 1.20, 0.05), m["iron"])
        b.box((-1.60, 4.74, lz), (0.42, 0.18, 0.42), m["lamp"])

    # --- 7. Export & Previews ---
    notes = (
        "Standing List Round 24 (3/4): 1864 Stanehollow Quarry Steam Drainage Pump House "
        "(`stanehollow_pump_house`, ~14.80 x 11.40 x 13.70 m, +Z pit-rim front, 2 parts "
        "`stanehollow_pump_house` + `solid-colonly`, role `sign_panel`). Victorian coursed "
        "quarry-limestone steam pumping engine house with alternating dressed quoins, tall multi-pane "
        "engine windows, Welsh-slate gable roof & hoist jib beam; attached east coal boiler lean-to "
        "with outdoor coal bunker; towering 13.70 m tapered stone-and-brick boiler smokestack tied in "
        "by a stone flue; twin flanged cast-iron discharge standpipes pouring into a front stone "
        "water-outfall trough; walkable step-free +Z/-Z engine hall displaying a gleaming 3.20 m "
        "crimson spoked cast-iron steam flywheel, steam cylinder & brass manifold; and blank carved "
        "limestone tablet (`sign_panel`)."
    )
    record = oc.export("stanehollow_pump_house", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    oc.preview("stanehollow_pump_house", record["size_m"],
               shots=(("front", 32, 16), ("back", 212, 16)),
               middle=bl((-0.20, 5.60, 0.0)))
    print(f"Built stanehollow_pump_house: {record['triangles']} tris, size_m={record['size_m']}")


if __name__ == "__main__":
    build()
