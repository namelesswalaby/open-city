"""Standing List Round 22 (4/4, Oxgate): 1912 Neighborhood Corner Bar & Flat (`oxgate_corner_bar`).

Design sheet: `staging/gemini/design_oxgate_corner_bar.md`.
Canonical lore (`docs/towns/oxgate.md:54`): Classic Midwest brick chamfered-corner neighborhood
tavern and upstairs barkeeper's flat serving Oxgate's residential grid — featuring a 45-degree
open step-free corner entrance (+X/+Z), projecting vertical diagonal corner blade sign (`sign_panel`),
cantilevered 2nd-floor emerald corner bay window with copper cap, pressed-tin bracketed cornice,
stepped corner brick parapet, +Z and +X storefront fascia `sign_panel`s, rear alley cellar keg
bulkhead & stainless kegs, and a walkable tavern interior with mahogany bar, barstools, booths &
green-felt pool table.

Key dimensions:
  - Overall: ~14.50 m wide (x = -6.80..+7.70 m) x 11.40 m deep (z = -5.60..+5.80 m)
    x 8.70 m tall to stepped corner brick parapet & chimney.
  - Main corner block: 13.20 x 10.00 m (x = -6.60..+6.60 m, z = -5.00..+5.00 m), chamfered
    at +X/+Z from (4.20, 5.00) to (6.60, 2.60), cornice y = 7.95 m, corner parapet y = 8.65 m.
  - Step-free access: open 1.50 x 2.35 m 45-deg corner doorway (+X/+Z) & open 1.24 x 2.24 m
    rear alley doorway (-Z).
  - Two parts: `oxgate_corner_bar` + `solid-colonly`.

Run with:  python3 art/build.py oxgate_corner_bar
Writes mods/base/models/oxgate_corner_bar.glb and art/data/oxgate_corner_bar.json.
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
    "brick": "#8d4335",          # rich 1912 Midwest red-clay pressed brick
    "limestone": "#cfc8b8",      # Indiana-limestone belt course, lintels, sills & parapet coping
    "tavern_green": "#1e4435",   # heritage deep-emerald tavern woodwork, bay window & sign frames
    "cornice_bronze": "#3a3834", # dark painted pressed-tin roof cornice & storefront trim
    "copper": "#4e7c6d",         # verdigris weathered copper cap over corner oriel bay window
    "gold": "#cfa042",           # brass bar footrail, beer tap tower & neon-cabinet accent trim
    "mahogany": "#5b3222",       # polished dark mahogany bar counter, back bar & booth wood
    "vinyl_red": "#8f2b26",      # classic red-vinyl tavern barstools & cushioned booths
    "felt_green": "#2b6f44",     # billiard-green pool table felt
    "floor_oak": "#5c4330",      # dark worn oak tavern floorboards
    "concrete": "#929089",       # flush corner entry apron & rear alley landing
    "roof": "#55595e",           # flat built-up commercial roof membrane
    "chrome": "#c4cbd0",         # barstool stems & stacked stainless alley beer kegs
    "iron": "#282c30",           # cast-iron storefront pilasters, brackets & cellar keg hatch
    "glass": "#80a2ad",          # 2nd-floor apartment sashes & back-bar mirror
    "glass_amber": "#c79e5e",    # warm amber-glowing tavern storefront transom panes
    "lamp": "#f9e8a8",           # back-bar shelf glow, booth pendants & pool-table shade
    "sign_panel": "#f4efe2",     # blank 45-deg corner blade & +Z/+X storefront fascia signs
}

X0, X1 = -6.60, 6.60             # 13.20 m main width
Z0, Z1 = -5.00, 5.00             # 10.00 m main depth
CHAM = 2.40                      # 45-deg chamfer cut on +X/+Z corner: (4.20, 5.00) to (6.60, 2.60)
WT = 0.34                        # heavy brick masonry wall thickness
H_G = 3.95                       # ground-floor tavern storefront height (under limestone belt)
H_TOP = 7.90                     # 2nd-floor brick roof parapet height


def add_prism_xz_y(b, pts_xz, y0, y1, mat):
    """Extrude a 2D (x, z) polygon vertically along Y from y0 to y1."""
    rb = [b.seen._v(*bl((px, y0, pz))) for px, pz in pts_xz]
    rt = [b.seen._v(*bl((px, y1, pz))) for px, pz in pts_xz]
    slot = b.seen._slot(mat)
    b.seen.bm.faces.new(list(reversed(rb))).material_index = slot
    b.seen.bm.faces.new(rt).material_index = slot
    n = len(pts_xz)
    for i in range(n):
        j = (i + 1) % n
        b.seen.bm.faces.new([rb[i], rb[j], rt[j], rt[i]]).material_index = slot


def add_rot_box(b, cx, cy, cz, sx, sy, sz, deg_y, mat):
    """Box centered at (cx, cy, cz) rotated deg_y degrees around vertical Y axis."""
    rad = math.radians(deg_y)
    ca, sa = math.cos(rad), math.sin(rad)
    hx, hz = sx * 0.5, sz * 0.5
    local = [(-hx, -hz), (hx, -hz), (hx, hz), (-hx, hz)]
    pts_xz = [(cx + lx * ca - lz * sa, cz + lx * sa + lz * ca) for lx, lz in local]
    add_prism_xz_y(b, pts_xz, cy - sy * 0.5, cy + sy * 0.5, mat)


def add_upper_window_z(b, cx, cy, z_face, nz, m, w=1.08, h=1.82):
    """1912 2nd-floor flat brick window on +Z or -Z with Indiana-limestone keystoned lintel & sill."""
    b.box((cx, cy, z_face + nz * 0.025), (w, h, 0.05), m["glass"])
    b.box((cx, cy + h * 0.5 + 0.13, z_face + nz * 0.055), (w + 0.34, 0.24, 0.14), m["limestone"])
    b.box((cx, cy + h * 0.5 + 0.16, z_face + nz * 0.075), (0.28, 0.32, 0.14), m["limestone"])  # keystone
    b.box((cx, cy - h * 0.5 - 0.07, z_face + nz * 0.075), (w + 0.26, 0.14, 0.16), m["limestone"])
    for sx in (-1.0, 1.0):
        b.box((cx + sx * (w * 0.5 + 0.03), cy, z_face + nz * 0.04), (0.07, h + 0.04, 0.08), m["tavern_green"])
    b.box((cx, cy, z_face + nz * 0.055), (w, 0.055, 0.04), m["tavern_green"])
    b.box((cx, cy, z_face + nz * 0.055), (0.045, h, 0.04), m["tavern_green"])


def add_upper_window_x(b, x_face, nx, cy, cz, m, w=1.08, h=1.82):
    """1912 2nd-floor flat brick window on +X or -X with limestone lintel & sill."""
    b.box((x_face + nx * 0.025, cy, cz), (0.05, h, w), m["glass"])
    b.box((x_face + nx * 0.055, cy + h * 0.5 + 0.13, cz), (0.14, 0.24, w + 0.34), m["limestone"])
    b.box((x_face + nx * 0.075, cy + h * 0.5 + 0.16, cz), (0.14, 0.32, 0.28), m["limestone"])
    b.box((x_face + nx * 0.075, cy - h * 0.5 - 0.07, cz), (0.16, 0.14, w + 0.26), m["limestone"])
    for sz in (-1.0, 1.0):
        b.box((x_face + nx * 0.04, cy, cz + sz * (w * 0.5 + 0.03)), (0.08, h + 0.04, 0.07), m["tavern_green"])
    b.box((x_face + nx * 0.055, cy, cz), (0.04, 0.055, w), m["tavern_green"])
    b.box((x_face + nx * 0.055, cy, cz), (0.04, h, 0.045), m["tavern_green"])


def build():
    oc.reset()
    m = {}
    for role, col in COLOURS.items():
        if role in ("glass", "glass_amber", "lamp", "gold", "chrome"):
            rough = 0.20
        elif role in ("tavern_green", "mahogany", "vinyl_red", "cornice_bronze", "sign_panel"):
            rough = 0.45
        else:
            rough = 0.86
        m[role] = oc.mat(role, col, rough=rough)

    b = Build("oxgate_corner_bar", solid_name="solid-colonly")
    b.first = m["brick"]

    # --- 1. Chamfered Floor Slab, Corner Sidewalk Apron & Rear Alley Landing ---
    # 5-corner chamfered footprint polygon in XZ
    POLY_FLOOR = [(X0, Z0), (X1, Z0), (X1, Z1 - CHAM), (X1 - CHAM, Z1), (X0, Z1)]
    add_prism_xz_y(b, POLY_FLOOR, 0.0, 0.04, m["floor_oak"])
    # Flush corner entry concrete apron filling outside the 45-deg chamfer + alley pad
    add_prism_xz_y(b, [(X1 - CHAM - 0.20, Z1 + 0.30), (X1 + 0.30, Z1 + 0.30),
                       (X1 + 0.30, Z1 - CHAM - 0.20), (X1, Z1 - CHAM), (X1 - CHAM, Z1)], 0.0, 0.038, m["concrete"])
    b.box((-4.20, 0.02, Z0 - 0.55), (2.40, 0.04, 1.10), m["concrete"])
    b.hit((0.0, 0.02, 0.0), (X1 - X0 + 0.60, 0.04, Z1 - Z0 + 1.20))

    # --- 2. Ground-Floor Storefronts (+Z, +X, 45-deg Chamfered Corner Entrance) & Solid Brick -X/-Z ---
    # Front (+Z, x = -6.60..+4.20 m, z = +5.00 m): emerald tavern wainscot, amber glass windows & cast-iron pilasters
    FZ = Z1 - WT * 0.5
    b.box((-6.25, H_G * 0.5, FZ), (0.70, H_G, WT), m["brick"])      # west corner brick pier
    b.box((3.85, H_G * 0.5, FZ), (0.70, H_G, WT), m["brick"])       # chamfer-left brick pier
    # Emerald wood bulkhead (y = 0..0.92 m) + tavern glass (0.92..2.55 m) + amber transom (2.55..3.15 m) + header
    b.box((-1.20, 0.46, FZ), (9.40, 0.92, WT), m["tavern_green"])
    b.box((-1.20, 1.74, FZ), (9.34, 1.64, 0.08), m["glass"])
    b.box((-1.20, 2.86, FZ), (9.34, 0.60, 0.08), m["glass_amber"])
    b.box((-1.20, 3.56, FZ), (9.40, 0.78, WT), m["tavern_green"])
    for px_p in (-5.88, -3.55, -1.20, 1.15, 3.48):
        b.box((px_p, 1.98, Z1 - 0.04), (0.14, 3.92, 0.18), m["iron"])
    b.box((-1.20, 2.55, Z1 - 0.04), (9.50, 0.10, 0.18), m["iron"])
    b.box((-1.20, 0.94, Z1 + 0.02), (9.50, 0.08, 0.36), m["limestone"])
    b.hit((-1.20, H_G * 0.5, FZ), (10.80, H_G, WT + 0.06))

    # East Side-Street (+X, z = -5.00..+2.60 m, x = +6.60 m): matching emerald tavern storefront!
    EX = X1 - WT * 0.5
    b.box((EX, H_G * 0.5, -4.60), (WT, H_G, 0.80), m["brick"])      # rear-east brick pier
    b.box((EX, H_G * 0.5, 2.25), (WT, H_G, 0.70), m["brick"])       # chamfer-right brick pier
    b.box((EX, 0.46, -1.15), (WT, 0.92, 6.10), m["tavern_green"])
    b.box((EX, 1.74, -1.15), (0.08, 1.64, 6.04), m["glass"])
    b.box((EX, 2.86, -1.15), (0.08, 0.60, 6.04), m["glass_amber"])
    b.box((EX, 3.56, -1.15), (WT, 0.78, 6.10), m["tavern_green"])
    for pz_p in (-4.18, -2.16, -0.14, 1.88):
        b.box((X1 - 0.04, 1.98, pz_p), (0.18, 3.92, 0.14), m["iron"])
    b.box((X1 - 0.04, 2.55, -1.15), (0.18, 0.10, 6.20), m["iron"])
    b.box((X1 + 0.02, 0.94, -1.15), (0.36, 0.08, 6.20), m["limestone"])
    b.hit((EX, H_G * 0.5, -1.20), (WT + 0.06, H_G, 7.60))

    # 45-Degree Chamfered Corner Entrance (+X/+Z, from (4.20, 5.00) to (6.60, 2.60), center = (5.40, 3.80), length 3.394 m)
    # Open step-free 1.56 m wide x 2.36 m tall tavern doorway right on the 45-deg corner!
    CH_CX, CH_CZ = 5.40, 3.80
    # Flanking emerald corner jamb piers (0.92 m each side of 1.56 m open door) rotated +45 deg around Y
    # Tangent vector along chamfer from (4.2,5.0) to (6.6,2.6) is (+0.707, -0.707) -> deg_y = +45 (x*cos - z*sin)
    # Wait: verify add_rot_box(deg_y = 45): lx -> (+0.707, +0.707)! We want tangent (+0.707, -0.707), so deg_y = -45!
    for off in (-1.24, 1.24):
        px = CH_CX + off * 0.7071
        pz = CH_CZ - off * 0.7071
        add_rot_box(b, px, H_G * 0.5, pz, 0.96, H_G, WT, -45.0, m["tavern_green"])
        b.hit((px, H_G * 0.5, pz), (0.72, H_G, 0.72))
    # Amber transom & header beam above the 1.56 x 2.36 m open corner doorway
    add_rot_box(b, CH_CX, 2.74, CH_CZ, 1.62, 0.72, 0.08, -45.0, m["glass_amber"])
    add_rot_box(b, CH_CX, 2.38, CH_CZ, 1.72, 0.10, 0.24, -45.0, m["iron"])
    add_rot_box(b, CH_CX, 3.52, CH_CZ, 1.72, 0.86, WT, -45.0, m["tavern_green"])

    # West (-X) solid red-brick wall + Rear (-Z) alley brick wall with open 1.24 x 2.24 m rear exit at x = -4.20 m
    WX = X0 + WT * 0.5
    b.box((WX, H_TOP * 0.5, 0.0), (WT, H_TOP, Z1 - Z0), m["brick"])
    b.hit((WX, H_TOP * 0.5, 0.0), (WT + 0.06, H_TOP, Z1 - Z0))

    RZ = Z0 + WT * 0.5
    RDX, RDW, RDH = -4.20, 1.24, 2.24
    b.box(((X0 + (RDX - RDW * 0.5)) * 0.5, H_TOP * 0.5, RZ), ((RDX - RDW * 0.5) - X0, H_TOP, WT), m["brick"])
    b.box((((RDX + RDW * 0.5) + X1) * 0.5, H_TOP * 0.5, RZ), (X1 - (RDX + RDW * 0.5), H_TOP, WT), m["brick"])
    b.box((RDX, RDH + (H_TOP - RDH) * 0.5, RZ), (RDW + 0.04, H_TOP - RDH, WT), m["brick"])
    b.hit(((X0 + (RDX - RDW * 0.5)) * 0.5, H_TOP * 0.5, RZ), ((RDX - RDW * 0.5) - X0, H_TOP, WT + 0.06))
    b.hit((((RDX + RDW * 0.5) + X1) * 0.5, H_TOP * 0.5, RZ), (X1 - (RDX + RDW * 0.5), H_TOP, WT + 0.06))
    # Rear steel door frame, open door leaf & rain hood
    b.box((RDX, RDH + 0.06, Z0), (RDW + 0.16, 0.12, 0.36), m["iron"])
    b.box((RDX - RDW * 0.5 + 0.06, RDH * 0.5, Z0 - 0.54), (0.06, RDH - 0.06, 1.02), m["tavern_green"])
    b.box((RDX, RDH + 0.32, Z0 - 0.44), (1.84, 0.10, 0.90), m["cornice_bronze"])

    # --- 3. Second-Floor Red-Brick Flat, Indiana-Limestone Belt, Pressed-Tin Cornice & Corner Bay Window ---
    H_2 = H_TOP - H_G  # 3.95 m 2nd-floor height
    # 2nd-floor +Z, +X, and chamfered brick walls (y = 3.95..7.90 m)
    b.box((-1.20, H_G + H_2 * 0.5, FZ), (10.80, H_2, WT), m["brick"])
    b.box((EX, H_G + H_2 * 0.5, -1.20), (WT, H_2, 7.60), m["brick"])
    add_rot_box(b, CH_CX, H_G + H_2 * 0.5, CH_CZ, 3.44, H_2, WT, -45.0, m["brick"])

    # Continuous Indiana-Limestone stringcourse belt & pressed-tin storefront cornice at y = 3.95 m
    POLY_BELT = [(X0 - 0.10, Z0 - 0.10), (X1 + 0.10, Z0 - 0.10),
                 (X1 + 0.10, Z1 - CHAM + 0.06), (X1 - CHAM + 0.06, Z1 + 0.10), (X0 - 0.10, Z1 + 0.10)]
    add_prism_xz_y(b, POLY_BELT, H_G - 0.12, H_G + 0.12, m["limestone"])
    # Bold bracketed dark-bronze pressed-tin roof cornice (y = 7.65..8.12 m)
    POLY_CORN = [(X0 - 0.26, Z0 - 0.10), (X1 + 0.26, Z0 - 0.10),
                 (X1 + 0.26, Z1 - CHAM + 0.16), (X1 - CHAM + 0.16, Z1 + 0.26), (X0 - 0.26, Z1 + 0.26)]
    add_prism_xz_y(b, POLY_CORN, H_TOP - 0.20, H_TOP + 0.18, m["cornice_bronze"])
    add_prism_xz_y(b, POLY_BELT, H_TOP + 0.18, H_TOP + 0.28, m["limestone"])
    # Stepped historic corner brick parapet crest above chamfered corner (y = 8.18..8.68 m)
    add_rot_box(b, CH_CX, H_TOP + 0.44, CH_CZ, 3.48, 0.56, 0.36, -45.0, m["brick"])
    add_rot_box(b, CH_CX, H_TOP + 0.74, CH_CZ, 3.60, 0.10, 0.44, -45.0, m["limestone"])
    # Roof slab & 2nd-floor interior ceiling slab (closing upward view inside tavern)
    add_prism_xz_y(b, POLY_FLOOR, H_TOP - 0.35, H_TOP - 0.10, m["roof"])
    add_prism_xz_y(b, POLY_FLOOR, H_G - 0.22, H_G - 0.04, m["mahogany"])

    # Cantilevered 2nd-Floor Emerald Corner Oriel Bay Window over the 45-deg Entrance (y = 4.35..7.25 m)
    # Projects 0.78 m diagonally outward (+X/+Z) from (5.40, 3.80) -> center at (5.76, 4.16)
    BAY_CX, BAY_CZ = CH_CX + 0.36, CH_CZ + 0.36
    add_rot_box(b, BAY_CX, 5.75, BAY_CZ, 2.30, 2.76, 0.92, -45.0, m["tavern_green"])
    add_rot_box(b, BAY_CX + 0.20, 5.80, BAY_CZ + 0.20, 1.76, 1.62, 0.44, -45.0, m["glass"])  # bay panes
    add_rot_box(b, BAY_CX, 4.34, BAY_CZ, 2.42, 0.18, 1.02, -45.0, m["cornice_bronze"])       # corbel base
    add_rot_box(b, BAY_CX, 7.22, BAY_CZ, 2.54, 0.22, 1.12, -45.0, m["copper"])               # verdigris copper cap!

    # 2nd-Floor Keystoned Brick Flat Windows (+Z, +X, -Z, -X)
    for wx_u in (-4.80, -2.20, 0.40, 2.75):
        add_upper_window_z(b, wx_u, 5.82, Z1, 1.0, m)
    for wz_u in (-3.40, -1.10, 1.15):
        add_upper_window_x(b, X1, 1.0, 5.82, wz_u, m)
    for wx_r in (-4.20, -1.20, 1.80, 4.50):
        add_upper_window_z(b, wx_r, 5.82, Z0, -1.0, m)
    for wz_w in (-2.40, 0.20, 2.80):
        add_upper_window_x(b, X0, -1.0, 5.82, wz_w, m)

    # --- 4. Blank Tavern Signs (`sign_panel`): Vertical Corner Blade + Two Storefront Fascias ---
    # Projecting Vertical Neon-Style Corner Blade Sign (`sign_panel`, 0.78 x 2.74 m double-sided)
    # Mounted cleanly on the +Z chamfer-corner brick pier (x = 4.02, z = +5.72) clear of the emerald bay window!
    BL_X, BL_Z = 4.02, Z1 + 0.74
    for by in (4.55, 6.75):
        b.box((BL_X, by, Z1 + 0.42), (0.08, 0.08, 0.86), m["iron"])
    b.box((BL_X, 5.65, BL_Z), (0.22, 3.00, 0.96), m["tavern_green"])
    b.box((BL_X, 5.65, BL_Z), (0.14, 3.08, 1.04), m["gold"])
    # Double-sided blank sign_panels on -X and +X faces (readable down the street in both directions!)
    for side in (-1.0, 1.0):
        b.box((BL_X + side * 0.115, 5.65, BL_Z), (0.04, 2.74, 0.78), m["sign_panel"])

    # +Z Storefront Fascia Blank Signboard (`sign_panel`, 5.60 x 0.54 m)
    b.box((-1.20, 3.52, Z1 + 0.06), (5.80, 0.66, 0.09), m["gold"])
    b.box((-1.20, 3.52, Z1 + 0.10), (5.60, 0.54, 0.04), m["sign_panel"])
    # +X Side-Street Storefront Fascia Blank Signboard (`sign_panel`, 4.20 x 0.54 m)
    b.box((X1 + 0.06, 3.52, -1.15), (0.09, 0.66, 4.40), m["gold"])
    b.box((X1 + 0.10, 3.52, -1.15), (0.04, 0.54, 4.20), m["sign_panel"])

    # --- 5. Rear Alley Delivery Details (-Z): Brick Chimney, Cellar Keg Bulkhead & Stainless Beer Kegs ---
    # Brick tavern hearth chimney rising on rear-west wall (top y = 8.70 m)
    b.box((-6.20, 4.35, Z0 - 0.24), (0.94, 8.60, 0.62), m["brick"])
    b.box((-6.20, 8.68, Z0 - 0.24), (1.06, 0.12, 0.74), m["limestone"])
    # Slanted painted-steel cellar keg delivery bulkhead doors (-Z alley, x = +1.80 m)
    b.box((1.80, 0.34, Z0 - 0.72), (1.84, 0.68, 1.44), m["iron"])
    b.hit((1.80, 0.36, Z0 - 0.72), (1.88, 0.72, 1.48))
    # Stacked stainless-steel beer kegs parked neatly beside alley bulkhead (x = +3.60..+4.70 m)
    for kx, kz, ky in ((3.55, Z0 - 0.45, 0.32), (4.15, Z0 - 0.45, 0.32), (3.85, Z0 - 0.45, 0.92)):
        b.box((kx, ky, kz), (0.44, 0.60, 0.44), m["chrome"])
        b.box((kx, ky + 0.16, kz), (0.47, 0.05, 0.47), m["iron"])
        b.box((kx, ky - 0.16, kz), (0.47, 0.05, 0.47), m["iron"])

    # --- 6. Walkable Neighborhood Tavern Interior (Mahogany Bar, Barstools, Booths & Pool Table) ---
    # Long Mahogany Front Bar (x = -5.40..+0.80 m, z = -1.65 m) with brass footrail & chrome beer taps
    b.box((-2.30, 0.56, -1.65), (6.20, 1.04, 0.64), m["mahogany"])
    b.box((-2.30, 1.12, -1.65), (6.36, 0.09, 0.80), m["mahogany"])
    b.box((-2.30, 0.20, -1.24), (6.10, 0.06, 0.06), m["gold"])     # classic brass bar footrail!
    for tx in (-3.60, -1.00):
        b.box((tx, 1.38, -1.65), (0.18, 0.44, 0.18), m["gold"])    # brass beer-tap drafts
    b.hit((-2.30, 0.58, -1.65), (6.36, 1.16, 0.84))
    # Back-Bar Mahogany Mirror Cabinet & Illuminated Warm Amber Liquor Shelves against rear wall (z = -4.25 m)
    b.box((-2.30, 1.36, -4.35), (5.80, 2.64, 0.56), m["mahogany"])
    b.box((-2.30, 1.92, -4.05), (4.80, 1.18, 0.05), m["glass"])
    b.box((-2.30, 1.38, -4.02), (4.60, 0.08, 0.16), m["lamp"])     # backlit amber liquor glow
    # Six Red-Vinyl & Chrome Barstools lined along the front of the bar
    for sx_st in (-4.80, -3.80, -2.80, -1.80, -0.80, 0.20):
        b.box((sx_st, 0.40, -0.82), (0.09, 0.72, 0.09), m["chrome"])
        b.box((sx_st, 0.07, -0.82), (0.36, 0.06, 0.36), m["chrome"])
        b.box((sx_st, 0.79, -0.82), (0.38, 0.10, 0.38), m["vinyl_red"])

    # Three Cozy Red-Vinyl & Mahogany Tavern Booths along the sunny +Z front window wall (z = +3.90 m)
    for bx in (-4.50, -1.80, 0.90):
        b.box((bx, 0.74, 3.88), (0.86, 0.08, 1.24), m["mahogany"])  # booth table
        b.box((bx, 0.38, 3.88), (0.14, 0.68, 0.14), m["iron"])
        for side_x in (-0.82, 0.82):
            b.box((bx + side_x, 0.44, 3.88), (0.52, 0.14, 1.24), m["vinyl_red"])
            b.box((bx + side_x + (0.22 if side_x > 0 else -0.22), 0.76, 3.88), (0.14, 0.72, 1.24), m["mahogany"])
        b.box((bx, 2.55, 3.88), (0.28, 0.22, 0.28), m["lamp"])      # warm booth pendant lamp
        b.hit((bx, 0.56, 3.88), (2.20, 1.12, 1.32))

    # Classic Green-Felt Neighborhood Pool Table in rear-east parlor (x = +3.50, z = -2.20 m) + hanging pool light
    PT_X, PT_Z = 3.55, -2.25
    b.box((PT_X, 0.78, PT_Z), (2.44, 0.24, 1.36), m["mahogany"])
    b.box((PT_X, 0.91, PT_Z), (2.22, 0.04, 1.14), m["felt_green"])
    for lx in (-0.98, 0.98):
        for lz in (-0.48, 0.48):
            b.box((PT_X + lx, 0.38, PT_Z + lz), (0.16, 0.72, 0.16), m["mahogany"])
    b.box((PT_X, 2.50, PT_Z), (1.36, 0.22, 0.38), m["tavern_green"])  # hanging Tiffany pool-table lamp hood
    b.box((PT_X, 2.36, PT_Z), (1.24, 0.06, 0.28), m["lamp"])
    b.hit((PT_X, 0.48, PT_Z), (2.48, 0.96, 1.40))

    # --- 7. Export & Previews ---
    notes = (
        "Standing List Round 22 (4/4): 1912 Oxgate Neighborhood Corner Bar & Flat (`oxgate_corner_bar`, "
        "~14.50 x 11.40 x 8.70 m, +X/+Z 45-deg chamfered corner front, 2 parts `oxgate_corner_bar` + "
        "`solid-colonly`, role `sign_panel`). Classic Midwest two-storey red-brick & Indiana-limestone "
        "residential corner tavern with a step-free 45-deg open corner entrance, cantilevered 2nd-floor "
        "emerald-wood & copper-capped corner oriel bay window, projecting vertical 45-deg corner blade "
        "sign (`sign_panel`), pressed-tin bracketed roof cornice, stepped corner parapet, +Z/+X blank "
        "storefront fascia `sign_panel`s, rear alley cellar keg bulkhead & stacked stainless kegs, and "
        "a walkable dark-oak tavern interior with 6.2 m mahogany bar, brass footrail, 6 red-vinyl "
        "barstools, 3 cozy booths & green-felt neighborhood pool table."
    )
    record = oc.export("oxgate_corner_bar", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    oc.preview("oxgate_corner_bar", record["size_m"],
               shots=(("front", 38, 16), ("back", 218, 16)),
               middle=bl((0.20, 3.80, 0.0)))
    print(f"Built oxgate_corner_bar: {record['triangles']} tris, size_m={record['size_m']}")


if __name__ == "__main__":
    build()
