"""Yard & Lot Kit: 10 m Chain-Link Fence Run (`kit_chain_link_10`, 10.00 m long, 1.80 m tall).
Galvanized steel posts every 2.50 m, top rail, bottom/mid tension wires, and an open diamond
wire-frame mesh (see-through geometry so yards show cleanly through) with an invisible solid
collider (`solid-colonly`). Length along X; zero on ground at middle.

Run with:  python3 art/build.py kit_chain_link_10
Writes mods/base/models/kit_chain_link_10.glb and art/data/kit_chain_link_10.json.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build, bl

LENGTH = 10.00
HEIGHT = 1.80
BAY = 2.50


def add_chain_link_bay(b, x0, x1, y0, y1, z, wire_mat, thick=0.016, step=0.45):
    """Open diagonal diamond wire-frame lattice between (x0, y0) and (x1, y1) along X at z."""
    span = x1 - x0
    h = y1 - y0
    # Criss-cross 45-degree-ish diagonal galvanized wires clipped strictly to [x0, x1] x [y0, y1]
    t = -h
    while t < span + 0.01:
        # Up-right strand: x(u) = x0 + t + u, y(u) = y0 + u
        u0 = max(0.0, -t)
        u1 = min(h, span - t)
        if u1 - u0 > 0.12:
            b.beam((x0 + t + u0, y0 + u0, z), (x0 + t + u1, y0 + u1, z), thick, thick, wire_mat)
        # Down-right strand: x(u) = x0 + t + u, y(u) = y1 - u
        if u1 - u0 > 0.12:
            b.beam((x0 + t + u0, y1 - u0, z), (x0 + t + u1, y1 - u1, z), thick, thick, wire_mat)
        t += step


def build():
    oc.reset()
    post_mat = oc.mat("fence_post", "#9ca4ac", rough=0.34)
    wire_mat = oc.mat("fence_wire", "#b0b8c0", rough=0.42)
    b = Build("kit_chain_link_10")
    b.first = post_mat

    half = LENGTH / 2.0  # 5.00 m
    # 5 galvanized steel posts every 2.50 m (extending -0.15 m into gravel/grass)
    for i in range(5):
        px = -half + i * BAY
        b.box((px, (HEIGHT - 0.15) / 2.0, 0.0), (0.065, HEIGHT + 0.15, 0.065), post_mat)
        b.box((px, HEIGHT + 0.02, 0.0), (0.085, 0.04, 0.085), post_mat)

    # Top tubular steel rail + mid and bottom tension wires
    b.box((0.0, HEIGHT - 0.03, 0.0), (LENGTH, 0.048, 0.048), post_mat)
    b.box((0.0, 0.90, 0.0), (LENGTH, 0.022, 0.022), wire_mat)
    b.box((0.0, 0.06, 0.0), (LENGTH, 0.026, 0.026), wire_mat)

    # Open see-through diamond wire-frame lattice in each 2.50 m bay
    for i in range(4):
        bx0 = -half + i * BAY + 0.035
        bx1 = -half + (i + 1) * BAY - 0.035
        add_chain_link_bay(b, bx0, bx1, 0.06, HEIGHT - 0.04, 0.0, wire_mat, thick=0.016, step=0.48)

    # Invisible full-span solid collider
    b.hit((0.0, HEIGHT / 2.0, 0.0), (LENGTH, HEIGHT + 0.04, 0.10))

    notes = (
        "Yard & Lot Kit: 10 m Chain-Link Fence Run (`kit_chain_link_10`, 10.00 m long along X, "
        "1.80 m tall, zero on ground at middle). Galvanized posts every 2.50 m (footings to -0.15 m), "
        "top rail, tension wires, and open diamond wire-frame mesh so yards remain visible through "
        "the fence. Invisible solid collider: `solid-colonly`."
    )
    record = oc.export("kit_chain_link_10", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("kit_chain_link_10", record["size_m"], shots=(("front", 28, 16), ("back", 208, 16)), middle=bl((0.0, 0.90, 0.0)))


if __name__ == "__main__":
    build()
