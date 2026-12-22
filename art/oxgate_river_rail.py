"""Oxgate river walk guard rail: 6.00 m repeating limestone coping kerb and steel riverfront rail.

Measured in game axes (length along X = -3.00 .. +3.00 m, +Z walk side, -Z water side, +Y up):
  * Zero (0, 0, 0) on the river walk pavement top at the middle; repeats every 6.00 m (five bays
    per 30.00 m river-lamp interval).
  * Low coursed limestone seawall coping kerb (y = -0.35 .. +0.20 m, sunk 0.35 m below grade) with
    an off-centre rainwater drainage scupper at x = +1.45 m.
  * Painted municipal steel guardrail to y = 1.08 m: four main stanchions placed at quarter-bay
    offsets (x = -2.25, -0.75, +0.75, +2.25 m) so adjacent 6.00 m lengths keep a uniform 1.50 m
    post rhythm without doubled end posts, stout vertical pickets, three horizontal rails, and an
    off-centre bolted sleeve splice collar at x = -1.35 m.
  * Solid collider (solid-colonly) spans the full 6.00 m x 1.08 m barrier.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "limestone": "#c7bea9",
    "limestone_dark": "#9b927f",
    "iron_green": "#2d3b36",
    "iron_dark": "#212826",
    "splice_steel": "#56615d",
}

LENGTH = 6.00
HX = LENGTH / 2.0


def build():
    oc.reset()
    m = {
        role: oc.mat(role, col, rough=0.46 if "iron" in role or "steel" in role else 0.88)
        for role, col in COLOURS.items()
    }
    b = Build("oxgate_river_rail")
    b.first = m["limestone"]

    # --- 1. Limestone Seawall Coping Kerb (y = -0.35 .. +0.20 m, off-centre scupper at +1.45 m) ---
    b.box((0.0, -0.175, 0.0), (LENGTH, 0.35, 0.36), m["limestone_dark"])
    # Upper kerb split around a 0.26 m drainage scupper channel centered at x = +1.45 m (between posts +0.75 and +2.25)
    b.box((-0.84, 0.10, 0.0), (4.32, 0.20, 0.34), m["limestone"])
    b.box((2.29, 0.10, 0.0), (1.42, 0.20, 0.34), m["limestone"])
    b.box((1.45, 0.04, 0.0), (0.26, 0.08, 0.36), m["limestone_dark"])
    # Subtle stone joint grooves at x = -1.50 and +0.20 m (uneven stone block lengths)
    for jx in (-1.50, 0.20):
        b.box((jx, 0.10, 0.0), (0.03, 0.205, 0.35), m["limestone_dark"])

    # --- 2. Main Stanchions at Quarter-Bay Offsets (-2.25, -0.75, +0.75, +2.25 -> 1.50 m rhythm) ---
    POST_XS = (-2.25, -0.75, 0.75, 2.25)
    for px in POST_XS:
        b.box((px, 0.22, 0.0), (0.16, 0.04, 0.16), m["iron_dark"])       # bolted base flange
        b.box((px, 0.64, 0.0), (0.085, 0.84, 0.085), m["iron_green"])    # upright post
        b.box((px, 1.07, 0.0), (0.11, 0.05, 0.11), m["iron_dark"])       # cap collar

    # --- 3. Continuous Horizontal Rails (Top y = 1.05 m, Mid y = 0.65 m, Lower y = 0.34 m) ---
    b.box((0.0, 1.05, 0.0), (LENGTH, 0.065, 0.095), m["iron_green"])
    b.box((0.0, 0.65, 0.0), (LENGTH, 0.048, 0.055), m["iron_green"])
    b.box((0.0, 0.34, 0.0), (LENGTH, 0.048, 0.055), m["iron_dark"])

    # Off-centre bolted expansion splice sleeves at x = -1.38 m (human ironwork detail)
    b.box((-1.38, 1.05, 0.0), (0.18, 0.082, 0.112), m["splice_steel"])
    b.box((-1.38, 0.65, 0.0), (0.16, 0.064, 0.072), m["splice_steel"])

    # --- 4. Stout Vertical Picket Balusters Between Lower and Top Rails (0.34 .. 1.03 m) ---
    picket_xs = (
        -2.75, -2.50,
        -1.95, -1.65, -1.35, -1.05,
        -0.45, -0.15, 0.15, 0.45,
        1.05, 1.35, 1.65, 1.95,
        2.50, 2.75,
    )
    for vx in picket_xs:
        if abs(vx - (-1.38)) < 0.08:
            continue
        b.box((vx, 0.685, 0.0), (0.042, 0.68, 0.042), m["iron_dark"])

    # --- 5. Full-Length Invisible Solid Collider ---
    b.hit((0.0, 0.54, 0.0), (LENGTH, 1.08, 0.34))

    notes = (
        "Riverside walk guard rail (6.00 m repeating run along X, 1.08 m high above walk grade "
        "y = 0.00 m, +Z walk side, -Z river side). Coursed limestone seawall coping kerb sunk "
        "0.35 m below grade with off-centre drainage scupper, four quarter-offset painted steel "
        "stanchions keeping a uniform 1.50 m post spacing end-to-end, three horizontal rails, "
        "stout vertical pickets, and off-centre bolted splice collar. Solid shape: solid-colonly."
    )
    record = oc.export("oxgate_river_rail", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview(
        "oxgate_river_rail",
        (6.4, 1.5, 1.8),
        shots=(("front", 30, 16), ("back", 210, 16)),
        middle=bl((0.0, 0.42, 0.0)),
    )


if __name__ == "__main__":
    build()
