"""Standing List Round 18 (2/4, Damhead): 1909 Works Board Camp Pay Office (`damhead_pay_office`).

Design sheet: `staging/gemini/design_damhead_pay_office.md`.
Canonical lore (`mods/base/lore/city.md:629-635`): Built by the Works Board in 1909 beside the
Camp Canteen to pay the six hundred dam builders; later used as the lake cabin & trail office.

Key dimensions:
  - Overall: ~12.60 m wide (incl. west 1:12 ramp) x 10.20 m deep x 7.45 m tall to east brick chimney.
  - Main timber hall: 10.20 x 6.00 m (x = -5.10..+5.10, z = -3.40..+2.60), floor at y = 0.50 m on
    fieldstone piers, with 2.40 m shaded +Z veranda (z = +2.60..+5.00), 3-step front & rear stairs
    (risers 0.167 m <= 7 in), and west 1:12 step-free timber access ramp.
  - Matching `damhead_canteen` palette: weathered cream board-and-batten timber, deep forest-green
    trim & posts, verdigris standing-seam tin roof, fieldstone piers, and brick stove chimney.
  - Signature exterior wrought-iron barred paymaster's pass-through window with oak counter ledge
    on the +Z veranda; walk-through open +Z/-Z doors into pine-floored office with bronze-grilled
    paymaster counter, heavy cast-iron safe, ledger desk, cast-iron stove & hanging shade lamps.
  - Blank framed veranda header & notice boards (`sign_panel`).
  - Two parts: `damhead_pay_office` + `solid-colonly`.

Run with:  python3 art/build.py damhead_pay_office
Writes mods/base/models/damhead_pay_office.glb and art/data/damhead_pay_office.json.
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
    "stone": "#8b887e",         # fieldstone foundation piers & skirting
    "wall": "#e4dcc9",          # weathered cream Camp board-and-batten timber siding
    "batten": "#cec4ae",        # subtle vertical timber batten shadow strips
    "trim": "#244734",          # deep Works Board forest-green posts, eaves, window/door casing
    "roof": "#4f7268",          # weathered verdigris standing-seam tin gable & veranda roof
    "brick": "#8d4637",         # east-wall stove chimney stack brick
    "floor": "#9f7b52",         # honey-pine interior plank floor
    "porch": "#80664c",         # weathered cedar veranda & ramp decking
    "oak": "#69472c",           # paymaster counter, oak ledge, timekeeper desk
    "iron": "#282c30",          # wrought-iron pay window bars, cast-iron safe & stove
    "brass": "#b8964c",         # interior teller cage grille bars & safe dial
    "glass": "#8da8b0",         # multi-pane timber office windows
    "lamp": "#f6e3aa",          # warm hanging tin-shaded lamps & porch lantern
    "sign_panel": "#f2ead8",    # blank framed veranda fascia & trail-map notice boards
}

FLOOR_Y = 0.50
WALL_TOP = 3.85
RIDGE_Y = 6.55
HX = 5.10            # main hall x = -5.10 .. +5.10 (10.20 m)
Z_BACK = -3.40
Z_FRONT = 2.60       # front wall of enclosed office
Z_PORCH = 5.00       # front edge of shaded veranda


def add_gable_roof_x(b, x0, x1, z_back, z_ridge, z_front, y_back, y_ridge, y_front, thick, mat):
    """Asymmetric or symmetric standing-seam gable roof running along X (ridge along X at z_ridge)."""
    def slope_slab(z_a, y_a, z_b, y_b):
        dz = z_b - z_a
        dy = y_b - y_a
        L = math.hypot(dz, dy)
        # Upward normal perpendicular to (dz, dy)
        nz = -dy / L * thick if dz > 0 else dy / L * thick
        ny = abs(dz) / L * thick
        pts = [(z_a, y_a), (z_b, y_b), (z_b + nz, y_b + ny), (z_a + nz, y_a + ny)]
        if dz < 0:
            pts.reverse()
        r0 = [b.seen._v(*bl((x0, py, pz))) for pz, py in pts]
        r1 = [b.seen._v(*bl((x1, py, pz))) for pz, py in pts]
        slot = b.seen._slot(mat)
        for i in range(4):
            j = (i + 1) % 4
            f = b.seen.bm.faces.new([r0[i], r0[j], r1[j], r1[i]])
            f.material_index = slot
        f0 = b.seen.bm.faces.new(list(reversed(r0)))
        f0.material_index = slot
        f1 = b.seen.bm.faces.new(r1)
        f1.material_index = slot

    slope_slab(z_ridge, y_ridge, z_back, y_back)
    slope_slab(z_ridge, y_ridge, z_front, y_front)


def add_gable_end_x(b, x, z_back, z_ridge, z_front, y_base, y_ridge, y_front_eave, thick, mat):
    """4-vertex airtight gable end wall matching an asymmetric sweeping veranda roof slope."""
    x0, x1 = x - thick * 0.5, x + thick * 0.5
    pts = [(z_back, y_base), (z_front, y_base), (z_front, y_front_eave), (z_ridge, y_ridge)]
    r0 = [b.seen._v(*bl((x0, py, pz))) for pz, py in pts]
    r1 = [b.seen._v(*bl((x1, py, pz))) for pz, py in pts]
    slot = b.seen._slot(mat)
    f0 = b.seen.bm.faces.new(list(reversed(r0)))
    f0.material_index = slot
    f1 = b.seen.bm.faces.new(r1)
    f1.material_index = slot
    for i in range(4):
        j = (i + 1) % 4
        f = b.seen.bm.faces.new([r0[i], r0[j], r1[j], r1[i]])
        f.material_index = slot


def add_ramp_z(b, x_center, width, z_low, z_high, y_low, y_high, thick, mat):
    """Watertight sloped 1:12 timber ramp along Z with matching collider."""
    hw = width * 0.5
    pts = [
        (z_low, max(0.0, y_low - thick)),
        (z_high, max(0.0, y_high - thick)),
        (z_high, y_high),
        (z_low, y_low),
    ]
    if z_high < z_low:
        pts.reverse()
    for part in (b.seen, b.solid):
        r0 = [part._v(*bl((x_center - hw, py, pz))) for pz, py in pts]
        r1 = [part._v(*bl((x_center + hw, py, pz))) for pz, py in pts]
        slot = part._slot(mat)
        for i in range(4):
            j = (i + 1) % 4
            f = part.bm.faces.new([r0[i], r0[j], r1[j], r1[i]])
            f.material_index = slot
        f0 = part.bm.faces.new(list(reversed(r0)))
        f0.material_index = slot
        f1 = part.bm.faces.new(r1)
        f1.material_index = slot


def build():
    oc.reset()
    m = {}
    for role, col in COLOURS.items():
        rough = 0.22 if role in ("glass", "lamp") else (0.42 if role in ("brass", "iron", "sign_panel") else (0.65 if role in ("trim", "roof") else 0.88))
        m[role] = oc.mat(role, col, rough=rough)

    b = Build("damhead_pay_office", solid_name="solid-colonly")
    b.first = m["wall"]

    # --- 1. Fieldstone Pier Plinths, Timber Skirting, Pine Interior & Veranda Decks ---
    b.box((0.0, 0.22, -0.40), (10.12, 0.44, 5.92), m["stone"])    # recessed fieldstone foundation skirt under hall
    for px in (-4.95, -2.50, 0.0, 2.50, 4.95):
        for pz in (Z_BACK + 0.15, Z_FRONT, Z_PORCH - 0.15):
            b.box((px, 0.24, pz), (0.42, 0.48, 0.42), m["stone"])
    # Main hall pine floor (y = 0.44 .. 0.50 m) & front veranda cedar deck.
    b.box((0.0, FLOOR_Y - 0.04, (Z_BACK + Z_FRONT) * 0.5), (HX * 2.0, 0.08, Z_FRONT - Z_BACK), m["floor"])
    b.box((0.0, FLOOR_Y - 0.04, (Z_FRONT + Z_PORCH) * 0.5), (HX * 2.0, 0.08, Z_PORCH - Z_FRONT), m["porch"])
    b.hit((0.0, FLOOR_Y * 0.5, (Z_BACK + Z_PORCH) * 0.5), (HX * 2.0, FLOOR_Y, Z_PORCH - Z_BACK))

    # --- 2. 3-Step Front & Rear Timber Stairs (risers 0.167 m <= 7 in) + West 1:12 Access Ramp ---
    # Front stair centered at x = -1.70 (aligned straight with open front office doorway!).
    DOOR_X = -1.70
    for i in range(3):
        st_y = (i + 1) * (FLOOR_Y / 3.0)
        st_z = Z_PORCH + (3 - i) * 0.30 - 0.15
        b.box((DOOR_X, st_y * 0.5, st_z), (2.40, st_y, 0.30), m["porch"])
        b.hit((DOOR_X, st_y * 0.5, st_z), (2.40, st_y, 0.30))
    # Rear stair aligned with open rear doorway (x = -1.70, z = -3.40 .. -4.30 m).
    for i in range(3):
        st_y = (i + 1) * (FLOOR_Y / 3.0)
        st_z = Z_BACK - (3 - i) * 0.30 + 0.15
        b.box((DOOR_X, st_y * 0.5, st_z), (1.80, st_y, 0.30), m["porch"])
        b.hit((DOOR_X, st_y * 0.5, st_z), (1.80, st_y, 0.30))

    # West 1:12 step-free timber access ramp (x = -5.75, width 1.30 m, z = -1.00 .. +5.00 -> 6.0 m run).
    RX = -5.75
    add_ramp_z(b, RX, 1.30, -1.00, 3.80, 0.03, FLOOR_Y, 0.12, m["porch"])
    # Level top turn landing connecting ramp straight onto the west end of the front veranda.
    b.box((RX, FLOOR_Y - 0.04, 4.40), (1.30, 0.08, 1.20), m["porch"])
    b.hit((RX, FLOOR_Y * 0.5, 4.40), (1.30, FLOOR_Y, 1.20))
    for rpz in (-0.90, 1.40, 3.80, 4.94):
        ry0 = 0.03 + max(0.0, min(1.0, (rpz + 1.00) / 4.80)) * (FLOOR_Y - 0.03)
        b.box((RX - 0.61, ry0 + 0.45, rpz), (0.06, 0.90, 0.06), m["trim"])
    b.beam((RX - 0.61, 0.93, -0.90), (RX - 0.61, FLOOR_Y + 0.90, 3.80), 0.055, 0.055, m["trim"])
    b.beam((RX - 0.61, FLOOR_Y + 0.90, 3.80), (RX - 0.61, FLOOR_Y + 0.90, 4.94), 0.055, 0.055, m["trim"])
    b.beam((RX - 0.61, FLOOR_Y + 0.90, 4.94), (-HX, FLOOR_Y + 0.90, 4.94), 0.055, 0.055, m["trim"])

    # --- 3. Exterior Timber Walls (Weathered Cream + Forest-Green Trim) & Door/Window Openings ---
    WT = 0.22
    H_WALL = WALL_TOP - FLOOR_Y    # 3.35 m
    Y_WALL = FLOOR_Y + H_WALL * 0.5
    DOOR_W, DOOR_H = 1.45, 2.30

    # Front wall (+Z at z = Z_FRONT): open doorway at x = -1.70 (x = -2.425..-0.975),
    # and barred paymaster teller window at x = +2.20 (x = +1.30..+3.10, y = 1.50..2.85).
    PW_X0, PW_X1 = 1.30, 3.10
    PW_Y0, PW_Y1 = FLOOR_Y + 0.98, FLOOR_Y + 2.32
    front_segs = [
        (-HX, DOOR_X - DOOR_W * 0.5, FLOOR_Y, WALL_TOP),
        (DOOR_X - DOOR_W * 0.5, DOOR_X + DOOR_W * 0.5, FLOOR_Y + DOOR_H, WALL_TOP),
        (DOOR_X + DOOR_W * 0.5, PW_X0, FLOOR_Y, WALL_TOP),
        (PW_X0, PW_X1, FLOOR_Y, PW_Y0),
        (PW_X0, PW_X1, PW_Y1, WALL_TOP),
        (PW_X1, HX, FLOOR_Y, WALL_TOP),
    ]
    for x0, x1, y0, y1 in front_segs:
        b.box(((x0 + x1) * 0.5, (y0 + y1) * 0.5, Z_FRONT), (x1 - x0, y1 - y0, WT), m["wall"])
        b.hit(((x0 + x1) * 0.5, (y0 + y1) * 0.5, Z_FRONT), (x1 - x0, y1 - y0, WT))

    # Crisp forest-green front doorway casing & swung-open timber door leaf inside lobby.
    for sx in (-1.0, 1.0):
        b.box((DOOR_X + sx * (DOOR_W * 0.5 + 0.05), FLOOR_Y + DOOR_H * 0.5, Z_FRONT), (0.10, DOOR_H, WT + 0.06), m["trim"])
    b.box((DOOR_X, FLOOR_Y + DOOR_H + 0.06, Z_FRONT), (DOOR_W + 0.24, 0.12, WT + 0.06), m["trim"])
    # Swung-open interior front door leaf folded against west jamb (clear of 1.45 m walk-in route).
    b.box((DOOR_X - DOOR_W * 0.5 + 0.06, FLOOR_Y + 1.12, Z_FRONT - 0.62), (0.06, 2.24, 1.05), m["trim"])

    # Signature Wrought-Iron Barred Paymaster's Exterior Teller Window (x = +1.30 .. +3.10, z = Z_FRONT).
    PW_CX = (PW_X0 + PW_X1) * 0.5
    b.box((PW_CX, PW_Y0 - 0.04, Z_FRONT + 0.14), (2.04, 0.08, 0.44), m["oak"])    # heavy oak outdoor pay-shelf ledge
    b.box((PW_CX, PW_Y1 + 0.06, Z_FRONT), (2.04, 0.12, WT + 0.06), m["trim"])     # top header casing
    for sx in (-1.0, 1.0):
        b.box((PW_CX + sx * 0.95, (PW_Y0 + PW_Y1) * 0.5, Z_FRONT), (0.10, PW_Y1 - PW_Y0, WT + 0.06), m["trim"])
    # Glazed window pane recessed inside with vertical wrought-iron security bars proud on +Z.
    b.box((PW_CX, (PW_Y0 + PW_Y1) * 0.5, Z_FRONT - 0.03), (1.76, PW_Y1 - PW_Y0 - 0.04, 0.04), m["glass"])
    for bx in (1.50, 1.78, 2.06, 2.34, 2.62, 2.90):
        b.box((bx, (PW_Y0 + PW_Y1) * 0.5, Z_FRONT + 0.08), (0.034, PW_Y1 - PW_Y0, 0.034), m["iron"])
    b.box((PW_CX, PW_Y0 + 0.45, Z_FRONT + 0.08), (1.80, 0.036, 0.036), m["iron"])
    b.box((PW_CX, PW_Y0 + 0.90, Z_FRONT + 0.08), (1.80, 0.036, 0.036), m["iron"])

    # Rear wall (-Z at z = Z_BACK): open rear door at x = -1.70 (1.30 x 2.25 m) + two glazed windows.
    R_DOOR_W, R_DOOR_H = 1.30, 2.25
    rear_segs = [
        (-HX, DOOR_X - R_DOOR_W * 0.5, FLOOR_Y, WALL_TOP),
        (DOOR_X - R_DOOR_W * 0.5, DOOR_X + R_DOOR_W * 0.5, FLOOR_Y + R_DOOR_H, WALL_TOP),
        (DOOR_X + R_DOOR_W * 0.5, HX, FLOOR_Y, WALL_TOP),
    ]
    for x0, x1, y0, y1 in rear_segs:
        b.box(((x0 + x1) * 0.5, (y0 + y1) * 0.5, Z_BACK), (x1 - x0, y1 - y0, WT), m["wall"])
        b.hit(((x0 + x1) * 0.5, (y0 + y1) * 0.5, Z_BACK), (x1 - x0, y1 - y0, WT))
    for sx in (-1.0, 1.0):
        b.box((DOOR_X + sx * (R_DOOR_W * 0.5 + 0.05), FLOOR_Y + R_DOOR_H * 0.5, Z_BACK), (0.10, R_DOOR_H, WT + 0.06), m["trim"])
    b.box((DOOR_X, FLOOR_Y + R_DOOR_H + 0.06, Z_BACK), (R_DOOR_W + 0.24, 0.12, WT + 0.06), m["trim"])
    for wx in (1.20, 3.30):
        b.box((wx, 2.20, Z_BACK), (1.24, 1.34, WT + 0.04), m["trim"])
        b.box((wx, 2.20, Z_BACK), (1.06, 1.16, WT + 0.07), m["glass"])

    # Side walls (-X and +X) with forest-green corner boards & framed windows.
    for sx in (-1.0, 1.0):
        b.box((sx * (HX - WT * 0.5), Y_WALL, (Z_BACK + Z_FRONT) * 0.5), (WT, H_WALL, Z_FRONT - Z_BACK), m["wall"])
        b.hit((sx * (HX - WT * 0.5), Y_WALL, (Z_BACK + Z_FRONT) * 0.5), (WT, H_WALL, Z_FRONT - Z_BACK))
        for cz in (Z_BACK, Z_FRONT):
            b.box((sx * HX, Y_WALL, cz), (0.14, H_WALL + 0.04, 0.14), m["trim"])
        # Side windows (1 on west wall, 1 on east wall clear of chimney).
        for wz in (-1.40, 0.80):
            if sx > 0 and wz < 0:
                continue  # reserve east-north wall for brick chimney stack
            b.box((sx * (HX - WT * 0.5), 2.20, wz), (WT + 0.04, 1.34, 1.24), m["trim"])
            b.box((sx * (HX - WT * 0.5), 2.20, wz), (WT + 0.07, 1.16, 1.06), m["glass"])

    # Vertical batten relief along rear and side cream walls.
    for bx in (-4.4, -3.5, 0.0, 2.2, 4.4):
        b.box((bx, Y_WALL, Z_BACK - WT * 0.5 - 0.015), (0.05, H_WALL - 0.10, 0.034), m["batten"])

    # --- 4. Shaded Front Veranda Posts, Spindle Railings, Porch Lamp & Blank Sign Boards ---
    POST_XS = (-5.00, -3.05, -0.35, 2.35, 5.00)
    for px in POST_XS:
        b.box((px, FLOOR_Y + 1.50, Z_PORCH - 0.08), (0.16, 3.00, 0.16), m["trim"])
    # Continuous forest-green veranda eave header beam.
    b.box((0.0, FLOOR_Y + 3.04, Z_PORCH - 0.08), (HX * 2.0 + 0.12, 0.22, 0.20), m["trim"])
    # Porch railings between posts (leaving the x = -3.05..-0.35 front stair opening & west ramp entry clear!).
    rail_spans = [(-4.92, -3.12), (-0.28, 2.28), (2.42, 4.92)]
    for x0, x1 in rail_spans:
        xc = (x0 + x1) * 0.5
        rl = x1 - x0
        b.box((xc, FLOOR_Y + 0.92, Z_PORCH - 0.08), (rl, 0.07, 0.08), m["trim"])
        b.box((xc, FLOOR_Y + 0.16, Z_PORCH - 0.08), (rl, 0.06, 0.06), m["trim"])
        n_bal = max(3, int(rl / 0.42))
        for k in range(1, n_bal):
            bx = x0 + rl * (k / n_bal)
            b.box((bx, FLOOR_Y + 0.54, Z_PORCH - 0.08), (0.04, 0.72, 0.04), m["trim"])
    # East veranda end railing (z = +2.68 .. +4.92 m).
    b.box((5.00, FLOOR_Y + 0.92, 3.80), (0.08, 0.07, 2.24), m["trim"])
    b.box((5.00, FLOOR_Y + 0.16, 3.80), (0.06, 0.06, 2.24), m["trim"])
    for bz in (3.10, 3.55, 4.00, 4.45):
        b.box((5.00, FLOOR_Y + 0.54, bz), (0.04, 0.72, 0.04), m["trim"])

    # Warm porch ceiling lantern outside front doorway & blank framed veranda sign boards (`sign_panel`).
    b.box((DOOR_X, FLOOR_Y + 2.86, Z_PORCH - 0.90), (0.28, 0.16, 0.28), m["lamp"])
    # Blank header sign mounted cleanly on the front veranda eave beam (4.40 x 0.54 m).
    b.box((0.0, FLOOR_Y + 3.30, Z_PORCH + 0.36), (4.56, 0.66, 0.06), m["trim"])
    b.box((0.0, FLOOR_Y + 3.30, Z_PORCH + 0.385), (4.40, 0.54, 0.04), m["sign_panel"])
    # Blank wall-mounted camp trail/rates notice board on +Z wall left of front door (x = -3.80).
    b.box((-3.80, 2.10, Z_FRONT + 0.13), (1.32, 0.98, 0.05), m["trim"])
    b.box((-3.80, 2.10, Z_FRONT + 0.15), (1.20, 0.86, 0.04), m["sign_panel"])

    # --- 5. Sweeping Verdigris Standing-Seam Tin Roof, Gable Ends & Brick Stove Chimney ---
    Z_RIDGE = -0.35
    add_gable_roof_x(b, -HX - 0.45, HX + 0.45, Z_BACK - 0.55, Z_RIDGE, Z_PORCH + 0.45,
                     WALL_TOP - 0.18, RIDGE_Y, FLOOR_Y + 3.06, 0.16, m["roof"])
    b.box((0.0, RIDGE_Y + 0.18, Z_RIDGE), (HX * 2.0 + 0.96, 0.14, 0.24), m["trim"])
    # Airtight cream gable walls on both -X and +X ends meeting the sweeping veranda slope seamlessly.
    y_roof_at_front = RIDGE_Y + (FLOOR_Y + 3.06 - RIDGE_Y) * ((Z_FRONT - Z_RIDGE) / (Z_PORCH + 0.45 - Z_RIDGE))
    for sx in (-1.0, 1.0):
        add_gable_end_x(b, sx * (HX - WT * 0.5), Z_BACK, Z_RIDGE, Z_FRONT, WALL_TOP, RIDGE_Y, y_roof_at_front, WT, m["wall"])
        # Seal front upper wall strip between WALL_TOP and y_roof_at_front under the veranda roof.
    b.box((0.0, (WALL_TOP + y_roof_at_front) * 0.5, Z_FRONT), (HX * 2.0, y_roof_at_front - WALL_TOP, WT), m["wall"])
    # East exterior brick stove chimney stack rising cleanly past the tin roof to y = 7.45 m.
    b.box((HX + 0.22, 3.72, -1.65), (0.72, 7.45, 0.92), m["brick"])
    b.box((HX + 0.22, 7.48, -1.65), (0.84, 0.12, 1.04), m["stone"])
    b.hit((HX + 0.22, 2.00, -1.65), (0.76, 4.00, 0.96))

    # --- 6. Walkable Interior: Paymaster Cage Counter, Cast-Iron Safe, Ledger Desk & Stove ---
    # L-shaped oak paymaster counter separating west public lobby from east teller cage (clear walk lane x = -3.0..0.0).
    b.box((0.55, FLOOR_Y + 0.52, 0.10), (0.64, 1.04, 3.80), m["oak"])
    b.box((2.65, FLOOR_Y + 0.52, -1.55), (3.80, 1.04, 0.64), m["oak"])
    b.hit((0.55, FLOOR_Y + 0.52, 0.10), (0.64, 1.04, 3.80))
    # Bronze-barred teller security grille above counter (y = 1.54 .. 2.74 m).
    b.box((0.55, FLOOR_Y + 2.22, 0.10), (0.08, 0.08, 3.80), m["oak"])
    for gz in (-1.50, -0.95, -0.40, 0.15, 0.70, 1.25, 1.80):
        b.box((0.55, FLOOR_Y + 1.63, gz), (0.036, 1.16, 0.036), m["brass"])
    # Heavy dark cast-iron floor safe in back-east corner (x = +3.95, z = -2.65).
    b.box((3.95, FLOOR_Y + 0.76, -2.65), (1.05, 1.52, 0.92), m["iron"])
    b.box((3.95, FLOOR_Y + 0.88, -2.18), (0.26, 0.26, 0.06), m["brass"])
    # Oak timekeeper's ledger desk (x = +2.60, z = -0.35) & waiting bench on west lobby wall.
    b.box((2.60, FLOOR_Y + 0.40, -0.35), (1.50, 0.80, 0.76), m["oak"])
    b.box((-4.50, FLOOR_Y + 0.24, -0.40), (0.54, 0.48, 2.40), m["oak"])
    # Cast-iron potbelly stove & flue pipe on east wall beside brick chimney.
    b.box((4.35, FLOOR_Y + 0.58, -1.65), (0.68, 1.16, 0.68), m["iron"])
    b.box((4.60, FLOOR_Y + 2.00, -1.65), (0.18, 1.80, 0.18), m["iron"])
    # Hanging interior shade lamps.
    for lx in (-1.70, 2.30):
        b.box((lx, WALL_TOP - 0.35, -0.30), (0.05, 0.70, 0.05), m["iron"])
        b.box((lx, WALL_TOP - 0.75, -0.30), (0.42, 0.16, 0.42), m["lamp"])

    notes = (
        "Standing List Round 18 (2/4): 1909 Damhead Works Board Camp Pay Office (`damhead_pay_office`, "
        "12.60 x 10.20 x 7.54 m, +Z veranda front, 2 parts `damhead_pay_office` + `solid-colonly`, "
        "role `sign_panel`). Weathered cream board-and-batten timber bungalow on fieldstone piers with "
        "sweeping verdigris tin roof, east brick stove chimney, 3-step front/rear stairs, west 1:12 "
        "timber access ramp, wrought-iron barred outdoor paymaster window, walk-through doors into "
        "pine-floored office with bronze-grilled teller counter & cast-iron safe, and blank sign boards."
    )
    record = oc.export("damhead_pay_office", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    oc.preview("damhead_pay_office", record["size_m"],
               shots=(("front", 32, 16), ("back", 212, 16)),
               middle=bl((0.0, 2.80, 0.50)))


if __name__ == "__main__":
    build()
