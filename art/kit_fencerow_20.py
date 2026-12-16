"""Rural Edge Kit: 20 m Farm Wire Fencerow (`kit_fencerow_20`, 20.00 m long along X, 1.26 m tall).
Split-cedar timber posts every 4.00 m (6 posts from -10.0 to +10.0 m) with three taut galvanized
field wires; post #4 (x = +2.0 m) visibly leans ~11 degrees outward for rural Midwest character.
Zero on ground at middle; posts extend to -0.20 m for uneven verges. Solid collider: `solid-colonly`.

Run with:  python3 art/build.py kit_fencerow_20
Writes mods/base/models/kit_fencerow_20.glb and art/data/kit_fencerow_20.json.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build, bl

LENGTH = 20.00
POST_H = 1.26
POST_XS = (-10.0, -6.0, -2.0, 2.0, 6.0, 10.0)
WIRE_YS = (0.38, 0.76, 1.14)


def _post_pt(px, y, lean_idx, idx):
    """World point along post `idx` at height y; post `lean_idx` leans ~11 deg toward +Z/+X."""
    if idx != lean_idx:
        return (px, y, 0.0)
    t = max(0.0, (y + 0.20) / (POST_H + 0.20))
    return (px + 0.24 * t, y, 0.34 * t)


def build():
    oc.reset()
    timber = oc.mat("wood_post", "#6e5a47", rough=0.94)
    timber_dark = oc.mat("wood_weathered", "#5a4b3c", rough=0.95)
    wire = oc.mat("fence_wire", "#9ba3ab", rough=0.45)
    b = Build("kit_fencerow_20")
    b.first = timber

    lean_idx = 3  # Post at x = +2.0 m leans visibly
    for idx, px in enumerate(POST_XS):
        mat = timber_dark if idx % 2 else timber
        bot = _post_pt(px, -0.20, lean_idx, idx)
        top = _post_pt(px, POST_H + (0.04 if idx in (0, 5) else 0.0), lean_idx, idx)
        w = 0.15 if idx in (0, 5) else 0.125
        b.beam(bot, top, w, w, mat)

    # Three taut steel farm wires stapled post-to-post (following the leaning post cleanly!)
    for wy in WIRE_YS:
        for i in range(len(POST_XS) - 1):
            a = _post_pt(POST_XS[i], wy, lean_idx, i)
            c = _post_pt(POST_XS[i + 1], wy, lean_idx, i + 1)
            b.beam(a, c, 0.018, 0.018, wire)

    # Invisible full-run solid collider
    b.hit((0.0, POST_H / 2.0, 0.04), (LENGTH, POST_H, 0.22))

    notes = (
        "Rural Edge Kit: 20 m Farm Wire Fencerow (`kit_fencerow_20`, 20.00 m long along X, 1.26 m "
        "tall, zero on ground at middle). Six weathered timber posts every 4.00 m (footings to "
        "-0.20 m) with three taut galvanized field wires; the post at x = +2.0 m leans ~11 deg "
        "outward with the wires stapled cleanly through it. Solid collider: `solid-colonly`."
    )
    record = oc.export("kit_fencerow_20", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("kit_fencerow_20", record["size_m"], shots=(("front", 26, 15), ("back", 206, 15)), middle=bl((0.0, 0.65, 0.0)))


if __name__ == "__main__":
    build()
