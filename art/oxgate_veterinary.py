"""Standing List Round 18 (4/4, Oxgate): 1952 County Veterinary Clinic & Large-Animal Barn (`oxgate_veterinary`).

Design sheet: `staging/gemini/design_oxgate_veterinary.md`.
Canonical lore (`mods/base/lore/city.md:675-689`, `docs/towns/oxgate.md`): Mid-century brick-and-block
veterinary clinic joined directly to a tall white-timber drive-through large-animal examination barn
serving Oxgate's Yard End cattle market, fairgrounds, and surrounding farms.

Key dimensions:
  - Overall: ~19.40 m wide (x = -9.60..+9.60) x 12.80 m deep (z = -5.80..+7.00) x 8.95 m tall to cupola.
  - West Clinic Wing (x = -9.60..-0.60, z = -5.40..+5.40): cream cinderblock over red-brick wainscot,
    projecting teal-fascia +Z canopy, step-free open +Z/-Z doors & interior passage into barn, waiting
    lobby with reception counter, benches & stainless exam table, plus blank canopy & roadside sign boards.
  - East Large-Animal Barn (x = -0.60..+8.60, z = -5.40..+5.40): white vertical timber siding over concrete
    curb, tall galvanized standing-seam gable roof with louvered cupola, wide 3.80 x 3.40 m drive-through
    +Z/-Z trailer portals flanked by swung-open X-braced teal barn doors, steel livestock exam squeeze
    chute & pen rails inside, outdoor tie rail on east flank, and high-bay hanging lamps.
  - Two parts: `oxgate_veterinary` + `solid-colonly`.

Run with:  python3 art/build.py oxgate_veterinary
Writes mods/base/models/oxgate_veterinary.glb and art/data/oxgate_veterinary.json.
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
    "brick": "#8d4335",         # Midwest red-brick lower clinic wainscot
    "block": "#e5dfd0",         # 1952 cream-painted cinderblock clinic upper walls
    "barn_wall": "#eceae2",     # crisp white vertical timber large-animal barn siding
    "concrete": "#9c9a92",      # foundation curb, barn floor & exterior apron
    "terrazzo": "#cfc9bc",      # washable clinic lobby & exam room floor
    "teal": "#265c5a",          # signature 1950s clinic canopy fascia, window trim & barn doors
    "roof_clinic": "#45484c",   # dark asphalt shingle low-pitch clinic roof
    "roof_barn": "#949ca2",     # galvanized standing-seam barn roof & cupola cap
    "steel": "#6a7279",         # galvanized livestock chute rails, canopy posts & exam table
    "oak": "#735032",           # clinic reception counter & waiting benches
    "glass": "#8db0b8",         # aluminum-framed clinic storefront & barn transom windows
    "lamp": "#f5e8ba",          # interior clinic diffusers & barn high-bay lamps
    "sign_panel": "#f4efe2",    # blank clinic canopy fascia & roadside sign boards (no text)
}

Z_BACK = -5.40
Z_FRONT = 5.40
CX0, CX1 = -9.60, -0.60      # west clinic wing (9.00 m wide)
BX0, BX1 = -0.60, 8.60       # east large-animal barn (9.20 m wide)
WT = 0.28


def add_gable_roof_z(b, x0, x1, z0, z1, y_eave, y_ridge, overhang_x, thick, mat):
    """Pitched gable roof with ridge running along Z from z0 to z1, centered at x = (x0+x1)/2."""
    xm = (x0 + x1) * 0.5
    half_w = (x1 - x0) * 0.5
    span = half_w + overhang_x
    rise = y_ridge - y_eave
    L = math.hypot(span, rise)
    for sx in (-1.0, 1.0):
        x_in, y_in = xm, y_ridge
        x_out = xm + sx * span
        y_out = y_eave - overhang_x * (rise / span)
        nx = sx * (rise / L) * thick
        ny = (span / L) * thick
        pts = [(x_in, y_in), (x_out, y_out), (x_out + nx, y_out + ny), (x_in + nx, y_in + ny)]
        if sx < 0:
            pts.reverse()
        r0 = [b.seen._v(*bl((px, py, z0))) for px, py in pts]
        r1 = [b.seen._v(*bl((px, py, z1))) for px, py in pts]
        slot = b.seen._slot(mat)
        for i in range(4):
            j = (i + 1) % 4
            f = b.seen.bm.faces.new([r0[i], r0[j], r1[j], r1[i]])
            f.material_index = slot
        f0 = b.seen.bm.faces.new(list(reversed(r0)))
        f0.material_index = slot
        f1 = b.seen.bm.faces.new(r1)
        f1.material_index = slot


def add_gable_tri_z(b, x0, x1, z, y_base, y_ridge, thick, mat):
    """Triangular gable end wall perpendicular to Z spanning [x0..x1]."""
    xm = (x0 + x1) * 0.5
    z0, z1 = z - thick * 0.5, z + thick * 0.5
    pts = [(x0, y_base), (x1, y_base), (xm, y_ridge)]
    r0 = [b.seen._v(*bl((px, py, z0))) for px, py in pts]
    r1 = [b.seen._v(*bl((px, py, z1))) for px, py in pts]
    slot = b.seen._slot(mat)
    f0 = b.seen.bm.faces.new(list(reversed(r0)))
    f0.material_index = slot
    f1 = b.seen.bm.faces.new(r1)
    f1.material_index = slot
    for i in range(3):
        j = (i + 1) % 3
        f = b.seen.bm.faces.new([r0[i], r0[j], r1[j], r1[i]])
        f.material_index = slot


def add_gable_roof_x(b, x0, x1, z0, z1, y_eave, y_ridge, overhang_z, thick, mat):
    """Pitched gable roof with ridge running along X from x0 to x1."""
    zm = (z0 + z1) * 0.5
    half_z = (z1 - z0) * 0.5
    span = half_z + overhang_z
    rise = y_ridge - y_eave
    L = math.hypot(span, rise)
    for sz in (-1.0, 1.0):
        z_in, y_in = zm, y_ridge
        z_out = zm + sz * span
        y_out = y_eave - overhang_z * (rise / span)
        nz = sz * (rise / L) * thick
        ny = (span / L) * thick
        pts = [(z_in, y_in), (z_out, y_out), (z_out + nz, y_out + ny), (z_in + nz, y_in + ny)]
        if sz < 0:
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


def add_gable_tri_x(b, x, z0, z1, y_base, y_ridge, thick, mat):
    """Triangular gable end wall perpendicular to X spanning [z0..z1]."""
    zm = (z0 + z1) * 0.5
    x0, x1 = x - thick * 0.5, x + thick * 0.5
    pts = [(z0, y_base), (z1, y_base), (zm, y_ridge)]
    r0 = [b.seen._v(*bl((x0, py, pz))) for pz, py in pts]
    r1 = [b.seen._v(*bl((x1, py, pz))) for pz, py in pts]
    slot = b.seen._slot(mat)
    f0 = b.seen.bm.faces.new(list(reversed(r0)))
    f0.material_index = slot
    f1 = b.seen.bm.faces.new(r1)
    f1.material_index = slot
    for i in range(3):
        j = (i + 1) % 3
        f = b.seen.bm.faces.new([r0[i], r0[j], r1[j], r1[i]])
        f.material_index = slot


def build():
    oc.reset()
    m = {}
    for role, col in COLOURS.items():
        rough = 0.20 if role in ("glass", "lamp") else (0.42 if role in ("steel", "roof_barn", "sign_panel") else (0.62 if role == "teal" else 0.88))
        m[role] = oc.mat(role, col, rough=rough)

    b = Build("oxgate_veterinary", solid_name="solid-colonly")
    b.first = m["block"]

    # --- 1. Step-Free Terrazzo Clinic Floor & Washable Concrete Barn Floor ---
    b.box(((CX0 + CX1) * 0.5, 0.03, 0.0), (CX1 - CX0, 0.06, Z_FRONT - Z_BACK), m["terrazzo"])
    b.box(((BX0 + BX1) * 0.5, 0.03, 0.0), (BX1 - BX0, 0.06, Z_FRONT - Z_BACK), m["concrete"])
    # Front concrete walkway apron under clinic entry canopy.
    b.box(((CX0 + CX1) * 0.5, 0.025, 6.20), (CX1 - CX0, 0.05, 1.60), m["concrete"])
    b.hit((-0.50, 0.03, 0.40), (18.20, 0.06, 12.40))

    # --- 2. West Clinic Wing (1952 Cream Cinderblock over Red-Brick Wainscot, y = 0 .. 3.85 m) ---
    CH = 3.85
    # West wall (-X = -9.60) with two clinic exam-room windows.
    b.box((CX0 + WT * 0.5, 0.58, 0.0), (WT, 1.16, Z_FRONT - Z_BACK), m["brick"])
    b.box((CX0 + WT * 0.5, 1.19, 0.0), (WT + 0.06, 0.08, Z_FRONT - Z_BACK + 0.06), m["concrete"])
    b.box((CX0 + WT * 0.5, 2.54, 0.0), (WT, CH - 1.23, Z_FRONT - Z_BACK), m["block"])
    b.hit((CX0 + WT * 0.5, CH * 0.5, 0.0), (WT, CH, Z_FRONT - Z_BACK))
    for wz in (-2.20, 1.80):
        b.box((CX0 + WT * 0.5, 2.15, wz), (WT + 0.04, 1.30, 2.10), m["teal"])
        b.box((CX0 + WT * 0.5, 2.15, wz), (WT + 0.08, 1.12, 1.92), m["glass"])

    # Front clinic wall (+Z = +5.40): step-free open 1.80 x 2.30 m double doorway at x = -5.10 + wide display glass.
    CD_X, CD_W, CD_H = -5.10, 1.80, 2.30
    CX_IN = CX1 - WT * 0.5   # stop cleanly at west face of party wall to eliminate seam z-fighting
    for x0, x1 in [(CX0, CD_X - CD_W * 0.5), (CD_X + CD_W * 0.5, CX_IN)]:
        xm, xw = (x0 + x1) * 0.5, x1 - x0
        b.box((xm, 0.58, Z_FRONT - WT * 0.5), (xw, 1.16, WT), m["brick"])
        b.box((xm, 1.19, Z_FRONT - WT * 0.5), (xw + 0.02, 0.08, WT + 0.06), m["concrete"])
        b.box((xm, 2.54, Z_FRONT - WT * 0.5), (xw, CH - 1.23, WT), m["block"])
        b.hit((xm, CH * 0.5, Z_FRONT - WT * 0.5), (xw, CH, WT))
        # Wide waiting-room display window in each flanking panel.
        b.box((xm, 2.12, Z_FRONT - WT * 0.5), (xw - 0.80, 1.48, WT + 0.04), m["teal"])
        b.box((xm, 2.12, Z_FRONT - WT * 0.5), (xw - 0.98, 1.30, WT + 0.08), m["glass"])
    # Transom above clinic front door & teal doorframe.
    b.box((CD_X, (CD_H + CH) * 0.5, Z_FRONT - WT * 0.5), (CD_W, CH - CD_H, WT), m["block"])
    b.box((CD_X, CD_H + 0.06, Z_FRONT - WT * 0.5), (CD_W + 0.24, 0.12, WT + 0.08), m["teal"])
    for sx in (-1.0, 1.0):
        b.box((CD_X + sx * (CD_W * 0.5 + 0.05), CD_H * 0.5, Z_FRONT - WT * 0.5), (0.10, CD_H, WT + 0.08), m["teal"])

    # Rear clinic wall (-Z = -5.40): open 1.20 x 2.20 m staff door at x = -5.10 + exam window.
    for x0, x1 in [(CX0, CD_X - 0.60), (CD_X + 0.60, CX_IN)]:
        xm, xw = (x0 + x1) * 0.5, x1 - x0
        b.box((xm, 0.58, Z_BACK + WT * 0.5), (xw, 1.16, WT), m["brick"])
        b.box((xm, 2.50, Z_BACK + WT * 0.5), (xw, CH - 1.16, WT), m["block"])
        b.hit((xm, CH * 0.5, Z_BACK + WT * 0.5), (xw, CH, WT))
    b.box((CD_X, (2.20 + CH) * 0.5, Z_BACK + WT * 0.5), (1.20, CH - 2.20, WT), m["block"])
    b.box((CD_X, 2.26, Z_BACK + WT * 0.5), (1.40, 0.12, WT + 0.06), m["teal"])
    b.box((-2.60, 2.15, Z_BACK + WT * 0.5), (1.60, 1.20, WT + 0.06), m["glass"])

    # Projecting 1950s Teal-Fascia Clinic Entry Canopy (z = +5.40 .. +7.00 m) & Blank Sign Panels!
    b.box((-5.10, 3.22, 6.20), (8.60, 0.24, 1.60), m["teal"])
    for px in (-9.15, -1.05):
        b.box((px, 1.60, 6.86), (0.12, 3.20, 0.12), m["steel"])
    # Blank framed clinic canopy fascia sign (`sign_panel`, 5.20 x 0.68 m).
    b.box((-5.10, 3.60, 7.02), (5.36, 0.80, 0.06), m["teal"])
    b.box((-5.10, 3.60, 7.045), (5.20, 0.68, 0.04), m["sign_panel"])
    # Freestanding roadside clinic sign on twin steel posts clear of windows (x = -1.65, z = +7.55).
    for sx in (-0.78, 0.78):
        b.box((-1.65 + sx, 1.25, 7.55), (0.08, 2.50, 0.08), m["steel"])
    b.box((-1.65, 2.05, 7.55), (2.06, 1.04, 0.10), m["teal"])
    b.box((-1.65, 2.05, 7.56), (1.90, 0.90, 0.12), m["sign_panel"])

    # Low-pitch overhanging clinic gable roof (ridge along X at y = 5.45 m, meeting barn wall cleanly).
    add_gable_roof_x(b, CX0 - 0.45, CX1 + 0.10, Z_BACK, Z_FRONT, CH, 5.45, 0.50, 0.16, m["roof_clinic"])
    add_gable_tri_x(b, CX0 + WT * 0.5, Z_BACK, Z_FRONT, CH, 5.45, WT, m["block"])

    # --- 3. Party Wall Separating Clinic & Barn (x = -0.60, with 1.40 x 2.25 m interior doorway at z = 0) ---
    b.box((BX0, 2.35, -3.05), (WT, 4.70, 4.70), m["barn_wall"])
    b.box((BX0, 2.35, 3.05), (WT, 4.70, 4.70), m["barn_wall"])
    b.box((BX0, 3.48, 0.0), (WT, 2.45, 1.40), m["barn_wall"])
    b.hit((BX0, 2.35, -3.05), (WT, 4.70, 4.70))
    b.hit((BX0, 2.35, 3.05), (WT, 4.70, 4.70))

    # --- 4. East Large-Animal Examination Barn (White Timber, Galvanized Roof & Louvered Cupola) ---
    BH = 4.70        # tall barn eaves so 3.40 m trailer doors fit effortlessly
    BR = 7.90        # steep barn gable ridge
    PORT_X = 4.00    # center of 3.80 x 3.40 m drive-through portals (+Z and -Z)
    PORT_W, PORT_H = 3.80, 3.40

    # East barn wall (+X = +8.60) with concrete lower curb, 3 high barn windows & exterior steel tie rail.
    b.box((BX1 - WT * 0.5, 0.45, 0.0), (WT, 0.90, Z_FRONT - Z_BACK), m["concrete"])
    b.box((BX1 - WT * 0.5, (0.90 + BH) * 0.5, 0.0), (WT, BH - 0.90, Z_FRONT - Z_BACK), m["barn_wall"])
    b.hit((BX1 - WT * 0.5, BH * 0.5, 0.0), (WT, BH, Z_FRONT - Z_BACK))
    for wz in (-3.20, 0.0, 3.20):
        b.box((BX1 - WT * 0.5, 2.95, wz), (WT + 0.04, 1.04, 1.36), m["teal"])
        b.box((BX1 - WT * 0.5, 2.95, wz), (WT + 0.08, 0.88, 1.20), m["glass"])
    # Outdoor tubular steel livestock hitching/tie rail along east barn flank (x = +9.35 m).
    for tz in (-3.40, 0.0, 3.40):
        b.box((9.35, 0.58, tz), (0.07, 1.16, 0.07), m["steel"])
    b.box((9.35, 1.14, 0.0), (0.07, 0.07, 7.00), m["steel"])

    # Barn Front (+Z) & Rear (-Z) Walls with Open 3.80 x 3.40 m Drive-Through Portals + Swung-Open Doors!
    for sz in (-1.0, 1.0):
        bz = sz * (Z_FRONT - WT * 0.5)
        for x0, x1 in [(BX0, PORT_X - PORT_W * 0.5), (PORT_X + PORT_W * 0.5, BX1)]:
            xm, xw = (x0 + x1) * 0.5, x1 - x0
            b.box((xm, 0.45, bz), (xw, 0.90, WT), m["concrete"])
            b.box((xm, (0.90 + BH) * 0.5, bz), (xw, BH - 0.90, WT), m["barn_wall"])
            b.hit((xm, BH * 0.5, bz), (xw, BH, WT))
        # Header above 3.40 m portal & teal doorframe trim.
        b.box((PORT_X, (PORT_H + BH) * 0.5, bz), (PORT_W, BH - PORT_H, WT), m["barn_wall"])
        b.box((PORT_X, PORT_H + 0.08, bz), (PORT_W + 0.30, 0.16, WT + 0.08), m["teal"])
        # Gable triangle above barn eaves (y = 4.70 .. 7.90 m) + hayloft vent window.
        add_gable_tri_z(b, BX0, BX1, bz, BH, BR, WT, m["barn_wall"])
        b.box((PORT_X, 6.10, bz), (1.40, 1.10, WT + 0.06), m["teal"])
        b.box((PORT_X, 6.10, bz), (1.20, 0.92, WT + 0.09), m["glass"])
        # Swung-open X-braced teal barn doors folded cleanly back against flanking front/rear walls!
        for sx in (-1.0, 1.0):
            dx = PORT_X + sx * (PORT_W * 0.5 + 0.92)
            b.box((dx, PORT_H * 0.5, bz + sz * 0.18), (1.76, PORT_H - 0.06, 0.07), m["teal"])
            # Crisp white diagonal X-brace rails on each open barn door.
            b.beam((dx - 0.78, 0.18, bz + sz * 0.22), (dx + 0.78, PORT_H - 0.22, bz + sz * 0.22), 0.10, 0.05, m["barn_wall"])
            b.beam((dx - 0.78, PORT_H - 0.22, bz + sz * 0.22), (dx + 0.78, 0.18, bz + sz * 0.22), 0.10, 0.05, m["barn_wall"])

    # Galvanized Standing-Seam Barn Gable Roof & Louvered Ventilator Cupola (y = 7.75 .. 8.95 m)!
    add_gable_roof_z(b, BX0, BX1, Z_BACK - 0.45, Z_FRONT + 0.45, BH, BR, 0.45, 0.16, m["roof_barn"])
    b.box((PORT_X, BR + 0.18, 0.0), (0.24, 0.16, (Z_FRONT + 0.48) * 2.0), m["roof_barn"])
    # Louvered white barn roof cupola centered on ridge (x = 4.00, z = 0.0).
    b.box((PORT_X, 7.95, 0.0), (1.50, 0.90, 1.50), m["barn_wall"])
    b.box((PORT_X, 8.20, 0.0), (1.56, 0.44, 1.56), m["teal"])         # louvered vent band
    b.box((PORT_X, 8.58, 0.0), (1.84, 0.18, 1.84), m["roof_barn"])    # overhanging cupola eaves
    b.box((PORT_X, 8.80, 0.0), (1.10, 0.28, 1.10), m["roof_barn"])    # stepped pyramidal cap

    # --- 5. Walkable Interior: Clinic Reception, Exam Table & Barn Large-Animal Squeeze Chute ---
    # Clinic waiting lobby reception counter (x = -2.40, z = +1.80) & two waiting benches on west wall.
    b.box((-2.25, 0.56, 2.00), (2.50, 1.06, 0.70), m["oak"])
    b.hit((-2.25, 0.56, 2.00), (2.50, 1.06, 0.70))
    b.box((-8.95, 0.28, 2.40), (0.58, 0.48, 2.20), m["oak"])
    # Rear small-animal examination table (stainless steel top on pedestal) & wall cabinet.
    b.box((-7.60, 0.48, -2.60), (0.28, 0.90, 0.28), m["steel"])
    b.box((-7.60, 0.94, -2.60), (1.40, 0.08, 0.80), m["steel"])
    b.box((-2.50, 0.88, -4.85), (2.40, 1.70, 0.55), m["oak"])
    # Clinic ceiling light panels.
    for lz in (-2.0, 2.2):
        b.box((-5.10, CH - 0.10, lz), (1.60, 0.08, 0.70), m["lamp"])

    # Barn interior: galvanized tubular steel livestock examination chute & pen rails along east wall (x = +6.5..+8.2),
    # keeping the 3.80 m drive-through lane (x = +2.10..+5.90) 100% unobstructed!
    for rz in (-3.60, -1.20, 1.20, 3.60):
        b.box((6.55, 0.86, rz), (0.08, 1.66, 0.08), m["steel"])
    for ry in (0.55, 1.05, 1.55):
        b.box((6.55, ry, 0.0), (0.07, 0.07, 7.20), m["steel"])
    # Two cross pen gates dividing the east side into exam chute + holding stall.
    for ry in (0.60, 1.20):
        b.box((7.50, ry, -1.20), (1.80, 0.07, 0.07), m["steel"])
        b.box((7.50, ry, 1.20), (1.80, 0.07, 0.07), m["steel"])
    b.hit((7.45, 0.85, 0.0), (1.90, 1.70, 7.20))
    # Hanging high-bay barn lights over the examination lane.
    for lz in (-2.4, 2.4):
        b.box((PORT_X, BH - 0.40, lz), (0.06, 0.70, 0.06), m["steel"])
        b.box((PORT_X, BH - 0.78, lz), (0.48, 0.18, 0.48), m["lamp"])

    notes = (
        "Standing List Round 18 (4/4): 1952 Oxgate County Veterinary Clinic & Large-Animal Barn "
        "(`oxgate_veterinary`, 19.40 x 12.80 x 8.95 m, +Z front, 2 parts `oxgate_veterinary` + `solid-colonly`, "
        "role `sign_panel`). Cream cinderblock & red-brick clinic wing with teal entry canopy, blank canopy "
        "& roadside signs, waiting lobby & stainless exam room, joined to a tall white-timber drive-through "
        "large-animal barn (3.80 x 3.40 m +Z/-Z portals) with galvanized standing-seam roof, louvered cupola, "
        "swung-open X-braced teal barn doors, and galvanized steel livestock squeeze chute."
    )
    record = oc.export("oxgate_veterinary", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    oc.preview("oxgate_veterinary", record["size_m"],
               shots=(("front", 32, 16), ("back", 212, 16)),
               middle=bl((-0.40, 3.20, 0.80)))


if __name__ == "__main__":
    build()
