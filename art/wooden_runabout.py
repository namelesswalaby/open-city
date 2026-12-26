"""A classic varnished runabout: a long mahogany foredeck, a cockpit with two benches, a raked
windscreen in a bright frame and an engine box ahead of the stern bench.

Run with:  python art/build.py wooden_runabout
Writes mods/base/models/wooden_runabout.glb, art/data/wooden_runabout.json (the numbers) and the pictures.

An original boat of the usual kind: 5.8 m long, 2.1 m across, the gunwale 0.86 m over the hull's
bottom, the floor 0.28 m up. The model's zero is the middle of the hull's bottom
(mods/base/vehicles/wooden_runabout.json floats it).

Parts: hull (all but the glass, origin at the zero), windscreen ("glass").
Roles: "paint" (the varnished sides: the game tints them), "deck" (the darker covering boards),
"plank" (the pale seams), "trim" (bright metal), "seat", "engine", "glass".
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc

HALF, STERN, FLOOR = 1.05, 2.9, 0.28        # Blender +Y is the back (the model faces -Y)
SIDE = 0.06


def build():
    oc.reset()
    paint = oc.mat("paint", "#7a3417", rough=0.35)
    deck = oc.mat("deck", "#5a2411", rough=0.3)
    plank = oc.mat("plank", "#d9b98a", rough=0.5)
    trim = oc.mat("trim", "#c9cdd0", rough=0.25)
    seat = oc.mat("seat", "#efe6d2", rough=0.7)
    engine = oc.mat("engine", "#26241f", rough=0.5)
    glass = oc.mat("glass", "#8fb4c8", rough=0.1)
    hull = oc.Part("hull", (0, 0, 0))
    # (y, bottom, half-width, gunwale) from the stern forward: the sheer rises and the keel lifts to the bow
    st = [(STERN, 0.02, 0.94, 0.80), (1.2, 0.0, HALF, 0.82), (-0.6, 0.02, 1.02, 0.86), (-1.7, 0.10, 0.80, 0.92), (-2.4, 0.24, 0.48, 0.97), (-STERN, 0.46, 0.05, 1.0)]
    for (ya, za, ha, ga), (yb, zb, hb, gb) in zip(st, st[1:]):
        hull.loft((ya, za, max(FLOOR, za + 0.05), ha), (yb, zb, max(FLOOR, zb + 0.05), hb), paint, faces={"top": deck})
        for s in (1, -1):
            hull.beam((s * (ha - SIDE / 2), ya, (FLOOR + ga) / 2), (s * (hb - SIDE / 2), yb, (FLOOR + gb) / 2), SIDE, ga - FLOOR, paint, end_height=gb - FLOOR)
            hull.beam((s * ha, ya, ga - 0.02), (s * hb, yb, gb - 0.02), 0.07, 0.05, trim)
    # the foredeck, from ahead of the front bench to the stem, with pale seams and a bright king plank
    decks = [(-0.75, 1.0, 0.865), (-1.7, 0.78, 0.925), (-2.4, 0.46, 0.975), (-STERN + 0.03, 0.05, 1.0)]
    for (ya, ha, ga), (yb, hb, gb) in zip(decks, decks[1:]):
        hull.loft((ya, ga - 0.05, ga, ha), (yb, gb - 0.05, gb, hb), deck)
        for k in (-0.66, -0.33, 0.33, 0.66):
            hull.beam((k * ha, ya, ga + 0.003), (k * hb, yb, gb + 0.003), 0.02, 0.012, plank)
        hull.beam((0, ya, ga + 0.004), (0, yb, gb + 0.004), 0.07, 0.014, plank)
    hull.box((0, -0.75, (FLOOR + 0.86) / 2), (1.96, 0.05, 0.86 - FLOOR), paint)                 # the dash
    hull.box((-0.42, -0.70, 0.72), (0.5, 0.04, 0.16), engine)
    hull.beam((-0.42, -0.70, 0.74), (-0.42, -0.52, 0.80), 0.04, 0.04, trim)                     # the column and wheel
    hull.prism((-0.42, -0.50, 0.66, 0.36, 0.03), (-0.42, -0.46, 1.0, 0.36, 0.03), engine)
    # two benches, the engine box between the second one and the stern deck
    for y in (-0.05, 1.05):
        hull.box((0, y, FLOOR + 0.17), (1.86, 0.5, 0.34), seat)
        hull.box((0, y + 0.29, FLOOR + 0.42), (1.86, 0.1, 0.5), seat)
    hull.loft((1.5, FLOOR, 0.83, 0.98), (STERN - 0.04, FLOOR, 0.81, 0.90), paint, faces={"top": deck})
    for k in (-0.6, -0.2, 0.2, 0.6):
        hull.beam((k, 1.5, 0.833), (k * 0.94, STERN - 0.05, 0.813), 0.02, 0.012, plank)
    hull.box((0, STERN - 0.02, 0.42), (1.86, 0.06, 0.8), paint)                                 # the transom
    hull.beam((0, -2.62, 1.0), (0, -2.62, 1.14), 0.05, 0.05, trim)                              # the bow light, a cleat, the ring at the stem
    hull.box((0, -2.2, 0.985), (0.08, 0.24, 0.04), trim)
    hull.beam((0, STERN - 0.1, 0.82), (0, STERN - 0.1, 1.45), 0.03, 0.03, trim)                 # the stern staff
    hull.box((0, STERN + 0.02, 0.08), (0.05, 0.22, 0.3), trim)                                  # the rudder
    screen = oc.Part("windscreen", (0, -0.85, 0.87))
    screen.prism((0, -0.95, 0.88, 1.62, 0.02), (0, -0.74, 1.22, 1.5, 0.02), glass)
    screen.beam((-0.76, -0.74, 1.23), (0.76, -0.74, 1.23), 0.03, 0.03, trim)
    for s in (1, -1):
        screen.beam((s * 0.81, -0.95, 0.88), (s * 0.75, -0.74, 1.23), 0.03, 0.03, trim)
    record = oc.export("wooden_runabout", [hull, screen], notes="Wooden runabout: 5.8 x 2.1 m, gunwale 0.86 m over the hull's bottom, floor 0.28 m up. Zero at the middle of the bottom.")
    oc.preview("wooden_runabout", record["size_m"], shots=(("front", 35, 18), ("back", 215, 18)), middle=(0, 0, 0.5))


build()
