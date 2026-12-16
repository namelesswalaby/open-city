"""Rural Edge Street Thing: Overgrown 20 m Midwest Farm Fencerow — Variant B (`kit_fencerow_grown_b`).
Companion to `kit_fencerow_grown_a` with distinct tree positions, heights, brush gaps, and leaning
post (-2.0 m) so continuous fencerow lines across Oxgate's fields do not repeat.

One seen part only, NO collision part (street thing: collider comes from data file), <= 700 triangles.
Zero on ground at middle; length along X.

Run with:  python3 art/build.py kit_fencerow_grown_b
Writes mods/base/models/kit_fencerow_grown_b.glb and art/data/kit_fencerow_grown_b.json.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl

POST_H = 1.26
POST_XS = (-10.0, -6.0, -2.0, 2.0, 6.0, 10.0)
WIRE_YS = (0.38, 0.76, 1.14)
LEANS = 2                   # post at x = -2.0 m leans toward -Z/-X


def _at(px, y, idx):
    if idx != LEANS:
        return (px, y, 0.0)
    t = max(0.0, (y + 0.20) / (POST_H + 0.20))
    return (px - 0.20 * t, y, -0.32 * t)


def _bush(part, x, z, r_xy, h, mat, turn=0.0):
    cx, cy, _ = bl((x, 0.0, z))
    prof = [(-0.10, r_xy * 0.45), (h * 0.35, r_xy), (h * 0.78, r_xy * 0.72), (h, 0.0)]
    part.lathe((cx, cy), prof, 5, mat, turn=turn, squash=(1.28, 0.80))


def _tree(part, x, z, trunk_h, crown_r, top_y, bark, leaf_lo, leaf_hi, lean=(0.0, 0.0), turn=14.0):
    cx, cy, _ = bl((x, 0.0, z))
    part.beam(bl((x, -0.20, z)), bl((x + lean[0] * 0.5, trunk_h + 0.6, z + lean[1] * 0.5)),
              0.24, 0.24, bark, end_width=0.14, end_height=0.14)
    c0 = trunk_h
    ch = top_y - c0
    prof = [
        (c0, crown_r * 0.32),
        (c0 + ch * 0.34, crown_r),
        (c0 + ch * 0.74, crown_r * 0.78),
        (top_y, 0.0),
    ]
    part.lathe((cx + lean[0] * 0.4, cy - lean[1] * 0.4), prof, 5, [leaf_lo, leaf_hi, leaf_hi], turn=turn)


def build():
    oc.reset()
    m = {
        "wood_post": oc.mat("wood_post", "#6e5a47", rough=0.94),
        "wood_weathered": oc.mat("wood_weathered", "#5a4b3c", rough=0.95),
        "fence_wire": oc.mat("fence_wire", "#9ba3ab", rough=0.45),
        "bark": oc.mat("bark", "#594331", rough=0.95),
        "leaf_mid": oc.mat("leaf_mid", "#3f6b36", rough=0.92),
        "leaf_dark": oc.mat("leaf_dark", "#2e5428", rough=0.93),
        "leaf_bright": oc.mat("leaf_bright", "#4f7c40", rough=0.90),
        "brush_olive": oc.mat("brush_olive", "#4b6935", rough=0.93),
    }
    b = Build("kit_fencerow_grown_b", solid_name=None)
    b.first = m["wood_post"]

    # Base 20 m wire fence (3 cm wires)
    for idx, px in enumerate(POST_XS):
        w = 0.15 if idx in (0, 5) else 0.125
        b.beam(_at(px, -0.20, idx), _at(px, POST_H + (0.04 if idx in (0, 5) else 0.0), idx),
               w, w, m["wood_weathered"] if idx % 2 else m["wood_post"])
    for wy in WIRE_YS:
        for i in range(len(POST_XS) - 1):
            b.beam(_at(POST_XS[i], wy, i), _at(POST_XS[i + 1], wy, i + 1), 0.03, 0.03, m["fence_wire"])

    # Different overgrown brush placement (open wire windows around -9.6..-6.8 and +1.5..+4.2)
    _bush(b.seen, -5.0, 0.25, 1.35, 1.60, m["leaf_dark"], turn=14)
    _bush(b.seen, -2.6, -0.28, 1.20, 1.40, m["brush_olive"], turn=28)
    _bush(b.seen, 0.2, 0.22, 1.45, 1.90, m["leaf_mid"], turn=6)
    _bush(b.seen, 5.4, -0.20, 1.35, 1.70, m["brush_olive"], turn=20)
    _bush(b.seen, 8.2, 0.25, 1.30, 1.55, m["leaf_dark"], turn=12)

    # Three distinct fencerow trees shifted to East & centre (4.4–8.9 m tall, <= 2.4 m lateral spread)
    _tree(b.seen, -3.6, 0.18, 1.85, 1.75, 5.80, m["bark"], m["leaf_mid"], m["leaf_bright"], lean=(-0.15, 0.18), turn=20)
    _tree(b.seen, 2.4, -0.22, 2.40, 2.30, 8.90, m["bark"], m["leaf_dark"], m["leaf_mid"], lean=(0.22, -0.15), turn=10)
    _tree(b.seen, 7.6, -0.15, 1.55, 1.40, 4.45, m["bark"], m["leaf_bright"], m["leaf_mid"], lean=(-0.10, 0.15), turn=32)

    notes = (
        "Rural Edge Street Thing: Overgrown 20 m Midwest Farm Fencerow — Variant B "
        "(`kit_fencerow_grown_b`, 20 m along X, max height 8.9 m, lateral spread <= 2.4 m). "
        "Companion to `kit_fencerow_grown_a` with leaning post at -2 m, shifted brush gaps, and "
        "three small faceted trees (4.45–8.9 m) so continuous runs do not repeat. One seen part "
        "only, no collision part, under 700 tris."
    )
    record = oc.export("kit_fencerow_grown_b", [b.seen], notes=notes)
    oc.preview("kit_fencerow_grown_b", record["size_m"], shots=(("front", 22, 14), ("back", 202, 14)), middle=bl((0.0, 2.8, 0.0)))


if __name__ == "__main__":
    build()
