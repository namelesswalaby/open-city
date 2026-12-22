"""Palletized moulded plastic coaster seat partially wrapped in transit polythene (loose piece).

Single-part ~1.12 x 0.98 x 1.20 m palletized ride seat module resting on Z = 0:
- Weathered wooden shipping pallet at Z = 0 carrying a twin moulded tangerine-orange fibreglass
  coaster bucket seat unit with dark seat pads, winged headrests, and black over-the-shoulder
  restraint harnesses.
- Half-shrouded in cloudy white transit polythene film cinched with blue polypropylene strapping
  tape, with one front corner of the plastic wrap torn open to expose the bright moulded seats.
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
        "wood": oc.mat("wood", "#8a6843", rough=0.88),
        "wood_dark": oc.mat("wood_dark", "#63482c", rough=0.90),
        "shell": oc.mat("shell", "#d66b24", rough=0.38),
        "pad": oc.mat("pad", "#272a2f", rough=0.78),
        "harness": oc.mat("harness", "#1b1d21", rough=0.65),
        "metal": oc.mat("metal", "#5a6066", rough=0.50),
        "wrap": oc.mat("wrap", "#dce2e4", rough=0.55),
        "strap": oc.mat("strap", "#2964a4", rough=0.52),
    }

    p = oc.Part("park_wrapped_seat")

    # --- 1. Wooden Shipping Pallet Grounded Strictly at Z = 0.00 ---
    for sx in (-0.46, 0.0, 0.46):
        p.box((sx, 0.0, 0.045), (0.10, 0.94, 0.09), m["wood_dark"])
    for py in (-0.40, -0.20, 0.01, 0.21, 0.40):
        p.box((0.0, py, 0.105), (1.10, 0.14, 0.03), m["wood"])

    # Steel under-seat mounting frame bolted to pallet (z = 0.12 .. 0.24)
    p.box((0.0, 0.02, 0.18), (0.92, 0.62, 0.12), m["metal"])

    # --- 2. Twin Moulded Fibreglass Coaster Bucket Seats (Facing -Y) ---
    # Left seat (-0.25) exposed through torn wrap; Right seat (+0.25) mostly shrouded in wrap!
    for sx in (-0.25, 0.25):
        # Tapered moulded bucket base & reclined high winged backrest
        p.prism((sx, -0.04, 0.24, 0.44, 0.54), (sx, -0.02, 0.40, 0.46, 0.58), m["shell"])
        p.prism((sx, 0.18, 0.38, 0.46, 0.18), (sx, 0.28, 1.08, 0.42, 0.15), m["shell"])
        # Moulded side bolster wings (inset 1.5 cm from backrest edges so zero coplanar overlap) & dark cushioned pad
        for wx in (-0.185, 0.185):
            p.prism((sx + wx, 0.01, 0.40, 0.055, 0.32), (sx + wx * 0.92, 0.19, 0.96, 0.055, 0.20), m["shell"])
        p.prism((sx, -0.06, 0.40, 0.32, 0.42), (sx, -0.06, 0.44, 0.29, 0.38), m["pad"])
        p.prism((sx, 0.13, 0.44, 0.30, 0.08), (sx, 0.20, 0.92, 0.26, 0.07), m["pad"])
        # Over-the-shoulder padded U-bar restraint harness
        for hx in (-0.11, 0.11):
            p.beam((sx + hx, 0.18, 0.98), (sx + hx, -0.10, 0.64), 0.065, 0.07, m["harness"])
        p.box((sx, -0.11, 0.60), (0.28, 0.08, 0.08), m["harness"])

    # --- 3. Asymmetric Torn Polythene Transit Shroud & Blue Strapping Tape ---
    # Back, top-right, and right (+X) seat covered in faceted cloudy polythene wrap;
    # front-left (-X/-Y) seat exposed with a loose diagonal flap of torn wrap hanging down!
    p.prism((0.04, 0.26, 0.22, 1.02, 0.24), (0.04, 0.30, 1.13, 0.96, 0.20), m["wrap"])
    p.prism((0.25, 0.03, 0.22, 0.52, 0.68), (0.25, 0.09, 1.14, 0.48, 0.60), m["wrap"])
    # Crinkled wrap skirt around lower base & loose peeled-back flap on front-centre
    p.box((-0.02, -0.02, 0.24), (1.02, 0.72, 0.15), m["wrap"])
    p.beam((0.02, -0.28, 0.88), (-0.16, -0.37, 0.36), 0.22, 0.04, m["wrap"])
    p.beam((-0.46, 0.17, 1.08), (-0.02, 0.27, 1.14), 0.22, 0.05, m["wrap"])

    # Proud blue polypropylene shipping straps cinching outside the wrapped right half & base to the pallet
    p.box((0.26, 0.08, 1.15), (0.055, 0.66, 0.025), m["strap"])
    p.beam((0.26, -0.24, 1.145), (0.26, -0.38, 0.10), 0.055, 0.025, m["strap"])
    p.beam((0.26, 0.41, 1.145), (0.26, 0.40, 0.10), 0.055, 0.025, m["strap"])
    p.box((0.01, 0.02, 0.30), (1.05, 0.79, 0.045), m["strap"])

    notes = (
        "Palletized twin moulded tangerine plastic coaster seat unit partially wrapped in "
        "cloudy transit polythene (1.10 x 0.94 x 1.16 m, single loose piece grounded on a "
        "wooden shipping pallet at Z = 0). Right half shrouded in white polythene cinched by "
        "blue strapping tape; front-left wrap torn open exposing the tangerine bucket shell, "
        "dark seat pad, and black over-the-shoulder harness."
    )
    record = oc.export("park_wrapped_seat", [p], notes=notes)
    oc.preview("park_wrapped_seat", [1.75, 1.75, record["size_m"][2]], shots=(("front", 34, 20), ("back", 214, 20)))


if __name__ == "__main__":
    build()
