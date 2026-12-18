"""Trailhead Lot Kit (9/10, <= 500 tris, TWO PARTS: `kit_water_edge_rail` and `Gap`):
Reservoir edge path guard rail (`kit_water_edge_rail`) and walk-through gap variant (`Gap`).

Part 1 (`kit_water_edge_rail`, origin (0, 0, 0)):
  - 4.00 m long continuous guard rail along X (x = -2.00 .. +2.00 m, height 1.06 m):
    three dark steel posts on bolted base plates, weathered cedar timber top rail, and two
    galvanized steel cables at y = 0.36 m and y = 0.68 m.
Part 2 (`Gap`, origin (0, 0, -0.90)):
  - Matching 4.00 m guard rail variant with a centered 1.20 m clear walk-through opening
    (inner post faces at x = +-0.60 m) for reservoir access steps / viewpoints.
Every cable and post >= 3.2 cm.

Run with:  python3 art/build.py kit_water_edge_rail
Writes mods/base/models/kit_water_edge_rail.glb and art/data/kit_water_edge_rail.json.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import bl

COLOURS = {
    "steel": "#343b42",      # dark coated steel guard posts & base plates
    "timber": "#78573b",     # weathered cedar timber top handrail
    "cable": "#8f989e",      # taut galvanized steel guard cables
}


def box(part, c, s, mat):
    part.box(bl(c), (s[0], s[2], s[1]), mat)


def add_post(part, x, z, m):
    box(part, (x, 0.02, z), (0.18, 0.04, 0.18), m["steel"])       # bolted base flange
    box(part, (x, 0.51, z), (0.08, 0.98, 0.08), m["steel"])       # vertical steel post
    box(part, (x, 0.98, z), (0.12, 0.04, 0.12), m["steel"])       # top rail bracket


def build():
    oc.reset()
    m = {role: oc.mat(role, c, rough=0.45 if role != "timber" else 0.88) for role, c in COLOURS.items()}

    # --- Part 1: Continuous 4.00 m Guard Rail Section (origin at (0, 0, 0)) ---
    rail = oc.Part("kit_water_edge_rail", origin=bl((0.0, 0.0, 0.0)))
    for x in (-1.94, 0.0, 1.94):
        add_post(rail, x, 0.0, m)
    # Continuous 4.00 m cedar timber top handrail (y = 1.00 .. 1.06 m).
    box(rail, (0.0, 1.03, 0.0), (4.00, 0.06, 0.14), m["timber"])
    # Two horizontal galvanized steel cables between end posts (3.2 cm section).
    for y in (0.36, 0.68):
        box(rail, (0.0, y, 0.0), (3.92, 0.032, 0.032), m["cable"])

    # --- Part 2: Walk-Through Gap Variant (`Gap`, 4.00 m long with 1.20 m clear opening) ---
    GZ = -0.90
    gap = oc.Part("Gap", origin=bl((0.0, 0.0, GZ)))
    # Inner posts centered at x = +-0.64 m (0.08 m wide) -> exact 1.20 m clear opening (-0.60..+0.60).
    for x in (-1.94, -0.64, 0.64, 1.94):
        add_post(gap, x, GZ, m)
    # Left & right cedar top rail wings (1.40 m each: -2.00..-0.60 and +0.60..+2.00).
    for sx in (-1, 1):
        box(gap, (sx * 1.30, 1.03, GZ), (1.40, 0.06, 0.14), m["timber"])
        for y in (0.36, 0.68):
            box(gap, (sx * 1.29, y, GZ), (1.32, 0.032, 0.032), m["cable"])

    notes = (
        "Trailhead Lot Kit (9/10): Reservoir edge guard rail (`kit_water_edge_rail`, 4.00 m long, "
        "1.06 m high, two parts `kit_water_edge_rail` + `Gap`, <= 500 tris). Steel posts on base "
        "plates, cedar timber top rail, two galvanized cables; second part `Gap` has an exact "
        "1.20 m clear walk-through opening."
    )
    record = oc.export("kit_water_edge_rail", [rail, gap], notes=notes)
    oc.preview("kit_water_edge_rail", record["size_m"],
               shots=(("front", 28, 18), ("back", 208, 18)),
               middle=bl((0.0, 0.55, -0.45)))


if __name__ == "__main__":
    build()
