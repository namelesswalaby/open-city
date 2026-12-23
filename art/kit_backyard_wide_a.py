"""Backyard Street Thing (Item 553): Wide Back Yard A — Patio, Grill & Trampoline (`kit_backyard_wide_a`,
13.0 x 9.0 m for 13.0 m lots south of Oak Street with no garage [15.3 m house-to-alley; not garage
lots with 5.9–6.8 m gap]; house side -Z, alley side +Z; no grass mesh — game provides ground).
Concrete house-side patio with grounded charcoal grill, patio table and four chairs, backyard
trampoline (safety net drawn as open pole-and-ring frame), and a 2030 autonomous lawn robot dock.
One seen part (<= 600 triangles, nothing thinner than 3 cm) and one solid part:
the patio, its table, chairs and grill, the trampoline's mat, ring
and poles, and the robot mower's dock.

Run with:  python3 art/build.py kit_backyard_wide_a
Writes mods/base/models/kit_backyard_wide_a.glb and art/data/kit_backyard_wide_a.json.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl


def build():
    oc.reset()
    m = {
        "concrete": oc.mat("concrete_patio", "#b4b0a6", rough=0.92),
        "table": oc.mat("patio_table", "#d4cfc4", rough=0.65),
        "chair": oc.mat("patio_chair", "#446357", rough=0.72),
        "grill": oc.mat("grill_black", "#24272b", rough=0.52),
        "steel": oc.mat("steel_galv", "#98a0a8", rough=0.40),
        "mat_black": oc.mat("tramp_mat", "#222529", rough=0.85),
        "pad_blue": oc.mat("tramp_pad", "#356696", rough=0.65),
        "net_wire": oc.mat("net_bar", "#40454b", rough=0.75),
        "dock": oc.mat("robot_dock", "#3b4046", rough=0.62),
        "mower": oc.mat("robot_mower", "#548a4e", rough=0.45),
    }
    b = Build("kit_backyard_wide_a")
    b.first = m["concrete"]

    # --- 1. Concrete Patio on House Side (x = -4.5..+2.5, z = -4.2..-1.0 -> 7.0 x 3.2 m) ---
    b.box((-1.00, 0.04, -2.60), (7.00, 0.12, 3.20), m["concrete"], solid=True)

    # Patio table & four chairs at x = -0.5, z = -2.5
    tx, tz = -0.50, -2.50
    b.box((tx, 0.74, tz), (1.35, 0.06, 1.35), m["table"], solid=True)
    b.box((tx, 0.39, tz), (0.12, 0.70, 0.12), m["steel"])
    for dx, dz, bx_off, bz_off in ((-0.95, 0.0, -0.22, 0.0), (0.95, 0.0, 0.22, 0.0),
                                   (0.0, -0.95, 0.0, -0.22), (0.0, 0.95, 0.0, 0.22)):
        b.box((tx + dx, 0.45, tz + dz), (0.50, 0.07, 0.50), m["chair"])
        b.box((tx + dx, 0.24, tz + dz), (0.42, 0.38, 0.42), m["steel"], solid=True)
        if abs(bx_off) > 0.01:
            b.box((tx + dx + bx_off, 0.72, tz + dz), (0.07, 0.50, 0.48), m["chair"])
        else:
            b.box((tx + dx, 0.72, tz + dz + bz_off), (0.48, 0.50, 0.07), m["chair"])

    # Black barrel charcoal grill grounded on West patio edge (patio top y = 0.10 m)
    gx, gz = -3.55, -2.45
    b.box((gx, 0.92, gz), (1.05, 0.48, 0.56), m["grill"], solid=True)
    b.box((gx, 0.39, gz), (0.92, 0.62, 0.46), m["steel"], solid=True)
    b.box((gx + 0.38, 1.30, gz - 0.15), (0.08, 0.32, 0.08), m["grill"])

    # --- 2. Large Backyard Trampoline with Open Enclosure Net (East/alley half: x = +3.3, z = +1.6, R = 1.90 m) ---
    rx, rz = 3.30, 1.60
    cx, cy, _ = bl((rx, 0.0, rz))
    # Blue safety spring ring + black jumping mat at y = 0.85 m (10-sided)
    b.seen.lathe((cx, cy), [(0.76, 1.92), (0.88, 1.92), (0.88, 1.56), (0.86, 0.0)],
                 10, [m["pad_blue"], m["pad_blue"], m["mat_black"]])
    # Solid: the mat and its ring, so a jumper lands on it and a walker is stopped by its edge
    b.solid.lathe((cx, cy), [(0.70, 0.0), (0.77, 1.90), (0.855, 1.90), (0.855, 0.0)], 10, m["pad_blue"])
    # 6 steel support legs + 6 tall enclosure net poles (to y = 2.65 m) + top net ring (see-through!)
    n_poles = 6
    for i in range(n_poles):
        a = math.tau * i / n_poles
        px, pz = rx + math.cos(a) * 1.92, rz + math.sin(a) * 1.92
        b.box((px, 1.30, pz), (0.055, 2.70, 0.055), m["steel"], solid=True)
        a2 = math.tau * ((i + 1) % n_poles) / n_poles
        px2, pz2 = rx + math.cos(a2) * 1.92, rz + math.sin(a2) * 1.92
        b.beam((px, 2.62, pz), (px2, 2.62, pz2), 0.045, 0.045, m["net_wire"])
        b.beam((px, 1.75, pz), (px2, 1.75, pz2), 0.032, 0.032, m["net_wire"])

    # --- 3. 2030 Detail: Lawn Robot Charging Dock + Docked Mower beside Patio (x = -5.5, z = -3.3) ---
    b.box((-5.50, 0.04, -3.30), (0.88, 0.08, 0.78), m["dock"])
    b.box((-5.50, 0.22, -3.62), (0.70, 0.36, 0.12), m["dock"], solid=True)
    b.box((-5.50, 0.16, -3.22), (0.54, 0.20, 0.50), m["mower"], solid=True)

    notes = (
        "Backyard Street Thing: Wide Patio, Grill & Trampoline (`kit_backyard_wide_a`, 13.0 x 9.0 m "
        "for 13.0 m lots south of Oak St without a garage, 15.3 m house-to-alley; house side -Z, "
        "alley +Z, zero on ground at middle, no grass). Concrete house-side patio with grounded "
        "charcoal grill, table & four chairs, 3.84 m trampoline with net drawn as open pole/ring "
        "frame, and a 2030 lawn robot charging dock. Solid: the patio, its table, chairs and grill, the trampoline's mat, ring and poles, and the robot mower's dock."
    )
    record = oc.export("kit_backyard_wide_a", [b.seen, b.solid], notes=notes)
    oc.preview("kit_backyard_wide_a", record["size_m"], shots=(("front", 32, 24), ("back", 212, 24)), middle=bl((0.0, 1.1, 0.0)))


if __name__ == "__main__":
    build()
