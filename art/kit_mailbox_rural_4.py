"""Rural Edge / Trailer Court Kit: Four Rural Mailboxes on One Timber Rail (`kit_mailbox_rural_4`,
2.15 m wide plank rail on two timber posts holding four varied rural mailboxes with red flags —
one flag raised for outgoing mail; <= 400 tris, turnable to any angle, doors facing +Z).

Run with:  python3 art/build.py kit_mailbox_rural_4
Writes mods/base/models/kit_mailbox_rural_4.glb and art/data/kit_mailbox_rural_4.json.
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
    box_galv = oc.mat("mailbox_galv", "#a4acb4", rough=0.38)
    box_black = oc.mat("mailbox_black", "#2c3035", rough=0.55)
    box_green = oc.mat("mailbox_green", "#2e4d3b", rough=0.58)
    box_blue = oc.mat("mailbox_blue", "#465e73", rough=0.58)
    flag_mat = oc.mat("flag_red", "#c42e26", rough=0.55)

    b = Build("kit_mailbox_rural_4")
    b.first = post_mat

    # Two stout timber posts (-0.25..+1.06 m) carrying a 2.15 m horizontal timber plank rail
    for px in (-0.82, 0.82):
        b.box((px, 0.405, 0.0), (0.11, 1.31, 0.11), post_mat)
        b.beam((px, 0.70, 0.0), (px + (-0.22 if px > 0 else 0.22), 1.04, 0.0), 0.06, 0.06, post_mat)
    b.box((0.0, 1.07, 0.02), (2.15, 0.055, 0.36), post_mat)

    # Four rural mailboxes lined up along the rail (varied colours, mailbox #3 has its red flag UP!)
    boxes = [
        (-0.78, box_galv, False),
        (-0.26, box_black, False),
        (0.26, box_green, True),
        (0.78, box_blue, False),
    ]
    for mx, mat, flag_up in boxes:
        b.box((mx, 1.18, 0.04), (0.21, 0.18, 0.50), mat)
        b.box((mx, 1.29, 0.04), (0.17, 0.06, 0.50), mat)
        if flag_up:
            # Red flag raised upright! (>= 3 cm thick)
            b.box((mx + 0.12, 1.32, 0.18), (0.032, 0.18, 0.04), flag_mat)
            b.box((mx + 0.12, 1.39, 0.14), (0.032, 0.06, 0.08), flag_mat)
        else:
            b.box((mx + 0.12, 1.20, 0.11), (0.032, 0.04, 0.17), flag_mat)

    # Clean solid collider across the whole mailbox rack (`solid-colonly`)
    b.hit((0.0, 0.68, 0.04), (2.20, 1.40, 0.56))

    notes = (
        "Rural Edge / Trailer Court Kit: Four Rural Mailboxes on One Rail (`kit_mailbox_rural_4`, "
        "2.20 x 0.56 x 1.42 m, zero on ground at centre, doors facing +Z, <= 400 tris). Two timber "
        "posts (-0.25..+1.06 m) and a 2.15 m plank rail holding four varied rural mailboxes "
        "(galvanized, black, forest green, slate blue) with red signal flags (one raised). Solid "
        "collider: `solid-colonly`."
    )
    record = oc.export("kit_mailbox_rural_4", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("kit_mailbox_rural_4", record["size_m"], shots=(("front", 32, 18), ("back", 212, 18)), middle=bl((0.0, 0.72, 0.0)))


if __name__ == "__main__":
    build()
