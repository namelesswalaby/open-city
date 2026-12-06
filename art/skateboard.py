"""A skateboard: a deck with a kicked-up nose and tail, two trucks, four wheels.

Run with:  python art/build.py skateboard
Writes mods/base/models/skateboard.glb, art/data/skateboard.json (the numbers) and the
pictures art/data/skateboard_front.png, _back.png, _side.png and _top.png.

An original, plain board of the usual size: a deck 0.80 m long and 0.20 m wide, 12 mm
thick, wheels 54 mm across, 0.36 m between the trucks, the top of the deck 92 mm off the
ground. Low and simple: the nose and tail kick up 45 mm and narrow to a rounded end in
three steps.

Parts:
  deck                the board. Its origin is the middle of the deck (on the centre line,
                      halfway through its thickness); the model still rests on Z = 0.
  truck_f, truck_b    baseplate, hanger and axle. Origin at the pivot, where the hanger
                      meets the baseplate: a board turns by tipping its trucks about here.
  wheel_fl, wheel_fr, wheel_bl, wheel_br    zero on the axle. "l" is +X, the model's left.
  All seven stand side by side at the top of the model, none hanging from another: a prop
  is measured (core/prop.gd, _bounds) from each part's own place in its parent, so a
  wheel hung from a truck hung from the deck was measured 7 cm under the ground. Whatever
  rides the board can hang the wheels from the trucks when it builds it.

Markers (empties, no geometry; Node3Ds of these names in the game):
  foot_front   over the front truck's bolts, on top of the deck
  foot_back    on the start of the tail, on top of the deck
  Both are turned 90 degrees: a rider stands across the board.

Roles: "grip" (the top), "paint" (the underside and edges: the game tints it, as on a
prop), "graphic" (a band down the middle of the underside), "metal" (trucks), "bushing",
"wheel", "bearing". The looks (plain, painted, night) are colour sets for these roles,
in mods/base/props/skateboard.json.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc

LENGTH = 0.80
HALF_WIDTH = 0.10
THICK = 0.012
DECK_BOTTOM = 0.080          # wheel radius 0.027 + truck height 0.053
KICK = 0.045                 # how far the nose and tail rise at their ends
FLAT = 0.26                  # the flat middle reaches this far either side of the middle
TRUCK_Y = 0.18               # the trucks, either side of the middle (0.36 m wheelbase)
WHEEL_R = 0.027
WHEEL_W = 0.034
WHEEL_X = 0.088              # the middle of each wheel, out from the centre line


def rise(y):
    """How far the deck's underside is lifted at a distance y along it (a smooth kick)."""
    a = abs(y)
    if a <= FLAT:
        return 0.0
    t = (a - FLAT) / (LENGTH / 2 - FLAT)
    return KICK * t ** 1.4


def half(y):
    """Half the deck's width at y: straight sides, then a rounded end in three steps."""
    a = abs(y)
    for upto, w in ((0.30, HALF_WIDTH), (0.35, 0.094), (0.38, 0.080), (0.40, 0.052)):
        if a <= upto + 1e-6:
            return w
    return 0.052


def top_at(y):
    return DECK_BOTTOM + rise(y) + THICK


def build():
    oc.reset()
    grip = oc.mat("grip", "#1d1d1f", rough=0.95)
    paint = oc.mat("paint", "#b8894f", rough=0.7)        # plain wood, until a look tints it
    graphic = oc.mat("graphic", "#b8894f", rough=0.7)
    metal = oc.mat("metal", "#a7abb0", rough=0.35)
    bushing = oc.mat("bushing", "#d8b93a", rough=0.6)
    wheel = oc.mat("wheel", "#ece5d2", rough=0.5)
    bearing = oc.mat("bearing", "#3a3c40", rough=0.4)

    mid = DECK_BOTTOM + THICK / 2
    deck = oc.Part("deck", (0, 0, mid))
    stations = [-0.40, -0.38, -0.35, -0.32, -0.29, -FLAT, FLAT, 0.29, 0.32, 0.35, 0.38, 0.40]
    for a, b in zip(stations, stations[1:]):
        za, zb = DECK_BOTTOM + rise(a), DECK_BOTTOM + rise(b)
        deck.loft((a, za, za + THICK, half(a)), (b, zb, zb + THICK, half(b)), paint, faces={"top": grip})
    # The graphic: a band down the middle of the underside, just proud of it.
    deck.box((0, 0, DECK_BOTTOM - 0.0015), (0.12, 2 * FLAT, 0.003), graphic)

    parts = [deck]
    for tag, y in (("f", -TRUCK_Y), ("b", TRUCK_Y)):
        pivot = (0, y, 0.058)
        truck = oc.Part("truck_" + tag, pivot)
        truck.box((0, y, DECK_BOTTOM - 0.006), (0.062, 0.076, 0.010), metal)                    # baseplate
        truck.box((0, y + (0.014 if tag == "f" else -0.014), 0.062), (0.026, 0.026, 0.024), bushing)   # bushings, inboard of the pivot
        truck.prism((0, y, WHEEL_R - 0.012, 0.15, 0.024), (0, y, WHEEL_R + 0.022, 0.046, 0.020), metal)   # hanger: wide at the axle, narrow at the top
        truck.beam((-WHEEL_X - WHEEL_W / 2 - 0.004, y, WHEEL_R), (WHEEL_X + WHEEL_W / 2 + 0.004, y, WHEEL_R), 0.008, 0.008, metal)   # axle
        parts.append(truck)
        for side, letter in ((1, "l"), (-1, "r")):
            at = (side * WHEEL_X, y, WHEEL_R)
            w = oc.Part("wheel_%s%s" % (tag, letter), at)
            w.wheel(at, WHEEL_R, WHEEL_W, wheel, bearing, sides=8, hub_radius=0.012, outer=side)
            parts.append(w)

    oc.marker("foot_front", (0, -0.17, top_at(-0.17)), deck, turn=90)
    oc.marker("foot_back", (0, 0.29, top_at(0.29)), deck, turn=90)

    record = oc.export("skateboard", parts, notes=(
        "Skateboard: deck 0.80 x 0.20 m, top 92 mm off the ground, wheelbase 0.36 m, 54 mm wheels. "
        "Deck, trucks (origin at the pivot) and wheels (origin on the axle) are side by side, none hanging from another (a prop is measured one level deep). "
        "Markers foot_front and foot_back are on top of the deck."))
    oc.preview("skateboard", record["size_m"], shots=(("front", 35, 22), ("back", 215, 22), ("side", 90, 3), ("top", 0, 89)),
               middle=(0, 0, 0.05))


build()
