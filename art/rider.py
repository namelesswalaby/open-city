"""Someone astride a motorbike: a whole seated rider, legs and all, hands on the bars.

Run with:  python art/build.py rider
Writes mods/base/models/rider.glb and art/data/rider.json.

A car hides its driver below the waist (art/driver.py); a bike hides nothing. Zero is
the seat point, as for the driver: on the rider's waist line, under the spine. The rider
faces -Y here, which is +Z in the game; +X is the rider's left.

Parts, by the names the game looks for (core/vehicle.gd):
  body              hips, torso and neck, and both legs down to the boots
  head              head and helmet. Its zero is where the eyes are.
  wheel             nothing to see: the point the handlebars turn about. The hands hang
                    from it, so they go round with the bars as the steering wheel's do.
  hand_l, hand_r    zero where the grip runs through the fist
  upper_l, upper_r, fore_l, fore_r    the arms, bent by the game to keep hold

Roles: "skin", "hair" (here the helmet's shell), "shirt" (the jacket) take a person's
colours; "trousers", "shoes" and "visor".
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc

oc.reset()

skin = oc.mat("skin", "#d9a77f")
hair = oc.mat("hair", "#3a2a1e")
shirt = oc.mat("shirt", "#3b6ea5")
trousers = oc.mat("trousers", "#2c3440")
shoes = oc.mat("shoes", "#17171a")
visor = oc.mat("visor", "#20242a", rough=0.2)

SHOULDER, CHIN, CROWN = 0.30, 0.34, 0.56
LEAN = 0.10                     # how far forward the shoulders are of the hips

body = oc.Part("body")
body.prism((0, 0.02, -0.14, 0.30, 0.22), (0, 0.0, 0.0, 0.32, 0.20), trousers)                # hips
body.prism((0, 0.0, 0.0, 0.33, 0.20), (0, -LEAN, SHOULDER, 0.40, 0.21), shirt)               # torso, leaning to the bars
body.box((0, -LEAN, SHOULDER + 0.02), (0.10, 0.10, 0.05), skin)                              # neck
for side in (1, -1):
    hip = (side * 0.10, -0.02, -0.08)
    knee = (side * 0.21, -0.38, -0.10)
    ankle = (side * 0.20, -0.24, -0.50)
    body.beam(hip, knee, 0.15, 0.14, trousers, 0.12, 0.12)                                   # thigh, forward along the tank
    body.beam(knee, ankle, 0.12, 0.12, trousers, 0.10, 0.10)                                 # shin, down to the peg
    body.box((ankle[0], ankle[1] - 0.05, ankle[2] - 0.04), (0.10, 0.25, 0.09), shoes)        # boot

head = oc.Part("head", (0, -LEAN - 0.10, 0.46))                                              # zero: between the eyes
head.box((0, -LEAN - 0.015, (CHIN + CROWN) / 2), (0.18, 0.20, CROWN - CHIN), skin)
head.box((0, -LEAN + 0.005, CROWN - 0.02), (0.23, 0.26, 0.12), hair)                         # the helmet: over the top...
head.box((0, -LEAN + 0.07, (CHIN + CROWN) / 2), (0.23, 0.13, CROWN - CHIN), hair)            # ...down the back...
for side in (1, -1):
    head.box((side * 0.105, -LEAN - 0.01, (CHIN + CROWN) / 2), (0.025, 0.20, CROWN - CHIN - 0.02), hair)     # ...and the sides
head.box((0, -LEAN - 0.12, (CHIN + CROWN) / 2 + 0.03), (0.19, 0.015, 0.09), visor)

# The bars' turning point, and the hands on the grips.
HUB = (0, -0.52, 0.16)
GRIP = 0.31
w = oc.Part("wheel", HUB)
w.box((0, HUB[1], HUB[2]), (0.01, 0.01, 0.01), shoes)                                        # (a speck: a part must have something in it)

parts = [body, head, w]
for side, tag in ((1, "l"), (-1, "r")):
    grip = (side * GRIP, HUB[1] + 0.03, HUB[2] + 0.02)
    hand = oc.Part("hand_" + tag, grip, parent=w)
    hand.box(grip, (0.085, 0.075, 0.07), shoes)                                              # a glove
    shoulder = (side * 0.245, -LEAN - 0.01, SHOULDER - 0.04)
    elbow = (side * 0.35, -0.26, 0.00)
    upper = oc.Part("upper_" + tag, shoulder)
    upper.beam(shoulder, elbow, 0.105, 0.105, shirt, 0.09, 0.09)
    fore = oc.Part("fore_" + tag, elbow)
    fore.beam(elbow, grip, 0.09, 0.09, shirt, 0.075, 0.075)
    parts += [hand, upper, fore]

record = oc.export("rider", parts, notes="A whole seated rider for a motorbike: body with legs, head in a helmet (zero at the eyes), an unseen 'wheel' the hands hang from (the handlebars' turning point), and two-piece arms. Zero is the seat point; faces -Y (the game's +Z).")
oc.preview("rider", record["size_m"], shots=(("front", 35, 10), ("side", 100, 6), ("back", 215, 12)), middle=(0, -0.2, 0.0))
