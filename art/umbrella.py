"""An umbrella, open, held by its handle: the stand-in a walker carries in the rain.

Run with:  python art/build.py umbrella
Writes mods/base/models/umbrella.glb, art/data/umbrella.json (the numbers) and the
pictures art/data/umbrella_front.png and _back.png.

An original, plain walking umbrella (DEVLOG Iteration 287, Part 8; Windows 100): a canopy
1.0 m across of eight panels, its rim 0.78 m over the hand, a shaft 1.02 m from the handle
to the tip, and a crook handle. Low and simple, as the people are.

Parts:
  umbrella    the whole thing, one part. Its origin is the hand: the middle of the grip,
              where a fist closes round it, with the shaft going up +Z (up in the game) and
              the crook's open side towards -Y (forward). core/figure.gd's hold() puts this
              origin in the hand.

Markers (empties; Node3Ds of these names in the game):
  tip         the top of the shaft, over the canopy
  rim         one point on the canopy's rim, in front (what a check measures the canopy by)

Roles: "canopy" (the cloth: the game tints it, each walker by their own number, from the
colours in mods/base/looks/umbrella.json), "rib" (the dark edge and ribs), "shaft",
"handle".
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc

RIM_Z = 0.78          # the canopy's rim, over the hand
RIM_R = 0.50          # half the canopy across
CROWN_Z = 0.98        # the top of the cloth
TIP_Z = 1.02          # the top of the shaft
PANELS = 8


def build():
    oc.reset()
    canopy = oc.mat("canopy", "#2a3340", rough=0.55)
    rib = oc.mat("rib", "#16181c", rough=0.5)
    shaft = oc.mat("shaft", "#8c9096", rough=0.35)
    handle = oc.mat("handle", "#3b2a1e", rough=0.7)

    u = oc.Part("umbrella", (0, 0, 0))
    # The cloth: a shallow dome of eight panels, the rim pulled a little down at each rib.
    u.lathe((0, 0), [(RIM_Z, RIM_R), (RIM_Z + 0.09, RIM_R * 0.78), (RIM_Z + 0.16, RIM_R * 0.45), (CROWN_Z, 0.0)],
            PANELS, canopy, turn=0.0)
    # The rim's hem, a thin dark band just under the cloth's edge, and the eight rib ends.
    u.lathe((0, 0), [(RIM_Z - 0.012, RIM_R + 0.004), (RIM_Z + 0.004, RIM_R + 0.004)], PANELS, rib)
    for i in range(PANELS):
        a = math.tau * i / PANELS
        u.beam((math.cos(a) * RIM_R * 0.98, math.sin(a) * RIM_R * 0.98, RIM_Z - 0.006),
               (math.cos(a) * 0.04, math.sin(a) * 0.04, RIM_Z - 0.20), 0.010, 0.010, rib)    # the stretchers under the cloth
    u.lathe((0, 0), [(RIM_Z - 0.23, 0.018), (RIM_Z - 0.17, 0.018)], 6, rib)                      # the runner the stretchers meet
    u.lathe((0, 0), [(CROWN_Z - 0.01, 0.010), (TIP_Z, 0.004)], 6, rib)                           # the ferrule at the top
    # The shaft, from the top of the grip to the crown.
    u.lathe((0, 0), [(0.06, 0.0075), (CROWN_Z, 0.0075)], 6, shaft)
    # The grip, round the hand's place, and the crook below it, opening forward (-Y).
    u.lathe((0, 0), [(-0.06, 0.016), (0.07, 0.016)], 8, handle)
    hook = [(0.0, -0.06), (-0.012, -0.095), (-0.045, -0.118), (-0.08, -0.105), (-0.095, -0.075), (-0.09, -0.05)]
    for (ya, za), (yb, zb) in zip(hook, hook[1:]):
        u.beam((0, ya, za), (0, yb, zb), 0.026, 0.026, handle)

    oc.marker("tip", (0, 0, TIP_Z), u)
    oc.marker("rim", (0, -RIM_R, RIM_Z), u)

    record = oc.export("umbrella", [u], notes=(
        "Umbrella, open: canopy 1.0 m across (8 panels), rim 0.78 m over the hand, shaft to 1.02 m. "
        "Origin at the hand (the grip's middle), shaft up +Z, crook opening forward (-Y). Markers tip and rim."))
    oc.preview("umbrella", record["size_m"], shots=(("front", 35, 15), ("back", 215, 15)), middle=(0, 0, 0.4))


build()
