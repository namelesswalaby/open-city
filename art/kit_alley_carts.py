"""Oxgate Street Kit (Section H, <= 400 tris, ONE SEEN PART, NO COLLIDER):
Three Wheeled Alley Carts / Bins in a Row (`kit_alley_carts`).

What stands on an alley behind every house: three wheeled plastic 95-gallon rollout bins in a
row (two charcoal trash bins and one bright blue recycling bin, with one lid propped open!).
Strict street-thing rules: ONE seen part ONLY, NO collider, <= 400 tris, nothing < 3 cm.

Run with:  python3 art/build.py kit_alley_carts
Writes mods/base/models/kit_alley_carts.glb and art/data/kit_alley_carts.json.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "bin_dark": "#33383d",
    "bin_lid": "#24282c",
    "bin_blue": "#275d94",
    "bin_blue_lid": "#1d4773",
    "inside": "#191b1d",
    "wheel": "#1b1c1e",
    "axle": "#686e75",
}


def build():
    oc.reset()
    m = {role: oc.mat(role, c, rough=0.82) for role, c in COLOURS.items()}
    b = Build("kit_alley_carts", solid_name=None)
    b.first = m["bin_dark"]

    # Three carts along X: left (-0.84) dark trash, middle (0.0) blue recycling (lid propped open!), right (+0.86) dark trash
    carts = [
        (-0.84, 0.02, m["bin_dark"], m["bin_lid"], False),
        (0.00, -0.04, m["bin_blue"], m["bin_blue_lid"], True),   # blue recycling bin with OPEN lid!
        (0.86, 0.03, m["bin_dark"], m["bin_lid"], False),
    ]
    for cx, cz, body_m, lid_m, lid_open in carts:
        # Tapered rollout bin body seated 1 cm lower so wheels rest firmly at y = 0.00 (zero float!)
        b.box((cx, 0.55, cz), (0.62, 0.94, 0.66), body_m)
        b.box((cx, 1.01, cz), (0.68, 0.08, 0.72), body_m)
        b.box((cx, 1.03, cz - 0.39), (0.52, 0.06, 0.06), lid_m)
        # Two sturdy rear rubber wheels grounded cleanly at y = 0.00 (0.13 - 0.13 = 0.00!)
        for sgn in (-1, 1):
            b.box((cx + sgn * 0.33, 0.13, cz - 0.22), (0.08, 0.26, 0.26), m["wheel"])
        if lid_open:
            b.box((cx, 1.05, cz), (0.56, 0.04, 0.58), m["inside"])
            b.slab([(cx - 0.34, cz - 0.66), (cx + 0.34, cz - 0.66), (cx + 0.34, cz - 0.34), (cx - 0.34, cz - 0.34)],
                   1.03, 1.65, lid_m,
                   bottom_y=[1.57, 1.57, 1.03, 1.03], top_y=[1.64, 1.64, 1.10, 1.10])
        else:
            b.box((cx, 1.08, cz), (0.68, 0.07, 0.72), lid_m)

    notes = (
        "Oxgate Street Kit: Three Alley Rollout Carts (`kit_alley_carts`, ~2.4 x 1.1 x 1.65 m, "
        "ONE SEEN PART, NO COLLIDER, <= 400 tris). Row of three wheeled plastic bins behind a house: "
        "two charcoal trash bins and one blue recycling bin with its hinged lid propped open."
    )
    record = oc.export("kit_alley_carts", [b.seen], notes=notes)
    oc.preview("kit_alley_carts", record["size_m"], shots=(("front", 32, 18), ("back", 212, 18)), middle=bl((0.0, 0.6, 0.0)))


if __name__ == "__main__":
    build()
