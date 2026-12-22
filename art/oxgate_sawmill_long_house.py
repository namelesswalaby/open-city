"""Sawmill Lane, house 2: the long low house. A crane driver, a nurse and three children live here. Original
design; the plan is docs/towns/oxgate_town.md's ("One lane in full").

Run with:  python3 art/build.py oxgate_sawmill_long_house
Writes mods/base/models/oxgate_sawmill_long_house.glb and its record to art/data/.

20 x 8 m on one floor, built about 1965: tan brick to the sills with boards over it, a wide low roof that steps
down where the bedrooms start, a brick chimney up the front by the big window, and a carport added on the west
end that does not quite match. The kitchen opens on a slab at the back, a step down to the yard.

Walk-in, every room: entry, living room, den, kitchen, bathroom, a corridor and three bedrooms. Floor at 0.30;
doors 1.0 m wide or more and 2.12 high.

Measured the game's way (art/lib/oc_game.py): x east, y up, z south; the front to +z. Zero on the ground in the
middle of the house's walls.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
sys.dont_write_bytecode = True
from oc_game import wall_pieces
from oc_painter_homes import PaintedLane as Home, coats, lane_door as door, lane_win as win

COLOURS = {
    "wall": "#8fa39a", "brick": "#b08a68", "trim": "#efeadc", "trim_in": "#e8e2d2", "stone": "#9a958a", "roof": "#6a5a4c",
    "roof_b": "#5d5047", "door_f": "#d08a34", "door_in": "#b9925f", "door_b": "#eae6da", "glass": "#26323a", "plaster": "#ece7da", "panel": "#8a6a48", "mint": "#bcd6c6",
    "sky": "#b5cbdc", "peach": "#e6c3a6", "pink": "#dcb3bd", "carpet": "#a89a80", "carpet_b": "#7d8a78", "lino": "#cabf9e", "tile": "#cfdcda", "wood": "#6f5138",
    "wood_b": "#a58058", "cabinet": "#a9794a", "white": "#ecece6", "steel": "#9ca1a3", "dark": "#26272a", "sofa": "#5b6f7c", "sofa_b": "#b0704a", "quilt": "#3f6d8c",
    "quilt_b": "#b8534a", "quilt_c": "#8a6fa6", "rug": "#a86f43", "curtain": "#d9cba6", "shade": "#f2e2ba", "slab": "#a9a69d", "tin": "#b9bdba", "post": "#5a5f5c", "toy": "#d8b23c", "plant": "#4f6b45",
    "scrub": "#5fa3a0", "hivis": "#d7de3a",
}
h = Home("oxgate_sawmill_long_house", COLOURS, {"wall": ("boards", 0.25), "brick": "brick", "roof": "shingles", "roof_b": "tin", "tin": ("seams", 0.4), "stone": "stone", "panel": ("room", "panel"), "mint": ("room", "tile"),
         "peach": ("room", "wainscot"), "sky": ("room", "paint"), "pink": ("room", "stripe"), "plaster": ("room", "paint"), "carpet": "carpet", "carpet_b": "carpet", "door_in": "wood"}, seed=1965, size=1024)
W, E, N, S = -10.0, 10.0, -4.0, 4.0
FY, C = 0.30, 2.85
GS, GH = FY + 0.95, FY + 2.12
STEP = 2.5                                                  # where the roof steps down, on the bathroom's east wall
BR = FY + 0.8                                               # the brick's top

h.deck(W - 0.05, N - 0.05, E + 0.05, S + 0.05, -0.6, FY, "stone")
for x0, z0, x1, z1, r in ((W, N, -7.5, S, "carpet_b"), (-7.5, N, -2, S, "carpet"), (-2, N, 0, S, "lino"), (0, N, 4, 0, "lino"), (0, 0, 2.5, S, "tile"), (2.5, 0, E, 1.2, "carpet"),
                          (4, N, E, 0, "carpet_b"), (2.5, 1.2, 6, S, "carpet"), (6, 1.2, E, S, "carpet_b")):
    h.floor(x0 + 0.03, z0 + 0.03, x1 - 0.03, z1 - 0.03, FY, r)
h.deck(W + 0.2, N + 0.2, E - 0.2, S - 0.2, C, C + 0.12, "plaster")


def walls(along, face, out, a, b, inside, holes, top=C):
    """Brick up to the sills, boards over it."""
    low = [dict(o, y1=max(o["y1"], BR + 1)) for o in holes if o["kind"] == "door"]
    gaps = [(o["mid"], o["w"], o["y0"], o["y1"]) for o in low]
    key = ("front" if out > 0 else "back") if along == "x" else ("left" if out > 0 else "right")
    for s0, s1, role in (inside if isinstance(inside, list) else [(a, b, inside)]):
        for p0, p1, q0, q1 in wall_pieces(max(s0, a), min(s1, b), FY, BR, [g for g in gaps if g[0] + g[1] / 2 > s0 and g[0] - g[1] / 2 < s1]):
            h.put(along, (p0 + p1) / 2, (q0 + q1) / 2, face - out * 0.11, p1 - p0, q1 - q0, 0.22, role, solid=True,
                  faces=dict({key: h.m["brick"]}, **({"right": h.m["brick"]} if along == "x" and p0 == a else {}), **({"left": h.m["brick"]} if along == "x" and p1 == b else {})))
    wide = [(g[0], g[1] + 0.24, g[2] - 0.1, g[3]) for g in gaps]
    h.shell(along, face, out, a, b, BR, top, "wall", inside, holes)
    for p0, p1, q0, q1 in wall_pieces(a, b, BR - 0.03, BR + 0.03, wide):
        h.put(along, (p0 + p1) / 2, BR, face + out * 0.02, p1 - p0, 0.06, 0.06, "stone")


cu = dict(curtain="curtain")
walls("x", S, 1, W, E, [(W, -7.5, "panel"), (-7.5, -2, "plaster"), (-2, 0, "plaster"), (0, 2.5, "mint"), (2.5, 6, "sky"), (6, E, "pink")],
      [win(-8.75, 0.9, GS, GH, **cu), win(-4.2, 2.6, FY + 0.55, GH + 0.05, bars=2, rail=False, curtain="curtain", drawn=(0.12, 0.2)), door(-1.0, 1.1, FY, leaf="door_f", hinge=1, lite="glass"),
       win(1.25, 0.6, GS + 0.5, GH, bars=0, rail=False), win(4.3, 1.3, GS + 0.25, GH, curtain="quilt", drawn=(0.2, 0.35)), win(8.2, 1.1, GS + 0.25, GH, curtain="quilt_c", drawn=(0.3, 0.2))])
walls("x", N, -1, W, E, [(W, -7.5, "panel"), (-7.5, -2, "plaster"), (-2, 0, "plaster"), (0, 4, "peach"), (4, E, "mint")],
      [win(-8.75, 0.9, GS, GH, **cu), win(-5.2, 1.5, GS, GH, bars=2, **cu), door(1.95, 1.05, FY, leaf="door_b", hinge=-1, lite="glass"), win(0.75, 0.9, GS + 0.2, GH, rail=False),
       win(7.0, 1.6, GS + 0.1, GH, bars=2, **cu)])
walls("z", W, -1, N + 0.22, S - 0.22, "panel", [door(-1.6, 1.05, FY, leaf="door_b", hinge=-1), win(1.2, 1.0, GS, GH, **cu)])
walls("z", E, 1, N + 0.22, S - 0.22, [(N, 0.0, "mint"), (0.0, 1.2, "plaster"), (1.2, S, "pink")], [win(-2.0, 1.0, GS + 0.1, GH, **cu), win(2.6, 0.9, GS + 0.25, GH, curtain="quilt_c")])

# ---- the roof: long and low, and lower again over the bedrooms
R0, R1, RZ = 4.75, 4.35, -0.35
for u0, u1, c, r, ends in ((W - 0.45, STEP, C, R0, (True, True)), (STEP, E + 0.45, C - 0.02, R1, (False, True))):
    for z, d in ((S, 1), (N, -1)):
        h.plane((z + d * 0.65, c - 0.65 * (r - c) / abs(z - RZ)), (RZ, r), u0, u1, "x", 0.14, "roof", True, "trim", ends)
    h.put("x", (u0 + u1) / 2, r + 0.14, RZ, u1 - u0, 0.07, 0.24, "roof_b")
h.peak("z", W, -1, N, S, C, C, RZ, R0, C, "wall", "wall", [])
h.peak("z", E, 1, N, S, C - 0.02, C - 0.02, RZ, R1, C - 0.03, "wall", "wall", [])
h.peak("z", STEP, 1, N, S, C, C, RZ, R0, C, "wall", "wall", [])
h.vent("z", RZ - 0.42, RZ + 0.42, C + 0.5, C + 0.95, E, 1)
h.deck(-7.35, S - 0.02, -5.95, S + 0.55, -0.4, 5.2, "brick", far=True); h.deck(-7.45, S - 0.1, -5.85, S + 0.63, 5.2, 5.32, "stone", solid=False)     # the chimney
h.turned(-6.65, S + 0.25, [(5.3, 0.14), (5.6, 0.12)], 8, "roof_b")
h.turned(1.3, -1.6, [(4.0, 0.06), (4.75, 0.06)], 6, "steel"); h.turned(2.0, 1.6, [(3.8, 0.05), (4.55, 0.05)], 6, "steel")
h.box((6.5, 4.1, -2.0), (0.7, 0.35, 0.7), h.m["steel"])                                       # an attic fan

# ---- the way in: a slab, a post, a planter that is mostly weeds
h.deck(-2.2, S, 0.9, S + 1.5, -0.4, FY - 0.02, "slab"); h.deck(-1.7, S + 1.5, 0.3, S + 1.85, -0.4, 0.14, "slab")
h.post(0.75, S + 1.3, FY - 0.02, 2.62, 0.11, "post"); h.plane((S + 1.65, 2.5), (S, 2.72), -2.4, 1.05, "x", 0.12, "roof_b", True, "trim")
h.deck(-5.8, S, -2.45, S + 0.6, -0.3, 0.42, "brick"); h.deck(-5.7, S + 0.05, -2.55, S + 0.5, 0.42, 0.46, "wood", solid=False)
for k, (x, r) in enumerate(((-5.3, 0.22), (-4.7, 0.3), (-4.0, 0.18), (-3.3, 0.27), (-2.8, 0.2))):
    h.turned(x, S + 0.28, [(0.42, r), (0.55 + r, r * 1.1), (0.7 + r, r * 0.3)], 6, "plant")
h.y = FY - 0.02
h.box((-1.95, FY + 0.12, S + 0.4), (0.3, 0.28, 0.16), h.m["quilt_b"]); h.box((0.45, FY + 0.05, S + 0.35), (0.3, 0.12, 0.5), h.m["toy"])                 # school bag, a scooter
h.beam((0.45, FY + 0.05, S + 0.55), (0.45, FY + 0.8, S + 0.62), 0.04, 0.04, h.m["steel"])

# ---- the carport on the west end: steel posts, a tin roof that falls to the back
h.deck(W - 3.9, -3.3, W, 3.3, -0.4, 0.06, "slab")
for x, z in ((W - 3.7, 3.0), (W - 3.7, -0.1), (W - 3.7, -3.1)):
    h.post(x, z, 0, 2.55 + z * 0.05, 0.1, "post")
h.slab([(W - 4.1, -3.6), (W - 4.1, 3.6), (W, 3.6), (W, -3.6)][::1], 0, 0, h.m["tin"], solid=True, bottom_y=[2.4, 2.72, 2.72, 2.4], top_y=[2.48, 2.8, 2.8, 2.48])
h.deck(W - 1.2, -2.15, W, -1.05, 0, 0.17, "slab")                                            # the step to the den's door
h.deck(W - 0.6, 2.1, W - 0.05, 3.2, 0.06, 1.0, "wood_b"); h.box((W - 0.35, 1.2, 2.4), (0.35, 0.36, 0.3), h.m["hivis"])          # a bench, his jacket and hat
h.box((W - 3.45, 0.42, -2.3), (0.5, 0.75, 0.55), h.m["plant"], solid=True); h.box((W - 2.85, 0.42, -2.3), (0.5, 0.75, 0.55), h.m["sofa"], solid=True)    # bins

# ---- the slab at the back
h.deck(0.2, N - 3.0, 4.9, N, -0.4, FY - 0.03, "slab"); h.deck(1.2, N - 3.35, 2.8, N - 3.0, -0.4, 0.13, "slab")
h.y = FY - 0.03
h.table(3.8, N - 1.7, 1.0, 1.5, "wood_b"); h.bit(3.05, N - 1.7, "e", 0, 0.42, 0, 1.4, 0.06, 0.3, "wood_b"); h.bit(4.55, N - 1.7, "e", 0, 0.42, 0, 1.4, 0.06, 0.3, "wood_b")
for x in (3.05, 4.55):
    h.box((x, FY + 0.17, N - 1.7), (0.08, 0.4, 1.1), h.m["wood_b"])
h.turned(0.65, N - 1.2, [(FY, 0.04), (FY + 0.6, 0.05), (FY + 0.62, 0.3), (FY + 0.8, 0.33), (FY + 1.0, 0.2), (FY + 1.05, 0.0)], 10, "dark", (0.5, FY, FY + 1.0))

# ---- inside
h.y = FY
D = 1.0
DN = "door_in"
h.inner("z", -7.5, N + 0.22, S - 0.22, FY, C, [(0.0, 1.3)], "panel", "plaster")
h.inner("z", -2.0, N + 0.22, S - 0.22, FY, C, [(1.0, 1.6)], "plaster", "plaster")
h.inner("z", 0.0, N + 0.22, S - 0.22, FY, C, [(-2.0, 1.1), (2.0, D, DN, 1, 1)], "plaster", "peach")
h.inner("x", 0.0, 0.06, E - 0.22, FY, C, [(3.25, 1.05), (6.0, D, DN, -1, -1)], "peach", "plaster")
h.inner("z", 4.0, N + 0.22, -0.06, FY, C, [], "peach", "mint")
h.inner("z", 2.5, 0.06, S - 0.22, FY, C, [], "mint", "sky")
h.inner("x", 1.2, 2.56, E - 0.22, FY, C, [(4.0, D, DN, -1, 1), (8.0, D, DN, 1, 1)], "plaster", "sky")
h.inner("z", 6.0, 1.26, S - 0.22, FY, C, [], "sky", "pink")
# entry: everybody's shoes
h.bit(-0.06, 0.4, "w", 0, 0.24, 0.17, 1.2, 0.46, 0.32, "wood_b", True); h.rug(-1.5, 2.2, -0.5, 3.5, "rug"); h.bulb(-1.0, 1.0, C)
h.decal("z", -0.2, 1.0, FY + 0.95, FY + 1.75, -0.06, -1, h.pic(1.2, 0.8, lambda r: coats(r, [h.colours[k] for k in ("hivis", "scrub", "quilt_b", "quilt", "quilt_c")]), "coats", density=44), 0.04)
for k in range(5):
    h.bit(-0.06, 0.4, "w", k * 0.24 - 0.48, 0.53, 0.16, 0.18, 0.1, 0.26, ("dark", "toy", "quilt_b", "white", "wood")[k])
h.shelf(-1.0, N + 0.22, "s", 1.3, 1.6, "wood_b", ("toy", "white", "quilt")); h.room("entry", -1.0, 1.2); h.room("entry, back", -1.0, -2.6)
# living room: the hearth is under the chimney
h.deck(-7.2, S - 0.6, -6.05, S - 0.22, FY, C, "brick"); h.hearth_on("x", -7.1, -6.15, FY + 0.02, FY + 1.1, S - 0.6, -1); h.box((-6.62, FY + 1.2, S - 0.66), (1.3, 0.08, 0.26), h.m["wood"])
h.sofa(-4.6, N + 0.3, "s", 2.4, "sofa"); h.sofa(-7.4, -2.4, "e", 1.0, "sofa_b"); h.telly(-3.9, S - 0.3, "n", 1.5); h.rug(-6.0, -2.4, -3.2, 0.2, "rug"); h.table(-4.6, -1.7, 1.2, 0.6, "wood_b", 0.42)
h.shelf(-2.06, -2.6, "w", 1.4, 1.2, "wood", ("quilt", "toy", "quilt_b"), 3); h.lamp(-7.1, -3.4)
for x, z, r in ((-3.4, 0.9, "toy"), (-3.9, 1.3, "quilt_b"), (-3.2, 1.5, "quilt"), (-5.2, 0.8, "toy")):
    h.box((x, FY + 0.09, z), (0.16, 0.16, 0.2), h.m[r])
h.bulb(-4.7, 0.0, C); h.room("living room", -4.8, 1.8)
# den: hers when she is on nights
h.sofa(-9.7, -0.05 + 0.8, "e", 1.5, "sofa_b"); h.table(-8.7, N + 0.6, 1.4, 0.6); h.chair(-8.7, N + 1.9, "n", "dark"); h.box((-8.6, FY + 0.95, N + 0.45), (0.55, 0.36, 0.05), h.m["dark"])
h.shelf(-7.56, 2.6, "w", 1.6, 2.0, "wood", ("quilt_b", "white", "dark", "scrub")); h.bulb(-8.7, 0.6, C); h.room("den", -8.4, -1.6)
# kitchen
h.counter(0.72, N + 0.22, "s", 1.25, sink=0.0); h.fridge(3.55, N + 0.22, "s"); h.cooker(3.94, -2.72, "w", "steel"); h.counter(3.94, -1.78, "w", 1.2); h.cupboard(3.94, -1.78, "w", 1.2)
h.table(1.5, -1.35, 1.3, 0.8, "wood_b"); h.chair(0.5, -1.35 + 0.25, "e"); h.chair(1.2, -0.5, "n"); h.chair(1.8, -2.2, "s", "toy"); h.bulb(1.6, -1.6, C); h.room("kitchen", 2.6, -2.4)
# bathroom
h.bath(2.44, 2.9, "w", 1.6); h.toilet(0.45 + 0.55, S - 0.22, "n"); h.basin(1.8, 0.06, "s"); h.rug(0.7, 1.4, 1.5, 2.4, "quilt"); h.bulb(1.2, 2.0, C); h.room("bathroom", 1.1, 1.9)
# the corridor and the bedrooms
h.bulb(5.0, 0.6, C); h.chest(E - 0.22, 0.6, "w", 0.8, 0.9, 0.35); h.room("corridor", 4.9, 0.6); h.room("corridor, end", 8.6, 0.6)
h.bed(7.6, N + 0.22, "s", 1.6, "scrub"); h.chest(6.4, N + 0.22, "s", 0.45, 0.55, 0.4); h.chest(8.8, N + 0.22, "s", 0.45, 0.55, 0.4); h.wardrobe(4.06, -2.0, "e", 1.6); h.chest(8.8, -0.06, "n", 1.1, 0.8)
h.rug(6.6, -1.75, 8.7, -0.9, "curtain"); h.lamp(4.5, -3.4); h.bulb(7.0, -2.0, C); h.room("bedroom 1", 5.6, -1.6)
h.bed(2.56 + 0.5, S - 0.22, "n", 0.9, "quilt", length=1.8); h.bit(3.06, S - 0.22, "n", 0, 1.55, 0.95, 0.9, 0.12, 1.8, "wood_b"); h.bit(3.06, S - 0.22, "n", 0, 1.68, 0.95, 0.86, 0.14, 1.7, "quilt_b")   # bunks: two of them share
for u in (-0.42, 0.42):
    for v in (0.06, 1.84):
        h.bit(3.06, S - 0.22, "n", u, 0.95, v, 0.06, 1.9, 0.06, "wood_b")
h.chest(5.94, 3.2, "w", 0.9, 0.9, 0.4, "wood_b"); h.rug(3.8, 2.2, 5.2, 3.3, "toy"); h.bulb(4.4, 2.5, C); h.room("bedroom 2", 4.4, 2.5)
h.bed(E - 0.22 - 0.55, S - 0.22, "n", 0.95, "quilt_c", length=1.9); h.table(6.7, S - 0.55, 1.1, 0.55, "wood_b"); h.chair(6.9, S - 1.55, "s", "white"); h.wardrobe(6.06, 1.95, "e", 0.9, mat="white"); h.rug(7.3, 2.1, 8.5, 3.0, "pink")
h.bulb(7.9, 2.5, C); h.room("bedroom 3", 7.8, 2.4)

h.start = (2.0, 9.0)
h.eyes = [(4.0, 1.7, 13.0, -2.0, 1.6, 3.0), (-14.5, 1.7, -11, -3, 1.8, -2), (-2.6, 1.9, -3.2, -6.6, 1.2, 3.4), (3.5, 1.9, -0.6, 0.8, 1.2, -3.8), (-7.9, 1.9, 3.4, -9.6, 1.2, -2.5), (0.5, 1.9, 0.5, 2.0, 1.1, 3.6), (5.6, 1.9, 1.7, 3.0, 1.2, 3.4), (5.0, 1.9, -0.5, 8.0, 1.1, -3.4)]
h.done("Sawmill Lane 2, the long low house: 20 x 8 m of rooms on one floor (24.6 x 12.4 m with the carport and slabs), tan brick to the "
       "sills and green-grey boards over it, a low roof that steps down over the bedrooms, a brick chimney up the front, a tin carport on "
       "the west end. Every room walkable: entry, living room, den, kitchen, bathroom, corridor, three bedrooms; doors at the front, the "
       "kitchen and the den. Floor 0.30. Zero in the middle of the walls on the ground, front to +z.",
       shots=(("front", -24, 14), ("back", 156, 14)), middle=(-1.5, 0, 1.6))
