"""Rural Field Kit: Line of Six White-Wrapped Round Hay Bales (`kit_hay_bales_wrapped`, six
1.50 m x 1.20 m bales lined end-to-end along X, ~7.35 m total, as stacked at a Midwest field edge).
One seen part only, NO collision part (builder adds collider), <= 300 triangles. Zero on ground at middle.

Run with:  python3 art/build.py kit_hay_bales_wrapped
Writes mods/base/models/kit_hay_bales_wrapped.glb and art/data/kit_hay_bales_wrapped.json.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl

RADIUS = 0.75
LENGTH = 1.20


def _wrapped_bale(part, gx, gz, yaw_deg, wrap_mat, end_mat, sides=10):
    ang = math.radians(yaw_deg)
    ax, az = math.cos(ang), math.sin(ang)
    px, pz = -az, ax
    cy = RADIUS - 0.04
    rings = []
    for sgn in (-1.0, 1.0):
        hx = gx + sgn * ax * (LENGTH / 2.0)
        hz = gz + sgn * az * (LENGTH / 2.0)
        ring = []
        for i in range(sides):
            a = math.tau * i / sides
            ca, sa = math.cos(a), math.sin(a)
            vx = hx + px * ca * RADIUS
            vy = cy + sa * RADIUS
            vz = hz + pz * ca * RADIUS
            ring.append(part._v(*bl((vx, vy, vz))))
        rings.append(ring)
    r0, r1 = rings
    w_slot = part._slot(wrap_mat)
    e_slot = part._slot(end_mat)
    for i in range(sides):
        j = (i + 1) % sides
        f = part.bm.faces.new((r0[i], r0[j], r1[j], r1[i]))
        f.material_index = w_slot
        f.smooth = False
    for ring in (r0[::-1], r1):
        f = part.bm.faces.new(ring)
        f.material_index = e_slot
        f.smooth = False


def build():
    oc.reset()
    wrap_a = oc.mat("wrap_white", "#ecebe4", rough=0.48)
    wrap_b = oc.mat("wrap_cream", "#e0dfd7", rough=0.52)
    wrap_end = oc.mat("wrap_seam", "#d2d1c9", rough=0.58)
    b = Build("kit_hay_bales_wrapped", solid_name=None)
    b.first = wrap_a

    # Six white-wrapped silage bales lined end-to-end along X (subtle +/-3 cm / +/-2 deg organic set)
    offsets = [
        (-3.08, 0.00, 1.5, wrap_a),
        (-1.85, 0.03, -1.0, wrap_b),
        (-0.62, -0.02, 2.0, wrap_a),
        (0.61, 0.02, -1.5, wrap_b),
        (1.84, -0.03, 1.0, wrap_a),
        (3.07, 0.01, -2.0, wrap_b),
    ]
    for gx, gz, yaw, wm in offsets:
        _wrapped_bale(b.seen, gx, gz, yaw, wm, wrap_end, sides=10)

    notes = (
        "Rural Field Kit: Line of Six White-Wrapped Hay Bales (`kit_hay_bales_wrapped`, six "
        "1.50 m x 1.20 m silage bales end-to-end along X, ~7.35 m long, zero on ground at middle). "
        "White plastic wrap with subtle organic seam variation at field edge. One seen part only, "
        "no collision part, <= 300 tris."
    )
    record = oc.export("kit_hay_bales_wrapped", [b.seen], notes=notes)
    oc.preview("kit_hay_bales_wrapped", record["size_m"], shots=(("front", 30, 22), ("back", 210, 22)), middle=bl((0.0, 0.7, 0.0)))


if __name__ == "__main__":
    build()
