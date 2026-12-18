"""Branches Public Places — Garden / North Porch (28/36, <= 600 tris, ONE SEEN PART):
Wooden porch rocking chair & small side table (`kit_porch_rocker`).

Classic Midwestern slatted-back wooden rocking chair on curved rocker runners with wide
armrests and a Branches-green seat cushion, paired with a matching square wooden porch
side table (lower shelf, ceramic mug & blank paperback book).
Origin on floor at middle, +Z front. Every member >= 3 cm. At most 600 triangles.

Run with:  python3 art/build.py kit_porch_rocker
Writes mods/base/models/kit_porch_rocker.glb and art/data/kit_porch_rocker.json.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "cedar": "#7c5838",           # main rocking chair frame, runners & side table
    "oak": "#916b47",             # lighter seat, armrests, crest rail & tabletop
    "branches_green": "#254a43",  # woven seat cushion & enamel porch mug
    "sign_panel": "#e8e1d1",      # blank paperback resting on side table
}


def build():
    oc.reset()
    m = {role: oc.mat(role, c, rough=0.38 if role == "branches_green" else 0.82)
         for role, c in COLOURS.items()}
    b = Build("kit_porch_rocker", solid_name=None)
    b.first = m["cedar"]

    # --- 1. Wooden Porch Rocking Chair (left-center, x = -0.32, facing +Z) ---
    RX = -0.32
    # Two curved wooden rocker runners (4 segments each, bottom tangent at y = 0.00).
    runner_yz = [
        (-0.50, 0.14),
        (-0.24, 0.045),
        (0.00, 0.022),
        (0.24, 0.045),
        (0.50, 0.14),
    ]
    for sx in (-0.27, 0.27):
        x = RX + sx
        for i in range(len(runner_yz) - 1):
            z0, y0 = runner_yz[i]
            z1, y1 = runner_yz[i + 1]
            b.beam((x, y0, z0), (x, y1, z1), 0.042, 0.044, m["cedar"])
        # Front leg (from runner up to front of seat) and rear leg (continuing up as backrest stile).
        b.beam((x, 0.045, 0.22), (x, 0.43, 0.22), 0.044, 0.044, m["cedar"])
        b.beam((x, 0.045, -0.22), (x, 0.40, -0.22), 0.044, 0.044, m["cedar"])
        # Reclined backrest stile rising from rear of seat to crest rail.
        b.beam((x, 0.40, -0.22), (x, 1.07, -0.36), 0.044, 0.044, m["cedar"])
        # Front armrest post + wide porch armrest.
        b.beam((x, 0.43, 0.22), (x, 0.65, 0.22), 0.038, 0.038, m["cedar"])
        b.beam((x, 0.65, 0.28), (x, 0.64, -0.27), 0.078, 0.036, m["oak"])

    # Under-seat cross stretchers linking left & right legs.
    b.box((RX, 0.22, 0.22), (0.52, 0.036, 0.036), m["cedar"])
    b.box((RX, 0.22, -0.22), (0.52, 0.036, 0.036), m["cedar"])

    # Slightly reclined solid oak seat + woven green cushion.
    b.slab([(RX - 0.29, -0.24), (RX + 0.29, -0.24), (RX + 0.29, 0.26), (RX - 0.29, 0.26)],
           0.38, 0.46, m["oak"],
           bottom_y=[0.385, 0.385, 0.415, 0.415],
           top_y=[0.425, 0.425, 0.455, 0.455])
    b.slab([(RX - 0.24, -0.20), (RX + 0.24, -0.20), (RX + 0.24, 0.21), (RX - 0.24, 0.21)],
           0.42, 0.50, m["branches_green"],
           bottom_y=[0.425, 0.425, 0.455, 0.455],
           top_y=[0.465, 0.465, 0.495, 0.495])

    # Backrest top crest rail, lower rail, and 5 vertical porch slats.
    b.box((RX, 1.06, -0.36), (0.58, 0.085, 0.038), m["oak"])
    b.box((RX, 0.47, -0.235), (0.52, 0.045, 0.034), m["cedar"])
    for sx in (-0.18, -0.09, 0.0, 0.09, 0.18):
        b.beam((RX + sx, 0.47, -0.235), (RX + sx, 1.04, -0.355), 0.038, 0.032, m["oak"])

    # --- 2. Small Wooden Porch Side Table (right, x = +0.52, z = +0.02, 0.48 x 0.48 x 0.56 m) ---
    TX, TZ = 0.52, 0.02
    for sx in (-0.20, 0.20):
        for sz in (-0.20, 0.20):
            b.box((TX + sx, 0.27, TZ + sz), (0.042, 0.54, 0.042), m["cedar"])
    b.box((TX, 0.16, TZ), (0.42, 0.036, 0.42), m["cedar"])           # lower shelf
    b.box((TX, 0.50, TZ), (0.42, 0.065, 0.42), m["cedar"])           # under-top apron
    b.box((TX, 0.555, TZ), (0.50, 0.042, 0.50), m["oak"])            # square tabletop
    # Enamel coffee mug & blank paperback book resting on the side table.
    b.seen.disc(bl((TX - 0.10, 0.625, TZ + 0.08)), 0.045, 0.10, m["branches_green"], axis="z", sides=6)
    b.box((TX + 0.08, 0.595, TZ - 0.04), (0.15, 0.036, 0.22), m["sign_panel"])

    notes = (
        "Branches Garden / North Porch (28/36): Wooden rocking chair & small side table "
        "(`kit_porch_rocker`, ~1.38 x 1.03 x 1.10 m, +Z front, <= 600 tris). Slatted-back "
        "wooden porch rocker on curved runners with green seat cushion paired with a square "
        "wooden side table holding an enamel mug and blank book."
    )
    record = oc.export("kit_porch_rocker", [b.seen], notes=notes)
    oc.preview("kit_porch_rocker", record["size_m"],
               shots=(("front", 32, 18), ("back", 212, 18)),
               middle=bl((0.05, 0.52, 0.0)))


if __name__ == "__main__":
    build()
