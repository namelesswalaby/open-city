"""Carnival on the Mall's Far Lot (Item 570): Three Game Booths Under Striped Awning (12 x 3 m).

`kit_carnival_booths`: row of three travelling carnival game booths (12.0 x 3.0 m, +Z to midway)
under one red-and-cream striped canvas awning on folding steel frames and timber blocking:
  * West booth (x = -6..-2): Ring Toss — stepped wooden bottle rack packed with green/amber soda
    bottles and plastic rings stacked on the front counter.
  * Centre booth (x = -2..+2): Duck Pond — turquoise water trough with 10 bright yellow floating
    ducks and leaning fishing poles.
  * East booth (x = +2..+6): Balloon-Dart Wall — navy pegboard back wall covered in 24 colourful
    inflated balloons with dart cups on the counter.
Prizes (chunky plush bears & toys on hanging cords >= 4 cm) dangle from the upper booth frames,
with a blank `sign_panel` header board over each of the three booths.
Collider (`solid-colonly`): the three front counters.

Run with:  python3 art/build.py kit_carnival_booths
Writes mods/base/models/kit_carnival_booths.glb and art/data/kit_carnival_booths.json.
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
    "awning_red": "#c4342c",
    "awning_cream": "#f0e8d6",
    "booth_navy": "#293f59",
    "booth_wood": "#87613d",
    "counter_top": "#dfd6c2",
    "steel_frame": "#454c54",
    "timber_block": "#6b4f34",
    "bottle_green": "#397a46",
    "bottle_amber": "#b36c24",
    "pond_water": "#339eb5",
    "duck_yellow": "#f2cb30",
    "duck_bill": "#df6822",
    "balloon_red": "#d83b36",
    "balloon_blue": "#3383c4",
    "balloon_gold": "#ecc238",
    "balloon_pink": "#d45d8e",
    "balloon_green": "#459e50",
    "plush_brown": "#8c5c38",
    "plush_pink": "#d67b9e",
    "plush_teal": "#3aa196",
    "bulb_warm": "#fff1b8",
    "sign_panel": "#f2eee2",
}


def add_plush_prize(b, px, py_top, pz, mat_body, mat_snout, mat_cord):
    """Chunky hanging carnival plush bear suspended cleanly from the upper frame (>= 4 cm thick)."""
    # Hanging cord from frame beam down to prize head
    b.box((px, py_top - 0.14, pz), (0.04, 0.28, 0.04), mat_cord)
    # Head + two ears
    hy = py_top - 0.36
    b.box((px, hy, pz), (0.22, 0.20, 0.20), mat_body)
    b.box((px - 0.09, hy + 0.11, pz), (0.07, 0.07, 0.06), mat_body)
    b.box((px + 0.09, hy + 0.11, pz), (0.07, 0.07, 0.06), mat_body)
    b.box((px, hy - 0.02, pz + 0.11), (0.09, 0.08, 0.05), mat_snout)
    # Torso & stubby limbs
    b.box((px, hy - 0.24, pz), (0.26, 0.28, 0.20), mat_body)
    b.box((px - 0.16, hy - 0.20, pz), (0.08, 0.16, 0.09), mat_body)
    b.box((px + 0.16, hy - 0.20, pz), (0.08, 0.16, 0.09), mat_body)
    b.box((px - 0.08, hy - 0.44, pz), (0.09, 0.14, 0.10), mat_body)
    b.box((px + 0.08, hy - 0.44, pz), (0.09, 0.14, 0.10), mat_body)


def build():
    oc.reset()
    shiny = ("bottle_green", "bottle_amber", "pond_water", "bulb_warm")
    m = {k: oc.mat(k, v, rough=0.28 if k in shiny else 0.88) for k, v in COLOURS.items()}
    b = Build("kit_carnival_booths")
    b.first = m["booth_navy"]

    # --- 1. Folding Steel Frame, Back Canvas Curtain & Blocking (12.0 x 3.0 m, x=-6..+6, z=-1.5..+1.5) ---
    bay_xs = (-5.92, -2.00, 2.00, 5.92)
    for bx in bay_xs:
        for bz, h in ((-1.42, 2.72), (1.42, 3.06)):
            # Timber levelling block under folding post foot
            b.box((bx, 0.06, bz), (0.28, 0.12, 0.28), m["timber_block"])
            b.box((bx, 0.12 + h / 2.0, bz), (0.08, h, 0.08), m["steel_frame"])
        # Side roof rafter bar tucked cleanly beneath the striped canvas awning
        b.beam((bx, 2.68, -1.42), (bx, 3.04, 1.42), 0.07, 0.07, m["steel_frame"])
    # Front & rear horizontal header rails
    b.box((0.0, 2.66, 1.42), (11.96, 0.08, 0.08), m["steel_frame"])
    b.box((0.0, 2.78, -1.42), (11.96, 0.08, 0.08), m["steel_frame"])
    # Back backdrop wall & two outer side skirts enclosing the 3 booths
    b.box((0.0, 1.40, -1.44), (11.96, 2.76, 0.08), m["booth_navy"])
    for sx in (-5.96, 5.96):
        b.box((sx, 1.40, 0.0), (0.08, 2.76, 2.90), m["booth_navy"])
    # Interior divider half-walls separating the 3 booths cleanly
    for dx in (-2.00, 2.00):
        b.box((dx, 1.25, -0.25), (0.08, 2.46, 2.40), m["booth_wood"])

    # --- 2. Three Front Carnival Counters (Collider: the counters!) ---
    # Continuous 12.0 m front counter skirt (y = 0.04..0.96, z = +0.70..+1.45) with striped apron
    b.box((0.0, 0.50, 1.08), (11.92, 0.92, 0.72), m["awning_red"])
    b.box((0.0, 0.99, 1.10), (12.00, 0.08, 0.84), m["counter_top"])
    # Vertical cream carnival panel stripes across front of counter (+Z)
    for k in range(12):
        cx = -5.50 + k * 1.00
        if k % 2 == 0:
            b.box((cx, 0.50, 1.45), (0.44, 0.86, 0.04), m["awning_cream"])
    # Collider strictly on the three counters!
    b.hit((0.0, 0.52, 1.10), (12.00, 1.04, 0.86))

    # --- 3. Striped Canvas Awning Roof & Three Blank `sign_panel` Header Boards ---
    # 12 alternating red & cream roof panels sloping from front (z=+1.68, y=3.24) to back (z=-1.64, y=2.76)
    n_stripes = 12
    sw = 12.48 / n_stripes
    for k in range(n_stripes):
        sx = -6.24 + (k + 0.5) * sw
        smat = m["awning_red"] if k % 2 == 0 else m["awning_cream"]
        # Sloped roof strip beam from back eave to front eave
        b.beam((sx, 2.76, -1.64), (sx, 3.24, 1.68), sw + 0.01, 0.09, smat)
        # Front scalloped awning valance flap hanging down over the header
        b.box((sx, 3.06, 1.68), (sw + 0.01, 0.30, 0.05), smat)

    # Three distinct blank `sign_panel` header boards mounted proud on front fascia (unobstructed!)
    for bx in (-4.00, 0.00, 4.00):
        b.box((bx, 2.88, 1.72), (3.44, 0.62, 0.09), m["booth_navy"])
        b.box((bx, 2.88, 1.78), (3.16, 0.48, 0.04), m["sign_panel"])
        for lx in (-1.40, -0.70, 0.0, 0.70, 1.40):
            b.box((bx + lx, 3.22, 1.78), (0.09, 0.09, 0.08), m["bulb_warm"])

    # --- 4. West Booth (-6..-2): RING TOSS (Bottles on Stepped Deck + Plastic Rings) ---
    # Stepped inclined wooden bottle stand inside booth
    b.box((-4.00, 0.48, -0.35), (3.10, 0.96, 1.25), m["booth_wood"])
    b.box((-4.00, 1.04, -0.62), (2.90, 0.22, 0.65), m["booth_wood"])
    # 18 upright glass soda/milk bottles in two neat rows
    for row, (by, bz) in enumerate(((0.98, 0.02), (1.16, -0.56))):
        for k in range(9):
            bx = -5.20 + k * 0.30
            bmat = m["bottle_green"] if (row + k) % 2 == 0 else m["bottle_amber"]
            b.seen.disc(bl((bx, by + 0.11, bz)), 0.052, 0.22, bmat, axis="z", sides=6)
            b.seen.disc(bl((bx, by + 0.26, bz)), 0.032, 0.10, bmat, axis="z", sides=6)
    # Stacks of colourful plastic tossing rings on the front counter
    ring_mats = (m["balloon_red"], m["balloon_gold"], m["balloon_blue"])
    for k, rx in enumerate((-5.10, -4.00, -2.90)):
        for r_i in range(3):
            b.seen.disc(bl((rx, 1.05 + r_i * 0.045, 1.15)), 0.11, 0.04, ring_mats[(k + r_i) % 3], axis="z", sides=8)

    # --- 5. Centre Booth (-2..+2): DUCK POND (Turquoise Water Trough + Yellow Ducks + Poles) ---
    # Raised pond tub sitting inside the centre booth behind the counter
    b.box((0.0, 0.56, -0.05), (3.20, 1.12, 1.40), m["awning_cream"])
    b.box((0.0, 1.06, -0.05), (2.92, 0.14, 1.14), m["pond_water"])
    # 9 bright yellow floating rubber ducks bobbing in the pond
    duck_coords = [
        (-1.10, 0.22), (-0.55, -0.25), (0.05, 0.28), (0.65, -0.18), (1.15, 0.16),
        (-0.85, -0.35), (-0.18, -0.05), (0.42, 0.32), (0.92, -0.32),
    ]
    for dx, dz in duck_coords:
        b.box((dx, 1.16, dz), (0.16, 0.11, 0.12), m["duck_yellow"])
        b.box((dx + 0.06, 1.25, dz), (0.09, 0.09, 0.09), m["duck_yellow"])
        b.box((dx + 0.12, 1.24, dz), (0.05, 0.04, 0.05), m["duck_bill"])
    # Three angled bamboo fishing poles resting across the front counter
    for k, px in enumerate((-1.25, 0.20, 1.35)):
        b.beam((px, 1.04, 1.36), (px + 0.45, 1.48, 0.55), 0.036, 0.036, m["booth_wood"])

    # --- 6. East Booth (+2..+6): BALLOON-DART WALL (Pegboard + 24 Colourful Balloons + Dart Trays) ---
    # Bright painted wooden dart backboard mounted in front of rear curtain
    b.box((4.00, 1.66, -1.28), (3.40, 1.65, 0.10), m["awning_cream"])
    b.box((4.00, 1.66, -1.23), (3.18, 1.46, 0.06), m["booth_navy"])
    # 6 x 4 grid of 24 plump colourful inflated balloons pinned across the wall
    bal_mats = (m["balloon_red"], m["balloon_gold"], m["balloon_blue"], m["balloon_pink"], m["balloon_green"])
    for row in range(4):
        for col in range(6):
            bx = 2.75 + col * 0.50
            by = 1.18 + row * 0.32
            bmat = bal_mats[(row * 2 + col) % len(bal_mats)]
            b.seen.disc(bl((bx, by, -1.12)), 0.12, 0.16, bmat, axis="y", sides=8)
    # Three dart cups lined up on the east counter
    for dx in (2.95, 4.00, 5.05):
        b.seen.disc(bl((dx, 1.10, 1.14)), 0.08, 0.14, m["balloon_red"], axis="z", sides=8)

    # --- 7. Hanging Plush Prizes Suspended Cleanly from Upper Frame Rail ---
    prize_specs = [
        (-5.25, m["plush_brown"]), (-2.75, m["plush_pink"]),
        (-1.25, m["plush_teal"]), (1.25, m["plush_brown"]),
        (2.75, m["plush_pink"]), (5.25, m["plush_teal"]),
    ]
    for px, pmat in prize_specs:
        add_plush_prize(b, px, 2.64, 1.24, pmat, m["awning_cream"], m["steel_frame"])

    notes = (
        "Travelling carnival game booths (`kit_carnival_booths`, 12.0 x 3.0 m, +Z to midway): "
        "three booths under one red-and-cream striped canvas awning on folding steel frames and "
        "timber blocking — Ring Toss (18 soda bottles + plastic rings), Duck Pond (turquoise trough "
        "+ 9 yellow ducks + fishing poles), and Balloon-Dart Wall (24 inflated balloons on pegboard "
        "+ dart cups) — with 6 hanging plush bear prizes and a blank `sign_panel` over each booth. "
        "`solid-colonly` covers the front counters."
    )
    record = oc.export("kit_carnival_booths", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("kit_carnival_booths", record["size_m"])
    return record


if __name__ == "__main__":
    build()
