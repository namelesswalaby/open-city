"""Trailhead Lot Kit (3/10, <= 60 tris, ONE SEEN PART):
Precast concrete parking wheel stop (`kit_wheel_stop`).

1.80 m long along X, 0.22 m wide at base, 0.15 m high, chamfered trapezoidal cross-section with
two recessed iron anchor pin holes on top at x = +-0.55 m. Origin on ground at middle, +Z front.

Run with:  python3 art/build.py kit_wheel_stop
Writes mods/base/models/kit_wheel_stop.glb and art/data/kit_wheel_stop.json.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "concrete": "#aba89f",   # weathered precast concrete bumper curb
    "pin_hole": "#2c2e30",   # recessed dark rebar anchor pin holes
}


def build():
    oc.reset()
    m = {role: oc.mat(role, c, rough=0.92) for role, c in COLOURS.items()}
    b = Build("kit_wheel_stop", solid_name=None)
    b.first = m["concrete"]

    # 1.80 m precast concrete wheel stop extruded along X with chamfered trapezoidal section (20 tris).
    # Path runs along X from -0.90 to +0.90; section (u, y) has u along -Z..+Z, y up 0..0.15 m.
    section = [
        (-0.11, 0.00),
        (0.11, 0.00),
        (0.11, 0.04),
        (0.08, 0.12),
        (0.055, 0.15),
        (-0.055, 0.15),
        (-0.08, 0.12),
        (-0.11, 0.04),
    ]
    b.extrude([(-0.90, 0.0), (0.90, 0.0)], section, m["concrete"])

    # Two dark rebar anchor pin holes seated cleanly in the top face at x = +-0.55 m (24 tris).
    for sx in (-1, 1):
        b.box((sx * 0.55, 0.138, 0.0), (0.052, 0.032, 0.052), m["pin_hole"])

    notes = (
        "Trailhead Lot Kit (3/10): Precast concrete parking wheel stop (`kit_wheel_stop`, "
        "1.80 x 0.22 x 0.15 m, +Z front, <= 60 tris). Chamfered trapezoidal concrete profile "
        "with two dark anchor pin holes at x = +-0.55 m."
    )
    record = oc.export("kit_wheel_stop", [b.seen], notes=notes)
    oc.preview("kit_wheel_stop", record["size_m"],
               shots=(("front", 32, 22), ("back", 212, 22)),
               middle=bl((0.0, 0.08, 0.0)))


if __name__ == "__main__":
    build()
