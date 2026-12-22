"""Sawmill Lane, house 6: the barn someone moved into. A sculptor lives here, and whoever is staying. Original
design; the plan is docs/towns/oxgate_town.md's ("One lane in full").

Run with:  python3 art/build.py oxgate_sawmill_barn_home
Writes mods/base/models/oxgate_sawmill_barn_home.glb and its record to art/data/.

10 x 15 m and two storeys: an old dairy barn, its red gone to rust and grey, with a bent hay-barn slope on the west
and one long straight slope on the east where half the roof was rebuilt. The big front door slides on its rail
and stands open on the workshop; a window as wide as a wall was cut over it for the gallery. A bird bent out of
steel plate stands by the door, another rides the ridge, and the next one is half made on the bench.

Walk-in, every room: down, the workshop, the kitchen, the stairs' hall and the washroom; up, the gallery, a
bedroom, a bathroom and the landing. The stairs start in the workshop, on its east wall, and come up in the
landing (the drawing has them inside the hall, where a straight flight does not fit). Floors at 0.20 and 3.50;
doors 1.0 m wide or more and 2.12 high, the front one 2.7 by 2.7.

Measured the game's way (art/lib/oc_game.py): x east, y up, z south; the front to +z. Zero on the ground in the
middle of the barn's walls.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
sys.dont_write_bytecode = True
from oc_painter_homes import PaintedLane as Home, lane_door as door, lane_win as win, leaf

COLOURS = {
    "wall": "#8a4536", "wall_b": "#8c7e70", "trim": "#e7e0ce", "trim_in": "#c9b48e", "stone": "#8e897e", "slab": "#a09d95", "roof": "#6e6f6c", "tin": "#a2a8a6",
    "roof_rib": "#5e5f5d", "rust": "#96532f", "door_f": "#a7553f", "door_b": "#e0b23c", "door_in": "#6f8a8a", "glass": "#26323a", "plaster": "#e9e4d6", "board": "#a98b62", "board_b": "#97794f", "beam": "#5d4631",
    "floor": "#94714a", "lino": "#8b9a94", "tile": "#c9d6d2", "wood": "#65482f", "wood_b": "#a88257", "cabinet": "#c7703f", "white": "#ecece6", "steel": "#8f979b", "dark": "#26272a", "sofa": "#c0913a",
    "sofa_b": "#58707a", "quilt": "#a4483c", "quilt_b": "#e3d9bd", "rug": "#3f5a5c", "rug_b": "#a3603c", "curtain": "#d8cdb0", "shade": "#f3e3ba", "orange": "#d0662a", "blue": "#3f6f94", "clay": "#b5765a", "plant": "#4f6b45",
}
h = Home("oxgate_sawmill_barn_home", COLOURS, {"wall": ("battens", 0.5), "wall_b": ("battens", 0.5), "roof": "tin", "tin": ("seams", 0.5), "roof_rib": "tin", "stone": "rubble", "slab": "concrete", "plaster": ("room", "paint"),
         "board": ("room", "board"), "board_b": "planks", "door_f": ("boards", 0.24), "door_in": "wood", "clay": "", "blue": ""}, tint=("wall",), seed=1911, size=1024, far_tint=False)
W, E, N, S = -5.0, 5.0, -7.5, 7.5
FY, C1, UP = 0.20, 3.25, 3.50
IW, HX, BZ = -1.5, 1.0, -4.5                                # the rooms behind the workshop; the kitchen's east wall; the washroom's front
PROF = [(W, 4.60), (-3.3, 7.00), (0.6, 8.70), (E, 4.90)]     # the roof's outline: two slopes on the west, one on the east


def top(u):
    for (u0, y0), (u1, y1) in zip(PROF, PROF[1:]):
        if u <= u1:
            return y0 + (y1 - y0) * (u - u0) / (u1 - u0)
    return PROF[-1][1]


h.deck(W - 0.08, N - 0.08, E + 0.08, S + 0.08, -0.6, FY, "stone")
h.floor(W + 0.1, IW, E - 0.1, S - 0.05, FY, "slab"); h.floor(W + 0.1, N + 0.1, HX, IW, FY, "floor"); h.floor(HX, BZ, E - 0.1, IW, FY, "floor"); h.floor(HX, N + 0.1, E - 0.1, BZ, FY, "tile")
SX0, SX1, FOOT, HEAD, WELL = 3.76, 4.76, 1.2, -2.9, 0.2     # the stairs: along the east wall, up towards the back
for x0, z0, x1, z1 in ((W + 0.2, N + 0.2, SX0, S - 0.2), (SX0, N + 0.2, E - 0.2, HEAD), (SX0, WELL, E - 0.2, S - 0.2)):
    h.deck(x0, z0, x1, z1, C1, UP, "board_b", faces={"top": "floor"})
h.floor(HX, N + 0.2, E - 0.2, BZ, UP, "tile")

# ---- the walls: red boards, grey where the paint has gone, a stone foot
ls, lh = FY + 1.0, FY + 2.3
front = [door(0.0, 2.7, FY, 2.7, frame="wood"), win(3.1, 1.0, ls + 0.2, lh)]
gf = [win(0.3, 3.6, UP + 0.55, UP + 2.55, bars=4), win(0.6, 0.9, UP + 3.35, UP + 4.05, bars=1, rail=False)]
back = [win(-2.2, 1.7, ls, lh, bars=2, curtain="curtain"), win(3.2, 0.6, ls + 0.55, lh, bars=0)]
gb = [win(-1.9, 1.5, UP + 0.6, UP + 2.1, curtain="quilt"), win(2.8, 0.6, UP + 1.0, UP + 1.9, bars=0)]
west = [win(4.6, 1.6, ls, lh, bars=3), win(1.2, 1.6, ls, lh, bars=3), door(-4.5, 1.05, FY, leaf="door_b", hinge=1, lite="glass"), win(-6.3, 1.0, ls + 0.1, lh, curtain="curtain")]
west_up = [win(5.2, 1.3, UP + 0.2, UP + 0.82, rail=False), win(2.2, 1.3, UP + 0.2, UP + 0.82, rail=False), win(-4.6, 1.2, UP + 0.2, UP + 0.82, rail=False)]
east = [win(5.4, 1.4, ls, lh, bars=2), win(2.6, 0.9, ls, lh), win(-6.0, 0.7, ls + 0.4, lh, bars=0)]
east_up = [win(4.4, 1.5, UP + 0.25, UP + 0.9, bars=2, rail=False), win(-3.6, 0.8, UP + 0.3, UP + 0.9, rail=False)]
h.shell("x", S, 1, W, E, FY, UP, "wall", "board", front); h.shell("x", N, -1, W, E, FY, UP, "wall_b", [(W, HX, "plaster"), (HX, E, "plaster")], back)
for face, out, a, b, up, wh in ((W, -1, west, west_up, 4.6, "wall"), (E, 1, east, east_up, 4.9, "wall_b")):
    h.shell("z", face, out, N + 0.22, S - 0.22, FY, UP, wh, [(N, IW, "plaster"), (IW, S, "board")], a); h.shell("z", face, out, N + 0.22, S - 0.22, UP, up, wh, [(N, IW, "plaster"), (IW, S, "board")], b)
h.peak("x", S, 1, W, E, 0, 0, 0.6, 8.7, UP, "wall", "board", gf, prof=PROF); h.peak("x", N, -1, W, E, 0, 0, 0.6, 8.7, UP, "wall_b", "plaster", gb, prof=PROF)
for x, sx in ((W, -1), (E, 1)):
    for z, sz in ((N, -1), (S, 1)):
        h.corner(x, z, sx, sz, FY, 4.6 if sx < 0 else 4.9, "trim", 0.16)
for x, y, w_, hgt in ((4.2, 3.7, 0.9, 1.6), (2.05, 1.6, 0.45, 2.4)):       # boards put in later and not painted
    h.decal("x", x - w_ / 2, x + w_ / 2, y - hgt / 2, y + hgt / 2, S, 1, "wall_b", 0.01)
h.box((0, UP - 0.12, S + 0.03), (E - W, 0.2, 0.06), h.m["trim"])
# the big door, slid west along its rail, one corner patched in tin
h.box((-1.0, 3.12, S + 0.14), (5.6, 0.1, 0.1), h.m["dark"])
h.deck(-4.25, S + 0.1, -1.42, S + 0.18, FY + 0.05, 3.05, "door_f")
slide = h.pic(2.83, 2.8, lambda r: leaf(r, h.colours["door_f"], "barn"), "slide", density=46)      # its boards and braces, a corner patched in tin
h.decal("x", -4.25, -1.42, FY + 0.05, 3.05, S + 0.18, 1, slide, 0.006)
h.decal("x", -2.27, -1.53, 1.95, 2.85, S + 0.18, 1, "tin", 0.02)
h.slab([(-1.6, S), (1.6, S), (1.6, S + 1.6), (-1.6, S + 1.6)], 0, 0, h.m["slab"], solid=True, bottom_y=[-0.4] * 4, top_y=[FY, FY, 0.0, 0.0])
h.deck(W - 1.1, -5.3, W, -3.7, -0.4, FY - 0.03, "stone"); h.plane((W - 1.3, 2.6), (W, 3.05), -5.5, -3.5, "z", 0.06, "tin", True, "wood")
for z in (-5.3, -3.7):
    h.beam((W, 2.0, z), (W - 1.1, 2.6, z), 0.08, 0.08, h.m["wood"])

# ---- the roof: rusty tin on the old side, clean on the new, two panes let into it
o = 0.45
w1 = (PROF[1][1] - PROF[0][1]) / (PROF[1][0] - PROF[0][0]); e1 = (PROF[2][1] - PROF[3][1]) / (E - 0.6)
R0, R1 = N - 0.45, S + 0.75
h.plane((W - 0.12, 4.6 - w1 * 0.12), PROF[1], R0, R1, "z", 0.14, "roof", True, "trim"); h.plane((PROF[1][0], PROF[1][1]), PROF[2], R0, R1, "z", 0.14, "roof", True, None); h.plane((E + o, 4.9 - e1 * o), PROF[2], R0, R1, "z", 0.14, "tin", True, "trim")
for z in (R0 - 0.015, R1 + 0.015):
    h.beam((PROF[1][0], PROF[1][1] + 0.05, z), (PROF[2][0], PROF[2][1] + 0.05, z), 0.03, 0.22, h.m["trim"])
h.put("z", (R0 + R1) / 2, 8.85, 0.6, R1 - R0, 0.08, 0.3, "roof_rib")
for (a, ya), (b_, yb) in zip(PROF, PROF[1:]):              # boards under the tin, seen from the gallery
    d = 0.2 if a == W else 0.0
    d2 = 0.2 if b_ == E else 0.0
    sl = (yb - ya) / (b_ - a)
    h.plane((a + d, ya + sl * d - 0.02), (b_ - d2, yb - sl * d2 - 0.02), N + 0.2, S - 0.2, "z", 0.018, "board_b", False)
for z, w_, a, b_ in ((-6.2, 1.1, 0.1, 0.9), (-1.6, 1.7, 0.25, 1.0), (3.9, 1.0, 0.0, 0.7)):      # sheets on the old side gone to rust
    p, q = PROF[1], PROF[2]
    x0, x1 = p[0] + (q[0] - p[0]) * a, p[0] + (q[0] - p[0]) * b_
    y = lambda x: p[1] + (q[1] - p[1]) * (x - p[0]) / (q[0] - p[0]) + 0.155
    h.quad([(x0, y(x0), z), (x1, y(x1), z), (x1, y(x1), z + w_), (x0, y(x0), z + w_)], "rust", (0, 1, 0))
for z in (1.6, 4.4):
    for m, wd, th in (("trim", 1.3, 0.05), ("glass", 1.1, 0.08)):
        x0, x1 = 2.0 if m == "trim" else 2.1, 3.7 if m == "trim" else 3.6
        h.beam((x0, 8.7 - e1 * (x0 - 0.6) + 0.17, z), (x1, 8.7 - e1 * (x1 - 0.6) + 0.17, z), wd, th, h.m[m])
h.turned(-3.6, 3.4, [(6.2, 0.13), (8.6, 0.13), (8.62, 0.2), (8.74, 0.2), (8.8, 0.03)], 8, "steel")


def bird(x, y, z, k, wide, mat, legs=None, face=1):
    """A bird bent out of plate: a keel, a neck, two wings of three plates, a tail. face: which way along x it looks."""
    q = lambda dx, dy, dz: (x + face * dx * k, y + dy * k, z + dz * k)
    h.beam(q(-0.5, 0.0, 0), q(0.35, 0.12, 0), 0.16 * k, 0.22 * k, h.m[mat]); h.beam(q(0.3, 0.12, 0), q(0.62, 0.5, 0), 0.08 * k, 0.12 * k, h.m[mat]); h.beam(q(0.58, 0.5, 0), q(0.92, 0.44, 0), 0.05 * k, 0.08 * k, h.m["steel" if mat == "rust" else "rust"])
    h.beam(q(-0.45, 0.0, 0), q(-1.0, -0.1, 0), 0.3 * k, 0.03 * k, h.m[mat])
    for s in (-1, 1):
        for j, (dx, up_) in enumerate(((0.25, 0.75), (0.0, 0.6), (-0.25, 0.4))):
            h.beam(q(dx * 0.6, 0.1, s * 0.05), q(dx - 0.25, up_, s * wide * (1 - 0.18 * j)), 0.2 * k, 0.025 * k, h.m[mat if j != 1 else "steel"])
    if legs is not None:
        for s in (-1, 1):
            h.beam(q(0.0, -0.05, s * 0.06), (x + face * 0.1 * k, legs, z + s * 0.16 * k), 0.05 * k, 0.05 * k, h.m["steel"])


bird(3.3, 1.75, S + 1.5, 1.35, 0.95, "rust", 0.1, 1); h.deck(2.9, S + 1.0, 3.9, S + 2.0, -0.3, 0.12, "stone"); h.hit((3.3, 1.0, S + 1.5), (0.6, 1.9, 0.6))
h.box((0.6, 9.15, 5.6), (0.06, 0.7, 0.06), h.m["steel"]); bird(0.6, 9.65, 5.6, 0.8, 0.9, "rust", None, -1)

# ---- inside, down: the workshop
D, DN = 1.0, "door_in"
h.y = FY
h.inner("x", IW, W + 0.22, SX0 - 0.02, FY, C1, [(-2.0, 1.4), (2.3, D, DN, 1, -1)], "plaster", "board"); h.inner("z", HX, N + 0.22, IW - 0.06, FY, C1, [(-3.0, D, DN, -1, -1), (-6.0, D, DN, -1, 1)], "plaster", "plaster")
h.inner("x", BZ, HX + 0.06, E - 0.22, FY, C1, [], "plaster", "plaster")
h.stairs("z", (SX0 + SX1) / 2, SX1 - SX0, FOOT, HEAD, FY, UP, 18, "wood_b", side="board")
h.post(SX0 + 0.04, FOOT + 0.05, FY, FY + 1.1, 0.1, "beam"); h.rail((SX0 + 0.03, FOOT), (SX0 + 0.03, WELL + 0.1), FY, "beam", yb=FY + (UP - FY) * (FOOT - WELL - 0.1) / (FOOT - HEAD), h=0.9, gap=0.3, solid=False)
for x in (-1.75, 1.9):
    h.post(x, 3.2, FY, C1 - 0.25, 0.22, "beam")
    h.beam((x, 2.35, 3.2), (x, C1 - 0.2, 4.1), 0.12, 0.12, h.m["beam"]); h.beam((x, 2.35, 3.2), (x, C1 - 0.2, 2.3), 0.12, 0.12, h.m["beam"])
    h.box((x, C1 - 0.13, (IW + S) / 2), (0.2, 0.26, S - IW - 0.3), h.m["beam"])
h.box((0, C1 - 0.12, 3.2), (E - W - 0.44, 0.2, 0.2), h.m["beam"])
h.table(-3.7, 2.2, 1.0, 2.4, "steel", 0.86); h.box((-3.7, FY + 0.9, 2.2), (1.04, 0.06, 2.44), h.m["dark"])           # the welding bench and what is on it
bird(-3.7, FY + 1.35, 2.3, 0.62, 0.7, "steel", FY + 0.93, 1)
for z, m in ((-0.3, "orange"), (-0.62, "blue")):
    h.turned(W + 0.45, z, [(FY, 0.13), (FY + 1.25, 0.13), (FY + 1.4, 0.06), (FY + 1.5, 0.05)], 9, m, (0.28, FY, FY + 1.5))
h.shelf(W + 0.22, 6.2, "e", 1.6, 2.2, "wood_b", ("steel", "rust", "clay", "dark"))
for k in range(6):                                                                         # lengths of steel, leaning
    h.beam((E - 0.35 - 0.05 * k, FY + 0.05, 3.5 + 0.1 * k), (E - 0.27, FY + 2.0 + 0.1 * (k % 3), 3.6 + 0.12 * k), 0.05, 0.05, h.m["rust" if k % 3 else "steel"])
h.counter(3.0, S - 0.22, "n", 1.8, front="wood_b", top="wood", doors=False); h.box((2.6, FY + 1.05, S - 0.5), (0.45, 0.26, 0.3), h.m["blue"])
h.turned(0.6, 1.4, [(FY, 0.2), (FY + 0.55, 0.17), (FY + 0.56, 0.24), (FY + 0.62, 0.24)], 8, "wood", (0.4, FY, FY + 0.6)); h.box((0.6, FY + 0.72, 1.4), (0.16, 0.18, 0.46), h.m["dark"])        # an anvil on a stump
for k, (x, z) in enumerate(((-0.6, -1.1), (-0.15, -1.15), (-0.4, -1.0))):
    h.turned(x, z, [(FY + (0.42 if k == 2 else 0), 0.16), (FY + 0.2 + (0.42 if k == 2 else 0), 0.22), (FY + 0.4 + (0.42 if k == 2 else 0), 0.12)], 9, "clay")
h.bulb(-1.0, 5.2, C1 - 0.02); h.bulb(-3.4, 2.2, C1); h.room("workshop", 0.3, 5.0); h.room("workshop, back", -1.0, 0.3)
# kitchen: one long table, six chairs from six places
h.counter(-3.2, N + 0.22, "s", 2.6, sink=0.9); h.cooker(-1.2, N + 0.22, "s", "dark"); h.fridge(0.1, N + 0.22, "s", "sofa"); h.shelf(W + 0.22, -2.4, "e", 1.2, 2.0, "wood_b", ("white", "clay", "blue", "orange"))
h.table(-1.9, -4.2, 2.4, 0.95, "wood_b")
for x, z, f, m in ((-2.6, -5.2, "s", "wood"), (-1.8, -5.25, "s", "blue"), (-1.1, -5.2, "s", "white"), (-2.5, -3.2, "n", "orange"), (-1.6, -3.15, "n", "wood_b")):
    h.chair(x, z, f, m)
h.turned(-2.1, -4.2, [(FY + 0.76, 0.1), (FY + 0.8, 0.16), (FY + 0.88, 0.19)], 9, "clay"); h.bulb(-1.9, -4.2, C1); h.room("kitchen", -3.6, -4.4); h.room("kitchen, front", -2.0, -2.2)
h.bulb(2.4, -3.0, C1); h.shelf(3.0, BZ + 0.06, "s", 1.1, 1.0, "wood", ("dark", "orange", "clay"), 2); h.room("stairs' hall", 2.2, -2.8)
# washroom
h.bit(4.0, BZ - 0.06, "n", 0, 0.45, 0.32, 0.62, 0.9, 0.6, "white", True); h.toilet(E - 0.22, -6.8, "w"); h.basin(2.2, N + 0.22, "s"); h.deck(3.0, N + 0.24, 3.9, N + 1.1, FY, FY + 0.1, "white"); h.bulb(2.8, -6.0, C1); h.room("washroom", 2.2, -6.0)

# ---- inside, up
h.y = UP


def tall(along, at, a, b, doors, near, far):
    """An upstairs wall that goes up to the roof."""
    cuts = sorted({a, b} | {u for u, _ in PROF if a < u < b} | {v for d in doors for v in (d[0] - d[1] / 2, d[0] + d[1] / 2)}) if along == "x" else [a, b]
    if along == "z":
        h.inner("z", at, a, b, UP, top(at) - 0.02, doors, near, far)
        return
    for u0, u1 in zip(cuts, cuts[1:]):
        hole = any(abs((u0 + u1) / 2 - d[0]) < d[1] / 2 for d in doors)
        y0 = UP + 2.12 if hole else UP
        for z0, z1, m in ((at - 0.06, at, near), (at, at + 0.06, far)):
            h.slab([(u0, z0), (u1, z0), (u1, z1), (u0, z1)], 0, 0, h.m[m], solid=True, bottom_y=[y0] * 4, top_y=[top(u0) - 0.03, top(u1) - 0.03, top(u1) - 0.03, top(u0) - 0.03])
    for d in doors:
        h._frame("x", d[0], d[1], UP, UP + 2.12, ((at + 0.06, 1), (at - 0.06, -1)), "trim_in")
        if len(d) > 2:
            h.leaf("x", d[0] + d[3] * (d[1] / 2 - 0.02), at + d[4] * 0.06, d[4], -d[3], d[1] - 0.05, UP, 2.09, d[2])


tall("x", IW, W + 0.22, SX0 - 0.04, [(2.3, D)], "plaster", "board"); tall("z", HX, N + 0.22, IW - 0.06, [(-3.0, D, DN, -1, -1)], "plaster", "plaster"); tall("x", BZ, HX + 0.06, E - 0.22, [(2.6, D, DN, 1, -1)], "plaster", "plaster")
h.rail((SX0 - 0.02, WELL + 0.02), (SX0 - 0.02, HEAD), UP, "beam", gap=0.3); h.rail((SX0 - 0.02, WELL + 0.05), (E - 0.24, WELL + 0.05), UP, "beam", gap=0.3)
for z in (WELL + 0.05, HEAD):
    h.post(SX0 - 0.02, z, UP, UP + 1.05, 0.1, "beam")
h.room("landing", 2.4, -3.3); h.room("landing, the stairs' head", 4.2, -3.6)
# the gallery: finished birds on blocks, a sofa, a mattress for whoever is staying
for x, z, b_, k, m, f in ((-1.2, 5.9, 0.55, 0.75, "rust", 1), (2.9, 4.6, 0.8, 0.6, "steel", -1), (-3.2, 2.6, 0.35, 0.7, "dark", 1)):
    h.deck(x - 0.35, z - 0.35, x + 0.35, z + 0.35, UP, UP + b_, "white"); bird(x, UP + b_ + 0.5 * k + 0.1, z, k, 0.75, m, UP + b_, f)
h.sofa(0.4, 0.5, "s", 2.2, "sofa"); h.rug(-0.9, 1.6, 1.8, 3.6, "rug"); h.table(0.4, 2.4, 1.1, 0.6, "wood", 0.42); h.lamp(-1.1, 0.6)
h.bit(-3.0, -1.2, "s", 0, 0.12, 0.75, 1.9, 0.22, 1.2, "quilt_b", True); h.bit(-2.9, -1.2, "s", 0.1, 0.25, 0.8, 1.5, 0.06, 1.1, "quilt"); h.bit(-3.6, -1.2, "s", 0, 0.3, 0.6, 0.35, 0.12, 0.6, "white")
h.shelf(-0.3, IW + 0.06, "s", 1.5, 1.4, "wood_b", ("blue", "dark", "orange", "clay"), 3)
for z in (1.0, 4.4):                                                                       # the old tie beams, well over a head
    h.box((-0.22, UP + 2.75, z), (7.25, 0.2, 0.18), h.m["beam"])
h.room("gallery", 0.9, 4.4); h.room("gallery, by the stairs", 2.6, -0.5)
# bedroom
h.bed(-1.9, N + 0.22, "s", 1.6, "quilt"); h.chest(-0.5, N + 0.22, "s", 0.6, 0.6, 0.4); h.wardrobe(0.94, -5.2, "w", 1.3, mat="wood_b"); h.chest(-2.4, IW - 0.06, "n", 1.2, 0.85); h.rug(-3.0, -5.0, -0.6, -3.4, "rug_b")
h.lamp(-3.4, -7.0); h.room("bedroom 1", -1.4, -3.6)
# bathroom: the bath under the long slope
h.bath(E - 0.65, -5.9, "w", 1.6); h.toilet(1.06, -6.6, "e"); h.basin(2.0, N + 0.22, "s"); h.rug(2.4, -6.4, 3.4, -5.4, "blue"); h.box((1.25, UP + 0.3, BZ - 0.4), (0.3, 0.6, 0.3), h.m["clay"]); h.room("bathroom", 2.6, -5.8)

h.start = (2.0, 14.0)
h.eyes = [(-3.0, 1.7, 17.0, 0.5, 3.6, 5.0), (12, 1.7, -13, 0, 3.6, -2), (4.0, 1.8, 6.6, -3.4, 1.2, -0.6), (-3.8, 1.8, -1.9, -1.0, 1.2, -7.0), (-3.6, 5.2, 6.8, 2.0, 4.6, 0.0), (0.4, 5.2, -2.2, -3.0, 4.4, -7.0), (1.4, 5.2, -5.0, 4.4, 4.3, -6.8), (2.4, 1.9, 0.6, 4.4, 2.4, -2.0)]
h.done("Sawmill Lane 6, the barn someone moved into: 10 x 15 m of rooms on two floors (13 x 18.2 m with the overhangs, the ramp, the "
       "side step and the steel bird), red and grey boards, a bent slope on the west and a long straight one on the east, a sliding front "
       "door open on the workshop, a wide window over it for the gallery. Every room walkable: workshop, kitchen, stairs' hall, washroom; "
       "gallery, landing, bedroom, bathroom. Floors 0.20 and 3.50. Zero in the middle of the walls on the ground, front to +z.",
       shots=(("front", -30, 13), ("back", 148, 13)))
