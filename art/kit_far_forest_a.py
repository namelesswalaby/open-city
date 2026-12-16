"""Forest Beyond the Edge (Item 564): Far Forest Block A — Oak & Hickory Mix (200 x 200 m).

`kit_far_forest_a`: distant forest canopy tile (200 x 200 m, <= 1,500 tris, 1 seen part, NO collider)
for the woodland perimeter beyond the playable squares. Dominant Midwest oak and hickory mix:
ragged, lumpy rounded crowns at 14 to 24 m, broken by taller white pines (26..29 m) and two weathered
dead snags. Sides show irregular clustered bark trunks over dark woodland shade and low brush—never a
flat wall or cliff of green. Symmetric edge canopy profile and flush dark interior core let tiles sit
side by side and rotated 0/90/180/270 deg with no visible seam or notch from 400 m.

Run with:  python3 art/build.py kit_far_forest_a
Writes mods/base/models/kit_far_forest_a.glb and art/data/kit_far_forest_a.json.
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
    "leaves": "#4a7a40",            # oak/broadleaf base matching tree_oak
    "leaves_dark": "#35592f",       # shaded foliage underside & canopy valleys
    "leaves_oak_sun": "#5c8845",    # sunlit hickory / white-oak crown tops
    "leaves_hickory": "#426a36",    # mid-tone hickory canopy variation
    "leaves_pine": "#2b4d2c",       # darker emergent white-pine spires
    "understory": "#273b23",        # low dark woodland brush along trunk bases
    "bark": "#5b4632",              # trunk bark matching tree_oak
    "bark_dark": "#3d2f22",         # shaded bark variation
    "forest_shade": "#141a13",      # deep interior woodland shadow behind trunks
    "snag": "#8c8476",              # weathered grey deadwood snags
}

HALF = 100.0        # 200 x 200 m footprint (-100 .. +100)
GRID = 14           # 14 x 14 canopy quads = 392 tris (~14.3 m per crown cell)


def edge_height(u):
    """Shared symmetric perimeter crown height so rotated/adjacent tiles join seamlessly."""
    t = math.pi * u / HALF  # -pi .. +pi
    return 16.2 + 2.4 * math.cos(2.0 * t) + 1.4 * math.cos(4.0 * t) + 0.8 * math.cos(6.0 * t)


def edge_skirt_z(u):
    """Ragged overhanging foliage lower hem along the outer edge (breaks any straight roofline)."""
    t = math.pi * u / HALF
    return 10.6 + 1.8 * math.cos(3.0 * t) + 1.1 * math.cos(5.0 * t)


def add_snag(part, cx, cy, z0, h, mat):
    """Weathered deadwood snag poking out above the crowns (all limbs >= 0.25 m thick)."""
    part.lathe((cx, cy), [(z0, 0.58), (z0 + h * 0.65, 0.34), (z0 + h, 0.14)], 4, mat, turn=22, lean=(0.04, -0.03))
    top_x = cx + 0.04 * h * 0.65
    top_y = cy - 0.03 * h * 0.65
    part.beam((top_x, top_y, z0 + h * 0.62), (top_x + 2.8, top_y + 1.5, z0 + h * 0.90), 0.34, 0.34, mat, 0.14, 0.14)
    part.beam((top_x, top_y, z0 + h * 0.72), (top_x - 2.3, top_y - 1.6, z0 + h * 0.97), 0.28, 0.28, mat, 0.12, 0.12)


def add_oak_crown(part, cx, cy, z_base, rad, h, mat_top, mat_dark, rng):
    """Broad 5-sided rounded oak/hickory crown dome seated deep in the canopy (18 tris)."""
    sq = (rng.uniform(0.84, 1.18), rng.uniform(0.84, 1.18))
    part.lathe(
        (cx, cy),
        [(z_base, rad), (z_base + h * 0.56, rad * 0.76), (z_base + h, 0.0)],
        5,
        [mat_dark, mat_top],
        turn=rng.uniform(14.0, 42.0),
        lean=(rng.uniform(-0.05, 0.05), rng.uniform(-0.05, 0.05)),
        squash=sq,
    )


def add_emergent_pine(part, cx, cy, z_base, rad, h, mat_pine, mat_dark, rng):
    """Tall emergent conifer spire poking above the oak canopy (20 tris, 2 skirts)."""
    turn0 = rng.uniform(0.0, 60.0)
    part.lathe((cx, cy), [(z_base, rad), (z_base + h * 0.54, 0.0)], 5, mat_dark, turn=turn0)
    part.lathe((cx, cy), [(z_base + h * 0.30, rad * 0.74), (z_base + h, 0.0)], 5, mat_pine, turn=turn0 + 28.0)


def build():
    oc.reset()
    rng = random.Random(56401)
    m = {k: oc.mat(k, v, rough=0.95) for k, v in COLOURS.items()}
    p = oc.Part("kit_far_forest_a")

    # --- 1. Continuous 14x14 Lumpy Canopy Roof (392 tris) ---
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
                blend = min(1.0, d_edge / 26.0)
                wave = (
                    18.4
                    + 3.2 * math.sin(x * 0.068 + 0.7) * math.cos(y * 0.062 - 0.4)
                    + 2.0 * math.sin((x - y) * 0.085)
                    + rng.uniform(-2.6, 3.0)
                )
                eh = 0.5 * (edge_height(x) + edge_height(y))
                z = eh * (1.0 - blend) + wave * blend
                z = max(13.8, min(23.8, z))
            zs[i][j] = z
            jx = 0.0 if on_x else rng.uniform(-2.2, 2.2)
            jy = 0.0 if on_y else rng.uniform(-2.2, 2.2)
            verts[i][j] = p._v(x + jx, y + jy, z)

    oak_slots = [
        p._slot(m["leaves_dark"]),
        p._slot(m["leaves_hickory"]),
        p._slot(m["leaves"]),
        p._slot(m["leaves_oak_sun"]),
    ]
    for i in range(GRID):
        for j in range(GRID):
            v00, v10, v11, v01 = verts[i][j], verts[i + 1][j], verts[i + 1][j + 1], verts[i][j + 1]
            z_avg = 0.25 * (zs[i][j] + zs[i + 1][j] + zs[i + 1][j + 1] + zs[i][j + 1])
            if z_avg < 16.0:
                slot = oak_slots[0]
            elif z_avg < 18.0:
                slot = oak_slots[1] if (i + j) % 2 == 0 else oak_slots[2]
            elif z_avg < 20.2:
                slot = oak_slots[2]
            else:
                slot = oak_slots[3]
            tris = ((v00, v10, v11), (v00, v11, v01)) if (i + j) % 2 == 0 else ((v00, v10, v01), (v10, v11, v01))
            for tri in tris:
                f = p.bm.faces.new(tri)
                f.material_index = slot
                f.smooth = False

    # --- 2. Flush Woodland Shade Skirt + Ragged Dark Foliage Droop + Low Brush Band ---
    # Flush to +-99.9 m so adjacent tiles meet with ZERO gap/notch; ragged lower foliage hem
    # drops organically to 9..13 m, dark shade shows trunks from 3..11 m, low dark brush fills 0..3.5 m.
    dark_slot = p._slot(m["leaves_dark"])
    shade_slot = p._slot(m["forest_shade"])
    brush_slot = p._slot(m["understory"])

    def build_edge_wall(outer_verts, coords_uv, outward_normal):
        nx, ny = outward_normal
        hem_verts = []
        mid_verts = []
        bot_verts = []
        for (px, py, u) in coords_uv:
            hz = edge_skirt_z(u)
            bz = 2.6 + 0.9 * math.cos(5.0 * math.pi * u / HALF)
            # Outer dark foliage overhang droops down to hz, then steps cleanly 1.4 m inward to shade core
            hem_verts.append(p._v(px - nx * 0.2, py - ny * 0.2, hz))
            mid_verts.append(p._v(px - nx * 0.4, py - ny * 0.4, bz))
            bot_verts.append(p._v(px - nx * 0.1, py - ny * 0.1, -1.0))
        for k in range(len(outer_verts) - 1):
            # Upper ragged dark foliage apron (crown edge drooping organically)
            f1 = p.bm.faces.new((outer_verts[k], hem_verts[k], hem_verts[k + 1], outer_verts[k + 1]))
            f1.material_index = dark_slot
            f1.smooth = False
            # Mid dark interior woodland shadow (trunk zone)
            f2 = p.bm.faces.new((hem_verts[k], mid_verts[k], mid_verts[k + 1], hem_verts[k + 1]))
            f2.material_index = shade_slot
            f2.smooth = False
            # Lower shaded brush/understory band along ground
            f3 = p.bm.faces.new((mid_verts[k], bot_verts[k], bot_verts[k + 1], mid_verts[k + 1]))
            f3.material_index = brush_slot
            f3.smooth = False

    # Build all 4 sides (each side: 14 * 3 quads = 42 quads = 84 tris -> 336 tris total)
    build_edge_wall(
        [verts[i][0] for i in range(GRID + 1)],
        [(xs[i], -HALF, xs[i]) for i in range(GRID + 1)],
        (0.0, -1.0),
    )
    build_edge_wall(
        [verts[GRID][j] for j in range(GRID + 1)],
        [(HALF, ys[j], ys[j]) for j in range(GRID + 1)],
        (1.0, 0.0),
    )
    build_edge_wall(
        [verts[i][GRID] for i in range(GRID, -1, -1)],
        [(xs[i], HALF, xs[i]) for i in range(GRID, -1, -1)],
        (0.0, 1.0),
    )
    build_edge_wall(
        [verts[0][j] for j in range(GRID, -1, -1)],
        [(-HALF, ys[j], ys[j]) for j in range(GRID, -1, -1)],
        (-1.0, 0.0),
    )

    # --- 3. Clustered Irregular Dark Tree Trunks Along All 4 Perimeter Faces ---
    # Varied clusters (36 stout 4-sided tapered trunks = 432 tris? No: use 3-sided open-ended?
    # Let's use 3-sided tapered trunks (8 tris each with caps, 36 trunks = 288 tris!) standing slightly proud!)
    def add_trunk(tx, ty, top_z):
        mat_b = m["bark"] if rng.random() < 0.62 else m["bark_dark"]
        r0 = rng.uniform(0.70, 1.25)
        r1 = r0 * 0.56
        lean = (rng.uniform(-0.05, 0.05), rng.uniform(-0.05, 0.05))
        p.lathe((tx, ty), [(-1.0, r0), (top_z, r1)], 3, mat_b, turn=rng.uniform(0.0, 60.0), lean=lean)

    # Clustered natural spacing (pairs & singles, not uniform fence-posts! 40 trunks = 320 tris)
    trunk_offsets = [-91.0, -83.0, -56.0, -39.0, -32.0, -4.0, 18.0, 26.0, 62.0, 86.0]
    for side in (-1.0, 1.0):
        for base_u in trunk_offsets:
            u = max(-96.0, min(96.0, base_u + rng.uniform(-3.5, 3.5)))
            d = HALF - rng.uniform(0.15, 0.75)
            top_z = edge_skirt_z(u) + 1.4
            add_trunk(u, side * d, top_z)
            u2 = max(-96.0, min(96.0, base_u + rng.uniform(-3.5, 3.5)))
            d2 = HALF - rng.uniform(0.15, 0.75)
            top_z2 = edge_skirt_z(u2) + 1.4
            add_trunk(side * d2, u2, top_z2)

    # --- 4. Broad Overlapping Oak & Hickory Crown Domes (15 broad mounds breaking skyline to 24.5 m) ---
    oak_mound_mats = [m["leaves"], m["leaves_oak_sun"], m["leaves_hickory"]]
    for _ in range(15):
        mx = rng.uniform(-80.0, 80.0)
        my = rng.uniform(-80.0, 80.0)
        rad = rng.uniform(12.5, 18.0)
        h = rng.uniform(6.5, 9.8)
        z_base = rng.uniform(14.0, 15.6)
        add_oak_crown(p, mx, my, z_base, rad, h, rng.choice(oak_mound_mats), m["leaves_dark"], rng)

    # --- 5. Five Taller Emergent Pines (26..29 m) & Two Weathered Dead Snags ---
    pine_spots = [(-58.0, -36.0), (44.0, -50.0), (-16.0, 24.0), (62.0, 38.0), (-46.0, 64.0)]
    for px, py in pine_spots:
        add_emergent_pine(
            p,
            px + rng.uniform(-6.0, 6.0),
            py + rng.uniform(-6.0, 6.0),
            14.5,
            rng.uniform(5.8, 7.8),
            rng.uniform(11.5, 14.5),
            m["leaves_pine"],
            m["leaves_dark"],
            rng,
        )

    add_snag(p, -26.0, -52.0, 14.2, 11.0, m["snag"])
    add_snag(p, 38.0, 22.0, 14.2, 11.8, m["snag"])

    bmesh.ops.recalc_face_normals(p.bm, faces=p.bm.faces)
    notes = (
        "Far forest block A (`kit_far_forest_a`, 200 x 200 m, NO collider): oak and hickory rounded "
        "canopy mix at 14..24 m with 5 emergent white pines to 29 m and 2 grey dead snags. Sides show "
        "48 irregularly clustered bark trunks over deep woodland shadow and low dark brush under a "
        "ragged overhanging dark-foliage hem—no green cliff and zero tile-edge notch. Symmetric perimeter "
        "profile joins cleanly when tiled and rotated 90/180/270 deg at 400 m. Palette matched to art/street.py."
    )
    record = oc.export("kit_far_forest_a", [p], notes=notes)
    oc.preview("kit_far_forest_a", record["size_m"])
    return record


if __name__ == "__main__":
    build()
