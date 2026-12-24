"""Trailhead Lot Kit (5/10, <= 400 tris, ONE SEEN PART):
Row of five inverted-U bicycle racks on a shared steel base rail (`kit_bike_rack`).

4.00 m long along X, 0.78 m deep along Z, 0.86 m high. Five powder-coated dark steel
inverted-U staple hoops spaced 0.80 m on center, welded onto two continuous galvanized
steel base rails with end cross-ties. Origin on ground at middle, +Z front.
Solid: one thin box a hoop, as wide, high and deep as the hoop is drawn. The gaps are open, as drawn (card Q20).

Run with:  python3 art/build.py kit_bike_rack
Writes mods/base/models/kit_bike_rack.glb and art/data/kit_bike_rack.json.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "rack_steel": "#2e463b",   # dark park-green powder-coated steel hoops
    "base_rail": "#6c7378",    # galvanized steel shared base channel rails
}


def build():
    oc.reset()
    m = {role: oc.mat(role, c, rough=0.45) for role, c in COLOURS.items()}
    b = Build("kit_bike_rack")
    b.first = m["rack_steel"]

    # Shared galvanized steel base rails (4.00 m long along X) + end tie plates (48 tris).
    for sz in (-1, 1):
        b.box((0.0, 0.018, sz * 0.34), (4.00, 0.036, 0.09), m["base_rail"])
    for sx in (-1, 1):
        b.box((sx * 1.94, 0.018, 0.0), (0.09, 0.036, 0.62), m["base_rail"])

    # Five inverted-U tubular steel hoops spaced 0.80 m apart (60 tris each = 300 tris).
    T = 0.052  # 5.2 cm square-tube section (>= 3 cm)
    for x in (-1.60, -0.80, 0.0, 0.80, 1.60):
        # Vertical front and back legs rising from base rails to shoulder bend (y = 0.03..0.72).
        for sz in (-1, 1):
            b.box((x, 0.375, sz * 0.34), (T, 0.69, T), m["rack_steel"])
            # 45-degree bent shoulder elbows connecting legs to top horizontal bar.
            b.beam((x, 0.70, sz * 0.34), (x, 0.83, sz * 0.21), T, T, m["rack_steel"])
        # Top horizontal crossbar (y = 0.835, z = -0.22..+0.22).
        b.box((x, 0.835, 0.0), (T, T, 0.45), m["rack_steel"])

    # Solid: one box a hoop. Between two hoops 0.748 m is clear and a person is 0.70 m across: they fit.
    for x in (-1.60, -0.80, 0.0, 0.80, 1.60):
        b.hit((x, 0.43, 0.0), (T, 0.86, 0.68 + T))

    notes = (
        "Trailhead Lot Kit (5/10): Row of five inverted-U bicycle racks on a shared base rail "
        "(`kit_bike_rack`, 4.00 x 0.77 x 0.86 m, +Z front, <= 400 tris). Five dark park-green "
        "tubular steel inverted-U hoops at 0.80 m pitch welded to two continuous galvanized "
        "steel base rails. Solid: one box a hoop."
    )
    record = oc.export("kit_bike_rack", [b.seen, b.solid], notes=notes)
    oc.preview("kit_bike_rack", record["size_m"],
               shots=(("front", 32, 18), ("back", 212, 18)),
               middle=bl((0.0, 0.42, 0.0)))


if __name__ == "__main__":
    build()
