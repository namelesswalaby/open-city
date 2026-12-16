"""Oxgate Edge Kit: town-limit welcome sign with service-club plaques & championship board.

Run with:  python3 art/build.py kit_town_limit_sign
Writes mods/base/models/kit_town_limit_sign.glb and art/data/kit_town_limit_sign.json.

Built for the four road approaches into Oxgate (PACK.md, 16 December late afternoon, item 1):
  * Two grounded steel channel posts (x = +-1.00 m, y = 0.00..3.10 m) with flanged base shoes.
  * Upper municipal welcome board (2.40 x 1.05 m) carrying a blank green `sign_panel` face
    for the builder to paint the town name and population.
  * Welded mid-frame holding four blank round civic-club plaques (original plain discs in four
    distinct colours, no real organisation's emblem) across x = -0.84, -0.28, +0.28, +0.84 m.
  * Lower blank high-school championship board (1.96 x 0.36 m, cream panel on dark-green border)
    bolted between the posts beneath the club plaques.
  * One seen part (`kit_town_limit_sign`), collider (`solid-colonly`) on the two steel posts only.
  * Origin on ground at middle, +Z facing the road, <= 400 triangles, nothing thinner than 3 cm.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "steel": "#484e54",
    "concrete": "#9c988e",
    "white": "#ebe8de",
    "sign_panel": "#296342",       # blank municipal green panel (builder writes town name)
    "club_navy": "#2b466b",
    "club_burgundy": "#7d302c",
    "club_ochre": "#c49432",
    "club_teal": "#2d6b66",
    "champ_trim": "#234a34",
    "champ_board": "#efeae0",
}


def build():
    oc.reset()
    m = {k: oc.mat(k, v, rough=0.55 if k == "steel" else 0.78) for k, v in COLOURS.items()}
    b = Build("kit_town_limit_sign")

    # 1. Two steel posts (y = 0.00..3.10 m) — COLLIDER ON POSTS ONLY
    for px in (-1.00, 1.00):
        b.box((px, 1.55, 0.0), (0.10, 3.10, 0.10), m["steel"], solid=True)
        # Grounded concrete collar shoe at foot (non-colliding trim, grounded flush at y = 0)
        b.box((px, 0.06, 0.0), (0.20, 0.12, 0.20), m["concrete"])

    # 2. Upper municipal welcome sign (2.40 x 1.05 m, y = 1.98..3.03 m)
    # White steel frame backing seated cleanly on front of posts (z = +0.05..+0.09)
    b.box((0.0, 2.505, 0.07), (2.44, 1.08, 0.04), m["white"])
    # Blank green `sign_panel` face stepped cleanly proud (z = +0.09..+0.13)
    b.box((0.0, 2.505, 0.11), (2.30, 0.94, 0.04), m["sign_panel"])

    # 3. Welded steel crossbar frame + four blank round service-club plaques (y = 1.56 m)
    b.box((0.0, 1.56, 0.065), (2.28, 0.06, 0.04), m["steel"])
    club_roles = ["club_navy", "club_burgundy", "club_ochre", "club_teal"]
    for px, role in zip((-0.84, -0.28, 0.28, 0.84), club_roles):
        # Outer round plaque disc (axis="y" in Blender = faces +Z in Godot; depth 0.04 m >= 3 cm)
        b.seen.disc(bl((px, 1.56, 0.105)), 0.23, 0.04, m[role], axis="y", sides=10)

    # 4. Lower blank high-school championship year board (y = 0.84..1.20 m)
    b.box((0.0, 1.02, 0.07), (2.06, 0.36, 0.04), m["champ_trim"])
    b.box((0.0, 1.02, 0.11), (1.94, 0.26, 0.04), m["champ_board"])

    notes = (
        "Oxgate edge town-limit sign (`kit_town_limit_sign`): two grounded steel posts "
        "(collider on posts only), blank municipal green `sign_panel` (2.30 x 0.94 m) on white "
        "backing, four blank round service-club discs on a welded bar, and a blank lower high-school "
        "championship board. Origin on ground at middle, +Z to road."
    )
    record = oc.export("kit_town_limit_sign", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("kit_town_limit_sign", record["size_m"])
    return record


if __name__ == "__main__":
    build()
