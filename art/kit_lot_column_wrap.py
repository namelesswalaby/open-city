"""Trailhead Lot Kit (10/10, <= 100 tris, ONE SEEN PART):
Yellow-and-black protective parking column wrap (`kit_lot_column_wrap`).

0.90 m square impact-absorbing protective sleeve, 1.20 m high, in alternating high-visibility
safety yellow and dark black rubber hazard bands with cinch straps and chamfered top bumper
cap, for concrete columns supporting the parking lot overhang. Origin on ground at middle.

Run with:  python3 art/build.py kit_lot_column_wrap
Writes mods/base/models/kit_lot_column_wrap.glb and art/data/kit_lot_column_wrap.json.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "safety_yellow": "#e0b024",  # high-visibility molded column bumper sleeve
    "hazard_black": "#222529",   # heavy black rubber bumper skirt, hazard band, straps & cap
}


def build():
    oc.reset()
    m = {role: oc.mat(role, c, rough=0.45 if role == "safety_yellow" else 0.72) for role, c in COLOURS.items()}
    b = Build("kit_lot_column_wrap", solid_name=None)
    b.first = m["safety_yellow"]

    # Five stacked protective bumper bands (y = 0.00 .. 1.20 m, 60 tris).
    b.box((0.0, 0.08, 0.0), (0.94, 0.16, 0.94), m["hazard_black"])   # base rubber bumper skirt
    b.box((0.0, 0.31, 0.0), (0.90, 0.30, 0.90), m["safety_yellow"])  # lower yellow sleeve
    b.box((0.0, 0.58, 0.0), (0.916, 0.24, 0.916), m["hazard_black"])  # center black hazard band
    b.box((0.0, 0.87, 0.0), (0.90, 0.34, 0.90), m["safety_yellow"])  # upper yellow sleeve
    # Chamfered black top bumper cap (y = 1.04 .. 1.20 m).
    b.seen.prism((0.0, 0.0, 1.04, 0.92, 0.92), (0.0, 0.0, 1.20, 0.84, 0.84), m["hazard_black"])

    # Two heavy molded black cinch straps wrapping the yellow sleeves (24 tris).
    for y in (0.31, 0.88):
        b.box((0.0, y, 0.0), (0.928, 0.044, 0.928), m["hazard_black"])

    notes = (
        "Trailhead Lot Kit (10/10): Yellow-and-black protective column sleeve (`kit_lot_column_wrap`, "
        "0.94 x 0.94 x 1.20 m around a 0.90 m core, <= 100 tris). Alternating safety-yellow molded "
        "impact sections and heavy black rubber hazard bands, base skirt, cinch straps, and "
        "chamfered top cap."
    )
    record = oc.export("kit_lot_column_wrap", [b.seen], notes=notes)
    oc.preview("kit_lot_column_wrap", record["size_m"],
               shots=(("front", 34, 18), ("back", 214, 18)),
               middle=bl((0.0, 0.60, 0.0)))


if __name__ == "__main__":
    build()
