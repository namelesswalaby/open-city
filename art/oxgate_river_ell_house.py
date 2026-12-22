"""A farm ell on the lanes back from the river: Skiff Lane, Anchor Lane, Tiller Lane. Original design.

Run with:  python3 art/build.py oxgate_river_ell_house
Writes mods/base/models/oxgate_river_ell_house.glb and its record to art/data/.

The end to the road came first, a storey and a half with its gable to the lane; the lower wing went on beside it with
the stove. The porch in the corner between them was shut in one winter with whatever windows the dump had, so no two are
the same size or the same colour. The bathroom is in the lean-to behind, where the pump was.

Walk-in: the porch, the kitchen, the parlour, a bedroom, the back entry and the bathroom. The stair is shut in at the
kitchen's end and the upstairs is closed. Measured the game's way (x east, y up, z south); the road is to +z. Zero on the
ground near the corner of the ell.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
from oc_home import Home, door, win

h = Home("oxgate_river_ell_house", {
    "siding": "#dcdacf", "siding_line": "#b4b2a6", "roof": "#4c6655", "roof_patch": "#5f7a86", "door": "#3b5f88", "trim": "#f0ede2",
    "plaster": "#e3d9b8", "plaster_b": "#c6d2cc", "odd_a": "#8a4f3b", "odd_b": "#6f8a5a", "odd_c": "#c7a34a", "sofa": "#7f6b45",
    "blanket": "#9a4f5a", "rug": "#46605e", "cabinet": "#a9bda9", "deck": "#8f948d", "shutter": "#3b5f88",
})
FY = h.floor_y = 0.6
CL = FY + 2.55
T = 0.18
FW, FE, BK, FS = -5.2, -0.6, -3.0, 4.8                          # the end to the road
SE, SS = 5.4, 1.4                                               # the wing
EV, WV = CL + 1.15, CL + 0.7                                    # their eaves
FPX, FPY = -2.75, EV + 2.4                                      # their ridges, neither in the middle
SPZ, SPY = -1.05, WV + 1.75
PE, PS = 3.9, 3.75                                              # the porch
LW, LE, LN = -3.4, 2.0, -5.3                                    # the lean-to

# ---- under it, and floors --------------------------------------------------------------------------------------------------
for x0, x1, z0, z1, m in ((FW, FE, BK, FS, "stone"), (FE, SE, BK, SS, "stone_b"), (FE, PE, SS, PS, "concrete"), (LW, LE, LN, BK, "concrete")):
    h.b(x0, x1, -0.8, FY, z0, z1, m)
for i, (x, w, y, t) in enumerate(((-4.7, 0.6, 0.3, 0.2), (-3.9, 0.45, 0.12, 0.22), (-3.1, 0.7, 0.34, 0.16), (-2.0, 0.5, 0.1, 0.25), (-1.2, 0.6, 0.3, 0.2))):
    h.b(x - w / 2, x + w / 2, y, y + t, FS, FS + 0.025, "stone_b", solid=False)
for i, z in enumerate((-2.4, -1.1, 0.2, 1.7, 3.0, 4.1)):
    h.b(FW - 0.025, FW, 0.1 + (i % 3) * 0.1, 0.32 + (i % 3) * 0.1, z - 0.3, z + 0.25, "stone_b", solid=False)
h.floor(FW + T, FE, -0.4, FS - T, FY, "floor", boards="z")
h.floor(FW + T, FE, BK + T, -0.4, FY, "floor", boards="x")
h.floor(FE, SE - T, BK + T, SS - T, FY, "lino")
h.floor(FE, PE - T, SS, PS - T, FY, "deck", boards="z", line="siding_line")
h.floor(LW + T, LE - T, LN + T, BK + T, FY, "lino")

# ---- the end to the road ---------------------------------------------------------------------------------------------------------
G = (FY + 0.7, FY + 2.2)
kw = dict(thick=T, laps=0.19)
h.wall("x", FS - T / 2, 1, FW, FE, FY, EV, [win(-3.55, 0.85, *G), win(-2.45, 0.85, *G)], **kw)
h.wall("z", FW + T / 2, -1, BK + T, FS - T, FY, EV, [win(3.0, 0.9, *G), win(0.6, 0.9, *G), win(-1.7, 0.8, *G)], **kw)
h.wall("z", FE - T / 2, 1, SS, FS - T, FY, EV, [door(2.65, 1.05, leaf=-1, role="odd_b")], **kw)
h.wall("z", FE - T / 2, 1, BK + T, SS, FY, CL, [door(0.42, 1.1)], "plaster_b", thick=T, casing="door_in")
h.wall("x", BK + T / 2, -1, FW, FE, FY, EV, [win(-4.3, 0.75, *G)], **kw)
f = lambda x: FPY - 0.17 - ((FPY - EV - 0.02) / (FPX - FW) * (FPX - x) if x < FPX else (FPY - EV - 0.02) / (FE - FPX) * (x - FPX))
for z, o in ((FS - T / 2, 1), (BK + T / 2, -1)):
    h.gable_end("x", z, o, [(FW, EV), (FE, EV), (FE, f(FE)), (FPX, FPY - 0.17), (FW, f(FW))], thick=T, laps=0.19, skip=[(-3.45, -1.75, EV - 0.3, EV + 1.15)] if o > 0 else [])
# the two small windows up in the gable, side by side and not quite level
for x, dy, w in ((-3.05, 0.0, 0.62), (-2.2, 0.03, 0.62)):
    y0, y1 = EV - 0.12 + dy, EV + 0.95 + dy
    h.b(x - w / 2, x + w / 2, y0, y1, FS, FS + 0.02, "glass", solid=False)
    h.b(x - w / 2 - 0.1, x + w / 2 + 0.1, y1, y1 + 0.13, FS, FS + 0.06, "trim", solid=False)
    h.b(x - w / 2 - 0.12, x + w / 2 + 0.12, y0 - 0.08, y0, FS, FS + 0.1, "trim", solid=False)
    for e in (-1, 1):
        h.b(x + e * (w / 2 + 0.04) - 0.05, x + e * (w / 2 + 0.04) + 0.05, y0, y1, FS, FS + 0.045, "trim", solid=False)
    h.b(x - w / 2, x + w / 2, (y0 + y1) / 2 - 0.03, (y0 + y1) / 2 + 0.03, FS, FS + 0.04, "sash", solid=False)
sl = (FPY - EV - 0.02) / (FPX - FW)
sr = (FPY - EV - 0.02) / (FE - FPX)
h.roof("z", BK - 0.3, FS + 0.42, [(FW - 0.42, EV + 0.02 - 0.42 * sl), (FPX, FPY), (FE + 0.42, EV + 0.02 - 0.42 * sr)], "roof")
h.b(FPX - 0.12, FPX + 0.12, FPY - 0.06, FPY + 0.05, BK - 0.3, FS + 0.42, "siding_line", solid=False)
for x, z in ((FW, FS), (FE, FS), (FW, BK)):
    h.b(x - 0.07, x + 0.07, FY - 0.02, EV - 0.12, z - 0.07, z + 0.07, "trim", solid=False)
h.b(FW + T, FE - T, CL, CL + 0.15, BK + T, FS - T, "plaster")

# ---- the wing ------------------------------------------------------------------------------------------------------------------------
h.wall("x", SS - T / 2, 1, FE, SE, FY, WV, [door(1.35, 1.1, leaf=1, role="odd_c"), win(2.95, 1.0, *G), win(4.75, 0.6, CL - 1.25, CL - 0.4)], **kw)
h.wall("x", BK + T / 2, -1, FE, SE, FY, WV, [door(0.45, 1.05), win(3.2, 1.5, FY + 1.1, FY + 2.1, lights=2)], **kw)
h.wall("z", SE - T / 2, 1, BK + T, SS - T, FY, WV, [win(-1.5, 0.8, *G)], **kw)
g = lambda z: SPY - 0.17 - ((SPY - WV - 0.02) / (SPZ - BK) * (SPZ - z) if z < SPZ else (SPY - WV - 0.02) / (SS - SPZ) * (z - SPZ))
h.gable_end("z", SE - T / 2, 1, [(BK, WV), (SS, WV), (SS, g(SS)), (SPZ, SPY - 0.17), (BK, g(BK))], thick=T, laps=0.19, skip=[(-1.25, -0.45, WV - 0.1, WV + 0.9)])
h.b(SE, SE + 0.02, WV, WV + 0.8, -1.15, -0.55, "glass", solid=False)
for a, c, y0, y1 in ((-1.25, -0.45, WV + 0.8, WV + 0.92), (-1.25, -0.45, WV - 0.08, WV), (-1.25, -1.15, WV, WV + 0.8), (-0.55, -0.45, WV, WV + 0.8), (-1.15, -0.55, WV + 0.37, WV + 0.43)):
    h.b(SE, SE + 0.05, y0, y1, a, c, "trim", solid=False)
tn, ts = (SPY - WV - 0.02) / (SPZ - BK), (SPY - WV - 0.02) / (SS - SPZ)
h.roof("x", -2.1, FE, [(BK + 0.12, WV + 0.02 + 0.12 * tn), (SPZ, SPY), (SS - 0.12, WV + 0.02 + 0.12 * ts)], "roof")
h.roof("x", FE, SE + 0.38, [(BK - 0.4, WV + 0.02 - 0.4 * tn), (SPZ, SPY), (SS + 0.4, WV + 0.02 - 0.4 * ts)], "roof")
h.b(-1.6, SE + 0.38, SPY - 0.06, SPY + 0.05, SPZ - 0.12, SPZ + 0.12, "siding_line", solid=False)
y = lambda z: SPY - ts * (z - SPZ)                              # where the roof was mended, in what there was
h.sheet("z", 3.55, 4.75, [(-0.6, y(-0.6) + 0.005), (0.75, y(0.75) + 0.005), (0.75, y(0.75) + 0.03), (-0.6, y(-0.6) + 0.03)], "roof_patch")
for x, z in ((SE, SS), (SE, BK)):
    h.b(x - 0.07, x + 0.07, FY - 0.02, WV - 0.12, z - 0.07, z + 0.07, "trim", solid=False)
h.b(FE, SE - T, CL, CL + 0.15, BK + T, SS - T, "plaster_b")
h.chimney(3.55, SPZ - 0.55, 0.55, 0.6, CL, SPY + 0.85, "brick_dark")
h.stick((3.9, SPY - 0.2, SPZ - 0.55), (3.9, SPY + 2.1, SPZ - 0.55), 0.05, 0.05, "steel")      # the aerial, strapped to it
for i, w in enumerate((0.95, 0.8, 0.65, 0.5)):
    h.b(3.55 + i * 0.22 - 0.015, 3.55 + i * 0.22 + 0.015, SPY + 2.02, SPY + 2.05, SPZ - 0.55 - w / 2, SPZ - 0.55 + w / 2, "steel", solid=False)
h.stick((3.4, SPY + 2.03, SPZ - 0.55), (4.35, SPY + 2.03, SPZ - 0.55), 0.03, 0.03, "steel")

# ---- the porch, shut in ------------------------------------------------------------------------------------------------------------------
PT = FY + 2.32
h.wall("x", PS - 0.07, 1, FE, PE, FY, PT, [win(0.05, 0.9, FY + 0.95, FY + 2.05, casing="odd_a", lights=1), win(1.32, 1.15, FY + 0.72, FY + 2.12, casing="trim", lights=3, hung=False, bars=0),
       door(2.72, 1.1, leaf=1, role="door", casing="odd_c"), win(3.55, 0.36, FY + 1.1, FY + 2.0, casing="odd_b", hung=False)], thick=0.14, battens=0.4)
h.wall("z", PE - 0.07, 1, SS, PS - 0.14, FY, PT, [win(2.0, 0.6, FY + 1.2, FY + 1.95, casing="trim"), win(3.0, 0.85, FY + 0.6, FY + 2.0, casing="odd_b", bars=2)], thick=0.14, battens=0.4)
h.sheet("z", FE, PE + 0.25, [(SS, PT + 0.02), (PS + 0.4, PT - 0.14), (PS + 0.4, PT - 0.02), (SS, PT + 0.62)], "roof", solid=True, edges={0: "soffit", 1: "trim"}, ends=("trim", "trim"))
h.b(1.85, 3.6, -0.4, FY - 0.17, PS, PS + 0.95, "concrete")
h.b(1.85, 3.6, FY - 0.17, FY, PS, PS + 0.95, "deck")
h.steps("z", PS + 1.75, PS + 0.95, 0, FY, 2.72, 1.4, "deck")
h.rail((3.52, PS + 0.1), (3.52, PS + 0.9), FY, "timber", gap=0.4)
h.b(1.95, 2.0, FY, FY + 0.03, PS + 0.2, PS + 0.6, "dark", solid=False)
h.b(2.3, 3.15, FY, FY + 0.02, PS + 0.12, PS + 0.65, "rug", solid=False)

# ---- the lean-to behind ----------------------------------------------------------------------------------------------------------------------
LT = FY + 2.25
h.wall("x", LN + T / 2, -1, LW, LE, FY, LT, [door(1.15, 1.05, FY, FY + 2.12, leaf=1, role="odd_a"), win(-2.2, 0.6, FY + 1.3, FY + 2.0, hung=False), win(-0.35, 0.6, FY + 1.0, FY + 2.0)], thick=T, battens=0.33)
for x, o in ((LW + T / 2, -1), (LE - T / 2, 1)):
    h.wall("z", x, o, LN + T, BK, FY, LT, [] if o < 0 else [win(-3.9, 0.6, FY + 1.1, FY + 2.0)], thick=T, battens=0.33)
    h.gable_end("z", x, o, [(LN, LT), (BK, LT), (BK, LT + 0.44), (LN, LT + 0.02)], thick=T)
h.sheet("z", LW - 0.25, LE + 0.25, [(BK + 0.02, LT + 0.44), (LN - 0.35, LT - 0.04), (LN - 0.35, LT + 0.08), (BK + 0.02, LT + 0.58)], "roof", solid=True, edges={0: "soffit", 1: "trim"}, ends=("trim", "trim"))
h.inner("z", -0.95, LN + T, BK, [(-3.75, 1.0, 2.1)], top=LT, role="plaster_b")
h.sheet("z", -1.01, -0.89, [(LN + T, LT), (BK, LT), (BK, LT + 0.42), (LN + T, LT + 0.03)], "plaster_b", solid=True)
h.b(0.45, 1.85, -0.4, FY - 0.3, LN - 0.85, LN, "stone")
h.b(0.45, 1.85, FY - 0.3, FY - 0.16, LN - 0.85, LN, "stone_b")
h.steps("z", LN - 1.35, LN - 0.85, 0, FY - 0.16, 1.15, 1.4, "stone")

# ---- rooms ------------------------------------------------------------------------------------------------------------------------------------------
h.inner("x", -0.4, FW + T, FE - T, [(-1.55, 1.05)], top=CL)
h.b(4.2, SE - T, FY, CL, -0.75, SS - T, "plaster_b")            # the stair, shut in at the wing's end
h.b(4.16, 4.2, FY, FY + 2.05, -0.65, 0.2, "door_in", solid=False)
h.b(4.12, 4.16, FY + 0.98, FY + 1.03, 0.05, 0.1, "steel", solid=False)
h.sofa(-4.5, 1.9, "E", 1.9)
h.sofa(-2.9, 4.1, "N", 0.95, role="rug")
h.b(-3.7, -1.7, FY + 0.021, FY + 0.03, 1.0, 3.2, "rug", solid=False)
h.stove(-4.35, 0.32, "S", CL)
h.b(-1.3, -0.82, FY, FY + 0.55, 3.6, 4.5, "wood")
h.b(-1.2, -0.95, FY + 0.55, FY + 1.1, 3.7, 4.4, "dark", solid=False)
h.bed(-3.9, -1.75, "E", 1.35)
h.b(-1.4, -0.85, FY, FY + 1.1, -2.7, -1.8, "wood")
h.counter(3.0, BK + T + 0.31, "S", 2.3, sink=0.15, stove=None, upper=((-0.9, 0.5),))
h.b(4.55, 5.2, FY, FY + 0.92, -2.8, -2.15, "white")             # the cooker in the corner
h.b(4.6, 5.15, FY + 0.92, FY + 0.94, -2.72, -2.25, "dark", solid=False)
h.fridge(-0.2, BK + T + 1.2, "E", "white")
h.table(2.5, -0.25, 1.3, 0.8, "NEW", seat="odd_b")
h.bath(-2.35, LN + T + 0.4, "S", 1.6)
h.toilet(-2.75, BK - 0.35, "N")
h.basin(-1.75, BK - 0.25, "N")
h.b(-0.8, -0.1, FY, FY + 0.88, LN + T + 0.05, LN + T + 0.7, "white")        # the washer
h.b(-0.45, 0.25, FY, FY + 0.42, SS + 0.75, PS - 0.35, "timber")
for i, c in enumerate(("plant", "odd_a", "plant")):             # tomatoes in tins on the porch bench
    h.b(-0.32, 0.02, FY + 0.42, FY + 0.6, SS + 0.95 + i * 0.36, SS + 1.17 + i * 0.36, "rust", solid=False)
    h.b(-0.34, 0.06, FY + 0.6, FY + 0.95 + 0.07 * i, SS + 0.9 + i * 0.36, SS + 1.2 + i * 0.36, "plant", solid=False)
h.b(3.3, 3.72, FY, FY + 0.5, SS + 0.05, SS + 0.95, "wood")
for x, z in ((-2.8, 1.8), (-3.0, -1.7), (2.0, -0.9)):
    h.lamp(x, z, CL)

# ---- against the outside ----------------------------------------------------------------------------------------------------------------------------------
h.b(SE + 0.25, SE + 0.95, 0.35, 1.45, -1.3, 0.35, "rust")       # the oil tank on its legs
for z in (-1.1, 0.15):
    h.b(SE + 0.3, SE + 0.38, -0.2, 0.36, z - 0.04, z + 0.04, "steel")
    h.b(SE + 0.82, SE + 0.9, -0.2, 0.36, z - 0.04, z + 0.04, "steel")
h.round(-5.6, 5.0, [(0, 0.27), (0.3, 0.31), (0.6, 0.31), (0.9, 0.27)], 10, "wood", solid=0.27)      # a rain barrel under the corner
h.b(-5.56, -5.48, 0.9, EV - 0.4, 4.86, 4.94, "trim", solid=False)

h.done(
    "Oxgate river ell house: a farm ell for the lanes back from the river. A storey-and-a-half end, 4.6 x 7.8 m, gable to the road; a lower wing 6.0 x "
    "4.4 m beside it; a porch in the corner shut in with odd windows; a lean-to behind. Floor top 0.6. Walk-in: porch, kitchen, parlour, bedroom, back "
    "entry, bathroom; stair shut in, upstairs closed. Road to +z; zero on the ground near the corner of the ell.",
    start=(2.7, 6.6), cuts=(FY + 1.95,),
    rooms={"porch": (1.4, FY, 2.8), "kitchen": (1.2, FY, -1.4), "parlour": (-2.3, FY, 2.2), "bedroom": (-1.8, FY, -1.2), "back entry": (0.6, FY, -4.2), "bathroom": (-1.7, FY, -4.0),
           "back yard": (1.1, 0, -7.0)},
)
