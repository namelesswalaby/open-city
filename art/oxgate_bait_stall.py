"""Oxgate south-highway farm stall and bait shop (oxgate_bait_stall).

Asymmetrical small-town American country roadside bait shop and farm stall (~10.6 x 8.8 m, +Z front):
  * West whitewashed clapboard bait room with forest-green trim under a barn-red gable roof, blank
    front gable sign_panel, covered front porch holding a white steel bagged-ice chest, and a hanging
    red-and-white round fishing-bobber sign emblem on the corner post.
  * Attached lower open-sided rough-pine farm stall lean-to on the east under a sloped galvanized tin
    roof with tiered wooden display tables stocked with egg cartons, baskets of brown and white eggs,
    honey jars, and produce crates, plus a turn-taker's wooden stool.
  * Rear gravel apron with timber worm-bedding bin, stacked wooden egg crates, and blue rain barrel.
  * Step-free walkable floor connecting the open 1.35 x 2.25 m front bait door, tackle counter, live
    bait tank, upright worm fridge, open side doorway into the east farm stall, and open 1.20 x 2.20 m
    rear door.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "clapboard_cream": "#ebe5d5",
    "trim_green": "#2b523d",
    "pine_raw": "#9c7349",
    "wood_dark": "#634429",
    "roof_red": "#8c352b",
    "tin_galv": "#6e7780",
    "concrete": "#9a968d",
    "floor_plank": "#85613e",
    "ice_white": "#eef2f5",
    "ice_blue": "#367ba6",
    "bobber_red": "#cc2d26",
    "egg_carton": "#b8b0a0",
    "egg_brown": "#b87f4c",
    "egg_white": "#f5f2eb",
    "honey_amber": "#d99326",
    "produce_red": "#bf3b2e",
    "soil_dark": "#3b2c20",
    "steel_dark": "#262a30",
    "glass": "#2b4150",
    "bulb_warm": "#fff0b8",
    "sign_panel": "#f3efe2",
}

FLOOR_Y = 0.04
T = 0.22


def add_fishing_bobber(b, px, py, pz, m):
    """Classic red-and-white round fishing-bobber emblem hung forward from central porch post."""
    b.beam((px, py + 0.36, pz + 0.06), (px, py + 0.36, pz + 0.72), 0.08, 0.08, m["wood_dark"])
    b.beam((px, py + 0.06, pz + 0.06), (px, py + 0.34, pz + 0.52), 0.06, 0.06, m["wood_dark"])
    bx, bz = px, pz + 0.66
    b.beam((bx, py + 0.34, bz), (bx, py + 0.18, bz), 0.04, 0.04, m["steel_dark"])
    # Bottom white hemisphere + top red hemisphere + top stem button
    b.seen.lathe(
        (bx, -bz),
        [
            (py - 0.34, 0.06),
            (py - 0.26, 0.19),
            (py - 0.13, 0.27),
            (py - 0.02, 0.29),
        ],
        10,
        m["ice_white"],
    )
    b.seen.lathe(
        (bx, -bz),
        [
            (py - 0.02, 0.29),
            (py + 0.09, 0.27),
            (py + 0.20, 0.17),
            (py + 0.26, 0.07),
        ],
        10,
        m["bobber_red"],
    )
    b.seen.disc(bl((bx, py + 0.30, bz)), 0.05, 0.09, m["ice_white"], axis="z", sides=8)


def build():
    oc.reset()
    shiny = ("glass", "ice_white", "ice_blue", "bobber_red", "honey_amber", "bulb_warm")
    m = {k: oc.mat(k, v, rough=0.28 if k in shiny else 0.88) for k, v in COLOURS.items()}
    b = Build("oxgate_bait_stall")
    b.first = m["clapboard_cream"]

    # West enclosed clapboard bait room: x = -5.10 .. +0.80 (5.90 m), z = -3.30 .. +2.70 (6.00 m), eaves 3.30 m
    # Covered front bait porch:         x = -5.10 .. +0.80 (5.90 m), z = +2.70 .. +4.25 (1.55 m)
    # East open-air covered farm stall: x = +0.80 .. +5.10 (4.30 m), z = -2.30 .. +3.55 (5.85 m), sloped roof 3.15 -> 2.48 m
    x0, x1, x2 = -5.10, 0.80, 5.10
    z0, z1, zp = -3.30, 2.70, 4.25
    zs0, zs1 = -2.30, 3.55
    h_bait = 3.30

    # --- 1. Tucked Ground Footings (y <= 0.00) & Step-Free Walkable Floors (y = 0.00 .. 0.04) ---
    b.box((-2.15, -0.20, 0.46), (5.82, 0.40, 7.46), m["concrete"], solid=True)
    b.box((2.92, -0.20, 0.62), (4.22, 0.40, 5.78), m["concrete"], solid=True)

    b.box((-2.15, FLOOR_Y / 2.0, -0.30), (5.78, FLOOR_Y, 5.88), m["floor_plank"], solid=True)
    b.box((-2.15, FLOOR_Y / 2.0, 3.48), (5.86, FLOOR_Y, 1.56), m["floor_plank"], solid=True)
    b.box((2.92, FLOOR_Y / 2.0, 0.62), (4.24, FLOOR_Y, 5.82), m["concrete"], solid=True)
    b.box((-1.55, 0.02, z0 - 0.52), (2.20, 0.04, 1.00), m["concrete"], solid=True)

    b.box((-2.15, h_bait - 0.10, -0.30), (5.50, 0.10, 5.60), m["clapboard_cream"], solid=True)

    # --- 2. West Enclosed Clapboard Bait Shop Walls ---
    # Front (+Z at z1 = +2.70): bait shop window (-3.65) + open walk-in front door (-1.35, 1.35 x 2.25)
    b.wall("x", z1 - T / 2.0, x0, x1, h_bait, m["clapboard_cream"],
           gaps=[
               (-3.65, 1.75, 0.88, 2.28),
               (-1.35, 1.35, 0.00, 2.25),
           ],
           thick=T, bottom=0.0)
    b.box((-3.65, 1.58, z1 - T / 2.0), (1.69, 1.36, 0.05), m["glass"], solid=True)
    b.box((-3.65, 0.84, z1 + 0.04), (1.90, 0.08, 0.12), m["trim_green"])
    b.box((-3.65, 2.32, z1 + 0.03), (1.90, 0.08, 0.10), m["trim_green"])

    # Open front door frame + inward-swung green plank door
    for jx in (-2.06, -0.64):
        b.box((jx, 1.14, z1 + 0.03), (0.08, 2.28, 0.10), m["trim_green"])
    b.box((-1.35, 2.29, z1 + 0.03), (1.50, 0.09, 0.10), m["trim_green"])
    b.box((-0.72, 1.11, z1 - T - 0.38), (0.06, 2.18, 0.72), m["trim_green"], solid=True)

    # Rear (-Z at z0 = -3.30): open rear door (-1.55, 1.20 x 2.20) + small rear window (-3.75)
    b.wall("x", z0 + T / 2.0, x0, x1, h_bait, m["clapboard_cream"],
           gaps=[
               (-3.75, 1.25, 1.05, 2.22),
               (-1.55, 1.20, 0.00, 2.20),
           ],
           thick=T, bottom=0.0)
    b.box((-3.75, 1.635, z0 + T / 2.0), (1.19, 1.13, 0.05), m["glass"], solid=True)
    b.box((-3.75, 1.01, z0 - 0.03), (1.38, 0.08, 0.10), m["trim_green"])
    b.box((-1.55, 2.25, z0 - 0.03), (1.36, 0.09, 0.10), m["trim_green"])
    b.box((-0.58, 1.09, z0 - 0.07), (0.74, 2.14, 0.06), m["trim_green"], solid=True)

    # West (-X) outer wall & East (+X at x1 = +0.80) shared wall with open side doorway (+0.35, 1.30 x 2.20) into farm stall!
    b.wall("z", x0 + T / 2.0, z0 + T, z1 - T, h_bait, m["clapboard_cream"],
           gaps=[(-0.20, 1.50, 0.96, 2.25)], thick=T, bottom=0.0)
    b.box((x0 + T / 2.0, 1.605, -0.20), (0.05, 1.25, 1.44), m["glass"], solid=True)
    b.box((x0 - 0.03, 0.92, -0.20), (0.10, 0.08, 1.64), m["trim_green"])

    b.wall("z", x1 - T / 2.0, z0 + T, z1 - T, h_bait, m["clapboard_cream"],
           gaps=[(0.35, 1.30, 0.00, 2.20)], thick=T, bottom=0.0)

    # Corner trim boards on clapboard bait house
    for cx_t, cz_t in ((x0, z1), (x1, z1), (x0, z0), (x1, z0)):
        b.box((cx_t, h_bait / 2.0, cz_t), (0.12, h_bait, 0.12), m["trim_green"])

    # --- 3. Barn-Red Gable Roof, Front Gable Sign Panel, Covered Porch, Ice Chest & Bobber ---
    b.gable((-2.15, h_bait, -0.30), (6.36, 6.48), 1.36, m["roof_red"], ridge="z", ends=m["clapboard_cream"])
    # Blank highway sign_panel centered on the front gable
    b.box((-2.15, h_bait + 0.50, z1 + 0.26), (4.10, 0.72, 0.10), m["trim_green"])
    b.box((-2.15, h_bait + 0.50, z1 + 0.33), (3.86, 0.56, 0.04), m["sign_panel"])

    # Covered front porch roof & three green timber posts (middle post offset to -2.45 so doorway -1.35 is wide open!)
    b.slab(
        [(x0 - 0.18, z1 - 0.04), (x1 + 0.14, z1 - 0.04), (x1 + 0.14, zp + 0.16), (x0 - 0.18, zp + 0.16)],
        2.56,
        3.06,
        m["tin_galv"],
        solid=True,
        top_y=[3.06, 3.06, 2.68, 2.68],
        bottom_y=[2.94, 2.94, 2.56, 2.56],
    )
    for px_p in (-4.94, -2.50, 0.64):
        b.box((px_p, 1.30, zp - 0.10), (0.15, 2.60, 0.15), m["trim_green"], solid=True)

    # Prominent white steel BAGGED ICE chest on front-west porch (-3.72, z = +3.30)
    b.box((-3.72, FLOOR_Y + 0.46, 3.28), (1.56, 0.92, 0.78), m["ice_white"], solid=True)
    b.box((-3.72, FLOOR_Y + 0.48, 3.69), (1.46, 0.26, 0.04), m["ice_blue"])
    b.beam((-3.72, FLOOR_Y + 1.04, 2.92), (-3.72, FLOOR_Y + 0.92, 3.68), 1.60, 0.08, m["tin_galv"], solid=True)

    # Iconic red-and-white round fishing-bobber sign hanging forward off central porch corner post
    add_fishing_bobber(b, 0.64, 2.22, zp - 0.04, m)

    # --- 4. East Open-Air Covered Farm Stall Wing (Eggs, Honey & Heron Lane Produce) ---
    # Open post-and-beam timber shelter on +Z and +X, low half-wall along rear (-Z at zs0 = -2.30)
    b.wall("x", zs0 + 0.10, x1, x2, 1.35, m["pine_raw"], thick=0.18, bottom=0.0)
    for px_s, pz_s, ph_s in (
        (x2 - 0.14, zs1 - 0.14, 2.48),
        (x2 - 0.14, 0.62, 2.48),
        (x2 - 0.14, zs0 + 0.14, 2.48),
        (2.85, zs1 - 0.14, 2.82),
        (2.85, zs0 + 0.14, 2.82),
    ):
        b.box((px_s, ph_s / 2.0, pz_s), (0.16, ph_s, 0.16), m["pine_raw"], solid=True)
    # Diagonal knee braces on front stall posts
    b.beam((2.85, 2.25, zs1 - 0.14), (3.40, 2.68, zs1 - 0.14), 0.09, 0.09, m["pine_raw"])
    b.beam((x2 - 0.14, 1.98, zs1 - 0.14), (x2 - 0.68, 2.52, zs1 - 0.14), 0.09, 0.09, m["pine_raw"])

    # Sloped corrugated galvanized tin roof over the east farm stall (3.16 at x1 down to 2.48 at x2)
    b.slab(
        [(x1 - 0.04, zs0 - 0.24), (x2 + 0.26, zs0 - 0.24), (x2 + 0.26, zs1 + 0.26), (x1 - 0.04, zs1 + 0.26)],
        2.44,
        3.28,
        m["tin_galv"],
        solid=True,
        top_y=[3.28, 2.58, 2.58, 3.28],
        bottom_y=[3.14, 2.44, 2.44, 3.14],
    )
    # Hanging price chalkboard (`sign_panel`) suspended on two steel straps between front stall posts
    b.box((3.90, 2.30, zs1 - 0.14), (1.92, 0.42, 0.08), m["trim_green"])
    b.box((3.90, 2.30, zs1 - 0.08), (1.76, 0.30, 0.03), m["sign_panel"])
    for hx_s, hy_top in ((3.25, 2.76), (4.55, 2.56)):
        b.box((hx_s, (2.50 + hy_top) / 2.0, zs1 - 0.14), (0.05, hy_top - 2.50, 0.05), m["steel_dark"])

    # Farm Stall L-Counter stocked with EGGS (cartons + brown & white egg baskets), honey jars & produce!
    # Positioned at x = +2.35 .. +4.75, z = +2.25 (front) and x = +4.35, z = -0.35 .. +1.85 (east),
    # leaving wide 1.55 m walkway (x = +0.85 .. +2.30) from the bait shop side doorway and front!
    b.box((3.55, FLOOR_Y + 0.44, 2.25), (2.45, 0.88, 0.82), m["pine_raw"], solid=True)
    b.box((3.55, FLOOR_Y + 0.91, 2.25), (2.55, 0.06, 0.90), m["wood_dark"])
    # Stacks of pulp egg cartons + two open wooden trays filled with brown and white eggs
    for ex_c in (2.62, 3.04):
        b.box((ex_c, FLOOR_Y + 1.00, 2.32), (0.34, 0.12, 0.24), m["egg_carton"])
        b.box((ex_c, FLOOR_Y + 1.13, 2.30), (0.34, 0.12, 0.24), m["ice_blue"])
    # Basket of brown eggs & basket of white eggs
    for bx_e, egg_m in ((3.56, m["egg_brown"]), (4.06, m["egg_white"])):
        b.box((bx_e, FLOOR_Y + 0.99, 2.28), (0.42, 0.12, 0.42), m["wood_dark"])
        for dx_e in (-0.10, 0.0, 0.10):
            for dz_e in (-0.10, 0.08):
                b.seen.disc(bl((bx_e + dx_e, FLOOR_Y + 1.08, 2.28 + dz_e)), 0.045, 0.07, egg_m, axis="z", sides=6)
    # Row of amber honey jars at east end of front table
    for hx_j in (4.42, 4.58, 4.70):
        b.seen.disc(bl((hx_j, FLOOR_Y + 1.03, 2.22)), 0.055, 0.16, m["honey_amber"], axis="z", sides=8)

    # East side produce table with red farm-produce crates & neighbour's wooden turn-taking stool behind
    b.box((4.38, FLOOR_Y + 0.42, 0.55), (0.78, 0.84, 2.10), m["pine_raw"], solid=True)
    for pz_c in (-0.05, 0.65, 1.30):
        b.box((4.38, FLOOR_Y + 0.94, pz_c), (0.56, 0.20, 0.52), m["wood_dark"])
        b.box((4.38, FLOOR_Y + 1.06, pz_c), (0.46, 0.08, 0.42), m["produce_red"])
    # Wooden stool behind the counter for whoever from Heron Lane is taking their turn
    b.seen.disc(bl((3.35, FLOOR_Y + 0.56, 1.15)), 0.19, 0.06, m["wood_dark"], axis="z", sides=8)
    b.box((3.35, FLOOR_Y + 0.28, 1.15), (0.14, 0.54, 0.14), m["pine_raw"], solid=True)

    # --- 5. Walkable Bait Shop Interior (Worms Fridge, Live Minnow Tank & Tackle Counter) ---
    # Tall white upright WORMS / NIGHTCRAWLERS refrigerator against west-rear wall (-4.42, z = -2.25)
    b.box((-4.42, FLOOR_Y + 0.96, -2.25), (0.86, 1.92, 0.82), m["ice_white"], solid=True)
    b.box((-3.97, FLOOR_Y + 1.24, -2.25), (0.05, 0.82, 0.56), m["glass"])
    b.box((-3.97, FLOOR_Y + 1.76, -2.25), (0.05, 0.14, 0.64), m["trim_green"])

    # Pine tackle & worm-cup sales counter along west wall (-4.45, z = +0.15), leaving -3.50 .. +0.40 wide open!
    b.box((-4.42, FLOOR_Y + 0.45, 0.15), (0.82, 0.90, 2.15), m["pine_raw"], solid=True)
    b.box((-4.42, FLOOR_Y + 0.93, 0.15), (0.90, 0.06, 2.24), m["wood_dark"])
    # Stacks of round white styrofoam worm cups on the bait counter
    for wz_c in (-0.45, -0.22, 0.02):
        b.seen.disc(bl((-4.28, FLOOR_Y + 1.08, wz_c)), 0.07, 0.24, m["ice_white"], axis="z", sides=8)

    # Aerated blue live-bait minnow & nightcrawler tank on east-rear side (+0.05, z = -1.95)
    b.box((-0.05, FLOOR_Y + 0.42, -1.95), (0.88, 0.84, 1.50), m["concrete"], solid=True)
    b.box((-0.05, FLOOR_Y + 0.85, -1.95), (0.72, 0.04, 1.34), m["ice_blue"])

    # Warm ceiling bulb in bait room and under farm stall roof
    b.box((-2.15, h_bait - 0.16, 0.10), (0.24, 0.10, 1.20), m["bulb_warm"])
    b.box((2.95, 2.74, 0.65), (0.22, 0.12, 0.22), m["bulb_warm"])

    # --- 6. Rear Details: Outdoor Cedar Worm-Bedding Bin, Stacked Egg Crates & Rain Barrel ---
    # Timber worm-bedding box at rear-east behind farm stall half-wall (x = +2.85, z = -2.85)
    b.box((2.85, 0.28, -2.88), (1.75, 0.56, 0.96), m["wood_dark"], solid=True)
    b.box((2.85, 0.52, -2.88), (1.56, 0.10, 0.78), m["soil_dark"])
    b.beam((2.85, 0.58, -2.42), (2.85, 0.96, -3.32), 1.78, 0.06, m["pine_raw"])

    # Blue plastic rain barrel under rear-west bait house eave (-4.65, z = -3.72) & stacked empty crates
    b.seen.disc(bl((-4.65, 0.48, -3.72)), 0.30, 0.96, m["ice_blue"], axis="z", sides=10)
    b.hit((-4.65, 0.46, -3.72), (0.38, 0.92, 0.38))
    b.box((1.35, 0.24, -2.82), (0.64, 0.48, 0.52), m["pine_raw"], solid=True)
    b.box((1.38, 0.66, -2.80), (0.58, 0.36, 0.48), m["wood_dark"], solid=True)

    notes = (
        "Oxgate south-highway farm stall and bait shop (oxgate_bait_stall, asymmetrical 10.6 x 8.8 m "
        "footprint, +Z highway front): whitewashed clapboard bait room with green trim, barn-red gable "
        "roof, blank sign_panel, covered front porch with white steel bagged-ice chest, and hanging "
        "red-and-white round fishing-bobber emblem, joined to a lower open-sided pine farm stall under "
        "a sloped galvanized tin roof with egg cartons, brown and white egg baskets, honey jars, produce "
        "crates, and a turn-taker's wooden stool, plus rear worm-bedding bin and rain barrel. Step-free "
        "walkable floor connecting open front, side, and rear doorways. Solid collider: solid-colonly."
    )
    return b.done(notes)


if __name__ == "__main__":
    build()
