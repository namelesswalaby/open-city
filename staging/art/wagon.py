"""A five-door family station wagon / estate car, 4.66 m long: long square roof with roof-rack
rails, third side cargo windows behind the rear doors, faux-woodgrain or dark side-panel belt,
and a top-hinged rear tailgate with glass.

Run with: python art/build.py wagon
Writes mods/base/models/wagon.glb, art/data/wagon.json and front/back previews.

Conventions match art/sedan.py:
- Front is at -Y (the game's +Z). +X is the car's left.
- Axles at z = 0.34 above zero, 0.34 m wheels, 2.76 m wheelbase (axles at +/-1.38 m), 1.62 m track.
- 19 separate parts so doors, bonnet, tailgate, bumpers, glass, lamps and wheels detach cleanly.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc

oc.reset()

paint = oc.mat("paint", "#3f5e4d", rough=0.48)       # classic forest green (tinted per traffic car)
roof_paint = oc.mat("roof", "#3f5e4d", rough=0.48)
panel = oc.mat("stripe", "#7a5330", rough=0.62)      # woodgrain / contrast side trim band
glass = oc.mat("glass", "#8fb4c8", rough=0.10)
trim = oc.mat("trim", "#26282b", rough=0.72)
chrome = oc.mat("chrome", "#bfc4c9", rough=0.25)
inside = oc.mat("interior", "#1d1d20")
seat = oc.mat("seat", "#4a4339")
dial = oc.mat("dial", "#cfc8ae", rough=0.50)
headlight = oc.mat("headlight", "#e8e2c8", rough=0.30)
taillight = oc.mat("taillight", "#961814", rough=0.30)
tyre = oc.mat("tyre", "#141414")
hub = oc.mat("hub", "#a4a8ae", rough=0.38)
plate = oc.mat("plate", "#e4e0cf", rough=0.60)

parts = []


def part(name, origin, parent=None):
    p = oc.Part(name, origin, parent)
    parts.append(p)
    return p


FLOOR, SKIRT, SILL, WAIST, ROOF = 0.24, 0.29, 0.60, 0.94, 1.54
NOSE_TOP = 0.81
NOSE, SCREEN, SPLIT, REAR_DOOR, CARGO_END, TAIL = -2.28, -1.02, 0.04, 1.04, 2.04, 2.28
ROOF_F, ROOF_R = -0.46, 2.02
HALF = 0.89
SKIN = 0.935
AXLE_F, AXLE_R, AXLE_Z, WHEEL = -1.38, 1.38, 0.34, 0.34
ARCH = 0.42

chassis = part("chassis", (0, 0, FLOOR))
chassis.box((0, 0, (FLOOR + SILL) * 0.5), (HALF * 2, TAIL - NOSE, SILL - FLOOR), paint)
chassis.loft((NOSE, SILL, NOSE_TOP - 0.04, HALF), (SCREEN, SILL, WAIST - 0.02, HALF), paint, {"top": inside, "front": trim})
# Cabin & long rear cargo floor
chassis.box((0, (SCREEN + TAIL) * 0.5, (SILL + WAIST) * 0.5), (HALF * 2 - 0.10, TAIL - SCREEN - 0.08, WAIST - SILL), inside)
SEAT = (0.38, -0.22, WAIST)
oc.front_seat(chassis, SEAT, seat)
oc.front_seat(chassis, (-SEAT[0], SEAT[1], SEAT[2]), seat)
oc.binnacle(chassis, SEAT, WAIST, inside, dial)
chassis.box((0, 0.62, 0.83), (1.52, 0.48, 0.46), seat)  # rear passenger bench

# Full-length estate roof + chrome luggage rails & crossbars
chassis.box((0, (ROOF_F + ROOF_R) * 0.5, ROOF - 0.03), (1.52, ROOF_R - ROOF_F, 0.06), roof_paint)
for side in (1, -1):
    rx = side * 0.66
    chassis.beam((rx, ROOF_F + 0.35, ROOF + 0.04), (rx, ROOF_R - 0.12, ROOF + 0.04), 0.035, 0.035, chrome)
    for py in (ROOF_F + 0.38, 0.75, ROOF_R - 0.15):
        chassis.box((rx, py, ROOF + 0.015), (0.04, 0.06, 0.04), trim)
for cy in (0.15, 1.45):
    chassis.beam((-0.66, cy, ROOF + 0.045), (0.66, cy, ROOF + 0.045), 0.04, 0.02, trim)

for side in (1, -1):
    x0, x1 = side * (HALF - 0.04), side * 0.74
    # A, B, C, and D pillars
    chassis.prism((x0, SCREEN + 0.03, WAIST, 0.07, 0.07), (x1, ROOF_F + 0.03, ROOF - 0.06, 0.06, 0.06), roof_paint)
    chassis.prism((x0, SPLIT, WAIST, 0.07, 0.06), (x1, SPLIT, ROOF - 0.06, 0.06, 0.06), roof_paint)
    chassis.prism((x0, REAR_DOOR, WAIST, 0.07, 0.06), (x1, REAR_DOOR, ROOF - 0.06, 0.06, 0.06), roof_paint)
    chassis.prism((x0, TAIL - 0.05, WAIST, 0.08, 0.08), (x1, ROOF_R - 0.04, ROOF - 0.06, 0.07, 0.07), roof_paint)
    # Third side cargo window glass (between C and D pillars)
    chassis.prism(
        (side * (HALF - 0.03), (REAR_DOOR + TAIL - 0.05) * 0.5, WAIST, 0.02, (TAIL - 0.05) - REAR_DOOR - 0.06),
        (side * 0.75, (REAR_DOOR + ROOF_R - 0.04) * 0.5, ROOF - 0.07, 0.02, (ROOF_R - 0.04) - REAR_DOOR - 0.08),
        glass,
    )
    for axle in (AXLE_F, AXLE_R):
        chassis.box((side * 0.76, axle, 0.53), (0.30, ARCH * 2 + 0.04, 0.56), inside)
    # Front wing
    wing = [(NOSE, SKIRT), (AXLE_F - ARCH, SKIRT)] + oc.arch(AXLE_F, AXLE_Z, ARCH) + [(SCREEN + 0.02, WAIST), (NOSE, NOSE_TOP)]
    chassis.plate(side * SKIN, wing, SKIN - HALF, paint, side)
    # Long estate rear quarter panel
    quarter = oc.arch(AXLE_R, AXLE_Z, ARCH, 60.0, 180.0, 5) + [(AXLE_R + ARCH, SKIRT), (TAIL, SKIRT), (TAIL, WAIST), (REAR_DOOR + 0.02, WAIST)]
    chassis.plate(side * SKIN, quarter, SKIN - HALF, paint, side)
    # Woodgrain / contrast trim belt along front wing & rear quarter
    chassis.box((side * (SKIN + 0.008), -1.86, 0.66), (0.016, 0.72, 0.16), panel)
    chassis.box((side * (SKIN + 0.008), 1.98, 0.66), (0.016, 0.52, 0.16), panel)

# Sloped bonnet
bonnet = part("bonnet", (0, SCREEN - 0.02, WAIST), chassis)
bonnet.loft((NOSE + 0.02, NOSE_TOP - 0.03, NOSE_TOP + 0.01, HALF - 0.03), (SCREEN - 0.02, WAIST - 0.02, WAIST + 0.02, HALF - 0.02), paint)

# Top-hinged estate tailgate & rear window glass
tailgate = part("tailgate", (0, ROOF_R, ROOF - 0.04), chassis)
tailgate.box((0, TAIL - 0.03, (SILL + WAIST) * 0.5), (HALF * 2 - 0.08, 0.06, WAIST - SILL), paint)
tailgate.box((0, TAIL + 0.006, 0.76), (HALF * 2 - 0.16, 0.015, 0.16), panel)
tailgate.box((0, TAIL + 0.012, 0.74), (0.52, 0.015, 0.12), plate)

windscreen = part("windscreen", (0, SCREEN, WAIST), chassis)
windscreen.prism((0, SCREEN + 0.02, WAIST, 1.56, 0.03), (0, ROOF_F + 0.02, ROOF - 0.05, 1.44, 0.03), glass)

rear_win = part("rear_window", (0, ROOF_R, ROOF - 0.05), tailgate)
rear_win.prism((0, TAIL - 0.04, WAIST + 0.02, 1.52, 0.03), (0, ROOF_R - 0.02, ROOF - 0.06, 1.42, 0.03), glass)

# Four side doors with woodgrain belt & glass
for side, tag in ((1, "l"), (-1, "r")):
    df = part("door_f" + tag, (side * SKIN, SCREEN + 0.04, SILL), chassis)
    df.box((side * (SKIN - 0.02), (SCREEN + 0.04 + SPLIT - 0.02) * 0.5, (SKIRT + WAIST) * 0.5), (0.045, SPLIT - SCREEN - 0.06, WAIST - SKIRT), paint)
    df.box((side * (SKIN + 0.008), (SCREEN + 0.04 + SPLIT - 0.02) * 0.5, 0.66), (0.016, SPLIT - SCREEN - 0.10, 0.16), panel)
    df.prism((side * (HALF - 0.03), (SCREEN + 0.12 + SPLIT - 0.03) * 0.5, WAIST, 0.02, SPLIT - SCREEN - 0.22),
             (side * 0.75, (ROOF_F + 0.06 + SPLIT - 0.03) * 0.5, ROOF - 0.07, 0.02, SPLIT - ROOF_F - 0.12), glass)

    dr = part("door_r" + tag, (side * SKIN, SPLIT + 0.02, SILL), chassis)
    dr.box((side * (SKIN - 0.02), (SPLIT + 0.02 + REAR_DOOR - 0.02) * 0.5, (SKIRT + WAIST) * 0.5), (0.045, REAR_DOOR - SPLIT - 0.04, WAIST - SKIRT), paint)
    dr.box((side * (SKIN + 0.008), (SPLIT + 0.02 + REAR_DOOR - 0.02) * 0.5, 0.66), (0.016, REAR_DOOR - SPLIT - 0.08, 0.16), panel)
    dr.prism((side * (HALF - 0.03), (SPLIT + 0.04 + REAR_DOOR - 0.04) * 0.5, WAIST, 0.02, REAR_DOOR - SPLIT - 0.08),
             (side * 0.75, (SPLIT + 0.04 + REAR_DOOR - 0.04) * 0.5, ROOF - 0.07, 0.02, REAR_DOOR - SPLIT - 0.08), glass)

# Bumpers & lamps
bf = part("bumper_f", (0, NOSE - 0.06, 0.42), chassis)
bf.box((0, NOSE - 0.06, 0.42), (SKIN * 2 + 0.04, 0.14, 0.22), trim)
bf.box((0, NOSE - 0.135, 0.41), (0.52, 0.015, 0.11), plate)

br = part("bumper_r", (0, TAIL + 0.06, 0.42), chassis)
br.box((0, TAIL + 0.06, 0.42), (SKIN * 2 + 0.04, 0.14, 0.22), trim)

for side, tag in ((1, "l"), (-1, "r")):
    hl = part("headlight_" + tag, (side * 0.64, NOSE, 0.70), chassis)
    hl.box((side * 0.64, NOSE - 0.012, 0.70), (0.34, 0.03, 0.16), headlight)
    tl = part("taillight_" + tag, (side * 0.82, TAIL, 0.82), chassis)
    tl.box((side * 0.82, TAIL + 0.012, 0.82), (0.18, 0.03, 0.36), taillight)

for wx, wy, tag, out in ((0.81, AXLE_F, "wheel_fl", 1), (-0.81, AXLE_F, "wheel_fr", -1), (0.81, AXLE_R, "wheel_rl", 1), (-0.81, AXLE_R, "wheel_rr", -1)):
    w = part(tag, (wx, wy, AXLE_Z), chassis)
    w.wheel((wx, wy, AXLE_Z), WHEEL, 0.22, tyre, hub, sides=12, outer=out)

record = oc.export("wagon", parts, notes=(
    "Five-door family station wagon / estate: 4.66 x 1.88 x 1.58 m, roof rack rails, woodgrain belt, "
    "19 detachable parts."
))
oc.preview("wagon", record["size_m"], shots=(("front", 35, 14), ("back", 215, 14)))
