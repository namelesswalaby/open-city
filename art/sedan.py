"""A four-door saloon car, 4.2 m long, built from separate panels so they can come off:
bonnet, boot lid, four doors, two bumpers, two screens, four lamps, four wheels.

Run with:  python art/build.py sedan
Writes mods/base/models/sedan.glb and art/data/sedan.json.

The front of the car is at -Y here (the game's +Z). +X is the car's left.
Sizes match the game's physics shape for this car: body 1.8 x 0.7 x 4.2 sitting 0.25 off
the ground, cabin 1.6 x 0.6 x 2.0 set 0.2 back, wheels 0.34 radius, 1.6 apart, 2.6 wheelbase.

Second pass (2026-12-03): wheel arches cut into the wings and the rear doors, a bonnet
that slopes to the nose and a boot that slopes to the tail, a rub strip down each side,
door handles, mirrors and number plates. Same parts, same names, same joints.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc

oc.reset()

paint = oc.mat("paint", "#a02c2c", rough=0.5)
roof_paint = oc.mat("roof", "#a02c2c", rough=0.5)        # its own role, so a car can be two-tone
glass = oc.mat("glass", "#8fb4c8", rough=0.1)
trim = oc.mat("trim", "#2b2d30", rough=0.7)
inside = oc.mat("interior", "#1d1d20")
seat = oc.mat("seat", "#3d3b40")
dial = oc.mat("dial", "#cfc8ae", rough=0.5)
headlight = oc.mat("headlight", "#e8e2c8", rough=0.3)
taillight = oc.mat("taillight", "#8f1410", rough=0.3)
tyre = oc.mat("tyre", "#141414")
hub = oc.mat("hub", "#9a9da3", rough=0.4)
plate = oc.mat("plate", "#e4e0cf", rough=0.6)

parts = []


def part(name, origin, parent=None):
    p = oc.Part(name, origin, parent)
    parts.append(p)
    return p


# Heights (m): underside, bottom edge of the panels, top of the sills, waist (where glass starts), roof.
FLOOR, SKIRT, SILL, WAIST, ROOF = 0.25, 0.30, 0.62, 0.95, 1.55
# The bonnet falls from the waist to this height at the nose; the boot to this at the tail.
NOSE_TOP, TAIL_TOP = 0.82, 0.89
# Along the car (m, front is negative): nose, base of windscreen, door split, base of rear window, tail.
NOSE, SCREEN, SPLIT, REAR, TAIL = -2.05, -0.90, 0.15, 1.20, 2.05
# Where the roof starts and ends (the screens lean in to meet it).
ROOF_F, ROOF_R = -0.36, 0.85
HALF = 0.88                                        # half the width of the body under the skins
SKIN = 0.925                                       # the outside of the doors and wings
AXLE_F, AXLE_R, AXLE_Z, WHEEL = -1.30, 1.30, 0.34, 0.34
ARCH = 0.42                                        # radius of the wheel arches
RUB = 0.60                                         # height of the rub strip down the side

chassis = part("chassis", (0, 0, FLOOR))
chassis.box((0, 0, (FLOOR + SILL) / 2), (HALF * 2, TAIL - NOSE, SILL - FLOOR), paint)                 # the tub
chassis.loft((NOSE, SILL, NOSE_TOP - 0.04, HALF), (SCREEN, SILL, WAIST - 0.02, HALF), paint,
             {"top": inside, "front": trim})                                                          # engine bay, grille on the nose
chassis.loft((REAR, SILL, WAIST - 0.02, HALF), (TAIL, SILL, TAIL_TOP - 0.04, HALF), paint,
             {"top": inside})                                                                          # boot well
chassis.box((0, (SCREEN + REAR) / 2, (SILL + WAIST) / 2), (HALF * 2 - 0.1, REAR - SCREEN, WAIST - SILL), inside)   # cabin floor and sides
# Front seats and the instruments, placed from the driver's seat point (the vehicle file's
# "seat", which is given as [x, height, -y]).
SEAT = (0.38, -0.12, WAIST)
oc.front_seat(chassis, SEAT, seat)
oc.front_seat(chassis, (-SEAT[0], SEAT[1], SEAT[2]), seat)
oc.binnacle(chassis, SEAT, WAIST, inside, dial)
chassis.box((0, 0.72, 0.84), (1.5, 0.5, 0.46), inside)                                               # back seat
chassis.box((0, (ROOF_F + ROOF_R) / 2, ROOF - 0.03), (1.5, ROOF_R - ROOF_F, 0.06), roof_paint)       # roof
for side in (1, -1):
    x0, x1 = side * (HALF - 0.04), side * 0.72
    chassis.prism((x0, SCREEN + 0.03, WAIST, 0.07, 0.07), (x1, ROOF_F + 0.03, ROOF - 0.06, 0.06, 0.06), roof_paint)   # front pillar
    chassis.prism((x0, SPLIT, WAIST, 0.07, 0.06), (x1, SPLIT, ROOF - 0.06, 0.06, 0.06), roof_paint)                  # middle pillar
    chassis.prism((x0, REAR - 0.03, WAIST, 0.07, 0.07), (x1, ROOF_R - 0.03, ROOF - 0.06, 0.06, 0.06), roof_paint)    # rear pillar
    # Wheel wells: a dark slab behind each arch, so what shows round the tyre is shadow, not paint.
    for axle in (AXLE_F, AXLE_R):
        chassis.box((side * 0.75, axle, 0.53), (0.30, ARCH * 2 + 0.04, 0.56), inside)
    # Front wing: nose to the front door, the arch cut out of its lower edge, its top following the bonnet.
    wing = [(NOSE, SKIRT), (AXLE_F - ARCH, SKIRT)] + oc.arch(AXLE_F, AXLE_Z, ARCH) + [(SCREEN + 0.02, WAIST), (NOSE, NOSE_TOP)]
    chassis.plate(side * SKIN, wing, SKIN - HALF, paint, side)
    # Rear quarter: from the back door to the tail. The arch starts in the door and finishes here.
    door_edge = REAR - 0.02
    quarter = oc.arch(AXLE_R, AXLE_Z, ARCH, 73.4, 180, 4) + [(AXLE_R + ARCH, SKIRT), (TAIL, SKIRT), (TAIL, TAIL_TOP), (door_edge, WAIST)]
    chassis.plate(side * SKIN, quarter, SKIN - HALF, paint, side)
    # The rub strip carries on across both.
    chassis.box((side * (SKIN + 0.004), (NOSE + 0.04 + AXLE_F - 0.34) / 2, RUB), (0.012, AXLE_F - 0.34 - NOSE - 0.04, 0.045), trim)
    chassis.box((side * (SKIN + 0.004), (AXLE_R + 0.34 + TAIL - 0.04) / 2, RUB), (0.012, TAIL - 0.04 - AXLE_R - 0.34, 0.045), trim)

bonnet = part("bonnet", (0, SCREEN - 0.02, WAIST), chassis)                      # hinged at the back edge
bonnet.loft((NOSE + 0.02, NOSE_TOP - 0.04, NOSE_TOP + 0.02, HALF - 0.03), (SCREEN - 0.02, WAIST - 0.02, WAIST + 0.04, HALF - 0.03), paint)
boot = part("boot", (0, REAR + 0.02, WAIST), chassis)                            # hinged at the front edge
boot.loft((REAR + 0.02, WAIST - 0.02, WAIST + 0.04, HALF - 0.03), (TAIL - 0.02, TAIL_TOP - 0.04, TAIL_TOP + 0.02, HALF - 0.03), paint)

windscreen = part("windscreen", (0, SCREEN, WAIST), chassis)
windscreen.prism((0, SCREEN + 0.03, WAIST, 1.56, 0.03), (0, ROOF_F + 0.02, ROOF - 0.06, 1.38, 0.03), glass)
rear_window = part("rear_window", (0, REAR, WAIST), chassis)
rear_window.prism((0, REAR - 0.03, WAIST, 1.56, 0.03), (0, ROOF_R - 0.02, ROOF - 0.06, 1.38, 0.03), glass)

for side, s in ((1, "l"), (-1, "r")):
    x = side * (HALF + 0.02)
    # Doors hinge at their front edge. Skin below the waist, glass above, leaning in to the roof.
    for name, y0, y1, top0, top1 in (("door_f" + s, SCREEN + 0.02, SPLIT - 0.02, ROOF_F + 0.06, SPLIT - 0.04),
                                     ("door_r" + s, SPLIT + 0.02, REAR - 0.02, SPLIT + 0.04, ROOF_R - 0.06)):
        door = part(name, (x, y0, SILL), chassis)
        rub_end = y1
        if name.startswith("door_f"):
            door.box((x, (y0 + y1) / 2, (SKIRT + WAIST) / 2), (0.05, y1 - y0, WAIST - SKIRT), paint)
            door.box((side * (SKIN + 0.045), y0 + 0.07, WAIST + 0.07), (0.09, 0.07, 0.11), trim)       # mirror
        else:
            # The back door has the front of the rear wheel arch bitten out of its corner.
            skin = [(y0, SKIRT), (AXLE_R - ARCH - 0.01, SKIRT)] + oc.arch(AXLE_R, AXLE_Z, ARCH, 0, 73.4, 3) + [(y1, WAIST), (y0, WAIST)]
            door.plate(side * SKIN, skin, 0.05, paint, side)
            rub_end = AXLE_R - 0.35
        door.box((side * (SKIN + 0.004), (y0 + rub_end) / 2, RUB), (0.012, rub_end - y0, 0.045), trim)   # rub strip
        door.box((side * (SKIN + 0.008), y1 - 0.14, WAIST - 0.10), (0.02, 0.12, 0.035), trim)            # handle
        door.prism((x - side * 0.01, (y0 + y1) / 2, WAIST, 0.03, y1 - y0 - 0.06),
                   (side * 0.74, (top0 + top1) / 2, ROOF - 0.08, 0.03, top1 - top0), glass)

    head = part("headlight_" + s, (side * 0.62, NOSE, 0.70), chassis)
    head.box((side * 0.62, NOSE - 0.02, 0.70), (0.36, 0.05, 0.14), headlight)
    tail = part("taillight_" + s, (side * 0.62, TAIL, 0.74), chassis)
    tail.box((side * 0.62, TAIL + 0.02, 0.74), (0.40, 0.05, 0.14), taillight)

    for end, y in (("f", AXLE_F), ("r", AXLE_R)):
        wheel = part("wheel_" + end + s, (side * 0.80, y, AXLE_Z), chassis)       # origin on the axle
        wheel.wheel((side * 0.80, y, AXLE_Z), WHEEL, 0.22, tyre, hub, sides=10, outer=side)

bumper_f = part("bumper_f", (0, NOSE - 0.07, 0.42), chassis)
bumper_f.box((0, NOSE - 0.07, 0.42), (1.88, 0.16, 0.20), trim)
bumper_f.box((0, NOSE - 0.155, 0.43), (0.40, 0.012, 0.11), plate)                # number plate
bumper_r = part("bumper_r", (0, TAIL + 0.07, 0.42), chassis)
bumper_r.box((0, TAIL + 0.07, 0.42), (1.88, 0.16, 0.20), trim)
bumper_r.box((0, TAIL + 0.155, 0.43), (0.40, 0.012, 0.11), plate)

record = oc.export("sedan", parts, notes="Second pass: wheel arches, sloped bonnet and boot, rub strips, handles, mirrors, plates. Panels are separate objects hinged where a real one hinges.")
oc.preview("sedan", record["size_m"], shots=(("front", 35, 18), ("back", 215, 18), ("side", 90, 6)))
