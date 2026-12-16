"""Backyard Street Thing: 10 m Backyard Board Fence with One Board Missing (`kit_board_fence_10`,
10.00 m along X, 1.80 m tall, zero on ground at middle). One seen part ONLY, NO collision part
(street thing: collider comes from data file), <= 400 triangles.

Run with:  python3 art/build.py kit_board_fence_10
Writes mods/base/models/kit_board_fence_10.glb and art/data/kit_board_fence_10.json.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl

LENGTH = 10.00
HEIGHT = 1.80


def build():
    oc.reset()
    cedar_a = oc.mat("wood_fence", "#8b745c", rough=0.94)
    cedar_b = oc.mat("wood_weathered", "#76634f", rough=0.95)
    cedar_c = oc.mat("wood_silver", "#8a8072", rough=0.95)
    post_mat = oc.mat("wood_post", "#63503e", rough=0.95)

    b = Build("kit_board_fence_10", solid_name=None)
    b.first = cedar_a

    # 5 stout 4x4 timber posts every 2.50 m on the -Z back side (-0.15..+1.80 m)
    for px in (-4.94, -2.50, 0.0, 2.50, 4.94):
        b.box((px, (HEIGHT - 0.15) / 2.0, -0.065), (0.11, HEIGHT + 0.15, 0.11), post_mat)

    # 2 continuous horizontal 2x4 back stringer rails (clearly visible right through the missing board!)
    b.box((0.0, 0.36, -0.03), (LENGTH, 0.09, 0.045), post_mat)
    b.box((0.0, 1.44, -0.03), (LENGTH, 0.09, 0.045), post_mat)

    # Vertical cedar board runs on the +Z face: 22 varied-shade plank groups spanning -5.00..+5.00 m
    # with ONE crisp 0.18 m board cleanly MISSING at x = +1.22..+1.40 m!
    # (22 planks + 5 posts + 2 rails = 29 boxes = 348 tris -> strictly under 400 tris!)
    panels = [
        (-5.00, -4.44, cedar_a, 1.80),
        (-4.44, -3.88, cedar_b, 1.79),
        (-3.88, -3.32, cedar_c, 1.80),
        (-3.32, -2.76, cedar_a, 1.78),
        (-2.76, -2.20, cedar_b, 1.80),
        (-2.20, -1.64, cedar_a, 1.81),
        (-1.64, -1.08, cedar_c, 1.79),
        (-1.08, -0.52, cedar_b, 1.80),
        (-0.52, 0.04, cedar_a, 1.80),
        (0.04, 0.54, cedar_c, 1.79),
        (0.54, 1.04, cedar_b, 1.80),
        (1.04, 1.22, cedar_a, 1.78),    # single board just west of the missing-board gap
        # --- MISSING BOARD GAP: x = +1.22 .. +1.40 (0.18 m clear gap showing back rails!) ---
        (1.40, 1.58, cedar_c, 1.80),    # single board just east of the missing-board gap
        (1.58, 2.08, cedar_b, 1.79),
        (2.08, 2.58, cedar_a, 1.80),
        (2.58, 3.08, cedar_c, 1.81),
        (3.08, 3.58, cedar_b, 1.78),
        (3.58, 4.08, cedar_a, 1.80),
        (4.08, 4.54, cedar_b, 1.79),
        (4.54, 5.00, cedar_c, 1.80),
    ]
    for x0, x1, mat, ph in panels:
        w = (x1 - x0) - 0.012  # crisp 1.2 cm vertical board-joint reveal
        b.box(((x0 + x1) / 2.0, ph / 2.0 + 0.01, 0.015), (w, ph - 0.02, 0.032), mat)

    notes = (
        "Backyard Street Thing: 10 m Backyard Board Fence (`kit_board_fence_10`, 10.00 m along X, "
        "1.80 m tall, zero on ground at middle). Five timber posts (-0.15..+1.80 m), two rear 2x4 "
        "stringer rails, and weathered vertical cedar boards with ONE 18 cm board cleanly missing at "
        "x = +1.22..+1.40 m so the rails show through. One seen part only, no collision part, <= 400 tris."
    )
    record = oc.export("kit_board_fence_10", [b.seen], notes=notes)
    oc.preview("kit_board_fence_10", record["size_m"], shots=(("front", 26, 14), ("back", 206, 14)), middle=bl((0.0, 0.90, 0.0)))


if __name__ == "__main__":
    build()
