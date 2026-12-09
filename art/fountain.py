"""The Circle's fountain (the PC's item 285; walaby, 2026-12-08: "put a fountain in the middle and turn
it into a park"). It stands where the monument's column stood, at the middle of the Circle's green, in
the fronts' quarry stone (art/old_city.py's STONE and STONE_LIGHT, Stanehollow's).

Run with:  python art/build.py fountain
Writes mods/base/models/fountain.glb and art/data/fountain.json.

  fountain    a round basin 14 m across, its rim 0.48 m high and 0.6 m wide, so a person sits on it;
              in the middle a turned pedestal carries a bowl 4.4 m across at 2.4 m, a smaller one
              2 m across at 3.7 m, and a finial over it. Stone only: the water (its surfaces and
              the falling jets) is drawn in the game, by a shader and particles
              (tools/make_green_blocks.py puts them in the green's scene, at WATER below).

Zero on the ground at the basin's middle, measured the game's way (art/lib/oc_game.py): x east, y up,
z south. Round, so it has no front. The solid: the rim (in 16 pieces round it, each a box) and the
pedestal; the water is not solid, so a person can wade in the basin.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build, bl

STONE, STONE_LIGHT = "#8e8c86", "#a7a49c"          # art/old_city.py's quarry stone
BASIN_R = 7.0         # the rim's outer edge from the middle
RIM_W = 0.6           # across the rim's top: room to sit
RIM_H = 0.48          # the rim's top above the ground: a seat's height
FLOOR = 0.04          # the basin's floor above the ground (the land is what a wader stands on)
WATER = 0.36          # the water's surface in the basin (tools/make_green_blocks.py)
BOWLS = [(2.4, 2.2), (3.7, 1.0)]     # (height of the rim, radius) of the two bowls on the pedestal
TOP = 4.5             # the finial's tip, where the jet comes out

oc.reset()
m = {"stone": oc.mat("stone", STONE, rough=0.95), "light": oc.mat("stone_light", STONE_LIGHT, rough=0.9),
     "dark": oc.mat("stone_dark", "#5f5d58", rough=1.0)}
f = Build("fountain")
s = f.seen
f.first = m["stone"]
inner = BASIN_R - RIM_W
# The basin: the rim's wall and its top, turned; its last ring's cap is the basin's floor.
s.lathe((0, 0), [(0.0, BASIN_R + 0.15), (0.12, BASIN_R + 0.15), (0.14, BASIN_R), (RIM_H - 0.06, BASIN_R),
                 (RIM_H, BASIN_R - 0.06), (RIM_H, inner + 0.06), (RIM_H - 0.06, inner), (FLOOR, inner)], 48,
        [m["stone"], m["stone"], m["stone"], m["light"], m["light"], m["light"], m["stone"]])
s.lathe((0, 0), [(0.0, inner + 0.01), (FLOOR - 0.01, inner + 0.01)], 48, m["dark"])     # the floor, seen through the water
# The pedestal and its two bowls, each bowl a turned dish whose cap is its water line's floor.
s.lathe((0, 0), [(FLOOR, 1.1), (0.5, 1.1), (0.6, 0.8), (1.0, 0.55), (1.7, 0.45), (2.0, 0.6)], 16, m["stone"])
for k, (h, r) in enumerate(BOWLS):
    s.lathe((0, 0), [(h - 0.55, 0.35), (h - 0.35, r * 0.6), (h - 0.1, r), (h, r), (h, r - 0.12), (h - 0.12, r - 0.14)], 32,      # the floor not lower: it poked out through the dish (item 299)
            [m["stone"], m["light"], m["light"], m["light"], m["stone"]])
    if k == 0:
        s.lathe((0, 0), [(h - 0.2, 0.32), (BOWLS[1][0] - 0.5, 0.28)], 12, m["stone"])    # the stem up to the top bowl
s.lathe((0, 0), [(BOWLS[1][0] - 0.2, 0.22), (BOWLS[1][0] + 0.3, 0.3), (TOP - 0.25, 0.14), (TOP, 0.0)], 12, m["light"])
# The solids: the rim in 16 boxes round it (a seat and a wall, wadeable inside), and the pedestal.
for n in range(16):
    a = math.tau * (n + 0.5) / 16
    mid = BASIN_R - RIM_W / 2
    c = (math.cos(a) * mid, RIM_H / 2, math.sin(a) * mid)
    # each box lies along the rim: turned by building it with a beam between its ends
    a0, a1 = math.tau * n / 16, math.tau * (n + 1) / 16
    p0 = (math.cos(a0) * mid, RIM_H / 2, math.sin(a0) * mid)
    p1 = (math.cos(a1) * mid, RIM_H / 2, math.sin(a1) * mid)
    f.solid.beam(bl(p0), bl(p1), RIM_W + 0.15, RIM_H, m["stone"])
f.hit((0, 1.2, 0), (1.6, 2.4, 1.6))
f.done("The Circle's fountain: a round basin 14 m across in the fronts' quarry stone, rim %.2f m high and %.1f m wide (a seat), "
       "floor %.2f m, water drawn by the game at %.2f m; a turned pedestal with bowls at %s (height, radius) and a finial to %.1f m. "
       "Zero on the ground at the middle. Solid shape: 'solid-colonly' (the rim in 16 boxes and the pedestal)."
       % (RIM_H, RIM_W, FLOOR, WATER, BOWLS, TOP), shots=(("front", 30, 20), ("back", 210, 60)), middle=bl((0, 1.5, 0)))
