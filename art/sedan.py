"""A four-door saloon car, 4.2 m long, built from separate panels so they can come off:
bonnet, boot lid, four doors, two bumpers, two screens, four lamps, four wheels.

Run with: python art/build.py sedan
Writes mods/base/models/sedan.glb and art/data/sedan.json.

The front of the car is at -Y here (the game's +Z). +X is the car's left.
Sizes match the game's physics shape for this car: body 1.8 x 0.7 x 4.2 sitting 0.25 off
the ground, cabin 1.6 x 0.6 x 2.0 set 0.2 back, wheels 0.34 radius, 1.6 apart, 2.6 wheelbase.

Third pass (smooth 2030 low-poly restyle, docs/art/concepts/sedan_smooth_3view.png):
- Plan-view nose and tail taper, crowned multi-stage bonnet and boot with subtle centre dome.
- Sculpted wheel-arch lip flares, lower rocker sills, and subtle upper shoulder crease.
- Recessed dark grille pocket with twin horizontal slats, lower air-dam intake and corner fog pockets.
- Split headlamps (amber corner turn blocks) and split ruby/reverse taillamps.
- 14-sided wheels with 6-spoke alloy rims and solid centres.
Same 19 part names and exact joints so mods/base/figures/sedan.json also serves the police car.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc

oc.reset()

paint = oc.mat("paint", "#a02c2c", rough=0.38)
roof_paint = oc.mat("roof", "#a02c2c", rough=0.38)  # its own role, so police_car and two-tone traffic recolour cleanly
glass = oc.mat("glass", "#8fb4c8", rough=0.1)
trim = oc.mat("trim", "#24262a", rough=0.72)
inside = oc.mat("interior", "#1d1d20")
seat = oc.mat("seat", "#3d3b40")
dial = oc.mat("dial", "#cfc8ae", rough=0.5)
headlight = oc.mat("headlight", "#eef0e6", rough=0.25)
amber = oc.mat("amber", "#dc9626", rough=0.32)
taillight = oc.mat("taillight", "#961612", rough=0.28)
tyre = oc.mat("tyre", "#141517", rough=0.9)
hub = oc.mat("hub", "#a0a5ad", rough=0.35)
plate = oc.mat("plate", "#e4e0cf", rough=0.6)

parts = []


def part(name, origin, parent=None):
    p = oc.Part(name, origin, parent)
    parts.append(p)
    return p


FLOOR, SKIRT, SILL, WAIST, ROOF = 0.25, 0.29, 0.62, 0.95, 1.54
NOSE_TOP, MID_BONNET, TAIL_TOP = 0.79, 0.89, 0.91
NOSE, SCREEN, SPLIT, REAR, TAIL = -2.05, -0.90, 0.15, 1.20, 2.05
ROOF_F, ROOF_M, ROOF_R = -0.34, 0.24, 0.88
HALF = 0.88
SKIN = 0.925
NOSE_HALF = 0.81  # plan-view nose taper
TAIL_HALF = 0.83  # plan-view tail taper
AXLE_F, AXLE_R, AXLE_Z, WHEEL = -1.30, 1.30, 0.34, 0.34
ARCH = 0.415
RUB = 0.58

chassis = part("chassis", (0, 0, FLOOR))
# Tapered lower tub: narrows gently toward nose and tail instead of a slab rectangle
chassis.loft((NOSE, FLOOR, SILL, NOSE_HALF), (SCREEN, FLOOR, SILL, HALF), paint, {"bottom": trim})
chassis.box((0, (SCREEN + REAR) / 2, (FLOOR + SILL) / 2), (HALF * 2, REAR - SCREEN, SILL - FLOOR), paint)
chassis.loft((REAR, FLOOR, SILL, HALF), (TAIL, FLOOR, SILL, TAIL_HALF), paint, {"bottom": trim})

# Engine bay & recessed radiator grille pocket with horizontal slats
chassis.loft((NOSE, SILL, NOSE_TOP - 0.03, NOSE_HALF), (SCREEN, SILL, WAIST - 0.02, HALF), paint,
             {"top": inside, "front": trim})
chassis.box((0, NOSE - 0.008, 0.68), (0.80, 0.028, 0.16), trim)
chassis.box((0, NOSE - 0.019, 0.68), (0.74, 0.018, 0.125), trim)
for gz in (0.65, 0.71):
    chassis.beam((-0.34, NOSE - 0.031, gz), (0.34, NOSE - 0.031, gz), 0.022, 0.018, dial)

# Tapered boot well & rear licence recess
chassis.loft((REAR, SILL, WAIST - 0.02, HALF), (TAIL, SILL, TAIL_TOP - 0.03, TAIL_HALF), paint,
             {"top": inside})
chassis.box((0, TAIL + 0.006, 0.74), (0.56, 0.018, 0.14), trim)
chassis.box((0, TAIL + 0.014, 0.73), (0.38, 0.010, 0.105), plate)

# Cabin tub, seats, binnacle, and rear passenger bench
chassis.box((0, (SCREEN + REAR) / 2, (SILL + WAIST) / 2), (HALF * 2 - 0.10, REAR - SCREEN, WAIST - SILL), inside)
SEAT = (0.38, -0.12, WAIST)
oc.front_seat(chassis, SEAT, seat)
oc.front_seat(chassis, (-SEAT[0], SEAT[1], SEAT[2]), seat)
oc.binnacle(chassis, SEAT, WAIST, inside, dial)
chassis.box((0, 0.72, 0.84), (1.48, 0.50, 0.46), seat)

# Gently crowned two-stage roof (peaks at ROOF + 0.015 amidships so the roofline isn't dead flat)
chassis.loft((ROOF_F, ROOF - 0.05, ROOF - 0.005, 0.69), (ROOF_M, ROOF - 0.05, ROOF + 0.012, 0.72), roof_paint, {"bottom": inside})
chassis.loft((ROOF_M, ROOF - 0.05, ROOF + 0.012, 0.72), (ROOF_R, ROOF - 0.05, ROOF - 0.010, 0.69), roof_paint, {"bottom": inside})

for side in (1, -1):
    x0, x1 = side * (HALF - 0.04), side * 0.71
    # Raked A-pillar, slim blacked-out B-pillar, and wider fastback C-pillar
    chassis.prism((x0, SCREEN + 0.03, WAIST, 0.07, 0.08), (x1, ROOF_F + 0.03, ROOF - 0.027, 0.055, 0.065), roof_paint)
    chassis.prism((x0, SPLIT, WAIST, 0.06, 0.06), (side * 0.72, SPLIT, ROOF - 0.03, 0.055, 0.06), trim)
    chassis.prism((x0, REAR - 0.05, WAIST, 0.08, 0.14), (x1, ROOF_R - 0.05, ROOF - 0.027, 0.065, 0.11), roof_paint)
    # Fixed C-pillar opera quarter glass triangle
    chassis.prism((side * (HALF - 0.03), REAR - 0.14, WAIST, 0.02, 0.14),
                  (side * 0.72, ROOF_R - 0.11, ROOF - 0.05, 0.02, 0.09), glass)

    for axle in (AXLE_F, AXLE_R):
        chassis.box((side * 0.74, axle, 0.53), (0.30, ARCH * 2 + 0.05, 0.56), inside)

    # Sculpted front wing with 8-step arch + subtle flared arch eyebrow lip + shoulder crease
    wing = [(NOSE + 0.03, SKIRT + 0.02), (AXLE_F - ARCH, SKIRT)] + oc.arch(AXLE_F, AXLE_Z, ARCH, steps=8) + [
        (SCREEN + 0.02, SKIRT), (SCREEN + 0.02, WAIST), (-1.52, MID_BONNET), (NOSE + 0.03, NOSE_TOP)
    ]
    chassis.plate(side * SKIN, wing, SKIN - NOSE_HALF, paint, side)
    f_flare = oc.arch(AXLE_F, AXLE_Z, ARCH + 0.038, 12, 168, steps=7)[::-1] + oc.arch(AXLE_F, AXLE_Z, ARCH - 0.004, 12, 168, steps=7)
    chassis.plate(side * (SKIN + 0.016), f_flare, 0.024, paint, side)
    chassis.beam((side * (SKIN + 0.006), NOSE + 0.12, NOSE_TOP - 0.04),
                 (side * (SKIN + 0.006), SCREEN + 0.02, WAIST - 0.06), 0.014, 0.045, paint)

    # Sculpted rear quarter with 6-step arch + flared arch lip + rising beltline
    door_edge = REAR - 0.02
    quarter = oc.arch(AXLE_R, AXLE_Z, ARCH, 72.0, 180.0, 6) + [
        (AXLE_R + ARCH, SKIRT), (TAIL - 0.03, SKIRT + 0.03), (TAIL - 0.02, TAIL_TOP), (door_edge, WAIST)
    ]
    chassis.plate(side * SKIN, quarter, SKIN - TAIL_HALF, paint, side)
    r_flare = oc.arch(AXLE_R, AXLE_Z, ARCH + 0.038, 72, 168, steps=6)[::-1] + oc.arch(AXLE_R, AXLE_Z, ARCH - 0.004, 72, 168, steps=6)
    chassis.plate(side * (SKIN + 0.016), r_flare, 0.024, paint, side)
    chassis.beam((side * (SKIN + 0.006), door_edge, WAIST - 0.06),
                 (side * (SKIN + 0.006), TAIL - 0.05, TAIL_TOP - 0.04), 0.014, 0.045, paint)

    # Lower sculpted rocker sill skirt between arches
    chassis.beam((side * (SKIN - 0.006), AXLE_F + ARCH + 0.04, SKIRT + 0.035),
                 (side * (SKIN - 0.006), AXLE_R - ARCH - 0.04, SKIRT + 0.035), 0.045, 0.065, trim)

# Two-stage curved bonnet with subtle centre power bulge (exact joint preserved)
bonnet = part("bonnet", (0, SCREEN - 0.02, WAIST), chassis)
bonnet.loft((NOSE + 0.02, NOSE_TOP - 0.02, NOSE_TOP + 0.02, NOSE_HALF - 0.02),
            (-1.46, MID_BONNET - 0.03, MID_BONNET + 0.025, HALF - 0.03), paint)
bonnet.loft((-1.46, MID_BONNET - 0.03, MID_BONNET + 0.025, HALF - 0.03),
            (SCREEN - 0.02, WAIST - 0.02, WAIST + 0.035, HALF - 0.03), paint)
bonnet.loft((NOSE + 0.14, NOSE_TOP, NOSE_TOP + 0.038, 0.34),
            (SCREEN - 0.08, WAIST, WAIST + 0.052, 0.44), paint)

# Two-stage sloped boot decklid with crisp trailing lip spoiler (exact joint preserved)
boot = part("boot", (0, REAR + 0.02, WAIST), chassis)
boot.loft((REAR + 0.02, WAIST - 0.02, WAIST + 0.035, HALF - 0.04),
          (1.66, 0.91, 0.955, HALF - 0.05), paint)
boot.loft((1.66, 0.91, 0.955, HALF - 0.05),
          (TAIL - 0.02, TAIL_TOP - 0.03, TAIL_TOP + 0.025, TAIL_HALF - 0.03), paint)

windscreen = part("windscreen", (0, SCREEN, WAIST), chassis)
windscreen.prism((0, SCREEN + 0.03, WAIST, 1.56, 0.03), (0, ROOF_F + 0.02, ROOF - 0.035, 1.39, 0.03), glass)
rear_window = part("rear_window", (0, REAR, WAIST), chassis)
rear_window.prism((0, REAR - 0.03, WAIST, 1.52, 0.03), (0, ROOF_R - 0.02, ROOF - 0.035, 1.39, 0.03), glass)

for side, s in ((1, "l"), (-1, "r")):
    x = side * (HALF + 0.02)
    for name, y0, y1, top0, top1 in (("door_f" + s, SCREEN + 0.02, SPLIT - 0.02, ROOF_F + 0.06, SPLIT - 0.03),
                                     ("door_r" + s, SPLIT + 0.02, REAR - 0.02, SPLIT + 0.03, ROOF_R - 0.08)):
        door = part(name, (x, y0, SILL), chassis)
        rub_end = y1
        if name.startswith("door_f"):
            door.box((x, (y0 + y1) / 2, (SKIRT + WAIST) / 2), (0.05, y1 - y0, WAIST - SKIRT), paint)
            # Body-coloured aero wing mirror on a black stalk
            door.beam((side * (SKIN + 0.005), y0 + 0.09, WAIST + 0.04),
                      (side * (SKIN + 0.055), y0 + 0.11, WAIST + 0.065), 0.03, 0.025, trim)
            door.prism((side * (SKIN + 0.035), y0 + 0.11, WAIST + 0.035, 0.10, 0.075),
                       (side * (SKIN + 0.04), y0 + 0.12, WAIST + 0.115, 0.11, 0.065), paint, {"back": glass})
        else:
            skin = [(y0, SKIRT), (AXLE_R - ARCH - 0.01, SKIRT)] + oc.arch(AXLE_R, AXLE_Z, ARCH, 0, 72.0, 4) + [(y1, WAIST), (y0, WAIST)]
            door.plate(side * SKIN, skin, 0.05, paint, side)
            d_flare = oc.arch(AXLE_R, AXLE_Z, ARCH + 0.038, 14, 72, steps=3)[::-1] + oc.arch(AXLE_R, AXLE_Z, ARCH - 0.004, 14, 72, steps=3)
            door.plate(side * (SKIN + 0.016), d_flare, 0.024, paint, side)
            rub_end = AXLE_R - 0.36
        # Sculpted upper shoulder line + lower rub moulding + recessed pull handle
        door.box((side * (SKIN + 0.006), (y0 + y1) / 2, WAIST - 0.06), (0.014, y1 - y0 - 0.02, 0.042), paint)
        door.box((side * (SKIN + 0.005), (y0 + rub_end) / 2, RUB), (0.012, rub_end - y0 - 0.02, 0.038), trim)
        door.box((side * (SKIN + 0.006), y1 - 0.15, WAIST - 0.11), (0.014, 0.13, 0.042), trim)
        door.box((side * (SKIN + 0.014), y1 - 0.15, WAIST - 0.11), (0.014, 0.11, 0.022), paint)
        # Window glass framed in slim black upper door sash
        door.prism((x - side * 0.01, (y0 + y1) / 2, WAIST, 0.03, y1 - y0 - 0.05),
                   (side * 0.73, (top0 + top1) / 2, ROOF - 0.033, 0.03, top1 - top0), glass)

    # Headlamp with dark bezel, white lens, and amber corner marker
    head = part("headlight_" + s, (side * 0.62, NOSE, 0.70), chassis)
    head.box((side * 0.59, NOSE - 0.014, 0.70), (0.34, 0.05, 0.13), trim)
    head.box((side * 0.55, NOSE - 0.033, 0.70), (0.24, 0.03, 0.105), headlight)
    head.box((side * 0.73, NOSE - 0.012, 0.70), (0.09, 0.07, 0.115), amber)

    # Split wrap-around taillamp with ruby upper bar and crisp reverse strip
    tail = part("taillight_" + s, (side * 0.62, TAIL, 0.74), chassis)
    tail.box((side * 0.61, TAIL + 0.014, 0.75), (0.38, 0.045, 0.145), trim)
    tail.box((side * 0.61, TAIL + 0.024, 0.775), (0.36, 0.03, 0.085), taillight)
    tail.box((side * 0.58, TAIL + 0.024, 0.705), (0.26, 0.03, 0.042), headlight)
    tail.box((side * 0.755, TAIL + 0.01, 0.75), (0.07, 0.06, 0.13), taillight)

    # 14-sided wheels with 6-spoke alloy face (exact axle origin +/-0.80, +/-1.30, 0.34)
    for end, y in (("f", AXLE_F), ("r", AXLE_R)):
        cx = side * 0.80
        wheel = part("wheel_" + end + s, (cx, y, AXLE_Z), chassis)
        wheel.wheel((cx, y, AXLE_Z), WHEEL, 0.22, tyre, hub, sides=14, hub_radius=0.21, outer=side)
        # Six shallow openings on the alloy face. Reuse the tyre slot on each wheel.
        for k in range(6):
            a = math.tau * k / 6
            points = [(0.05, a), (0.174, a - 0.36), (0.174, a + 0.36)]
            # A closed wedge keeps its outside face pointing out after normal recalculation.
            wheel.plate(cx + side * 0.114, [(y + math.cos(t) * r, AXLE_Z + math.sin(t) * r)
                                             for r, t in points], 0.006, tyre, side)

bumper_f = part("bumper_f", (0, NOSE - 0.07, 0.42), chassis)
bumper_f.loft((NOSE - 0.13, 0.31, 0.56, NOSE_HALF - 0.02), (NOSE + 0.02, 0.29, 0.58, HALF + 0.02), paint, {"bottom": trim})
bumper_f.box((0, NOSE - 0.128, 0.38), (0.86, 0.03, 0.10), trim)
for s in (-1, 1):
    bumper_f.box((s * 0.60, NOSE - 0.124, 0.39), (0.20, 0.03, 0.085), trim)
    bumper_f.box((s * 0.60, NOSE - 0.138, 0.39), (0.11, 0.016, 0.05), plate)
bumper_f.box((0, NOSE - 0.142, 0.48), (0.40, 0.014, 0.105), plate)

# Body-coloured sculpted rear bumper with dark lower valence diffuser
bumper_r = part("bumper_r", (0, TAIL + 0.07, 0.42), chassis)
bumper_r.loft((TAIL - 0.02, 0.30, 0.58, HALF + 0.02), (TAIL + 0.12, 0.32, 0.56, TAIL_HALF - 0.01), paint, {"bottom": trim})
bumper_r.box((0, TAIL + 0.118, 0.36), (1.28, 0.025, 0.08), trim)

# A trim variant can import this shell without rebuilding the stock file.
if __name__ == "__main__":
    record = oc.export("sedan", parts, notes="Third pass: smooth low-poly saloon with tapered nose/tail, crowned bonnet and roof, recessed slatted grille, arch flares, aero mirrors, and 6-spoke wheels. Same 19 parts and joints.")
    oc.preview("sedan", (5.0, 0, record["size_m"][2]), shots=(("front", 35, 18), ("back", 215, 18), ("side", 90, 6)))
