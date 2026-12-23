"""Backyard Street Thing (Item 553): Suburban Back Yard A — Garden & Clothesline (`kit_backyard_a`,
9.0 x 6.0 m; house side -Z, alley side +Z; no grass mesh — game provides ground).
Four raised dark-soil vegetable rows with leafy greens, galvanized T-post clothesline with laundry,
slatted timber compost bin, and a 2030 rain barrel with a digital sensor cap.
One seen part (<= 600 triangles, nothing thinner than 3 cm) and one solid part:
the clothesline's posts, the compost bin and the rain barrel.

Run with:  python3 art/build.py kit_backyard_a
Writes mods/base/models/kit_backyard_a.glb and art/data/kit_backyard_a.json.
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
        "soil": oc.mat("soil_dark", "#473729", rough=0.96),
        "timber": oc.mat("wood_garden", "#6e553e", rough=0.94),
        "leaf_a": oc.mat("veg_green", "#437338", rough=0.90),
        "leaf_b": oc.mat("veg_bright", "#5b8c42", rough=0.88),
        "steel": oc.mat("steel_galv", "#9ea6ae", rough=0.40),
        "cloth_w": oc.mat("laundry_white", "#eceae2", rough=0.86),
        "cloth_b": oc.mat("laundry_blue", "#5c7fa3", rough=0.86),
        "cloth_r": oc.mat("laundry_red", "#b85549", rough=0.86),
        "barrel": oc.mat("barrel_blue", "#355d7a", rough=0.55),
        "sensor": oc.mat("sensor_teal", "#3ec9b8", rough=0.30),
        "cap_dark": oc.mat("cap_dark", "#2a2f34", rough=0.60),
    }
    b = Build("kit_backyard_a")
    b.first = m["soil"]

    # --- 1. Four Vegetable Garden Rows (West half: x = -4.1..-0.5, z = -1.7..+2.1) ---
    for i in range(4):
        rx = -3.70 + i * 0.96
        # Raised dark-soil bed row (0.64 x 3.60 m, 0.14 m high)
        b.box((rx, 0.06, 0.20), (0.64, 0.16, 3.60), m["soil"])
        # Clumps of green garden plants along each row (4 clumps per row)
        for j in range(4):
            gz = -1.15 + j * 0.90
            mat_g = m["leaf_a"] if (i + j) % 2 == 0 else m["leaf_b"]
            h = 0.34 if (i + j) % 3 else 0.46
            b.box((rx, 0.14 + h / 2.0, gz), (0.42, h, 0.48), mat_g)
    # Low timber border edge around garden plot
    b.box((-2.26, 0.09, -1.72), (3.80, 0.18, 0.08), m["timber"])
    b.box((-2.26, 0.09, 2.12), (3.80, 0.18, 0.08), m["timber"])

    # --- 2. Galvanized T-Post Clothesline with Hanging Laundry (East half: x = +0.6..+3.9, z = -0.3) ---
    for px in (0.75, 3.85):
        b.box((px, 0.98, -0.30), (0.07, 2.10, 0.07), m["steel"], solid=True)
        b.box((px, 1.98, -0.30), (0.07, 0.07, 1.25), m["steel"])
    # Three 3.2 cm clotheslines so they never vanish across a block
    for lz in (-0.82, -0.30, 0.22):
        b.box((2.30, 1.98, lz), (3.12, 0.032, 0.032), m["steel"])
    # Four hanging laundry items (sheets & shirts — top edges meet the y=1.98 clotheslines)
    b.box((1.55, 1.52, -0.82), (0.85, 0.92, 0.045), m["cloth_w"])
    b.box((2.85, 1.60, -0.82), (0.62, 0.76, 0.045), m["cloth_b"])
    b.box((2.15, 1.64, 0.22), (0.58, 0.68, 0.045), m["cloth_r"])
    b.box((3.10, 1.54, 0.22), (0.78, 0.88, 0.045), m["cloth_w"])

    # --- 3. Slatted Timber Compost Bin (SE alley corner: x = +3.5, z = +2.1) ---
    b.box((3.55, 0.44, 2.10), (1.05, 0.92, 1.05), m["timber"], solid=True)
    b.box((3.55, 0.88, 2.10), (0.90, 0.10, 0.90), m["soil"])

    # --- 4. 2030 Detail: Blue Rain Barrel with Digital Sensor Cap (house side -Z: x = -3.7, z = -2.45) ---
    cx, cy, _ = bl((-3.75, 0.0, -2.45))
    b.seen.lathe((cx, cy), [(-0.04, 0.34), (0.96, 0.34), (0.96, 0.0)], 8, m["barrel"])
    b.solid.lathe((cx, cy), [(-0.03, 0.0), (-0.03, 0.33), (0.95, 0.33), (0.95, 0.0)], 8, m["barrel"])
    b.box((-3.75, 1.01, -2.45), (0.28, 0.10, 0.28), m["cap_dark"])
    b.box((-3.75, 1.06, -2.45), (0.20, 0.04, 0.20), m["sensor"])

    notes = (
        "Backyard Street Thing: Garden & Clothesline (`kit_backyard_a`, 9.0 x 6.0 m, house side -Z, "
        "alley +Z, zero on ground at middle, no grass). Four dark-soil vegetable rows with leafy "
        "greens, galvanized T-post clothesline (3.2 cm lines) with laundry, timber compost bin, and "
        "a 2030 rain barrel with teal digital sensor cap. Solid: the clothesline's posts, the compost bin and the rain barrel."
    )
    record = oc.export("kit_backyard_a", [b.seen, b.solid], notes=notes)
    oc.preview("kit_backyard_a", record["size_m"], shots=(("front", 32, 24), ("back", 212, 24)), middle=bl((0.0, 0.9, 0.0)))


if __name__ == "__main__":
    build()
