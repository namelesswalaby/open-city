"""Sawmill Lane, house 4: the mobile home. Two brothers who fix engines live here, on ground they rent from the
widow in house 1. Original design; the plan is docs/towns/oxgate_town.md's ("One lane in full").

Run with:  python3 art/build.py oxgate_sawmill_mobile_home
Writes mods/base/models/oxgate_sawmill_mobile_home.glb and its record to art/data/.

5 x 16.5 m, its narrow end to the lane with the hitch still on it. Cream ribbed metal over a turquoise band, one
panel replaced in bare metal, tyres on the roof to hold it down in a wind. They built the deck on the east side
themselves: it joins both doors, half of it has a tin roof, and an engine hangs from the hoist at its end. One
length of the skirting is off, and you can see the blocks.

Walk-in, every room: lounge, kitchen, passage, bathroom and two bedrooms. Floor at 0.60; doors 1.0 m wide or more
and 2.12 high.

Measured the game's way (art/lib/oc_game.py): x east, y up, z south; the end by the lane to +z, the doors to +x.
Zero on the ground in the middle of the home's walls.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
sys.dont_write_bytecode = True
from oc_game import wall_pieces
from oc_home_lane import Home, door, win

COLOURS = {
    "wall": "#e3dcc6", "rib": "#cbc3ab", "band": "#5fa09c", "patch": "#a5abab", "trim": "#d9dcda", "trim_in": "#8a6c4c", "skirt": "#b9b6aa", "block": "#8f8d86", "dark": "#232528",
    "roof": "#b4b8b6", "roof_seam": "#9a9f9e", "door_f": "#6f3a30", "door_b": "#c9cdca", "door_in": "#a98a62", "glass": "#26323a", "panel": "#9a7a54", "plaster": "#e2dccb", "blue": "#a9bcc6",
    "lino": "#b7a888", "carpet": "#7a5f4a", "carpet_b": "#5f6a5e", "wood": "#6b4e35", "wood_b": "#a98457", "ply": "#c2a06c", "cabinet": "#8f6b45", "white": "#e9e8e0", "steel": "#9ca1a3",
    "sofa": "#6d6a4a", "sofa_b": "#8a4a35", "quilt": "#7b3b35", "quilt_b": "#3f5468", "rug": "#6a4437", "curtain": "#d98f4a", "shade": "#f0dfb0", "tyre": "#2b2c2e", "tin": "#9aa3a2",
    "rust": "#8f5b3c", "orange": "#d2722e", "red": "#a83a30", "engine": "#4d5b6b",
}
h = Home("oxgate_sawmill_mobile_home", COLOURS)
W, E, N, S = -2.5, 2.5, -8.25, 8.25
FY, C = 0.60, 3.00
TH = 0.16
gs, gh = FY + 0.9, FY + 2.0
BAND0, BAND1 = FY + 0.5, FY + 0.82

# ---- what it stands on: piers, a dark hollow, and the skirting round it but for one length
h.deck(W + 0.25, N + 0.25, E - 0.25, S - 0.25, -0.3, FY - 0.14, "dark"); h.deck(W, N, E, S, FY - 0.14, FY, "steel")
for x0, z0, x1, z1 in ((W, S - 0.06, E, S), (W, N, E, N + 0.06), (W, N, W + 0.06, S), (E - 0.06, N, E, -5.6), (E - 0.06, -3.4, E, S)):
    h.deck(x0, z0, x1, z1, -0.35, FY - 0.14, "skirt")
for z in (-5.0, -4.1):
    h.deck(E - 0.35, z - 0.2, E - 0.05, z + 0.2, -0.3, FY - 0.14, "block")
h.beam((E + 0.45, 0.02, -6.6), (E + 0.45, 0.02, -8.0), 0.45, 0.04, h.m["skirt"])          # the length that came off
for z in range(-7, 8, 2):
    for x, o in ((W, -1), (E, 1)):
        if not (o > 0 and -5.6 < z < -3.4):
            h.box((x + o * 0.01, 0.2, z + 0.1), (0.02, 0.5, 0.05), h.m["block"])
h.beam((-0.55, 0.42, S), (0, 0.42, S + 1.25), 0.1, 0.14, h.m["dark"]); h.beam((0.55, 0.42, S), (0, 0.42, S + 1.25), 0.1, 0.14, h.m["dark"])     # the hitch
h.box((0, 0.44, S + 1.3), (0.2, 0.18, 0.3), h.m["steel"]); h.deck(-0.2, S + 0.95, 0.2, S + 1.3, -0.1, 0.33, "block"); h.hit((0, 0.25, S + 0.6), (1.0, 0.6, 1.3))

for x0, z0, x1, z1, r in ((W, 3.25, E, S, "carpet"), (W, -0.25, E, 3.25, "lino"), (W, -4.75, -1.1, -0.25, "lino"), (-1.1, -2.55, E, -0.25, "plaster"), (-1.1, -4.75, E, -2.55, "carpet_b"), (W, N, E, -4.75, "carpet")):
    h.floor(x0 + 0.04, z0 + 0.02, x1 - 0.04, z1 - 0.02, FY, r)
h.deck(W + 0.1, N + 0.1, E - 0.1, S - 0.1, C, C + 0.08, "plaster")

# ---- the metal: ribs, the band, the patch
cu = dict(curtain="curtain", bars=0)
end_s = [win(-0.35, 2.2, gs - 0.15, gh, bars=2, rail=False, curtain="curtain", drawn=(0.18, 0.3))]
end_n = [win(0.6, 1.3, gs, gh, **cu)]
west = [win(5.9, 1.5, gs, gh, **cu), win(1.6, 1.1, gs + 0.15, gh, **cu), win(-6.6, 1.0, gs, gh, **cu)]
east = [win(7.2, 1.0, gs, gh, **cu), door(5.25, 1.05, FY, leaf="door_f", hinge=1, lite="glass"), win(2.75, 0.8, gs + 0.2, gh, **cu), door(1.25, 1.05, FY, leaf="door_b", hinge=-1),
        win(-1.4, 0.6, gs + 0.45, gh, bars=0, rail=False), win(-3.65, 1.1, gs, gh, curtain="quilt_b", drawn=(0.5, 0.5), bars=0), win(-6.3, 1.2, gs, gh, **cu)]
h.shell("x", S, 1, W, E, FY, C + 0.1, "wall", "panel", end_s, thick=TH); h.shell("x", N, -1, W, E, FY, C + 0.1, "wall", "panel", end_n, thick=TH)
rooms_w = [(N, -4.75, "panel"), (-4.75, 3.25, "plaster"), (3.25, S, "panel")]
rooms_e = [(N, -4.75, "panel"), (-4.75, -2.55, "blue"), (-2.55, 3.25, "plaster"), (3.25, S, "panel")]
h.shell("z", W, -1, N + TH, S - TH, FY, C + 0.1, "wall", rooms_w, west, thick=TH); h.shell("z", E, 1, N + TH, S - TH, FY, C + 0.1, "wall", rooms_e, east, thick=TH)
for along, face, out, a, b, holes in (("x", S, 1, W, E, end_s), ("x", N, -1, W, E, end_n), ("z", W, -1, N, S, west), ("z", E, 1, N, S, east)):
    gaps = [(o["mid"], o["w"] + 0.22, o["y0"] - 0.08, o["y1"] + 0.13) for o in holes]
    for p0, p1, q0, q1 in wall_pieces(a, b, BAND0, BAND1, [g for g in gaps if g[2] < BAND1]):
        h.put(along, (p0 + p1) / 2, (q0 + q1) / 2, face + out * 0.008, p1 - p0, q1 - q0, 0.016, "band")
    y = FY + 0.12
    while y < C:
        if not BAND0 - 0.02 < y < BAND1 + 0.02:
            for p0, p1, q0, q1 in wall_pieces(a + 0.03, b - 0.03, y - 0.01, y + 0.01, gaps):
                h.line(along, p0, p1, y, face, out, "rib", 0.028)
        y += 0.13
h.box((W - 0.02, FY + 1.2, -1.7), (0.04, 2.36, 1.25), h.m["patch"])                            # a new panel, never painted
for k in range(5):
    h.box((W - 0.045, FY + 0.25 + k * 0.48, -1.7), (0.012, 0.03, 1.2), h.m["steel"])

# ---- the roof: low and crowned, a gutter, tyres on it
for lo, hi in (((W - 0.12, C + 0.06), (0, C + 0.36)), ((E + 0.12, C + 0.06), (0, C + 0.36))):
    h.plane(lo, hi, N - 0.12, S + 0.12, "z", 0.08, "roof", True, "trim")
for z, o in ((S, 1), (N, -1)):
    for s in (-1, 1):
        d0, d1 = z - o * TH, z
        q = [(s * 2.5, d0), (0, d0), (0, d1), (s * 2.5, d1)]
        ys = [C + 0.1, C + 0.36, C + 0.36, C + 0.1]
        if sum(a[0] * c[1] - c[0] * a[1] for a, c in zip(q, q[1:] + q[:1])) < 0:
            q, ys = q[::-1], ys[::-1]
        h.slab(q, 0, 0, h.m["wall"], bottom_y=[C + 0.05] * 4, top_y=ys)
for k in range(9):
    z = N + 0.6 + k * 1.92
    for s in (-1, 1):
        h.beam((s * 2.6, C + 0.15, z), (0, C + 0.45, z), 0.06, 0.03, h.m["roof_seam"])
for x, z, r in ((-1.2, 5.9, 0.34), (0.9, 3.6, 0.31), (-0.7, 0.4, 0.34), (1.3, -2.6, 0.36), (-1.4, -4.9, 0.31), (0.4, -6.9, 0.34)):
    y = C + 0.45 - abs(x) * 0.12
    h.turned(x, z, [(y - 0.05, r * 0.6), (y - 0.05, r), (y + 0.15, r), (y + 0.15, r * 0.6), (y + 0.02, r * 0.55)], 10, "tyre")
h.turned(-0.2, 2.2, [(C + 0.3, 0.07), (C + 0.85, 0.07), (C + 0.87, 0.12), (C + 0.95, 0.02)], 8, "steel")
h.turned(1.6, -1.6, [(C + 0.2, 0.05), (C + 0.7, 0.05)], 6, "steel")
h.beam((W - 0.05, C - 0.2, 7.6), (W - 0.35, C + 0.55, 7.6), 0.05, 0.05, h.m["steel"])              # a dish, looking south
h.turned(W - 0.38, 7.68, [(C + 0.5, 0.05), (C + 0.56, 0.3), (C + 0.6, 0.38)], 10, "patch")
h.box((W - 0.22, gs + 0.22, -6.6), (0.5, 0.42, 0.66), h.m["trim"], solid=True); h.box((W - 0.48, gs + 0.22, -6.6), (0.02, 0.32, 0.56), h.m["dark"])      # a cooler in the bedroom window
for z in (3.55, 4.0):                                                                       # gas bottles
    h.turned(W - 0.3, z, [(-0.05, 0.17), (0.95, 0.17), (1.08, 0.1), (1.2, 0.07)], 10, "patch" if z < 3.8 else "orange", (0.34, 0, 1.15))

# ---- the deck they built, joining the doors
DX, DZ0, DZ1 = E + 2.3, 0.1, 6.6
h.deck(E - 0.02, DZ0, DX, DZ1, FY - 0.1, FY - 0.01, "ply")
for k in range(22):
    h.box((E + 1.16, FY - 0.004, DZ0 + 0.15 + k * 0.297), (2.26, 0.012, 0.03), h.m["wood"])
h.deck(E + 0.15, DZ0 + 0.1, DX - 0.1, DZ1 - 0.1, 0.0, FY - 0.1, "dark", solid=True)
h.box((DX - 0.04, FY - 0.17, (DZ0 + DZ1) / 2), (0.06, 0.16, DZ1 - DZ0), h.m["wood_b"])
h.steps("x", 4.9, DX, 1, 1.5, FY - 0.01, 3, "ply"); h.steps("z", E + 1.1, DZ0, -1, 1.2, FY - 0.01, 3, "wood_b")
for z in (DZ1 - 0.08, 3.9, 2.1 - 0.3):
    h.post(DX - 0.08, z, -0.1, 2.75, 0.1, "wood_b")
h.rail((DX - 0.08, 3.9), (DX - 0.08, DZ0 + 0.08), FY, "wood_b", gap=0.45, bars=0.06); h.rail((DX - 0.08, DZ1 - 0.08), (E + 0.05, DZ1 - 0.08), FY, "wood_b", gap=0.45, bars=0.06)
h.plane((DX + 0.25, 2.62), (E, 2.98), 1.5, DZ1 + 0.2, "z", 0.05, "tin", True, None)
for k in range(12):
    h.beam((DX + 0.25, 2.69, 1.6 + k * 0.45), (E, 3.05, 1.6 + k * 0.45), 0.05, 0.03, h.m["rust" if k in (2, 3, 8) else "tin"])
h.beam((DX - 0.08, 2.58, 1.55), (DX - 0.08, 2.58, DZ1 + 0.1), 0.08, 0.14, h.m["wood_b"])
h.y = FY - 0.01
h.sofa(E + 0.12, 3.35, "e", 1.7, "sofa_b"); h.box((DX - 0.5, FY + 0.2, 2.9), (0.55, 0.4, 0.4), h.m["red"], solid=True); h.box((DX - 0.5, FY + 0.42, 2.9), (0.57, 0.05, 0.42), h.m["white"])     # the sofa that was inside; a cooler
# the hoist: an engine on a chain, a drip tray, a tool chest
HX, HZ = E + 1.35, 8.6
for s in (-1, 1):
    for t in (-1, 1):
        h.beam((HX + s * 0.95, 2.35, HZ), (HX + s * 1.15, -0.05, HZ + t * 0.75), 0.08, 0.08, h.m["orange"], solid=True)
h.beam((HX - 1.1, 2.38, HZ), (HX + 1.1, 2.38, HZ), 0.1, 0.14, h.m["orange"])
h.box((HX, 1.85, HZ), (0.04, 0.95, 0.04), h.m["steel"]); h.box((HX, 1.08, HZ), (0.5, 0.5, 0.7), h.m["engine"], solid=True); h.box((HX, 1.4, HZ), (0.24, 0.16, 0.6), h.m["steel"])
h.box((HX + 0.28, 1.2, HZ), (0.16, 0.14, 0.56), h.m["rust"]); h.box((HX, 0.78, HZ + 0.02), (0.34, 0.14, 0.5), h.m["dark"]); h.turned(HX, HZ + 0.42, [(1.0, 0.16), (1.2, 0.16)], 10, "steel")
h.box((HX, 0.04, HZ), (0.7, 0.08, 0.9), h.m["dark"]); h.box((HX - 1.9, 0.45, HZ - 0.1), (0.7, 0.8, 0.45), h.m["red"], solid=True)
for k in range(4):
    h.box((HX - 1.9, 0.2 + k * 0.18, HZ + 0.13), (0.62, 0.015, 0.01), h.m["dark"])

# ---- inside
h.y = FY
DN = "door_in"
h.inner("x", 3.25, W + TH, E - TH, FY, C, [(0.0, 1.6)], "plaster", "panel", thick=0.1)
h.inner("x", -0.25, W + TH, E - TH, FY, C, [(-1.76, 1.02)], "plaster", "plaster", thick=0.1)
h.inner("z", -1.1, -4.7, -0.3, FY, C, [(-1.3, 1.0, DN, 1, 1), (-3.7, 1.0, DN, -1, 1)], "plaster", "blue", thick=0.1)
h.inner("x", -2.55, -1.05, E - TH, FY, C, [], "blue", "plaster", thick=0.1)
h.inner("x", -4.75, W + TH, E - TH, FY, C, [(-1.76, 1.02, DN, -1, -1)], "panel", "blue", thick=0.1)
# lounge
h.sofa(W + TH + 0.02, 5.8, "e", 2.2, "sofa"); h.telly(1.2, S - TH - 0.04, "n", 1.3); h.table(-0.6, 5.9, 0.6, 1.1, "wood", 0.42); h.rug(-1.2, 4.7, 0.9, 7.0, "rug"); h.lamp(W + 0.45, 7.6)
h.box((-0.6, FY + 0.48, 5.7), (0.3, 0.12, 0.24), h.m["engine"]); h.box((-0.55, FY + 0.45, 6.15), (0.22, 0.05, 0.3), h.m["white"])           # a carburettor on a newspaper
h.shelf(1.75, 3.32, "s", 0.9, 1.7, "wood", ("dark", "red", "white")); h.bulb(0, 5.7, C); h.room("lounge", 0.8, 5.4)
# kitchen
h.counter(W + TH, 1.55, "e", 2.0, sink=0.1); h.cupboard(W + TH, 2.75, "e", 0.7); h.cooker(W + TH, 2.88, "e"); h.fridge(0.55, -0.18, "s", "wood"); h.table(1.75, 2.55, 0.8, 0.8, "wood_b")
h.chair(0.85, 2.5, "e", "red"); h.box((1.7, FY + 0.84, 2.6), (0.3, 0.16, 0.2), h.m["engine"]); h.bulb(-0.3, 1.5, C); h.room("kitchen", -0.4, 1.4)
h.bulb(-1.78, -2.5, C); h.room("passage", -1.76, -2.4)
# bathroom
h.bath(1.45, -0.3, "n", 1.5); h.toilet(E - TH, -2.05, "w"); h.basin(0.75, -2.5, "s"); h.bulb(0.6, -1.4, C); h.room("bathroom", 0.0, -1.55)
# the younger one's, with the window blocked
h.bed(E - TH, -4.15, "w", 0.95, "quilt_b", length=1.9); h.shelf(1.2, -2.61, "n", 1.2, 1.2, "wood_b", ("dark", "red", "engine"), 3); h.bulb(0.4, -3.6, C); h.room("bedroom 2", -0.15, -3.5)
# the older one's
h.bed(0.6, N + TH + 0.02, "s", 1.5, "quilt"); h.wardrobe(1.7, -4.81, "n", 1.2); h.chest(W + TH, -7.4, "e", 1.0, 0.85); h.rug(-1.3, -7.4, -0.3, -5.8, "rug"); h.bulb(-0.2, -6.2, C)
h.box((-0.6, FY + 0.12, -5.1), (0.4, 0.2, 0.28), h.m["red"]); h.room("bedroom 1", -0.9, -6.2)

h.done("Sawmill Lane 4, the mobile home: 5 x 16.5 m of rooms, its narrow end and hitch to the lane (8.4 x 19 m with the deck, its steps "
       "and the engine hoist), cream ribbed metal with a turquoise band and one bare patch, tyres on the roof, a home-made deck joining both "
       "doors on the east side. Every room walkable: lounge, kitchen, passage, bathroom, two bedrooms. Floor 0.60. Zero in the middle of "
       "the walls on the ground, the lane to +z. The big shed beside it is not part of this model.",
       shots=(("front", 42, 16), ("back", 222, 16)))
