"""A split-level on Levee Lane, 1972: three floors, each half a flight from the next. Original design.

Run with:  python3 art/build.py oxgate_country_split_level
Writes mods/base/models/oxgate_country_split_level.glb, its _far model, and their records to art/data/.

The levee was new and the lots were cheap, and a man from the cereal works built it from a magazine. You come in on the
middle floor, 1.2 m up. Half a flight down is the den, and the garage beside it; half a flight up are the bedrooms, over
the garage and hanging out past it at the front. There is a hoop over the garage door, a hand too low.

Walk-in, all of it: sitting room, kitchen, den, garage (opening 4.4 m wide, 2.2 m high), three bedrooms and a bathroom,
and a deck behind. The siding, brick, trim and roof are painted into one image (art/lib/oc_paint.py). Measured the game's
way (x east, y up, z south); the road is to +z. Zero on the ground under the wall between the two halves, near the middle
of the house from front to back.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
from oc_painter_homes import PaintedHome, door, win

h = PaintedHome("oxgate_country_split_level", {
    "siding": "#8f9160", "brick": "#a87f60", "roof": "#574d46", "trim": "#e8e2cf", "door": "#c4602c", "plaster": "#ddd2b2", "wood": "#7a5636",
    "floor": "#b59a5f", "carpet": "#8a5a2c", "lino": "#b9b093", "stone": "#a09b90", "sofa": "#7a6a3c", "rug": "#a8602c", "blanket": "#7c8a4a", "cabinet": "#7a4e2a",
}, {"siding": ("battens", 0.3), "stone": "concrete", "plaster": ("room", "panel")}, tint="siding", seed=1972, size=1024, far_tint=False)
LO, FY, UP = 0.08, 1.2, 2.75                                    # the three floors
W, X, E = -6.6, -0.4, 6.6                                       # the west wall, the wall between the halves, the east wall
N, S, SU = -5.0, 3.9, 4.4                                       # the west half; upstairs hangs out to SU
EN, ES = -4.2, 3.2                                              # the east half
CU, CM = UP + 2.4, FY + 2.5
T = 0.2
A0, A1, A2 = -3.9, -2.95, -1.95                                 # the two flights: down between A0 and A1, up between A1 and A2
h.floor_y = FY

# ---- slabs and floors -----------------------------------------------------------------------------------------------------------------
h.b(W, X, -0.7, LO, N, S, "stone")
h.b(X, E, -0.7, FY, EN + 0.01, ES - 0.01, "stone")
h.b(W + 0.01, -2.9, UP - 0.25, UP, N + 0.01, SU - 0.01, "plaster")
h.b(-2.9, X, UP - 0.25, UP, A2, SU - 0.01, "plaster")
h.b(-2.9, X, UP - 0.25, UP, N + 0.01, A0, "plaster")
h.floor(W + T, -2.9, N + T, SU - T, UP, way="z")
h.floor(-2.9, X, A2, SU - T, UP, way="z")
h.floor(-2.9, X, N + T, A0 - 0.12, UP, way="z")
h.floor(X, E - T, -0.35, ES - T, FY)
h.floor(X, 1.6, EN + T, -0.35, FY)
h.floor(1.6, E - T, EN + T, -0.35, FY, "lino")
h.floor(W + T, X, N + T, -1.85, LO, "carpet")

# ---- the west half ------------------------------------------------------------------------------------------------------------------------
lo = dict(skin="brick", thick=T)
up = dict(skin="siding", thick=T, ends=0.12, grime=0)
B, C = (UP + 0.9, UP + 2.05), UP - 0.25
h.wall("x", S - T / 2, 1, W, X, 0.0, C, [door(-3.75, 4.4, LO, LO + 2.2)], shade=0.8, **lo)
h.wall("x", N + T / 2, -1, W, X, 0.0, C, [door(-4.6, 1.1, LO, LO + 2.15, leaf=-1), win(-3.0, 1.2, LO + 1.0, LO + 2.0, lights=2, hung=False)], shade=0, **lo)
h.wall("z", W + T / 2, -1, N + T, S - T, 0.0, C, [win(-3.4, 1.6, LO + 1.15, LO + 2.0, lights=2, hung=False), win(1.4, 0.8, LO + 1.3, LO + 2.0, hung=False)], shade=0, **lo)
h.wall("x", SU - T / 2, 1, W, X, C, CU, [win(-4.95, 1.9, *B, lights=2, hung=False, shutters=(-1, 1)), win(-1.6, 1.3, *B, lights=2, hung=False, shutters=(-1, 1))], **up)
h.wall("x", N + T / 2, -1, W, X, C, CU, [win(-5.2, 1.4, *B, lights=2, hung=False), win(-3.45, 0.6, UP + 1.2, UP + 2.05, hung=False)], **up)
h.wall("z", W + T / 2, -1, N + T, SU - T, C, CU, [win(-3.6, 1.0, *B, hung=False), win(-0.35, 0.6, UP + 1.3, UP + 2.05, hung=False), win(2.5, 1.0, *B, hung=False)], **up)
pl = dict(thick=T, grime=0, shade=0.3)
h.wall("z", X - T / 2, 1, S - 0.7, SU - T, C, CU, skin="siding", **pl)
h.wall("z", X - T / 2, 1, N + T, EN, 0.0, CU, skin="siding", **pl)
h.wall("z", X - T / 2, 1, ES, S - T, 0.0, C, skin="brick", **pl)
h.wall("z", X - T / 2, 1, EN, ES, 0.0, CU, [door((A0 + A2) / 2, A2 - A0, FY, CM)], skin="plaster", far=False, **pl)
h.wall("z", X + 0.01, 1, EN, S - 0.7, CM, CU, thick=0.04, skin="siding", grime=0, shade=0.3)
PX, PY = -3.1, CU + 1.35                                        # its ridge runs to the road, a little east of the middle
kl, kr = (PY - CU) / (PX - W), (PY - CU) / (X - PX)
h.roof("z", N - 0.4, SU + 0.55, [(W - 0.55, CU - 0.55 * kl + 0.08), (PX, PY + 0.08), (X + 0.5, CU - 0.5 * kr + 0.08)], marks=[(0, -2.0, -1.4, 1.2, 1.8, "stone")])
for z, o in ((SU - T / 2, 1), (N + T / 2, -1)):                 # a louvre painted in each gable
    h.gable_end("x", z, o, [(W, CU), (X, CU), (PX, PY - 0.09)], "siding", thick=T)
    h.vent("x", PX - 0.45, PX + 0.45, CU + 0.35, CU + 0.9, z + o * T / 2, o)
h.b(W + T, X - T, CU, CU + 0.12, N + T, SU - T, "plaster")

# ---- the east half --------------------------------------------------------------------------------------------------------------------------------
G = (FY + 0.5, FY + 2.15)
EV = CM + 0.1
el = dict(skin="siding", thick=T, foot=("stone", FY - 0.1), ends=0.12)
h.wall("x", ES - T / 2, 1, X, E, 0.0, EV, [door(0.75, 1.1, leaf=-1), win(4.1, 2.9, *G, lights=3, hung=False)], shade=1.2, **el)
h.wall("x", EN + T / 2, -1, X, E, 0.0, EV, [door(2.55, 1.7, FY, FY + 2.15), win(5.2, 1.3, FY + 1.1, FY + 2.1, lights=2, hung=False)], **el)
h.wall("z", E - T / 2, 1, EN + T, ES - T, 0.0, EV, [win(-2.0, 1.0, FY + 0.9, FY + 2.1, hung=False)], **el)
h.b(X, E, CM, CM + 0.12, EN + T, ES - T, "plaster")
RZ, RY = -0.2, EV + 1.25
kn, ks = (RY - EV) / (RZ - EN), (RY - EV) / (ES - RZ)
h.roof("x", X, E + 0.45, [(EN - 0.5, EV - 0.5 * kn + 0.08), (RZ, RY + 0.08), (ES + 1.35, EV - 1.35 * ks + 0.08)])       # deep over the front step
h.gable_end("z", E - T / 2, 1, [(EN, EV), (ES, EV), (RZ, RY - 0.09)], "siding", thick=T)
h.chimney(E + 0.28, 1.25, 0.55, 1.8, -0.3, RY + 0.75, "brick")  # as wide as a car
h.b(2.5, 5.7, -0.4, 0.75, ES, ES + 0.6, "brick", far=True)      # a planter under the window, and what grew
for x, r, y in ((3.0, 0.38, 1.35), (3.95, 0.46, 1.6), (4.9, 0.36, 1.3)):
    h.round(x, ES + 0.32, [(0.7, r * 0.7), (y - 0.25, r), (y, 0.0)], 6, "plant")

# ---- the front step, the deck behind ------------------------------------------------------------------------------------------------------------------
h.b(X, 2.0, -0.5, FY, ES, ES + 1.3, "stone", far=True)
h.steps("z", ES + 3.2, ES + 1.3, 0, FY, 0.75, 1.5, "stone")
for x in (-0.1, 1.9):
    h.post(x, ES + 1.2, FY, EV - 0.2, 0.1, "trim")
h.rail((1.95, ES + 0.05), (1.95, ES + 1.2), FY, "trim")
h.rail((1.6, ES + 1.35), (1.6, ES + 3.1), FY, "trim", y2=0.1)
DN = EN - 2.9
h.b(1.2, 5.6, FY - 0.15, FY, DN, EN, "deck", far=True)
for x in (1.3, 3.4, 5.5):
    h.post(x, DN + 0.1, -0.5, FY - 0.15, 0.14, "wood")
h.rail((2.75, DN + 0.06), (5.55, DN + 0.06), FY, "wood")
h.rail((5.55, DN + 0.06), (5.55, EN - 0.05), FY, "wood")
h.rail((1.25, DN + 0.06), (1.25, EN - 0.05), FY, "wood")
h.steps("z", DN - 2.0, DN, 0, FY, 2.0, 1.4, "deck", closed=False)
h.rail((2.75, DN - 1.95), (2.75, DN), 0.05, "wood", y2=FY)
h.table(4.4, -5.9, 1.2, 1.2, "WN")

# ---- the stairs -----------------------------------------------------------------------------------------------------------------------------------------------
h.steps("x", -2.15, X, LO, FY, (A0 + A1) / 2, A1 - A0 - 0.04, "wood")
h.steps("x", X, -2.9, FY, UP, (A1 + A2) / 2 + 0.02, A2 - A1 - 0.04, "wood")
h.b(-2.9, X - T, LO, FY + 0.02, A1 - 0.03, A2, "plaster")                      # under the flight up
h.sheet("x", A1 - 0.03, A1 + 0.03, [(-2.9, FY), (X - T, FY), (X - T, FY + 0.12), (-2.9, UP)], "plaster", solid=True)
h.sheet("x", A2 - 0.06, A2, [(-2.9, FY), (X - T, FY), (X - T, UP), (-2.9, UP)], "plaster", solid=True)
h.rail((X - T, A1), (-2.85, A1), FY, "wood", y2=UP, gap=0.25)
h.rail((-2.87, A1 - 0.02), (-2.87, A0), UP, "wood", gap=0.25)
h.inner("x", A0 - 0.05, -2.9, X - T, top=UP - 0.25, bottom=LO)
h.inner("x", A0 - 0.05, -2.9, X - T, top=CU, bottom=UP - 0.25)

# ---- rooms -------------------------------------------------------------------------------------------------------------------------------------------------------
h.inner("x", -1.85, W + T, X - T, [(-5.3, 1.05)], bottom=LO, top=UP - 0.25)      # den and garage
h.inner("x", -0.35, 1.6, E - T, [(2.7, 1.7, 2.2)], top=CM)                       # sitting room and kitchen
u = dict(bottom=UP, top=CU)
h.inner("z", -4.05, N + T, 1.75, [(-2.6, 1.0), (-0.35, 1.0)], **u)
h.inner("x", -1.35, W + T, -4.05, **u)
h.inner("x", 0.55, W + T, -4.05, **u)
h.inner("x", 1.75, -4.11, -2.9, [(-3.5, 1.0)], **u)
h.inner("z", -2.9, A2, SU - T, [(0.6, 1.0)], **u)
h.inner("x", A2 - 0.03, -2.9, X - T, **u)

h.sofa(2.7, 0.35, "S", 2.0)
h.sofa(1.75, 2.3, "E", 0.9)
h.b(E - T - 0.12, E - T, FY, CM, 0.35, 2.15, "stone")
h.hearth_on("z", 0.7, 1.8, FY + 0.33, FY + 1.15, E - T - 0.12, -1)
h.b(E - T - 0.55, E - T - 0.12, FY, FY + 0.33, 0.35, 2.15, "stone")
h.b(5.0, 5.9, FY, FY + 0.75, 2.45, 2.95, "wood")
h.counter(E - T - 0.33, -2.35, "W", 3.2, sink=0.35, stove=-0.6, upper=((-1.2, 0.8),))
h.fridge(4.2, EN + T + 0.38, "S")
h.table(3.9, -1.75, 1.5, 0.9, "NSW", seat="door")
h.sofa(-5.85, -3.3, "E", 1.8, y=LO)
h.b(-3.0, -2.95, LO + 0.5, LO + 1.5, -2.85, -2.0, "dark", solid=False)
h.b(-6.3, -5.7, LO, LO + 0.95, -1.55, -0.2, "wood")             # the workbench in the garage
h.fridge(-1.0, -1.35, "S", y=LO)
h.b(-1.1, -0.7, LO, LO + 0.88, 0.2, 1.6, "wood")
h.b(-5.9, -1.6, LO + 2.24, LO + 2.3, 1.2, S - 0.25, "trim", solid=False)            # its door, up
h.bed(-5.35, -3.55, "S", 1.5, y=UP)
h.b(-4.5, -4.12, UP, UP + 1.1, -4.6, -3.6, "wood")
h.bath(-5.4, 0.1, "N", 1.6, y=UP)
h.toilet(-6.1, -0.85, "E", y=UP)
h.basin(-5.2, -1.08, "S", y=UP)
h.bed(-5.3, 3.0, "E", 1.35, y=UP)
h.shelves(-5.6, 0.78, "S", 1.0, 1.2, y=UP)
h.bed(-1.15, 2.9, "N", 0.95, y=UP)
h.b(-1.1, -0.65, UP, UP + 0.76, -1.3, -0.1, "wood")

# ---- the hoop, and the drive's lip -----------------------------------------------------------------------------------------------------------------------------------
h.b(-4.35, -3.25, C + 0.02, C + 0.75, SU + 0.03, SU + 0.09, "trim")
h.line("x", -4.02, -3.58, C + 0.14, C + 0.46, SU + 0.09, 1, "door")
for a, c in (((-4.03, 0.12), (-4.03, 0.5)), ((-3.57, 0.12), (-3.57, 0.5)), ((-4.05, 0.5), (-3.55, 0.5))):
    h.stick((a[0], C + 0.12, SU + a[1]), (c[0], C + 0.12, SU + c[1]), 0.05, 0.05, "door")
h.sheet("x", S, S + 0.7, [(-6.0, -0.3), (-1.5, -0.3), (-1.5, LO - 0.02), (-6.0, LO - 0.02)], "stone", solid=True)

h.rug(1.8, 3.8, 0.9, 2.4)
h.eyes = [(9.0, 1.7, 14.0, -0.5, 2.6, 1.0), (-11.0, 1.7, -12.0, 0.0, 2.6, -1.0), (0.4, 2.8, 2.6, 5.6, 1.8, 0.2), (2.0, 2.8, -0.7, 5.8, 1.7, -3.2), (-1.0, 1.7, -2.2, -5.6, 0.8, -4.4), (-4.2, 1.7, 3.0, -3.4, 1.0, -1.6), (-4.5, 4.3, -1.8, -5.6, 3.4, -4.6), (-0.7, 2.8, -2.4, -4.0, 3.2, -2.4)]

h.done(
    "Oxgate country split-level: 1972, for Levee Lane and Alder Lane. West half 6.2 x 8.9 m on two floors, garage (opening 4.4 x 2.2 m) and den below, three bedrooms "
    "and a bathroom above, hanging out 0.5 m at the front; east half 7.0 x 7.4 m on one floor between them, sitting room and kitchen; a deck behind. Floors at 0.08, 1.2 "
    "and 2.75, all walkable by two real flights. The outside is painted in one image. Road to +z; zero on the ground under the wall between the halves.",
    start=(0.75, 7.6), cuts=(FY + 1.5, UP + 1.6, UP - 0.4),
    rooms={"sitting room": (1.4, FY, 1.2), "kitchen": (3.2, FY, -2.9), "den": (-4.2, LO, -3.4), "garage": (-3.6, LO, 0.6), "landing": (-3.5, UP, -2.2), "back bedroom": (-4.6, UP, -2.0),
           "bathroom": (-4.7, UP, -0.5), "front bedroom": (-3.5, UP, 2.4), "small bedroom": (-2.2, UP, 1.0), "deck": (3.0, FY, -6.0), "back lawn": (-4.6, 0, -6.6)},
)
