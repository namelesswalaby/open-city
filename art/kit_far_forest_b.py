"""Forest Beyond the Edge (Item 564): Far Forest Block B — Pine-Heavy, Spiky Mix (200 x 200 m).

`kit_far_forest_b`: distant forest canopy tile (200 x 200 m, <= 1,500 tris, 1 seen part, NO collider)
for the woodland perimeter beyond the playable squares. Pine-heavy conifer mix: spiky, sawtooth
evergreen skyline at 14 to 24 m topped by 32 sharp single- and two-tier pine spires (up to 30 m)
and two weathered grey dead snags. Shares the exact symmetric perimeter profile of `kit_far_forest_a`
so A and B tiles mix seamlessly side by side and rotated 0/90/180/270 deg with zero seam from 400 m.

Run with:  python3 art/build.py kit_far_forest_b
Writes mods/base/models/kit_far_forest_b.glb and art/data/kit_far_forest_b.json.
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
    "leaves": "#4a7a40",            # scattered hardwood accents matching tree_pine / tree_oak
    "leaves_dark": "#264226",       # deep conifer shade & underside
    "leaves_pine": "#2f5630",       # primary white-pine / red-pine needle green
    "leaves_spruce": "#3c683a",     # sunlit conifer crests
    "understory": "#233420",        # low shaded brush & pine-needle edge
    "bark": "#5b4632",              # trunk bark matching tree_pine
    "bark_dark": "#392a1e",         # dark furrowed pine bark
    "forest_shade": "#131912",      # deep interior conifer shadow behind trunks
    "snag": "#8c8476",              # weathered grey deadwood snags
}

HALF = 100.0
GRID = 14


def edge_height(u):
    """Shared symmetric perimeter crown height matching kit_far_forest_a for seamless cross-tiling."""
    t = math.pi * u / HALF
    return 16.2 + 2.4 * math.cos(2.0 * t) + 1.4 * math.cos(4.0 * t) + 0.8 * math.cos(6.0 * t)


def edge_skirt_z(u):
    """Ragged overhanging conifer lower hem matching kit_far_forest_a."""
    t = math.pi * u / HALF
    return 10.6 + 1.8 * math.cos(3.0 * t) + 1.1 * math.cos(5.0 * t)


def add_snag(part, cx, cy, z0, h, mat):
    """Tall bare dead pine snag poking above the conifer canopy (all limbs >= 0.24 m thick)."""
    part.lathe((cx, cy), [(z0, 0.56), (z0 + h * 0.65, 0.32), (z0 + h, 0.14)], 4, mat, turn=18, lean=(0.03, 0.02))
    tx = cx + 0.03 * h * 0.65
    ty = cy + 0.02 * h * 0.65
    part.beam((tx, ty, z0 + h * 0.60), (tx + 2.4, ty - 1.3, z0 + h * 0.84), 0.30, 0.30, mat, 0.14, 0.14)
    part.beam((tx, ty, z0 + h * 0.74), (tx - 2.0, ty + 1.4, z0 + h * 0.94), 0.26, 0.26, mat, 0.12, 0.12)


def add_pine_spike(part, cx, cy, z_base, rad, h, mat, rng):
    """Crisp 5-sided single-cone pine top (8 tris)."""
    part.lathe(
        (cx, cy),
        [(z_base, rad), (z_base + h, 0.0)],
        5,
        mat,
        turn=rng.uniform(0.0, 72.0),
        lean=(rng.uniform(-0.03, 0.03), rng.uniform(-0.03, 0.03)),
    )


def add_tall_pine(part, cx, cy, z_base, rad, h, mat_top, mat_dark, rng):
    """Two-tier tall emergent pine spire (16 tris)."""
    turn0 = rng.uniform(0.0, 72.0)
    part.lathe((cx, cy), [(z_base, rad), (z_base + h * 0.56, 0.0)], 5, mat_dark, turn=turn0)
    part.lathe((cx, cy), [(z_base + h * 0.32, rad * 0.74), (z_base + h, 0.0)], 5, mat_top, turn=turn0 + 34.0)


def build():
    oc.reset()
    rng = random.Random(56402)
    m = {k: oc.mat(k, v, rough=0.95) for k, v in COLOURS.items()}
    p = oc.Part("kit_far_forest_b")

    # --- 1. Continuous 14x14 Jagged Conifer Canopy Base (392 tris) ---
    xs = [-HALF + (2.0 * HALF * i) / GRID for i in range(GRID + 1)]
    ys = [-HALF + (2.0 * HALF * j) / GRID for j in range(GRID + 1)]
    verts = [[None] * (GRID + 1) for _ in range(GRID + 1)]
    zs = [[0.0] * (GRID + 1) for _ in range(GRID + 1)]

    for i, x in enumerate(xs):
        for j, y in enumerate(ys):
            on_x = (i == 0 or i == GRID)
            on_y = (j == 0 or j == GRID)
            if on_x and on_y:
                z = edge_height(HALF)
            elif on_x:
                z = edge_height(y)
            elif on_y:
                z = edge_height(x)
            else:
                d_edge = min(HALF - abs(x), HALF - abs(y))
                blend = min(1.0, d_edge / 22.0)
                saw = 17.8 + 2.8 * math.sin(x * 0.095 - 0.5) * math.cos(y * 0.092 + 0.8) + rng.uniform(-3.0, 3.8)
                eh = 0.5 * (edge_height(x) + edge_height(y))
                z = max(13.6, min(23.8, eh * (1.0 - blend) + saw * blend))
            zs[i][j] = z
            jx = 0.0 if on_x else rng.uniform(-2.0, 2.0)
            jy = 0.0 if on_y else rng.uniform(-2.0, 2.0)
            verts[i][j] = p._v(x + jx, y + jy, z)

    pine_slots = [
        p._slot(m["leaves_dark"]),
        p._slot(m["leaves_pine"]),
        p._slot(m["leaves_spruce"]),
        p._slot(m["leaves"]),
    ]
    for i in range(GRID):
        for j in range(GRID):
            v00, v10, v11, v01 = verts[i][j], verts[i + 1][j], verts[i + 1][j + 1], verts[i][j + 1]
            z_avg = 0.25 * (zs[i][j] + zs[i + 1][j] + zs[i + 1][j + 1] + zs[i][j + 1])
            if z_avg < 15.8:
                slot = pine_slots[0]
            elif z_avg < 18.2:
                slot = pine_slots[1]
            elif z_avg < 20.4:
                slot = pine_slots[2]
            else:
                slot = pine_slots[3] if (i + j) % 3 == 0 else pine_slots[2]
            tris = ((v00, v10, v11), (v00, v11, v01)) if (i + j) % 2 == 0 else ((v00, v10, v01), (v10, v11, v01))
            for tri in tris:
                f = p.bm.faces.new(tri)
                f.material_index = slot
                f.smooth = False

    # --- 2. Flush Woodland Shade Skirt + Ragged Conifer Hem + Low Brush Band (336 tris) ---
    dark_slot = p._slot(m["leaves_dark"])
    shade_slot = p._slot(m["forest_shade"])
    brush_slot = p._slot(m["understory"])

    def build_edge_wall(outer_verts, coords_uv, outward_normal):
        nx, ny = outward_normal
        hem_verts, mid_verts, bot_verts = [], [], []
        for (px, py, u) in coords_uv:
            hz = edge_skirt_z(u)
            bz = 2.6 + 0.9 * math.cos(5.0 * math.pi * u / HALF)
            hem_verts.append(p._v(px - nx * 0.2, py - ny * 0.2, hz))
            mid_verts.append(p._v(px - nx * 0.4, py - ny * 0.4, bz))
            bot_verts.append(p._v(px - nx * 0.1, py - ny * 0.1, -1.0))
        for k in range(len(outer_verts) - 1):
            for quad, slot in (
                ((outer_verts[k], hem_verts[k], hem_verts[k + 1], outer_verts[k + 1]), dark_slot),
                ((hem_verts[k], mid_verts[k], mid_verts[k + 1], hem_verts[k + 1]), shade_slot),
                ((mid_verts[k], bot_verts[k], bot_verts[k + 1], mid_verts[k + 1]), brush_slot),
            ):
                f = p.bm.faces.new(quad)
                f.material_index = slot
                f.smooth = False

    build_edge_wall([verts[i][0] for i in range(GRID + 1)], [(xs[i], -HALF, xs[i]) for i in range(GRID + 1)], (0.0, -1.0))
    build_edge_wall([verts[GRID][j] for j in range(GRID + 1)], [(HALF, ys[j], ys[j]) for j in range(GRID + 1)], (1.0, 0.0))
    build_edge_wall([verts[i][GRID] for i in range(GRID, -1, -1)], [(xs[i], HALF, xs[i]) for i in range(GRID, -1, -1)], (0.0, 1.0))
    build_edge_wall([verts[0][j] for j in range(GRID, -1, -1)], [(-HALF, ys[j], ys[j]) for j in range(GRID, -1, -1)], (-1.0, 0.0))

    # --- 3. 40 Clustered Straight Pine Trunks Along All 4 Sides (320 tris) ---
    def add_trunk(tx, ty, top_z):
        mat_b = m["bark"] if rng.random() < 0.55 else m["bark_dark"]
        r0 = rng.uniform(0.65, 1.15)
        r1 = r0 * 0.55
        p.lathe((tx, ty), [(-1.0, r0), (top_z, r1)], 3, mat_b, turn=rng.uniform(0.0, 60.0),
                lean=(rng.uniform(-0.02, 0.02), rng.uniform(-0.02, 0.02)))

    trunk_offsets = [-92.0, -84.0, -61.0, -43.0, -35.0, -8.0, 14.0, 23.0, 58.0, 84.0]
    for side in (-1.0, 1.0):
        for base_u in trunk_offsets:
            u = max(-96.0, min(96.0, base_u + rng.uniform(-3.0, 3.0)))
            add_trunk(u, side * (HALF - rng.uniform(0.15, 0.70)), edge_skirt_z(u) + 1.4)
            u2 = max(-96.0, min(96.0, base_u + rng.uniform(-3.0, 3.0)))
            add_trunk(side * (HALF - rng.uniform(0.15, 0.70)), u2, edge_skirt_z(u2) + 1.4)

    # --- 4. Spiky Pine Skyline: 24 Single-Cone Spires + 8 Tall 2-Tier Conifers + 2 Dead Snags ---
    spike_mats = [m["leaves_pine"], m["leaves_spruce"], m["leaves_dark"]]
    for _ in range(24):
        px = rng.uniform(-88.0, 88.0)
        py = rng.uniform(-88.0, 88.0)
        add_pine_spike(p, px, py, rng.uniform(13.8, 16.0), rng.uniform(5.2, 8.2), rng.uniform(8.0, 12.2),
                       rng.choice(spike_mats), rng)

    tall_spots = [
        (-68.0, -56.0), (-22.0, -62.0), (46.0, -48.0), (74.0, -12.0),
        (-62.0, 18.0), (-8.0, 14.0), (54.0, 52.0), (-34.0, 68.0),
    ]
    for px, py in tall_spots:
        add_tall_pine(
            p,
            px + rng.uniform(-5.0, 5.0),
            py + rng.uniform(-5.0, 5.0),
            14.2,
            rng.uniform(5.8, 7.6),
            rng.uniform(12.2, 15.8),
            m["leaves_pine"],
            m["leaves_dark"],
            rng,
        )

    add_snag(p, 16.0, -42.0, 14.4, 12.2, m["snag"])
    add_snag(p, -44.0, 42.0, 14.4, 11.8, m["snag"])

    bmesh.ops.recalc_face_normals(p.bm, faces=p.bm.faces)
    notes = (
        "Far forest block B (`kit_far_forest_b`, 200 x 200 m, NO collider): pine-heavy, spiky conifer "
        "skyline (14..24 m base canopy topped by 24 sharp pine spires and 8 tall two-tier white pines "
        "reaching 30 m, plus 2 grey dead snags). Sides show 40 clustered pine trunks over deep shadow "
        "and dark brush under a ragged overhanging foliage hem. Shares exact symmetric perimeter profile "
        "with `kit_far_forest_a` so A and B tile and rotate cleanly at 400 m. Palette matched to art/street.py."
    )
    record = oc.export("kit_far_forest_b", [p], notes=notes)
    oc.preview("kit_far_forest_b", record["size_m"])
    return record


if __name__ == "__main__":
    build()
