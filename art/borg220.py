"""The Borg 220 (item 378, restyled to match the Borg 220 quarry billboard): Borg's full-size 4x4
pickup, 5.9 m long over the bumpers, 2.0 m wide without its mirrors, 1.9 m tall, 3.7 m between
the axles. Extended cab (front-hinged front doors, rear-hinged half doors with no B-pillar) and
2 m short bed, dressed in the billboard's rugged quarry-spec two-tone crimson and gunmetal steel.

Ad-matched exterior details:
- Two-tone bodywork: Borg crimson (`paint`, overridden by vehicle `color`) paired with dark
  gunmetal steel (`cladding`) along the upper wing/door shoulder belt, hood scoop insert, and
  heavy lower sill armour.
- Faceted steel off-road winch bumper (`bumper_f`): sloped end wings, central winch recess with
  roller fairlead, twin hanging steel D-ring recovery shackles, angled alloy skid plate, and twin
  recessed square LED fog pods on each wing.
- Heavy gunmetal grille surround (`grille`) with three bold horizontal double-slat bars over the
  dark portcullis mesh and central Borg fortress shield badge.
- C-clamp DRL light-bar framing tall projector headlamps (`headlight_l/r`) with amber side markers.
- Hood power-dome (`bonnet`) with a recessed dark charcoal intake scoop slot at the front edge.
- Wide riveted pocket fender flares (`trim` + `chrome` bolts), vertical front wing breather vents,
  and heavy black step rails.
- Off-road wheels (`wheel_*`): dark gunmetal multi-spoke rims with simulated beadlock bolt rings
  and chunky perimeter mud-terrain tread lugs (outer radius stays 0.40 m).

Run with: python art/build.py borg220
Writes mods/base/models/borg_220.glb, art/data/borg_220.json and its pictures.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
import oc_build as oc
import borg_badge

oc.reset()

paint = oc.mat("paint", "#0b0c0f", rough=0.18)  # walaby's deep gloss black (the vehicle file's colour wins in the game)
roof_paint = oc.mat("roof", "#26282c", rough=0.28)
cladding = oc.mat("cladding", "#2c2f35", rough=0.55)  # two-tone dark gunmetal upper belt & armour
glass = oc.mat("glass", "#8fb4c8", rough=0.1)
trim = oc.mat("trim", "#1b1c1f", rough=0.78)  # matte black flares, step bars, winch housing, mirrors
inside = oc.mat("interior", "#1d1d20")
seat = oc.mat("seat", "#3d3b40")
chrome = oc.mat("chrome", "#c4c8cc", rough=0.22)  # shackles, bolts, fairlead, hitch
grille = oc.mat("grille", "#151619", rough=0.9)
headlight = oc.mat("headlight", "#eef0e8", rough=0.25)
amber = oc.mat("amber", "#d89628", rough=0.35)
taillight = oc.mat("taillight", "#8f1410", rough=0.3)
clear = oc.mat("clear_lens", "#d8d6d0", rough=0.2)
tyre = oc.mat("tyre", "#151517", rough=0.92)
hub = oc.mat("hub", "#52565e", rough=0.38)  # gunmetal wheel face & beadlock ring
pocket = oc.mat("pocket", "#1f2126", rough=0.6)
plate = oc.mat("plate", "#e4e0cf", rough=0.6)
decal = oc.mat("decal", "#9aa0a8", rough=0.45)
lettering = oc.mat("lettering", borg_badge.colours()["letter"], rough=0.25)
mirror = oc.mat("mirror", "#a9b9c6", rough=0.05)
door_panel = oc.mat("door_panel", "#6a6c70", rough=0.85)
door_top = oc.mat("door_top", "#3a3c40", rough=0.85)

# Pickup cab interior roles (kept identical so cabin_lights and interior match art/pickup.py)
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
    """Pickup interior shifted cleanly into the Borg 220 cab frame."""

    def __init__(self, name, origin, parent, by):
        super().__init__(name, origin, parent)
        self.by = by

    def _v(self, x, y, z):
        return super()._v(x + self.by[0], y + self.by[1], z + self.by[2])


FLOOR, SKIRT, SILL, BED, WAIST, RAIL, NOSE_TOP, ROOF = 0.32, 0.44, 0.74, 0.88, 1.18, 1.24, 1.15, 1.84
NOSE, SCREEN, SPLIT, CAB, TAIL = -2.74, -0.95, 0.24, 1.00, 2.98
ROOF_F, ROOF_R = -0.45, 0.95
HALF, SKIN, BED_HALF = 0.98, 1.00, 0.86
AXLE_F, AXLE_R, AXLE_Z, WHEEL, ARCH = -1.85, 1.85, 0.34, 0.40, 0.50
TRACK_X = 0.86
BY = (0.0, SCREEN - (-1.05), WAIST - 1.10)
SEAT = (0.40, -0.20 + BY[1], 1.14 + BY[2])
SEAT_FRONT, FOOTWELL = -0.48 + BY[1], 0.82 + BY[2]

chassis = part("chassis", (0, 0, FLOOR))
chassis.box((0, (NOSE + TAIL) / 2, (FLOOR + SILL) / 2), (HALF * 2, TAIL - NOSE, SILL - FLOOR), trim)
chassis.loft((NOSE, SILL, NOSE_TOP - 0.03, HALF), (SCREEN, SILL, WAIST - 0.02, HALF), paint, {"top": inside, "front": grille})
chassis.box((0, (SEAT_FRONT + CAB) / 2, (SILL + WAIST) / 2), (HALF * 2 - 0.1, CAB - SEAT_FRONT, WAIST - SILL), inside)
chassis.box((0, (SCREEN + SEAT_FRONT) / 2, (SILL + FOOTWELL) / 2), (HALF * 2 - 0.1, SEAT_FRONT - SCREEN, FOOTWELL - SILL), inside)
oc.front_seat(chassis, SEAT, seat)
oc.front_seat(chassis, (-SEAT[0], SEAT[1], SEAT[2]), seat)
chassis.box((0, CAB - 0.30, WAIST - 0.02), (1.70, 0.40, 0.10), seat)
chassis.box((0, CAB - 0.13, WAIST + 0.28), (1.70, 0.08, 0.52), seat)
chassis.box((0, CAB - 0.04, (SILL + RAIL) / 2), (HALF * 2, 0.08, RAIL - SILL), paint)
chassis.box((0, (ROOF_F + ROOF_R) / 2, ROOF - 0.03), (1.80, ROOF_R - ROOF_F, 0.06), roof_paint)
# Amber roof clearance markers along the cab brow (off-road heavy pickup cue)
for rx in (-0.52, -0.26, 0.0, 0.26, 0.52):
    chassis.box((rx, ROOF_F + 0.04, ROOF + 0.012), (0.07, 0.05, 0.024), amber)
chassis.box((0, (CAB + TAIL) / 2, (SILL + BED) / 2), (BED_HALF * 2, TAIL - CAB, BED - SILL), trim)
chassis.box((0, ROOF_R + 0.005, ROOF - 0.04), (0.36, 0.04, 0.05), taillight)

for side in (1, -1):
    x0, x1 = side * (HALF - 0.04), side * 0.86
    chassis.prism((x0, SCREEN + 0.03, WAIST, 0.08, 0.08), (x1, ROOF_F + 0.03, ROOF - 0.06, 0.07, 0.07), roof_paint)
    chassis.prism((x0, CAB - 0.06, WAIST, 0.08, 0.12), (x1, ROOF_R - 0.06, ROOF - 0.06, 0.07, 0.12), roof_paint)
    chassis.box((side * 0.80, AXLE_F, 0.64), (0.36, ARCH * 2 + 0.04, 0.62), inside)
    chassis.box((side * 0.80, AXLE_R, 0.61), (0.36, ARCH * 2 + 0.04, 0.54), inside)
    wing = [(NOSE, SKIRT), (AXLE_F - ARCH, SKIRT)] + oc.arch(AXLE_F, AXLE_Z, ARCH) + [(SCREEN + 0.02, SKIRT), (SCREEN + 0.02, WAIST), (NOSE, NOSE_TOP)]
    chassis.plate(side * SKIN, wing, SKIN - HALF + 0.02, paint, side)
    wall = [(CAB, SKIRT), (AXLE_R - ARCH, SKIRT)] + oc.arch(AXLE_R, AXLE_Z, ARCH) + [(TAIL, SKIRT), (TAIL, RAIL), (CAB, RAIL)]
    chassis.plate(side * SKIN, wall, SKIN - BED_HALF, paint, side)
    # Ad's two-tone gunmetal upper wing & upper bed-top shoulder band
    chassis.beam((side * (SKIN + 0.006), NOSE + 0.06, NOSE_TOP - 0.07),
                 (side * (SKIN + 0.006), SCREEN + 0.01, WAIST - 0.07), 0.016, 0.14, cladding)
    chassis.box((side * (SKIN + 0.006), (CAB + TAIL) / 2, RAIL - 0.06), (0.016, TAIL - CAB - 0.02, 0.11), cladding)
    chassis.box((side * (BED_HALF + SKIN) / 2, (CAB + TAIL) / 2, RAIL + 0.018), (SKIN - BED_HALF + 0.04, TAIL - CAB, 0.036), trim)
    # Vertical front fender breather vent behind front flare (straight from the billboard)
    chassis.box((side * (SKIN + 0.012), SCREEN - 0.24, 0.94), (0.024, 0.11, 0.22), trim)
    chassis.box((side * (SKIN + 0.020), SCREEN - 0.24, 0.94), (0.012, 0.06, 0.17), grille)
    # Wide pocketed bolt-on off-road fender flares + silver rivet heads
    for ax in (AXLE_F, AXLE_R):
        outer_arc = oc.arch(ax, AXLE_Z, ARCH + 0.12, steps=8)
        inner_arc = oc.arch(ax, AXLE_Z, ARCH - 0.005, steps=8)
        ring = outer_arc[::-1] + inner_arc
        chassis.plate(side * (SKIN + 0.075), ring, 0.085, trim, side)
        for ry, rz in outer_arc[1:-1]:
            chassis.box((side * (SKIN + 0.080), ry, rz - 0.018), (0.012, 0.022, 0.022), silver)
    # Heavy lower rocker/skirt armour panels
    chassis.box((side * (SKIN + 0.016), (NOSE + AXLE_F - ARCH - 0.11) / 2, SKIRT + 0.08), (0.032, AXLE_F - ARCH - 0.11 - NOSE, 0.16), cladding)
    chassis.box((side * (SKIN + 0.016), (AXLE_F + ARCH + 0.11 + SCREEN + 0.02) / 2, SKIRT + 0.08), (0.032, SCREEN + 0.02 - AXLE_F - ARCH - 0.11, 0.16), cladding)
    chassis.box((side * (SKIN + 0.016), (CAB + AXLE_R - ARCH - 0.11) / 2, SKIRT + 0.08), (0.032, AXLE_R - ARCH - 0.11 - CAB, 0.16), cladding)
    chassis.box((side * (SKIN + 0.016), (AXLE_R + ARCH + 0.11 + TAIL) / 2, SKIRT + 0.08), (0.032, TAIL - AXLE_R - ARCH - 0.11, 0.16), cladding)
    # Rugged black angular off-road rock-slider running board with tread pads
    chassis.beam((side * 1.05, SCREEN + 0.10, 0.39), (side * 1.05, CAB - 0.10, 0.39), 0.09, 0.055, trim)
    for pad_y in (SCREEN + 0.42, SPLIT + 0.28):
        chassis.box((side * 1.055, pad_y, 0.42), (0.08, 0.36, 0.014), cladding)
    for y in (SCREEN + 0.28, CAB - 0.28):
        chassis.beam((side * 0.92, y, 0.42), (side * 1.03, y, 0.39), 0.06, 0.045, trim)
    right = (0, 1, 0) if side == 1 else (0, -1, 0)
    normal = "x+" if side == 1 else "x-"
    borg_badge.letters(chassis, "220", (side * (SKIN + 0.014), SCREEN - 0.42, 0.88), right, 0.055, lettering, normal)
    chassis.box((side * (SKIN + 0.003), 2.62, 0.74), (0.006, 0.52, 0.035), decal)
    chassis.box((side * (SKIN + 0.003), 2.62, 0.95), (0.006, 0.52, 0.035), decal)
    borg_badge.letters(chassis, "4x4", (side * (SKIN + 0.004), 2.62, 0.845), right, 0.11, decal, normal, stroke=0.2)

chassis.beam((-0.90, SCREEN - 0.25, NOSE_TOP + 0.02), (-0.92, SCREEN - 0.20, NOSE_TOP + 0.85), 0.012, 0.012, black, end_width=0.004, end_height=0.004)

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

# Sculpted power-dome bonnet with dark gunmetal center cowl & forward hood-scoop intake
bonnet = part("bonnet", (0, SCREEN - 0.02, WAIST), chassis)
bonnet.loft((NOSE + 0.02, NOSE_TOP - 0.03, NOSE_TOP + 0.02, HALF - 0.03), (SCREEN - 0.02, WAIST - 0.02, WAIST + 0.03, HALF - 0.03), paint)
bonnet.loft((NOSE + 0.10, NOSE_TOP + 0.02, NOSE_TOP + 0.075, 0.42), (SCREEN - 0.08, WAIST + 0.03, WAIST + 0.08, 0.36), cladding)
bonnet.box((0, NOSE + 0.22, NOSE_TOP + 0.058), (0.54, 0.18, 0.038), trim, {"front": grille})

windscreen = part("windscreen", (0, SCREEN, WAIST), chassis)
windscreen.prism((0, SCREEN + 0.03, WAIST, 1.76, 0.03), (0, ROOF_F + 0.02, ROOF - 0.06, 1.64, 0.03), glass)
rear_window = part("rear_window", (0, CAB, WAIST), chassis)
rear_window.prism((0, CAB - 0.05, RAIL, 1.56, 0.03), (0, ROOF_R - 0.03, ROOF - 0.10, 1.50, 0.03), glass)

# Ad's octagonal gunmetal grille frame + horizontal twin-bar slats over portcullis mesh + Borg shield
grille_p = part("grille", (0, NOSE, 0.88), chassis)
GX, GZ0, GZ1 = 0.58, 0.65, 1.11
gy = NOSE - 0.03
grille_p.box((0, gy + 0.02, (GZ0 + GZ1) / 2), (GX * 2, 0.04, GZ1 - GZ0), grille)
for a, b in (((-GX, GZ1), (GX, GZ1)), ((-GX, GZ0), (GX, GZ0))):
    grille_p.beam((a[0] - 0.06, gy, a[1]), (b[0] + 0.06, gy, b[1]), 0.08, 0.09, cladding)
for s in (-1, 1):
    grille_p.beam((s * GX, gy, GZ0), (s * GX, gy, GZ1), 0.09, 0.08, cladding)
for i in range(1, 8):
    x = -GX + 2 * GX * i / 8
    grille_p.beam((x, gy + 0.008, GZ0 + 0.05), (x, gy + 0.008, GZ1 - 0.04), 0.022, 0.024, trim)
for z in (0.76, 0.88, 1.00):  # three heavy horizontal gunmetal bars across the grille
    grille_p.beam((-GX + 0.03, gy - 0.004, z), (GX - 0.03, gy - 0.004, z), 0.042, 0.046, silver)
for mx in (-0.22, 0.0, 0.22):  # three amber Raptor-style grille marker LEDs in top slot
    grille_p.box((mx, gy - 0.006, GZ1 - 0.045), (0.055, 0.02, 0.022), amber)
grille_p.box((0, gy - 0.014, 0.88), (0.31, 0.034, 0.27), trim)
borg_badge.badge(grille_p, (0, gy - 0.03, 0.88), 0.22, BADGE, face=-1)

tailgate = part("tailgate", (0, TAIL, BED), chassis)
tailgate.box((0, TAIL - 0.03, (BED + RAIL) / 2), (BED_HALF * 2, 0.06, RAIL - BED), paint)
tailgate.box((0, TAIL + 0.006, (BED + RAIL) / 2), (BED_HALF * 1.82, 0.018, 0.20), cladding)  # gunmetal tailgate applique
tailgate.box((0, TAIL + 0.014, RAIL - 0.07), (0.20, 0.02, 0.05), trim)
tailgate.box((0, TAIL + 0.020, RAIL - 0.075), (0.14, 0.012, 0.025), chrome)
borg_badge.badge(tailgate, (0, TAIL + 0.012, 1.03), 0.16, BADGE, face=1)
borg_badge.letters(tailgate, "220", (0.55, TAIL + 0.012, 1.03), (-1, 0, 0), 0.06, lettering, "y+")
borg_badge.letters(tailgate, "fuel", (-0.58, TAIL + 0.012, 1.03), (-1, 0, 0), 0.07, lettering, "y+")

for side, s in ((1, "l"), (-1, "r")):
    x = side * (HALF + 0.02)
    y0, y1 = SCREEN + 0.02, SPLIT - 0.005
    door = part("door_f" + s, (x, y0, SILL), chassis)
    door.box((x, (y0 + y1) / 2, (SKIRT + WAIST) / 2), (0.05, y1 - y0, WAIST - SKIRT), paint)
    door.box((side * (SKIN + 0.010), (y0 + y1) / 2, WAIST - 0.07), (0.018, y1 - y0, 0.14), cladding)  # two-tone upper belt
    door.box((side * (SKIN + 0.016), (y0 + y1) / 2, SKIRT + 0.08), (0.032, y1 - y0, 0.16), cladding)  # lower armour
    door.box((side * (SKIN + 0.014), y1 - 0.18, WAIST - 0.13), (0.024, 0.15, 0.045), trim)
    door.prism((x - side * 0.01, (y0 + y1) / 2 + 0.12, WAIST, 0.03, y1 - y0 - 0.30),
               (side * 0.88, (ROOF_F + 0.10 + SPLIT) / 2, ROOF - 0.08, 0.03, SPLIT - ROOF_F - 0.14), glass)
    door.box((side * 0.93, (y0 + y1) / 2, 0.98), (0.04, y1 - y0 - 0.06, 0.30), door_panel)
    door.box((side * 0.925, (y0 + y1) / 2, 1.15), (0.05, y1 - y0 - 0.06, 0.05), door_top)
    for z in (WAIST + 0.02, WAIST + 0.20):
        door.beam((side * (SKIN + 0.01), y0 + 0.12, z), (side * (SKIN + 0.21), y0 + 0.16, z), 0.045, 0.032, trim)
    door.box((side * (SKIN + 0.28), y0 + 0.16, WAIST + 0.12), (0.17, 0.10, 0.36), trim)
    door.box((side * (SKIN + 0.28), y0 + 0.11, WAIST + 0.14), (0.13, 0.012, 0.03), amber)  # tow-mirror clearance strip
    door.box((side * (SKIN + 0.28), y0 + 0.212, WAIST + 0.12), (0.14, 0.004, 0.33), mirror)

    y2, y3 = SPLIT + 0.005, CAB - 0.08
    rdoor = part("door_r" + s, (x, y3, SILL), chassis)
    rdoor.box((x, (y2 + y3) / 2, (SKIRT + WAIST) / 2), (0.05, y3 - y2, WAIST - SKIRT), paint)
    rdoor.box((side * (SKIN + 0.010), (y2 + y3) / 2, WAIST - 0.07), (0.018, y3 - y2, 0.14), cladding)
    rdoor.box((side * (SKIN + 0.016), (y2 + y3) / 2, SKIRT + 0.08), (0.032, y3 - y2, 0.16), cladding)
    rdoor.box((side * 0.93, (y2 + y3) / 2, 0.98), (0.04, y3 - y2 - 0.06, 0.30), door_panel)
    rdoor.prism((x - side * 0.01, (y2 + y3) / 2, WAIST, 0.03, y3 - y2 - 0.06),
                (side * 0.88, (y2 + ROOF_R - 0.06) / 2, ROOF - 0.08, 0.03, ROOF_R - 0.06 - y2 - 0.06), glass)
    chassis.box((side * (SKIN - 0.0225), (y3 + CAB) / 2, (SKIRT + RAIL) / 2), (0.045, CAB - y3, RAIL - SKIRT), paint)

    # C-clamp LED DRL signature around dark-housing dual-projector headlamps
    head = part("headlight_" + s, (side * 0.78, NOSE, 0.95), chassis)
    head.box((side * 0.79, NOSE - 0.015, 0.95), (0.34, 0.05, 0.28), trim)  # blacked-out bezel
    head.box((side * 0.77, NOSE - 0.026, 1.02), (0.22, 0.03, 0.08), headlight)  # upper projector
    head.box((side * 0.77, NOSE - 0.026, 0.89), (0.22, 0.03, 0.08), headlight)  # lower projector
    # C-clamp outer/top/bottom LED light bar
    head.box((side * 0.79, NOSE - 0.032, 1.075), (0.32, 0.022, 0.028), headlight)
    head.box((side * 0.79, NOSE - 0.032, 0.825), (0.32, 0.022, 0.028), headlight)
    head.box((side * 0.935, NOSE - 0.032, 0.95), (0.032, 0.022, 0.25), headlight)
    head.box((side * 0.978, NOSE + 0.07, 0.95), (0.048, 0.15, 0.22), amber)

    tail = part("taillight_" + s, (side * 0.935, TAIL, 1.0), chassis)
    tail.box((side * 0.935, TAIL + 0.02, 1.10), (0.12, 0.05, 0.22), taillight)
    tail.box((side * 0.935, TAIL + 0.02, 0.96), (0.12, 0.05, 0.06), clear)
    tail.box((side * 0.935, TAIL + 0.02, 0.84), (0.12, 0.05, 0.18), taillight)

    # Knobby mud-terrain tyres (outer radius kept at 0.40 m) + gunmetal 8-spoke beadlock wheels
    for end, y in (("f", AXLE_F), ("r", AXLE_R)):
        cx = side * TRACK_X
        wheel = part("wheel_" + end + s, (cx, y, AXLE_Z), chassis)
        wheel.wheel((cx, y, AXLE_Z), WHEEL - 0.018, 0.30, tyre, pocket, sides=16, hub_radius=0.25, outer=side)
        for lug in range(16):  # perimeter mud-terrain shoulder/tread lugs peaking at radius = 0.40 m
            la = math.tau * lug / 16
            ly, lz = y + math.cos(la) * (WHEEL - 0.012), AXLE_Z + math.sin(la) * (WHEEL - 0.012)
            ty, tz = y + math.cos(la) * WHEEL, AXLE_Z + math.sin(la) * WHEEL
            wheel.beam((cx, ly, lz), (cx, ty, tz), 0.31, 0.052, tyre)
        face = cx + side * 0.152
        wheel.disc((face, y, AXLE_Z), 0.25, 0.014, hub, axis="x", sides=16)  # beadlock outer ring
        wheel.disc((face + side * 0.005, y, AXLE_Z), 0.205, 0.012, pocket, axis="x", sides=16)
        for b in range(12):  # beadlock perimeter bolts
            ba = math.tau * b / 12
            wheel.box((face + side * 0.008, y + math.cos(ba) * 0.228, AXLE_Z + math.sin(ba) * 0.228),
                      (0.01, 0.018, 0.018), chrome)
        for k in range(8):  # 8 rugged gunmetal spokes
            a = math.tau * k / 8
            wheel.beam((face + side * 0.01, y + math.cos(a) * 0.055, AXLE_Z + math.sin(a) * 0.055),
                       (face + side * 0.01, y + math.cos(a) * 0.205, AXLE_Z + math.sin(a) * 0.205), 0.018, 0.046, hub)
        wheel.disc((face + side * 0.016, y, AXLE_Z), 0.068, 0.022, trim, axis="x", sides=10)
        wheel.disc((face + side * 0.029, y, AXLE_Z), 0.03, 0.006, BADGE["field"], axis="x", sides=8)

# Heavy faceted steel off-road winch bumper (matches the billboard truck front-and-center)
bumper_f = part("bumper_f", (0, NOSE - 0.08, 0.52), chassis)
bumper_f.box((0, NOSE - 0.08, 0.57), (1.16, 0.22, 0.28), trim)  # heavy center winch cradle
for s in (-1, 1):  # angled high-clearance off-road bumper wings + twin square LED pods
    bumper_f.prism((s * 0.80, NOSE - 0.05, 0.47, 0.52, 0.18),
                   (s * 0.83, NOSE - 0.05, 0.71, 0.56, 0.20), cladding)
    for px in (0.68, 0.84):
        bumper_f.box((s * px, NOSE - 0.152, 0.59), (0.09, 0.024, 0.075), trim)
        bumper_f.box((s * px, NOSE - 0.162, 0.59), (0.068, 0.014, 0.055), headlight)
    # Recovery shackle mounts + silver D-rings
    bumper_f.box((s * 0.44, NOSE - 0.20, 0.53), (0.06, 0.07, 0.10), cladding)
    bumper_f.box((s * 0.44, NOSE - 0.23, 0.48), (0.075, 0.035, 0.09), chrome)
# Central winch fairlead slot + cable hook + low bull-bar hoop + angled alloy skid plate
bumper_f.box((0, NOSE - 0.192, 0.58), (0.36, 0.024, 0.10), silver)
bumper_f.box((0, NOSE - 0.202, 0.58), (0.26, 0.018, 0.045), black)
bumper_f.box((0.06, NOSE - 0.215, 0.56), (0.05, 0.04, 0.06), chrome)
bumper_f.beam((-0.46, NOSE - 0.14, 0.71), (-0.38, NOSE - 0.17, 0.80), 0.045, 0.045, trim)
bumper_f.beam((0.46, NOSE - 0.14, 0.71), (0.38, NOSE - 0.17, 0.80), 0.045, 0.045, trim)
bumper_f.beam((-0.38, NOSE - 0.17, 0.80), (0.38, NOSE - 0.17, 0.80), 0.045, 0.045, trim)
bumper_f.prism((0, NOSE + 0.04, 0.35, 0.96, 0.24), (0, NOSE - 0.14, 0.45, 1.04, 0.10), silver)  # skid plate

# Heavy steel off-road rear step bumper + tow hitch
bumper_r = part("bumper_r", (0, TAIL + 0.07, 0.52), chassis)
bumper_r.box((0, TAIL + 0.07, 0.56), (2.04, 0.16, 0.22), cladding)
for s in (-1, 1):
    bumper_r.box((s * 0.74, TAIL + 0.152, 0.56), (0.09, 0.016, 0.055), clear)  # rear work/reverse pods
    bumper_r.box((s * 0.46, TAIL + 0.16, 0.50), (0.055, 0.05, 0.08), chrome)
bumper_r.box((0, TAIL + 0.155, 0.58), (0.40, 0.012, 0.11), plate)
bumper_r.box((0, TAIL + 0.14, 0.42), (0.07, 0.10, 0.07), chrome)
bumper_r.box((0, TAIL + 0.22, 0.42), (0.06, 0.16, 0.05), chrome)
bumper_r.beam((0, TAIL + 0.27, 0.44), (0, TAIL + 0.27, 0.48), 0.025, 0.025, chrome)
bumper_r.disc((0, TAIL + 0.27, 0.51), 0.025, 0.05, chrome, axis="z", sides=10)

record = oc.export("borg_220", parts, notes="The Borg 220 (item 378, quarry-ad off-road spec): full-size extended-cab 4x4 pickup with two-tone gunmetal cladding, winch bumper, C-clamp headlamps, pocket flares and lugged mud tyres. Wheels 0.40: zero 6 cm above the road.")
oc.preview("borg_220", record["size_m"], shots=(("front", 25, 10), ("side", 90, 4), ("back", 205, 12), ("top", 30, 50)))
