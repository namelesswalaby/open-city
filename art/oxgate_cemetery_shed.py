"""Oxgate municipal cemetery sexton's and groundskeeping tool shed (oxgate_cemetery_shed).

Asymmetrical small-town American cemetery maintenance and tool shed (~10.7 x 9.3 m, +Z loop-road front):
  * West enclosed clapboard and limestone-skirt tool house under a dark-slate gable roof with an
    off-center brick stovepipe chimney, wide open double mower doors (+Z) on iron strap hinges,
    sexton's workbench window, blank grounds sign_panel, and an open rear walk-through door (-Z).
  * Walkable concrete tool-house floor holding a sexton's marker-repair workbench, shovel and pickaxe
    wall rack, and a parked green municipal walk-behind turf mower along the west wall.
  * Attached lower east (+X) open-sided timber lean-to under a sloped galvanized tin roof sheltering
    timber-cribbed topsoil and gravel backfill bins, stacked spare limestone plot curbstones, a green
    steel wheelbarrow, and watering cans on an outdoor potting shelf (fits strictly inside 12 x 12 m).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "siding_olive": "#b7bca8",
    "limestone": "#c6beaa",
    "trim_green": "#254a36",
    "slate_roof": "#353a42",
    "tin_galv": "#79828a",
    "brick_red": "#8c3d2e",
    "timber": "#8a613d",
    "wood_dark": "#593c24",
    "soil_dark": "#3d2e22",
    "gravel_grey": "#8d8a82",
    "mower_green": "#2c6b3f",
    "wheel_dark": "#23262b",
    "concrete": "#98948c",
    "glass": "#2e4554",
    "bulb_warm": "#fff0b8",
    "sign_panel": "#f3efe2",
}

FLOOR_Y = 0.04
T = 0.22


def build():
    oc.reset()
    shiny = ("glass", "tin_galv", "mower_green", "bulb_warm")
    m = {k: oc.mat(k, v, rough=0.30 if k in shiny else 0.88) for k, v in COLOURS.items()}
    b = Build("oxgate_cemetery_shed")
    b.first = m["siding_olive"]

    # Footprint strictly inside 12 x 12 m:
    # West enclosed tool house: x = -5.05 .. +1.55 (6.60 m), z = -4.10 .. +3.50 (7.60 m), eaves 3.15 m
    # East open timber lean-to: x = +1.55 .. +5.05 (3.50 m), z = -3.60 .. +2.90 (6.50 m), sloped roof 2.96 -> 2.30 m
    x0, x1, x2 = -5.05, 1.55, 5.05
    z0, z1 = -4.10, 3.50
    zl0, zl1 = -3.60, 2.90
    h_shed = 3.15

    # --- 1. Sunken Footings (y <= 0.00) & Step-Free Walkable Concrete Floors (y = 0.00 .. 0.04) ---
    b.box((-1.75, -0.22, -0.30), (6.64, 0.44, 7.64), m["limestone"], solid=True)
    b.box((3.30, -0.20, -0.35), (3.52, 0.40, 6.54), m["concrete"], solid=True)
    b.box((-2.55, -0.16, 4.02), (2.90, 0.32, 1.04), m["concrete"], solid=True)

    b.box((-1.75, FLOOR_Y / 2.0, -0.30), (6.56, FLOOR_Y, 7.56), m["concrete"], solid=True)
    b.box((3.30, FLOOR_Y / 2.0, -0.35), (3.48, FLOOR_Y, 6.50), m["concrete"], solid=True)
    b.box((-2.55, 0.02, 4.02), (2.90, 0.04, 1.04), m["concrete"], solid=True)
    b.box((-0.65, 0.02, z0 - 0.50), (1.80, 0.04, 0.96), m["concrete"], solid=True)

    b.box((-1.75, h_shed - 0.10, -0.30), (6.12, 0.10, 7.12), m["timber"], solid=True)

    # --- 2. West Enclosed Clapboard & Limestone-Skirt Tool House Walls ---
    # Front (+Z at z1 = +3.50): wide open 2.25 x 2.32 m double mower doorway at x = -2.55 + window at +0.25
    b.wall("x", z1 - T / 2.0, x0, x1, h_shed, m["siding_olive"],
           gaps=[
               (-2.55, 2.25, 0.00, 2.32),
               (0.25, 1.35, 0.96, 2.18),
           ],
           thick=T, bottom=FLOOR_Y)
    b.box((0.25, 1.57, z1 - T / 2.0), (1.29, 1.18, 0.05), m["glass"], solid=True)
    b.box((0.25, 0.92, z1 + 0.04), (1.50, 0.08, 0.12), m["trim_green"])
    # Open Z-braced green double barn doors swung wide outward on iron strap hinges!
    b.box((-2.55, 2.37, z1 + 0.04), (2.48, 0.10, 0.12), m["trim_green"])
    for side in (-1, 1):
        hx = -2.55 + side * 1.16
        b.box((hx + side * 0.05, 1.16, z1 + 0.54), (0.07, 2.24, 1.06), m["trim_green"], solid=True)
        for hy_hinge in (0.48, 1.88):
            b.box((hx + side * 0.09, hy_hinge, z1 + 0.34), (0.03, 0.08, 0.52), m["wheel_dark"])

    # Blank groundskeeping sign_panel beside front window
    b.box((0.25, 2.58, z1 + 0.04), (1.66, 0.38, 0.06), m["trim_green"])
    b.box((0.25, 2.58, z1 + 0.08), (1.50, 0.26, 0.03), m["sign_panel"])

    # Rear (-Z at z0 = -4.10): open walk-through rear door at x = -0.65 (1.20 x 2.18 m) + rear tool window at -3.35
    b.wall("x", z0 + T / 2.0, x0, x1, h_shed, m["siding_olive"],
           gaps=[
               (-3.35, 1.30, 1.05, 2.18),
               (-0.65, 1.20, 0.00, 2.18),
           ],
           thick=T, bottom=FLOOR_Y)
    b.box((-3.35, 1.615, z0 + T / 2.0), (1.24, 1.09, 0.05), m["glass"], solid=True)
    b.box((-3.35, 1.01, z0 - 0.04), (1.44, 0.08, 0.12), m["trim_green"])
    b.box((-0.65, 2.23, z0 - 0.04), (1.38, 0.10, 0.12), m["trim_green"])
    b.box((0.32, 1.08, z0 - 0.08), (0.72, 2.10, 0.06), m["trim_green"], solid=True)

    # West (-X at x0 = -5.05) wall with side window & limestone base course
    b.wall("z", x0 + T / 2.0, z0 + T, z1 - T, h_shed, m["siding_olive"],
           gaps=[(-0.30, 1.50, 1.02, 2.20)], thick=T, bottom=FLOOR_Y)
    b.box((x0 + T / 2.0, 1.61, -0.30), (0.05, 1.14, 1.44), m["glass"], solid=True)
    b.box((x0 - 0.04, 0.98, -0.30), (0.12, 0.08, 1.64), m["trim_green"])
    b.box((x0 - 0.03, 0.36, -0.30), (0.06, 0.64, 7.62), m["limestone"])

    # East (+X at x1 = +1.55) wall with open side doorway (z = +0.55, 1.25 x 2.18 m) out into the open lean-to!
    b.wall("z", x1 - T / 2.0, z0 + T, z1 - T, h_shed, m["siding_olive"],
           gaps=[(0.55, 1.25, 0.00, 2.18)], thick=T, bottom=FLOOR_Y)

    # Dark-slate gable roof over west tool house + off-center red-brick stovepipe chimney on west slope!
    b.gable((-1.75, h_shed, -0.30), (7.06, 8.08), 1.38, m["slate_roof"], ridge="z", ends=m["siding_olive"])
    b.box((-3.85, 3.85, -2.40), (0.58, 1.85, 0.58), m["brick_red"], solid=True)
    b.box((-3.85, 4.82, -2.40), (0.68, 0.10, 0.68), m["limestone"])

    # --- 3. East Open-Sided Timber Topsoil, Gravel & Equipment Lean-To (x = +1.55 .. +5.05) ---
    # Timber posts along east edge (+4.88) & diagonal knee braces
    for pz_l in (zl0 + 0.16, -0.35, zl1 - 0.16):
        b.box((4.88, 1.15, pz_l), (0.16, 2.26, 0.16), m["timber"], solid=True)
    b.box((4.88, 2.28, -0.35), (0.18, 0.14, 6.50), m["timber"], solid=True)
    b.beam((4.88, 1.82, zl1 - 0.16), (4.88, 2.24, zl1 - 0.72), 0.09, 0.09, m["timber"])
    b.beam((4.88, 1.82, zl0 + 0.16), (4.88, 2.24, zl0 + 0.72), 0.09, 0.09, m["timber"])

    # Sloped corrugated galvanized tin roof over east lean-to (2.98 at x1 down to 2.34 at x2)
    b.slab(
        [(x1 - 0.04, zl0 - 0.22), (x2 + 0.22, zl0 - 0.22), (x2 + 0.22, zl1 + 0.22), (x1 - 0.04, zl1 + 0.22)],
        2.32,
        3.10,
        m["tin_galv"],
        solid=True,
        top_y=[3.10, 2.44, 2.44, 3.10],
        bottom_y=[2.98, 2.32, 2.32, 2.98],
    )

    # Two heavy timber-cribbed backfill bins at rear of lean-to (z = -3.50 .. -1.45): dark topsoil & grey gravel!
    b.wall("x", -3.48, 1.60, 4.82, 0.92, m["wood_dark"], thick=0.14, bottom=FLOOR_Y)
    for bx_div in (3.22, 4.76):
        b.wall("z", bx_div, -3.40, -1.55, 0.86, m["wood_dark"], thick=0.12, bottom=FLOOR_Y)
    # Mounded dark topsoil in inner bay & crushed limestone gravel in outer bay
    b.seen.prism((2.42, 2.48, FLOOR_Y + 0.02, 1.44, 1.78), (2.42, 2.55, 0.74, 0.76, 0.92), m["soil_dark"])
    b.solid.prism((2.42, 2.48, FLOOR_Y + 0.02, 1.44, 1.78), (2.42, 2.55, 0.74, 0.76, 0.92), b.first)
    b.seen.prism((3.98, 2.48, FLOOR_Y + 0.02, 1.38, 1.78), (3.98, 2.55, 0.68, 0.72, 0.90), m["gravel_grey"])
    b.solid.prism((3.98, 2.48, FLOOR_Y + 0.02, 1.38, 1.78), (3.98, 2.55, 0.68, 0.72, 0.90), b.first)

    # Stacked spare blank limestone plot curbstones & outdoor potting table with watering cans along east posts
    for sy_st, sx_st in ((0.14, 4.25), (0.34, 4.28)):
        b.box((sx_st, FLOOR_Y + sy_st, 2.15), (0.86, 0.18, 0.48), m["limestone"], solid=True)
    # Green steel single-wheel cemetery wheelbarrow parked under lean-to at (3.55, z = +0.55)
    b.seen.disc(bl((3.55, FLOOR_Y + 0.20, 1.15)), 0.18, 0.08, m["wheel_dark"], axis="x", sides=10)
    b.seen.prism((3.55, -0.60, FLOOR_Y + 0.26, 0.56, 0.84), (3.55, -0.56, FLOOR_Y + 0.58, 0.68, 1.02), m["mower_green"])
    b.solid.prism((3.55, -0.60, FLOOR_Y + 0.26, 0.56, 0.84), (3.55, -0.56, FLOOR_Y + 0.58, 0.68, 1.02), b.first)
    for hx_wb in (3.32, 3.78):
        b.beam((hx_wb, FLOOR_Y + 0.20, 1.12), (hx_wb, FLOOR_Y + 0.46, -0.15), 0.05, 0.05, m["timber"])
        b.box((hx_wb, FLOOR_Y + 0.15, 0.12), (0.05, 0.28, 0.05), m["wheel_dark"])

    # --- 4. Walkable Tool-House Interior (Wide clear path x = -3.10 .. -0.15 from front mower doors to rear door!) ---
    # Sexton's marker-repair oak workbench under front-east window (x = +0.55, z = +2.45) + two green watering cans
    b.box((0.55, FLOOR_Y + 0.44, 2.45), (1.42, 0.88, 0.72), m["timber"], solid=True)
    b.box((0.55, FLOOR_Y + 0.91, 2.45), (1.50, 0.06, 0.78), m["wood_dark"])
    for wx_can in (0.15, 0.82):
        b.seen.disc(bl((wx_can, FLOOR_Y + 1.08, 2.45)), 0.11, 0.26, m["mower_green"], axis="z", sides=8)

    # Shovel, spade & pickaxe rack along east wall south of lean-to doorway (x = +1.30, z = -2.20)
    b.box((1.32, 1.35, -2.20), (0.14, 0.10, 1.90), m["wood_dark"])
    for tz_tool in (-2.90, -2.45, -2.00, -1.55):
        b.beam((1.28, FLOOR_Y + 0.24, tz_tool), (1.30, 1.62, tz_tool), 0.045, 0.045, m["timber"])
        b.box((1.28, FLOOR_Y + 0.14, tz_tool), (0.04, 0.24, 0.18), m["tin_galv"])

    # Parked green commercial walk-behind cemetery turf mower along west wall (x = -4.25, z = +0.40)
    b.box((-4.25, FLOOR_Y + 0.22, 0.55), (0.86, 0.26, 1.12), m["mower_green"], solid=True)
    b.seen.disc(bl((-4.25, FLOOR_Y + 0.44, 0.48)), 0.22, 0.22, m["wheel_dark"], axis="z", sides=10)
    for mx_h in (-4.52, -3.98):
        b.beam((mx_h, FLOOR_Y + 0.30, 0.05), (mx_h, FLOOR_Y + 0.98, -0.58), 0.045, 0.045, m["wheel_dark"])
    b.box((-4.25, FLOOR_Y + 0.98, -0.58), (0.58, 0.045, 0.045), m["wheel_dark"])

    # Warm ceiling utility bulb inside tool shed
    b.box((-1.75, h_shed - 0.16, -0.20), (0.22, 0.10, 1.20), m["bulb_warm"])

    notes = (
        "Oxgate municipal cemetery sexton's and groundskeeping tool shed (oxgate_cemetery_shed, "
        "asymmetrical 10.6 x 9.2 m footprint inside 12 x 12 m site, +Z cemetery loop front): olive "
        "clapboard tool house on a limestone base skirt under a dark-slate gable roof with off-center "
        "red-brick stovepipe chimney, swung-open double mower doors (+Z), blank grounds sign_panel, "
        "sexton's workbench, shovel rack, commercial walk-behind turf mower, and open rear walk-through "
        "door, joined to a lower open-sided east timber lean-to under a galvanized tin roof sheltering "
        "topsoil and gravel backfill bins, spare limestone curbstones, and a green wheelbarrow. Step-free "
        "walkable floor throughout. Solid collider: solid-colonly."
    )
    record = oc.export("oxgate_cemetery_shed", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("oxgate_cemetery_shed", record["size_m"])
    return record


if __name__ == "__main__":
    build()
