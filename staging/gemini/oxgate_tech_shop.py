"""Standing List Round 4: Oxgate Technical College Welding & Diesel Trade Hall (`oxgate_tech_shop`).

Design sheet: staging/gemini/design_oxgate_tech_shop.md
14.0 x 10.0 m 1974 golden-buff brick and ribbed steel-blue vocational trade lab hall
(+Z National Road campus drive, -Z welding-gas yard; fills docs/towns/oxgate.md item 33):
  * Golden-buff brick lower wall (0.04..4.10 m), ribbed steel-blue industrial upper cladding
    band (4.10..5.95 m) carrying a wide blank campus `sign_panel`, dark-steel coping parapet
    (6.10 m), and twin rooftop welding-fume exhaust stacks (7.40 m).
  * Completely step-free flush concrete shop floor (y = 0.04 m) through BOTH the wide open
    4.20 x 3.80 m west drive-in diesel/equipment bay (+Z, with stowed overhead door & yellow
    bollards) and the open 1.80 x 2.35 m east glazed student lobby entrance (+Z) under a
    cantilevered steel canopy, plus a flush 1.40 x 2.25 m rear gas-yard service door (-Z).
  * Walkable high-bay interior: yellow 5-tonne overhead I-beam bridge crane & hoist trolley,
    two steel welding booths with weld tables & amber-red curtains, two blue CNC mill / lathe
    enclosures with control screens & green status beacons, blue student lockers & instructor podium.
  * Exterior props: front-east concrete-and-steel campus bench, trade-schedule `sign_panel`, and
    rear exterior welding-gas cylinder cage stocked with green argon & red acetylene tanks.

Run with Blender (exports mods/base/models/oxgate_tech_shop.glb and art/data/oxgate_tech_shop.json).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "art", "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "buff_brick": "#c4a678",
    "steel_blue": "#3a556e",
    "steel_blue_dk": "#2d4357",
    "steel_dark": "#333940",
    "roof_dark": "#3d4248",
    "alum_frame": "#aeb6bd",
    "galv_stack": "#9aa3aa",
    "glass_dark": "#314652",
    "concrete_flr": "#9e9c96",
    "concrete_aprn": "#b3b0a8",
    "crane_yellow": "#e2b62a",
    "cnc_blue": "#35668c",
    "curtain_red": "#c44b2b",
    "argon_green": "#3d6e4c",
    "acet_red": "#b5322a",
    "screen_cyan": "#8ad4e6",
    "beacon_green": "#48c46a",
    "lamp_glow": "#f6f0d6",
    "sign_panel": "#f0ece0",
}


def build():
    oc.reset()
    shiny = ("alum_frame", "galv_stack", "glass_dark", "crane_yellow", "screen_cyan", "beacon_green", "lamp_glow")
    m = {k: oc.mat(k, v, rough=0.36 if k in shiny else 0.88) for k, v in COLOURS.items()}
    b = Build("oxgate_tech_shop")
    b.first = m["buff_brick"]

    W, D = 14.00, 10.00     # X: -7.00..+7.00, Z: -5.00..+5.00
    T = 0.32
    FLOOR_Y = 0.04
    BRICK_H = 4.10
    FASCIA_H = 5.95
    PARAPET_H = 6.10

    # --- 1. Footing Skirt, Exterior Aprons & Sealed Industrial Concrete Shop Floor ---
    b.box((0.0, -0.225, 0.0), (W + 0.16, 0.45, D + 0.16), m["concrete_flr"], solid=True)
    b.box((0.0, 0.016, D / 2.0 + 0.90), (W + 0.24, 0.04, 1.80), m["concrete_aprn"], solid=True)
    b.box((2.80, 0.016, -D / 2.0 - 0.85), (5.80, 0.04, 1.70), m["concrete_aprn"], solid=True)
    b.box((0.0, FLOOR_Y / 2.0, 0.0), (W - 0.10, FLOOR_Y, D - 0.10), m["concrete_flr"], solid=True)

    # --- 2. Golden-Buff Brick Lower Walls (0.04..4.10 m) & Ribbed Steel-Blue Upper Band ---
    # South front wall (+Z, z = +4.84):
    #   West drive-in diesel bay (x = -3.40, 4.20 x 3.80 m) + East student lobby door (x = +3.20, 1.80 x 2.35 m)
    #   + East ribbon lobby window (x = +5.45, 2.10 x 1.70 m) + Mid lobby glass (x = +0.75, 2.20 x 1.70 m)
    b.wall("x", D / 2.0 - T / 2.0, -W / 2.0, W / 2.0, BRICK_H, m["buff_brick"],
           gaps=[(-3.40, 4.20, FLOOR_Y, FLOOR_Y + 3.80),
                 (0.55, 1.80, 0.95, 2.65),
                 (3.20, 1.80, FLOOR_Y, FLOOR_Y + 2.35),
                 (5.45, 2.10, 0.95, 2.65)],
           thick=T, bottom=FLOOR_Y, solid=True)
    # North rear wall (-Z, z = -4.84): open 1.40 x 2.25 m service door at x = +3.80 + shop windows
    b.wall("x", -D / 2.0 + T / 2.0, -W / 2.0, W / 2.0, BRICK_H, m["buff_brick"],
           gaps=[(3.80, 1.40, FLOOR_Y, FLOOR_Y + 2.25),
                 (-3.40, 3.60, 2.10, 3.40),
                 (0.40, 2.40, 2.10, 3.40)],
           thick=T, bottom=FLOOR_Y, solid=True)
    # West & East side walls with high industrial clerestory ribbon windows
    for side in (-1, 1):
        wx = side * (W / 2.0 - T / 2.0)
        b.wall("z", wx, -D / 2.0 + T, D / 2.0 - T, BRICK_H, m["buff_brick"],
               gaps=[(-2.20, 2.80, 2.10, 3.40), (2.20, 2.80, 2.10, 3.40)],
               thick=T, bottom=FLOOR_Y, solid=True)
        for wz in (-2.20, 2.20):
            b.box((wx, 2.75, wz), (0.06, 1.26, 2.76), m["glass_dark"], solid=True)

    # Front & rear glazing
    for wx, ww in ((0.55, 1.80), (5.45, 2.10)):
        b.box((wx, 1.80, D / 2.0 - T / 2.0), (ww - 0.04, 1.66, 0.06), m["glass_dark"], solid=True)
        b.box((wx, 1.80, D / 2.0 - T / 2.0 + 0.04), (0.05, 1.66, 0.05), m["alum_frame"])
    for wx, ww in ((-3.40, 3.60), (0.40, 2.40)):
        b.box((wx, 2.75, -D / 2.0 + T / 2.0), (ww - 0.04, 1.26, 0.06), m["glass_dark"], solid=True)

    # Ribbed steel-blue upper cladding band (y = 4.10..5.95 m) + dark steel coping parapet + roof deck
    for side in (-1, 1):
        b.box((0.0, (BRICK_H + FASCIA_H) / 2.0, side * (D / 2.0 - T / 2.0)),
              (W, FASCIA_H - BRICK_H, T), m["steel_blue"], solid=True)
        b.box((side * (W / 2.0 - T / 2.0), (BRICK_H + FASCIA_H) / 2.0, 0.0),
              (T, FASCIA_H - BRICK_H, D - 2 * T), m["steel_blue"], solid=True)
    # Dark steel coping cap around parapet (y = 5.95..6.10 m) & flat roof deck
    b.box((0.0, (FASCIA_H + PARAPET_H) / 2.0, D / 2.0 - T / 2.0), (W + 0.12, 0.16, T + 0.10), m["steel_dark"])
    b.box((0.0, (FASCIA_H + PARAPET_H) / 2.0, -D / 2.0 + T / 2.0), (W + 0.12, 0.16, T + 0.10), m["steel_dark"])
    for side in (-1, 1):
        b.box((side * (W / 2.0 - T / 2.0), (FASCIA_H + PARAPET_H) / 2.0, 0.0),
              (T + 0.10, 0.16, D + 0.10), m["steel_dark"])
    b.box((0.0, FASCIA_H - 0.25, 0.0), (W - 0.20, 0.18, D - 0.20), m["roof_dark"], solid=True)
    # Vertical steel rib battens along front steel-blue fascia (4 cm proud, skipping sign_panel zone)
    for rx in (-6.4, -5.6, -4.8, -4.0, 4.0, 4.8, 5.6, 6.4):
        b.box((rx, 5.02, D / 2.0 + 0.02), (0.06, 1.72, 0.04), m["steel_blue_dk"])
    # Prominent blank campus hall `sign_panel` centered strictly inside front steel-blue fascia
    b.box((0.0, 5.04, D / 2.0 + 0.05), (6.50, 0.96, 0.06), m["steel_dark"])
    b.box((0.0, 5.04, D / 2.0 + 0.09), (6.24, 0.78, 0.04), m["sign_panel"])
    # Twin cylindrical galvanized rooftop welding-fume exhaust stacks (y = 5.75..7.40 m)
    for sx in (-5.0, -3.2):
        b.seen.disc(bl((sx, 6.55, -2.50)), 0.34, 1.65, m["galv_stack"], axis="z", sides=10)
        b.seen.disc(bl((sx, 7.42, -2.50)), 0.44, 0.08, m["steel_dark"], axis="z", sides=10)

    # --- 3. Diesel Bay Framing, Student Canopy, Bench & Rear Welding-Gas Cage ---
    # West drive-in diesel bay steel jambs, stowed grey overhead door & twin yellow crash bollards
    for dx in (-2.15, 2.15):
        b.box((-3.40 + dx, 1.96, D / 2.0 + 0.02), (0.12, 3.84, 0.16), m["steel_dark"])
    b.box((-3.40, 3.90, D / 2.0 + 0.02), (4.42, 0.14, 0.16), m["steel_dark"])
    b.box((-3.40, 4.18, 2.40), (4.10, 0.09, 3.40), m["alum_frame"])  # stowed overhead door
    for bx in (-5.70, -1.10):
        b.box((bx, 0.54, D / 2.0 + 0.36), (0.20, 1.04, 0.20), m["crane_yellow"], solid=True)

    # East student lobby anodized aluminium doorway + cantilevered steel canopy (X: +0.6..+6.8, Z: +5.0..+6.6)
    for dx in (-0.94, 0.94):
        b.box((3.20 + dx, 1.22, D / 2.0 + 0.02), (0.09, 2.38, 0.14), m["alum_frame"])
    b.box((3.20, 2.42, D / 2.0 + 0.02), (1.98, 0.10, 0.14), m["alum_frame"])
    b.box((3.70, 3.05, D / 2.0 + 0.80), (6.20, 0.22, 1.60), m["steel_dark"], solid=True)
    # Tie-rod steel struts suspending the cantilevered student canopy from brick wall
    for tx in (1.20, 6.20):
        b.beam((tx, 3.88, D / 2.0 + 0.02), (tx, 3.12, D / 2.0 + 1.42), 0.05, 0.05, m["steel_dark"])
    # Grounded concrete-and-steel campus bench & trade-schedule `sign_panel` under student canopy
    b.box((5.45, 0.46, D / 2.0 + 0.56), (1.66, 0.08, 0.46), m["concrete_aprn"], solid=True)
    for lx in (4.82, 6.08):
        b.box((lx, 0.23, D / 2.0 + 0.56), (0.14, 0.42, 0.42), m["steel_dark"], solid=True)
    b.box((1.86, 1.68, D / 2.0 + 0.06), (0.64, 0.74, 0.06), m["steel_dark"])
    b.box((1.86, 1.68, D / 2.0 + 0.10), (0.54, 0.62, 0.04), m["sign_panel"])

    # Rear (-Z) exterior welding-gas cylinder cage (x = +1.40, z = -5.75) with green argon & red acetylene tanks
    b.box((1.40, 1.05, -D / 2.0 - 0.75), (1.80, 0.06, 1.30), m["steel_dark"])   # cage roof frame
    for cx in (0.55, 2.25):
        for cz in (-5.12, -6.38):
            b.box((cx, 0.54, cz), (0.06, 1.08, 0.06), m["steel_dark"], solid=True)
    for gx, gmat in ((0.90, m["argon_green"]), (1.22, m["argon_green"]),
                     (1.58, m["acet_red"]), (1.90, m["acet_red"])):
        b.seen.disc(bl((gx, 0.68, -5.75)), 0.11, 1.28, gmat, axis="z", sides=8)

    # --- 4. Walkable High-Bay Interior: Bridge Crane, Welding Booths, CNC Mills & Lockers ---
    # Yellow 5-tonne overhead steel bridge crane girders (y = 4.65 m) & electric hoist trolley
    for cz in (-1.20, 0.10):
        b.box((-2.40, 4.68, cz), (8.20, 0.34, 0.20), m["crane_yellow"])
    b.box((-2.80, 4.42, -0.55), (0.88, 0.42, 1.15), m["steel_dark"])  # hoist trolley
    b.box((-2.80, 3.85, -0.55), (0.20, 0.76, 0.20), m["crane_yellow"])  # hook block (well above headroom!)
    # Yellow floor bay guide lines inside west diesel bay
    for gx in (-4.80, -2.00):
        b.box((gx, FLOOR_Y + 0.018, 0.60), (0.14, 0.032, 7.60), m["crane_yellow"])

    # Two open-fronted steel welding booths in NW corner (x = -6.00, z = -3.8..-1.2)
    for wz in (-4.40, -2.60, -0.80):
        b.box((-5.80, FLOOR_Y + 1.15, wz), (1.65, 2.30, 0.10), m["steel_dark"], solid=True)
    for wz in (-3.50, -1.70):
        # Grounded heavy steel welding table inside each booth + amber-red header strip
        b.box((-6.05, FLOOR_Y + 0.84, wz), (0.95, 0.07, 1.10), m["steel_dark"], solid=True)
        for lx in (-0.38, 0.38):
            for lz in (-0.44, 0.44):
                b.box((-6.05 + lx, FLOOR_Y + 0.41, wz + lz), (0.06, 0.82, 0.06), m["steel_dark"])
        b.box((-5.00, FLOOR_Y + 2.08, wz), (0.06, 0.44, 1.65), m["curtain_red"])

    # Two blue CNC Mill / Lathe Enclosures in east lab bay (x = +2.60 and +5.20, z = -2.35)
    for cx in (2.50, 5.10):
        b.box((cx, FLOOR_Y + 1.05, -2.35), (1.65, 2.10, 1.45), m["cnc_blue"], solid=True)
        b.box((cx, FLOOR_Y + 1.25, -1.60), (1.10, 0.84, 0.06), m["glass_dark"])       # machine door glass
        b.box((cx + 0.94, FLOOR_Y + 1.32, -1.78), (0.34, 0.42, 0.16), m["steel_dark"])  # CNC console
        b.box((cx + 0.94, FLOOR_Y + 1.34, -1.69), (0.26, 0.24, 0.04), m["screen_cyan"])
        b.seen.disc(bl((cx, FLOOR_Y + 2.22, -2.35)), 0.08, 0.22, m["beacon_green"], axis="z", sides=8)

    # Row of blue steel student tool lockers along east wall (x = +6.36, z = +1.0..+4.2) & instructor podium
    b.box((6.36, FLOOR_Y + 0.96, 2.50), (0.56, 1.92, 3.20), m["cnc_blue"], solid=True)
    b.box((1.10, FLOOR_Y + 0.56, 2.20), (0.76, 1.12, 0.56), m["steel_dark"], solid=True)
    # Four high-bay shop LED fixtures
    for lx in (-3.40, 3.40):
        for lz in (-2.20, 2.20):
            b.box((lx, FASCIA_H - 0.42, lz), (1.40, 0.08, 0.50), m["lamp_glow"])

    notes = (
        "Oxgate Technical College Welding, CNC & Diesel Trade Hall (`oxgate_tech_shop`, 14.0 x 10.0 m, "
        "+Z National Road campus drive; docs/towns/oxgate.md item 33): 1974 golden-buff brick lower "
        "walls, ribbed steel-blue upper cladding with wide blank campus `sign_panel`, dark-steel "
        "parapet coping (6.10 m), and twin rooftop welding-fume exhaust stacks. Step-free open "
        "4.20 x 3.80 m west drive-in diesel bay (stowed door & yellow bollards), open 1.80 x 2.35 m "
        "east glazed student lobby entrance under cantilevered canopy with bench & schedule `sign_panel`, "
        "and flush 1.40 x 2.25 m rear door beside an exterior argon/acetylene cylinder cage. Walkable "
        "high-bay interior holds a yellow 5-tonne overhead bridge crane, two welding booths, two blue "
        "CNC enclosures with green beacons, student lockers, and instructor podium."
    )
    record = oc.export("oxgate_tech_shop", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    return record


if __name__ == "__main__":
    rec = build()
    print("BUILT oxgate_tech_shop:", rec["size_m"], "tris:", rec.get("triangles"))
