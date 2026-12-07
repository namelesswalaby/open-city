"""A small open motorboat: a hull with a pointed bow, a centre console with a windscreen, a
bench at the back and an outboard on the transom.

Run with:  python art/build.py motorboat
Writes mods/base/models/motorboat.glb, art/data/motorboat.json (the numbers) and the pictures
art/data/motorboat_front.png and _back.png.

An original, plain runabout of the usual size: 5.2 m long, 2.0 m across, the gunwale 0.9 m
above the bottom of the hull, the floor inside 0.35 m up. The hull narrows to a point at the bow
in four steps and its bottom rises there. The model's zero is the middle of the hull's bottom
(the game's boat floats it with "draft" of it under the water: mods/base/vehicles/motorboat.json).

Parts:
  hull        the body, floor, sides, foredeck, transom, console and bench. Origin at the zero.
  windscreen  the console's glass ("glass" role), so a hard knock can take it.
  outboard    the engine, its leg and propeller. Origin at the clamp on the transom, where it
              pivots: lose it (a hard knock from behind) and the boat has no push.

Roles: "paint" (the hull's sides: the game tints it), "deck" (floor and foredeck), "trim" (the
gunwale's rubbing strake), "seat", "metal", "engine", "glass".
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc

HALF = 1.0                   # half the beam
STERN = 2.6                  # Blender +Y is the back (the model faces -Y)
FLOOR = 0.35
GUNWALE = 0.9
SIDE = 0.07                  # the sides' thickness


def build():
    oc.reset()
    paint = oc.mat("paint", "#e9ecef", rough=0.5)
    deck = oc.mat("deck", "#c9b48a", rough=0.85)
    trim = oc.mat("trim", "#2b4a6f", rough=0.6)
    seat = oc.mat("seat", "#ece6d6", rough=0.7)
    metal = oc.mat("metal", "#9da3a8", rough=0.35)
    engine = oc.mat("engine", "#1f2124", rough=0.45)
    glass = oc.mat("glass", "#8fb4c8", rough=0.1)

    hull = oc.Part("hull", (0, 0, 0))
    # Stations from the stern forward: (y, bottom, half-width). The bow's bottom rises and narrows.
    stations = [(STERN, 0.0, HALF), (0.6, 0.0, HALF), (-0.8, 0.04, 0.92), (-1.6, 0.12, 0.72), (-2.2, 0.26, 0.42), (-2.6, 0.45, 0.06)]
    for (ya, za, ha), (yb, zb, hb) in zip(stations, stations[1:]):
        # the solid hull up to the floor, white sides, the floor's top the deck colour
        hull.loft((ya, za, FLOOR, ha), (yb, zb, FLOOR, hb), paint, faces={"top": deck})
        # the sides up to the gunwale, each a thin skin on the outside of the hull's line
        for s in (1, -1):
            hull.beam((s * (ha - SIDE / 2), ya, (FLOOR + GUNWALE) / 2), (s * (hb - SIDE / 2), yb, (FLOOR + GUNWALE) / 2), SIDE, GUNWALE - FLOOR, paint)
            hull.beam((s * ha, ya, GUNWALE - 0.04), (s * hb, yb, GUNWALE - 0.04), 0.06, 0.08, trim)      # the rubbing strake
    # The foredeck: the bow closed over from 1.4 m back.
    for (ya, za, ha), (yb, zb, hb) in zip(stations[3:], stations[4:]):
        hull.loft((ya, GUNWALE - 0.08, GUNWALE, ha), (yb, GUNWALE - 0.08, GUNWALE, hb), deck)
    hull.loft((-1.2, GUNWALE - 0.08, GUNWALE, 0.84), (-1.6, GUNWALE - 0.08, GUNWALE, 0.72), deck)
    hull.box((0, -1.2, (FLOOR + GUNWALE) / 2), (1.68, 0.05, GUNWALE - FLOOR), paint)            # its back wall
    # The transom, across the stern.
    hull.box((0, STERN - 0.04, (FLOOR + GUNWALE) / 2), (2 * HALF, 0.08, GUNWALE - FLOOR), paint)
    # The console, a little aft of the middle, on the right side as a runabout's often is: the
    # driver stands or sits behind it (the game seats them at x -0.38: +X is the boat's left).
    hull.box((-0.38, 0.05, FLOOR + 0.42), (0.62, 0.5, 0.84), paint, faces={"top": engine})
    hull.box((-0.38, -0.05, FLOOR + 0.86), (0.5, 0.18, 0.06), engine)                          # the dash
    # The bench across the back, and the seat behind the console.
    hull.box((0, 2.05, FLOOR + 0.22), (1.86, 0.55, 0.44), seat)
    hull.box((-0.38, 0.75, FLOOR + 0.25), (0.55, 0.45, 0.5), seat)
    hull.box((0.38, 0.75, FLOOR + 0.25), (0.55, 0.45, 0.5), seat)

    screen = oc.Part("windscreen", (-0.38, -0.2, FLOOR + 0.9))
    screen.prism((-0.38, -0.18, FLOOR + 0.88, 0.6, 0.03), (-0.38, -0.05, FLOOR + 1.2, 0.56, 0.03), glass)

    # The outboard, clamped to the transom: a cowl above, a leg down past the hull's bottom, and
    # the propeller's hub behind it.
    clamp = (0, STERN + 0.06, GUNWALE - 0.05)
    motor = oc.Part("outboard", clamp)
    motor.box((0, STERN + 0.3, GUNWALE + 0.12), (0.42, 0.5, 0.5), engine)                       # the cowl
    motor.box((0, STERN + 0.18, GUNWALE - 0.15), (0.2, 0.2, 0.12), metal)                        # the clamp bracket
    motor.beam((0, STERN + 0.28, GUNWALE - 0.15), (0, STERN + 0.28, -0.1), 0.12, 0.16, engine)  # the leg
    motor.box((0, STERN + 0.3, -0.16), (0.14, 0.42, 0.14), engine)                              # the gearcase
    motor.box((0, STERN + 0.55, -0.16), (0.36, 0.03, 0.36), metal)                              # the propeller

    parts = [hull, screen, motor]
    record = oc.export("motorboat", parts, notes=(
        "Motorboat: 5.2 x 2.0 m, gunwale 0.9 m over the hull's bottom, floor 0.35 m up. Zero at the middle of the bottom. "
        "Parts: hull, windscreen (glass), outboard (origin at its clamp on the transom)."))
    oc.preview("motorboat", record["size_m"], shots=(("front", 35, 18), ("back", 215, 18)), middle=(0, 0, 0.45))


build()
