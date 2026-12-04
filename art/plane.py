"""A light aircraft: high wing, one engine, two seats side by side, three wheels.

Run with:  python art/build.py plane
Writes mods/base/models/plane.glb and art/data/plane.json.

An original design, not a copy of any real type: the plainest shape a small aeroplane can
have, so it reads at a glance from the ground and from the cockpit. 10.4 m span, 7.2 m long,
2.75 m to the top of the fin.

Parts (each hinged where the real thing is, so the game can move it or knock it off):
  chassis     the body, the wing's centre section, the fixed tail, the legs, struts and seats
  wing_l, wing_r        the wing outboard of the cabin; zero at the wing root
  aileron_l, aileron_r  the flap of the outer trailing edge; zero on its hinge line (turns about X)
  elevator    the flap of the tailplane; zero on its hinge line (turns about X)
  rudder      the flap of the fin; zero on its hinge line (turns about the upright)
  propeller   two blades and a spinner; zero at the hub (spins about the plane's length)
  wheel_n, wheel_l, wheel_r   nose wheel and main wheels; zero on the axle

Roles: "paint" (the body and wing; the game tints it), "stripe" (a band along the body, the
wing tips and the fin's top; the game may tint it), "glass", "metal" (legs, struts,
spinner), "prop" (the blades), "interior", "seat", "dial", "tyre", "hub", "headlight" (the
landing lamp in the nose), "taillight" (a lamp on the fin).
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc

oc.reset()

paint = oc.mat("paint", "#e6e2d6", rough=0.5)
stripe = oc.mat("stripe", "#a02c2c", rough=0.5)
glass = oc.mat("glass", "#8fb4c8", rough=0.1)
metal = oc.mat("metal", "#8d9197", rough=0.5)
prop = oc.mat("prop", "#1c1d1f", rough=0.6)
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


# Along the length (m; the nose is towards -Y): the cowl's front, the firewall (where the
# windscreen starts), the back of the cabin, the end of the tail cone.
NOSE, FIRE, CAB_R, TAIL = -2.55, -1.25, 0.95, 4.25
# Heights: cabin floor, waist (where the glass starts), cabin roof, the wing's underside and top.
FLOOR, WAIST, ROOF, WING_LO, WING_HI = 0.55, 1.20, 1.86, 1.87, 2.04
HALF = 0.58                 # half the cabin's width
ROOT, TIP = 0.58, 5.20      # the wing, from the cabin side to the tip
LEAD, TRAIL = -0.875, 0.575 # its leading and trailing edges
HINGE = 0.275               # the aileron's hinge line

chassis = part("chassis", (0, 0, 0))
chassis.loft((NOSE, 0.66, 1.32, 0.40), (FIRE, FLOOR, 1.22, HALF), paint, faces={"front": metal})      # the cowl
chassis.box((0, NOSE - 0.012, 0.82), (0.16, 0.02, 0.10), headlight)                                    # the landing lamp
chassis.loft((FIRE, FLOOR, WAIST, HALF), (CAB_R, FLOOR + 0.03, WAIST, HALF), paint)                    # the cabin, below the glass
chassis.loft((CAB_R, FLOOR + 0.05, ROOF - 0.06, HALF - 0.02), (TAIL, 1.12, 1.46, 0.09), paint)         # the tail cone
chassis.box((0, -0.15, (WING_LO + WING_HI) / 2), (ROOT * 2, 1.45, WING_HI - WING_LO), paint)           # the wing over the cabin
chassis.box((0, -0.15, 0.60), (1.10, 2.10, 0.06), inside)                                              # the floor
chassis.box((0, FIRE + 0.20, 1.10), (1.10, 0.40, 0.20), inside)                                        # the dash
chassis.prism((0, FIRE + 0.02, WAIST, 1.12, 0.03), (0, -0.82, ROOF, 1.12, 0.03), glass)                # the windscreen, leaning back
for side in (1, -1):
    chassis.box((side * (HALF - 0.01), 0.02, 1.53), (0.02, 1.80, 0.64), glass)                         # side windows
    chassis.box((side * (HALF - 0.005), 0.06, 1.53), (0.035, 0.08, 0.66), paint)                       # the door post
    chassis.box((side * (HALF + 0.004), -0.15, 1.04), (0.012, 2.20, 0.10), stripe)                     # the band along the body
    chassis.loft((NOSE + 0.1, 1.00, 1.09, 0.02), (FIRE, 0.99, 1.09, 0.02), stripe, cx=side * 0.50)     # ... and along the cowl
    chassis.beam((side * 0.50, 0.38, 0.60), (side * 1.12, 0.38, 0.23), 0.07, 0.05, metal)              # a main leg
    chassis.beam((side * (HALF - 0.01), -0.25, 0.62), (side * 2.50, -0.20, WING_LO), 0.10, 0.05, metal)   # a wing strut
chassis.beam((0, -1.95, 0.64), (0, -2.00, 0.21), 0.06, 0.06, metal)                                    # the nose leg

SEAT = (0.27, -0.25, 1.17)
oc.front_seat(chassis, SEAT, seat, width=0.44)
oc.front_seat(chassis, (-SEAT[0], SEAT[1], SEAT[2]), seat, width=0.44)
oc.binnacle(chassis, SEAT, WAIST, inside, dial)

# The fixed tail: a fin leaning back, and a tailplane.
chassis.prism((0, 3.60, 1.40, 0.07, 0.70), (0, 3.925, 2.70, 0.05, 0.25), paint, faces={"top": stripe})
chassis.box((0, 3.75, 1.38), (3.20, 0.60, 0.07), paint)
chassis.box((0, 3.93, 2.72), (0.07, 0.10, 0.05), taillight)

rudder = part("rudder", (0, 4.00, 2.05), chassis)
rudder.prism((0, 4.15, 1.46, 0.05, 0.40), (0, 4.20, 2.70, 0.04, 0.30), paint, faces={"top": stripe})
elevator = part("elevator", (0, 4.05, 1.38), chassis)
for side in (1, -1):
    elevator.box((side * 0.83, 4.22, 1.38), (1.54, 0.34, 0.05), paint)                                  # in two halves, clear of the rudder

for side, s in ((1, "l"), (-1, "r")):
    wing = part("wing_" + s, (side * ROOT, -0.15, 1.95), chassis)
    inner = (ROOT + 2.9) / 2
    wing.prism((side * inner, -0.15, WING_LO, 2.9 - ROOT, TRAIL - LEAD), (side * inner, -0.12, WING_HI, 2.9 - ROOT, TRAIL - LEAD - 0.20), paint)
    outer = (2.9 + TIP - 0.32) / 2
    wing.prism((side * outer, (LEAD + HINGE) / 2, WING_LO, TIP - 0.32 - 2.9, HINGE - LEAD), (side * outer, (LEAD + HINGE) / 2 + 0.03, WING_HI, TIP - 0.32 - 2.9, HINGE - LEAD - 0.16), paint)
    wing.prism((side * (TIP - 0.16), (LEAD + HINGE) / 2, WING_LO, 0.32, HINGE - LEAD), (side * (TIP - 0.19), (LEAD + HINGE) / 2 + 0.03, WING_HI, 0.26, HINGE - LEAD - 0.20), stripe)   # the tip
    aileron = part("aileron_" + s, (side * 4.0, HINGE, 1.95), wing)
    aileron.prism((side * 4.0, (HINGE + TRAIL) / 2, WING_LO + 0.03, 2.2, TRAIL - HINGE), (side * 4.0, (HINGE + TRAIL) / 2 - 0.03, WING_HI - 0.05, 2.2, TRAIL - HINGE - 0.08), paint)

propeller = part("propeller", (0, NOSE - 0.15, 1.02), chassis)
propeller.loft((NOSE - 0.36, 0.99, 1.05, 0.03), (NOSE, 0.87, 1.17, 0.15), metal)                       # the spinner
for side in (1, -1):
    propeller.beam((side * 0.10, NOSE - 0.14, 1.02), (side * 0.95, NOSE - 0.14, 1.02), 0.03, 0.16, prop, end_height=0.10)

wheel_n = part("wheel_n", (0, -2.00, 0.19), chassis)
wheel_n.wheel((0, -2.00, 0.19), 0.19, 0.11, tyre, hub, sides=8)
for side, s in ((1, "l"), (-1, "r")):
    wheel = part("wheel_" + s, (side * 1.15, 0.38, 0.21), chassis)
    wheel.wheel((side * 1.15, 0.38, 0.21), 0.21, 0.13, tyre, hub, sides=8, outer=side)

record = oc.export("plane", parts, notes="Light aircraft: high wing, tricycle gear, two seats. Control surfaces, propeller, wings and wheels are separate parts hinged where the real ones are.")
oc.preview("plane", record["size_m"], shots=(("front", 35, 18), ("back", 215, 18), ("side", 90, 6), ("top", 35, 70)))
