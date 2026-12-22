"""A fishing camp on Landing Road: a small house up on posts at the river, lived in all year now. Original design.

Run with:  python3 art/build.py oxgate_river_camp
Writes mods/base/models/oxgate_river_camp.glb and its record to art/data/.

The river comes up. So the floor stands 2.6 m over the lawn, and everything that can get wet is under it: a boat on
trestles, a freezer up on blocks, room for a car. Boards nailed to one post mark how high the water has been. The
stair climbs the east side to a door off the kitchen; a second goes down from the screened porch towards the jetty.
The rusted roof has its ridge off the middle and runs on down over the landing.

Walk-in: a kitchen and sitting room the width of the house, a bedroom, a bathroom and a bunk room behind it, the porch.
Doors at least 1.0 m wide and 2.15 m high. Measured the game's way (x east, y up, z south); the road is to +z and the
river to -z. Zero on the ground in the middle of the house.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
from oc_home import Home, door, win

h = Home("oxgate_river_camp", {
    "siding": "#7f9384", "siding_line": "#65786b", "trim": "#e3dcc6", "roof": "#8a5a44", "door": "#c4923a", "post": "#4e443a",
    "patch": "#a8a08c", "boat": "#6f7f6a", "mark": "#d8d2be", "screen": "#4a514e", "floor": "#a07c50", "plaster": "#c9a878",
    "plaster_b": "#d9d6c4", "sofa": "#5d6b52", "blanket": "#a8552f",
})
FY = h.floor_y = 2.6
CL = FY + 2.5
W, E, N, S = -3.7, 3.7, -4.9, 3.6
PN = -7.5                                                       # the porch's river edge
PKX, PK = -0.9, CL + 1.55                                       # the ridge, off the middle

# ---- what holds it up -------------------------------------------------------------------------------------------------
for x in (-3.45, 0.0, 3.45):
    for z in (-7.25, -4.7, -0.7, 3.35):
        h.post(x, z, 0.12, FY - 0.45, 0.3, "post")
        h.b(x - 0.32, x + 0.32, -0.5, 0.14, z - 0.32, z + 0.32, "concrete")
for z in (-7.25, -4.7, -0.7, 3.35):
    h.b(W, E, FY - 0.45, FY - 0.2, z - 0.1, z + 0.1, "post")
h.b(W, E, FY - 0.2, FY, PN, S, "deck")
for i in range(9):
    h.b(W + 0.05, E - 0.05, FY - 0.4, FY - 0.2, PN + 0.7 + i * 1.2 - 0.03, PN + 0.7 + i * 1.2 + 0.03, "timber", solid=False)
for a, c in (((-3.45, 0.4, -4.7), (-3.45, 2.1, -0.7)), ((-3.45, 2.1, -4.7), (-3.45, 0.4, -0.7)), ((-3.45, 0.4, 3.35), (0.0, 2.1, 3.35))):
    h.stick(a, c, 0.06, 0.16, "timber")
h.sheet("z", -3.5, -3.4, [(-4.7, 0.3), (-0.7, 0.3), (-0.7, 2.1), (-4.7, 2.1)], "timber", solid=True, seen=False)
for y, w in ((0.55, 0.34), (0.95, 0.28), (1.62, 0.42)):         # how high the river has been
    h.b(0.0 - w / 2, w / 2, y, y + 0.09, 3.5, 3.53, "mark", solid=False)

# ---- floors and walls -------------------------------------------------------------------------------------------------
h.floor(W + 0.1, E - 0.1, N + 0.1, 0, FY, "floor", boards="x")
h.floor(W + 0.1, -0.6, 0, S - 0.1, FY, "floor", boards="z")
h.floor(-0.6, 1.6, 0, S - 0.1, FY, "lino")
h.floor(1.6, E - 0.1, 0, S - 0.1, FY, "floor", boards="z")
T = 0.16
h.wall("x", S - T / 2, 1, W, E, FY - 0.25, CL, [win(-2.3, 1.3, FY + 0.95, FY + 2.0, lights=2, hung=False), win(0.45, 0.6, FY + 1.4, FY + 2.0, hung=False),
       win(2.7, 0.8, FY + 0.85, FY + 2.0)], thick=T, battens=0.62)
h.wall("x", N + T / 2, -1, W, E, FY - 0.25, CL, [door(-1.5, 1.5, FY, FY + 2.2), win(1.7, 2.1, FY + 0.95, FY + 2.05, lights=3, hung=False)], thick=T, battens=0.62)
h.wall("z", E - T / 2, 1, N + T, S - T, FY - 0.25, CL, [door(-0.75, 1.1, leaf=1), win(-3.1, 1.0, FY + 1.1, FY + 2.0, hung=False, lights=2), win(1.9, 0.8, FY + 0.95, FY + 2.0)], thick=T, battens=0.62)
h.wall("z", W + T / 2, -1, N + T, S - T, FY - 0.25, CL, [win(-3.6, 1.1, FY + 0.85, FY + 2.0), win(1.6, 1.0, FY + 0.95, FY + 2.0)], thick=T, battens=0.62)
h.b(W + 0.62 * 7.35, W + 0.62 * 9.3, FY + 0.05, FY + 0.7, S, S + 0.03, "patch", solid=False)      # a panel put back in another colour
h.b(W - 0.03, W, FY - 0.2, FY + 1.15, -1.7, -0.5, "patch", solid=False)
for x, z in ((W, S), (E, S), (E, N), (W, N)):
    h.b(x - 0.08, x + 0.08, FY - 0.25, CL, z - 0.08, z + 0.08, "trim", solid=False)

h.inner("x", 0, W + T, E - T, [(-2.4, 1.05), (0.45, 1.0), (2.75, 1.05)], top=CL)
h.inner("z", -0.6, 0.06, S - T, top=CL)
h.inner("z", 1.6, 0.06, S - T, top=CL)
h.b(W, E, CL, CL + 0.12, N, S, "plaster_b")

# ---- the roof, down over the landing on the east and out over the porch on the river ------------------------------------
WE, EE = CL + 0.22, CL - 0.02
top = [(W - 0.45, WE - 0.12), (PKX, PK), (E + 1.75, EE - 0.38)]
h.roof("z", N - 0.25, S + 0.55, top, "roof", thick=0.12, seams=0.78, under="timber")
for z, o in ((S - T / 2, 1), (N + T / 2, -1)):
    f = lambda x: PK - 0.13 - (PK - EE + 0.38) * (x - PKX) / (E + 1.75 - PKX)
    h.gable_end("x", z, o, [(W, CL), (E, CL), (E, f(E)), (PKX, PK - 0.13), (W, CL + 0.1)], thick=T, battens=0.62)
h.put("x", PKX - 0.2, CL + 0.72, S + 0.01, 0.6, 0.4, 0.04, "dark")          # the vent in the front gable
for i in range(4):
    h.put("x", PKX - 0.2, CL + 0.58 + i * 0.1, S + 0.035, 0.56, 0.03, 0.04, "trim")
h.round(-2.95, -2.0, [(CL, 0.13), (PK + 0.55, 0.13), (PK + 0.56, 0.2), (PK + 0.68, 0.2), (PK + 0.8, 0.0)], 8, "steel")

# ---- the screened porch -------------------------------------------------------------------------------------------------
h.floor(W, E, PN, N, FY, "deck", boards="x", line="post")
PW = 1.0
h.roof("x", W - 0.4, E + 0.3, [(PN - 0.45, FY + 2.12), (N + 0.02, CL + 0.12)], "roof", thick=0.1, seams=0.78, under="timber")
for x in (W + 0.06, -1.85, 0.0, 1.85, E - 0.06):
    h.post(x, PN + 0.06, FY, FY + 2.16, 0.12, "trim")
for x in (W + 0.06, E - 0.06):
    h.post(x, -6.2, FY, FY + 2.3, 0.12, "trim")
h.b(W, E, FY + 2.1, FY + 2.22, PN, PN + 0.12, "trim", solid=False)
h.b(W, E, FY + 0.72, FY + 0.8, PN, PN + 0.12, "trim", solid=False)
h.b(W, E, FY, FY + 0.72, PN + 0.03, PN + 0.09, "siding")
h.b(W, E, FY + 0.8, FY + 2.1, PN + 0.05, PN + 0.07, "screen", seen=False)
for i in range(1, 12):                                          # the screen, as a few wires: it is looked through
    x = W + i * (E - W) / 12
    h.b(x - 0.008, x + 0.008, FY + 0.8, FY + 2.1, PN + 0.05, PN + 0.066, "screen", solid=False)
for i in range(1, 4):
    h.b(W, E, FY + 0.8 + i * 0.325 - 0.008, FY + 0.8 + i * 0.325 + 0.008, PN + 0.05, PN + 0.066, "screen", solid=False)
h.b(E - 0.09, E - 0.03, FY, FY + 0.72, PN, N, "siding")
h.b(E - 0.12, E, FY + 0.72, FY + 0.8, PN, N, "trim", solid=False)
h.b(E - 0.07, E - 0.05, FY + 0.8, FY + 2.3, PN, N, "screen", seen=False)
for i in range(1, 5):
    z = PN + i * (N - PN) / 5
    h.b(E - 0.07, E - 0.054, FY + 0.8, FY + 2.15, z - 0.008, z + 0.008, "screen", solid=False)
h.b(W + 0.03, W + 0.09, FY, FY + 0.72, PN, -6.26, "siding")     # the west end: a way out beside the house
h.b(W, W + 0.12, FY + 0.72, FY + 0.8, PN, -6.26, "trim", solid=False)

# ---- stairs ---------------------------------------------------------------------------------------------------------------
h.b(E, E + 1.35, FY - 0.2, FY, -1.75, 0.2, "deck")              # the landing at the kitchen door
for x, z in ((E + 1.25, -1.65), (E + 1.25, 0.1)):
    h.post(x, z, -0.4, FY - 0.2, 0.16, "post")
for z in (-1.65, 0.1):
    h.post(E + 1.25, z, FY, CL - 0.28, 0.1, "trim", solid=False)
h.steps("z", 4.6, 0.2, 0, FY, E + 0.72, 1.1, "deck", closed=False, stringer="timber")
h.rail((E + 1.3, 4.6), (E + 1.3, 0.2), 0, "trim", y2=FY, gap=0.42, pick=0.05)
h.rail((E + 1.3, 0.2), (E + 1.3, -1.7), FY, "trim")
h.rail((E + 0.05, -1.7), (E + 1.3, -1.7), FY, "trim")
h.rail((E + 0.14, 4.6), (E + 0.14, 3.75), 0, "trim", y2=0.5, gap=0.5)
h.b(W - 1.35, W, FY - 0.2, FY, -6.35, -5.0, "deck")             # and the one down to the water
for z in (-6.25, -5.1):
    h.post(W - 1.25, z, -0.4, FY - 0.2, 0.16, "post")
h.steps("z", -10.6, -6.35, 0, FY, W - 0.72, 1.1, "deck", closed=False, stringer="timber")
h.rail((W - 1.3, -10.6), (W - 1.3, -6.35), 0, "trim", y2=FY, gap=0.42, pick=0.05)
h.rail((W - 0.14, -10.6), (W - 0.14, -7.6), 0, "trim", y2=FY * 3.0 / 4.25, gap=0.42, pick=0.05)
h.rail((W - 1.3, -6.35), (W - 1.3, -5.0), FY, "trim")
h.rail((W - 1.3, -5.0), (W - 0.05, -5.0), FY, "trim")

# ---- under the house --------------------------------------------------------------------------------------------------------
for z in (-3.6, -1.4):                                          # a flat boat on two trestles
    h.b(-2.95, -0.75, 0.62, 0.72, z - 0.06, z + 0.06, "timber")
    for x in (-2.8, -0.9):
        h.stick((x - 0.18, 0, z), (x, 0.66, z), 0.07, 0.07, "timber")
        h.stick((x + 0.18, 0, z), (x, 0.66, z), 0.07, 0.07, "timber")
h.sheet("z", -2.55, -1.15, [(-4.5, 0.72), (-0.9, 0.72), (-0.35, 1.02), (-0.45, 1.2), (-4.6, 1.2)], "boat", solid=True)
h.b(-2.42, -1.28, 1.19, 1.215, -4.45, -0.75, "dark", solid=False)
for z in (-3.7, -2.3, -1.2):
    h.b(-2.5, -1.2, 1.17, 1.24, z - 0.14, z + 0.14, "timber", solid=False)
h.b(0.45, 1.75, 0.3, 1.15, -6.75, -6.05, "white")               # the freezer, up on blocks
h.b(0.42, 1.78, 1.15, 1.21, -6.78, -6.02, "white", solid=False)
for x in (0.6, 1.6):
    h.b(x - 0.1, x + 0.1, 0, 0.3, -6.7, -6.1, "concrete")
h.b(-3.2, -0.6, 0.0, 1.9, 2.55, 3.15, "siding")                 # a locker for tools, its doors a hand off the ground
h.b(-1.92, -1.88, 0.12, 1.8, 3.15, 3.17, "dark", solid=False)
for x in (-2.0, -1.8):
    h.b(x - 0.02, x + 0.02, 0.9, 1.08, 3.15, 3.2, "steel", solid=False)
for i, y in enumerate((1.1, 1.24, 1.38)):                       # poles hung along a beam
    h.stick((-3.3, FY - 0.55 - i * 0.07, 0.2 + i * 0.1), (0.4, FY - 0.55 - i * 0.07, 0.35 + i * 0.1), 0.03, 0.03, "timber")
h.seen.lathe((2.6, 5.9), [(0.0, 0.32), (0.75, 0.32), (0.78, 0.3)], 10, h.mat("rust"))
h.hit((2.6, 0.39, -5.9), (0.6, 0.78, 0.6))
h.round(-2.2, 5.15, [(0.45, 0.0), (0.52, 0.3), (0.6, 0.38), (1.5, 0.38), (1.62, 0.3), (1.7, 0.0)], 10, "white", solid=0.36)   # the gas bottle
h.b(-2.6, -1.8, -0.3, 0.5, 4.8, 5.5, "concrete")

# ---- in the rooms -------------------------------------------------------------------------------------------------------------
h.counter(3.23, -3.1, "W", 2.5, sink=0.0, stove=-0.86, upper=((0.95, 0.55),))
h.fridge(3.18, -1.72 + 0.0, "W", "steel")
h.table(0.9, -3.75, 1.5, 0.85, "SW", seat="cabinet")
h.sofa(-0.4, -2.3, "W", 1.9)
h.chair(-2.9, -3.15, "E")
h.stove(-3.0, -2.0, "E", CL)
h.b(-2.7, -0.9, FY + 0.021, FY + 0.03, -2.6, -1.3, "rug", solid=False)
h.shelves(-3.38, -4.35, "E", 0.8, 1.3)
h.b(-0.1, 0.9, FY + 1.35, FY + 1.75, -0.1, -0.06, "timber", solid=False)     # a big fish on a board
h.b(0.05, 0.6, FY + 1.47, FY + 1.63, -0.14, -0.1, "steel", solid=False)
h.b(0.6, 0.76, FY + 1.44, FY + 1.66, -0.13, -0.1, "steel", solid=False)
h.bed(-2.55, 2.4, "N", 1.45)
h.b(-1.45, -0.7, FY, FY + 0.95, 2.95, 3.4, "wood")
h.bath(0.45, 3.05, "N", 1.75)
h.toilet(1.27, 1.95, "W")
h.basin(-0.28, 1.7, "E")
h.bed(3.0, 2.35, "N", 0.95, blanket="sofa")                                   # bunks
h.b(2.5, 3.5, FY + 1.35, FY + 1.5, 1.35, 3.4, "wood")
h.b(2.55, 3.45, FY + 1.5, FY + 1.62, 1.38, 3.36, "blanket", solid=False)
for z in (1.4, 3.35):
    h.b(2.48, 2.56, FY, FY + 1.75, z - 0.04, z + 0.04, "wood")
h.chair(1.7, -5.75, "N", "timber", solid=True)
h.chair(2.7, -5.6, "N", "timber", solid=True)
h.b(-0.6, 0.5, FY, FY + 0.75, -7.25, -6.7, "timber")                          # the bench where fish are cleaned
h.b(-0.5, -0.1, FY + 0.75, FY + 0.79, -7.15, -6.8, "steel", solid=False)
for x, z in ((0.3, -2.6), (-2.2, 1.6), (0.45, 1.6), (2.4, 1.0)):
    h.lamp(x, z, CL)

h.done(
    "Oxgate river camp: a fishing camp on posts for the narrow lots at the water, 7.4 x 11.1 m under one off-centre rusted metal roof "
    "that runs down over the landing. Floor top 2.6: a car, a boat and a freezer under it, high water marked on a post. Outside stair to "
    "the kitchen door on the east; a second down from the screened river porch. Walk-in: kitchen and sitting room, bedroom, bathroom, "
    "bunk room, porch. Road to +z, river to -z; zero on the ground in the middle.",
    start=(4.4, 6.2), cuts=(2.2, FY + 1.9),
    rooms={"kitchen": (1.6, FY, -1.6), "sitting room": (-1.6, FY, -3.2), "bedroom": (-2.4, FY, 0.9), "bathroom": (0.45, FY, 1.3), "bunk room": (2.1, FY, 1.6),
           "porch": (-2.0, FY, -6.2), "under it": (1.7, 0, 0.5), "the river lawn": (-6.0, 0, -9.0)},
)
