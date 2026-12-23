"""Backyard Street Thing (Item 553): Suburban Back Yard C — Swing Set, Slide & Sandbox (`kit_backyard_c`,
9.0 x 6.0 m; house side -Z, alley side +Z; no grass mesh — game provides ground).
A-frame steel swing set with two swings, faded primary-colour plastic slide, timber sandbox with
toys in the grass, and a 2030 autonomous lawn robot charging dock by the fence edge.
One seen part (<= 600 triangles, nothing thinner than 3 cm) and one solid part:
the swing's legs, the slide and its ladder, the sandbox and the robot mower's dock.

Run with:  python3 art/build.py kit_backyard_c
Writes mods/base/models/kit_backyard_c.glb and art/data/kit_backyard_c.json.
"""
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
        "frame_green": oc.mat("swing_steel", "#3e6958", rough=0.58),
        "slide_yellow": oc.mat("plastic_yellow", "#d4b248", rough=0.65),
        "toy_red": oc.mat("plastic_red", "#ba4a3e", rough=0.68),
        "toy_blue": oc.mat("plastic_blue", "#4b79a1", rough=0.68),
        "seat_black": oc.mat("rubber_black", "#26292d", rough=0.80),
        "chain": oc.mat("steel_galv", "#9ba3ab", rough=0.40),
        "timber": oc.mat("wood_sandbox", "#7a5e45", rough=0.94),
        "sand": oc.mat("sand_pale", "#d8c89e", rough=0.96),
        "dock": oc.mat("robot_dock", "#3b4046", rough=0.62),
        "mower": oc.mat("robot_mower", "#548a4e", rough=0.45),
    }
    b = Build("kit_backyard_c")
    b.first = m["frame_green"]

    # --- 1. A-Frame Steel Swing Set (West/centre: x = -3.4..0.0, z = +0.5, 2.25 m tall) ---
    sx0, sx1, sz, sh = -3.40, 0.00, 0.50, 2.25
    # Top horizontal bar
    b.box(((sx0 + sx1) / 2.0, sh, sz), (sx1 - sx0 + 0.16, 0.08, 0.08), m["frame_green"])
    # Two splayed A-frame legs at each end + cross stiffener
    for ex, lean_x in ((sx0, -0.25), (sx1, 0.25)):
        for sgn in (-1, 1):
            b.beam((ex, sh, sz), (ex + lean_x, -0.05, sz + sgn * 1.05), 0.065, 0.065, m["frame_green"], solid=True)
        b.box((ex + lean_x * 0.55, 1.05, sz), (0.055, 0.055, 1.12), m["frame_green"])
    # Two hanging swings (chains >= 3.2 cm thick so visible at distance!)
    for swx in (-2.45, -0.95):
        for dx in (-0.22, 0.22):
            b.beam((swx + dx, sh - 0.04, sz), (swx + dx, 0.58, sz), 0.032, 0.032, m["chain"])
        b.box((swx, 0.56, sz), (0.50, 0.05, 0.22), m["seat_black"])

    # --- 2. Faded Primary-Yellow Plastic Slide (East-centre: x = +1.35, z = +0.65) ---
    b.beam((1.35, 1.55, -0.20), (1.35, 0.12, 1.85), 0.52, 0.09, m["slide_yellow"], solid=True)          # a slope you can walk up
    # Slide ladder frame & 3 steps
    for dx in (-0.24, 0.24):
        b.beam((1.35 + dx, 1.62, -0.22), (1.35 + dx, -0.04, -0.95), 0.055, 0.055, m["toy_blue"], solid=True)
    for sy in (0.42, 0.88, 1.32):
        t = sy / 1.62
        b.box((1.35, sy, -0.95 + t * 0.73), (0.50, 0.05, 0.12), m["slide_yellow"])

    # --- 3. Timber Sandbox & Scattered Toys in the Grass (NE corner: x = +3.1, z = -1.5) ---
    bx, bz = 3.10, -1.50
    b.box((bx, 0.10, bz), (2.05, 0.22, 2.05), m["timber"], solid=True)
    b.box((bx, 0.19, bz), (1.82, 0.08, 1.82), m["sand"])
    # Toys: faded red bucket in sandbox, blue toy truck & red ball grounded on grass!
    b.box((bx - 0.35, 0.34, bz + 0.25), (0.24, 0.24, 0.24), m["toy_red"])
    b.box((0.25, 0.11, -1.65), (0.42, 0.24, 0.26), m["toy_blue"])
    b.box((-0.65, 0.13, -1.10), (0.28, 0.28, 0.28), m["toy_red"])

    # --- 4. 2030 Detail: Autonomous Lawn Robot Charging Dock + Docked Mower (alley fence edge: x = -3.6, z = +2.35) ---
    b.box((-3.65, 0.04, 2.35), (0.85, 0.08, 0.75), m["dock"])
    b.box((-3.65, 0.22, 2.66), (0.68, 0.36, 0.12), m["dock"], solid=True)
    b.box((-3.65, 0.16, 2.28), (0.52, 0.20, 0.48), m["mower"], solid=True)

    notes = (
        "Backyard Street Thing: Swing Set, Slide & Sandbox (`kit_backyard_c`, 9.0 x 6.0 m, house side "
        "-Z, alley +Z, zero on ground at middle, no grass). Steel A-frame swing set with two swings, "
        "faded yellow plastic slide, timber sandbox with scattered toys, and a 2030 autonomous lawn "
        "robot charging dock with docked mower. Solid: the swing's legs, the slide and its ladder, the sandbox and the robot mower's dock."
    )
    record = oc.export("kit_backyard_c", [b.seen, b.solid], notes=notes)
    oc.preview("kit_backyard_c", record["size_m"], shots=(("front", 32, 24), ("back", 212, 24)), middle=bl((0.0, 1.0, 0.0)))


if __name__ == "__main__":
    build()
