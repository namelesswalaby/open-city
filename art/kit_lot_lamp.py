"""Parking Lot Kit: Twin-Head Car Park Lamp (`kit_lot_lamp`, 9.00 m tapered dark-steel pole,
twin shoebox heads, and a heavy 0.65 m dia x 0.85 m tall precast concrete bumper pedestal).

Run with:  python3 art/build.py kit_lot_lamp
Writes mods/base/models/kit_lot_lamp.glb and art/data/kit_lot_lamp.json.
Zero on ground at pole centre; concrete base extends to -0.20 m. Solid collider: `solid-colonly`.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "concrete": "#9f9b93",
    "pole_bronze": "#3a3632",
    "steel": "#5c6268",
    "lamp_warm": "#f5e3ba",
}


def build():
    oc.reset()
    m = {role: oc.mat(role, c, rough=0.22 if role == "lamp_warm" else 0.72) for role, c in COLOURS.items()}
    b = Build("kit_lot_lamp")
    b.first = m["pole_bronze"]

    # Heavy cylindrical/octagonal precast concrete crash pedestal (-0.20 .. +0.85 m, 0.66 m across)
    b.box((0.0, 0.325, 0.0), (0.66, 1.05, 0.66), m["concrete"], solid=True)
    b.box((0.0, 0.325, 0.0), (0.52, 1.05, 0.74), m["concrete"])
    b.box((0.0, 0.325, 0.0), (0.74, 1.05, 0.52), m["concrete"])
    # Steel base anchor flange & 4 anchor bolts
    b.box((0.0, 0.89, 0.0), (0.34, 0.08, 0.34), m["steel"], solid=True)
    # 9.00 m tall tapered dark-bronze square steel mast (lower shaft + upper tapered shaft)
    b.box((0.0, 3.10, 0.0), (0.20, 4.40, 0.20), m["pole_bronze"], solid=True)
    b.box((0.0, 7.15, 0.0), (0.15, 3.70, 0.15), m["pole_bronze"], solid=True)
    # Twin horizontal cross-arm & two commercial shoebox luminaire heads at y = 9.00 m!
    b.box((0.0, 8.95, 0.0), (1.90, 0.10, 0.10), m["pole_bronze"], solid=True)
    for sx in (-1, 1):
        b.box((sx * 0.92, 8.98, 0.0), (0.64, 0.18, 0.42), m["pole_bronze"], solid=True)
        b.box((sx * 0.92, 8.87, 0.0), (0.54, 0.04, 0.34), m["lamp_warm"])

    notes = (
        "Parking Lot Kit: Twin-Head Car Park Lamp (`kit_lot_lamp`, 9.07 m tall, 2.48 m head span). "
        "Heavy 0.66 x 0.85 m precast concrete crash pedestal (extends to -0.20 m) supporting a 9 m "
        "tapered dark-bronze steel pole with twin commercial shoebox light heads. Zero on ground at "
        "pole centre. Solid collider: `solid-colonly`."
    )
    record = oc.export("kit_lot_lamp", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("kit_lot_lamp", record["size_m"], shots=(("front", 35, 16), ("back", 215, 16)), middle=bl((0.0, 4.5, 0.0)))


if __name__ == "__main__":
    build()
