"""Oxgate highway drive-through fried chicken restaurant (oxgate_chicken_drive_thru).

Asymmetrical small-town American fried-chicken chain building (~15.6 x 19.6 m overall, +Z highway front):
  * Offset taller east dining pavilion in warm red brick and buttermilk-cream gable siding under a
    barn-red standing-seam gable roof with a louvered roof cupola, paired with a lower west-and-rear
    painted buff-block fryer kitchen wing and cantilevered drive-through canopies along the west lane.
  * Rooftop tapered white-and-red striped chicken bucket beacon on an open steel truss cradle at the
    front-west corner, front porch blank sign_panel fascia, and rear-west lighted drive-through menu
    canopy with speaker post.
  * Step-free walkable quarry-tile floor (y = 0.04 m) from the open 1.70 x 2.35 m front double doors
    through the dining concourse, order counter with warm-lit fried chicken display case and overhead
    menu board, open kitchen passway, and open 1.25 x 2.25 m rear service door.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "brick_red": "#9c4334",
    "block_buff": "#d4c7ae",
    "cream_siding": "#f0e7d2",
    "barn_red": "#b83228",
    "mustard_gold": "#d99b2e",
    "roof_red": "#872922",
    "roof_tar": "#3a3e42",
    "concrete": "#9d9990",
    "tile_floor": "#b56945",
    "plaster": "#ebe5d8",
    "steel": "#7c848c",
    "steel_dark": "#2d3238",
    "chrome": "#bcc4cc",
    "glass": "#2c4252",
    "glass_warm": "#dfa954",
    "bucket_white": "#f4f1ea",
    "chicken_gold": "#c9832b",
    "wood_blonde": "#c89e63",
    "vinyl_red": "#b02e26",
    "oil_drum": "#2b4d66",
    "bulb_warm": "#fff0b5",
    "sign_panel": "#f2ede0",
}

FLOOR_Y = 0.04
T = 0.28


def add_rooftop_bucket(b, cx, base_y, cz, m):
    """Tapered white-and-red striped fried-chicken bucket on a steel rooftop cradle."""
    for dx in (-0.75, 0.75):
        for dz in (-0.75, 0.75):
            b.box((cx + dx, base_y + 0.42, cz + dz), (0.12, 0.84, 0.12), m["steel_dark"], solid=True)
    b.box((cx, base_y + 0.86, cz), (1.74, 0.10, 1.74), m["steel_dark"], solid=True)
    b.beam((cx - 0.75, base_y + 0.06, cz - 0.75), (cx + 0.75, base_y + 0.82, cz - 0.75), 0.08, 0.08, m["steel_dark"])
    b.beam((cx + 0.75, base_y + 0.06, cz + 0.75), (cx - 0.75, base_y + 0.82, cz + 0.75), 0.08, 0.08, m["steel_dark"])

    by0 = base_y + 0.91
    profile = [
        (by0, 0.74),
        (by0 + 1.88, 1.04),
        (by0 + 1.92, 1.12),
        (by0 + 2.08, 1.12),
        (by0 + 2.11, 1.00),
    ]
    b.seen.lathe((cx, -cz), profile, 12, m["bucket_white"])
    b.hit((cx, by0 + 1.00, cz), (1.00, 1.90, 1.00))

    n_stripes = 8
    for i in range(n_stripes):
        ang = math.tau * i / n_stripes + 0.2
        ca, sa = math.cos(ang), math.sin(ang)
        p0 = (cx + ca * 0.76, by0 + 0.05, cz + sa * 0.76)
        p1 = (cx + ca * 1.05, by0 + 1.85, cz + sa * 1.05)
        b.beam(p0, p1, 0.26, 0.07, m["barn_red"])

    for ox, oz, rad, hgt in (
        (0.0, 0.0, 0.44, 0.34),
        (-0.42, 0.24, 0.34, 0.28),
        (0.40, 0.28, 0.32, 0.26),
        (-0.26, -0.38, 0.33, 0.27),
        (0.36, -0.32, 0.35, 0.29),
    ):
        b.seen.disc(bl((cx + ox, by0 + 2.18, cz + oz)), rad, hgt, m["chicken_gold"], axis="z", sides=8)


def build():
    oc.reset()
    shiny = ("glass", "glass_warm", "chrome", "bulb_warm", "barn_red")
    m = {k: oc.mat(k, v, rough=0.28 if k in shiny else 0.86) for k, v in COLOURS.items()}
    b = Build("oxgate_chicken_drive_thru")
    b.first = m["brick_red"]

    # Asymmetrical layout:
    # Main shell x = -4.90 .. +6.90 (width 11.80 m), z = -8.40 .. +8.20 (depth 16.60 m)
    # East taller dining pavilion: x = -0.70 .. +6.90, z = -1.20 .. +8.20 (wall top 4.55 m + gable to 5.95 m)
    # Front-east covered porch: x = -0.30 .. +6.90, z = +8.20 .. +9.85
    # West & rear lower kitchen/fryer wing: wall top 3.95 m, flat tar roof with parapet
    x_w, x_mid, x_e = -4.90, -0.70, 6.90
    z_n, z_mid, z_s = -8.40, -1.20, 8.20
    h_low, h_hi = 3.95, 4.55

    # --- 1. Ground Footing Skirt (strictly y <= 0.00, tucked cleanly under shell & porch) ---
    b.box((1.00, -0.22, -0.10), (11.76, 0.44, 16.56), m["concrete"], solid=True)
    b.box((3.30, -0.22, 9.04), (7.18, 0.44, 1.68), m["concrete"], solid=True)

    # Interior quarry-tile floor (y = 0.00 .. 0.04) and exterior concrete walk aprons
    b.box((1.00, FLOOR_Y / 2.0, -0.10), (11.64, FLOOR_Y, 16.44), m["tile_floor"], solid=True)
    b.box((3.30, 0.02, 9.04), (7.22, 0.04, 1.72), m["concrete"], solid=True)
    b.box((2.50, 0.02, -8.92), (3.10, 0.04, 1.04), m["concrete"], solid=True)

    # Interior ceilings
    b.box((-2.80, h_low - 0.12, 3.50), (3.90, 0.10, 9.10), m["plaster"], solid=True)
    b.box((1.00, h_low - 0.12, -4.80), (11.30, 0.10, 6.90), m["plaster"], solid=True)
    b.box((3.10, h_hi - 0.12, 3.50), (7.30, 0.10, 9.10), m["plaster"], solid=True)

    # --- 2. Exterior Walls (asymmetrical brick front-east wing + buff-block kitchen wing) ---
    # South (+Z) front wall: lower kitchen section on west (-4.90..-0.70), taller dining front (-0.70..+6.90)
    b.wall("x", z_s - T / 2.0, x_w, x_mid, h_low, m["block_buff"],
           gaps=[(-2.80, 1.60, 1.05, 2.45)], thick=T, bottom=0.0)
    b.box((-2.80, 1.75, z_s - T / 2.0), (1.54, 1.36, 0.05), m["glass"], solid=True)
    b.box((-2.80, 1.01, z_s + 0.04), (1.76, 0.08, 0.14), m["concrete"])

    # Taller south dining wall with off-center double entrance at x = +1.85 (width 1.70, head 2.35)
    b.wall("x", z_s - T / 2.0, x_mid, x_e, h_hi, m["brick_red"],
           gaps=[
               (0.15, 1.20, 0.72, 2.55),
               (1.85, 1.70, 0.00, 2.35),
               (4.75, 3.10, 0.72, 2.55),
           ],
           thick=T, bottom=0.0)
    for wx, ww in ((0.15, 1.20), (4.75, 3.10)):
        b.box((wx, 1.635, z_s - T / 2.0), (ww - 0.04, 1.79, 0.05), m["glass"], solid=True)
        b.box((wx, 0.68, z_s + 0.04), (ww + 0.16, 0.08, 0.14), m["cream_siding"])
    # Open double entrance frames and inward-swung glass doors (clear passage 1.54 m wide)
    for jx in (1.00, 2.70):
        b.box((jx, 1.18, z_s + 0.03), (0.08, 2.36, 0.12), m["chrome"])
    b.box((1.85, 2.40, z_s + 0.03), (1.86, 0.10, 0.12), m["chrome"])
    for side in (-1, 1):
        dx = 1.85 + side * 0.80
        b.box((dx, 1.14, z_s - T - 0.40), (0.06, 2.22, 0.76), m["chrome"], solid=True)

    # East (+X) side wall: brick along dining room (-1.20..+8.20), buff block along rear kitchen (-8.40..-1.20)
    b.wall("z", x_e - T / 2.0, z_mid, z_s - T, h_hi, m["brick_red"],
           gaps=[
               (0.65, 2.10, 0.72, 2.55),
               (3.55, 2.10, 0.72, 2.55),
               (6.35, 1.80, 0.72, 2.55),
           ],
           thick=T, bottom=0.0)
    for wz, ww in ((0.65, 2.10), (3.55, 2.10), (6.35, 1.80)):
        b.box((x_e - T / 2.0, 1.635, wz), (0.05, 1.79, ww - 0.04), m["glass"], solid=True)
        b.box((x_e + 0.04, 0.68, wz), (0.14, 0.08, ww + 0.16), m["cream_siding"])
        # Striped red-and-cream sunshade awnings over east dining windows
        b.beam((x_e + 0.02, 2.74, wz), (x_e + 0.62, 2.38, wz), ww + 0.24, 0.08, m["barn_red"])
        b.box((x_e + 0.64, 2.32, wz), (0.06, 0.14, ww + 0.24), m["cream_siding"])

    b.wall("z", x_e - T / 2.0, z_n + T, z_mid, h_low, m["block_buff"],
           gaps=[(-4.60, 1.30, 1.35, 2.35)], thick=T, bottom=0.0)
    b.box((x_e - T / 2.0, 1.85, -4.60), (0.05, 0.96, 1.24), m["glass"], solid=True)

    # North (-Z) rear wall: buff block, off-center open service door at x = +2.45 (width 1.25, head 2.25)
    b.wall("x", z_n + T / 2.0, x_w, x_e, h_low, m["block_buff"],
           gaps=[
               (-1.90, 1.20, 1.40, 2.35),
               (2.45, 1.25, 0.00, 2.25),
           ],
           thick=T, bottom=0.0)
    b.box((-1.90, 1.875, z_n + T / 2.0), (1.14, 0.91, 0.05), m["glass"], solid=True)
    # Open rear steel door swung back outside against the wall + rain hood
    b.box((2.45, 2.31, z_n - 0.04), (1.46, 0.10, 0.12), m["steel_dark"])
    b.beam((2.45, 2.58, z_n - 0.02), (2.45, 2.38, z_n - 0.78), 1.66, 0.08, m["steel"])
    b.box((3.52, 1.11, z_n - 0.08), (0.82, 2.18, 0.07), m["barn_red"], solid=True)

    # West (-X) drive-through wall: buff block with rear cashier bump-out & front pickup window
    b.wall("z", x_w + T / 2.0, z_n + T, z_s - T, h_low, m["block_buff"],
           gaps=[
               (-3.10, 1.35, 1.02, 2.28),
               (3.15, 1.75, 1.00, 2.32),
           ],
           thick=T, bottom=0.0)

    # Cashier enclosed bay booth at z = -3.10 and pickup counter window at z = +3.15
    b.box((x_w - 0.18, 0.51, -3.10), (0.42, 1.02, 1.56), m["barn_red"], solid=True)
    b.box((x_w - 0.18, 2.34, -3.10), (0.44, 0.12, 1.62), m["cream_siding"], solid=True)
    for sz_cheek in (-0.73, 0.73):
        b.box((x_w - 0.18, 1.66, -3.10 + sz_cheek), (0.40, 1.24, 0.10), m["barn_red"], solid=True)
    b.box((x_w - 0.36, 1.66, -3.10), (0.06, 1.24, 1.36), m["glass_warm"], solid=True)
    b.box((x_w - 0.22, 1.03, -3.10), (0.48, 0.08, 1.64), m["chrome"])

    b.box((x_w - 0.14, 0.98, 3.15), (0.44, 0.10, 1.92), m["chrome"])
    b.box((x_w + T / 2.0, 1.66, 3.15), (0.06, 1.28, 1.68), m["glass_warm"], solid=True)
    b.box((x_w - 0.03, 1.66, 3.15), (0.08, 1.28, 0.08), m["chrome"])

    # High cantilevered drive-through canopies (y = 3.22 m, well above vehicles)
    b.beam((x_w + 0.05, 3.42, -3.10), (x_w - 1.10, 3.22, -3.10), 2.15, 0.14, m["barn_red"])
    b.box((x_w - 1.12, 3.22, -3.10), (0.08, 0.20, 2.20), m["cream_siding"])
    b.beam((x_w + 0.05, 3.46, 3.15), (x_w - 1.25, 3.24, 3.15), 2.90, 0.16, m["barn_red"])
    b.box((x_w - 1.27, 3.24, 3.15), (0.08, 0.22, 2.96), m["cream_siding"])
    b.box((x_w - 1.32, 3.24, 3.15), (0.03, 0.16, 2.20), m["sign_panel"])

    # Decorative red-and-mustard ceramic belt bands around the building
    b.box((-2.80, 2.86, z_s + 0.03), (4.22, 0.22, 0.05), m["barn_red"])
    b.box((-2.80, 3.04, z_s + 0.04), (4.22, 0.10, 0.06), m["mustard_gold"])
    b.box((x_w - 0.03, 2.86, -0.10), (0.05, 0.22, 16.64), m["barn_red"])
    b.box((x_w - 0.04, 3.04, -0.10), (0.06, 0.10, 16.64), m["mustard_gold"])
    b.box((1.00, 2.86, z_n - 0.03), (11.84, 0.22, 0.05), m["barn_red"])

    # Step-up interior wall closing gap between h_low and h_hi around east dining pavilion
    b.box((x_mid + 0.14, (h_low + h_hi) / 2.0, 3.50), (T, h_hi - h_low, 9.40), m["brick_red"], solid=True)
    b.box((3.10, (h_low + h_hi) / 2.0, z_mid + 0.14), (7.60, h_hi - h_low, T), m["brick_red"], solid=True)

    # --- 3. Roofs: Pitched Barn-Red Gable + Cupola on East Wing, Parapet Flat Roof on Kitchen ---
    # Flat tar roof & parapet cap on kitchen wing
    b.box((-2.80, h_low + 0.06, 3.50), (4.24, 0.12, 9.44), m["roof_tar"], solid=True)
    b.box((1.00, h_low + 0.06, -4.80), (11.84, 0.12, 7.24), m["roof_tar"], solid=True)
    b.box((-2.80, h_low + 0.20, z_s - 0.10), (4.28, 0.22, 0.28), m["cream_siding"], solid=True)
    b.box((x_w + 0.10, h_low + 0.20, -0.10), (0.28, 0.22, 16.68), m["cream_siding"], solid=True)
    b.box((1.00, h_low + 0.20, z_n + 0.10), (11.88, 0.22, 0.28), m["cream_siding"], solid=True)
    b.box((x_e - 0.10, h_low + 0.20, -4.80), (0.28, 0.22, 7.24), m["cream_siding"], solid=True)

    # Pitched barn-red gable roof over dining wing (ridge along Z)
    b.gable((3.10, h_hi, 3.50), (7.96, 9.76), 1.42, m["roof_red"], ridge="z", ends=m["cream_siding"])
    # Front gable sign_panel board
    b.box((3.10, h_hi + 0.56, z_s + 0.42), (4.90, 0.82, 0.10), m["barn_red"])
    b.box((3.10, h_hi + 0.56, z_s + 0.49), (4.64, 0.64, 0.04), m["sign_panel"])

    # Offset square cupola on dining ridge
    cx_cup, cz_cup = 3.10, 3.20
    b.box((cx_cup, 5.95, cz_cup), (1.56, 0.78, 1.56), m["cream_siding"], solid=True)
    b.box((cx_cup, 5.98, cz_cup), (1.64, 0.34, 1.32), m["steel_dark"])
    b.box((cx_cup, 5.98, cz_cup), (1.32, 0.34, 1.64), m["steel_dark"])
    b.seen.prism((cx_cup, -cz_cup, 6.34, 1.84, 1.84), (cx_cup, -cz_cup, 6.96, 0.12, 0.12), m["roof_red"])
    b.solid.prism((cx_cup, -cz_cup, 6.34, 1.84, 1.84), (cx_cup, -cz_cup, 6.96, 0.12, 0.12), b.first)

    # Front-east covered timber/steel porch (+Z) with mustard posts and fascia sign_panel
    b.beam((3.30, 3.44, z_s), (3.30, 3.08, 9.88), 7.36, 0.16, m["roof_red"])
    b.box((3.30, 3.14, 9.92), (7.42, 0.34, 0.10), m["cream_siding"])
    b.box((3.30, 3.14, 9.99), (6.20, 0.24, 0.04), m["mustard_gold"])
    for px in (-0.15, 3.85, 6.65):
        b.box((px, 1.54, 9.72), (0.18, 3.08, 0.18), m["mustard_gold"], solid=True)
        b.box((px, 0.22, 9.72), (0.28, 0.44, 0.28), m["brick_red"], solid=True)

    # Giant striped rooftop chicken bucket at front-west kitchen corner!
    add_rooftop_bucket(b, -2.85, h_low + 0.12, 5.75, m)

    # --- 4. Asymmetrical Rear Kitchen Hood Stack, HVAC & Drive-Through Order Menu Board ---
    # Stainless fryer exhaust hood & spun fan stack on rear-west roof
    b.box((-2.45, h_low + 0.62, -3.60), (1.35, 1.00, 1.85), m["steel"], solid=True)
    b.seen.disc(bl((-2.45, h_low + 1.38, -3.60)), 0.42, 0.56, m["chrome"], axis="z", sides=10)
    b.seen.disc(bl((-2.45, h_low + 1.72, -3.60)), 0.62, 0.18, m["steel_dark"], axis="z", sides=10)
    # Offset HVAC condenser on rear-east roof
    b.box((3.40, h_low + 0.48, -5.10), (1.65, 0.74, 1.35), m["steel"], solid=True)
    b.box((3.40, h_low + 0.87, -5.10), (1.10, 0.06, 0.90), m["steel_dark"])

    # Rear-west outdoor cooking-oil drum pad & electric meter conduit on rear-east wall
    b.box((-3.25, 0.05, z_n - 0.52), (2.05, 0.10, 0.96), m["concrete"], solid=True)
    for dx in (-3.72, -2.82):
        b.seen.disc(bl((dx, 0.54, z_n - 0.52)), 0.30, 0.88, m["oil_drum"], axis="z", sides=10)
        b.hit((dx, 0.54, z_n - 0.52), (0.40, 0.84, 0.40))
    b.box((5.40, 1.55, z_n - 0.07), (0.48, 0.64, 0.14), m["steel"])
    b.box((5.40, 2.75, z_n - 0.04), (0.09, 2.20, 0.08), m["steel_dark"])

    # Drive-through order speaker post & hooded lighted menu board along rear-west lane edge
    mx_ord, mz_ord = x_w - 0.78, -6.35
    b.box((mx_ord, 0.03, mz_ord + 0.50), (0.76, 0.06, 2.30), m["concrete"], solid=True)
    b.box((mx_ord, 0.92, mz_ord), (0.20, 1.84, 0.20), m["barn_red"], solid=True)
    b.box((mx_ord - 0.04, 1.55, mz_ord), (0.22, 1.16, 1.72), m["barn_red"], solid=True)
    b.box((mx_ord - 0.17, 1.55, mz_ord), (0.04, 0.98, 1.52), m["sign_panel"])
    b.beam((mx_ord + 0.06, 2.20, mz_ord), (mx_ord - 0.44, 2.08, mz_ord), 1.84, 0.10, m["mustard_gold"])
    # Speaker box ahead of menu board
    b.box((mx_ord, 0.62, mz_ord + 1.35), (0.14, 1.24, 0.14), m["steel_dark"], solid=True)
    b.box((mx_ord - 0.04, 1.22, mz_ord + 1.35), (0.24, 0.34, 0.28), m["barn_red"], solid=True)

    # --- 5. Walkable Dining & Fryer Kitchen Interior (wide unobstructed path front to back) ---
    # Service counter along z = +0.55 from x = -4.20 to +1.05, leaving x = +1.10 .. +3.60 wide open!
    b.box((-1.58, FLOOR_Y + 0.48, 0.55), (5.24, 0.96, 0.76), m["barn_red"], solid=True)
    b.box((-1.58, FLOOR_Y + 0.99, 0.55), (5.34, 0.06, 0.86), m["cream_siding"])
    # Warm-lit glass fried-chicken display case on counter + golden trays
    b.box((-0.15, FLOOR_Y + 1.34, 0.52), (1.75, 0.64, 0.64), m["glass_warm"], solid=True)
    b.box((-0.15, FLOOR_Y + 1.68, 0.52), (1.82, 0.08, 0.70), m["chrome"])
    for tx in (-0.65, -0.15, 0.35):
        b.box((tx, FLOOR_Y + 1.14, 0.52), (0.40, 0.10, 0.46), m["chicken_gold"])
    # Cash register & drink fountain on counter
    b.box((-2.35, FLOOR_Y + 1.18, 0.55), (0.46, 0.34, 0.42), m["steel_dark"], solid=True)
    b.box((-3.65, FLOOR_Y + 1.36, 0.45), (0.68, 0.70, 0.54), m["chrome"], solid=True)

    # Hanging menu board behind order counter (bottom at y = 2.52 m, completely clear overhead)
    b.box((-1.55, 2.98, -0.45), (4.80, 0.86, 0.12), m["barn_red"])
    b.box((-1.55, 2.98, -0.37), (4.56, 0.68, 0.04), m["sign_panel"])

    # Kitchen partition wall behind menu board with wide open passway (x = +1.10 .. +3.35 open!)
    b.wall("x", -1.35, x_w + T, x_e - T, 3.65, m["plaster"],
           gaps=[(2.22, 2.15, 0.00, 2.55)], thick=0.20, bottom=FLOOR_Y)

    # West kitchen stainless fryer bank & prep table (clear of x = +1.10 .. +3.35 rear walk aisle)
    b.box((-3.95, FLOOR_Y + 0.46, -4.30), (1.05, 0.92, 4.20), m["steel"], solid=True)
    b.box((-3.95, FLOOR_Y + 1.04, -4.30), (1.05, 0.24, 4.20), m["chrome"])
    b.box((-0.65, FLOOR_Y + 0.45, -4.60), (1.90, 0.90, 1.10), m["steel"], solid=True)

    # Four dining booths along east window wall (x = +5.45), leaving x = +1.05 .. +4.35 concourse clear
    for bz in (0.65, 3.55, 6.35):
        b.box((5.55, FLOOR_Y + 0.38, bz), (1.65, 0.06, 0.76), m["wood_blonde"], solid=True)
        b.box((5.55, FLOOR_Y + 0.19, bz), (0.14, 0.38, 0.14), m["steel_dark"], solid=True)
        for sz in (-0.82, 0.82):
            b.box((5.55, FLOOR_Y + 0.24, bz + sz), (1.65, 0.44, 0.48), m["vinyl_red"], solid=True)
            b.box((5.55, FLOOR_Y + 0.62, bz + sz * 1.18), (1.65, 0.42, 0.14), m["vinyl_red"], solid=True)

    # Interior warm ceiling light strips
    for lx, lz in ((2.65, 2.20), (2.65, 5.60), (-2.40, 3.60), (0.80, -4.60)):
        b.box((lx, 3.74, lz), (2.10, 0.08, 0.24), m["bulb_warm"])

    notes = (
        "Oxgate highway drive-through fried chicken restaurant (oxgate_chicken_drive_thru, "
        "asymmetrical 15.6 x 19.6 m footprint, +Z highway front): offset red-brick and cream-gable "
        "east dining wing with barn-red gable roof, cupola, covered mustard-post front porch, and "
        "window awnings, paired with a lower painted buff-block west and rear fryer kitchen wing, "
        "cantilevered drive-through pay and pickup canopies, outdoor hooded menu board and speaker "
        "post, and a tapered red-and-white striped rooftop fried-chicken bucket beacon. Step-free "
        "walkable floor through open front double doors, dining booths, order counter with warm "
        "chicken case, open kitchen passway, and open rear service door. Solid collider: solid-colonly."
    )
    return b.done(notes)


if __name__ == "__main__":
    build()
