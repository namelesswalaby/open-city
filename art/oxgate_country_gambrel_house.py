"""A cannery foreman's house on Cannery Lane, 1912: a gambrel roof with its end to the road, and a porch down one side. Original design.

Run with:  python3 art/build.py oxgate_country_gambrel_house
Writes mods/base/models/oxgate_country_gambrel_house.glb, its _far model, and their records to art/data/.

The roof is a barn's because the carpenter was a barn man. The front has no door in it: you go up the porch on the west
and in from the side, which strangers never guess, so there is a bell on the post. The dormer was put in on one side for
a second child, and the box bay for a piano that has gone.

Walk-in: porch, front room, kitchen, back room, bedroom, bathroom. The stair is shut in and the upstairs closed. Walls,
trim, roof and the windows upstairs are painted into one image. Measured the game's way (x east, y up, z south); the road
is to +z. Zero on the ground in the middle of the house without its porch.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
from oc_painter_homes import PaintedHome, door, win

h = PaintedHome("oxgate_country_gambrel_house", {
    "siding": "#c3c9ba", "gable": "#5f7566", "roof": "#6d4f45", "trim": "#efeadb", "door": "#a83f36", "plaster": "#dcd3bd", "wood": "#6e4d33",
    "floor": "#96683f", "lino": "#a9b3a4", "rug": "#8a4a3c", "blanket": "#a8804a", "stone": "#8f8a7f", "brick": "#8a4d3c", "sofa": "#5a6b7c", "deck": "#7d8583",
}, {"siding": ("siding", 0.17), "gable": "scales", "plaster": ("room", "paper"), "stone": "stone"}, seed=1912, size=1024, far_tint=False)
FY = h.floor_y = 0.6
CL = FY + 2.7
EV = CL + 0.1
T = 0.2
W, E, N, S = -4.0, 4.0, -5.2, 4.8
ST = EV + 0.28                                                  # the side walls go up to the underside of the roof
F = ("stone", FY - 0.12)

h.b(W + 0.01, E - 0.01, -0.7, FY, N + 0.01, S - 0.01, "stone")
h.floor(W + T, E - T, 0.6, S - T, FY, way="z")
h.floor(W + T, -0.6, N + T, -1.5, FY, way="z")
h.floor(W + T, -0.6, -1.5, 0.6, FY, "lino")
h.floor(-0.6, E - T, N + T, 0.6, FY, "lino")

# ---- the walls ----------------------------------------------------------------------------------------------------------------------
G = (FY + 0.75, FY + 2.25)
wk = dict(skin="siding", thick=T, foot=F, ends=0.13)
h.wall("x", S - T / 2, 1, W, E, 0.0, EV, [win(-2.35, 0.95, *G), door(1.75, 1.9, FY + 0.5, FY + 2.3)], shade=0, **wk)
h.wall("x", N + T / 2, -1, W, E, 0.0, EV, [win(-2.5, 1.0, *G), door(2.0, 1.1, FY, FY + 2.15)], shade=0, **wk)
h.wall("z", W + T / 2, -1, N + T, S - T, 0.0, ST, [win(-3.5, 0.95, *G), win(-0.45, 0.6, FY + 1.35, FY + 2.2, hung=False), door(2.1, 1.1, leaf=1), win(3.6, 0.9, *G)], **wk)
h.wall("z", E - T / 2, 1, N + T, S - T, 0.0, ST, [win(-3.75, 1.4, FY + 1.1, FY + 2.2, lights=2, hung=False), win(1.6, 0.95, *G), win(3.2, 0.95, *G)], **wk)
h.b(W + T, E - T, CL, CL + 0.12, N + T, S - T, "plaster")
h.roof("z", N - 0.35, S + 0.45, [(-4.4, EV - 0.1), (-2.75, EV + 2.15), (0, EV + 3.2), (2.75, EV + 2.15), (4.4, EV - 0.1)])
end = [(W, EV), (E, EV), (E, ST), (2.68, EV + 2.05), (0, EV + 3.08), (-2.68, EV + 2.05), (W, ST)]
U = (EV + 0.55, EV + 1.8)
h.gable_end("x", S - T / 2, 1, end, "gable", thick=T, marks=[(W, E, EV - 0.08, EV + 0.14, "trim")],
            windows=[win(-1.35, 0.85, *U), win(1.1, 1.7, *U, lights=2), win(0.15, 0.5, EV + 2.25, EV + 2.75, hung=False)])
h.gable_end("x", N + T / 2, -1, end, "gable", thick=T, marks=[(W, E, EV - 0.08, EV + 0.14, "trim")], windows=[win(-1.0, 0.9, *U), win(1.9, 0.6, EV + 0.95, EV + 1.8, hung=False)])

# ---- the dormer, the chimney ----------------------------------------------------------------------------------------------------------
D0, D1, DX = -3.3, 0.7, 3.5
h.wall("z", DX - 0.06, 1, D0, D1, EV + 1.05, EV + 2.4, [win(-2.2, 0.85, EV + 1.4, EV + 2.25, hole=False), win(-0.3, 0.85, EV + 1.4, EV + 2.25, hole=False)], skin="gable", thick=0.12, grime=0, shade=0.2, ends=0.1)
for z, o in ((D0 + 0.05, -1), (D1 - 0.05, 1)):
    h.gable_end("x", z, o, [(DX, EV + 1.05), (DX, EV + 2.4), (1.2, EV + 2.75), (2.6, EV + 2.15)], "gable", thick=0.1, solid=False)
h.roof("z", D0 - 0.25, D1 + 0.25, [(0.7, EV + 2.93), (DX + 0.35, EV + 2.45)], thick=0.12)
h.chimney(-1.5, -2.9, 0.75, 0.6, EV + 2.3, EV + 4.1, "brick")

# ---- the box bay on the front -----------------------------------------------------------------------------------------------------------
B0, B1, BZ = 0.7, 2.8, S + 0.65
bk = dict(skin="siding", thick=0.14, grime=0, shade=0.2, ends=0.1)
h.wall("x", BZ - 0.07, 1, B0, B1, FY + 0.35, FY + 2.45, [win(1.75, 1.6, FY + 0.8, FY + 2.2, lights=3, hung=False)], **bk)
bk["thick"] = 0.1                                               # flush with the opening it stands over
h.wall("z", B0 + 0.05, -1, S, BZ - 0.14, FY + 0.35, FY + 2.45, **bk)
h.wall("z", B1 - 0.05, 1, S, BZ - 0.14, FY + 0.35, FY + 2.45, **bk)
h.b(B0 + 0.02, B1 - 0.02, FY + 0.33, FY + 0.5, S - T, BZ - 0.02, "trim")
h.roof("x", B0 - 0.15, B1 + 0.15, [(S - 0.02, FY + 2.78), (BZ + 0.2, FY + 2.48)], thick=0.12)
for x in (0.95, 2.55):                                          # the brackets it stands on
    h.sheet("z", x - 0.05, x + 0.05, [(S, FY - 0.15), (S, FY + 0.34), (S + 0.55, FY + 0.34)], "trim")

# ---- the porch down the west side ----------------------------------------------------------------------------------------------------------
P0, PN, PS = -6.3, 0.75, 5.1
h.b(P0, W, FY - 0.16, FY, PN, PS, "trim", far=True)
h.floor(P0, W, PN, PS, FY, "deck", far=True)
h.sheet("z", P0 + 0.05, P0 + 0.08, [(PN, 0), (PS, 0), (PS, FY - 0.16), (PN, FY - 0.16)], "dark")          # the dark under it
h.sheet("x", PN + 0.05, PN + 0.08, [(P0, 0), (W, 0), (W, FY - 0.16), (P0, FY - 0.16)], "dark")
h.b(P0, W, -0.4, FY - 0.17, PN, PS, "dark", seen=False)
h.roof("z", PN - 0.2, PS + 0.3, [(P0 - 0.35, FY + 2.32), (W, FY + 2.62)], thick=0.12)
for z in (PN + 0.1, 2.95, PS - 0.1):
    h.post(P0 + 0.1, z, FY, FY + 2.24, 0.13, "trim")
h.post(W - 0.1, PS - 0.1, FY, FY + 2.5, 0.13, "trim")
h.rail((P0 + 0.1, PN + 0.1), (P0 + 0.1, PS - 0.1), FY, "trim")
h.rail((P0 + 0.1, PN + 0.1), (W, PN + 0.1), FY, "trim")
h.steps("z", PS + 1.2, PS, 0, FY, -4.95, 1.5, "deck")
h.b(-4.13, -4.07, FY + 1.5, FY + 1.66, PS - 0.25, PS - 0.17, "door", solid=False)      # the bell
h.b(-5.95, -5.45, FY, FY + 0.42, 1.2, 2.7, "wood")              # a bench to take boots off on
h.b(-6.1, -5.95, FY, FY + 0.9, 1.2, 2.7, "wood")

# ---- the back room, a step out from the kitchen -----------------------------------------------------------------------------------------------
K0, KN = 0.3, -7.4
kk = dict(skin="siding", thick=0.16, foot=F, ends=0.1, shade=0.4)
KW = FY + 2.3
h.b(K0 + 0.01, E - 0.21, -0.7, FY, KN + 0.01, N, "stone")
h.floor(K0 + 0.16, E - 0.36, KN + 0.16, N + T, FY, "lino")
h.wall("x", KN + 0.08, -1, K0, E - 0.2, 0.0, KW, [win(2.5, 1.0, FY + 1.1, FY + 2.1, lights=2, hung=False)], **kk)
KT = lambda z: KW + 0.15 + (z - KN) * 0.24
for x, o, op in ((K0 + 0.08, -1, [door(-6.4, 1.05, leaf=1)]), (E - 0.28, 1, [])):
    h.wall("z", x, o, KN + 0.16, N, 0.0, KW, op, **kk)
    h.gable_end("z", x, o, [(KN, KW), (N, KW), (N, KT(N) - 0.13), (KN, KT(KN) - 0.13)], "siding", thick=0.16)
h.roof("x", K0 - 0.25, E + 0.05, [(KN - 0.35, KT(KN - 0.35)), (N, KT(N))], thick=0.13)
h.b(K0 + 0.16, E - 0.36, KW + 0.02, KW + 0.08, KN + 0.16, N, "plaster", solid=False)
h.steps("x", K0 - 1.35, K0, 0, FY, -6.4, 1.3, "trim")

# ---- rooms ---------------------------------------------------------------------------------------------------------------------------------------
h.inner("x", 0.6, W + T, 2.75, [(0.9, 1.5, 2.25)], top=CL)
h.inner("z", -0.6, N + T, 0.54, [(-2.35, 1.0), (-0.35, 1.0)], top=CL)
h.inner("x", -1.5, W + T, -0.66, top=CL)
h.b(2.75, E - T, FY, CL, -2.3, 0.66, "plaster")                 # the stair, shut in
h.line("x", 2.85, 3.7, FY + 0.02, FY + 2.05, 0.66, 1, "door")
h.sofa(-1.6, 1.15, "S", 1.9)
h.sofa(3.2, 3.4, "W", 0.9)
h.b(-3.75, -3.2, FY, FY + 1.25, 3.55, 4.55, "wood")
h.b(-1.9, -1.0, FY, FY + 0.42, 2.6, 3.1, "wood")
h.b(0.95, 2.55, FY + 0.5, FY + 0.58, S - T, S + 0.4, "sofa", solid=False)             # a cushion where the piano was
h.bed(-2.6, N + T + 1.05, "S", 1.5)
h.b(-3.75, -3.2, FY, FY + 1.7, -2.6, -1.65, "wood")
h.bath(-3.0, 0.12, "N", 1.6)
h.toilet(-3.3, -1.15, "S")
h.basin(-1.55, -1.25, "S")
h.counter(E - T - 0.32, -3.75, "W", 2.3, sink=0.0, stove=-0.8, upper=((0.85, 0.6),))
h.fridge(0.0, N + T + 0.38, "S")
h.table(1.0, -2.3, 1.3, 0.85, "NSW")
h.shelves(2.6, KN + 0.36, "S", 1.6, 1.0)
h.b(3.0, 3.6, FY, FY + 0.95, -6.4, -5.75, "white")

h.rug(-2.2, 0.2, 1.6, 3.6)
h.eyes = [(-9.0, 1.7, 14.0, -0.5, 3.0, 2.0), (10.0, 1.7, -13.0, 0.5, 2.8, -2.0), (3.4, 2.2, 1.2, -2.6, 1.3, 4.2), (3.2, 2.2, 0.0, 0.4, 1.3, -4.6), (-1.0, 2.2, -1.8, -3.0, 1.1, -4.6), (-0.9, 2.2, 0.3, -3.2, 1.1, -1.0), (1.2, 2.1, 3.9, 2.9, 1.8, 5.4)]

h.done(
    "Oxgate country gambrel house: a cannery foreman's house of 1912 for Cannery Lane and Island Lane. 8.0 x 10.0 m under a gambrel roof with its end to the road, a "
    "dormer on the east side only, a box bay, a porch 2.3 m deep down the west side with the front door in it, a back room 3.5 x 2.2 m. Floor top 0.6. Walk-in: porch, "
    "front room, kitchen, back room, bedroom, bathroom; the stair is shut in. The outside is painted in one image. Road to +z; zero on the ground in the middle of the house.",
    start=(-4.95, 7.6), cuts=(FY + 1.8,),
    rooms={"porch": (-5.0, FY, 3.6), "front room": (0.0, FY, 3.2), "kitchen": (0.6, FY, -0.7), "back room": (1.6, FY, -6.2), "bedroom": (-1.5, FY, -2.2), "bathroom": (-2.2, FY, -0.7),
           "back lawn": (-2.0, 0, -6.6)},
)
