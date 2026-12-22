"""Sawmill Lane, house 5: the brick house. A teacher at the second college and her mother live here. Original
design; the plan is docs/towns/oxgate_town.md's ("One lane in full").

Run with:  python3 art/build.py oxgate_sawmill_brick_house
Writes mods/base/models/oxgate_sawmill_brick_house.glb and its record to art/data/.

20.5 x 9 m on one floor, built about 1938 in dark red brick. A steep gable stands over the living room and the
kitchen; the rest of the house runs east from it under a lower roof, and steps out a metre at the back. The front
door is in a small brick porch whose roof sweeps down further on one side. The garage came later, set back, its
brick a shade off. Roses climb a trellis by the big window and fill the bed along the east front.

Walk-in, every room: hall, living room, kitchen, two bedrooms (the mother's is reached through the daughter's),
bathroom and garage. Floors at 0.50 and, in the garage, 0.12, with two steps down to it from the kitchen; doors 1.0 m
wide or more and 2.12 high; the garage door stands open, 2.9 m wide and 2.3 high.

Measured the game's way (art/lib/oc_game.py): x east, y up, z south; the front to +z. Zero on the ground in
the middle of house and garage together.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
sys.dont_write_bytecode = True
from oc_painter_homes import PaintedLane as Home, lane_door as door, lane_win as win, rosebush as roses_, soldiers, trellis

COLOURS = {
    "wall": "#a05846", "wall_g": "#8f5142", "soldier": "#6a322b", "trim": "#efe9da", "trim_in": "#e9e1cc", "stone": "#a39a88", "roof": "#54413d", "roof_b": "#473733",
    "door_f": "#2f4a3c", "door_in": "#8a5f3d", "door_g": "#dfd8c6", "glass": "#26323a", "plaster": "#ece4d0", "sage": "#c3ceb4", "cream": "#ecdcae", "lilac": "#cdc3d6", "blue": "#bccbd6",
    "floor": "#80562f", "floor_b": "#996c40", "lino": "#b4b8a0", "tile": "#d6dcd8", "slab": "#a7a49b", "wood": "#64432d", "wood_b": "#a37b51", "cabinet": "#e2dbc4", "white": "#ecece6", "steel": "#9ca1a3",
    "dark": "#26272a", "sofa": "#7d6f8c", "sofa_b": "#86663f", "quilt": "#b7a8c8", "quilt_b": "#c78d6b", "rug": "#6d3a3a", "rug_b": "#4d5f70", "curtain": "#e2d3b0", "shade": "#f2e2ba",
    "leaf": "#4c6b3f", "leaf_b": "#5d7b45", "rose": "#b8364a", "rose_b": "#e2a3a6", "soil": "#4a392b", "book": "#7a4a3a", "book_b": "#3f5a62", "bin": "#3f5648",
}
h = Home("oxgate_sawmill_brick_house", COLOURS, {"wall": "brick", "wall_g": ("brick"), "roof": ("shingles"), "roof_b": "shingles", "stone": "stone", "sage": ("room", "paper"), "cream": ("room", "wainscot"), "lilac": ("room", "stripe"),
         "blue": ("room", "paint"), "plaster": ("room", "paint"), "door_g": "wood", "door_in": "wood", "soil": "concrete", "rose": "cloth", "bin": ""}, tint=("wall", "wall_g"), seed=1928, size=1024, far_tint=False)
G, W, J, E, X, N, S = -10.25, -3.75, 1.75, 9.25, 10.25, -4.5, 4.5     # garage, house, the gable's east side, the front's end, the back's end
HE = 4.25                                                   # the hall's east wall
GN, GS_ = -3.5, 3.0                                         # the garage's back and front
FY, C, GY = 0.50, 3.10, 0.12
gs, gh = FY + 0.85, FY + 2.15
AX, AY = -1.3, 6.55                                         # the steep gable's ridge
RZ, RY = 0.3, 5.6                                           # the long ridge
br = {}

h.deck(W - 0.05, N - 0.05, E + 0.05, S + 0.05, -0.6, FY, "stone"); h.deck(E - 0.2, N - 0.05, X + 0.05, 0.05, -0.6, FY, "stone")
h.deck(G - 0.05, GN - 0.05, W, GS_ + 0.05, -0.6, GY, "slab")
for x0, z0, x1, z1, r in ((W, -0.5, J, S, "floor"), (W, N, J, -0.5, "lino"), (J, N, HE, S, "floor_b"), (HE, -0.1, E, S, "floor"), (HE, N, 6.75, -0.1, "tile"), (6.75, N, X, -0.1, "floor")):
    h.floor(x0 + 0.05, z0 + 0.03, x1 - 0.03, z1 - 0.03, FY, r)
h.deck(W + 0.2, N + 0.2, E - 0.2, S - 0.2, C, C + 0.1, "plaster"); h.deck(E - 0.2, N + 0.2, X - 0.2, -0.2, C, C + 0.1, "plaster")

# ---- the walls, a soldier course over every opening
cu = dict(curtain="curtain")
front = [win(-1.1, 2.3, gs - 0.15, gh, bars=2, curtain="curtain", drawn=(0.15, 0.22)), door(3.25, 1.1, FY, leaf="door_f", hinge=1, lite="glass"), win(6.7, 1.5, gs, gh, bars=2, **cu)]
back = [door(-0.75, 1.05, FY, leaf="door_g", hinge=-1, lite="glass"), win(0.75, 1.0, gs + 0.2, gh, **cu), win(3.0, 0.7, gs, gh), win(5.6, 0.7, gs + 0.45, gh, bars=0), win(8.3, 1.3, gs, gh, **cu)]
west = [win(3.72, 0.7, gs, gh, bars=0), door(-2.0, 1.05, FY, leaf="door_in", hinge=-1)]
e1 = [win(2.5, 1.0, gs, gh, **cu)]
e2 = [win(-2.3, 1.0, gs, gh, **cu)]
h.shell("x", S, 1, W, E, FY, C, "wall", [(W, J, "sage"), (J, HE, "plaster"), (HE, E, "blue")], front, **br)
h.shell("x", N, -1, W, X, FY, C, "wall", [(W, J, "cream"), (J, HE, "plaster"), (HE, 6.75, "plaster"), (6.75, X, "lilac")], back, **br)
h.shell("z", W, -1, N + 0.22, S - 0.22, FY, C, "wall", [(N, -0.5, "cream"), (-0.5, S, "sage")], west, **br)
h.shell("z", E, 1, -0.11, S - 0.22, FY, C, "wall", "blue", e1, **br)
h.shell("z", X, 1, N + 0.22, -0.22, FY, C, "wall", "lilac", e2, **br)
h.shell("x", 0.0, 1, E - 0.22, X, FY, C, "wall", "lilac", [], **br)
for along, face, out, holes in (("x", S, 1, front), ("x", N, -1, back), ("z", W, -1, west), ("z", E, 1, e1), ("z", X, 1, e2)):
    for o in holes:
        h.decal(along, o["mid"] - o["w"] / 2 - 0.25, o["mid"] + o["w"] / 2 + 0.25, o["y1"] + 0.16, o["y1"] + 0.38, face, out, h.pic(1.8, 0.22, lambda r: soldiers(r, h.colours["soldier"]), "soldier", density=50), 0.014)

# ---- the roofs
sw, se = (AY - C) / (AX - W), (AY - C) / (J - AX)
for z0, z1, o in ((N - 0.3, GN - 0.35, 0.4), (GN - 0.35, GS_ + 0.35, 0.0), (GS_ + 0.35, S + 0.3, 0.4)):
    h.plane((W - o, C - sw * o), (AX, AY), z0, z1, "z", 0.14, "roof", True, "trim" if o else None, (z0 < N, z1 > S))
h.plane((J, C), (AX, AY), N - 0.3, S + 0.3, "z", 0.14, "roof", True, None)
for z, o in ((S, 1), (N, -1)):                              # the boards up the east side of its two gables
    h.beam((J + 0.12, C - se * 0.12 + 0.05, z + o * 0.31), (AX, AY + 0.05, z + o * 0.31), 0.03, 0.22, h.m["trim"])
h.put("z", 0, AY + 0.15, AX, S - N + 0.6, 0.07, 0.22, "roof_b")
sf, sb = (RY - C) / (S - RZ), (RY - C) / (RZ - N)
XR = AX + (AY - RY) / se                                    # where the long ridge meets the steep slope
OV = 0.42
h.poly([(E + 0.35, S + OV), (J + 0.05, S + OV), (J, S), (XR, RZ), (E + 0.35, RZ)], lambda x, z: RY - sf * (z - RZ), 0.14, "roof")
h.poly([(E + 0.35, N - OV), (J + 0.05, N - OV), (J, N), (XR, RZ), (E + 0.35, RZ)], lambda x, z: RY - sb * (RZ - z), 0.14, "roof")
h.put("x", (J + E + 0.4) / 2, C - sf * OV + 0.05, S + OV + 0.015, E + 0.3 - J, 0.22, 0.03, "trim"); h.put("x", (J + E + 0.4) / 2, C - sb * OV + 0.05, N - OV - 0.015, E + 0.3 - J, 0.22, 0.03, "trim")
h.beam((E + 0.36, C - sf * OV + 0.05, S + OV), (E + 0.36, RY + 0.05, RZ), 0.03, 0.22, h.m["trim"]); h.beam((E + 0.36, C - sb * OV + 0.05, N - OV), (E + 0.36, RY + 0.05, RZ), 0.03, 0.22, h.m["trim"])
h.put("x", (XR + E + 0.35) / 2, RY + 0.15, RZ, E + 0.35 - XR, 0.07, 0.22, "roof_b")
Q, QY = -2.3, 4.95                                          # the back's own little gable, a metre further east
sq = (QY - C) / (Q - N)
for u0, u1, o, e in ((7.9, E + 0.37, 0.0, None), (E + 0.37, X + 0.3, 0.38, "trim")):
    h.plane((N - o, C - sq * o), (Q, QY), u0, u1, "x", 0.14, "roof", True, e, (False, True)); h.plane((0.0 + o, C - (QY - C) / -Q * o), (Q, QY), u0, u1, "x", 0.14, "roof", True, e, (False, True))
h.peak("x", S, 1, W, J, C, C, AX, AY, C, "wall", "wall", [win(-1.3, 0.6, C + 0.95, C + 2.0, bars=1)], **br); h.peak("x", N, -1, W, J, C, C, AX, AY, C, "wall", "wall", [], **br)
h.peak("z", E, 1, N, S, C, C, RZ, RY, C, "wall", "wall", [], **br); h.peak("z", X, 1, N, 0.0, C, C, Q, QY, C, "wall", "wall", [], **br)
h.vent("x", -1.55, -1.05, C + 1.2, C + 1.9, N, -1)
h.deck(-2.95, -0.95, -2.05, -0.2, C, 7.3, "wall", far=True); h.deck(-3.03, -1.03, -1.97, -0.12, 7.05, 7.18, "stone", solid=False)      # the chimney, off the ridge
for x in (-2.7, -2.3):
    h.turned(x, -0.57, [(7.3, 0.12), (7.6, 0.1)], 8, "quilt_b")

# ---- the porch: brick, an arch, a roof that sweeps down on the east
P0, P1, PZ, PH = 2.25, 4.35, S + 1.45, FY + 2.2
h.deck(P0, S, P1, PZ, -0.5, FY - 0.02, "stone"); h.steps("z", 3.25, PZ, 1, 1.7, FY - 0.02, 2, "stone", run=0.34)
h.deck(P0, S, P0 + 0.24, PZ, FY - 0.02, 2.75, "wall")
h.deck(P1 - 0.24, S, P1, PZ, FY - 0.02, 2.45, "wall")
h.shell("x", PZ, 1, P0 + 0.24, P1 - 0.24, FY - 0.02, 2.75, "wall", "wall", [door(3.25, 1.35, FY - 0.02, 2.18, frame="soldier")], **br)
TX, TY = 2.85, 4.05
h.poly([(P0 - 0.25, PZ + 0.25), (TX, PZ + 0.25), (TX, S), (P0 - 0.25, S)], lambda x, z: TY - (TX - x) * 1.62, 0.12, "roof")
h.poly([(TX, PZ + 0.25), (P1 + 0.1, PZ + 0.25), (P1 + 0.1, S), (TX, S)], lambda x, z: TY - (x - TX) * 0.98, 0.12, "roof")
yk = TY - (P1 + 0.1 - TX) * 0.98
h.poly([(P1 + 0.1, PZ + 0.25), (P1 + 0.95, PZ + 0.25), (P1 + 0.95, S), (P1 + 0.1, S)], lambda x, z: yk - (x - P1 - 0.1) * 0.42, 0.12, "roof")
h.beam((P0 - 0.25, TY - (TX - P0 + 0.25) * 1.62 + 0.04, PZ + 0.26), (TX, TY + 0.04, PZ + 0.26), 0.03, 0.2, h.m["trim"]); h.beam((P1 + 0.1, yk + 0.04, PZ + 0.26), (TX, TY + 0.04, PZ + 0.26), 0.03, 0.2, h.m["trim"])
h.beam((P1 + 0.1, yk + 0.04, PZ + 0.26), (P1 + 0.95, yk - 0.32, PZ + 0.26), 0.03, 0.2, h.m["trim"])
for u0, u1, y0, y1 in ((P0, TX, 2.95, TY), (TX, P1, TY, TY - (P1 - TX) * 0.98)):      # its little gable
    q = [(u0, PZ - 0.2), (u1, PZ - 0.2), (u1, PZ), (u0, PZ)]
    h.slab(q, 0, 0, h.m["wall"], bottom_y=[2.5] * 4, top_y=[max(2.5, y) for y in (y0, y1, y1, y0)])
h.post(P1 + 0.8, PZ - 0.05, -0.2, yk - 0.3, 0.14, "trim")                                       # the sweep's end stands on a post; the bins go under it
h.box((P1 + 0.45, 0.45, S + 0.5), (0.55, 0.9, 0.6), h.m["bin"], solid=True)
h.turned(3.25, S + 0.7, [(2.95, 0.04), (3.0, 0.12), (3.2, 0.1), (3.25, 0.02)], 8, "shade")
h.box((2.62, FY + 0.14, S + 0.4), (0.3, 0.3, 0.3), h.m["quilt_b"]); h.turned(2.62, S + 0.4, [(FY + 0.29, 0.14), (FY + 0.5, 0.22), (FY + 0.72, 0.06)], 7, "leaf_b")

# ---- the garage, newer brick, set back
gb = {}
GE, GRZ, GR = 2.78, -0.1, 4.25
h.shell("x", GS_, 1, G, W, GY, GE, "wall_g", "wall_g", [door(-6.1, 2.9, GY, 2.3), win(-8.9, 1.0, GY + 1.1, GY + 2.1)], thick=0.18, **gb)
h.shell("x", GN, -1, G, W, GY, GE, "wall_g", "wall_g", [win(-6.4, 1.1, GY + 1.15, GY + 2.1)], thick=0.18, **gb)
h.shell("z", G, -1, GN + 0.18, GS_ - 0.18, GY, GE, "wall_g", "wall_g", [], thick=0.18, **gb)
h.peak("z", G, -1, GN, GS_, GE, GE, GRZ, GR, GE, "wall_g", "wall_g", [], thick=0.18, **gb)
s1, s2 = (GR - GE) / (GS_ - GRZ), (GR - GE) / (GRZ - GN)
xi = W + (GR - C) / sw
at = lambda z, s: W + max(0.0, (GR - s * abs(z - GRZ) - C) / sw)
h.poly([(G - 0.3, GS_ + 0.35), (W, GS_ + 0.35), (W, GRZ + (GR - C) / s1), (xi, GRZ), (G - 0.3, GRZ)], lambda x, z: GR - s1 * (z - GRZ), 0.12, "roof_b")
h.poly([(G - 0.3, GN - 0.35), (W, GN - 0.35), (W, GRZ - (GR - C) / s2), (xi, GRZ), (G - 0.3, GRZ)], lambda x, z: GR - s2 * (GRZ - z), 0.12, "roof_b")
h.put("x", (G + W - 0.3) / 2, GE - s1 * 0.35 + 0.04, GS_ + 0.365, W - G + 0.3, 0.2, 0.03, "trim"); h.put("x", (G + W - 0.3) / 2, GE - s2 * 0.35 + 0.04, GN - 0.365, W - G + 0.3, 0.2, 0.03, "trim")
h.beam((G - 0.31, GE - s1 * 0.35 + 0.04, GS_ + 0.35), (G - 0.31, GR + 0.04, GRZ), 0.03, 0.2, h.m["trim"]); h.beam((G - 0.31, GE - s2 * 0.35 + 0.04, GN - 0.35), (G - 0.31, GR + 0.04, GRZ), 0.03, 0.2, h.m["trim"])
h.box((-6.1, GY + 2.42, GS_ - 1.35), (2.86, 0.05, 2.1), h.m["door_g"])                          # the door, up under the roof
for x in (-7.58, -4.62):
    h.box((x, GY + 2.36, GS_ - 1.35), (0.05, 0.06, 2.3), h.m["steel"])
h.deck(-7.7, GS_ + 0.05, -4.5, GS_ + 1.3, -0.4, 0.06, "slab")
h.deck(W - 0.75, -2.65, W, -1.35, GY, FY - 0.12, "wood_b"); h.deck(W - 1.05, -2.65, W - 0.75, -1.35, GY, GY + 0.13, "wood_b")
h.y = GY
h.counter(-8.6, GN + 0.18, "s", 2.4, front="wood_b", top="wood", doors=False); h.shelf(G + 0.18, 0.6, "e", 2.0, 1.9, "wood_b", ("bin", "quilt_b", "steel", "white"))
h.box((-8.3, GY + 1.0, GN + 0.5), (0.5, 0.22, 0.3), h.m["rose"]); h.box((-9.2, GY + 1.02, GN + 0.45), (0.3, 0.24, 0.24), h.m["white"])
for k in range(3):                                                                         # the hives' spare boxes, and a veil on top
    h.box((-9.6, GY + 0.14 + k * 0.25, 2.2), (0.5, 0.24, 0.42), h.m[("white", "cream", "white")[k]], solid=True)
h.turned(-9.6, 2.2, [(GY + 0.76, 0.2), (GY + 0.79, 0.2), (GY + 0.8, 0.1), (GY + 0.92, 0.09)], 9, "curtain")
h.beam((-9.95, GY + 0.05, -1.3), (-10.02, GY + 1.5, -1.3), 0.04, 0.04, h.m["wood_b"]); h.beam((-9.9, GY + 0.05, -1.6), (-10.02, GY + 1.45, -1.55), 0.04, 0.04, h.m["wood_b"])
h.room("garage", -6.0, 0.5); h.room("garage, by the kitchen", -5.4, -2.0)

# ---- roses: a trellis by the big window, the bed along the east front, one over the garage corner
def roses(x, z, y, r, k):
    h.turned(x, z, [(y, r * 0.5), (y + r * 0.7, r), (y + r * 1.5, r * 0.7), (y + r * 1.9, r * 0.15)], 7, bush)


bush = h.pic(1.0, 0.7, lambda r: roses_(r, h.colours["leaf"], h.colours["rose"], h.colours["rose_b"]), "roses", density=60)
h.decal("x", -3.35, -2.35, 0.45, 2.85, S, 1, h.pic(1.0, 2.4, lambda r: trellis(r, h.colours["leaf"], h.colours["rose"], h.colours["rose_b"]), "trellis", density=52), 0.05)
for k, (x, y, r) in enumerate(((-3.2, 0.1, 0.34), (-2.75, 0.45, 0.3), (-3.1, 1.0, 0.27), (-2.65, 1.45, 0.22), (-3.15, 1.8, 0.2))):
    roses(x, S + 0.22, y, r, k)
h.deck(5.6, S + 0.05, 9.0, S + 0.75, -0.2, 0.14, "soil", solid=False)
for k, (x, r) in enumerate(((5.9, 0.3), (6.5, 0.38), (7.2, 0.28), (7.75, 0.4), (8.5, 0.33))):
    roses(x, S + 0.42 + 0.06 * (k % 2), 0.1, r, k + 1)
h.deck(-1.6, N - 1.2, 0.1, N, -0.4, FY - 0.03, "stone"); h.steps("z", -0.75, N - 1.2, -1, 1.3, FY - 0.03, 2, "stone")
h.box((-3.0, 0.35, N - 0.4), (0.9, 0.7, 0.45), h.m["wood_b"], solid=True); h.turned(1.2, N - 0.35, [(-0.1, 0.3), (0.85, 0.3), (0.86, 0.0)], 10, "bin", (0.55, 0, 0.85))       # a potting bench, a water butt

# ---- inside
h.y = FY
D, DN = 1.0, "door_in"
h.inner("z", J, N + 0.22, S - 0.22, FY, C, [(2.5, 1.5), (-2.5, 1.05, DN, -1, -1)], "sage", "plaster")
h.inner("z", HE, N + 0.22, S - 0.22, FY, C, [(2.5, D, DN, 1, 1), (-2.5, D, DN, -1, 1)], "plaster", "blue")
h.inner("x", -0.5, W + 0.22, J - 0.06, FY, C, [], "cream", "sage")
h.inner("x", -0.11, HE + 0.06, E - 0.2, FY, C, [(8.2, D, DN, 1, -1)], "lilac", "blue")
h.inner("z", 6.75, N + 0.22, -0.17, FY, C, [], "plaster", "lilac")
# hall
h.bit(J + 0.06, 0.2, "e", 0, 0.4, 0.18, 1.0, 0.8, 0.32, "wood", True); h.box((2.05, FY + 0.86, 0.4), (0.2, 0.1, 0.28), h.m["book"]); h.picture(J + 0.06, 0.2, "e", 0.7, 0.5, "leaf_b"); h.rug(2.7, 0.4, 3.6, 3.6, "rug")
h.shelf(HE - 0.06, 0.0, "w", 1.6, 2.1, "wood", ("book", "book_b", "quilt_b", "dark"), 5); h.bulb(3.0, 1.5, C); h.room("hall", 3.1, 2.6); h.room("hall, back", 3.0, -3.4)
# living room: the hearth, books, a piano
h.deck(-3.0, -0.44, -2.0, -0.02, FY, C, "wall"); h.hearth_on("x", -2.95, -2.05, FY + 0.02, FY + 1.02, -0.02, 1, "wall"); h.box((-2.5, FY + 1.12, 0.05), (1.3, 0.08, 0.26), h.m["trim_in"])
h.sofa(-1.2, S - 0.32, "n", 2.0, "sofa"); h.sofa(W + 0.3, 2.2, "e", 0.9, "sofa_b"); h.shelf(-0.9, -0.44, "s", 1.5, 2.2, "wood", ("book_b", "book", "dark", "quilt_b"), 5)
h.bit(1.0, -0.44, "s", 0, 0.6, 0.28, 1.3, 1.2, 0.52, "wood", True); h.bit(1.0, -0.44, "s", 0, 0.72, 0.6, 1.2, 0.05, 0.2, "white")
h.rug(-2.4, 0.9, 0.5, 3.0, "rug_b"); h.table(-1.0, 2.3, 1.0, 0.5, "wood", 0.42); h.lamp(-3.2, 3.2); h.box((-1.1, FY + 0.45, 2.3), (0.3, 0.06, 0.22), h.m["white"]); h.bulb(-1.0, 1.6, C); h.room("living room", 0.6, 1.8)
# kitchen
h.counter(0.65, N + 0.22, "s", 1.7, sink=0.1); h.cooker(-2.0, N + 0.22, "s"); h.counter(-3.0, N + 0.22, "s", 1.05); h.cupboard(-3.0, N + 0.22, "s", 1.0); h.fridge(1.2, -0.56, "n")
h.table(-1.7, -1.55, 1.5, 0.8, "wood_b"); h.chair(-1.9, -2.55 + 0.05, "s"); h.chair(-0.55, -1.5, "w"); h.turned(-1.5, -1.5, [(FY + 0.76, 0.06), (FY + 0.95, 0.05)], 7, "steel"); h.turned(-1.5, -1.5, [(FY + 0.93, 0.08), (FY + 1.05, 0.14), (FY + 1.15, 0.04)], 7, "rose")
h.bulb(-1.2, -2.2, C); h.room("kitchen", -0.2, -2.7)
# the daughter's room; papers to mark
h.bed(E - 0.22, 3.1, "w", 1.4, "quilt_b"); h.table(6.9, S - 0.55, 1.4, 0.6, "wood"); h.chair(6.9, S - 1.55, "s", "wood_b")
for k in range(3):
    h.box((6.5 + k * 0.32, FY + 0.8 + 0.02 * k, S - 0.5), (0.24, 0.07 + 0.04 * k, 0.3), h.m["white"])
h.wardrobe(5.4, 0.0, "s", 1.4); h.rug(6.0, 1.2, 7.3, 2.4, "rug"); h.lamp(4.6, S - 0.5); h.bulb(6.7, 2.0, C); h.room("bedroom 1", 6.7, 1.5)
# the mother's
h.bed(X - 0.22, -3.3, "w", 1.0, "quilt"); h.chest(7.6, N + 0.22, "s", 1.0, 0.9); h.wardrobe(6.81, -1.4, "e", 1.0); h.sofa(X - 0.26, -0.75, "w", 0.8, "sofa"); h.rug(7.7, -2.6, 9.0, -1.4, "rug_b"); h.bulb(8.4, -2.2, C)
h.room("bedroom 2", 8.1, -1.5)
# bathroom
h.bath(5.75, -0.17, "n", 1.6); h.toilet(6.69, -3.6, "w"); h.basin(4.31, -3.75, "e"); h.rug(5.1, -3.2, 5.9, -2.4, "quilt"); h.bulb(5.5, -2.6, C); h.room("bathroom", 5.4, -2.5)

h.start = (1.0, 11.0)
h.eyes = [(5.0, 1.7, 14.0, 0.0, 2.4, 3.0), (-10, 1.7, -12, 0, 2.2, -2), (1.4, 2.1, 4.0, -2.8, 1.3, -0.2), (1.4, 2.1, -1.0, -2.6, 1.2, -4.2), (2.2, 2.1, 4.0, 3.6, 1.4, -2.0), (4.7, 2.1, 0.5, 8.6, 1.2, 3.8), (7.2, 2.1, -0.6, 9.6, 1.1, -4.0), (-4.5, 1.8, 2.4, -9.6, 1.0, -2.6)]
h.done("Sawmill Lane 5, the brick house: 20.5 x 9 m of rooms and garage on one floor (22 x 12.6 m with the porch and steps), dark red "
       "brick, a steep gable over the living room and a lower roof running east from it, a brick porch with a roof that sweeps down on one "
       "side, a garage set back on the west, roses on a trellis and along the front. Every room walkable: hall, living room, kitchen, two "
       "bedrooms, bathroom, garage. Floors 0.50, garage 0.12. Zero in the middle of house and garage on the ground, front to +z.",
       shots=(("front", 26, 14), ("back", 208, 14)))
