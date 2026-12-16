"""Farmstead Yard Kit: Round Wire Corn Crib (`kit_corn_crib`, 4.00 m across, 5.00 m to eave,
galvanized tin cone roof to 6.35 m; open see-through wire-bar cage so you see right through it,
<= 400 tris, turnable to any angle, zero on ground at centre).

Run with:  python3 art/build.py kit_corn_crib
Writes mods/base/models/kit_corn_crib.glb and art/data/kit_corn_crib.json.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl

RADIUS = 2.00          # Exact 4.00 m across
EAVE_Y = 5.00          # Exact 5.00 m high to eave
PEAK_Y = 6.35          # Galvanized tin cone roof


def build():
    oc.reset()
    concrete = oc.mat("concrete", "#929088", rough=0.92)
    wire = oc.mat("wire_galv", "#9ea6ae", rough=0.40)
    roof = oc.mat("tin_roof", "#b2bac2", rough=0.34)
    steel_dark = oc.mat("steel_dark", "#484e54", rough=0.60)
    b = Build("kit_corn_crib")
    b.first = wire

    # 8-sided concrete pad base (-0.20..+0.20 m, R = 2.12 m)
    b.seen.lathe((0.0, 0.0), [(-0.20, 2.12), (0.20, 2.12), (0.20, 0.0)], 8, concrete)

    # Open see-through galvanized wire-bar cylinder (8 vertical ribs + 4 thin horizontal steel bands -> <= 400 tris!)
    n_ribs = 8
    for i in range(n_ribs):
        a = math.tau * i / n_ribs
        rx, rz = math.cos(a) * RADIUS, math.sin(a) * RADIUS
        b.box((rx, (0.20 + EAVE_Y) / 2.0, rz), (0.06, EAVE_Y - 0.20, 0.06), wire)
    # 4 open hollow octagonal steel wire-mesh hoops (outer + inner ribbon faces, zero interior shelves!)
    slot = b.seen._slot(wire)
    for hy in (1.20, 2.40, 3.60, 4.86):
        lo_o, hi_o, lo_i, hi_i = [], [], [], []
        for i in range(n_ribs):
            a = math.tau * i / n_ribs
            ca, sa = math.cos(a), math.sin(a)
            lo_o.append(b.seen._v(*bl((ca * (RADIUS + 0.03), hy - 0.045, sa * (RADIUS + 0.03)))))
            hi_o.append(b.seen._v(*bl((ca * (RADIUS + 0.03), hy + 0.045, sa * (RADIUS + 0.03)))))
            lo_i.append(b.seen._v(*bl((ca * (RADIUS - 0.03), hy - 0.045, sa * (RADIUS - 0.03)))))
            hi_i.append(b.seen._v(*bl((ca * (RADIUS - 0.03), hy + 0.045, sa * (RADIUS - 0.03)))))
        for i in range(n_ribs):
            j = (i + 1) % n_ribs
            for verts in ((lo_o[i], lo_o[j], hi_o[j], hi_o[i]), (lo_i[j], lo_i[i], hi_i[i], hi_i[j])):
                f = b.seen.bm.faces.new(verts)
                f.material_index = slot
                f.smooth = False

    # Front (+Z) steel shovel-out hatch frame at bottom of crib
    b.box((0.0, 0.90, RADIUS + 0.03), (0.78, 1.38, 0.08), steel_dark)

    # Galvanized tin cone roof (y = 5.00..6.35 m) with slight overhang (R = 2.22 m) & peak ventilator cap
    b.seen.lathe((0.0, 0.0), [
        (EAVE_Y - 0.04, 2.22),
        (EAVE_Y + 0.04, 2.22),
        (PEAK_Y, 0.28),
        (PEAK_Y + 0.24, 0.34),
        (PEAK_Y + 0.30, 0.0),
    ], 8, [steel_dark, roof, steel_dark, roof])

    # Clean 6-sided solid collider (`solid-colonly`)
    b.solid.lathe((0.0, 0.0), [(-0.20, 2.12), (EAVE_Y, 2.06), (PEAK_Y + 0.25, 0.30)], 6, wire)

    notes = (
        "Farmstead Yard Kit: Round Wire Corn Crib (`kit_corn_crib`, exact 4.00 m diameter, 5.00 m "
        "to eave, 6.65 m to tin cone peak, zero on ground at centre, <= 400 tris). Concrete pad "
        "(-0.20..+0.20 m), open see-through galvanized wire-bar cage (10 vertical ribs + 5 horizontal "
        "steel hoops), front shovel-out hatch frame, and conical tin roof. Solid collider: `solid-colonly`."
    )
    record = oc.export("kit_corn_crib", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("kit_corn_crib", record["size_m"], shots=(("front", 32, 18), ("back", 212, 18)), middle=bl((0.0, 3.0, 0.0)))


if __name__ == "__main__":
    build()
