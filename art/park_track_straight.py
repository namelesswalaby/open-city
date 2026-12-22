"""Straight length of prefabricated steel roller-coaster track (loose theme park piece).

Single-part 4.40 m triangular-spine steel coaster track section resting on Z = 0:
- Crimson-orange painted thick tubular bottom backbone spine with bolted end flanges, two bare-top
  tubular running rails spaced 0.96 m apart, six V-shaped cross-tie ribs, and diagonal web struts.
- Asymmetric details: an off-centre proximity sensor bracket plate bolted along one rail tie, an
  anti-rollback fin tab along part of the spine, and two uneven timber shipping skids at Z = 0.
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
        "paint": oc.mat("paint", "#c93b2b", rough=0.52),
        "steel": oc.mat("steel", "#a9b0b6", rough=0.38),
        "metal": oc.mat("metal", "#4c5258", rough=0.60),
        "wood": oc.mat("wood", "#7f5d3b", rough=0.88),
        "label": oc.mat("label", "#e5dfd0", rough=0.80),
    }

    p = oc.Part("park_track_straight")

    # Two uneven weathered timber shipping skids resting flat on Z = 0.00
    p.box((0.02, -1.42, 0.055), (1.14, 0.20, 0.11), m["wood"])
    p.box((-0.03, 1.28, 0.055), (1.10, 0.18, 0.11), m["wood"])

    # Thick bottom backbone spine tube (y = -2.14 .. +2.14, z = 0.26, r = 0.15) + bolted end flanges
    SPINE_Z = 0.26
    p.disc((0.0, 0.0, SPINE_Z), 0.15, 4.28, m["paint"], axis="y", sides=8)
    for ey in (-2.16, 2.16):
        p.disc((0.0, ey, SPINE_Z), 0.22, 0.06, m["metal"], axis="y", sides=8)

    # Two upper tubular running rails at x = +/-0.48, z = 0.72 (painted underside + bare steel rail crown)
    RAIL_Z = 0.72
    for rx in (-0.48, 0.48):
        p.disc((rx, 0.0, RAIL_Z), 0.068, 4.36, m["paint"], axis="y", sides=8)
        p.box((rx, 0.0, RAIL_Z + 0.055), (0.08, 4.36, 0.035), m["steel"])
        # Splice pin lugs at both ends of each running rail
        for ey in (-2.20, 2.20):
            p.box((rx, ey, RAIL_Z - 0.02), (0.11, 0.08, 0.13), m["metal"])

    # Six V-shaped cross-tie ribs joining backbone spine to the two running rails
    tie_ys = (-1.85, -1.11, -0.37, 0.37, 1.11, 1.85)
    for ty in tie_ys:
        for rx in (-0.48, 0.48):
            p.beam((0.0, ty, SPINE_Z + 0.05), (rx, ty, RAIL_Z - 0.03), 0.09, 0.08, m["paint"])
        p.box((0.0, ty, RAIL_Z - 0.11), (0.86, 0.07, 0.06), m["paint"])

    # Diagonal zig-zag steel web struts between cross-ties along the triangular truss
    for i in range(len(tie_ys) - 1):
        y0, y1 = tie_ys[i], tie_ys[i + 1]
        sgn = 1 if i % 2 == 0 else -1
        p.beam((0.0, y0 + 0.05, SPINE_Z + 0.08), (sgn * 0.44, y1 - 0.05, RAIL_Z - 0.06), 0.055, 0.055, m["paint"])

    # Asymmetric coaster hardware: proximity-sensor mounting plate on +X tie & partial spine fin
    p.box((0.30, 0.37, RAIL_Z - 0.03), (0.22, 0.28, 0.04), m["metal"])
    p.box((0.09, -0.74, RAIL_Z - 0.05), (0.03, 1.38, 0.13), m["steel"])
    p.box((-0.145, 0.72, SPINE_Z + 0.03), (0.03, 0.32, 0.11), m["label"])

    notes = (
        "Straight 4.44 m length of prefabricated tubular-steel roller-coaster track (1.14 m wide, "
        "0.81 m tall, single loose piece grounded on two uneven timber skids at Z = 0). "
        "Crimson-orange triangular truss with thick bottom backbone spine, bolted end flanges, "
        "six V-ribs, diagonal web struts, bare-steel-topped running rails, proximity sensor "
        "plate, and off-centre brake fin."
    )
    record = oc.export("park_track_straight", [p], notes=notes)
    oc.preview("park_track_straight", record["size_m"], shots=(("front", 38, 22), ("back", 218, 22)))


if __name__ == "__main__":
    build()
