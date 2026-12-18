"""Standing List Round 5: Tolvermill Main-Street Barber Shop & Boot Repair (`mill_barber`).

Design sheet: staging/gemini/design_mill_barber.md
Compact 7.5 x 6.5 m 1923 red-brick Main Street barber parlor & work-boot repair shop (+Z front,
-Z rear service lane):
  * Warm red-brick walls with limestone sill/coping trim, stepped front parapet pediment (4.65 m),
    prominent dark-green-framed blank fascia `sign_panel`, striped cantilevered storefront awning,
    and classic red-white-blue cylindrical barber pole on chrome brackets beside the front door.
  * Completely step-free flush entry (y = 0.04 m tile floor) through open 1.25 x 2.25 m front
    Main Street door (+Z) and 1.10 x 2.15 m rear lane door (-Z).
  * Walkable interior: west oak wet-bar counter with twin framed mirrors, shampoo basin & two
    grounded red-vinyl chrome hydraulic barber chairs; front-east waiting bench (with backrest
    stanchions) & magazine rack; NE cast-iron cobbler boot-repair bench & waiting boot shelf;
    and east-wall 2030 tap-to-queue shift ticket display.

Run with:  python3 art/build.py mill_barber
Writes mods/base/models/mill_barber.glb and art/data/mill_barber.json.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "brick_red": "#964d3e",
    "brick_dark": "#753b2f",
    "limestone": "#cfc7b6",
    "roof_tar": "#3d4147",
    "green_shop": "#2a4c3d",
    "awning_red": "#a8322c",
    "awning_cream": "#ebe4d2",
    "tile_floor": "#d4cfc2",
    "plaster_in": "#e8e3d5",
    "oak_dark": "#5e412a",
    "oak_mid": "#7d5b3b",
    "vinyl_red": "#a82d2a",
    "chrome": "#b5bdc4",
    "iron_dark": "#2c3136",
    "glass_dark": "#314652",
    "mirror_glass": "#8aa8b5",
    "pole_blue": "#275285",
    "screen_amber": "#e8a838",
    "boot_brown": "#6b4226",
    "lamp_glow": "#f6e8ae",
    "sign_panel": "#f0ece0",
}


def build():
    oc.reset()
    shiny = ("chrome", "glass_dark", "mirror_glass", "vinyl_red", "screen_amber", "lamp_glow")
    m = {k: oc.mat(k, v, rough=0.30 if k in shiny else 0.88) for k, v in COLOURS.items()}
    b = Build("mill_barber")
    b.first = m["brick_red"]

    W, D = 7.50, 6.50       # X: -3.75..+3.75, Z: -3.25..+3.25
    T = 0.28
    FLOOR_Y = 0.04
    CEIL_Y = 3.40
    PARAPET_Y = 4.20

    # --- 1. Footing Skirt, Flush Tile Floor, Rear Landing, Ceiling & Flat Roof Deck ---
    b.box((0.0, -0.225, 0.0), (W + 0.16, 0.45, D + 0.16), m["limestone"], solid=True)
    b.box((1.80, 0.018, -D / 2.0 - 0.48), (1.80, 0.036, 0.96), m["limestone"], solid=True)
    b.box((0.0, FLOOR_Y / 2.0, 0.0), (W - 0.10, FLOOR_Y, D - 0.10), m["tile_floor"], solid=True)
    b.box((0.0, CEIL_Y + 0.06, 0.0), (W - 0.22, 0.12, D - 0.22), m["plaster_in"], solid=True)
    b.box((0.0, CEIL_Y + 0.24, 0.0), (W - 0.24, 0.24, D - 0.24), m["roof_tar"], solid=True)

    # --- 2. Red-Brick Outer Walls, Stepped Front Pediment & Limestone Coping ---
    # South front wall (+Z, z = +3.11): door (-1.65, 1.25 x 2.25) + wide east shop window (+1.35, 3.20 x 1.75)
    b.wall("x", D / 2.0 - T / 2.0, -W / 2.0, W / 2.0, PARAPET_Y, m["brick_red"],
           gaps=[(-1.65, 1.25, FLOOR_Y, FLOOR_Y + 2.25),
                 (1.35, 3.20, 0.72, 2.47)],
           thick=T, bottom=FLOOR_Y, solid=True)
    # Stepped front brick center pediment (x = -2.40..+2.40, y = 4.20..4.65 m)
    b.box((0.0, 4.425, D / 2.0 - T / 2.0), (4.80, 0.45, T), m["brick_red"], solid=True)
    # North rear wall (-Z, z = -3.11): rear lane door (+1.80, 1.10 x 2.15) + rear cobbler window (-1.30, 1.50 x 1.25)
    b.wall("x", -D / 2.0 + T / 2.0, -W / 2.0, W / 2.0, PARAPET_Y - 0.20, m["brick_red"],
           gaps=[(1.80, 1.10, FLOOR_Y, FLOOR_Y + 2.15),
                 (-1.30, 1.50, 1.05, 2.30)],
           thick=T, bottom=FLOOR_Y, solid=True)
    # West (-X) and East (+X) side walls (clean brick)
    for side in (-1, 1):
        b.wall("z", side * (W / 2.0 - T / 2.0), -D / 2.0 + T, D / 2.0 - T, PARAPET_Y - 0.20,
               m["brick_red"], thick=T, bottom=FLOOR_Y, solid=True)

    # Limestone plinth band (broken cleanly at both doorways) & parapet coping
    b.box((-3.02, 0.34, D / 2.0 + 0.02), (1.46, 0.64, 0.04), m["limestone"])
    b.box((1.38, 0.34, D / 2.0 + 0.02), (4.76, 0.64, 0.04), m["limestone"])
    b.box((0.0, 4.70, D / 2.0 - T / 2.0 + 0.03), (4.96, 0.12, T + 0.12), m["limestone"])
    for sx in (-3.08, 3.08):
        b.box((sx, 4.25, D / 2.0 - T / 2.0 + 0.03), (1.42, 0.10, T + 0.12), m["limestone"])
    b.box((0.0, PARAPET_Y - 0.15, -D / 2.0 + T / 2.0), (W + 0.12, 0.10, T + 0.10), m["limestone"])
    for side in (-1, 1):
        b.box((side * (W / 2.0 - T / 2.0), PARAPET_Y - 0.15, 0.0), (T + 0.10, 0.10, D - 2 * T), m["limestone"])

    # --- 3. Glazing, Doors, Striped Cantilevered Awning, Barber Pole & Fascia `sign_panel` ---
    # Front plate-glass display window (+1.35)
    b.box((1.35, 0.68, D / 2.0 + 0.04), (3.38, 0.10, 0.16), m["limestone"], solid=True)
    b.box((1.35, 2.51, D / 2.0 + 0.03), (3.38, 0.10, 0.12), m["green_shop"])
    b.box((1.35, 1.595, D / 2.0 - T / 2.0), (3.16, 1.71, 0.06), m["glass_dark"], solid=True)
    b.box((1.35, 1.595, D / 2.0 - T / 2.0 + 0.04), (0.05, 1.71, 0.05), m["green_shop"])
    # Front green door surround & swung-in glazed door (-1.65)
    for dx in (-0.66, 0.66):
        b.box((-1.65 + dx, 1.15, D / 2.0 + 0.03), (0.08, 2.26, 0.10), m["green_shop"])
    b.box((-1.65, 2.32, D / 2.0 + 0.03), (1.42, 0.10, 0.12), m["green_shop"])
    b.box((-2.21, FLOOR_Y + 1.10, D / 2.0 - 0.76), (0.06, 2.18, 1.00), m["green_shop"])
    # Rear door & window
    b.box((-1.30, 1.675, -D / 2.0 + T / 2.0), (1.46, 1.21, 0.06), m["glass_dark"], solid=True)
    b.box((-1.30, 1.01, -D / 2.0 - 0.03), (1.66, 0.08, 0.14), m["limestone"])
    b.box((1.80, 2.23, -D / 2.0 - 0.02), (1.26, 0.10, 0.10), m["green_shop"])
    b.box((2.28, FLOOR_Y + 1.06, -D / 2.0 + 0.72), (0.06, 2.08, 0.94), m["green_shop"])

    # Striped cantilevered storefront awning over front door & window (X: -2.45..+3.10, Z: +3.25..+4.45)
    n_stripes = 9
    sw = 5.55 / n_stripes
    for i in range(n_stripes):
        sx0 = -2.45 + i * sw
        sx1 = sx0 + sw
        smat = m["awning_red"] if i % 2 == 0 else m["awning_cream"]
        s_out = [(sx0, D / 2.0 + 1.20), (sx1, D / 2.0 + 1.20), (sx1, D / 2.0), (sx0, D / 2.0)]
        b.slab(s_out, 2.58, 3.04, smat, solid=True,
               bottom_y=[2.62, 2.62, 2.94, 2.94],
               top_y=[2.70, 2.70, 3.02, 3.02])

    # Classic red-white-blue cylindrical barber pole on chrome wall brackets (east front pier x = +3.36, z = +3.44)
    px, pz = 3.36, D / 2.0 + 0.19
    for by in (1.24, 2.16):
        b.box((px, by, D / 2.0 + 0.10), (0.14, 0.07, 0.22), m["chrome"])
        b.seen.disc(bl((px, by, pz)), 0.11, 0.08, m["chrome"], axis="z", sides=10)
    pole_bands = (m["awning_red"], m["awning_cream"], m["pole_blue"],
                  m["awning_cream"], m["awning_red"], m["awning_cream"])
    for idx, pmat in enumerate(pole_bands):
        b.seen.disc(bl((px, 1.35 + idx * 0.14, pz)), 0.085, 0.14, pmat, axis="z", sides=10)

    # Prominent blank fascia `sign_panel` framed in dark green cleanly on front parapet (y = 3.68 m)
    b.box((0.0, 3.68, D / 2.0 + 0.05), (5.48, 0.70, 0.06), m["green_shop"])
    b.box((0.0, 3.68, D / 2.0 + 0.09), (5.20, 0.54, 0.04), m["sign_panel"])

    # --- 4. Walkable Interior: Twin Barber Stations & Chairs, Waiting Bench, Cobbler Bench, Queue Screen ---
    # 4a. West Oak Wet-Bar Counter, Twin Mirrors & Two Grounded Red-Vinyl Chrome Barber Chairs
    b.box((-3.15, FLOOR_Y + 0.44, 0.45), (0.64, 0.88, 3.40), m["oak_dark"], solid=True)
    b.box((-3.15, FLOOR_Y + 0.90, 0.45), (0.70, 0.06, 3.48), m["limestone"])
    b.box((-3.15, FLOOR_Y + 0.94, 0.45), (0.44, 0.05, 0.46), m["chrome"])  # shampoo basin
    for cz in (-0.35, 1.35):
        # Wall mirror framed in oak above wet-bar counter
        b.box((-3.41, 1.68, cz), (0.06, 1.12, 0.92), m["oak_dark"])
        b.box((-3.37, 1.68, cz), (0.04, 0.98, 0.78), m["mirror_glass"])
        # Hydraulic chrome-and-red-vinyl barber chair grounded cleanly at x = -1.95
        b.seen.disc(bl((-1.95, FLOOR_Y + 0.05, cz)), 0.30, 0.08, m["chrome"], axis="z", sides=10)
        b.seen.disc(bl((-1.95, FLOOR_Y + 0.28, cz)), 0.08, 0.42, m["chrome"], axis="z", sides=8)
        b.box((-1.95, FLOOR_Y + 0.52, cz), (0.56, 0.12, 0.58), m["vinyl_red"], solid=True)
        b.box((-1.68, FLOOR_Y + 0.86, cz), (0.12, 0.60, 0.56), m["vinyl_red"], solid=True)
        b.box((-2.28, FLOOR_Y + 0.22, cz), (0.18, 0.05, 0.42), m["chrome"])  # footrest
        b.beam((-2.22, FLOOR_Y + 0.22, cz), (-2.04, FLOOR_Y + 0.48, cz), 0.045, 0.045, m["chrome"])

    # 4b. Front-East Waiting Bench (with backrest stanchions) & Magazine Rack
    b.box((1.35, FLOOR_Y + 0.44, 2.45), (1.76, 0.07, 0.44), m["oak_mid"], solid=True)
    b.box((1.35, FLOOR_Y + 0.74, 2.64), (1.76, 0.28, 0.06), m["oak_mid"])
    for lx in (0.62, 2.08):
        b.box((lx, FLOOR_Y + 0.21, 2.45), (0.07, 0.42, 0.40), m["iron_dark"], solid=True)
        b.box((lx, FLOOR_Y + 0.62, 2.65), (0.05, 0.44, 0.05), m["iron_dark"])
    b.box((2.75, FLOOR_Y + 0.38, 2.42), (0.52, 0.76, 0.38), m["oak_dark"], solid=True)  # magazine stand

    # 4c. North-East Work-Boot Cobbler Bench, Cast-Iron Stitcher & Boot Rack (x = -0.10, z = -2.48)
    b.box((-0.10, FLOOR_Y + 0.44, -2.48), (2.20, 0.88, 0.68), m["oak_dark"], solid=True)
    b.box((-0.10, FLOOR_Y + 0.90, -2.48), (2.28, 0.06, 0.74), m["oak_mid"])
    b.box((-0.65, FLOOR_Y + 1.16, -2.48), (0.54, 0.46, 0.34), m["iron_dark"])  # boot patcher machine
    b.box((0.45, FLOOR_Y + 1.06, -2.48), (0.26, 0.26, 0.16), m["iron_dark"])   # cobbler shoe last
    # Waiting work-boot shelf against west-north corner (-2.65, -2.58)
    b.box((-2.65, FLOOR_Y + 0.84, -2.58), (1.16, 1.68, 0.44), m["oak_dark"], solid=True)
    for sy in (0.48, 0.98, 1.44):
        for bx in (-2.95, -2.35):
            b.box((bx, FLOOR_Y + sy, -2.50), (0.28, 0.20, 0.30), m["boot_brown"])

    # 4d. East Wall 2030 Tap-to-Queue Shift Ticket Display (x = +3.42, z = +0.55)
    b.box((3.42, 1.56, 0.55), (0.08, 0.62, 0.46), m["iron_dark"], solid=True)
    b.box((3.36, 1.60, 0.55), (0.04, 0.38, 0.36), m["screen_amber"])

    # Two warm interior ceiling globes seated flush against ceiling underside
    for lz in (-1.10, 1.20):
        b.box((0.0, CEIL_Y - 0.04, lz), (1.30, 0.08, 0.22), m["lamp_glow"])

    notes = (
        "Tolvermill Main-Street Barber Shop & Boot Repair (`mill_barber`, 7.5 x 6.5 m, +Z Main Street): "
        "1923 red-brick storefront with stepped center pediment (4.65 m), limestone coping, dark-green-"
        "framed blank fascia `sign_panel`, striped cantilevered canvas awning, classic red-white-blue "
        "cylindrical barber pole on chrome brackets, step-free 1.25 x 2.25 m front door & 1.10 x 2.15 m "
        "rear lane door, walkable interior with twin mirror wet-bar stations & grounded red-vinyl chrome "
        "barber chairs, waiting bench & magazine rack, north cobbler work-boot repair bench & boot shelf, "
        "and east-wall 2030 tap-to-queue shift ticket display. `solid-colonly` covers walls, roof & fixtures."
    )
    return b.done(notes)


if __name__ == "__main__":
    build()
