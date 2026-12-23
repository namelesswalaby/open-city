"""Sawmill Lane, house 1: the old farmhouse. A widow and her grown son live here, and she sells eggs from a
table on the porch. Original design; the plan is docs/towns/oxgate_town.md's ("One lane in full").

Run with:  python3 art/build.py oxgate_sawmill_farmhouse
Writes mods/base/models/oxgate_sawmill_farmhouse.glb and its record to art/data/.

12 x 10 m and two storeys, white boards on a stone footing, with a gable standing in the front over the living
room and a porch that starts at the front door and goes round the west side. The shutters are green where they
are still up. The back stoop has the firewood on it.

Walk-in, every room: down, a hall with the stairs, kitchen, parlour, living room and wash house; up, a landing,
three bedrooms, a bathroom and a box room. Floors at 0.60 and 3.60; doors 1.0 m wide or more and 2.12 high; the
stairs are solid as one slope of 38 degrees.

Measured the game's way (art/lib/oc_game.py): x east, y up, z south; the front to +z. Zero on the ground in the
middle of the house's walls.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
sys.dont_write_bytecode = True
from oc_painter_homes import PaintedLane as Home, coats, cordwood, lane_door as door, lane_win as win

COLOURS = {
    "wall": "#ebe8dd", "trim": "#f6f4ec", "trim_in": "#e4dcc8", "shutter": "#45604c", "stone": "#8f8a80", "roof": "#4a4744",
    "tin": "#8a8f8e", "rust": "#8a5a3f", "brick": "#8b4f3e", "deck": "#7f8a8c", "deck_new": "#b39b74", "door_f": "#7a3b30", "door_in": "#d9cfb8",
    "glass": "#26323a", "plaster": "#e9e2d0", "yellow": "#ead79a", "green": "#c6d2b8", "blue": "#b9cbd6", "rose": "#dfc4bb", "floor": "#8a6643",
    "floor_b": "#6f5238", "lino": "#b9b096", "tile": "#d8dcd6", "wood": "#6b4e35", "wood_b": "#94744f", "cabinet": "#dcd6c2", "white": "#ecece6",
    "steel": "#9ca1a3", "dark": "#26272a", "sofa": "#7a5a48", "sofa_b": "#5c6a58", "quilt": "#a8574d", "quilt_b": "#4f6379", "rug": "#8d4a3f",
    "curtain": "#ded1ae", "shade": "#f0dfb4", "egg": "#e2c8a4", "crate": "#a88b5e", "log": "#7d6248",
}
h = Home("oxgate_sawmill_farmhouse", COLOURS, {"wall": ("siding", 0.16), "roof": "shingles", "tin": ("seams", 0.45), "stone": "rubble", "blue": ("room", "stripe"), "rose": ("room", "paper"), "yellow": ("room", "wainscot"), "green": ("room", "paper"),
         "door_in": "wood", "shade": "cloth", "egg": "cloth"}, seed=1897, size=1024)
W, E, N, S = -6.0, 6.0, -5.0, 5.0
FY, C1, UP, C2 = 0.60, 3.35, 3.60, 6.00
GS, GH, US, UH = FY + 0.8, FY + 2.2, UP + 0.65, UP + 2.0
RZ, RY = -0.7, 9.0                                          # the ridge, a little behind the middle
HX0, HX1 = -1.0, 1.2                                        # the hall's walls

# ---- footing, floors, ceilings
h.deck(W - 0.06, N - 0.06, E + 0.06, S + 0.06, -0.6, FY, "stone")
for x0, z0, x1, z1, r in ((W, N, HX0, 0.5, "lino"), (W, 0.5, HX0, S, "floor"), (HX0, N, HX1, S, "floor_b"), (HX1, N, E, -1.0, "lino"), (HX1, -1.0, E, S, "floor")):
    h.floor(x0 + 0.05, z0 + 0.05, x1 - 0.02, z1 - 0.02, FY, r)
SX0, SX1, SZ0, SZ1 = 0.22, 1.14, -2.45, 0.5                 # the stairwell
for x0, z0, x1, z1 in ((W + 0.2, N + 0.2, SX0, S - 0.2), (SX1, N + 0.2, E - 0.2, S - 0.2), (SX0, N + 0.2, SX1, SZ0), (SX0, SZ1, SX1, S - 0.2)):
    h.deck(x0, z0, x1, z1, C1, UP, "plaster", faces={"top": "floor"})
h.floor(HX1 + 0.05, N + 0.2, E - 0.2, -1.02, UP, "tile")
h.deck(W + 0.2, N + 0.2, E - 0.2, S - 0.2, C2, C2 + 0.12, "plaster")

# ---- outer walls: (down, then up), each with what looks out of it
sh = dict(shutters="shutter", curtain="curtain")
h.shell("x", S, 1, W, E, FY, UP, "wall", [(W, HX0, "blue"), (HX0, HX1, "plaster"), (HX1, E, "green")],
        [win(-3.5, 1.2, GS, GH, **sh), door(0.0, 1.1, FY, leaf="door_f", hinge=-1, lite="glass"), win(2.75, 0.95, GS - 0.1, GH, curtain="curtain", drawn=(0.4, 0)),
         win(4.0, 0.95, GS - 0.1, GH, curtain="curtain", drawn=(0, 0.4))])
h.shell("x", S, 1, W, E, UP, C2, "wall", [(W, HX0, "rose"), (HX0, HX1, "plaster"), (HX1, E, "plaster")],
        [win(-3.5, 1.0, US, UH, **sh), win(0.1, 0.6, US + 0.35, UH), win(2.8, 1.5, US, UH, bars=2, curtain="curtain")])
h.shell("x", N, -1, W, E, FY, UP, "wall", [(W, HX0, "yellow"), (HX0, HX1, "plaster"), (HX1, E, "plaster")],
        [door(-3.5, 1.05, FY, leaf="deck_new", hinge=-1, lite="glass"), win(-1.95, 0.95, GS + 0.25, GH, curtain="curtain", drawn=(0.2, 0.2)), win(3.9, 0.8, GS + 0.3, GH)])
h.shell("x", N, -1, W, E, UP, C2, "wall", [(W, HX0, "blue"), (HX0, HX1, "plaster"), (HX1, E, "green")],
        [win(-3.9, 1.0, US, UH, curtain="curtain"), win(0.0, 0.8, US, UH), win(2.6, 0.6, US + 0.5, UH)])
for z0, z1, y0, y1, rs in ((N + 0.22, S - 0.22, FY, UP, [(N + 0.22, 0.5, "yellow"), (0.5, S - 0.22, "blue")]), (N + 0.22, S - 0.22, UP, C2, [(N + 0.22, 0.0, "blue"), (0.0, S - 0.22, "rose")])):
    low = y0 == FY
    h.shell("z", W, -1, z0, z1, y0, y1, "wall", rs, [win(-2.3, 1.2, GS, GH, **sh), win(2.9, 1.1, GS, GH, shutters="shutter", sides=(1,), curtain="curtain")] if low
            else [win(-2.9, 0.95, US, UH, **sh), win(2.9, 0.95, US, UH, **sh)])
for y0, y1, rs in ((FY, UP, [(N + 0.22, -1.0, "plaster"), (-1.0, S - 0.22, "green")]), (UP, C2, [(N + 0.22, -1.0, "green"), (-1.0, S - 0.22, "plaster")])):
    h.shell("z", E, 1, N + 0.22, S - 0.22, y0, y1, "wall", rs, [win(-3.0, 0.8, GS + 0.3, GH), win(2.1, 1.3, GS, GH, bars=2, **sh)] if y0 == FY
            else [win(-3.4, 0.7, US + 0.4, UH), win(2.4, 1.0, US, UH, **sh)])
for x, sx in ((W, -1), (E, 1)):
    for z, sz in ((N, -1), (S, 1)):
        h.corner(x, z, sx, sz, FY, C2)

# ---- roof: the back plane, the front with its gable, both ends
sb = (RY - C2) / (RZ - N)
h.plane((N - 0.4, C2 - sb * 0.4), (RZ, RY), W - 0.35, E + 0.35, "x", 0.14, "roof", True, "trim")
h.wall_gable(0.65, 4.95, S, 0.2, C2, C2 + 2.1, "roof", C2, RZ, RY, W, E)
h.put("x", 0, RY + 0.13, RZ, 12.7, 0.08, 0.26, "roof")
h.peak("x", S, 1, 0.65, 4.95, C2, C2, 2.8, C2 + 2.1, C2, "wall", "wall", [win(2.8, 0.55, C2 + 0.45, C2 + 1.25, bars=1)])
h.peak("z", W, -1, N, S, C2, C2, RZ, RY, C2, "wall", "wall", [win(-0.6, 0.7, C2 + 0.7, C2 + 1.7)])
h.peak("z", E, 1, N, S, C2, C2, RZ, RY, C2, "wall", "wall", [])
h.vent("z", RZ - 0.32, RZ + 0.32, C2 + 1.4, C2 + 2.0, E, 1)
# the chimney goes up between the kitchen and the parlour
h.deck(-4.3, -0.15, -3.2, 0.75, FY, C2, "brick")
h.deck(-4.2, -0.1, -3.3, 0.6, C2, 10.0, "brick", far=True)
h.deck(-4.28, -0.18, -3.22, 0.68, 9.8, 9.92, "stone", solid=False)
h.turned(-3.95, 0.25, [(10.0, 0.13), (10.35, 0.11)], 8, "rust")
h.turned(-3.5, 0.25, [(10.0, 0.13), (10.25, 0.11)], 8, "rust")
h.turned(4.4, -3.4, [(6.6, 0.06), (7.9, 0.06)], 6, "steel")   # the bathroom's vent

# ---- the porch: along the front from the gable's side to the west corner, and round it
PX0, PX1, PZ, PB = W - 1.9, 0.85, S + 2.1, -0.4
for x0, z0, x1, z1 in ((PX0, S + 0.06, PX1, PZ), (PX0, PB, W - 0.06, S + 0.06)):
    h.deck(x0 + 0.12, z0, x1 - 0.12, z1 - 0.12 if z1 == PZ else z1, -0.5, FY - 0.08, "stone")
    h.deck(x0, z0, x1, z1, FY - 0.08, FY - 0.01, "deck")
h.quad([(-4.6, FY - 0.002, S + 0.9), (-3.7, FY - 0.002, S + 0.9), (-3.7, FY - 0.002, PZ), (-4.6, FY - 0.002, PZ)], "deck_new", (0, 1, 0))          # where it was mended
h.steps("z", 0.0, PZ, 1, 1.6, FY - 0.01, 3, "deck", run=0.3)
h.steps("z", -6.95, PB, -1, 1.3, FY - 0.01, 3, "deck", run=0.3)
PT = 3.0
posts = [(PX1 - 0.1, PZ - 0.1), (-1.1, PZ - 0.1), (-3.6, PZ - 0.1), (PX0 + 0.1, PZ - 0.1), (PX0 + 0.1, 4.4), (PX0 + 0.1, 2.0), (PX0 + 0.1, PB + 0.1)]
for x, z in posts:
    h.post(x, z, FY, PT, 0.13, "trim")
    h.box((x, FY + 0.12, z), (0.2, 0.24, 0.2), h.m["trim"])
    h.box((x, PT - 0.06, z), (0.2, 0.12, 0.2), h.m["trim"])
h.rail((-1.1, PZ - 0.1), (PX0 + 0.1, PZ - 0.1), FY, "trim")
h.rail((PX0 + 0.1, PZ - 0.1), (PX0 + 0.1, PB + 0.1), FY, "trim")
h.rail((PX1 - 0.1, PZ - 0.1), (PX1 - 0.1, S + 0.05), FY, "trim")
h.deck(PX0, PZ - 0.2, PX1, PZ, PT, PT + 0.18, "trim", solid=False)
h.deck(PX0, PB, PX0 + 0.2, PZ - 0.2, PT, PT + 0.18, "trim", solid=False)
Z2, X2 = PZ + 0.25, PX0 - 0.25
y0_, y1_ = PT + 0.14, PT + 0.62                              # the tin roof, mitred at the corner
h.slab([(X2, Z2), (PX1 + 0.2, Z2), (PX1 + 0.2, S), (W, S)], 0, 0, h.m["tin"], solid=True, bottom_y=[y0_, y0_, y1_, y1_], top_y=[y0_ + 0.06, y0_ + 0.06, y1_ + 0.06, y1_ + 0.06])
h.slab([(X2, PB - 0.2), (X2, Z2), (W, S), (W, PB - 0.2)], 0, 0, h.m["tin"], solid=True, bottom_y=[y0_, y0_, y1_, y1_], top_y=[y0_ + 0.06, y0_ + 0.06, y1_ + 0.06, y1_ + 0.06])
# the egg table: a cooler, boxes of eggs, a jar for the money; two chairs that do not match
h.y = FY
h.table(-1.9, S + 0.65, 1.2, 0.6, "wood_b")
h.box((-2.2, FY + 0.93, S + 0.62), (0.5, 0.34, 0.36), h.m["white"]); h.box((-2.2, FY + 1.12, S + 0.62), (0.52, 0.05, 0.38), h.m["quilt_b"])
for k in range(3):
    h.box((-1.6 + 0.02 * k, FY + 0.8 + k * 0.08, S + 0.6), (0.3, 0.07, 0.12), h.m["egg"])
h.turned(-1.42, S + 0.8, [(FY + 0.76, 0.05), (FY + 0.92, 0.05), (FY + 0.93, 0.0)], 8, "glass")
h.chair(-4.9, S + 0.3, "s", "wood"); h.chair(-7.3, 3.2, "w", "quilt_b")
h.box((-7.1, FY + 0.2, 0.6), (0.5, 0.4, 0.36), h.m["crate"], solid=True)

# ---- the back stoop, with the firewood
h.deck(-4.6, N - 1.7, -1.4, N - 0.06, -0.5, FY - 0.01, "deck")
h.steps("z", -3.5, N - 1.7, -1, 1.4, FY - 0.01, 3, "deck_new")
for x in (-4.5, -1.5):
    h.post(x, N - 1.6, FY, 2.85, 0.11, "wood_b")
h.plane((N - 2.0, 2.8), (N, 3.35), -4.85, -1.1, "x", 0.08, "tin", True, "trim")
logs = h.pic(1.2, 0.7, lambda r: cordwood(r, h.colours["log"]), "logs", density=56)
h.box((-1.62, FY + 0.35, N - 0.75), (0.42, 0.7, 1.2), h.m["log"], faces={k: h.mat(logs) for k in ("left", "right", "front", "back")})
h.hit((-1.62, FY + 0.35, N - 0.75), (0.42, 0.7, 1.2))

# ---- inside, down
D = 1.05
h.inner("z", HX0, N + 0.22, S - 0.22, FY, C1, [(-2.0, D, "door_in", 1, -1), (3.0, 1.2)], "plaster", "plaster")
h.inner("z", HX1, N + 0.22, S - 0.22, FY, C1, [(-3.0, D, "door_in", -1, 1), (2.0, D)], "plaster", "green")
h.inner("x", 0.5, W + 0.22, HX0 - 0.06, FY, C1, [], "yellow", "blue")
h.inner("x", -1.0, HX1 + 0.06, E - 0.22, FY, C1, [], "plaster", "green")
h.stairs("z", (SX0 + SX1) / 2, SX1 - SX0, 1.45, SZ0, FY, UP, 16, "floor_b", side="trim_in")
h.post(SX0 + 0.04, 1.5, FY, FY + 1.1, 0.09, "wood")
h.rail((SX0 + 0.03, 1.45), (SX0 + 0.03, SZ1 - 0.1), FY, "wood", yb=FY + 0.8, solid=False, h=0.9)
h.room("hall", -0.3, 3.5); h.room("hall, back", -0.4, -4.2)
h.bit(HX0 + 0.06, 1.0, "e", 0, 0.4, 0.16, 0.9, 0.8, 0.28, "wood", True)                      # a narrow table, the post on it
h.bit(HX0 + 0.06, 1.0, "e", 0.2, 0.82, 0.15, 0.24, 0.04, 0.18, "white")
h.rug(-0.55, 2.4, 0.1, 4.4, "rug")
h.bulb(-0.3, 2.6, C1)
h.decal("z", -4.45, -3.35, FY + 0.95, FY + 1.75, HX0 + 0.06, 1, h.pic(1.1, 0.8, lambda r: coats(r, [h.colours[k] for k in ("sofa_b", "quilt_b", "dark", "rug")]), "coats", density=44), 0.04)
# kitchen
h.counter(-2.0, N + 0.22, "s", 1.7, sink=0.05); h.cooker(-1.4, 0.44, "n"); h.fridge(W + 0.22, -4.2, "e")
h.counter(-2.35, 0.44, "n", 1.2); h.cupboard(-2.35, 0.44, "n", 1.2)
h.shelf(W + 0.22, -0.7, "e", 1.2, 1.9, "wood_b", ("egg", "white", "crate"))
h.table(-3.6, -2.2, 1.6, 0.9, "wood_b"); h.chair(-4.0, -3.05, "s"); h.chair(-3.1, -1.35, "n"); h.chair(-4.8, -2.2, "e")
for k in range(4):                                                                         # the day's eggs, boxed
    h.box((-3.2 + 0.01 * k, FY + 0.8 + 0.07 * k, -2.3), (0.3, 0.065, 0.12), h.m["egg"])
h.box((-3.9, FY + 0.86, -2.1), (0.36, 0.2, 0.28), h.m["steel"]); h.box((-3.9, FY + 0.95, -2.1), (0.3, 0.06, 0.22), h.m["egg"])
h.bulb(-3.6, -2.2, C1); h.room("kitchen", -2.3, -3.3)
# parlour: his chair is still by the hearth
h.hearth_on("x", -4.25, -3.25, FY + 0.02, FY + 1.1, 0.75, 1); h.box((-3.75, FY + 1.15, 0.85), (1.4, 0.08, 0.3), h.m["wood"])
h.sofa(-3.5, S - 0.3, "n", 1.9, "sofa_b"); h.sofa(W + 0.3, 1.6, "e", 0.9, "sofa"); h.chest(-1.6, 0.56, "s", 0.8, 1.1, 0.42)
h.box((-1.6, FY + 1.22, 0.75), (0.4, 0.22, 0.12), h.m["wood_b"]); h.rug(-4.6, 1.6, -2.4, 3.6, "rug"); h.table(-3.5, 2.7, 0.9, 0.5, "wood", 0.42)
h.lamp(-5.5, 4.4); h.picture(W + 0.22, 1.6, "e", 0.6, 0.45, "quilt_b"); h.room("parlour", -1.9, 3.0)
# living room
h.telly(3.6, -0.94, "s", 1.3); h.sofa(3.4, 3.1, "n", 2.1, "sofa"); h.sofa(E - 0.3, 3.6, "w", 0.95, "sofa_b"); h.shelf(HX1 + 0.06, 3.9, "e", 1.2, 2.0, "wood", ("rug", "dark", "quilt_b", "crate"))
h.rug(2.3, 0.2, 4.9, 2.2, "quilt_b"); h.table(3.5, 1.3, 1.0, 0.5, "wood_b", 0.42); h.lamp(5.4, -0.5); h.bulb(3.5, 1.6, C1); h.room("living room", 1.95, 1.9)
# wash house
h.bit(4.9, N + 0.22, "s", 0, 0.45, 0.32, 0.62, 0.9, 0.6, "white", True); h.quad([(4.72, FY + 0.32, N + 0.85), (5.08, FY + 0.32, N + 0.85), (5.08, FY + 0.68, N + 0.85), (4.72, FY + 0.68, N + 0.85)], "dark", (0, 0, 1))
h.counter(3.7, N + 0.22, "s", 1.4, sink=0.2); h.bit(2.0, N + 0.22, "s", 0, 0.5, 0.3, 0.9, 1.0, 0.55, "white", True)       # a chest freezer
h.shelf(5.3, -1.06, "n", 0.8, 1.7, "wood_b", ("crate", "egg", "white")); h.shelf(3.6, -1.06, "n", 1.4, 1.2, "wood_b", ("crate", "egg", "egg"), 3)
for x, z in ((5.3, -2.6), (5.25, -3.1)):
    h.box((x, FY + 0.22, z), (0.6, 0.44, 0.4), h.m["egg"], solid=True)                      # feed
h.bulb(3.4, -3.0, C1); h.room("wash house", 2.4, -3.0)

# ---- inside, up
h.y = UP
h.inner("z", HX0, N + 0.22, S - 0.22, UP, C2, [(-2.0, D, "door_in", -1, -1), (1.0, D, "door_in", 1, -1)], "plaster", "plaster")
h.inner("z", HX1, N + 0.22, S - 0.22, UP, C2, [(-3.0, D, "door_in", -1, 1), (1.0, 1.0, "door_in", 1, 1)], "plaster", "plaster")
h.inner("x", 0.0, W + 0.22, HX0 - 0.06, UP, C2, [], "blue", "rose")
h.inner("x", -1.0, HX1 + 0.06, E - 0.22, UP, C2, [], "green", "plaster")
h.inner("x", 2.5, HX0 + 0.06, HX1 - 0.06, UP, C2, [(0.05, 1.0, "door_in", 1, 1)], "plaster", "plaster")
h.rail((SX0 - 0.02, SZ1 + 0.02), (SX0 - 0.02, SZ0 - 0.02), UP, "wood"); h.rail((SX0 - 0.02, SZ1 + 0.04), (SX1, SZ1 + 0.04), UP, "wood")
h.post(SX0 - 0.02, SZ1 + 0.04, UP, UP + 1.05, 0.09, "wood"); h.post(SX0 - 0.02, SZ0 - 0.02, UP, UP + 1.05, 0.09, "wood")
h.bulb(-0.4, 0.2, C2); h.room("landing", -0.4, 1.4); h.room("landing, back", 0.3, -4.0)
# hers: one side of the bed is slept in
h.bed(W + 0.22, 2.0, "e", 1.5, "quilt"); h.chest(-2.6, 0.06, "s", 1.0, 0.95); h.wardrobe(-1.9, S - 0.22, "n", 1.2); h.chest(W + 0.22, 3.4, "e", 0.45, 0.55, 0.4)
h.rug(-3.4, 1.4, -2.3, 3.2, "rug"); h.picture(-2.6, 0.06, "s", 0.4, 0.5, "dark"); h.bulb(-3.4, 2.4, C2); h.room("bedroom 1", -2.0, 2.4)
# the son's
h.bed(-5.1, -0.06, "n", 1.0, "quilt_b"); h.table(-5.1, -4.4, 1.3, 0.6, "wood_b"); h.chair(-5.1, -3.45, "n", "dark"); h.box((-5.1, UP + 1.0, -4.5), (0.6, 0.4, 0.05), h.m["dark"])
h.wardrobe(-2.3, -0.06, "n", 1.1, mat="wood_b"); h.box((-1.9, UP + 0.12, -4.4), (1.2, 0.05, 0.05), h.m["steel"])
for x in (-2.4, -1.4):
    h.box((x, UP + 0.18, -4.4), (0.12, 0.34, 0.34), h.m["dark"])
h.bulb(-3.4, -2.4, C2); h.room("bedroom 2", -2.3, -2.4)
# the spare room: the sewing, and his things in boxes
h.bed(E - 0.22, 0.5, "w", 1.0, "curtain"); h.table(3.0, 4.35, 1.3, 0.6); h.box((3.2, UP + 0.92, 4.35), (0.4, 0.3, 0.16), h.m["dark"]); h.chair(3.0, 3.4, "s")
h.wardrobe(2.5, -0.94, "s", 1.2, mat="wood_b"); h.chest(E - 0.22, 3.9, "w", 1.0, 0.9)
for x, z, y in ((1.65, 4.3, 0), (1.65, 3.7, 0), (1.68, 4.1, 0.4)):
    h.box((x, UP + 0.2 + y, z), (0.5, 0.4, 0.5), h.m["crate"], solid=True)
h.rug(2.6, 0.8, 4.3, 2.8, "sofa_b"); h.bulb(3.4, 1.8, C2); h.room("bedroom 3", 2.4, 1.6)
# bathroom
h.bath(E - 0.6 - 0.45, -1.06, "n", 1.6); h.toilet(E - 0.22, -4.2, "w"); h.basin(3.5, N + 0.22, "s"); h.chest(2.0, -1.06, "n", 0.7, 1.3, 0.4, "white")
h.rug(3.4, -3.6, 4.6, -2.6, "white"); h.bulb(3.4, -3.0, C2); h.room("bathroom", 2.6, -3.0)
# box room
h.shelf(HX0 + 0.06, 3.9, "e", 1.3, 1.8, "wood_b", ("crate", "rug", "white")); h.box((0.85, UP + 0.25, 4.4), (0.5, 0.5, 0.5), h.m["crate"], solid=True)
h.room("box room", 0.3, 3.4)

h.start = (2.0, 13.0)
h.eyes = [(4.0, 1.7, 15.0, -0.5, 3.6, 4.0), (-10.5, 1.7, -11, -1, 3.4, -2), (-1.3, 2.2, 4.4, -4.6, 1.3, 0.8), (-1.3, 2.2, -1.2, -4.6, 1.3, -4.4), (5.4, 2.2, 4.4, 2.4, 1.3, -0.8), (-0.2, 2.2, 4.3, 0.4, 2.0, -2.0), (-1.4, 5.2, 4.2, -5.4, 4.2, 0.8), (1.6, 5.2, -1.5, 5.2, 4.2, -4.4)]
h.done("Sawmill Lane 1, the old farmhouse: 12 x 10 m of rooms on two floors (14.1 x 14.5 m with the porch and stoops), white boards, "
       "a gable in the front over the living room, a porch from the front door round the west side with the egg table on it, a back "
       "stoop with the firewood. Every room walkable: hall and stairs, kitchen, parlour, living room, wash house; landing, three "
       "bedrooms, bathroom, box room. Floors 0.60 and 3.60. Zero in the middle of the walls on the ground, front to +z.",
       shots=(("front", -28, 13), ("back", 152, 13)))
