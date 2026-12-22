"""Oxgate east side: Tern Street parish fellowship hall (`oxgate_tern_church_hall`).

Fits within the 20 x 20 m plot behind the 1964 laminated-timber A-frame church (built footprint
17.6 x 18.2 m including front porch and rear kitchen apron). Game axes (x east, y up, z south),
front +Z toward the sanctuary walk, zero at ground floor middle.

Mid-century 1960s stone-and-glulam split-clerestory fellowship hall:
  * Asymmetric split-level shed roofs meeting at z = +1.20 m with a vertical amber-and-clear
    clerestory window band (y = 5.05 .. 6.20 m), fieldstone wainscoting base, cedar vertical
    siding, exposed glulam beams, and a fieldstone chimney on the northwest corner only.
  * Off-centre east front covered glulam porch (+Z, x = +1.8 .. +8.2 m) sheltering a step-free
    1.60 x 2.38 m open double wood doorway and parish notice board (`sign_panel`).
  * Walkable interior: maple fellowship floor with four supper tables, west wooden choir and meeting
    platform and lectern, coat foyer, and northeast parish kitchen with an open 1.20 x 2.25 m
    doorway, coffee-and-pie serving counter hatch, and 1.25 x 2.30 m open rear yard door (-Z).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl

NAME = "oxgate_tern_church_hall"
COLOURS = {
    "stone": ("#8f887b", 0.90),
    "stone_dark": ("#6e685d", 0.92),
    "cedar_siding": ("#8c6644", 0.80),
    "glulam": ("#6b4728", 0.65),
    "roof": ("#3c4045", 0.90),
    "roof_trim": ("#292c30", 0.60),
    "glass": ("#82a4ae", 0.22),
    "glass_amber": ("#d49b38", 0.30),
    "maple_floor": ("#bfa074", 0.62),
    "plaster": ("#eae4d7", 0.88),
    "table_top": ("#d8d2c5", 0.58),
    "chair_metal": ("#4c5860", 0.52),
    "stainless": ("#bcc3c9", 0.38),
    "concrete": ("#98948c", 0.92),
    "lamp": ("#f6e6b2", 0.25),
    "sign_panel": ("#f1ead9", 0.50),
}

X0, X1 = -8.40, 8.40         # 16.80 m building width (<= 20 m)
Z0, Z1 = -7.60, 7.60         # 15.20 m building depth (+ front porch & rear apron = 18.2 m <= 20 m)
Z_SPLIT = 1.20               # asymmetric split-clerestory line
T = 0.28
NORTH_EAVE = 3.35            # at z = Z0 (-7.60 m)
NORTH_HIGH = 5.05            # at z = Z_SPLIT (+1.20 m)
SOUTH_HIGH = 6.25            # clerestory top at z = Z_SPLIT (+1.20 m)
SOUTH_EAVE = 4.35            # at z = Z1 (+7.60 m)


def _sloped_side_wall(b, x_at, z_a, z_b, y_a, y_b, bottom_y, mat):
    """Closed solid trapezoidal upper side-wall wedge under a sloped roof plane."""
    za, zb = (z_a, z_b) if z_a < z_b else (z_b, z_a)
    ya, yb = (y_a, y_b) if z_a < z_b else (y_b, y_a)
    out = [(x_at - T / 2.0, zb), (x_at + T / 2.0, zb), (x_at + T / 2.0, za), (x_at - T / 2.0, za)]
    b.slab(out, 0.0, 0.0, mat, solid=True,
           top_y=[yb, yb, ya, ya], bottom_y=[bottom_y, bottom_y, bottom_y, bottom_y])


def build():
    oc.reset()
    m = {r: oc.mat(r, c, rough=k) for r, (c, k) in COLOURS.items()}
    b = Build(NAME)
    b.first = m["cedar_siding"]

    # --- 1. Ground Floor Slab, Fieldstone Footing Skirt, Front Porch & Rear Apron ---
    b.box((0.0, -0.75, 0.0), (X1 - X0, 1.50, Z1 - Z0), m["stone_dark"], solid=True)
    b.box((0.0, 0.02, 0.0), (X1 - X0 - 0.10, 0.04, Z1 - Z0 - 0.10), m["maple_floor"], solid=True)
    # East front covered porch slab (+Z: x = +1.60 .. +8.40 m, z = +7.60 .. +9.35 m) & full front walk
    b.box((0.0, -0.35, Z1 + 0.90), (X1 - X0 + 0.40, 0.72, 1.80), m["concrete"], solid=True)
    b.box((1.50, -0.35, Z0 - 0.85), (12.60, 0.72, 1.70), m["concrete"], solid=True)

    # Perimeter fieldstone wainscoting band (y = 0.00 .. 1.10 m, proud by 3 cm outside walls)
    b.wall("x", Z1 - T / 2.0 + 0.02, X0, X1, 1.10, m["stone"],
           gaps=[(4.80, 1.66, 0.00, 1.10)], thick=T + 0.04)
    b.wall("x", Z0 + T / 2.0 - 0.02, X0, X1, 1.10, m["stone"],
           gaps=[(5.20, 1.30, 0.00, 1.10)], thick=T + 0.04)
    b.wall("z", X0 + T / 2.0 - 0.02, Z0, Z1, 1.10, m["stone"], thick=T + 0.04)
    b.wall("z", X1 - T / 2.0 + 0.02, Z0, Z1, 1.10, m["stone"], thick=T + 0.04)

    # --- 2. Front Wall (+Z, height SOUTH_EAVE = 4.35 m) & Off-Centre Glulam Entry Porch ---
    fz = Z1 - T / 2.0
    # West two-thirds has three tall glulam-mullioned windows with amber upper lights;
    # East third has step-free 1.60 x 2.38 m open double wood doors at x = +4.80 m!
    front_gaps = [
        (-5.60, 2.10, 1.10, 3.55),
        (-2.60, 2.10, 1.10, 3.55),
        (0.40, 2.10, 1.10, 3.55),
        (4.80, 1.60, 0.00, 2.38),
    ]
    b.wall("x", fz, X0, X1, SOUTH_EAVE, m["cedar_siding"], gaps=front_gaps, bottom=1.10, thick=T)
    for wx in (-5.60, -2.60, 0.40):
        b.box((wx, 2.05, fz), (2.06, 1.88, 0.06), m["glass"])
        b.box((wx, 3.27, fz), (2.06, 0.54, 0.06), m["glass_amber"])
        b.hit((wx, 2.32, fz), (2.10, 2.45, 0.12))
        b.box((wx, 2.98, Z1 + 0.04), (2.14, 0.08, 0.10), m["glulam"])
        b.box((wx, 2.32, Z1 + 0.04), (0.08, 2.46, 0.10), m["glulam"])

    # Open double wood doors at x = +4.80 m + parish notice board (`sign_panel`) at x = +6.75 m
    for sx in (-0.76, 0.76):
        b.box((4.80 + sx, 1.18, Z1 - T - 0.36), (0.06, 2.32, 0.72), m["glulam"])
    b.box((6.75, 1.55, Z1 + 0.06), (1.15, 0.82, 0.06), m["glulam"])
    b.box((6.75, 1.55, Z1 + 0.10), (1.00, 0.68, 0.04), m["sign_panel"])

    # Covered East Glulam Front Porch Canopy (x = +2.10 .. +8.45 m, z = +7.60 .. +9.45 m)
    porch_pts = [(2.10, Z1 + 1.85), (8.45, Z1 + 1.85), (8.45, Z1), (2.10, Z1)]
    b.slab(porch_pts, 0.0, 0.0, m["roof"], solid=True,
           top_y=[2.88, 2.88, 3.45, 3.45], bottom_y=[2.72, 2.72, 3.29, 3.29])
    for px in (2.35, 5.95, 8.15):
        b.box((px, 1.38, Z1 + 1.65), (0.18, 2.76, 0.18), m["glulam"], solid=True)
    b.box((4.80, 2.86, Z1 + 0.90), (0.36, 0.14, 0.36), m["lamp"])

    # --- 3. Rear Wall (-Z, height NORTH_EAVE = 3.35 m) & Side Sloped Walls (-X, +X) ---
    bz = Z0 + T / 2.0
    rear_gaps = [
        (5.20, 1.25, 0.00, 2.30),     # step-free open kitchen rear doorway!
        (1.80, 1.80, 1.15, 2.55),
        (-2.60, 2.20, 1.15, 2.55),
    ]
    b.wall("x", bz, X0, X1, NORTH_EAVE, m["cedar_siding"], gaps=rear_gaps, bottom=1.10, thick=T)
    for wx, ww in ((1.80, 1.80), (-2.60, 2.20)):
        b.box((wx, 1.85, bz), (ww - 0.04, 1.38, 0.06), m["glass"])
        b.hit((wx, 1.85, bz), (ww, 1.40, 0.12))
    b.box((5.20, 2.48, Z0 - 0.48), (1.85, 0.12, 1.00), m["roof"], solid=True)
    b.box((4.62, 1.14, Z0 + T + 0.30), (0.06, 2.24, 0.58), m["glulam"])

    # West (-X) and East (+X) walls up to 3.35 m, plus trapezoidal upper sloped wall wedges!
    wx = X0 + T / 2.0
    ex = X1 - T / 2.0
    b.wall("z", wx, Z0, Z1, NORTH_EAVE, m["cedar_siding"],
           gaps=[(3.60, 2.00, 1.15, 2.85), (-1.80, 2.00, 1.15, 2.85)], bottom=1.10, thick=T)
    for wz in (3.60, -1.80):
        b.box((wx, 2.00, wz), (0.06, 1.68, 1.96), m["glass"])
        b.hit((wx, 2.00, wz), (0.12, 1.70, 2.00))
    b.wall("z", ex, Z0, Z1, NORTH_EAVE, m["cedar_siding"],
           gaps=[(4.20, 1.50, 1.15, 2.85), (-3.20, 1.60, 1.25, 2.65)], bottom=1.10, thick=T)
    for wz, ww, ws, wh in ((4.20, 1.50, 1.15, 2.85), (-3.20, 1.60, 1.25, 2.65)):
        b.box((ex, (ws + wh) / 2.0, wz), (0.06, wh - ws - 0.02, ww - 0.04), m["glass"])
        b.hit((ex, (ws + wh) / 2.0, wz), (0.12, wh - ws, ww))

    for side_x in (wx, ex):
        _sloped_side_wall(b, side_x, Z0, Z_SPLIT, NORTH_EAVE, NORTH_HIGH, NORTH_EAVE, m["cedar_siding"])
        _sloped_side_wall(b, side_x, Z_SPLIT, Z1, SOUTH_HIGH, SOUTH_EAVE, NORTH_EAVE, m["cedar_siding"])

    # Asymmetric Fieldstone Fireplace Chimney on Northwest Corner Only (x = -8.25 m, z = -5.40 m)
    b.box((X0 - 0.22, 3.35, -5.40), (0.95, 6.90, 1.45), m["stone"], solid=True)
    b.box((X0 - 0.22, 6.86, -5.40), (1.08, 0.14, 1.58), m["stone_dark"])

    # --- 4. Split-Saltbox Roof Planes & Vertical Amber Stained-Glass Clerestory Band ---
    # Lower north shed roof (z = Z0 - 0.45 .. Z_SPLIT + 0.05)
    n_roof = [(X0 - 0.40, Z_SPLIT + 0.05), (X1 + 0.40, Z_SPLIT + 0.05),
              (X1 + 0.40, Z0 - 0.45), (X0 - 0.40, Z0 - 0.45)]
    b.slab(n_roof, 0.0, 0.0, m["roof"], solid=True,
           top_y=[NORTH_HIGH + 0.18, NORTH_HIGH + 0.18, NORTH_EAVE + 0.08, NORTH_EAVE + 0.08],
           bottom_y=[NORTH_HIGH - 0.04, NORTH_HIGH - 0.04, NORTH_EAVE - 0.14, NORTH_EAVE - 0.14])

    # Vertical north-facing clerestory window wall at z = Z_SPLIT (+1.20 m, y = 5.05 .. 6.25 m)
    b.box((0.0, (NORTH_HIGH + SOUTH_HIGH) / 2.0, Z_SPLIT), (X1 - X0 - 0.40, SOUTH_HIGH - NORTH_HIGH, 0.10), m["glass_amber"], solid=True)
    for mx in (-6.0, -3.0, 0.0, 3.0, 6.0):
        b.box((mx, (NORTH_HIGH + SOUTH_HIGH) / 2.0, Z_SPLIT - 0.04), (0.14, SOUTH_HIGH - NORTH_HIGH, 0.18), m["glulam"])

    # Higher south shed roof (z = Z_SPLIT - 0.35 .. Z1 + 0.50)
    s_roof = [(X0 - 0.40, Z1 + 0.50), (X1 + 0.40, Z1 + 0.50),
              (X1 + 0.40, Z_SPLIT - 0.35), (X0 - 0.40, Z_SPLIT - 0.35)]
    b.slab(s_roof, 0.0, 0.0, m["roof"], solid=True,
           top_y=[SOUTH_EAVE + 0.08, SOUTH_EAVE + 0.08, SOUTH_HIGH + 0.24, SOUTH_HIGH + 0.24],
           bottom_y=[SOUTH_EAVE - 0.14, SOUTH_EAVE - 0.14, SOUTH_HIGH + 0.02, SOUTH_HIGH + 0.02])

    # --- 5. Walkable Interior: Fellowship Hall Tables, West Platform & Northeast Parish Kitchen ---
    # Parish kitchen partition walls (x = +2.80 .. +8.12 m, z = -7.32 .. +0.60 m):
    #   - Open 1.22 x 2.25 m kitchen doorway at z = -1.60 m on x = +2.80 m
    #   - Open 2.80 m wide x 1.15 m high serving counter pass-through hatch at z = -4.60 m!
    b.wall("z", 2.80, Z0 + T, 0.60, 3.30, m["plaster"],
           gaps=[(-1.60, 1.22, 0.00, 2.25), (-4.60, 2.80, 1.05, 2.20)], thick=0.18)
    b.wall("x", 0.60, 2.80, X1 - T, 3.30, m["plaster"],
           gaps=[(5.40, 1.30, 0.00, 2.25)], thick=0.18)
    # Stainless serving hatch counter ledge & kitchen stove and prep bench inside
    b.box((2.80, 1.03, -4.60), (0.56, 0.06, 2.86), m["stainless"], solid=True)
    b.box((7.35, 0.46, -4.20), (0.72, 0.92, 4.40), m["stainless"], solid=True)

    # Low wooden meeting and choir dais along west wall (x = -7.25 m, y = 0.00 .. 0.24 m) + wooden lectern
    b.box((-7.25, 0.12, 0.40), (1.70, 0.24, 5.20), m["glulam"], solid=True)
    b.box((-6.65, 0.76, 0.40), (0.52, 1.04, 0.62), m["cedar_siding"], solid=True)

    # Four folding fellowship banquet tables in main hall (wide 1.65 m+ aisles all round!)
    for tx in (-3.60, -0.40):
        for tz in (-3.20, 2.80):
            b.box((tx, 0.38, tz), (1.10, 0.76, 3.20), m["table_top"], solid=True)
            for cx_off in (-0.75, 0.75):
                b.box((tx + cx_off, 0.42, tz), (0.44, 0.84, 2.40), m["chair_metal"], solid=True)

    # Outdoor parish wooden picnic table on rear-west grass edge (-3.20, Z0 - 1.05)
    b.box((-3.20, 0.38, Z0 - 1.00), (1.85, 0.76, 1.25), m["cedar_siding"], solid=True)

    # Warm pendant hall lamps
    for lx in (-5.0, -1.0, 5.2):
        for lz in (-3.5, 3.2):
            b.box((lx, 3.15, lz), (0.36, 0.14, 0.36), m["lamp"])

    notes = (
        "Tern Street 1960s stone-and-glulam parish fellowship hall behind the A-frame church "
        "(17.6 x 18.2 m within the 20 x 20 m plot; split-clerestory ridge 6.49 m). Asymmetric "
        "split-level shed roofs with amber clerestory glazing band, fieldstone wainscoting and "
        "northwest chimney, cedar vertical siding, and east covered glulam porch (+Z) with "
        "1.60 x 2.38 m open double doors and parish notice board. Walkable maple-floored hall "
        "holds four banquet tables, west meeting dais with lectern, and northeast parish kitchen "
        "with serving hatch and 1.25 m rear yard door. Solid shape: solid-colonly."
    )
    record = oc.export(NAME, [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview(NAME, (27.0, 24.0, 9.0), shots=(("front", 326, 17), ("back", 146, 17)), middle=bl((0.0, 2.8, 0.2)))


if __name__ == "__main__":
    build()
