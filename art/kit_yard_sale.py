"""Oxgate Edge Kit: Saturday cul-de-sac yard sale (two folding tables, boxes, lamp, bicycle, clothes rack, sign).

Run with:  python3 art/build.py kit_yard_sale
Writes mods/base/models/kit_yard_sale.glb and art/data/kit_yard_sale.json.

Built for half-built cul-de-sacs at the edge of Oxgate (PACK.md, 16 December late afternoon, item 6):
  * Two plastic-top folding tables set out side-by-side facing the street (+Z).
  * Four corrugated cardboard moving boxes (stacked on the tables and resting on the grass).
  * Ceramic-base table lamp with cream flared shade on the west table.
  * Upright bicycle parked in front of the tables (octagonal tyres, painted frame, handlebars, saddle).
  * Tubular steel clothes rack behind the east table hung with three colourful coats/shirts.
  * Grounded wooden stake at the front-east road edge holding a blank cardboard yard-sale board
    (`sign_panel` role material for the builder to paint).
  * One seen part (`kit_yard_sale`), origin on ground at middle, +Z to road, <= 400 triangles, nothing thinner than 3 cm.
  * Solid: each table is a plain box to its top (0.73 m), to walk into and stand on; the rest is walked through (card Q20).
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "table_top": "#e2e0d8",
    "steel_leg": "#4d5258",
    "cardboard": "#b89364",
    "cardboard_dark": "#96754d",
    "sign_panel": "#cfa978",       # blank hand-lettered cardboard yard-sale sign
    "wood_stake": "#6b4f34",
    "lamp_base": "#3b6973",
    "lamp_shade": "#efe8d4",
    "bike_frame": "#b83c32",
    "rubber": "#232529",
    "cloth_red": "#9c3e36",
    "cloth_blue": "#3a5a7c",
    "cloth_gold": "#c99a38",
}


def folding_table(b, cx, cz, m):
    """Plastic folding table (1.68 m wide x 0.72 m tall x 0.74 m deep) on four grounded steel legs."""
    # Top slab (y = 0.68..0.73 m)
    b.box((cx, 0.705, cz), (1.68, 0.05, 0.74), m["table_top"])
    b.hit((cx, 0.365, cz), (1.68, 0.73, 0.74))
    # Four grounded tubular steel legs (y = 0.00..0.68 m, >= 4 cm thick)
    for lx in (cx - 0.68, cx + 0.68):
        b.box((lx, 0.34, cz - 0.28), (0.042, 0.68, 0.042), m["steel_leg"])
        b.box((lx, 0.34, cz + 0.28), (0.042, 0.68, 0.042), m["steel_leg"])


def build():
    oc.reset()
    m = {k: oc.mat(k, v, rough=0.45 if k in ("steel_leg", "bike_frame", "lamp_base") else 0.86)
         for k, v in COLOURS.items()}
    b = Build("kit_yard_sale")

    # 1. Two folding tables arranged slightly angled / staggered along the drive
    folding_table(b, -1.10, -0.35, m)
    folding_table(b, 1.00, -0.25, m)

    # 2. Cardboard moving boxes (two on west table, one on east table, one grounded beside west table)
    TY = 0.73
    b.box((-1.58, TY + 0.16, -0.38), (0.48, 0.32, 0.38), m["cardboard"])
    b.box((-1.08, TY + 0.13, -0.42), (0.40, 0.26, 0.34), m["cardboard_dark"])
    b.box((0.84, TY + 0.17, -0.24), (0.52, 0.34, 0.42), m["cardboard"])
    # Grounded moving box at front-west foot (y = 0.00..0.36 m)
    b.box((-1.78, 0.18, 0.38), (0.48, 0.36, 0.42), m["cardboard_dark"])

    # 3. Ceramic-base table lamp with flared shade on east end of west table
    lx, lz = -0.52, -0.32
    b.box((lx, TY + 0.13, lz), (0.14, 0.26, 0.14), m["lamp_base"])
    b.seen.prism(
        (lx, -lz, TY + 0.24, 0.32, 0.32),
        (lx, -lz, TY + 0.48, 0.16, 0.16),
        m["lamp_shade"],
    )

    # 4. Upright clothes rack behind east table (x = +1.20, z = -1.22) with three hanging garments
    rx, rz = 1.20, -1.22
    for ux in (rx - 0.62, rx + 0.62):
        b.box((ux, 0.76, rz), (0.045, 1.52, 0.045), m["steel_leg"])
    b.box((rx, 0.03, rz), (1.30, 0.06, 0.24), m["steel_leg"])
    b.box((rx, 1.52, rz), (1.30, 0.045, 0.045), m["steel_leg"])
    # Three hanging coats/shirts suspended cleanly from the top rail (y = 0.88..1.50 m)
    b.box((rx - 0.36, 1.19, rz), (0.28, 0.62, 0.12), m["cloth_red"])
    b.box((rx, 1.21, rz), (0.28, 0.58, 0.12), m["cloth_blue"])
    b.box((rx + 0.36, 1.18, rz), (0.28, 0.64, 0.12), m["cloth_gold"])

    # 5. Upright bicycle parked on the grass in front of the tables (z = +0.76, facing +X)
    bz = 0.76
    # Front (+0.36) and rear (-0.58) hexagonal tyres: flat bottom at r*cos(30deg) = 0.260 -> centre y = 0.260 sits flush at y = 0.00!
    b.seen.disc(bl((-0.58, 0.26, bz)), 0.30, 0.05, m["rubber"], axis="y", sides=6)
    b.seen.disc(bl((0.36, 0.26, bz)), 0.30, 0.05, m["rubber"], axis="y", sides=6)
    # Bicycle frame (rear axle -> seat post -> head tube -> front axle) + handlebars & saddle
    b.beam((-0.58, 0.26, bz), (-0.18, 0.74, bz), 0.04, 0.04, m["bike_frame"])
    b.beam((-0.18, 0.74, bz), (0.24, 0.76, bz), 0.04, 0.04, m["bike_frame"])
    b.beam((0.36, 0.26, bz), (0.20, 0.88, bz), 0.04, 0.04, m["bike_frame"])
    # Handlebars (across Z) & saddle
    b.box((0.20, 0.88, bz), (0.045, 0.045, 0.44), m["steel_leg"])
    b.box((-0.20, 0.78, bz), (0.20, 0.05, 0.11), m["rubber"])

    # 6. Cardboard yard-sale sign (`sign_panel`) on grounded wooden stake at front-east (+Z)
    sx, sz = 1.62, 1.02
    b.box((sx, 0.50, sz), (0.048, 1.00, 0.048), m["wood_stake"])
    b.box((sx, 0.78, sz + 0.044), (0.68, 0.48, 0.04), m["sign_panel"])

    notes = (
        "Oxgate edge cul-de-sac yard sale (`kit_yard_sale`): two plastic-top folding tables on "
        "steel legs, four cardboard moving boxes, ceramic lamp with flared shade, tubular clothes "
        "rack with three hanging garments, upright bicycle, and a staked blank cardboard yard-sale "
        "sign (`sign_panel`). Origin on ground at middle, +Z to road. The two tables are solid, a plain box each."
    )
    record = oc.export("kit_yard_sale", [b.seen, b.solid], notes=notes)
    oc.preview("kit_yard_sale", record["size_m"])
    return record


if __name__ == "__main__":
    build()
