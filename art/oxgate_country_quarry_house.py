"""The quarryman's house on Quarry Turn, 1931, built of what the quarry could not sell. Original design.

Run with:  python3 art/build.py oxgate_country_quarry_house
Writes mods/base/models/oxgate_country_quarry_house.glb and its record to art/data/.

He was paid in stone the last winter, so everything is stone that could be: the walls, the chimney on the front, which
is far too big, and the garage. The entry's gable comes down short on one side and long on the other. The sun room on
the west is his daughter's, 1954, all windows, with a flat roof that has leaked since.

Walk-in: entry, sitting room, study, sun room, bedroom, bathroom, kitchen, and the garage by a door from the kitchen or
through its own (2.7 m wide, 2.3 m high). The upstairs is closed. The walls are plain, for a painted stone to go on.
Measured the game's way (x east, y up, z south); the road is to +z. Zero on the ground in the middle of the house
without its garage.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
from oc_painter_homes import PaintedHome, door, leaf, win

h = PaintedHome("oxgate_country_quarry_house", {
    "stone": "#9a917f", "stone_dark": "#77736a", "roof": "#5a4740", "stucco": "#d3c7a8", "door": "#7a2f2b", "trim": "#e4dcc4",
    "plaster": "#dccfae", "wood": "#5c4632", "cloth": "#46615f", "plant": "#4d6a42", "floor": "#94714a", "timber": "#5c4632", "rug": "#6a3f38", "sofa": "#46615f", "blanket": "#7a4a3a", "leaves": "#4d6a42",
}, {"stone": ("rubble", 0.42), "stone_dark": "stone", "stucco": "stucco", "plaster": ("room", "paint"), "cloth": "cloth", "timber": "wood"}, tint="stone", seed=1931, size=1024)
FY = h.floor_y = 0.45
CL = FY + 2.6
EV = CL + 0.3
T = 0.3
W, E, N, S = -5.0, 4.2, -3.6, 3.4
RZ, RY = 0.35, EV + 3.15                                        # the ridge
GE, GN, GS, GV = 7.75, -3.2, 2.2, 2.75                          # the garage; its floor is nearly the ground's
SW, SN, SS, SV = -7.7, -2.3, 1.9, FY + 2.55                     # the sun room

h.b(W, E, -0.8, FY, N, S, "stone")
h.b(E, GE, -0.7, 0.06, GN, GS, "concrete")
h.b(SW, W, -0.7, FY, SN, SS, "stone")
h.floor(W + T, E - T, -0.2, S - T, FY)
h.floor(W + T, -1.4, N + T, -0.2, FY)
h.floor(-1.4, E - T, N + T, -0.2, FY, "lino")
h.floor(SW + 0.16, W + T, SN + 0.16, SS - 0.16, FY, "lino")

# ---- the house ---------------------------------------------------------------------------------------------------------------------
G = (FY + 0.85, FY + 2.2)
st = dict(skin="stone", thick=T)
h.wall("x", S - T / 2, 1, W, E, FY, EV, [win(-3.85, 1.35, *G, lights=3, hung=False), door(-1.7, 1.3, FY, FY + 2.25), win(1.0, 0.5, FY + 1.1, FY + 2.1, hung=False), win(3.6, 0.5, FY + 1.1, FY + 2.1, hung=False)], **st)
h.wall("x", N + T / 2, -1, W, E, FY, EV, [win(-3.3, 1.2, *G, lights=2), win(-0.45, 0.6, FY + 1.35, FY + 2.15, hung=False), win(1.7, 1.3, FY + 1.1, FY + 2.15, lights=2, hung=False), door(3.3, 1.05, leaf=1)], **st)
h.wall("z", W + T / 2, -1, N + T, S - T, FY, EV, [door(0.75, 1.1), win(-2.9, 0.75, *G)], **st)
h.wall("z", E - T / 2, 1, N + T, S - T, FY, EV, [door(-1.4, 1.05), win(2.75, 0.6, FY + 1.0, FY + 2.15)], **st)
kn, ks = (RY - EV) / (RZ - N), (RY - EV) / (S - RZ)
h.roof("x", W - 0.3, E + 0.3, [(N - 0.4, EV - 0.4 * kn + 0.1), (RZ, RY + 0.1), (S + 0.4, EV - 0.4 * ks + 0.1)], "roof", thick=0.2, edge="timber")
for x, o in ((W + T / 2, -1), (E - T / 2, 1)):                  # stucco and timbers in the ends, and a window
    h.gable_end("z", x, o, [(N, EV), (S, EV), (RZ, RY - 0.12)], "stucco", thick=T)
    f = x + o * T / 2
    h.line("z", N, S, EV - 0.1, EV + 0.1, f, o, "timber", 0.03)
    z0 = -0.1 if o > 0 else 0.5
    h.window_on("z", f, o, z0, 0.9, EV + 0.65, EV + 1.65, "trim", lights=2, hung=False)
    for z in (-1.75, 1.75) if o > 0 else (-2.0, -0.55):
        h.line("z", z - 0.08, z + 0.08, EV + 0.1, EV + min((z - N) * kn, (S - z) * ks) - 0.15, f, o, "timber", 0.03, True)
h.b(W + T, E - T, CL, CL + 0.2, N + T, S - T, "plaster")
h.doorways.append((-2.3, -1.1, FY, FY + 2.2, 4.55, 4.9))        # the entry's own

# ---- the entry's gable: short to the west, long to the east --------------------------------------------------------------------------------
PW, PE, PS = -2.85, 0.35, 4.85
PX, PY = -1.95, FY + 4.6
LE = FY + 1.75                                                  # where the long side comes down to
sw_, se_ = (PY - FY - 2.75) / (PX - PW), (PY - LE) / (PE + 0.55 - PX)
top = lambda x: PY - (sw_ * (PX - x) if x < PX else se_ * (x - PX))
D0, D1, DH = -2.3, -1.1, FY + 2.2                               # its door
h.b(PW, PE, -0.8, FY, S, PS, "stone")
h.floor(PW + 0.25, PE - 0.25, S - T, PS - 0.25, FY, "lino")
z = PS - 0.125
for o in ([(PW, FY), (D0, FY), (D0, top(D0) - 0.14), (PW, top(PW) - 0.14)], [(D1, FY), (PE, FY), (PE, top(PE) - 0.14), (D1, top(D1) - 0.14)],
          [(D0, DH), (D1, DH), (D1, top(D1) - 0.14), (PX, PY - 0.14), (D0, top(D0) - 0.14)]):
    h.gable_end("x", z, 1, o, "stone", "plaster", thick=0.25)
h.wall("z", PW + 0.125, -1, S, PS - 0.25, FY, top(PW) - 0.12, skin="stone", thick=0.25)
h.wall("z", PE - 0.125, 1, S, PS - 0.25, FY, top(PE) - 0.12, skin="stone", thick=0.25)
YC = CL + 0.42                                                  # behind the front wall only what is over the ceiling
h.roof("z", 1.4, S - 0.02, [(PX - (PY - YC) / sw_, YC), (PX, PY), (PX + (PY - YC) / se_, YC)], "roof", thick=0.18)
h.roof("z", S - 0.02, PS + 0.3, [(PW - 0.3, top(PW - 0.3)), (PX, PY), (PE + 0.55, LE)], "roof", thick=0.18, edge="timber")
h.sheet("x", PS, PS + 0.08, [(D0 - 0.25, FY), (D0, FY), (D0, DH), (D0 + 0.12, DH + 0.2), (-1.7, DH + 0.3), (D1 - 0.12, DH + 0.2), (D1, DH), (D1, FY), (D1 + 0.25, FY), (D1 + 0.25, DH + 0.08),
                             (D1 + 0.05, DH + 0.4), (-1.7, DH + 0.55), (D0 - 0.05, DH + 0.4), (D0 - 0.25, DH + 0.08)], "stone_dark")
h.sheet("x", PS, PS + 0.03, [(D0, DH), (D1, DH), (D1 - 0.12, DH + 0.2), (-1.7, DH + 0.3), (D0 + 0.12, DH + 0.2)], "timber")
h.window_on("x", PS, 1, -1.8, 0.46, FY + 3.05, FY + 3.7, "trim", hung=False)
h.b(D1 - 0.06, D1, FY + 0.03, DH, PS - 1.38, PS - 0.26, "door", solid=False, faces={k: h.pic(1.1, 2.15, lambda r: leaf(r, h.colours["door"], "plank"), "plank", density=50) for k in ("left", "right")})
h.b(-2.6, -0.7, -0.4, FY * 0.55, PS, PS + 1.3, "stone_dark")
h.steps("z", PS + 1.75, PS + 1.3, 0, FY * 0.55, -1.65, 1.9, "stone_dark")
h.steps("z", PS + 0.45, PS, FY * 0.55, FY, -1.7, 1.5, "stone_dark")
h.round(-0.35, PS + 0.55, [(0.0, 0.0), (0.05, 0.38), (0.6, 0.5), (1.1, 0.3), (1.25, 0.0)], 6, "plant", solid=0.3)

# ---- the chimney: three stages, the shoulders off the middle ----------------------------------------------------------------------------------------
C0, C1, CS = 1.5, 3.1, S + 0.62
h.b(C0, C1, -0.6, FY + 2.6, S - T, CS, "stone", far=True)
h.seen.prism(((C0 + C1) / 2, -(S + CS) / 2, FY + 2.6, C1 - C0, CS - S), ((C0 + C1) / 2 + 0.12, -(S + CS - 0.1) / 2, FY + 3.2, 0.94, CS - S - 0.1), h.mat("stone"))
h.b(C0 + 0.45, C1 - 0.21, FY + 3.2, RY + 0.75, S - 0.65, CS - 0.1, "stone", far=True)
h.b(C0 + 0.37, C1 - 0.13, RY + 0.75, RY + 0.88, S - 0.73, CS - 0.02, "stone_dark")
h.round(C0 + 0.75, S - 0.1, [(RY + 0.85, 0.14), (RY + 1.3, 0.11)], 6, "door")

# ---- the garage ----------------------------------------------------------------------------------------------------------------------------------------------
gk = dict(skin="stone", inside="stucco", thick=0.25)
h.wall("x", GS - 0.125, 1, E, GE, 0.0, GV, [door(6.0, 2.7, 0.06, 2.36, casing="timber")], **gk)
h.wall("x", GN + 0.125, -1, E, GE, 0.0, GV, [win(6.1, 1.0, 1.2, 2.0, lights=2, hung=False)], **gk)
h.wall("z", GE - 0.125, 1, GN + 0.25, GS - 0.25, 0.0, GV, [win(-0.9, 0.8, 1.2, 2.0, hung=False)], **gk)
QX, QY = 5.75, GV + 1.5
kr = (QY - GV) / (GE - QX)
h.roof("z", GN - 0.3, GS + 0.35, [(E, GV + 0.08), (QX, QY + 0.08), (GE + 0.35, GV - 0.35 * kr + 0.08)], "roof", edge="timber")
for z, o in ((GS - 0.125, 1), (GN + 0.125, -1)):
    h.gable_end("x", z, o, [(E, GV), (GE, GV), (QX, QY - 0.09)], "stucco", thick=0.25)
    h.line("x", E, GE, GV - 0.08, GV + 0.08, z + o * 0.125, o, "timber", 0.03)
h.b(4.62, 7.38, 2.4, 2.46, -0.6, GS - 0.35, "door", solid=False)           # the door, up under the roof
h.sheet("x", GS, GS + 0.8, [(4.6, -0.3), (7.4, -0.3), (7.4, 0.04), (4.6, 0.04)], "concrete", solid=True)
h.steps("x", E + 0.75, E, 0.06, FY, -1.4, 1.2, "concrete")
h.b(6.75, 7.4, 0.06, 0.95, -2.9, -1.6, "timber")                # a bench
h.b(5.0, 6.4, 0.06, 0.75, -2.9, -2.35, "stone")                 # a last block, never finished
h.b(5.0, 5.7, 0.75, 0.95, -2.9, -2.5, "stone")

# ---- the sun room -------------------------------------------------------------------------------------------------------------------------------------------------
sr = dict(skin="stucco", thick=0.16)
R = (FY + 0.75, FY + 2.15)
h.wall("x", SS - 0.08, 1, SW, W, FY, SV, [win(-6.35, 2.1, *R, lights=4, hung=False)], **sr)
h.wall("x", SN + 0.08, -1, SW, W, FY, SV, [win(-6.7, 1.3, *R, lights=2, hung=False)], **sr)
h.wall("z", SW + 0.08, -1, SN + 0.16, SS - 0.16, FY, SV, [win(0.75, 1.5, *R, lights=3, hung=False), win(-1.15, 1.6, *R, lights=3, hung=False)], **sr)
h.b(SW - 0.26, W, SV, SV + 0.24, SN - 0.27, SS + 0.27, "trim", faces={"top": "roof"}, far=True)
h.b(-6.9, -5.6, SV + 0.24, SV + 0.26, -0.9, 0.7, "cloth", solid=False)      # a tarpaulin and its stones, on the leak
for x, z in ((-6.8, -0.8), (-5.75, 0.6)):
    h.b(x - 0.14, x + 0.14, SV + 0.25, SV + 0.4, z - 0.1, z + 0.1, "stone", solid=False)

# ---- rooms, the step behind ------------------------------------------------------------------------------------------------------------------------------------------------
h.inner("x", -0.2, W + T, E - T, [(-2.1, 1.05), (-0.5, 1.0), (2.1, 1.3, 2.2)], top=CL)
h.inner("z", -2.75, -0.14, S - T, [(1.0, 1.3, 2.2)], top=CL)
h.inner("z", -1.4, N + T, -0.26, top=CL)
h.inner("z", 0.45, N + T, -0.26, top=CL)
h.b(C0 + 0.05, C1 - 0.05, FY, CL, S - T - 0.35, S - T, "stone")            # the fire, on the road side
h.hearth_on("x", 1.7, 2.9, FY + 0.02, FY + 1.1, S - T - 0.35, -1)
h.b(1.45, 3.15, FY + 1.2, FY + 1.32, S - T - 0.55, S - T - 0.3, "timber", solid=False)
h.sofa(2.3, 0.4, "S", 1.9)
h.rug(1.3, 3.3, 0.9, 2.4)
h.sofa(3.4, 1.75, "W", 0.9)
h.shelves(-3.55, 0.03, "S", 1.5, 2.0)
h.b(-4.6, -3.0, FY, FY + 0.76, 2.35, 3.0, "wood")
h.chair(-3.75, 1.95, "S")
h.bed(-3.65, -2.15, "E", 1.45)
h.b(-1.9, -1.5, FY, FY + 1.1, -3.2, -2.2, "wood")
h.bath(-0.5, N + T + 0.4, "S", 1.6)
h.toilet(-1.05, -1.7, "E")
h.basin(0.15, -1.55, "W")
h.counter(1.55, N + T + 0.31, "S", 2.05, sink=0.15, stove=-0.68)
h.fridge(0.87, -1.55, "E")
h.table(2.55, -1.35, 0.9, 0.75, "N")
h.sofa(-7.0, -1.1, "E", 1.4)
for x, z, k in ((-5.45, -1.9, 1.5), (-5.4, 1.5, 1.8)):
    h.round(x, z, [(FY, 0.15), (FY + 0.3, 0.18), (FY + 0.32, 0.1), (FY + 0.9, 0.32), (FY + k, 0.0)], 6, ["door", "door", "plant", "plant"], solid=0.15)
h.b(2.55, 4.05, -0.5, FY, N - 1.0, N, "stone_dark")
h.steps("z", N - 1.45, N - 1.0, 0, FY, 3.3, 1.4, "stone_dark")

h.eyes = [(4.5, 1.7, 14.0, 0.5, 2.8, 3.6), (-9, 1.7, -12, 0, 2.4, -2), (-2.2, FY + 1.6, 0.3, 2.5, FY + 0.8, 3.0), (4.0, FY + 1.6, -0.5, 0.8, FY + 0.8, -3.4), (-5.2, FY + 1.6, 1.4, -7.4, FY + 0.8, -1.5), (5.0, 1.7, 1.8, 6.6, 0.8, -2.8)]
h.done(
    "Oxgate country quarry house: a quarryman's stone cottage of 1931 for Quarry Turn, Ridge Lane and Bend Lane. 9.2 x 7.0 m under a steep roof, an entry gable "
    "that comes down long on one side, a very big chimney on the road front, a stone garage 3.6 x 5.4 m on the east (opening 2.7 x 2.3 m), a sun room 2.7 x 4.2 m on "
    "the west. Walls plain, windows flat panels. Floor top 0.45, the garage's 0.06. Walk-in: entry, sitting room, study, sun room, bedroom, bathroom, kitchen, garage; "
    "upstairs closed. Road to +z; zero on the ground in the middle of the house.",
    start=(-1.7, 7.4), cuts=(FY + 1.8,),
    rooms={"entry": (-1.7, FY, 4.0), "sitting room": (0.3, FY, 1.2), "study": (-3.7, FY, 1.0), "sun room": (-6.0, FY, -0.2), "bedroom": (-2.2, FY, -1.0),
           "bathroom": (-0.4, FY, -1.3), "kitchen": (3.4, FY, -1.9), "garage": (5.6, 0.06, 0.4), "back": (3.3, 0, -5.8), "drive": (6.0, 0, 3.6)},
)
