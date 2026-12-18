"""Garage Fittings Kit (13/18, <= 120 tris, TWO PARTS: `Plate` and `Hanging`):
Parking-deck level marker sign (`kit_level_sign`).

Part 1 (`Plate`, origin (0, 0, 0)):
  - Column-mounted 0.60 x 0.60 m square marker plate facing +Z: dark steel backing frame,
    large blank upper field (`sign_panel`, 0.54 x 0.40 m) for the level's letter/number,
    and a distinct lower colour-coded strip (`level_colour`, 0.54 x 0.12 m).
Part 2 (`Hanging`, origin (0.90, 0, 0)):
  - Matching double-sided 0.60 x 0.60 m sign suspended below a ceiling bar on two steel rods
    (total height 1.10 m). Every piece >= 3.2 cm.

Run with:  python3 art/build.py kit_level_sign
Writes mods/base/models/kit_level_sign.glb and art/data/kit_level_sign.json.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import bl

COLOURS = {
    "frame": "#2b323a",        # dark coated steel backing frame & ceiling flange
    "rod": "#6c747a",          # galvanized ceiling hanger rods
    "sign_panel": "#f2ece0",   # large blank field for level letter/number (e.g. P1, P2)
    "level_colour": "#2e6b96", # recolourable lower colour strip per deck level
}


def box(part, c, s, mat):
    part.box(bl(c), (s[0], s[2], s[1]), mat)


def build():
    oc.reset()
    m = {role: oc.mat(role, c, rough=0.38 if role in ("sign_panel", "level_colour") else 0.55)
         for role, c in COLOURS.items()}

    # --- Part 1: Column-Mounted Square Plate (`Plate`, 0.60 x 0.60 m, 36 tris) ---
    plate = oc.Part("Plate", origin=bl((0.0, 0.0, 0.0)))
    box(plate, (0.0, 0.30, 0.0), (0.60, 0.60, 0.036), m["frame"])
    box(plate, (0.0, 0.37, 0.012), (0.54, 0.40, 0.032), m["sign_panel"])
    box(plate, (0.0, 0.09, 0.012), (0.54, 0.12, 0.032), m["level_colour"])

    # --- Part 2: Ceiling-Hung Double-Sided Variant (`Hanging`, 72 tris) ---
    HX = 0.90
    hang = oc.Part("Hanging", origin=bl((HX, 0.0, 0.0)))
    box(hang, (HX, 0.30, 0.0), (0.60, 0.60, 0.044), m["frame"])
    # Double-sided blank field & colour strip protruding cleanly on both +Z and -Z faces.
    box(hang, (HX, 0.37, 0.0), (0.54, 0.40, 0.056), m["sign_panel"])
    box(hang, (HX, 0.09, 0.0), (0.54, 0.12, 0.056), m["level_colour"])
    # Two ceiling suspension rods + top mounting bar (y = 0.58 .. 1.10 m).
    for sx in (-1, 1):
        box(hang, (HX + sx * 0.20, 0.84, 0.0), (0.036, 0.50, 0.036), m["rod"])
    box(hang, (HX, 1.09, 0.0), (0.52, 0.04, 0.08), m["frame"])

    notes = (
        "Garage Fittings Kit (13/18): Parking-deck level marker (`kit_level_sign`, two parts "
        "`Plate` and `Hanging`, <= 120 tris). `Plate` is a 0.60 m square column-mounted sign with "
        "a blank `sign_panel` upper field (0.54 x 0.40 m) and recolourable `level_colour` lower "
        "strip (0.54 x 0.12 m); `Hanging` is the double-sided ceiling-hung variant on two steel rods."
    )
    record = oc.export("kit_level_sign", [plate, hang], notes=notes)
    oc.preview("kit_level_sign", record["size_m"],
               shots=(("front", 28, 12), ("back", 208, 12)),
               middle=bl((0.45, 0.52, 0.0)))


if __name__ == "__main__":
    build()
