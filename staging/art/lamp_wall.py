"""A wrought-iron wall-mounted carriage lantern (base:lamp_wall, named in districts/mill_town.json):
mounted on a scrolled iron bracket with a four-paned hexagonal/tapered glass lantern head and warm
glowing lamp core.

Run with: python art/build.py lamp_wall
Writes mods/base/models/lamp_wall.glb, art/data/lamp_wall.json and previews.

Zero is on the wall mounting plate's back face (y = 0 in Blender, z = 0 in game), reaching forward
(-Y in Blender, +Z in game) 0.58 m so the city's street-lamp hanger places its light cleanly under
the lantern hood.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc


def build():
    oc.reset()
    iron = oc.mat("metal", "#232629", rough=0.55)
    brass = oc.mat("brass", "#a68942", rough=0.35)
    lamp = oc.mat("lamp", "#fff1cc", rough=0.20)

    p = oc.Part("lamp_wall", (0, 0, 0))
    # Wall backplate (back at y = 0, facing -Y)
    p.box((0, -0.015, 0.0), (0.14, 0.03, 0.46), iron)
    p.box((0, -0.03, 0.18), (0.10, 0.02, 0.06), brass)
    p.box((0, -0.03, -0.18), (0.10, 0.02, 0.06), brass)

    # Main horizontal arm & diagonal scroll brace reaching out to y = -0.48
    p.beam((0, -0.02, 0.12), (0, -0.48, 0.12), 0.035, 0.035, iron)
    p.beam((0, -0.02, -0.14), (0, -0.36, 0.11), 0.028, 0.028, iron)
    p.beam((0, -0.16, -0.02), (0, -0.16, 0.11), 0.022, 0.022, iron)

    # Lantern finial mount, tiered copper/iron hood, glowing glass cage & bottom finial
    lx, ly = 0.0, -0.48
    p.box((lx, ly, 0.17), (0.06, 0.06, 0.08), brass)
    p.prism((lx, ly, 0.21, 0.30, 0.30), (lx, ly, 0.29, 0.10, 0.10), iron)
    p.box((lx, ly, 0.31), (0.05, 0.05, 0.05), brass)
    # Tapered glowing lantern body
    p.prism((lx, ly, -0.05, 0.16, 0.16), (lx, ly, 0.21, 0.24, 0.24), lamp)
    # Corner iron mullions framing the four panes
    for sx in (1, -1):
        for sy in (1, -1):
            p.beam((lx + sx * 0.08, ly + sy * 0.08, -0.05), (lx + sx * 0.12, ly + sy * 0.12, 0.21), 0.02, 0.02, iron)
    p.prism((lx, ly, -0.10, 0.06, 0.06), (lx, ly, -0.05, 0.16, 0.16), iron)

    record = oc.export("lamp_wall", [p], notes=(
        "Wrought-iron wall-bracket street lantern for mill_town and heritage streets: "
        "backplate at zero, lantern centred 0.48 m forward (+Z in game)."
    ))
    oc.preview("lamp_wall", record["size_m"], shots=(("front", 35, 14), ("back", 215, 14)), middle=(0, -0.24, 0.08))


build()
