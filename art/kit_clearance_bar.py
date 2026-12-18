"""Garage Fittings Kit (12/18, <= 200 tris, TWO PARTS: `kit_clearance_bar` and `Bar`):
Hanging parking-garage vehicle clearance height bar (`kit_clearance_bar`).

Part 1 (`kit_clearance_bar`, origin (0, 0, 0)):
  - Overhead dark-steel support beam spanning 3.80 m across the lane (y = 2.92 .. 3.04 m)
    with end mounting flanges and twin chain-hanger lugs.
Part 2 (`Bar`, origin at beam pivot (0.0, 2.92, 0.0)):
  - Yellow-and-black clearance bar (3.40 m wide, y = 2.10 .. 2.35 m -> EXACT 2.10 m / 7 ft
    clear underneath) hung on two heavy chain drops from the beam so it can swing about X
    when struck by an over-height vehicle.
  - Carries an EXACT 1.20 x 0.25 m blank panel (`sign_panel`) centered on both +Z and -Z faces.

Run with:  python3 art/build.py kit_clearance_bar
Writes mods/base/models/kit_clearance_bar.glb and art/data/kit_clearance_bar.json.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import bl

COLOURS = {
    "beam": "#343b42",           # overhead dark steel support beam
    "chain": "#788086",          # heavy galvanized suspension chains & lugs
    "safety_yellow": "#e0b024",  # high-visibility clearance bar body
    "hazard_black": "#202326",   # alternating black warning stripes
    "sign_panel": "#f2ece0",     # blank 1.20 x 0.25 m clearance height panel
}


def box(part, c, s, mat):
    part.box(bl(c), (s[0], s[2], s[1]), mat)


def build():
    oc.reset()
    m = {role: oc.mat(role, c, rough=0.40 if role in ("safety_yellow", "sign_panel") else 0.55)
         for role, c in COLOURS.items()}

    # --- Part 1: Overhead Support Beam & Chain Hanger Lugs (60 tris) ---
    beam_p = oc.Part("kit_clearance_bar", origin=bl((0.0, 0.0, 0.0)))
    box(beam_p, (0.0, 2.98, 0.0), (3.80, 0.12, 0.14), m["beam"])
    for sx in (-1, 1):
        box(beam_p, (sx * 1.88, 2.98, 0.0), (0.04, 0.20, 0.20), m["beam"])
        box(beam_p, (sx * 1.28, 2.90, 0.0), (0.06, 0.06, 0.06), m["chain"])

    # --- Part 2: Hanging Yellow-and-Black Clearance Bar + Chains (`Bar`, pivot y = 2.92, 120 tris) ---
    bar = oc.Part("Bar", origin=bl((0.0, 2.92, 0.0)))
    # Two heavy chain drops (y = 2.35 .. 2.90, staggered chunky link blocks >= 3.6 cm).
    for sx in (-1, 1):
        box(bar, (sx * 1.28, 2.75, 0.0), (0.036, 0.30, 0.048), m["chain"])
        box(bar, (sx * 1.28, 2.49, 0.0), (0.048, 0.28, 0.036), m["chain"])

    # Hanging clearance bar: bottom strictly at y = 2.10 m, top at y = 2.35 m (height 0.25 m).
    box(bar, (0.0, 2.225, 0.0), (3.40, 0.24, 0.12), m["safety_yellow"])
    # Bold black hazard bands flanking the central sign panel.
    for xc in (-1.44, -0.94, 0.94, 1.44):
        box(bar, (xc, 2.225, 0.0), (0.24, 0.25, 0.132), m["hazard_black"])
    # Blank 1.20 x 0.25 m clearance panel centered on both +Z and -Z faces (`sign_panel`).
    box(bar, (0.0, 2.225, 0.0), (1.20, 0.25, 0.144), m["sign_panel"])

    notes = (
        "Garage Fittings Kit (12/18): Hanging clearance height bar (`kit_clearance_bar`, "
        "3.80 x 0.20 x 3.08 m, +Z front, two parts `kit_clearance_bar` + `Bar`, <= 200 tris). "
        "Overhead steel beam at y = 2.98 m suspending `Bar` on twin chains with EXACT 2.10 m "
        "(7 ft) clear headroom underneath, yellow-and-black hazard stripes, and centered blank "
        "1.20 x 0.25 m `sign_panel`."
    )
    record = oc.export("kit_clearance_bar", [beam_p, bar], notes=notes)
    oc.preview("kit_clearance_bar", record["size_m"],
               shots=(("front", 26, 8), ("back", 206, 8)),
               middle=bl((0.0, 2.55, 0.0)))


if __name__ == "__main__":
    build()
