"""A light helicopter: a glazed cabin for two, a tail boom, skids.

Run with:  python art/build.py helicopter
Writes mods/base/models/helicopter.glb and art/data/helicopter.json.

An original design, the plainest shape the kind has: a cabin that is mostly window, an
engine housing behind it under the rotor, a thin boom to a small fin and tail rotor, two
skids. 9 m across the rotor, 9.6 m long, 2.9 m high.

Parts:
  chassis      cabin, engine housing, boom, fin, skids, seats
  rotor        the mast head and two blades; zero on the mast (spins about the upright)
  tail_rotor   two small blades; zero at its hub (spins about the axis across the body)

Roles: "paint" (the game tints it), "stripe" (a band along the cabin and boom), "glass",
"metal" (skids, mast, engine), "prop" (the blades), "interior", "seat", "dial",
"headlight" (a lamp under the nose), "taillight" (a lamp on the fin).
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc

oc.reset()

paint = oc.mat("paint", "#c8392b", rough=0.5)
stripe = oc.mat("stripe", "#f0ede6", rough=0.5)
glass = oc.mat("glass", "#8fb4c8", rough=0.1)
metal = oc.mat("metal", "#55595f", rough=0.5)
prop = oc.mat("prop", "#1c1d1f", rough=0.6)
inside = oc.mat("interior", "#2a2a2e")
seat = oc.mat("seat", "#4a4238")
dial = oc.mat("dial", "#cfc8ae", rough=0.5)
headlight = oc.mat("headlight", "#e8e2c8", rough=0.3)
taillight = oc.mat("taillight", "#8f1410", rough=0.3)

parts = []


def part(name, origin, parent=None):
    p = oc.Part(name, origin, parent)
    parts.append(p)
    return p


FLOOR, WAIST, ROOF, HALF = 0.50, 1.15, 2.05, 0.78      # the cabin
NOSE, FRONT, BACK = -2.90, -2.10, 0.50                 # the tip of the nose, where the cabin is full width, its back wall
MAST = (0, 0.10)                                        # where the rotor stands (x, y)
TOP = 2.50                                              # the height of the blades

chassis = part("chassis", (0, 0, 0))
chassis.loft((NOSE, 0.72, WAIST - 0.05, 0.40), (FRONT, FLOOR, WAIST, HALF), paint)          # the nose, below the glass
chassis.loft((NOSE + 0.04, WAIST - 0.05, 1.52, 0.38), (FRONT, WAIST, ROOF - 0.08, HALF - 0.02), glass)   # the bubble
chassis.loft((FRONT, FLOOR, WAIST, HALF), (BACK, FLOOR + 0.04, WAIST, HALF), paint)         # the cabin, below the glass
chassis.box((0, (FRONT + BACK) / 2, ROOF - 0.03), (HALF * 2, BACK - FRONT, 0.06), paint)    # the roof
chassis.box((0, BACK - 0.02, (WAIST + ROOF) / 2), (HALF * 2, 0.04, ROOF - WAIST), paint)    # the back wall
chassis.box((0, (FRONT + BACK) / 2, FLOOR + 0.03), (HALF * 2 - 0.1, BACK - FRONT, 0.06), inside)   # the floor
chassis.box((0, FRONT + 0.25, WAIST - 0.10), (HALF * 2 - 0.1, 0.36, 0.20), inside)          # the dash
for side in (1, -1):
    chassis.box((side * (HALF - 0.01), (FRONT + BACK) / 2, (WAIST + ROOF) / 2 - 0.03), (0.02, BACK - FRONT, ROOF - WAIST - 0.06), glass)   # side windows
    chassis.box((side * (HALF - 0.005), -0.75, (WAIST + ROOF) / 2), (0.035, 0.07, ROOF - WAIST), paint)                                  # the door post
    chassis.box((side * (HALF + 0.004), (FRONT + BACK) / 2, WAIST - 0.12), (0.012, BACK - FRONT, 0.10), stripe)
    # A skid and the two legs to it.
    chassis.beam((side * 1.00, -2.10, 0.06), (side * 1.00, 1.30, 0.06), 0.08, 0.08, metal)
    chassis.beam((side * 1.00, -2.10, 0.06), (side * 1.00, -2.45, 0.22), 0.08, 0.08, metal)         # its turned-up toe
    for y in (-1.45, 0.25):
        chassis.beam((side * 0.55, y, FLOOR + 0.02), (side * 1.00, y, 0.08), 0.07, 0.06, metal)
chassis.box((0, NOSE + 0.30, 0.66), (0.16, 0.10, 0.08), headlight)
# The engine housing, the mast, the boom and the fin.
chassis.loft((BACK, 0.80, ROOF + 0.12, 0.55), (2.00, 1.20, ROOF - 0.05, 0.30), paint, faces={"back": metal})
chassis.box((0, 0.10, ROOF + 0.10), (0.70, 1.50, 0.20), paint)                              # the fairing under the rotor
chassis.beam((MAST[0], MAST[1], ROOF + 0.15), (MAST[0], MAST[1], TOP - 0.04), 0.10, 0.10, metal)
chassis.loft((2.00, 1.42, 1.78, 0.20), (6.30, 1.62, 1.82, 0.07), paint)                     # the boom
chassis.prism((0, 6.05, 1.10, 0.07, 0.70), (0, 6.40, 2.65, 0.05, 0.40), paint, faces={"top": stripe})      # the fin, up and down
chassis.box((0, 5.60, 1.72), (1.50, 0.45, 0.05), paint)                                     # a small tailplane
chassis.box((0, 6.42, 2.67), (0.06, 0.08, 0.05), taillight)

SEAT = (0.36, -1.25, 1.17)
oc.front_seat(chassis, SEAT, seat, width=0.44)
oc.front_seat(chassis, (-SEAT[0], SEAT[1], SEAT[2]), seat, width=0.44)
oc.binnacle(chassis, SEAT, WAIST, inside, dial)

rotor = part("rotor", (MAST[0], MAST[1], TOP), chassis)
rotor.box((MAST[0], MAST[1], TOP), (0.30, 0.30, 0.10), metal)
for side in (1, -1):
    rotor.beam((MAST[0] + side * 0.15, MAST[1], TOP), (MAST[0] + side * 4.50, MAST[1], TOP), 0.30, 0.05, prop, end_width=0.24, end_height=0.03)

tail_rotor = part("tail_rotor", (0.14, 6.25, 1.90), chassis)
tail_rotor.box((0.14, 6.25, 1.90), (0.08, 0.10, 0.10), metal)
for up in (1, -1):
    tail_rotor.beam((0.16, 6.25, 1.90 + up * 0.05), (0.16, 6.25, 1.90 + up * 0.62), 0.03, 0.14, prop)

record = oc.export("helicopter", parts, notes="Light helicopter. The rotor (spins about the upright) and the tail rotor (spins about the axis across the body) are separate parts.")
oc.preview("helicopter", record["size_m"], shots=(("front", 35, 18), ("back", 215, 18), ("side", 90, 6), ("top", 35, 70)))
