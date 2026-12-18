"""Garage Fittings Kit (16/18, <= 120 tris, TWO PARTS: `kit_trench_drain` and `Round`):
Flush parking-deck trench drain grate & round floor drain (`kit_trench_drain`).

Part 1 (`kit_trench_drain`, origin (0, 0, 0)):
  - 4.00 m long x 0.30 m wide slotted cast-iron linear trench drain grate set flush with
    y = 0 (3.2 cm body sunk from y = -0.028 to +0.006 m so top sits flush without z-fighting).
Part 2 (`Round`, origin (0.0, 0.0, -0.75)):
  - 0.40 m diameter round cast-iron floor drain set flush at y = 0 with dark sump recess
    and central grate bar. Every solid piece >= 3.2 cm.

Run with:  python3 art/build.py kit_trench_drain
Writes mods/base/models/kit_trench_drain.glb and art/data/kit_trench_drain.json.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import bl

COLOURS = {
    "iron": "#50575e",       # heavy cast-iron grate frame & bars
    "sump_dark": "#1a1d20",  # dark recessed drainage channel / sump
}


def box(part, c, s, mat):
    part.box(bl(c), (s[0], s[2], s[1]), mat)


def build():
    oc.reset()
    m = {role: oc.mat(role, c, rough=0.55 if role == "iron" else 0.90) for role, c in COLOURS.items()}

    # --- Part 1: 4.00 x 0.30 m Flush Linear Trench Drain (`kit_trench_drain`, 60 tris) ---
    trench = oc.Part("kit_trench_drain", origin=bl((0.0, 0.0, 0.0)))
    # Dark recessed sump trough (y = -0.030 .. +0.002 m).
    box(trench, (0.0, -0.014, 0.0), (4.00, 0.032, 0.30), m["sump_dark"])
    # Cast-iron outer frame rails & twin inner grate ribs (y = -0.026 .. +0.006 m -> flush).
    for z in (-0.128, 0.128):
        box(trench, (0.0, -0.010, z), (4.00, 0.032, 0.044), m["iron"])
    for z in (-0.042, 0.042):
        box(trench, (0.0, -0.010, z), (4.00, 0.032, 0.034), m["iron"])

    # --- Part 2: 0.40 m Round Flush Floor Drain (`Round`, 60 tris) ---
    RZ = -0.75
    rd = oc.Part("Round", origin=bl((0.0, 0.0, RZ)))
    rd.disc(bl((0.0, -0.010, RZ)), 0.20, 0.032, m["iron"], axis="z", sides=8)
    rd.disc(bl((0.0, -0.008, RZ)), 0.145, 0.032, m["sump_dark"], axis="z", sides=6)
    box(rd, (0.0, -0.006, RZ), (0.31, 0.032, 0.040), m["iron"])

    notes = (
        "Garage Fittings Kit (16/18): Flush parking-deck floor drains (`kit_trench_drain`, two "
        "parts `kit_trench_drain` + `Round`, <= 120 tris). 4.00 x 0.30 m cast-iron linear slotted "
        "trench drain grate and 0.40 m diameter round floor drain, both set flush at y = 0."
    )
    record = oc.export("kit_trench_drain", [trench, rd], notes=notes)
    oc.preview("kit_trench_drain", record["size_m"],
               shots=(("front", 28, 42), ("back", 208, 42)),
               middle=bl((0.0, 0.0, -0.35)))


if __name__ == "__main__":
    build()
