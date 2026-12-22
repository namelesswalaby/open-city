"""Oxgate east side: regional supermarket at Main and the mile road (`oxgate_mile_road_grocery`).

Fits within the 70 x 40 m mile-road grocery plot (built footprint 51.6 x 32.4 m including the
front shopping-cart canopy and rear back-lane truck unloading dock). Game axes (x east, y up,
z south), front +Z toward the car park, rear -Z on the back truck lane, zero at ground floor middle.

Features:
  * Asymmetric front (+Z): off-centre gabled brick and green-fascia entrance tower on the west
    third (x = -12.2 m) with two wide 2.20 x 2.50 m open sliding-door portals, sheltered cart
    corral on the far west, continuous steel sidewalk canopy with poster windows across the
    centre-east, and a lower-parapet bakery and bottle-return side annex on the far east (+X)
    with its own 1.30 x 2.30 m customer door.
  * Walkable sales floor and stockroom (y = 0.00 .. 6.20 m): four checkout lanes, angled produce
    tables, five stocked grocery gondola aisles, east bakery counter, glass-door dairy cooler
    wall, and two 2.00 m double stockroom portals.
  * Back-lane truck unloading (-Z): raised 1.15 m concrete loading dock on the rear-west with
    rubber dock bumpers, one open 2.60 x 2.80 m truck bay and one closed ribbed steel bay,
    walkable dock access stair (backed by a 32-degree ramp), step-free rear staff door, and
    dumpster enclosure.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl

NAME = "oxgate_mile_road_grocery"
COLOURS = {
    "brick": ("#c2a98d", 0.88),
    "brick_base": ("#8c7258", 0.90),
    "block_rear": ("#b2aea5", 0.92),
    "fascia_green": ("#275845", 0.55),
    "accent_ochre": ("#c98a2c", 0.60),
    "steel": ("#535b61", 0.48),
    "steel_dark": ("#2d3236", 0.55),
    "shutter": ("#9ba3a9", 0.45),
    "glass": ("#7fa0ab", 0.20),
    "floor_tile": ("#d8d2c3", 0.62),
    "stock_floor": ("#8e8b84", 0.88),
    "concrete": ("#9a968e", 0.92),
    "plaster": ("#e6e1d5", 0.90),
    "roof": ("#4a4e52", 0.92),
    "shelf": ("#cbc6ba", 0.58),
    "wood": ("#87603d", 0.72),
    "goods_a": ("#c99f38", 0.70),
    "goods_b": ("#3a6c96", 0.70),
    "goods_c": ("#b04238", 0.70),
    "produce_green": ("#5d9239", 0.78),
    "produce_red": ("#b53e33", 0.75),
    "bumper_black": ("#212326", 0.85),
    "ice_white": ("#e4e6e8", 0.55),
    "lamp": ("#f6e8b8", 0.25),
    "sign_panel": ("#f2ece0", 0.48),
}

X0, X1 = -24.00, 17.50       # 41.50 m main supermarket hall
AX1 = 24.00                  # + 6.50 m lower east bakery and bottle-return wing = 48.00 m total width!
Z0, Z1 = -13.00, 12.50       # 25.50 m building depth (+ front canopy & rear dock = 32.1 m <= 40 m)
T = 0.34
HALL_Y = 6.20
PAR_Y = 6.95
ANNEX_Y = 4.80
ANNEX_PAR = 5.35


def build():
    oc.reset()
    m = {r: oc.mat(r, c, rough=k) for r, (c, k) in COLOURS.items()}
    b = Build(NAME)
    b.first = m["brick"]

    # --- 1. Ground Slabs, Deep Perimeter Footing & Front Sidewalk Promenade ---
    b.box(((X0 + X1) / 2.0, -0.80, -0.25), (X1 - X0, 1.60, Z1 - Z0), m["brick_base"], solid=True)
    b.box(((X1 + AX1) / 2.0, -0.80, 2.65), (AX1 - X1, 1.60, Z1 + 7.20), m["brick_base"], solid=True)
    # Sales floor tile (z = -7.20 .. +12.40 m) & rear concrete stockroom floor (z = -12.90 .. -7.20 m)
    b.box(((X0 + AX1) / 2.0, 0.02, 2.60), (AX1 - X0 - 0.10, 0.04, 19.60), m["floor_tile"], solid=True)
    b.box(((X0 + X1) / 2.0, 0.02, -10.05), (X1 - X0 - 0.10, 0.04, 5.70), m["stock_floor"], solid=True)
    # Front customer sidewalk (+Z: z = +12.50 .. +15.40 m) & rear truck lane apron (-Z: z = -16.60 .. -13.00 m)
    b.box((0.0, -0.36, Z1 + 1.45), (AX1 - X0 + 1.60, 0.72, 2.90), m["concrete"], solid=True)
    b.box((-2.50, -0.36, Z0 - 1.80), (43.00, 0.72, 3.60), m["concrete"], solid=True)

    # --- 2. Asymmetric Front Facade (+Z): West Sign Tower, Canopy Windows & East Bakery Wing ---
    fz = Z1 - T / 2.0
    # Main front wall (x = -24.00 .. +17.50 m):
    #   - Far west cart-shelter wall (-24.00 .. -16.80): solid buff brick with dark base band
    #   - Off-centre Dual Automatic Door Entrance Pavilion (-16.80 .. -7.60): TWO wide 2.20 x 2.50 m portals!
    #   - Centre-East Storefront Window Run (-7.60 .. +17.50): three wide display and poster window bays
    front_gaps = [
        (-14.30, 2.20, 0.00, 2.52),   # West automatic entrance portal (2.20 x 2.52 m clear!)
        (-10.10, 2.20, 0.00, 2.52),   # East automatic exit portal (2.20 x 2.52 m clear!)
        (-2.80, 5.60, 0.90, 3.45),
        (4.60, 5.60, 0.90, 3.45),
        (12.00, 5.60, 0.90, 3.45),
    ]
    b.wall("x", fz, X0, X1, PAR_Y, m["brick"], gaps=front_gaps, thick=T)
    b.box(((X0 + X1) / 2.0, 0.44, Z1 + 0.03), (X1 - X0 - 9.40, 0.88, 0.06), m["brick_base"])

    # Storefront glazing, mullions, solid window hit-boxes & weekly-specials blank poster boards
    for wx in (-2.80, 4.60, 12.00):
        b.box((wx, 2.175, fz), (5.56, 2.54, 0.06), m["glass"])
        b.hit((wx, 2.175, fz), (5.60, 2.55, 0.14))
        for mx in (wx - 1.85, wx, wx + 1.85):
            b.box((mx, 2.175, Z1 + 0.03), (0.08, 2.56, 0.08), m["steel_dark"])
        # Blank paper weekly-specials signs hung inside upper glass (asymmetric count)
        b.box((wx - 0.92, 2.55, Z1 - 0.06), (1.10, 0.82, 0.03), m["sign_panel"])
        if wx != 4.60:
            b.box((wx + 0.92, 2.55, Z1 - 0.06), (1.10, 0.82, 0.03), m["sign_panel"])

    # Sliding glass automatic door leaves parked open outside the 2.20 m clear portals
    for px in (-15.95, -12.20, -8.45):
        b.box((px, 1.26, Z1 + 0.04), (1.05, 2.50, 0.08), m["steel_dark"])
        b.box((px, 1.26, Z1 + 0.05), (0.88, 2.24, 0.04), m["glass"])

    # Tall Off-Centre Gabled Supermarket Sign Tower over Entrance (x = -17.20 .. -7.20 m, peak 9.35 m)
    b.box((-12.20, 7.60, Z1 + 0.25), (10.20, 1.35, 1.10), m["brick"], solid=True)
    b.gable((-12.20, 8.26, Z1 + 0.25), (10.60, 1.36), 1.15, m["fascia_green"], ridge="z", ends=m["fascia_green"])
    b.box((-12.20, 7.62, Z1 + 0.84), (7.80, 1.05, 0.10), m["sign_panel"])
    b.box((-12.20, 6.86, Z1 + 0.83), (9.80, 0.20, 0.12), m["accent_ochre"])

    # Continuous Green & Ochre Front Sidewalk Canopy (x = -23.60 .. +17.50 m, z = +12.50 .. +15.30 m)
    b.box((-3.05, 3.88, Z1 + 1.42), (41.20, 0.44, 2.86), m["fascia_green"], solid=True)
    b.box((-3.05, 3.63, Z1 + 2.86), (41.24, 0.12, 0.08), m["accent_ochre"])
    for cx in (-23.20, -17.00, -7.40, -0.10, 8.30, 16.90):
        b.box((cx, 1.83, Z1 + 2.62), (0.24, 3.66, 0.24), m["steel_dark"], solid=True)
        b.box((cx, 3.62, Z1 + 1.45), (0.65, 0.05, 1.80), m["lamp"])

    # Sheltered West Shopping-Cart Corral & East Sidewalk Ice Merchandiser Chest
    for rail_z in (Z1 + 0.70, Z1 + 2.10):
        b.box((-20.40, 0.48, rail_z), (4.60, 0.92, 0.08), m["steel"], solid=True)
    # Row of nested steel shopping carts inside corral
    b.box((-20.60, 0.48, Z1 + 1.40), (3.40, 0.88, 0.72), m["shutter"], solid=True)
    # White ice chest & propane exchange locker beside east canopy
    b.box((5.80, 0.62, Z1 + 0.58), (2.10, 1.24, 0.92), m["ice_white"], solid=True)
    b.box((5.80, 1.42, Z1 + 0.12), (1.90, 0.34, 0.06), m["sign_panel"])

    # Far-East Lower Bakery & Bottle-Return Annex (x = +17.50 .. +24.00 m, y = 0.00 .. 5.35 m)
    b.wall("x", fz, X1, AX1, ANNEX_PAR, m["brick"],
           gaps=[(19.60, 1.35, 0.00, 2.35), (22.10, 1.80, 0.95, 2.95)], thick=T)
    b.box((22.10, 1.95, fz), (1.76, 1.98, 0.06), m["glass"])
    b.hit((22.10, 1.95, fz), (1.80, 2.00, 0.14))
    b.box((20.75, 3.25, Z1 + 0.55), (6.30, 0.30, 1.15), m["fascia_green"], solid=True)
    b.box((20.75, 3.92, Z1 + 0.08), (4.60, 0.52, 0.06), m["sign_panel"])

    # --- 3. Side Walls (-X West, +X East) & Roofs ---
    b.wall("z", X0 + T / 2.0, Z0, Z1, PAR_Y, m["brick"], thick=T)
    # Annex east outer wall (+X = +24.00 m) runs from z = -7.20 .. +12.50 m
    b.wall("z", AX1 - T / 2.0, -7.20, Z1, ANNEX_PAR, m["brick"],
           gaps=[(2.50, 2.20, 1.05, 2.95)], thick=T)
    b.box((AX1 - T / 2.0, 2.00, 2.50), (0.06, 1.88, 2.16), m["glass"])
    b.hit((AX1 - T / 2.0, 2.00, 2.50), (0.14, 1.90, 2.20))
    b.wall("x", -7.20 + T / 2.0, X1, AX1, ANNEX_PAR, m["block_rear"], thick=T)
    # Main hall upper east step-up wall above the lower annex roof (x = +17.50 m)
    b.wall("z", X1 - T / 2.0, Z0, -7.20, PAR_Y, m["block_rear"], thick=T)
    b.wall("z", X1 - T / 2.0, -7.20, Z1, PAR_Y, m["brick"], bottom=ANNEX_Y, thick=T)

    # Flat tar-and-gravel roofs + dark steel parapet caps + rooftop refrigeration condenser bank
    b.box(((X0 + X1) / 2.0, HALL_Y - 0.16, -0.25), (X1 - X0 - 0.30, 0.32, Z1 - Z0 - 0.30), m["roof"], solid=True)
    b.box(((X1 + AX1) / 2.0, ANNEX_Y - 0.14, 2.65), (AX1 - X1 - 0.20, 0.28, 19.50), m["roof"], solid=True)
    for rx, rz in ((-14.0, -5.5), (-8.5, -5.5), (3.5, -4.0), (10.5, 1.5)):
        b.box((rx, HALL_Y + 0.55, rz), (2.60, 1.10, 1.90), m["steel"], solid=True)

    # --- 4. Rear Wall & Back-Lane Truck Unloading Dock (-Z) ---
    bz = Z0 + T / 2.0
    # Bay 1 (x = -15.80 m): OPEN 2.60 x 2.85 m freight bay at dock height y = 1.15 m (clear to walk through!)
    # Bay 2 (x = -10.80 m): closed ribbed overhead freight door
    # Ground-level staff delivery door at x = +8.50 m (1.35 x 2.35 m clear at y = 0.00 m!)
    rear_gaps = [
        (-15.80, 2.60, 1.15, 4.00),
        (8.50, 1.35, 0.00, 2.35),
    ]
    b.wall("x", bz, X0, X1, PAR_Y, m["block_rear"], gaps=rear_gaps, thick=T)

    # Raised 1.15 m Concrete Truck Unloading Dock Platform (x = -19.20 .. -7.20 m, z = -16.10 .. -13.00 m)
    b.box((-13.20, 0.575, -14.55), (12.00, 1.15, 3.10), m["concrete"], solid=True)
    # Walkable concrete stair & 32-degree ramp from back lane (x = -7.20 .. -5.35 m) up onto dock!
    dock_run = 1.85
    for s in range(6):
        sx0 = -5.35 - (s + 1) * (dock_run / 6.0)
        sx1 = -5.35 - s * (dock_run / 6.0)
        sy = 1.15 * (s + 1) / 6.0
        b.box(((sx0 + sx1) / 2.0, sy / 2.0, -14.55), (dock_run / 6.0 + 0.02, sy, 1.60), m["concrete"])
    b.slab([(-7.20, -13.75), (-5.35, -13.75), (-5.35, -15.35), (-7.20, -15.35)],
           0.0, 1.15, m["concrete"], solid=True, seen=False,
           top_y=[1.15, 0.0, 0.0, 1.15], bottom_y=[0.0, 0.0, 0.0, 0.0])
    # Steel dock guardrail along west edge of raised dock
    b.box((-19.10, 1.65, -14.55), (0.10, 1.00, 3.00), m["steel_dark"], solid=True)
    # Black rubber truck dock bumpers & yellow bay guide stripes
    for bx_bay in (-15.80, -10.80):
        for dx in (-1.35, 1.35):
            b.box((bx_bay + dx, 0.85, -16.16), (0.28, 0.56, 0.14), m["bumper_black"])
    # Rolled-up shutter hood over open Bay 1 & closed ribbed steel shutter in Bay 2
    b.box((-15.80, 4.18, Z0 - 0.22), (2.86, 0.44, 0.42), m["steel_dark"])
    b.box((-10.80, 2.58, Z0 - 0.04), (2.64, 2.86, 0.08), m["shutter"])
    b.box((-13.30, 4.55, Z0 - 1.40), (12.40, 0.18, 2.85), m["steel_dark"], solid=True)  # dock weather canopy

    # Rear staff door canopy (+8.50 m) & twin steel waste dumpsters (+1.50, +4.20 m)
    b.box((8.50, 2.52, Z0 - 0.55), (1.95, 0.12, 1.10), m["steel_dark"], solid=True)
    b.box((8.50, 2.42, Z0 - 0.45), (0.44, 0.06, 0.22), m["lamp"])
    for dx in (0.80, 3.40):
        b.box((dx, 0.68, Z0 - 1.35), (1.85, 1.36, 1.30), m["fascia_green"], solid=True)
        b.box((dx, 1.40, Z0 - 1.35), (1.92, 0.08, 1.36), m["bumper_black"])

    # --- 5. Walkable Interior: Checkouts, Gondola Aisles, Produce Island, Bakery & Stockroom ---
    # Stockroom partition wall at z = -7.20 m with TWO wide 2.00 x 2.45 m walkthrough double doorways!
    b.wall("x", -7.20, X0 + T, X1 - T, HALL_Y - 0.30, m["plaster"],
           gaps=[(-14.50, 2.00, 0.00, 2.45), (10.50, 2.00, 0.00, 2.45)], thick=0.24)
    # Interior ramp inside stockroom behind Bay 1 (-15.80 m) so a player walking in from the 1.15 m
    # truck bay walks smoothly down onto the y = 0.00 m stockroom floor!
    b.slab([(-17.30, -9.80), (-14.30, -9.80), (-14.30, -12.66), (-17.30, -12.66)],
           0.0, 1.15, m["concrete"], solid=True,
           top_y=[0.0, 0.0, 1.15, 1.15], bottom_y=[0.0, 0.0, 0.0, 0.0])

    # Dairy & frozen reach-in glass cooler bank along front of stockroom partition (-11.0 .. +7.5 m)
    b.box((-1.75, 1.15, -6.55), (18.20, 2.30, 0.96), m["shelf"], solid=True)
    b.box((-1.75, 1.25, -6.05), (17.90, 1.75, 0.04), m["glass"])

    # Five stocked grocery gondola shelving aisles (x = -15.0, -9.0, -3.0, +3.0, +9.0 m; z = -3.8 .. +4.2 m)
    for gx in (-15.0, -9.0, -3.0, 3.0, 9.0):
        b.box((gx, 0.92, 0.20), (1.15, 1.84, 8.00), m["shelf"], solid=True)
        for k, role in enumerate(("goods_a", "goods_b", "goods_c")):
            b.box((gx, 0.44 + k * 0.54, 0.20), (1.24, 0.30, 7.70), m[role])

    # Four front-west checkout counters (x = -13.5, -10.3, -7.1, -3.9 m; z = +7.80 m)
    for cx in (-13.5, -10.3, -7.1, -3.9):
        b.box((cx, 0.46, 7.80), (0.86, 0.92, 2.60), m["steel_dark"], solid=True)
        b.box((cx, 0.95, 7.80), (0.76, 0.05, 2.40), m["bumper_black"])
        b.box((cx + 0.15, 1.14, 7.10), (0.38, 0.34, 0.38), m["shelf"])

    # Three angled wooden produce display tables on front-east floor (x = +3.5, +8.0, +12.5 m; z = +7.80 m)
    for k, px in enumerate((3.50, 8.00, 12.50)):
        b.box((px, 0.44, 7.80), (2.20, 0.88, 1.50), m["wood"], solid=True)
        p_mat = m["produce_green"] if k % 2 == 0 else m["produce_red"]
        b.box((px, 0.94, 7.80), (2.00, 0.16, 1.30), p_mat)

    # Bakery & deli counter inside the east wing (x = +20.80 m, z = +1.50 m)
    b.box((20.80, 0.55, 1.50), (1.10, 1.10, 6.80), m["wood"], solid=True)
    b.box((20.40, 1.34, 1.50), (0.55, 0.48, 6.40), m["glass"])

    # Ceiling fluorescent light strips
    for lx in (-18.0, -11.0, -4.0, 3.0, 10.0, 16.0):
        for lz in (-3.5, 2.5, 8.5):
            b.box((lx, HALL_Y - 0.36, lz), (0.45, 0.07, 3.60), m["lamp"])

    notes = (
        "East-side mile-road supermarket (51.6 x 32.0 m within the 70 x 40 m plot; gabled sign "
        "tower 9.41 m, main hall parapet 6.95 m, east bakery annex 5.35 m). Asymmetric front (+Z) "
        "with west sheltered cart corral, two wide 2.20 x 2.52 m automatic-door portals, green "
        "sidewalk canopy, poster display windows, and a 1.35 m east bakery door. Walkable interior "
        "with checkouts, five stocked gondola aisles, produce tables, dairy coolers, and stockroom. "
        "Rear back-lane raised 1.15 m truck loading dock (-Z) with open 2.60 x 2.85 m freight bay, "
        "walkable dock stair and interior ramp, staff door, and dumpsters. Solid shape: "
        "solid-colonly."
    )
    record = oc.export(NAME, [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview(NAME, (61.5, 36.0, 12.0), shots=(("front", 328, 16), ("back", 148, 16)), middle=bl((0.0, 3.8, -0.5)))


if __name__ == "__main__":
    build()
