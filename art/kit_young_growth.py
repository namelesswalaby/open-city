"""Forest Beyond the Edge (Item 564): Young Growth on a Closed Road (20 x 12 m).

`kit_young_growth`: pioneer growth reclaiming the broken asphalt end of a closed road (20 x 12 m,
<= 900 tris, 1 seen part, NO collider, ragged open edge facing +Z game / -Y Blender). The asphalt
itself is the game's: the front (-Y Blender / +Z game) edge opens raggedly into crack-line tall
grass tufts, mossy gravel heave mounds, and pioneer saplings pushing through pavement seams, then
thickens northward (+Y) into staghorn sumac (with dark crimson seed cones), brush, and 2 to 5 m
poplar/oak saplings merging into the forest edge. Palette matched to art/street.py.

Run with:  python3 art/build.py kit_young_growth
Writes mods/base/models/kit_young_growth.glb and art/data/kit_young_growth.json.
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
    "leaves": "#4a7a40",            # oak/broadleaf sapling green matching tree_oak
    "leaves_dark": "#35592f",       # shaded foliage underside
    "leaves_young": "#608f46",      # fresh pioneer poplar/birch sapling green
    "leaves_sumac": "#5b7c35",      # yellow-olive staghorn sumac fronds
    "sumac_berry": "#8a3525",       # signature dark-crimson staghorn sumac seed cones
    "brush": "#426634",             # low woody roadside brush & bramble
    "grass_tall": "#7c8545",        # golden-olive tall roadside weeds & foxtail
    "grass_dry": "#8f854d",         # sun-dried crack-line grass & goldenrod stems
    "crack_moss": "#4c5439",        # mossy dirt heave along broken asphalt seams
    "bark": "#5b4632",              # sapling bark matching art/street.py
    "bark_young": "#6e6556",        # pale pioneer poplar/sumac bark
}


def add_sapling(part, cx, cy, h, rad_c, mat_bark, mat_leaf, mat_dark, rng):
    """Slender 2..5 m pioneer sapling (stem >= 6 cm thick, 4-sided crown, 22 tris)."""
    lean = (rng.uniform(-0.07, 0.07), rng.uniform(-0.07, 0.07))
    stem_h = h * 0.60
    r0 = max(0.05, 0.04 + h * 0.014)
    r1 = max(0.032, r0 * 0.55)
    part.lathe((cx, cy), [(-0.12, r0), (stem_h, r1)], 3, mat_bark, turn=rng.uniform(0, 60), lean=lean)
    top_x = cx + lean[0] * stem_h
    top_y = cy + lean[1] * stem_h
    part.lathe(
        (top_x, top_y),
        [(h * 0.36, rad_c * 0.85), (h * 0.66, rad_c), (h, 0.0)],
        4,
        [mat_dark, mat_leaf],
        turn=rng.uniform(0, 45),
        squash=(rng.uniform(0.85, 1.15), rng.uniform(0.85, 1.15)),
    )


def add_sumac(part, cx, cy, h, rad, m, rng):
    """Spreading Midwest staghorn sumac with umbrella canopy and upright crimson seed cone (24 tris)."""
    lean = (rng.uniform(-0.10, 0.10), rng.uniform(-0.10, 0.10))
    fork_h = h * 0.68
    part.lathe((cx, cy), [(-0.10, 0.065), (fork_h, 0.04)], 3, m["bark_young"], turn=rng.uniform(0, 60), lean=lean)
    tx = cx + lean[0] * fork_h
    ty = cy + lean[1] * fork_h
    # Flat-topped spreading sumac foliage umbrella
    part.lathe((tx, ty), [(fork_h - 0.15, rad), (h, 0.0)], 4, m["leaves_sumac"],
               turn=rng.uniform(0, 45), squash=(1.25, 0.90))
    # Signature upright dark-crimson staghorn sumac berry panicle cone (>= 8 cm wide)
    part.lathe((tx + rng.uniform(-0.22, 0.22), ty + rng.uniform(-0.18, 0.18)),
               [(h - 0.12, 0.075), (h + 0.24, 0.0)], 3, m["sumac_berry"], turn=20)


def add_grass_tuft(part, cx, cy, rad, h, mat, rng):
    """Chunky 3-sided tall-grass & weed clump (>= 8 cm base, 12 tris: two crossed angled plumes)."""
    for k in range(2):
        ox = cx + (k - 0.5) * rad * 0.45
        oy = cy + rng.uniform(-0.18, 0.18)
        part.lathe(
            (ox, oy),
            [(-0.08, rad * 0.45), (h, 0.0)],
            3,
            mat,
            turn=rng.uniform(0, 60),
            lean=(rng.uniform(-0.20, 0.20), rng.uniform(-0.20, 0.20)),
        )


def build():
    oc.reset()
    rng = random.Random(56405)
    m = {k: oc.mat(k, v, rough=0.93) for k, v in COLOURS.items()}
    p = oc.Part("kit_young_growth")

    # Footprint: 20 m wide (x = -10..+10), 12 m deep (y = -6..+6).
    # Front (-Y Blender == +Z game, y = -6..-1.5) is RAGGEDLY OPEN so the game's broken asphalt shows
    # between crack-line grass, weeds, and pioneering saplings; back (+Y, y = +0.5..+6) thickens dense.

    # --- 1. Crack-Line Pioneer Growth on the Ragged Open Road Edge (y = -5.6..-1.2 m) ---
    # Mossy crack-seam soil/weed ridges + 5 small pioneer saplings pushing straight through pavement seams
    crack_spots = [(-7.4, -4.6), (-3.8, -5.2), (-0.8, -3.9), (3.4, -5.0), (7.1, -4.1)]
    for idx, (cx, cy) in enumerate(crack_spots):
        # Low elongated mossy dirt heave along an asphalt crack (no asphalt slab—asphalt is the game's!)
        p.lathe((cx, cy), [(-0.06, rng.uniform(0.45, 0.72)), (0.14, 0.0)], 4, m["crack_moss"],
                turn=rng.uniform(0, 45), squash=(1.65, 0.55))
        add_sapling(
            p,
            cx + rng.uniform(-0.25, 0.25),
            cy + rng.uniform(-0.20, 0.20),
            rng.uniform(2.0, 3.1),
            rng.uniform(0.58, 0.85),
            m["bark_young"] if idx % 2 == 0 else m["bark"],
            m["leaves_young"],
            m["leaves_dark"],
            rng,
        )

    # --- 2. Dense Back & Mid-Patch Pioneer Saplings (2.5..5.0 m tall, 14 saplings) ---
    sapling_coords = [
        (-8.6, 1.4), (-6.8, 3.8), (-5.2, 0.6), (-4.0, 4.6), (-2.4, 2.2),
        (-0.8, 4.8), (0.6, 1.6), (2.2, 4.2), (3.6, 0.8), (5.0, 4.7),
        (6.4, 2.1), (8.2, 4.0), (8.8, 0.4), (-7.8, -1.2),
    ]
    leaf_choices = [m["leaves"], m["leaves_young"], m["leaves_sumac"]]
    for idx, (sx, sy) in enumerate(sapling_coords):
        # Taller toward the back (+Y = +5 m), shorter near the road break (-Y)
        depth_t = max(0.0, min(1.0, (sy + 2.0) / 7.5))
        h = rng.uniform(2.5, 3.4) + depth_t * rng.uniform(0.9, 1.7)
        h = min(5.0, h)
        rad = rng.uniform(0.75, 1.25)
        add_sapling(
            p,
            sx + rng.uniform(-0.4, 0.4),
            sy + rng.uniform(-0.4, 0.4),
            h,
            rad,
            m["bark"] if idx % 3 != 0 else m["bark_young"],
            rng.choice(leaf_choices),
            m["leaves_dark"],
            rng,
        )

    # --- 3. Seven Spreading Staghorn Sumac Shrubs with Crimson Berry Cones ---
    sumac_spots = [
        (-6.2, -1.8), (-2.6, -0.6), (1.4, -1.4), (5.4, -0.8),
        (-4.8, 2.6), (0.4, 3.2), (4.8, 2.8),
    ]
    for sx, sy in sumac_spots:
        add_sumac(p, sx + rng.uniform(-0.35, 0.35), sy + rng.uniform(-0.35, 0.35),
                  rng.uniform(1.9, 3.1), rng.uniform(0.85, 1.25), m, rng)

    # --- 4. Low Roadside Brush Mounds & Tall Grass Tufts (Thick at Back, Ragged at Road Edge) ---
    brush_spots = [
        (-8.8, 3.4), (-5.6, 4.4), (-2.2, 4.6), (1.8, 4.8), (5.8, 4.2), (8.6, 3.0),
        (-3.6, 1.4), (2.8, 1.8),
    ]
    for bx, by in brush_spots:
        p.lathe(
            (bx + rng.uniform(-0.4, 0.4), by + rng.uniform(-0.4, 0.4)),
            [(-0.12, rng.uniform(1.1, 1.65)), (rng.uniform(0.75, 1.15), rng.uniform(0.95, 1.4)), (rng.uniform(1.4, 2.1), 0.0)],
            4,
            [m["leaves_dark"], m["brush"]],
            turn=rng.uniform(0, 45),
            squash=(rng.uniform(0.95, 1.35), rng.uniform(0.85, 1.15)),
        )

    # 12 tall grass & dry roadside weed clumps scattered across the cracked edge & between brush
    grass_spots = [
        (-8.4, -3.2), (-5.8, -4.2), (-4.4, -2.6), (-1.8, -4.8), (0.2, -2.8), (2.2, -4.2),
        (4.8, -3.2), (8.2, -2.6), (-6.8, 0.6), (-1.2, 0.2), (3.8, -0.2), (7.4, 1.0),
    ]
    for idx, (gx, gy) in enumerate(grass_spots):
        gmat = m["grass_tall"] if idx % 3 != 0 else m["grass_dry"]
        add_grass_tuft(p, gx + rng.uniform(-0.35, 0.35), gy + rng.uniform(-0.35, 0.35),
                       rng.uniform(0.55, 0.85), rng.uniform(0.85, 1.45), gmat, rng)

    bmesh.ops.recalc_face_normals(p.bm, faces=p.bm.faces)
    notes = (
        "Young growth on a closed road (`kit_young_growth`, 20 x 12 m, NO collider, ragged open edge "
        "to +Z game / -Y Blender): pioneer vegetation reclaiming the Cutting's broken asphalt end. "
        "Front edge stays raggedly open (game's asphalt shows between 5 mossy crack-seam heaves, "
        "tall golden-olive grass tufts, and 2..3 m pioneer saplings), thickening northward into 7 "
        "spreading staghorn sumac shrubs with dark-crimson berry cones, 8 low brush mounds, and 14 "
        "poplar/oak saplings rising 2.5..5.0 m. Palette matched to art/street.py."
    )
    record = oc.export("kit_young_growth", [p], notes=notes)
    oc.preview("kit_young_growth", record["size_m"])
    return record


if __name__ == "__main__":
    build()
