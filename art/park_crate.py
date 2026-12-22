"""Heavy slatted ride-machinery shipping crate on forklift skids (loose theme park piece).

Single-part 1.66 x 1.08 x 1.16 m timber machinery crate grounded on three uneven skids at Z = 0:
- Weathered pine board sheathing framed with thicker corner battens, single asymmetric diagonal
  timber braces, galvanized steel corner gussets, and two steel packing bands.
- Human wear: one top lid plank and one upper front batten pried slightly askew revealing a dark
  interior sliver, plus a crooked shipping manifest board and an orange customs tag.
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
        "wood": oc.mat("wood", "#9e794d", rough=0.86),
        "wood_light": oc.mat("wood_light", "#b89262", rough=0.84),
        "wood_dark": oc.mat("wood_dark", "#6f5132", rough=0.90),
        "metal": oc.mat("metal", "#454b50", rough=0.58),
        "label": oc.mat("label", "#e6dfd0", rough=0.82),
        "mark": oc.mat("mark", "#cc5a2b", rough=0.78),
        "dark": oc.mat("dark", "#181a1c", rough=0.94),
    }

    p = oc.Part("park_crate")

    # Three forklift timber skid runners grounded at Z = 0.00 (z = 0.00 .. 0.09, asymmetrically spaced!)
    for sx in (-0.64, -0.04, 0.62):
        p.box((sx, 0.0, 0.045), (0.14, 1.06, 0.09), m["wood_dark"])

    # Main crate box (x = -0.78..+0.78, y = -0.49..+0.49, z = 0.09..1.05) with dark top recess under pried plank
    p.box((0.0, 0.0, 0.56), (1.56, 0.98, 0.94), m["wood"],
          faces={"top": m["dark"]})

    # Top lid planks: four flush planks + one front-right plank pried slightly askew exposing dark gap!
    for py, mat in ((-0.36, m["wood_light"]), (-0.14, m["wood"]), (0.08, m["wood_light"]), (0.34, m["wood"])):
        if py < -0.30:
            # Pried-up front board skewed slightly forward & lifted 2.5 cm at +X end!
            p.beam((-0.80, -0.38, 1.05), (0.81, -0.42, 1.08), 0.21, 0.04, m["wood_light"])
        else:
            p.box((0.0, py, 1.05), (1.60, 0.21, 0.04), mat)

    # Outer frame battens around front (-Y), back (+Y), left (-X), right (+X)
    for sy in (-0.505, 0.505):
        for fx in (-0.73, 0.73):
            p.box((fx, sy, 0.56), (0.12, 0.035, 0.94), m["wood_light"])
        for fz in (0.16, 0.96):
            p.box((0.0, sy, fz), (1.34, 0.035, 0.11), m["wood_light"])
    for sx in (-0.795, 0.795):
        for fy in (-0.43, 0.43):
            p.box((sx, fy, 0.56), (0.035, 0.12, 0.94), m["wood_light"])
        for fz in (0.16, 0.96):
            p.box((sx, 0.0, fz), (0.035, 0.74, 0.11), m["wood_light"])

    # Asymmetric diagonal timber braces (single diagonal on front, opposite + vertical post on back!)
    p.beam((-0.66, -0.508, 0.21), (0.66, -0.508, 0.91), 0.10, 0.035, m["wood_dark"])
    p.beam((-0.66, 0.508, 0.91), (0.12, 0.508, 0.21), 0.10, 0.035, m["wood_dark"])
    p.box((0.18, 0.508, 0.56), (0.11, 0.035, 0.78), m["wood_light"])
    p.beam((-0.798, -0.37, 0.22), (-0.798, 0.37, 0.90), 0.035, 0.09, m["wood_dark"])
    p.beam((0.798, -0.37, 0.90), (0.798, 0.37, 0.22), 0.035, 0.09, m["wood_dark"])

    # Two dark steel packing bands cinching the crate asymmetrically + corner iron brackets
    for bx in (-0.44, 0.38):
        p.box((bx, 0.0, 0.56), (0.035, 1.05, 0.97), m["metal"])
    for cx in (-0.76, 0.76):
        for cy in (-0.48, 0.48):
            p.box((cx, cy, 1.01), (0.11, 0.11, 0.09), m["metal"])

    # Crooked shipping manifest stencil card & bright orange customs tag on front (-Y)
    p.beam((-0.52, -0.526, 0.73), (-0.12, -0.526, 0.70), 0.02, 0.22, m["label"])
    p.box((0.52, -0.526, 0.78), (0.15, 0.02, 0.11), m["mark"])

    notes = (
        "Heavy slatted ride-machinery shipping crate (1.63 x 1.06 x 1.10 m, single loose piece "
        "grounded on three uneven forklift skids at Z = 0). Pine board crate with outer battens, "
        "asymmetric single diagonal braces, steel banding straps, corner iron brackets, manifest "
        "card, orange customs tag, and one pried top plank showing a dark gap inside."
    )
    record = oc.export("park_crate", [p], notes=notes)
    oc.preview("park_crate", [2.15, 2.15, record["size_m"][2]], shots=(("front", 36, 20), ("back", 216, 20)))


if __name__ == "__main__":
    build()
