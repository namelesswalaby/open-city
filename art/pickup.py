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
import math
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
# The cab's inside (item 281).
dash = oc.mat("dash", "#3b3d41", rough=0.85)          # dark grey grained plastic
dash_pad = oc.mat("dash_pad", "#303236", rough=0.95)  # the padded top
stack = oc.mat("stack", "#46484d", rough=0.7)
black = oc.mat("black", "#131416", rough=0.5)
silver = oc.mat("silver", "#8a8d92", rough=0.35)
chrome = oc.mat("chrome", "#c4c8cc", rough=0.2)
gauge = oc.mat("gauge", "#16181b", rough=0.4)
marking = oc.mat("marking", "#e6e8ea", rough=0.5)     # dial ticks: they glow with the lamps
needle = oc.mat("needle", "#2f7bff", rough=0.4)       # blue needles: they glow too
button = oc.mat("button", "#8c8e92", rough=0.6)
screen = oc.mat("screen", "#1d2a26", rough=0.2)
hazard = oc.mat("hazard", "#b0201a", rough=0.5)
amber = oc.mat("amber", "#d09a30", rough=0.4)
pillar = oc.mat("pillar", "#76767a", rough=0.9)
headliner = oc.mat("headliner", "#8c8b87", rough=0.95)
visor = oc.mat("visor", "#7e7d79", rough=0.95)
grab = oc.mat("grab", "#2c2d30", rough=0.7)
grille = oc.mat("grille", "#1a1b1d", rough=0.9)
mirror = oc.mat("mirror", "#a9b9c6", rough=0.05)
lamp = oc.mat("dome", "#e8e4d8", rough=0.3)
door_panel = oc.mat("door_panel", "#6a6c70", rough=0.85)
door_top = oc.mat("door_top", "#3a3c40", rough=0.85)
lettering = oc.mat("lettering", "#e2e2e2", rough=0.5)
wheel_mat = oc.mat("wheel", "#17171a", rough=0.6)
badge = oc.mat("badge", "#b9bdc2", rough=0.25)
headlight = oc.mat("headlight", "#e8e2c8", rough=0.3)
taillight = oc.mat("taillight", "#8f1410", rough=0.3)
tyre = oc.mat("tyre", "#141414")
hub = oc.mat("hub", "#9a9da3", rough=0.4)
plate = oc.mat("plate", "#e4e0cf", rough=0.6)

parts = []


def part(name, origin, parent=None, lean=0.0):
    p = oc.Part(name, origin, parent, lean)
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
SEAT_FRONT, FOOTWELL = -0.48, 0.82                 # the front of the seats' base, and the footwell's floor ahead of it

chassis = part("chassis", (0, 0, FLOOR))
chassis.box((0, 0, (FLOOR + SILL) / 2), (HALF * 2, TAIL - NOSE, SILL - FLOOR), trim)                  # the frame
chassis.loft((NOSE, SILL, NOSE_TOP - 0.04, HALF), (SCREEN, SILL, WAIST - 0.02, HALF), paint,
             {"top": inside, "front": trim})                                                          # engine bay, grille on the nose
# The cab under the waist: solid under the seats (the drivers have no legs, and from
# outside nothing shows below the glass), a footwell floor ahead of them under the dash.
chassis.box((0, (SEAT_FRONT + CAB) / 2, (SILL + WAIST) / 2), (HALF * 2 - 0.1, CAB - SEAT_FRONT, WAIST - SILL), inside)     # under the seats
chassis.box((0, (SCREEN + SEAT_FRONT) / 2, (SILL + FOOTWELL) / 2), (HALF * 2 - 0.1, SEAT_FRONT - SCREEN, FOOTWELL - SILL), inside)   # footwell floor
# Front seats and the instruments, placed from the driver's seat point (the vehicle file's
# "seat", which is given as [x, height, -y]).
SEAT = (0.40, -0.20, RAIL)
oc.front_seat(chassis, SEAT, seat)
oc.front_seat(chassis, (-SEAT[0], SEAT[1], SEAT[2]), seat)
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

WHEEL_HUB = (SEAT[0], SEAT[1] - 0.44, SEAT[2] + 0.02)     # as art/driver.py's "driver_truck" has it
DASH_FAR, DASH_NEAR, DASH_TOP, DASH_HALF = -0.955, -0.63, 1.21, 0.87
CLUSTER = (0.21, 0.61, -0.800)                            # the binnacle's recess: from x, to x, its back


def dial(p, x, y, z, r, ticks, inner=0, needle_at=-120.0, sweep=240.0):
    """A round gauge on a face looking towards +Y (the driver): a dark face in a silver
    ring, `ticks` marks round the outside over `sweep` degrees, `inner` smaller ones inside
    them (the speedometer's km/h), and a blue needle at `needle_at` (degrees from the top,
    clockwise as the driver sees it)."""
    p.disc((x, y + 0.001, z), r + 0.006, 0.004, silver)
    p.disc((x, y + 0.004, z), r, 0.004, gauge)

    def way(deg):
        a = math.radians(deg)
        return -math.sin(a) + 1e-4, math.cos(a)            # (the driver's right is -X)

    for n, r0, r1, h in ((ticks, 0.76, 0.94, 0.004), (inner, 0.52, 0.62, 0.0025)):
        for i in range(n):
            dx, dz = way(-sweep / 2 + sweep * i / max(1, n - 1))
            p.beam((x + dx * r * r0, y + 0.007, z + dz * r * r0), (x + dx * r * r1, y + 0.007, z + dz * r * r1), 0.002, h, marking)
    dx, dz = way(needle_at)
    p.beam((x - dx * r * 0.12, y + 0.009, z - dz * r * 0.12), (x + dx * r * 0.84, y + 0.009, z + dz * r * 0.84), 0.002, 0.005, needle)
    p.disc((x, y + 0.010, z), r * 0.13, 0.004, black)


def vent(p, x, y, z, r=0.045):
    """A round air vent in a face looking towards +Y: a silver ring, dark inside, two vanes."""
    p.disc((x, y + 0.005, z), r, 0.01, silver)
    p.disc((x, y + 0.007, z), r * 0.82, 0.012, black)
    for dz in (-0.3, 0.3):
        p.beam((x - r * 0.78, y + 0.013, z + dz * r), (x + r * 0.78, y + 0.013, z + dz * r), 0.004, 0.008, stack)


def build_cab(p):
    """Everything inside the cab that is not a seat or a door: the dash, the instruments,
    the centre stack, the pillars' trim and the roof's inside."""
    # The dash: high, deep and flat-topped, room for a cap and papers on it. Three spans
    # across: passenger and middle, the binnacle's recess before the driver, the outer end.
    c0, c1, cback = CLUSTER
    mid, deep = (DASH_FAR + DASH_NEAR) / 2, DASH_NEAR - DASH_FAR
    for x0, x1 in ((-DASH_HALF, c0), (c1, DASH_HALF)):
        cx, w = (x0 + x1) / 2, x1 - x0
        p.box((cx, mid, (FOOTWELL + 1.16) / 2), (w, deep, 1.16 - FOOTWELL), dash)
        p.prism((cx, mid, 1.16, w, deep), (cx, mid - 0.012, DASH_TOP, w, deep - 0.025), dash_pad)
    cx, w = (c0 + c1) / 2, c1 - c0
    p.box((cx, mid, (FOOTWELL + 1.10) / 2), (w, deep, 1.10 - FOOTWELL), dash)              # under the cluster: the column goes in here
    top = 1.29                                                                             # the binnacle's top
    p.prism((cx, (DASH_FAR + cback) / 2, 1.10, w + 0.02, cback - DASH_FAR), (cx, (DASH_FAR + cback) / 2 + 0.03, top, w + 0.02, cback - DASH_FAR - 0.06), dash)   # the hump behind the cluster
    # The cluster, in its hooded binnacle: one big speedometer (miles an hour outside, km/h
    # inside), fuel and temperature above it, blue needles. Low in a deep recess, so that
    # from the driver's eyes it shows through the top half of the wheel.
    p.box((cx, cback - 0.005, (1.07 + top) / 2), (w, 0.01, top - 1.07), black)
    lip = -0.725                                                                           # the hood's edge: the wheel's top passes just in front of it
    for x in (c0 - 0.01, c1 + 0.01):
        p.box((x, (cback + lip) / 2, (1.07 + top) / 2), (0.02, lip - cback, top - 1.07), dash)
    p.box((cx, (cback - 0.01 + lip) / 2, top + 0.012), (w + 0.04, lip - cback + 0.01, 0.024), dash_pad)   # the hood
    sx = SEAT[0]
    dial(p, sx, cback, 1.14, 0.058, 13, inner=11)
    dial(p, sx + 0.066, cback, 1.237, 0.028, 3, needle_at=-20.0, sweep=120.0)      # fuel (on the driver's left)
    dial(p, sx - 0.066, cback, 1.237, 0.028, 3, needle_at=0.0, sweep=120.0)        # temperature
    p.box((sx + 0.02, DASH_NEAR + 0.03, 0.885), (0.56, 0.06, 0.13), dash_pad)      # knee bolster, under the wheel's rim
    # The centre stack, wide and upright.
    f = DASH_NEAR + 0.025
    p.box((0, DASH_NEAR + 0.0125, 1.02), (0.38, 0.025, 0.30), stack)
    p.box((0.03, f + 0.006, 1.15), (0.035, 0.012, 0.024), hazard)                 # hazard switch
    p.box((-0.05, f + 0.004, 1.15), (0.05, 0.008, 0.014), amber)                  # passenger airbag light
    for side in (1, -1):
        vent(p, side * 0.14, f, 1.10)                                              # two round vents, one each side
    p.box((0, f + 0.004, 1.035), (0.18, 0.008, 0.10), black)                       # the radio
    p.box((0, f + 0.009, 1.065), (0.11, 0.004, 0.03), screen)
    for side in (1, -1):
        p.box((side * 0.073, f + 0.011, 1.065), (0.02, 0.008, 0.02), button)       # menu and seek
        p.box((side * 0.03, f + 0.011, 1.005), (0.032, 0.008, 0.012), button)      # seek down, seek up
    for i in range(6):
        p.box((-0.075 + 0.03 * i, f + 0.011, 1.035), (0.022, 0.008, 0.014), button)   # presets 1 to 6
    p.disc((0.04, f + 0.012, 0.945), 0.026, 0.024, black, cap=silver)              # the big tune knob
    p.disc((-0.05, f + 0.009, 0.945), 0.015, 0.018, black)                         # volume
    p.disc((0, f + 0.002, 0.895), 0.016, 0.004, silver)                            # 12 V socket
    p.disc((0, f + 0.004, 0.895), 0.011, 0.004, black)
    # The passenger's side: a flat airbag panel, a glovebox, a vent at the outer end; and
    # the driver's outer vent.
    p.box((-0.50, DASH_NEAR + 0.006, 1.13), (0.52, 0.012, 0.10), dash_pad)
    p.box((-0.50, DASH_NEAR + 0.006, 0.97), (0.46, 0.012, 0.15), stack)
    vent(p, -0.79, DASH_NEAR, 1.11)
    vent(p, 0.79, DASH_NEAR, 1.11)
    # Pedals.
    p.box((sx - 0.06, -0.80, FOOTWELL + 0.09), (0.09, 0.02, 0.07), black)
    p.box((sx + 0.12, -0.82, FOOTWELL + 0.10), (0.05, 0.02, 0.11), black)
    # The pillars: thick, trimmed in grey, a grab handle moulded into the front one and a
    # round speaker grille low on it.
    for side in (1, -1):
        a = (side * 0.83, SCREEN + 0.10, WAIST + 0.10)
        b = (side * 0.74, ROOF_F + 0.08, ROOF - 0.08)
        p.prism((a[0], a[1], a[2], 0.10, 0.13), (b[0], b[1], b[2], 0.09, 0.11), pillar)

        def at(t, out, back):
            return (a[0] + (b[0] - a[0]) * t - side * out, a[1] + (b[1] - a[1]) * t + back, a[2] + (b[2] - a[2]) * t)

        p.beam(at(0.40, 0.08, 0.03), at(0.78, 0.08, 0.03), 0.03, 0.03, grab)
        for t in (0.40, 0.78):
            p.beam(at(t, 0.03, 0.02), at(t, 0.08, 0.03), 0.03, 0.025, grab)
        p.disc((side * 0.775, SCREEN + 0.17, WAIST + 0.17), 0.034, 0.012, grille, axis="x")
        p.prism((side * 0.86, CAB - 0.11, WAIST, 0.10, 0.12), (side * 0.79, ROOF_R - 0.09, ROOF - 0.08, 0.09, 0.10), pillar)   # the rear pillar
    # Overhead: the headliner, a dome light, sun visors (the passenger's down, its mirror
    # showing) and a wide rear-view mirror on a stalk.
    p.box((0, (ROOF_F + ROOF_R) / 2, ROOF - 0.075), (1.62, ROOF_R - ROOF_F + 0.02, 0.03), headliner)
    p.box((0, 0.0, ROOF - 0.097), (0.16, 0.09, 0.016), lamp)
    p.box((sx + 0.02, ROOF_F + 0.11, ROOF - 0.105), (0.56, 0.17, 0.025), visor)
    p.beam((-0.70, ROOF_F + 0.09, ROOF - 0.10), (-0.14, ROOF_F + 0.09, ROOF - 0.10), 0.012, 0.012, grab)
    p.box((-0.42, ROOF_F + 0.09, ROOF - 0.18), (0.56, 0.025, 0.16), visor)
    p.box((-0.42, ROOF_F + 0.104, ROOF - 0.185), (0.22, 0.004, 0.07), mirror)
    p.beam((0, ROOF_F + 0.05, ROOF - 0.09), (0, ROOF_F + 0.08, ROOF - 0.13), 0.02, 0.02, grab)
    p.box((0, ROOF_F + 0.09, ROOF - 0.155), (0.29, 0.035, 0.075), grab)
    p.box((0, ROOF_F + 0.109, ROOF - 0.155), (0.27, 0.004, 0.06), mirror)


# The cab, inside (item 281, from walaby's photos of a full-size truck's cab; nothing of
# its maker): its own part, "cab", which the figure file draws only up close (its "near"),
# so a pickup further off shows the dark box under it and nothing more.
cab = part("cab", (0, -0.40, WAIST), chassis)
build_cab(cab)
# The wheel seen when nobody drives: the driver model brings its own, which turns, and
# the game hides this one while it is there (core/vehicle.gd, "steering_wheel").
steering = part("steering_wheel", WHEEL_HUB, chassis, lean=-70.0)
oc.truck_wheel(steering, WHEEL_HUB, 0.19, wheel_mat, badge)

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
    # A big square mirror on an arm, its glass to the back; "objects in mirror are closer
    # than they appear" on the passenger's, as two pale lines (the models have no text).
    door.beam((side * (SKIN + 0.01), y0 + 0.10, WAIST + 0.05), (side * (SKIN + 0.09), y0 + 0.12, WAIST + 0.07), 0.04, 0.03, trim)
    door.box((side * (SKIN + 0.165), y0 + 0.12, WAIST + 0.15), (0.17, 0.08, 0.25), trim)
    door.box((side * (SKIN + 0.165), y0 + 0.161, WAIST + 0.15), (0.15, 0.004, 0.23), mirror)
    if side == -1:
        for dz, w in ((0.058, 0.11), (0.046, 0.08)):
            door.box((side * (SKIN + 0.165), y0 + 0.164, WAIST + dz), (w, 0.003, 0.006), lettering)
    # Inside: a grey panel with a darker top, an armrest with the window switches, a
    # chrome pull handle in a dark recess.
    door.box((side * 0.895, (y0 + y1) / 2, 0.95), (0.04, y1 - y0 - 0.06, 0.26), door_panel)
    door.box((side * 0.89, (y0 + y1) / 2, 1.10), (0.05, y1 - y0 - 0.06, 0.05), door_top)
    door.box((side * 0.85, -0.265, 0.96), (0.07, 0.63, 0.045), door_top)
    for y in (-0.50, -0.45):
        door.box((side * 0.85, y, 0.987), (0.03, 0.025, 0.01), black)
    door.box((side * 0.873, -0.62, 1.03), (0.004, 0.13, 0.05), black)
    door.box((side * 0.868, -0.62, 1.03), (0.008, 0.09, 0.016), chrome)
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


def look_inside():
    """Two more pictures, of the cab's inside (item 281), with the glass taken away (the
    studio renderer draws it solid): art/data/pickup_seat.png, from the driver's eyes
    (art/driver.py's head: 0.42 above the seat point and 0.10 ahead), and
    pickup_window.png, through the passenger's window. Made after the model is written."""
    import bmesh
    import bpy
    import mathutils
    for obj in bpy.data.objects:
        if obj.type != "MESH":
            continue
        slots = [i for i, m in enumerate(obj.data.materials) if m is not None and m.name == "glass"]
        if slots:
            bm = bmesh.new()
            bm.from_mesh(obj.data)
            bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index in slots], context="FACES")
            bm.to_mesh(obj.data)
            bm.free()
    scene = bpy.context.scene
    scene.render.resolution_x, scene.render.resolution_y = 800, 500
    cam_data = bpy.data.cameras.new("InsideCam")
    cam = bpy.data.objects.new("InsideCam", cam_data)
    scene.collection.objects.link(cam)
    scene.camera = cam
    eye = mathutils.Vector((SEAT[0], SEAT[1] - 0.10, SEAT[2] + 0.42))
    cam_data.sensor_fit = "VERTICAL"
    for label, at, target, fov in (("seat", eye, eye + mathutils.Vector((0.0, -1.0, -0.14)), 75),           # the game's seat view: 75 degrees high, 0.14 down
                                   ("seat_down", eye, eye + mathutils.Vector((-0.05, -1.0, -0.6)), 75),
                                   ("window",mathutils.Vector((-2.2, -0.55, 1.75)), mathutils.Vector((0.15, -0.70, 1.15)), 40)):
        cam_data.angle_y = math.radians(fov)
        cam.location = at
        cam.rotation_euler = (target - at).to_track_quat("-Z", "Y").to_euler()
        scene.render.filepath = os.path.join(oc.ROOT, "art", "data", "pickup_%s.png" % label)
        bpy.ops.render.render(write_still=True)


look_inside()
