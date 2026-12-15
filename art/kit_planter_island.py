"""Parking Lot Kit: Kerbed Planter Island (`kit_planter_island`, 5.40 x 10.80 m, 0.15 m tall
precast concrete kerb rim, dark bark mulch bed, left open at the middle (0, 0) for a game-planted tree).

Run with:  python3 art/build.py kit_planter_island
Writes mods/base/models/kit_planter_island.glb and art/data/kit_planter_island.json.
Zero on ground at island centre; kerb extends to -0.15 m. Solid collider: `solid-colonly`.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "concrete": "#b5b1a8",
    "concrete_top": "#c7c3ba",
    "mulch": "#4a3829",
    "soil": "#3a2c20",
}

WX, WZ = 5.40, 10.80
KH = 0.15
KT = 0.22


def build():
    oc.reset()
    m = {role: oc.mat(role, c, rough=0.92) for role, c in COLOURS.items()}
    b = Build("kit_planter_island")
    b.first = m["concrete"]

    # 4 perimeter concrete kerb walls (5.40 x 10.80 m, -0.15..+0.15 m -> 15 cm high above lot!)
    yc = (KH - 0.15) / 2.0
    th = KH + 0.15
    b.box((0.0, yc, WZ / 2.0 - KT / 2.0), (WX, th, KT), m["concrete"], solid=True)
    b.box((0.0, yc, -WZ / 2.0 + KT / 2.0), (WX, th, KT), m["concrete"], solid=True)
    b.box((-WX / 2.0 + KT / 2.0, yc, 0.0), (KT, th, WZ - 2 * KT), m["concrete"], solid=True)
    b.box((WX / 2.0 - KT / 2.0, yc, 0.0), (KT, th, WZ - 2 * KT), m["concrete"], solid=True)
    # Dark bark mulch bed filling the kerb (y = 0.00..0.11 m) with a clean 2.4 x 2.4 m OPEN soil well at (0, 0)!
    # North & South mulch strips + West & East mulch cheeks around the open centre tree pit!
    b.box((0.0, 0.055, 3.25), (WX - 2 * KT, 0.11, 3.86), m["mulch"], solid=True)
    b.box((0.0, 0.055, -3.25), (WX - 2 * KT, 0.11, 3.86), m["mulch"], solid=True)
    b.box((-1.85, 0.055, 0.0), (1.26, 0.11, 2.64), m["mulch"], solid=True)
    b.box((1.85, 0.055, 0.0), (1.26, 0.11, 2.64), m["mulch"], solid=True)
    # Low recessed dark soil floor inside the 2.4 x 2.4 m open tree well (visual-only, zero obstacle at (0,0)!)
    b.box((0.0, 0.02, 0.0), (2.44, 0.04, 2.64), m["soil"])

    notes = (
        "Parking Lot Kit: Kerbed Planter Island (`kit_planter_island`, exact 5.40 x 10.80 m, 0.15 m "
        "high precast concrete kerb extending to -0.15 m). Bark mulch bed inside with an unobstructed "
        "2.40 x 2.60 m open tree pit at (0, 0) for a game-planted tree. Zero on ground at centre. "
        "Solid collider: `solid-colonly`."
    )
    record = oc.export("kit_planter_island", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("kit_planter_island", record["size_m"], shots=(("front", 35, 32), ("back", 215, 32)), middle=bl((0.0, 0.1, 0.0)))


if __name__ == "__main__":
    build()
