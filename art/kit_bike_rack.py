"""Oxgate Street Kit (Section H, <= 400 tris, ONE SEEN PART, NO COLLIDER):
Five-Loop Inverted-U Galvanized Steel Bike Rack (`kit_bike_rack`).

For downtown sidewalks and the Oxgate University campus: five sturdy galvanized tubular steel
inverted-U hoops bolted onto two parallel steel base rails (3.4 m long x 0.85 m tall, pipe
thickness 0.06 m so nothing vanishes from across the street).
Strict street-thing rules: ONE seen part ONLY, NO collider, <= 400 tris, nothing < 3 cm.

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
    "steel": "#8e969e",
    "steel_dark": "#545b62",
}


def build():
    oc.reset()
    m = {role: oc.mat(role, c, rough=0.45) for role, c in COLOURS.items()}
    b = Build("kit_bike_rack", solid_name=None)
    b.first = m["steel"]

    # Two parallel bolted base rails along X (3.40 m long, z = ±0.34 m)
    for rz in (-0.34, 0.34):
        b.box((0.0, 0.025, rz), (3.40, 0.05, 0.10), m["steel_dark"])

    # Five sturdy inverted-U steel hoops spaced 0.75 m apart along X (x = -1.50..+1.50)
    for i in range(5):
        hx = -1.50 + i * 0.75
        # Two vertical legs (z = ±0.34, y = 0.05..0.72)
        for rz in (-0.34, 0.34):
            b.box((hx, 0.38, rz), (0.06, 0.68, 0.06), m["steel"])
        # Beveled shoulder corners + horizontal top bar (y = 0.82) for crisp inverted-U arch!
        b.beam((hx, 0.70, -0.34), (hx, 0.82, -0.22), 0.06, 0.06, m["steel"])
        b.beam((hx, 0.70, 0.34), (hx, 0.82, 0.22), 0.06, 0.06, m["steel"])
        b.box((hx, 0.82, 0.0), (0.06, 0.06, 0.48), m["steel"])

    notes = (
        "Oxgate Street Kit: Inverted-U Bike Rack of Five (`kit_bike_rack`, 3.40 x 0.78 x 0.85 m, "
        "ONE SEEN PART, NO COLLIDER, <= 400 tris). Five galvanized steel inverted-U loops (0.06 m "
        "tubing) bolted onto twin steel base rails for downtown and campus."
    )
    record = oc.export("kit_bike_rack", [b.seen], notes=notes)
    oc.preview("kit_bike_rack", record["size_m"], shots=(("front", 35, 20), ("back", 215, 20)), middle=bl((0.0, 0.42, 0.0)))


if __name__ == "__main__":
    build()
