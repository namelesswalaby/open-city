"""Backyard Street Thing (Item 553): Wide Back Yard B — Clutter, Basketball Hoop & Flower Bed
(`kit_backyard_wide_b`, 13.0 x 9.0 m for 13.0 m lots south of Oak Street with no garage [15.3 m
house-to-alley; not garage lots with 5.9–6.8 m gap]; house side -Z, alley side +Z; no grass mesh).
Wheelbarrow, stack of concrete pavers, blue tarp draped over bulky yard clutter, basketball hoop
on a steel pole at the alley edge, half-dug flower bed with upright shovel, and a 2030 sensor rain
barrel on the house side.
One seen part (<= 600 triangles, nothing thinner than 3 cm) and one solid part:
the tarped heap, the pavers, the wheelbarrow, the hoop's pole and backboard, and the rain barrel.

Run with:  python3 art/build.py kit_backyard_wide_b
Writes mods/base/models/kit_backyard_wide_b.glb and art/data/kit_backyard_wide_b.json.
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
    m = {
        "tarp": oc.mat("tarp_blue", "#2d6091", rough=0.62),
        "paver": oc.mat("concrete_paver", "#a8a399", rough=0.92),
        "wood": oc.mat("wood_pallet", "#7d6044", rough=0.94),
        "barrow": oc.mat("barrow_red", "#9e372b", rough=0.65),
        "steel": oc.mat("steel_dark", "#353a40", rough=0.55),
        "board": oc.mat("backboard_white", "#ecebe4", rough=0.40),
        "rim": oc.mat("rim_orange", "#d45526", rough=0.45),
        "soil": oc.mat("soil_dark", "#48382a", rough=0.96),
        "plant": oc.mat("flower_green", "#497a3c", rough=0.90),
        "flower": oc.mat("flower_gold", "#d9a938", rough=0.82),
        "barrel": oc.mat("barrel_blue", "#355d7a", rough=0.55),
        "sensor": oc.mat("sensor_teal", "#3ec9b8", rough=0.30),
    }
    b = Build("kit_backyard_wide_b")
    b.first = m["tarp"]

    # --- 1. Shed-Worth of Clutter Without the Shed (West half: x = -5.6..-1.8, z = -0.8..+2.8) ---
    # Bulky heap under a bright blue poly tarp (irregular faceted mound at x = -4.2, z = +1.4)
    b.box((-4.20, 0.42, 1.40), (2.20, 0.88, 1.55), m["tarp"], solid=True)
    b.box((-4.45, 0.96, 1.25), (1.35, 0.42, 1.15), m["tarp"], solid=True)
    b.box((-3.30, 0.24, 1.50), (0.80, 0.50, 1.30), m["tarp"], solid=True)
    # Neat stack of concrete patio pavers on a timber pallet (x = -4.6, z = -0.85)
    b.box((-4.60, 0.08, -0.85), (1.25, 0.16, 1.10), m["wood"], solid=True)
    b.box((-4.60, 0.44, -0.85), (1.12, 0.56, 0.96), m["paver"], solid=True)
    b.box((-4.85, 0.84, -0.92), (0.56, 0.24, 0.56), m["paver"], solid=True)
    # Red steel wheelbarrow beside the pavers (x = -2.35, z = +0.10)
    wx, wz = -2.35, 0.10
    b.box((wx, 0.56, wz), (0.68, 0.34, 0.96), m["barrow"], solid=True)
    for dx in (-0.24, 0.24):
        b.beam((wx + dx, 0.44, wz - 0.55), (wx + dx, 0.56, wz + 0.75), 0.045, 0.045, m["wood"])
        b.beam((wx + dx, 0.42, wz + 0.28), (wx + dx, 0.00, wz + 0.28), 0.045, 0.045, m["steel"])
    b.box((wx, 0.20, wz - 0.56), (0.14, 0.38, 0.38), m["steel"])  # front wheel

    # --- 2. Basketball Hoop on a Steel Pole at the Alley Edge (x = +4.1, z = +3.7, facing -Z into yard) ---
    hx, hz = 4.10, 3.70
    b.box((hx, 1.72, hz), (0.14, 3.60, 0.14), m["steel"], solid=True)
    b.beam((hx, 3.30, hz), (hx, 3.30, hz - 0.62), 0.10, 0.10, m["steel"])
    b.box((hx, 3.45, hz - 0.66), (1.35, 0.92, 0.07), m["board"], solid=True)
    b.box((hx, 3.05, hz - 0.92), (0.48, 0.05, 0.48), m["rim"])
    b.box((hx, 2.84, hz - 0.92), (0.36, 0.36, 0.36), m["board"])  # simple PS2 basket net

    # --- 3. Half-Dug Flower Bed along House Side (x = -1.2..+4.4, z = -3.4..-2.1) + Upright Shovel ---
    b.box((1.50, 0.06, -2.75), (5.40, 0.14, 1.35), m["soil"])
    b.box((3.20, 0.18, -2.85), (1.50, 0.24, 0.95), m["soil"])  # fresh dug dirt mound!
    # Planted West half of the bed (East half still bare dug earth!)
    for px in (-0.6, 0.15, 0.95, 1.65):
        b.box((px, 0.24, -2.75), (0.44, 0.32, 0.44), m["plant"])
        b.box((px, 0.44, -2.75), (0.24, 0.12, 0.24), m["flower"])
    # Border stones along the planted edge
    for sx in (-0.9, -0.1, 0.7, 1.5):
        b.box((sx, 0.10, -2.02), (0.45, 0.16, 0.16), m["paver"])
    # Shovel stuck upright into the dug mound!
    b.beam((3.05, 0.16, -2.70), (3.22, 1.35, -2.62), 0.045, 0.045, m["wood"])
    b.box((3.05, 0.24, -2.70), (0.24, 0.28, 0.04), m["steel"])

    # --- 4. 2030 Detail: Blue Rain Barrel with Teal Sensor Cap on House Side (x = -5.4, z = -3.6) ---
    cx, cy, _ = bl((-5.40, 0.0, -3.60))
    b.seen.lathe((cx, cy), [(-0.04, 0.34), (0.96, 0.34), (0.96, 0.0)], 8, m["barrel"])
    b.solid.lathe((cx, cy), [(-0.03, 0.0), (-0.03, 0.33), (0.95, 0.33), (0.95, 0.0)], 8, m["barrel"])
    b.box((-5.40, 1.02, -3.60), (0.26, 0.10, 0.26), m["steel"])
    b.box((-5.40, 1.08, -3.60), (0.18, 0.04, 0.18), m["sensor"])

    notes = (
        "Backyard Street Thing: Wide Clutter, Hoop & Flower Bed (`kit_backyard_wide_b`, 13.0 x 9.0 m "
        "for 14 m lots, house side -Z, alley +Z, zero on ground at middle, no grass). Wheelbarrow, "
        "pallet of pavers, blue tarp mound, alley-edge basketball hoop, half-dug flower bed with "
        "upright shovel, and 2030 sensor rain barrel. Solid: the tarped heap, the pavers, the wheelbarrow, the hoop's pole and backboard, and the rain barrel."
    )
    record = oc.export("kit_backyard_wide_b", [b.seen, b.solid], notes=notes)
    oc.preview("kit_backyard_wide_b", record["size_m"], shots=(("front", 32, 24), ("back", 212, 24)), middle=bl((0.0, 1.2, 0.0)))


if __name__ == "__main__":
    build()
