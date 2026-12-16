"""Backyard Street Thing: 1 m Backyard Board Fence Gate (`kit_board_fence_gate`, 1.00 m wide along X,
1.80 m tall, zero on ground at middle). Matches `kit_board_fence_10`: vertical cedar boards, rear
Z-brace timber frame, black iron strap hinges and thumb latch. One seen part ONLY, NO collision
part (street thing: collider comes from data file), <= 400 triangles.

Run with:  python3 art/build.py kit_board_fence_gate
Writes mods/base/models/kit_board_fence_gate.glb and art/data/kit_board_fence_gate.json.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl

WIDTH = 1.00
HEIGHT = 1.80


def build():
    oc.reset()
    cedar_a = oc.mat("wood_fence", "#8b745c", rough=0.94)
    cedar_b = oc.mat("wood_weathered", "#76634f", rough=0.95)
    cedar_c = oc.mat("wood_silver", "#8a8072", rough=0.95)
    frame_mat = oc.mat("wood_post", "#63503e", rough=0.95)
    iron_mat = oc.mat("iron_black", "#262a2e", rough=0.60)

    b = Build("kit_board_fence_gate", solid_name=None)
    b.first = cedar_a

    # 6 crisp vertical cedar fence boards spanning x = -0.49..+0.49 (matching `kit_board_fence_10`)
    mats = (cedar_a, cedar_b, cedar_c, cedar_a, cedar_b, cedar_a)
    bw = 0.98 / 6.0
    for i, mat in enumerate(mats):
        bx = -0.49 + (i + 0.5) * bw
        b.box((bx, HEIGHT / 2.0 + 0.02, 0.015), (bw - 0.010, HEIGHT - 0.06, 0.032), mat)

    # Rear timber Z-brace gate frame (top rail, bottom rail, diagonal anti-sag brace)
    b.box((0.0, 0.34, -0.025), (0.94, 0.09, 0.045), frame_mat)
    b.box((0.0, 1.46, -0.025), (0.94, 0.09, 0.045), frame_mat)
    b.beam((-0.44, 0.36, -0.025), (0.44, 1.44, -0.025), 0.08, 0.042, frame_mat)

    # Twin black-iron strap hinges on West (-X) stile + iron thumb latch on East (+X) stile (>= 3 cm)
    for hy in (0.34, 1.46):
        b.box((-0.34, hy, 0.036), (0.30, 0.055, 0.032), iron_mat)
    b.box((0.41, 1.02, 0.038), (0.12, 0.14, 0.032), iron_mat)

    notes = (
        "Backyard Street Thing: 1 m Backyard Board Fence Gate (`kit_board_fence_gate`, seen 0.975 x "
        "1.74 m along X, zero on ground at middle). Matches `kit_board_fence_10`: six vertical "
        "cedar boards, rear Z-brace timber frame, black-iron strap hinges and latch. One seen part "
        "only, no collision part, <= 400 tris."
    )
    record = oc.export("kit_board_fence_gate", [b.seen], notes=notes)
    oc.preview("kit_board_fence_gate", record["size_m"], shots=(("front", 28, 14), ("back", 208, 14)), middle=bl((0.0, 0.90, 0.0)))


if __name__ == "__main__":
    build()
