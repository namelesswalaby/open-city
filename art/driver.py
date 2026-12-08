"""Someone at the wheel: the part of a seated driver that shows above a car's waist line.
A body, a head, a steering wheel on its column with a hand on each side of the rim, and
two arms in two pieces each.

Run with:  python art/build.py driver
Writes mods/base/models/driver.glb and art/data/driver.json.

Zero is the seat point: on the car's waist line (where the glass starts), under the
driver's spine. The game puts that at the vehicle file's "seat". Below the waist a car's
doors and its dark inside hide everything, so there are no legs. The driver faces -Y here,
which is +Z in the game (the way cars face); +X is the driver's left.

Parts, by the names the game looks for (core/vehicle.gd says what it does with each):
  body              torso and neck
  head              head and hair. Its zero is where the eyes are.
  wheel             the steering wheel and its column. Modelled lying flat, then leaned
                    into place, so its own up axis is the line it turns about.
  hand_l, hand_r    hang from the wheel, so they go round with it. Zero: where the rim
                    runs through the fist.
  upper_l, upper_r  shoulder to elbow. Zero at the shoulder.
  fore_l, fore_r    elbow to wrist. Zero at the elbow. Modelled reaching for the hand:
                    the game bends the elbow to keep it there as the wheel turns.

Roles: "skin", "hair" and "shirt" take the same colours a person on the street gets;
"wheel" is the steering wheel and its column.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc

def build(name, hub, rim, truck=False):
    """One driver model. hub: the middle of the steering wheel from the seat point, before
    the lean; rim: its radius; truck: a big four-spoke wheel (oc.truck_wheel) in place of
    the small two-spoke one."""
    HUB, RIM = hub, rim
    oc.reset()

    skin = oc.mat("skin", "#d9a77f")
    hair = oc.mat("hair", "#3a2a1e")
    shirt = oc.mat("shirt", "#3b6ea5")
    wheel = oc.mat("wheel", "#17171a", rough=0.6)
    badge = oc.mat("badge", "#b9bdc2", rough=0.25)

    # Heights above the seat point: shoulders, chin, crown.
    SHOULDER, CHIN, CROWN = 0.26, 0.30, 0.51

    body = oc.Part("body")
    body.prism((0, 0.01, -0.05, 0.33, 0.20), (0, 0, SHOULDER, 0.40, 0.21), shirt)                 # torso, waist to shoulders
    body.box((0, 0, SHOULDER + 0.02), (0.10, 0.10, 0.05), skin)                                   # neck

    head = oc.Part("head", (0, -0.10, 0.42))                                                      # zero: between the eyes
    head.box((0, -0.015, (CHIN + CROWN) / 2), (0.18, 0.20, CROWN - CHIN), skin)                   # head
    head.box((0, -0.005, CROWN + 0.005), (0.19, 0.215, 0.04), hair)                               # hair, on top...
    head.box((0, 0.095, (CHIN + CROWN) / 2 + 0.03), (0.19, 0.03, CROWN - CHIN - 0.06), hair)      # ...and down the back

    # The steering wheel: 30 cm across, eight flats, a bar across the middle and one spoke
    # down. Everything from here to the hands is given as it is BEFORE the wheel is leaned:
    # flat like a plate, its top edge towards -Y. Leaning it LEAN degrees stands it up facing
    # the driver, top edge 20 degrees further away than the bottom.
    LEAN = -70.0
    w = oc.Part("wheel", HUB, lean=LEAN)
    if truck:
        oc.truck_wheel(w, HUB, RIM, wheel, badge)
    else:
        corners = [(HUB[0] + math.cos(math.radians(22.5 + 45 * i)) * RIM * 1.04, HUB[1] + math.sin(math.radians(22.5 + 45 * i)) * RIM * 1.04, HUB[2])
                   for i in range(8)]
        for i in range(8):
            w.beam(corners[i], corners[(i + 1) % 8], 0.03, 0.03, wheel)                           # rim
        w.beam((-RIM, HUB[1], HUB[2]), (RIM, HUB[1], HUB[2]), 0.035, 0.02, wheel)                 # bar across
        w.beam((0, HUB[1], HUB[2]), (0, HUB[1] + RIM, HUB[2]), 0.035, 0.02, wheel)                # spoke down
        w.box((0, HUB[1], HUB[2] - 0.005), (0.08, 0.08, 0.03), wheel)                             # boss
        w.beam((0, HUB[1], HUB[2] - 0.02), (0, HUB[1], HUB[2] - 0.24), 0.05, 0.05, wheel)         # column, away to the dash

    parts = [body, head, w]
    for side, tag in ((1, "l"), (-1, "r")):
        grip = (side * RIM, HUB[1], HUB[2])                                                       # quarter to three
        hand = oc.Part("hand_" + tag, grip, parent=w)
        hand.box(grip, (0.075, 0.085, 0.07), skin)
        # (The hands sit on the line the wheel is leaned about, so they are in the same place
        # after the lean, and the arms below can be given as they really are.)
        shoulder = (side * 0.245, -0.01, SHOULDER - 0.04)
        elbow = (side * 0.27, -0.17, 0.02)
        upper = oc.Part("upper_" + tag, shoulder)
        upper.beam(shoulder, elbow, 0.105, 0.105, shirt, 0.09, 0.09)                              # sleeve
        fore = oc.Part("fore_" + tag, elbow)
        fore.beam(elbow, grip, 0.085, 0.085, skin, 0.07, 0.07)                                    # bare forearm
        parts += [hand, upper, fore]

    record = oc.export(name, parts, notes="A driver from the waist up in parts: body, head (zero at the eyes), a steering wheel that turns about its own up axis with a hand on each side, and two-piece arms the game bends at the elbow. Zero is the seat point on the car's waist line; faces -Y (the game's +Z).")
    return record


record = build("driver", (0, -0.40, 0.12), 0.15)
oc.preview("driver", record["size_m"], shots=(("front", 35, 10), ("side", 100, 6), ("back", 215, 12), ("seat", 180, 38)), middle=(0, -0.24, 0.24))
# The pickup's driver (item 281): a full-size truck's wheel, 38 cm across, its middle 10 cm
# lower and 4 cm further off, so the instruments show through its top half over the boss.
record = build("driver_truck", (0, -0.44, 0.02), 0.19, truck=True)
oc.preview("driver_truck", record["size_m"], shots=(("seat", 180, 38),), middle=(0, -0.24, 0.24))
