"""Farmstead Yard Kit: Dusk-to-Dawn Timber Yard Light (`kit_yard_light`, 8.00 m timber pole with
one barn-yard lamp on a short steel arm; <= 400 tris, turnable to any angle, zero on ground at pole).

Run with:  python3 art/build.py kit_yard_light
Writes mods/base/models/kit_yard_light.glb and art/data/kit_yard_light.json.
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
    pole_mat = oc.mat("wood_pole", "#614e3d", rough=0.94)
    steel_mat = oc.mat("steel_galv", "#98a0a8", rough=0.38)
    hood_mat = oc.mat("aluminum", "#b2babf", rough=0.32)
    lamp_mat = oc.mat("lamp_warm", "#fff0c4", rough=0.25)
    box_mat = oc.mat("steel_dark", "#42484e", rough=0.65)

    b = Build("kit_yard_light")
    b.first = pole_mat

    # 8.00 m tapered creosote timber utility pole (footing to -0.30 m)
    b.seen.lathe((0.0, 0.0), [(-0.30, 0.145), (4.00, 0.120), (8.00, 0.095), (8.04, 0.0)], 6, pole_mat)
    # Mounting bracket & short curved galvanized steel mast arm extending +0.92 m toward +Z
    b.box((0.0, 7.45, 0.04), (0.18, 0.24, 0.16), steel_mat)
    b.beam((0.0, 7.42, 0.08), (0.0, 7.82, 0.56), 0.05, 0.05, steel_mat)
    b.beam((0.0, 7.82, 0.56), (0.0, 7.80, 0.96), 0.05, 0.05, steel_mat)
    # Classic Midwest dusk-to-dawn conical aluminum shade & warm glowing glass refractor globe
    cx, cy, _ = bl((0.0, 0.0, 0.98))
    b.seen.lathe((cx, cy), [(7.82, 0.08), (7.74, 0.24), (7.66, 0.24), (7.66, 0.12)], 8, hood_mat)
    b.seen.lathe((cx, cy), [(7.66, 0.12), (7.48, 0.11), (7.40, 0.04), (7.38, 0.0)], 8, lamp_mat)
    # Conduit riser & small switch box near lower pole
    b.box((0.0, 1.45, -0.15), (0.16, 0.24, 0.12), box_mat)

    # Simple solid pole collider (`solid-colonly`)
    b.hit((0.0, 4.00, 0.0), (0.28, 8.20, 0.28))

    notes = (
        "Farmstead Yard Kit: Dusk-to-Dawn Timber Yard Light (`kit_yard_light`, 8.00 m tapered timber "
        "pole, footing to -0.30 m, zero on ground at pole centre, lamp arm toward +Z, <= 400 tris). "
        "Short galvanized steel arm holding a conical aluminum dusk-to-dawn barn-yard shade and warm "
        "glowing refractor globe. Solid collider: `solid-colonly`."
    )
    record = oc.export("kit_yard_light", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("kit_yard_light", record["size_m"], shots=(("front", 32, 14), ("back", 212, 14)), middle=bl((0.0, 4.2, 0.0)))


if __name__ == "__main__":
    build()
