"""Oxgate Street Kit (Section H, <= 400 tris, ONE SEEN PART, NO COLLIDER):
Side-Street Bus Stop Post, Bench & Litter Bin (`kit_bus_stop_post`).

For the old town's side streets where `bus_shelter` is too big: galvanized steel transit post
with a blank route `sign_panel` and timetable plate, a small wooden-slat steel-frame sidewalk
bench beside it, and a dark-green street litter bin.
Strict street-thing rules: ONE seen part ONLY, NO collider, <= 400 tris, nothing < 3 cm.

Run with:  python3 art/build.py kit_bus_stop_post
Writes mods/base/models/kit_bus_stop_post.glb and art/data/kit_bus_stop_post.json.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "post": "#7e868e",
    "frame": "#2b3238",
    "wood": "#8a623c",
    "bin_green": "#2b543c",
    "bin_lid": "#1f2428",
    "accent_blue": "#275c8f",
    "sign_panel": "#f2ece0",
}


def build():
    oc.reset()
    m = {role: oc.mat(role, c, rough=0.86) for role, c in COLOURS.items()}
    b = Build("kit_bus_stop_post", solid_name=None)
    b.first = m["frame"]

    # --- 1. Galvanized Bus Stop Post with Blank Route `sign_panel` (x = -1.15) ---
    PX = -1.15
    b.box((PX, 0.03, 0.0), (0.24, 0.06, 0.24), m["frame"])
    b.box((PX, 1.40, 0.0), (0.08, 2.80, 0.08), m["post"])
    # Transit route sign header + blank `sign_panel` (facing +Z street & -Z sidewalk!)
    b.box((PX, 2.48, 0.0), (0.58, 0.72, 0.06), m["accent_blue"])
    b.box((PX, 2.46, 0.04), (0.48, 0.52, 0.04), m["sign_panel"])
    # Small schedule timetable case at eye level (y = 1.45)
    b.box((PX, 1.45, 0.06), (0.26, 0.38, 0.06), m["frame"])
    b.box((PX, 1.45, 0.09), (0.20, 0.30, 0.04), m["sign_panel"])

    # --- 2. Small Wooden-Slat Sidewalk Bench (center, x = +0.10, 1.60 m wide) ---
    BX = 0.10
    for lx in (BX - 0.66, BX + 0.66):
        b.box((lx, 0.24, 0.0), (0.08, 0.48, 0.56), m["frame"])      # leg & seat frame
        b.box((lx, 0.64, -0.24), (0.08, 0.42, 0.08), m["frame"])    # backrest upright
        b.box((lx, 0.58, 0.02), (0.06, 0.06, 0.50), m["frame"])     # armrest
    # Two wooden seat slats + two backrest slats (>= 0.05 m thick!)
    for sz in (-0.12, 0.12):
        b.box((BX, 0.46, sz), (1.60, 0.06, 0.18), m["wood"])
    for by in (0.62, 0.80):
        b.box((BX, by, -0.20), (1.60, 0.13, 0.05), m["wood"])

    # --- 3. Dark-Green Sidewalk Litter Bin (right, x = +1.30) ---
    TX = 1.30
    b.box((TX, 0.46, 0.0), (0.48, 0.92, 0.48), m["bin_green"])
    b.box((TX, 0.96, 0.0), (0.54, 0.10, 0.54), m["bin_lid"])
    b.box((TX, 1.08, -0.18), (0.50, 0.16, 0.06), m["bin_lid"])

    notes = (
        "Oxgate Street Kit: Side-Street Bus Stop Post (`kit_bus_stop_post`, ~3.0 x 0.7 x 2.84 m, "
        "+Z street face, ONE SEEN PART, NO COLLIDER, <= 400 tris). Transit steel post with blank "
        "route `sign_panel` and timetable plate, 1.6 m wooden-slat bench, and dark-green litter bin."
    )
    record = oc.export("kit_bus_stop_post", [b.seen], notes=notes)
    oc.preview("kit_bus_stop_post", record["size_m"], shots=(("front", 30, 16), ("back", 210, 16)), middle=bl((0.0, 1.2, 0.0)))


if __name__ == "__main__":
    build()
