"""The family house's plan (the PC's item 316; walaby, 2026-12-08: "we need a proper like six bedroom
house with a garage at a minimum"): one list of walls, floors, stairs, rooms and beds, read by both
art/house.py (the model, in Blender) and tools/make_house.py (the scene's solids and markers,
mods/base/homes/house.tscn), so what is drawn and what is solid never part.

Measured the game's way: x east, y up, z south; the home's front (its door) to +Z. Zero on the
ground at the middle of the hall. The house is 16 x 12 m (x -8 to 8, z -6 to 6), two storeys, with
the garage (7.5 x 12 m, two cars) on its east side (x 8 to 15.5) under two more bedrooms.

  ground floor (top of the floor 0.2): the hall (x -1.5 to 1.5, the front door and the stairs), the
      living room (west, front), the kitchen with its dining table (west, back), the utility room
      (east, back; a door to the garage), the study (east, front), the garage.
  first floor (top of the floor 3.4): the landing over the hall, three bedrooms on the west, a
      corridor east from the landing to over the garage, two bathrooms behind it, the main bedroom
      (east, front: the home's bed, wake point, chest and wardrobe) and two bedrooms over the garage.

Walls are (axis, at, from, to, bottom, top, gaps, thick): a wall along "x" at z = at from x = from
to x = to, or along "z" at x = at; gaps are (middle, width, sill, head) in the same heights.
"""
import math

FLOOR0 = 0.2          # the ground floor's top
GARAGE_FLOOR = 0.1    # the garage's floor (a car rolls up its apron)
LEVEL1 = 3.2          # the first floor's underside
FLOOR1 = 3.4          # the first floor's top
EAVES = 6.2           # the walls' top, under the roof
RISE = 3.0            # the ridge over the eaves
OUT = 0.3             # outer walls
IN = 0.15             # inner walls

X0, X1, XG = -8.0, 8.0, 15.5      # the house's west and east walls, the garage's east wall
Z0, Z1 = -6.0, 6.0                # back and front walls

DOOR = (-0.55, 1.3, 0.0, 2.4)     # the front door: middle x, width, sill, head
GARAGE_DOOR = (11.75, 6.0, 0.0, 2.5)
STAIRS = {"x": (0.2, 1.5), "foot_z": 4.6, "top_z": -0.6}     # rising from the front to the back, 0.2 to 3.4 (room at the foot to turn onto them)

W0 = (0.9, 2.4)                   # a ground-floor window's sill and head
W1 = (FLOOR1 + 0.9, FLOOR1 + 2.2)


def win(mid, width, level):
    s, h = W0 if level == 0 else W1
    return (mid, width, s, h)


def door(mid, width, level, head=2.3):
    base = FLOOR0 if level == 0 else FLOOR1
    return (mid, width, base - 0.2, base + head)


# Every wall: (axis, at, from, to, bottom, top, gaps, thick)
WALLS = [
    # outer walls, the full height; ground-floor and first-floor openings in each
    ("x", Z1, X0, XG, 0.0, EAVES, [win(-4.75, 1.6, 0), DOOR, win(4.75, 1.6, 0), GARAGE_DOOR,
                                   win(-4.75, 1.6, 1), win(-0.6, 0.9, 1), win(4.75, 1.6, 1), win(11.75, 1.8, 1)], OUT),
    ("x", Z0, X0, XG, 0.0, EAVES, [win(-4.75, 2.0, 0), win(4.75, 1.2, 0), win(11.75, 1.2, 0),
                                   win(-4.75, 1.4, 1), win(3.25, 0.8, 1), win(6.5, 0.8, 1), win(11.75, 1.6, 1)], OUT),
    ("z", X0, Z0 + OUT / 2, Z1 - OUT / 2, 0.0, EAVES, [win(3.0, 1.4, 0), win(-3.0, 1.4, 0),
                                                        win(4.0, 1.2, 1), win(0.0, 1.2, 1), win(-4.0, 1.2, 1)], OUT),
    ("z", XG, Z0 + OUT / 2, Z1 - OUT / 2, 0.0, EAVES, [win(-3.0, 1.2, 0), win(3.0, 1.4, 1), win(-4.25, 1.2, 1)], OUT),
    # ground floor, inside
    ("z", -1.5, Z0, Z1, 0.0, LEVEL1, [door(2.5, 1.4, 0), door(-3.0, 1.4, 0)], IN),
    ("x", 0.0, X0, -1.5, 0.0, LEVEL1, [door(-4.75, 2.6, 0)], IN),
    ("z", 1.5, Z0, Z1, 0.0, LEVEL1, [door(-3.0, 1.4, 0)], IN),
    ("x", 0.0, 1.5, X1, 0.0, LEVEL1, [door(5.0, 1.4, 0)], IN),
    ("z", X1, Z0, Z1, 0.0, LEVEL1, [door(-3.5, 1.4, 0)], IN),
    # first floor, inside
    ("z", -1.5, Z0, Z1, LEVEL1, EAVES, [door(4.0, 1.2, 1), door(0.0, 1.2, 1), door(-4.0, 1.2, 1)], IN),
    ("x", 2.0, X0, -1.5, LEVEL1, EAVES, [], IN),
    ("x", -2.0, X0, -1.5, LEVEL1, EAVES, [], IN),
    ("z", 1.5, Z0, -2.5, LEVEL1, EAVES, [], IN),
    ("z", 1.5, 0.0, Z1, LEVEL1, EAVES, [], IN),
    ("x", -2.5, 1.5, XG, LEVEL1, EAVES, [door(3.25, 1.2, 1), door(6.5, 1.2, 1), door(11.75, 1.2, 1)], IN),
    ("x", 0.0, 1.5, XG, LEVEL1, EAVES, [door(5.0, 1.2, 1), door(11.75, 1.2, 1)], IN),
    ("z", 5.0, Z0, -2.5, LEVEL1, EAVES, [], IN),
    ("z", X1, Z0, -2.5, LEVEL1, EAVES, [], IN),
    ("z", X1, 0.0, Z1, LEVEL1, EAVES, [], IN),
]

# Floors: (x0, z0, x1, z1, bottom, top). The first floor leaves the stairwell open.
SX0, SX1 = STAIRS["x"]
FLOORS = [
    (X0, Z0, X1, Z1, 0.0, FLOOR0),
    (X1, Z0, XG, Z1, 0.0, GARAGE_FLOOR),
    (X0, Z0, SX0, Z1, LEVEL1, FLOOR1),
    (SX1, Z0, XG, Z1, LEVEL1, FLOOR1),
    (SX0, Z0, SX1, STAIRS["top_z"], LEVEL1, FLOOR1),
    (SX0, STAIRS["foot_z"], SX1, Z1, LEVEL1, FLOOR1),
    (X0, Z0, XG, Z1, EAVES, EAVES + 0.2),          # the ceiling under the roof
]

# The rail round the stairwell, on the first floor: (x0, z0, x1, z1, bottom, top)
RAILS = [
    (SX0 - 0.05, STAIRS["top_z"], SX0 + 0.05, STAIRS["foot_z"] + 0.05, FLOOR1, FLOOR1 + 1.0),
    (SX0, STAIRS["foot_z"] - 0.05, SX1, STAIRS["foot_z"] + 0.05, FLOOR1, FLOOR1 + 1.0),
]


def stair_ramp():
    """The stairs' solid: a slope from the foot (z foot, top 0.2) up to the first floor's edge (z top,
    top 3.4). Returns (middle, size, angle about x in radians, run, rise)."""
    run = STAIRS["foot_z"] - STAIRS["top_z"]
    rise = FLOOR1 - FLOOR0
    a = math.atan2(rise, run)
    length = math.hypot(run, rise)
    t = 0.2
    mid_top = ((SX0 + SX1) / 2, (FLOOR0 + FLOOR1) / 2, (STAIRS["foot_z"] + STAIRS["top_z"]) / 2)
    n = (0.0, math.cos(a), math.sin(a))           # the slope's up normal (rising towards -z)
    mid = (mid_top[0], mid_top[1] - n[1] * t / 2, mid_top[2] - n[2] * t / 2)
    return mid, (SX1 - SX0, t, length), a, run, rise


# Rooms: name -> (middle, size); each is an inside box of the scene (core/homes/inside.gd).
H0, H1 = LEVEL1 + 0.2 - FLOOR0, EAVES - FLOOR1
M0, M1 = FLOOR0 + H0 / 2, FLOOR1 + H1 / 2
ROOMS = {
    "Hall": ((0.0, M0, 0.0), (2.85, H0, 11.7)),
    "LivingRoom": ((-4.75, M0, 3.0), (6.2, H0, 5.8)),
    "Kitchen": ((-4.75, M0, -3.0), (6.2, H0, 5.8)),
    "Utility": ((4.75, M0, -3.0), (6.2, H0, 5.8)),
    "Study": ((4.75, M0, 3.0), (6.2, H0, 5.8)),
    "Garage": ((11.75, GARAGE_FLOOR + 1.45, 0.0), (7.2, 3.0, 11.7)),
    "Landing": ((0.0, M1, 0.0), (2.85, H1, 11.7)),
    "Bedroom1": ((-4.75, M1, 4.0), (6.2, H1, 3.7)),
    "Bedroom2": ((-4.75, M1, 0.0), (6.2, H1, 3.7)),
    "Bedroom3": ((-4.75, M1, -4.0), (6.2, H1, 3.7)),
    "Corridor": ((8.5, M1, -1.25), (13.7, H1, 2.3)),
    "Bathroom1": ((3.25, M1, -4.25), (3.2, H1, 3.2)),
    "Bathroom2": ((6.5, M1, -4.25), (2.7, H1, 3.2)),
    "MainBedroom": ((4.75, M1, 3.0), (6.2, H1, 5.8)),
    "Bedroom5": ((11.75, M1, 3.0), (7.2, H1, 5.8)),
    "Bedroom6": ((11.75, M1, -4.25), (7.2, H1, 3.2)),
}

# Beds, solid (a body lies on one, a thrown one lands on it): name -> (middle, size). Each in its
# own bedroom, its head to the outer wall.
BED = (2.1, 0.55, 1.6)
BEDS = {
    "Bed1": ((-6.8, FLOOR1 + BED[1] / 2, 4.0), BED),
    "Bed2": ((-6.8, FLOOR1 + BED[1] / 2, 0.0), BED),
    "Bed3": ((-6.8, FLOOR1 + BED[1] / 2, -4.0), BED),
    "BedMain": ((6.8, FLOOR1 + BED[1] / 2, 3.0), BED),
    "Bed5": ((14.3, FLOOR1 + BED[1] / 2, 3.0), BED),
    "Bed6": ((14.3, FLOOR1 + BED[1] / 2, -4.4), BED),
}

# Other furniture, drawn (and the bigger pieces solid): name -> (middle, size, role, solid)
FURNITURE = {
    "DiningTable": ((-4.75, FLOOR0 + 0.38, -3.4), (2.2, 0.76, 1.0), "wood", True),
    "Worktop": ((-6.6, FLOOR0 + 0.45, -5.45), (2.6, 0.9, 0.6), "worktop", True),
    "WorktopSide": ((-7.55, FLOOR0 + 0.45, -3.6), (0.6, 0.9, 3.0), "worktop", True),
    "Sofa": ((-4.75, FLOOR0 + 0.4, 1.0), (2.4, 0.8, 0.9), "sofa", True),
    "Armchair": ((-7.2, FLOOR0 + 0.4, 3.0), (0.9, 0.8, 0.9), "sofa", True),
    "Hearth": ((-4.75, FLOOR0 + 0.5, 5.6), (1.8, 1.0, 0.4), "brick", True),
    "Desk": ((6.6, FLOOR0 + 0.38, 5.3), (1.6, 0.76, 0.7), "wood", True),
    "Washer": ((7.45, FLOOR0 + 0.43, -5.4), (0.6, 0.85, 0.6), "white", True),
    "Bench": ((11.75, GARAGE_FLOOR + 0.45, -5.5), (5.0, 0.9, 0.7), "wood", True),
    "Bath1": ((3.25, FLOOR1 + 0.3, -5.25), (1.8, 0.6, 0.8), "white", True),
    "Basin1": ((2.0, FLOOR1 + 0.45, -3.4), (0.5, 0.9, 0.45), "white", False),
    "Bath2": ((6.5, FLOOR1 + 0.5, -5.3), (1.0, 1.0, 0.9), "white", True),
    "Basin2": ((7.6, FLOOR1 + 0.45, -3.4), (0.45, 0.9, 0.5), "white", False),
    "Wardrobe": ((2.2, FLOOR1 + 1.0, 5.4), (1.2, 2.0, 0.6), "wood", True),
    "Chest": ((5.2, FLOOR1 + 0.25, 3.0), (0.5, 0.5, 1.0), "wood", True),
}

# Markers (core/homes/): the home's bed, wake point, chest and wardrobe in the main bedroom; two
# berths in the garage ("drive", the name the cottage's berth had, so a kept car keeps its place).
WAKE = ((4.3, FLOOR1, 1.6), -90.0)            # facing +x, to the bed
BED_MARK = (6.0, FLOOR1, 1.7)                 # beside the bed, where one stands to lie down (not in its solid)
# The way a body walks from just inside the front door to the main bed (tools/home_life.gd follows it:
# a walk in a straight line cannot climb stairs): the hall, the stairs' foot, their head, the
# corridor, the main bedroom's door.
ROUTE = [(DOOR[0], FLOOR0 + 0.1, 5.0), (0.85, FLOOR0 + 0.1, 5.25), (0.85, FLOOR1 + 0.1, -1.3),
         (5.0, FLOOR1 + 0.1, -1.25), (5.0, FLOOR1 + 0.1, 1.0)]
CHEST_MARK = (5.2, FLOOR1, 3.0)
WARDROBE_MARK = (2.2, FLOOR1, 4.7)
BERTHS = {"drive": (10.1, GARAGE_FLOOR, 1.0), "garage": (13.4, GARAGE_FLOOR, 1.0)}
DOOR_OUT = (DOOR[0], FLOOR0, 8.4)

# What the home takes on its plot, in its own space (x0, z0, x1, z1): its walls, porch, apron and
# the door's way out (tools/check_homes.py GROUND).
GROUND = (X0 - 0.5, Z0 - 0.5, XG + 0.5, 8.5)
