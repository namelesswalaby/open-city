"""A weekend A-frame on Long Reach Lane, put up from a mail-order plan in 1966 and lived in ever since. Original design.

Run with:  python3 art/build.py oxgate_river_aframe
Writes mods/base/models/oxgate_river_aframe.glb and its record to art/data/.

The builder set the ridge a hand to the west of the middle and never owned up to it, so one slope is steeper. The river
end is glass to the peak, with a deck and a hot tub before it. When children came a flat-roofed box was pushed through the
steep side for a bedroom and a bathroom; when they grew, a dormer was cut in the other for the loft.

Walk-in: the sitting room open to the roof, the kitchen under the loft, a real stair up to the loft, and the box: a
bedroom with the bathroom beyond it. Measured the game's way (x east, y up, z south); the road is to +z, the river to -z.
Zero on the ground under the ridge's middle.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
from oc_home import Home, door, win

h = Home("oxgate_river_aframe", {
    "siding": "#8f5535", "siding_line": "#6f4028", "roof": "#6b5d50", "shake": "#54483d", "door": "#d9722e", "trim": "#3f342c",
    "sash": "#5a4636", "annex": "#4f7d80", "annex_line": "#3f666a", "plaster": "#d9b98a", "plaster_b": "#ddd8c8", "soffit": "#b98a58",
    "floor": "#9a6c42", "sofa": "#b5762c", "blanket": "#5a7a4a", "rug": "#c9b48c", "deck": "#8b7a66", "water": "#5f9aa6", "gravel": "#8c877c",
})
FY = h.floor_y = 0.7
LY = FY + 2.6                                                   # the loft's floor
PX, PY, WF, EF, FOOT = -0.3, 8.35, -4.4, 5.0, 0.42              # the peak, and where the two slopes come down
RT = 0.36                                                       # a slope's thickness, measured upright
N, S = -5.0, 4.2
KW, KE = (PY - FOOT) / (PX - WF), (PY - FOOT) / (EF - PX)
wx = lambda y, d=0.0: WF + (y + d - FOOT) / KW                  # x of the slopes' tops at height y; d = RT for their undersides
ex = lambda y, d=0.0: EF - (y + d - FOOT) / KE

# ---- the ground floor, the loft ---------------------------------------------------------------------------------------------
h.b(WF + 0.2, EF - 0.26, -0.7, FY, N, S, "concrete")
h.floor(WF + 0.3, EF - 0.3, N + 0.1, S - 0.2, FY, "floor", boards="z")
h.floor(0.4, 3.9, 0.5, S - 0.2, FY + 0.004, "lino")
L0 = 0.25                                                       # the loft's edge
h.b(wx(LY, RT) - 0.05, ex(LY, RT) + 0.05, LY - 0.14, LY, L0, S - 0.12, "floor")
for i in range(5):
    x = -2.6 + i * 1.32
    h.b(x - 0.05, x + 0.05, LY - 0.36, LY - 0.14, L0, S - 0.15, "timber", solid=False)
h.b(wx(LY - 0.3, RT), ex(LY - 0.3, RT), LY - 0.4, LY + 0.02, L0 - 0.08, L0 + 0.02, "timber", solid=False)

# ---- the two slopes; the steep one is open where the box comes through ----------------------------------------------------------
Z0, Z1, BT = 0.85, 2.15, FY + 2.45                              # the way through to the box, and its ceiling
full = [(WF, FOOT), (PX, PY), (EF, FOOT)]
part = [(wx(BT), BT), (PX, PY), (EF, FOOT)]
for a, c, tops in ((N - 0.95, Z0, full), (Z0, Z1, part), (Z1, S + 0.7, full)):
    h.roof("z", a, c, tops, "roof", thick=RT, ends=("trim" if a < N else "soffit", "trim" if c > S else "soffit"))
for i in range(1, 13):                                          # courses of shakes
    y = FOOT + i * (PY - FOOT) / 13
    x = wx(y)
    for a, c in ((N - 0.95, -1.7), (3.7, S + 0.7)) if y < BT + 0.1 else ((N - 0.95, S + 0.7),):
        h.stick((x - 0.01, y, a), (x - 0.01, y, c), 0.05, 0.07, "shake")
    x = ex(y)
    h.stick((x + 0.01, y, N - 0.95), (x + 0.01, y, S + 0.7), 0.05, 0.07, "shake")
h.stick((PX, PY + 0.02, N - 1.0), (PX, PY + 0.02, S + 0.75), 0.34, 0.12, "shake")
for i in range(5):                                              # rafters seen inside
    z = -4.2 + i * 1.12
    for f, x0 in ((wx, 1), (ex, -1)):
        h.stick((f(FY, RT + 0.05), FY, z), (f(PY - RT - 0.5, RT + 0.05), PY - RT - 0.5, z), 0.09, 0.16, "timber")
    h.stick((wx(5.6, RT), 5.6, z), (ex(5.6, RT), 5.6, z), 0.08, 0.18, "timber")

# ---- the road end -------------------------------------------------------------------------------------------------------------------
Zs = S - 0.1
R0, R1, RY = -2.7, 2.9, FY + 2.42
h.wall("x", Zs, 1, R0, R1, FY - 0.05, RY, [door(-1.35, 1.1, leaf=-1), win(1.45, 1.5, FY + 1.05, FY + 2.05, lights=2, hung=False)], "siding", "plaster", battens=0.3)
u = RT + 0.02
h.gable_end("x", Zs, 1, [(wx(FY - 0.05, u), FY - 0.05), (R0, FY - 0.05), (R0, RY), (wx(RY, u), RY)], "siding", "plaster", battens=0.3)
h.gable_end("x", Zs, 1, [(R1, FY - 0.05), (ex(FY - 0.05, u), FY - 0.05), (ex(RY, u), RY), (R1, RY)], "siding", "plaster", battens=0.3)
h.gable_end("x", Zs, 1, [(wx(RY, u), RY), (ex(RY, u), RY), (PX, PY - u)], "siding", "plaster", battens=0.3, skip=[(-1.45, 0.65, LY + 0.5, LY + 2.05)])
h.b(-1.4, 0.6, LY + 0.55, LY + 1.95, S, S + 0.03, "glass", solid=False)
h.b(-1.4, 0.6, LY + 0.55, LY + 1.95, S - 0.23, S - 0.2, "glass", solid=False)
for a, c, d, e in ((-1.5, 0.7, LY + 0.45, LY + 0.55), (-1.5, 0.7, LY + 1.95, LY + 2.05), (-1.5, -1.4, LY + 0.45, LY + 2.05), (0.6, 0.7, LY + 0.45, LY + 2.05), (-0.75, -0.67, LY + 0.55, LY + 1.95)):
    h.b(a, c, d, e, S, S + 0.07, "trim", solid=False)
    h.b(a, c, d, e, S - 0.26, S - 0.2, "timber", solid=False)

# ---- the river end: glass ------------------------------------------------------------------------------------------------------------
Zn = N + 0.06
GY = FY + 2.3
u = RT + 0.03
h.sheet("x", Zn - 0.03, Zn + 0.03, [(wx(GY + 0.16, u), GY + 0.16), (ex(GY + 0.16, u), GY + 0.16), (PX, PY - u)], "glass", solid=True)
h.sheet("x", Zn - 0.03, Zn + 0.03, [(wx(FY, u), FY), (0.1, FY), (0.1, GY), (wx(GY, u), GY)], "glass", solid=True)
h.sheet("x", Zn - 0.03, Zn + 0.03, [(1.8, FY), (ex(FY, u), FY), (ex(GY, u), GY), (1.8, GY)], "glass", solid=True)
h.b(wx(GY, RT), ex(GY, RT), GY, GY + 0.18, Zn - 0.09, Zn + 0.09, "timber")
h.b(wx(FY, RT), 0.1, FY, FY + 0.12, Zn - 0.07, Zn + 0.07, "timber", solid=False)
h.b(1.8, ex(FY, RT), FY, FY + 0.12, Zn - 0.07, Zn + 0.07, "timber", solid=False)
for x in (-2.35, -1.1, 0.06, 1.84, 2.9):
    top = min((x - WF) * KW, (EF - x) * KE) + FOOT - RT
    h.b(x - 0.05, x + 0.05, FY, top - 0.05, Zn - 0.08, Zn + 0.08, "timber", solid=False)
h.b(wx(5.55, RT), ex(5.55, RT), 5.5, 5.62, Zn - 0.08, Zn + 0.08, "timber", solid=False)
h.b(1.84, 3.45, FY + 0.05, GY, Zn - 0.13, Zn - 0.09, "glass", solid=False)      # the slider, pushed back
h.b(1.84, 1.92, FY + 0.05, GY, Zn - 0.14, Zn - 0.08, "steel", solid=False)
h.b(wx(FY, RT) - 0.3, ex(FY, RT) + 0.3, FOOT - 0.3, FY, N - 0.02, N + 0.05, "trim", solid=False)

# ---- the box pushed through the steep side ----------------------------------------------------------------------------------------------
BW, BE, BN, BS = -8.7, -4.3, -1.55, 3.55
h.b(BW, BE, -0.6, FY, BN, BS, "concrete")
h.b(BE - 0.05, WF + 0.4, -0.6, FY - 0.002, Z0 - 0.1, Z1 + 0.1, "concrete")      # and under the way through
h.floor(BW + 0.15, BE, 0.5, BS - 0.15, FY, "floor", boards="x")
h.floor(BW + 0.15, BE, BN + 0.15, 0.5, FY, "lino")
h.floor(BE, WF + 1.4, Z0, Z1, FY + 0.002, "floor", boards="x")
bk = dict(skin="annex", inside="plaster_b", thick=0.16, line="annex_line", battens=0.61, casing="plaster_b")
h.wall("x", BS - 0.08, 1, BW, BE + 0.4, FY - 0.1, BT, [win(-7.0, 1.6, FY + 0.95, FY + 2.0, lights=2, hung=False)], **bk)
h.wall("x", BN + 0.08, -1, BW, BE + 0.4, FY - 0.1, BT, [win(-5.6, 0.6, FY + 1.35, FY + 2.0, hung=False)], **bk)
h.wall("z", BW + 0.08, -1, BN + 0.16, BS - 0.16, FY - 0.1, BT, [win(2.0, 0.9, FY + 0.5, FY + 2.0, hung=False), win(-0.6, 0.7, FY + 1.2, FY + 2.0, hung=False)], **bk)
h.inner("z", BE, BN + 0.16, BS - 0.16, [((Z0 + Z1) / 2, 1.1)], top=BT, role="plaster_b")
h.inner("x", 0.5, BW + 0.16, BE - 0.06, [(-5.0, 1.02)], top=BT, role="plaster_b")
for z in (Z0 - 0.05, Z1 + 0.05):                                # the sides of the way through
    h.sheet("x", z - 0.05, z + 0.05, [(BE, FY), (wx(FY, RT) + 0.3, FY), (wx(BT, RT) + 0.12, BT), (BE, BT)], "plaster_b", solid=True)
h.sheet("x", BN - 0.4, BS + 0.45, [(BW - 0.5, BT), (wx(BT) + 0.12, BT), (wx(BT + 0.26) + 0.12, BT + 0.26), (BW - 0.5, BT + 0.2)], "roof", solid=True,
        edges={0: "plaster_b", 2: "gravel", 3: "trim"}, ends=("trim", "trim"))
h.round(-6.3, -0.7, [(BT + 0.1, 0.07), (BT + 0.75, 0.07), (BT + 0.76, 0.12), (BT + 0.86, 0.0)], 7, "steel")
h.b(-8.35, -7.55, FY + 0.45, FY + 0.95, BS, BS + 0.35, "steel", solid=True)     # the air conditioner, on two brackets

# ---- the dormer -------------------------------------------------------------------------------------------------------------------------------
D0, D1, DT = 1.35, 3.35, LY + 2.2
dx = ex(LY + 0.55)
h.sheet("x", D0, D1, [(dx, LY + 0.5), (dx, DT - 0.28), (ex(DT) - 0.1, DT)], "siding")
h.b(dx - 0.02, dx + 0.03, LY + 0.85, DT - 0.45, D0 + 0.2, D1 - 0.2, "glass", solid=False)
for z in (D0 + 0.16, (D0 + D1) / 2 + 0.2, D1 - 0.16):
    h.b(dx, dx + 0.07, LY + 0.77, DT - 0.37, z - 0.05, z + 0.05, "sash", solid=False)
for y in (LY + 0.81, DT - 0.41):
    h.b(dx, dx + 0.08, y - 0.05, y + 0.05, D0 + 0.1, D1 - 0.1, "sash", solid=False)
h.sheet("x", D0 - 0.25, D1 + 0.25, [(dx + 0.4, DT - 0.32), (dx + 0.4, DT - 0.2), (ex(DT + 0.12) - 0.3, DT + 0.2), (ex(DT) - 0.4, DT)], "roof", edges={0: "trim"}, ends=("trim", "trim"))

# ---- the stair to the loft, across the back of the sitting room -----------------------------------------------------------------------------------
SX0, SX1, SZ = 2.85, -0.95, -0.27
h.steps("x", SX0, SX1, FY, LY, SZ, 0.92, "timber", closed=False)
h.b(-1.95, SX1, LY - 0.14, LY, SZ - 0.46, L0 + 0.02, "floor")
h.rail((SX0 - 0.1, SZ - 0.44), (SX1, SZ - 0.44), FY + 0.05, "timber", y2=LY, gap=0.5, pick=0.05)
h.rail((SX1, SZ - 0.44), (-1.95, SZ - 0.44), LY, "timber", gap=0.25)
h.rail((-1.93, SZ - 0.4), (-1.93, L0 - 0.05), LY, "timber", gap=0.25)
h.rail((SX1 + 0.12, L0 + 0.02), (2.2, L0 + 0.02), LY, "timber", gap=0.25)

# ---- the deck, the tub --------------------------------------------------------------------------------------------------------------------------------
DN = -8.7
h.b(-3.9, 5.2, FY - 0.16, FY, DN, N, "deck")
h.b(-3.8, 5.1, -0.4, FY - 0.16, DN + 0.25, DN + 0.31, "dark")
h.b(-3.75, -3.69, -0.4, FY - 0.16, DN + 0.3, N, "dark")
h.b(5.0, 5.06, -0.4, FY - 0.16, DN + 0.3, N, "dark")
for x in (-3.8, -1.5, 0.8, 3.1, 5.1):
    h.post(x, DN + 0.1, -0.5, FY - 0.16, 0.16, "timber")
for i in range(1, 9):
    h.b(-3.9, 5.2, FY, FY + 0.004, DN + i * 0.41 - 0.01, DN + i * 0.41 + 0.01, "dark", solid=False)
h.steps("z", DN - 0.95, DN, 0, FY, -2.65, 2.1, "deck")
h.rail((-1.5, DN + 0.08), (5.12, DN + 0.08), FY, "timber", gap=0.3)
h.rail((5.12, DN + 0.08), (5.12, -6.1), FY, "timber", gap=0.3)
h.rail((-3.82, DN + 0.08), (-3.82, -5.95), FY, "timber", gap=0.3)
h.round(3.55, -7.2, [(FY - 0.1, 1.05), (FY + 0.72, 1.05), (FY + 0.78, 1.12), (FY + 0.82, 1.12)], 14, "siding", solid=None)
h.round(3.55, -7.2, [(FY + 0.8, 0.95), (FY + 0.835, 0.95)], 14, "water")
h.hit((3.55, FY + 0.4, -7.2), (1.7, 0.84, 2.1))
h.hit((3.55, FY + 0.4, -7.2), (2.1, 0.84, 1.4))
h.chair(-0.6, -7.3, "N", "door", solid=True)
h.chair(0.5, -7.05, "N", "door", solid=True)
h.b(-0.25, 0.15, FY, FY + 0.45, -7.45, -7.1, "timber")

# ---- the way in from the road, the woodpile ----------------------------------------------------------------------------------------------------------------
h.b(-2.3, 0.1, -0.5, FY, S, S + 1.5, "deck")
h.steps("z", S + 2.45, S + 1.5, 0, FY, -1.35, 1.5, "deck")
h.rail((0.04, S + 0.8), (0.04, S + 1.5), FY, "timber", gap=0.25)
h.b(-0.05, 0.0, FY, FY + 0.75, S + 0.05, S + 0.75, "timber")
for i in range(3):                                              # split logs, stacked by the door and half used
    for j in range((5, 3, 1)[i]):
        x = 0.7 + j * 0.36 + i * 0.14
        h.b(x, x + 0.32, i * 0.27, i * 0.27 + 0.25, S + 0.35, S + 0.95, "timber" if (i + j) % 3 else "wood", solid=i == 0)

# ---- in the rooms ---------------------------------------------------------------------------------------------------------------------------------------------
h.stove(1.7, -3.7, "W", PY + 0.2)
h.round(1.7, -3.7, [(PY + 0.15, 0.15), (PY + 0.3, 0.15), (PY + 0.42, 0.0)], 7, "dark")
h.sofa(-2.35, -3.0, "E", 2.0)
h.sofa(-0.9, -1.45, "N", 0.95, role="blanket")
h.b(-1.6, 0.7, FY + 0.022, FY + 0.03, -4.1, -2.2, "rug", solid=False)
h.b(-1.35, -0.75, FY, FY + 0.38, -3.5, -2.5, "wood")
h.shelves(3.0, -2.3, "W", 1.3, 1.1)
h.counter(1.55, S - 0.52, "N", 2.5, sink=-0.1, stove=0.85)
h.fridge(0.03, S - 0.56, "N", "sofa")
h.table(1.7, 1.55, 1.3, 0.8, "NSE", seat="sofa")
h.bed(-6.7, 1.95, "E", 1.45)
h.b(-5.1, -4.55, FY, FY + 1.85, 2.75, 3.35, "wood")
h.bath(-7.6, -1.0, "S", 1.6)
h.toilet(-8.2, 0.05, "E")
h.basin(-6.2, -1.15, "S")
h.bed(0.55, 2.95, "N", 1.4, blanket="rug", y=LY)
h.b(-1.75, -1.0, LY, LY + 0.6, 3.3, 3.9, "wood")
h.lamp(1.5, 2.0, LY - 0.14)
h.lamp(-1.3, 2.0, LY - 0.14)
h.lamp(-6.6, 2.0, BT)
h.lamp(-6.4, -0.6, BT)

h.done(
    "Oxgate river A-frame: a 1966 weekend house for Long Reach Lane's lots at the water. 9.4 x 9.2 m at the foot, 8.35 m to a ridge set off the "
    "middle, the river end glass to the peak; a flat-roofed box 4.4 x 5.1 m pushed through the west slope, a dormer in the east one, a deck with "
    "a hot tub to the river. Floor top 0.7. Walk-in: sitting room, kitchen, the stair and the loft, the box's bedroom and bathroom. Road to +z, "
    "river to -z; zero on the ground.",
    start=(-1.35, 7.6), cuts=(FY + 1.9, LY + 1.4),
    rooms={"sitting room": (0.3, FY, -3.0), "kitchen": (0.9, FY, 2.7), "loft": (-0.6, LY, 1.4), "bedroom": (-5.2, FY, 1.6), "bathroom": (-6.4, FY, -0.2),
           "deck": (0.9, FY, -6.2), "river lawn": (-2.6, 0, -10.4)},
)
