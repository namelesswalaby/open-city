"""The car dealer on the old highway (Ada's design, DEVLOG Windows 57, Part 9 step 8; the
district `out_roads`, "motels and car dealers on the old highway"; item 41).

Run with:  python art/build.py car_dealer
Writes four models to mods/base/models/ and their records to art/data/:

  car_dealer_showroom.glb  the showroom: 30 x 16 m, 7 m to the roof, a glass front to the
                    south (full height, mullions every 3 m) with an open double door, a deep
                    fascia over it carrying CARS in tubes, and at its east end a red fin
                    standing to 11.5 m with a lit stripe down it: the shape is the sign.
                    Glass down part of the west side too. Inside, a polished floor and a
                    glazed sales office in the north-east corner, its doorway open. Zero on the
                    ground at its middle; the glass front at z +8. Walked in.
  car_dealer_shed.glb  the service shed: 16 x 12 m, 6 m tall, two open bays 4.2 m wide in
                    its south face (a car drives in), the roller doors rolled up over them,
                    a low gable roof. Zero on the ground at its middle; the bays at x -4, +4.
  car_dealer_sign.glb  the pylon at the kerb: two legs, a panel 5.4 x 2.6 m at 6.8 m facing
                    east and west (along the street) with CARS in tubes on both faces and a
                    tube round its edge, a red cap. Zero on the ground between the legs.
  car_dealer_bunting.glb  five flagpoles 6.5 m tall along 28 m, a flag on each, strings of
                    pennants between them: the forecourt's edge on the street. Zero on the
                    ground at the middle pole; the row along x.

Measured the game's way (art/lib/oc_game.py): x east, y up, z south.

Roles: "wall", "band", "trim", "glass", "roof", "floor", "concrete", "dark", "metal",
"shed", "door_roll", "sign", "flag_a", "flag_b", "flag_c", "neon", "neon_edge",
"neon_stripe". Colours are here. The tubes are the roles "neon", "neon_edge" and
"neon_stripe", which the scene's core/blocks/glow.gd lights.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "wall": "#e8e8e4", "band": "#c8202c", "trim": "#d9dcde", "glass": "#2a3e4c",
    "roof": "#55585b", "floor": "#d6d3cc", "concrete": "#b4b1a9", "dark": "#1c1d20",
    "metal": "#9da3a8", "shed": "#8a929a", "door_roll": "#b9bec2", "sign": "#f4f3ee",
    "flag_a": "#d8232f", "flag_b": "#f2c230", "flag_c": "#2a5fb8",
    "neon": "#ff3040", "neon_edge": "#ffd23a", "neon_stripe": "#ffffff",
}
GLOSSY = ("glass", "neon", "neon_edge", "neon_stripe", "floor")


def start():
    oc.reset()
    return {role: oc.mat(role, colour, rough=0.3 if role in GLOSSY else 0.8)
            for role, colour in COLOURS.items()}


# Letters in tubes, strokes on a grid 4 wide and 6 tall.
LETTERS = {
    "C": [((4, 6), (0, 6)), ((0, 6), (0, 0)), ((0, 0), (4, 0))],
    "A": [((0, 0), (0, 6)), ((0, 6), (4, 6)), ((4, 6), (4, 0)), ((0, 3), (4, 3))],
    "R": [((0, 0), (0, 6)), ((0, 6), (4, 6)), ((4, 6), (4, 3)), ((4, 3), (0, 3)), ((1.5, 3), (4, 0))],
    "S": [((4, 6), (0, 6)), ((0, 6), (0, 3)), ((0, 3), (4, 3)), ((4, 3), (4, 0)), ((4, 0), (0, 0))],
}


def tubes(b, mat, word, centre, right, unit, tube=0.11):
    """`word` in tubes on a face: `centre` the word's middle (x, y, z), `right` the reader's
    right as (dx, dz) on the ground, `unit` the grid's step in metres."""
    wide = (len(word) * 4 + (len(word) - 1) * 1.5) * unit

    def at(u, v):
        a = u * unit - wide / 2
        return (centre[0] + right[0] * a, centre[1] + (v - 3) * unit, centre[2] + right[1] * a)

    for n, ch in enumerate(word):
        u0 = n * 5.5
        for (ua, va), (ub, vb) in LETTERS[ch]:
            b.beam(at(u0 + ua, va), at(u0 + ub, vb), 0.08, tube, mat)
            for uu, vv in ((ua, va), (ub, vb)):
                p = at(u0 + uu, vv)
                b.box(p, (tube, tube, tube), mat)


# ---------------------------------------------------------------------------------------
# The showroom.
SX, SZ, H = 30.0, 16.0, 7.0
T = 0.3
W, E, N, S = -SX / 2, SX / 2, -SZ / 2, SZ / 2
DOOR_X, DOOR_W, DOOR_H = 4.0, 2.4, 2.7
GLASS_TOP = 6.2
FIN_X = E - 1.5

m = start()
b = Build("car_dealer_showroom")
# The glass front: panes between mullions, a plinth, the open door.
d0, d1 = DOOR_X - DOOR_W / 2, DOOR_X + DOOR_W / 2
for x0, x1 in ((W + 0.4, d0 - 0.1), (d1 + 0.1, E - 0.4)):
    mid, wide = (x0 + x1) / 2, x1 - x0
    b.box((mid, (0.3 + GLASS_TOP) / 2, S - T / 2), (wide, GLASS_TOP - 0.3, 0.05), m["glass"])
    b.hit((mid, (0.3 + GLASS_TOP) / 2, S - T / 2), (wide, GLASS_TOP - 0.3, 0.16))
    b.box((mid, 0.15, S - T / 2), (wide, 0.3, T), m["dark"], solid=True)
b.box((DOOR_X, (DOOR_H + 0.1 + GLASS_TOP) / 2, S - T / 2), (DOOR_W + 0.2, GLASS_TOP - DOOR_H - 0.1, 0.05), m["glass"])
b.hit((DOOR_X, (DOOR_H + 0.1 + GLASS_TOP) / 2, S - T / 2), (DOOR_W + 0.2, GLASS_TOP - DOOR_H - 0.1, 0.16))
x = W + 0.2
while x <= E - 0.1:
    if not (d0 - 0.25 < x < d1 + 0.25):
        b.box((x, GLASS_TOP / 2, S - T / 2 + 0.04), (0.12, GLASS_TOP, 0.2), m["trim"], solid=True)
    x += 3.0
for side in (-1, 1):                                                     # the door's frame
    b.box((DOOR_X + side * (DOOR_W / 2 + 0.08), DOOR_H / 2, S - T / 2 + 0.04), (0.14, DOOR_H, 0.22), m["trim"], solid=True)
    b.box((DOOR_X + side * (DOOR_W / 2 - 0.25), DOOR_H / 2, S - T / 2 - 0.9), (0.04, DOOR_H - 0.1, 1.0), m["glass"])  # the leaves, swung in
b.box((DOOR_X, DOOR_H + 0.05, S - T / 2 + 0.04), (DOOR_W + 0.3, 0.12, 0.22), m["trim"], solid=True)
b.box((W + 0.15, H / 2, S - T / 2), (0.3, H, T), m["wall"], solid=True)  # the corners
b.box((E - 0.15, H / 2, S - T / 2), (0.3, H, T), m["wall"], solid=True)
# The fascia over the glass, standing proud, with CARS in tubes.
b.box((0, (GLASS_TOP + H + 0.9) / 2, S + 0.1), (SX + 0.4, H + 0.9 - GLASS_TOP, 0.5), m["band"], solid=True)
b.box((0, GLASS_TOP + 0.05, S + 0.2), (SX + 0.4, 0.1, 0.7), m["trim"])
b.box((-3.0, (GLASS_TOP + H + 0.9) / 2, S + 0.37), (5.4, 1.6, 0.06), m["sign"])         # a white panel behind the letters
tubes(b, m["neon"], "CARS", (-3.0, (GLASS_TOP + H + 0.9) / 2, S + 0.44), (1, 0), 0.22)
# The other walls; glass along the west side's front half.
b.wall("x", N + T / 2, W, E, H, m["wall"], thick=T)
b.wall("z", W + T / 2, N + T, S - T, H, m["wall"], gaps=[(3.0, 8.0, 0.6, 5.6)], thick=T)
b.box((W + T / 2, 3.1, 3.0), (0.05, 5.0, 8.0), m["glass"])
b.hit((W + T / 2, 3.1, 3.0), (0.16, 5.0, 8.0))
b.wall("z", E - T / 2, N + T, S - T, H, m["wall"], thick=T)
b.box((0, H - 0.1, 0), (SX, 0.2, SZ), m["roof"], solid=True)
for along, at, a, c in (("x", N - 0.05, W - 0.05, E + 0.05), ("z", W - 0.05, N, S), ("z", E + 0.05, N, S)):
    b.wall(along, at, a, c, H + 0.9, m["band"] if along == "x" else m["wall"], thick=0.1, bottom=H - 0.3, solid=False)
# The fin: the dealer's red tower at the east end of the front, a lit stripe down it.
b.box((FIN_X, 5.75, S - 1.2), (2.6, 11.5, 3.0), m["band"], solid=True)
b.box((FIN_X, 11.6, S - 1.2), (2.8, 0.2, 3.2), m["trim"])
b.box((FIN_X, 6.5, S + 0.34), (0.3, 8.6, 0.06), m["neon_stripe"])
b.box((FIN_X + 1.32, 6.5, S - 1.2), (0.06, 8.6, 0.3), m["neon_stripe"])
# Inside: the polished floor, a glazed sales office in the north-east corner.
b.box((0, 0.02, 0), (SX - 2 * T, 0.04, SZ - 2 * T), m["floor"])
OFF_W, OFF_D = 8.0, 5.0
b.wall("x", N + OFF_D, E - OFF_W - T, E - T, 3.0, m["wall"], gaps=[(E - OFF_W + 1.5, 1.0, 0.0, 2.2), (E - 3.5, 4.0, 1.0, 2.6)], thick=0.12)
b.box((E - 3.5, 1.8, N + OFF_D), (4.0, 1.6, 0.04), m["glass"])
b.wall("z", E - OFF_W - T, N + T, N + OFF_D, 3.0, m["wall"], thick=0.12)
b.box((E - OFF_W / 2 - T, 3.05, N + OFF_D / 2), (OFF_W, 0.1, OFF_D), m["trim"], solid=True)
b.box((-4.0, 4.2, N + T + 0.02), (10.0, 1.2, 0.04), m["band"])           # a banner on the back wall

b.done("A car dealer's showroom: 30 x 16 x 7 m, a full glass front with an open double door, a red fascia with CARS in tubes, "
       "a red fin 11.5 m tall at the east end, a glazed sales office inside. Walk-in. Zero on the ground at its middle; glass front at z +8. "
       "Solid shape: 'solid-colonly'.",
       shots=(("front", 20, 12), ("back", 200, 12)), middle=bl((0, 4.0, 0)))


# ---------------------------------------------------------------------------------------
# The service shed: two open bays to the south.
m = start()
s = Build("car_dealer_shed")
HX, HZ, HH = 16.0, 12.0, 6.0
BAY_W, BAY_H = 4.2, 4.2
hw, he, hn, hs = -HX / 2, HX / 2, -HZ / 2, HZ / 2
s.wall("x", hs - T / 2, hw, he, HH, m["shed"], gaps=[(-4.0, BAY_W, 0.0, BAY_H), (4.0, BAY_W, 0.0, BAY_H)], thick=T)
for bx in (-4.0, 4.0):
    s.box((bx, BAY_H + 0.4, hs - T - 0.35), (BAY_W + 0.2, 0.7, 0.7), m["door_roll"])      # the rolled-up door
    for side in (-1, 1):
        s.box((bx + side * (BAY_W / 2 + 0.1), BAY_H / 2, hs + 0.05), (0.2, BAY_H, 0.15), m["band"], solid=True)
    s.box((bx, BAY_H + 0.1, hs + 0.05), (BAY_W + 0.4, 0.2, 0.15), m["band"], solid=True)
s.wall("x", hn + T / 2, hw, he, HH, m["shed"], thick=T)
s.wall("z", hw + T / 2, hn + T, hs - T, HH, m["shed"], gaps=[(0.0, 1.0, 0.0, 2.1)], thick=T)
s.box((hw + T / 2, 1.05, 0.0), (0.1, 2.1, 1.0), m["dark"], solid=True)              # a shut side door
s.wall("z", he - T / 2, hn + T, hs - T, HH, m["shed"], thick=T)
s.gable((0, HH, 0), (HX + 0.5, HZ + 0.5), 1.4, m["roof"], ridge="x", ends=m["shed"])
s.box((0, 0.03, 0), (HX - 2 * T, 0.06, HZ - 2 * T), m["concrete"])
s.box((0, HH - 0.6, hs + 0.08), (6.0, 0.8, 0.06), m["band"])                       # SERVICE board (plain)
s.box((0, HH - 0.6, hs + 0.12), (5.4, 0.12, 0.02), m["sign"])
for ribs in range(9):                                                              # ribs on the sides
    z = hn + 0.6 + (HZ - 1.2) * ribs / 8
    for xx in (hw - 0.03, he + 0.03):
        s.box((xx, HH / 2, z), (0.06, HH, 0.08), m["metal"])
s.done("A car dealer's service shed: 16 x 12 x 6 m, two open bays 4.2 m wide in its south face (doors rolled up), a low gable roof. "
       "Zero on the ground at its middle; bays at x -4 and +4. Solid shape: 'solid-colonly'.",
       shots=(("front", 20, 12), ("back", 200, 12)), middle=bl((0, 3.0, 0)))


# ---------------------------------------------------------------------------------------
# The pylon sign: a panel facing east and west, CARS on both faces.
m = start()
g = Build("car_dealer_sign")
PW, PH, PD, PY = 5.4, 2.6, 0.5, 6.8
for z in (-1.6, 1.6):
    g.box((0, PY / 2, z), (0.36, PY, 0.36), m["metal"], solid=True)
    g.box((0, 0.2, z), (0.9, 0.4, 0.9), m["concrete"], solid=True)
g.box((0, PY, 0), (PD, PH, PW), m["sign"], solid=True)
g.box((0, PY + PH / 2 + 0.2, 0), (PD + 0.2, 0.4, PW + 0.2), m["band"], solid=True)
g.box((0, PY - PH / 2 - 0.1, 0), (PD + 0.1, 0.2, PW + 0.1), m["band"])
for face in (1, -1):
    x = face * (PD / 2 + 0.05)
    tubes(g, m["neon"], "CARS", (x, PY, 0), (0, -face), 0.21)
    for dy in (-PH / 2 + 0.16, PH / 2 - 0.16):
        g.box((x, PY + dy, 0), (0.08, 0.08, PW - 0.3), m["neon_edge"])
    for dz in (-PW / 2 + 0.16, PW / 2 - 0.16):
        g.box((x, PY, dz), (0.08, PH - 0.3, 0.08), m["neon_edge"])
g.done("A car dealer's pylon sign: two legs, a 5.4 x 2.6 m panel at 6.8 m facing east and west with CARS in tubes on both faces and a tube round its edge. "
       "Tube roles 'neon', 'neon_edge' glow (core/blocks/glow.gd). Zero on the ground between the legs.",
       shots=(("front", 90, 10), ("back", 270, 10)), middle=bl((0, 5.0, 0)))


# ---------------------------------------------------------------------------------------
# The bunting: five poles along x, flags on top, strings of pennants between.
m = start()
f = Build("car_dealer_bunting")
POLES = [-14.0, -7.0, 0.0, 7.0, 14.0]
PTOP = 6.5
FLAGS = [m["flag_a"], m["flag_b"], m["flag_c"]]
for i, x in enumerate(POLES):
    f.box((x, PTOP / 2, 0), (0.12, PTOP, 0.12), m["metal"], solid=True)
    f.box((x, 0.1, 0), (0.5, 0.2, 0.5), m["concrete"], solid=True)
    f.box((x + 0.75, PTOP - 0.6, 0), (1.4, 0.9, 0.03), FLAGS[i % 3])              # the flag, to the east
for i in range(len(POLES) - 1):
    xa, xb = POLES[i], POLES[i + 1]
    n = 12
    prev = None
    for j in range(n + 1):
        t = j / n
        xx = xa + (xb - xa) * t
        yy = PTOP - 0.2 - 1.2 * 4 * t * (1 - t)                                   # the string's sag
        if prev is not None:
            f.beam(prev, (xx, yy, 0), 0.02, 0.02, m["dark"])
            mx, my = (prev[0] + xx) / 2, (prev[1] + yy) / 2
            f.box((mx, my - 0.22, 0), (0.32, 0.38, 0.02), FLAGS[j % 3])            # a pennant
        prev = (xx, yy, 0)
f.done("A car dealer's bunting: five flagpoles 6.5 m tall along 28 m with a flag on each and sagging strings of pennants between. "
       "Zero on the ground at the middle pole; the row along x.",
       shots=(("front", 20, 10), ("back", 200, 10)), middle=bl((0, 4.0, 0)))
