"""Oxgate Glass & Bottling Works (Detail Drawing 3, `tools/plan_oxgate_flats.py` label `cullet`):
Cullet Yard (`kit_cullet_yard` — ONE SEEN PART, NO COLLIDER).

Fits cleanly inside the `33.0 x 96.0 m` cullet yard lot (`x = -7690..-7657`, `z = 8542..8638`)
at `28.0 x 44.0 m`: three heavy poured-concrete U-shaped bunker bays filled with heaped broken
glass sorted by color — emerald green, warm amber, and pale clear/ice-blue — plus a sloped
concrete front-loader push-ramp and steel cullet feed hopper at the North end.
Strict rule: ONE seen part ONLY, NO `-colonly` collider part! Nothing thinner than 0.03 m.

Run with:  python3 art/build.py kit_cullet_yard
Writes mods/base/models/kit_cullet_yard.glb and art/data/kit_cullet_yard.json.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "concrete": "#9a968d",
    "concrete_dark": "#78746c",
    "cullet_green": "#2e7a48",
    "cullet_green_hi": "#48a164",
    "cullet_amber": "#a86622",
    "cullet_amber_hi": "#cc8432",
    "cullet_clear": "#b8ced6",
    "cullet_clear_hi": "#dcebf0",
    "steel": "#485058",
    "steel_dark": "#2d3238",
    "yellow": "#d4a428",
}


def build():
    oc.reset()
    shiny = ("cullet_green", "cullet_green_hi", "cullet_amber", "cullet_amber_hi", "cullet_clear", "cullet_clear_hi")
    m = {role: oc.mat(role, c, rough=0.25 if role in shiny else 0.92) for role, c in COLOURS.items()}
    b = Build("kit_cullet_yard", solid_name=None)
    b.first = m["concrete"]

    # Base concrete pad (26.0 x 42.0 m, 0.14 m thick)
    b.box((0.0, 0.07, 0.0), (26.0, 0.14, 42.0), m["concrete_dark"])

    # --- 1. Three Concrete Bunker Bays Facing +Z on North Half (ALL 3 Bays Open onto Wide 18 m Apron!) ---
    # Back retaining wall at z = -19.0, 4 divider walls at x = -12.0, -4.0, +4.0, +12.0 (3 bays of 8.0 x 11.0 m)
    BAY_Z0, BAY_Z1 = -19.0, -8.0
    BAY_CZ = (BAY_Z0 + BAY_Z1) / 2.0
    WALL_H = 3.20
    b.box((0.0, WALL_H / 2.0, BAY_Z0), (24.6, WALL_H, 0.55), m["concrete"])
    for wx in (-12.0, -4.0, 4.0, 12.0):
        b.box((wx, WALL_H / 2.0, BAY_CZ), (0.55, WALL_H, 11.2), m["concrete"])
        b.box((wx, 1.10, BAY_Z1 + 0.12), (0.62, 2.20, 0.24), m["yellow"])

    # Heaped broken cullet glass mounds inside each of the 3 bays
    bay_heaps = [
        (-8.0, m["cullet_green"], m["cullet_green_hi"], 3.45),
        (0.0, m["cullet_amber"], m["cullet_amber_hi"], 3.15),
        (8.0, m["cullet_clear"], m["cullet_clear_hi"], 3.30),
    ]
    for cx, mat_lo, mat_hi, peak_h in bay_heaps:
        b.seen.lathe((cx, -(BAY_CZ - 1.2)), [(0.14, 3.65), (1.35, 2.65), (2.55, 1.35), (peak_h, 0.25)], 7, mat_lo)
        b.seen.lathe((cx + 0.65, -(BAY_CZ + 2.3)), [(0.14, 2.45), (0.95, 1.55), (1.75, 0.25)], 6, mat_hi)
        b.seen.lathe((cx - 1.15, -(BAY_CZ + 1.8)), [(0.14, 1.85), (0.75, 1.10), (1.35, 0.20)], 5, mat_hi)

    # --- 2. Front-Loader Concrete Push-Ramp & Crusher Hopper on Far South Edge (z = +11..+19, ALL 3 Bays Clear!) ---
    # Push-ramp runs East-to-West along far South edge: rises from x = +11.5 (y = 0.16) up to x = +2.5 (y = 2.60)
    rx0, rx1 = 2.5, 11.5
    rz0, rz1 = 12.0, 18.0
    b.slab([(rx0, rz0), (rx1, rz0), (rx1, rz1), (rx0, rz1)], 0.0, 2.60, m["concrete"],
           bottom_y=[0.0, 0.0, 0.0, 0.0], top_y=[2.60, 0.16, 0.16, 2.60])
    # Sloped yellow safety wheel curbs seated solidly INTO the ramp slope (zero float above ramp!)
    for cz0, cz1 in ((rz0 + 0.02, rz0 + 0.38), (rz1 - 0.38, rz1 - 0.02)):
        b.slab([(rx0, cz0), (rx1, cz0), (rx1, cz1), (rx0, cz1)], 0.12, 2.86, m["yellow"],
               bottom_y=[2.54, 0.12, 0.12, 2.54], top_y=[2.86, 0.44, 0.44, 2.86])
    # Heavy steel cullet receiving hopper at top of ramp (x = -0.3, z = +15.0) & conveyor running West to edge (x = -11.0)
    b.box((-0.3, 1.50, 15.0), (4.60, 2.80, 5.40), m["steel_dark"])
    b.box((-0.3, 2.95, 15.0), (5.00, 0.32, 5.80), m["steel"])
    b.beam((-0.3, 1.60, 15.0), (-11.0, 3.80, 15.0), 1.05, 0.90, m["steel"])
    b.box((-11.0, 1.90, 15.0), (0.45, 3.80, 1.40), m["steel_dark"])

    notes = (
        "Oxgate Glass & Bottling Works: Cullet Yard (`kit_cullet_yard`, fits inside 33 x 96 m "
        "lot in `tools/plan_oxgate_flats.py` label `cullet`, 26 x 42 m pad, ONE SEEN PART, NO "
        "COLLIDER). Three poured-concrete bunker bays with yellow corner guards heaped with sorted "
        "emerald-green, warm-amber, and pale-clear broken cullet glass, plus a sloped concrete "
        "front-loader push-ramp with safety wheel curbs feeding a steel cullet hopper and conveyor."
    )
    record = oc.export("kit_cullet_yard", [b.seen], notes=notes)
    oc.preview("kit_cullet_yard", record["size_m"], shots=(("front", 32, 24), ("back", 212, 24)), middle=bl((0.0, 1.8, 0.0)))


if __name__ == "__main__":
    build()
