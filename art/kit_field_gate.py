"""Oxgate Edge Kit: 4.9 m galvanised tube field gate with chain, padlock, and gravel apron.

Run with:  python3 art/build.py kit_field_gate
Writes mods/base/models/kit_field_gate.glb and art/data/kit_field_gate.json.

Built for farm field entrances along Oxgate's edge (PACK.md, 16 December late afternoon, item 4):
  * Two heavy grounded timber gateposts (x = +-2.56 m, 0.22 x 1.65 x 0.22 m) with a 4.90 m clear
    opening between their inner faces (-2.45..+2.45 m).
  * Separate named part `gate` with its pivot AT THE HINGE POST (-2.45, 0.80, 0.0) in game axes
    so the game can swing the gate open around its hinge, carrying its child `gate-colonly` collider
    (matching `oxgate_works_gate`'s `boom` + `boom-colonly` pattern).
  * Five-bar galvanised steel tube gate swung shut, diagonal brace, hinge pins, wrapped dark-iron
    chain loop and brass padlock at the east latch post, and a 5.60 x 2.80 m gravel entrance patch
    extending in front (+Z) toward the road.
  * Colliders: `solid-colonly` on the two timber posts, `gate-colonly` on the gate leaf.
  * Origin on ground at middle, +Z to road, <= 400 triangles, nothing thinner than 3 cm.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "timber_post": "#5e4632",
    "timber_cap": "#473424",
    "galv_steel": "#9ca3a8",
    "iron_dark": "#2d3136",
    "brass": "#c9a03c",
    "gravel": "#989386",
    "gravel_edge": "#7d796e",
}


def build():
    oc.reset()
    m = {k: oc.mat(k, v, rough=0.42 if k in ("galv_steel", "brass") else 0.88)
         for k, v in COLOURS.items()}
    b = Build("kit_field_gate")

    # 1. Two grounded timber gateposts (x = +-2.56 m; inner faces at +-2.45 m -> exact 4.90 m gate span)
    for px in (-2.56, 2.56):
        b.box((px, 0.825, 0.0), (0.22, 1.65, 0.22), m["timber_post"], solid=True)
        b.box((px, 1.67, 0.0), (0.24, 0.04, 0.24), m["timber_cap"])

    # Two steel hinge eyes bolted to the west hinge post (-2.56)
    for hy in (0.36, 1.24):
        b.box((-2.44, hy, 0.0), (0.12, 0.06, 0.08), m["iron_dark"])

    # 2. Gravel entrance patch in front of the gate (+Z toward road, non-colliding ground apron)
    b.box((0.0, 0.02, 1.45), (5.60, 0.04, 2.70), m["gravel"])
    b.box((0.0, 0.018, 0.05), (5.10, 0.036, 0.60), m["gravel_edge"])

    # 3. Separate named part `gate` pivoted AT THE HINGE POST (-2.45, 0.80, 0.0) + child `gate-colonly`
    gate_origin = bl((-2.45, 0.80, 0.0))
    gate = oc.Part("gate", origin=gate_origin, parent=b.seen)
    gate_col = oc.Part("gate-colonly", origin=gate_origin, parent=gate)

    def gbox(center, size, mat):
        gate.box(bl(center), (size[0], size[2], size[1]), mat)

    # Five horizontal galvanised tubes spanning x = -2.45 .. +2.45 (exact 4.90 m)
    for ry in (0.24, 0.52, 0.80, 1.08, 1.38):
        gbox((0.0, ry, 0.0), (4.90, 0.048, 0.048), m["galv_steel"])
    # End stiles and two vertical braces
    for vx in (-2.425, -0.82, 0.82, 2.425):
        gbox((vx, 0.81, 0.0), (0.05, 1.18, 0.05), m["galv_steel"])
    # Diagonal stiffening tube from lower hinge corner (-2.40, 0.26) to upper middle (+0.80, 1.36)
    gate.beam(bl((-2.40, 0.26, 0.0)), bl((0.80, 1.36, 0.0)), 0.045, 0.045, m["galv_steel"])

    # Chain wrapped around east latch stile (+2.425) and latch post (+2.56), plus brass padlock
    gbox((2.49, 0.94, 0.0), (0.34, 0.045, 0.28), m["iron_dark"])
    gbox((2.49, 0.86, 0.14), (0.045, 0.12, 0.045), m["iron_dark"])
    # Brass padlock body hanging cleanly on front (+Z) side of chain
    gbox((2.49, 0.77, 0.14), (0.08, 0.10, 0.05), m["brass"])

    # Solid gate collider attached to `gate` so it rotates when the game swings the gate open
    gate_col.box(bl((0.0, 0.81, 0.0)), (4.90, 0.12, 1.20), b.first)

    notes = (
        "Oxgate edge field entrance gate (`kit_field_gate`): 4.90 m five-bar galvanised tube gate "
        "swung shut between two grounded 0.22 x 1.65 m timber posts (x = +-2.56 m), chain and brass "
        "padlock at the east latch post, and a 5.60 x 2.70 m gravel entrance apron toward +Z. "
        "Separate named part `gate` pivoted at hinge post (-2.45, 0.80, 0.0) with child `gate-colonly`; "
        "`solid-colonly` covers the two timber posts."
    )
    record = oc.export("kit_field_gate", [b.seen, b.solid, gate, gate_col], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    gate_col.obj.hide_render = True
    gate_col.obj.hide_viewport = True
    oc.preview("kit_field_gate", record["size_m"])
    return record


if __name__ == "__main__":
    build()
