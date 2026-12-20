"""Standing List Round 24 (2/4, Damhead): European-Style Timber Market Chalets (`damhead_market_chalets`).

Design sheet: `staging/gemini/design_damhead_market_chalets.md`.
Canonical lore (`docs/towns/damhead.md:48, 76`): Carmel Christkindlmarkt-inspired European
timber chalet market courtyard — three honey-cedar alpine huts with steep crimson gable roofs,
evergreen garland swags, propped-open wooden serving hatches, brass cider urns & artisan wares,
arranged in a U-court around a 6.45 m tiered wooden market lantern pyramid tower, four oak
high-top standing tables, crisscrossed warm festoon string lights, limestone evergreen planters,
and blank vendor chalet `sign_panel`s.

Key dimensions:
  - Overall: ~16.40 m wide (x = -8.20..+8.20 m) x 11.20 m deep (z = -5.60..+5.60 m)
    x 6.50 m tall to central wooden market pyramid wind-vane spire.
  - Three chalets: north chalet (5.40 x 2.90 m, ridge 4.45 m) + west & east flanking chalets
    (2.90 x 5.40 m each, ridge 4.45 m), open rear vendor doors & propped-open serving counters.
  - Two parts: `damhead_market_chalets` + `solid-colonly`.

Run with:  python3 art/build.py damhead_market_chalets
Check:     python3 tools/model_holes.py damhead_market_chalets
Writes mods/base/models/damhead_market_chalets.glb and art/data/damhead_market_chalets.json.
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
    "cedar": "#a67547",          # warm honey-cedar alpine chalet board siding & oak counters
    "timber_dark": "#563b24",    # dark half-timber corner posts, beams & high-top table pedestals
    "roof_crimson": "#8b2a25",   # festive deep crimson-red Bavarian pitched chalet roofs
    "roof_rib": "#681d19",       # roof batten ribs & ridge caps
    "trim_cream": "#f2ece0",     # crisp alpine gable bargeboards & shutter trim
    "garland_green": "#2b5734",  # lush evergreen pine-bough swags & entry planter shrubs
    "limestone": "#d6cfc0",      # dressed Indiana-limestone entry planters & plaza border
    "paver": "#dcd6c9",          # flush travertine municipal courtyard pavers
    "brass": "#cfa242",          # gleaming copper/brass cider urns & pyramid trim rings
    "craft_blue": "#2f5f82",     # ceramic artisan mugs & decorative market wares
    "craft_gold": "#e2b246",     # gingerbread / brass craft accents on shelves
    "iron": "#2b2f34",           # festoon light cables & shutter support struts
    "lamp": "#fceeae",           # warm glowing pyramid lantern panes & festoon string bulbs
    "sign_panel": "#f5f0e3",     # blank wooden vendor chalet fascia signboards
}

HW = 8.20                        # 16.40 m courtyard width
HD = 5.60                        # 11.20 m courtyard depth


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


def add_roof_slope_z(b, z0, z1, x_a, y_a, x_b, y_b, thick, mat):
    """Sloped roof slab spanning X from (x_a, y_a) to (x_b, y_b), extruded along Z."""
    dx, dy = x_b - x_a, y_b - y_a
    L = math.hypot(dx, dy)
    nx, ny = -dy / L * thick, dx / L * thick
    if ny < 0:
        nx, ny = -nx, -ny
    pts = [(x_a, y_a), (x_b, y_b), (x_b + nx, y_b + ny), (x_a + nx, y_a + ny)]
    add_prism_xy_z(b, pts, z0, z1, mat)


def add_chalet_z(b, cx, cz, width_x, depth_z, m):
    """North Bavarian-style market chalet facing +Z with propped hatch, garland, cider urns & blank sign."""
    x0, x1 = cx - width_x * 0.5, cx + width_x * 0.5
    z0, z1 = cz - depth_z * 0.5, cz + depth_z * 0.5
    wt = 0.16
    y_eave, y_ridge = 2.65, 4.35

    # Floor & solid side walls (-X, +X) + airtight timber gable triangles
    b.box((cx, 0.08, cz), (width_x, 0.10, depth_z), m["timber_dark"])
    for wx in (x0 + wt * 0.5, x1 - wt * 0.5):
        b.box((wx, y_eave * 0.5, cz), (wt, y_eave, depth_z), m["cedar"])
        g_pts = [(z0, y_eave), (z1, y_eave), (cz, y_ridge)]
        add_prism_yz_x(b, g_pts, wx - wt * 0.5, wx + wt * 0.5, m["cedar"])
    # Rear (-Z) wall with open 0.96 x 2.04 m vendor doorway centered at cx
    b.box(((x0 + (cx - 0.48)) * 0.5, y_eave * 0.5, z0 + wt * 0.5), ((cx - 0.48) - x0, y_eave, wt), m["cedar"])
    b.box((((cx + 0.48) + x1) * 0.5, y_eave * 0.5, z0 + wt * 0.5), (x1 - (cx + 0.48), y_eave, wt), m["cedar"])
    b.box((cx, 2.04 + (y_eave - 2.04) * 0.5, z0 + wt * 0.5), (1.00, y_eave - 2.04, wt), m["cedar"])
    # Front (+Z) wall with wide 3.60 m open serving hatch (y = 0.96..2.12 m)
    b.box((cx, 0.50, z1 - wt * 0.5), (width_x, 0.96, wt), m["cedar"])
    b.box((cx, 2.38, z1 - wt * 0.5), (width_x, 0.54, wt), m["cedar"])
    for sx in (-1.0, 1.0):
        px = cx + sx * (width_x * 0.5 - 0.45)
        b.box((px, 1.54, z1 - wt * 0.5), (0.90, 1.18, wt), m["cedar"])
    # Dark half-timber corner posts
    for sx in (x0 + 0.08, x1 - 0.08):
        for sz in (z0 + 0.08, z1 - 0.08):
            b.box((sx, y_eave * 0.5, sz), (0.18, y_eave, 0.18), m["timber_dark"])
    # Deep oak serving counter & propped-open crimson-trimmed wooden awning shutter (+Z)
    b.box((cx, 0.98, z1 + 0.08), (3.84, 0.08, 0.46), m["timber_dark"])
    add_roof_slope_x(b, cx - 1.82, cx + 1.82, z1 - 0.02, 2.12, z1 + 0.88, 1.82, 0.06, m["cedar"])
    # Brass mulled-cider urns & glowing warm interior stall lamp
    for ux in (cx - 1.10, cx - 0.45):
        b.box((ux, 1.24, z1 - 0.06), (0.30, 0.44, 0.30), m["brass"])
    for gx in (cx + 0.55, cx + 1.15):
        b.box((gx, 1.14, z1 - 0.04), (0.38, 0.24, 0.32), m["craft_gold"])
    b.box((cx, 2.32, cz), (0.32, 0.18, 0.32), m["lamp"])

    # Steep Bavarian crimson pitched roof with generous eaves + evergreen garland swag + blank signboard (`sign_panel`)
    over_x, over_z = 0.38, 0.46
    slope = (y_ridge - y_eave) / (depth_z * 0.5)
    y_out = y_eave - slope * over_z
    add_roof_slope_x(b, x0 - over_x, x1 + over_x, cz, y_ridge, z1 + over_z, y_out, 0.13, m["roof_crimson"])
    add_roof_slope_x(b, x0 - over_x, x1 + over_x, z0 - over_z, y_out, cz, y_ridge, 0.13, m["roof_crimson"])
    b.box((cx, y_ridge + 0.12, cz), (width_x + over_x * 2.0 + 0.04, 0.10, 0.20), m["roof_rib"])
    # Alpine cream gable bargeboards tucked cleanly under the crimson roof overhang (zero z-fighting!)
    for gx in (x0 - over_x + 0.06, x1 + over_x - 0.06):
        add_roof_slope_x(b, gx - 0.04, gx + 0.04, cz, y_ridge - 0.13, z1 + over_z - 0.04, y_out - 0.13, 0.11, m["trim_cream"])
        add_roof_slope_x(b, gx - 0.04, gx + 0.04, z0 - over_z + 0.04, y_out - 0.13, cz, y_ridge - 0.13, 0.11, m["trim_cream"])
    # Lush evergreen garland swag with warm fairy globes along front eave lip
    b.box((cx, y_out - 0.08, z1 + over_z - 0.02), (width_x + 0.40, 0.22, 0.22), m["garland_green"])
    for lx in (-2.0, -1.0, 0.0, 1.0, 2.0):
        b.box((cx + lx, y_out - 0.12, z1 + over_z + 0.11), (0.12, 0.12, 0.12), m["lamp"])
    # Blank outer-eave chalet vendor signboard (`sign_panel`, 3.20 x 0.48 m) mounted cleanly above eave edge!
    b.box((cx, y_out + 0.34, z1 + over_z + 0.05), (3.38, 0.62, 0.08), m["roof_crimson"])
    b.box((cx, y_out + 0.34, z1 + over_z + 0.095), (3.20, 0.48, 0.04), m["sign_panel"])
    b.hit((cx, 1.40, cz), (width_x, 2.80, depth_z))


def add_chalet_x(b, cx, cz, depth_x, width_z, face_nx, m):
    """East or West Bavarian craft chalet facing inward (+X or -X) toward the central courtyard."""
    x0, x1 = cx - depth_x * 0.5, cx + depth_x * 0.5
    z0, z1 = cz - width_z * 0.5, cz + width_z * 0.5
    wt = 0.16
    y_eave, y_ridge = 2.65, 4.35
    x_front = x1 if face_nx > 0 else x0
    x_back = x0 if face_nx > 0 else x1

    b.box((cx, 0.08, cz), (depth_x, 0.10, width_z), m["timber_dark"])
    # Solid end walls (-Z, +Z) + airtight gable triangles
    for wz in (z0 + wt * 0.5, z1 - wt * 0.5):
        b.box((cx, y_eave * 0.5, wz), (depth_x, y_eave, wt), m["cedar"])
        g_pts = [(x0, y_eave), (x1, y_eave), (cx, y_ridge)]
        add_prism_xy_z(b, g_pts, wz - wt * 0.5, wz + wt * 0.5, m["cedar"])
    # Back outer wall with open 0.96 x 2.04 m vendor doorway centered at cz
    bx = x_back + face_nx * (wt * 0.5)
    b.box((bx, y_eave * 0.5, (z0 + (cz - 0.48)) * 0.5), (wt, y_eave, (cz - 0.48) - z0), m["cedar"])
    b.box((bx, y_eave * 0.5, ((cz + 0.48) + z1) * 0.5), (wt, y_eave, z1 - (cz + 0.48)), m["cedar"])
    b.box((bx, 2.04 + (y_eave - 2.04) * 0.5, cz), (wt, y_eave - 2.04, 1.00), m["cedar"])
    # Front courtyard-facing wall with 3.50 m open serving hatch
    fx = x_front - face_nx * (wt * 0.5)
    b.box((fx, 0.50, cz), (wt, 0.96, width_z), m["cedar"])
    b.box((fx, 2.38, cz), (wt, 0.54, width_z), m["cedar"])
    for sz in (-1.0, 1.0):
        pz = cz + sz * (width_z * 0.5 - 0.45)
        b.box((fx, 1.54, pz), (wt, 1.18, 0.90), m["cedar"])
    # Half-timber corner posts
    for sx in (x0 + 0.08, x1 - 0.08):
        for sz in (z0 + 0.08, z1 - 0.08):
            b.box((sx, y_eave * 0.5, sz), (0.18, y_eave, 0.18), m["timber_dark"])
    # Deep oak serving counter & propped-open wooden awning shutter facing courtyard
    b.box((x_front + face_nx * 0.08, 0.98, cz), (0.46, 0.08, 3.74), m["timber_dark"])
    x_s0 = x_front - face_nx * 0.02
    x_s1 = x_front + face_nx * 0.86
    if face_nx > 0:
        add_roof_slope_z(b, cz - 1.76, cz + 1.76, x_s0, 2.12, x_s1, 1.82, 0.06, m["cedar"])
    else:
        add_roof_slope_z(b, cz - 1.76, cz + 1.76, x_s1, 1.82, x_s0, 2.12, 0.06, m["cedar"])
    # Colorful artisan ceramics & brass craft goods on counter + interior warm lamp
    for uz, mat_c in ((cz - 1.05, m["craft_blue"]), (cz - 0.30, m["craft_gold"]), (cz + 0.55, m["craft_blue"]), (cz + 1.15, m["brass"])):
        b.box((x_front - face_nx * 0.04, 1.16, uz), (0.28, 0.28, 0.34), mat_c)
    b.box((cx, 2.32, cz), (0.32, 0.18, 0.32), m["lamp"])

    # Steep crimson roof sloping toward courtyard & outer edge
    over_x, over_z = 0.46, 0.38
    slope = (y_ridge - y_eave) / (depth_x * 0.5)
    y_out = y_eave - slope * over_x
    add_roof_slope_z(b, z0 - over_z, z1 + over_z, x0 - over_x, y_out, cx, y_ridge, 0.13, m["roof_crimson"])
    add_roof_slope_z(b, z0 - over_z, z1 + over_z, cx, y_ridge, x1 + over_x, y_out, 0.13, m["roof_crimson"])
    b.box((cx, y_ridge + 0.12, cz), (0.20, 0.10, width_z + over_z * 2.0 + 0.04), m["roof_rib"])
    # Alpine cream gable bargeboards tucked cleanly under the crimson roof overhang (zero z-fighting!)
    for gz in (z0 - over_z + 0.06, z1 + over_z - 0.06):
        add_roof_slope_z(b, gz - 0.04, gz + 0.04, x0 - over_x + 0.04, y_out - 0.13, cx, y_ridge - 0.13, 0.11, m["trim_cream"])
        add_roof_slope_z(b, gz - 0.04, gz + 0.04, cx, y_ridge - 0.13, x1 + over_x - 0.04, y_out - 0.13, 0.11, m["trim_cream"])
    # Evergreen garland swag & glowing globes along courtyard-facing eave lip
    x_lip = x_front + face_nx * over_x
    b.box((x_lip - face_nx * 0.02, y_out - 0.08, cz), (0.22, 0.22, width_z + 0.40), m["garland_green"])
    for lz in (-1.8, -0.9, 0.0, 0.9, 1.8):
        b.box((x_lip + face_nx * 0.11, y_out - 0.12, cz + lz), (0.12, 0.12, 0.12), m["lamp"])
    # Blank outer-eave vendor signboard (`sign_panel`, 2.20 x 0.44 m) facing inward across courtyard!
    b.box((x_lip + face_nx * 0.05, y_out + 0.32, cz), (0.08, 0.56, 2.36), m["roof_crimson"])
    b.box((x_lip + face_nx * 0.095, y_out + 0.32, cz), (0.04, 0.44, 2.20), m["sign_panel"])
    b.hit((cx, 1.40, cz), (depth_x, 2.80, width_z))


def add_hightop(b, cx, cz, m):
    """Sturdy oak European market standing/biergarten high-top table."""
    b.box((cx, 1.04, cz), (0.88, 0.08, 0.88), m["cedar"])
    b.box((cx, 0.52, cz), (0.18, 0.98, 0.18), m["timber_dark"])
    b.box((cx, 0.08, cz), (0.64, 0.08, 0.64), m["timber_dark"])
    b.hit((cx, 0.54, cz), (0.90, 1.08, 0.90))


def build():
    oc.reset()
    m = {}
    for role, col in COLOURS.items():
        if role in ("lamp", "brass"):
            rough = 0.20
        elif role in ("roof_crimson", "roof_rib", "paver", "craft_blue", "craft_gold", "sign_panel"):
            rough = 0.46
        else:
            rough = 0.84
        m[role] = oc.mat(role, col, rough=rough)

    b = Build("damhead_market_chalets", solid_name="solid-colonly")
    b.first = m["cedar"]

    # --- 1. Flush Travertine Municipal Market Courtyard Slab ---
    b.box((0.0, 0.025, 0.0), (HW * 2.0, 0.05, HD * 2.0), m["paver"])
    b.box((0.0, 0.030, HD - 0.16), (HW * 2.0, 0.052, 0.32), m["limestone"])
    b.hit((0.0, 0.025, 0.0), (HW * 2.0, 0.05, HD * 2.0))

    # --- 2. Three Bavarian-Style Timber Market Chalets Forming a Welcoming U-Court ---
    # North Central Glühwein / Bakery Chalet (facing +Z)
    add_chalet_z(b, 0.0, -3.55, 5.40, 2.90, m)
    # West Artisan Craft Chalet (facing +X inward)
    add_chalet_x(b, -6.15, 0.70, 2.90, 5.20, 1.0, m)
    # East Artisan Craft Chalet (facing -X inward)
    add_chalet_x(b, 6.15, 0.70, 2.90, 5.20, -1.0, m)

    # --- 3. Centerpiece Carmel-Style Tiered Wooden Market Lantern Pyramid Spire (x = 0, z = +1.35 m, h = 6.45 m) ---
    PY_Z = 1.35
    # Limestone & evergreen planter octagon/square plinth base (y = 0.05..0.90 m)
    b.box((0.0, 0.48, PY_Z), (2.20, 0.86, 2.20), m["limestone"])
    b.box((0.0, 0.94, PY_Z), (2.32, 0.10, 2.32), m["timber_dark"])
    b.box((0.0, 1.12, PY_Z), (2.06, 0.34, 2.06), m["garland_green"])
    # Three stepped dark-timber & glowing warm lantern tiers rising to y = 5.45 m!
    TIERS = [
        (1.28, 2.68, 1.48),
        (2.68, 3.98, 1.16),
        (3.98, 5.18, 0.86),
    ]
    for y0, y1, w in TIERS:
        ym = (y0 + y1) * 0.5
        th = y1 - y0
        # Glowing lantern core + 4 dark-timber corner posts + brass gallery cornice
        b.box((0.0, ym, PY_Z), (w - 0.16, th - 0.14, w - 0.16), m["lamp"])
        for sx in (-1.0, 1.0):
            for sz in (-1.0, 1.0):
                b.box((sx * (w * 0.5 - 0.06), ym, PY_Z + sz * (w * 0.5 - 0.06)), (0.14, th, 0.14), m["timber_dark"])
        b.box((0.0, y1, PY_Z), (w + 0.28, 0.12, w + 0.28), m["roof_crimson"])
        b.box((0.0, y1 + 0.07, PY_Z), (w + 0.34, 0.05, w + 0.34), m["brass"])
    # Steeple spire cap & iconic German wooden pyramid propeller vanes at top (y = 5.24..6.45 m)!
    y_b, y_t = 5.24, 6.24
    c_base = [(-0.56, -0.56), (0.56, -0.56), (0.56, 0.56), (-0.56, 0.56)]
    rb = [b.seen._v(*bl((dx, y_b, PY_Z + dz))) for dx, dz in c_base]
    vt = b.seen._v(*bl((0.0, y_t, PY_Z)))
    slot_cr = b.seen._slot(m["roof_crimson"])
    b.seen.bm.faces.new(list(reversed(rb))).material_index = slot_cr
    for i in range(4):
        j = (i + 1) % 4
        b.seen.bm.faces.new([rb[i], rb[j], vt]).material_index = slot_cr
    # Crowning wooden wind-vane paddle cross atop the pyramid spire (y = 6.32 m)
    b.box((0.0, 6.30, PY_Z), (0.10, 0.36, 0.10), m["brass"])
    b.box((0.0, 6.36, PY_Z), (2.20, 0.06, 0.24), m["cedar"])
    b.box((0.0, 6.36, PY_Z), (0.24, 0.06, 2.20), m["cedar"])
    b.hit((0.0, 1.60, PY_Z), (2.28, 3.20, 2.28))

    # --- 4. Four Oak High-Top Standing Tables, Entry Planters & Crisscross Festoon Lights ---
    for tx, tz in ((-2.45, -0.35), (2.45, -0.35), (-2.45, 3.25), (2.45, 3.25)):
        add_hightop(b, tx, tz, m)

    # Manicured Indiana-limestone evergreen entry planters framing the wide +Z courtyard opening
    for px in (-6.15, 6.15):
        b.box((px, 0.36, 4.75), (2.40, 0.68, 0.88), m["limestone"])
        b.box((px, 0.92, 4.75), (2.16, 0.54, 0.68), m["garland_green"])
        b.hit((px, 0.58, 4.75), (2.44, 1.16, 0.92))

    # Warm overhead festoon market string bulbs anchored solidly at y = 2.95 m between chalets & central pyramid!
    b.box((0.0, 2.95, 1.35), (10.20, 0.04, 0.04), m["iron"])  # x = -5.10..+5.10 anchored into east/west roofs
    b.box((0.0, 2.95, -0.75), (0.04, 0.04, 4.20), m["iron"])  # z = -2.85..+1.35 anchored into north roof & pyramid
    for lx, lz in ((-3.4, 1.35), (-2.1, 1.35), (2.1, 1.35), (3.4, 1.35), (0.0, -0.15), (0.0, -1.25)):
        b.box((lx, 2.86, lz), (0.16, 0.16, 0.16), m["lamp"])

    # --- 5. Export & Previews ---
    notes = (
        "Standing List Round 24 (2/4): Damhead European-Style Timber Market Chalets "
        "(`damhead_market_chalets`, ~16.40 x 11.20 x 6.50 m, +Z open courtyard front, 2 parts "
        "`damhead_market_chalets` + `solid-colonly`, role `sign_panel`). Carmel Christkindlmarkt-"
        "inspired U-court of three honey-cedar alpine market chalets with steep crimson gable roofs, "
        "cream bargeboards, evergreen garland swags, propped-open wooden serving hatches, brass "
        "cider urns & artisan wares, open rear vendor doors & blank vendor fascia `sign_panel`s; "
        "centered around a 6.50 m tiered glowing wooden market lantern pyramid tower with crowning "
        "paddle vanes, four oak high-top standing tables, overhead festoon string lights & limestone "
        "evergreen entry planters."
    )
    record = oc.export("damhead_market_chalets", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    oc.preview("damhead_market_chalets", record["size_m"],
               shots=(("front", 32, 16), ("back", 212, 16)),
               middle=bl((0.0, 2.70, 0.10)))
    print(f"Built damhead_market_chalets: {record['triangles']} tris, size_m={record['size_m']}")


if __name__ == "__main__":
    build()
