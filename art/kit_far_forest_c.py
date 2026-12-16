"""Forest Beyond the Edge (Item 564): Far Forest Block C — River-Bottom Poplars & Creek Gap (200 x 200 m).

`kit_far_forest_c`: distant forest canopy tile (200 x 200 m, <= 1,500 tris, 1 seen part, NO collider)
for the woodland perimeter beyond the playable squares. River-bottom woodland mix with tall slender
poplars and cottonwoods framing a winding creek gap (open at x = 0 on both -Y and +Y edges so creek
tiles chain cleanly) with dark creek water and mossy banks visible inside the break. East/west edges
share the exact perimeter profile of `kit_far_forest_a` and `_b` for seamless side-by-side tiling.

Run with:  python3 art/build.py kit_far_forest_c
Writes mods/base/models/kit_far_forest_c.glb and art/data/kit_far_forest_c.json.
"""
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import bmesh
import oc_build as oc

# Palette anchored to art/street.py (bark #5b4632, leaves #4a7a40, leaves_dark #35592f)
COLOURS = {
    "leaves": "#4a7a40",            # river-bottom broadleaf matching tree_poplar / tree_oak
    "leaves_dark": "#35592f",       # shaded canopy underside & hollows
    "leaves_poplar": "#5b8d47",     # tall bright poplar / cottonwood spindles
    "leaves_willow": "#67944f",     # lighter riverbank willow & sycamore tops
    "understory": "#2c4026",        # riverbank brush & reeds
    "creek_bank": "#434c33",        # mossy creek-bank mud & sedge
    "creek_water": "#263b3b",       # dark shaded woodland creek channel
    "bark": "#5b4632",              # trunk bark matching art/street.py
    "bark_poplar": "#6d675c",       # paler grey-brown cottonwood & sycamore trunks
    "forest_shade": "#151c15",      # deep interior woodland shadow behind trunks
    "snag": "#90897b",              # bleached river-bottom deadwood snags
}

HALF = 100.0
GRID = 14


def edge_height(u):
    """Shared symmetric perimeter height matching kit_far_forest_a/_b on forested edges."""
    t = math.pi * u / HALF
    return 16.2 + 2.4 * math.cos(2.0 * t) + 1.4 * math.cos(4.0 * t) + 0.8 * math.cos(6.0 * t)


def edge_skirt_z(u):
    t = math.pi * u / HALF
    return 10.6 + 1.8 * math.cos(3.0 * t) + 1.1 * math.cos(5.0 * t)


def creek_center_x(y):
    """Meandering creek channel centred at x=0 on y=+-100 so creek tiles chain end-to-end."""
    return 24.0 * math.sin(math.pi * y / HALF)


def creek_factor(x, y):
    """0.0 inside creek channel (|dx| <= 9 m), smoothly rising to 1.0 in full woods (|dx| >= 28 m)."""
    dx = abs(x - creek_center_x(y))
    if dx <= 9.0:
        return 0.0
    if dx >= 28.0:
        return 1.0
    u = (dx - 9.0) / 19.0
    return u * u * (3.0 - 2.0 * u)


def add_poplar_spindle(part, cx, cy, z_base, rad, h, mat_top, mat_dark, rng):
    """Tall narrow 4-sided poplar spindle crown matching art/street.py tree_poplar (14 tris)."""
    part.lathe(
        (cx, cy),
        [(z_base, rad * 0.72), (z_base + h * 0.48, rad), (z_base + h, 0.0)],
        4,
        [mat_dark, mat_top],
        turn=rng.uniform(10.0, 35.0),
        lean=(rng.uniform(-0.025, 0.025), rng.uniform(-0.025, 0.025)),
    )


def add_snag(part, cx, cy, z0, h, mat):
    """Pale weathered cottonwood dead snag beside the creek gap (all limbs >= 0.24 m)."""
    part.lathe((cx, cy), [(z0, 0.56), (z0 + h * 0.65, 0.34), (z0 + h, 0.14)], 4, mat, turn=25, lean=(-0.04, 0.03))
    tx = cx - 0.04 * h * 0.65
    ty = cy + 0.03 * h * 0.65
    part.beam((tx, ty, z0 + h * 0.62), (tx + 2.6, ty + 1.4, z0 + h * 0.90), 0.32, 0.32, mat, 0.14, 0.14)
    part.beam((tx, ty, z0 + h * 0.72), (tx - 2.2, ty - 1.4, z0 + h * 0.96), 0.26, 0.26, mat, 0.12, 0.12)


def build():
    oc.reset()
    rng = random.Random(56403)
    m = {k: oc.mat(k, v, rough=0.94) for k, v in COLOURS.items()}
    p = oc.Part("kit_far_forest_c")

    # --- 1. Continuous 14x14 Canopy & Winding Creek-Gap Mesh (392 tris) ---
    xs = [-HALF + (2.0 * HALF * i) / GRID for i in range(GRID + 1)]
    ys = [-HALF + (2.0 * HALF * j) / GRID for j in range(GRID + 1)]
    verts = [[None] * (GRID + 1) for _ in range(GRID + 1)]
    zs = [[0.0] * (GRID + 1) for _ in range(GRID + 1)]

    for i, x in enumerate(xs):
        for j, y in enumerate(ys):
            on_x = (i == 0 or i == GRID)
            on_y = (j == 0 or j == GRID)
            cf = creek_factor(x, y)
            if on_x and on_y:
                base_z = edge_height(HALF)
            elif on_x:
                base_z = edge_height(y)
            elif on_y:
                base_z = edge_height(x)
            else:
                d_edge = min(HALF - abs(x), HALF - abs(y))
                blend = min(1.0, d_edge / 24.0)
                wave = (
                    17.8
                    + 2.8 * math.sin(x * 0.065 - 0.3) * math.cos(y * 0.060 + 0.5)
                    + rng.uniform(-2.2, 2.8)
                )
                eh = 0.5 * (edge_height(x) + edge_height(y))
                base_z = max(14.0, min(23.2, eh * (1.0 - blend) + wave * blend))
            # Carve open creek ravine smoothly down to z = 0.15 m along the channel!
            z = 0.15 + (base_z - 0.15) * cf
            zs[i][j] = z
            jx = 0.0 if on_x else rng.uniform(-1.8, 1.8) * (0.3 + 0.7 * cf)
            jy = 0.0 if on_y else rng.uniform(-1.8, 1.8) * (0.3 + 0.7 * cf)
            verts[i][j] = p._v(x + jx, y + jy, z)

    s_water = p._slot(m["creek_water"])
    s_bank = p._slot(m["creek_bank"])
    s_dark = p._slot(m["leaves_dark"])
    s_leaf = p._slot(m["leaves"])
    s_pop = p._slot(m["leaves_poplar"])
    s_wil = p._slot(m["leaves_willow"])

    for i in range(GRID):
        for j in range(GRID):
            v00, v10, v11, v01 = verts[i][j], verts[i + 1][j], verts[i + 1][j + 1], verts[i][j + 1]
            z_avg = 0.25 * (zs[i][j] + zs[i + 1][j] + zs[i + 1][j + 1] + zs[i][j + 1])
            if z_avg < 1.6:
                slot = s_water
            elif z_avg < 6.5:
                slot = s_bank
            elif z_avg < 14.5:
                slot = s_dark
            elif z_avg < 17.6:
                slot = s_leaf
            elif z_avg < 19.8:
                slot = s_pop
            else:
                slot = s_wil
            tris = ((v00, v10, v11), (v00, v11, v01)) if (i + j) % 2 == 0 else ((v00, v10, v01), (v10, v11, v01))
            for tri in tris:
                f = p.bm.faces.new(tri)
                f.material_index = slot
                f.smooth = False

    # --- 2. Flush Edge Walls (Opening Cleanly Around the Creek Mouth on -Y and +Y!) ---
    shade_slot = p._slot(m["forest_shade"])
    brush_slot = p._slot(m["understory"])

    def build_edge_wall(outer_verts, coords_uv, outward_normal, z_vals):
        nx, ny = outward_normal
        hem_verts, mid_verts, bot_verts = [], [], []
        for idx, (px, py, u) in enumerate(coords_uv):
            top_z = z_vals[idx]
            cf = creek_factor(px, py)
            hz = min(top_z - 0.2, edge_skirt_z(u) * cf + 0.10 * (1.0 - cf))
            bz = min(hz - 0.1, (2.6 + 0.9 * math.cos(5.0 * math.pi * u / HALF)) * cf)
            hem_verts.append(p._v(px - nx * 0.2, py - ny * 0.2, max(0.05, hz)))
            mid_verts.append(p._v(px - nx * 0.4, py - ny * 0.4, max(-0.2, bz)))
            bot_verts.append(p._v(px - nx * 0.1, py - ny * 0.1, -1.0))
        for k in range(len(outer_verts) - 1):
            if z_vals[k] < 1.8 and z_vals[k + 1] < 1.8:
                # Inside creek mouth: just close thin water lip down to -1.0 m so creek stays visually open!
                f = p.bm.faces.new((outer_verts[k], bot_verts[k], bot_verts[k + 1], outer_verts[k + 1]))
                f.material_index = s_water
                f.smooth = False
                continue
            for quad, slot in (
                ((outer_verts[k], hem_verts[k], hem_verts[k + 1], outer_verts[k + 1]), s_dark),
                ((hem_verts[k], mid_verts[k], mid_verts[k + 1], hem_verts[k + 1]), shade_slot),
                ((mid_verts[k], bot_verts[k], bot_verts[k + 1], mid_verts[k + 1]), brush_slot),
            ):
                f = p.bm.faces.new(quad)
                f.material_index = slot
                f.smooth = False

    build_edge_wall([verts[i][0] for i in range(GRID + 1)], [(xs[i], -HALF, xs[i]) for i in range(GRID + 1)],
                    (0.0, -1.0), [zs[i][0] for i in range(GRID + 1)])
    build_edge_wall([verts[GRID][j] for j in range(GRID + 1)], [(HALF, ys[j], ys[j]) for j in range(GRID + 1)],
                    (1.0, 0.0), [zs[GRID][j] for j in range(GRID + 1)])
    build_edge_wall([verts[i][GRID] for i in range(GRID, -1, -1)], [(xs[i], HALF, xs[i]) for i in range(GRID, -1, -1)],
                    (0.0, 1.0), [zs[i][GRID] for i in range(GRID, -1, -1)])
    build_edge_wall([verts[0][j] for j in range(GRID, -1, -1)], [(-HALF, ys[j], ys[j]) for j in range(GRID, -1, -1)],
                    (-1.0, 0.0), [zs[0][j] for j in range(GRID, -1, -1)])

    # --- 3. Clustered River-Bottom Trunks (Skipping Open Creek Channel!) ---
    def add_trunk(tx, ty, top_z):
        mat_b = m["bark_poplar"] if rng.random() < 0.55 else m["bark"]
        r0 = rng.uniform(0.68, 1.15)
        r1 = r0 * 0.56
        p.lathe((tx, ty), [(-1.0, r0), (top_z, r1)], 3, mat_b, turn=rng.uniform(0.0, 60.0),
                lean=(rng.uniform(-0.04, 0.04), rng.uniform(-0.04, 0.04)))

    # East/west sides: 10 clustered trunks each (20 trunks)
    ew_offsets = [-91.0, -83.0, -56.0, -39.0, -32.0, -4.0, 18.0, 26.0, 62.0, 86.0]
    for side in (-1.0, 1.0):
        for base_u in ew_offsets:
            u = max(-96.0, min(96.0, base_u + rng.uniform(-3.0, 3.0)))
            add_trunk(side * (HALF - rng.uniform(0.15, 0.70)), u, edge_skirt_z(u) + 1.4)
    # North/south sides: 8 trunks each, flanking the open creek gap (|x| >= 24 m) -> 16 trunks (36 total = 288 tris)
    ns_offsets = [-90.0, -80.0, -56.0, -32.0, 32.0, 56.0, 80.0, 90.0]
    for side in (-1.0, 1.0):
        for base_u in ns_offsets:
            u = max(-96.0, min(96.0, base_u + rng.uniform(-3.0, 3.0)))
            add_trunk(u, side * (HALF - rng.uniform(0.15, 0.70)), edge_skirt_z(u) + 1.4)

    # --- 4. 24 Tall Slender River-Bottom Poplars Framing the Creek Banks & Woods (336 tris) ---
    pop_mats = [m["leaves_poplar"], m["leaves_willow"], m["leaves"]]
    # 12 poplars lining both banks of the meandering creek (clearly defining the creek corridor from 400 m!)
    for k in range(6):
        py = -78.0 + k * 31.0 + rng.uniform(-5.0, 5.0)
        cx_c = creek_center_x(py)
        for bank in (-1.0, 1.0):
            px = max(-90.0, min(90.0, cx_c + bank * rng.uniform(22.0, 30.0)))
            add_poplar_spindle(p, px, py, 10.5, rng.uniform(3.4, 4.8), rng.uniform(13.5, 18.5),
                               rng.choice(pop_mats), m["leaves_dark"], rng)
    # 12 additional poplars scattered through east & west bottomland woods
    for _ in range(12):
        for _try in range(10):
            px = rng.uniform(-86.0, 86.0)
            py = rng.uniform(-86.0, 86.0)
            if abs(px - creek_center_x(py)) > 30.0:
                add_poplar_spindle(p, px, py, 13.5, rng.uniform(3.6, 5.2), rng.uniform(10.5, 15.0),
                                   rng.choice(pop_mats), m["leaves_dark"], rng)
                break

    # --- 5. Two Bleached River-Bottom Dead Snags Flanking the Creek Corridor ---
    add_snag(p, creek_center_x(-42.0) - 26.0, -42.0, 11.5, 13.5, m["snag"])
    add_snag(p, creek_center_x(46.0) + 27.0, 46.0, 11.5, 13.8, m["snag"])

    bmesh.ops.recalc_face_normals(p.bm, faces=p.bm.faces)
    notes = (
        "Far forest block C (`kit_far_forest_c`, 200 x 200 m, NO collider): river-bottom woodland mix "
        "with 24 tall slender poplar spindles (up to 29 m) and 2 bleached cottonwood dead snags framing "
        "a winding creek gap (open at x = 0 on both -Y and +Y edges so creek blocks chain seamlessly) "
        "exposing dark creek water and mossy banks. East/west sides share the exact perimeter profile "
        "of `kit_far_forest_a` and `_b` for zero-seam side-by-side tiling at 400 m. Palette matched to art/street.py."
    )
    record = oc.export("kit_far_forest_c", [p], notes=notes)
    oc.preview("kit_far_forest_c", record["size_m"])
    return record


if __name__ == "__main__":
    build()
