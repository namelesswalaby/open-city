"""A panel van, 4.9 m long and 2.1 m tall: a short blunt nose, a tall upright windscreen,
a two-seat cab and a closed load space with two doors at the back.
Panels are separate so they can come off: bonnet, two cab doors, two back doors, two
bumpers, the windscreen, four lamps, four wheels.

Run with:  python art/build.py van
Writes mods/base/models/van.glb and art/data/van.json.

The front is at -Y here (the game's +Z). +X is the van's left.
The game stands every vehicle's wheels on the ground and hangs the body from them, with
the axles 0.34 above the model's zero whatever the wheel size, and puts the wheels the
same distance ahead of and behind the middle. So the axles here are at -1.6 and +1.6.
Sizes match the game's collision boxes in mods/base/vehicles/van.json.

What says "van" rather than "tall car": the sides are flat and upright from sill to
roof, the roof is one height from the windscreen to the tail, the nose is a third the
length of a car's, and there is no glass behind the cab doors.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc

oc.reset()

paint = oc.mat("paint", "#d8d4c8", rough=0.5)
roof_paint = oc.mat("roof", "#d8d4c8", rough=0.5)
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


# Heights (m): underside, bottom edge of the panels, load floor, waist (bottom of the glass), roof.
FLOOR, SKIRT, SILL, WAIST, ROOF = 0.30, 0.36, 0.62, 1.14, 2.10
NOSE_TOP = 1.02
# Along the van (front is negative): nose, base of the windscreen, front of the roof,
# front and back edges of the cab door, the wall behind the seats, tail.
NOSE, SCREEN, ROOF_F, DOOR_F, DOOR_R, WALL, TAIL = -2.45, -1.87, -1.30, -1.10, -0.26, -0.20, 2.45
HALF = 0.95
SKIN = 0.975
AXLE_F, AXLE_R, AXLE_Z, WHEEL = -1.60, 1.60, 0.34, 0.37
ARCH = 0.47
GLASS_TOP = ROOF - 0.14
BACK_DOOR = 0.84                                   # each back door is this wide; a post either side carries the lamps

chassis = part("chassis", (0, 0, FLOOR))
chassis.box((0, 0, (FLOOR + SILL) / 2), (HALF * 2, TAIL - NOSE, SILL - FLOOR), trim)                  # the frame; its top is the load floor
chassis.loft((NOSE, SILL, NOSE_TOP - 0.04, HALF), (SCREEN, SILL, WAIST - 0.02, HALF), paint,
             {"top": inside})                                                                         # engine bay
chassis.box((0, NOSE - 0.006, 0.70), (1.06, 0.02, 0.15), trim)                                        # a low, wide grille
chassis.box((0, (SCREEN + WALL) / 2, (SILL + WAIST) / 2), (HALF * 2 - 0.1, WALL - SCREEN, WAIST - SILL), inside)   # cab floor and sides
# Front seats and the instruments, placed from the driver's seat point (the vehicle file's
# "seat", which is given as [x, height, -y]).
SEAT = (0.42, -0.66, 1.25)
oc.front_seat(chassis, SEAT, seat)
oc.front_seat(chassis, (-SEAT[0], SEAT[1], SEAT[2]), seat)
oc.binnacle(chassis, SEAT, WAIST, inside, dial)
chassis.box((0, WALL + 0.03, (SILL + ROOF) / 2), (HALF * 2 - 0.06, 0.06, ROOF - SILL - 0.08), inside)  # the wall behind the seats
chassis.box((0, (ROOF_F + TAIL) / 2, ROOF - 0.03), (HALF * 2, TAIL - ROOF_F, 0.06), roof_paint)       # roof, one height all the way back
for side in (1, -1):
    x = side * (HALF - 0.04)
    chassis.prism((x, SCREEN + 0.03, WAIST, 0.08, 0.07), (x, ROOF_F + 0.03, ROOF - 0.06, 0.08, 0.07), roof_paint)    # windscreen pillar
    chassis.box((side * 0.79, AXLE_F, 0.59), (0.34, ARCH * 2 + 0.04, 0.58), inside)                                  # wheel wells
    chassis.box((side * 0.79, AXLE_R, 0.59), (0.34, ARCH * 2 + 0.04, 0.58), inside)
    # Front wing, with its arch, up to the cab door.
    wing = [(NOSE, SKIRT), (AXLE_F - ARCH, SKIRT)] + oc.arch(AXLE_F, AXLE_Z, ARCH) + [(DOOR_F, SKIRT), (DOOR_F, WAIST), (SCREEN, WAIST), (NOSE, NOSE_TOP)]
    chassis.plate(side * SKIN, wing, SKIN - HALF, paint, side)
    # The little pane between the windscreen pillar and the door.
    chassis.plate(side * (SKIN - 0.01), [(SCREEN + 0.10, WAIST), (DOOR_F, WAIST), (DOOR_F, GLASS_TOP), (ROOF_F + 0.08, GLASS_TOP)], 0.02, glass, side)
    # The rail over the cab door.
    chassis.box((side * (SKIN - 0.025), (ROOF_F + DOOR_R) / 2, (GLASS_TOP + ROOF) / 2), (0.05, DOOR_R - ROOF_F, ROOF - GLASS_TOP), paint)
    # The load space's side: one flat panel from the cab door to the tail, sill to roof, the rear arch cut out. Dark inside.
    wall = [(DOOR_R, SKIRT), (AXLE_R - ARCH, SKIRT)] + oc.arch(AXLE_R, AXLE_Z, ARCH) + [(TAIL, SKIRT), (TAIL, ROOF), (DOOR_R, ROOF)]
    chassis.plate(side * SKIN, wall, 0.05, paint, side, inner=inside)
    chassis.box((side * (SKIN + 0.006), (DOOR_R + TAIL) / 2, WAIST - 0.10), (0.014, TAIL - DOOR_R - 0.06, 0.07), trim)   # rubbing strip
    # The post at the back corner, which carries the lamp.
    chassis.box((side * (BACK_DOOR + HALF) / 2, TAIL - 0.03, (SILL + ROOF) / 2), (HALF - BACK_DOOR, 0.06, ROOF - SILL), paint)
# The kerb side has a sliding door: its edges and its handle.
for y in (0.02, 1.08):
    chassis.box((-(SKIN + 0.004), y, (SKIRT + ROOF) / 2 + 0.05), (0.010, 0.025, ROOF - SKIRT - 0.30), trim)
chassis.box((-(SKIN + 0.012), 0.16, WAIST - 0.24), (0.024, 0.14, 0.04), trim)

bonnet = part("bonnet", (0, SCREEN - 0.02, WAIST), chassis)                      # hinged at the back edge
bonnet.loft((NOSE + 0.02, NOSE_TOP - 0.04, NOSE_TOP + 0.02, HALF - 0.03), (SCREEN - 0.02, WAIST - 0.02, WAIST + 0.04, HALF - 0.03), paint)

windscreen = part("windscreen", (0, SCREEN, WAIST), chassis)
windscreen.prism((0, SCREEN + 0.03, WAIST, 1.74, 0.03), (0, ROOF_F + 0.02, ROOF - 0.08, 1.74, 0.03), glass)

for side, s in ((1, "l"), (-1, "r")):
    x = side * (HALF + 0.02)
    door = part("door_f" + s, (x, DOOR_F, SILL), chassis)                        # cab door, hinged at its front edge
    door.box((x, (DOOR_F + DOOR_R) / 2, (SKIRT + WAIST) / 2), (0.05, DOOR_R - DOOR_F, WAIST - SKIRT), paint)
    door.box((x - side * 0.01, (DOOR_F + DOOR_R) / 2, (WAIST + GLASS_TOP) / 2), (0.03, DOOR_R - DOOR_F - 0.04, GLASS_TOP - WAIST), glass)
    door.box((side * (SKIN + 0.07), DOOR_F + 0.06, WAIST + 0.16), (0.14, 0.07, 0.24), trim)                # a tall mirror
    door.box((side * (SKIN + 0.008), DOOR_R - 0.14, WAIST - 0.11), (0.02, 0.13, 0.04), trim)              # handle

    back = part("door_b" + s, (side * BACK_DOOR, TAIL, SILL), chassis)           # back door, hinged at its outer edge
    back.box((side * BACK_DOOR / 2, TAIL - 0.03, (SILL + ROOF - 0.06) / 2), (BACK_DOOR - 0.01, 0.06, ROOF - 0.06 - SILL), paint)
    back.box((side * BACK_DOOR / 2, TAIL + 0.005, 1.56), (BACK_DOOR - 0.24, 0.012, 0.50), glass)          # a pane in it
    back.box((side * 0.07, TAIL + 0.012, 1.08), (0.04, 0.02, 0.16), trim)                                 # handle, by the middle

    head = part("headlight_" + s, (side * 0.70, NOSE, 0.86), chassis)
    head.box((side * 0.70, NOSE - 0.02, 0.86), (0.30, 0.05, 0.22), headlight)
    tail = part("taillight_" + s, (side * (BACK_DOOR + HALF) / 2, TAIL, 1.06), chassis)
    tail.box((side * (BACK_DOOR + HALF) / 2, TAIL + 0.02, 1.06), (0.09, 0.05, 0.52), taillight)           # tall and thin, on the corner post

    for end, y in (("f", AXLE_F), ("r", AXLE_R)):
        wheel = part("wheel_" + end + s, (side * 0.85, y, AXLE_Z), chassis)       # origin on the axle
        wheel.wheel((side * 0.85, y, AXLE_Z), WHEEL, 0.25, tyre, hub, sides=10, hub_radius=0.20, outer=side)

bumper_f = part("bumper_f", (0, NOSE - 0.09, 0.50), chassis)
bumper_f.box((0, NOSE - 0.09, 0.50), (2.0, 0.20, 0.24), trim)
bumper_f.box((0, NOSE - 0.195, 0.51), (0.40, 0.012, 0.11), plate)
bumper_r = part("bumper_r", (0, TAIL + 0.08, 0.47), chassis)
bumper_r.box((0, TAIL + 0.08, 0.47), (2.0, 0.18, 0.18), trim)                                             # a step to stand on
bumper_r.box((0, TAIL + 0.175, 0.47), (0.40, 0.012, 0.11), plate)

record = oc.export("van", parts, notes="Third vehicle. Panel van: short nose, upright windscreen, flat sides sill to roof, two back doors hinged at the corners, a sliding door marked on the kerb side. Wheels 0.37 radius.")
oc.preview("van", record["size_m"], shots=(("front", 35, 14), ("back", 215, 14), ("side", 90, 6)))
