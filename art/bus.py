"""The city bus (queue item 182; the service is Iteration 362, mods/base/scripts/buses.gd).

Run with:  python art/build.py bus
Writes mods/base/models/bus.glb, art/data/bus.json and art/data/bus_front.png, _back.png.

Its own design, after no real operator: a low-floor single-decker, 11 m long, 2.5 m wide and
3.1 m tall, in the city's blue (the vehicle file's "color", which the game puts on the "paint"
role) with a cream roof and window surround ("roof"), a mustard belt and mustard doors, a dark
skirt. A deep wraparound windscreen with a destination board over it (the game writes the route's
name on the board: core/vehicle.gd "sign", the text from the route file), two double doors on the
kerb side (the model's -X, the game's -x: traffic keeps right), the driver's cab on the other side,
long windows down both sides you see the people through, ceiling lamps that light at night ("lamp").

Every point the service reads is in mods/base/vehicles/bus.json and this script is built round
them, not the other way round:
  driver seat   [0.75, 1.5, 4.7]                 here (0.75, -4.7, 1.5)
  doors         entrances at game z 4.4 and -0.6, 1.1 m wide, on the -x side
  inside        x -0.9..0.9, y 0.45..2.6, z -4.6..3.6 (the people stand in it: the floor's top is 0.45)
  wheels        wheel_base 5.8 (axles at +/-2.9), radius 0.5, track 2.1
The game hangs the body from the wheels with the axles about 0.11 under the file's wheel_y
(0.55), so the axles here are at 0.44 and the road is at -0.06.

The front is at -Y here (the game's +Z). +X is the bus's left. Blender (x, y, z) is the game's
(x, -z, y).

Parts (the record lists them all):
  chassis                     the shell, floor, roof, cab, seats, poles, lamps.
  windscreen                  breakable glass.
  door_f, door_m              the front and middle doors (two leaves each, one part), origin at
                              the doorway's middle at the floor: core/vehicle.gd hides them while
                              the service has the doors open (the figure's "doors").
  headlight_l/_r, taillight_l/_r, bumper_f, bumper_r
  wheel_fl, wheel_fr, wheel_rl, wheel_rr   origin on the axle; the game turns them.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc

oc.reset()

paint = oc.mat("paint", "#2f6d9e", rough=0.45)
roof_paint = oc.mat("roof", "#e8e4d8", rough=0.5)
belt = oc.mat("stripe", "#d9a521", rough=0.5)
door_paint = oc.mat("door", "#d9a521", rough=0.5)
skirt = oc.mat("skirt", "#55585c", rough=0.8)          # (item 269: was near black, a black slab when the bus tips or is seen low at night)
under = oc.mat("under", "#3a3d41", rough=0.9)
glass = oc.mat("glass", "#8fb4c8", rough=0.1)
trim = oc.mat("trim", "#1e2023", rough=0.7)
lining = oc.mat("lining", "#c9c5b8", rough=0.8)
floor_mat = oc.mat("floor", "#4a4d52", rough=0.9)
seat_mat = oc.mat("seat", "#7a2e3a", rough=0.8)
pole = oc.mat("pole", "#d9a521", rough=0.4)
lamp = oc.mat("lamp", "#f4ead0", rough=0.3)
board = oc.mat("board", "#121315", rough=0.6)
dial = oc.mat("dial", "#cfc8ae", rough=0.5)
headlight = oc.mat("headlight", "#e8e2c8", rough=0.3)
taillight = oc.mat("taillight", "#8f1410", rough=0.3)
tyre = oc.mat("tyre", "#141414")
hub = oc.mat("hub", "#9a9da3", rough=0.4)
plate_mat = oc.mat("plate", "#e4e0cf", rough=0.6)

parts = []


def part(name, origin, parent=None):
    p = oc.Part(name, origin, parent)
    parts.append(p)
    return p


# Heights (m, the model's zero is the vehicle's middle, the road is at -0.06).
ROAD = -0.06
SKIRT_LO, FLOOR, BELT_LO, BELT_HI, WAIST, GLASS_TOP, ROOF_LO, ROOF = 0.22, 0.45, 1.02, 1.14, 1.30, 2.50, 2.62, 3.05
DOOR_TOP = 2.42
# Along the bus (front is -Y): nose and tail, the axles, the doors (centre and half width).
NOSE, TAIL = -5.5, 5.5
AXLE_F, AXLE_R, AXLE_Z, WHEEL, ARCH = -2.9, 2.9, 0.44, 0.5, 0.60
DOORS = {"f": -4.4, "m": 0.6}      # the game's z 4.4 and -0.6
DOOR_HALF = 0.56
HALF, SKIN = 1.25, 1.25
WALL_T = 0.05
SEAT = (0.75, -4.7, 1.5)           # the driver (the file's "driver" "seat")
CAB_BACK = -3.75                   # the cab's screen behind the driver

chassis = part("chassis", (0, 0, FLOOR))

# --- Underneath and the floor.
chassis.box((0, 0, (SKIRT_LO + FLOOR) / 2), (HALF * 2 - 0.1, TAIL - NOSE - 0.1, FLOOR - SKIRT_LO), skirt,
            {"top": floor_mat})
for y in (AXLE_F, AXLE_R):         # wheel humps inside, over each axle (not where the people stand)
    for side in (1, -1):
        chassis.box((side * 0.98, y, 0.70), (0.40, ARCH * 2 + 0.06, 0.52), trim, {"top": floor_mat})
# What is under it (item 269): two frame rails, a tank and a box at the back, so a bus on its side shows
# an underbody, not one flat dark slab.
for side in (1, -1):
    chassis.box((side * 0.45, 0, SKIRT_LO - 0.03), (0.14, TAIL - NOSE - 1.6, 0.06), under)
chassis.box((-0.75, -1.2, SKIRT_LO - 0.04), (0.5, 1.4, 0.08), under)
chassis.box((0, 4.4, SKIRT_LO - 0.04), (1.4, 1.0, 0.08), under)
chassis.box((0.72, (NOSE + CAB_BACK) / 2 + 0.25, FLOOR + 0.12), (0.95, CAB_BACK - NOSE - 0.5, 0.24), floor_mat)   # the cab's raised floor

# --- The sides: lower wall (sill to belt), the belt, the window band, the rail over it.
def lower_wall(side, door_cuts):
    """The lower wall from nose to tail with the wheel arches and any doorways cut out of it."""
    outline = [(NOSE + 0.12, SKIRT_LO)]
    marks = sorted([("arch", AXLE_F), ("arch", AXLE_R)] + [("door", y) for y in door_cuts], key=lambda m: m[1])
    for kind, y in marks:
        if kind == "arch":
            outline += [(y - ARCH, SKIRT_LO)] + oc.arch(y, AXLE_Z, ARCH) + [(y + ARCH, SKIRT_LO)]
        else:
            outline += [(y - DOOR_HALF, SKIRT_LO), (y - DOOR_HALF, BELT_HI), (y + DOOR_HALF, BELT_HI), (y + DOOR_HALF, SKIRT_LO)]
    outline += [(TAIL - 0.05, SKIRT_LO), (TAIL - 0.05, BELT_HI), (NOSE + 0.12, BELT_HI)]
    chassis.plate(side * SKIN, outline, WALL_T, paint, side, inner=lining)


def spans(cuts):
    """Stretches of the side from the cab to the tail between doorways: [(y0, y1), ...]."""
    edges = [NOSE + 0.55]
    for y in sorted(cuts):
        edges += [y - DOOR_HALF, y + DOOR_HALF]
    edges.append(TAIL - 0.35)
    return [(edges[i], edges[i + 1]) for i in range(0, len(edges), 2) if edges[i + 1] - edges[i] > 0.05]


for side in (1, -1):
    cuts = list(DOORS.values()) if side < 0 else []
    lower_wall(side, cuts)
    x = side * (SKIN + 0.004)
    for y0, y1 in spans(cuts):
        chassis.box((x, (y0 + y1) / 2, (BELT_LO + BELT_HI) / 2), (0.012, y1 - y0, BELT_HI - BELT_LO), belt)       # the belt
        chassis.box((side * (SKIN - 0.02), (y0 + y1) / 2, (BELT_HI + WAIST) / 2), (0.05, y1 - y0, WAIST - BELT_HI), roof_paint)   # under the glass
        chassis.box((side * (SKIN - 0.03), (y0 + y1) / 2, (WAIST + GLASS_TOP) / 2), (0.02, y1 - y0, GLASS_TOP - WAIST), glass)   # one long pane
        # Window pillars, about every 1.6 m, and one at each end of the stretch.
        n = max(1, round((y1 - y0) / 1.6))
        for i in range(n + 1):
            py = y0 + (y1 - y0) * i / n
            py = min(max(py, y0 + 0.05), y1 - 0.05)
            chassis.box((side * (SKIN - 0.005), py, (WAIST + GLASS_TOP) / 2), (0.05, 0.10, GLASS_TOP - WAIST), trim)
    # The rail over the windows (cream, the roof's colour), all along.
    chassis.box((side * (SKIN - 0.02), (NOSE + 0.2 + TAIL) / 2, (GLASS_TOP + ROOF_LO) / 2), (0.05, TAIL - NOSE - 0.2, ROOF_LO - GLASS_TOP), roof_paint)
    # The corner post at the tail, the window band's back end.
    chassis.box((side * (SKIN - 0.05), TAIL - 0.2, (BELT_HI + ROOF_LO) / 2), (0.10, 0.30, ROOF_LO - BELT_HI), paint)
    # The windscreen's side pillar and the small pane behind it (the driver's side window).
    chassis.box((side * (SKIN - 0.05), NOSE + 0.08, (0.95 + ROOF_LO) / 2), (0.10, 0.12, ROOF_LO - 0.95), trim)
    chassis.box((side * (SKIN - 0.03), NOSE + 0.33, (WAIST + GLASS_TOP) / 2), (0.02, 0.38, GLASS_TOP - WAIST), glass)
    chassis.box((side * (SKIN - 0.02), NOSE + 0.33, (0.95 + WAIST) / 2), (0.05, 0.38, WAIST - 0.95), paint)
    chassis.box((side * (SKIN - 0.02), NOSE + 0.33, (SKIRT_LO + 0.95) / 2), (0.05, 0.38, 0.95 - SKIRT_LO), paint)
    # A mirror on an arm, ahead of the windscreen.
    chassis.box((side * (HALF + 0.12), NOSE - 0.16, 2.05), (0.05, 0.05, 0.30), trim)
    chassis.box((side * (HALF + 0.18), NOSE - 0.22, 1.82), (0.08, 0.16, 0.34), trim)
    # Dark wheel wells.
    for y in (AXLE_F, AXLE_R):
        chassis.box((side * (HALF - 0.08), y, AXLE_Z + ARCH - 0.02), (0.14, ARCH * 2, 0.04), trim)

# Door frames (the kerb side): a dark edge round each doorway.
for y in DOORS.values():
    for dy in (-DOOR_HALF, DOOR_HALF):
        chassis.box((-(SKIN + 0.004), y + dy, (FLOOR + DOOR_TOP) / 2), (0.03, 0.06, DOOR_TOP - FLOOR), trim)
    chassis.box((-(SKIN - 0.02), y, (DOOR_TOP + GLASS_TOP) / 2 + 0.02), (0.05, DOOR_HALF * 2, GLASS_TOP - DOOR_TOP + 0.04), paint)

# --- The roof: a slab with its underside lined, a cream crown and a low pod for the air.
chassis.box((0, (NOSE + 0.05 + TAIL) / 2, (ROOF_LO + ROOF - 0.08) / 2), (HALF * 2, TAIL - NOSE - 0.05, ROOF - 0.08 - ROOF_LO), roof_paint,
            {"bottom": lining})
chassis.box((0, (NOSE + 0.3 + TAIL - 0.2) / 2, ROOF - 0.04), (HALF * 2 - 0.16, TAIL - NOSE - 0.5, 0.08), roof_paint)
chassis.box((0, 1.6, ROOF + 0.10), (1.5, 2.6, 0.20), roof_paint)
# Lamps: two rows down the ceiling, short lamps with gaps (item 269: one 8.6 m strip each side
# drew through the windows as a long blown-out bar at night). They glow at night ("lamp").
for x in (0.55, -0.55):
    for i in range(6):
        chassis.box((x, -3.6 + i * 1.44, ROOF_LO - 0.012), (0.08, 0.7, 0.024), lamp)

# --- The front: the panel under the windscreen, the destination board over it.
chassis.box((0, NOSE + 0.04, (SKIRT_LO + 0.95) / 2), (HALF * 2 - 0.02, 0.08, 0.95 - SKIRT_LO), paint)
chassis.box((0, NOSE - 0.005, 0.55), (1.2, 0.02, 0.20), trim)                     # a low grille
chassis.box((0, NOSE + 0.05, (2.60 + ROOF_LO + 0.33) / 2), (HALF * 2 - 0.04, 0.10, ROOF_LO + 0.33 - 2.60), roof_paint)   # the board's frame
chassis.box((0, NOSE - 0.006, 2.78), (1.9, 0.02, 0.26), board)                    # the board (the game writes on it)
# The dash and the cab.
chassis.box((0, NOSE + 0.30, 1.05), (HALF * 2 - 0.12, 0.40, 0.20), trim)
oc.front_seat(chassis, SEAT, seat_mat, width=0.52)
oc.binnacle(chassis, SEAT, 1.15, trim, dial)
chassis.box((0.72, CAB_BACK, (FLOOR + 1.6) / 2), (0.95, 0.04, 1.6 - FLOOR), trim)  # the screen behind the driver, to shoulder height
chassis.box((0.25, CAB_BACK + 0.0, 1.35), (0.04, 0.6, 0.06), pole)                # the cab door's rail
chassis.box((-0.6, NOSE + 0.7, 0.90), (0.6, 0.35, 0.10), trim)                    # the ticket machine's shelf by the front door

# --- The back: a wall with a high window, the engine's grille, the lamps' posts.
chassis.box((0, TAIL - 0.04, (SKIRT_LO + ROOF_LO) / 2), (HALF * 2 - 0.02, 0.08, ROOF_LO - SKIRT_LO), paint, {"back": lining})
chassis.box((0, TAIL + 0.002, 1.95), (1.6, 0.02, 0.70), glass)
chassis.box((0, TAIL + 0.004, 0.60), (1.7, 0.02, 0.50), trim)                     # engine grille
chassis.box((0, TAIL + 0.004, 2.45), (1.1, 0.02, 0.18), board)                    # the rear board

# --- Inside: benches along the walls between the doors and at the back, and the poles.
for side in (1, -1):
    benches = [(-3.2, -1.2), (1.4, 2.2), (3.6, 4.8)] if side < 0 else [(-3.4, -1.0), (-0.6, 2.2), (3.6, 4.8)]
    for y0, y1 in benches:
        chassis.box((side * 1.05, (y0 + y1) / 2, 0.86), (0.34, y1 - y0, 0.10), seat_mat)              # cushion
        chassis.box((side * 1.05, (y0 + y1) / 2, 0.65), (0.30, y1 - y0, 0.40), trim)                  # its base (dark: it shows through the arches)
        chassis.box((side * 1.20, (y0 + y1) / 2, 1.12), (0.06, y1 - y0, 0.44), seat_mat)              # back, against the wall
chassis.box((0, 5.15, 0.86), (2.2, 0.40, 0.10), seat_mat)                          # the back row
chassis.box((0, 5.32, 1.12), (2.2, 0.06, 0.44), seat_mat)
for y in (-3.0, -1.0, 0.6, 2.2, 4.0):                                              # upright poles, both sides of the aisle
    for x in (0.86, -0.86):
        chassis.box((x, y, (FLOOR + ROOF_LO) / 2), (0.04, 0.04, ROOF_LO - FLOOR), pole)
for x in (0.80, -0.80):                                                            # a grab rail down each side of the ceiling
    chassis.box((x, 0.6, 2.30), (0.035, 8.4, 0.035), pole)

# --- Parts that move or break.
windscreen = part("windscreen", (0, NOSE + 0.06, 0.95), chassis)
windscreen.prism((0, NOSE + 0.10, 0.95, HALF * 2 - 0.20, 0.03), (0, NOSE + 0.04, 2.58, HALF * 2 - 0.20, 0.03), glass)

for key, y in DOORS.items():
    door = part("door_" + key, (-(SKIN - 0.02), y, FLOOR), chassis)               # both leaves, hung at the doorway's middle
    for dy in (-1, 1):
        cy = y + dy * DOOR_HALF / 2
        w = DOOR_HALF - 0.03
        door.box((-(SKIN - 0.02), cy, (FLOOR + 1.0) / 2), (0.04, w, 1.0 - FLOOR), door_paint)        # lower panel
        door.box((-(SKIN - 0.02), cy, (1.0 + DOOR_TOP) / 2), (0.025, w - 0.08, DOOR_TOP - 1.0 - 0.08), glass)
        door.box((-(SKIN - 0.02), cy, DOOR_TOP - 0.03), (0.04, w, 0.06), door_paint)                # top rail
        door.box((-(SKIN - 0.02), cy - dy * (w / 2 - 0.03), (1.0 + DOOR_TOP) / 2), (0.04, 0.05, DOOR_TOP - 1.0), door_paint)   # the meeting edge
        door.box((-(SKIN - 0.02), cy + dy * (w / 2 - 0.03), (1.0 + DOOR_TOP) / 2), (0.04, 0.05, DOOR_TOP - 1.0), door_paint)

for side, s in ((1, "l"), (-1, "r")):
    head = part("headlight_" + s, (side * 0.92, NOSE, 0.72), chassis)
    head.box((side * 0.92, NOSE - 0.02, 0.72), (0.38, 0.05, 0.16), headlight)
    tail = part("taillight_" + s, (side * 1.10, TAIL, 1.30), chassis)
    tail.box((side * 1.10, TAIL + 0.02, 1.30), (0.16, 0.05, 0.70), taillight)
    for end, y in (("f", AXLE_F), ("r", AXLE_R)):
        wheel = part("wheel_" + end + s, (side * 1.05, y, AXLE_Z), chassis)
        width = 0.30 if end == "f" else 0.40                                       # the back ones stand for a pair
        wheel.wheel((side * 1.05, y, AXLE_Z), WHEEL, width, tyre, hub, sides=12, hub_radius=0.30, outer=side)

bumper_f = part("bumper_f", (0, NOSE - 0.08, 0.36), chassis)
bumper_f.box((0, NOSE - 0.08, 0.36), (HALF * 2, 0.16, 0.24), skirt)
bumper_f.box((0, NOSE - 0.165, 0.36), (0.44, 0.012, 0.11), plate_mat)              # a plate with nothing on it
bumper_r = part("bumper_r", (0, TAIL + 0.07, 0.36), chassis)
bumper_r.box((0, TAIL + 0.07, 0.36), (HALF * 2, 0.14, 0.24), skirt)
bumper_r.box((0, TAIL + 0.145, 0.36), (0.44, 0.012, 0.11), plate_mat)

record = oc.export("bus", parts, notes="The city bus: low floor, 11 m, two double doors on the kerb side, a destination board the game writes the route's name on, lamps inside. Built round the points in mods/base/vehicles/bus.json.")
oc.preview("bus", record["size_m"], shots=(("front", 35, 12), ("back", 215, 12), ("side", 270, 4)))
