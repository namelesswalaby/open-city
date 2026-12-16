"""Rural Edge Kit: Roadside Rural Mailbox (`kit_mailbox_rural`, single arched-top steel mailbox
with red flag on a weathered timber post; <= 400 tris, turnable to any angle, front door facing +Z,
zero on ground at post base).

Run with:  python3 art/build.py kit_mailbox_rural
Writes mods/base/models/kit_mailbox_rural.glb and art/data/kit_mailbox_rural.json.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl


def build():
    oc.reset()
    post_mat = oc.mat("wood_post", "#6a5643", rough=0.94)
    box_mat = oc.mat("mailbox_steel", "#a2aab2", rough=0.38)
    door_mat = oc.mat("mailbox_front", "#7c848c", rough=0.45)
    flag_mat = oc.mat("flag_red", "#c42e26", rough=0.55)

    b = Build("kit_mailbox_rural")
    b.first = post_mat

    # Weathered 10x10 cm timber roadside post (-0.25..+1.06 m) + mounting board & knee brace
    b.box((0.0, 0.405, 0.0), (0.11, 1.31, 0.11), post_mat)
    b.box((0.0, 1.07, 0.04), (0.22, 0.045, 0.48), post_mat)
    b.beam((0.0, 0.72, 0.04), (0.0, 1.05, 0.22), 0.06, 0.06, post_mat)

    # Classic US rural arched-top galvanized steel mailbox (0.21 x 0.26 x 0.52 m, door facing +Z)
    b.box((0.0, 1.18, 0.04), (0.21, 0.18, 0.52), box_mat)
    b.box((0.0, 1.29, 0.04), (0.17, 0.06, 0.52), box_mat)
    b.box((0.0, 1.21, 0.31), (0.19, 0.22, 0.03), door_mat)
    # Red metal signal flag on East (+X) side of box (>= 3 cm thick)
    b.box((0.125, 1.21, 0.12), (0.032, 0.04, 0.18), flag_mat)
    b.box((0.125, 1.26, 0.05), (0.032, 0.08, 0.06), flag_mat)

    # Clean compact solid collider (`solid-colonly`)
    b.hit((0.0, 0.68, 0.04), (0.28, 1.38, 0.58))

    notes = (
        "Rural Edge Kit: Roadside Rural Mailbox (`kit_mailbox_rural`, 0.28 x 0.58 x 1.35 m, zero on "
        "ground at post base, door facing +Z, <= 400 tris). Weathered timber post (-0.25..+1.06 m) "
        "with diagonal brace supporting a galvanized arched-top steel rural mailbox and red flag. "
        "Solid collider: `solid-colonly`."
    )
    record = oc.export("kit_mailbox_rural", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("kit_mailbox_rural", record["size_m"], shots=(("front", 36, 18), ("back", 216, 18)), middle=bl((0.0, 0.72, 0.0)))


if __name__ == "__main__":
    build()
