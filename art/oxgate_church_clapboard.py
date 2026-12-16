"""Oxgate Downtown Church (Item 561): Walnut Street Gospel Hall (1906/1934), Carpenter Gothic.

`oxgate_church_clapboard`: fits the smallest downtown church lot (<= 22.0 m wide x 27.9 m deep),
front steps, 1:12 side ramp, rear pantry lean-to with firewood rack, and 4-line movable-letter
message board (`sign_panel`) all included. Short louvered wooden belfry reaches 9.0 m.

Run with:  python3 art/build.py oxgate_church_clapboard
Writes mods/base/models/oxgate_church_clapboard.glb and art/data/oxgate_church_clapboard.json.

Layout & access (measured with 0.70 x 1.80 m player, game axes +X east, +Y up, +Z front):
  * Meetinghouse: 10.0 x 18.0 m white-painted clapboard Carpenter Gothic hall shifted -0.80 m in X
    (x = -5.80..+4.20, z = -9.00..+9.00) over a low red-brick foundation (FLOOR_Y = 0.54 m).
  * Steep pitched shingle gable roof (eaves 4.30 m, ridge 7.20 m) with Gothic vergeboard trim,
    pale amber pointed-arch lancet windows on sides and front gable, and a short louvered wooden
    belfry seated on the front ridge reaching exact 9.00 m.
  * Front entry porch (+Z, z = +9.00..+10.70) with 3 broad steps (3 x 0.18 m = 0.54 m, dual 0.90 m
    handrails flush with step outer edges) to open double doors (1.70 x 2.30 m).
  * East (+X) 1:12.22 single-flight accessible ramp (0.54 m rise over 6.60 m run, >= 1.50 m level
    landings at both ends, continuous 0.90 m handrails on both sides + landing drop guards) to
    east side door (1.40 x 2.24 m).
  * Plain walkable interior: dark wood floor, 10 grounded oak benches, low dais & plain wooden
    lectern, wooden collection box by front door, exposed ceiling tie-beams with 6 hanging bare
    globe pendant lights on solid rods.
  * Rear (-Z) pantry lean-to (6.40 x 3.20 m, z = -12.20..-9.00) walkable at grade via flush west
    door (1.30 x 2.15 m), stocked with canned-goods shelving & crates, plus a sheltered stacked
    firewood rack along the east side of the lean-to for Wednesday handouts.
  * Movable-letter message board (`sign_panel`, 4 lines) beside the front-west steps.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import bmesh
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "clapboard": "#eceae0",
    "white_trim": "#f5f3ec",
    "brick_base": "#8e4a3b",
    "shingle": "#43464b",
    "belfry_louver": "#35393e",
    "door": "#4c3220",
    "glass_amber": "#e2bf73",
    "glass_clear": "#485f70",
    "plank_wall": "#e8e3d3",
    "wood_floor": "#6e5034",
    "timber": "#4e3622",
    "oak_bench": "#7d5532",
    "iron": "#25282c",
    "globe_light": "#f8f0d2",
    "concrete": "#a8a398",
    "firewood": "#8f6944",
    "bark": "#5a422c",
    "can_red": "#b43d32",
    "can_gold": "#cf9e38",
    "can_green": "#487c4b",
    "brass": "#c89f3c",
    "sign_panel": "#f0ece0",       # blank 4-line movable-letter message board
}

# Main meetinghouse: 10.0 x 18.0 m, shifted -0.80 m in X so hall + east ramp sit centred on X=0
CX = -0.80
NW = 10.0
W, E = CX - NW / 2.0, CX + NW / 2.0    # -5.80 .. +4.20
N_WALL = -9.00
S_WALL = 9.00                           # 18.00 m length
T = 0.28                                # timber-frame clapboard wall thickness
FLOOR_Y = 0.54                          # 3 steps x 0.18 m, single 1:12.22 ramp flight (0.54 m <= 0.76 m)
EAVES_Y = 4.30                          # Carpenter Gothic wall plate height
RIDGE_Y = 7.20                          # steep 30-deg Carpenter Gothic ridge height


def add_prism_z(part, x0, x1, pts_yz, mat):
    """Extrude a 2D polygon [(z, y), ...] along X from x0 to x1."""
    slot = part._slot(mat)
    v0 = [part._v(*bl((x0, py, pz))) for (pz, py) in pts_yz]
    v1 = [part._v(*bl((x1, py, pz))) for (pz, py) in pts_yz]
    created = [
        part.bm.faces.new(v0),
        part.bm.faces.new(list(reversed(v1))),
    ]
    n = len(pts_yz)
    for i in range(n):
        j = (i + 1) % n
        created.append(part.bm.faces.new([v0[i], v0[j], v1[j], v1[i]]))
    for f in created:
        f.material_index = slot
    bmesh.ops.recalc_face_normals(part.bm, faces=created)


def add_prism_x(part, z0, z1, pts_xy, mat):
    """Extrude a 2D polygon [(x, y), ...] along Z from z0 to z1."""
    slot = part._slot(mat)
    v0 = [part._v(*bl((px, py, z0))) for (px, py) in pts_xy]
    v1 = [part._v(*bl((px, py, z1))) for (px, py) in pts_xy]
    created = [
        part.bm.faces.new(v0),
        part.bm.faces.new(list(reversed(v1))),
    ]
    n = len(pts_xy)
    for i in range(n):
        j = (i + 1) % n
        created.append(part.bm.faces.new([v0[i], v0[j], v1[j], v1[i]]))
    for f in created:
        f.material_index = slot
    bmesh.ops.recalc_face_normals(part.bm, faces=created)


def add_rail(b, p0, p1, mat, h=0.90):
    """Continuous top & mid handrails at height h above p0->p1 with grounded posts (all >= 4 cm)."""
    x0, y0, z0 = p0
    x1, y1, z1 = p1
    b.beam((x0, y0 + h, z0), (x1, y1 + h, z1), 0.05, 0.05, mat)
    b.beam((x0, y0 + h * 0.5, z0), (x1, y1 + h * 0.5, z1), 0.04, 0.04, mat)
    dist = math.hypot(x1 - x0, z1 - z0)
    n = max(2, int(round(dist / 2.0)) + 1)
    for i in range(n):
        t = i / (n - 1)
        px = x0 + (x1 - x0) * t
        py = y0 + (y1 - y0) * t
        pz = z0 + (z1 - z0) * t
        b.box((px, py + h / 2.0, pz), (0.055, h, 0.055), mat)


def add_lancet_z(b, x_wall, out_dir, zc, y0, y_spring, y_tip, w, m):
    """Pointed-arch pale amber Carpenter Gothic lancet window in an X-facing wall."""
    hw = w / 2.0
    x0, x1 = x_wall - T / 2.0, x_wall + T / 2.0
    # Upper triangular wall spandrels closing the rectangular gap around the pointed arch
    sp_a = [(zc - hw, y_spring), (zc, y_tip), (zc - hw, y_tip)]
    sp_b = [(zc + hw, y_spring), (zc + hw, y_tip), (zc, y_tip)]
    add_prism_z(b.seen, x0, x1, sp_a, m["clapboard"])
    add_prism_z(b.seen, x0, x1, sp_b, m["clapboard"])
    add_prism_z(b.solid, x0, x1, sp_a, b.first)
    add_prism_z(b.solid, x0, x1, sp_b, b.first)
    # Pale amber lancet glass pane (pentagon, solid collider)
    glass_pts = [(zc - hw + 0.03, y0 + 0.03), (zc + hw - 0.03, y0 + 0.03),
                 (zc + hw - 0.03, y_spring), (zc, y_tip - 0.03), (zc - hw + 0.03, y_spring)]
    add_prism_z(b.seen, x_wall - 0.025, x_wall + 0.025, glass_pts, m["glass_amber"])
    add_prism_z(b.solid, x_wall - 0.025, x_wall + 0.025, glass_pts, b.first)
    # Crisp proud white-wood Gothic surround, sill, centre muntin & pointed hood mould
    ox = x_wall + out_dir * (T / 2.0 + 0.025)
    b.box((ox, y0 - 0.04, zc), (0.12, 0.08, w + 0.20), m["white_trim"])
    for side in (-1, 1):
        b.box((ox, (y0 + y_spring) / 2.0, zc + side * (hw + 0.03)), (0.07, y_spring - y0, 0.08), m["white_trim"])
        b.beam((ox, y_spring, zc + side * (hw + 0.04)), (ox, y_tip + 0.06, zc), 0.07, 0.09, m["white_trim"])
    # Vertical centre mullion & cross muntins
    fx = x_wall + out_dir * 0.035
    b.box((fx, (y0 + y_tip - 0.08) / 2.0, zc), (0.04, y_tip - y0 - 0.12, 0.045), m["white_trim"])
    for ty in (0.32, 0.64):
        b.box((fx, y0 + (y_spring - y0) * ty, zc), (0.04, 0.045, w - 0.08), m["white_trim"])


def add_lancet_x(b, z_wall, out_dir, xc, y0, y_spring, y_tip, w, m):
    """Pointed-arch pale amber Carpenter Gothic lancet window in a Z-facing wall."""
    hw = w / 2.0
    z0, z1 = z_wall - T / 2.0, z_wall + T / 2.0
    sp_a = [(xc - hw, y_spring), (xc, y_tip), (xc - hw, y_tip)]
    sp_b = [(xc + hw, y_spring), (xc + hw, y_tip), (xc, y_tip)]
    add_prism_x(b.seen, z0, z1, sp_a, m["clapboard"])
    add_prism_x(b.seen, z0, z1, sp_b, m["clapboard"])
    add_prism_x(b.solid, z0, z1, sp_a, b.first)
    add_prism_x(b.solid, z0, z1, sp_b, b.first)
    glass_pts = [(xc - hw + 0.03, y0 + 0.03), (xc + hw - 0.03, y0 + 0.03),
                 (xc + hw - 0.03, y_spring), (xc, y_tip - 0.03), (xc - hw + 0.03, y_spring)]
    add_prism_x(b.seen, z_wall - 0.025, z_wall + 0.025, glass_pts, m["glass_amber"])
    add_prism_x(b.solid, z_wall - 0.025, z_wall + 0.025, glass_pts, b.first)
    oz = z_wall + out_dir * (T / 2.0 + 0.025)
    b.box((xc, y0 - 0.04, oz), (w + 0.20, 0.08, 0.12), m["white_trim"])
    for side in (-1, 1):
        b.box((xc + side * (hw + 0.03), (y0 + y_spring) / 2.0, oz), (0.08, y_spring - y0, 0.07), m["white_trim"])
        b.beam((xc + side * (hw + 0.04), y_spring, oz), (xc, y_tip + 0.06, oz), 0.09, 0.07, m["white_trim"])
    fz = z_wall + out_dir * 0.035
    b.box((xc, (y0 + y_tip - 0.08) / 2.0, fz), (0.045, y_tip - y0 - 0.12, 0.04), m["white_trim"])
    for ty in (0.32, 0.64):
        b.box((xc, y0 + (y_spring - y0) * ty, fz), (w - 0.08, 0.045, 0.04), m["white_trim"])


def build():
    oc.reset()
    shiny = ("glass_amber", "glass_clear", "globe_light", "brass")
    m = {k: oc.mat(k, v, rough=0.30 if k in shiny else 0.88) for k, v in COLOURS.items()}
    b = Build("oxgate_church_clapboard")
    b.first = m["clapboard"]

    # --- 1. Low Red-Brick Foundation & Walkable Nave Wood Floor (FLOOR_Y = 0.54 m) ---
    b.box((CX, 0.095, 0.0), (NW + 0.12, 0.89, 18.12), m["brick_base"], solid=True)
    # Walkable dark oiled wood nave floor flush at y = 0.54 m
    b.box((CX, FLOOR_Y - 0.05, 0.0), (NW - 0.24, 0.10, 17.76), m["wood_floor"], solid=True)
    # White water-table trim skirt around base of clapboard siding (y = 0.50..0.60 m)
    b.box((W - 0.03, FLOOR_Y + 0.02, 0.0), (0.06, 0.10, 18.16), m["white_trim"])
    b.box((CX, FLOOR_Y + 0.02, N_WALL - 0.03), (NW + 0.16, 0.10, 0.06), m["white_trim"])
    # Break water-table trim around front door & east side door
    for sx0, sx1 in ((W - 0.08, CX - 0.88), (CX + 0.88, E + 0.08)):
        b.box(((sx0 + sx1) / 2.0, FLOOR_Y + 0.02, S_WALL + 0.03), (sx1 - sx0, 0.10, 0.06), m["white_trim"])
    for sz0, sz1 in ((N_WALL - 0.08, 0.16), (1.64, S_WALL + 0.08)):
        b.box((E + 0.03, FLOOR_Y + 0.02, (sz0 + sz1) / 2.0), (0.06, 0.10, sz1 - sz0), m["white_trim"])

    # --- 2. White-Painted Clapboard Meetinghouse Walls (y = 0.54..4.30 m) ---
    # South front wall (+Z, z = +9.00): open front double door (1.70 x 2.30 m) + twin flanking lancets
    front_gaps = [
        (CX - 3.10, 0.96, FLOOR_Y + 1.00, FLOOR_Y + 3.00),
        (CX, 1.70, FLOOR_Y, FLOOR_Y + 2.30),
        (CX + 3.10, 0.96, FLOOR_Y + 1.00, FLOOR_Y + 3.00),
    ]
    b.wall("x", S_WALL - T / 2.0, W, E, EAVES_Y, m["clapboard"], gaps=front_gaps, thick=T, bottom=FLOOR_Y)
    # Front double doors pinned open inward + white trim casing
    b.box((CX, FLOOR_Y + 2.36, S_WALL + 0.03), (2.06, 0.12, 0.10), m["white_trim"])
    for fx in (CX - 0.91, CX + 0.91):
        b.box((fx, FLOOR_Y + 1.15, S_WALL + 0.02), (0.12, 2.30, 0.08), m["white_trim"])
    for side in (-1, 1):
        b.box((CX + side * 0.82, FLOOR_Y + 1.13, S_WALL - T - 0.41), (0.06, 2.24, 0.78), m["door"], solid=True)
    for wx in (CX - 3.10, CX + 3.10):
        add_lancet_x(b, S_WALL - T / 2.0, +1, wx, FLOOR_Y + 1.00, FLOOR_Y + 2.36, FLOOR_Y + 3.00, 0.96, m)

    # West wall (-X): 5 evenly spaced pale amber Carpenter Gothic lancet windows
    west_zs = (-6.40, -3.20, 0.00, 3.20, 6.40)
    west_gaps = [(wz, 1.00, FLOOR_Y + 1.00, FLOOR_Y + 3.08) for wz in west_zs]
    b.wall("z", W + T / 2.0, N_WALL + T, S_WALL - T, EAVES_Y, m["clapboard"], gaps=west_gaps, thick=T, bottom=FLOOR_Y)
    for wz in west_zs:
        add_lancet_z(b, W + T / 2.0, -1, wz, FLOOR_Y + 1.00, FLOOR_Y + 2.40, FLOOR_Y + 3.08, 1.00, m)

    # East wall (+X): 4 lancet windows + open accessible side door at z = +0.90 (1.40 x 2.24 m)
    east_zs = (-6.40, -3.20, 4.10, 6.80)
    east_gaps = [(wz, 1.00, FLOOR_Y + 1.00, FLOOR_Y + 3.08) for wz in east_zs] + [
        (0.90, 1.40, FLOOR_Y, FLOOR_Y + 2.24),
    ]
    b.wall("z", E - T / 2.0, N_WALL + T, S_WALL - T, EAVES_Y, m["clapboard"], gaps=east_gaps, thick=T, bottom=FLOOR_Y)
    for wz in east_zs:
        add_lancet_z(b, E - T / 2.0, +1, wz, FLOOR_Y + 1.00, FLOOR_Y + 2.40, FLOOR_Y + 3.08, 1.00, m)
    b.box((E + 0.03, FLOOR_Y + 2.30, 0.90), (0.10, 0.12, 1.64), m["white_trim"])
    b.box((E - T - 0.38, FLOOR_Y + 1.10, 0.22), (0.74, 2.18, 0.06), m["door"], solid=True)

    # North rear wall (-Z): blank sanctuary wall behind lectern (lean-to attaches cleanly on exterior)
    b.wall("x", N_WALL + T / 2.0, W, E, EAVES_Y, m["clapboard"], thick=T, bottom=FLOOR_Y)

    # White vertical corner boards & subtle clapboard cornice fascia
    for cx_c in (W, E):
        for cz_c in (N_WALL, S_WALL):
            b.box((cx_c, (FLOOR_Y + EAVES_Y) / 2.0, cz_c), (0.16, EAVES_Y - FLOOR_Y, 0.16), m["white_trim"])

    # --- 3. Steep Carpenter Gothic Gable Roof, Front Gable Lancet & 9.00 m Louvered Wooden Belfry ---
    gable_pts = [(W, EAVES_Y), (E, EAVES_Y), (CX, RIDGE_Y)]
    add_prism_x(b.seen, N_WALL, N_WALL + T, gable_pts, m["clapboard"])
    add_prism_x(b.solid, N_WALL, N_WALL + T, gable_pts, b.first)
    add_prism_x(b.seen, S_WALL - T, S_WALL, gable_pts, m["clapboard"])
    add_prism_x(b.solid, S_WALL - T, S_WALL, gable_pts, b.first)
    # Decorative tall narrow amber lancet accent mounted cleanly in the steep front gable
    gb_glass = [(CX - 0.34, 4.70), (CX + 0.34, 4.70), (CX + 0.34, 5.55), (CX, 6.08), (CX - 0.34, 5.55)]
    add_prism_x(b.seen, S_WALL, S_WALL + 0.06, gb_glass, m["glass_amber"])
    for side in (-1, 1):
        b.box((CX + side * 0.38, 5.12, S_WALL + 0.04), (0.08, 0.88, 0.08), m["white_trim"])
        b.beam((CX + side * 0.38, 5.55, S_WALL + 0.04), (CX, 6.14, S_WALL + 0.04), 0.08, 0.08, m["white_trim"])
    b.box((CX, 4.66, S_WALL + 0.05), (0.92, 0.08, 0.12), m["white_trim"])

    # Steep pitched dark-shingle roof slabs with Carpenter Gothic overhang (ov_x = 0.42 m, ov_z = 0.36 m)
    rz0, rz1 = N_WALL - 0.36, S_WALL + 0.36
    slope = (RIDGE_Y - EAVES_Y) / (NW / 2.0)
    ov_x = 0.42
    eave_out_y = EAVES_Y - slope * ov_x
    for side in (-1, 1):
        xo = CX + side * (NW / 2.0 + ov_x)
        prof = [
            (xo, eave_out_y),
            (CX, RIDGE_Y),
            (CX, RIDGE_Y + 0.16),
            (xo, eave_out_y + 0.16),
        ]
        if side < 0:
            prof = list(reversed(prof))
        add_prism_x(b.seen, rz0, rz1, prof, m["shingle"])
        add_prism_x(b.solid, rz0, rz1, prof, b.first)
        # Carpenter Gothic white bargeboard / vergeboard trim along front gable rake
        b.beam((xo, eave_out_y + 0.04, S_WALL + 0.32), (CX, RIDGE_Y + 0.06, S_WALL + 0.32), 0.08, 0.14, m["white_trim"])
    # Roof ridge cap & front gable wooden king-post finial
    b.box((CX, RIDGE_Y + 0.14, (rz0 + rz1) / 2.0), (0.24, 0.14, rz1 - rz0), m["shingle"])
    b.box((CX, RIDGE_Y + 0.30, S_WALL + 0.32), (0.09, 0.64, 0.09), m["white_trim"])

    # Short Louvered Wooden Belfry reaching EXACTLY 9.00 m (centred on front third of ridge at z = +5.40)
    bf_z = 5.40
    # Square white clapboard belfry base seated cleanly through steep roof ridge (y = 6.20..7.46 m)
    b.box((CX, 6.83, bf_z), (1.72, 1.26, 1.72), m["clapboard"], solid=True)
    b.box((CX, 7.50, bf_z), (1.88, 0.09, 1.88), m["white_trim"])
    # Louvered wooden belfry stage (y = 7.54..8.26 m): 4 white corner posts + recessed horizontal louvers
    b.box((CX, 7.90, bf_z), (1.42, 0.72, 1.42), m["belfry_louver"], solid=True)
    for k in range(5):
        ly = 7.62 + k * 0.14
        b.box((CX, ly, bf_z), (1.48, 0.05, 1.48), m["white_trim"])
    for sx in (-0.76, 0.76):
        for sz in (-0.76, 0.76):
            b.box((CX + sx, 7.90, bf_z + sz), (0.14, 0.76, 0.14), m["white_trim"])
    # Belfry cornice & axis-aligned square pyramidal shingle cap + brass finial reaching EXACTLY 9.00 m
    b.box((CX, 8.30, bf_z), (1.92, 0.09, 1.92), m["white_trim"])
    b.box((CX, 8.44, bf_z), (1.84, 0.20, 1.84), m["shingle"])
    b.box((CX, 8.61, bf_z), (1.32, 0.16, 1.32), m["shingle"])
    b.box((CX, 8.75, bf_z), (0.76, 0.14, 0.76), m["shingle"])
    b.box((CX, 8.85, bf_z), (0.34, 0.08, 0.34), m["shingle"])
    b.box((CX, 8.91, bf_z), (0.08, 0.18, 0.08), m["brass"])

    # --- 4. Front Entry Porch, Gable Hood & 3 Broad Steps (dual 0.90 m handrails!) ---
    stoop_z0, stoop_z1 = S_WALL, S_WALL + 1.70  # +9.00..+10.70 m
    stoop_w = 3.40
    # Solid brick-faced stoop base (y = 0.00..0.48) topped with wood porch deck flush at FLOOR_Y = 0.54 m
    b.box((CX, (FLOOR_Y - 0.06) / 2.0, (stoop_z0 + stoop_z1) / 2.0), (stoop_w, FLOOR_Y - 0.06, stoop_z1 - stoop_z0), m["brick_base"], solid=True)
    b.box((CX, FLOOR_Y - 0.03, (stoop_z0 + stoop_z1) / 2.0), (stoop_w + 0.12, 0.06, stoop_z1 - stoop_z0 + 0.08), m["wood_floor"], solid=True)
    # Two white chamfered porch posts + pitched Carpenter Gothic entry hood (clear of front lancets!)
    for side in (-1, 1):
        px = CX + side * 1.48
        b.box((px, FLOOR_Y + 1.25, stoop_z1 - 0.18), (0.16, 2.50, 0.16), m["white_trim"], solid=True)
    # Stoop hood roof (y = 3.04..3.88 m, width 3.60 m -> CX +- 1.80, clear of lancets at CX +- 3.10!)
    hood_pts = [(CX - 1.74, 3.04), (CX + 1.74, 3.04), (CX, 3.84)]
    add_prism_x(b.seen, stoop_z0 - 0.06, stoop_z1 + 0.14, hood_pts, m["white_trim"])
    for side in (-1, 1):
        xo = CX + side * 1.90
        hp = [(xo, 2.96), (CX, 3.84), (CX, 3.96), (xo, 3.08)]
        if side < 0:
            hp = list(reversed(hp))
        add_prism_x(b.seen, stoop_z0 - 0.04, stoop_z1 + 0.22, hp, m["shingle"])
        add_prism_x(b.solid, stoop_z0 - 0.04, stoop_z1 + 0.22, hp, b.first)
    # Guardrails closing left/right open edges of stoop deck (y = 0.54 m)
    for side in (-1, 1):
        gx = CX + side * (stoop_w / 2.0 - 0.06)
        add_rail(b, (gx, FLOOR_Y, stoop_z0 + 0.04), (gx, FLOOR_Y, stoop_z1 - 0.06), m["iron"])
        # Short front stoop rail outboard of 2.30 m steps
        add_rail(b, (gx, FLOOR_Y, stoop_z1 - 0.06), (CX + side * 1.15, FLOOR_Y, stoop_z1 - 0.06), m["iron"])

    # 3 front steps descending from stoop (3 x 0.18 m = 0.54 m, tread 0.30 m, width 2.30 m)
    stair_w = 2.30
    tread = 0.30
    for i in range(2):
        step_top = FLOOR_Y - (i + 1) * 0.18
        sz = stoop_z1 + (i + 0.5) * tread
        b.box((CX, step_top / 2.0, sz), (stair_w, step_top, tread + 0.02), m["concrete"], solid=True)
    stair_z_end = stoop_z1 + 2 * tread  # +11.30 m
    # Dual handrails on BOTH sides of steps at 0.90 m parallel to nosing line, flush with step edges
    for side in (-1, 1):
        rx = CX + side * (stair_w / 2.0 - 0.05)
        add_rail(b, (rx, FLOOR_Y, stoop_z1 - 0.06), (rx, 0.00, stair_z_end + 0.08), m["iron"], h=0.90)

    # --- 5. East (+X) Single-Flight 1:12.22 Accessible Ramp (y = 0.00 -> 0.54 m, rise <= 0.76 m!) ---
    rx0, rx1 = E + 0.04, E + 1.44  # width 1.40 m (+4.24 .. +5.64)
    rxm = (rx0 + rx1) / 2.0
    # Bottom level landing (z = +8.60..+10.10, 1.50 m long, flush pad)
    b.box((rxm, 0.02, 9.35), (1.40, 0.04, 1.50), m["concrete"], solid=True)
    # Ramp flight (z = +8.60 -> +2.00, run 6.60 m, rise 0.00 -> 0.54 m, slope 1:12.22)
    r_pts = [(8.60, 0.00), (2.00, FLOOR_Y), (2.00, 0.00)]
    add_prism_z(b.seen, rx0, rx1, r_pts, m["concrete"])
    add_prism_z(b.solid, rx0, rx1, r_pts, b.first)
    # Top level landing outside East side door (z = -0.20..+2.00, 2.20 m long, y = 0.54 m)
    b.box((rxm, FLOOR_Y / 2.0, 0.90), (1.40, FLOOR_Y, 2.20), m["concrete"], solid=True)
    # Continuous handrails on BOTH sides of ramp & full drop-edge guards on landings
    add_rail(b, (rx1 - 0.06, 0.00, 10.05), (rx1 - 0.06, 0.00, 8.60), m["iron"])
    add_rail(b, (rx1 - 0.06, 0.00, 8.60), (rx1 - 0.06, FLOOR_Y, 2.00), m["iron"])
    add_rail(b, (rx1 - 0.06, FLOOR_Y, 2.00), (rx1 - 0.06, FLOOR_Y, -0.15), m["iron"])
    # North edge guard closing top landing drop
    add_rail(b, (rx0 + 0.06, FLOOR_Y, -0.15), (rx1 - 0.06, FLOOR_Y, -0.15), m["iron"])
    # Wall-side handrail along ramp (stops cleanly at z = +1.70 just south of open east door 0.20..1.60)
    add_rail(b, (rx0 + 0.06, 0.00, 10.05), (rx0 + 0.06, 0.00, 8.60), m["iron"])
    add_rail(b, (rx0 + 0.06, 0.00, 8.60), (rx0 + 0.06, FLOOR_Y, 2.00), m["iron"])
    add_rail(b, (rx0 + 0.06, FLOOR_Y, 2.00), (rx0 + 0.06, FLOOR_Y, 1.70), m["iron"])

    # --- 6. Plain Walkable Meetinghouse Interior: Oak Benches, Lectern, Bare Globe Lights ---
    # Exposed Carpenter Gothic timber ceiling tie-beams (y = 4.24 m) + 6 bare hanging globe lights on solid rods
    for bz in (-5.60, -1.60, 2.40, 6.00):
        b.box((CX, EAVES_Y - 0.08, bz), (NW - 2 * T, 0.16, 0.16), m["timber"])
    for lz in (-5.60, -1.60, 2.40):
        for side in (-1, 1):
            lx = CX + side * 2.15
            # Solid iron drop rod from ceiling beam (y = 4.22 -> 3.04) + bare glass globe (0.28 m dia)
            b.box((lx, 3.63, lz), (0.04, 1.18, 0.04), m["iron"])
            b.seen.disc(bl((lx, 2.94, lz)), 0.14, 0.24, m["globe_light"], axis="z", sides=10)

    # 10 plain grounded oak benches (5 each side of central 1.70 m aisle, clear of side door at z = +0.90)
    for pz in (5.60, 3.60, -1.40, -3.40, -5.40):
        for side in (-1, 1):
            px = CX + side * 2.55
            b.box((px, FLOOR_Y + 0.44, pz), (2.90, 0.06, 0.40), m["oak_bench"], solid=True)
            b.box((px, FLOOR_Y + 0.72, pz + 0.18), (2.90, 0.34, 0.05), m["oak_bench"], solid=True)
            for end in (-1.36, 1.36):
                b.box((px + end, FLOOR_Y + 0.43, pz + 0.02), (0.07, 0.86, 0.42), m["oak_bench"], solid=True)

    # Low wooden dais (0.22 m step) & plain oak lectern at north end (z = -8.70..-6.80)
    b.box((CX, FLOOR_Y + 0.11, -7.75), (6.40, 0.22, 1.90), m["wood_floor"], solid=True)
    # Lectern grounded on dais
    b.box((CX, FLOOR_Y + 0.22 + 0.54, -7.25), (0.64, 1.08, 0.48), m["oak_bench"], solid=True)
    b.box((CX, FLOOR_Y + 0.22 + 1.10, -7.25), (0.76, 0.06, 0.56), m["timber"], solid=True)
    # Plain wooden collection box on grounded post right inside front door
    b.box((CX - 1.45, FLOOR_Y + 0.52, S_WALL - 0.78), (0.12, 1.04, 0.12), m["timber"], solid=True)
    b.box((CX - 1.45, FLOOR_Y + 1.08, S_WALL - 0.78), (0.34, 0.26, 0.28), m["oak_bench"], solid=True)

    # --- 7. Rear Pantry Lean-To (-Z, z = -12.20..-9.00) & Wednesday Firewood Rack ---
    lt_w = 6.20
    lt_x0 = W + 0.20            # -5.60
    lt_x1 = lt_x0 + lt_w        # +0.60 (leaves east side x = +0.60..+4.00 for sheltered firewood rack!)
    lt_xm = (lt_x0 + lt_x1) / 2.0
    lt_z0, lt_z1 = N_WALL - 3.20, N_WALL   # -12.20 .. -9.00
    lt_t = 0.22
    lt_floor = 0.04
    lt_h_back = 2.48
    lt_h_front = 3.38

    # Walkable concrete floor pad at grade (flush entry!)
    b.box((lt_xm, lt_floor / 2.0, (lt_z0 + lt_z1) / 2.0), (lt_w, lt_floor, 3.20), m["concrete"], solid=True)
    # North rear wall of lean-to with pantry window
    b.wall("x", lt_z0 + lt_t / 2.0, lt_x0, lt_x1, lt_h_back, m["clapboard"],
           gaps=[(lt_xm, 1.40, 1.05, 1.95)], thick=lt_t, bottom=0.0)
    b.box((lt_xm, 1.50, lt_z0 + lt_t / 2.0), (1.36, 0.86, 0.05), m["glass_clear"], solid=True)
    b.box((lt_xm, 1.01, lt_z0 - 0.03), (1.56, 0.08, 0.12), m["white_trim"])
    # West wall of lean-to: flush walkable pantry door (1.30 x 2.15 m, z = -10.60)
    b.wall("z", lt_x0 + lt_t / 2.0, lt_z0 + lt_t, lt_z1, lt_h_back, m["clapboard"],
           gaps=[(-10.60, 1.30, 0.00, 2.15)], thick=lt_t, bottom=0.0)
    # East wall of lean-to (solid beside firewood bay)
    b.wall("z", lt_x1 - lt_t / 2.0, lt_z0 + lt_t, lt_z1, lt_h_back, m["clapboard"], thick=lt_t, bottom=0.0)
    # Triangular side gable wedges closing shed roof slope on west & east sides of lean-to
    wed = [(lt_z0, lt_h_back), (lt_z1, lt_h_back), (lt_z1, lt_h_front)]
    add_prism_z(b.seen, lt_x0, lt_x0 + lt_t, wed, m["clapboard"])
    add_prism_z(b.seen, lt_x1 - lt_t, lt_x1, wed, m["clapboard"])
    # Continuous shed roof extending east over the Wednesday firewood bay (x = lt_x0 - 0.25 .. E - 0.20)
    roof_x0, roof_x1 = lt_x0 - 0.25, E - 0.20
    lt_slope = (lt_h_front - lt_h_back) / 3.20
    lt_roof_pts = [
        (lt_z0 - 0.26, lt_h_back - lt_slope * 0.26),
        (lt_z1, lt_h_front),
        (lt_z1, lt_h_front + 0.14),
        (lt_z0 - 0.26, lt_h_back - lt_slope * 0.26 + 0.14),
    ]
    add_prism_z(b.seen, roof_x0, roof_x1, lt_roof_pts, m["shingle"])
    add_prism_z(b.solid, roof_x0, roof_x1, lt_roof_pts, b.first)
    # Support posts holding up the east firewood shelter extension
    for pz in (lt_z0 + 0.14, lt_z1 - 0.20):
        ph = lt_h_back + lt_slope * (pz - lt_z0)
        b.box((roof_x1 - 0.16, ph / 2.0, pz), (0.14, ph, 0.14), m["white_trim"], solid=True)

    # Pantry interior: wooden shelving against north/east walls stocked with canned goods & crates
    b.box((lt_x1 - 0.56, 0.90, -10.50), (0.52, 1.80, 2.20), m["timber"], solid=True)
    for row_i, cy in enumerate((0.46, 0.94, 1.42)):
        for k in range(5):
            cz = -11.35 + k * 0.42
            cm = m[("can_red", "can_gold", "can_green")[(row_i + k) % 3]]
            b.seen.disc(bl((lt_x1 - 0.72, cy, cz)), 0.065, 0.18, cm, axis="z", sides=8)
    # Grounded wooden pantry crates near door
    b.box((lt_xm - 0.60, 0.24, -11.40), (0.76, 0.40, 0.56), m["oak_bench"], solid=True)
    b.box((lt_xm + 0.30, 0.24, -11.40), (0.76, 0.40, 0.56), m["oak_bench"], solid=True)

    # Stacked Wednesday firewood rack under the east lean-to eave (x = +0.90..+3.60, z = -11.60..-9.60)
    fw_x0, fw_x1 = lt_x1 + 0.30, roof_x1 - 0.40
    fw_xm = (fw_x0 + fw_x1) / 2.0
    fw_z = -10.55
    # Grounded timber rack rails & end uprights
    b.box((fw_xm, 0.08, fw_z), (fw_x1 - fw_x0, 0.16, 0.64), m["timber"], solid=True)
    for ex in (fw_x0 + 0.06, fw_x1 - 0.06):
        b.box((ex, 0.72, fw_z), (0.10, 1.44, 0.64), m["timber"], solid=True)
    # 5 neatly stacked rows of chunky split-firewood logs (>= 10 cm diameter)
    for row in range(5):
        ly = 0.24 + row * 0.18
        n_logs = 10 - (row % 2)
        for k in range(n_logs):
            lx = fw_x0 + 0.24 + k * ((fw_x1 - fw_x0 - 0.48) / max(1, n_logs - 1))
            mat_log = m["firewood"] if (row + k) % 2 == 0 else m["bark"]
            b.seen.disc(bl((lx, ly, fw_z)), 0.085, 0.58, mat_log, axis="y", sides=6)
    b.hit((fw_xm, 0.62, fw_z), (fw_x1 - fw_x0, 1.08, 0.62))

    # --- 8. Movable-Letter Message Board (`sign_panel`, 4 lines) by Front-West Steps ---
    sx, sz = CX - 4.45, S_WALL + 1.85  # (-5.25, +10.85, clear of front-west lancet window!)
    for px in (sx - 0.74, sx + 0.74):
        b.box((px, 0.80, sz), (0.11, 1.60, 0.11), m["white_trim"], solid=True)
    b.box((sx, 1.32, sz), (1.72, 0.98, 0.15), m["white_trim"], solid=True)
    b.box((sx, 1.32, sz + 0.09), (1.56, 0.82, 0.04), m["sign_panel"])
    # Small Carpenter Gothic shingle cap over message board
    b.box((sx, 1.87, sz), (1.92, 0.12, 0.28), m["shingle"])

    notes = (
        "Walnut Street Gospel Hall (1906/1934, `oxgate_church_clapboard`): 10.0 x 18.0 m white-painted "
        "clapboard Carpenter Gothic meetinghouse over low red-brick foundation (FLOOR_Y = 0.54 m), "
        "steep shingle gable roof, pale amber pointed-arch lancet windows, short louvered wooden belfry "
        "reaching 9.00 m, front gable porch with 3 steps (dual 0.90 m handrails) to double doors "
        "(1.70 x 2.30 m), single-flight 1:12.22 east accessible ramp (6.60 m run, >= 1.50 m level "
        "landings, dual rails & edge guards) to east side door (1.40 x 2.24 m), plain interior (10 "
        "grounded oak benches, lectern, collection box, 6 bare hanging globe lights), walkable rear "
        "pantry lean-to with canned-goods shelves & sheltered stacked firewood rack, and 4-line "
        "`sign_panel` board. Fits <= 22.0 x 27.9 m lot."
    )
    record = oc.export("oxgate_church_clapboard", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("oxgate_church_clapboard", record["size_m"])
    return record


if __name__ == "__main__":
    build()
