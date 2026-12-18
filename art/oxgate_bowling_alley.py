"""Standing List Round 2: Oxgate Mid-Century Bowling Alley (`oxgate_bowling_alley`).

Design sheet: staging/gemini/design_oxgate_bowling_alley.md
14.0 x 16.0 m 1958 Midwest mid-century bowling alley & snack bar (+Z front):
  * Tan stacked-bond brick hall with turquoise porcelain-enamel lobby trim, coral-red accents,
    flat parapet with shallow arched central roof crown (5.75 m), canted Googie front canopy on
    angled V-struts with horizontal fascia `sign_panel`, and tall front-west roadside marquee pylon
    (7.60 m) carrying a large blank `sign_panel` topped by a chunky white-and-red bowling-pin finial.
  * Step-free flush entry (y = 0.04 m terrazzo concourse) through open 1.80 x 2.30 m front double
    doors (+Z) and 1.10 x 2.15 m rear pinsetter service door (-Z).
  * Walkable interior: 4 gleaming maple bowling lanes with dark gutters, 2 twin ball-return hoods
    loaded with colourful bowling balls, 4 mid-century scoring tables & grounded settees, north masking
    wall over 4 clusters of upright white-and-red bowling pins, west shoe-rental counter, and east
    snack bar with 4 coral-vinyl stools.

Run with:  python3 art/build.py oxgate_bowling_alley
Writes mods/base/models/oxgate_bowling_alley.glb and art/data/oxgate_bowling_alley.json.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "brick_tan": "#c9ad85",
    "turquoise": "#348288",
    "coral_red": "#c94438",
    "cream": "#eee8d8",
    "roof_dark": "#43484f",
    "terrazzo": "#cfc9bc",
    "maple_lane": "#c79d63",
    "gutter_dark": "#2b2e33",
    "pin_white": "#f2f0e8",
    "ball_blue": "#275c94",
    "ball_red": "#b52d28",
    "ball_gold": "#e0ae36",
    "ball_black": "#222529",
    "chrome": "#b0b8bf",
    "steel_dark": "#2e3338",
    "glass_warm": "#d8b874",
    "bulb_warm": "#fff1b8",
    "plaster": "#e8e3d6",
    "sign_panel": "#f0ece0",
}

W = 14.00
D = 16.00
HW, HD = W / 2.0, D / 2.0       # x = -7..+7, z = -8..+8
T = 0.32
FLOOR_Y = 0.04
WALL_H = 4.95


def add_bowling_pin(b, px, py, pz, m):
    """Chunky mid-century bowling pin (>= 7.2 cm diameter) with signature red neck band."""
    b.seen.disc(bl((px, py + 0.14, pz)), 0.055, 0.24, m["pin_white"], axis="z", sides=6)
    b.seen.disc(bl((px, py + 0.29, pz)), 0.036, 0.06, m["coral_red"], axis="z", sides=6)
    b.seen.disc(bl((px, py + 0.36, pz)), 0.044, 0.09, m["pin_white"], axis="z", sides=6)


def build():
    oc.reset()
    shiny = ("glass_warm", "chrome", "bulb_warm", "maple_lane", "turquoise")
    m = {k: oc.mat(k, v, rough=0.28 if k in shiny else 0.88) for k, v in COLOURS.items()}
    b = Build("oxgate_bowling_alley")
    b.first = m["brick_tan"]

    # --- 1. Footing Skirt, Step-Free Terrazzo Floor, Entry Apron & Ceiling ---
    b.box((0.0, -0.225, 0.0), (W + 0.16, 0.45, D + 0.16), m["steel_dark"], solid=True)
    b.box((0.0, 0.02, HD + 1.20), (W + 0.16, 0.04, 2.40), m["terrazzo"], solid=True)
    b.box((0.0, FLOOR_Y / 2.0, 0.0), (W - 0.20, FLOOR_Y, D - 0.20), m["terrazzo"], solid=True)
    b.box((0.0, 4.72, 0.0), (W - 0.30, 0.12, D - 0.30), m["plaster"], solid=True)

    # --- 2. Outer Tan-Brick Walls + Turquoise Mid-Century Front Lobby Facade ---
    front_gaps = [
        (-4.70, 2.60, 0.72, 2.55),
        (-1.20, 1.80, 0.00, 2.30),
        (2.40, 3.40, 0.72, 2.55),
        (5.50, 1.40, 0.72, 2.55),
    ]
    b.wall("x", HD - T / 2.0, -HW, HW, WALL_H, m["brick_tan"], gaps=front_gaps, thick=T, bottom=0.0)
    b.box((0.0, 3.00, HD + 0.03), (W + 0.08, 0.68, 0.06), m["turquoise"])
    b.box((0.0, 3.38, HD + 0.03), (W + 0.08, 0.08, 0.08), m["cream"])
    for wx, ww in ((-4.70, 2.60), (2.40, 3.40), (5.50, 1.40)):
        b.box((wx, 0.68, HD + 0.04), (ww + 0.18, 0.08, 0.14), m["cream"])
        b.box((wx, 1.635, HD - T / 2.0), (ww - 0.04, 1.79, 0.05), m["glass_warm"], solid=True)
        b.box((wx, 1.635, HD - T / 2.0 + 0.03), (0.06, 1.79, 0.06), m["chrome"])
    for jx in (-2.14, -0.26):
        b.box((jx, 1.15, HD + 0.04), (0.08, 2.30, 0.12), m["chrome"])
    b.box((-1.20, 2.36, HD + 0.04), (2.06, 0.12, 0.12), m["chrome"])
    for side in (-1, 1):
        b.box((-1.20 + side * 0.86, 1.15, HD - T - 0.42), (0.06, 2.24, 0.80), m["chrome"], solid=True)

    b.wall("x", -HD + T / 2.0, -HW, HW, WALL_H, m["brick_tan"],
           gaps=[(4.80, 1.10, 0.00, 2.15)], thick=T, bottom=0.0)
    b.box((4.80, 2.22, -HD - 0.03), (1.30, 0.10, 0.10), m["steel_dark"])

    b.wall("z", -HW + T / 2.0, -HD + T, HD - T, WALL_H, m["brick_tan"], thick=T, bottom=0.0)
    b.wall("z", HW - T / 2.0, -HD + T, HD - T, WALL_H, m["brick_tan"], thick=T, bottom=0.0)
    for fz in (-4.0, 0.0, 4.0):
        b.box((-HW - 0.12, 2.65, fz), (0.24, 3.80, 0.16), m["coral_red"])
        b.box((HW + 0.12, 2.65, fz), (0.24, 3.80, 0.16), m["coral_red"])

    # --- 3. Parapet Cap & Shallow Bowed Mid-Century Roof Crown (5.75 m) ---
    b.box((0.0, WALL_H + 0.10, 0.0), (W + 0.24, 0.20, D + 0.24), m["cream"], solid=True)
    b.seen.prism((0.0, 0.0, WALL_H + 0.16, W - 0.60, D - 0.60),
                 (0.0, 0.0, 5.75, W - 3.60, D - 0.80), m["roof_dark"])
    b.solid.prism((0.0, 0.0, WALL_H + 0.16, W - 0.60, D - 0.60),
                  (0.0, 0.0, 5.75, W - 3.60, D - 0.80), b.first)

    # --- 4. Canted Googie Entry Canopy, Horizontal Fascia `sign_panel`, & Tall Roadside Marquee Pylon ---
    b.beam((0.80, 3.22, HD), (0.80, 3.66, HD + 2.20), 10.60, 0.20, m["turquoise"])
    b.box((0.80, 3.68, HD + 2.24), (10.64, 0.24, 0.08), m["cream"])
    for sx in (-3.20, 1.00, 5.40):
        b.beam((sx, 0.0, HD + 1.85), (sx - 0.35, 3.56, HD + 2.02), 0.10, 0.10, m["chrome"])
        b.beam((sx, 0.0, HD + 1.85), (sx + 0.35, 3.56, HD + 2.02), 0.10, 0.10, m["chrome"])
        b.hit((sx, 1.75, HD + 1.92), (0.30, 3.50, 0.30))
    b.box((0.80, 3.84, HD + 2.26), (5.72, 0.68, 0.10), m["coral_red"])
    b.box((0.80, 3.84, HD + 2.32), (5.40, 0.52, 0.04), m["sign_panel"])
    for k in range(11):
        b.box((-1.90 + k * 0.54, 4.22, HD + 2.32), (0.10, 0.10, 0.08), m["bulb_warm"])

    mx, mz = -5.40, HD + 1.40
    b.box((mx, 2.95, mz), (0.64, 5.90, 0.42), m["turquoise"], solid=True)
    b.box((mx + 0.36, 2.95, mz), (0.14, 5.90, 0.14), m["coral_red"])
    b.box((mx + 0.45, 5.15, mz + 0.10), (3.12, 1.40, 0.36), m["coral_red"], solid=True)
    b.box((mx + 0.45, 5.15, mz + 0.30), (2.80, 1.12, 0.04), m["sign_panel"])
    b.seen.disc(bl((mx, 6.45, mz)), 0.32, 0.96, m["pin_white"], axis="z", sides=10)
    b.seen.disc(bl((mx, 7.04, mz)), 0.19, 0.24, m["coral_red"], axis="z", sides=10)
    b.seen.disc(bl((mx, 7.38, mz)), 0.24, 0.44, m["pin_white"], axis="z", sides=10)

    b.box((3.20, 0.46, HD + 0.55), (1.80, 0.07, 0.46), m["coral_red"], solid=True)
    for lx in (2.45, 3.95):
        b.box((lx, 0.23, HD + 0.55), (0.08, 0.46, 0.42), m["chrome"], solid=True)

    # --- 5. Walkable Bowling Hall Interior: 4 Maple Lanes, Ball Returns, Pins, Shoe & Snack Counters ---
    b.box((0.0, FLOOR_Y + 0.05, -2.30), (11.60, 0.10, 9.80), m["gutter_dark"], solid=True)
    lane_xs = (-4.20, -1.40, 1.40, 4.20)
    for lx in lane_xs:
        b.box((lx, FLOOR_Y + 0.11, -2.30), (1.85, 0.04, 9.60), m["maple_lane"])
        for dx, dz in ((0.0, -6.10), (-0.24, -6.52), (0.24, -6.52), (0.0, -6.92)):
            add_bowling_pin(b, lx + dx, FLOOR_Y + 0.13, dz, m)

    b.box((0.0, 3.16, -6.20), (12.40, 3.00, 0.22), m["coral_red"], solid=True)
    b.box((0.0, 2.35, -6.07), (11.80, 0.42, 0.05), m["cream"])
    b.box((0.0, 3.05, -6.07), (11.80, 0.18, 0.05), m["turquoise"])

    ball_mats = (m["ball_blue"], m["ball_red"], m["ball_gold"], m["ball_black"])
    for rx in (-2.80, 2.80):
        b.box((rx, FLOOR_Y + 0.42, 1.95), (0.48, 0.68, 1.45), m["turquoise"], solid=True)
        for k in range(4):
            b.seen.disc(bl((rx, FLOOR_Y + 0.84, 1.48 + k * 0.30)), 0.11, 0.20, ball_mats[k], axis="z", sides=8)

    for lx in lane_xs:
        b.box((lx, FLOOR_Y + 0.82, 2.85), (0.72, 0.08, 0.56), m["cream"], solid=True)
        b.box((lx, FLOOR_Y + 0.40, 2.85), (0.10, 0.80, 0.10), m["chrome"], solid=True)
        b.box((lx, FLOOR_Y + 0.44, 3.55), (1.65, 0.08, 0.46), m["turquoise"], solid=True)
        b.box((lx, FLOOR_Y + 0.72, 3.78), (1.65, 0.42, 0.08), m["turquoise"], solid=True)
        for sx in (-0.68, 0.68):
            b.box((lx + sx, FLOOR_Y + 0.21, 3.55), (0.07, 0.42, 0.40), m["chrome"], solid=True)

    b.box((-5.40, FLOOR_Y + 0.48, 5.40), (0.72, 0.96, 3.20), m["turquoise"], solid=True)
    b.box((-5.40, FLOOR_Y + 0.98, 5.40), (0.82, 0.06, 3.28), m["cream"])
    b.box((4.85, FLOOR_Y + 0.48, 5.60), (0.72, 0.96, 3.00), m["coral_red"], solid=True)
    b.box((4.85, FLOOR_Y + 0.98, 5.60), (0.82, 0.06, 3.08), m["chrome"])
    for k in range(4):
        sz = 4.55 + k * 0.70
        b.seen.disc(bl((4.05, FLOOR_Y + 0.70, sz)), 0.17, 0.06, m["coral_red"], axis="z", sides=8)
        b.box((4.05, FLOOR_Y + 0.35, sz), (0.07, 0.70, 0.07), m["chrome"], solid=True)

    for lz in (-3.60, 0.40, 4.80):
        for lx in (-3.60, 3.60):
            b.box((lx, 4.62, lz), (2.80, 0.08, 0.24), m["bulb_warm"])

    notes = (
        "Oxgate Mid-Century Bowling Alley (`oxgate_bowling_alley`, 14.0 x 16.0 m + 2.20 m Googie "
        "front canopy + 7.60 m roadside marquee pylon, +Z front): 1958 tan-brick hall with turquoise "
        "porcelain-enamel trim, coral fins, bowed central roof crown (5.75 m), step-free 1.80 x 2.30 m "
        "front double doors & 1.10 x 2.15 m rear pinsetter door, two blank `sign_panel`s (canopy fascia "
        "& pylon marquee crowned by a bowling-pin finial), walkable 4-lane maple bowling floor with dark "
        "gutters, upright red-neck pins, twin ball returns loaded with bowling balls, scoring tables & "
        "grounded settees, west shoe counter, and east snack bar with 4 stools. `solid-colonly` covers "
        "structure & fixtures."
    )
    return b.done(notes)


if __name__ == "__main__":
    build()
