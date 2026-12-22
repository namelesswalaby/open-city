"""Oxgate City Park pond boathouse with summer ice-cream parlour wing (oxgate_park_boathouse).

Asymmetrical small-town municipal pond boathouse and summer ices stand (~17.8 x 16.1 m, +Z park front, -Z pond):
  * West taller sage-cream board-and-batten skiff rental hall on a limestone plinth under a dark-green
    gable roof and louvered roof cupola, with step-free open front double doors (+Z), life-vest and oar
    racks, rental counter, and a wide open pond-side boat portal (-Z) leading onto a timber mooring dock
    with cleats and an upturned rowboat on sawhorses.
  * East lower projecting summer ice-cream wing with a red-and-cream striped walk-up awning (+Z), open
    serving window and dipping freezer counter, blank menu sign_panel, sculpted waffle-cone roof emblem,
    and rear service door with round metal refuse cans.
  * Step-free walkable floor throughout both wings (fits strictly inside 20 x 18 m site).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "siding_sage": "#cfd6c4",
    "siding_cream": "#efe9d8",
    "limestone": "#c6beaa",
    "trim_green": "#274f3b",
    "roof_green": "#324a3e",
    "dock_wood": "#8a6340",
    "wood_dark": "#5c3f26",
    "awning_red": "#c43a2b",
    "cone_tan": "#c99352",
    "ice_pink": "#e695a8",
    "ice_vanilla": "#f7f2e1",
    "ice_mint": "#8fd1b0",
    "vest_orange": "#db6024",
    "boat_blue": "#36658c",
    "stainless": "#bfc7ce",
    "steel_dark": "#2b3036",
    "concrete": "#9a968e",
    "glass": "#2e4656",
    "bulb_warm": "#fff0b8",
    "sign_panel": "#f4f0e4",
}

FLOOR_Y = 0.04
T = 0.24


def add_ice_cream_emblem(b, cx, base_y, cz, m):
    """Sculpted waffle cone with two scoops mounted on the east ice-cream wing corner parapet."""
    b.box((cx, base_y + 0.10, cz), (0.64, 0.20, 0.64), m["steel_dark"], solid=True)
    # Tapered waffle cone
    b.seen.lathe(
        (cx, -cz),
        [
            (base_y + 0.20, 0.10),
            (base_y + 0.65, 0.24),
            (base_y + 1.12, 0.38),
        ],
        10,
        m["cone_tan"],
    )
    # Bottom strawberry scoop + top vanilla scoop + cherry/mint top
    b.seen.lathe(
        (cx, -cz),
        [
            (base_y + 1.06, 0.34),
            (base_y + 1.24, 0.42),
            (base_y + 1.44, 0.35),
            (base_y + 1.56, 0.16),
        ],
        10,
        m["ice_pink"],
    )
    b.seen.lathe(
        (cx, -cz),
        [
            (base_y + 1.48, 0.24),
            (base_y + 1.66, 0.33),
            (base_y + 1.84, 0.26),
            (base_y + 1.96, 0.08),
        ],
        10,
        m["ice_vanilla"],
    )
    b.box((cx, base_y + 1.12, cz), (0.14, 1.35, 0.14), m["cone_tan"], solid=True, seen=False)


def build():
    oc.reset()
    shiny = ("glass", "stainless", "bulb_warm", "ice_pink", "ice_vanilla", "awning_red")
    m = {k: oc.mat(k, v, rough=0.28 if k in shiny else 0.86) for k, v in COLOURS.items()}
    b = Build("oxgate_park_boathouse")
    b.first = m["siding_sage"]

    # Asymmetrical layout within 17.8 x 16.1 m (strictly <= 20 x 18 m):
    # West boathouse hall: x = -8.70 .. +1.50 (10.20 m), z = -6.00 .. +5.20 (11.20 m), eaves 3.95 m
    # Pond dock apron (-Z): x = -8.60 .. +2.80 (11.40 m), z = -8.00 .. -6.00 (2.00 m)
    # East ice-cream wing:  x = +1.50 .. +8.50 (7.00 m),  z = -3.20 .. +6.30 (9.50 m), roof 3.45 -> 3.15 m
    # Front ice-cream patio (+Z): x = +1.50 .. +8.50, z = +6.30 .. +7.85
    xw0, xm, xe1 = -8.70, 1.50, 8.50
    zw0, zw1 = -6.00, 5.20
    ze0, ze1 = -3.20, 6.30
    h_boat = 3.95
    h_ice = 3.35

    # --- 1. Sunken Footings (y <= 0.00) & Step-Free Walkable Floors (y = 0.00 .. 0.04) ---
    b.box((-3.60, -0.24, -0.40), (10.16, 0.48, 11.16), m["limestone"], solid=True)
    b.box((5.00, -0.24, 1.55), (6.96, 0.48, 9.46), m["limestone"], solid=True)
    b.box((5.00, -0.20, 7.08), (6.96, 0.40, 1.54), m["concrete"], solid=True)
    b.box((-2.90, -0.32, -7.00), (11.36, 0.64, 1.98), m["wood_dark"], solid=True)

    # Interior walkable plank & concrete floors
    b.box((-3.60, FLOOR_Y / 2.0, -0.40), (10.04, FLOOR_Y, 11.04), m["dock_wood"], solid=True)
    b.box((5.00, FLOOR_Y / 2.0, 1.55), (6.84, FLOOR_Y, 9.34), m["concrete"], solid=True)
    b.box((5.00, 0.02, 7.08), (6.96, 0.04, 1.54), m["concrete"], solid=True)
    b.box((-3.40, 0.02, 5.75), (3.10, 0.04, 1.08), m["concrete"], solid=True)
    b.box((5.20, 0.02, ze0 - 0.55), (3.40, 0.04, 1.06), m["concrete"], solid=True)

    # Pond-side timber landing dock (-Z: z = -8.00 .. -6.00)
    b.box((-2.90, FLOOR_Y / 2.0, -7.00), (11.36, FLOOR_Y, 1.98), m["dock_wood"], solid=True)
    for px_d in (-8.30, -5.60, -2.90, -0.20, 2.50):
        b.box((px_d, 0.24, -7.90), (0.20, 0.56, 0.20), m["wood_dark"], solid=True)
        # Cast-iron mooring cleats on outer pond pilings
        b.box((px_d, 0.55, -7.90), (0.34, 0.06, 0.10), m["steel_dark"])

    # Interior ceilings
    b.box((-3.60, h_boat - 0.10, -0.40), (9.66, 0.10, 10.66), m["siding_cream"], solid=True)
    b.box((5.00, h_ice - 0.10, 1.55), (6.46, 0.10, 8.96), m["siding_cream"], solid=True)

    # --- 2. West Boathouse Hall Walls (+Z Park Entrance & -Z Wide Open Boat Slip Portal) ---
    # Front (+Z at zw1 = +5.20): open double doors (-3.40, 1.70 x 2.35) + flanking 6-pane windows
    b.wall("x", zw1 - T / 2.0, xw0, xm, h_boat, m["siding_sage"],
           gaps=[
               (-6.50, 2.10, 0.92, 2.38),
               (-3.40, 1.70, 0.00, 2.35),
               (-0.55, 1.85, 0.92, 2.38),
           ],
           thick=T, bottom=0.0)
    for wx, ww in ((-6.50, 2.10), (-0.55, 1.85)):
        b.box((wx, 1.65, zw1 - T / 2.0), (ww - 0.06, 1.42, 0.05), m["glass"], solid=True)
        b.box((wx, 0.88, zw1 + 0.04), (ww + 0.16, 0.08, 0.12), m["trim_green"])
        b.box((wx, 2.42, zw1 + 0.03), (ww + 0.16, 0.08, 0.10), m["trim_green"])
    # Open front boathouse doors swung inward
    for jx in (-4.29, -2.51):
        b.box((jx, 1.18, zw1 + 0.03), (0.09, 2.36, 0.10), m["trim_green"])
    b.box((-3.40, 2.40, zw1 + 0.03), (1.92, 0.10, 0.10), m["trim_green"])
    for side in (-1, 1):
        b.box((-3.40 + side * 0.79, 1.14, zw1 - T - 0.42), (0.06, 2.22, 0.78), m["trim_green"], solid=True)

    # Pond (-Z at zw0 = -6.00): wide 3.40 x 2.75 m open boat-launch portal at x = -3.40 + east lookout window
    b.wall("x", zw0 + T / 2.0, xw0, xm, h_boat, m["siding_sage"],
           gaps=[
               (-3.40, 3.40, 0.00, 2.75),
               (0.05, 1.55, 0.96, 2.32),
           ],
           thick=T, bottom=0.0)
    b.box((0.05, 1.64, zw0 + T / 2.0), (1.49, 1.32, 0.05), m["glass"], solid=True)
    b.box((0.05, 0.92, zw0 - 0.04), (1.70, 0.08, 0.12), m["trim_green"])
    # Heavy green timber boat-portal frame & sliding barn-door leaves parked open either side!
    b.box((-3.40, 2.82, zw0 - 0.05), (3.76, 0.14, 0.14), m["trim_green"])
    b.box((-3.40, 2.94, zw0 - 0.08), (4.60, 0.09, 0.12), m["steel_dark"])
    for dx_door in (-2.62, 2.62):
        b.box((-3.40 + dx_door, 1.38, zw0 - 0.09), (1.68, 2.70, 0.08), m["trim_green"], solid=True)
        b.beam((-3.40 + dx_door - 0.74, 0.15, zw0 - 0.14), (-3.40 + dx_door + 0.74, 2.62, zw0 - 0.14), 0.10, 0.05, m["siding_cream"])

    # West (-X at xw0 = -8.70) outer wall with two high windows & limestone plinth band
    b.wall("z", xw0 + T / 2.0, zw0 + T, zw1 - T, h_boat, m["siding_sage"],
           gaps=[(-2.70, 1.80, 1.05, 2.38), (2.10, 1.80, 1.05, 2.38)], thick=T, bottom=0.0)
    for wz in (-2.70, 2.10):
        b.box((xw0 + T / 2.0, 1.715, wz), (0.05, 1.29, 1.74), m["glass"], solid=True)
        b.box((xw0 - 0.04, 1.01, wz), (0.12, 0.08, 1.94), m["trim_green"])

    # Shared party wall at x = xm (+1.50) between boathouse and ice-cream wing, with open 1.50 x 2.30 m passway at z = +1.40!
    b.wall("z", xm - T / 2.0, zw0 + T, zw1 - T, h_boat, m["siding_sage"],
           gaps=[(1.40, 1.50, 0.00, 2.30)], thick=T, bottom=0.0)
    # Close exterior exposed stretches of x = xm above h_ice and north/south where wings step!
    b.wall("z", xm + T / 2.0, zw1 - T, ze1, h_ice, m["siding_cream"], thick=T, bottom=0.0)

    # Limestone base trim bands around west boathouse (proud by 4 cm, clear of doorways)
    b.box((xw0 - 0.03, 0.38, -0.40), (0.06, 0.68, 11.22), m["limestone"])
    b.box((-6.50, 0.38, zw1 + 0.03), (4.36, 0.68, 0.06), m["limestone"])
    b.box((-0.98, 0.38, zw1 + 0.03), (3.00, 0.68, 0.06), m["limestone"])

    # --- 3. West Boathouse Gable Roof, Blank Park Sign Panel & Louvered Cupola ---
    b.gable((-3.60, h_boat, -0.40), (10.76, 11.76), 1.78, m["roof_green"], ridge="z", ends=m["siding_sage"])
    # Front (+Z) & Pond (-Z) gable sign_panel boards
    for gz_s, dir_s in ((zw1 + 0.28, 1), (zw0 - 0.28, -1)):
        b.box((-3.60, h_boat + 0.64, gz_s), (4.60, 0.76, 0.10), m["trim_green"])
        b.box((-3.60, h_boat + 0.64, gz_s + dir_s * 0.07), (4.34, 0.58, 0.04), m["sign_panel"])

    # Off-center timber cupola on boathouse ridge (x = -3.60, z = +0.40)
    b.box((-3.60, 5.88, 0.40), (1.36, 0.76, 1.36), m["siding_cream"], solid=True)
    b.box((-3.60, 5.92, 0.40), (1.44, 0.34, 1.12), m["trim_green"])
    b.box((-3.60, 5.92, 0.40), (1.12, 0.34, 1.44), m["trim_green"])
    b.seen.prism((-3.60, -0.40, 6.26, 1.66, 1.66), (-3.60, -0.40, 6.92, 0.10, 0.10), m["roof_green"])
    b.solid.prism((-3.60, -0.40, 6.26, 1.66, 1.66), (-3.60, -0.40, 6.92, 0.10, 0.10), b.first)

    # --- 4. East Summer Ice-Cream Wing (x = +1.50 .. +8.50, z = -3.20 .. +6.30) ---
    # Front (+Z at ze1 = +6.30): wide walk-up serving window at x = +4.95 (width 2.90, sill 1.02, head 2.28)
    b.wall("x", ze1 - T / 2.0, xm, xe1, h_ice, m["siding_cream"],
           gaps=[(4.95, 2.90, 1.02, 2.28)], thick=T, bottom=0.0)
    # Stainless & white-oak walk-up serving counter ledge projecting through the serving hatch
    b.box((4.95, 0.99, ze1 + 0.14), (3.16, 0.09, 0.56), m["stainless"], solid=True)
    b.box((4.95, 2.33, ze1 + 0.04), (3.16, 0.10, 0.14), m["awning_red"])
    # Side sliding glass panes leaving central 1.70 m serving hatch open
    for sx_p in (3.82, 6.08):
        b.box((sx_p, 1.65, ze1 - T / 2.0), (0.64, 1.20, 0.05), m["glass"], solid=True)

    # East (+X at xe1 = +8.50) side wall with parlour window & pastel trim band
    b.wall("z", xe1 - T / 2.0, ze0 + T, ze1 - T, h_ice, m["siding_cream"],
           gaps=[(2.20, 2.20, 0.95, 2.30)], thick=T, bottom=0.0)
    b.box((xe1 - T / 2.0, 1.625, 2.20), (0.05, 1.31, 2.14), m["glass"], solid=True)
    b.box((xe1 + 0.04, 0.91, 2.20), (0.12, 0.08, 2.36), m["awning_red"])

    # Rear (-Z at ze0 = -3.20) wall with open rear service door at x = +5.15 (1.25 x 2.22 m)
    b.wall("x", ze0 + T / 2.0, xm, xe1, h_ice, m["siding_cream"],
           gaps=[(5.15, 1.25, 0.00, 2.22)], thick=T, bottom=0.0)
    b.box((5.15, 2.27, ze0 - 0.04), (1.42, 0.10, 0.12), m["trim_green"])
    b.box((6.16, 1.09, ze0 - 0.08), (0.76, 2.14, 0.06), m["trim_green"], solid=True)

    # Flat/sloped roof & red-and-cream parapet fascia on east ice-cream wing + rooftop waffle-cone emblem!
    b.box((5.00, h_ice + 0.06, 1.55), (7.06, 0.12, 9.56), m["roof_green"], solid=True)
    b.box((5.00, h_ice + 0.28, ze1 - 0.08), (7.12, 0.34, 0.22), m["awning_red"], solid=True)
    b.box((4.45, h_ice + 0.28, ze1 + 0.06), (4.60, 0.24, 0.04), m["sign_panel"])
    b.box((xe1 - 0.08, h_ice + 0.24, 1.55), (0.22, 0.26, 9.56), m["awning_red"], solid=True)
    add_ice_cream_emblem(b, 7.65, h_ice + 0.12, 5.45, m)

    # Striped red-and-cream walk-up summer awning over front patio (z = +6.30 .. +7.85) + flavour menu board
    n_stripes = 7
    sw = 6.86 / n_stripes
    for i in range(n_stripes):
        sx = xm + 0.12 + (i + 0.5) * sw
        s_mat = m["awning_red"] if i % 2 == 0 else m["siding_cream"]
        b.beam((sx, 2.86, ze1 + 0.02), (sx, 2.46, 7.82), sw - 0.01, 0.08, s_mat, solid=True)
    for px_a in (2.05, 8.15):
        b.box((px_a, 1.24, 7.72), (0.13, 2.48, 0.13), m["trim_green"], solid=True)
    # Flavour menu sign_panel next to serving window + shaded ice-cream bench on east patio edge
    b.box((2.60, 1.68, ze1 + 0.05), (1.06, 0.96, 0.08), m["awning_red"])
    b.box((2.60, 1.68, ze1 + 0.10), (0.90, 0.80, 0.03), m["sign_panel"])
    b.box((7.35, 0.45, 7.15), (1.55, 0.06, 0.46), m["dock_wood"], solid=True)
    for lx_b in (6.75, 7.95):
        b.box((lx_b, 0.23, 7.15), (0.10, 0.42, 0.40), m["trim_green"], solid=True)

    # --- 5. Interior Details & Pond Dock Rowboat (keeping wide clear walk-through paths!) ---
    # West boathouse interior: life-jacket & oar rack along west wall (x = -8.10), leaving x = -5.10 .. -1.60 wide open!
    b.box((-8.08, FLOOR_Y + 0.95, -0.30), (0.58, 1.86, 4.60), m["wood_dark"], solid=True)
    for vz in (-1.90, -1.05, -0.20, 0.65, 1.50):
        b.box((-7.72, FLOOR_Y + 1.22, vz), (0.24, 0.56, 0.44), m["vest_orange"])
        b.beam((-7.86, FLOOR_Y + 0.10, vz + 0.26), (-7.70, FLOOR_Y + 1.82, vz + 0.26), 0.08, 0.05, m["cone_tan"])

    # Boathouse rental log counter at x = -0.35, z = -1.60 (clear of front door, pond portal & east passway!)
    b.box((-0.35, FLOOR_Y + 0.46, -1.60), (0.86, 0.92, 2.30), m["dock_wood"], solid=True)
    b.box((-0.35, FLOOR_Y + 0.95, -1.60), (0.94, 0.06, 2.40), m["wood_dark"])

    # Ice-cream parlour interior: dipping freezer cabinet with pastel tubs behind serving hatch (x = +4.95, z = +5.45)
    # and stainless soft-serve machine on east wall (x = +7.75, z = +0.80), leaving x = +2.30 .. +6.60, z = -2.40..+4.40 clear!
    b.box((4.95, FLOOR_Y + 0.46, 5.48), (2.76, 0.92, 0.86), m["stainless"], solid=True)
    for tx, t_mat in ((4.15, m["ice_pink"]), (4.95, m["ice_vanilla"]), (5.75, m["ice_mint"])):
        b.seen.disc(bl((tx, FLOOR_Y + 0.96, 5.48)), 0.22, 0.08, t_mat, axis="z", sides=8)
    b.box((7.78, FLOOR_Y + 0.72, 0.60), (0.84, 1.44, 1.15), m["stainless"], solid=True)

    # Interior warm ceiling lamps
    b.box((-3.50, h_boat - 0.16, 0.10), (0.24, 0.10, 1.80), m["bulb_warm"])
    b.box((4.85, h_ice - 0.16, 2.10), (0.24, 0.10, 1.60), m["bulb_warm"])

    # Upturned blue wooden park rowboat resting on two timber sawhorses at west end of pond dock (-6.95, z = -7.05)
    for hz_s in (-7.55, -6.50):
        b.box((-6.95, FLOOR_Y + 0.24, hz_s), (1.36, 0.48, 0.14), m["wood_dark"], solid=True)
    b.seen.prism((-6.95, 7.02, FLOOR_Y + 0.48, 1.24, 2.50), (-6.95, 7.02, FLOOR_Y + 0.84, 0.48, 2.04), m["boat_blue"])
    b.solid.prism((-6.95, 7.02, FLOOR_Y + 0.48, 1.24, 2.50), (-6.95, 7.02, FLOOR_Y + 0.84, 0.48, 2.04), b.first)

    # Two round galvanized metal refuse cans outside rear ice-cream door (no dumpsters!)
    for cx_bin in (7.15, 7.88):
        b.seen.disc(bl((cx_bin, 0.42, ze0 - 0.55)), 0.26, 0.76, m["stainless"], axis="z", sides=10)
        b.seen.disc(bl((cx_bin, 0.83, ze0 - 0.55)), 0.28, 0.07, m["steel_dark"], axis="z", sides=10)
        b.box((cx_bin, 0.42, ze0 - 0.55), (0.34, 0.74, 0.34), m["stainless"], solid=True, seen=False)

    notes = (
        "Oxgate City Park pond boathouse with summer ice-cream wing (oxgate_park_boathouse, asymmetrical "
        "17.6 x 15.9 m footprint inside 20 x 18 m site, +Z park front, -Z pond dock): sage board-and-batten "
        "skiff rental hall on limestone plinth with green gable roof, cupola, blank gable sign_panel plaques, "
        "life-vest and oar racks, open front double doors, wide pond boat-launch portal, and timber dock with "
        "mooring cleats and upturned blue rowboat, joined to a lower cream-and-red summer ice-cream wing with "
        "striped walk-up awning, serving counter, pastel dipping tubs, rooftop waffle-cone emblem, and rear "
        "service door with metal refuse cans. Step-free walkable floor throughout. Solid collider: solid-colonly."
    )
    return b.done(notes)


if __name__ == "__main__":
    build()
