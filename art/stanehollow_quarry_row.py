"""Standing List Round 21 (3/4, Stanehollow): 1862 Station Street Quarrymen's Row (`stanehollow_quarry_row`).

Design sheet: `staging/gemini/design_stanehollow_quarry_row.md`.
Canonical lore (`mods/base/lore/city.md:656-660`): Ancel Merrock's Stanehollow Stone Company
built matched stone terrace rows up Station Street for incoming quarrymen (1856–1880), sold to
their tenants in 1934. Three strictly matched 6.00 m two-storey coursed quarry-limestone cottages
with alternating dressed-stone quoins, identical lintels/sills, four shared ridge chimneys with
terracotta flue pots, low front stone forecourt walls, matched rear lean-to slate sculleries,
individual post-1934 painted front doors, walkable open center cottage, and blank company tablet
(`sign_panel`).

Key dimensions:
  - Overall: ~18.40 m wide (x = -9.20..+9.20 m) x 10.60 m deep (z = -5.65..+4.95 m)
    x 8.80 m tall to terracotta chimney pots.
  - Main terrace block: 18.00 x 7.20 m (x = -9.00..+9.00 m, z = -3.60..+3.60 m), 3 x 6.00 m units,
    flagstone floor y = 0.32 m, eaves y = 5.65 m, Welsh-slate ridge y = 7.75 m.
  - Front forecourts (+Z): low 0.88 m stone walls & gate piers (z = +3.60..+4.85 m), 2-step stone
    thresholds (0.16 m risers), closed doors on Units 1 & 3, open walk-in front/rear doors on Unit 2.
  - Rear yards (-Z): three matched stone lean-to slate sculleries (z = -5.55..-3.60 m), timber
    coal bunkers, stone yard party walls & walkable rear approach for Unit 2.
  - Two parts: `stanehollow_quarry_row` + `solid-colonly`.

Run with:  python3 art/build.py stanehollow_quarry_row
Writes mods/base/models/stanehollow_quarry_row.glb and art/data/stanehollow_quarry_row.json.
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
    "stone": "#878277",          # coursed grey Stanehollow quarry limestone walls & chimneys
    "stone_dark": "#646058",     # weathered mortar shadow plinth & yard wall bases
    "stone_dressed": "#b9b3a4",  # pale dressed-limestone quoins, lintels, sills & gate caps
    "flags": "#938e83",          # worn quarry-stone flagstone floors & front thresholds
    "slate": "#3c4249",          # heavy Welsh-slate pitched main & lean-to scullery roofs
    "terracotta": "#9d563c",     # octagonal clay chimney pots atop the 4 ridge stacks
    "sash_cream": "#e5dfd0",     # cream-painted 4-over-4 timber sash window frames
    "door_green": "#2b4d3b",     # Unit 1 tenant-painted pine-green paneled front door
    "door_red": "#7b2d26",       # Unit 2 tenant-painted oxblood-red open front/rear doors
    "door_blue": "#364f66",      # Unit 3 tenant-painted slate-blue paneled front door
    "timber": "#6e5138",         # scrub-oak kitchen table, benches & coal-bunker lids
    "rug": "#6f4432",            # braided parlor hearth rug
    "iron": "#282c30",           # cast-iron hearth range, eave gutters & boot scrapers
    "glass": "#83a3ad",          # matched 4-over-4 quarry-row sash glazing
    "lamp": "#f7e7aa",           # center cottage parlor pendant lamp
    "sign_panel": "#ece6d8",     # blank carved company row name/date tablet
}

X0, X1 = -9.00, 9.00             # 18.00 m long 3-cottage terrace (3 x 6.00 m units)
Z0, Z1 = -3.60, 3.60             # 7.20 m main terrace depth
WT = 0.34                        # sturdy quarry-stone wall thickness
Y_FL = 0.32                      # flagstone floor height (2 x 0.16 m stone steps)
Y_EAVE = 5.65                    # 2-storey stone eave height
Y_RIDGE = 7.75                   # Welsh-slate gable ridge height
UNIT_CS = (-6.00, 0.00, 6.00)    # centers of the 3 matched cottages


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


def add_roof_slope_x(b, x0, x1, z_a, y_a, z_b, y_b, thick, mat):
    """Sloped slate roof slab spanning Z from (z_a, y_a) to (z_b, y_b), extruded along X."""
    dz = z_b - z_a
    dy = y_b - y_a
    L = math.hypot(dz, dy)
    nz = -dy / L * thick
    ny = dz / L * thick
    if ny < 0:
        nz, ny = -nz, -ny
    pts = [(z_a, y_a), (z_b, y_b), (z_b + nz, y_b + ny), (z_a + nz, y_a + ny)]
    add_prism_yz_x(b, pts, x0, x1, mat)


def add_stone_window(b, cx, cy, z_face, nz, m, w=1.06, h=1.34):
    """Matched quarry-row 4-over-4 sash window with heavy dressed-limestone lintel & sill."""
    b.box((cx, cy, z_face + nz * 0.025), (w, h, 0.05), m["glass"])
    # Heavy dressed-limestone lintel & projecting sill
    b.box((cx, cy + h * 0.5 + 0.11, z_face + nz * 0.05), (w + 0.34, 0.22, 0.12), m["stone_dressed"])
    b.box((cx, cy - h * 0.5 - 0.07, z_face + nz * 0.07), (w + 0.24, 0.14, 0.16), m["stone_dressed"])
    # Cream timber sash box frame & 2x2 muntin cross
    for sx in (-1.0, 1.0):
        b.box((cx + sx * (w * 0.5 + 0.03), cy, z_face + nz * 0.04), (0.07, h + 0.04, 0.08), m["sash_cream"])
    b.box((cx, cy + h * 0.5 + 0.01, z_face + nz * 0.04), (w + 0.10, 0.06, 0.08), m["sash_cream"])
    b.box((cx, cy - h * 0.5 - 0.01, z_face + nz * 0.04), (w + 0.10, 0.06, 0.08), m["sash_cream"])
    b.box((cx, cy, z_face + nz * 0.055), (w, 0.05, 0.04), m["sash_cream"])
    b.box((cx, cy, z_face + nz * 0.055), (0.045, h, 0.04), m["sash_cream"])


def add_doorway(b, cx, z_face, nz, door_mat, m, is_open=False):
    """Matched dressed-stone cottage doorway (open walk-in for Unit 2, closed painted plank for Units 1 & 3)."""
    dw, dh = 1.06, 2.12
    # Heavy dressed-limestone lintel & jamb blocks
    b.box((cx, Y_FL + dh + 0.12, z_face + nz * 0.05), (dw + 0.38, 0.24, 0.14), m["stone_dressed"])
    for sx in (-1.0, 1.0):
        b.box((cx + sx * (dw * 0.5 + 0.09), Y_FL + dh * 0.5, z_face + nz * 0.04),
              (0.18, dh, 0.12), m["stone_dressed"])
    # Timber jamb surround
    b.box((cx, Y_FL + dh + 0.01, z_face + nz * 0.02), (dw + 0.08, 0.06, WT + 0.04), m["sash_cream"])
    if is_open:
        # Door leaf swung inward inside the center hall (clear of 1.06 m opening)
        b.box((cx + dw * 0.5 - 0.08, Y_FL + dh * 0.5 - 0.02, z_face - nz * 0.62),
              (0.06, dh - 0.06, 0.94), door_mat)
    else:
        # Closed painted 4-panel plank door with small fanlight & iron latch
        b.box((cx, Y_FL + dh * 0.5 - 0.12, z_face + nz * 0.02), (dw - 0.04, dh - 0.28, 0.08), door_mat)
        b.box((cx, Y_FL + dh - 0.14, z_face + nz * 0.025), (dw - 0.04, 0.24, 0.06), m["glass"])
        b.box((cx + 0.34, Y_FL + 0.98, z_face + nz * 0.07), (0.08, 0.14, 0.05), m["iron"])


def build():
    oc.reset()
    m = {}
    for role, col in COLOURS.items():
        if role in ("glass", "lamp"):
            rough = 0.20
        elif role in ("door_green", "door_red", "door_blue", "sign_panel"):
            rough = 0.50
        else:
            rough = 0.88
        m[role] = oc.mat(role, col, rough=rough)

    b = Build("stanehollow_quarry_row", solid_name="solid-colonly")
    b.first = m["stone"]

    # --- 1. Plinth, Flagstone Floor & Matched 3-Unit Coursed Quarry-Stone Terrace Shell ---
    b.box((0.0, Y_FL * 0.5, 0.0), (X1 - X0 + 0.08, Y_FL, Z1 - Z0 + 0.08), m["stone_dark"])
    b.box((0.0, Y_FL - 0.02, 0.0), (X1 - X0 - 0.30, 0.04, Z1 - Z0 - 0.30), m["flags"])
    b.hit((0.0, Y_FL * 0.5, 0.0), (X1 - X0 + 0.08, Y_FL, Z1 - Z0 + 0.08))

    WALL_H = Y_EAVE - Y_FL  # 5.33 m
    # Center Unit 2 doorways are at x = -1.60 (+Z front & -Z rear) so every unit shares the exact same bay rhythm!
    # Wait: in each 6.00 m unit (centered at uc = -6, 0, +6):
    #   Door bay is at uc - 1.55 m; Main ground window at uc + 1.15 m; Two 2nd-floor windows at uc - 1.55 & uc + 1.15 m!
    # Let's verify Unit 2 door X = 0.00 - 1.55 = -1.55 m (width 1.06 m -> x = -2.08..-1.02 m)!
    U2_DX = -1.55
    U2_DW = 1.06
    U2_DH = 2.12

    # Front (+Z) & Rear (-Z) stone walls, leaving Unit 2 front & rear doorways cleanly open!
    for wz, sgn in ((Z1 - WT * 0.5, 1.0), (Z0 + WT * 0.5, -1.0)):
        left_x0, left_x1 = X0, U2_DX - U2_DW * 0.5         # -9.00..-2.08 m
        right_x0, right_x1 = U2_DX + U2_DW * 0.5, X1       # -1.02..+9.00 m
        b.box(((left_x0 + left_x1) * 0.5, Y_FL + WALL_H * 0.5, wz), (left_x1 - left_x0, WALL_H, WT), m["stone"])
        b.box(((right_x0 + right_x1) * 0.5, Y_FL + WALL_H * 0.5, wz), (right_x1 - right_x0, WALL_H, WT), m["stone"])
        # Stone wall above Unit 2 open doorway
        hdr_h = WALL_H - U2_DH
        b.box((U2_DX, Y_FL + U2_DH + hdr_h * 0.5, wz), (U2_DW + 0.04, hdr_h, WT), m["stone"])
        b.hit(((left_x0 + left_x1) * 0.5, Y_FL + WALL_H * 0.5, wz), (left_x1 - left_x0, WALL_H, WT + 0.04))
        b.hit(((right_x0 + right_x1) * 0.5, Y_FL + WALL_H * 0.5, wz), (right_x1 - right_x0, WALL_H, WT + 0.04))

    # End gable walls (-X = -9.00, +X = +9.00) + interior party walls between units (x = -3.00, +3.00)
    for wx in (X0 + WT * 0.5, X1 - WT * 0.5):
        b.box((wx, Y_FL + WALL_H * 0.5, 0.0), (WT, WALL_H, Z1 - Z0), m["stone"])
        b.hit((wx, Y_FL + WALL_H * 0.5, 0.0), (WT + 0.04, WALL_H, Z1 - Z0))
        # Airtight stone gable end triangle (y = Y_EAVE..Y_RIDGE)
        gable_pts = [(Z0, Y_EAVE), (Z1, Y_EAVE), (0.0, Y_RIDGE)]
        add_prism_yz_x(b, gable_pts, wx - WT * 0.5, wx + WT * 0.5, m["stone"])
    for px in (-3.00, 3.00):
        b.box((px, Y_FL + WALL_H * 0.5, 0.0), (0.28, WALL_H, Z1 - Z0 - 0.30), m["stone"])
        b.hit((px, Y_FL + WALL_H * 0.5, 0.0), (0.30, WALL_H, Z1 - Z0 - 0.30))

    # 2nd-floor ceiling / floor slab inside Unit 2 (closes upward view)
    b.box((0.0, Y_FL + 2.66, 0.0), (5.72, 0.16, Z1 - Z0 - 0.40), m["timber"])

    # Alternating Pale Dressed-Limestone Corner Quoins on all 4 outer terrace corners
    for cx, sx in ((X0, -1.0), (X1, 1.0)):
        for cz, sz in ((Z0, -1.0), (Z1, 1.0)):
            for k in range(11):
                qy = Y_FL + 0.24 + k * 0.48
                long_x = 0.48 if (k % 2 == 0) else 0.28
                long_z = 0.28 if (k % 2 == 0) else 0.48
                b.box((cx - sx * (long_x * 0.5 - 0.03), qy, cz - sz * (long_z * 0.5 - 0.03)),
                      (long_x, 0.34, long_z), m["stone_dressed"])

    # --- 2. Strictly Matched Front (+Z) & Rear (-Z) Doors, Windows & Blank Company Row Tablet ---
    Y_W1 = Y_FL + 1.38    # ground window center (y = 1.70 m)
    Y_W2 = Y_FL + 3.68    # 2nd-floor window center (y = 4.00 m -> lintel top 4.89 m, clear of row tablet)
    DOOR_MATS = (m["door_green"], m["door_red"], m["door_blue"])

    for idx, uc in enumerate(UNIT_CS):
        dx = uc - 1.55
        wx = uc + 1.15
        is_u2 = (idx == 1)
        # Front (+Z) doorway + ground window + paired 2nd-floor windows
        add_doorway(b, dx, Z1, 1.0, DOOR_MATS[idx], m, is_open=is_u2)
        add_stone_window(b, wx, Y_W1, Z1, 1.0, m)
        add_stone_window(b, dx, Y_W2, Z1, 1.0, m)
        add_stone_window(b, wx, Y_W2, Z1, 1.0, m)
        # Rear (-Z) doorway (Unit 2 open to back yard, Units 1 & 3 closed) + 2nd-floor paired windows
        # Note: rear scullery outshot sits on the +X half of each unit (uc..uc+2.75 m), leaving dx open on -Z!
        add_doorway(b, dx, Z0, -1.0, DOOR_MATS[idx], m, is_open=is_u2)
        add_stone_window(b, dx, Y_W2, Z0, -1.0, m)
        add_stone_window(b, wx, Y_W2, Z0, -1.0, m)

    # Blank Carved Dressed-Limestone Company Row Name/Date Tablet (`sign_panel`, 1.44 x 0.34 m)
    # Centered cleanly between Unit 2's 2nd-floor windows (x = -0.20) & clear below eaves (y = 4.94..5.38 m)
    b.box((-0.20, 5.16, Z1 + 0.04), (1.62, 0.44, 0.09), m["stone_dressed"])
    b.box((-0.20, 5.16, Z1 + 0.085), (1.44, 0.34, 0.04), m["sign_panel"])

    # --- 3. Welsh-Slate Main Gable Roof, Stone Kneelers, Gutters & 4 Matched Ridge Chimneys ---
    OVER_X = 0.24
    OVER_Z = 0.34
    slope_dy = (Y_RIDGE - Y_EAVE) / Z1
    y_eave_out = Y_EAVE - slope_dy * OVER_Z
    add_roof_slope_x(b, X0 - OVER_X, X1 + OVER_X, 0.0, Y_RIDGE, Z1 + OVER_Z, y_eave_out, 0.16, m["slate"])
    add_roof_slope_x(b, X0 - OVER_X, X1 + OVER_X, -(Z1 + OVER_Z), y_eave_out, 0.0, Y_RIDGE, 0.16, m["slate"])
    b.box((0.0, Y_RIDGE + 0.15, 0.0), (X1 - X0 + OVER_X * 2.0 + 0.04, 0.12, 0.24), m["stone_dressed"])  # stone ridge cap
    # Cast-iron front & rear eave gutters & downspouts at unit boundaries
    for gz in (Z1 + OVER_Z + 0.04, -(Z1 + OVER_Z + 0.04)):
        b.box((0.0, y_eave_out + 0.06, gz), (X1 - X0 + OVER_X * 2.0, 0.10, 0.10), m["iron"])
    for dpx in (-3.00, 3.00):
        b.box((dpx, Y_EAVE * 0.5, Z1 + 0.06), (0.08, Y_EAVE, 0.08), m["iron"])

    # Four rhythmic matched quarry-stone ridge chimney stacks (x = -8.72, -3.00, +3.00, +8.72 m) with terracotta pots
    for ch_x in (-8.72, -3.00, 3.00, 8.72):
        b.box((ch_x, Y_RIDGE + 0.30, 0.0), (0.76, 1.36, 0.96), m["stone"])
        b.box((ch_x, Y_RIDGE + 0.80, 0.0), (0.88, 0.14, 1.08), m["stone_dressed"])
        for pz in (-0.24, 0.24):
            b.box((ch_x, Y_RIDGE + 0.98, pz), (0.20, 0.26, 0.20), m["terracotta"])

    # --- 4. Front Quarry-Stone Forecourt Dwarf Walls, Gate Piers & 2-Step Thresholds (+Z) ---
    FC_Z = Z1 + 1.24  # front garden wall at z = +4.84 m
    for idx, uc in enumerate(UNIT_CS):
        u_x0, u_x1 = uc - 3.00, uc + 3.00
        dx = uc - 1.55
        gate_x0, gate_x1 = dx - 0.58, dx + 0.58  # 1.16 m open street gate aligned with cottage doorway
        # Front stone wall segments left & right of open gate (y = 0..0.86 m)
        if gate_x0 - u_x0 > 0.15:
            b.box(((u_x0 + gate_x0) * 0.5, 0.42, FC_Z), (gate_x0 - u_x0, 0.84, 0.24), m["stone"])
            b.box(((u_x0 + gate_x0) * 0.5, 0.88, FC_Z), (gate_x0 - u_x0 + 0.04, 0.08, 0.30), m["stone_dressed"])
            b.hit(((u_x0 + gate_x0) * 0.5, 0.46, FC_Z), (gate_x0 - u_x0, 0.92, 0.28))
        b.box(((gate_x1 + u_x1) * 0.5, 0.42, FC_Z), (u_x1 - gate_x1, 0.84, 0.24), m["stone"])
        b.box(((gate_x1 + u_x1) * 0.5, 0.88, FC_Z), (u_x1 - gate_x1 + 0.04, 0.08, 0.30), m["stone_dressed"])
        b.hit(((gate_x1 + u_x1) * 0.5, 0.46, FC_Z), (u_x1 - gate_x1, 0.92, 0.28))
        # Dressed-stone gate piers flanking the open gate
        for gp_x in (gate_x0 - 0.14, gate_x1 + 0.14):
            b.box((gp_x, 0.54, FC_Z), (0.32, 1.08, 0.32), m["stone"])
            b.box((gp_x, 1.12, FC_Z), (0.38, 0.10, 0.38), m["stone_dressed"])
        # Flagstone forecourt walk & 2-step stone threshold (2 x 0.16 m risers up to Y_FL = 0.32 m)
        b.box((dx, 0.02, Z1 + 0.72), (1.30, 0.04, 1.44), m["flags"])
        b.box((dx, 0.08, Z1 + 0.46), (1.36, 0.16, 0.32), m["stone_dressed"])
        b.box((dx, 0.16, Z1 + 0.16), (1.36, 0.32, 0.32), m["stone_dressed"])
        b.hit((dx, 0.08, Z1 + 0.46), (1.36, 0.16, 0.32))
        b.hit((dx, 0.16, Z1 + 0.16), (1.36, 0.32, 0.32))
        # Cast-iron boot scraper beside door jamb
        b.box((dx + 0.76, 0.14, Z1 + 0.18), (0.24, 0.24, 0.08), m["iron"])

    # Low stone forecourt dividing walls between the 3 units & outer ends (x = -9, -3, +3, +9)
    for div_x in (-8.88, -3.00, 3.00, 8.88):
        b.box((div_x, 0.42, Z1 + 0.62), (0.24, 0.84, 1.24), m["stone"])
        b.box((div_x, 0.88, Z1 + 0.62), (0.30, 0.08, 1.28), m["stone_dressed"])
        b.hit((div_x, 0.46, Z1 + 0.62), (0.28, 0.92, 1.26))

    # --- 5. Matched Rear Stone Lean-To Slate Sculleries, Coal Bunkers & Yard Walls (-Z) ---
    SC_Z0 = Z0 - 1.96  # z = -5.56..-3.60 m (1.96 m deep rear outshot)
    for idx, uc in enumerate(UNIT_CS):
        # Scullery sits on the +X half of each 6.00 m unit (x = uc+0.05..uc+2.82 m), leaving door at uc-1.55 clear!
        sx0, sx1 = uc + 0.05, uc + 2.82
        sxc = (sx0 + sx1) * 0.5
        sw = sx1 - sx0
        # Stone outshot box (eaves y = 2.45 m at -Z, rising to 3.22 m against main rear wall)
        b.box((sxc, 1.22, (SC_Z0 + Z0) * 0.5), (sw, 2.44, Z0 - SC_Z0), m["stone"])
        # Sloped side triangular wedges closing lean-to sides airtight
        for end_x in (sx0 + 0.14, sx1 - 0.14):
            tri = [(SC_Z0, 2.44), (Z0, 2.44), (Z0, 3.20)]
            add_prism_yz_x(b, tri, end_x - 0.14, end_x + 0.14, m["stone"])
        # Welsh-slate lean-to roof
        add_roof_slope_x(b, sx0 - 0.12, sx1 + 0.12, SC_Z0 - 0.16, 2.38, Z0 + 0.04, 3.24, 0.10, m["slate"])
        # Small rear scullery window on -Z face
        add_stone_window(b, sxc, 1.48, SC_Z0, -1.0, m, w=0.82, h=0.92)
        b.hit((sxc, 1.40, (SC_Z0 + Z0) * 0.5), (sw, 2.80, Z0 - SC_Z0))
        # Timber-lidded stone coal bunker tucked beside rear door
        b.box((uc - 0.42, 0.42, Z0 - 0.46), (0.86, 0.84, 0.76), m["stone_dark"])
        b.box((uc - 0.42, 0.88, Z0 - 0.46), (0.94, 0.08, 0.84), m["timber"])
        # Rear yard threshold step (2-step for Units 1 & 3; smooth gentle stone ramp for Unit 2!)
        dx = uc - 1.55
        if idx == 1:
            # Gentle stone rear entry ramp (z = -5.56..-3.60 m, 1.96 m run for 0.28 m rise -> walkable 1:7 / stepped smoothly)
            # Even better: 2.80 m ramp? Keeping within backyard z = -5.56..-3.60 -> 0.32 m over 2.00 m OR 2 stone steps matching front!
            # Wait: let's keep a clean 2-step rear threshold matching the front (0.16 m risers, super crisp & zero overshoot)!
            b.box((dx, 0.16, Z0 - 0.18), (1.34, 0.32, 0.36), m["stone_dressed"])
            b.box((dx, 0.08, Z0 - 0.52), (1.34, 0.16, 0.34), m["stone_dressed"])
            b.hit((dx, 0.16, Z0 - 0.18), (1.34, 0.32, 0.36))
            b.hit((dx, 0.08, Z0 - 0.52), (1.34, 0.16, 0.34))
        else:
            b.box((dx, 0.16, Z0 - 0.18), (1.34, 0.32, 0.36), m["stone_dressed"])
            b.box((dx, 0.08, Z0 - 0.52), (1.34, 0.16, 0.34), m["stone_dressed"])

    # Stone rear yard party walls separating the 3 back yards (x = -8.88, -3.00, +3.00, +8.88, z = -5.56..-3.60)
    for div_x in (-8.88, -3.00, 3.00, 8.88):
        b.box((div_x, 0.62, (SC_Z0 + Z0) * 0.5), (0.26, 1.24, Z0 - SC_Z0), m["stone"])
        b.box((div_x, 1.28, (SC_Z0 + Z0) * 0.5), (0.32, 0.08, Z0 - SC_Z0 + 0.04), m["stone_dressed"])
        b.hit((div_x, 0.66, (SC_Z0 + Z0) * 0.5), (0.30, 1.32, Z0 - SC_Z0))

    # --- 6. Walkable Center Cottage (Unit 2) Interior Parlor & Hearth ---
    # Cast-iron quarry-hearth range & dressed-stone mantle against east party wall (x = +2.60 m, z = 0)
    b.box((2.58, Y_FL + 0.64, 0.0), (0.56, 1.28, 1.66), m["stone_dark"])
    b.box((2.32, Y_FL + 0.44, 0.0), (0.20, 0.84, 1.04), m["iron"])
    b.box((2.54, Y_FL + 1.32, 0.0), (0.68, 0.10, 1.84), m["stone_dressed"])
    # Woven hearth rug, scrub-oak kitchen table & twin benches (positioned clear of the x = -1.55 walk-through lane!)
    b.box((1.05, Y_FL + 0.015, 0.0), (1.80, 0.032, 2.20), m["rug"])
    b.box((0.95, Y_FL + 0.76, 0.0), (1.10, 0.08, 1.64), m["timber"])
    for lx in (-0.44, 0.44):
        for lz in (-0.68, 0.68):
            b.box((0.95 + lx, Y_FL + 0.38, lz), (0.08, 0.76, 0.08), m["timber"])
    for bx in (0.18, 1.72):
        b.box((bx, Y_FL + 0.44, 0.0), (0.34, 0.06, 1.48), m["timber"])
        b.box((bx, Y_FL + 0.22, -0.56), (0.30, 0.44, 0.06), m["timber"])
        b.box((bx, Y_FL + 0.22, 0.56), (0.30, 0.44, 0.06), m["timber"])
    b.hit((0.95, Y_FL + 0.42, 0.0), (1.88, 0.84, 1.70))
    # Warm hanging parlor ceiling lamp
    b.box((0.20, Y_FL + 2.38, 0.0), (0.05, 0.40, 0.05), m["iron"])
    b.box((0.20, Y_FL + 2.12, 0.0), (0.30, 0.20, 0.30), m["lamp"])

    # --- 7. Export & Previews ---
    notes = (
        "Standing List Round 21 (3/4): 1862 Stanehollow Station Street Quarrymen's Row "
        "(`stanehollow_quarry_row`, ~18.40 x 10.60 x 8.80 m, +Z Station Street front, 2 parts "
        "`stanehollow_quarry_row` + `solid-colonly`, role `sign_panel`). Three matched 6.00 m "
        "Ancel Merrock Stone Company two-storey coursed quarry-limestone terrace cottages with "
        "alternating dressed-limestone corner quoins, matched heavy lintels/sills & 4-over-4 sashes, "
        "Welsh-slate gable roof with 4 shared ridge chimneys & terracotta pots, low front stone "
        "forecourt walls & gate piers, individual post-1934 tenant painted doors (green, open red, "
        "blue), matched rear stone lean-to slate sculleries & coal bunkers, walkable open center "
        "cottage (flagstone floor, iron hearth range, oak table & benches), and blank carved company "
        "row tablet (`sign_panel`)."
    )
    record = oc.export("stanehollow_quarry_row", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    oc.preview("stanehollow_quarry_row", record["size_m"],
               shots=(("front", 32, 16), ("back", 212, 16)),
               middle=bl((0.0, 3.60, -0.20)))
    print(f"Built stanehollow_quarry_row: {record['triangles']} tris, size_m={record['size_m']}")


if __name__ == "__main__":
    build()
