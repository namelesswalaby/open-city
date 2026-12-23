"""Wooden industrial power-cable drum with wound armoured cable and trailing end (loose piece).

Single-part 1.44 m diameter wooden cable reel standing upright on Z = 0:
- Two thick twelve-sided timber flanges grounded at Z = 0, clamped by four steel tie-rod straps
  and central iron spindle bushings, with a painted hazard stencil board on one cheek.
- Wound layers of dark armoured power cable round the core, an asymmetric loose cut tail of cable
  draping down to the ground with exposed copper conductors, and a wooden wedge chock at Z = 0.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc


def build():
    oc.reset()
    m = {
        "wood": oc.mat("wood", "#9c7448", rough=0.86),
        "wood_dark": oc.mat("wood_dark", "#6d4e2f", rough=0.90),
        "cable": oc.mat("cable", "#232629", rough=0.72),
        "copper": oc.mat("copper", "#c4713b", rough=0.38),
        "metal": oc.mat("metal", "#4b5157", rough=0.58),
        "label": oc.mat("label", "#e5decb", rough=0.82),
        "mark": oc.mat("mark", "#b83a2b", rough=0.78),
    }

    p = oc.Part("park_cable_drum")

    # Centerline at z = 0.72 m; 12-sided flanges (r = 0.72) touch Z = 0.000 exactly at bottom vertex!
    R = 0.72
    CZ = 0.72
    # Two wooden cheek flanges along X (x = -0.41 and x = +0.41, each 0.09 m thick)
    for sx in (-0.41, 0.41):
        p.disc((sx, 0.0, CZ), R, 0.09, m["wood"], axis="x", sides=12)
        p.disc((sx + (0.04 if sx > 0 else -0.04), 0.0, CZ), 0.56, 0.025, m["wood_dark"], axis="x", sides=12)
        # Central iron spindle collar & dark axle hole
        p.disc((sx + (0.048 if sx > 0 else -0.048), 0.0, CZ), 0.17, 0.03, m["metal"], axis="x", sides=10)
        p.disc((sx + (0.058 if sx > 0 else -0.058), 0.0, CZ), 0.08, 0.02, m["cable"], axis="x", sides=8)
        # Three asymmetric radial steel clamping straps (not a symmetric 4-cross!)
        p.beam((sx + (0.05 if sx > 0 else -0.05), -0.50, CZ - 0.12),
               (sx + (0.05 if sx > 0 else -0.05), 0.52, CZ + 0.14), 0.07, 0.02, m["metal"])
        p.beam((sx + (0.05 if sx > 0 else -0.05), 0.10, CZ - 0.52),
               (sx + (0.05 if sx > 0 else -0.05), -0.14, CZ + 0.50), 0.07, 0.02, m["metal"])

    # Stencilled shipping plate & red voltage warning stripe on the +X outer cheek only (asymmetric!)
    p.box((0.462, -0.24, CZ + 0.22), (0.02, 0.34, 0.20), m["label"])
    p.box((0.468, -0.24, CZ + 0.27), (0.015, 0.28, 0.05), m["mark"])

    # Wound armoured black cable layers on drum core (stepped slightly so one side is partly paid out!)
    p.disc((-0.09, 0.0, CZ), 0.51, 0.56, m["cable"], axis="x", sides=12)
    p.disc((0.26, 0.0, CZ), 0.45, 0.22, m["cable"], axis="x", sides=12)

    # Asymmetric loose tail of thick armoured cable paying off the front (-Y) down to Z = 0.04
    p.beam((0.18, -0.43, CZ - 0.06), (0.22, -0.66, 0.34), 0.075, 0.075, m["cable"])
    p.beam((0.22, -0.66, 0.34), (0.12, -0.84, 0.05), 0.075, 0.075, m["cable"])
    p.beam((0.12, -0.84, 0.05), (-0.06, -0.90, 0.04), 0.045, 0.045, m["copper"])

    # One rough wooden wedge chock jammed under the front (-Y) tread at Z = 0.00
    p.prism((0.02, -0.36, 0.00, 0.88, 0.24), (0.02, -0.26, 0.13, 0.86, 0.05), m["wood_dark"])

    notes = (
        "Wooden industrial power-cable drum (1.44 m tall, 0.96 m wide, single loose piece "
        "grounded at Z = 0). Twelve-sided timber reel flanges with iron axle bushings, steel "
        "tie straps, shipping stencil plate on one cheek, stepped coils of black armoured cable "
        "with a loose cut copper-tipped tail trailing to the ground, and a timber wedge chock."
    )
    record = oc.export("park_cable_drum", [p], notes=notes)
    oc.preview("park_cable_drum", record["size_m"], shots=(("front", 42, 18), ("back", 222, 18)))


if __name__ == "__main__":
    build()
