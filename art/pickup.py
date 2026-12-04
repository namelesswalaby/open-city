"""A pickup truck, 4.9 m long: a two-door cab and an open load bed you can put things in.
Panels are separate so they can come off: bonnet, two doors, tailgate, two bumpers, two
screens, four lamps, four wheels.

Run with:  python art/build.py pickup
Writes mods/base/models/pickup.glb and art/data/pickup.json.

The front is at -Y here (the game's +Z). +X is the truck's left.
The game stands every vehicle's wheels on the ground and hangs the body from them, with
the axles 0.34 above the model's zero whatever the wheel size. So a bigger wheel (0.40
here) lifts the whole body: this model's zero is 6 cm above the road.
Sizes match the game's collision boxes in mods/base/vehicles/pickup.json: the bed floor
is at 0.78 and the bed is 1.64 wide inside, 2.1 long.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc

oc.reset()

paint = oc.mat("paint", "#3d6b8f", rough=0.5)
roof_paint = oc.mat("roof", "#3d6b8f", rough=0.5)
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


# Heights (m): underside, bottom edge of the panels, top of the frame, bed floor, waist, bed rail, roof.
FLOOR, SKIRT, SILL, BED, WAIST, RAIL, ROOF = 0.30, 0.38, 0.70, 0.78, 1.10, 1.14, 1.76
NOSE_TOP = 1.01                                    # the bonnet falls only a little: a blunt nose
# Along the truck (front is negative): nose, base of windscreen, back of the cab, tail.
NOSE, SCREEN, CAB, TAIL = -2.45, -1.05, 0.25, 2.45
ROOF_F, ROOF_R = -0.58, 0.19                      # the windscreen leans; the back of the cab is nearly upright
HALF = 0.92
SKIN = 0.965
BED_HALF = 0.82                                    # half the width of the bed inside
AXLE_F, AXLE_R, AXLE_Z, WHEEL = -1.55, 1.55, 0.34, 0.40
ARCH = 0.50

chassis = part("chassis", (0, 0, FLOOR))
chassis.box((0, 0, (FLOOR + SILL) / 2), (HALF * 2, TAIL - NOSE, SILL - FLOOR), trim)                  # the frame
chassis.loft((NOSE, SILL, NOSE_TOP - 0.04, HALF), (SCREEN, SILL, WAIST - 0.02, HALF), paint,
             {"top": inside, "front": trim})                                                          # engine bay, grille on the nose
chassis.box((0, (SCREEN + CAB) / 2, (SILL + WAIST) / 2), (HALF * 2 - 0.1, CAB - SCREEN, WAIST - SILL), inside)     # cab floor and sides
# Front seats and the instruments, placed from the driver's seat point (the vehicle file's
# "seat", which is given as [x, height, -y]).
SEAT = (0.40, -0.20, RAIL)
oc.front_seat(chassis, SEAT, seat)
oc.front_seat(chassis, (-SEAT[0], SEAT[1], SEAT[2]), seat)
oc.binnacle(chassis, SEAT, WAIST, inside, dial)
chassis.box((0, CAB - 0.04, (SILL + RAIL) / 2), (HALF * 2, 0.08, RAIL - SILL), paint)                # back wall of the cab
chassis.box((0, (ROOF_F + ROOF_R) / 2, ROOF - 0.03), (1.62, ROOF_R - ROOF_F, 0.06), roof_paint)      # roof
chassis.box((0, (CAB + TAIL) / 2, (SILL + BED) / 2), (BED_HALF * 2, TAIL - CAB, BED - SILL), trim)   # bed floor
for side in (1, -1):
    x0, x1 = side * (HALF - 0.04), side * 0.78
    chassis.prism((x0, SCREEN + 0.03, WAIST, 0.07, 0.07), (x1, ROOF_F + 0.03, ROOF - 0.06, 0.06, 0.06), roof_paint)   # front pillar
    chassis.prism((x0, CAB - 0.04, WAIST, 0.07, 0.08), (x1, ROOF_R - 0.04, ROOF - 0.06, 0.06, 0.08), roof_paint)     # rear pillar
    chassis.box((side * 0.78, AXLE_F, 0.60), (0.34, ARCH * 2 + 0.04, 0.60), inside)                                  # front wheel well
    chassis.box((side * 0.78, AXLE_R, 0.535), (0.34, ARCH * 2 + 0.04, 0.47), inside)                                 # rear one, under the bed floor
    # Front wing, with its arch.
    wing = [(NOSE, SKIRT), (AXLE_F - ARCH, SKIRT)] + oc.arch(AXLE_F, AXLE_Z, ARCH) + [(SCREEN + 0.02, WAIST), (NOSE, NOSE_TOP)]
    chassis.plate(side * SKIN, wing, SKIN - HALF, paint, side)
    # Bed side: a thick wall from the cab to the tail, the rear arch cut out of it.
    wall = [(CAB, SKIRT), (AXLE_R - ARCH, SKIRT)] + oc.arch(AXLE_R, AXLE_Z, ARCH) + [(TAIL, SKIRT), (TAIL, RAIL), (CAB, RAIL)]
    chassis.plate(side * SKIN, wall, SKIN - BED_HALF, paint, side)
    chassis.box((side * (BED_HALF + SKIN) / 2, (CAB + TAIL) / 2, RAIL + 0.015), (SKIN - BED_HALF + 0.03, TAIL - CAB, 0.03), trim)   # rail cap

bonnet = part("bonnet", (0, SCREEN - 0.02, WAIST), chassis)                      # hinged at the back edge
bonnet.loft((NOSE + 0.02, NOSE_TOP - 0.04, NOSE_TOP + 0.02, HALF - 0.03), (SCREEN - 0.02, WAIST - 0.02, WAIST + 0.04, HALF - 0.03), paint)

windscreen = part("windscreen", (0, SCREEN, WAIST), chassis)
windscreen.prism((0, SCREEN + 0.03, WAIST, 1.64, 0.03), (0, ROOF_F + 0.02, ROOF - 0.06, 1.50, 0.03), glass)
rear_window = part("rear_window", (0, CAB, WAIST), chassis)
rear_window.prism((0, CAB - 0.05, RAIL, 1.50, 0.03), (0, ROOF_R - 0.03, ROOF - 0.08, 1.44, 0.03), glass)

tailgate = part("tailgate", (0, TAIL, BED), chassis)                             # hinged along its bottom edge
tailgate.box((0, TAIL - 0.03, (BED + RAIL) / 2), (BED_HALF * 2, 0.06, RAIL - BED), paint)
tailgate.box((0, TAIL + 0.004, (BED + RAIL) / 2), (1.1, 0.012, 0.16), trim)                           # pressed panel
tailgate.box((0, TAIL + 0.012, RAIL - 0.07), (0.16, 0.02, 0.04), hub)                                 # handle

for side, s in ((1, "l"), (-1, "r")):
    x = side * (HALF + 0.02)
    y0, y1 = SCREEN + 0.02, CAB - 0.10
    door = part("door_f" + s, (x, y0, SILL), chassis)                            # hinged at its front edge
    door.box((x, (y0 + y1) / 2, (SKIRT + WAIST) / 2), (0.05, y1 - y0, WAIST - SKIRT), paint)
    door.box((side * (SKIN + 0.055), y0 + 0.08, WAIST + 0.10), (0.11, 0.07, 0.16), trim)             # mirror
    door.box((side * (SKIN + 0.008), y1 - 0.15, WAIST - 0.11), (0.02, 0.13, 0.04), trim)             # handle
    door.prism((x - side * 0.01, (y0 + y1) / 2, WAIST, 0.03, y1 - y0 - 0.06),
               (side * 0.80, (ROOF_F + 0.08 + ROOF_R - 0.08) / 2, ROOF - 0.08, 0.03, ROOF_R - ROOF_F - 0.16), glass)
    chassis.box((side * (SKIN - 0.0225), (y1 + 0.01 + CAB) / 2, (SKIRT + RAIL) / 2), (0.045, CAB - y1 - 0.01, RAIL - SKIRT), paint)   # the strip of cab side behind the door
    head = part("headlight_" + s, (side * 0.66, NOSE, 0.86), chassis)
    head.box((side * 0.66, NOSE - 0.02, 0.86), (0.32, 0.05, 0.18), headlight)
    tail = part("taillight_" + s, (side * 0.895, TAIL, 0.92), chassis)
    tail.box((side * 0.895, TAIL + 0.02, 0.92), (0.13, 0.05, 0.34), taillight)

    for end, y in (("f", AXLE_F), ("r", AXLE_R)):
        wheel = part("wheel_" + end + s, (side * 0.84, y, AXLE_Z), chassis)       # origin on the axle
        wheel.wheel((side * 0.84, y, AXLE_Z), WHEEL, 0.26, tyre, hub, sides=10, hub_radius=0.21, outer=side)

bumper_f = part("bumper_f", (0, NOSE - 0.09, 0.52), chassis)
bumper_f.box((0, NOSE - 0.09, 0.52), (1.98, 0.20, 0.24), trim)
bumper_f.box((0, NOSE - 0.195, 0.53), (0.40, 0.012, 0.11), plate)
bumper_r = part("bumper_r", (0, TAIL + 0.08, 0.50), chassis)
bumper_r.box((0, TAIL + 0.08, 0.50), (1.98, 0.18, 0.18), trim)
bumper_r.box((0, TAIL + 0.175, 0.50), (0.40, 0.012, 0.11), plate)

record = oc.export("pickup", parts, notes="Second vehicle. Two-door cab, open bed with a floor at 0.78 m, tailgate hinged at the bottom. Wheels 0.40 radius: the body rides 6 cm higher than the model's zero.")
oc.preview("pickup", record["size_m"], shots=(("front", 35, 18), ("back", 215, 18), ("side", 90, 6), ("top", 20, 55)))
