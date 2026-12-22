"""Long flanged steel roller-coaster support column tube (loose theme park piece).

Single-part 5.20 m structural steel pipe lying horizontal on Z = 0:
- Faded teal-blue coaster paint over a twelve-sided steel pipe barrel with twelve-sided bolted
  end flanges grounded at Z = 0 and recessed dark pipe bores.
- Asymmetric fabrication details: an off-centre red-oxide primer weld band, an angled lateral
  brace gusset lug welded on one side, a stencilled white shipping tag patch, and one weathered
  wooden dunnage chock wedged under the barrel.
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
        "paint": oc.mat("paint", "#2e6f7e", rough=0.58),
        "primer": oc.mat("primer", "#8a3e2e", rough=0.78),
        "steel": oc.mat("steel", "#6e757b", rough=0.50),
        "label": oc.mat("label", "#e3ded0", rough=0.82),
        "wood": oc.mat("wood", "#7d5c3b", rough=0.88),
        "dark": oc.mat("dark", "#191b1e", rough=0.92),
    }

    p = oc.Part("park_steel_tube_long")

    # Centerline at z = 0.28 m so the 12-sided r = 0.28 end flanges rest strictly at Z = 0.00!
    CZ = 0.28
    # Three barrel segments along Y (-2.52 .. +2.52) with an off-centre red-oxide primer weld band
    p.disc((0.0, -1.05, CZ), 0.19, 2.94, m["paint"], axis="y", sides=12)
    p.disc((0.0, 0.56, CZ), 0.194, 0.30, m["primer"], axis="y", sides=12)
    p.disc((0.0, 1.61, CZ), 0.19, 1.82, m["paint"], axis="y", sides=12)

    # Bolted 12-sided end flanges at y = -2.56 and y = +2.56 (radius 0.28 -> bottom exactly Z = 0.00)
    for ey, sgn in ((-2.56, -1), (2.56, 1)):
        p.disc((0.0, ey, CZ), 0.28, 0.07, m["steel"], axis="y", sides=12)
        p.disc((0.0, ey + sgn * 0.025, CZ), 0.15, 0.04, m["dark"], axis="y", sides=10)
        # Four flange stiffening gussets (asymmetric orientation between ends)
        if sgn < 0:
            p.box((0.0, ey + 0.11, CZ + 0.21), (0.04, 0.16, 0.09), m["steel"])
            p.box((0.21, ey + 0.11, CZ), (0.09, 0.16, 0.04), m["steel"])
        else:
            p.box((-0.21, ey - 0.11, CZ), (0.09, 0.16, 0.04), m["steel"])
            p.box((0.0, ey - 0.11, CZ + 0.21), (0.04, 0.16, 0.09), m["steel"])

    # Asymmetric welded lateral cross-brace lug & pin ear at y = +0.56 pointing up-left (+X/+Z)
    p.beam((0.12, 0.56, CZ + 0.10), (0.34, 0.56, CZ + 0.28), 0.16, 0.05, m["primer"])
    p.beam((0.10, 0.48, CZ + 0.12), (0.32, 0.48, CZ + 0.26), 0.04, 0.14, m["primer"])
    p.box((0.33, 0.52, CZ + 0.27), (0.06, 0.18, 0.12), m["steel"])

    # Off-centre white stencilled shipping label patch at y = -0.92 and one wooden chock under y = -1.35
    p.box((-0.175, -0.92, CZ + 0.07), (0.04, 0.36, 0.14), m["label"])
    p.box((0.02, -1.35, 0.045), (0.48, 0.18, 0.09), m["wood"])

    notes = (
        "Long flanged steel roller-coaster column tube (5.19 m long, 0.56 m flange height, "
        "single loose piece grounded at Z = 0). Faded teal-blue steel barrel with red-oxide "
        "primer weld collar, welded lateral brace gusset lug, shipping label patch, bolted "
        "twelve-sided end flanges with dark pipe bores, and one wooden dunnage chock."
    )
    record = oc.export("park_steel_tube_long", [p], notes=notes)
    oc.preview("park_steel_tube_long", record["size_m"], shots=(("front", 38, 18), ("back", 218, 18)))


if __name__ == "__main__":
    build()
