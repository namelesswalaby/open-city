"""Yard & Lot Kit: 5 m Sliding Chain-Link Gate (`kit_chain_link_gate`, 5.00 m clear span, 1.80 m tall).
Matches `kit_chain_link_10`: galvanized tubular steel gate frame with welded vertical mullion,
open diamond wire-frame mesh (see-through geometry), bottom V-track & guide rollers, and heavy
end latch/guide posts. Length along X; zero on ground at middle. Solid collider: `solid-colonly`.

Run with:  python3 art/build.py kit_chain_link_gate
Writes mods/base/models/kit_chain_link_gate.glb and art/data/kit_chain_link_gate.json.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build, bl

SPAN = 5.00
HEIGHT = 1.80


def _diamond_mesh(b, x0, x1, y0, y1, z, wire_mat, thick=0.016, step=0.46):
    span = x1 - x0
    h = y1 - y0
    t = -h
    while t < span + 0.01:
        u0 = max(0.0, -t)
        u1 = min(h, span - t)
        if u1 - u0 > 0.12:
            b.beam((x0 + t + u0, y0 + u0, z), (x0 + t + u1, y0 + u1, z), thick, thick, wire_mat)
            b.beam((x0 + t + u0, y1 - u0, z), (x0 + t + u1, y1 - u1, z), thick, thick, wire_mat)
        t += step


def build():
    oc.reset()
    post_mat = oc.mat("fence_post", "#9ca4ac", rough=0.34)
    wire_mat = oc.mat("fence_wire", "#b0b8c0", rough=0.42)
    track_mat = oc.mat("steel_dark", "#484f56", rough=0.55)
    b = Build("kit_chain_link_gate")
    b.first = post_mat

    half = SPAN / 2.0  # 2.50 m
    # Heavy end latch & slide-guide posts just outside the 5.00 m opening
    for sx in (-1, 1):
        px = sx * (half + 0.05)
        b.box((px, (HEIGHT - 0.10) / 2.0, 0.0), (0.09, HEIGHT + 0.22, 0.09), post_mat, solid=True)
        b.box((px, HEIGHT + 0.08, 0.0), (0.11, 0.04, 0.11), post_mat)

    # Low ground V-track rail and overhead cantilever roller bracket on the West (-X) guide post
    b.box((0.0, 0.02, 0.0), (SPAN + 0.20, 0.04, 0.10), track_mat)
    b.box((-half - 0.05, HEIGHT - 0.12, 0.09), (0.16, 0.14, 0.16), track_mat)
    b.box((half + 0.05, 0.96, 0.06), (0.10, 0.18, 0.12), track_mat)  # latch receiver

    # Sliding tubular steel gate leaf (5.00 m wide, y = 0.08..1.80 m, offset slightly to z = +0.06)
    gz = 0.05
    b.box((0.0, HEIGHT - 0.03, gz), (SPAN - 0.06, 0.06, 0.06), post_mat)
    b.box((0.0, 0.11, gz), (SPAN - 0.06, 0.06, 0.06), post_mat)
    for vx in (-half + 0.06, 0.0, half - 0.06):
        b.box((vx, (HEIGHT + 0.08) / 2.0, gz), (0.06, HEIGHT - 0.08, 0.06), post_mat)
    # Bottom roller wheels
    for rx in (-half + 0.35, half - 0.35):
        b.box((rx, 0.07, gz), (0.14, 0.10, 0.08), track_mat)

    # Open see-through diamond wire mesh inside both 2.40 m gate panels
    _diamond_mesh(b, -half + 0.10, -0.04, 0.14, HEIGHT - 0.06, gz, wire_mat)
    _diamond_mesh(b, 0.04, half - 0.10, 0.14, HEIGHT - 0.06, gz, wire_mat)

    # Invisible solid collider across the closed gate leaf
    b.hit((0.0, HEIGHT / 2.0, gz), (SPAN, HEIGHT, 0.10))

    notes = (
        "Yard & Lot Kit: 5 m Sliding Chain-Link Gate (`kit_chain_link_gate`, 5.00 m clear span, "
        "5.20 m overall across end posts, 1.80 m tall, zero on ground at middle). Heavy galvanized "
        "end posts, ground V-track, guide roller & latch, and a 5 m tubular steel sliding gate leaf "
        "filled with open diamond wire mesh matching `kit_chain_link_10`. Solid collider: `solid-colonly`."
    )
    record = oc.export("kit_chain_link_gate", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("kit_chain_link_gate", record["size_m"], shots=(("front", 28, 16), ("back", 208, 16)), middle=bl((0.0, 0.90, 0.0)))


if __name__ == "__main__":
    build()
