"""An armoured tactical response truck / APC (2030 municipal SWAT, Federal HRT, and Planetary
Containment): 6.0 m long over the battering ram, 2.24 m wide, 2.46 m to the roof hatch, 3.6 m
between the axles. Sloped ballistic hull sides with firing ports, heavy steel V-ram on the nose,
armoured visor windscreen, running boards for tactical riders, twin rear assault doors, and a
low-profile roof turret ring with strobes and an optical sensor pod.

Run with: python art/build.py swat_apc
Writes mods/base/models/swat_apc.glb, art/data/swat_apc.json and front/back previews.

Conventions match art/van.py and art/pickup.py:
- Front is Blender -Y (game +Z). +X is the truck's left.
- Axles stand at z = 0.34 above zero; 0.44 m tyres put the road at z = -0.10.
- Separate parts so crashes and explosions strip armour, doors, ram, turret and wheels:
    chassis, ram_bumper, bonnet, windscreen, roof_turret,
    door_fl, door_fr, door_bl, door_br,
    headlight_l, headlight_r, taillight_l, taillight_r,
    wheel_fl, wheel_fr, wheel_rl, wheel_rr.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc

oc.reset()

paint = oc.mat("paint", "#1d2229", rough=0.62)       # tactical slate-charcoal (vehicle JSON "color" overrides)
roof_paint = oc.mat("roof", "#181c22", rough=0.68)   # turret & upper deck (vehicle JSON "roof_color" overrides)
stripe = oc.mat("stripe", "#364152", rough=0.52)     # agency flank band
armor = oc.mat("armor", "#262b33", rough=0.72)       # spaced ballistic appliques & gun-port shutters
trim = oc.mat("trim", "#141619", rough=0.80)         # battering ram, steps, arches, lower hull V-belly
glass = oc.mat("glass", "#7ea8be", rough=0.10)       # thick ballistic glass slits
inside = oc.mat("interior", "#191a1d")
seat = oc.mat("seat", "#2e3035")
dial = oc.mat("dial", "#9fd8cb", rough=0.35)         # 2030 digital dash glow
metal = oc.mat("metal", "#7d848c", rough=0.38)       # hinges, grab rails, sensor mast
headlight = oc.mat("headlight", "#e8eef2", rough=0.25)
taillight = oc.mat("taillight", "#961612", rough=0.30)
beacon_r = oc.mat("beacon_r", "#d92020", rough=0.22)
beacon_b = oc.mat("beacon_b", "#2058ff", rough=0.22)
tyre = oc.mat("tyre", "#121314", rough=0.88)
hub = oc.mat("hub", "#2b2f36", rough=0.45)

parts = []


def part(name, origin, parent=None):
    p = oc.Part(name, origin, parent)
    parts.append(p)
    return p


FLOOR, SKIRT, SILL, WAIST, SHOULDER, ROOF = 0.28, 0.36, 0.72, 1.32, 2.02, 2.36
NOSE, SCREEN, ROOF_F, DOOR_F, DOOR_R, TAIL = -2.82, -1.72, -1.22, -1.25, -0.30, 2.86
HALF = 1.06
SKIN = 1.10
UPPER_HALF = 0.94
AXLE_F, AXLE_R, AXLE_Z, WHEEL = -1.80, 1.80, 0.34, 0.44
ARCH = 0.54

chassis = part("chassis", (0, 0, FLOOR))
# Mine-resistant V-shaped lower hull tub & frame rails
chassis.loft((NOSE + 0.15, FLOOR, SILL, HALF - 0.18), (TAIL - 0.10, FLOOR, SILL, HALF - 0.18), trim)
chassis.box((0, 0.05, (SILL - 0.06 + SILL) * 0.5), (HALF * 2, TAIL - NOSE - 0.2, 0.10), trim)

# Sloped armoured engine bay
chassis.loft((NOSE, SILL, 1.16, HALF - 0.06), (SCREEN, SILL, WAIST, HALF), paint, {"top": inside, "front": trim})
# Armoured louvred grille & radiator slats
for gz in (0.82, 0.94, 1.06):
    chassis.box((0, NOSE - 0.012, gz), (1.28, 0.03, 0.06), metal)

# Cabin & troop compartment floor + interior benches
chassis.box((0, (SCREEN + TAIL) * 0.5, (SILL + WAIST) * 0.5), (HALF * 2 - 0.16, TAIL - SCREEN - 0.12, WAIST - SILL), inside)
SEAT = (0.48, -0.72, 1.26)
oc.front_seat(chassis, SEAT, seat)
oc.front_seat(chassis, (-SEAT[0], SEAT[1], SEAT[2]), seat)
oc.binnacle(chassis, SEAT, WAIST, inside, dial)

# Rear troop compartment walls (faceted tumblehome from WAIST out at SKIN to ROOF in at UPPER_HALF)
chassis.loft((DOOR_R, WAIST, SHOULDER, SKIN), (TAIL, WAIST, SHOULDER, SKIN), paint)
chassis.loft((DOOR_R, SHOULDER, ROOF, UPPER_HALF), (TAIL, SHOULDER, ROOF, UPPER_HALF), roof_paint)
chassis.box((0, (ROOF_F + TAIL) * 0.5, ROOF - 0.04), (UPPER_HALF * 2, TAIL - ROOF_F, 0.08), roof_paint)

# Windscreen armoured A-pillars & brow visor
for side in (1, -1):
    chassis.beam((side * (HALF - 0.04), SCREEN + 0.04, WAIST), (side * (UPPER_HALF - 0.03), ROOF_F + 0.04, ROOF - 0.04), 0.10, 0.10, roof_paint)
    # Wheel wells
    for axle in (AXLE_F, AXLE_R):
        chassis.box((side * 0.88, axle, 0.64), (0.38, ARCH * 2 + 0.08, 0.64), inside)
    # Front armoured fender with wheel arch cutout
    wing = [(NOSE, SKIRT), (AXLE_F - ARCH, SKIRT)] + oc.arch(AXLE_F, AXLE_Z, ARCH) + [(DOOR_F, SKIRT), (DOOR_F, WAIST), (SCREEN, WAIST), (NOSE, 1.18)]
    chassis.plate(side * SKIN, wing, SKIN - HALF + 0.04, paint, side)
    # Lower rear troop hull panel with rear arch cutout
    wall = [(DOOR_R, SKIRT), (AXLE_R - ARCH, SKIRT)] + oc.arch(AXLE_R, AXLE_Z, ARCH) + [(TAIL, SKIRT), (TAIL, WAIST), (DOOR_R, WAIST)]
    chassis.plate(side * SKIN, wall, SKIN - HALF + 0.04, paint, side)
    # Heavy bolted wheel-arch flares & tactical side running boards (for SWAT riders)
    chassis.box((side * (SKIN + 0.05), 0.15, SKIRT + 0.04), (0.14, 2.30, 0.07), trim)
    # Agency flank stripe & three circular/hexagonal gun ports + grab rail along troop hull
    chassis.box((side * (SKIN + 0.012), (DOOR_R + TAIL) * 0.5, 1.56), (0.024, TAIL - DOOR_R - 0.18, 0.22), stripe)
    for py in (0.25, 1.05, 1.85):
        chassis.box((side * (SKIN + 0.02), py, 1.76), (0.04, 0.34, 0.18), armor)
        chassis.box((side * (SKIN + 0.032), py, 1.76), (0.02, 0.24, 0.09), glass)
    chassis.beam((side * (UPPER_HALF + 0.03), DOOR_R + 0.2, SHOULDER + 0.10), (side * (UPPER_HALF + 0.03), TAIL - 0.25, SHOULDER + 0.10), 0.035, 0.035, metal)

# Sun/ballistic brow over windscreen + low-profile roof lightbar pods
chassis.box((0, ROOF_F - 0.08, ROOF - 0.04), (UPPER_HALF * 2 - 0.06, 0.22, 0.10), roof_paint)
chassis.box((0.52, ROOF_F + 0.08, ROOF + 0.05), (0.52, 0.24, 0.10), beacon_r)
chassis.box((-0.52, ROOF_F + 0.08, ROOF + 0.05), (0.52, 0.24, 0.10), beacon_b)

# Rear corner pillars & rear step bumper
for side in (1, -1):
    chassis.box((side * (SKIN - 0.10), TAIL - 0.05, (SILL + SHOULDER) * 0.5), (0.20, 0.10, SHOULDER - SILL), paint)
chassis.box((0, TAIL + 0.08, SILL - 0.08), (SKIN * 2 + 0.04, 0.18, 0.22), trim)

# Separate heavy V-wedge battering ram on the nose
ram = part("ram_bumper", (0, NOSE, 0.62), chassis)
ram.box((0, NOSE - 0.08, 0.56), (SKIN * 2 + 0.06, 0.18, 0.34), trim)
for side in (1, -1):
    ram.beam((0, NOSE - 0.34, 0.64), (side * 0.92, NOSE - 0.06, 0.64), 0.12, 0.28, trim)
    ram.beam((0, NOSE - 0.32, 0.96), (side * 0.78, NOSE - 0.06, 0.96), 0.07, 0.09, trim)
ram.box((0, NOSE - 0.20, 0.80), (0.18, 0.30, 0.56), armor)

# Armoured bonnet
bonnet = part("bonnet", (0, SCREEN, WAIST), chassis)
bonnet.loft((NOSE + 0.02, 1.16, 1.22, HALF - 0.08), (SCREEN - 0.02, WAIST - 0.02, WAIST + 0.04, HALF - 0.04), paint)
bonnet.box((0, (NOSE + SCREEN) * 0.5, 1.26), (0.76, 0.92, 0.07), armor)

# Split armoured windscreen with centre steel divider
screen = part("windscreen", (0, (SCREEN + ROOF_F) * 0.5, (WAIST + ROOF) * 0.5), chassis)
for side in (1, -1):
    screen.beam((side * 0.46, SCREEN + 0.04, WAIST + 0.04), (side * 0.44, ROOF_F + 0.04, ROOF - 0.10), 0.82, 0.04, glass)
screen.beam((0, SCREEN + 0.02, WAIST), (0, ROOF_F + 0.02, ROOF - 0.06), 0.08, 0.08, armor)

# Roof optical/turret ring hatch (origin at turret pivot)
turret = part("roof_turret", (0, 0.15, ROOF), chassis)
turret.disc((0, 0.15, ROOF + 0.07), 0.52, 0.14, armor, axis="z", sides=10)
turret.box((0, -0.18, ROOF + 0.20), (0.34, 0.44, 0.22), roof_paint)
turret.box((0, -0.42, ROOF + 0.20), (0.20, 0.06, 0.12), glass)  # electro-optical IR/camera visor

# Front cab doors (hinged at front edge)
for side, tag in ((1, "l"), (-1, "r")):
    d = part("door_f" + tag, (side * SKIN, DOOR_F, SILL), chassis)
    d.box((side * (SKIN - 0.02), (DOOR_F + DOOR_R) * 0.5, (SKIRT + WAIST) * 0.5), (0.06, DOOR_R - DOOR_F - 0.03, WAIST - SKIRT), paint)
    d.prism(
        (side * (SKIN - 0.02), (DOOR_F + DOOR_R) * 0.5, WAIST, 0.06, DOOR_R - DOOR_F - 0.04),
        (side * (UPPER_HALF - 0.01), (ROOF_F + DOOR_R) * 0.5, ROOF - 0.08, 0.06, DOOR_R - ROOF_F - 0.04),
        roof_paint,
    )
    d.box((side * (SKIN - 0.03), (DOOR_F + DOOR_R) * 0.5 + 0.05, 1.66), (0.07, 0.52, 0.28), glass)
    d.box((side * (SKIN + 0.02), DOOR_R - 0.14, 1.18), (0.03, 0.14, 0.05), metal)

# Twin rear assault doors (hinged at outer edges)
for side, tag in ((1, "l"), (-1, "r")):
    bd = part("door_b" + tag, (side * 0.84, TAIL, SILL), chassis)
    bd.box((side * 0.42, TAIL - 0.03, (SILL + SHOULDER) * 0.5), (0.80, 0.06, SHOULDER - SILL - 0.04), paint)
    bd.box((side * 0.42, TAIL - 0.04, 1.68), (0.34, 0.07, 0.22), glass)
    bd.box((side * 0.10, TAIL + 0.01, 1.24), (0.05, 0.04, 0.16), metal)

# Protected recessed headlamps & rear lamps
for side, tag in ((1, "l"), (-1, "r")):
    hl = part("headlight_" + tag, (side * 0.78, NOSE, 0.96), chassis)
    hl.box((side * 0.78, NOSE - 0.015, 0.96), (0.28, 0.04, 0.16), headlight)
    tl = part("taillight_" + tag, (side * 0.94, TAIL, 1.12), chassis)
    tl.box((side * 0.94, TAIL + 0.01, 1.12), (0.14, 0.04, 0.32), taillight)

# Four heavy run-flat off-road wheels (radius 0.44 m, origin on axle)
for wx, wy, tag in ((1.00, AXLE_F, "wheel_fl"), (-1.00, AXLE_F, "wheel_fr"), (1.00, AXLE_R, "wheel_rl"), (-1.00, AXLE_R, "wheel_rr")):
    w = part(tag, (wx, wy, AXLE_Z), chassis)
    w.disc((wx, wy, AXLE_Z), WHEEL, 0.32, tyre, axis="x", sides=14, cap=hub)
    w.disc((wx + (0.165 if wx > 0 else -0.165), wy, AXLE_Z), 0.25, 0.03, hub, axis="x", sides=8)

record = oc.export("swat_apc", parts, notes=(
    "2030 armoured tactical response APC: 6.0 x 2.24 x 2.46 m, wheelbase 3.6 m, 0.44 m run-flat wheels. "
    "17 parts: chassis, ram_bumper, bonnet, windscreen, roof_turret, 4 doors, 4 lamps, 4 wheels."
))
oc.preview("swat_apc", record["size_m"], shots=(("front", 32, 16), ("back", 212, 16)))
