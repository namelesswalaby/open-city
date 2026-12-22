"""Oxgate north side, the second corner: the barber's, painted (`oxgate_second_corner_barber`).

    python3 art/build.py oxgate_second_corner_barber

A two-storey frame building, 12 x 12 m, its gable to the street. The corner of the ground floor is cut away under
the upper floor and held on one turned post, and the barber's door stands back in that porch with a striped pole
by it. A lean-to back room on the west half, and a wooden stair up the east side to the flat over the shop.

The outline, the porch, the stair, the chairs and what a body bumps into are shapes. Boards, casings, corner boards,
the shopfront and the mirror wall are paint, in one image made here.

Game axes (x east, y up, z south), front to the south, zero at the shop's floor.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import numpy as np
import oc_build as oc
import oc_painter as op
import oc_painter_civic as cv
from oc_game import bl
from oc_painter_civic import Civic, inner_window, old, outer_window

NAME = "oxgate_second_corner_barber"
X0, X1, Z0, Z1 = -6.0, 6.0, -5.0, 7.0
T = 0.22                                         # frame walls
NX, NZ = 3.6, 4.6                                # the porch: x from NX to X1, z from NZ to Z1
F1, EAVE, RIDGE = 3.6, 6.6, 9.92
LX, LZ = -1.0, -9.0                              # the lean-to's far corner
SX0, SX1, SZ0, SZ1 = 6.15, 7.25, -4.6, 0.62      # the outside stair

PLAIN = {
    "trim": "#ece6d6", "wood": "#7a5536", "chair": "#a22c2c", "chrome": "#c3cad0", "plaster": "#e6e0cf", "lamp": "#f6e7b0", "iron": "#2a2d30", "frame": "#ece6d6", "reveal": "#d8d2c0", "door": "#8c2f2a",
    "stone": "#939089", "seat": "#6d4a34",
}


def chair_in(r, x, y, s=1.0):
    """A barber's chair in a painted room."""
    r.fill("#aeb6bb", r.box(x - 0.05 * s, y, x + 0.05 * s, y + 0.42 * s))
    r.fill("#aeb6bb", r.oval(x, y + 0.03, 0.30 * s, 0.05))
    r.fill("#a22c2c", r.box(x - 0.34 * s, y + 0.40 * s, x + 0.34 * s, y + 0.62 * s))
    r.fill("#8a2222", r.box(x - 0.30 * s, y + 0.62 * s, x + 0.30 * s, y + 1.30 * s))
    r.light(r.box(x - 0.26 * s, y + 0.70 * s, x - 0.10 * s, y + 1.24 * s), "#ff9a80", 0.35)
    r.fill("#d3d8da", r.box(x - 0.42 * s, y + 0.72 * s, x - 0.32 * s, y + 0.78 * s) + r.box(x + 0.32 * s, y + 0.72 * s, x + 0.42 * s, y + 0.78 * s))


def saloon(r, x0, y0, x1, y1):
    h = y1 - y0
    r.fill("#6f8a78", r.box(x0, y0, x1, y0 + 0.95), 0.6)
    r.fill("#d9c9a4", r.box(x0, y0 + 0.95, x1, y1), 0.55)
    for a in np.arange(x0 + 0.5, x1 - 1.0, 1.75):                                 # mirrors along the wall, a shelf of bottles
        r.fill("#6b4a30", r.box(a, y0 + 0.95, a + 1.3, y0 + 1.85))
        r.fill("#a9c0c8", r.box(a + 0.06, y0 + 1.01, a + 1.24, y0 + 1.79))
        r.light(r.poly([(a + 0.2, y0 + 1.01), (a + 0.5, y0 + 1.01), (a + 0.9, y0 + 1.79), (a + 0.6, y0 + 1.79)]), "#ffffff", 0.35)
        cv.tin_row(r, a, a + 1.3, y0 + 0.78, 9, 0.2, ("#b8262a", "#2c4d8c", "#d8c25a", "#5f8a5a", "#efe8d6"))
    r.fill("#6b4a30", r.box(x0, y0 + 0.72, x1, y0 + 0.78))
    for x in (x0 + 0.7, (x0 + x1) / 2):
        cv.lamp_in(r, x + 0.4, y1 - 0.5, y1)
        chair_in(r, x + 0.5, y0 + 0.02)


def paint(b):
    k = {}

    def lined(r):
        cv.lined(r, "#7f9a8c", "#e6e0cf", 1.05, matchboard=True, rail="#ece6d6", top=None, skirting="#3c3a38")

    def rubble(r):
        op.stone(r, "#6f6a62")
        r.shade(op.ramp(r.Y, 0.6, 1.4), op.SOOT, 0.3)
    cv.strips(b, 28, {
        "siding": (3.6, 34, lambda r: (op.siding(r, "wall", board=0.15, worn=0.5), cv.runs(r, 18, r.mh, (0.4, 1.8), "#8c857c", 0.3)), "wall", "zero"),
        "rubble": (1.4, 28, rubble), "lined": (3.2, 28, lined),
        "chequer": (1.6, 34, lambda r: (cv.tiles(r, "#cdc7b6", "#3f3d3b", 0.4), r.mottle(0.5, 0.4, 0.06)), "painted", "zero"),
        "boards": (1.4, 28, lambda r: cv.boards(r, "#86623f", 0.14)), "deck": (1.4, 30, lambda r: cv.boards(r, "#8b8272", 0.12)),
        "shingle": (2.0, 30, lambda r: op.shingles(r, "#57504c")),
        "wallpaper": (3.0, 28, lambda r: (r.fill("#d9cba6"), r.mottle(0.6, 0.6, 0.05), r.fill("#b98a6a", (np.abs((r.X / (r.mw / 100)) % 1.0 - 0.5) < 0.05), 0.5),
                                          r.fill("#ece6d6", r.box(0, 0, r.mw, 0.16)), r.shade(r.box(0, 0.16, r.mw, 0.19), op.STAIN, 0.6))),
        "paving": (1.5, 26, lambda r: cv.ground(r, "#98948b", joint=1.5))})

    b.paints["chequer"].slide = 0.0
    w, wd = "#ece6d6", "#7a5536"
    b.windows = {}
    for (a, h), c, q in (((1.0, 1.55), 1, dict(blinds=(0.45,))), ((1.4, 1.6), 2, dict(blinds=(0.25, 0.25), seed=1.0)), ((0.78, 0.95), 1, dict(blinds=(0.0,), seed=2.0, glow=0.3))):
        b.windows[(a, h)] = (outer_window(b, a, h, c, 2, "#5d6f62", w, px=38, joints=0, sides=0.12, sill=0.12, head=0.18, **q),
                             inner_window(b, a, h, c, 2, frame=w, wall="#e6e0cf", px=26, seed=q.get("seed", 0.0)))
    k["shop_in"] = inner_window(b, 7.6, 2.15, 3, 1, frame=w, wall="#e6e0cf", px=22, meet=None, seed=1.0, land="#8d8878", name="shop window inside")

    r = b.piece(8.0, F1, 46, name="shopfront")
    r.fill("#3e2b26")
    r.mottle(0.6, 0.4, 0.08)
    r.fill("#8c2f26", r.box(0.1, 0.12, 7.9, 0.66))
    for i in range(5):
        r.raised(0.2 + 1.55 * i, 0.20, 1.6 + 1.55 * i, 0.58, 0.03, sunk=True, lit="#c0604a", dark="#4a1614")
    cv.show_window(r, 0.2, 0.75, 7.8, 2.9, saloon, "#ece6d6", 3, warm="#a5804e", dark="#54443a", floor="#8d8878", seed=0.4)
    for x, t, s in ((1.45, "SHAVES", 0.24), (6.55, "HAIRCUTS", 0.24)):
        r.letters(t, x, 2.30, s, "#f0dca0", thick=0.2, thin=0.12, gap=0.3)
        r.letters("HOT TOWELS" if x < 4 else "AND OPINIONS", x, 2.10, 0.12, "#f0dca0", thick=0.18, thin=0.13, gap=0.3, serif=False)
    cv.signboard(r.cut(0.7, 2.98, 7.3, 3.52, name="barber's board"), "BARBER", "#efe8d6", "#8c2f26", edge="#2c4d8c", thick=0.26)
    op.weather(r, 0.0, 0.3, 0)
    k["front"] = r
    b.doors = {}
    for key, c, n, g in (("door", "#8c2f2a", "barber's door", True), ("flat", "#4f6a5a", "flat's door", False)):
        r = b.piece(1.0, 2.3, 40, name=n)
        cv.panel_door(r, c, glass=g)
        if g:
            r.fill("#efe8d6", r.box(0.28, 1.42, 0.72, 1.62))
            r.letters("OPEN", 0.5, 1.46, 0.11, "#8c2f2a", thick=0.2, thin=0.14, gap=0.3, serif=False)
        b.doors[key] = r
    r = b.piece(1.3, 0.5, 38, name="transom")
    r.fill(w)
    cv.lights(r, 0.05, 0.04, 1.25, 0.46, 2, 1, w, 0.04, (), 0.4, 0.5)
    k["transom"] = r
    r = b.piece(0.32, 1.12, 90, name="barber's pole")                             # half a turn of stripes on each side of it
    q = ((r.Y + r.X) / 0.32) % 1.0
    r.fill("#f2efe8")
    r.fill("#b8262a", q < 0.32)
    r.fill("#2c4d8c", (q > 0.5) * (q < 0.82))
    r.light(r.box(0.05, 0, 0.09, 1.12) + r.box(0.21, 0, 0.25, 1.12), "#ffffff", 0.4)
    k["pole"] = r
    r = b.piece(6.0, 1.95, 34, name="mirror wall")                                 # shelf, bottles, three mirrors
    cv.lined(r, "#7f9a8c", "#e6e0cf", 0.0, matchboard=False, rail="#ece6d6", top=None, skirting="#7f9a8c")
    r.fill("#e6e0cf")
    for i in range(3):
        a = 0.12 + 1.98 * i
        r.fill("#6b4a30", r.box(a, 0.42, a + 1.8, 1.85))
        r.fill("#9fb4b4", r.box(a + 0.08, 0.50, a + 1.72, 1.77))
        r.fill("#c9c6b0", r.box(a + 0.08, 0.50, a + 1.72, 0.95), 0.6)                 # the room, seen in it
        r.fill("#c9dbe2", r.box(a + 0.95, 0.98, a + 1.55, 1.62), 0.8)
        r.light(r.poly([(a + 0.15, 0.5), (a + 0.5, 0.5), (a + 1.0, 1.77), (a + 0.65, 1.77)]), "#ffffff", 0.35)
    cv.tin_row(r, 0.1, 5.9, 0.06, 44, 0.26, ("#b8262a", "#2c4d8c", "#d8c25a", "#5f8a5a", "#efe8d6", "#c3cad0"), 0.25)
    r.fill("#7a5536", r.box(0, 0, 6.0, 0.06))
    k["mirror"] = r
    r = b.piece(3.0, 1.6, 28, name="towels")
    cv.shelves(r, 0, 0, 3.0, 1.6, 4, lambda q_, a, c, y, h, i: cv.tin_row(q_, a, c, y, 9, h * 0.75, ("#efe8d6", "#d8dfe2", "#c9b9a0", "#efe8d6"), 0.05))
    k["towels"] = r
    r = b.piece(1.6, 1.0, 32, name="notices")
    cv.pinned(r, "#a8743e", n=6)
    k["pinned"] = r
    r = b.piece(1.0, 1.0, 30, name="wall calendar")
    r.fill("#efe8d6")
    r.fill("#4f7f9a", r.box(0.08, 0.45, 0.92, 0.92))
    r.fill("#e9d9a0", r.oval(0.3, 0.75, 0.1, 0.1))
    r.fill("#54733c", r.box(0.08, 0.45, 0.92, 0.6))
    for i in range(5):
        r.fill("#6b6252", r.box(0.1, 0.06 + 0.075 * i, 0.9, 0.08 + 0.075 * i))
    k["calendar"] = r
    r = b.piece(2.0, 1.4, 26, name="bed")
    r.fill("#b5865a")
    for i in range(7):
        for j in range(5):
            r.fill(("#8c2f2a", "#efe8d6", "#4f6a5a", "#c9a24a")[(i + 2 * j) % 4], r.box(0.02 + 0.21 * i, 0.02 + 0.275 * j, 0.21 + 0.21 * i, 0.27 + 0.275 * j))
    r.fill("#efe8d6", r.box(1.5, 0.1, 1.95, 1.3))
    k["bed"] = r
    r = b.piece(1.6, 0.9, 30, name="dresser")
    cv.drawers(r, "#8a6440", 3, 3, handle="#c9a24a")
    k["dresser"] = r
    b.plains(PLAIN)
    b.desks = cv.Desks(b, wd, "#6d4a34", "#3a2f26", px=30)
    b.tables = cv.tables(b, "#8a6440", "#3a2f26", px=22)
    b.levels, b.casing_role, b.edge_role, b.string = [0.05, F1], "trim", "trim", "wood"
    return k


def build():
    oc.reset()
    rooms = [(X0 + 0.1, NX - 0.1, 0.0, F1 - 0.05, Z0 + 0.1, Z1 - 0.1), (NX - 0.2, X1 - 0.1, 0.0, F1 - 0.05, Z0 + 0.1, NZ - 0.1), (X0 + 0.1, X1 - 0.1, F1 - 0.05, EAVE - 0.02, Z0 + 0.1, Z1 - 0.1),
             lambda x, y, z: X0 + 0.1 < x < LX - 0.1 and LZ + 0.1 < z < Z0 + 0.1 and 0 <= y < 2.42 + (z - LZ) * 0.175]
    b = Civic(NAME, cv.Sheet(1024, 1408, seed=1911), rooms, px=40)
    k = paint(b)
    m = b.m
    fz, bz, ex, wx = Z1 - T / 2, Z0 + T / 2, X1 - T / 2, X0 + T / 2
    wall = lambda along, at, a, c, top, gaps=(), out=1, bottom=0.0, glazed=(), line="lined": old.wall(b, along, at, a, c, top, "siding", gaps, bottom=bottom, t=T, line=line, out=out, glazed=glazed)

    # --- the ground ---
    b.floor(X0, NX, Z0, Z1, 0.05, "chequer", thick=0.05, solid=False)
    b.floor(NX, X1, Z0, NZ, 0.05, "chequer", thick=0.05, solid=False)
    b.floor(X0, LX, LZ, Z0, 0.05, "boards", thick=0.05, solid=False)
    b.pad(NX, X1, NZ, Z1, "deck", top=0.06, edge="wood")
    b.hit((-0.5, 0.02, -1.0), (13.5, 0.04, 17.0))
    b.pad(LX, X1, -9.8, Z0, "paving", edge="paving")
    for way, a, c, at in (("s", X0, NX, Z1), ("s", NX, X1, NZ), ("e", Z0, NZ, X1), ("e", NZ, Z1, NX), ("w", LZ, Z1, X0), ("n", LX, X1, Z0), ("n", X0, LX, LZ), ("e", LZ, Z0, LX)):
        b.rect(way, a, c, -1.25, 0.05, at + (0.02 if way in "se" else -0.02), "rubble")

    # --- the shop's walls ---
    b.levels = [0.05]
    wall("x", fz, X0, -5.2, F1)
    wall("x", fz, 2.8, NX, F1)
    b.show("s", -5.2, 2.8, 0.0, F1, Z1, k["front"])
    b.wall("x", fz, -5.2, 2.8, 0.0, F1, 1, None, "lined", t=T, line_base=0.05)
    b.show("n", -5.1, 2.7, 0.65, 3.0, Z1 - T - 0.03, k["shop_in"])
    door = (4.75, 1.3, 0.0, 2.35)
    wall("x", NZ - T / 2, NX - T, X1, F1, [door])
    old.door(b, "x", NZ - T / 2, 1, door, m, t=T)
    b.show("s", 4.1, 5.4, 2.5, 3.0, NZ + 0.03, k["transom"])
    g = [(5.8, 1.4, 0.9, 2.6)]
    wall("z", NX - T / 2, NZ - T, Z1, F1, g, glazed=g)
    g = [(2.6, 1.0, 0.9, 2.5)]
    wall("z", ex, Z0, NZ, F1, g, glazed=g)
    g = [(-3.4, 1.1, 1.9, 2.8)]
    wall("z", wx, Z0, Z1, F1, g, out=-1, glazed=g)
    g = [(3.4, 1.0, 0.9, 2.4)]
    wall("x", bz, X0, X1, F1, [(-2.6, 1.0, 0.0, 2.2)] + g, out=-1, glazed=g)
    # the porch: its post, its ceiling, the pole
    b.seen.lathe(bl((X1 - 0.2, 0, Z1 - 0.2))[:2], [(0.06, 0.16), (0.36, 0.12), (1.3, 0.09), (3.0, 0.10), (3.3, 0.16)], 8, m["trim"])
    b.hit((X1 - 0.2, F1 / 2, Z1 - 0.2), (0.3, F1, 0.3))
    b.rect("d", NX, X1, NZ, Z1, 3.3, "trim")
    b.rect("s", NX, X1, 3.3, F1, Z1, "trim")
    b.rect("e", NZ, Z1, 3.3, F1, X1, "trim")
    px, pz, half = NX + 0.27, NZ + 0.4, k["pole"].uv(0, 0, 0.16, 1.12)
    b.block((px, 2.0, pz), (0.16, 1.12, 0.16), "chrome", pics={"s": half, "n": half, "e": k["pole"].uv(0.16, 0, 0.32, 1.12), "w": half}, sides="nsew")
    for y in (1.39, 2.61):
        b.block((px, y, pz), (0.22, 0.1, 0.22), "chrome", sides="nsewud")
    b.block((NX + 0.09, 2.0, pz), (0.2, 0.06, 0.06), "chrome", sides="nsud")

    # --- the lean-to ---
    side = [(LZ, 2.45), (Z0, 3.15)]
    wall("z", X0 + T / 2, LZ, Z0, side, out=-1)
    g = [(-7.0, 0.8, 1.2, 2.1)]
    wall("z", LX - T / 2, LZ, Z0, side, g, glazed=g)
    back = (-2.2, 1.1, 0.0, 2.2)
    wall("x", LZ + T / 2, X0, LX, 2.45, [back], out=-1)
    old.door(b, "x", LZ + T / 2, -1, back, m, leaf="flat", shut=True, t=T)
    b.slope([(X0 - 0.3, 2.62, LZ - 0.45), (LX + 0.3, 2.62, LZ - 0.45), (LX + 0.3, 3.36, Z0), (X0 - 0.3, 3.36, Z0)], "shingle", under="wood", edge="trim", thick=0.14, edges=(0, 1, 3))
    b.block((-3.5, 0.84, -8.42), (3.0, 1.6, 0.7), "wood", solid=True, pics={"s": k["towels"]}, sides="sewu")
    b.block((-1.6, 0.47, -6.0), (0.6, 0.9, 0.6), "chrome", solid=True)              # the hot water

    # --- the upper floor ---
    b.levels = [F1]
    b.floor(X0 + T, X1 - T, Z0 + T, Z1 - T, F1, "boards", thick=0.24, under="plaster")
    up = F1
    g = [(-3.9, 1.0, up + 0.9, up + 2.4), (-0.6, 1.0, up + 0.9, up + 2.4), (2.0, 0.7, up + 1.2, up + 2.2), (4.7, 1.0, up + 0.9, up + 2.4)]
    wall("x", fz, X0, X1, EAVE, g, bottom=up, glazed=g, line="wallpaper")
    g, landing = [(-2.8, 1.0, up + 0.9, up + 2.4), (3.8, 1.0, up + 0.9, up + 2.4)], (1.3, 1.0, up, up + 2.2)
    wall("z", ex, Z0, Z1, EAVE, g + [landing], bottom=up, glazed=g, line="wallpaper")
    old.door(b, "z", ex, 1, landing, m, leaf="flat", t=T)
    g = [(4.6, 1.0, up + 0.9, up + 2.4), (0.4, 1.4, up + 0.9, up + 2.4), (-3.9, 0.7, up + 1.3, up + 2.2)]
    wall("z", wx, Z0, Z1, EAVE, g, out=-1, bottom=up, glazed=g, line="wallpaper")
    g = [(-4.2, 1.0, up + 0.9, up + 2.4), (1.0, 0.6, up + 1.4, up + 2.2)]
    wall("x", bz, X0, X1, EAVE, g, out=-1, bottom=up, glazed=g, line="wallpaper")
    b.rect("d", X0 + T, X1 - T, Z0 + T, Z1 - T, EAVE, "plaster")
    b.wall("x", -0.8, X0 + T, X1 - T, up, EAVE, 1, "wallpaper", "wallpaper", gaps=[(2.6, 0.9, up, up + 2.1)], t=0.1, base=up, line_base=up)
    b.block((-2.0, EAVE - 0.12, 3.0), (0.4, 0.1, 0.4), "lamp", sides="nsewd")
    b.block((-4.8, up + 0.45, -3.6), (1.6, 0.9, 0.6), "wood", solid=True, pics={"n": k["dresser"], "s": k["dresser"]})
    b.table_at(-1.0, up, 4.6, 1.3, 0.8)
    b.desks.chair(-1.0, up, 3.8, "s")
    b.block((4.2, up + 0.26, -4.0), (2.0, 0.5, 1.3), "wood", solid=True, pics={"u": k["bed"]})

    # --- corner boards, the band between the floors, the frieze: flat to the boards ---
    d = 0.02
    for x, z, y0, y1, s, e in ((X0, Z1, 0.05, EAVE, 1, -1), (X1, Z0, 0.05, EAVE, -1, 1), (X0, Z0, 0.05, EAVE, -1, -1), (X1, Z1, F1, EAVE, 1, 1), (NX, Z1, 0.05, 3.5, 1, 1), (X1, NZ, 0.05, 3.3, 1, 1)):
        b.rect("s" if s > 0 else "n", min(x, x - 0.2 * e), max(x, x - 0.2 * e), y0, y1, z + d * s, "trim")
        b.rect("e" if e > 0 else "w", min(z, z - 0.2 * s), max(z, z - 0.2 * s), y0, y1, x + d * e, "trim")
    for y0, y1 in ((F1 - 0.08, F1 + 0.12), (EAVE - 0.34, EAVE)):
        for way, a, c, at in (("s", X0, X1, Z1 + 0.03), ("n", X0, X1, Z0 - 0.03), ("w", Z0, Z1, X0 - 0.03), ("e", Z0, Z1, X1 + 0.03)):
            b.rect(way, a, c, y0, y1, at, "trim")

    # --- the roof ---
    top = [(X0, EAVE), (X1, EAVE), (X1, EAVE + 0.12), (0.0, RIDGE - 0.18), (X0, EAVE + 0.12)]
    for at, out in ((fz, 1), (bz, -1)):
        b.gable_end("x", at, top, out, "siding", t=T)
    b.show("s", -0.6, 0.6, EAVE + 0.55, EAVE + 1.95, Z1 + 0.03, b.windows[(1.0, 1.55)][0])
    za, zc = Z0 - 0.35, Z1 + 0.35
    for s in (-1, 1):
        b.slope([(s * 6.45, EAVE + 0.02, za), (s * 6.45, EAVE + 0.02, zc), (0.0, RIDGE, zc), (0.0, RIDGE, za)], "shingle", under="trim", edge="trim", thick=0.18, edges=(0, 1, 3))
    b.block((-2.1, 9.4, -2.4), (0.7, 2.6, 0.6), "rubble", sides="nsew")
    b.block((-2.1, 10.75, -2.4), (0.8, 0.12, 0.7), "stone", sides="nsewud")

    # --- the stair up the side ---
    old.stair(b, "z", SZ0, SZ1, SX0, SX1, 0.0, up, "deck")
    xm = (SX0 + SX1) / 2
    b.block((xm, up - 0.08, (SZ1 + 2.0) / 2), (SX1 - SX0 + 0.1, 0.16, 2.0 - SZ1), "deck", solid=True, sides="nsewud")
    b.pad(X1 - T, X1 + 0.1, 0.8, 1.8, "deck", top=up, sides="")                   # and over the threshold: no gap at the flat's door
    b.hit((X1 - 0.06, up - 0.08, 1.3), (0.34, 0.16, 1.0))
    for z in (SZ1 + 0.1, 1.9):
        b.block((SX1 - 0.06, up / 2, z), (0.14, up, 0.14), "wood", sides="nsew")
    b.block((SX1 - 0.06, (up - 1.9) / 2, -2.0), (0.12, up - 1.9, 0.12), "wood", sides="nsew")
    for p, q in (((SX1 - 0.03, 0.0, SZ0), (SX1 - 0.03, up, SZ1)), ((SX1 - 0.03, up, SZ1), (SX1 - 0.03, up, 2.0)), ((SX1 - 0.03, up, 2.0), (X1 + 0.12, up, 2.0))):
        old.rail(b, p, q, "trim")
    b.slope([(X1 + 1.6, up + 2.6, SZ1 - 0.3), (X1 + 1.6, up + 2.6, 2.3), (X1, up + 2.92, 2.3), (X1, up + 2.92, SZ1 - 0.3)], "shingle", under="wood", edge="trim", thick=0.08, edges=(0, 1, 3), solid=False)

    # --- in the shop: two chairs, the mirror wall, a bench, a coat stand ---
    xi = X0 + T
    b.show("e", -2.6, 3.4, 0.86, 2.81, xi + 0.03, k["mirror"])
    b.block((xi + 0.25, 0.86, 0.4), (0.5, 0.08, 6.0), "wood", sides="nseud")
    b.hit((xi + 0.25, 0.45, 0.4), (0.5, 0.9, 6.0))
    for z in (-1.2, 1.9):
        b.block((-4.4, 0.10, z), (0.7, 0.1, 0.7), "chrome")
        b.block((-4.4, 0.4, z), (0.16, 0.5, 0.16), "chrome", sides="nsew")
        b.block((-4.4, 0.75, z), (0.7, 0.22, 0.7), "chair", sides="nsewud")
        b.block((-4.05, 1.25, z), (0.14, 0.85, 0.66), "chair")
        for s in (-1, 1):
            b.block((-4.4, 0.98, z + s * 0.38), (0.6, 0.08, 0.08), "chrome", sides="nsewud")
        b.hit((-4.4, 0.6, z), (0.9, 1.2, 0.9))
    b.block((-0.6, 0.27, Z1 - 0.6), (4.5, 0.46, 0.5), "wood", solid=True)
    b.block((2.4, 0.9, -2.6), (0.08, 1.7, 0.08), "wood", sides="nsew")
    b.block((2.4, 1.5, -2.6), (0.5, 0.6, 0.12), "iron", sides="nsew")               # somebody's coat
    b.show("s", 0.4, 2.0, 1.4, 2.4, Z0 + T + 0.03, k["pinned"])
    b.show("w", -2.8, -1.8, 1.4, 2.4, X1 - T - 0.03, k["calendar"])
    for z in (-0.5, 2.2):
        b.block((-1.5, F1 - 0.29, z), (0.5, 0.08, 1.2), "lamp", sides="nsewd")

    notes = ("Oxgate north side, the second corner: the barber's, 1911. A two-storey clapboard frame building, 12 x 12 m, gable to the "
             "street, ridge 9.9 m. The corner of the ground floor is cut away and held on one turned post: the 1.3 m step-free door "
             "stands back in that porch, a striped pole by it. Two red chairs, the mirror wall, a waiting bench; a lean-to back room; "
             "the flat over it, up an outside stair to a covered landing and a 1.0 m door. One image, 1024 across, painted by the "
             "script; the boards are the role `wall`, for the game to tint. The rooms are a part of their own, `inside`.")

    def far(f):
        f.box(X0, X1, F1, EAVE, Z0, Z1, "nsew", proud=0.3)
        f.box(X0, NX, 0, F1, Z0, Z1, "s", proud=0.3)
        f.box(X0, X1, 0, F1, Z0, Z1, "nw", proud=0.3)
        f.box(X0, X1, 0, F1, Z0, NZ, "se", proud=0.3)
        f.box(X0, NX, 0, F1, NZ, Z1, "e", proud=0.3)
        for z, s in ((Z1, 1), (Z0, -1)):
            f.poly([(X0, EAVE, z), (X1, EAVE, z), (0.0, RIDGE - 0.1, z)], (0, 0, s), proud=0.3)
        for s in (-1, 1):
            f.poly([(s * 6.45, EAVE, za), (s * 6.45, EAVE, zc), (0.0, RIDGE, zc), (0.0, RIDGE, za)], (s * 0.5, 1, 0), proud=0.4)
        f.box(X0, LX, 0, 2.45, LZ, Z0, "nwe", proud=0.3)
        f.poly([(X0 - 0.3, 2.62, LZ - 0.45), (LX + 0.3, 2.62, LZ - 0.45), (LX + 0.3, 3.36, Z0), (X0 - 0.3, 3.36, Z0)], (0, 1, -0.2), proud=0.4)
        f.poly([(SX1, 0, SZ0), (SX1, 0, SZ0 + 0.6), (SX1, up - 0.4, SZ1), (SX1, up, SZ1)], (1, 0, 0), proud=0.3, deep=0.3)
        f.box(X1, SX1, up - 0.2, up, SZ1, 2.0, "eu", proud=0.2, deep=0.3)
        f.poly([(SX0, 0, SZ0), (SX1, 0, SZ0), (SX1, up, SZ1), (SX0, up, SZ1)], (0, 1, -1), proud=0.3, deep=0.4)
        f.box(-2.45, -1.75, 8.2, 10.8, -2.7, -2.1, "nsew")
    b.finish(notes, tints={"wall": "#a9bba2"}, shots=(("front", 35, 13, 1.3), ("back", 212, 15, 1.3)), middle=(0.4, 4.2, -0.6), far=far,
             eyes=((4.0, 1.7, 13.0, 0), (-1.2, 1.7, 13.0, 0), (1.6, 1.7, 5.2, 295), (3.0, 1.7, -3.6, 160), (4.8, 5.2, 1.3, 240)))


if __name__ == "__main__":
    build()
