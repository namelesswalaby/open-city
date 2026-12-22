"""Weathered timber scaffold plank with galvanized end-bands and mortar splash (loose piece).

Single-part 3.84 m heavy site scaffold board resting on three underside cleats at Z = 0:
- Three slightly bowed rough-sawn plank sections with galvanized steel end-straps nailed around
  both ends and one chipped corner at the back end.
- Asymmetric site wear: dried grey cement splatter patches on the top face and a faded blue
  contractor ownership stripe painted near the front end.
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
        "wood": oc.mat("wood", "#9b784e", rough=0.87),
        "wood_dark": oc.mat("wood_dark", "#6e5233", rough=0.90),
        "steel": oc.mat("steel", "#8e969d", rough=0.48),
        "mortar": oc.mat("mortar", "#9e9d95", rough=0.92),
        "paint": oc.mat("paint", "#2d608c", rough=0.76),
    }

    p = oc.Part("park_scaffold_plank")

    # Three unevenly spaced underside batten cleats resting strictly at Z = 0.00 (z = 0.00 .. 0.04)
    for cy in (-1.42, -0.08, 1.36):
        p.box((0.0, cy, 0.02), (0.28, 0.12, 0.04), m["wood_dark"])

    # Heavy scaffold board (0.28 m wide x 0.075 m thick, z = 0.04 .. 0.115) in three slightly bowed lofts
    p.loft((-1.88, 0.04, 0.115, 0.14), (-0.55, 0.042, 0.118, 0.142), m["wood"], cx=0.0)
    p.loft((-0.55, 0.042, 0.118, 0.142), (0.75, 0.043, 0.119, 0.141), m["wood"], cx=0.008)
    # Slight taper/chip towards +Y end
    p.loft((0.75, 0.043, 0.119, 0.141), (1.88, 0.04, 0.114, 0.132), m["wood"],
           faces={"right": m["wood_dark"]}, cx=0.005)

    # Galvanized steel anti-split hoop bands wrapping both ends (-1.89 and +1.89)
    p.box((0.0, -1.89, 0.078), (0.288, 0.08, 0.082), m["steel"])
    p.box((0.005, 1.89, 0.077), (0.272, 0.08, 0.080), m["steel"])

    # Faded blue contractor ownership stripe near front (-Y) end only (asymmetric!)
    p.box((0.0, -1.58, 0.080), (0.284, 0.16, 0.078), m["paint"])

    # Two irregular dried grey mortar/cement splash crusts on the upper plank face
    p.prism((-0.03, -0.32, 0.116, 0.19, 0.44), (-0.02, -0.30, 0.128, 0.13, 0.32), m["mortar"])
    p.prism((0.05, 0.64, 0.117, 0.14, 0.26), (0.04, 0.65, 0.126, 0.09, 0.18), m["mortar"])

    notes = (
        "Weathered 3.86 m site scaffold plank (0.29 m wide, 0.13 m high on three uneven "
        "underside cleats grounded at Z = 0). Three slightly bowed timber sections with "
        "galvanized steel end-bands, blue contractor stripe at one end, and dried grey mortar "
        "splashes across the top."
    )
    record = oc.export("park_scaffold_plank", [p], notes=notes)
    oc.preview("park_scaffold_plank", record["size_m"], shots=(("front", 38, 22), ("back", 218, 22)))


if __name__ == "__main__":
    build()
