"""Standing List Round 20 (4/4, Oxgate): 1956 Art-Moderne Roller Skating Rink (`oxgate_roller_rink`).

Design sheet: `staging/gemini/design_oxgate_roller_rink.md`.
Canonical lore (`docs/towns/oxgate.md` items 22 & 28; `mods/base/lore/city.md:673-689`):
Postwar Midwest highway-strip streamlined brick-and-terracotta roller skating rink with a
sweeping bowstring-truss barrel-vaulted rink hall, cantilevered teal-and-coral trapezoidal
marquee, 10.2 m Art-Moderne vertical fin pylon, glass-block speed corners, and walkable
checkered terrazzo foyer opening straight onto a varnished honey-maple skating floor.

Key dimensions:
  - Overall: ~22.80 m wide (x = -11.40..+11.40 m) x 30.80 m deep (z = -15.40..+15.40 m)
    x 10.20 m tall to vertical streamlined pylon fin.
  - Headhouse (+Z): 21.60 x 5.80 x 6.80 m tan-buff brick, teal glazed tile bulkhead, cream
    terracotta speedlines, wrap-around aqua glass-block corner windows, cantilevered marquee
    with blank `sign_panel` front & side cheeks, 10.2 m vertical pylon with twin blank blade
    `sign_panel`s, step-free open 2.80 x 2.50 m double lobby portal, skate-rental & snack counters.
  - Barrel-vault rink hall (-Z): 21.60 x 22.40 x 8.80 m crown, 6-segment standing-seam metal
    barrel vault, pilastered brick flanks with high clerestory ribbons, semicircular rear fanlight,
    step-free rear 2.40 x 2.40 m exit, glossy maple skating floor ringed by padded teal-and-coral
    dasher boards (wide +Z/-Z entry gaps), DJ/organ booth, steel bowstring trusses & mirror ball.
  - Two parts: `oxgate_roller_rink` + `solid-colonly`.

Run with:  python3 art/build.py oxgate_roller_rink
Writes mods/base/models/oxgate_roller_rink.glb and art/data/oxgate_roller_rink.json.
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
    "brick_buff": "#c5a782",     # warm 1950s Midwest tan-buff Roman brick
    "terracotta": "#ece5d5",     # cream terracotta coping, speedlines & pilaster caps
    "teal": "#1e6e72",           # mid-century glazed tile base, marquee body & dasher panels
    "coral": "#cf503e",          # retro coral-red accent bands, pylon fin & padded dasher rail
    "chrome": "#bcc4c9",         # brushed aluminum mullions, speed rings, door frames & mirror ball
    "roof_metal": "#899299",     # galvanized standing-seam bowstring barrel-vault roof skin
    "roof_rib": "#6b747b",       # raised longitudinal standing-seam ribs
    "glass_block": "#9ac4c2",    # translucent aqua glass-block corner windows & clerestories
    "glass": "#87aeb8",          # lobby doors & DJ/organ booth viewing window
    "terrazzo_a": "#dcd6c8",     # light cream foyer terrazzo tiles & perimeter spectator apron
    "terrazzo_b": "#3b6b6e",     # dark teal checkerboard foyer accent tiles
    "maple": "#c99252",          # gleaming varnished honey-maple skating rink hardwood floor
    "steel": "#353b42",          # exposed interior steel bowstring roof trusses & door headers
    "wood_dark": "#4e3827",      # skate-rental cubby racks, benches & counter trim
    "lamp": "#faebaf",           # recessed marquee soffit light strips & interior globe pendants
    "sign_panel": "#f4efe2",     # blank marquee fascia, pylon blades, poster cases & menu board
}

# Building envelopes
HW = 10.80                       # half-width -> 21.60 m wide hall & headhouse
Z_REAR = -15.00                  # rear wall of rink hall
Z_PART = 7.40                    # dividing wall between rink hall (-Z) and foyer (+Z)
Z_FRONT = 13.20                  # front facade of headhouse
WT = 0.32                        # exterior wall thickness

H_WALL = 5.20                    # rink hall side wall eave height (barrel vault spring line)
H_CROWN = 8.80                   # barrel vault crown height (+3.60 m rise)
H_HEAD = 6.20                    # headhouse main parapet height
H_TOWER = 6.80                   # raised central headhouse parapet

# 7 arch stations across x = -10.80..+10.80 (6 crisp bowstring segments)
ARCH_XS = (-10.80, -7.80, -4.10, 0.00, 4.10, 7.80, 10.80)


def arch_y(x):
    """Smooth parabolic bowstring barrel-vault profile from y=H_WALL at +-HW to y=H_CROWN at 0."""
    u = x / HW
    return H_WALL + (H_CROWN - H_WALL) * (1.0 - u * u)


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


def add_barrel_segment(b, x0, y0, x1, y1, z0, z1, thick, mat):
    """Single roof panel segment of the bowstring barrel vault, thickened outward."""
    dx = x1 - x0
    dy = y1 - y0
    L = math.hypot(dx, dy)
    nx = -dy / L * thick
    ny = dx / L * thick
    pts = [(x0, y0), (x1, y1), (x1 + nx, y1 + ny), (x0 + nx, y0 + ny)]
    add_prism_xy_z(b, pts, z0, z1, mat)


def build():
    oc.reset()
    m = {}
    for role, col in COLOURS.items():
        if role in ("glass", "glass_block", "lamp", "maple", "chrome"):
            rough = 0.22
        elif role in ("teal", "coral", "roof_metal", "roof_rib", "sign_panel", "terrazzo_a", "terrazzo_b"):
            rough = 0.42
        else:
            rough = 0.84
        m[role] = oc.mat(role, col, rough=rough)

    b = Build("oxgate_roller_rink", solid_name="solid-colonly")
    b.first = m["brick_buff"]

    # --- 1. Ground Floor Slab, Entry Aprons, Checkered Terrazzo Foyer & Maple Skating Floor ---
    # Base floor slab (y = 0.00..0.04 m) spanning full building + front/rear step-free aprons
    b.box((0.0, 0.02, -0.80), (HW * 2.0 + 0.30, 0.04, (Z_FRONT - Z_REAR) + 0.30), m["terrazzo_a"])
    b.box((0.0, 0.02, Z_FRONT + 1.10), (11.60, 0.04, 2.20), m["terrazzo_a"])
    b.box((0.0, 0.02, Z_REAR - 0.70), (3.80, 0.04, 1.40), m["terrazzo_a"])
    b.hit((0.0, 0.02, -0.80), (HW * 2.0 + 0.40, 0.04, (Z_FRONT - Z_REAR) + 3.00))

    # Checkered teal accent tiles in the foyer (z = +7.70..+12.90 m, 3.2 cm solid sunk flush to y = 0.046 m)
    for ix in range(-4, 5):
        for iz in range(3):
            if (ix + iz) % 2 == 0:
                b.box((ix * 1.60, 0.030, 8.40 + iz * 1.70), (1.30, 0.032, 1.40), m["terrazzo_b"])

    # Glossy varnished honey-maple skating rink floor (x = -8.40..+8.40 m, z = -12.80..+5.40 m)
    RINK_X = 8.40
    RINK_Z0, RINK_Z1 = -12.80, 5.40
    RINK_ZC = (RINK_Z0 + RINK_Z1) * 0.5
    b.box((0.0, 0.032, RINK_ZC), (RINK_X * 2.0, 0.036, RINK_Z1 - RINK_Z0), m["maple"])
    # Painted teal-and-coral mid-century racetrack pinstripe oval accent on the maple floor
    b.box((0.0, 0.035, RINK_Z0 + 1.40), (12.40, 0.034, 0.24), m["teal"])
    b.box((0.0, 0.035, RINK_Z1 - 1.40), (12.40, 0.034, 0.24), m["teal"])
    b.box((-6.20, 0.035, RINK_ZC), (0.24, 0.034, (RINK_Z1 - RINK_Z0) - 2.60), m["teal"])
    b.box((6.20, 0.035, RINK_ZC), (0.24, 0.034, (RINK_Z1 - RINK_Z0) - 2.60), m["teal"])
    b.box((0.0, 0.035, RINK_ZC), (3.40, 0.034, 3.40), m["coral"])
    b.box((0.0, 0.036, RINK_ZC), (2.70, 0.034, 2.70), m["maple"])

    # --- 2. Streamlined Art-Moderne Headhouse (+Z, z = +7.40..+13.20 m) ---
    # Headhouse side walls (-X and +X): solid brick rear half + wrap-around glass-block front speed corners
    for sx_sign in (-1.0, 1.0):
        wx = sx_sign * (HW - WT * 0.5)
        # Rear brick portion of headhouse side (z = +7.40..+11.20 m)
        b.box((wx, 0.58, 9.30), (WT, 1.16, 3.80), m["teal"])
        b.box((wx, 3.68, 9.30), (WT, 5.04, 3.80), m["brick_buff"])
        # Wrap-around front corner glass-block window bay (z = +11.20..+13.20 m)
        b.box((wx, 0.58, 12.20), (WT, 1.16, 2.00), m["teal"])
        b.box((wx, 5.25, 12.20), (WT, 1.90, 2.00), m["brick_buff"])
        b.box((wx, 2.73, 12.20), (0.14, 3.14, 1.96), m["glass_block"])
        # Horizontal aluminum speed mullions across corner glass block
        for my in (1.18, 1.95, 2.73, 3.50, 4.28):
            b.box((sx_sign * (HW - 0.04), my, 12.20), (0.10, 0.06, 2.04), m["chrome"])
        # Cream terracotta coping & horizontal speedlines along headhouse flank
        b.box((sx_sign * (HW + 0.04), H_HEAD + 0.08, 10.30), (0.42, 0.18, 5.90), m["terracotta"])
        for sy in (4.55, 5.25, 5.75):
            b.box((sx_sign * (HW + 0.03), sy, 10.30), (0.08, 0.14, 5.84), m["terracotta"])
        b.box((sx_sign * (HW + 0.03), 4.90, 10.30), (0.08, 0.14, 5.84), m["coral"])
        b.hit((wx, H_HEAD * 0.5, 10.30), (WT + 0.08, H_HEAD, 5.80))

    # Front facade (+Z, z = +13.20 m): open 2.80 x 2.50 m center lobby portal, flanking brick/poster bays, corner glass-block
    FZ = Z_FRONT - WT * 0.5
    # Corner glass-block bays (x = -10.80..-8.20 and +8.20..+10.80 m)
    for sx_sign in (-1.0, 1.0):
        cx = sx_sign * 9.50
        b.box((cx, 0.58, FZ), (2.60, 1.16, WT), m["teal"])
        b.box((cx, 5.25, FZ), (2.60, 1.90, WT), m["brick_buff"])
        b.box((cx, 2.73, FZ), (2.56, 3.14, 0.14), m["glass_block"])
        for my in (1.18, 1.95, 2.73, 3.50, 4.28):
            b.box((cx, my, Z_FRONT + 0.03), (2.64, 0.06, 0.10), m["chrome"])
        # Corner aluminum vertical pilaster
        b.box((sx_sign * (HW - 0.04), 2.73, Z_FRONT - 0.04), (0.16, 3.20, 0.16), m["chrome"])
        # Solid brick flank wall between glass-block corner and center doorway (x = 1.40..8.20 m)
        mx = sx_sign * 4.80
        b.box((mx, 0.58, FZ), (6.80, 1.16, WT), m["teal"])
        b.box((mx, 3.68, FZ), (6.80, 5.04, WT), m["brick_buff"])
        # Cream & coral horizontal Art-Moderne speedlines across front parapet
        for sy in (4.55, 5.25, 5.75):
            b.box((sx_sign * 6.10, sy, Z_FRONT + 0.03), (9.40, 0.14, 0.08), m["terracotta"])
        b.box((sx_sign * 6.10, 4.90, Z_FRONT + 0.03), (9.40, 0.14, 0.08), m["coral"])
        # Framed blank coming-attractions poster case (`sign_panel`, 1.10 x 1.60 m) at x = +-4.80 m
        px = sx_sign * 4.80
        b.box((px, 2.05, Z_FRONT + 0.05), (1.26, 1.76, 0.08), m["chrome"])
        b.box((px, 2.05, Z_FRONT + 0.09), (1.10, 1.60, 0.04), m["sign_panel"])
        b.hit((sx_sign * 6.10, H_HEAD * 0.5, FZ), (9.40, H_HEAD, WT + 0.08))

    # Central stepped Art-Moderne entry tower wall above the open 2.80 x 2.50 m doorway (x = -3.80..+3.80 m)
    b.box((0.0, 2.54 + (H_TOWER - 2.54) * 0.5, FZ), (2.84, H_TOWER - 2.54, WT), m["brick_buff"])
    b.box((0.0, H_HEAD + 0.30, FZ), (7.60, 0.60, WT), m["brick_buff"])
    b.box((0.0, H_TOWER + 0.08, FZ), (7.76, 0.18, WT + 0.12), m["terracotta"])
    # Stepped terracotta side coping along outer front parapet (x = +-3.80..+-10.80 m)
    for sx_sign in (-1.0, 1.0):
        b.box((sx_sign * 7.30, H_HEAD + 0.08, FZ), (7.06, 0.18, WT + 0.10), m["terracotta"])
    # Central tower decorative vertical terracotta ribs flanking the pylon fin
    for rx in (-2.40, -1.60, 1.60, 2.40):
        b.box((rx, 5.78, Z_FRONT + 0.05), (0.16, 1.90, 0.10), m["terracotta"])

    # Brushed-aluminum doorway surround & swung-open glass lobby doors (center +Z, x = -1.40..+1.40 m, y = 0..2.54 m)
    b.box((0.0, 2.54, Z_FRONT - 0.06), (3.00, 0.14, 0.24), m["chrome"])
    b.box((0.0, 3.05, FZ), (2.80, 0.90, 0.12), m["glass"])     # transom window above open lobby doors
    b.box((0.0, 3.52, Z_FRONT - 0.06), (3.00, 0.12, 0.22), m["chrome"])
    for sx_sign in (-1.0, 1.0):
        b.box((sx_sign * 1.44, 1.76, Z_FRONT - 0.06), (0.12, 3.52, 0.24), m["chrome"])
        # Swung-open glass door leaf pinned inward into foyer (along Z, clear of 2.80 m walk opening)
        b.box((sx_sign * 1.32, 1.26, Z_FRONT - 0.72), (0.07, 2.44, 1.14), m["chrome"])
        b.box((sx_sign * 1.32, 1.26, Z_FRONT - 0.72), (0.04, 2.12, 0.92), m["glass"])

    # Headhouse flat roof deck (y = 5.95..6.15 m, z = +7.40..+13.20 m)
    b.box((0.0, 6.02, 10.30), (HW * 2.0 - 0.10, 0.20, 5.70), m["roof_metal"])

    # --- 3. Cantilevered Trapezoidal Marquee & 10.2 m Vertical Art-Moderne Fin Pylon ---
    # Sweeping trapezoidal marquee projecting z = +13.20..+15.40 m, y = 3.55..4.85 m
    # Base width 11.80 m (x = -5.90..+5.90), nose width 10.20 m (x = -5.10..+5.10)
    mq_pts_xz = [(-5.90, Z_FRONT), (5.90, Z_FRONT), (5.10, Z_FRONT + 2.20), (-5.10, Z_FRONT + 2.20)]
    r_bot = [b.seen._v(*bl((px, 3.56, pz))) for px, pz in mq_pts_xz]
    r_top = [b.seen._v(*bl((px, 4.86, pz))) for px, pz in mq_pts_xz]
    slot_teal = b.seen._slot(m["teal"])
    b.seen.bm.faces.new(list(reversed(r_bot))).material_index = slot_teal
    b.seen.bm.faces.new(r_top).material_index = slot_teal
    for i in range(4):
        j = (i + 1) % 4
        b.seen.bm.faces.new([r_bot[i], r_bot[j], r_top[j], r_top[i]]).material_index = slot_teal

    # Coral top & bottom speed-trim bands around the marquee nose
    b.box((0.0, 4.82, Z_FRONT + 2.22), (10.24, 0.14, 0.08), m["coral"])
    b.box((0.0, 3.60, Z_FRONT + 2.22), (10.24, 0.14, 0.08), m["coral"])
    # Prominent blank marquee front signboard (`sign_panel`, 9.60 x 0.86 m) proud on +Z nose
    b.box((0.0, 4.21, Z_FRONT + 2.23), (9.60, 0.86, 0.06), m["sign_panel"])

    # Angled side-cheek blank sign_panels on -X and +X marquee flanks (2.00 x 0.86 m)
    for sx_sign in (-1.0, 1.0):
        # Cheek runs from (sx_sign*5.90, Z_FRONT) to (sx_sign*5.10, Z_FRONT+2.20)
        x_a, z_a = sx_sign * 5.84, Z_FRONT + 0.16
        x_b, z_b = sx_sign * 5.18, Z_FRONT + 2.02
        # Outward normal in XZ
        dx, dz = x_b - x_a, z_b - z_a
        L = math.hypot(dx, dz)
        nx = (dz / L if sx_sign > 0 else -dz / L) * 0.05
        nz = (-dx / L if sx_sign > 0 else dx / L) * 0.05
        p_xz = [(x_a, z_a), (x_b, z_b), (x_b + nx, z_b + nz), (x_a + nx, z_a + nz)]
        rb = [b.seen._v(*bl((px, 3.78, pz))) for px, pz in p_xz]
        rt = [b.seen._v(*bl((px, 4.64, pz))) for px, pz in p_xz]
        slot_sp = b.seen._slot(m["sign_panel"])
        b.seen.bm.faces.new(list(reversed(rb))).material_index = slot_sp
        b.seen.bm.faces.new(rt).material_index = slot_sp
        for i in range(4):
            j = (i + 1) % 4
            b.seen.bm.faces.new([rb[i], rb[j], rt[j], rt[i]]).material_index = slot_sp

    # Recessed bright soffit light strips under marquee lighting the entry plaza
    for lz in (Z_FRONT + 0.65, Z_FRONT + 1.45):
        b.box((0.0, 3.54, lz), (8.40, 0.05, 0.24), m["lamp"])

    # Streamlined Vertical Fin Pylon (rising through marquee center to y = 10.20 m!)
    b.box((0.0, 7.40, Z_FRONT + 0.72), (0.86, 5.15, 1.56), m["coral"])
    # Stepped streamlined crown fin (y = 9.95..10.20 m) & front chrome nose spine
    b.box((0.0, 10.08, Z_FRONT + 0.56), (0.52, 0.28, 1.18), m["coral"])
    b.box((0.0, 7.52, Z_FRONT + 1.52), (0.20, 5.30, 0.14), m["chrome"])
    # Three wrap-around chrome Art-Moderne speed rings near top of pylon
    for ry in (8.85, 9.25, 9.65):
        b.box((0.0, ry, Z_FRONT + 0.72), (0.98, 0.10, 1.66), m["chrome"])
    # Twin vertical blank blade sign_panels on -X and +X pylon faces (0.86 m deep x 3.50 m tall)
    for sx_sign in (-1.0, 1.0):
        b.box((sx_sign * 0.45, 6.90, Z_FRONT + 0.80), (0.05, 3.50, 0.92), m["sign_panel"])

    # --- 4. Dividing Wall Between Foyer & Rink Hall (z = +7.40 m, 6.00 x 3.40 m Open Center Portal) ---
    for sx_sign in (-1.0, 1.0):
        b.box((sx_sign * 6.90, H_WALL * 0.5, Z_PART), (7.80, H_WALL, WT), m["brick_buff"])
        b.hit((sx_sign * 6.90, H_WALL * 0.5, Z_PART), (7.80, H_WALL, WT + 0.06))
    # Header wall above the 6.00 x 3.40 m central rink portal
    b.box((0.0, 3.40 + (H_WALL - 3.40) * 0.5, Z_PART), (6.04, H_WALL - 3.40, WT), m["brick_buff"])
    b.box((0.0, 3.44, Z_PART), (6.12, 0.14, WT + 0.08), m["teal"])

    # --- 5. Bowstring-Truss Barrel-Vaulted Rink Hall Walls (z = -15.00..+7.40 m) ---
    # East & West brick side walls (y = 0.00..5.20 m) with 6 rhythmic pilasters & high clerestory ribbons
    PIL_ZS = (-14.84, -10.40, -5.96, -1.52, 2.92, 7.24)
    for sx_sign in (-1.0, 1.0):
        wx = sx_sign * (HW - WT * 0.5)
        # Solid lower brick wall (y = 0.00..3.60 m) + upper cornice beam (y = 4.76..5.20 m)
        b.box((wx, 1.80, (Z_REAR + Z_PART) * 0.5), (WT, 3.60, Z_PART - Z_REAR), m["brick_buff"])
        b.box((wx, 4.98, (Z_REAR + Z_PART) * 0.5), (WT, 0.44, Z_PART - Z_REAR), m["brick_buff"])
        # Continuous teal plinth band along base & cream terracotta sill/eave trim
        b.box((sx_sign * (HW + 0.02), 0.36, (Z_REAR + Z_PART) * 0.5), (0.06, 0.72, Z_PART - Z_REAR), m["teal"])
        b.box((sx_sign * (HW + 0.04), 3.60, (Z_REAR + Z_PART) * 0.5), (0.10, 0.10, Z_PART - Z_REAR), m["terracotta"])
        b.box((sx_sign * (HW + 0.05), H_WALL - 0.08, (Z_REAR + Z_PART) * 0.5), (0.14, 0.16, Z_PART - Z_REAR), m["terracotta"])
        # Five bay clerestory glass-block ribbon windows (y = 3.65..4.75 m) between pilasters
        for i in range(len(PIL_ZS) - 1):
            z_a = PIL_ZS[i] + 0.34
            z_b = PIL_ZS[i + 1] - 0.34
            zc = (z_a + z_b) * 0.5
            zw = z_b - z_a
            b.box((wx, 4.20, zc), (0.14, 1.12, zw), m["glass_block"])
            # Horizontal & vertical aluminum mullions
            b.box((sx_sign * (HW - 0.04), 4.20, zc), (0.10, 0.05, zw), m["chrome"])
            for mz in (z_a + zw * 0.33, z_a + zw * 0.67):
                b.box((sx_sign * (HW - 0.04), 4.20, mz), (0.10, 1.14, 0.05), m["chrome"])
        # Rhythmic stepped brick pilasters with cream terracotta caps
        for pz in PIL_ZS:
            b.box((sx_sign * (HW + 0.10), H_WALL * 0.5, pz), (0.36, H_WALL, 0.58), m["brick_buff"])
            b.box((sx_sign * (HW + 0.12), H_WALL + 0.06, pz), (0.44, 0.14, 0.68), m["terracotta"])
        b.hit((wx, H_WALL * 0.5, (Z_REAR + Z_PART) * 0.5), (WT + 0.10, H_WALL, Z_PART - Z_REAR))

    # Rear (-Z, z = -15.00 m) brick wall with open 2.40 x 2.40 m exit doorway + arched bowstring gable end
    RZ = Z_REAR + WT * 0.5
    for sx_sign in (-1.0, 1.0):
        b.box((sx_sign * 6.00, H_WALL * 0.5, RZ), (9.60, H_WALL, WT), m["brick_buff"])
        b.hit((sx_sign * 6.00, H_WALL * 0.5, RZ), (9.60, H_WALL, WT + 0.08))
    b.box((0.0, 2.42 + (H_WALL - 2.42) * 0.5, RZ), (2.44, H_WALL - 2.42, WT), m["brick_buff"])
    # Rear exit steel frame, swung-open door leaf & protective metal rain hood
    b.box((0.0, 2.46, Z_REAR), (2.56, 0.12, 0.36), m["steel"])
    for sx_sign in (-1.0, 1.0):
        b.box((sx_sign * 1.24, 1.22, Z_REAR), (0.10, 2.44, 0.36), m["steel"])
    b.box((1.16, 1.20, Z_REAR - 0.62), (0.06, 2.36, 1.14), m["teal"])  # open exit leaf pinned outward
    b.box((0.0, 2.86, Z_REAR - 0.56), (3.10, 0.12, 1.16), m["teal"])   # rear rain canopy
    b.box((0.0, 2.86, Z_REAR - 1.14), (3.12, 0.14, 0.06), m["coral"])

    # Closed arched bowstring gable lunettes at -Z (rear) and +Z (meeting headhouse roof)
    arch_poly = [(x, arch_y(x)) for x in ARCH_XS] + [(HW, H_WALL), (-HW, H_WALL)]
    add_prism_xy_z(b, arch_poly, Z_REAR, Z_REAR + WT, m["brick_buff"])
    add_prism_xy_z(b, arch_poly, Z_PART - WT * 0.5, Z_PART + WT * 0.5, m["brick_buff"])
    # Semicircular rear clerestory fanlight glazing set proud in the -Z arch lunette
    fan_xs = (-5.20, -3.60, -1.80, 0.00, 1.80, 3.60, 5.20)
    fan_pts = [(x, 5.55 + 2.35 * (1.0 - (x / 5.40) ** 2)) for x in fan_xs] + [(5.20, 5.55), (-5.20, 5.55)]
    add_prism_xy_z(b, fan_pts, Z_REAR - 0.04, Z_REAR + WT + 0.04, m["glass_block"])
    b.box((0.0, 5.55, Z_REAR - 0.05), (10.60, 0.10, 0.10), m["terracotta"])
    for fx in (-3.60, -1.80, 0.00, 1.80, 3.60):
        fh = 2.35 * (1.0 - (fx / 5.40) ** 2)
        b.box((fx, 5.55 + fh * 0.5, Z_REAR - 0.05), (0.07, fh, 0.08), m["chrome"])

    # --- 6. Signature 6-Segment Standing-Seam Galvanized Barrel-Vault Roof ---
    Z_ROOF0, Z_ROOF1 = Z_REAR - 0.24, Z_PART + 0.20
    for i in range(len(ARCH_XS) - 1):
        x0, x1 = ARCH_XS[i], ARCH_XS[i + 1]
        y0, y1 = arch_y(x0), arch_y(x1)
        add_barrel_segment(b, x0, y0, x1, y1, Z_ROOF0, Z_ROOF1, 0.18, m["roof_metal"])
        # Raised standing-seam ribs running longitudinally along the barrel vault
        xm = (x0 + x1) * 0.5
        ym = (y0 + y1) * 0.5
        add_barrel_segment(b, xm - 0.04, ym + 0.15, xm + 0.04, ym + 0.15, Z_ROOF0, Z_ROOF1, 0.07, m["roof_rib"])
    # Transverse arched roof seam bands & rear/front arched terracotta/coral trim
    for rz in (Z_REAR - 0.22, -10.40, -5.96, -1.52, 2.92, Z_PART + 0.18):
        col_band = m["terracotta"] if rz in (Z_REAR - 0.22, Z_PART + 0.18) else m["roof_rib"]
        for i in range(len(ARCH_XS) - 1):
            x0, x1 = ARCH_XS[i], ARCH_XS[i + 1]
            add_barrel_segment(b, x0, arch_y(x0) + 0.16, x1, arch_y(x1) + 0.16, rz - 0.06, rz + 0.06, 0.06, col_band)

    # Exposed interior steel bowstring roof trusses & hanging globe lights + center mirror ball
    for tz in (-10.40, -5.96, -1.52, 2.92):
        # Bottom horizontal steel tie chord (y = 5.30 m)
        b.box((0.0, 5.30, tz), (HW * 2.0 - 0.60, 0.18, 0.16), m["steel"])
        # Vertical web struts up to the curved barrel chord
        for sx in (-7.80, -4.10, 0.0, 4.10, 7.80):
            yh = arch_y(sx) - 5.30
            b.box((sx, 5.30 + yh * 0.5, tz), (0.14, yh, 0.14), m["steel"])
        # Twin hanging warm globe lights under each truss
        for lx in (-4.40, 4.40):
            b.box((lx, 4.92, tz), (0.05, 0.56, 0.05), m["chrome"])
            b.box((lx, 4.54, tz), (0.34, 0.34, 0.34), m["lamp"])
    # Central hanging chrome disco/mirror ball over rink center
    b.box((0.0, 7.55, RINK_ZC), (0.06, 2.30, 0.06), m["chrome"])
    b.box((0.0, 6.25, RINK_ZC), (0.64, 0.64, 0.64), m["chrome"])

    # --- 7. Interior Foyer Counters (Skate Rental West + Snack Bar East) ---
    # West Skate-Rental Counter (x = -9.40..-3.80 m, z = +8.80..+10.50 m)
    b.box((-6.60, 0.54, 10.20), (5.40, 1.00, 0.66), m["teal"])
    b.box((-6.60, 1.06, 10.20), (5.52, 0.08, 0.76), m["terracotta"])
    b.box((-9.00, 0.54, 9.20), (0.64, 1.00, 1.80), m["teal"])
    b.hit((-6.60, 0.54, 9.75), (5.50, 1.08, 1.60))
    # Rear skate cubby rack against dividing wall (z = +7.85 m) with colorful skate blocks
    b.box((-6.60, 1.24, 7.86), (5.00, 2.40, 0.52), m["wood_dark"])
    for sy in (0.60, 1.20, 1.80):
        b.box((-6.60, sy, 8.06), (4.80, 0.16, 0.24), m["terracotta"])

    # East Snack-Bar / Concession Counter (x = +3.80..+9.40 m, z = +8.80..+10.50 m)
    b.box((6.60, 0.54, 10.20), (5.40, 1.00, 0.66), m["coral"])
    b.box((6.60, 1.06, 10.20), (5.52, 0.08, 0.76), m["terracotta"])
    b.box((9.00, 0.54, 9.20), (0.64, 1.00, 1.80), m["coral"])
    b.box((5.20, 1.38, 10.20), (0.68, 0.58, 0.48), m["chrome"])  # retro popcorn / soda dispenser
    b.hit((6.60, 0.54, 9.75), (5.50, 1.08, 1.60))
    # Blank overhead snack-bar menu board (`sign_panel`, 2.60 x 0.64 m) on east dividing wall
    b.box((6.60, 2.38, 7.62), (2.74, 0.76, 0.08), m["teal"])
    b.box((6.60, 2.38, 7.66), (2.60, 0.64, 0.04), m["sign_panel"])

    # --- 8. Padded Rink Dasher Boards (With Wide +Z and -Z Entry Gaps) & Elevated DJ/Organ Booth ---
    # Side dasher rails along x = +-8.40 m (z = -12.80..+5.40 m)
    for sx_sign in (-1.0, 1.0):
        b.box((sx_sign * RINK_X, 0.56, RINK_ZC), (0.18, 1.04, RINK_Z1 - RINK_Z0), m["teal"])
        b.box((sx_sign * RINK_X, 1.11, RINK_ZC), (0.24, 0.10, RINK_Z1 - RINK_Z0 + 0.08), m["coral"])
        b.hit((sx_sign * RINK_X, 0.58, RINK_ZC), (0.26, 1.16, RINK_Z1 - RINK_Z0))
        # Perimeter spectator benches tucked along side aisle walls
        for bz in (-9.0, -3.7, 1.6):
            b.box((sx_sign * 9.95, 0.46, bz), (0.56, 0.10, 2.80), m["wood_dark"])
            b.box((sx_sign * 9.95, 0.23, bz - 1.10), (0.48, 0.46, 0.08), m["steel"])
            b.box((sx_sign * 9.95, 0.23, bz + 1.10), (0.48, 0.46, 0.08), m["steel"])

    # Front (+Z = +5.40) and Rear (-Z = -12.80) dasher rails with wide 2.60 m center skater entry gaps (x = -1.30..+1.30 m)
    for dz in (RINK_Z0, RINK_Z1):
        for sx_sign in (-1.0, 1.0):
            # Each wing spans x = 1.30..8.40 m (7.10 m long)
            b.box((sx_sign * 4.85, 0.56, dz), (7.10, 1.04, 0.18), m["teal"])
            b.box((sx_sign * 4.85, 1.11, dz), (7.16, 0.10, 0.24), m["coral"])
            b.hit((sx_sign * 4.85, 0.58, dz), (7.16, 1.16, 0.26))

    # Elevated DJ / Organ Booth along west rink aisle (x = -10.45..-8.55 m, z = -5.60..-1.80 m)
    b.box((-9.50, 0.72, -3.70), (1.84, 1.40, 3.60), m["teal"])
    b.box((-9.50, 1.46, -3.70), (1.92, 0.10, 3.68), m["coral"])
    b.box((-8.60, 2.12, -3.70), (0.10, 1.24, 3.30), m["glass"])
    b.box((-9.50, 2.80, -3.70), (1.92, 0.14, 3.68), m["terracotta"])
    b.hit((-9.50, 1.40, -3.70), (1.92, 2.80, 3.68))

    # --- 9. Export & Previews ---
    notes = (
        "Standing List Round 20 (4/4): 1956 Oxgate Art-Moderne Roller Skating Rink (`oxgate_roller_rink`, "
        "~22.80 x 30.80 x 10.20 m, +Z highway-strip front, 2 parts `oxgate_roller_rink` + `solid-colonly`, "
        "role `sign_panel`). Streamlined tan-buff Roman brick & teal glazed-tile headhouse with cream "
        "terracotta speedlines, wrap-around aqua glass-block corner windows, sweeping cantilevered "
        "trapezoidal marquee with blank front/side `sign_panel`s & glowing soffit strips, 10.2 m vertical "
        "coral-and-chrome Art-Moderne fin pylon with twin blank blade `sign_panel`s, step-free open +Z/-Z "
        "doors, checkered terrazzo foyer with skate-rental & snack counters, and 6-segment standing-seam "
        "bowstring-truss barrel-vault rink hall housing a varnished honey-maple skating floor, padded "
        "teal-and-coral dasher boards, DJ/organ booth, overhead trusses, globe lights & hanging mirror ball."
    )
    record = oc.export("oxgate_roller_rink", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    oc.preview("oxgate_roller_rink", record["size_m"],
               shots=(("front", 32, 16), ("back", 212, 16)),
               middle=bl((0.0, 4.20, 0.20)))
    print(f"Built oxgate_roller_rink: {record['triangles']} tris, size_m={record['size_m']}")


if __name__ == "__main__":
    build()
