"""Oxgate municipal ballfield painted concrete-block players' dugout and gear bay (oxgate_ballfield_dugout).

Asymmetrical small-town American ballfield dugout (~10.4 x 3.2 m, +Z diamond foul-line front):
  * Main 8.0 m painted buff concrete-block players' shelter under a backward-sloping dark-green steel
    shed roof with yellow foul-ball lip padding, blank team sign_panel header, waist-high chain-link
    front guard screen with yellow padded top bar, and two wide step-free walk-in end openings.
  * Walkable concrete dugout floor with long cedar team bench, upper helmet cubby shelf, home-plate-end
    upright bat rack with bats, lineup board, and an orange insulated team water jug on a stand.
  * Attached lower 2.0 m east (+X) lime-chalk and drag-rake equipment closet with an open doorway.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "block_buff": "#dfd8c5",
    "trim_green": "#224d37",
    "roof_green": "#2d4237",
    "pad_yellow": "#e0a826",
    "cedar": "#996b42",
    "wood_dark": "#5e4026",
    "pipe_galv": "#9aa3ac",
    "wire_galv": "#b4bdc6",
    "cooler_orange": "#d95b24",
    "lid_white": "#f2efe8",
    "helmet_blue": "#2b5685",
    "concrete": "#9a968e",
    "steel_dark": "#2d3238",
    "sign_panel": "#f3efe2",
}

FLOOR_Y = 0.04
T = 0.22


def add_guard_mesh(b, x0, x1, y0, y1, z, wire_mat, thick=0.018, step=0.38):
    """Open diagonal chain-link wire mesh inside front dugout safety rail."""
    span = x1 - x0
    h = y1 - y0
    t = -h
    while t < span + 0.01:
        u0 = max(0.0, -t)
        u1 = min(h, span - t)
        if u1 - u0 > 0.10:
            b.beam((x0 + t + u0, y0 + u0, z), (x0 + t + u1, y0 + u1, z), thick, thick, wire_mat)
            b.beam((x0 + t + u0, y1 - u0, z), (x0 + t + u1, y1 - u1, z), thick, thick, wire_mat)
        t += step


def build():
    oc.reset()
    shiny = ("pipe_galv", "wire_galv", "pad_yellow", "cooler_orange", "helmet_blue")
    m = {k: oc.mat(k, v, rough=0.30 if k in shiny else 0.86) for k, v in COLOURS.items()}
    b = Build("oxgate_ballfield_dugout")
    b.first = m["block_buff"]

    # Main dugout shelter: x = -5.00 .. +3.00 (8.00 m), z = -1.45 .. +1.35 (2.80 m)
    # Attached east gear closet: x = +3.00 .. +5.05 (2.05 m), z = -1.45 .. +1.05 (2.50 m)
    x0, xm, x1 = -5.00, 3.00, 5.05
    z0, z1, ze1 = -1.45, 1.35, 1.05
    h_rear, h_front = 2.42, 2.86
    hc_rear, hc_front = 2.16, 2.50

    # --- 1. Sunken Footing & Step-Free Walkable Concrete Slab (y = 0.00 .. 0.04) ---
    b.box((-1.00, -0.18, -0.05), (8.04, 0.36, 2.86), m["concrete"], solid=True)
    b.box((4.02, -0.18, -0.20), (2.06, 0.36, 2.56), m["concrete"], solid=True)
    b.box((-1.00, FLOOR_Y / 2.0, -0.05), (8.04, FLOOR_Y, 2.86), m["concrete"], solid=True)
    b.box((4.02, FLOOR_Y / 2.0, -0.20), (2.06, FLOOR_Y, 2.56), m["concrete"], solid=True)

    # --- 2. Main Dugout CMU Back & End Walls + Sloped Roof with Yellow Foul-Ball Lip Pad ---
    # Rear wall (-Z at z0 = -1.45) with high ventilation louvers & green painted bond-beam stripe
    b.wall("x", z0 + T / 2.0, x0, xm, h_rear, m["block_buff"],
           gaps=[(-2.80, 1.60, 1.82, 2.18), (0.80, 1.60, 1.82, 2.18)],
           thick=T, bottom=FLOOR_Y)
    for vx in (-2.80, 0.80):
        b.box((vx, 2.00, z0 + T / 2.0), (1.56, 0.32, 0.08), m["steel_dark"], solid=True)
    b.box((-1.00, 2.28, z0 - 0.02), (8.04, 0.20, 0.04), m["trim_green"])

    # West (-X at x0) & shared divider wall (at xm) sloped to match roof pitch
    b.wall("z", x0 + T / 2.0, z0 + T, z1, h_rear, m["block_buff"], thick=T, bottom=FLOOR_Y)
    b.seen.prism((x0 + T / 2.0, 0.05, h_rear, T, 2.58), (x0 + T / 2.0, -z1 + 0.04, h_front, T, 0.08), m["block_buff"])
    b.solid.prism((x0 + T / 2.0, 0.05, h_rear, T, 2.58), (x0 + T / 2.0, -z1 + 0.04, h_front, T, 0.08), b.first)

    b.wall("z", xm - T / 2.0, z0 + T, z1, h_rear, m["block_buff"], thick=T, bottom=FLOOR_Y)
    b.seen.prism((xm - T / 2.0, 0.05, h_rear, T, 2.58), (xm - T / 2.0, -z1 + 0.04, h_front, T, 0.08), m["block_buff"])
    b.solid.prism((xm - T / 2.0, 0.05, h_rear, T, 2.58), (xm - T / 2.0, -z1 + 0.04, h_front, T, 0.08), b.first)

    # Front (+Z) galvanized support columns leaving two wide step-free walk-in doorways:
    # West entry: x = -4.78 .. -3.32 (1.46 m clear!); East entry: x = +1.42 .. +2.78 (1.36 m clear!)
    for px_f in (-3.25, -0.95, 1.35):
        b.box((px_f, (FLOOR_Y + h_front) / 2.0, z1 - 0.08), (0.11, h_front - FLOOR_Y, 0.11), m["pipe_galv"], solid=True)

    # Backward-sloping corrugated green steel shed roof over main dugout (h_front 2.98 -> h_rear 2.48)
    b.slab(
        [(x0 - 0.16, z0 - 0.22), (xm + 0.10, z0 - 0.22), (xm + 0.10, z1 + 0.28), (x0 - 0.16, z1 + 0.28)],
        2.38,
        3.02,
        m["roof_green"],
        solid=True,
        top_y=[2.50, 2.50, 3.02, 3.02],
        bottom_y=[2.38, 2.38, 2.88, 2.88],
    )
    # Protective yellow padded foul-ball cushion across front eave & blank team sign_panel header
    b.box((-1.00, 2.94, z1 + 0.31), (8.28, 0.18, 0.10), m["pad_yellow"], solid=True)
    b.box((-0.95, 2.70, z1 - 0.02), (3.40, 0.30, 0.08), m["trim_green"])
    b.box((-0.95, 2.70, z1 + 0.03), (3.22, 0.20, 0.03), m["sign_panel"])

    # --- 3. Front Waist-High Chain-Link Safety Guard Rail with Yellow Padded Leaning Bar ---
    # Spans x = -3.25 .. +1.35 at z = z1 - 0.08 (height 1.14 m), leaving both end entries completely clear!
    gz = z1 - 0.08
    b.box((-0.95, 0.12, gz), (4.60, 0.06, 0.06), m["pipe_galv"], solid=True)
    b.box((-0.95, 1.12, gz), (4.72, 0.13, 0.14), m["pad_yellow"], solid=True)
    add_guard_mesh(b, -3.19, -1.01, 0.16, 1.05, gz, m["wire_galv"])
    add_guard_mesh(b, -0.89, 1.29, 0.16, 1.05, gz, m["wire_galv"])
    b.box((-0.95, 0.60, gz), (4.60, 1.08, 0.10), m["pipe_galv"], solid=True, seen=False)

    # --- 4. Walkable Dugout Interior: Long Team Bench, Helmet Cubby Shelf, Bat Rack & Water Cooler ---
    # Long cedar team bench along rear wall (z = -0.92, x = -4.20 .. +2.05), leaving z = -0.55 .. +1.20 clear aisle!
    b.box((-1.08, FLOOR_Y + 0.43, -0.94), (6.24, 0.06, 0.38), m["cedar"], solid=True)
    b.box((-1.08, FLOOR_Y + 0.72, -1.16), (6.24, 0.24, 0.05), m["cedar"])
    for lx_b in (-3.85, -2.00, -0.15, 1.70):
        b.box((lx_b, FLOOR_Y + 0.21, -0.94), (0.08, 0.40, 0.34), m["trim_green"], solid=True)

    # Upper players' helmet & glove cubby shelf on back wall (y = 1.62 m) with three blue batting helmets
    b.box((-1.15, 1.58, -1.04), (5.20, 0.06, 0.36), m["wood_dark"], solid=True)
    for cx_div in (-3.65, -2.40, -1.15, 0.10, 1.35):
        b.box((cx_div, 1.70, -1.04), (0.04, 0.22, 0.34), m["wood_dark"])
    for hx_b in (-3.05, -1.78, 0.72):
        b.box((hx_b, 1.70, -1.02), (0.24, 0.18, 0.26), m["helmet_blue"])

    # Lineup clipboard (sign_panel) on back wall near east entrance
    b.box((2.15, 1.48, z0 + T + 0.02), (0.44, 0.58, 0.03), m["wood_dark"])
    b.box((2.15, 1.48, z0 + T + 0.04), (0.36, 0.48, 0.02), m["sign_panel"])

    # Home-plate-end upright wooden bat rack against west wall (x = -4.64, z = -0.20)
    b.box((-4.64, FLOOR_Y + 0.52, -0.20), (0.24, 0.06, 0.96), m["wood_dark"], solid=True)
    b.box((-4.64, FLOOR_Y + 0.08, -0.20), (0.26, 0.08, 0.98), m["wood_dark"], solid=True)
    for bz_bat, b_mat in ((-0.52, m["cedar"]), (-0.30, m["pipe_galv"]), (-0.08, m["cedar"]), (0.16, m["wood_dark"])):
        b.beam((-4.62, FLOOR_Y + 0.12, bz_bat), (-4.60, FLOOR_Y + 0.98, bz_bat), 0.055, 0.055, b_mat)

    # Orange cylindrical team water cooler on wooden stand at x = +2.42, z = -0.92
    b.box((2.42, FLOOR_Y + 0.28, -0.92), (0.46, 0.54, 0.46), m["wood_dark"], solid=True)
    b.seen.disc(bl((2.42, FLOOR_Y + 0.81, -0.92)), 0.21, 0.52, m["cooler_orange"], axis="z", sides=10)
    b.seen.disc(bl((2.42, FLOOR_Y + 1.09, -0.92)), 0.22, 0.06, m["lid_white"], axis="z", sides=10)
    b.box((2.42, FLOOR_Y + 0.82, -0.92), (0.26, 0.52, 0.26), m["cooler_orange"], solid=True, seen=False)

    # --- 5. Attached Lower East (+X) Groundskeeper Chalk & Drag-Rake Closet (x = +3.00 .. +5.05) ---
    b.wall("x", z0 + T / 2.0, xm, x1, hc_rear, m["trim_green"], thick=T, bottom=FLOOR_Y)
    b.wall("z", x1 - T / 2.0, z0 + T, ze1 - T, hc_rear, m["trim_green"], thick=T, bottom=FLOOR_Y)
    # Front (+Z at ze1 = +1.05): open 1.15 x 2.08 m walk-in closet doorway at x = +3.98!
    b.wall("x", ze1 - T / 2.0, xm, x1, hc_front, m["trim_green"],
           gaps=[(3.98, 1.15, 0.00, 2.08)], thick=T, bottom=FLOOR_Y)
    # Open closet door swung out against east pier
    b.box((4.88, FLOOR_Y + 1.02, ze1 + 0.42), (0.06, 2.02, 0.82), m["trim_green"], solid=True)

    # Sloped green shed roof over gear closet
    b.slab(
        [(xm - 0.02, z0 - 0.18), (x1 + 0.16, z0 - 0.18), (x1 + 0.16, ze1 + 0.20), (xm - 0.02, ze1 + 0.20)],
        2.12,
        2.60,
        m["roof_green"],
        solid=True,
        top_y=[2.24, 2.24, 2.60, 2.60],
        bottom_y=[2.12, 2.12, 2.48, 2.48],
    )
    # Stacked white baseline-chalk bags & drag rake visible inside gear closet (clear of door entry)
    b.box((3.52, FLOOR_Y + 0.14, -0.95), (0.58, 0.24, 0.40), m["lid_white"], solid=True)
    b.box((3.54, FLOOR_Y + 0.36, -0.95), (0.54, 0.20, 0.38), m["lid_white"], solid=True)
    b.beam((4.62, FLOOR_Y + 0.06, -0.95), (4.68, FLOOR_Y + 1.65, -1.12), 0.05, 0.05, m["cedar"])
    b.box((4.62, FLOOR_Y + 0.08, -0.90), (0.52, 0.08, 0.10), m["pipe_galv"])

    notes = (
        "Oxgate municipal ballfield players' dugout (oxgate_ballfield_dugout, asymmetrical 10.4 x 3.1 m "
        "footprint, +Z diamond front): painted buff concrete-block shelter with green steel shed roof, "
        "yellow foul-ball fascia pad, blank team sign_panel header, waist-high chain-link guard screen "
        "with yellow leaning rail, two wide step-free walk-in end openings, cedar team bench, helmet cubby "
        "shelf, upright bat rack, lineup board, and orange water jug, joined to a lower east baseline-chalk "
        "and drag-rake closet with open doorway. Solid collider: solid-colonly."
    )
    record = oc.export("oxgate_ballfield_dugout", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("oxgate_ballfield_dugout", record["size_m"])
    return record


if __name__ == "__main__":
    build()
