"""Forest Beyond the Edge (Item 564): Forest Edge Wall (50 m long x 8 m deep).

`kit_forest_wall`: the face of the woods where a field or road ends (50 x 8 m, <= 1,200 tris,
1 seen part, NO collider, front facing +Z game / -Y Blender). Stands between the game's individual
trees and the far forest blocks: irregular front-edge tree trunks, dense brush and saplings filling
between them up to 3..5 m, a dark interior woodland shadow screen blocking daylight behind the trunks,
and overlapping broadleaf/pine/poplar crowns rising to 11..18 m. Palette matched to art/street.py.

Run with:  python3 art/build.py kit_forest_wall
Writes mods/base/models/kit_forest_wall.glb and art/data/kit_forest_wall.json.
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
    "leaves": "#4a7a40",            # oak/broadleaf matching tree_oak
    "leaves_dark": "#35592f",       # shaded foliage underside matching tree_oak
    "leaves_sun": "#5c8846",        # sunlit oak & hickory crowns
    "leaves_pine": "#2d4f2e",       # dark conifer accents matching tree_pine
    "leaves_poplar": "#5a8b48",     # tall poplar accents matching tree_poplar
    "brush": "#436835",             # dense edge brush & hawthorn/dogwood
    "brush_olive": "#587039",       # sunlit meadow-edge bramble & saplings
    "understory_dark": "#253721",   # shaded lower thicket behind front trunks
    "bark": "#5b4632",              # trunk bark matching art/street.py
    "bark_dark": "#3c2e21",         # shaded inner trunks
    "forest_shade": "#151c14",      # deep woodland shadow blocking daylight behind edge
    "snag": "#8c8476",              # weathered deadwood snag
}

HALF_L = 25.0       # 50 m long (-25 .. +25 in X)
HALF_D = 4.0        # 8 m deep (-4 .. +4 in Y, front faces -Y Blender == +Z game)


def add_bush(part, cx, cy, z0, rad, h, mat_top, mat_dark, rng):
    """Plump 4-sided low brush/shrub mound filling between trunks up to 2.8 m (14 tris)."""
    sq = (rng.uniform(0.95, 1.45), rng.uniform(0.75, 1.05))
    part.lathe(
        (cx, cy),
        [(z0, rad * 0.90), (z0 + h * 0.55, rad), (z0 + h, 0.0)],
        4,
        [mat_dark, mat_top],
        turn=rng.uniform(0.0, 45.0),
        squash=sq,
    )


def add_oak_crown(part, cx, cy, z_base, rad, h, mat_top, mat_dark, rng):
    """5-sided rounded broadleaf crown with dark underside (18 tris)."""
    sq = (rng.uniform(0.90, 1.25), rng.uniform(0.78, 1.05))
    part.lathe(
        (cx, cy),
        [(z_base, rad * 0.90), (z_base + h * 0.54, rad), (z_base + h, 0.0)],
        5,
        [mat_dark, mat_top],
        turn=rng.uniform(12.0, 42.0),
        lean=(rng.uniform(-0.04, 0.04), rng.uniform(-0.04, 0.04)),
        squash=sq,
    )


def build():
    oc.reset()
    rng = random.Random(56404)
    m = {k: oc.mat(k, v, rough=0.94) for k, v in COLOURS.items()}
    p = oc.Part("kit_forest_wall")

    # --- 1. Deep-Woods Shadow Backdrop Core (y = +1.2..+3.8 m, z = -0.3..11.2 m) ---
    # Faceted irregular dark woodland shadow screen behind the trunks so zero daylight leaks through.
    n_seg = 10
    top_v, mid_v, bot_v, back_top, back_bot = [], [], [], [], []
    for i in range(n_seg + 1):
        x = -HALF_L + (2.0 * HALF_L * i) / n_seg
        fy = 1.6 + (0.0 if i in (0, n_seg) else rng.uniform(-0.45, 0.45))
        by = HALF_D - 0.15
        ht = 9.2 + 1.8 * math.cos(math.pi * x / 16.0) + (0.0 if i in (0, n_seg) else rng.uniform(-0.8, 1.0))
        hm = 2.6 + (0.0 if i in (0, n_seg) else rng.uniform(-0.4, 0.5))
        top_v.append(p._v(x, fy, ht))
        mid_v.append(p._v(x, fy - 0.15, hm))
        bot_v.append(p._v(x, fy, -0.35))
        back_top.append(p._v(x, by, ht - 0.4))
        back_bot.append(p._v(x, by, -0.35))

    s_shade = p._slot(m["forest_shade"])
    s_under = p._slot(m["understory_dark"])
    s_dark = p._slot(m["leaves_dark"])
    for i in range(n_seg):
        for quad, slot in (
            ((top_v[i], mid_v[i], mid_v[i + 1], top_v[i + 1]), s_shade),
            ((mid_v[i], bot_v[i], bot_v[i + 1], mid_v[i + 1]), s_under),
            ((back_top[i], top_v[i], top_v[i + 1], back_top[i + 1]), s_dark),
            ((back_bot[i], back_top[i], back_top[i + 1], back_bot[i + 1]), s_shade),
        ):
            f = p.bm.faces.new(quad)
            f.material_index = slot
            f.smooth = False
    # Close left & right ends of shadow core cleanly so side angles look solid
    for end_i, flip in ((0, True), (n_seg, False)):
        q = (bot_v[end_i], top_v[end_i], back_top[end_i], back_bot[end_i])
        f = p.bm.faces.new(q[::-1] if flip else q)
        f.material_index = s_shade
        f.smooth = False

    # --- 2. 15 Front-Edge Tree Trunks Standing Proud Ahead of the Shadow Core (180 tris) ---
    trunk_xs = [-23.4, -20.2, -16.8, -13.1, -9.8, -6.5, -3.2, 0.4, 3.8, 7.1, 10.6, 14.0, 17.5, 20.8, 23.6]
    for idx, bx in enumerate(trunk_xs):
        tx = max(-24.2, min(24.2, bx + rng.uniform(-0.8, 0.8)))
        ty = rng.uniform(-3.1, -0.5)
        r0 = rng.uniform(0.24, 0.46)
        r1 = r0 * 0.56
        h_tr = rng.uniform(6.4, 9.8)
        mat_b = m["bark"] if idx % 3 != 0 else m["bark_dark"]
        lean = (rng.uniform(-0.04, 0.04), rng.uniform(-0.04, 0.03))
        p.lathe((tx, ty), [(-0.35, r0 * 1.18), (0.6, r0), (h_tr, r1)], 4, mat_b, turn=rng.uniform(0, 45), lean=lean)

    # --- 3. Dense Brush & Shrub Mounds Filling Between Front Trunks to ~3 m (18 bushes = 252 tris) ---
    brush_mats = [m["brush"], m["brush_olive"], m["leaves"], m["understory_dark"]]
    for i in range(18):
        bx = -23.2 + (46.4 * i) / 17.0 + rng.uniform(-0.9, 0.9)
        by = rng.uniform(-3.0, 0.4)
        rad = rng.uniform(1.6, 2.5)
        bh = rng.uniform(1.9, 3.2)
        add_bush(p, bx, by, -0.25, rad, bh, rng.choice(brush_mats), m["understory_dark"], rng)

    # --- 4. 10 Slender Woodland Saplings Rising 3.0..5.6 m Among the Brush (160 tris) ---
    for i in range(10):
        sx = -22.0 + i * 4.9 + rng.uniform(-1.2, 1.2)
        sy = rng.uniform(-3.3, -1.2)
        sh = rng.uniform(3.2, 5.5)
        # Sapling stem >= 8 cm diameter so nothing is thinner than 3 cm
        p.lathe((sx, sy), [(-0.2, 0.09), (sh * 0.62, 0.05)], 3, m["bark"], turn=rng.uniform(0, 60))
        p.lathe((sx, sy), [(sh * 0.42, rng.uniform(0.75, 1.25)), (sh, 0.0)], 4,
                m["brush_olive"] if i % 2 == 0 else m["leaves"], turn=rng.uniform(0, 45))

    # --- 5. Overlapping Broadleaf, Pine & Poplar Canopy Crowns Overhead (z = 4.6..17.8 m) ---
    crown_mats = [m["leaves"], m["leaves_sun"], m["leaves_dark"]]
    for i in range(14):
        cx = -22.5 + (45.0 * i) / 13.0 + rng.uniform(-1.0, 1.0)
        cy = rng.uniform(-1.6, 1.4)
        z_base = rng.uniform(4.8, 7.2)
        rad = rng.uniform(3.4, 4.9)
        ch = rng.uniform(5.2, 8.0)
        add_oak_crown(p, cx, cy, z_base, rad, ch, rng.choice(crown_mats), m["leaves_dark"], rng)

    # 4 darker conifers & 3 tall slender poplars breaking the top silhouette
    for px in (-18.5, -4.8, 9.2, 19.6):
        py = rng.uniform(-0.8, 1.4)
        z0 = rng.uniform(4.2, 5.8)
        ph = rng.uniform(9.5, 12.2)
        p.lathe((px, py), [(z0, rng.uniform(2.4, 3.2)), (z0 + ph * 0.56, 0.0)], 5, m["leaves_dark"], turn=18)
        p.lathe((px, py), [(z0 + ph * 0.32, rng.uniform(1.8, 2.5)), (z0 + ph, 0.0)], 5, m["leaves_pine"], turn=42)

    for px in (-11.2, 2.6, 15.2):
        py = rng.uniform(-1.2, 1.2)
        z0 = rng.uniform(4.6, 6.2)
        ph = rng.uniform(10.0, 12.4)
        p.lathe((px, py), [(z0, 1.35), (z0 + ph * 0.46, 1.85), (z0 + ph, 0.0)], 4,
                [m["leaves_dark"], m["leaves_poplar"]], turn=22)

    # One leaning weathered dead snag near the right-centre crown break
    p.lathe((6.4, -1.8), [(-0.2, 0.24), (9.8, 0.12), (13.4, 0.06)], 4, m["snag"], turn=15, lean=(0.06, -0.04))
    p.beam((7.0, -2.2, 9.6), (8.2, -2.6, 12.1), 0.14, 0.14, m["snag"], 0.06, 0.06)

    bmesh.ops.recalc_face_normals(p.bm, faces=p.bm.faces)
    notes = (
        "Forest edge wall (`kit_forest_wall`, 50 x 8 m, NO collider, +Z front): stands between "
        "individual roadside trees and the far forest blocks so the woods read solid from ground level "
        "with zero daylight behind. 15 irregular front-edge bark trunks, 18 dense brush mounds and 10 "
        "saplings filling 0..5.5 m, a dark woodland shadow backdrop, and 21 overlapping oak, pine and "
        "poplar crowns reaching 11..18 m plus a weathered dead snag. Palette matched to art/street.py."
    )
    record = oc.export("kit_forest_wall", [p], notes=notes)
    oc.preview("kit_forest_wall", record["size_m"])
    return record


if __name__ == "__main__":
    build()
