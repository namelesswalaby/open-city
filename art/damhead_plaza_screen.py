"""Standing List Round 22 (2/4, Damhead): City Centre Outdoor Screen & Fountain Plaza (`damhead_plaza_screen`).

Design sheet: `staging/gemini/design_damhead_plaza_screen.md`.
Canonical lore (`docs/towns/damhead.md:48, 57`): Carmel Midtown / City Centre style municipal
plaza featuring a 9.2 m Indiana-limestone & brick screen monolith housing an oversized 9.20 x 5.20 m
blank 16:9 outdoor cinema screen (`sign_panel`) flanked by concert line-array speakers, a 0.48 m
accessible limestone performance stage (3-step west stair + 1:12 east ramp), reflecting water-jet
fountain basin, twin cedar-and-bronze shade pergolas with built-in benches & festoon lighting,
manicured green turf lawn seating with colorful lounge chairs, and a plaza event kiosk (`sign_panel`).

Key dimensions:
  - Overall: ~18.60 m wide (x = -9.30..+9.30 m) x 14.80 m deep (z = -4.00..+10.80 m)
    x 9.25 m tall to the limestone-and-bronze screen crown.
  - Screen monolith (-Z): 13.20 x 2.40 x 9.25 m with recessed 9.20 x 5.20 m blank `sign_panel`.
  - Plaza & lawn (+Z): 18.40 x 12.40 m paved plaza, 9.20 x 1.50 m reflecting fountain, twin
    2.90 x 8.00 m cedar-slat pergolas, and 10.60 x 5.20 m turf lawn with lounge chairs.
  - Two parts: `damhead_plaza_screen` + `solid-colonly`.

Run with:  python3 art/build.py damhead_plaza_screen
Writes mods/base/models/damhead_plaza_screen.glb and art/data/damhead_plaza_screen.json.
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
    "limestone": "#d9d2c3",      # dressed Indiana limestone screen tower, stage, curbs & piers
    "limestone_dark": "#b5ad9c", # shadow plinths, coping caps & step nosings
    "brick": "#8d4b3c",          # Midwest heritage-red brick accent panels on monolith wings
    "bronze": "#32302d",         # dark-bronze screen bezel, speakers, pergola steel & AV louvers
    "cedar": "#9d6c42",          # warm cedar pergola slats, stage wall & bench seating
    "paver": "#ded8cb",          # pale travertine/limestone municipal plaza pavers
    "water": "#4fa0b0",          # translucent turquoise-blue reflecting fountain basin
    "turf": "#4c7d42",           # manicured municipal green turf lawn seating
    "planter_leaf": "#3b6138",   # trimmed boxwood border planters
    "chair_teal": "#2a7c82",     # municipal teal outdoor lounge chairs
    "chair_coral": "#cf5741",    # municipal coral outdoor lounge chairs
    "chair_mustard": "#d8a438",  # municipal mustard outdoor lounge chairs
    "lamp": "#fbedb8",           # pergola festoon globes & underwater fountain uplights
    "sign_panel": "#f4f0e4",     # blank 9.20 x 5.20 m outdoor cinema screen & plaza kiosk
}

HW = 9.20                        # 18.40 m total plaza width (x = -9.20..+9.20 m)
Z_BACK = -3.80                   # rear of screen monolith / AV room
Z_FRONT = 10.60                  # front edge of viewing plaza
Y_STAGE = 0.48                   # low accessible municipal stage height (3 x 0.16 m risers)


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


def add_sloped_bar_z(b, z0, y0, z1, y1, x, thick, mat):
    """Sloped bronze handrail bar in ZY plane at fixed X."""
    dz, dy = z1 - z0, y1 - y0
    L = math.hypot(dz, dy)
    nz = -dy / L * (thick * 0.5)
    ny = dz / L * (thick * 0.5)
    pts = [(z0 - nz, y0 - ny), (z1 - nz, y1 - ny), (z1 + nz, y1 + ny), (z0 + nz, y0 + ny)]
    add_prism_yz_x(b, pts, x - thick * 0.5, x + thick * 0.5, mat)


def add_lounge_chair(b, cx, cz, mat, m):
    """Colorful municipal Adirondack-style lawn lounge chair facing -Z toward the big screen."""
    # Seat & angled backrest facing -Z (toward the outdoor cinema screen)
    b.box((cx, 0.38, cz), (0.64, 0.08, 0.64), mat)
    b.box((cx, 0.72, cz + 0.28), (0.64, 0.64, 0.08), mat)
    for sx in (-0.32, 0.32):
        b.box((cx + sx, 0.54, cz + 0.04), (0.08, 0.06, 0.66), mat)
        b.box((cx + sx, 0.28, cz - 0.22), (0.07, 0.48, 0.07), mat)
        b.box((cx + sx, 0.22, cz + 0.24), (0.07, 0.36, 0.07), mat)


def add_planter(b, cx, cz, sx, sz, m):
    """Dressed Indiana-limestone manicured boxwood planter."""
    b.box((cx, 0.32, cz), (sx, 0.64, sz), m["limestone"])
    b.box((cx, 0.66, cz), (sx + 0.08, 0.08, sz + 0.08), m["limestone_dark"])
    b.box((cx, 0.88, cz), (sx - 0.14, 0.40, sz - 0.14), m["planter_leaf"])
    b.hit((cx, 0.48, cz), (sx + 0.04, 0.96, sz + 0.04))


def build():
    oc.reset()
    m = {}
    for role, col in COLOURS.items():
        if role in ("water", "lamp"):
            rough = 0.15
        elif role in ("bronze", "paver", "chair_teal", "chair_coral", "chair_mustard", "sign_panel"):
            rough = 0.42
        else:
            rough = 0.84
        m[role] = oc.mat(role, col, rough=rough)

    b = Build("damhead_plaza_screen", solid_name="solid-colonly")
    b.first = m["limestone"]

    # --- 1. Step-Free Municipal Travertine Plaza Slab ---
    b.box((0.0, 0.025, 3.40), (HW * 2.0, 0.05, Z_FRONT - Z_BACK), m["paver"])
    # Subtle dark-limestone perimeter border band framing the plaza
    b.box((0.0, 0.030, Z_FRONT - 0.16), (HW * 2.0, 0.052, 0.32), m["limestone_dark"])
    b.hit((0.0, 0.025, 3.40), (HW * 2.0, 0.05, Z_FRONT - Z_BACK))

    # --- 2. Towering Indiana-Limestone & Brick Outdoor Cinema Screen Monolith (-Z) ---
    # Main monolith body: x = -6.60..+6.60 m (13.20 m wide), z = -3.60..-1.60 m (2.00 m deep), y = 0..8.95 m
    MON_HW = 6.60
    MON_Z0, MON_Z1 = -3.60, -1.60
    MON_ZC = (MON_Z0 + MON_Z1) * 0.5
    MON_H = 8.95

    # Core masonry tower in dressed limestone + flanking heritage-red brick wing panels
    b.box((0.0, MON_H * 0.5, MON_ZC), (MON_HW * 2.0, MON_H, MON_Z1 - MON_Z0), m["limestone"])
    for sx_sign in (-1.0, 1.0):
        # Tall vertical brick inset panels on outer monolith cheeks (y = 3.22..8.42 m, aligned cleanly above belt)
        b.box((sx_sign * 5.85, 5.82, MON_Z1 + 0.02), (1.10, 5.20, 0.08), m["brick"])
        b.box((sx_sign * 5.85, 5.82, MON_Z0 - 0.02), (1.10, 5.20, 0.08), m["brick"])
        # Proud outer limestone corner piers & plinth
        b.box((sx_sign * (MON_HW - 0.24), MON_H * 0.5, MON_ZC), (0.64, MON_H + 0.10, MON_Z1 - MON_Z0 + 0.16), m["limestone"])
        b.box((sx_sign * (MON_HW - 0.24), 0.45, MON_ZC), (0.76, 0.90, MON_Z1 - MON_Z0 + 0.26), m["limestone_dark"])
    # Architectural limestone cornice & cantilevered dark-bronze brow canopy crowning the monolith (top y = 9.25 m)
    b.box((0.0, MON_H + 0.14, MON_ZC), (MON_HW * 2.0 + 0.36, 0.26, MON_Z1 - MON_Z0 + 0.36), m["limestone"])
    b.box((0.0, MON_H + 0.30, MON_ZC + 0.24), (MON_HW * 2.0 + 0.56, 0.14, MON_Z1 - MON_Z0 + 0.96), m["bronze"])
    b.hit((0.0, MON_H * 0.5, MON_ZC), (MON_HW * 2.0 + 0.20, MON_H, MON_Z1 - MON_Z0 + 0.20))

    # Oversized 16:9 Blank Outdoor Cinema Screen (`sign_panel`, 9.20 x 5.20 m) on +Z face (y = 3.25..8.45 m)
    SCR_Y = 5.85
    b.box((0.0, SCR_Y, MON_Z1 + 0.06), (9.66, 5.66, 0.16), m["bronze"])       # deep dark-bronze LED cabinet bezel
    b.box((0.0, SCR_Y, MON_Z1 + 0.145), (9.20, 5.20, 0.04), m["sign_panel"])  # blank 16:9 outdoor screen face
    # Twin vertical outdoor concert line-array speaker columns flanking screen (x = +-5.08 m)
    for sx_sign in (-1.0, 1.0):
        b.box((sx_sign * 5.08, SCR_Y, MON_Z1 + 0.14), (0.44, 4.10, 0.30), m["bronze"])
        for sy in (4.20, 5.02, 5.84, 6.66, 7.48):
            b.box((sx_sign * 5.08, sy, MON_Z1 + 0.29), (0.38, 0.05, 0.04), m["limestone_dark"])

    # Warm cedar-slat acoustic backdrop below the screen behind the stage (y = 0.48..3.00 m)
    b.box((0.0, 1.74, MON_Z1 + 0.04), (9.80, 2.52, 0.08), m["cedar"])
    for cx_s in (-4.4, -3.3, -2.2, -1.1, 0.0, 1.1, 2.2, 3.3, 4.4):
        b.box((cx_s, 1.74, MON_Z1 + 0.09), (0.06, 2.48, 0.04), m["bronze"])

    # Manicured Rear (-Z) AV Equipment & Broadcast Wall (so _back.png reads like a finished civic building!)
    # Recessed dark-bronze architectural louver screen + locked bronze AV door + limestone pilasters
    b.box((0.0, 5.65, MON_Z0 - 0.05), (9.40, 4.80, 0.10), m["bronze"])
    for ly in (3.70, 4.35, 5.00, 5.65, 6.30, 6.95, 7.60):
        b.box((0.0, ly, MON_Z0 - 0.10), (9.20, 0.08, 0.06), m["limestone_dark"])
    # Rear limestone horizontal belt & bronze AV service door (y = 0.05..2.30 m)
    b.box((0.0, 3.05, MON_Z0 - 0.06), (MON_HW * 2.0 + 0.16, 0.22, 0.18), m["limestone_dark"])
    b.box((0.0, 1.18, MON_Z0 - 0.04), (1.80, 2.24, 0.08), m["bronze"])
    b.box((0.0, 1.18, MON_Z0 - 0.08), (0.05, 2.20, 0.04), m["limestone"])
    for px_r in (-3.20, 3.20):
        b.box((px_r, 1.54, MON_Z0 - 0.08), (0.44, 3.00, 0.20), m["limestone"])
    # Twin rear boxwood planters flanking the AV service door
    for sx_sign in (-1.0, 1.0):
        add_planter(b, sx_sign * 4.95, MON_Z0 - 0.56, 2.20, 0.86, m)

    # --- 3. Accessible Limestone Performance Stage (y = 0.48 m), 3-Step West Stair & 1:12 East Ramp ---
    ST_HW = 5.40
    ST_Z0, ST_Z1 = MON_Z1, 1.40  # z = -1.60..+1.40 m (3.00 m deep stage)
    b.box((0.0, Y_STAGE * 0.5, (ST_Z0 + ST_Z1) * 0.5), (ST_HW * 2.0, Y_STAGE, ST_Z1 - ST_Z0), m["limestone"])
    b.box((0.0, Y_STAGE - 0.03, (ST_Z0 + ST_Z1) * 0.5), (ST_HW * 2.0 + 0.08, 0.08, ST_Z1 - ST_Z0 + 0.08), m["limestone_dark"])
    b.hit((0.0, Y_STAGE * 0.5, (ST_Z0 + ST_Z1) * 0.5), (ST_HW * 2.0, Y_STAGE, ST_Z1 - ST_Z0))

    # West 3-step dressed-limestone stage stair (x = -6.30..-5.40 m, 3 x 0.16 m risers, 0.30 m treads)
    for i in range(3):
        sh = (3 - i) * 0.16
        sx1 = -ST_HW - i * 0.30
        sx0 = sx1 - 0.30
        b.box(((sx0 + sx1) * 0.5, sh * 0.5, 0.10), (0.30, sh, 2.20), m["limestone"])
        b.box(((sx0 + sx1) * 0.5, sh - 0.025, 0.10), (0.32, 0.05, 2.24), m["limestone_dark"])
        b.hit(((sx0 + sx1) * 0.5, sh * 0.5, 0.10), (0.30, sh, 2.20))

    # East 1:12 accessible limestone stage ramp running along +X flank (z = +1.40..+6.80? No, keep clear of east pergola!)
    # East pergola sits at x = +6.60..+9.00 m, z = +1.20..+9.20 m -> put ramp at x = +5.40..+6.56 m running z = -1.60..+3.80 m (5.40 m run for 0.43 m rise = 1:12.5!)
    R_X0, R_X1 = ST_HW, ST_HW + 1.12   # +5.40..+6.52 m (1.12 m clear width)
    R_Z_TOP, R_Z_BOT = -1.20, 4.10     # 5.30 m run from y = 0.05 to y = 0.48 (exact 1:12.3 slope!)
    rmp_pts = [(R_Z_TOP, 0.0), (R_Z_BOT, 0.0), (R_Z_BOT, 0.05), (R_Z_TOP, Y_STAGE)]
    add_prism_yz_x(b, rmp_pts, R_X0, R_X1, m["limestone"])
    # Walkable stepped ramp colliders (6 smooth 0.07 m slices)
    for i in range(6):
        t0, t1 = i / 6.0, (i + 1) / 6.0
        sz0 = R_Z_TOP + (R_Z_BOT - R_Z_TOP) * t0
        sz1 = R_Z_TOP + (R_Z_BOT - R_Z_TOP) * t1
        sy = Y_STAGE - (Y_STAGE - 0.05) * ((t0 + t1) * 0.5)
        b.hit(((R_X0 + R_X1) * 0.5, sy * 0.5, (sz0 + sz1) * 0.5), (R_X1 - R_X0, sy, sz1 - sz0 + 0.02))
    # Bronze handrail along outer east edge of stage ramp
    for rz in (R_Z_TOP, (R_Z_TOP + R_Z_BOT) * 0.5, R_Z_BOT):
        t = (rz - R_Z_TOP) / (R_Z_BOT - R_Z_TOP)
        yr = Y_STAGE - (Y_STAGE - 0.05) * t
        b.box((R_X1 - 0.05, yr + 0.45, rz), (0.045, 0.90, 0.045), m["bronze"])
    add_sloped_bar_z(b, R_Z_TOP, Y_STAGE + 0.90, R_Z_BOT, 0.05 + 0.90, R_X1 - 0.05, 0.045, m["bronze"])

    # --- 4. Reflecting Water-Jet Fountain Basin (In Front of Stage, z = +2.10..+3.70 m) ---
    F_W = 8.80
    F_Z0, F_Z1 = 2.15, 3.75
    F_ZC = (F_Z0 + F_Z1) * 0.5
    # Low Indiana-limestone coping basin walls (y = 0.05..0.42 m)
    b.box((0.0, 0.23, F_Z0 + 0.14), (F_W, 0.36, 0.28), m["limestone"])
    b.box((0.0, 0.23, F_Z1 - 0.14), (F_W, 0.36, 0.28), m["limestone"])
    for sx_sign in (-1.0, 1.0):
        b.box((sx_sign * (F_W * 0.5 - 0.14), 0.23, F_ZC), (0.28, 0.36, F_Z1 - F_Z0), m["limestone"])
    b.box((0.0, 0.43, F_Z0 + 0.14), (F_W + 0.08, 0.07, 0.34), m["limestone_dark"])
    b.box((0.0, 0.43, F_Z1 - 0.14), (F_W + 0.08, 0.07, 0.34), m["limestone_dark"])
    # Translucent turquoise fountain water surface & 5 bronze jet nozzles + warm submerged uplights
    b.box((0.0, 0.34, F_ZC), (F_W - 0.54, 0.08, (F_Z1 - F_Z0) - 0.54), m["water"])
    for jx in (-3.20, -1.60, 0.0, 1.60, 3.20):
        b.box((jx, 0.48, F_ZC), (0.12, 0.24, 0.12), m["bronze"])
        b.box((jx, 0.39, F_ZC + 0.22), (0.18, 0.05, 0.18), m["lamp"])
    b.hit((0.0, 0.24, F_ZC), (F_W, 0.48, F_Z1 - F_Z0))

    # --- 5. Twin Flanking Cedar-and-Bronze Shade Pergolas with Built-In Benches & Festoon Lights ---
    # West pergola (x = -9.00..-6.60 m) and East pergola (x = +6.60..+9.00 m), z = +1.40..+9.00 m
    P_Z0, P_Z1 = 1.40, 9.00
    P_ZC = (P_Z0 + P_Z1) * 0.5
    P_H = 3.35
    for sx_sign in (-1.0, 1.0):
        px_in = sx_sign * 6.72
        px_out = sx_sign * 8.92
        px_c = (px_in + px_out) * 0.5
        pw = abs(px_out - px_in)
        # 6 bronze columns on dressed-limestone plinth bases (3 bays of 3.80 m)
        for pz in (P_Z0 + 0.16, P_ZC, P_Z1 - 0.16):
            for px in (px_in, px_out):
                b.box((px, 0.34, pz), (0.40, 0.62, 0.40), m["limestone"])
                b.box((px, 0.66, pz), (0.46, 0.07, 0.46), m["limestone_dark"])
                b.box((px, 0.68 + (P_H - 0.68) * 0.5, pz), (0.16, P_H - 0.68, 0.16), m["bronze"])
                b.hit((px, P_H * 0.5, pz), (0.42, P_H, 0.42))
            # Cross bronze tie beams
            b.box((px_c, P_H + 0.06, pz), (pw + 0.36, 0.16, 0.16), m["bronze"])
        # Longitudinal bronze header rails
        for px in (px_in, px_out):
            b.box((px, P_H + 0.08, P_ZC), (0.16, 0.18, P_Z1 - P_Z0 + 0.24), m["bronze"])
        # Rhythmic warm cedar overhead pergola shade slats (14 slats spaced cleanly along Z)
        for k in range(13):
            sz = P_Z0 + 0.20 + k * ((P_Z1 - P_Z0 - 0.40) / 12.0)
            b.box((px_c, P_H + 0.22, sz), (pw + 0.52, 0.14, 0.10), m["cedar"])
        # Warm glowing festoon globe lights under pergola center spine
        for lz in (2.30, 4.20, 6.10, 8.00):
            b.box((px_c, P_H - 0.14, lz), (0.18, 0.18, 0.18), m["lamp"])
        # Two built-in limestone-and-cedar municipal benches tucked under outer pergola bays facing inward!
        for bz in (3.30, 7.10):
            b.box((px_out - sx_sign * 0.42, 0.24, bz), (0.58, 0.42, 2.40), m["limestone"])
            b.box((px_out - sx_sign * 0.42, 0.48, bz), (0.66, 0.08, 2.50), m["cedar"])
            b.hit((px_out - sx_sign * 0.42, 0.26, bz), (0.68, 0.52, 2.52))

    # --- 6. Manicured Green Turf Seating Lawn & Colorful Municipal Lounge Chairs (+Z) ---
    LW_W = 10.60
    LW_Z0, LW_Z1 = 4.65, 9.95
    LW_ZC = (LW_Z0 + LW_Z1) * 0.5
    # Raised 0.22 m dressed-limestone lawn border curb (subtle municipal seating edge) + lush green turf
    b.box((0.0, 0.12, LW_ZC), (LW_W + 0.52, 0.18, (LW_Z1 - LW_Z0) + 0.52), m["limestone"])
    b.box((0.0, 0.14, LW_ZC), (LW_W, 0.20, LW_Z1 - LW_Z0), m["turf"])
    # Six colorful mid-century municipal lounge chairs arranged in 2 relaxed viewing arcs facing the screen (-Z)!
    CHAIRS = [
        (-3.20, 6.05, m["chair_teal"]),
        (-1.10, 6.25, m["chair_mustard"]),
        (1.20, 6.20, m["chair_coral"]),
        (3.30, 5.95, m["chair_teal"]),
        (-2.15, 8.25, m["chair_coral"]),
        (2.10, 8.20, m["chair_mustard"]),
    ]
    for cx, cz, cmat in CHAIRS:
        add_lounge_chair(b, cx, cz, cmat, m)

    # --- 7. Municipal Plaza Event-Schedule Kiosk (`sign_panel`, 0.90 x 1.35 m) at Front-East Corner ---
    KX, KZ = 7.45, 9.85
    b.box((KX, 0.26, KZ), (1.36, 0.48, 0.52), m["limestone"])
    b.box((KX, 1.34, KZ), (1.10, 1.66, 0.24), m["bronze"])
    b.box((KX, 2.22, KZ), (1.28, 0.12, 0.36), m["limestone_dark"])
    b.box((KX, 1.36, KZ + 0.125), (0.90, 1.35, 0.04), m["sign_panel"])
    b.box((KX, 1.36, KZ - 0.125), (0.90, 1.35, 0.04), m["sign_panel"])
    b.hit((KX, 1.14, KZ), (1.36, 2.28, 0.54))

    # --- 8. Export & Previews ---
    notes = (
        "Standing List Round 22 (2/4): Damhead City Centre Outdoor Screen & Fountain Plaza "
        "(`damhead_plaza_screen`, ~18.60 x 14.80 x 9.25 m, +Z viewing plaza front, 2 parts "
        "`damhead_plaza_screen` + `solid-colonly`, role `sign_panel`). Carmel Midtown / City Centre "
        "municipal plaza centerpiece: 9.25 m Indiana-limestone & heritage-brick screen monolith "
        "framing an oversized blank 16:9 outdoor cinema screen (`sign_panel`, 9.20 x 5.20 m) flanked "
        "by concert line-array speaker columns & cedar stage backdrop, manicured bronze-louvered "
        "rear AV equipment wall with boxwood planters, accessible 0.48 m limestone performance stage "
        "(west 3-step stair + east 1:12 ramp with bronze rail), reflecting turquoise water-jet "
        "fountain basin with uplights, twin flanking cedar-and-bronze shade pergolas with benches & "
        "festoon lights, manicured green turf lawn seating with colorful lounge chairs, and a "
        "double-sided plaza event kiosk (`sign_panel`)."
    )
    record = oc.export("damhead_plaza_screen", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    oc.preview("damhead_plaza_screen", record["size_m"],
               shots=(("front", 32, 16), ("back", 212, 16)),
               middle=bl((0.0, 3.80, 2.80)))
    print(f"Built damhead_plaza_screen: {record['triangles']} tris, size_m={record['size_m']}")


if __name__ == "__main__":
    build()
