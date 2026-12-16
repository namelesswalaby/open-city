"""Rural Edge Kit: 4 m Tubular Steel Farm Field Gate (`kit_field_gate`, 4.00 m gate span between
two stout timber gateposts, 4.40 m overall width, 1.44 m post height). Classic Midwest painted
5-bar welded tubular steel farm gate with vertical stiffeners, diagonal brace, galvanized hinge
pins, and chain latch. Length along X; zero on ground at middle. Solid collider: `solid-colonly`.

Run with:  python3 art/build.py kit_field_gate
Writes mods/base/models/kit_field_gate.glb and art/data/kit_field_gate.json.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build, bl

SPAN = 4.00
POST_H = 1.44


def build():
    oc.reset()
    timber = oc.mat("wood_post", "#6c5743", rough=0.94)
    gate_red = oc.mat("gate_steel", "#a83429", rough=0.52)
    galv = oc.mat("steel_galv", "#9ea6ae", rough=0.36)
    b = Build("kit_field_gate")
    b.first = gate_red

    half = SPAN / 2.0  # 2.00 m
    # Two stout treated timber gateposts at x = -2.11 and +2.11 (footings to -0.25 m)
    for sx in (-1, 1):
        px = sx * (half + 0.11)
        b.box((px, (POST_H - 0.25) / 2.0, 0.0), (0.18, POST_H + 0.25, 0.18), timber, solid=True)

    # Welded 5-bar tubular steel gate leaf spanning x = -1.94..+1.94, y = 0.18..1.38 m
    gx0, gx1 = -half + 0.06, half - 0.06
    gw = gx1 - gx0  # 3.88 m
    # 5 horizontal steel tubes
    for hy in (0.18, 0.48, 0.78, 1.08, 1.38):
        b.box((0.0, hy, 0.0), (gw, 0.048, 0.048), gate_red)
    # End uprights + 2 intermediate vertical braces
    for vx in (gx0 + 0.024, -0.66, 0.66, gx1 - 0.024):
        b.box((vx, 0.78, 0.0), (0.048, 1.24, 0.048), gate_red)
    # Diagonal anti-sag tubular steel brace from lower hinge corner to upper latch rail
    b.beam((gx0 + 0.04, 0.20, 0.0), (0.66, 1.36, 0.0), 0.042, 0.042, gate_red)

    # Galvanized hinge bolts on West post (-X) and latch chain loop on East post (+X)
    for hy in (0.34, 1.22):
        b.box((-half, hy, 0.0), (0.18, 0.04, 0.04), galv)
    b.box((half, 0.92, 0.0), (0.16, 0.06, 0.06), galv)

    # Invisible solid collider across the closed gate leaf
    b.hit((0.0, 0.78, 0.0), (SPAN, 1.36, 0.12))

    notes = (
        "Rural Edge Kit: 4 m Tubular Steel Field Gate (`kit_field_gate`, 4.00 m clear span, 4.40 m "
        "overall across timber gateposts, 1.44 m post height, zero on ground at middle). Two stout "
        "treated timber gateposts (footings to -0.25 m) holding a classic Midwest red 5-bar welded "
        "tubular steel farm gate with diagonal brace, hinges, and latch. Solid collider: `solid-colonly`."
    )
    record = oc.export("kit_field_gate", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("kit_field_gate", record["size_m"], shots=(("front", 28, 16), ("back", 208, 16)), middle=bl((0.0, 0.72, 0.0)))


if __name__ == "__main__":
    build()
