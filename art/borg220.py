"""The Borg 220 (the PC's item 378): Borg's full-size pickup, 5.9 m long over the bumpers, 2.0 m
wide without its mirrors, 1.9 m tall, 3.7 m between the axles. An extended cab: two full front
doors hinged at the front, and two small rear doors hinged at the back that open against them
with no pillar between; a short bed, 2 m inside. Inspired by walaby's own truck (2026-12-09,
afternoon), never a copy of it: no other maker's badge, name, lettering or grille.

Front: a big upright grille in a heavy surround, barred like a portcullis (Borg's own pattern:
a borg is a stronghold), the badge in its middle; tall headlamps either side with amber corner
lamps; round fog lamps low in a black bumper; a raised bulge down the middle of the bonnet.
Big black towing mirrors, a whip aerial on the right front wing. Side: black flares round the
arches, black lower trim, a chrome tube running board under the doors, six-spoke two-tone
wheels (silver faces, dark pockets) on road tyres, "220" on the front wings and a "4x4" decal on
the bed sides behind the rear wheels. Back: tall upright red lamps with a clear band, a third
brake lamp over the cab's rear window, the tailgate with its handle and the badge in the middle,
"220" on the left and a fuel badge on the right, a tow hitch with a ball.

Inside: the Pickup's cab (item 281), the very same dash, wheel and trim, read from art/pickup.py
and stood in this taller, longer cab; a folding bench behind the front seats.

Run with:  python art/build.py borg220
Writes mods/base/models/borg_220.glb, art/data/borg_220.json and its pictures.

The front is at -Y here (the game's +Z). +X is the truck's left. The game stands the wheels on
the ground with the axles 0.34 above the model's zero: wheels of 0.40 put the zero 6 cm above
the road. Sizes match mods/base/vehicles/borg_220.json's boxes: the bed floor at 0.88, the bed
1.72 wide inside and 1.98 long.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
import oc_build as oc
import borg_badge

oc.reset()

paint = oc.mat("paint", "#0b0c0f", rough=0.18)        # walaby's: deep gloss black (the vehicle file's colour wins in the game)
roof_paint = oc.mat("roof", "#0b0c0f", rough=0.18)
glass = oc.mat("glass", "#8fb4c8", rough=0.1)
trim = oc.mat("trim", "#1b1c1f", rough=0.75)          # black plastic: bumpers, flares, lower trim, mirrors
inside = oc.mat("interior", "#1d1d20")
seat = oc.mat("seat", "#3d3b40")
chrome = oc.mat("chrome", "#c4c8cc", rough=0.2)
grille = oc.mat("grille", "#1a1b1d", rough=0.9)
headlight = oc.mat("headlight", "#e8e2c8", rough=0.3)
amber = oc.mat("amber", "#d09a30", rough=0.4)
taillight = oc.mat("taillight", "#8f1410", rough=0.3)
clear = oc.mat("clear_lens", "#d8d6d0", rough=0.2)    # the tail lamps' clear band (reversing)
tyre = oc.mat("tyre", "#141414")
hub = oc.mat("hub", "#b9bdc2", rough=0.3)             # the wheels' silver faces
pocket = oc.mat("pocket", "#2c2e33", rough=0.5)       # and their dark pockets
plate = oc.mat("plate", "#e4e0cf", rough=0.6)
decal = oc.mat("decal", "#6d7178", rough=0.5)         # the bed side's trim decal
lettering = oc.mat("lettering", borg_badge.colours()["letter"], rough=0.25)
mirror = oc.mat("mirror", "#a9b9c6", rough=0.05)
door_panel = oc.mat("door_panel", "#6a6c70", rough=0.85)
door_top = oc.mat("door_top", "#3a3c40", rough=0.85)
# The Pickup's cab materials, by the same roles (art/pickup.py), so that its inside looks and
# glows the same here (the vehicle file's "cabin_lights" names "needle" and "marking").
dash = oc.mat("dash", "#3b3d41", rough=0.85)
dash_pad = oc.mat("dash_pad", "#303236", rough=0.95)
stack = oc.mat("stack", "#46484d", rough=0.7)
black = oc.mat("black", "#131416", rough=0.5)
silver = oc.mat("silver", "#8a8d92", rough=0.35)
gauge = oc.mat("gauge", "#16181b", rough=0.4)
marking = oc.mat("marking", "#e6e8ea", rough=0.5)
needle = oc.mat("needle", "#2f7bff", rough=0.4)
button = oc.mat("button", "#8c8e92", rough=0.6)
screen = oc.mat("screen", "#1d2a26", rough=0.2)
hazard = oc.mat("hazard", "#b0201a", rough=0.5)
pillar = oc.mat("pillar", "#76767a", rough=0.9)
headliner = oc.mat("headliner", "#8c8b87", rough=0.95)
visor = oc.mat("visor", "#7e7d79", rough=0.95)
grab = oc.mat("grab", "#2c2d30", rough=0.7)
lamp = oc.mat("dome", "#e8e4d8", rough=0.3)
wheel_mat = oc.mat("wheel", "#17171a", rough=0.6)
BADGE = borg_badge.materials(oc)

parts = []


def part(name, origin, parent=None, lean=0.0):
    p = oc.Part(name, origin, parent, lean)
    parts.append(p)
    return p


class Moved(oc.Part):
    """A part whose geometry is given in another frame and moved by `by` (x, y, z): the
    Pickup's cab, measured round the Pickup's own seat, stood round this one's."""

    def __init__(self, name, origin, parent, by):
        super().__init__(name, origin, parent)
        self.by = by

    def _v(self, x, y, z):
        return super()._v(x + self.by[0], y + self.by[1], z + self.by[2])


# Heights (m): underside, panels' bottom edge, frame top, bed floor, waist, bed rail, nose, roof.
FLOOR, SKIRT, SILL, BED, WAIST, RAIL, NOSE_TOP, ROOF = 0.32, 0.44, 0.74, 0.88, 1.18, 1.24, 1.15, 1.84
# Along the truck (front is negative): nose, base of the windscreen, the doors' meeting, back of the cab, tail.
NOSE, SCREEN, SPLIT, CAB, TAIL = -2.74, -0.95, 0.24, 1.00, 2.98
ROOF_F, ROOF_R = -0.45, 0.95
HALF, SKIN, BED_HALF = 0.98, 1.00, 0.86
AXLE_F, AXLE_R, AXLE_Z, WHEEL, ARCH = -1.85, 1.85, 0.34, 0.40, 0.50
TRACK_X = 0.86
# The Pickup's cab, moved: its windscreen base (-1.05) to this one's, its waist (1.10) to this one's.
BY = (0.0, SCREEN - (-1.05), WAIST - 1.10)
SEAT = (0.40, -0.20 + BY[1], 1.14 + BY[2])               # the vehicle file's "seat" is [x, height, -y]: [0.4, 1.22, 0.1]
SEAT_FRONT, FOOTWELL = -0.48 + BY[1], 0.82 + BY[2]

chassis = part("chassis", (0, 0, FLOOR))
chassis.box((0, (NOSE + TAIL) / 2, (FLOOR + SILL) / 2), (HALF * 2, TAIL - NOSE, SILL - FLOOR), trim)      # the frame
chassis.loft((NOSE, SILL, NOSE_TOP - 0.03, HALF), (SCREEN, SILL, WAIST - 0.02, HALF), paint, {"top": inside, "front": grille})   # engine bay
chassis.box((0, (SEAT_FRONT + CAB) / 2, (SILL + WAIST) / 2), (HALF * 2 - 0.1, CAB - SEAT_FRONT, WAIST - SILL), inside)     # under the seats
chassis.box((0, (SCREEN + SEAT_FRONT) / 2, (SILL + FOOTWELL) / 2), (HALF * 2 - 0.1, SEAT_FRONT - SCREEN, FOOTWELL - SILL), inside)
oc.front_seat(chassis, SEAT, seat)
oc.front_seat(chassis, (-SEAT[0], SEAT[1], SEAT[2]), seat)
# The folding bench behind them, along the cab's back wall.
chassis.box((0, CAB - 0.30, WAIST - 0.02), (1.70, 0.40, 0.10), seat)
chassis.box((0, CAB - 0.13, WAIST + 0.28), (1.70, 0.08, 0.52), seat)
chassis.box((0, CAB - 0.04, (SILL + RAIL) / 2), (HALF * 2, 0.08, RAIL - SILL), paint)                       # the cab's back wall
chassis.box((0, (ROOF_F + ROOF_R) / 2, ROOF - 0.03), (1.80, ROOF_R - ROOF_F, 0.06), roof_paint)              # roof
chassis.box((0, (CAB + TAIL) / 2, (SILL + BED) / 2), (BED_HALF * 2, TAIL - CAB, BED - SILL), trim)          # bed floor
# The third brake lamp, over the rear window.
chassis.box((0, ROOF_R + 0.005, ROOF - 0.04), (0.36, 0.04, 0.05), taillight)
for side in (1, -1):
    x0, x1 = side * (HALF - 0.04), side * 0.86
    chassis.prism((x0, SCREEN + 0.03, WAIST, 0.08, 0.08), (x1, ROOF_F + 0.03, ROOF - 0.06, 0.07, 0.07), roof_paint)   # windscreen pillar
    chassis.prism((x0, CAB - 0.06, WAIST, 0.08, 0.12), (x1, ROOF_R - 0.06, ROOF - 0.06, 0.07, 0.12), roof_paint)     # the cab's back pillar
    chassis.box((side * 0.80, AXLE_F, 0.64), (0.36, ARCH * 2 + 0.04, 0.62), inside)                                 # wheel wells
    chassis.box((side * 0.80, AXLE_R, 0.61), (0.36, ARCH * 2 + 0.04, 0.54), inside)
    wing = [(NOSE, SKIRT), (AXLE_F - ARCH, SKIRT)] + oc.arch(AXLE_F, AXLE_Z, ARCH) + [(SCREEN + 0.02, SKIRT), (SCREEN + 0.02, WAIST), (NOSE, NOSE_TOP)]
    chassis.plate(side * SKIN, wing, SKIN - HALF + 0.02, paint, side)
    wall = [(CAB, SKIRT), (AXLE_R - ARCH, SKIRT)] + oc.arch(AXLE_R, AXLE_Z, ARCH) + [(TAIL, SKIRT), (TAIL, RAIL), (CAB, RAIL)]
    chassis.plate(side * SKIN, wall, SKIN - BED_HALF, paint, side)
    chassis.box((side * (BED_HALF + SKIN) / 2, (CAB + TAIL) / 2, RAIL + 0.015), (SKIN - BED_HALF + 0.03, TAIL - CAB, 0.03), trim)   # rail cap
    # Black flares round both arches, and the lower trim along the wing and the bed side.
    for ax in (AXLE_F, AXLE_R):
        ring = oc.arch(ax, AXLE_Z, ARCH + 0.09, steps=8)[::-1] + oc.arch(ax, AXLE_Z, ARCH, steps=8)
        chassis.plate(side * (SKIN + 0.05), ring, 0.06, trim, side)
    chassis.box((side * (SKIN + 0.012), (NOSE + AXLE_F - ARCH - 0.09) / 2, SKIRT + 0.06), (0.025, AXLE_F - ARCH - 0.09 - NOSE, 0.12), trim)
    chassis.box((side * (SKIN + 0.012), (AXLE_F + ARCH + 0.09 + SCREEN + 0.02) / 2, SKIRT + 0.06), (0.025, SCREEN + 0.02 - AXLE_F - ARCH - 0.09, 0.12), trim)
    chassis.box((side * (SKIN + 0.012), (CAB + AXLE_R - ARCH - 0.09) / 2, SKIRT + 0.06), (0.025, AXLE_R - ARCH - 0.09 - CAB, 0.12), trim)
    chassis.box((side * (SKIN + 0.012), (AXLE_R + ARCH + 0.09 + TAIL) / 2, SKIRT + 0.06), (0.025, TAIL - AXLE_R - ARCH - 0.09, 0.12), trim)
    # The chrome tube running board, on two brackets from the frame.
    chassis.beam((side * 1.04, SCREEN + 0.12, 0.40), (side * 1.04, CAB - 0.12, 0.40), 0.07, 0.07, chrome)
    for y in (SCREEN + 0.30, CAB - 0.30):
        chassis.beam((side * 0.92, y, 0.42), (side * 1.02, y, 0.40), 0.05, 0.04, trim)
    # "220" on the front wing, behind the arch; the "4x4" decal on the bed side behind the rear wheel.
    right = (0, 1, 0) if side == 1 else (0, -1, 0)
    normal = "x+" if side == 1 else "x-"
    borg_badge.letters(chassis, "220", (side * SKIN, SCREEN - 0.36, 0.86), right, 0.055, lettering, normal)
    chassis.box((side * (SKIN + 0.002), 2.62, 0.74), (0.004, 0.52, 0.035), decal)
    chassis.box((side * (SKIN + 0.002), 2.62, 0.95), (0.004, 0.52, 0.035), decal)
    borg_badge.letters(chassis, "4x4", (side * (SKIN + 0.003), 2.62, 0.845), right, 0.11, decal, normal, stroke=0.2)
# The whip aerial, on the right front wing.
chassis.beam((-0.90, SCREEN - 0.25, NOSE_TOP + 0.02), (-0.92, SCREEN - 0.20, NOSE_TOP + 0.85), 0.012, 0.012, black, end_width=0.004, end_height=0.004)

# The cab, inside: art/pickup.py's own, read from it and stood here by Moved. Only the lines from
# WHEEL_HUB to the end of build_cab are run, in a namespace of this truck's materials and of the
# Pickup's measures where its cab was measured from them; CAB and ROOF_R are this cab's, moved
# back, so its rear pillars' trim and headliner reach the back of this longer cab.
with open(os.path.join(HERE, "pickup.py"), encoding="utf-8") as f:
    src = f.read()
src = src[src.index("WHEEL_HUB = "):src.index("# The cab, inside (item 281")]
cab_ns = {"math": math, "oc": oc,
          "dash": dash, "dash_pad": dash_pad, "stack": stack, "black": black, "silver": silver, "chrome": chrome,
          "gauge": gauge, "marking": marking, "needle": needle, "button": button, "screen": screen, "hazard": hazard,
          "amber": amber, "pillar": pillar, "headliner": headliner, "visor": visor, "grab": grab, "grille": grille,
          "mirror": mirror, "lamp": lamp,
          "SEAT": (0.40, -0.20, 1.14), "SCREEN": -1.05, "WAIST": 1.10, "RAIL": 1.14, "ROOF": 1.76, "ROOF_F": ROOF_F - BY[1],
          "ROOF_R": ROOF_R - BY[1], "CAB": CAB - BY[1], "FOOTWELL": 0.82}
exec(compile(src, "pickup.py (the cab)", "exec"), cab_ns)
cab = Moved("cab", (0, -0.30, WAIST), chassis, BY)
parts.append(cab)
cab_ns["build_cab"](cab)
WHEEL_HUB = (SEAT[0], SEAT[1] - 0.44, SEAT[2] + 0.02)
steering = part("steering_wheel", WHEEL_HUB, chassis, lean=-70.0)
oc.truck_wheel(steering, WHEEL_HUB, 0.19, wheel_mat, BADGE["steel"])

# The bonnet, hinged at its back edge, with the raised bulge down its middle.
bonnet = part("bonnet", (0, SCREEN - 0.02, WAIST), chassis)
bonnet.loft((NOSE + 0.02, NOSE_TOP - 0.03, NOSE_TOP + 0.02, HALF - 0.03), (SCREEN - 0.02, WAIST - 0.02, WAIST + 0.03, HALF - 0.03), paint)
bonnet.loft((NOSE + 0.12, NOSE_TOP + 0.02, NOSE_TOP + 0.055, 0.30), (SCREEN - 0.10, WAIST + 0.03, WAIST + 0.065, 0.26), paint)

windscreen = part("windscreen", (0, SCREEN, WAIST), chassis)
windscreen.prism((0, SCREEN + 0.03, WAIST, 1.76, 0.03), (0, ROOF_F + 0.02, ROOF - 0.06, 1.64, 0.03), glass)
rear_window = part("rear_window", (0, CAB, WAIST), chassis)
rear_window.prism((0, CAB - 0.05, RAIL, 1.56, 0.03), (0, ROOF_R - 0.03, ROOF - 0.10, 1.50, 0.03), glass)

# The grille: a heavy chrome surround, barred like a portcullis, the badge in its middle.
grille_p = part("grille", (0, NOSE, 0.88), chassis)
GX, GZ0, GZ1 = 0.56, 0.66, 1.10
gy = NOSE - 0.03
grille_p.box((0, gy + 0.02, (GZ0 + GZ1) / 2), (GX * 2, 0.04, GZ1 - GZ0), grille)
for a, b in (((-GX, GZ1), (GX, GZ1)), ((-GX, GZ0), (GX, GZ0))):
    grille_p.beam((a[0] - 0.06, gy, a[1]), (b[0] + 0.06, gy, b[1]), 0.07, 0.10, chrome)
for s in (-1, 1):
    grille_p.beam((s * GX, gy, GZ0), (s * GX, gy, GZ1), 0.10, 0.07, chrome)
for i in range(1, 8):                                    # the portcullis's uprights, pointed at the foot
    x = -GX + 2 * GX * i / 8
    grille_p.beam((x, gy + 0.005, GZ0 + 0.06), (x, gy + 0.005, GZ1 - 0.04), 0.03, 0.03, trim)
    grille_p.prism((x, gy + 0.005, GZ0 + 0.025, 0.002, 0.02), (x, gy + 0.005, GZ0 + 0.06, 0.03, 0.03), trim)
for z in (0.80, 0.95):                                   # and its two cross bars
    grille_p.beam((-GX + 0.04, gy, z), (GX - 0.04, gy, z), 0.035, 0.04, trim)
grille_p.box((0, gy - 0.01, 0.88), (0.30, 0.03, 0.26), trim)                   # the badge's seat
borg_badge.badge(grille_p, (0, gy - 0.025, 0.88), 0.22, BADGE, face=-1)

tailgate = part("tailgate", (0, TAIL, BED), chassis)                             # hinged along its bottom edge
tailgate.box((0, TAIL - 0.03, (BED + RAIL) / 2), (BED_HALF * 2, 0.06, RAIL - BED), paint)
tailgate.box((0, TAIL + 0.008, RAIL - 0.07), (0.20, 0.02, 0.05), trim)                     # the handle's bezel
tailgate.box((0, TAIL + 0.014, RAIL - 0.075), (0.14, 0.012, 0.025), chrome)                # the handle
borg_badge.badge(tailgate, (0, TAIL, 1.03), 0.16, BADGE, face=1)
borg_badge.letters(tailgate, "220", (0.55, TAIL, 1.03), (-1, 0, 0), 0.06, lettering, "y+")
borg_badge.letters(tailgate, "fuel", (-0.58, TAIL, 1.03), (-1, 0, 0), 0.07, lettering, "y+")

for side, s in ((1, "l"), (-1, "r")):
    x = side * (HALF + 0.02)
    # The front door, hinged at its front edge.
    y0, y1 = SCREEN + 0.02, SPLIT - 0.005
    door = part("door_f" + s, (x, y0, SILL), chassis)
    door.box((x, (y0 + y1) / 2, (SKIRT + WAIST) / 2), (0.05, y1 - y0, WAIST - SKIRT), paint)
    door.box((side * (SKIN + 0.012), (y0 + y1) / 2, SKIRT + 0.06), (0.025, y1 - y0, 0.12), trim)          # lower trim
    door.box((side * (SKIN + 0.008), y1 - 0.18, WAIST - 0.12), (0.02, 0.15, 0.045), trim)                  # handle
    door.prism((x - side * 0.01, (y0 + y1) / 2 + 0.12, WAIST, 0.03, y1 - y0 - 0.30),
               (side * 0.88, (ROOF_F + 0.10 + SPLIT) / 2, ROOF - 0.08, 0.03, SPLIT - ROOF_F - 0.14), glass)
    door.box((side * 0.93, (y0 + y1) / 2, 0.98), (0.04, y1 - y0 - 0.06, 0.30), door_panel)
    door.box((side * 0.925, (y0 + y1) / 2, 1.15), (0.05, y1 - y0 - 0.06, 0.05), door_top)
    # The towing mirror: two arms out from the door's front corner, a tall black head.
    for z in (WAIST + 0.02, WAIST + 0.20):
        door.beam((side * (SKIN + 0.01), y0 + 0.12, z), (side * (SKIN + 0.20), y0 + 0.16, z), 0.04, 0.03, trim)
    door.box((side * (SKIN + 0.27), y0 + 0.16, WAIST + 0.12), (0.16, 0.10, 0.36), trim)
    door.box((side * (SKIN + 0.27), y0 + 0.212, WAIST + 0.12), (0.14, 0.004, 0.33), mirror)
    # The small rear door, hinged at its back edge; no pillar between it and the front one.
    y2, y3 = SPLIT + 0.005, CAB - 0.08
    rdoor = part("door_r" + s, (x, y3, SILL), chassis)
    rdoor.box((x, (y2 + y3) / 2, (SKIRT + WAIST) / 2), (0.05, y3 - y2, WAIST - SKIRT), paint)
    rdoor.box((side * (SKIN + 0.012), (y2 + y3) / 2, SKIRT + 0.06), (0.025, y3 - y2, 0.12), trim)
    rdoor.box((side * 0.93, (y2 + y3) / 2, 0.98), (0.04, y3 - y2 - 0.06, 0.30), door_panel)
    rdoor.prism((x - side * 0.01, (y2 + y3) / 2, WAIST, 0.03, y3 - y2 - 0.06),
                (side * 0.88, (y2 + ROOF_R - 0.06) / 2, ROOF - 0.08, 0.03, ROOF_R - 0.06 - y2 - 0.06), glass)
    chassis.box((side * (SKIN - 0.0225), (y3 + CAB) / 2, (SKIRT + RAIL) / 2), (0.045, CAB - y3, RAIL - SKIRT), paint)   # the strip of cab side behind it

    # Tall headlamps with an amber corner lamp round the wing.
    head = part("headlight_" + s, (side * 0.78, NOSE, 0.95), chassis)
    head.box((side * 0.78, NOSE - 0.02, 0.97), (0.34, 0.05, 0.24), headlight)
    head.box((side * 0.78, NOSE - 0.005, 0.83), (0.34, 0.03, 0.05), trim)
    head.box((side * 0.975, NOSE + 0.07, 0.90), (0.05, 0.16, 0.12), amber)
    # Tall upright tail lamps: red, a clear band across the middle.
    tail = part("taillight_" + s, (side * 0.935, TAIL, 1.0), chassis)
    tail.box((side * 0.935, TAIL + 0.02, 1.10), (0.12, 0.05, 0.22), taillight)
    tail.box((side * 0.935, TAIL + 0.02, 0.96), (0.12, 0.05, 0.06), clear)
    tail.box((side * 0.935, TAIL + 0.02, 0.84), (0.12, 0.05, 0.18), taillight)

    for end, y in (("f", AXLE_F), ("r", AXLE_R)):
        cx = side * TRACK_X
        wheel = part("wheel_" + end + s, (cx, y, AXLE_Z), chassis)
        wheel.wheel((cx, y, AXLE_Z), WHEEL, 0.28, tyre, pocket, sides=14, hub_radius=0.27, outer=side)
        face = cx + side * 0.142
        wheel.disc((face, y, AXLE_Z), 0.27, 0.01, hub, axis="x", sides=14)                       # the rim's silver lip
        wheel.disc((face + side * 0.004, y, AXLE_Z), 0.235, 0.01, pocket, axis="x", sides=14)     # dark inside it
        for k in range(6):                                                                        # six silver spokes
            a = math.tau * k / 6
            wheel.beam((face + side * 0.01, y + math.cos(a) * 0.05, AXLE_Z + math.sin(a) * 0.05),
                       (face + side * 0.01, y + math.cos(a) * 0.24, AXLE_Z + math.sin(a) * 0.24), 0.02, 0.06, hub, end_height=0.075)
        wheel.disc((face + side * 0.016, y, AXLE_Z), 0.065, 0.02, hub, axis="x", sides=10)       # the cap
        wheel.disc((face + side * 0.028, y, AXLE_Z), 0.03, 0.006, BADGE["field"], axis="x", sides=8)

bumper_f = part("bumper_f", (0, NOSE - 0.08, 0.52), chassis)
bumper_f.box((0, NOSE - 0.06, 0.55), (2.02, 0.16, 0.30), trim)
bumper_f.box((0, NOSE - 0.03, 0.44), (1.80, 0.16, 0.10), trim)                       # its lower lip
bumper_f.box((0, NOSE - 0.145, 0.57), (0.40, 0.012, 0.11), plate)
for s in (-1, 1):
    bumper_f.disc((s * 0.72, NOSE - 0.145, 0.55), 0.065, 0.02, chrome, axis="y", sides=14)     # round fog lamps
    bumper_f.disc((s * 0.72, NOSE - 0.152, 0.55), 0.052, 0.01, headlight, axis="y", sides=14)
bumper_r = part("bumper_r", (0, TAIL + 0.07, 0.52), chassis)
bumper_r.box((0, TAIL + 0.07, 0.56), (2.0, 0.14, 0.20), trim)
bumper_r.box((0, TAIL + 0.145, 0.58), (0.40, 0.012, 0.11), plate)
bumper_r.box((0, TAIL + 0.14, 0.42), (0.07, 0.10, 0.07), chrome)                    # the hitch's receiver
bumper_r.box((0, TAIL + 0.22, 0.42), (0.06, 0.16, 0.05), chrome)                    # the draw bar
bumper_r.beam((0, TAIL + 0.27, 0.44), (0, TAIL + 0.27, 0.48), 0.025, 0.025, chrome)
bumper_r.disc((0, TAIL + 0.27, 0.51), 0.025, 0.05, chrome, axis="z", sides=10)        # and its ball

record = oc.export("borg_220", parts, notes="The Borg 220 (item 378): a full-size pickup, extended cab with rear doors hinged at the back, a 2 m bed with its floor at 0.88. Wheels 0.40: the body rides 6 cm above the model's zero. The cab inside is art/pickup.py's.")
oc.preview("borg_220", record["size_m"], shots=(("front", 25, 10), ("side", 90, 4), ("back", 205, 12), ("top", 30, 50)))
