"""A flat-bottomed aluminium river skiff (jon boat): 4.6 m long, 1.64 m across the beam,
squared pram bow that rises over shoals, three riveted bench thwarts, stowed timber oars along
the gunwales, and a small tiller outboard clamped to the transom.

Run with: python art/build.py jon_skiff
Writes mods/base/models/jon_skiff.glb, art/data/jon_skiff.json and art/data/jon_skiff_front/back.png.

Conventions match art/motorboat.py:
- Model faces Blender -Y (arrives in game as +Z). +X is the boat's left.
- Zero is the middle of the flat hull bottom (z = 0), floated by "draft" in vehicles/jon_skiff.json.
- Parts:
    hull       flat bottom, flared sides, pram bow, transom, 3 bench thwarts, chine ribs.
    oar_l, oar_r   stowed ash oars, lost independently on side impacts.
    outboard   small twin-cylinder tiller motor + handle, origin at transom clamp so a stern hit can take it.
- Roles: "paint" (tinted per boat: olive drab, raw aluminium, river ochre, oxide red), "deck" (floor ribs
  and bench tops), "trim" (gunwale rub rail), "wood" (oars), "metal", "engine".
"""
import os
import sys

sys.dont_write_bytecode = True

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc

HALF = 0.82
STERN = 2.30
BOW = -2.30
FLOOR = 0.22
GUNWALE = 0.68
SIDE = 0.05


def build():
    oc.reset()
    paint = oc.mat("paint", "#5b6652", rough=0.62)   # utility olive (vehicle color overrides)
    deck = oc.mat("deck", "#787d7a", rough=0.78)     # anti-slip aluminium floor & thwarts
    trim = oc.mat("trim", "#363a38", rough=0.65)     # gunwale extrusion & corner knees
    wood = oc.mat("wood", "#9c7a4c", rough=0.82)     # stowed ash oars
    metal = oc.mat("metal", "#b2b8bc", rough=0.35)   # hardware, prop, bow eye, rowlocks
    engine = oc.mat("engine", "#222528", rough=0.48) # tiller cowl & lower unit

    hull = oc.Part("hull", (0, 0, 0))
    # Stations from stern (+Y) to squared pram bow (-Y): (y, bottom_z, half_width_bottom)
    stations = [
        (STERN, 0.00, 0.74),
        (0.80,  0.00, 0.78),
        (-0.80, 0.00, 0.76),
        (-1.65, 0.06, 0.66),
        (BOW,   0.24, 0.46),
    ]
    flare = 0.08  # gunwale flares slightly wider than flat chine
    for (ya, za, ha), (yb, zb, hb) in zip(stations, stations[1:]):
        fa = max(FLOOR, za + 0.14)
        fb = max(FLOOR, zb + 0.14)
        hull.loft((ya, za, fa, ha), (yb, zb, fb, hb), paint, faces={"top": deck})
        for s in (1, -1):
            ga = ha + flare
            gb = hb + flare
            hull.beam(
                (s * ((ha + ga) * 0.5 - SIDE * 0.5), ya, (fa + GUNWALE) * 0.5),
                (s * ((hb + gb) * 0.5 - SIDE * 0.5), yb, (fb + GUNWALE) * 0.5),
                SIDE, GUNWALE - min(fa, fb), paint,
            )
            hull.beam((s * ga, ya, GUNWALE - 0.025), (s * gb, yb, GUNWALE - 0.025), 0.055, 0.055, trim)

    # Squared pram bow plate & bow casting deck + mooring handle
    hull.prism(
        (0, BOW + 0.03, 0.24, 0.92, 0.06),
        (0, BOW - 0.04, GUNWALE, 1.06, 0.06),
        paint,
    )
    hull.loft((-1.70, GUNWALE - 0.10, GUNWALE - 0.02, 0.72), (BOW, GUNWALE - 0.10, GUNWALE - 0.02, 0.52), deck)
    hull.box((0, BOW - 0.07, GUNWALE - 0.12), (0.18, 0.05, 0.04), metal)

    # Transom plate + corner gusset knees
    hull.box((0, STERN - 0.035, (FLOOR + GUNWALE) * 0.5), (1.58, 0.07, GUNWALE - FLOOR + 0.06), paint)
    for s in (1, -1):
        hull.box((s * 0.72, STERN - 0.12, GUNWALE - 0.03), (0.20, 0.22, 0.03), trim)

    # Floor ribs (stamped stiffening strakes)
    for ry in (1.35, 0.45, -0.35, -1.20):
        hull.box((0, ry, FLOOR + 0.015), (1.36, 0.07, 0.03), trim)

    # Three riveted bench thwarts: stern driver bench, mid passenger bench, forward bench
    for by, bw in ((1.68, 1.54), (0.08, 1.58), (-1.15, 1.44)):
        hull.box((0, by, FLOOR + 0.16), (bw, 0.40, 0.30), paint, faces={"top": deck})

    # Stowed wooden oars clipped inside port & starboard gunwales + oarlock sockets
    oars = []
    for s in (1, -1):
        ox = s * 0.76
        oar = oc.Part("oar_l" if s > 0 else "oar_r", (ox, 0.1, FLOOR + 0.36))
        oars.append(oar)
        oar.beam((ox, 1.15, FLOOR + 0.36), (ox, -0.95, FLOOR + 0.36), 0.04, 0.04, wood)
        oar.box((ox, -1.18, FLOOR + 0.36), (0.025, 0.48, 0.11), wood)
        hull.box((s * 0.85, 0.10, GUNWALE + 0.03), (0.05, 0.07, 0.06), metal)

    # Small tiller outboard motor clamped to transom
    clamp = (0, STERN + 0.04, GUNWALE - 0.04)
    motor = oc.Part("outboard", clamp)
    motor.box((0, STERN + 0.22, GUNWALE + 0.10), (0.30, 0.38, 0.36), engine)
    motor.box((0, STERN + 0.12, GUNWALE - 0.10), (0.16, 0.16, 0.10), metal)
    # Tiller handle reaching forward toward stern seat (driver sits slightly right/starboard at x=-0.24)
    motor.beam((-0.08, STERN + 0.04, GUNWALE + 0.06), (-0.18, STERN - 0.48, GUNWALE + 0.08), 0.04, 0.04, engine)
    motor.beam((0, STERN + 0.20, GUNWALE - 0.10), (0, STERN + 0.20, -0.08), 0.09, 0.12, engine)
    motor.box((0, STERN + 0.22, -0.13), (0.11, 0.32, 0.11), engine)
    motor.box((0, STERN + 0.40, -0.13), (0.28, 0.025, 0.28), metal)

    parts = [hull, motor, *oars]
    record = oc.export("jon_skiff", parts, notes=(
        "Flat-bottomed aluminium river skiff: 4.6 x 1.64 m, gunwale 0.68 m, floor 0.22 m. "
        "Parts: hull (paint tinted per boat), two breakaway oars, outboard (origin at transom clamp)."
    ))
    oc.preview("jon_skiff", record["size_m"], shots=(("front", 35, 18), ("back", 215, 18)), middle=(0, 0, 0.35))


build()
