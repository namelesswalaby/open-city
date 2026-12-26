"""The Tolvermill river ferry: a flat-decked passenger launch with a helm forward, four short benches
and a canopy on posts.

Run with:  python art/build.py river_ferry
Writes mods/base/models/river_ferry.glb, art/data/river_ferry.json (the numbers) and the pictures.

An original boat: 11.5 m long, 3.8 m across. The deck is 0.95 m over the hull's bottom and the canopy's
top 3.5 m over it: with 0.42 m of hull in the water, 3.1 m over the water (docs/towns/nw_lore_cast_festival.md).
The model's zero is the middle of the hull's bottom (mods/base/vehicles/river_ferry.json floats it).

Parts: hull (all of it, origin at the zero), windscreen ("glass").
Roles: "paint" (the hull: the game tints it), "cream" (the bulwarks), "deck", "trim", "roof" (the canopy), "seat", "engine", "glass".
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc

HALF, STERN, DECK, RAIL, ROOF = 1.9, 5.75, 0.95, 1.75, 3.5


def build():
    oc.reset()
    paint = oc.mat("paint", "#2f5b4c", rough=0.6)
    cream = oc.mat("cream", "#efe8d4", rough=0.7)
    deck = oc.mat("deck", "#a98a5e", rough=0.85)
    trim = oc.mat("trim", "#6b4a2b", rough=0.6)
    roof = oc.mat("roof", "#c65a35", rough=0.8)
    seat = oc.mat("seat", "#7d5a36", rough=0.7)
    engine = oc.mat("engine", "#26282a", rough=0.5)
    glass = oc.mat("glass", "#8fb4c8", rough=0.1)
    hull = oc.Part("hull", (0, 0, 0))
    st = [(STERN, 0.12, 1.72), (4.4, 0.0, HALF), (-3.2, 0.0, HALF), (-4.6, 0.14, 1.55), (-5.4, 0.36, 0.95), (-STERN, 0.55, 0.6)]
    for (ya, za, ha), (yb, zb, hb) in zip(st, st[1:]):
        hull.loft((ya, za, DECK, ha), (yb, zb, DECK, hb), paint, faces={"top": deck})
        for s in (1, -1):
            hull.beam((s * ha, ya, DECK - 0.08), (s * hb, yb, DECK - 0.08), 0.12, 0.14, trim)          # the rubbing strake
            # low bulwarks, open amidships on both sides (the gangway)
            runs = [((ya, ha), (1.1, HALF)), ((-0.1, HALF), (yb, hb))] if ya == 4.4 else [((ya, ha), (yb, hb))]
            for (y0, h0), (y1, h1) in runs:
                hull.beam((s * (h0 - 0.05), y0, (DECK + 1.5) / 2), (s * (h1 - 0.05), y1, (DECK + 1.5) / 2), 0.06, 1.5 - DECK, cream)
                hull.beam((s * (h0 - 0.05), y0, RAIL), (s * (h1 - 0.05), y1, RAIL), 0.06, 0.06, trim)
    hull.box((0, STERN - 0.04, 1.22), (3.4, 0.06, 0.55), cream)
    hull.box((0, -STERN + 0.03, 1.22), (1.2, 0.06, 0.55), cream)
    hull.beam((-1.66, STERN - 0.04, RAIL), (1.66, STERN - 0.04, RAIL), 0.06, 0.06, trim)
    # the canopy, on eight posts
    for y in (4.7, 1.9, -0.9, -3.4):
        for s in (1, -1):
            hull.beam((s * 1.72, y, DECK), (s * 1.72, y, ROOF - 0.16), 0.09, 0.09, trim)
    hull.box((0, 0.65, ROOF - 0.12), (3.76, 8.9, 0.08), cream)
    hull.loft((5.1, ROOF - 0.08, ROOF, 1.88), (-3.8, ROOF - 0.08, ROOF, 1.88), roof)
    for k in range(7):                                                                                 # a scalloped valance, every other flap
        for s in (1, -1):
            hull.box((s * 1.88, -3.2 + k * 1.28, ROOF - 0.26), (0.03, 0.64, 0.24), roof if k % 2 == 0 else cream)
    # the helm, right forward
    hull.box((-0.75, -3.0, DECK + 0.5), (0.9, 0.5, 1.0), cream, faces={"top": engine})
    hull.prism((-0.75, -2.70, DECK + 0.72, 0.5, 0.04), (-0.75, -2.64, DECK + 1.2, 0.5, 0.04), engine)
    hull.box((-0.75, -2.15, DECK + 0.25), (0.6, 0.45, 0.5), seat)
    # eight short benches along the sides
    for y in (4.6, 3.5, 2.4, -0.75):
        for s in (1, -1):
            hull.box((s * 1.45, y, DECK + 0.40), (0.42, 0.9, 0.08), seat)
            hull.box((s * 1.45, y, DECK + 0.18), (0.08, 0.7, 0.36), trim)
    hull.box((0, 5.15, DECK + 0.3), (1.3, 0.8, 0.6), engine)                                            # the engine box
    for y in (-4.9, 5.4):
        hull.box((0, y, DECK + 0.08), (0.12, 0.4, 0.14), engine)                                       # bitts, fore and aft
    for s in (1, -1):
        for y in (3.2, -2.0):
            hull.lathe((s * (HALF + 0.07), y), [(0.45, 0.02), (0.5, 0.12), (0.85, 0.12), (0.9, 0.02)], 8, engine)       # fenders
    screen = oc.Part("windscreen", (0, -3.42, 2.2))
    screen.box((0, -3.42, 2.4), (3.3, 0.03, 0.9), glass)
    record = oc.export("river_ferry", [hull, screen], notes="River ferry: 11.5 x 3.8 m, deck 0.95 m and canopy 3.5 m over the hull's bottom. Zero at the middle of the bottom.")
    oc.preview("river_ferry", record["size_m"], shots=(("front", 35, 18), ("back", 215, 18)), middle=(0, 0, 1.6))


build()
