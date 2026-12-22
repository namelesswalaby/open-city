"""Oxgate freight rail yard office and crew house (oxgate_yard_office).

Asymmetrical small-town American two-storey railroad freight yard office (~17.6 x 13.8 m, +Z gate front):
  * Weathered soot-red brick two-storey main dispatch and waybill block on the west with dressed
    limestone sills, low hipped dark-slate roof, offset north-west brick chimney, rooftop VHF radio
    mast, and a cantilevered second-floor depot-ochre and dark-green yardmaster observation bay
    wrapping the south-west corner.
  * Lower single-storey painted cinderblock and corrugated-tin crew locker annex attached on the
    east side with a sloped standing-seam shed roof, yellow corner protection bollards, and exterior
    safety bulletin case.
  * Step-free walkable ground floor through open 1.55 x 2.35 m front entrance and open 1.35 x 2.30 m
    rear yard exit, freight waybill counter, open archway into the east crew locker room, and a
    walkable 32-degree interior stair ramp up to the second-floor yardmaster dispatch deck and
    corner observation bay.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "brick_soot": "#7d3c32",
    "limestone": "#c6c0b2",
    "ochre_clapboard": "#c99c4e",
    "depot_green": "#284738",
    "block_grey": "#a9a69e",
    "tin_roof": "#5c646b",
    "slate_roof": "#353a40",
    "copper_roof": "#3e6858",
    "concrete": "#969289",
    "floor_wood": "#876342",
    "plaster": "#e3ddd0",
    "oak_dark": "#5c3f28",
    "locker_green": "#355242",
    "steel": "#747c84",
    "steel_dark": "#272b30",
    "yellow": "#d8a428",
    "glass": "#2a3f4d",
    "glass_warm": "#c9a662",
    "bulb_warm": "#ffefb5",
    "sign_panel": "#eee8da",
}

FLOOR_Y = 0.04
FL2_Y = 3.56
T = 0.30


def build():
    oc.reset()
    shiny = ("glass", "glass_warm", "steel", "copper_roof", "bulb_warm")
    m = {k: oc.mat(k, v, rough=0.30 if k in shiny else 0.88) for k, v in COLOURS.items()}
    b = Build("oxgate_yard_office")
    b.first = m["brick_soot"]

    # Main 2-storey brick block: x = -7.60 .. +3.40 (11.00 m), z = -5.40 .. +5.40 (10.80 m), eaves 7.20 m
    # East 1-storey crew annex:  x = +3.40 .. +8.40 ( 5.00 m), z = -4.80 .. +4.40 ( 9.20 m), sloped roof 3.95 -> 3.35 m
    x0, x1, x2 = -7.60, 3.40, 8.40
    z0, z1 = -5.40, 5.40
    za0, za1 = -4.80, 4.40
    h_main = 7.20

    # --- 1. Tucked Ground Footing Skirt (y <= 0.00) & Step-Free Walkable Floors ---
    b.box((-2.10, -0.22, 0.00), (10.92, 0.44, 10.72), m["concrete"], solid=True)
    b.box((5.88, -0.22, -0.20), (4.94, 0.44, 9.12), m["concrete"], solid=True)

    # Limestone water-table plinth around brick block (proud by 4 cm, interrupted at doors)
    b.box((-4.35, 0.24, z1 + 0.02), (6.50, 0.48, 0.06), m["limestone"])
    b.box((2.32, 0.24, z1 + 0.02), (2.16, 0.48, 0.06), m["limestone"])
    b.box((x0 - 0.02, 0.24, 0.00), (0.06, 0.48, 10.84), m["limestone"])

    # Ground-floor interior floors & entrance stoops (y = 0.00 .. 0.04, step-free)
    b.box((-2.10, FLOOR_Y / 2.0, 0.00), (10.80, FLOOR_Y, 10.60), m["floor_wood"], solid=True)
    b.box((5.85, FLOOR_Y / 2.0, -0.20), (4.86, FLOOR_Y, 9.00), m["concrete"], solid=True)
    b.box((0.40, 0.02, z1 + 0.80), (3.40, 0.04, 1.56), m["concrete"], solid=True)
    b.box((-1.80, 0.02, z0 - 0.65), (2.60, 0.04, 1.26), m["concrete"], solid=True)

    # Second-floor walkable deck (y = 3.44 .. 3.56) with stairwell opening along x = +1.72 .. +3.10, z = -2.50 .. +3.30
    b.box((-2.94, FL2_Y - 0.06, 0.00), (8.72, 0.12, 10.20), m["floor_wood"], solid=True)
    b.box((2.26, FL2_Y - 0.06, -3.80), (1.68, 0.12, 2.60), m["floor_wood"], solid=True)
    b.box((2.26, FL2_Y - 0.06, 4.20), (1.68, 0.12, 1.80), m["floor_wood"], solid=True)
    # Upper ceiling under roof
    b.box((-2.10, h_main - 0.10, 0.00), (10.40, 0.10, 10.20), m["plaster"], solid=True)

    # --- 2. Two-Storey Brick Main Block Walls ---
    # Front (+Z) wall: ground waybill window (-4.40), open entrance (+0.40, 1.55 x 2.35),
    # upper corner bay opening (-4.50, 3.80 wide, y = 3.56..6.35), upper east window (+0.95)
    front_gaps = [
        (-4.40, 2.60, 0.86, 2.52),
        (0.40, 1.55, 0.00, 2.35),
        (-4.50, 3.80, FL2_Y, 6.35),
        (0.95, 1.80, 4.42, 6.18),
    ]
    b.wall("x", z1 - T / 2.0, x0, x1, h_main, m["brick_soot"], gaps=front_gaps, thick=T, bottom=0.0)

    for wx, ww, wy, wh in ((-4.40, 2.60, 1.69, 1.62), (0.95, 1.80, 5.30, 1.72)):
        b.box((wx, wy, z1 - T / 2.0), (ww - 0.04, wh, 0.05), m["glass"], solid=True)
        b.box((wx, wy - wh / 2.0 - 0.05, z1 + 0.04), (ww + 0.22, 0.10, 0.14), m["limestone"])
        b.box((wx, wy + wh / 2.0 + 0.06, z1 + 0.03), (ww + 0.24, 0.12, 0.12), m["limestone"])
        b.box((wx, wy, z1 - T / 2.0 + 0.03), (0.06, wh, 0.06), m["depot_green"])

    # Open front door frame + inward-swung depot-green timber door leaf
    for jx in (-0.41, 1.21):
        b.box((jx, 1.18, z1 + 0.03), (0.09, 2.36, 0.12), m["depot_green"])
    b.box((0.40, 2.42, z1 + 0.04), (1.84, 0.14, 0.14), m["limestone"])
    b.box((-0.32, 1.15, z1 - T - 0.44), (0.07, 2.24, 0.84), m["depot_green"], solid=True)

    # Bracketed front entrance canopy + blank depot signboard
    b.beam((0.40, 3.08, z1 + 0.02), (0.40, 2.76, z1 + 1.48), 3.46, 0.12, m["copper_roof"])
    b.box((0.40, 2.78, z1 + 1.52), (3.52, 0.22, 0.08), m["depot_green"])
    for sx in (-1.12, 1.92):
        b.beam((sx, 2.10, z1 + 0.04), (sx, 2.74, z1 + 1.24), 0.10, 0.10, m["steel_dark"])
    b.box((0.40, 3.46, z1 + 0.06), (3.64, 0.68, 0.10), m["depot_green"])
    b.box((0.40, 3.46, z1 + 0.13), (3.40, 0.50, 0.04), m["sign_panel"])

    # West (-X) wall facing the yard tracks: ground windows + upper corner bay opening (z = +1.10..+4.90)
    west_gaps = [
        (-2.60, 1.80, 0.92, 2.50),
        (1.80, 1.80, 0.92, 2.50),
        (-2.60, 1.60, 4.42, 6.18),
        (3.00, 3.80, FL2_Y, 6.35),
    ]
    b.wall("z", x0 + T / 2.0, z0 + T, z1 - T, h_main, m["brick_soot"], gaps=west_gaps, thick=T, bottom=0.0)
    for wz, ww, wy, wh in ((-2.60, 1.80, 1.71, 1.54), (1.80, 1.80, 1.71, 1.54), (-2.60, 1.60, 5.30, 1.72)):
        b.box((x0 + T / 2.0, wy, wz), (0.05, wh, ww - 0.04), m["glass"], solid=True)
        b.box((x0 - 0.04, wy - wh / 2.0 - 0.05, wz), (0.14, 0.10, ww + 0.22), m["limestone"])
        b.box((x0 - 0.03, wy + wh / 2.0 + 0.06, wz), (0.12, 0.12, ww + 0.24), m["limestone"])

    # North (-Z) rear wall: open rear yard door (-1.80, 1.35 x 2.30), ground & upper windows, offset brick chimney
    north_gaps = [
        (-1.80, 1.35, 0.00, 2.30),
        (1.20, 1.60, 0.96, 2.48),
        (-4.60, 1.60, 4.42, 6.18),
        (-0.80, 1.60, 4.42, 6.18),
    ]
    b.wall("x", z0 + T / 2.0, x0, x1, h_main, m["brick_soot"], gaps=north_gaps, thick=T, bottom=0.0)
    for wx, ww, wy, wh in ((1.20, 1.60, 1.72, 1.48), (-4.60, 1.60, 5.30, 1.72), (-0.80, 1.60, 5.30, 1.72)):
        b.box((wx, wy, z0 + T / 2.0), (ww - 0.04, wh, 0.05), m["glass"], solid=True)
        b.box((wx, wy - wh / 2.0 - 0.05, z0 - 0.04), (ww + 0.22, 0.10, 0.14), m["limestone"])
        b.box((wx, wy + wh / 2.0 + 0.06, z0 - 0.03), (ww + 0.24, 0.12, 0.12), m["limestone"])
    # Open rear steel-clad door swung out against wall + bracketed hood
    b.box((-1.80, 2.37, z0 - 0.04), (1.56, 0.12, 0.14), m["limestone"])
    b.beam((-1.80, 2.66, z0 - 0.02), (-1.80, 2.44, z0 - 0.86), 1.84, 0.09, m["tin_roof"])
    b.box((-2.90, 1.13, z0 - 0.08), (0.84, 2.22, 0.07), m["depot_green"], solid=True)

    # Offset tall brick chimney on north-west rear wall (x = -6.20)
    b.box((-6.20, 5.10, z0 - 0.22), (0.94, 10.20, 0.56), m["brick_soot"], solid=True)
    b.box((-6.20, 10.26, z0 - 0.22), (1.10, 0.16, 0.72), m["limestone"], solid=True)

    # East (+X) dividing wall of 2-storey block: open ground-floor archway (+0.65, 1.65 x 2.35) into crew annex,
    # plus upper-floor window overlooking annex roof
    east_main_gaps = [
        (0.65, 1.65, 0.00, 2.35),
        (-1.40, 1.60, 4.55, 6.18),
    ]
    b.wall("z", x1 - T / 2.0, z0 + T, z1 - T, h_main, m["brick_soot"], gaps=east_main_gaps, thick=T, bottom=0.0)
    b.box((x1 - T / 2.0, 5.36, -1.40), (0.05, 1.58, 1.54), m["glass"], solid=True)
    b.box((x1 + 0.04, 4.50, -1.40), (0.14, 0.10, 1.80), m["limestone"])

    # --- 3. Cantilevered 2nd-Floor Yardmaster Observation Corner Bay (SW corner) ---
    # Wraps x = -8.65 .. -2.40 and z = +0.90 .. +6.45 at y = FL2_Y (3.56) .. 6.42 m!
    bx0, bx1 = -8.62, -2.45
    bz0, bz1 = 0.95, 6.42
    # Extended walkable timber floor slab into the cantilevered corner bay + diagonal steel knee braces below
    b.box((-5.53, FL2_Y - 0.08, 5.86), (6.16, 0.16, 1.12), m["floor_wood"], solid=True)
    b.box((-8.10, FL2_Y - 0.08, 3.68), (1.06, 0.16, 5.46), m["floor_wood"], solid=True)
    b.box((-5.53, FL2_Y - 0.22, 5.88), (6.22, 0.14, 1.16), m["depot_green"])
    b.box((-8.12, FL2_Y - 0.22, 3.68), (1.10, 0.14, 5.50), m["depot_green"])
    for kx in (-6.80, -4.60, -2.70):
        b.beam((kx, 2.55, z1 + 0.04), (kx, FL2_Y - 0.24, bz1 - 0.14), 0.12, 0.12, m["steel_dark"])
    for kz in (1.35, 3.25, 5.05):
        b.beam((x0 - 0.04, 2.55, kz), (bx0 + 0.14, FL2_Y - 0.24, kz), 0.12, 0.12, m["steel_dark"])

    # Lower ochre clapboard apron walls of the corner bay (y = 3.56 .. 4.48)
    b.box((-5.53, 4.02, bz1 - 0.10), (6.16, 0.92, 0.20), m["ochre_clapboard"], solid=True)
    b.box((bx0 + 0.10, 4.02, 3.68), (0.20, 0.92, 5.46), m["ochre_clapboard"], solid=True)
    b.box((-2.55, 4.96, 5.90), (0.20, 2.80, 1.06), m["ochre_clapboard"], solid=True)
    b.box((-8.10, 4.96, 1.05), (1.06, 2.80, 0.20), m["ochre_clapboard"], solid=True)

    # Panoramic observation glass band (y = 4.48 .. 6.16) with dark-green mullions + upper fascia
    b.box((-5.58, 5.32, bz1 - 0.08), (5.92, 1.66, 0.06), m["glass"], solid=True)
    b.box((bx0 + 0.08, 5.32, 3.74), (0.06, 1.66, 5.24), m["glass"], solid=True)
    b.box((bx0 + 0.10, 5.32, bz1 - 0.10), (0.22, 1.72, 0.22), m["depot_green"], solid=True)
    for mx_mul in (-7.10, -5.60, -4.10):
        b.box((mx_mul, 5.32, bz1 - 0.07), (0.10, 1.68, 0.12), m["depot_green"])
    for mz_mul in (2.35, 3.75, 5.15):
        b.box((bx0 + 0.07, 5.32, mz_mul), (0.12, 1.68, 0.10), m["depot_green"])
    b.box((-5.53, 6.28, bz1 - 0.10), (6.20, 0.26, 0.22), m["depot_green"], solid=True)
    b.box((bx0 + 0.10, 6.28, 3.68), (0.22, 0.26, 5.50), m["depot_green"], solid=True)

    # Sloped copper-green wrap-around shed roof over the cantilevered corner bay
    b.slab(
        [(-8.78, 0.85), (-2.35, 0.85), (-2.35, 6.58), (-8.78, 6.58)],
        6.40,
        6.56,
        m["copper_roof"],
        solid=True,
        top_y=[6.78, 6.96, 6.54, 6.48],
        bottom_y=[6.62, 6.80, 6.38, 6.32],
    )

    # --- 4. Main Hipped Slate Roof & VHF Railroad Dispatch Antenna Mast ---
    b.box((-2.10, h_main + 0.10, 0.00), (11.36, 0.20, 11.16), m["depot_green"], solid=True)
    b.seen.prism((-2.10, 0.00, h_main + 0.20, 11.56, 11.36), (-2.10, 0.00, 9.15, 4.40, 4.00), m["slate_roof"])
    b.solid.prism((-2.10, 0.00, h_main + 0.20, 11.56, 11.36), (-2.10, 0.00, 9.15, 4.40, 4.00), b.first)

    # Rooftop VHF railroad dispatch mast (seen only above hipped roof so thin mast stays crisp)
    ax, az = -3.40, 1.20
    b.seen.disc(bl((ax, 10.55, az)), 0.07, 3.10, m["steel"], axis="z", sides=8)
    for ay, aw in ((10.80, 1.25), (11.45, 0.92), (11.95, 0.64)):
        b.box((ax, ay, az), (aw, 0.06, 0.06), m["steel"])

    # --- 5. Attached East 1-Storey Cinderblock & Tin Crew Locker Annex ---
    # Sloped walls & shed roof pitching from y = 3.92 at x1 (+3.40) down to y = 3.32 at x2 (+8.40)
    h_anx = 3.32
    b.wall("x", za1 - 0.13, x1, x2, h_anx, m["block_grey"],
           gaps=[(5.90, 1.85, 1.00, 2.32)], thick=0.26, bottom=0.0)
    b.box((5.90, 1.66, za1 - 0.13), (1.79, 1.28, 0.05), m["glass"], solid=True)
    b.box((5.90, 0.96, za1 + 0.03), (2.00, 0.08, 0.12), m["concrete"])

    b.wall("x", za0 + 0.13, x1, x2, h_anx, m["block_grey"],
           gaps=[(6.10, 1.50, 1.20, 2.30)], thick=0.26, bottom=0.0)
    b.box((6.10, 1.75, za0 + 0.13), (1.44, 1.06, 0.05), m["glass"], solid=True)

    b.wall("z", x2 - 0.13, za0 + 0.26, za1 - 0.26, h_anx, m["block_grey"],
           gaps=[(-0.20, 1.40, 1.20, 2.30)], thick=0.26, bottom=0.0)
    b.box((x2 - 0.13, 1.75, -0.20), (0.05, 1.06, 1.34), m["glass"], solid=True)

    # Triangular cheek wedges closing the sloped shed roof ends on +Z and -Z of annex
    for z_cheek in (za1 - 0.13, za0 + 0.13):
        b.slab(
            [(x1, z_cheek - 0.13), (x2, z_cheek - 0.13), (x2, z_cheek + 0.13), (x1, z_cheek + 0.13)],
            h_anx,
            3.92,
            m["block_grey"],
            solid=True,
            top_y=[3.92, h_anx + 0.02, h_anx + 0.02, 3.92],
            bottom_y=[h_anx, h_anx, h_anx, h_anx],
        )

    # Sloped corrugated-tin shed roof over east crew annex
    b.slab(
        [(x1 - 0.05, za0 - 0.24), (x2 + 0.32, za0 - 0.24), (x2 + 0.32, za1 + 0.24), (x1 - 0.05, za1 + 0.24)],
        3.26,
        4.04,
        m["tin_roof"],
        solid=True,
        top_y=[4.06, 3.40, 3.40, 4.06],
        bottom_y=[3.92, 3.26, 3.26, 3.92],
    )

    # Exterior safety bulletin case on front of annex + yellow corner truck bollards
    b.box((4.25, 1.56, za1 + 0.05), (0.86, 0.94, 0.10), m["depot_green"])
    b.box((4.25, 1.56, za1 + 0.11), (0.72, 0.78, 0.03), m["sign_panel"])
    for bx_bol, bz_bol in ((x2 + 0.38, za1 + 0.36), (x2 + 0.38, za0 - 0.36)):
        b.seen.disc(bl((bx_bol, 0.52, bz_bol)), 0.10, 1.04, m["yellow"], axis="z", sides=8)
        b.hit((bx_bol, 0.50, bz_bol), (0.13, 1.00, 0.13))

    # --- 6. Walkable Interior: Waybill Counter, Crew Lockers, 32-Deg Stair Ramp & Upper Dispatch ---
    # Ground floor oak freight waybill counter (x = -6.80 .. -1.80 at z = +1.45), leaving x = -1.70 .. +1.65 clear
    b.box((-4.30, FLOOR_Y + 0.50, 1.45), (5.00, 1.00, 0.74), m["oak_dark"], solid=True)
    b.box((-4.30, FLOOR_Y + 1.03, 1.45), (5.12, 0.06, 0.84), m["limestone"])
    for wx_bar in (-6.10, -4.90, -3.70, -2.50):
        b.box((wx_bar, FLOOR_Y + 1.38, 1.45), (0.06, 0.64, 0.06), m["steel"])
    b.box((-4.30, FLOOR_Y + 1.72, 1.45), (4.96, 0.08, 0.10), m["oak_dark"])
    # Waybill pigeonhole cabinet on west back wall
    b.box((-7.05, FLOOR_Y + 1.15, -1.60), (0.46, 2.10, 2.80), m["oak_dark"], solid=True)

    # East crew locker room: row of green steel crew lockers along north wall + wooden crew bench
    for k in range(5):
        lx = 4.15 + k * 0.76
        b.box((lx, FLOOR_Y + 0.96, za0 + 0.62), (0.72, 1.92, 0.56), m["locker_green"], solid=True)
        b.box((lx, FLOOR_Y + 1.05, za0 + 0.91), (0.62, 1.66, 0.03), m["depot_green"])
    b.box((5.80, FLOOR_Y + 0.23, 0.40), (2.40, 0.46, 0.52), m["floor_wood"], solid=True)

    # Walkable interior staircase along x = +2.42 from z = +3.10 (bottom) to z = -2.40 (top at FL2_Y = 3.56)
    # Rise = 3.52 m over 5.50 m run => 32.6 deg walkable ramp!
    n_steps = 16
    for i in range(n_steps):
        t0 = (i + 0.5) / n_steps
        sz = 3.10 - t0 * 5.50
        sy = FLOOR_Y + (i + 1) * (FL2_Y - FLOOR_Y) / n_steps
        b.box((2.42, sy - 0.10, sz), (1.22, 0.18, 0.36), m["oak_dark"], solid=False)
    b.beam((2.42, FLOOR_Y - 0.04, 3.15), (2.42, FL2_Y - 0.05, -2.42), 1.22, 0.14, m["oak_dark"], solid=True, seen=False)
    # Stairwell guard rail on 2nd floor along x = +1.68, z = -2.35 .. +3.30 (leaving north landing open)
    b.box((1.68, FL2_Y + 0.48, 0.48), (0.08, 0.96, 5.66), m["oak_dark"], solid=True)

    # 2nd-floor yardmaster dispatch desk inside the cantilevered SW observation bay + track board
    b.box((-5.60, FL2_Y + 0.38, 5.15), (2.60, 0.76, 0.82), m["oak_dark"], solid=True)
    b.box((-6.10, FL2_Y + 0.92, 5.20), (0.64, 0.32, 0.44), m["steel_dark"], solid=True)
    b.box((-4.60, FL2_Y + 1.55, -5.02), (3.40, 1.15, 0.08), m["depot_green"])
    b.box((-4.60, FL2_Y + 1.55, -4.96), (3.16, 0.96, 0.03), m["sign_panel"])

    # Warm interior ceiling lights on both floors
    for lx, ly, lz in ((-3.20, 3.34, 0.40), (5.80, 3.18, -0.20), (-4.20, h_main - 0.18, 2.60)):
        b.box((lx, ly, lz), (2.00, 0.08, 0.24), m["bulb_warm"])

    notes = (
        "Oxgate freight rail yard office and crew house (oxgate_yard_office, asymmetrical 17.6 x 13.8 m "
        "footprint, +Z gate front): weathered two-storey red-brick waybill and dispatch block with "
        "limestone trim, hipped slate roof, offset north-west chimney, VHF radio mast, and cantilevered "
        "second-floor ochre-and-green yardmaster observation corner bay, paired with a lower single-storey "
        "grey cinderblock and corrugated-tin east crew locker annex. Step-free walkable ground floor "
        "with open front and rear doors, waybill counter, crew locker room, and walkable 32-degree "
        "interior stair ramp to the upper yardmaster deck. Solid collider: solid-colonly."
    )
    return b.done(notes)


if __name__ == "__main__":
    build()
