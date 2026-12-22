"""Sawmill Lane, house 3: the cabin. A retired river pilot lives here alone. Original design; the plan is
docs/towns/oxgate_town.md's ("One lane in full").

Run with:  python3 art/build.py oxgate_sawmill_cabin
Writes mods/base/models/oxgate_sawmill_cabin.glb and its record to art/data/.

8 x 9 m: dark board-and-batten under one steep roof whose ridge runs front to back and sits west of the middle,
so the east slope comes down lower. He put a pilot's window up in the front gable and an iron stove pipe through
the roof. A stone chimney he never finished stops at the eaves. A small porch covers the door only; the
woodpile leans on the east wall and the rowing boat lies upside down on two trestles by the west one.

Walk-in, every room: the one big room, the kitchen, the bathroom, and a loft up a steep open stair, which
runs round two sides of the big room under the roof. Floors at 0.45 and 3.05; doors 1.0 m wide or more and 2.12 high.

Measured the game's way (art/lib/oc_game.py): x east, y up, z south; the front to +z. Zero on the ground in the
middle of the cabin's walls.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
sys.dont_write_bytecode = True
from oc_home_lane import Home, door, win

COLOURS = {
    "wall": "#5d4a3a", "batten": "#4c3c30", "trim": "#a8412f", "trim_in": "#8a6a48", "pine": "#c39a68", "pine_b": "#b38a5a", "stone": "#8d887e", "stone_b": "#76716a",
    "roof": "#4f5d50", "roof_rib": "#425045", "door_f": "#2f5570", "door_in": "#a07a4e", "glass": "#26323a", "floor": "#8a6240", "floor_b": "#9b7350", "lino": "#7f8f8a",
    "deck": "#8c7f6c", "wood": "#5f4632", "wood_b": "#94704a", "cabinet": "#53717c", "white": "#e9e8e0", "steel": "#9ca1a3", "dark": "#232426", "sofa": "#6b4438",
    "quilt": "#33526e", "rug": "#8a3f36", "rug_b": "#40566a", "curtain": "#c9bd98", "shade": "#f0dfb0", "log": "#84684a", "log_end": "#c4a272", "boat": "#e4dfcf", "boat_b": "#2f6a5c",
    "brass": "#b8934a", "chart": "#d8d3b4", "rope": "#c0a878",
}
h = Home("oxgate_sawmill_cabin", COLOURS)
W, E, N, S = -4.0, 4.0, -4.5, 4.5
FY, UP, C1 = 0.45, 3.05, 2.85
EW, EE = 4.35, 3.15                                         # the eaves: west higher, east lower
RX, RY = -0.75, 6.75
IW = -1.5                                                   # the plan's inner wall: rooms behind it (z)
h.deck(W - 0.05, N - 0.05, E + 0.05, S + 0.05, -0.6, FY, "stone_b")
h.floor(W + 0.1, IW, E - 0.1, S - 0.1, FY, "floor"); h.floor(W + 0.1, N + 0.1, 1.0, IW, FY, "lino"); h.floor(1.0, N + 0.1, E - 0.1, IW, FY, "stone")


def battens(along, face, out, a, b, y0, top_at, holes, step=0.42):
    """Upright strips over the boards' joints, stopped at the windows."""
    n = int((b - a) / step)
    for k in range(n + 1):
        u = a + 0.05 + k * (b - a - 0.1) / n
        y, top = y0, top_at(u)
        for o in sorted([o for o in holes if abs(u - o["mid"]) < o["w"] / 2 + 0.13], key=lambda o: o["y0"]) + [None]:
            y1 = min(top, o["y0"] - 0.08) if o else top
            if y1 - y > 0.06:
                h.put(along, u, (y + y1) / 2, face + out * 0.012, 0.05, y1 - y, 0.024, "batten")
            y = o["y1"] + 0.13 if o else y


# ---- walls
gs, gh = FY + 0.9, FY + 2.05
front = [door(0.0, 1.05, FY, leaf="door_f", hinge=1, lite="glass"), win(-2.0, 1.3, gs - 0.15, gh, curtain="curtain", drawn=(0.2, 0.3)), win(2.5, 0.8, gs, gh, curtain="curtain", drawn=(0.3, 0.1))]
back = [door(-3.0, 1.0, FY, leaf="door_in", hinge=-1), win(-1.1, 1.1, gs + 0.2, gh), win(2.7, 0.6, gs + 0.45, gh, bars=0)]
west = [win(1.9, 1.4, gs - 0.1, gh, bars=2, curtain="curtain"), win(-2.7, 0.8, gs + 0.1, gh)]
east = [win(-0.4, 1.0, gs, gh, curtain="curtain"), win(-3.2, 0.6, gs + 0.45, gh, bars=0)]
h.shell("x", S, 1, W, E, FY, 3.0, "wall", "pine", front); h.shell("x", N, -1, W, E, FY, 3.0, "wall", "pine", back)
h.shell("z", W, -1, N + 0.22, S - 0.22, FY, EW, "wall", "pine", west); h.shell("z", E, 1, N + 0.22, S - 0.22, FY, EE, "wall", "pine", east)
gf = [win(-2.05, 1.5, UP + 0.75, UP + 1.95, bars=2, rail=False)]
gb = [win(-0.6, 1.0, UP + 0.7, UP + 1.9)]
h.peak("x", S, 1, W, E, EW, EE, RX, RY, 3.0, "wall", "pine", gf); h.peak("x", N, -1, W, E, EW, EE, RX, RY, 3.0, "wall", "pine", gb)
ht = lambda u: EW + (RY - EW) * (u - W) / (RX - W) if u <= RX else EE + (RY - EE) * (E - u) / (E - RX)
battens("x", S, 1, W, E, FY, lambda u: ht(u) - 0.04, front + gf); battens("x", N, -1, W, E, FY, lambda u: ht(u) - 0.04, back + gb)
battens("z", W, -1, N, S, FY, lambda u: EW - 0.04, west); battens("z", E, 1, N, S, FY, lambda u: EE - 0.04, east)

for x, sx in ((W, -1), (E, 1)):
    for z, sz in ((N, -1), (S, 1)):
        h.corner(x, z, sx, sz, FY, EW if sx < 0 else EE, "batten", 0.24)

# ---- the roof: green tin, both slopes seen from inside as pine
h.roof("z", N, S, W, E, EW, EE, RX, RY, "roof", over=0.55, rake=0.6, thick=0.16, edge="wood")
sw, se = (RY - EW) / (RX - W), (RY - EE) / (E - RX)
h.plane((W + 0.2, EW + sw * 0.2 - 0.02), (RX, RY - 0.02), N + 0.2, S - 0.2, "z", 0.018, "pine_b", False)
h.plane((E - 0.2, EE + se * 0.2 - 0.02), (RX, RY - 0.02), N + 0.2, S - 0.2, "z", 0.018, "pine_b", False)
for k in range(21):
    z = N - 0.5 + k * 0.5
    h.beam((W - 0.5, EW - sw * 0.5 + 0.175, z), (RX, RY + 0.175, z), 0.04, 0.04, h.m["roof_rib"]); h.beam((E + 0.5, EE - se * 0.5 + 0.175, z), (RX, RY + 0.175, z), 0.04, 0.04, h.m["roof_rib"])

# ---- the porch over the door, off the middle
h.deck(-1.0, S, 1.9, S + 1.7, -0.4, FY - 0.02, "deck"); h.steps("z", 0.0, S + 1.7, 1, 1.5, FY - 0.02, 2, "deck")
for x in (-0.9, 1.8):
    h.turned(x, S + 1.55, [(FY - 0.05, 0.085), (2.62, 0.07)], 7, "log", (0.15, FY, 2.6))
h.plane((S + 2.0, 2.55), (S, 3.05), -1.25, 2.15, "x", 0.1, "roof", True, "wood")
h.rail((1.8, S + 1.55), (1.8, S + 0.05), FY, "log", gap=0.3, bars=0.05)
h.y = FY - 0.02
h.chair(1.25, S + 0.35, "s", "wood_b")
h.turned(-0.8, S + 0.2, [(2.0, 0.03), (2.05, 0.13), (2.2, 0.1), (2.28, 0.03)], 8, "brass")                    # the bell off his last boat
h.box((-0.8, 2.3, S + 0.12), (0.05, 0.05, 0.26), h.m["dark"])

# ---- the chimney he never finished, on the west side; the woodpile; the boat
h.deck(W - 0.75, 0.2, W, 1.1, -0.5, 1.9, "stone"); h.deck(W - 0.65, 0.3, W, 0.95, 1.9, 3.3, "stone_b"); h.deck(W - 0.6, 0.35, W - 0.2, 0.7, 3.3, 3.55, "stone")
for k, (dx, dz) in enumerate(((-1.3, 0.1), (-1.15, 0.75), (-1.6, 0.6))):
    h.box((W + dx, 0.1, dz), (0.36, 0.26, 0.3), h.m["stone" if k % 2 else "stone_b"], solid=True)
for r in range(6):
    for k in range(13 - r):
        z = -2.9 + 0.24 * k + 0.12 * r
        h.box((E + 0.42, 0.1 + r * 0.19, z), (0.56, 0.17, 0.2), h.m["log"], faces={"left": h.m["log_end" if (k * 3 + r) % 4 else "log"]})
h.hit((E + 0.42, 0.5, -1.5), (0.56, 1.1, 3.0))
h.plane((E + 0.95, 1.45), (E, 1.8), -3.1, 0.2, "z", 0.05, "roof_rib", True, None)
for z in (-3.0, 0.1):
    h.post(E + 0.82, z, -0.3, 1.45, 0.08, "wood_b")
bx, bz = W - 2.1, 0.0                                       # keel up on two trestles
rings = [(-2.0, 0.12, 0.30), (-1.3, 0.48, 0.42), (-0.2, 0.62, 0.48), (0.9, 0.58, 0.46), (1.6, 0.46, 0.40)]
for (z0, w0, k0), (z1, w1, k1) in zip(rings, rings[1:]):
    for s in (-1, 1):
        q = [(bx, bz + z0), (bx + s * w0, bz + z0), (bx + s * w1, bz + z1), (bx, bz + z1)]
        ys = [0.62 + k0, 0.62, 0.62, 0.62 + k1]
        q, ys = (q, ys) if s < 0 else (q[::-1], ys[::-1])
        h.slab(q, 0, 0, h.m["boat"], solid=True, bottom_y=[y - 0.05 for y in ys], top_y=ys)
    h.beam((bx, 0.65 + k0, bz + z0), (bx, 0.65 + k1, bz + z1), 0.06, 0.08, h.m["boat_b"])
    for s in (-1, 1):
        h.beam((bx + s * w0, 0.6, bz + z0), (bx + s * w1, 0.6, bz + z1), 0.06, 0.09, h.m["boat_b"])
for z in (-1.2, 1.1):
    h.deck(bx - 0.7, z - 0.05, bx + 0.7, z + 0.05, 0.46, 0.55, "wood_b")
    for s in (-1, 1):
        h.beam((bx + s * 0.55, 0.5, z), (bx + s * 0.62, -0.05, z + 0.22), 0.07, 0.07, h.m["wood_b"]); h.beam((bx + s * 0.55, 0.5, z), (bx + s * 0.62, -0.05, z - 0.22), 0.07, 0.07, h.m["wood_b"])
h.beam((bx + 0.95, 0.03, bz - 1.4), (bx + 0.95, 0.05, bz + 1.0), 0.07, 0.05, h.m["log_end"]); h.box((bx + 0.95, 0.05, bz + 1.25), (0.16, 0.04, 0.6), h.m["log_end"])   # an oar
h.deck(-3.7, N - 1.0, -2.3, N, -0.4, FY - 0.04, "stone"); h.steps("z", -3.0, N - 1.0, -1, 1.2, FY - 0.04, 2, "stone_b")

# ---- inside, down
h.y = FY
h.inner("x", IW, W + 0.22, E - 0.22, FY, C1, [(-2.0, 1.1), (2.3, 1.0, "door_in", 1, -1)], "pine_b", "pine_b"); h.inner("z", 1.0, N + 0.22, IW - 0.06, FY, C1, [], "pine_b", "pine_b")
# the loft's floor: over the back rooms, and a strip down the west side to the pilot's window; the rest is open to the roof
LZ, LX, FOOT = 0.5, -1.2, 1.8                               # the loft's front edge, the strip's edge, the stair's foot (it climbs west)
h.deck(W + 0.2, N + 0.2, E - 0.2, LZ, C1, UP, "pine_b", faces={"top": "floor_b"}); h.deck(W + 0.2, LZ, LX, S - 0.2, C1, UP, "pine_b", faces={"top": "floor_b"})
for z in (-0.6, 0.42):
    h.box((0, C1 - 0.09, z), (E - W - 0.44, 0.2, 0.14), h.m["wood"])
h.box((LX - 0.08, C1 - 0.09, 2.5), (0.14, 0.2, 3.6), h.m["wood"])
for x, z in ((2.6, 0.42), (LX - 0.08, 2.6)):
    h.turned(x, z, [(FY, 0.1), (C1 - 0.1, 0.09)], 8, "log", (0.18, FY, C1))
h.stairs("x", LZ + 0.52, 0.95, FOOT, LX, FY, UP, 13, "wood_b", open_under=True)
h.beam((FOOT, FY + 0.02, LZ + 1.02), (LX, UP - 0.08, LZ + 1.02), 0.05, 0.26, h.m["wood"]); h.beam((FOOT, FY + 0.02, LZ + 0.04), (LX, UP - 0.08, LZ + 0.04), 0.05, 0.26, h.m["wood"])
h.rail((FOOT, LZ + 1.02), (LX, LZ + 1.02), FY, "wood", yb=UP, gap=0.3)
h.rail((LX, LZ - 0.04), (2.75, LZ - 0.04), UP, "wood", gap=0.24); h.rail((LX - 0.03, LZ + 1.04), (LX - 0.03, S - 0.22), UP, "wood", gap=0.24)
for x, z, y in ((FOOT, LZ + 1.02, FY), (LX - 0.03, LZ + 1.04, UP), (LX, LZ - 0.04, UP)):
    h.post(x, z, y, y + 1.05, 0.09, "wood")

# the big room: a stove, a chart table, one good chair and a bad sofa
h.deck(2.75, 2.55, 3.72, 3.85, FY, FY + 0.06, "stone")
h.box((3.25, FY + 0.45, 3.2), (0.55, 0.55, 0.7), h.m["dark"], solid=True); h.box((2.965, FY + 0.45, 3.2), (0.02, 0.3, 0.4), h.m["trim"])
for dx, dz in ((-0.2, -0.28), (0.2, -0.28), (-0.2, 0.28), (0.2, 0.28)):
    h.box((3.25 + dx, FY + 0.12, 3.2 + dz), (0.06, 0.16, 0.06), h.m["dark"])
h.turned(3.3, 3.2, [(FY + 0.7, 0.08), (4.75, 0.08)], 8, "dark"); h.turned(3.3, 3.2, [(3.9, 0.13), (4.9, 0.13), (4.95, 0.2), (5.05, 0.2), (5.15, 0.02)], 8, "steel")
h.turned(3.35, 2.95 - 0.6, [(FY, 0.16), (FY + 0.35, 0.19)], 8, "brass", (0.34, FY, FY + 0.35)); h.box((3.35, FY + 0.38, 2.35), (0.3, 0.12, 0.14), h.m["log"])
h.sofa(E - 0.24, -0.1 - 0.15, "w", 1.7, "sofa"); h.rug(1.3, -1.1, 2.9, 0.3, "rug_b")
h.table(W + 0.62, 2.0, 0.75, 1.5, "wood"); h.box((W + 0.62, FY + 0.775, 2.0), (0.6, 0.012, 1.1), h.m["chart"]); h.box((W + 0.6, FY + 0.82, 1.6), (0.12, 0.07, 0.12), h.m["brass"])
h.chair(W + 1.5, 2.1, "w", "wood_b"); h.shelf(W + 0.22, -0.55, "e", 1.3, 2.0, "wood", ("rug", "quilt", "chart", "dark"))
h.sofa(-1.9, S - 0.26, "n", 0.95, "quilt"); h.lamp(-2.7, S - 0.5); h.rug(-2.4, 1.9, -1.4, 3.4, "rug")
h.box((-1.15, FY + 0.32, -1.36), (0.9, 0.62, 0.16), h.m["wood_b"], solid=True); h.box((-0.9, FY + 1.6, -1.42), (1.0, 0.5, 0.02), h.m["chart"]); h.box((0.9, FY + 1.6, -1.42), (0.7, 0.7, 0.04), h.m["boat_b"]); h.box((0.9, FY + 1.6, -1.39), (0.4, 0.4, 0.03), h.m["brass"])     # the river on the wall, a boat's name board turned round
h.bulb(0.6, -0.5, C1); h.room("big room", 1.0, 3.3); h.room("under the loft", 0.6, -0.5); h.room("chart table", -2.0, 2.6)
# kitchen
h.counter(-1.0, N + 0.22, "s", 2.0, sink=-0.1); h.cooker(0.4, N + 0.22, "s"); h.fridge(0.94, -2.5, "w"); h.cupboard(0.45, N + 0.22, "s", 0.9)
h.table(W + 0.62, -2.35, 0.75, 0.75, "wood_b"); h.chair(W + 0.62, -3.35, "s", "wood_b"); h.bulb(-1.6, -3.0, C1); h.room("kitchen", -1.3, -2.9)
# bathroom
h.deck(E - 1.15, N + 0.22, E - 0.22, N + 1.15, FY, FY + 0.12, "white"); h.deck(E - 1.17, N + 0.22, E - 1.13, N + 1.15, FY + 0.12, FY + 1.95, "steel")
h.toilet(1.06, -3.7, "e"); h.basin(E - 0.22, -2.3, "w"); h.bulb(2.4, -2.9, C1); h.room("bathroom", 2.3, -2.6)
# the loft: a bed made tight, a telescope at the window, a trunk
h.y = UP
h.bed(-0.6, N + 0.3, "s", 1.5, "quilt"); h.chest(-1.75, N + 0.24, "s", 0.45, 0.5, 0.4); h.box((0.9, UP + 0.24, -3.4), (0.55, 0.46, 0.95), h.m["boat_b"], solid=True); h.rug(-2.2, -1.7, 0.8, -0.4, "rug")
h.sofa(-2.95, 3.0, "e", 0.85, "sofa"); h.chest(-2.9, -1.2, "e", 1.2, 0.75)
h.turned(-1.75, 3.75, [(UP, 0.26), (UP + 0.9, 0.03), (UP + 1.0, 0.05)], 3, "wood_b"); h.beam((-1.72, UP + 1.0, 3.45), (-1.85, UP + 1.16, 4.1), 0.09, 0.09, h.m["brass"])
h.room("loft", -1.6, -0.9); h.room("loft, by the window", -1.75, 2.4)

h.done("Sawmill Lane 3, the cabin: 8 x 9 m of rooms (12.4 x 13 m with the porch, the woodpile and the boat on its trestles), dark board "
       "and batten under one steep green tin roof with its ridge west of the middle, a pilot's window in the front gable, a stove pipe, a "
       "stone chimney that was never finished. Every room walkable: the big room, kitchen, bathroom and a loft round two sides. Floors "
       "0.45 and 3.05. Zero in the middle of the walls on the ground, front to +z.",
       shots=(("front", 32, 13), ("back", 218, 13)))
