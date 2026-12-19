"""Standing List Round 20 (3/4, Stanehollow): Old Hole Halt (`stanehollow_old_hole_halt`).

Design sheet: `staging/gemini/design_stanehollow_old_hole_halt.md`.
Canonical lore (`mods/base/lore/city.md:668`): Former quarry stone-loading siding at the lip of
the Old Hole worked-out pit, converted into an unstaffed rail halt for the quarrymen who still
work the stone face.

Key dimensions:
  - Overall: ~20.00 m wide (x = -10.20..+9.80 m) x 5.33 m deep (z = -2.85..+2.48 m)
    x 4.75 m tall to gooseneck platform lamp finials.
  - Main quarry-limestone platform: 16.80 m long (x = -8.40..+8.40 m) x 3.60 m deep
    (z = -1.20..+2.40 m), boarding deck at y = 0.96 m, overhanging dressed-limestone coping along
    +Z track edge, and 0.55 m safety-yellow PROWAG tactile strip.
  - Access: full 1:12 quarry-stone rear ramp along -Z (x = +8.40..-3.12 m, 1.50 m clear width)
    with upper landing opening onto the platform beside the shelter, plus west 6-step quarry-stone
    stair (0.16 m risers, 0.30 m treads, 2.20 m wide) with bilateral dark-iron handrails.
  - Structures & furniture: 3-sided timber-and-corrugated-tin waiting shelter (6.40 x 2.16 m)
    with glazed lookout sidelights, oak bench, bulkhead lamp, and timber notice case; corrugated-tin
    lamp/tool lockup crib + leftover dressed ashlar blocks on oak skids (siding relic); 3 gooseneck
    platform lamps; iron platform fencing; and blank railway running-in & fascia nameboards
    (`sign_panel`).
  - Two parts: `stanehollow_old_hole_halt` + `solid-colonly`.

Run with:  python3 art/build.py stanehollow_old_hole_halt
Writes mods/base/models/stanehollow_old_hole_halt.glb and art/data/stanehollow_old_hole_halt.json.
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
    "stone": "#8e8779",          # coursed quarry-limestone platform body & ramp retaining walls
    "stone_dark": "#6d675c",     # weathered mortar joints, under-coping shadow & stone plinths
    "stone_dressed": "#b7b0a0",  # overhanging dressed-limestone coping slabs & stacked ashlar blocks
    "flags": "#9a9486",          # worn quarry-limestone platform paving flags
    "tactile_yellow": "#d8a82e", # PROWAG safety-yellow tactile warning strip along +Z track edge
    "tin": "#889197",            # weathered corrugated galvanized-tin shelter & lockup cladding/roof
    "tin_rib": "#6d767c",        # vertical corrugation & seam ribs
    "timber": "#74593f",         # heavy timber shelter posts, rafters, oak bench & loading skids
    "timber_dark": "#4c3928",    # dark timber dado boards, lockup plank door & window frames
    "iron": "#2b3035",           # dark-iron platform fence, handrails, lamp standards & brackets
    "cream": "#e8e2d2",          # railway-standard painted trim around running-in board
    "glass": "#8aaab4",          # shelter end lookout windows (spot approaching trains)
    "lamp": "#f7e7aa",           # gooseneck platform lamps & shelter ceiling bulkhead lamp
    "sign_panel": "#f2ede0",     # blank railway halt running-in board, fascia panel & notice case
}

PLAT_X0, PLAT_X1 = -8.40, 8.40   # 16.80 m main platform length
PLAT_Z0, PLAT_Z1 = -1.20, 2.40   # 3.60 m platform depth (+Z trackside)
Y_PLAT = 0.96                    # standard boarding platform height (6 x 0.16 m risers)

# Rear 1:12 ramp parameters (-Z side)
RAMP_Z0, RAMP_Z1 = -2.70, -1.20  # 1.50 m clear ramp width
RAMP_X_BOT = 8.40                # y = 0.00 m (east ground entry)
RAMP_X_TOP = -3.12               # y = 0.96 m (11.52 m run = exact 1:12)
LAND_X0 = -5.20                  # 2.08 m upper landing (x = -5.20..-3.12 m)


def add_prism_xz_y(b, pts_xy, z0, z1, mat):
    """Extrude a 2D (x, y) polygon along Z from z0 to z1."""
    r0 = [b.seen._v(*bl((px, py, z0))) for px, py in pts_xy]
    r1 = [b.seen._v(*bl((px, py, z1))) for px, py in pts_xy]
    slot = b.seen._slot(mat)
    f0 = b.seen.bm.faces.new(list(reversed(r0)))
    f0.material_index = slot
    f1 = b.seen.bm.faces.new(r1)
    f1.material_index = slot
    n = len(pts_xy)
    for i in range(n):
        j = (i + 1) % n
        f = b.seen.bm.faces.new([r0[i], r0[j], r1[j], r1[i]])
        f.material_index = slot


def add_shed_roof(b, x0, x1, z_back, y_back, z_front, y_front, thick, mat):
    """Sloped corrugated-tin roof slab extruded along X from x0 to x1."""
    dz = z_front - z_back
    dy = y_front - y_back
    L = math.hypot(dz, dy)
    nz = -dy / L * thick
    ny = dz / L * thick
    pts = [(z_back, y_back), (z_front, y_front), (z_front + nz, y_front + ny), (z_back + nz, y_back + ny)]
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


def add_sloped_rail(b, x0, y0, x1, y1, z, thick, mat):
    """Sloped handrail bar running from (x0, y0) to (x1, y1) at fixed z."""
    dx = x1 - x0
    dy = y1 - y0
    L = math.hypot(dx, dy)
    nx = -dy / L * (thick * 0.5)
    ny = dx / L * (thick * 0.5)
    pts = [(x0 - nx, y0 - ny), (x1 - nx, y1 - ny), (x1 + nx, y1 + ny), (x0 + nx, y0 + ny)]
    add_prism_xz_y(b, pts, z - thick * 0.5, z + thick * 0.5, mat)


def add_iron_fence(b, x0, x1, z, y_base, h, mat, along_z=False):
    """Classic industrial railway iron post-and-rail fence."""
    if not along_z:
        span = abs(x1 - x0)
        n_posts = max(2, int(round(span / 1.40)) + 1)
        for i in range(n_posts):
            px = x0 + (x1 - x0) * (i / (n_posts - 1))
            b.box((px, y_base + h * 0.5, z), (0.06, h, 0.06), mat)
        for ry in (0.18, 0.54, h - 0.05):
            b.box(((x0 + x1) * 0.5, y_base + ry, z), (span, 0.045, 0.045), mat)
        b.hit(((x0 + x1) * 0.5, y_base + h * 0.5, z), (span, h, 0.10))
    else:
        # Here x0, x1 are z0, z1 and z is fixed x
        z0, z1, fx = x0, x1, z
        span = abs(z1 - z0)
        n_posts = max(2, int(round(span / 1.40)) + 1)
        for i in range(n_posts):
            pz = z0 + (z1 - z0) * (i / (n_posts - 1))
            b.box((fx, y_base + h * 0.5, pz), (0.06, h, 0.06), mat)
        for ry in (0.18, 0.54, h - 0.05):
            b.box((fx, y_base + ry, (z0 + z1) * 0.5), (0.045, 0.045, span), mat)
        b.hit((fx, y_base + h * 0.5, (z0 + z1) * 0.5), (0.10, h, span))


def add_lamp_post(b, x, z, y_base, m):
    """Victorian/industrial gooseneck railway platform lamp standard."""
    post_h = 3.55
    # Cast-iron fluted base plinth & tapered column
    b.box((x, y_base + 0.22, z), (0.20, 0.44, 0.20), m["iron"])
    b.box((x, y_base + 0.50, z), (0.14, 0.14, 0.14), m["iron"])
    b.box((x, y_base + post_h * 0.5 + 0.20, z), (0.09, post_h - 0.40, 0.09), m["iron"])
    # Crossbar ladder rest (classic railway lamp detail)
    b.box((x, y_base + post_h - 0.55, z), (0.48, 0.045, 0.045), m["iron"])
    # Gooseneck arm curving out toward +Z platform deck
    y_top = y_base + post_h
    b.box((x, y_top + 0.12, z + 0.18), (0.06, 0.06, 0.44), m["iron"])
    b.box((x, y_top + 0.02, z + 0.42), (0.06, 0.24, 0.06), m["iron"])
    # Enamel dome shade & glowing bulb
    b.box((x, y_top - 0.10, z + 0.42), (0.34, 0.06, 0.34), m["iron"])
    b.box((x, y_top - 0.19, z + 0.42), (0.18, 0.14, 0.18), m["lamp"])
    # Small top finial
    b.box((x, y_top + 0.24, z), (0.07, 0.18, 0.07), m["iron"])


def build():
    oc.reset()
    m = {}
    for role, col in COLOURS.items():
        if role in ("glass", "lamp"):
            rough = 0.18
        elif role in ("tin", "tin_rib", "iron", "sign_panel"):
            rough = 0.45
        else:
            rough = 0.88
        m[role] = oc.mat(role, col, rough=rough)

    b = Build("stanehollow_old_hole_halt", solid_name="solid-colonly")
    b.first = m["stone"]

    # --- 1. Main Quarry-Limestone Platform Deck & Trackside Coping (+Z) ---
    # Recessed stone plinth body (recessed 0.10 m under trackside coping for authentic overhang shadow)
    b.box((0.0, (Y_PLAT - 0.10) * 0.5, (PLAT_Z0 + (PLAT_Z1 - 0.08)) * 0.5),
          (PLAT_X1 - PLAT_X0, Y_PLAT - 0.10, (PLAT_Z1 - 0.08) - PLAT_Z0), m["stone"])
    # Upper paving slab (y = 0.86..0.96 m) across rear/middle of platform
    b.box((0.0, Y_PLAT - 0.05, (PLAT_Z0 + (PLAT_Z1 - 0.36)) * 0.5),
          (PLAT_X1 - PLAT_X0, 0.10, (PLAT_Z1 - 0.36) - PLAT_Z0), m["flags"])
    # Heavy overhanging dressed-limestone coping slabs along +Z track face (z = 2.04..2.48 m)
    b.box((0.0, Y_PLAT - 0.05, 2.26), (PLAT_X1 - PLAT_X0 + 0.04, 0.10, 0.44), m["stone_dressed"])
    # Subtle stone coping joint grooves every 1.40 m (3.5 cm solid recessed-tone strips)
    for jx in (-7.0, -5.6, -4.2, -2.8, -1.4, 0.0, 1.4, 2.8, 4.2, 5.6, 7.0):
        b.box((jx, Y_PLAT - 0.046, 2.26), (0.035, 0.102, 0.445), m["stone_dark"])
    # Heavy vertical limestone pilasters along the +Z track wall every 2.80 m
    for bx in (-8.20, -5.60, -2.80, 0.0, 2.80, 5.60, 8.20):
        b.box((bx, (Y_PLAT - 0.10) * 0.5, PLAT_Z1 - 0.06), (0.34, Y_PLAT - 0.10, 0.08), m["stone_dark"])
    # Safety-yellow PROWAG tactile warning strip (0.55 m wide, 3.5 cm thick solid, 8 mm proud of paving)
    b.box((0.0, Y_PLAT - 0.010, 1.76), (PLAT_X1 - PLAT_X0 - 0.16, 0.035, 0.55), m["tactile_yellow"])
    # Platform collider (full deck)
    b.hit((0.0, Y_PLAT * 0.5, (PLAT_Z0 + PLAT_Z1) * 0.5), (PLAT_X1 - PLAT_X0, Y_PLAT, PLAT_Z1 - PLAT_Z0))

    # --- 2. Rear Accessible 1:12 Quarry-Stone Ramp (-Z) & Upper Landing ---
    # Ground entry apron at east end (x = +8.40..+9.80 m)
    b.box((9.10, 0.02, (RAMP_Z0 + RAMP_Z1) * 0.5), (1.40, 0.04, RAMP_Z1 - RAMP_Z0 + 0.16), m["flags"])
    b.hit((9.10, 0.02, (RAMP_Z0 + RAMP_Z1) * 0.5), (1.40, 0.04, RAMP_Z1 - RAMP_Z0 + 0.16))

    # Sloped solid stone ramp wedge from x = +8.40 (y = 0.04) up to x = -3.12 (y = 0.96)
    ramp_pts = [(RAMP_X_TOP, 0.0), (RAMP_X_BOT, 0.0), (RAMP_X_BOT, 0.04), (RAMP_X_TOP, Y_PLAT)]
    add_prism_xz_y(b, ramp_pts, RAMP_Z0, RAMP_Z1, m["flags"])
    # Upper rear landing (x = -5.20..-3.12 m, y = 0.96 m) flush with platform
    b.box(((LAND_X0 + RAMP_X_TOP) * 0.5, Y_PLAT * 0.5, (RAMP_Z0 + RAMP_Z1) * 0.5),
          (RAMP_X_TOP - LAND_X0, Y_PLAT, RAMP_Z1 - RAMP_Z0), m["stone"])
    b.box(((LAND_X0 + RAMP_X_TOP) * 0.5, Y_PLAT - 0.04, (RAMP_Z0 + RAMP_Z1) * 0.5),
          (RAMP_X_TOP - LAND_X0, 0.08, RAMP_Z1 - RAMP_Z0), m["flags"])
    b.hit(((LAND_X0 + RAMP_X_TOP) * 0.5, Y_PLAT * 0.5, (RAMP_Z0 + RAMP_Z1) * 0.5),
          (RAMP_X_TOP - LAND_X0, Y_PLAT, RAMP_Z1 - RAMP_Z0))

    # Walkable ramp stepped-slice colliders (12 smooth 0.08 m increments -> walkable by character controller)
    n_ramp_col = 12
    for i in range(n_ramp_col):
        t0 = i / n_ramp_col
        t1 = (i + 1) / n_ramp_col
        sx0 = RAMP_X_BOT + (RAMP_X_TOP - RAMP_X_BOT) * t1
        sx1 = RAMP_X_BOT + (RAMP_X_TOP - RAMP_X_BOT) * t0
        sy = 0.04 + (Y_PLAT - 0.04) * ((t0 + t1) * 0.5)
        b.hit(((sx0 + sx1) * 0.5, sy * 0.5, (RAMP_Z0 + RAMP_Z1) * 0.5), (sx1 - sx0 + 0.02, sy, RAMP_Z1 - RAMP_Z0))

    # Outer -Z stone retaining parapet along the ramp & landing (z = -2.85..-2.70 m)
    parapet_pts = [
        (LAND_X0 - 0.16, 0.0),
        (RAMP_X_BOT + 0.16, 0.0),
        (RAMP_X_BOT + 0.16, 0.36),
        (RAMP_X_TOP, Y_PLAT + 0.34),
        (LAND_X0 - 0.16, Y_PLAT + 0.34),
    ]
    add_prism_xz_y(b, parapet_pts, RAMP_Z0 - 0.15, RAMP_Z0, m["stone"])
    # Dressed-stone coping cap along the sloped parapet & landing parapet
    add_sloped_rail(b, RAMP_X_BOT + 0.16, 0.38, RAMP_X_TOP, Y_PLAT + 0.36, RAMP_Z0 - 0.075, 0.18, m["stone_dressed"])
    b.box(((LAND_X0 - 0.16 + RAMP_X_TOP) * 0.5, Y_PLAT + 0.36, RAMP_Z0 - 0.075),
          (RAMP_X_TOP - (LAND_X0 - 0.16), 0.08, 0.19), m["stone_dressed"])
    # West closing parapet of the upper landing (x = -5.36..-5.20 m)
    b.box((LAND_X0 - 0.08, (Y_PLAT + 0.34) * 0.5, (RAMP_Z0 + RAMP_Z1) * 0.5),
          (0.16, Y_PLAT + 0.34, RAMP_Z1 - RAMP_Z0), m["stone"])
    b.box((LAND_X0 - 0.08, Y_PLAT + 0.36, (RAMP_Z0 + RAMP_Z1) * 0.5),
          (0.19, 0.08, RAMP_Z1 - RAMP_Z0 + 0.04), m["stone_dressed"])
    b.hit((LAND_X0 - 0.08, (Y_PLAT + 0.90) * 0.5, (RAMP_Z0 + RAMP_Z1) * 0.5),
          (0.20, Y_PLAT + 0.90, RAMP_Z1 - RAMP_Z0))
    b.hit(((LAND_X0 + RAMP_X_BOT) * 0.5, 0.85, RAMP_Z0 - 0.08), (RAMP_X_BOT - LAND_X0 + 0.32, 1.70, 0.20))

    # Continuous dark-iron handrail along outer -Z ramp parapet & upper landing (y = y_ramp + 0.90 m)
    for rx in (8.30, 6.40, 4.50, 2.60, 0.70, -1.20, -3.12, -4.16, -5.20):
        if rx >= RAMP_X_TOP:
            t = (RAMP_X_BOT - rx) / (RAMP_X_BOT - RAMP_X_TOP)
            yr = 0.04 + (Y_PLAT - 0.04) * t
        else:
            yr = Y_PLAT
        b.box((rx, yr + 0.62, RAMP_Z0 - 0.075), (0.05, 0.58, 0.05), m["iron"])
    add_sloped_rail(b, RAMP_X_BOT, 0.04 + 0.90, RAMP_X_TOP, Y_PLAT + 0.90, RAMP_Z0 - 0.075, 0.05, m["iron"])
    add_sloped_rail(b, RAMP_X_BOT, 0.04 + 0.60, RAMP_X_TOP, Y_PLAT + 0.60, RAMP_Z0 - 0.075, 0.04, m["iron"])
    b.box(((LAND_X0 + RAMP_X_TOP) * 0.5, Y_PLAT + 0.90, RAMP_Z0 - 0.075), (RAMP_X_TOP - LAND_X0, 0.05, 0.05), m["iron"])
    b.box(((LAND_X0 + RAMP_X_TOP) * 0.5, Y_PLAT + 0.60, RAMP_Z0 - 0.075), (RAMP_X_TOP - LAND_X0, 0.04, 0.04), m["iron"])
    # West landing rail return
    b.box((LAND_X0 - 0.08, Y_PLAT + 0.62, (RAMP_Z0 + RAMP_Z1) * 0.5), (0.05, 0.58, 0.05), m["iron"])
    b.box((LAND_X0 - 0.08, Y_PLAT + 0.90, (RAMP_Z0 + RAMP_Z1) * 0.5), (0.05, 0.05, RAMP_Z1 - RAMP_Z0), m["iron"])
    # Inner ramp handrail mounted on platform back wall (z = -1.26 m) with anchored posts/brackets
    add_sloped_rail(b, RAMP_X_BOT, 0.04 + 0.90, RAMP_X_TOP, Y_PLAT + 0.90, RAMP_Z1 - 0.06, 0.045, m["iron"])
    for rx in (8.36, 6.40, 4.50, 2.60, 0.70, -1.20, RAMP_X_TOP):
        t = (RAMP_X_BOT - rx) / (RAMP_X_BOT - RAMP_X_TOP)
        yr = 0.04 + (Y_PLAT - 0.04) * t
        # Vertical stanchion rising from ramp surface (yr) up to inner handrail (yr + 0.90)
        b.box((rx, yr + 0.45, RAMP_Z1 - 0.06), (0.045, 0.90, 0.045), m["iron"])
        # Wall tie cleat anchoring stanchion back into platform/shelter wall
        b.box((rx, yr + 0.86, RAMP_Z1 - 0.02), (0.045, 0.045, 0.09), m["iron"])

    # --- 3. West 6-Step Quarry-Stone Stair (-X, x = -10.20..-8.40 m, z = -1.00..+1.20 m) ---
    ST_Z0, ST_Z1 = -1.00, 1.20
    ST_ZC = (ST_Z0 + ST_Z1) * 0.5
    ST_W = ST_Z1 - ST_Z0
    for i in range(6):
        riser_h = (i + 1) * 0.16
        sx0 = -10.20 + i * 0.30
        sx1 = sx0 + 0.30
        b.box(((sx0 + sx1) * 0.5, riser_h * 0.5, ST_ZC), (0.30, riser_h, ST_W), m["stone"])
        # Dressed limestone tread nosing slab (5 cm thick)
        b.box(((sx0 + sx1) * 0.5 - 0.01, riser_h - 0.025, ST_ZC), (0.32, 0.05, ST_W), m["stone_dressed"])
        b.hit(((sx0 + sx1) * 0.5, riser_h * 0.5, ST_ZC), (0.30, riser_h, ST_W))

    # Stone cheek walls flanking the west stair + bilateral dark-iron handrails (0.90 m above nosings)
    for cz in (ST_Z0 - 0.10, ST_Z1 + 0.10):
        cheek_pts = [(-10.20, 0.0), (-8.40, 0.0), (-8.40, Y_PLAT + 0.22), (-10.20, 0.34)]
        add_prism_xz_y(b, cheek_pts, cz - 0.10, cz + 0.10, m["stone"])
        add_sloped_rail(b, -10.20, 0.36, -8.40, Y_PLAT + 0.24, cz, 0.16, m["stone_dressed"])
        # Iron stanchions & handrail (0.90 m above nosing line)
        b.box((-10.10, 0.16 + 0.54, cz), (0.05, 0.72, 0.05), m["iron"])
        b.box((-9.25, 0.56 + 0.54, cz), (0.05, 0.72, 0.05), m["iron"])
        b.box((-8.45, Y_PLAT + 0.54, cz), (0.05, 0.72, 0.05), m["iron"])
        add_sloped_rail(b, -10.15, 0.16 + 0.90, -8.40, Y_PLAT + 0.90, cz, 0.05, m["iron"])
        b.hit((-9.30, 0.85, cz), (1.85, 1.70, 0.22))

    # --- 4. Three-Sided Timber & Corrugated-Tin Quarrymen's Waiting Shelter ---
    # Footprint on platform: x = -2.80..+3.60 m (6.40 m wide), z = -1.14..+1.00 m (2.14 m deep)
    # Leaves 1.40 m unobstructed boarding walkway in front (z = +1.00..+2.40 m)
    SH_X0, SH_X1 = -2.80, 3.60
    SH_Z0, SH_Z1 = -1.14, 1.00
    SH_YB = Y_PLAT
    SH_H_BACK = 2.40   # rear eaves y = 3.36 m
    SH_H_FRONT = 2.94  # front eaves y = 3.90 m

    # Heavy timber corner & bay posts (0.18 x 0.18 m) in iron base shoes
    for px in (SH_X0 + 0.09, 0.40, SH_X1 - 0.09):
        b.box((px, SH_YB + SH_H_BACK * 0.5, SH_Z0 + 0.09), (0.18, SH_H_BACK, 0.18), m["timber"])
        b.box((px, SH_YB + 0.10, SH_Z0 + 0.09), (0.22, 0.20, 0.22), m["iron"])
    for px in (SH_X0 + 0.09, SH_X1 - 0.09):
        b.box((px, SH_YB + SH_H_FRONT * 0.5, SH_Z1 - 0.09), (0.18, SH_H_FRONT, 0.18), m["timber"])
        b.box((px, SH_YB + 0.10, SH_Z1 - 0.09), (0.22, 0.20, 0.22), m["iron"])
        b.hit((px, SH_YB + SH_H_FRONT * 0.5, SH_Z1 - 0.09), (0.24, SH_H_FRONT, 0.24))

    # Rear wall (-Z): dark timber dado (y = 0.96..2.02 m) + corrugated galvanized-tin upper cladding (y = 2.02..3.36 m)
    b.box(((SH_X0 + SH_X1) * 0.5, SH_YB + 0.53, SH_Z0 + 0.08), (SH_X1 - SH_X0, 1.06, 0.14), m["timber_dark"])
    b.box(((SH_X0 + SH_X1) * 0.5, SH_YB + 1.06, SH_Z0 + 0.08), (SH_X1 - SH_X0 + 0.04, 0.06, 0.20), m["timber"])
    b.box(((SH_X0 + SH_X1) * 0.5, SH_YB + 1.06 + (SH_H_BACK - 1.06) * 0.5, SH_Z0 + 0.08),
          (SH_X1 - SH_X0, SH_H_BACK - 1.06, 0.12), m["tin"])
    # Vertical corrugated seam ribs on rear exterior
    for rx in (-2.4, -1.6, -0.8, 0.0, 0.8, 1.6, 2.4, 3.2):
        b.box((rx, SH_YB + 1.06 + (SH_H_BACK - 1.06) * 0.5, SH_Z0 + 0.01), (0.05, SH_H_BACK - 1.12, 0.04), m["tin_rib"])
    b.hit(((SH_X0 + SH_X1) * 0.5, SH_YB + SH_H_BACK * 0.5, SH_Z0 + 0.08), (SH_X1 - SH_X0, SH_H_BACK, 0.20))

    # West (-X) & East (+X) return walls with glazed train-lookout sidelights (z = -0.60..+0.46 m, y = 2.06..3.00 m)
    for sx in (SH_X0 + 0.08, SH_X1 - 0.08):
        # Lower timber dado (y = 0.96..2.02 m)
        b.box((sx, SH_YB + 0.53, (SH_Z0 + SH_Z1) * 0.5), (0.14, 1.06, SH_Z1 - SH_Z0), m["timber_dark"])
        b.box((sx, SH_YB + 1.06, (SH_Z0 + SH_Z1) * 0.5), (0.20, 0.06, SH_Z1 - SH_Z0 + 0.04), m["timber"])
        # Solid tin piers behind & in front of the lookout window
        b.box((sx, SH_YB + 1.72, -0.87), (0.12, 1.34, 0.54), m["tin"])
        b.box((sx, SH_YB + 1.94, 0.73), (0.12, 1.78, 0.54), m["tin"])
        # Sloped upper tin spandrel above the lookout window (z = -1.14..+1.00 m)
        sp_pts = [(SH_Z0, SH_YB + 2.04), (SH_Z1, SH_YB + 2.04), (SH_Z1, SH_YB + SH_H_FRONT), (SH_Z0, SH_YB + SH_H_BACK)]
        r0 = [b.seen._v(*bl((sx - 0.06, py, pz))) for pz, py in sp_pts]
        r1 = [b.seen._v(*bl((sx + 0.06, py, pz))) for pz, py in sp_pts]
        slot = b.seen._slot(m["tin"])
        b.seen.bm.faces.new(list(reversed(r0))).material_index = slot
        b.seen.bm.faces.new(r1).material_index = slot
        for i in range(4):
            j = (i + 1) % 4
            b.seen.bm.faces.new([r0[i], r0[j], r1[j], r1[i]]).material_index = slot
        # Glazed lookout window pane + timber frame & vertical muntins (z = -0.60..+0.46 m, y = 2.04..3.00 m)
        b.box((sx, SH_YB + 1.56, -0.07), (0.04, 0.96, 1.06), m["glass"])
        b.box((sx, SH_YB + 1.08, -0.07), (0.14, 0.06, 1.12), m["timber_dark"])
        b.box((sx, SH_YB + 2.04, -0.07), (0.14, 0.06, 1.12), m["timber_dark"])
        for mz in (-0.60, -0.25, 0.10, 0.46):
            b.box((sx, SH_YB + 1.56, mz), (0.12, 0.96, 0.05), m["timber_dark"])
        b.hit((sx, SH_YB + 1.40, (SH_Z0 + SH_Z1) * 0.5), (0.20, 2.80, SH_Z1 - SH_Z0))

    # Front header beam (+Z) & decorative diagonal timber/iron knee braces
    b.box(((SH_X0 + SH_X1) * 0.5, SH_YB + SH_H_FRONT - 0.16, SH_Z1 - 0.09),
          (SH_X1 - SH_X0, 0.24, 0.18), m["timber"])
    for bx, sign in ((SH_X0 + 0.18, 1.0), (SH_X1 - 0.18, -1.0)):
        add_sloped_rail(b, bx, SH_YB + SH_H_FRONT - 0.72, bx + sign * 0.56, SH_YB + SH_H_FRONT - 0.20,
                        SH_Z1 - 0.09, 0.09, m["timber"])

    # Overhanging pitched corrugated-tin shelter roof (z = -1.48..+1.72 m) with exposed rafters
    ROOF_Z0, ROOF_Z1 = -1.48, 1.72
    ROOF_Y0, ROOF_Y1 = SH_YB + SH_H_BACK - 0.08, SH_YB + SH_H_FRONT + 0.16
    add_shed_roof(b, SH_X0 - 0.30, SH_X1 + 0.30, ROOF_Z0, ROOF_Y0, ROOF_Z1, ROOF_Y1, 0.09, m["tin"])
    # Standing-seam / corrugated roof battens
    for rx in (-2.9, -2.1, -1.3, -0.5, 0.3, 1.1, 1.9, 2.7, 3.5):
        add_shed_roof(b, rx - 0.025, rx + 0.025, ROOF_Z0, ROOF_Y0 + 0.07, ROOF_Z1, ROOF_Y1 + 0.07, 0.04, m["tin_rib"])
    # Exposed timber rafters underneath overhang
    for rx in (-2.70, -1.66, -0.62, 0.42, 1.46, 2.50, 3.50):
        add_shed_roof(b, rx - 0.045, rx + 0.045, ROOF_Z0 + 0.06, ROOF_Y0 - 0.14, ROOF_Z1 - 0.06, ROOF_Y1 - 0.14, 0.14, m["timber"])
    # Front painted timber fascia board (+Z roof lip)
    b.box(((SH_X0 + SH_X1) * 0.5, ROOF_Y1 - 0.08, ROOF_Z1 + 0.02),
          (SH_X1 - SH_X0 + 0.62, 0.26, 0.05), m["timber_dark"])
    # Blank Shelter Fascia Nameboard (`sign_panel`, 3.60 x 0.42 m) mounted proud on +Z roof edge
    b.box((0.40, ROOF_Y1 + 0.12, ROOF_Z1 + 0.07), (3.74, 0.50, 0.06), m["iron"])
    b.box((0.40, ROOF_Y1 + 0.12, ROOF_Z1 + 0.105), (3.60, 0.42, 0.04), m["sign_panel"])

    # Interior Waiting Shelter Fittings: oak bench, notice case & ceiling lamp
    # 4.80 m slatted oak waiting bench along rear wall (seat at y = 1.42 m)
    b.box((0.40, SH_YB + 0.46, SH_Z0 + 0.46), (4.80, 0.06, 0.44), m["timber"])
    b.box((0.40, SH_YB + 0.80, SH_Z0 + 0.24), (4.80, 0.26, 0.05), m["timber"])
    for lx in (-1.75, -0.35, 1.15, 2.55):
        b.box((lx, SH_YB + 0.23, SH_Z0 + 0.46), (0.06, 0.46, 0.42), m["iron"])
    b.hit((0.40, SH_YB + 0.24, SH_Z0 + 0.46), (4.80, 0.48, 0.46))

    # Interior blank timber-framed timetable / shift notice case (`sign_panel`, 1.20 x 0.85 m)
    b.box((0.40, SH_YB + 1.56, SH_Z0 + 0.19), (1.32, 0.96, 0.06), m["timber_dark"])
    b.box((0.40, SH_YB + 1.56, SH_Z0 + 0.22), (1.20, 0.85, 0.04), m["sign_panel"])
    # Warm sheltered ceiling bulkhead lamp
    b.box((0.40, SH_YB + 2.58, 0.10), (0.34, 0.08, 0.34), m["iron"])
    b.box((0.40, SH_YB + 2.51, 0.10), (0.24, 0.08, 0.24), m["lamp"])

    # --- 5. Corrugated-Tin Lamp & Quarry-Tool Lockup Crib + Loading-Siding Relic (East Platform) ---
    LK_X0, LK_X1 = 4.65, 6.95   # 2.30 m wide
    LK_Z0, LK_Z1 = -1.14, 0.48  # 1.62 m deep (leaves 1.92 m walkway in front)
    LK_H_BACK, LK_H_FRONT = 2.05, 2.35
    b.box(((LK_X0 + LK_X1) * 0.5, Y_PLAT + LK_H_BACK * 0.5, (LK_Z0 + LK_Z1) * 0.5),
          (LK_X1 - LK_X0, LK_H_BACK, LK_Z1 - LK_Z0), m["tin"])
    # Sloped upper side filler so shed roof sits airtight on the crib
    for sx in (LK_X0 + 0.06, LK_X1 - 0.06):
        pts = [(LK_Z0, Y_PLAT + LK_H_BACK), (LK_Z1, Y_PLAT + LK_H_BACK), (LK_Z1, Y_PLAT + LK_H_FRONT)]
        r0 = [b.seen._v(*bl((sx - 0.06, py, pz))) for pz, py in pts]
        r1 = [b.seen._v(*bl((sx + 0.06, py, pz))) for pz, py in pts]
        slot = b.seen._slot(m["tin"])
        b.seen.bm.faces.new(list(reversed(r0))).material_index = slot
        b.seen.bm.faces.new(r1).material_index = slot
        for i in range(3):
            j = (i + 1) % 3
            b.seen.bm.faces.new([r0[i], r0[j], r1[j], r1[i]]).material_index = slot
    # Front upper tin spandrel above main box height
    b.box(((LK_X0 + LK_X1) * 0.5, Y_PLAT + LK_H_BACK + 0.15, LK_Z1 - 0.06),
          (LK_X1 - LK_X0, 0.30, 0.12), m["tin"])
    # Lockup shed roof
    add_shed_roof(b, LK_X0 - 0.16, LK_X1 + 0.16, LK_Z0 - 0.14, Y_PLAT + LK_H_BACK - 0.02,
                  LK_Z1 + 0.22, Y_PLAT + LK_H_FRONT + 0.04, 0.07, m["tin_rib"])
    # Padlocked timber plank door on +Z face (closed crib)
    b.box((5.80, Y_PLAT + 0.98, LK_Z1 + 0.03), (0.94, 1.94, 0.06), m["timber_dark"])
    b.box((5.80, Y_PLAT + 1.96, LK_Z1 + 0.04), (1.06, 0.08, 0.08), m["timber"])
    for dx in (5.31, 6.29):
        b.box((dx, Y_PLAT + 0.98, LK_Z1 + 0.04), (0.08, 1.96, 0.08), m["timber"])
    # Iron strap hinges & hasp
    for hy in (Y_PLAT + 0.45, Y_PLAT + 1.50):
        b.box((5.48, hy, LK_Z1 + 0.07), (0.30, 0.06, 0.04), m["iron"])
    b.box((6.16, Y_PLAT + 1.00, LK_Z1 + 0.075), (0.10, 0.14, 0.04), m["iron"])
    b.hit(((LK_X0 + LK_X1) * 0.5, Y_PLAT + 1.15, (LK_Z0 + LK_Z1) * 0.5),
          (LK_X1 - LK_X0, 2.30, LK_Z1 - LK_Z0))

    # Loading-siding relic (far east platform x = +7.25..+8.15 m): dressed limestone blocks on timber skids + iron tie-down bollard
    for sz in (-0.82, -0.32):
        b.box((7.68, Y_PLAT + 0.05, sz), (0.92, 0.10, 0.12), m["timber"])
    b.box((7.68, Y_PLAT + 0.36, -0.57), (0.86, 0.52, 0.64), m["stone_dressed"])
    b.box((7.62, Y_PLAT + 0.78, -0.58), (0.68, 0.32, 0.50), m["stone_dressed"])
    # Cast-iron loading bollard at east end
    b.box((7.85, Y_PLAT + 0.24, 0.62), (0.20, 0.48, 0.20), m["iron"])
    b.box((7.85, Y_PLAT + 0.50, 0.62), (0.26, 0.08, 0.26), m["iron"])
    b.hit((7.68, Y_PLAT + 0.48, -0.57), (0.96, 0.96, 0.72))

    # --- 6. Free-Standing Blank Railway Halt Running-In Nameboard (`sign_panel`, 2.40 x 0.66 m) ---
    # Placed on rear platform fence line west of ramp landing (x = -7.88..-5.32 m), clear of landing & lamp
    SB_XC = -6.60
    SB_Z = PLAT_Z0 + 0.16
    for spx in (SB_XC - 1.12, SB_XC + 1.12):
        b.box((spx, Y_PLAT + 1.15, SB_Z), (0.10, 2.30, 0.10), m["iron"])
        b.box((spx, Y_PLAT + 2.34, SB_Z), (0.14, 0.10, 0.14), m["iron"])
    # Outer dark-iron frame & cream border, blank sign_panel on +Z and -Z (visible from track & road)
    b.box((SB_XC, Y_PLAT + 1.72, SB_Z), (2.56, 0.80, 0.08), m["iron"])
    b.box((SB_XC, Y_PLAT + 1.72, SB_Z), (2.48, 0.73, 0.095), m["cream"])
    b.box((SB_XC, Y_PLAT + 1.72, SB_Z + 0.04), (2.40, 0.66, 0.04), m["sign_panel"])
    b.box((SB_XC, Y_PLAT + 1.72, SB_Z - 0.04), (2.40, 0.66, 0.04), m["sign_panel"])

    # --- 7. Platform Back & End Safety Fences (Keeping Ramp Landing Opening & Trackside Edge Clear) ---
    # Rear -Z fence west of upper landing (x = -8.32..-5.20 m)
    add_iron_fence(b, -8.32, LAND_X0, PLAT_Z0 + 0.06, Y_PLAT, 1.04, m["iron"])
    # Rear -Z fence between shelter and lockup (x = +3.60..+4.65 m)
    add_iron_fence(b, SH_X1, LK_X0, PLAT_Z0 + 0.06, Y_PLAT, 1.04, m["iron"])
    # Rear -Z fence east of lockup (x = +6.95..+8.32 m)
    add_iron_fence(b, LK_X1, 8.32, PLAT_Z0 + 0.06, Y_PLAT, 1.04, m["iron"])
    # East end return fence (x = +8.32 m, z = -1.14..+1.70 m)
    add_iron_fence(b, -1.14, 1.70, 8.32, Y_PLAT, 1.04, m["iron"], along_z=True)
    # West end short return north of stair (x = -8.40 m, z = +1.30..+1.76 m), aligned with stair handrail height
    add_iron_fence(b, ST_Z1 + 0.10, 1.76, -8.40, Y_PLAT, 0.92, m["iron"], along_z=True)

    # --- 8. Three Gooseneck Railway Platform Lamp Standards ---
    # Spaced cleanly outside shelter roof overhangs (roof spans x = -3.10..+3.90 m) and clear of running-in board
    for lx in (-8.16, -3.40, 4.24):
        add_lamp_post(b, lx, PLAT_Z0 + 0.24, Y_PLAT, m)

    # --- 9. Finalize, Export & Previews ---
    notes = (
        "Standing List Round 20 (3/4): Old Hole Halt (`stanehollow_old_hole_halt`, ~20.00 x 5.33 x 4.75 m, "
        "+Z trackside front, 2 parts `stanehollow_old_hole_halt` + `solid-colonly`, role `sign_panel`). "
        "Converted quarry stone-loading siding on the Old Hole branch: 16.80 m coursed quarry-limestone "
        "platform with dressed overhanging coping & PROWAG safety-yellow tactile track edge, full rear "
        "1:12 quarry-stone ramp with iron handrails, west 6-step stone stair, 3-sided timber-and-corrugated-tin "
        "waiting shelter with lookout sidelights & oak bench, corrugated-tin lamp/tool crib, leftover dressed "
        "ashlar blocks on timber skids, 3 gooseneck platform lamps, and blank running-in/fascia/timetable signs."
    )
    record = oc.export("stanehollow_old_hole_halt", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    oc.preview("stanehollow_old_hole_halt", record["size_m"],
               shots=(("front", 32, 16), ("back", 212, 16)),
               middle=bl((-0.20, 2.10, -0.20)))
    print(f"Built stanehollow_old_hole_halt: {record['triangles']} tris, size_m={record['size_m']}")


if __name__ == "__main__":
    build()
