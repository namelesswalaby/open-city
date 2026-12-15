"""Midwest Kit: open-sided park picnic shelter house (12.00 x 8.00 m), pitched roof on heavy
timber posts and stone pier bases over a concrete floor, with four wooden picnic tables.

Run with:  python3 art/build.py kit_park_shelter
Writes mods/base/models/kit_park_shelter.glb and art/data/kit_park_shelter.json.

A classic Midwest municipal / county park open-air picnic shelter pavilion:
  * Footprint: 12.00 m wide along X (-6.00 .. +6.00) by 8.00 m deep along Z (-4.00 .. +4.00)
    over a poured concrete floor slab (y = -0.35 .. +0.10 m), completely open on all four sides.
  * Structure: eight heavy-timber cedar posts seated on limestone pier plinths with diagonal
    timber knee braces, perimeter timber header beams, and four exposed king-post roof trusses
    supporting a pitched standing-seam forest-green gable roof (eaves 2.95 m, ridge 4.95 m).
  * Furnishings: four classic wooden A-frame picnic tables (2.40 m long) arranged in a clean
    2 x 2 layout with generous central and perimeter walkways, plus a park trash barrel.

Measured the game's way (art/lib/oc_game.py): +X east, +Y up, +Z south. Zero on ground at centre.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "concrete": "#98968e",
    "stone": "#b8b1a2",
    "stone_cap": "#d1cbbd",
    "timber": "#6e4b2c",
    "timber_dark": "#523720",
    "table": "#8c653e",
    "roof": "#2c5442",
    "roof_rib": "#214032",
    "trim": "#ded7c8",
    "iron": "#2b3033",
    "dark": "#1b1d1f",
}

WX, WZ = 12.00, 8.00
W, E = -WX / 2, WX / 2             # -6.00 .. +6.00
N, S = -WZ / 2, WZ / 2             # -4.00 .. +4.00
FLOOR_Y = 0.10
EAVE_Y = 3.00
RIDGE_Y = 4.95


def _picnic_table(b, m, cx, cz):
    """Classic Midwest wooden A-frame picnic table (2.40 m long along X, 1.54 m wide along Z)."""
    # Tabletop planks (y = 0.74 .. 0.80 m)
    b.box((cx, FLOOR_Y + 0.74, cz), (2.40, 0.06, 0.78), m["table"], solid=True)
    # Attached flanking benches (y = 0.43 .. 0.48 m)
    for sgn in (-1, 1):
        b.box((cx, FLOOR_Y + 0.44, cz + sgn * 0.64), (2.40, 0.05, 0.28), m["table"], solid=True)
    # Two sets of angled A-frame legs + cross stretchers
    for lx in (-0.86, 0.86):
        b.box((cx + lx, FLOOR_Y + 0.39, cz), (0.09, 0.08, 1.48), m["timber_dark"])
        b.beam((cx + lx, FLOOR_Y + 0.02, cz - 0.56), (cx + lx, FLOOR_Y + 0.72, cz - 0.20), 0.09, 0.07, m["timber_dark"])
        b.beam((cx + lx, FLOOR_Y + 0.02, cz + 0.56), (cx + lx, FLOOR_Y + 0.72, cz + 0.20), 0.09, 0.07, m["timber_dark"])
    # Central underside diagonal brace
    b.beam((cx - 0.86, FLOOR_Y + 0.38, cz), (cx, FLOOR_Y + 0.71, cz), 0.07, 0.07, m["timber_dark"])
    b.beam((cx + 0.86, FLOOR_Y + 0.38, cz), (cx, FLOOR_Y + 0.71, cz), 0.07, 0.07, m["timber_dark"])


def build():
    oc.reset()
    m = {role: oc.mat(role, c, rough=0.88) for role, c in COLOURS.items()}
    b = Build("kit_park_shelter")
    b.first = m["timber"]

    # --- Poured Concrete Floor Pad (12.00 x 8.00 m, y = -0.35 .. +0.10 m) ---
    b.box((0.0, (FLOOR_Y - 0.35) / 2, 0.0), (WX, FLOOR_Y + 0.35, WZ), m["concrete"], solid=True)

    # --- Eight Heavy-Timber Posts on Limestone Pier Bases + Knee Braces & Perimeter Beams ---
    post_xs = (-5.40, -1.80, 1.80, 5.40)
    post_zs = (-3.40, 3.40)
    for px in post_xs:
        for pz in post_zs:
            # Limestone pier plinth (y = 0.10 .. 0.86 m) + limestone cap
            b.box((px, FLOOR_Y + 0.36, pz), (0.54, 0.72, 0.54), m["stone"], solid=True)
            b.box((px, FLOOR_Y + 0.76, pz), (0.62, 0.08, 0.62), m["stone_cap"])
            # Heavy cedar timber post rising cleanly to eave header beam (y = 0.80 .. 3.00 m)
            b.box((px, (FLOOR_Y + 0.80 + EAVE_Y) / 2, pz), (0.24, EAVE_Y - FLOOR_Y - 0.80, 0.24), m["timber"], solid=True)
            # Longitudinal knee braces along X
            if px > -5.0:
                b.beam((px, EAVE_Y - 0.72, pz), (px - 0.68, EAVE_Y - 0.08, pz), 0.12, 0.14, m["timber_dark"])
            if px < 5.0:
                b.beam((px, EAVE_Y - 0.72, pz), (px + 0.68, EAVE_Y - 0.08, pz), 0.12, 0.14, m["timber_dark"])
            # Transverse knee brace inward along Z
            sgn_z = 1 if pz < 0 else -1
            b.beam((px, EAVE_Y - 0.72, pz), (px, EAVE_Y - 0.08, pz + sgn_z * 0.68), 0.12, 0.14, m["timber_dark"])

        # Exposed Heavy-Timber King-Post Roof Truss spanning Z at each post bay!
        b.box((px, EAVE_Y + 0.04, 0.0), (0.20, 0.24, 6.80), m["timber"])             # tie beam
        b.box((px, (EAVE_Y + 0.12 + RIDGE_Y - 0.12) / 2, 0.0), (0.18, RIDGE_Y - EAVE_Y - 0.24, 0.18), m["timber"])  # king post
        b.beam((px, EAVE_Y + 0.10, -3.40), (px, RIDGE_Y - 0.12, 0.0), 0.16, 0.20, m["timber"])
        b.beam((px, EAVE_Y + 0.10, 3.40), (px, RIDGE_Y - 0.12, 0.0), 0.16, 0.20, m["timber"])
        b.beam((px, EAVE_Y + 0.14, 0.0), (px, EAVE_Y + 0.96, -1.55), 0.12, 0.14, m["timber_dark"])
        b.beam((px, EAVE_Y + 0.14, 0.0), (px, EAVE_Y + 0.96, 1.55), 0.12, 0.14, m["timber_dark"])

    # Longitudinal Perimeter Timber Header Beams & Ridge Beam
    for pz in post_zs:
        b.box((0.0, EAVE_Y + 0.04, pz), (11.10, 0.26, 0.24), m["timber"], solid=True)
    b.box((0.0, RIDGE_Y - 0.14, 0.0), (11.80, 0.26, 0.18), m["timber"])

    # --- Pitched Standing-Seam Forest-Green Metal Gable Roof (overhanging eaves to 12.6 x 8.8 m!) ---
    EAVE_OUT_Z = 4.40
    EAVE_OUT_X = 6.30
    ROOF_EAVE_Y = 2.74
    # North & South sloped roof planes (thick crisp roof slabs with overhanging eaves)
    b.slab([(-EAVE_OUT_X, EAVE_OUT_Z), (EAVE_OUT_X, EAVE_OUT_Z), (EAVE_OUT_X, 0.0), (-EAVE_OUT_X, 0.0)],
           ROOF_EAVE_Y, ROOF_EAVE_Y, m["roof"], solid=True,
           top_y=[ROOF_EAVE_Y + 0.16, ROOF_EAVE_Y + 0.16, RIDGE_Y + 0.16, RIDGE_Y + 0.16],
           bottom_y=[ROOF_EAVE_Y, ROOF_EAVE_Y, RIDGE_Y, RIDGE_Y])
    b.slab([(-EAVE_OUT_X, 0.0), (EAVE_OUT_X, 0.0), (EAVE_OUT_X, -EAVE_OUT_Z), (-EAVE_OUT_X, -EAVE_OUT_Z)],
           ROOF_EAVE_Y, ROOF_EAVE_Y, m["roof"], solid=True,
           top_y=[RIDGE_Y + 0.16, RIDGE_Y + 0.16, ROOF_EAVE_Y + 0.16, ROOF_EAVE_Y + 0.16],
           bottom_y=[RIDGE_Y, RIDGE_Y, ROOF_EAVE_Y, ROOF_EAVE_Y])
    # Standing-seam roof ribs & ridge cap
    b.box((0.0, RIDGE_Y + 0.18, 0.0), (EAVE_OUT_X * 2 + 0.08, 0.10, 0.26), m["roof_rib"])
    for rx in [-5.80 + k * 0.966 for k in range(13)]:
        b.beam((rx, ROOF_EAVE_Y + 0.17, EAVE_OUT_Z), (rx, RIDGE_Y + 0.17, 0.0), 0.05, 0.05, m["roof_rib"])
        b.beam((rx, ROOF_EAVE_Y + 0.17, -EAVE_OUT_Z), (rx, RIDGE_Y + 0.17, 0.0), 0.05, 0.05, m["roof_rib"])
    # Open cedar gable fascia trim boards along both gable ends
    for sgn in (-1, 1):
        b.beam((sgn * EAVE_OUT_X, ROOF_EAVE_Y + 0.08, EAVE_OUT_Z), (sgn * EAVE_OUT_X, RIDGE_Y + 0.08, 0.0), 0.08, 0.20, m["trim"])
        b.beam((sgn * EAVE_OUT_X, ROOF_EAVE_Y + 0.08, -EAVE_OUT_Z), (sgn * EAVE_OUT_X, RIDGE_Y + 0.08, 0.0), 0.08, 0.20, m["trim"])

    # --- Four Classic Wooden A-Frame Picnic Tables (2 x 2 layout under the shelter!) ---
    for tx in (-2.75, 2.75):
        for tz in (-1.55, 1.55):
            _picnic_table(b, m, tx, tz)

    # Park metal trash barrel tucked neatly beside the SE corner post
    b.seen.lathe((5.25, -2.35), [(FLOOR_Y, 0.26), (FLOOR_Y + 0.88, 0.30), (FLOOR_Y + 0.92, 0.24)], 10, m["iron"])
    b.hit((5.25, FLOOR_Y + 0.45, 2.35), (0.60, 0.90, 0.60))

    notes = (
        "Midwest kit open-sided park picnic shelter house (12.00 x 8.00 m concrete pad footprint; "
        "overhanging standing-seam roof 12.60 x 8.80 m, ridge 5.11 m). Completely open on all four "
        "sides, with eight heavy-timber cedar posts on limestone pier plinths, diagonal knee braces, "
        "four exposed king-post timber roof trusses, forest-green standing-seam gable roof, four "
        "wooden A-frame picnic tables in a clean 2 x 2 layout, and a corner park trash barrel. "
        "Zero on ground at centre. Solid collider: `solid-colonly`."
    )
    parts = [b.seen, b.solid]
    record = oc.export("kit_park_shelter", parts, notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("kit_park_shelter", record["size_m"], shots=(("front", 32, 18), ("back", 212, 18)), middle=bl((0, 2.5, 0.0)))


if __name__ == "__main__":
    build()
