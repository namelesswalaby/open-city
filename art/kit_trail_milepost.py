"""Trailhead Lot Kit (2/10, <= 150 tris, ONE SEEN PART):
Slant-cut timber trail milepost (`kit_trail_milepost`).

Cedar timber post (~0.14 x 0.14 m, 1.22 m high, slant-cut top shedding rain toward +Z) on a
concrete base collar, with a blank routed 0.12 x 0.30 m panel (`sign_panel`) on two opposite
faces (+Z and -Z) and a forest-green trail marker band beneath. Origin on ground at middle.

Run with:  python3 art/build.py kit_trail_milepost
Writes mods/base/models/kit_trail_milepost.glb and art/data/kit_trail_milepost.json.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "timber": "#6d4e35",       # weathered cedar post
    "timber_dark": "#4a3322",  # routed panel border & base trim
    "blaze": "#355e44",        # forest-green trail marker collar band
    "concrete": "#9a9891",     # ground collar
    "sign_panel": "#f2ece0",   # blank 0.12 x 0.30 m routed panels on +Z and -Z
}


def build():
    oc.reset()
    m = {role: oc.mat(role, c, rough=0.88) for role, c in COLOURS.items()}
    b = Build("kit_trail_milepost", solid_name=None)
    b.first = m["timber"]

    # Ground concrete footing collar (y = 0 .. 0.08).
    b.box((0.0, 0.04, 0.0), (0.20, 0.08, 0.20), m["concrete"])

    # Slant-cut timber post (0.14 x 0.14 m; back -Z at 1.22 m sloping down to 1.12 m at +Z).
    W = 0.07
    b.slab([(-W, -W), (W, -W), (W, W), (-W, W)],
           0.04, 1.22, m["timber"],
           bottom_y=[0.04, 0.04, 0.04, 0.04],
           top_y=[1.22, 1.22, 1.12, 1.12])

    # Subtle forest-green trail blaze band below the routed panels.
    b.box((0.0, 0.62, 0.0), (0.152, 0.06, 0.152), m["blaze"])

    # Blank 0.12 x 0.30 m routed sign panels on two faces (+Z and -Z), framed in dark routed bevel.
    for sz in (1, -1):
        b.box((0.0, 0.88, sz * 0.062), (0.132, 0.32, 0.032), m["timber_dark"])
        b.box((0.0, 0.88, sz * 0.068), (0.12, 0.30, 0.032), m["sign_panel"])

    notes = (
        "Trailhead Lot Kit (2/10): Slant-cut cedar timber trail milepost (`kit_trail_milepost`, "
        "~0.20 x 0.20 x 1.22 m, +Z front, <= 150 tris). Concrete collar, slant-cut rain-shedding "
        "top, forest-green trail blaze band, and blank 0.12 x 0.30 m routed `sign_panel` on both "
        "+Z and -Z faces."
    )
    record = oc.export("kit_trail_milepost", [b.seen], notes=notes)
    oc.preview("kit_trail_milepost", record["size_m"],
               shots=(("front", 32, 16), ("back", 212, 16)),
               middle=bl((0.0, 0.62, 0.0)))


if __name__ == "__main__":
    build()
