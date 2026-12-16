"""Farmstead Yard Kit: Twin 1,100-Litre Gravity-Feed Farm Fuel Tanks (`kit_fuel_tanks_farm`, two
cylindrical steel tanks on angled steel stands with dispensing hoses; <= 400 tris, turnable to any
angle, zero on ground at centre).

Run with:  python3 art/build.py kit_fuel_tanks_farm
Writes mods/base/models/kit_fuel_tanks_farm.glb and art/data/kit_fuel_tanks_farm.json.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl


def _horiz_tank(part, gx, gy, gz, radius, length, mat, sides=8):
    """Horizontal cylindrical farm fuel tank aligned along Z."""
    rings = []
    for sz in (-1.0, 1.0):
        hz = gz + sz * (length / 2.0)
        ring = []
        for i in range(sides):
            a = math.tau * i / sides
            ring.append(part._v(*bl((gx + math.cos(a) * radius, gy + math.sin(a) * radius, hz))))
        rings.append(ring)
    r0, r1 = rings
    slot = part._slot(mat)
    for i in range(sides):
        j = (i + 1) % sides
        f = part.bm.faces.new((r0[i], r0[j], r1[j], r1[i]))
        f.material_index = slot
        f.smooth = False
    for ring in (r0[::-1], r1):
        f = part.bm.faces.new(ring)
        f.material_index = slot
        f.smooth = False


def build():
    oc.reset()
    tank_white = oc.mat("tank_cream", "#ddd9cc", rough=0.65)
    tank_red = oc.mat("tank_red", "#9e3729", rough=0.68)
    steel_stand = oc.mat("steel_dark", "#3e444a", rough=0.72)
    hose_black = oc.mat("rubber_hose", "#1e2023", rough=0.82)
    cap_galv = oc.mat("steel_galv", "#9aa2aa", rough=0.40)

    b = Build("kit_fuel_tanks_farm")
    b.first = steel_stand

    # Two 1,100 L (~300 gal) cylindrical tanks side-by-side (radius 0.48 m, length 1.54 m, axis at y = 1.92 m)
    for tx, tmat in ((-0.82, tank_white), (0.82, tank_red)):
        # 4 splayed steel angle-iron legs (-0.15..+1.62 m) + 2 cross-cradle beams
        for sx in (-1, 1):
            for sz in (-1, 1):
                b.beam((tx + sx * 0.52, -0.15, sz * 0.64), (tx + sx * 0.36, 1.62, sz * 0.56),
                       0.065, 0.065, steel_stand)
        for sz in (-0.56, 0.56):
            b.box((tx, 1.54, sz), (0.82, 0.08, 0.08), steel_stand)
            b.box((tx, 0.62, sz), (0.94, 0.055, 0.055), steel_stand)

        # Cylindrical 1,100 L fuel tank + top breather/fill cap
        _horiz_tank(b.seen, tx, 1.98, 0.0, 0.48, 1.54, tmat, sides=8)
        b.box((tx, 2.52, -0.25), (0.14, 0.14, 0.14), cap_galv)

        # Front (+Z) gravity valve & hanging black rubber dispensing hose looping neatly down to stand hook!
        b.box((tx, 1.88, 0.84), (0.10, 0.10, 0.18), cap_galv)
        b.beam((tx, 1.86, 0.90), (tx + 0.14, 1.05, 0.96), 0.042, 0.042, hose_black)
        b.beam((tx + 0.14, 1.05, 0.96), (tx + 0.36, 1.38, 0.72), 0.042, 0.042, hose_black)

    # Single clean solid collider covering both elevated tanks & stands
    b.hit((0.0, 1.25, 0.0), (2.72, 2.55, 1.85))

    notes = (
        "Farmstead Yard Kit: Twin 1,100-Litre Farm Fuel Tanks (`kit_fuel_tanks_farm`, 2.72 x 1.85 x "
        "2.60 m, zero on ground at middle, hoses toward +Z, <= 400 tris). Two elevated horizontal "
        "gravity-feed fuel tanks (weathered cream & barn red) on splayed dark-steel stands (footings "
        "to -0.15 m) with fill caps, valves, and looped rubber dispensing hoses. Solid collider: `solid-colonly`."
    )
    record = oc.export("kit_fuel_tanks_farm", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("kit_fuel_tanks_farm", record["size_m"], shots=(("front", 34, 18), ("back", 214, 18)), middle=bl((0.0, 1.25, 0.0)))


if __name__ == "__main__":
    build()
