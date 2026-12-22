"""Short flanged steel coaster header tube with square baseplate and branch stub (loose piece).

Single-part 2.34 m structural steel connector pipe lying horizontal on Z = 0:
- Yellow-ochre shop-primed steel barrel with a heavy square four-gusset anchor baseplate at the
  front (-Y) end and a twelve-sided round bolting flange at the back (+Y) end, both grounded at Z = 0.
- Asymmetric angled Y-branch collar stub welded off-centre with raw steel flange and rust patch.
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
        "paint": oc.mat("paint", "#c48f2c", rough=0.64),
        "rust": oc.mat("rust", "#7d422b", rough=0.86),
        "steel": oc.mat("steel", "#6f767c", rough=0.50),
        "label": oc.mat("label", "#e5e0d2", rough=0.82),
        "dark": oc.mat("dark", "#191b1e", rough=0.92),
    }

    p = oc.Part("park_steel_tube_short")

    # Centerline at z = 0.29 m so the 0.58 m square anchor plate and r = 0.29 round flange rest at Z = 0.00!
    CZ = 0.29
    p.disc((0.0, -0.02, CZ), 0.20, 2.18, m["paint"], axis="y", sides=12)
    # Weathered rust collar ring off-centre towards +Y
    p.disc((0.0, 0.42, CZ), 0.205, 0.26, m["rust"], axis="y", sides=12)

    # Front (-Y = -1.13): heavy square anchor baseplate (0.58 x 0.58 m, bottom strictly at Z = 0.00)
    p.box((0.0, -1.13, CZ), (0.58, 0.08, 0.58), m["steel"])
    p.disc((0.0, -1.155, CZ), 0.16, 0.04, m["dark"], axis="y", sides=10)
    # Four triangular/tapered gusset ribs bracing barrel to square baseplate
    p.prism((0.0, -0.96, CZ + 0.22, 0.05, 0.26), (0.0, -1.09, CZ + 0.27, 0.05, 0.02), m["paint"])
    p.prism((0.0, -0.96, CZ - 0.22, 0.05, 0.26), (0.0, -1.09, CZ - 0.27, 0.05, 0.02), m["paint"])
    p.box((-0.23, -1.00, CZ), (0.10, 0.20, 0.05), m["paint"])
    p.box((0.23, -1.00, CZ), (0.10, 0.20, 0.05), m["paint"])

    # Back (+Y = +1.11): 12-sided round bolting flange (r = 0.29 -> bottom strictly at Z = 0.00)
    p.disc((0.0, 1.11, CZ), 0.29, 0.07, m["steel"], axis="y", sides=12)
    p.disc((0.0, 1.135, CZ), 0.16, 0.04, m["dark"], axis="y", sides=10)

    # Off-centre angled Y-branch stub welded at y = -0.22 reaching up and to -X
    p.beam((0.0, -0.22, CZ + 0.06), (-0.32, -0.04, CZ + 0.42), 0.24, 0.24, m["paint"])
    p.beam((-0.29, -0.06, CZ + 0.39), (-0.37, -0.01, CZ + 0.47), 0.34, 0.34, m["steel"])
    p.beam((-0.34, -0.03, CZ + 0.44), (-0.38, -0.01, CZ + 0.48), 0.20, 0.20, m["dark"])
    # Shipping chalk/tag plate on +X side
    p.box((0.185, -0.52, CZ + 0.06), (0.04, 0.28, 0.12), m["label"])

    notes = (
        "Short flanged steel coaster header tube with angled branch stub (2.34 m long, "
        "single loose piece grounded at Z = 0). Yellow-ochre shop-primed pipe barrel with "
        "heavy square anchor baseplate at front, twelve-sided round bolting flange at back, "
        "rust seam band, shipping tag, and welded diagonal branch collar."
    )
    record = oc.export("park_steel_tube_short", [p], notes=notes)
    oc.preview("park_steel_tube_short", record["size_m"], shots=(("front", 36, 18), ("back", 216, 18)))


if __name__ == "__main__":
    build()
