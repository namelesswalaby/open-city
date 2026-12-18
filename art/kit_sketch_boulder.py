"""Branches Public Places — Roof Forest & Pond (33/36, <= 300 tris, ONE SEEN PART):
Two flat-topped granite sketching boulders (`kit_sketch_boulder`).

Pair of weathered Midwestern glacial-granite boulders a visitor can sit on (~0.46 m and
0.42 m flat seat height), sculpted with irregular faceted rock cleavage (10 and 9 sides,
5 height rings, organic radius/twist modulation) so they read as natural granite without
ever looking boxy. Origin on ground at middle, +Z front. At most 300 triangles.

Run with:  python3 art/build.py kit_sketch_boulder
Writes mods/base/models/kit_sketch_boulder.glb and art/data/kit_sketch_boulder.json.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "granite_top": "#8e908c",     # sun-warmed flat granite seating face
    "granite_mid": "#777976",     # faceted mid-body cleavage planes
    "granite_base": "#5b5e5b",    # damp mossy lower granite base
}


def granite_boulder(part, cx, cz, height, rx, rz, sides, phase, mats):
    """Sculpt one flat-topped faceted granite boulder with organic side cleavage."""
    # Five vertical rings (game Y from ground 0.00 up to flat seat plateau at `height`).
    levels = [
        (0.00, 0.88, 0.00),          # grounded base perimeter
        (height * 0.28, 1.04, 0.14), # lower belly bulge
        (height * 0.62, 0.98, 0.28), # mid rock shoulder
        (height * 0.88, 0.84, 0.40), # upper beveled chamfer edge
        (height, 0.66, 0.46),        # flat comfortable granite seating plateau
    ]
    rings = []
    for li, (gy, r_scale, twist) in enumerate(levels):
        ring = []
        for i in range(sides):
            ang = math.tau * i / sides + phase + twist
            # Deterministic multi-harmonic rock irregularity (never symmetric or boxy).
            wobble = (1.0
                      + 0.13 * math.sin(2 * ang + phase * 1.7 + li * 0.6)
                      + 0.08 * math.cos(3 * ang - phase * 1.1 + li * 0.9))
            gx = cx + math.cos(ang) * rx * r_scale * wobble
            gz = cz + math.sin(ang) * rz * r_scale * wobble
            # Keep bottom flush on y=0 and top plateau flat for sitting; jitter middle rings subtly.
            dy = 0.0 if li in (0, 4) else 0.025 * math.sin(3 * ang + phase + li)
            ring.append(part._v(*bl((gx, gy + dy, gz))))
        rings.append(ring)

    band_mats = [mats["granite_base"], mats["granite_mid"], mats["granite_mid"], mats["granite_top"]]
    for n in range(len(rings) - 1):
        lo, hi = rings[n], rings[n + 1]
        slot = part._slot(band_mats[n])
        for i in range(sides):
            j = (i + 1) % sides
            f = part.bm.faces.new((lo[i], lo[j], hi[j], hi[i]))
            f.material_index = slot
            f.smooth = False
    # Bottom cap & flat top seating plateau cap.
    f_bot = part.bm.faces.new(rings[0][::-1])
    f_bot.material_index = part._slot(mats["granite_base"])
    f_bot.smooth = False
    f_top = part.bm.faces.new(rings[-1])
    f_top.material_index = part._slot(mats["granite_top"])
    f_top.smooth = False


def build():
    oc.reset()
    m = {role: oc.mat(role, c, rough=0.88) for role, c in COLOURS.items()}
    b = Build("kit_sketch_boulder", solid_name=None)
    b.first = m["granite_mid"]

    # Primary sketching boulder (left, 10 sides, 0.46 m comfortable seat height).
    granite_boulder(b.seen, -0.68, 0.08, 0.46, 0.56, 0.44, 10, 0.35, m)
    # Companion boulder beside it (right, 9 sides, 0.42 m seat height, slightly turned).
    granite_boulder(b.seen, 0.68, -0.10, 0.42, 0.46, 0.39, 9, 1.85, m)

    notes = (
        "Branches Roof Forest & Pond (33/36): Two flat-topped granite sitting boulders "
        "(`kit_sketch_boulder`, ~2.22 x 1.10 x 0.46 m, +Z front, <= 300 tris). Faceted "
        "low-poly glacial granite boulders (10 and 9 sides, flat 0.46 m and 0.42 m seats) "
        "for resting or sketching beside the roof pond."
    )
    record = oc.export("kit_sketch_boulder", [b.seen], notes=notes)
    oc.preview("kit_sketch_boulder", record["size_m"],
               shots=(("front", 30, 24), ("back", 210, 24)),
               middle=bl((0.0, 0.24, 0.0)))


if __name__ == "__main__":
    build()
