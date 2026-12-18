"""Standing List Round 4: Tolvermill Mill-Street Hardware & Paint (`mill_hardware`).

Design sheet: staging/gemini/design_mill_hardware.md
9.5 x 8.5 m single-storey timber false-front village hardware & paint store (+Z Main Street,
-Z rear lumber pickup yard):
  * Faded-ochre clapboard walls with forest-green trim & stepped Midwest false-front parapet
    (5.35 m crest) framing a wide blank `sign_panel`, concealing a low-pitched corrugated-steel
    gable roof behind, with a 1.80 m covered front boardwalk porch under a sloped galvanized
    tin awning on four timber posts.
  * Completely step-free flush entry (y = 0.04 m worn timber-plank floor) through open
    1.45 x 2.30 m front forest-green door (+Z) flanked by broad display windows and wide open
    1.60 x 2.25 m rear lumber pickup doorway (-Z).
  * Walkable interior: west paint-mixing counter with mechanical paint shaker, brass key cutter
    & stacked colourful paint-can shelves; east timber hardware gondolas with toolboxes & nail
    bins; north-east lumber cantilever rack stocked with cedar clapboard & pine bundles.
  * Exterior porch props: stacked pallet of mortar bags on west porch, grounded red steel
    wheelbarrow & oak broom barrel on east porch (keeping >= 2.20 m clear straight into front door).

Run with:  python3 art/build.py mill_hardware
Writes mods/base/models/mill_hardware.glb and art/data/mill_hardware.json.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "clapboard": "#dfd6bf",
    "green_trim": "#2f5642",
    "tin_galv": "#9ca3a9",
    "tin_dark": "#6d747a",
    "plank_floor": "#8a6943",
    "porch_wood": "#9b7a54",
    "timber_dark": "#63482e",
    "concrete": "#aba69e",
    "glass_dark": "#314652",
    "steel_dark": "#40464d",
    "brass": "#c29b3e",
    "red_tool": "#be362c",
    "paint_blue": "#396387",
    "paint_yel": "#dfb128",
    "paint_grn": "#3b704f",
    "paint_terra": "#b85838",
    "bag_tan": "#c2ae8c",
    "lumber_pine": "#d4b37e",
    "plaster_in": "#e4decb",
    "lamp_glow": "#f6e5a8",
    "sign_panel": "#f0ece0",
}


def build():
    oc.reset()
    shiny = ("tin_galv", "glass_dark", "brass", "red_tool", "lamp_glow")
    m = {k: oc.mat(k, v, rough=0.38 if k in shiny else 0.88) for k, v in COLOURS.items()}
    b = Build("mill_hardware")
    b.first = m["clapboard"]

    W, D = 9.50, 8.50       # X: -4.75..+4.75, Z: -4.25..+4.25
    T = 0.26
    FLOOR_Y = 0.04
    EAVE_Y = 3.55
    RIDGE_Y = 4.75
    PORCH_D = 1.80          # Z: +4.25..+6.05

    # --- 1. Footing Skirt, Boardwalk Porch Deck & Worn Timber Shop Floor ---
    b.box((0.0, -0.225, 0.0), (W + 0.16, 0.45, D + 0.16), m["concrete"], solid=True)
    b.box((0.0, 0.02, D / 2.0 + PORCH_D / 2.0), (W + 0.12, 0.04, PORCH_D), m["porch_wood"], solid=True)
    b.box((-1.60, 0.016, -D / 2.0 - 0.65), (3.00, 0.04, 1.30), m["concrete"], solid=True)
    b.box((0.0, FLOOR_Y / 2.0, 0.0), (W - 0.08, FLOOR_Y, D - 0.08), m["plank_floor"], solid=True)

    # --- 2. Outer Clapboard Walls & Stepped Midwest False-Front Parapet ---
    b.wall("x", D / 2.0 - T / 2.0, -W / 2.0, W / 2.0, 4.95, m["clapboard"],
           gaps=[(0.0, 1.45, FLOOR_Y, FLOOR_Y + 2.30),
                 (-2.85, 2.30, 0.85, 2.55),
                 (2.85, 2.30, 0.85, 2.55)],
           thick=T, bottom=FLOOR_Y, solid=True)
    b.box((0.0, 5.15, D / 2.0 - T / 2.0), (6.80, 0.40, T), m["clapboard"], solid=True)
    b.box((0.0, 5.38, D / 2.0 - T / 2.0 + 0.04), (7.00, 0.10, T + 0.12), m["green_trim"])
    for side in (-1, 1):
        b.box((side * 4.10, 4.98, D / 2.0 - T / 2.0 + 0.04), (1.42, 0.10, T + 0.12), m["green_trim"])
    b.box((0.0, 4.28, D / 2.0 + 0.05), (6.64, 0.98, 0.06), m["green_trim"])
    b.box((0.0, 4.28, D / 2.0 + 0.09), (6.36, 0.78, 0.04), m["sign_panel"])

    b.wall("x", -D / 2.0 + T / 2.0, -W / 2.0, W / 2.0, EAVE_Y, m["clapboard"],
           gaps=[(-1.60, 1.60, FLOOR_Y, FLOOR_Y + 2.25)], thick=T, bottom=FLOOR_Y, solid=True)
    for side in (-1, 1):
        wx = side * (W / 2.0 - T / 2.0)
        b.wall("z", wx, -D / 2.0 + T, D / 2.0 - T, EAVE_Y, m["clapboard"],
               gaps=[(-1.80, 1.40, 1.85, 2.85), (1.80, 1.40, 1.85, 2.85)],
               thick=T, bottom=FLOOR_Y, solid=True)
        for wz in (-1.80, 1.80):
            b.box((wx, 2.35, wz), (0.06, 0.96, 1.36), m["glass_dark"], solid=True)
    for sx in (-1, 1):
        for sz in (-1, 1):
            top_h = 4.95 if sz > 0 else EAVE_Y
            b.box((sx * (W / 2.0 + 0.01), top_h / 2.0, sz * (D / 2.0 + 0.01)),
                  (0.14, top_h, 0.14), m["green_trim"])

    for wx in (-2.85, 2.85):
        b.box((wx, 1.70, D / 2.0 - T / 2.0), (2.26, 1.66, 0.06), m["glass_dark"], solid=True)
        b.box((wx, 0.82, D / 2.0 + 0.02), (2.48, 0.10, 0.14), m["green_trim"])
        b.box((wx, 2.60, D / 2.0 + 0.02), (2.48, 0.10, 0.14), m["green_trim"])
        b.box((wx, 1.70, D / 2.0 - T / 2.0 + 0.04), (0.05, 1.66, 0.05), m["green_trim"])
    for dx in (-0.76, 0.76):
        b.box((dx, 1.18, D / 2.0 + 0.02), (0.09, 2.30, 0.12), m["green_trim"])
    b.box((0.0, 2.36, D / 2.0 + 0.02), (1.62, 0.10, 0.12), m["green_trim"])
    b.box((-0.66, FLOOR_Y + 1.12, D / 2.0 - 0.78), (0.06, 2.20, 1.16), m["green_trim"])
    b.box((-0.86, FLOOR_Y + 1.10, -D / 2.0 + 0.78), (0.06, 2.16, 1.18), m["green_trim"])

    # --- 3. Sloped Corrugated Galvanized Front Porch Awning & Gable Roof Behind ---
    p_outline = [(-W / 2.0 - 0.10, D / 2.0 + PORCH_D + 0.10),
                 (W / 2.0 + 0.10, D / 2.0 + PORCH_D + 0.10),
                 (W / 2.0 + 0.10, D / 2.0),
                 (-W / 2.0 - 0.10, D / 2.0)]
    b.slab(p_outline, 2.70, 3.28, m["tin_galv"], solid=True,
           bottom_y=[2.72, 2.72, 3.16, 3.16],
           top_y=[2.82, 2.82, 3.26, 3.26])
    b.box((0.0, 2.66, D / 2.0 + PORCH_D - 0.10), (W + 0.08, 0.16, 0.14), m["green_trim"], solid=True)
    for px in (-4.55, -1.45, 1.45, 4.55):
        b.box((px, 1.35, D / 2.0 + PORCH_D - 0.10), (0.14, 2.62, 0.14), m["green_trim"], solid=True)

    b.box((0.0, EAVE_Y - 0.06, 0.0), (W - 0.16, 0.12, D - 0.16), m["plaster_in"], solid=True)
    b.gable((0.0, EAVE_Y, -0.15), (W + 0.36, D - 0.10), RIDGE_Y - EAVE_Y, m["tin_dark"], ridge="z",
            ends=m["clapboard"], solid=True)

    # --- 4. Exterior Porch Props: Mortar Bag Pallet, Red Wheelbarrow & Broom Barrel ---
    b.box((-3.15, 0.10, 5.05), (1.30, 0.12, 1.00), m["timber_dark"], solid=True)
    for by in (0.24, 0.40, 0.56):
        b.box((-3.45, by, 5.05), (0.58, 0.14, 0.84), m["bag_tan"], solid=True)
        b.box((-2.85, by, 5.05), (0.58, 0.14, 0.84), m["bag_tan"], solid=True)
    WX, WZ = 3.10, 5.10
    b.seen.prism((WX, -WZ, 0.36, 0.62, 0.44), (WX, -WZ, 0.68, 0.96, 0.68), m["red_tool"])
    b.seen.disc(bl((WX + 0.56, 0.22, WZ)), 0.18, 0.10, m["steel_dark"], axis="y", sides=8)
    for side in (-0.22, 0.22):
        b.beam((WX - 0.66, 0.44, WZ + side), (WX + 0.56, 0.22, WZ + side * 0.4),
               0.05, 0.05, m["timber_dark"])
        b.box((WX - 0.22, 0.21, WZ + side), (0.05, 0.36, 0.05), m["steel_dark"])
    b.hit((WX, 0.36, WZ), (1.20, 0.68, 0.72))
    b.seen.disc(bl((1.78, 0.44, 4.66)), 0.26, 0.80, m["timber_dark"], axis="z", sides=10)
    b.beam((1.72, 0.50, 4.66), (1.66, 1.58, 4.62), 0.04, 0.04, m["lumber_pine"])
    b.beam((1.84, 0.50, 4.66), (1.92, 1.54, 4.70), 0.04, 0.04, m["lumber_pine"])

    # --- 5. Walkable Interior: Paint Counter, Shaker, Hardware Aisles & Lumber Rack ---
    b.box((-3.40, FLOOR_Y + 0.46, 0.50), (0.86, 0.92, 4.20), m["timber_dark"], solid=True)
    b.box((-3.40, FLOOR_Y + 0.94, 0.50), (0.94, 0.06, 4.28), m["porch_wood"])
    b.box((-3.38, FLOOR_Y + 1.22, 1.45), (0.52, 0.52, 0.54), m["steel_dark"], solid=True)
    b.seen.disc(bl((-3.38, FLOOR_Y + 1.24, 1.45)), 0.12, 0.24, m["paint_yel"], axis="z", sides=8)
    b.box((-3.36, FLOOR_Y + 1.09, -0.35), (0.36, 0.24, 0.44), m["brass"])
    b.box((-4.34, FLOOR_Y + 1.05, 0.40), (0.46, 2.10, 4.60), m["timber_dark"], solid=True)
    p_mats = [m["paint_blue"], m["paint_yel"], m["paint_grn"], m["paint_terra"]]
    for s_idx, sy in enumerate((0.46, 0.92, 1.38, 1.84)):
        b.box((-4.22, FLOOR_Y + sy, 0.40), (0.28, 0.26, 4.20), p_mats[s_idx % 4])

    b.box((2.40, FLOOR_Y + 0.72, 0.55), (0.82, 1.44, 3.80), m["timber_dark"], solid=True)
    b.box((2.40, FLOOR_Y + 1.54, 1.40), (0.48, 0.24, 0.62), m["red_tool"])
    b.box((4.46, FLOOR_Y + 1.35, 0.55), (0.06, 1.60, 4.20), m["bag_tan"])

    b.box((2.65, FLOOR_Y + 0.90, -3.55), (3.20, 1.80, 0.76), m["steel_dark"], solid=True)
    for ly in (0.44, 1.04, 1.62):
        b.box((2.65, FLOOR_Y + ly, -3.50), (3.10, 0.26, 0.64), m["lumber_pine"])
    for lz in (-1.40, 1.50):
        b.box((0.0, EAVE_Y - 0.34, lz), (0.05, 0.46, 0.05), m["steel_dark"])
        b.seen.disc(bl((0.0, EAVE_Y - 0.58, lz)), 0.22, 0.08, m["lamp_glow"], axis="z", sides=8)

    notes = (
        "Tolvermill Mill-Street Hardware & Paint (`mill_hardware`, 9.5 x 8.5 m + 1.8 m covered "
        "front boardwalk porch, +Z Main Street): faded-ochre clapboard false-front hardware store "
        "(5.35 m stepped parapet crest framing wide blank `sign_panel`), forest-green trim, sloped "
        "corrugated galvanized porch awning on 4 timber posts, step-free 1.45 x 2.30 m front door "
        "& 1.60 x 2.25 m rear lumber pickup door. Porch carries stacked mortar-bag pallet, grounded "
        "red steel wheelbarrow & broom barrel; walkable interior holds west paint-mixing counter "
        "with mechanical shaker, brass key cutter & stocked paint-can shelves, east hardware "
        "gondola & pegboard wall, and NE clapboard/pine lumber rack."
    )
    return b.done(notes)


if __name__ == "__main__":
    build()
