"""A drivable medium cab-over-engine commercial box truck, 6.6 m long, 2.34 m wide, 3.08 m high:
a tilting flat-nose two-seat cab with deep windscreen, an aerodynamic wind deflector over the cab,
exposed steel chassis rails, side underrun bars and fuel tank, and an aluminium cargo Luton/box body
with twin rear cargo doors and a tail-lift bumper.

Run with: python art/build.py box_truck
Writes mods/base/models/box_truck.glb, art/data/box_truck.json and front/back previews.

Conventions match art/van.py and art/pickup.py:
- Front is at -Y (game +Z). +X is the truck's left.
- Axles at z = 0.34 above zero; 0.44 m wheels (road at -0.10 m); 3.80 m wheelbase (axles at +/-1.90 m).
- 16 separate parts: chassis, windscreen, deflector, door_fl, door_fr, door_bl, door_br,
  bumper_f, bumper_r, headlight_l, headlight_r, taillight_l, taillight_r,
  wheel_fl, wheel_fr, wheel_rl, wheel_rr.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc

oc.reset()

cab_paint = oc.mat("paint", "#e6e2d8", rough=0.48)    # cab colour (tinted per truck, or white with brand livery)
box_wall = oc.mat("roof", "#eceae4", rough=0.58)      # aluminium cargo box sides (can match or stay clean white)
stripe = oc.mat("stripe", "#27508c", rough=0.48)      # cargo box company belt stripe
trim = oc.mat("trim", "#222428", rough=0.78)          # chassis frame, grille, bumpers, mudguards
metal = oc.mat("metal", "#959ca3", rough=0.40)        # corner extrusions, fuel tank, latches, step bars
glass = oc.mat("glass", "#8fb4c8", rough=0.10)
inside = oc.mat("interior", "#1d1d20")
seat = oc.mat("seat", "#38383d")
dial = oc.mat("dial", "#cfc8ae", rough=0.50)
amber = oc.mat("amber", "#e09b24", rough=0.35)
headlight = oc.mat("headlight", "#e8e2c8", rough=0.30)
taillight = oc.mat("taillight", "#941612", rough=0.30)
tyre = oc.mat("tyre", "#141414")
hub = oc.mat("hub", "#9ca0a6", rough=0.40)
plate = oc.mat("plate", "#e4e0cf", rough=0.60)

parts = []


def part(name, origin, parent=None):
    p = oc.Part(name, origin, parent)
    parts.append(p)
    return p


NOSE, CAB_BACK, BOX_F, TAIL = -3.25, -1.35, -1.18, 3.25
CAB_HALF, BOX_HALF = 1.04, 1.16
FRAME_LO, FRAME_HI = 0.34, 0.76
CAB_FLOOR, WAIST, CAB_ROOF, BOX_ROOF = 0.78, 1.46, 2.38, 2.98
AXLE_F, AXLE_R, AXLE_Z, WHEEL = -1.90, 1.90, 0.34, 0.44

chassis = part("chassis", (0, 0, FRAME_LO))
# Heavy twin steel C-channel chassis rails running nose to tail + crossmembers
for s in (1, -1):
    chassis.box((s * 0.46, 0.0, (FRAME_LO + FRAME_HI) * 0.5), (0.14, TAIL - NOSE - 0.3, FRAME_HI - FRAME_LO), trim)
    # Fuel tank (right) & battery/air tank + side underrun guard bars between axles
    chassis.box((s * 0.84, 0.05, 0.54), (0.38, 1.15, 0.36), metal if s < 0 else trim)
    chassis.beam((s * 1.04, -0.85, 0.52), (s * 1.04, 1.10, 0.52), 0.05, 0.12, metal)
    # Rear mudguards
    chassis.box((s * 0.96, AXLE_R, 0.80), (0.44, 1.16, 0.08), trim)

# Cab-over lower tub, grille, seats & roof
chassis.loft((NOSE, CAB_FLOOR - 0.14, WAIST, CAB_HALF), (CAB_BACK, CAB_FLOOR - 0.14, WAIST, CAB_HALF), cab_paint, {"top": inside})
chassis.box((0, NOSE - 0.012, 1.02), (1.56, 0.03, 0.34), trim)
chassis.box((0, (NOSE + 0.18 + CAB_BACK) * 0.5, CAB_ROOF - 0.04), (CAB_HALF * 2 - 0.06, CAB_BACK - NOSE - 0.18, 0.08), cab_paint)
chassis.box((0, CAB_BACK - 0.04, (WAIST + CAB_ROOF) * 0.5), (CAB_HALF * 2 - 0.04, 0.08, CAB_ROOF - WAIST), cab_paint)

SEAT = (0.52, -2.18, 1.38)
oc.front_seat(chassis, SEAT, seat)
oc.front_seat(chassis, (-SEAT[0], SEAT[1], SEAT[2]), seat)
oc.binnacle(chassis, SEAT, WAIST, inside, dial)

for s in (1, -1):
    chassis.prism((s * (CAB_HALF - 0.05), NOSE + 0.05, WAIST, 0.09, 0.09), (s * (CAB_HALF - 0.06), NOSE + 0.22, CAB_ROOF - 0.06, 0.08, 0.08), cab_paint)
    chassis.box((s * (CAB_HALF - 0.05), CAB_BACK - 0.08, (WAIST + CAB_ROOF) * 0.5), (0.09, 0.16, CAB_ROOF - WAIST), cab_paint)
    # Cab step stirrup & wide west-coast mirror loop
    chassis.box((s * (CAB_HALF - 0.02), -2.45, 0.52), (0.14, 0.42, 0.06), metal)
    chassis.box((s * (CAB_HALF + 0.14), -2.96, 1.76), (0.06, 0.18, 0.38), trim)

# Cargo box body (y = -1.18 to +3.25, z = 0.82 to 2.98) with aluminium corner posts, rub rails & company stripe
BOX_LO = 0.82
chassis.box((0, (BOX_F + TAIL) * 0.5, (BOX_LO + BOX_ROOF) * 0.5), (BOX_HALF * 2, TAIL - BOX_F, BOX_ROOF - BOX_LO), box_wall, {"back": inside})
# Corner aluminium extrusions & roof perimeter rail + clearance marker lamps
chassis.box((0, (BOX_F + TAIL) * 0.5, BOX_ROOF + 0.015), (BOX_HALF * 2 + 0.03, TAIL - BOX_F + 0.03, 0.05), metal)
for s in (1, -1):
    chassis.box((s * (BOX_HALF + 0.012), (BOX_F + TAIL) * 0.5, 1.88), (0.025, TAIL - BOX_F - 0.12, 0.28), stripe)
    for rz in (1.18, 1.50, 2.38):
        chassis.box((s * (BOX_HALF + 0.015), (BOX_F + TAIL) * 0.5, rz), (0.03, TAIL - BOX_F - 0.06, 0.05), metal)
    for py in (BOX_F + 0.04, TAIL - 0.04):
        chassis.box((s * (BOX_HALF - 0.02), py, (BOX_LO + BOX_ROOF) * 0.5), (0.09, 0.09, BOX_ROOF - BOX_LO), metal)
    chassis.box((s * (BOX_HALF - 0.18), BOX_F - 0.02, BOX_ROOF - 0.08), (0.14, 0.03, 0.07), amber)

# Separate roof wind-deflector fairing over cab
fairing = part("deflector", (0, CAB_BACK, CAB_ROOF), chassis)
fairing.loft((NOSE + 0.55, CAB_ROOF, CAB_ROOF + 0.06, CAB_HALF - 0.14), (BOX_F + 0.02, CAB_ROOF, BOX_ROOF - 0.04, BOX_HALF - 0.08), cab_paint)

# Panoramic cab-over windscreen
screen = part("windscreen", (0, NOSE + 0.06, WAIST), chassis)
screen.prism((0, NOSE + 0.03, WAIST + 0.02, CAB_HALF * 2 - 0.16, 0.03), (0, NOSE + 0.20, CAB_ROOF - 0.08, CAB_HALF * 2 - 0.18, 0.03), glass)

# Cab doors
for s, tag in ((1, "l"), (-1, "r")):
    d = part("door_f" + tag, (s * CAB_HALF, NOSE + 0.22, CAB_FLOOR), chassis)
    d.box((s * (CAB_HALF - 0.02), (-2.95 + CAB_BACK + 0.16) * 0.5, (CAB_FLOOR - 0.10 + WAIST) * 0.5), (0.05, 1.48, WAIST - CAB_FLOOR + 0.10), cab_paint)
    d.box((s * (CAB_HALF - 0.03), (-2.88 + CAB_BACK + 0.18) * 0.5, (WAIST + CAB_ROOF - 0.08) * 0.5), (0.03, 1.38, CAB_ROOF - WAIST - 0.12), glass)
    d.box((s * (CAB_HALF + 0.015), CAB_BACK - 0.26, 1.28), (0.03, 0.16, 0.05), trim)

# Twin full-height rear cargo barn doors with vertical locking bars
for s, tag in ((1, "l"), (-1, "r")):
    bd = part("door_b" + tag, (s * (BOX_HALF - 0.06), TAIL, BOX_LO), chassis)
    bd.box((s * (BOX_HALF - 0.04) * 0.5, TAIL - 0.025, (BOX_LO + 0.04 + BOX_ROOF - 0.04) * 0.5), (BOX_HALF - 0.08, 0.05, BOX_ROOF - BOX_LO - 0.08), box_wall)
    bd.box((s * 0.22, TAIL + 0.015, (BOX_LO + 0.08 + BOX_ROOF - 0.08) * 0.5), (0.035, 0.035, BOX_ROOF - BOX_LO - 0.16), metal)

# Front & rear tail-lift bumpers + lamps + wheels
bf = part("bumper_f", (0, NOSE - 0.06, 0.54), chassis)
bf.box((0, NOSE - 0.06, 0.54), (CAB_HALF * 2 + 0.06, 0.16, 0.28), trim)
bf.box((0, NOSE - 0.145, 0.52), (0.52, 0.015, 0.12), plate)

br = part("bumper_r", (0, TAIL + 0.08, 0.54), chassis)
br.box((0, TAIL + 0.08, 0.54), (BOX_HALF * 2 - 0.04, 0.16, 0.24), metal)

for s, tag in ((1, "l"), (-1, "r")):
    hl = part("headlight_" + tag, (s * 0.76, NOSE, 0.80), chassis)
    hl.box((s * 0.76, NOSE - 0.015, 0.80), (0.32, 0.04, 0.20), headlight)
    tl = part("taillight_" + tag, (s * 0.88, TAIL, 0.56), chassis)
    tl.box((s * 0.88, TAIL + 0.165, 0.56), (0.34, 0.03, 0.14), taillight)

for wx, wy, tag, out in ((0.94, AXLE_F, "wheel_fl", 1), (-0.94, AXLE_F, "wheel_fr", -1), (0.94, AXLE_R, "wheel_rl", 1), (-0.94, AXLE_R, "wheel_rr", -1)):
    w = part(tag, (wx, wy, AXLE_Z), chassis)
    w.wheel((wx, wy, AXLE_Z), WHEEL, 0.28 if wy < 0 else 0.42, tyre, hub, sides=14, outer=out)

record = oc.export("box_truck", parts, notes=(
    "Medium cab-over commercial box truck: 6.6 x 2.34 x 3.04 m, wheelbase 3.8 m, 0.44 m wheels, "
    "17 detachable parts."
))
oc.preview("box_truck", record["size_m"], shots=(("front", 33, 15), ("back", 213, 15)))
