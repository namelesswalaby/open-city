"""A jet fighter: one seat, one engine, swept wings, three wheels.

Run with:  python art/build.py jet
Writes mods/base/models/jet.glb and art/data/jet.json.

An original design, not a copy of any real type: a pointed nose, a bubble canopy, an
intake on each side, swept wings low on the body, one fin. 9.4 m span, 13 m long, 3.6 m
to the top of the fin.

Parts:
  chassis     the body, the intakes, the fin, the legs and the seat
  wing_l, wing_r   zero at the wing root
  elevator    both tailplanes, which turn whole; zero on their hinge line (turns about X)
  rudder      the flap of the fin; zero on its hinge line
  wheel_n, wheel_l, wheel_r   zero on the axle

Roles: "paint" (the game tints it), "stripe" (the nose, the wing tips, the fin's top),
"glass", "metal" (legs, the jet pipe), "dark" (the mouths of the intakes and the pipe),
"interior", "seat", "dial", "tyre", "hub", "headlight" (a lamp on the nose leg),
"taillight" (a lamp on the fin).
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc

oc.reset()

paint = oc.mat("paint", "#7d8790", rough=0.6)
stripe = oc.mat("stripe", "#30353b", rough=0.6)
glass = oc.mat("glass", "#8fb4c8", rough=0.1)
metal = oc.mat("metal", "#8d9197", rough=0.5)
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


LO, HI = 0.72, 1.72          # the body's underside and back
MID = 1.18                   # the height the wings and tailplanes are at

chassis = part("chassis", (0, 0, 0))
chassis.loft((-6.50, 1.20, 1.30, 0.04), (-5.60, 1.02, 1.50, 0.22), stripe)                 # the tip of the nose
chassis.loft((-5.60, 1.02, 1.50, 0.22), (-4.50, 0.80, HI, 0.45), paint)                    # the nose
chassis.loft((-4.50, 0.80, HI, 0.45), (-2.30, LO, HI, 0.55), paint)                        # round the cockpit
chassis.loft((-2.30, LO, HI, 0.55), (3.60, LO + 0.04, HI, 0.60), paint)                    # the body
chassis.loft((3.60, LO + 0.04, HI, 0.60), (5.90, 0.92, 1.60, 0.46), paint)                 # narrowing to the pipe
chassis.loft((5.90, 0.96, 1.56, 0.42), (6.50, 1.00, 1.52, 0.36), metal, faces={"back": dark})      # the jet pipe
chassis.loft((-4.30, HI, HI + 0.04, 0.30), (-3.30, HI, 2.20, 0.33), glass)                 # the canopy: up...
chassis.loft((-3.30, HI, 2.20, 0.33), (-1.90, HI, 1.84, 0.28), glass)                      # ...and down again
chassis.loft((-1.90, HI, 1.84, 0.28), (1.50, HI, 1.74, 0.20), paint)                       # the spine behind it
for side in (1, -1):
    chassis.loft((-2.70, 0.86, 1.56, 0.30), (1.20, 0.84, 1.60, 0.30), paint, faces={"front": dark}, cx=side * 0.84)     # an intake
    chassis.beam((side * 1.30, 1.10, 0.86), (side * 1.30, 1.10, 0.26), 0.07, 0.07, metal)                         # a main leg
chassis.beam((0, -3.70, 0.80), (0, -3.70, 0.24), 0.07, 0.07, metal)                        # the nose leg
chassis.box((0, -3.78, 0.56), (0.12, 0.03, 0.10), headlight)
# The fin, leaning back, and its lamp.
chassis.prism((0, 4.70, HI, 0.10, 2.40), (0, 5.75, 3.60, 0.06, 0.95), paint, faces={"top": stripe})
chassis.box((0, 5.80, 3.62), (0.07, 0.10, 0.05), taillight)

SEAT = (0.0, -3.25, 1.70)
oc.front_seat(chassis, SEAT, seat, width=0.44)
oc.binnacle(chassis, SEAT, HI - 0.06, inside, dial)

rudder = part("rudder", (0, 5.95, 2.65), chassis)
rudder.prism((0, 6.12, 1.78, 0.07, 0.42), (0, 6.40, 3.56, 0.05, 0.32), paint, faces={"top": stripe})

elevator = part("elevator", (0, 5.40, MID), chassis)
for side in (1, -1):
    elevator.beam((side * 0.50, 5.30, MID), (side * 2.30, 6.30, MID), 1.50, 0.10, paint, end_width=0.70, end_height=0.05)

for side, s in ((1, "l"), (-1, "r")):
    wing = part("wing_" + s, (side * 0.60, 1.20, MID), chassis)
    wing.beam((side * 0.60, 0.90, MID), (side * 4.10, 2.90, MID), 3.60, 0.18, paint, end_width=1.50, end_height=0.08)
    wing.beam((side * 4.10, 2.90, MID), (side * 4.70, 3.25, MID), 1.50, 0.08, stripe, end_width=1.10, end_height=0.06)

wheel_n = part("wheel_n", (0, -3.70, 0.22), chassis)
wheel_n.wheel((0, -3.70, 0.22), 0.22, 0.12, tyre, hub, sides=8)
for side, s in ((1, "l"), (-1, "r")):
    wheel = part("wheel_" + s, (side * 1.30, 1.10, 0.26), chassis)
    wheel.wheel((side * 1.30, 1.10, 0.26), 0.26, 0.15, tyre, hub, sides=8, outer=side)

record = oc.export("jet", parts, notes="Jet fighter: one seat, swept wings, tricycle gear. Wings, tailplanes (one part, all-moving), rudder and wheels are separate parts.")
oc.preview("jet", record["size_m"], shots=(("front", 35, 18), ("back", 215, 18), ("side", 90, 6), ("top", 35, 70)))
