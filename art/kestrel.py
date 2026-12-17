"""Kestrel trim on the production saloon. Run python3 art/build.py kestrel."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sedan as car
import strokes

oc = car.oc
parts = {p.name: p for p in car.parts}
body = car.chassis
brass = oc.mat("champagne", "#f1cb83", rough=0.36)
bright = oc.mat("satin", "#dad7c6", rough=0.32)
dark = car.trim

# A low egg-crate grille with a little folded-wing badge between the lamp pairs.
body.box((0, -2.081, .68), (.79, .044, .204), dark)
for z in (.621, .66, .699, .738):
    body.box((0, -2.105, z), (.764, .008, .011), car.hub)
body.box((0, -2.112, .68), (.204, .016, .137), dark)
for side, suffix in ((1, "l"), (-1, "r")):
    body.beam((0, -2.122, .643), (side * .096, -2.122, .714), .016, .024, brass, end_height=.008)
    head = parts["headlight_" + suffix]
    head.bm.clear()
    head.box((side * .608, -2.066, .68), (.43, .064, .204), dark)
    for x in (.484, .657):
        head.disc((side * x, -2.10, .68), .082, .017, car.hub)
        head.disc((side * x, -2.111, .68), .066, .013, car.headlight)
    head.box((side * .781, -2.10, .68), (.05, .019, .134), car.amber)

    # The lenses still come away with their own breakable lamp.
    tail = parts["taillight_" + suffix]
    tail.bm.clear()
    tail.box((side * .55, 2.059, .735), (.556, .044, .188), dark)
    for z in (.695, .772):
        tail.box((side * .557, 2.083, z), (.338, .018, .056), car.taillight)
    tail.box((side * .775, 2.083, .733), (.064, .018, .134), car.amber)
    tail.box((side * .333, 2.083, .733), (.068, .018, .107), car.headlight)

    # Carry the two pinstripes around the shoulder, breaking at each panel seam.
    panels = [(body, -1.93, .75, -.88, .89),
              (parts["door_f" + suffix], -.88, .89, .13, .89),
              (parts["door_r" + suffix], .17, .89, 1.18, .89),
              (body, 1.18, .89, 2., .87)]
    for panel, y0, z0, y1, z1 in panels:
        x = side * (car.SKIN + .013)
        for offset, height in ((.006, .019), (-.015, .007)):
            panel.beam((x, y0 + .012, z0 + offset), (x, y1 - .012, z1 + offset), .009, height, brass)
    body.box((side * .94, 0, .347), (.017, 1.66, .014), bright)

    # Shallow turbine slots in a satin disc. Keep the tyre, hub and axle dimensions.
    for end, y in (("f", car.AXLE_F), ("r", car.AXLE_R)):
        wheel = parts["wheel_" + end + suffix]
        wheel.bm.clear()
        wheel.wheel((side * .8, y, car.AXLE_Z), car.WHEEL, .22, car.tyre, bright,
                    sides=14, hub_radius=.21, outer=side)
        for i in range(8):
            a = math.tau * i / 8
            wheel.plate(side * .916, [(y + math.cos(a + t) * r, car.AXLE_Z + math.sin(a + t) * r)
                                     for r, t in ((.09, .12), (.19, -.26), (.19, .32), (.09, .4))],
                        .009, dark, side)
        wheel.disc((side * .918, y, car.AXLE_Z), .064, .014, dark, axis="x")
        wheel.disc((side * .926, y, car.AXLE_Z), .034, .01, brass, axis="x")

# A shallow lip belongs to the boot lid. The badge sits on the rear body panel.
car.boot.loft((1.875, .934, .951, .784), (2.062, .916, .989, .795), car.paint)
car.boot.box((0, 2.063, .947), (1.575, .012, .023), dark)
word = "KESTREL"
unit = .012
for i, letter in enumerate(word):
    def point(u, v):
        return (strokes.wide(word, unit) / 2 - (i * (4 + strokes.GAP) + u) * unit,
                2.054, .844 + (v - 3) * unit)

    for u, v, a, b in strokes.GLYPHS[letter]:
        body.beam(point(u, v), point(a, b), .012, .012, bright)

oc.export("kestrel", car.parts, notes="Kestrel twin lamps, champagne lines, turbine wheels and short lip. Saloon joints.")
