"""Megacorp's own metro stations, dressed past the public station's shapes (the PC's item 332, Windows 190;
walaby, 2026-12-08: "I think they could just as easily land underground, and have a nice employee station
with some amenities in a lobby before ascending into the facility"). Three models, each in the station's
own space as art/metro_station.py measures it: zero on the rail's floor in the middle of the hall, +z along
the line, +x to its right, y up. The platforms' tops are at 1 m, their edges 3.32 m from the middle, their
backs at the hall's walls (10.2 m); the stairs rise on the back of the right platform from z 8 and, turned
half round, of the left one. Everything here stands on the platforms' back halves (x 6.4 m and more from
the middle), clear of the 0.9 m strip by the edge where riders wait (core/trains.gd _on_platform), of the
stairs and of the hall's own boards and benches.

  megacorp_station_dress  both stations: on each side wall the company's mark in brass and navy (1.6 m across)
                          with MEGACORP under it in brass tubes; over each platform a screen of departures
                          hung from the roof, lit on both faces; two planters of shrubs on each platform.
  megacorp_works_lobby    the works' station (Wendwater): at each platform's far end, past the train's two
                          cars, a lobby: a café (its counter, a coffee machine, cups, a lit menu, CAFE in
                          brass over it, three stools, two tables and their chairs), a small shop (shelves
                          of goods, a counter and till, SHOP over it), a bank of lockers, a bench, two
                          planters and a stand of lit shift notices, with another screen of them on the wall.
  megacorp_station_gate   both stations, at the top of each stair (placed as the stair is, and turned half
                          round for the other): the security line across the well's way in, four turnstile
                          cabinets with lit readers and glass paddles leaving three lanes 0.93 m wide, and a
                          guard's glass booth beside it with the mark on its roof.

Lit roles (the scenes' core/blocks/glow.gd): "screen_text" (the departures and notices' rows), "screen_head"
(their top rows), "menu" (the café's board), "reader" (the turnstiles' readers), "booth_light".
Colours from mods/base/brands/megacorp.json for the mark. Run: python art/build.py megacorp_station_dress
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
import oc_build as oc
from oc_game import Build, bl

with open(os.path.join(HERE, "..", "mods", "base", "brands", "megacorp.json"), encoding="utf-8") as f:
    BC = json.load(f)["colors"]

DROP = 6.1                       # art/megacorp_station.py's STATION_DROP: the stair's top
PH = 1.0                         # the platforms' top
WALL_X = 10.2                    # the hall's side wall's face
EDGE = 3.32
STAIR_X0, STAIR_X1, STAIR_Z0, SLOPE = 7.2, 10.2, 8.0, 0.5
STAIR_Z1 = STAIR_Z0 + (DROP - PH) / SLOPE
WALL = 0.3

COLOURS = {
    "mark_disc": BC["disc"], "mark_letter": BC["letter"], "brass": "#c9a24a", "navy": "#14213d",
    "stone": "#d6d0c4", "stone_dark": "#9a9488", "wood": "#7a5a3a", "wood_dark": "#4e3826", "steel": "#a7adb2",
    "glass": "#5b7a8c", "screen": "#0e1629", "screen_text": "#ffbe55", "screen_head": "#f4f3ee",
    "menu": "#fff1d0", "reader": "#5fe08a", "booth_light": "#fff4dc", "leaf": "#3f7a3a", "leaf_dark": "#2b5a2e",
    "soil": "#3a2e24", "cup": "#f2efe8", "locker": "#5d6873", "leather": "#8a5a36",
    "goods_a": "#c8382c", "goods_b": "#e0a020", "goods_c": "#2e7d4f", "goods_d": "#3a6fb0", "goods_e": "#ece6d6",
}
GLOSSY = ("brass", "glass", "screen", "mark_disc", "steel", "stone")
GOODS = ["goods_a", "goods_b", "goods_c", "goods_d", "goods_e", "navy"]


def start():
    oc.reset()
    return {role: oc.mat(role, colour, rough=0.3 if role in GLOSSY else 0.8) for role, colour in COLOURS.items()}


class Side:
    """One platform's dressing: written for the right platform (+x, its far end at -z), and turned half round
    (x and z both negated) for the left, as the scene's twin stair is."""

    def __init__(self, b, s):
        self.b, self.s = b, s

    def p(self, x, y, z):
        return (self.s * x, y, self.s * z)

    def box(self, c, size, mat, solid=False):
        self.b.box(self.p(*c), size, mat, solid=solid)

    def beam(self, a, z, w, h, mat):
        self.b.beam(self.p(*a), self.p(*z), w, h, mat)

    def disc(self, c, r, depth, mat, axis="y", sides=12):
        self.b.seen.disc(bl(self.p(*c)), r, depth, mat, axis={"x": "x", "y": "z", "z": "y"}[axis], sides=sides)


def mark(sd, m, x, y, z, r):
    """The Megacorp mark on the right side wall (facing -x into the hall): a navy disc, a brass ring, a white M."""
    sd.disc((x - 0.04, y, z), r, 0.08, m["mark_disc"], axis="x", sides=24)
    t = r * 0.07
    rr = r * 0.86
    pts = [(x - 0.1, y + rr * math.sin(2 * math.pi * i / 24), z + rr * math.cos(2 * math.pi * i / 24)) for i in range(25)]
    for a, c in zip(pts, pts[1:]):
        sd.beam(a, c, t, t, m["brass"])
    t = r * 0.11
    w, h = r * 0.42, r * 0.40
    # the reader faces +x (the wall faces -x), so the reader's right is +z (for the right platform)
    strokes = [(-w, -h), (-w, h), (0.0, -h * 0.15), (w, h), (w, -h)]
    for (ua, va), (ub, vb) in zip(strokes, strokes[1:]):
        sd.beam((x - 0.11, y + va, z + ua), (x - 0.11, y + vb, z + ub), t, t, m["mark_letter"])
    for u, v in strokes:
        sd.box((x - 0.11, y + v, z + u), (t, t, t), m["mark_letter"])


LETTERS = {
    "M": [((0, 0), (0, 6)), ((0, 6), (2, 3)), ((2, 3), (4, 6)), ((4, 6), (4, 0))],
    "E": [((4, 6), (0, 6)), ((0, 6), (0, 0)), ((0, 0), (4, 0)), ((0, 3), (3, 3))],
    "G": [((4, 6), (0, 6)), ((0, 6), (0, 0)), ((0, 0), (4, 0)), ((4, 0), (4, 3)), ((4, 3), (2, 3))],
    "A": [((0, 0), (0, 6)), ((0, 6), (4, 6)), ((4, 6), (4, 0)), ((0, 3), (4, 3))],
    "C": [((4, 6), (0, 6)), ((0, 6), (0, 0)), ((0, 0), (4, 0))],
    "O": [((0, 0), (0, 6)), ((0, 6), (4, 6)), ((4, 6), (4, 0)), ((4, 0), (0, 0))],
    "R": [((0, 0), (0, 6)), ((0, 6), (4, 6)), ((4, 6), (4, 3)), ((4, 3), (0, 3)), ((1.5, 3), (4, 0))],
    "P": [((0, 0), (0, 6)), ((0, 6), (4, 6)), ((4, 6), (4, 3)), ((4, 3), (0, 3))],
    "F": [((0, 0), (0, 6)), ((0, 6), (4, 6)), ((0, 3), (3, 3))],
    "S": [((4, 6), (0, 6)), ((0, 6), (0, 3)), ((0, 3), (4, 3)), ((4, 3), (4, 0)), ((4, 0), (0, 0))],
    "H": [((0, 0), (0, 6)), ((4, 0), (4, 6)), ((0, 3), (4, 3))],
}


def word(sd, mat, text, x, y, z, unit, tube=0.05):
    """`text` in tubes on a face of the right side facing -x (the reader faces +x: their right is +z), its middle at (x, y, z)."""
    wide = (len(text) * 4 + (len(text) - 1) * 1.5) * unit
    for n, ch in enumerate(text):
        u0 = n * 5.5
        for (ua, va), (ub, vb) in LETTERS[ch]:
            a = (x, y + (va - 3) * unit, z + ((u0 + ua) * unit - wide / 2))
            c = (x, y + (vb - 3) * unit, z + ((u0 + ub) * unit - wide / 2))
            sd.beam(a, c, tube, tube, mat)
            sd.box(a, (tube, tube, tube), mat)
            sd.box(c, (tube, tube, tube), mat)


def screen_rows(sd, m, x0, x1, y_top, z_face, rows, head=True):
    """Lit rows on a screen's face lying across x at z = z_face: a white top row, then amber rows of
    differing length (the departures or the notices; the game draws no words on them)."""
    w = x1 - x0
    y = y_top - 0.1
    if head:
        sd.box(((x0 + x1) / 2, y, z_face), (w * 0.8, 0.07, 0.01), m["screen_head"])
        y -= 0.14
    for i in range(rows):
        frac = (0.85, 0.6, 0.75, 0.5, 0.7, 0.55)[i % 6]
        sd.box((x0 + 0.06 + w * frac * 0.45, y, z_face), (w * frac * 0.9, 0.05, 0.01), m["screen_text"])
        y -= 0.11


def planter(sd, m, x, z, size=0.8):
    sd.box((x, PH + 0.3, z), (size, 0.6, size), m["stone"], solid=True)
    sd.box((x, PH + 0.61, z), (size + 0.04, 0.04, size + 0.04), m["brass"])
    sd.box((x, PH + 0.6, z), (size - 0.1, 0.02, size - 0.1), m["soil"])
    sd.box((x, PH + 0.85, z), (0.06, 0.5, 0.06), m["wood_dark"])
    for i, (dx, dy, dz, k) in enumerate(((0, 1.15, 0, 0.62), (0.18, 1.35, -0.1, 0.42), (-0.15, 1.4, 0.14, 0.4), (0.02, 1.62, 0.02, 0.34))):
        sd.box((x + dx, PH + dy, z + dz), (k, k * 0.8, k), m["leaf" if i % 2 == 0 else "leaf_dark"])


def bench(sd, m, x, z, length=1.8):
    sd.box((x, PH + 0.45, z), (0.5, 0.07, length), m["wood"], solid=True)
    for dz in (-length / 2 + 0.2, length / 2 - 0.2):
        sd.box((x, PH + 0.21, z + dz), (0.45, 0.42, 0.06), m["brass"])


# ---------------------------------------------------------------------------------------
# Both stations: the mark, the departures, planters.
m = start()
d = Build("megacorp_station_dress")
for s in (1, -1):
    sd = Side(d, s)
    # the mark on the side wall between the board (z -20) and the bench (z -6), MEGACORP under it
    mark(sd, m, WALL_X, PH + 2.9, -12.5, 0.8)
    word(sd, m["brass"], "MEGACORP", WALL_X - 0.08, PH + 1.75, -12.5, 0.055, tube=0.045)
    # a screen of departures hung over the platform, lit on both faces (seen from either way along it)
    sx0, sx1, sz, sy = EDGE + 1.6, EDGE + 3.6, -14.0, PH + 2.9
    sd.box(((sx0 + sx1) / 2, sy, sz), (sx1 - sx0 + 0.08, 0.78, 0.14), m["brass"])
    sd.box(((sx0 + sx1) / 2, sy, sz), (sx1 - sx0, 0.7, 0.16), m["screen"])
    for face in (-1, 1):
        screen_rows(sd, m, sx0 + 0.05, sx1 - 0.05, sy + 0.35, sz + face * 0.085, 4)
    for hx in (sx0 + 0.2, sx1 - 0.2):
        sd.box((hx, (sy + 0.39 + 4.9) / 2, sz), (0.03, 4.9 - sy - 0.39, 0.03), m["brass"])
    # two planters against the wall, clear of the bench (z -6) and the stair's foot (z 8)
    planter(sd, m, WALL_X - 0.6, -16.5)
    planter(sd, m, WALL_X - 0.6, -2.0)
d.done("Megacorp's stations dressed (item 332): the mark in brass and navy on each side wall with MEGACORP under it, "
       "a screen of departures hung over each platform, two planters a platform. In the station's space, as art/metro_station.py's.",
       shots=(("front", 30, 25), ("back", 210, 25)), middle=bl((0, 2.5, 0)))


# ---------------------------------------------------------------------------------------
# The works' station: the lobby at each platform's far end, past the train (two cars of 19.5 m: z -20 .. 20).
m = start()
w = Build("megacorp_works_lobby")
for s in (1, -1):
    sd = Side(w, s)
    # -- the café, z -33.6 .. -29.8, against the wall
    cz0, cz1 = -33.6, -29.8
    cmid = (cz0 + cz1) / 2
    sd.box((9.55, PH + 0.5, cmid), (0.7, 1.0, cz1 - cz0), m["wood"], solid=True)
    sd.box((9.5, PH + 1.03, cmid), (0.84, 0.06, cz1 - cz0 + 0.1), m["navy"])
    sd.box((9.12, PH + 0.15, cmid), (0.04, 0.04, cz1 - cz0), m["brass"])
    sd.box((9.75, PH + 1.3, cz0 + 0.6), (0.45, 0.5, 0.55), m["steel"])                 # the coffee machine
    sd.box((9.52, PH + 1.38, cz0 + 0.6), (0.02, 0.12, 0.3), m["reader"])
    for i in range(5):
        sd.disc((9.4, PH + 1.11, cz0 + 1.3 + i * 0.18), 0.04, 0.1, m["cup"], sides=8)
    sd.box((WALL_X - 0.04, PH + 2.35, cmid + 0.6), (0.06, 0.8, 1.6), m["brass"])         # the menu, lit
    sd.box((WALL_X - 0.08, PH + 2.35, cmid + 0.6), (0.02, 0.7, 1.5), m["menu"])
    for i in range(5):                                                                   # the menu's lines, dark on the glow
        sd.box((WALL_X - 0.095, PH + 2.6 - i * 0.12, cmid + 0.6 - (0.2 if i % 2 else 0.0)), (0.01, 0.04, 1.0 - (0.4 if i % 2 else 0.0)), m["wood_dark"])
    sd.box((WALL_X - 0.04, PH + 2.35, cmid - 1.0), (0.04, 0.8, 1.0), m["wood_dark"])     # a back shelf of cups
    sd.box((WALL_X - 0.15, PH + 2.1, cmid - 1.0), (0.22, 0.03, 0.95), m["wood"])
    for i in range(4):
        sd.disc((WALL_X - 0.15, PH + 2.17, cmid - 1.35 + i * 0.23), 0.045, 0.11, m["cup"], sides=8)
    sd.box((9.1, PH + 3.25, cmid), (2.2, 0.5, cz1 - cz0 + 0.2), m["navy"])              # the fascia, CAFE in brass
    word(sd, m["brass"], "CAFE", 7.98, PH + 3.25, cmid, 0.05, tube=0.04)
    for i in range(3):
        z = cz0 + 0.8 + i * 1.1
        sd.disc((8.75, PH + 0.38, z), 0.03, 0.76, m["brass"], sides=6)
        sd.disc((8.75, PH + 0.78, z), 0.2, 0.06, m["leather"], sides=12)
    for z in (-32.6, -30.7):
        sd.disc((7.55, PH + 0.37, z), 0.04, 0.74, m["brass"], sides=6)
        sd.disc((7.55, PH + 0.75, z), 0.38, 0.04, m["stone"], sides=16)
        sd.box((7.55, PH + 0.37, z), (0.6, 0.74, 0.6), m["stone"], solid=False)
        w.hit(sd.p(7.55, PH + 0.37, z), (0.7, 0.74, 0.7))
        for dx in (-0.62, 0.62):
            sd.box((7.55 + dx, PH + 0.45, z), (0.42, 0.05, 0.42), m["wood"])
            sd.box((7.55 + dx + (0.2 if dx > 0 else -0.2), PH + 0.75, z), (0.04, 0.6, 0.42), m["wood"])
            for ex in (-0.17, 0.17):
                for ez in (-0.17, 0.17):
                    sd.box((7.55 + dx + ex, PH + 0.22, z + ez), (0.03, 0.44, 0.03), m["brass"])
    # -- the shop, z -29.0 .. -25.6: shelves on the wall, a counter and till before them
    hz0, hz1 = -29.0, -25.6
    hmid = (hz0 + hz1) / 2
    sd.box((WALL_X - 0.25, PH + 1.05, hmid), (0.5, 2.1, hz1 - hz0), m["wood_dark"], solid=True)
    for k in range(4):
        y = PH + 0.35 + k * 0.48
        sd.box((WALL_X - 0.3, y, hmid), (0.42, 0.03, hz1 - hz0 - 0.1), m["wood"])
        z = hz0 + 0.15
        n = 0
        while z < hz1 - 0.25:
            g = GOODS[(k * 3 + n) % len(GOODS)]
            hgt = 0.2 + 0.08 * ((n + k) % 3)
            sd.box((WALL_X - 0.32, y + 0.02 + hgt / 2, z + 0.1), (0.3, hgt, 0.18), m[g])
            z += 0.24
            n += 1
    sd.box((8.65, PH + 0.5, hmid + 0.3), (0.6, 1.0, 1.7), m["wood"], solid=True)
    sd.box((8.65, PH + 1.02, hmid + 0.3), (0.7, 0.04, 1.8), m["navy"])
    sd.box((8.65, PH + 1.14, hmid + 0.8), (0.32, 0.2, 0.3), m["screen"])                 # the till
    sd.box((8.5, PH + 1.2, hmid + 0.8), (0.02, 0.1, 0.24), m["screen_text"])
    sd.box((9.675, PH + 3.25, hmid), (1.05, 0.5, hz1 - hz0), m["navy"])
    word(sd, m["brass"], "SHOP", 9.13, PH + 3.25, hmid, 0.05, tube=0.04)
    # -- the lockers under the board (z -22.8 .. -21.2), beyond the hall's bench at z -24
    lz0, lz1 = -22.8, -21.2
    sd.box((WALL_X - 0.25, PH + 0.95, (lz0 + lz1) / 2), (0.5, 1.9, lz1 - lz0), m["locker"], solid=True)
    for i in range(1, 4):
        sd.box((WALL_X - 0.51, PH + 0.95, lz0 + i * 0.4), (0.01, 1.85, 0.02), m["navy"])
    for j in range(1, 3):
        sd.box((WALL_X - 0.51, PH + j * 0.63, (lz0 + lz1) / 2), (0.01, 0.02, lz1 - lz0), m["navy"])
    for i in range(4):
        for j in range(3):
            sd.box((WALL_X - 0.52, PH + 0.3 + j * 0.63, lz0 + 0.3 + i * 0.4), (0.02, 0.06, 0.03), m["brass"])
    # -- a bench, planters and the stand of shift notices, on the platform's back half
    bench(sd, m, 7.0, -26.6)
    planter(sd, m, 7.0, -28.7, 0.7)
    planter(sd, m, 7.0, -33.4, 0.7)
    tz = -24.0
    sd.box((7.0, PH + 0.06, tz), (0.7, 0.12, 0.5), m["brass"], solid=True)
    sd.box((7.0, PH + 1.05, tz), (0.62, 1.9, 0.16), m["screen"], solid=True)
    for face in (-1, 1):
        screen_rows(sd, m, 6.73, 7.27, PH + 1.95, tz + face * 0.085, 6)
    # -- a wall screen of shift notices over the shop's shelves
    sd.box((WALL_X - 0.04, PH + 2.65, hmid), (0.06, 0.6, 1.5), m["brass"])
    sd.box((WALL_X - 0.08, PH + 2.65, hmid), (0.02, 0.54, 1.44), m["screen"])
    for i in range(3):
        sd.box((WALL_X - 0.1, PH + 2.82 - i * 0.14, hmid - 0.1 + (i % 2) * 0.12), (0.01, 0.05, 1.0 - (i % 2) * 0.3), m["screen_text"])
w.done("Megacorp's works station's lobby (item 332): at each platform's far end a café, a small shop, lockers, a bench, planters and "
       "lit shift notices. In the station's space, as art/metro_station.py's.",
       shots=(("front", 60, 25), ("back", 240, 25)), middle=bl((8.5, 2.0, -28.0)))


# ---------------------------------------------------------------------------------------
# The security line at a stair's top, in the stair's own space (art/metro_station.py's station_stair).
m = start()
g = Build("megacorp_station_gate")
sd = Side(g, 1)
WX0, WX1 = STAIR_X0 - WALL, STAIR_X1 + WALL
gz = STAIR_Z1 + 0.45
n = 4
cw = 0.2
lane = (WX1 - WX0 - n * cw) / (n - 1)
for i in range(n):
    x = WX0 + cw / 2 + i * (cw + lane)
    sd.box((x, DROP + 0.5, gz), (cw, 1.0, 1.1), m["steel"], solid=True)
    sd.box((x, DROP + 1.02, gz), (cw + 0.02, 0.04, 1.12), m["navy"])
    sd.box((x, DROP + 1.05, gz + 0.35), (cw * 0.7, 0.02, 0.18), m["reader"])
    for side in (-1, 1):
        if (i == 0 and side < 0) or (i == n - 1 and side > 0):
            continue
        sd.box((x + side * (cw / 2 + 0.17), DROP + 0.75, gz - 0.1), (0.34, 0.6, 0.02), m["glass"])
# a glass booth for the guard, on the surround beside the way in
bx0, bx1, bz0, bz1 = WX0 - 1.75, WX0 - 0.35, STAIR_Z1 + 0.3, STAIR_Z1 + 2.1
bxm, bzm = (bx0 + bx1) / 2, (bz0 + bz1) / 2
sd.box((bxm, DROP + 0.5, bzm), (bx1 - bx0, 1.0, bz1 - bz0), m["navy"], solid=True)
g.hit(sd.p(bxm, DROP + 1.6, bzm), (bx1 - bx0, 1.2, bz1 - bz0))
for (x0, x1, z0, z1) in ((bx0, bx1, bz0, bz0 + 0.04), (bx0, bx1, bz1 - 0.04, bz1), (bx0, bx0 + 0.04, bz0, bz1), (bx1 - 0.04, bx1, bz0, bz1)):
    sd.box(((x0 + x1) / 2, DROP + 1.6, (z0 + z1) / 2), (x1 - x0, 1.2, z1 - z0), m["glass"])
for (x, z) in ((bx0, bz0), (bx1, bz0), (bx0, bz1), (bx1, bz1)):
    sd.box((x, DROP + 1.6, z), (0.06, 1.2, 0.06), m["brass"])
sd.box((bxm, DROP + 2.28, bzm), (bx1 - bx0 + 0.3, 0.16, bz1 - bz0 + 0.3), m["navy"], solid=True)
sd.box((bxm, DROP + 2.19, bzm), (bx1 - bx0 - 0.2, 0.02, bz1 - bz0 - 0.2), m["booth_light"])
sd.box((bxm, DROP + 2.37, bzm), (bx1 - bx0 + 0.32, 0.03, bz1 - bz0 + 0.32), m["brass"])
# the mark on the booth's roof, facing out of the well (+z) and back down it (-z)
for face in (1, -1):
    zf = bzm + face * 0.05
    g.seen.disc(bl((bxm, DROP + 2.85, zf)), 0.42, 0.06, m["mark_disc"], axis="y", sides=20)
    t = 0.04
    pts = [(bxm + 0.36 * math.cos(2 * math.pi * i / 20), DROP + 2.85 + 0.36 * math.sin(2 * math.pi * i / 20), zf + face * 0.04) for i in range(21)]
    for a, c in zip(pts, pts[1:]):
        g.beam(a, c, t, t, m["brass"])
    ww, hh = 0.17, 0.16
    strokes = [(-ww, -hh), (-ww, hh), (0.0, -hh * 0.15), (ww, hh), (ww, -hh)]
    for (ua, va), (ub, vb) in zip(strokes, strokes[1:]):
        g.beam((bxm + face * ua, DROP + 2.85 + va, zf + face * 0.045), (bxm + face * ub, DROP + 2.85 + vb, zf + face * 0.045), 0.045, 0.045, m["mark_letter"])
sd.box((bxm, DROP + 2.55, bzm), (0.06, 0.3, 0.06), m["brass"])
g.done("Megacorp's security line at a stair's top (item 332): four turnstile cabinets across the well's way in, three lanes of "
       "%.2f m, and a guard's glass booth with the mark on its roof. In the stair's space (art/metro_station.py's station_stair)." % lane,
       shots=(("front", 60, 25), ("back", 240, 25)), middle=bl((8.0, DROP + 1.0, STAIR_Z1 + 1.0)))
