"""A battle tank: a low hull on tracks, a turret that turns, a long gun that lifts.

Run with:  python art/build.py tank
Writes mods/base/models/tank.glb and art/data/tank.json.

An original design, the plainest shape the kind has: a wedge-fronted hull, a track down
each side over five road wheels, a flat angular turret set a little forward, one long
gun. 7.2 m long without the gun, 3.5 m wide, 2.5 m high.

Parts:
  chassis   hull, tracks, road wheels, mudguards, lamps
  turret    the turret, its hatch and the box on its back; zero on the turret ring (turns
            about the upright)
  gun       the barrel and its mantlet; hangs from the turret; zero on its trunnions
            (turns about the axis across the turret, to lift)

Roles: "paint" (the game tints it), "dark" (the tracks, the muzzle, the grilles), "metal"
(road wheels, tools), "glass" (the sights), "headlight", "taillight".
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc

oc.reset()

paint = oc.mat("paint", "#59633f", rough=0.8)
dark = oc.mat("dark", "#18191b", rough=0.9)
metal = oc.mat("metal", "#3d4238", rough=0.7)
glass = oc.mat("glass", "#8fb4c8", rough=0.1)
headlight = oc.mat("headlight", "#e8e2c8", rough=0.3)
taillight = oc.mat("taillight", "#8f1410", rough=0.3)

parts = []


def part(name, origin, parent=None):
    p = oc.Part(name, origin, parent)
    parts.append(p)
    return p


FRONT, BACK = -3.60, 3.60        # the hull (the front is towards -Y)
BELLY, DECK = 0.50, 1.45         # its underside and its top
HULL = 1.15                      # half the hull's width, between the tracks
TRACK_IN, TRACK_OUT = 1.18, 1.75 # a track, from its inner to its outer edge
RING = (0, -0.30)                # the middle of the turret ring (x, y)
TRUNNION = (-1.55, 1.95)         # where the gun pivots (y, z)

chassis = part("chassis", (0, 0, 0))
chassis.loft((FRONT, 0.95, 1.15, HULL), (FRONT + 1.10, BELLY, DECK, HULL), paint)                    # the sloping nose
chassis.loft((FRONT + 1.10, BELLY, DECK, HULL), (BACK - 0.30, BELLY, DECK, HULL), paint)             # the hull
chassis.loft((BACK - 0.30, BELLY + 0.10, DECK, HULL), (BACK, 0.85, DECK - 0.10, HULL), paint, faces={"back": dark})   # the tail, with its grille
chassis.box((0, 2.30, DECK + 0.03), (1.80, 1.60, 0.06), dark)                                        # the engine deck's grilles
for side in (1, -1):
    mid = side * (TRACK_IN + TRACK_OUT) / 2
    wide = TRACK_OUT - TRACK_IN
    # The track: along the ground, up round the ends, and back along the top.
    chassis.box((mid, 0.0, 0.07), (wide, 5.70, 0.14), dark)
    chassis.box((mid, 0.0, 0.93), (wide, 6.50, 0.12), dark)
    chassis.beam((mid, -2.85, 0.07), (mid, -3.42, 0.72), wide, 0.14, dark)
    chassis.beam((mid, 2.85, 0.07), (mid, 3.42, 0.72), wide, 0.14, dark)
    chassis.beam((mid, -3.42, 0.72), (mid, -3.25, 0.93), wide, 0.14, dark)
    chassis.beam((mid, 3.42, 0.72), (mid, 3.25, 0.93), wide, 0.14, dark)
    for y in (-2.30, -1.15, 0.0, 1.15, 2.30):                                                        # road wheels
        chassis.wheel((side * (TRACK_OUT - 0.03), y, 0.48), 0.36, 0.30, metal, paint, sides=10, outer=side)
    for y in (-3.20, 3.20):                                                                          # the wheels the track turns round
        chassis.wheel((side * (TRACK_OUT - 0.03), y, 0.66), 0.28, 0.30, metal, paint, sides=10, outer=side)
    chassis.box((mid, 0.0, 1.03), (wide + 0.10, 7.00, 0.06), paint)                                  # the mudguard over it
    chassis.box((side * 0.85, FRONT + 0.50, 1.36), (0.24, 0.10, 0.16), headlight)
    chassis.box((side * 0.95, BACK + 0.01, 1.05), (0.20, 0.03, 0.10), taillight)

turret = part("turret", (RING[0], RING[1], DECK), chassis)
turret.prism((RING[0], RING[1] + 0.25, DECK, 2.30, 3.10), (RING[0], RING[1] + 0.35, 2.25, 1.80, 2.40), paint)         # the turret
turret.box((RING[0], RING[1] + 1.95, 1.85), (1.90, 0.70, 0.50), paint)                               # the box on its back
turret.box((RING[0] - 0.45, RING[1] + 0.45, 2.31), (0.62, 0.62, 0.12), paint)                        # the hatch
turret.box((RING[0] + 0.50, RING[1] - 0.50, 2.33), (0.30, 0.24, 0.16), paint, faces={"front": glass})   # the sight

gun = part("gun", (RING[0], TRUNNION[0], TRUNNION[1]), turret)
gun.box((RING[0], TRUNNION[0] - 0.05, TRUNNION[1]), (0.80, 0.50, 0.56), paint)                       # the mantlet
gun.loft((TRUNNION[0] - 4.60, TRUNNION[1] - 0.08, TRUNNION[1] + 0.08, 0.08), (TRUNNION[0] - 0.20, TRUNNION[1] - 0.10, TRUNNION[1] + 0.10, 0.10), paint)   # the barrel
gun.loft((TRUNNION[0] - 2.60, TRUNNION[1] - 0.13, TRUNNION[1] + 0.13, 0.13), (TRUNNION[0] - 1.90, TRUNNION[1] - 0.13, TRUNNION[1] + 0.13, 0.13), paint)   # the sleeve half-way along
gun.loft((TRUNNION[0] - 4.90, TRUNNION[1] - 0.11, TRUNNION[1] + 0.11, 0.11), (TRUNNION[0] - 4.60, TRUNNION[1] - 0.11, TRUNNION[1] + 0.11, 0.11), dark)    # the muzzle

record = oc.export("tank", parts, notes="Battle tank. The turret turns about the upright at its ring; the gun hangs from it and lifts about its trunnions. The muzzle is 4.9 m ahead of the trunnions.")
oc.preview("tank", record["size_m"], shots=(("front", 35, 18), ("back", 215, 18), ("side", 90, 6), ("top", 35, 70)))
