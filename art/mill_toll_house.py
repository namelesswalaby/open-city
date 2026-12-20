"""Standing List Round 24 (1/4, Tolvermill): 1828 Covered-Bridge Tollhouse & Gate (`mill_toll_house`).

Design sheet: `staging/gemini/design_mill_toll_house.md`.
Canonical lore (`mods/base/lore/city.md:585-590`): Compact 1.5-storey coursed creek-limestone
and white-clapboard bridge-end tollhouse pairing beside `mill_covered_bridge` on the Wend road
crossing — featuring a projecting +X road-watch bay window, raised red-and-white counterweighted
timber toll-gate boom arm on a dressed-limestone pivot pier, Welsh-slate gable roof & central
stone chimney, step-free open +Z/-Z doors into a walkable flagstone toll office (oak desk, brass
cash box, cast-iron stove & lantern), and blank toll-tariff & bay fascia `sign_panel`s.

Key dimensions:
  - Overall: ~10.40 m wide (x = -4.90..+5.50 m incl. raised boom arm) x 7.60 m deep
    (z = -3.80..+3.80 m) x 6.80 m tall to central chimney & raised toll-gate tip.
  - Main cottage: 6.80 x 6.40 m (x = -4.60..+2.20 m, z = -3.20..+3.20 m), stone eaves y = 2.85 m,
    Welsh-slate ridge y = 5.65 m, chimney y = 6.65 m.
  - Step-free access: open 1.04 x 2.14 m +Z front doorway & open 1.00 x 2.10 m -Z rear doorway.
  - Two parts: `mill_toll_house` + `solid-colonly`.

Run with:  python3 art/build.py mill_toll_house
Check:     python3 tools/model_holes.py mill_toll_house
Writes mods/base/models/mill_toll_house.glb and art/data/mill_toll_house.json.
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
    "stone": "#8b867b",          # coursed Tolvermill creek-limestone lower walls & chimney
    "stone_dressed": "#b7b1a2",  # pale dressed-limestone quoins, lintels, sills & gate pier cap
    "flags": "#969084",          # worn flagstone interior toll room floor & front/rear aprons
    "clapboard": "#ede7d8",      # off-white clapboard attic gables & window sashes
    "green": "#264b38",          # heritage bottle-green doors, watch-bay trim & sign frames
    "slate": "#3b4249",          # Welsh-slate pitched main, bay & entry-hood roofs
    "oak": "#7c5939",            # tollkeeper's writing desk, bench & counterweight timber box
    "oak_dark": "#523a24",       # entry hood brackets & interior shelf
    "gate_red": "#b43328",       # high-visibility red stripe segments on timber toll-gate boom
    "gate_white": "#f2eee4",     # crisp white stripe segments on timber toll-gate boom
    "iron": "#282c31",           # gate pivot yoke, cast-iron stove, stovepipe & strap hinges
    "brass": "#c89b3c",          # tollkeeper's brass coin cash box
    "glass": "#83a6b1",          # projecting road-watch bay glazing & cottage windows
    "lamp": "#f9e9af",           # front entry lantern & interior hanging toll-office lamp
    "sign_panel": "#f3eee2",     # blank toll-tariff schedule board & east bay fascia plaque
}

X0, X1 = -4.60, 2.20             # 6.80 m wide main stone tollhouse cottage
XC = (X0 + X1) * 0.5             # -1.20 m
Z0, Z1 = -3.20, 3.20             # 6.40 m deep cottage
WT = 0.34                        # sturdy creek-limestone wall thickness
Y_EAVE = 2.95                    # stone wall eave height
Y_RIDGE = 5.65                   # steep Welsh-slate gable ridge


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
    """Sloped Welsh-slate roof slab spanning Z from (z_a, y_a) to (z_b, y_b), extruded along X."""
    dz, dy = z_b - z_a, y_b - y_a
    L = math.hypot(dz, dy)
    nz, ny = -dy / L * thick, dz / L * thick
    if ny < 0:
        nz, ny = -nz, -ny
    pts = [(z_a, y_a), (z_b, y_b), (z_b + nz, y_b + ny), (z_a + nz, y_a + ny)]
    add_prism_yz_x(b, pts, x0, x1, mat)


def add_roof_slope_z(b, z0, z1, x_a, y_a, x_b, y_b, thick, mat):
    """Sloped Welsh-slate roof slab spanning X from (x_a, y_a) to (x_b, y_b), extruded along Z."""
    dx, dy = x_b - x_a, y_b - y_a
    L = math.hypot(dx, dy)
    nx, ny = -dy / L * thick, dx / L * thick
    if ny < 0:
        nx, ny = -nx, -ny
    pts = [(x_a, y_a), (x_b, y_b), (x_b + nx, y_b + ny), (x_a + nx, y_a + ny)]
    add_prism_xy_z(b, pts, z0, z1, mat)


def add_angled_bar_x(b, x0, y0, x1, y1, z, thick_y, thick_z, mat):
    """Angled timber boom segment in XY plane at fixed Z (shared vertices)."""
    dx, dy = x1 - x0, y1 - y0
    L = math.hypot(dx, dy)
    nx, ny = -dy / L * (thick_y * 0.5), dx / L * (thick_y * 0.5)
    pts = [(x0 - nx, y0 - ny), (x1 - nx, y1 - ny), (x1 + nx, y1 + ny), (x0 + nx, y0 + ny)]
    add_prism_xy_z(b, pts, z - thick_z * 0.5, z + thick_z * 0.5, mat)


def add_cottage_win_z(b, cx, cy, z_face, nz, m, w=0.96, h=1.22):
    """4-over-4 stone cottage window with dressed-limestone lintel & sill."""
    b.box((cx, cy, z_face + nz * 0.025), (w, h, 0.05), m["glass"])
    b.box((cx, cy + h * 0.5 + 0.10, z_face + nz * 0.05), (w + 0.30, 0.20, 0.12), m["stone_dressed"])
    b.box((cx, cy - h * 0.5 - 0.07, z_face + nz * 0.07), (w + 0.22, 0.14, 0.16), m["stone_dressed"])
    for sx in (-1.0, 1.0):
        b.box((cx + sx * (w * 0.5 + 0.03), cy, z_face + nz * 0.04), (0.07, h + 0.04, 0.08), m["clapboard"])
    b.box((cx, cy, z_face + nz * 0.055), (w, 0.045, 0.04), m["clapboard"])
    b.box((cx, cy, z_face + nz * 0.055), (0.045, h, 0.04), m["clapboard"])


def build():
    oc.reset()
    m = {}
    for role, col in COLOURS.items():
        if role in ("glass", "lamp", "brass"):
            rough = 0.20
        elif role in ("green", "gate_red", "gate_white", "sign_panel"):
            rough = 0.45
        else:
            rough = 0.88
        m[role] = oc.mat(role, col, rough=rough)

    b = Build("mill_toll_house", solid_name="solid-colonly")
    b.first = m["stone"]

    # --- 1. Step-Free Flagstone Floor & Front/Rear Aprons ---
    b.box((XC, 0.03, 0.0), (X1 - X0 + 0.40, 0.06, Z1 - Z0 + 1.30), m["flags"])
    b.box((2.95, 0.03, 0.0), (1.70, 0.06, 5.20), m["flags"])  # east watch-bay & gate-pier apron
    b.hit((-0.40, 0.03, 0.0), (9.00, 0.06, 7.80))

    # --- 2. Coursed Creek-Limestone Tollhouse Shell (Open +Z and -Z Doorways + Open +X Watch Bay) ---
    # Front (+Z) & Rear (-Z) stone walls with open walk-in doorways at x = -2.20 m (1.06 x 2.14 m)
    DX, DW, DH = -2.20, 1.06, 2.14
    for end_z, sgn in ((Z1, 1.0), (Z0, -1.0)):
        wz = end_z - sgn * (WT * 0.5)
        lx0, lx1 = X0, DX - DW * 0.5       # -4.60..-2.73 m
        rx0, rx1 = DX + DW * 0.5, X1       # -1.67..+2.20 m
        b.box(((lx0 + lx1) * 0.5, Y_EAVE * 0.5, wz), (lx1 - lx0, Y_EAVE, WT), m["stone"])
        b.box(((rx0 + rx1) * 0.5, Y_EAVE * 0.5, wz), (rx1 - rx0, Y_EAVE, WT), m["stone"])
        b.box((DX, DH + (Y_EAVE - DH) * 0.5, wz), (DW + 0.04, Y_EAVE - DH, WT), m["stone"])
        b.hit(((lx0 + lx1) * 0.5, Y_EAVE * 0.5, wz), (lx1 - lx0, Y_EAVE, WT + 0.06))
        b.hit(((rx0 + rx1) * 0.5, Y_EAVE * 0.5, wz), (rx1 - rx0, Y_EAVE, WT + 0.06))
        # Dressed-limestone doorway lintel & jambs + swung-open bottle-green plank door inside
        b.box((DX, DH + 0.12, end_z + sgn * 0.04), (DW + 0.36, 0.24, 0.14), m["stone_dressed"])
        b.box((DX + DW * 0.5 - 0.07, DH * 0.5, end_z - sgn * 0.62), (0.06, DH - 0.06, 0.94), m["green"])

    # West (-X) solid stone wall + East (+X) stone wall with open archway into the projecting watch bay (z = -1.30..+1.30)
    b.box((X0 + WT * 0.5, Y_EAVE * 0.5, 0.0), (WT, Y_EAVE, Z1 - Z0), m["stone"])
    b.hit((X0 + WT * 0.5, Y_EAVE * 0.5, 0.0), (WT + 0.06, Y_EAVE, Z1 - Z0))
    for ez0, ez1 in ((Z0, -1.30), (1.30, Z1)):
        b.box((X1 - WT * 0.5, Y_EAVE * 0.5, (ez0 + ez1) * 0.5), (WT, Y_EAVE, ez1 - ez0), m["stone"])
        b.hit((X1 - WT * 0.5, Y_EAVE * 0.5, (ez0 + ez1) * 0.5), (WT + 0.06, Y_EAVE, ez1 - ez0))
    b.box((X1 - WT * 0.5, 2.52, 0.0), (WT, 0.86, 2.64), m["stone"])

    # Alternating dressed-limestone corner quoins on all 4 cottage corners
    for cx, sx in ((X0, -1.0), (X1, 1.0)):
        for cz, sz in ((Z0, -1.0), (Z1, 1.0)):
            for k in range(6):
                qy = 0.26 + k * 0.45
                lx = 0.44 if (k % 2 == 0) else 0.26
                lz = 0.26 if (k % 2 == 0) else 0.44
                b.box((cx - sx * (lx * 0.5 - 0.03), qy, cz - sz * (lz * 0.5 - 0.03)),
                      (lx, 0.32, lz), m["stone_dressed"])

    # White-clapboard upper gable attic triangles (-X and +X ends) + small attic windows
    for gx, nx in ((X0 + WT * 0.5, -1.0), (X1 - WT * 0.5, 1.0)):
        gable_pts = [(Z0, Y_EAVE), (Z1, Y_EAVE), (0.0, Y_RIDGE)]
        add_prism_yz_x(b, gable_pts, gx - WT * 0.5, gx + WT * 0.5, m["clapboard"])
        b.box((gx + nx * (WT * 0.5 + 0.02), Y_EAVE + 1.05, 0.0), (0.05, 0.92, 0.78), m["glass"])
        b.box((gx + nx * (WT * 0.5 + 0.04), Y_EAVE + 1.05, 0.0), (0.07, 0.05, 0.86), m["green"])
        b.box((gx + nx * (WT * 0.5 + 0.04), Y_EAVE + 1.05, 0.0), (0.07, 0.98, 0.05), m["green"])

    # Ground-floor windows: rear (-Z) window & west (-X) window
    add_cottage_win_z(b, 0.25, 1.54, Z0, -1.0, m)
    b.box((X0 - 0.025, 1.54, 0.0), (0.05, 1.22, 0.96), m["glass"])
    b.box((X0 - 0.05, 2.25, 0.0), (0.12, 0.20, 1.26), m["stone_dressed"])
    b.box((X0 - 0.07, 0.86, 0.0), (0.16, 0.14, 1.18), m["stone_dressed"])
    b.box((X0 - 0.055, 1.54, 0.0), (0.04, 0.045, 0.96), m["clapboard"])
    b.box((X0 - 0.055, 1.54, 0.0), (0.04, 1.22, 0.045), m["clapboard"])

    # Interior ceiling slab closing upward view inside toll office
    b.box((XC, Y_EAVE - 0.12, 0.0), (X1 - X0 - 0.40, 0.14, Z1 - Z0 - 0.40), m["clapboard"])

    # --- 3. Projecting +X Road-Watch Bay Window (x = +2.20..+3.18 m, z = -1.42..+1.42 m) ---
    BAY_X1 = 3.18
    BAY_Z0, BAY_Z1 = -1.42, 1.42
    # Lower coursed-stone & bottle-green timber bay waist (y = 0.06..0.96 m)
    b.box(((X1 + BAY_X1) * 0.5, 0.50, 0.0), (BAY_X1 - X1, 0.92, BAY_Z1 - BAY_Z0), m["stone"])
    b.box(((X1 + BAY_X1) * 0.5, 0.98, 0.0), (BAY_X1 - X1 + 0.10, 0.08, BAY_Z1 - BAY_Z0 + 0.10), m["stone_dressed"])
    # Wrap-around 3-sided road-watch glazing (+X front, +Z south, -Z north) so tollkeeper watches both approaches!
    b.box((BAY_X1 - 0.06, 1.68, 0.0), (0.06, 1.32, BAY_Z1 - BAY_Z0 - 0.20), m["glass"])
    for sz in (-1.0, 1.0):
        b.box(((X1 + BAY_X1) * 0.5, 1.68, sz * (BAY_Z1 - 0.06)), (BAY_X1 - X1 - 0.14, 1.32, 0.06), m["glass"])
        b.box((BAY_X1 - 0.06, 1.68, sz * (BAY_Z1 - 0.06)), (0.14, 1.42, 0.14), m["green"])
    for mz in (-0.48, 0.48):
        b.box((BAY_X1 - 0.05, 1.68, mz), (0.09, 1.34, 0.07), m["clapboard"])
    b.box((BAY_X1 - 0.05, 1.68, 0.0), (0.09, 0.05, BAY_Z1 - BAY_Z0 - 0.14), m["clapboard"])
    # Bay header frieze & pitched Welsh-slate bay roof (y = 2.38..2.92 m)
    b.box(((X1 + BAY_X1) * 0.5, 2.44, 0.0), (BAY_X1 - X1 + 0.06, 0.24, BAY_Z1 - BAY_Z0 + 0.06), m["green"])
    add_roof_slope_z(b, BAY_Z0 - 0.16, BAY_Z1 + 0.16, X1 - 0.06, 2.94, BAY_X1 + 0.22, 2.50, 0.10, m["slate"])
    b.hit(((X1 + BAY_X1) * 0.5, 1.45, 0.0), (BAY_X1 - X1, 2.90, BAY_Z1 - BAY_Z0))

    # --- 4. Steep Welsh-Slate Main Gable Roof, Bracketed Entry Hood & Central Stone Chimney ---
    OVER_X, OVER_Z = 0.34, 0.40
    slope_dy = (Y_RIDGE - Y_EAVE) / Z1
    y_eave_out = Y_EAVE - slope_dy * OVER_Z
    add_roof_slope_x(b, X0 - OVER_X, X1 + OVER_X, 0.0, Y_RIDGE, Z1 + OVER_Z, y_eave_out, 0.15, m["slate"])
    add_roof_slope_x(b, X0 - OVER_X, X1 + OVER_X, -(Z1 + OVER_Z), y_eave_out, 0.0, Y_RIDGE, 0.15, m["slate"])
    b.box((XC, Y_RIDGE + 0.14, 0.0), (X1 - X0 + OVER_X * 2.0 + 0.04, 0.12, 0.22), m["stone_dressed"])
    # Central coursed-stone chimney rising cleanly through ridge (y = 5.0..6.65 m)
    b.box((XC, 5.75, 0.0), (0.94, 1.70, 0.78), m["stone"])
    b.box((XC, 6.64, 0.0), (1.06, 0.12, 0.90), m["stone_dressed"])
    # Bracketed Welsh-slate hood over +Z front door + hanging entry lantern
    add_roof_slope_x(b, DX - 0.96, DX + 0.96, Z1 - 0.04, 2.74, Z1 + 0.88, 2.38, 0.09, m["slate"])
    for bx in (DX - 0.76, DX + 0.76):
        b.box((bx, 2.26, Z1 + 0.36), (0.08, 0.10, 0.72), m["oak_dark"])
    b.box((DX + 0.72, 1.98, Z1 + 0.18), (0.18, 0.24, 0.18), m["lamp"])

    # --- 5. Iconic Raised Red-and-White Counterweighted Timber Toll-Gate Barrier (+X) ---
    # Heavy dressed-limestone pivot pier at (x = +3.65, z = +2.25 m) holding the raised barrier boom!
    GP_X, GP_Z = 3.65, 2.25
    b.box((GP_X, 0.68, GP_Z), (0.68, 1.36, 0.68), m["stone"])
    b.box((GP_X, 1.40, GP_Z), (0.78, 0.10, 0.78), m["stone_dressed"])
    # Dark-iron pivot yoke atop the stone pier (y = 1.45..1.88 m)
    b.box((GP_X, 1.66, GP_Z - 0.14), (0.14, 0.44, 0.08), m["iron"])
    b.box((GP_X, 1.66, GP_Z + 0.14), (0.14, 0.44, 0.08), m["iron"])
    b.box((GP_X, 1.76, GP_Z), (0.10, 0.10, 0.36), m["iron"])
    b.hit((GP_X, 0.92, GP_Z), (0.76, 1.84, 0.76))

    # Striped red-and-white wooden toll-gate boom arm tilted open at 58 deg upward toward +X!
    ang = math.radians(58.0)
    ca, sa = math.cos(ang), math.sin(ang)
    PIV_X, PIV_Y = GP_X, 1.76
    # Weighted rear counterweight box extending -0.95 m behind pivot
    add_angled_bar_x(b, PIV_X - ca * 0.95, PIV_Y - sa * 0.95, PIV_X, PIV_Y, GP_Z, 0.28, 0.26, m["oak"])
    # 7 alternating red-and-white boom segments extending +3.85 m upward (top x = +5.69, y = 5.02 m — clear of carriageway!)
    seg_l = 0.55
    for i in range(7):
        d0 = i * seg_l
        d1 = (i + 1) * seg_l
        mat_s = m["gate_red"] if (i % 2 == 0) else m["gate_white"]
        add_angled_bar_x(b, PIV_X + ca * d0, PIV_Y + sa * d0,
                         PIV_X + ca * d1, PIV_Y + sa * d1, GP_Z, 0.13, 0.11, mat_s)

    # --- 6. Blank Toll-Tariff Board & East Bay Fascia Plaque (`sign_panel`) ---
    # Prominent blank toll-tariff schedule board (`sign_panel`, 1.24 x 0.90 m) on +Z front stone wall right of door
    b.box((0.28, 1.66, Z1 + 0.05), (1.40, 1.06, 0.08), m["green"])
    b.box((0.28, 1.66, Z1 + 0.095), (1.24, 0.90, 0.04), m["sign_panel"])
    # East bay fascia blank plaque (`sign_panel`, 1.60 x 0.30 m) facing approaching bridge traffic (+X)
    b.box((BAY_X1 + 0.04, 2.44, 0.0), (0.04, 0.28, 1.60), m["sign_panel"])

    # --- 7. Walkable Interior Toll Office (Oak Desk in Bay, Brass Cash Box, Stove & Lantern) ---
    # Tollkeeper's oak desk tucked cleanly into the +X watch bay (x = +2.10..+2.95 m) with brass coin box
    b.box((2.48, 0.78, 0.0), (0.82, 0.08, 1.96), m["oak"])
    for lz in (-0.86, 0.86):
        b.box((2.48, 0.40, lz), (0.72, 0.72, 0.10), m["oak"])
    b.box((2.58, 0.92, 0.35), (0.28, 0.20, 0.36), m["brass"])  # tollkeeper's brass coin box
    b.hit((2.48, 0.44, 0.0), (0.86, 0.88, 2.00))
    # Cast-iron parlor stove in west corner + vertical stovepipe + waiting oak bench
    b.box((-3.75, 0.56, 0.0), (0.58, 1.04, 0.58), m["iron"])
    b.box((-3.75, 1.92, 0.0), (0.18, 1.80, 0.18), m["iron"])
    b.hit((-3.75, 0.56, 0.0), (0.64, 1.12, 0.64))
    b.box((-0.10, 0.46, 2.40), (1.56, 0.08, 0.46), m["oak"])
    for lx in (-0.70, 0.50):
        b.box((lx, 0.24, 2.40), (0.08, 0.44, 0.40), m["oak"])
    b.box((-0.60, 2.55, 0.0), (0.28, 0.20, 0.28), m["lamp"])   # interior warm hanging lantern

    # --- 8. Export & Previews ---
    notes = (
        "Standing List Round 24 (1/4): 1828 Tolvermill Covered-Bridge Tollhouse & Gate "
        "(`mill_toll_house`, ~10.40 x 7.60 x 6.80 m, +Z approach front / +X bridge lane, 2 parts "
        "`mill_toll_house` + `solid-colonly`, role `sign_panel`). Compact 1.5-storey coursed "
        "creek-limestone & white-clapboard tollhouse pairing beside `mill_covered_bridge`: "
        "projecting +X 3-sided road-watch bay window, dressed-limestone pivot pier with raised "
        "red-and-white counterweighted timber toll-gate boom arm, Welsh-slate gable roof & central "
        "stone chimney, bracketed entry hood, step-free open +Z/-Z doors into a walkable flagstone "
        "toll office (oak desk, brass coin box, cast-iron stove & lantern), and blank toll-tariff "
        "& east bay `sign_panel`s."
    )
    record = oc.export("mill_toll_house", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    oc.preview("mill_toll_house", record["size_m"],
               shots=(("front", 32, 16), ("back", 212, 16)),
               middle=bl((0.20, 2.90, 0.10)))
    print(f"Built mill_toll_house: {record['triangles']} tris, size_m={record['size_m']}")


if __name__ == "__main__":
    build()
