"""Branches Public Places — Garden (27/36, <= 1500 tris, ONE SEEN PART):
Wooden seed-exchange cabinet (`kit_seed_cabinet`).

1.20 m wide wooden apothecary/card-catalog style seed-exchange cabinet in warm oak, cedar,
deep Branches green trim, and brushed brass: 16 small seed-packet drawers (4 columns x 4 rows)
with brass cup pulls, a slanted oak writing top with a front stop lip, an open blank garden
logbook resting on the slope, and a rear gallery shelf stocked with blank paper seed packets
and a pencil cup. Origin on floor at middle, +Z visitor front. Every member >= 3 cm. No words.

Run with:  python3 art/build.py kit_seed_cabinet
Writes mods/base/models/kit_seed_cabinet.glb and art/data/kit_seed_cabinet.json.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "oak": "#856242",             # main wooden cabinet, drawer fronts & slanted writing top
    "cedar": "#6b4b31",           # darker trim rails, dividers & base plinth
    "branches_green": "#254a43",  # side inset panels & pencil cup
    "brass": "#bd944c",           # apothecary drawer cup pulls & corner rail
    "kraft": "#c7a474",           # blank kraft-paper seed envelopes
    "sign_panel": "#f2ece0",      # blank open seed logbook & cream packets
}


def build():
    oc.reset()
    m = {role: oc.mat(role, c, rough=0.34 if role in ("brass", "sign_panel") else 0.82)
         for role, c in COLOURS.items()}
    b = Build("kit_seed_cabinet", solid_name=None)
    b.first = m["oak"]

    # --- 1. Cabinet Base & Carcass (1.20 m wide x 0.60 m deep, y = 0.00 .. 0.96 m) ---
    b.box((0.0, 0.05, -0.01), (1.14, 0.10, 0.54), m["cedar"])        # recessed base plinth
    b.box((0.0, 0.53, -0.02), (1.20, 0.86, 0.56), m["cedar"])        # main cabinet carcass
    for sx in (-0.60, 0.60):
        b.box((sx, 0.53, -0.02), (0.036, 0.72, 0.44), m["branches_green"])  # side accent panels
    # Sloped triangular side cheeks rising cleanly under the slanted writing top (y = 0.96 .. 1.12).
    for sx in (-0.58, 0.58):
        b.slab([(sx - 0.02, -0.30), (sx + 0.02, -0.30),
                (sx + 0.02, 0.26), (sx - 0.02, 0.26)],
               0.95, 1.13, m["cedar"],
               bottom_y=[0.95, 0.95, 0.95, 0.95],
               top_y=[1.13, 1.13, 0.98, 0.98])
    # Rear wall rising to support the upper rear gallery cubby.
    b.box((0.0, 1.04, -0.28), (1.20, 0.18, 0.04), m["cedar"])

    # --- 2. Sixteen Small Wooden Seed Drawers (4 columns x 4 rows on +Z front) ---
    col_xs = (-0.42, -0.14, 0.14, 0.42)
    row_ys = (0.21, 0.42, 0.63, 0.84)
    for cx in col_xs:
        for ry in row_ys:
            # Raised oak drawer front (0.25 x 0.18 x 0.036 m).
            b.box((cx, ry, 0.275), (0.25, 0.18, 0.036), m["oak"])
            # Brushed brass apothecary label-holder pull.
            b.box((cx, ry + 0.01, 0.298), (0.088, 0.048, 0.032), m["brass"])

    # --- 3. Slanted Oak Writing Top (y = 0.98 at front rising to y = 1.14 at rear) ---
    b.slab([(-0.62, -0.31), (0.62, -0.31), (0.62, 0.33), (-0.62, 0.33)],
           0.96, 1.18, m["oak"],
           bottom_y=[1.12, 1.12, 0.96, 0.96],
           top_y=[1.165, 1.165, 1.005, 1.005])
    # Raised oak pencil & packet stop lip along the +Z front edge of the writing slope.
    b.box((0.0, 1.015, 0.312), (1.24, 0.042, 0.036), m["cedar"])
    # Open blank seed-exchange logbook resting on the slanted writing surface (left-center).
    b.slab([(-0.36, -0.06), (-0.02, -0.06), (-0.02, 0.20), (-0.36, 0.20)],
           1.00, 1.14, m["sign_panel"],
           bottom_y=[1.095, 1.095, 1.032, 1.032],
           top_y=[1.128, 1.128, 1.065, 1.065])

    # --- 4. Rear Gallery Cubby Shelf with Blank Seed Envelopes & Pencil Cup ---
    b.box((0.0, 1.18, -0.22), (1.22, 0.04, 0.18), m["oak"])          # flat upper rear ledge
    b.box((0.0, 1.32, -0.295), (1.22, 0.26, 0.036), m["cedar"])      # rear backboard lip
    for sx in (-0.59, -0.18, 0.22, 0.59):
        b.box((sx, 1.28, -0.22), (0.036, 0.18, 0.16), m["cedar"])    # cubby dividers
    # Front retainer brass rail holding blank paper seed packets upright.
    b.box((0.0, 1.25, -0.145), (1.18, 0.032, 0.032), m["brass"])
    # Upright stacks of blank kraft & cream seed envelopes tucked into the cubbies.
    for px, pmat in ((-0.46, m["kraft"]), (-0.31, m["sign_panel"]),
                     (-0.04, m["kraft"]), (0.10, m["sign_panel"]), (0.35, m["kraft"])):
        b.box((px, 1.28, -0.21), (0.10, 0.15, 0.055), pmat)
    # Green garden pencil cup on right cubby.
    b.seen.disc(bl((0.49, 1.26, -0.21)), 0.045, 0.11, m["branches_green"], axis="z", sides=6)

    notes = (
        "Branches Garden (27/36): Wooden seed-exchange cabinet (`kit_seed_cabinet`, "
        "1.24 x 0.64 x 1.45 m, +Z visitor front, <= 1500 tris). 1.20 m wide oak & cedar cabinet "
        "with 16 small drawers (brass cup pulls), slanted writing top with front stop lip, "
        "open blank logbook, and rear cubby shelf holding blank paper seed packets & pencil cup."
    )
    record = oc.export("kit_seed_cabinet", [b.seen], notes=notes)
    oc.preview("kit_seed_cabinet", record["size_m"],
               shots=(("front", 28, 20), ("back", 208, 20)),
               middle=bl((0.0, 0.72, 0.0)))


if __name__ == "__main__":
    build()
