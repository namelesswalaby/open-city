"""A river pilot's house on Ferry Lane, about 1884: plain to the road, open to the water. Original design.

Run with:  python3 art/build.py oxgate_river_gallery_house
Writes mods/base/models/oxgate_river_gallery_house.glb and its record to art/data/.

From the lane it is a narrow stoop and a few windows that do not line up. The other side is a gallery two storeys high,
with a stair inside it to the upper deck, and over the roof a glazed lookout where the pilot's wife read the river for
him. The kitchen wing on the west is older and lower, on its own stones, and its chimney leans on nothing in the house.

Walk-in: hall, sitting room, dining room, a bedroom at the back, the kitchen wing with a bathroom in its end, both
decks of the gallery. The stair in the hall is shut in and the upstairs rooms are closed. Measured the game's way
(x east, y up, z south); the road is to +z, the river to -z. Zero on the ground, near the middle of the house.
"""
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
from oc_home import Home, door, win

h = Home("oxgate_river_gallery_house", {
    "siding": "#cfae66", "siding_line": "#b2924f", "roof": "#5d6362", "door": "#2f4a43", "shutter": "#35524a", "plaster": "#dfd3bb",
    "plaster_b": "#b9c4bd", "deck": "#8d8a80", "sofa": "#6d3f3a", "blanket": "#4d6378", "rug": "#5c3a34",
})
FY = h.floor_y = 0.95
CL = FY + 2.8
UP = CL + 0.25
EV = UP + 2.45
W, E, N, S = -3.6, 5.6, -3.4, 3.6
T = 0.2
GN = -5.65                                                      # the gallery's river edge
KW, KN, KS, KCL = -8.1, -2.7, 2.0, FY + 2.45                   # the kitchen wing

# ---- stones and floors ------------------------------------------------------------------------------------------------
h.b(W, E, -0.9, FY, N, S, "stone")
h.b(KW, W, -0.9, FY, KN, KS, "stone_b")
r = random.Random(1884)
for i in range(46):                                             # the bigger stones, standing a little proud
    w_, t_ = r.uniform(0.35, 0.8), r.uniform(0.16, 0.3)
    y = r.uniform(0.12, FY - 0.3)
    k = i % 4
    role = r.choice(("stone", "stone_b", "footing"))
    if k == 0:
        x = r.uniform(W + 0.4, E - 0.4)
        h.b(x - w_ / 2, x + w_ / 2, y, y + t_, S, S + 0.03, role, solid=False)
    elif k == 1:
        z = r.uniform(N + 0.4, S - 0.4)
        h.b(E, E + 0.03, y, y + t_, z - w_ / 2, z + w_ / 2, role, solid=False)
    elif k == 2:
        x = r.uniform(KW + 0.4, W - 0.4)
        h.b(x - w_ / 2, x + w_ / 2, y, y + t_, KS, KS + 0.03, role, solid=False)
    else:
        z = r.uniform(KN + 0.4, KS - 0.4)
        h.b(KW - 0.03, KW, y, y + t_, z - w_ / 2, z + w_ / 2, role, solid=False)
h.floor(W + T, 0.0, N + T, S - T, FY, "floor", boards="x")
h.floor(0.0, 2.35, N + T, S - T, FY, "floor", boards="z")
h.floor(2.35, E - T, N + T, S - T, FY, "floor", boards="x")
h.floor(KW + T, W + T, KN + T, KS - T, FY, "lino")

# ---- the house -----------------------------------------------------------------------------------------------------------
G = (FY + 0.65, FY + 2.35)
U = (UP + 0.6, UP + 2.05)
h.wall("x", S - T / 2, 1, W, E, FY, EV, [
    door(0.72, 1.1, leaf=1), win(-2.45, 0.95, *G, shutters=(-1, 1)), win(-0.95, 0.7, *G), win(3.95, 1.5, *G, lights=2),
    win(-2.45, 0.95, *U, hole=False, shutters=(-1, 1)), win(0.55, 0.8, *U, hole=False, shutters=(-1, 1)), win(2.6, 0.6, UP + 1.1, U[1], hole=False), win(4.4, 0.95, *U, hole=False, shutters=(-1, 1))],
    laps=0.21)
h.wall("x", N + T / 2, -1, W, E, FY, EV, [
    door(0.72, 1.1, leaf=-1), win(-2.0, 1.7, FY + 0.45, G[1], lights=2), win(3.9, 1.2, *G),
    win(-2.4, 0.95, *U, hole=False), win(2.2, 0.95, *U, hole=False), win(4.5, 0.8, *U, hole=False)], laps=0.21)
h.wall("z", E - T / 2, 1, N + T, S - T, FY, EV, [
    win(1.75, 2.0, FY + 0.6, G[1], lights=3), win(-1.9, 0.9, *G), win(0.5, 0.9, *U, hole=False), win(-2.2, 0.7, *U, hole=False)], laps=0.21)
h.wall("z", W + T / 2, -1, N + T, S - T, FY, EV, [
    door(-0.9, 1.1, FY, FY + 2.15), win(2.85, 0.7, *G), win(1.9, 0.9, *U, hole=False)], laps=0.21)
# the upstairs door to the gallery, painted shut
h.b(0.2, 1.2, UP + 0.02, UP + 2.1, N - 0.05, N, "door", solid=False)
h.b(0.42, 0.98, UP + 1.15, UP + 1.9, N - 0.065, N - 0.05, "glass", solid=False)
for x in (0.13, 1.27):
    h.b(x - 0.07, x + 0.07, UP, UP + 2.1, N - 0.06, N, "trim", solid=False)
h.b(0.0, 1.4, UP + 2.1, UP + 2.24, N - 0.07, N, "trim", solid=False)
for x, z in ((W, S), (E, S), (E, N), (W, N)):
    h.b(x - 0.09, x + 0.09, FY - 0.02, EV - 0.1, z - 0.09, z + 0.09, "trim", solid=False)
h.b(W - 0.03, E + 0.03, FY - 0.1, FY + 0.06, S - 0.02, S + 0.05, "trim", solid=False)
h.b(E - 0.02, E + 0.05, FY - 0.1, FY + 0.06, N, S, "trim", solid=False)

# rooms
h.inner("z", 0.0, N + T, S - T, [(1.35, 1.3, 2.2)], top=CL)
h.inner("z", 2.35, N + T, S - T, [(2.3, 1.15), (-2.65, 1.05)], top=CL, role="plaster")
h.inner("x", -0.35, 2.41, E - T, [(4.6, 1.05)], top=CL, role="plaster_b", other="plaster")
h.b(1.38, 2.29, FY, CL, -1.9, 1.5, "plaster_b")                # the stair, shut in
h.b(1.34, 1.38, FY, FY + 2.05, 0.55, 1.4, "door_in", solid=False)
h.b(1.3, 1.34, FY + 0.98, FY + 1.03, 0.65, 0.7, "steel", solid=False)
h.b(W + T, E - T, CL, CL + 0.25, N + T, S - T, "plaster")

# the roof, its ridge nearer the road; the river side runs down to cover the gallery
RZ, RP = 0.75, EV + 2.15
ZS, ZN = S + 0.45, N - 0.02
fall = lambda z: EV + 0.12 + (RP - EV - 0.12) * ((z - N) / (RZ - N))
h.roof("x", W - 0.35, E + 0.35, [(GN - 0.4, EV - 0.42), (ZN, fall(ZN)), (RZ, RP), (ZS, EV - 0.22)], "roof", seams=0.62)
south = lambda z: RP + (EV - 0.22 - RP) * (z - RZ) / (ZS - RZ)
for x, o in ((E - T / 2, 1), (W + T / 2, -1)):
    h.gable_end("z", x, o, [(N, EV), (S, EV), (S, south(S) - 0.17), (RZ, RP - 0.17), (N, fall(N) - 0.17)], laps=0.21, skip=[(-0.05, 0.95, EV + 0.55, EV + 1.5)])
    f = E if o > 0 else W
    h.put("z", 0.45, EV + 1.02, f + o * 0.012, 0.6, 0.75, 0.03, "glass")
    h.put("z", 0.45, EV + 1.02, f + o * 0.03, 0.05, 0.75, 0.03, "sash")
    for z in (0.1, 0.8):
        h.put("z", z, EV + 1.02, f + o * 0.02, 0.1, 0.9, 0.05, "trim")
    h.put("z", 0.45, EV + 1.45, f + o * 0.02, 0.8, 0.12, 0.06, "trim")
    h.put("z", 0.45, EV + 0.6, f + o * 0.03, 0.84, 0.08, 0.1, "trim")

# the lookout
LX, LZ, LB, LT = -1.75, 0.6, RP - 0.75, RP + 1.45
h.b(LX - 0.95, LX + 0.95, LB, RP + 0.42, LZ - 0.95, LZ + 0.95, "siding")
h.b(LX - 1.0, LX + 1.0, RP + 0.42, RP + 0.5, LZ - 1.0, LZ + 1.0, "trim", solid=False)
h.b(LX - 0.86, LX + 0.86, RP + 0.5, LT, LZ - 0.86, LZ + 0.86, "glass")
for i in (-1, 1):
    for j in (-1, 1):
        h.b(LX + i * 0.88 - 0.07, LX + i * 0.88 + 0.07, RP + 0.5, LT, LZ + j * 0.88 - 0.07, LZ + j * 0.88 + 0.07, "trim", solid=False)
    for k in (-0.28, 0.28):
        h.b(LX + k - 0.03, LX + k + 0.03, RP + 0.5, LT, LZ + i * 0.88 - 0.03, LZ + i * 0.88 + 0.03, "sash", solid=False)
        h.b(LX + i * 0.88 - 0.03, LX + i * 0.88 + 0.03, RP + 0.5, LT, LZ + k - 0.03, LZ + k + 0.03, "sash", solid=False)
h.b(LX - 1.15, LX + 1.15, LT, LT + 0.12, LZ - 1.15, LZ + 1.15, "trim", solid=False)
h.seen.prism((LX, -LZ, LT + 0.12, 2.4, 2.4), (LX, -LZ, LT + 0.75, 0.3, 0.3), h.mat("roof"))
h.seen.lathe((LX, -LZ), [(LT + 0.7, 0.06), (LT + 1.2, 0.05), (LT + 1.26, 0.12), (LT + 1.4, 0.12), (LT + 1.5, 0.0)], 7, h.mat("trim"))
h.chimney(4.85, 0.75, 0.55, 0.85, EV + 1.0, RP + 1.05, "brick")

# ---- the bay the dining room looks out of -----------------------------------------------------------------------------------
h.b(E, E + 0.62, -0.6, FY + 0.6, 0.65, 2.85, "siding")
h.b(E, E + 0.68, FY + 0.56, FY + 0.64, 0.6, 2.9, "trim", solid=False)
h.b(E + 0.5, E + 0.56, FY + 0.64, G[1], 0.72, 2.78, "glass")
for z in (0.72, 2.78):
    h.b(E, E + 0.56, FY + 0.64, G[1], z - 0.03, z + 0.03, "glass")
    h.b(E + 0.5, E + 0.62, FY + 0.6, G[1], z - 0.06, z + 0.06, "trim", solid=False)
for z in (1.4, 2.1):
    h.b(E + 0.52, E + 0.6, FY + 0.64, G[1], z - 0.05, z + 0.05, "trim", solid=False)
h.b(E + 0.52, E + 0.58, FY + 1.6, FY + 1.66, 0.72, 2.78, "sash", solid=False)
h.sheet("x", 0.5, 3.0, [(E - 0.02, G[1]), (E + 0.78, G[1]), (E + 0.78, G[1] + 0.1), (E - 0.02, G[1] + 0.5)], "roof", edges={0: "soffit", 1: "trim"})

# ---- the kitchen wing ---------------------------------------------------------------------------------------------------------
KT = KCL + 0.1
h.wall("x", KS - T / 2, 1, KW, W, FY, KT, [win(-4.7, 0.9, FY + 0.95, FY + 2.05), win(-6.9, 0.5, FY + 1.35, FY + 2.05, hung=False)], laps=0.24)
h.wall("x", KN + T / 2, -1, KW, W, FY, KT, [door(-4.55, 1.05, leaf=1), win(-5.75, 0.8, FY + 1.05, FY + 2.05), win(-7.35, 0.6, FY + 1.1, FY + 2.05)], laps=0.24)
h.wall("z", KW + T / 2, -1, KN + T, KS - T, FY, KT, [win(0.2, 0.7, FY + 1.0, FY + 2.05)], laps=0.24)
for z in (KN, KS):
    h.b(KW - 0.08, KW + 0.08, FY - 0.02, KT, z - 0.08, z + 0.08, "trim", solid=False)
KP, KZ = KT + 1.75, -0.55
h.roof("x", KW - 0.3, W, [(KN - 0.35, KT - 0.08), (KZ, KP), (KS + 0.35, KT - 0.16)], "roof", thick=0.14, seams=0.55)
h.gable_end("z", KW + T / 2, -1, [(KN, KT), (KS, KT), (KS, KT - 0.02 + 0.03), (KZ, KP - 0.15), (KN, KT + 0.03)], laps=0.24)
h.b(KW + T, W, KCL, KCL + 0.1, KN + T, KS - T, "plaster_b")
h.inner("z", -6.55, KN + T, KS - T, [(-1.0, 1.0)], top=KCL)
h.chimney(-5.7, 0.9, 0.7, 0.55, KCL, KP + 0.95, "brick_dark", pots=0)

# ---- the stoop to the road --------------------------------------------------------------------------------------------------------
h.b(-0.25, 1.7, -0.5, FY, S, S + 1.15, "stone")
h.b(-0.3, 1.75, FY - 0.08, FY + 0.005, S, S + 1.2, "stone_b", solid=False)
h.steps("z", S + 2.75, S + 1.15, 0, FY, 0.72, 1.5, "stone")
for x in (-0.12, 1.57):
    h.post(x, S + 1.02, FY, FY + 2.5, 0.13, "trim", cap="trim")
h.sheet("z", -0.5, 1.95, [(S, FY + 2.52), (S + 1.35, FY + 2.42), (S + 1.35, FY + 2.52), (S, FY + 3.0)], "roof", edges={0: "soffit", 1: "trim"}, ends=("trim", "trim"), solid=False)
h.rail((-0.12, S + 0.05), (-0.12, S + 1.05), FY)
h.rail((1.62, S + 1.1), (1.62, S + 2.7), FY, "dark", y2=0.05, gap=0.8)

# ---- the gallery ------------------------------------------------------------------------------------------------------------------
XS = (W + 0.1, -1.35, 0.9, 3.0, E - 0.1)
for x in XS:
    h.b(x - 0.22, x + 0.22, -0.6, FY - 0.14, GN + 0.02, GN + 0.46, "brick")
    h.round(x, GN + 0.14, [(FY, 0.1), (FY + 0.85, 0.1), (FY + 0.95, 0.075), (CL - 0.35, 0.065), (CL - 0.25, 0.11), (CL, 0.11)], 8, "trim", solid=0.09)
    h.round(x, GN + 0.14, [(UP, 0.09), (UP + 0.9, 0.09), (UP + 0.98, 0.065), (EV - 0.62, 0.06), (EV - 0.45, 0.1)], 8, "trim", solid=0.08)
h.b(W, E, FY - 0.14, FY, GN, N, "deck")
for i in range(20):                                             # lattice between the piers
    x = W + 0.4 + i * (E - W - 0.8) / 19
    h.stick((x - 0.25, 0.0, GN + 0.2), (x + 0.25, FY - 0.14, GN + 0.2), 0.03, 0.05, "trim")
h.b(W + 0.1, E - 0.1, -0.3, FY - 0.14, GN + 0.24, GN + 0.3, "dark")
h.b(W, W + 0.06, -0.3, FY - 0.14, GN + 0.3, N, "dark")
h.b(E - 0.06, E, -0.3, FY - 0.14, GN + 0.3, N, "dark")
A0, A1, HW = -3.35, 1.45, 0.98                                  # the stair up: along the river rail, climbing east to west
h.steps("x", A1, A0 + 0.95, FY, UP, GN + 0.27 + HW / 2, HW, "deck", closed=False, stringer="trim")
h.b(W, E, CL, UP, GN + 0.3 + HW, N, "deck")                     # the upper deck, open over the stair
h.b(W, A0 + 0.95, CL, UP, GN, GN + 0.3 + HW, "deck")
h.b(A1 + 0.0, E, CL, UP, GN, GN + 0.3 + HW, "deck")
h.b(A0 + 0.95, A1, CL + 0.02, UP, GN, GN + 0.2, "deck")
h.b(W - 0.02, E + 0.02, CL - 0.08, UP + 0.02, GN - 0.04, GN, "trim", solid=False)
h.rail((A0 + 0.95, GN + 0.36 + HW), (A1, GN + 0.36 + HW), UP)
h.rail((A1 + 0.06, GN + 0.36 + HW), (A1 + 0.06, GN + 0.14), UP)
h.rail((A1, GN + 0.36 + HW), (A0 + 0.95 + 1.6, GN + 0.36 + HW), FY, y2=FY + 2.05, gap=0.3)
for y in (FY, UP):
    for a, c in zip(XS, XS[1:]):
        if y == FY and a > 2:
            continue
        h.rail((a + 0.1, GN + 0.14), (c - 0.1, GN + 0.14), y, posts=False)
    h.rail((W + 0.1, GN + 0.24), (W + 0.1, N), y, posts=False)
    h.rail((E - 0.1, GN + 0.24), (E - 0.1, N), y, posts=False)
h.rail((4.95, GN + 0.14), (E - 0.2, GN + 0.14), FY)
h.steps("z", GN - 1.6, GN, 0, FY, 4.0, 1.7, "deck")
h.rail((3.1, GN - 1.55), (3.1, GN), 0.05, y2=FY, gap=0.25)
h.steps("z", KN - 1.55, KN - 0.9, 0, FY * 0.55, -4.55, 1.2, "stone")     # the kitchen's own steps
h.b(-5.15, -3.95, -0.5, FY * 0.55, KN - 0.95, KN - 0.55, "stone")
h.steps("z", KN - 0.6, KN, FY * 0.55, FY, -4.55, 1.2, "stone")

# ---- in the rooms --------------------------------------------------------------------------------------------------------------------
h.b(-3.4, -2.95, FY, CL, 0.55, 2.05, "brick")                   # the sitting room's fire
h.b(-3.0, -2.93, FY + 0.05, FY + 0.8, 0.9, 1.7, "dark", solid=False)
h.b(-3.0, -2.75, FY + 1.18, FY + 1.27, 0.45, 2.15, "wood", solid=False)
h.b(-2.95, -2.45, FY, FY + 0.05, 0.6, 2.0, "stone", solid=False)
h.sofa(-0.6, -1.6, "W", 1.9)
h.sofa(-1.7, 2.85, "N", 0.95, role="blanket")
h.b(-2.55, -1.0, FY + 0.021, FY + 0.03, -2.2, 1.7, "rug", solid=False)
h.shelves(-3.22, -2.55, "E", 1.1, 2.0)
h.table(4.05, 1.65, 1.7, 0.95, "NSEW")
h.b(2.45, 2.9, FY, FY + 0.95, 0.15, 1.5, "wood")               # a sideboard
h.b(2.5, 2.8, FY + 0.95, FY + 1.2, 0.6, 0.95, "white", solid=False)
h.bed(4.55, -2.05, "N", 1.45)
h.b(2.45, 2.95, FY, FY + 1.9, -1.85, -0.75, "wood")
h.counter(-3.99, 1.4, "N", 0.6)
h.counter(-5.0, 1.47, "N", 1.35, sink=0.0)
h.b(-6.4, -5.75, FY, FY + 0.92, 1.15, 1.78, "white")           # the range, under its own chimney
h.b(-6.38, -5.77, FY + 0.92, FY + 0.95, 1.2, 1.7, "dark", solid=False)
h.fridge(-6.1, -2.12, "S", "white")
h.table(-5.55, -0.55, 1.0, 0.75, "WE")
h.bath(-7.45, 1.05, "E", 1.5)
h.toilet(-7.6, -0.5, "E")
h.basin(-7.0, -2.25, "S")
h.b(0.12, 0.4, FY, FY + 1.75, 2.3, 2.9, "wood")                # a clock in the hall
h.b(0.4, 0.42, FY + 1.3, FY + 1.6, 2.45, 2.75, "white", solid=False)
h.chair(3.1, -4.1, "N", "trim", solid=True)
h.chair(-2.6, -3.85, "N", "trim", solid=True)
h.b(2.0, 3.6, UP, UP + 0.45, -4.1, -3.6, "trim")               # a bench on the upper deck
h.b(2.0, 3.6, UP + 0.45, UP + 0.9, -3.66, -3.6, "trim", solid=False)
for x, z in ((-1.9, 0), (4.0, 1.65), (4.0, -1.9), (0.7, 0)):
    h.lamp(x, z, CL)
h.lamp(-5.2, -0.5, KCL)

h.done(
    "Oxgate river gallery house: a river pilot's house of about 1884 for Ferry Lane's lots at the water. Main block 9.2 x 7.0 m, two storeys, "
    "an older one-storey kitchen wing 4.5 m to the west, a two-storey gallery the length of the river side with a stair in it to the upper "
    "deck, a glazed lookout on the ridge. Floor top 0.95. Walk-in: hall, sitting room, dining room, back bedroom, kitchen, bathroom, both "
    "gallery decks; the hall's stair shut in, the upstairs rooms closed. Road to +z, river to -z; zero on the ground.",
    start=(0.72, 7.2), cuts=(FY + 2.0, UP + 1.2),
    rooms={"hall": (0.7, FY, 1.0), "sitting room": (-1.6, FY, 0.4), "dining room": (3.1, FY, 2.6), "bedroom": (3.3, FY, -2.6), "kitchen": (-4.4, FY, 0.0),
           "bathroom": (-7.0, FY, -1.2), "gallery": (2.2, FY, -4.3), "upper gallery": (0.5, UP, -3.9), "kitchen steps": (-4.5, 0, -5.0)},
)
