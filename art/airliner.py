"""A small airliner: two jet engines under a low wing, three wheels.

Run with:  python art/build.py airliner
Writes mods/base/models/airliner.glb and art/data/airliner.json.

An original design, not a copy of any real type: the plainest shape a twin-jet has, a
round nose, a row of windows, a swept wing, a fin with the tailplane at its foot. 22 m
span, 24 m long, 7.2 m to the top of the fin.

Parts:
  chassis     the body, the fin, the legs and the pilots' seats
  wing_l, wing_r       zero at the wing root
  engine_l, engine_r   an engine and its pylon; zero where the pylon meets the wing
  elevator    both halves of the tailplane's flap; zero on the hinge line (turns about X)
  rudder      the flap of the fin; zero on its hinge line
  wheel_n, wheel_l, wheel_r   zero on the axle

Roles: "paint" (the body; the game tints it), "stripe" (the band along the windows, the
fin and the engines; the game may tint it), "belly" (the underside and the wing), "glass",
"metal" (legs, the engines' lips), "dark" (inside the engines), "interior", "seat", "dial",
"tyre", "hub", "headlight" (lamps at the wing roots), "taillight" (a lamp on the fin).
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc

oc.reset()

paint = oc.mat("paint", "#eceae4", rough=0.5)
stripe = oc.mat("stripe", "#1f5d8c", rough=0.5)
belly = oc.mat("belly", "#b9bcc0", rough=0.5)
glass = oc.mat("glass", "#8fb4c8", rough=0.1)
metal = oc.mat("metal", "#8d9197", rough=0.4)
dark = oc.mat("dark", "#101113", rough=0.8)
inside = oc.mat("interior", "#2a2a2e")
seat = oc.mat("seat", "#4a4238")
dial = oc.mat("dial", "#cfc8ae", rough=0.5)
tyre = oc.mat("tyre", "#141414")
hub = oc.mat("hub", "#c9ccd0", rough=0.4)
headlight = oc.mat("headlight", "#e8e2c8", rough=0.3)
taillight = oc.mat("taillight", "#8f1410", rough=0.3)

parts = []


def part(name, origin, parent=None):
    p = oc.Part(name, origin, parent)
    parts.append(p)
    return p


LO, HI, HALF = 1.30, 3.90, 1.30      # the cabin's underside, its top, half its width
WAIST = 2.30                         # where the white starts
WING = 1.75                          # the wing's height at the root

chassis = part("chassis", (0, 0, 0))
chassis.loft((-12.00, 2.05, 2.75, 0.30), (-10.90, 1.50, 3.05, 1.00), paint)                # the nose
chassis.loft((-10.90, 1.50, 3.05, 1.00), (-9.90, LO, 3.05, HALF), paint)                   # under the windscreen
chassis.loft((-10.86, 3.05, 3.07, 0.98), (-9.90, 3.05, HI - 0.06, 1.22), glass)            # the windscreen
chassis.loft((-9.90, LO, WAIST, HALF), (6.00, LO, WAIST, HALF), belly)                     # the cabin, below the waist
chassis.loft((-9.90, WAIST, HI, HALF), (6.00, WAIST, HI, HALF), paint)                     # ...and above it
chassis.loft((6.00, LO, WAIST, HALF), (12.00, 3.00, 3.30, 0.25), belly)                    # the tail cone, rising
chassis.loft((6.00, WAIST, HI, HALF), (12.00, 3.30, 3.75, 0.25), paint)
for side in (1, -1):
    chassis.box((side * (HALF + 0.006), -2.00, 3.02), (0.012, 15.00, 0.34), glass)                    # the row of windows, as one band
    chassis.box((side * (HALF + 0.004), -2.00, 2.62), (0.012, 15.80, 0.16), stripe)                   # the stripe under it
    chassis.beam((side * 2.30, 0.90, WING - 0.20), (side * 2.30, 0.90, 0.50), 0.14, 0.14, metal)      # a main leg
    chassis.box((side * 1.36, -2.60, WING - 0.05), (0.10, 0.30, 0.20), headlight)                     # a landing lamp at the wing root
chassis.beam((0, -9.60, LO + 0.05), (0, -9.60, 0.40), 0.12, 0.12, metal)                   # the nose leg
# The fin, leaning back, and the fixed tailplane at its foot.
chassis.prism((0, 9.20, 3.70, 0.26, 3.60), (0, 11.20, 7.20, 0.14, 1.70), stripe)
chassis.box((0, 11.30, 7.22), (0.14, 0.16, 0.08), taillight)
for side in (1, -1):
    chassis.beam((side * 0.30, 10.00, 3.55), (side * 4.20, 11.40, 3.75), 2.40, 0.22, belly, end_width=1.10, end_height=0.10)

SEAT = (0.50, -10.30, 2.96)
oc.front_seat(chassis, SEAT, seat, width=0.46)
oc.front_seat(chassis, (-SEAT[0], SEAT[1], SEAT[2]), seat, width=0.46)
oc.binnacle(chassis, SEAT, 3.00, inside, dial)

rudder = part("rudder", (0, 11.40, 5.40), chassis)
rudder.prism((0, 11.55, 3.95, 0.16, 0.90), (0, 12.35, 7.15, 0.10, 0.60), stripe)

elevator = part("elevator", (0, 11.30, 3.65), chassis)
for side in (1, -1):
    elevator.beam((side * 0.50, 11.55, 3.57), (side * 4.20, 12.15, 3.75), 0.70, 0.12, belly, end_width=0.45, end_height=0.07)

for side, s in ((1, "l"), (-1, "r")):
    wing = part("wing_" + s, (side * HALF, -0.60, WING), chassis)
    wing.beam((side * 1.20, -0.80, WING), (side * 10.60, 2.60, 2.35), 5.00, 0.50, belly, end_width=1.50, end_height=0.14)
    wing.beam((side * 10.60, 2.60, 2.35), (side * 11.00, 2.95, 2.75), 1.50, 0.12, stripe, end_width=1.00, end_height=0.08)      # the turned-up tip
    engine = part("engine_" + s, (side * 4.20, -1.60, WING + 0.05), wing)
    engine.box((side * 4.20, -1.90, 1.55), (0.16, 1.80, 0.46), belly)                                        # the pylon
    engine.loft((-4.60, 0.56, 1.72, 0.58), (-3.90, 0.52, 1.76, 0.62), metal, faces={"front": dark}, cx=side * 4.20)     # the lip
    engine.loft((-3.90, 0.52, 1.76, 0.62), (-1.90, 0.62, 1.66, 0.52), stripe, cx=side * 4.20)                # the cowl
    engine.loft((-1.90, 0.76, 1.52, 0.38), (-1.10, 0.86, 1.42, 0.28), metal, faces={"back": dark}, cx=side * 4.20)      # the pipe

wheel_n = part("wheel_n", (0, -9.60, 0.38), chassis)
wheel_n.wheel((0, -9.60, 0.38), 0.38, 0.30, tyre, hub, sides=10)
for side, s in ((1, "l"), (-1, "r")):
    wheel = part("wheel_" + s, (side * 2.30, 0.90, 0.50), chassis)
    wheel.wheel((side * 2.30, 0.90, 0.50), 0.50, 0.50, tyre, hub, sides=10, outer=side)

record = oc.export("airliner", parts, notes="Small twin-jet airliner. Wings, engines, elevator, rudder and wheels are separate parts.")
oc.preview("airliner", record["size_m"], shots=(("front", 35, 18), ("back", 215, 18), ("side", 90, 6), ("top", 35, 70)))
