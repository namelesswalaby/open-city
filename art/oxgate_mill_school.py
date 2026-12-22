"""Oxgate north side: Mill School (`oxgate_mill_school`), the oldest of the city's schools, painted.

1894, when the mill paid for it: plum-brown brick on a rock-faced stone base, round-arched windows upstairs, a steep
slate roof with dormers where a room needed one, and a bell tower that stands left of the middle with the front door in
its foot. A turret bay holds the infants' corner on the west. The long low hall on the east was added in 1924 in a
lighter brick: gym in the morning, lunchroom at noon, with the cereal works' three free hoppers along its wall. Buses
pull up under the iron canopy in front; the yard is behind.

Both floors are walkable: the front door, a hall, one stair of two flights lit by the tall window at the back, a passage
to the yard, nine classrooms, the art room, the office, the library, the washrooms.

The outline, the porch arch, the canopy, stairs, desks and everything a body meets are shapes. Brick, windows, slates,
sills, the clock, the bell in its loft, blackboards, coats and names are paint, in one image 1024 across, made here.

Game axes (x east, y up, z south), front +Z, zero in the middle of the lot (66 x 34 m).

    python3 art/build.py oxgate_mill_school
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import oc_build as oc
import oc_painter as op
import oc_painter_civic as cv
from oc_painter_civic import Civic, inner_window, outer_window

NAME = "oxgate_mill_school"
T = 0.3
W, E, N, S = -24.0, 12.0, -9.0, 9.0          # the old school
F1, EAVE = 4.4, 8.8                          # the upper floor, the eaves
RIDGE = 15.2
TX0, TX1, TZ1 = -10.0, -4.0, 14.0            # the tower
HX1, HN, HS = 30.0, -12.0, 5.0               # the 1924 hall
HE, HR = 5.4, 10.0                           # its eaves and ridge
STONE, TRIM, PLASTER, DADO = "#b0a48c", "#d8ccb0", "#e6dcc2", "#71836f"
FRAME, WOOD, IRON, COPPER = "#2f5246", "#83593a", "#2f3134", "#74a690"
ROOMS = [(W + 0.1, E, 0.0, EAVE - 0.05, N + 0.1, S - 0.1), cv.prism([(W + 0.2, 2.1), (W, 2.1), (W - 2.3, 3.2), (W - 2.3, 5.8), (W, 6.9), (W + 0.2, 6.9)], 0.0, EAVE - 0.05), (TX0 + 0.3, TX1 - 0.3, 0.0, EAVE - 0.05, S - 0.2, TZ1 - 0.3),
         cv.gabled(E - 0.1, HX1 - 0.1, HN + 0.1, HS - 0.1, HE, HR + 0.1, at=(E + HX1) / 2 + 0.6)]


def paint(b):
    s, m = b.sheet, {}
    r = b.piece(31, 4.4, 33, wrap=True)
    op.brick(r, "wall")
    r.shade(op.ramp(r.Y, 3.4, 4.4), "#6f6a64", 0.35)
    for _ in range(26):
        r.drip(r.rng.uniform(0, r.mw), 4.4, r.rng.uniform(0.6, 2.8), r.rng.uniform(0.05, 0.16), "#8c857c", r.rng.uniform(0.2, 0.45))
    b.paint("brick", r, "strip", role="wall")
    r = b.piece(31, 2.2, 33, wrap=True)
    op.brick(r, "#b0714f")
    b.paint("brick_b", r, "strip")
    r = b.piece(31, 1.0, 33, wrap=True)
    cv.rock(r, STONE)
    b.paint("stone", r, "strip")
    r = b.piece(31, 4.1, 33, wrap=True)
    cv.lined(r, DADO, PLASTER, 1.15)
    b.paint("lined", r, "strip")
    r = b.piece(31, 2.1, 33, wrap=True)
    cv.boards(r, "#a07749", 0.15)
    b.paint("floor", r, "strip")
    r = b.piece(31, 1.5, 33, wrap=True)
    cv.tiles(r, "#a39a88", "#8a8172", 0.5)
    b.paint("flags", r, "strip")
    r = b.piece(31, 2.4, 33, wrap=True)
    cv.slate(r, "#62676d")
    b.paint("slate", r, "strip")
    r = b.piece(31, 2.6, 20, wrap=True)
    cv.ground(r, "#5b5b5a")
    b.paint("asphalt", r, "strip")
    r = b.piece(31, 0.30, 33, wrap=True)
    op.stone(r, TRIM, h=0.30, w=1.1)
    r.light(r.box(0, 0.24, r.mw, 0.30), "#ffffff", 0.3)
    r.shade(r.box(0, 0.0, r.mw, 0.06), op.SOOT, 0.5)
    b.paint("band", r, "strip")

    # the windows
    kid = lambda c: lambda r, x0, y0, x1, y1: [r.fill(k, r.oval(x0 + (x1 - x0) * u, y0 + 0.35 + 0.1 * (i % 2), 0.11, 0.11), 0.9) for i, (u, k) in enumerate(zip((0.25, 0.75), c))]
    m["g"] = [outer_window(b, 1.4, 2.5, 2, 3, FRAME, TRIM, blinds=q, seed=i * 2.1, extra=x) for i, (q, x) in enumerate((((0.3, 0.3), None), ((0.0, 0.0), kid(("#d8a23c", "#e8e0cc"))), ((0.55, 0.15), None)))]
    m["u"] = [outer_window(b, 1.4, 2.7, 2, 3, FRAME, TRIM, arch=True, sides=0.14, blinds=q, seed=i * 1.7, glow=g) for i, (q, g) in enumerate((((0.35, 0.35), 0.0), ((0.5, 0.2), 0.25), ((0.0, 0.6), 0.0)))]
    m["stair"] = outer_window(b, 2.6, 4.2, 3, 5, FRAME, TRIM, arch=True, sides=0.18, blinds=(), px=33, meet=None, extra=stained)
    m["bay"] = outer_window(b, 2.45, 2.5, 3, 2, FRAME, TRIM, sides=0.05, blinds=(0.2, 0.2, 0.45), head=0.12, extra=snow, px=36)
    m["gym_big"] = outer_window(b, 3.0, 4.3, 4, 5, "#5a4a38", TRIM, arch=True, sides=0.2, blinds=(), px=32, meet=None)
    m["gym"] = outer_window(b, 1.8, 3.0, 2, 4, "#5a4a38", TRIM, arch=True, sides=0.16, blinds=(), px=32, meet=None, seed=1.0)
    m["gym_low"] = outer_window(b, 1.9, 2.4, 3, 3, "#5a4a38", TRIM, blinds=(), px=36, meet=None, seed=2.2)
    m["small"] = outer_window(b, 0.9, 1.2, 1, 2, FRAME, TRIM, blinds=(0.5,), px=36)
    m["dormer"] = outer_window(b, 2.4, 1.6, 4, 2, FRAME, "#cbbfa2", sides=0.16, head=0.12, blinds=(0.3, 0.0, 0.0, 0.3), px=33, joints=0)
    m["dormer1"] = outer_window(b, 1.2, 1.3, 2, 2, FRAME, "#cbbfa2", sides=0.14, head=0.12, blinds=(), px=33, joints=0)
    m["in"] = inner_window(b, 1.4, 2.6, 2, 3, wall=PLASTER)
    m["in_arch"] = inner_window(b, 1.4, 2.7, 2, 3, wall=PLASTER, arch=True, seed=2.0)
    m["in_wide"] = inner_window(b, 2.4, 2.6, 3, 3, wall=PLASTER, seed=4.0, px=30)

    # the belfry: louvres gone, the bell in the dark
    r = b.piece(2.9, 2.9, 36)
    r.fill(TRIM)
    r.fill("#1d1a1c", r.box(0.15, 0, 2.75, 2.75))
    r.light(r.box(0.15, 0, 2.75, 2.75) * (1 - op.ramp(r.Y, 0.0, 1.8)), "#8a8f98", 0.28)
    r.fill("#5a3f28", r.box(0.15, 2.05, 2.75, 2.2))
    r.fill("#b48d3c", r.poly([(1.45 - 0.62, 0.95), (1.45 + 0.62, 0.95), (1.45 + 0.42, 1.25), (1.45 + 0.34, 1.75), (1.45 + 0.16, 2.02), (1.45 - 0.16, 2.02), (1.45 - 0.34, 1.75), (1.45 - 0.42, 1.25)]))
    r.light(r.line(1.22, 1.1, 1.30, 1.85, 0.12, 0.05), "#ffe9b0", 0.6)
    r.shade(r.line(1.78, 1.0, 1.62, 1.85, 0.3, 0.12), "#3a2410", 0.6)
    r.fill(FRAME, r.box(0.15, 0.40, 2.75, 0.48) + r.box(0.15, 0.0, 2.75, 0.1))
    for i in range(9):
        r.fill(FRAME, r.box(0.2 + i * 0.3, 0, 0.26 + i * 0.3, 0.42))
    d, up = ((r.X - 1.45) ** 2 + (r.Y - 1.45) ** 2) ** 0.5, (r.Y > 1.45) * 1.0
    r.fill(TRIM, up * (d > 1.28))
    m["bell"] = cv.Picture(r, 2.6, 2.6, (0.15, 0.0, 0.15, 0.3), arch=0.0001)

    # names, the clock, doors
    r = b.piece(3.6, 0.66, 56)
    cv.signboard(r, "MILL SCHOOL", TRIM, "#4a3a2c", second="1894")
    m["name"] = r
    r = b.piece(2.4, 0.5, 44)
    cv.signboard(r, "GYMNASIUM", TRIM, "#4a3a2c", second="1924")
    m["gymname"] = r
    r = b.piece(1.9, 1.9, 40)
    cv.clock(r, at=(8, 47))
    m["clock"] = r
    r = b.piece(1.2, 2.7, 42)
    cv.panel_door(r, "#6a4228")
    m["door"] = r
    r = b.piece(1.1, 2.3, 36)
    cv.panel_door(r, "#7d5a3a")
    m["door_in"] = r

    # in the rooms
    r = b.piece(4.2, 1.5, 32)
    cv.blackboard(r, ("OCTOBER 9 1894", "7 X 8 IS 56"))
    m["board"] = r
    r = b.piece(4.2, 1.5, 32)
    cv.blackboard(r, ("NAMES OF RIVERS", "THE TERN"))
    m["board2"] = r
    r = b.piece(7.0, 1.0, 32)
    cv.coats(r, "#e6dcc2", full=0.6)
    m["coats"] = r
    r = b.piece(3.6, 1.6, 30)
    cv.books(r)
    m["books"] = r
    r = b.piece(2.4, 2.0, 36)
    trophies(r)
    m["trophy"] = r
    r = b.piece(3.4, 0.7, 34)
    cv.pinned(r, n=8)
    m["pinned"] = r
    r = b.piece(2.8, 2.6, 34)
    hoppers(r)
    m["hoppers"] = r
    r = b.piece(1.8, 1.05, 32)
    r.fill("#efe8d6")
    r.raised(0, 0, 1.8, 1.05, 0.05)
    for q in ((0.55, 0.12, 1.25, 0.62),):
        r.fill("#b5402f", op.np.maximum(r.box(*q) - r.box(q[0] + 0.06, q[1] + 0.06, q[2] - 0.06, q[3] - 0.06), 0))
    m["hoop"] = r
    r = b.piece(1.7, 1.0, 28)
    r.fill("#b23a33")
    r.fill("#e9dcb4", r.oval(0.85, 0.5, 0.3, 0.3))
    r.fill("#b23a33", r.oval(0.85, 0.5, 0.2, 0.2))
    r.shade((0.5 + 0.5 * op.np.sin(r.X * 9)) * op.np.ones_like(r.Y), op.NIGHT, 0.2)
    m["flag"] = r
    r = b.piece(0.6, 0.6, 40)
    cv.wheel_face(r)
    m["wheel"] = r
    r = b.piece(1.2, 2.3, 26)                                             # a green dustbin's side
    r.fill("#3f6349")
    r.mottle(0.4, 0.9, 0.12)
    for k in range(5):
        r.shade(r.box(0.1 + k * 0.24, 0.2, 0.14 + k * 0.24, 1.9), op.NIGHT, 0.4)
    r.fill("#23262a", r.box(0, 2.0, 1.2, 2.3))
    r.drip(0.8, 2.0, 1.2, 0.2, op.RUST, 0.5)
    m["bin"] = r
    b.name_all(m, {"board": "blackboard", "board2": "blackboard", "in": "window from inside", "g": "ground floor window", "u": "upper window", "stair": "stair window", "bay": "bay window", "gym_big": "hall window big", "gym": "hall window", "gym_low": "hall side window", "small": "small window", "bell": "belfry", "name": "school name", "gymname": "gymnasium sign", "door": "front door", "door_in": "inside door", "books": "bookcase", "trophy": "trophy case", "pinned": "pin board", "hoppers": "cereal hoppers", "hoop": "backboard", "bin": "dustbin"})
    b.plains({"trim": TRIM, "copper": COPPER, "iron": IRON, "wood": WOOD, "plaster": PLASTER, "steel": "#b0b5b6", "tile": "#dfe0d6", "stall": "#7f9188", "line": "#e6d77a",
              "orange": "#cf5c2f", "gilt": "#c9a24a", "red": "#b23a33", "yellow": "#d8a23c", "green": "#6fa08c", "dark": "#33302c", "string": "#5e4431", "reveal": "#c9bda2", "lamp": "#fbefc0", "paving": "#a19b90",
              "desk": "#a77a48", "paper": "#efe8d6"})
    b.paint("wheel", m["wheel"])
    m["desks"] = cv.Desks(b, inkwell=True)
    return m


def stained(r, x0, y0, x1, y1):
    for i in range(3):
        a = x0 + (x1 - x0) * i / 3
        for c, (q0, q1) in zip(("#c79a45", "#8a3346", "#3f7a6a"), ((0.10, 0.36), (0.36, 0.62), (0.62, 0.9))):
            r.fill(c, r.box(a + (x1 - x0) / 3 * q0, y0 + 0.08, a + (x1 - x0) / 3 * q1, y0 + 0.62), 0.75)


def snow(r, x0, y0, x1, y1):
    for i, c in enumerate(("#f4f0e4", "#d8a23c", "#b5532f", "#f4f0e4", "#7fa65a")):                     # what the infants cut out of paper
        r.fill(c, r.oval(x0 + 0.3 + i * 0.47, y0 + 0.62 + 0.12 * (i % 2), 0.10, 0.12), 0.9)


def trophies(r):
    r.fill(WOOD)
    r.mottle(0.1, 0.8, 0.08)
    r.fill("#1e2624", r.box(0.10, 0.45, 2.30, 1.90))
    for y in (0.45, 0.95, 1.42):
        r.fill("#6a4a30", r.box(0.10, y - 0.03, 2.30, y))
        for i in range(5):
            x, h = 0.30 + i * 0.44 + r.rng.uniform(-0.06, 0.06), r.rng.uniform(0.16, 0.36)
            c = "#d0a548" if r.rng.random() < 0.7 else "#c4c8c8"
            r.fill(c, r.poly([(x - 0.05, y), (x + 0.05, y), (x + 0.02, y + h * 0.4), (x + 0.10, y + h), (x - 0.10, y + h), (x - 0.02, y + h * 0.4)]))
            r.light(r.box(x - 0.05, y + h * 0.5, x - 0.02, y + h), "#ffffff", 0.6)
    r.light(r.line(0.4, 0.5, 1.1, 1.9, 0.14, 0.05), "#cfe6e6", 0.25)
    r.fill("#5b3a22", r.box(1.18, 0.45, 1.22, 1.9))
    r.raised(0.1, 0.06, 1.15, 0.36, 0.03, sunk=True)
    r.raised(1.25, 0.06, 2.3, 0.36, 0.03, sunk=True)


def hoppers(r):
    """The cereal works' gift: three hoppers, no charge."""
    r.fill("#b0b5b6")
    r.fill("#8f9698", r.box(0, 0.80, 2.8, 0.86))
    for i, (c, w) in enumerate(zip(("#d8a23c", "#b5532f", "#7fa65a"), ("OATS", "PUFFS", "RINGS"))):
        x = 0.1 + i * 0.93
        r.fill("#3a4446", r.box(x, 1.05, x + 0.76, 2.55))
        r.fill(c, r.box(x + 0.06, 1.30, x + 0.70, 2.30 - 0.22 * i))
        r.mottle(0.05, 0.05, 0.12)
        r.fill("#b0b5b6", r.poly([(x, 1.05), (x + 0.76, 1.05), (x + 0.76, 1.40), (x + 0.48, 1.12), (x + 0.28, 1.12), (x, 1.40)]))
        r.light(r.line(x + 0.12, 1.4, x + 0.24, 2.4, 0.07, 0.03), "#ffffff", 0.35)
        r.fill("#efe8d6", r.box(x + 0.06, 0.45, x + 0.70, 0.70))
        r.letters(w, x + 0.38, 0.51, 0.13, "#8a3324", serif=False, gap=0.18)


def build():
    oc.reset()
    b = Civic(NAME, cv.Sheet(1024, 1280, seed=1894), ROOMS, px=44)
    m = paint(b)
    box = lambda c, s, n, **k: b.block(c, s, n, **k)
    tm = (TX0 + TX1) / 2

    # --- the ground: floors, the forecourt, the yard ---
    b.pad(W, E, N, -1.5, "floor")
    b.pad(W, E, -1.5, 1.5, "flags")
    b.pad(W, TX0, 1.5, S, "floor")
    b.pad(TX0, TX1, 1.5, TZ1, "flags")
    b.pad(TX1, E, 1.5, S, "floor")
    b.pad(E, HX1, HN, HS, "floor")
    b.skirt(W, E, N, S, "stone", sides="nsew", out=0.05)
    b.skirt(TX0, TX1, S, TZ1, "stone", sides="sew", out=0.05)
    b.skirt(E, HX1, HN, HS, "stone", sides="nse", out=0.05)
    b.pad(TX0 - 0.6, TX1 + 0.6, TZ1, 16.8, "flags", edge="paving", sides="sw")
    b.pad(TX1 + 0.6, 13.6, 12.2, 16.8, "flags", edge="paving", sides="nse")
    b.pad(-29.6, TX0 - 0.6, 14.6, 16.8, "flags", edge="paving", sides="nsw")
    b.pad(-17.0, 28.0, -16.9, HN, "asphalt", edge="paving")
    b.pad(-17.0, E, HN, N, "asphalt", edge="paving", sides="w")

    # --- the old school's walls ---
    g, u = m["g"], m["u"]
    kin, uin = m["in"], m["in_arch"]
    gw = lambda us, w=1.4, k=0: [(x, w, 1.1, 3.6, g[(i * 2 + k) % 3], kin) for i, x in enumerate(us)]
    uw = lambda us, w=1.4, k=0: [(x, w, 5.4, 8.1, u[(i * 2 + k) % 3], uin) for i, x in enumerate(us)]
    front_g = gw((-21.6, -19.9, -18.2, -16.5)) + gw((-12.9, -11.4), 1.0, 1) + gw((-2.2, -0.5, 1.2), k=1) + gw((5.2, 6.9, 8.6, 10.3), k=2)
    front_u = uw((-22.0, -20.3)) + uw((-17.2, -15.5, -13.8), k=1) + uw((-11.5,), 1.1) + uw((-2.4, -0.7, 1.0), k=2) + uw((5.0,), 1.0) + uw((7.6, 9.3), k=1)
    hall_door, room_door = (tm, 2.4, 0.0, 3.0), (tm, 1.4, F1, F1 + 2.3)
    small = m["small"]
    back_g = gw((-21.9, -20.2, -18.5, -16.8), k=1) + [(-13.2, 0.9, 2.3, 3.5, small, small), (-10.8, 0.9, 2.3, 3.5, small, small)] + gw((-3.3, -1.6, 0.1, 1.8)) + gw((7.0, 8.7, 10.4), k=2)
    back_u = uw((-21.6, -19.9, -18.2), k=1) + uw((-15.0, -13.3, -11.6)) + uw((-3.0, -1.3, 0.4), k=2) + uw((4.6,), 1.0) + uw((8.0, 9.7), k=1)
    stairwin = (-7.0, 2.6, 3.4, 7.6, m["stair"], m["in_wide"])
    yard_door = (4.2, 1.3, 0.0, 2.4)
    west = [(0.0, 1.5, 1.1, 3.6, g[1], kin), (-6.3, 1.3, 1.1, 3.6, g[0], kin), (-4.0, 1.3, 1.1, 3.6, g[2], kin), (0.0, 1.5, 5.4, 8.1, u[2], uin), (-6.0, 1.4, 5.4, 8.1, u[0], uin)]
    bays = [(4.5, 4.2, 0.0, 3.7), (4.5, 4.2, F1, 8.1)]
    east = [(7.0, 1.4, 1.1, 3.6, g[0], kin), (0.0, 1.5, 5.9, 8.1, u[1], uin), (0.0, 1.8, 0.0, 2.6)]
    hidden = {"s": [(TX0, TX1)], "w": [(2.1, 6.9)], "e": [(N, HS)]}
    for along, at, a, c, out, gaps, side in (("x", S - T / 2, W, E, 1, front_g + front_u + [hall_door, room_door], "s"), ("x", N + T / 2, W, E, -1, back_g + back_u + [stairwin, yard_door], "n"),
                                             ("z", W + T / 2, N, S, -1, west + bays, "w"), ("z", E - T / 2, N, S, 1, east, "e")):
        hide = hidden.get(side, [])
        b.wall(along, at, a, c, 0.0, 1.0, out, "stone", gaps=gaps, skip_out=hide)
        b.wall(along, at, a, c, 1.0, F1, out, "brick", gaps=gaps, skip_out=hide if side != "e" else [(N, HS)])
        b.wall(along, at, a, c, F1, EAVE, out, "brick", gaps=gaps, skip_out=hide if side != "e" else [], base=F1)
        b.wall(along, at, a, c, 0.04, F1 - 0.25, out, None, "lined", gaps=gaps, solid=False, reveal=None)
        b.wall(along, at, a, c, F1, EAVE - 0.2, out, None, "lined", gaps=gaps, solid=False, reveal=None)
        spans = {"s": [(W, TX0), (TX1, E)], "n": [(W, E)], "w": [(N, 2.1), (6.9, S)], "e": [(HS, S)]}[side]
        for q0, q1 in spans:                                              # the stone course, and the heavy one under the eaves
            for y, h, d in ((4.12, 0.26, 0.05), (8.42, 0.38, 0.16)):
                c_, s_ = (((q0 + q1) / 2, y + h / 2, at + out * (T / 2 + d / 2)), (q1 - q0 + 0.1, h, d)) if along == "x" else ((at + out * (T / 2 + d / 2), y + h / 2, (q0 + q1) / 2), (d, h, q1 - q0 + 0.1))
                b.block(c_, s_, "band", sides=side + ("u" if y < 5 else "d"))
    b.leaf("x", N + T / 2, yard_door, -1, m["door"], "wood")
    b.slope([(3.0, 2.95, N), (5.4, 2.95, N), (5.4, 2.65, N - 1.5), (3.0, 2.65, N - 1.5)], "slate", under="wood", edge="copper", thick=0.08, solid=False, edges=(1, 2, 3))
    for x in (3.1, 5.3):
        b.beam((x, 2.6, N - 1.4), (x, 1.9, N), 0.06, 0.06, b.m["iron"])

    # --- the infants' bay on the west: three sides of an octagon, two storeys, its own cap ---
    bay = [(W, 2.1), (W - 2.3, 3.2), (W - 2.3, 5.8), (W, 6.9)]
    for p, q in zip(bay, bay[1:]):
        dx, dz = q[0] - p[0], q[1] - p[1]
        long = math.hypot(dx, dz)
        nx, nz = dz / long, -dx / long
        if nx < 0:
            nx, nz = -nx, -nz                                              # towards the room
        k = 0.24
        pi, qi = (p[0] + nx * k, p[1] + nz * k), (q[0] + nx * k, q[1] + nz * k)
        for y0, y1, name, pic in ((0.0, 0.95, "stone", None), (0.95, 3.62, "brick", m["bay"]), (3.62, F1, "brick", None), (F1, 5.26, "brick", None), (5.26, 7.93, "brick", m["bay"]), (7.93, EAVE + 0.1, "brick", None)):
            out_ = [(p[0], y0, p[1]), (q[0], y0, q[1]), (q[0], y1, q[1]), (p[0], y1, p[1])]
            in_ = [(qi[0], y0, qi[1]), (pi[0], y0, pi[1]), (pi[0], y1, pi[1]), (qi[0], y1, qi[1])]
            if pic:
                b.picture(out_, pic)
                b.picture(in_, m["in_wide"])
            else:
                b.poly(out_, name, look=(-nx, 0, -nz), base=0.0 if y0 < F1 else F1)
                b.poly(in_, "plaster" if y0 > 1 else "lined", look=(nx, 0, nz))
        b.loft([(x, 0.0, z) for x, z in (p, q, qi, pi)], [(x, 8.9, z) for x, z in (p, q, qi, pi)], solid=True, seen=False)
        b.poly([(p[0] - nx * 0.06, 4.12, p[1] - nz * 0.06), (q[0] - nx * 0.06, 4.12, q[1] - nz * 0.06), (q[0] - nx * 0.06, 4.38, q[1] - nz * 0.06), (p[0] - nx * 0.06, 4.38, p[1] - nz * 0.06)], "band", look=(-nx, 0, -nz))
    out_bay = [(W, 1.6), (W - 2.75, 2.95), (W - 2.75, 6.05), (W, 7.4)]
    for p, q in zip(out_bay, out_bay[1:]):
        b.poly([(p[0], 8.95, p[1]), (q[0], 8.95, q[1]), (W + 0.6, 12.6, 4.5)], "slate", look=(-1, 1, 0))
        b.poly([(p[0], 8.80, p[1]), (q[0], 8.80, q[1]), (q[0], 8.95, q[1]), (p[0], 8.95, p[1])], "copper", look=(p[0] + q[0] - 2 * W, 0, p[1] + q[1] - 9.0))
    b.poly([(x, 8.80, z) for x, z in out_bay], "wood", look=(0, -1, 0))
    for y0, y1, name in ((0.0, 0.04, "floor"), (F1 - 0.25, F1, "floor"), (EAVE - 0.2, EAVE, None)):
        if name:
            b.poly([(x, y1, z) for x, z in bay], name, look=(0, 1, 0))
        if y0:
            b.poly([(x, y0, z) for x, z in bay], "plaster", look=(0, -1, 0))
        b.slab(bay, y0, y1, b.first, solid=True, seen=False)

    # --- floors and ceilings ---
    hole = (-8.9, -5.1, N + T, -2.7)
    b.floor(W + T, E - T, N + T, S - T, F1, "floor", [hole], under="plaster", edge="wood")
    b.floor(W + 0.1, E - 0.1, N + 0.1, S - 0.1, EAVE, None, thick=0.2, under="plaster")
    b.floor(TX0 + 0.3, TX1 - 0.3, S - T, TZ1 - 0.3, F1, "floor", under="wood")
    b.floor(TX0 + 0.2, TX1 - 0.2, S - 0.1, TZ1 - 0.2, EAVE, None, thick=0.2, under="plaster")

    # --- the slate roof ---
    o, xa, xb = 0.6, -16.6, 4.4                                            # the ridge's ends
    ye = EAVE - 0.05
    c = [(W - o, ye, N - o), (E + o, ye, N - o), (E + o, ye, S + o), (W - o, ye, S + o)]
    ra, rb = (xa, RIDGE, 0.0), (xb, RIDGE, 0.0)
    for pts in ([c[3], c[2], rb, ra], [c[1], c[0], ra, rb], [c[2], c[1], rb], [c[0], c[3], ra]):
        b.slope(pts, "slate", edge="copper", thick=0.18, edges=(0,))
    ys = ye - 0.18
    for way, x0, x1, z0, z1 in (("s", W - o, E + o, S, S + o), ("n", W - o, E + o, N - o, N), ("w", W - o, W, N, S), ("e", E, E + o, N, S)):
        b.rect("d", x0, x1, z0, z1, ys, "wood")                            # the soffit
    for p, q in ((ra, rb), (c[3], ra), (c[0], ra), (c[1], rb), (c[2], rb)):
        b.beam(p, q, 0.26, 0.14, b.m["copper"])

    def dormer(x, z, out, w, y0, y1, pic, deep):
        side = "s" if out > 0 else "n"
        b.show(side, x - w / 2 - 0.2, x + w / 2 + 0.2, y0, y1, z, pic)
        rise = (w + 0.9) * 0.55
        b.poly([(x - w / 2 - 0.2, y1, z), (x + w / 2 + 0.2, y1, z), (x, y1 + rise * 0.82, z)], "paper", look=(0, 0, out))
        zb = z - out * deep
        for k in (-1, 1):
            xk = x + k * (w / 2 + 0.2)
            b.poly([(xk, y0, z), (xk, y1, z), (xk, y1, zb), (xk, y0, zb)], "slate", look=(k, 0, 0))
            xe = x + k * (w / 2 + 0.45)
            b.slope([(xe, y1 - 0.02, z + out * 0.3), (x, y1 + rise, z + out * 0.3), (x, y1 + rise, zb), (xe, y1 - 0.02, zb)], "slate", edge="trim", thick=0.12, solid=False, edges=(0, 3) if k * out < 0 else (0, 3))
        b.hit((x, (y0 + y1) / 2, z - out * deep / 2), (w + 0.4, y1 - y0, deep))
    dormer(-18.2, 6.6, 1, 2.6, 10.4, 12.2, m["dormer"], 4.0)
    dormer(1.9, 6.9, 1, 1.4, 10.2, 11.7, m["dormer1"], 3.4)
    dormer(6.4, 6.9, 1, 1.4, 10.2, 11.7, m["dormer1"], 3.4)
    dormer(-11.0, -6.8, -1, 1.5, 10.2, 11.7, m["dormer1"], 3.4)
    dormer(-1.4, -6.4, -1, 3.0, 10.5, 12.0, m["dormer"], 3.6)
    for x, z, h, low in ((-22.0, -3.6, 15.0, 9.6), (8.3, -3.0, 16.6, 11.4), (10.0, 4.0, 14.2, 9.6)):
        box((x, (h + low) / 2, z), (1.1, h - low, 0.8), "brick", sides="nsew")
        box((x, h - 0.45, z), (1.3, 0.34, 1.0), "band", sides="nsewud")
        box((x, h + 0.12, z), (0.55, 0.36, 0.45), "orange")

    # --- the tower ---
    tt, zt = 0.45, TZ1 - 0.225
    arch = (tm, 2.8, 0.0, 3.9)
    pair = [(tm - 0.95, 1.3, 5.5, 8.0, u[0], uin), (tm + 0.95, 1.3, 5.5, 8.0, u[2], uin)]
    slit = [(tm + 1.1, 0.7, 9.6, 11.4, small)]
    bell = m["bell"]
    b.wall("x", zt, TX0, TX1, 0.0, 1.0, 1, "stone", gaps=[arch], t=tt)
    b.wall("x", zt, TX0, TX1, 1.0, F1, 1, "brick", gaps=[arch], t=tt)
    b.wall("x", zt, TX0, TX1, F1, EAVE, 1, "brick", gaps=pair, t=tt, base=F1)
    b.wall("x", zt, TX0, TX1, EAVE, 12.9, 1, "brick", gaps=slit, t=tt)
    b.wall("x", zt, TX0, TX1, 12.9, 16.6, 1, "brick", gaps=[(tm, 2.6, 13.6, 16.2, bell)], t=tt)
    b.wall("x", zt, TX0, TX1, 0.04, F1 - 0.25, 1, None, "lined", gaps=[arch], t=tt, solid=False, reveal=None)
    b.wall("x", zt, TX0, TX1, F1, EAVE - 0.2, 1, None, "lined", gaps=pair, t=tt, solid=False, reveal=None)
    b.open_arch("x", zt, arch, 1, "brick", "plaster", "trim", wide=0.5, t=tt)
    for x, out in ((TX0 + tt / 2, -1), (TX1 - tt / 2, 1)):
        gaps = [(11.6, 1.0, 1.4, 3.2, small), (11.6, 1.3, 5.5, 8.0, u[1])] if out < 0 else [(12.0, 1.0, 1.4, 3.2, small), (10.9, 1.3, 5.5, 8.0, u[0])]
        b.wall("z", x, S, TZ1, 0.0, 1.0, out, "stone", t=tt)
        b.wall("z", x, S, TZ1, 1.0, F1, out, "brick", gaps=gaps[:1], t=tt)
        b.wall("z", x, S, TZ1, F1, EAVE, out, "brick", gaps=gaps[1:], t=tt, base=F1)
        b.wall("z", x, 8.0, TZ1, EAVE, 12.9, out, "brick", t=tt)
        b.wall("z", x, 8.0, TZ1, 12.9, 16.6, out, "brick", gaps=[(11.0, 2.6, 13.6, 16.2, bell)], t=tt)
        b.wall("z", x, S - T, TZ1 - tt, 0.04, F1 - 0.25, out, None, "lined", t=tt, solid=False)
        b.wall("z", x, S - T, TZ1 - tt, F1, EAVE - 0.2, out, None, "lined", t=tt, solid=False)
    b.wall("x", 8.0 + tt / 2, TX0, TX1, EAVE, 12.9, -1, "brick", t=tt)
    b.wall("x", 8.0 + tt / 2, TX0, TX1, 12.9, 16.6, -1, "brick", gaps=[(tm, 2.6, 13.6, 16.2, bell)], t=tt)
    for y, d in ((4.12, 0.06), (8.5, 0.08), (12.76, 0.12), (16.35, 0.3)):
        z0 = 8.0 if y > 9 else S
        box((tm, y + 0.14, (z0 - d * (y > 9) + TZ1 + d) / 2), (6.0 + 2 * d, 0.28, TZ1 + d - z0 + d * (y > 9)), "band", sides="sew" + ("n" if y > 9 else "") + ("ud" if d > 0.1 else ""))
    b.disc("s", (tm - 0.9, 10.7, TZ1 + 0.05), 0.95, "clock", sides=12, uv=m["clock"])
    b.disc("n", (tm, 11.9, 7.95), 0.95, "clock", sides=12, uv=m["clock"])
    for (y0, h0), (y1, h1) in (((16.75, 3.65), (17.7, 2.85)), ((17.7, 2.85), (24.4, 0.04))):
        for dx, dz in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            pts = [(tm + dx * h0 + dz * h0, y0, 11.0 + dz * h0 + dx * h0), (tm + dx * h0 - dz * h0, y0, 11.0 + dz * h0 - dx * h0),
                   (tm + dx * h1 - dz * h1, y1, 11.0 + dz * h1 - dx * h1), (tm + dx * h1 + dz * h1, y1, 11.0 + dz * h1 + dx * h1)]
            b.poly(pts, "slate", look=(dx, 0.5, dz))
    b.rect("d", tm - 3.65, tm + 3.65, 7.35, 14.65, 16.75, "wood")
    b.solid.prism(cv.bl((tm, 16.75, 11.0)) + (7.3, 7.3), cv.bl((tm, 24.4, 11.0)) + (0.12, 0.12), b.first)
    box((tm, 25.0, 11.0), (0.1, 1.5, 0.1), "copper", sides="nsew")
    b.beam((tm - 0.7, 25.2, 11.0), (tm + 0.6, 25.2, 11.0), 0.05, 0.05, b.m["copper"])
    b.show("s", tm + 0.25, tm + 0.75, 25.1, 25.45, 11.02, b.paints["gilt"].region)     # a weathervane
    b.show("n", tm + 0.25, tm + 0.75, 25.1, 25.45, 10.98, b.paints["gilt"].region)
    b.show("s", tm - 1.8, tm + 1.8, 4.5, 5.16, TZ1 + 0.07, m["name"])
    # the doors behind the arch stand open into the hall
    b.leaf("x", S - T / 2, hall_door, 1, m["door"], "wood", leaves=2)
    b.show("e", 9.5, 12.9, 1.45, 2.15, TX0 + tt + 0.03, m["pinned"])
    box((TX0 + 0.75, 0.24, 11.0), (0.5, 0.40, 2.6), "wood", solid=True, sides="nseu")
    box((tm, 4.0, 11.5), (0.5, 0.24, 0.5), "lamp", sides="nsewd")

    # --- inside, the ground floor ---
    c0 = F1 - 0.25

    def part(along, at, a, c, y0, y1, gaps=()):
        b.wall(along, at, a, c, y0, y1, 1, "lined", "lined", gaps=[(p, w, y0 - 0.04 if y0 < 1 else y0, y0 + 2.2) for p, w in gaps], t=0.16)
    for q in (("x", 1.5, W + T, TX0 + 0.1, [(-15.3, 1.1), (-11.0, 1.0)]), ("x", 1.5, TX1 - 0.1, E - T, [(2.4, 1.1), (4.8, 1.1)]),
              ("x", -1.5, W + T, -9.0, [(-16.0, 1.1), (-14.0, 1.0), (-10.2, 1.0)]), ("x", -1.5, -5.0, E - T, [(-3.9, 1.1), (4.2, 1.5), (6.2, 1.1)])):
        part(*q[:4], 0.04, c0, q[4])
    for x, z0, z1 in ((-14.1, 1.5, S - T), (TX0, 1.5, S - T), (TX1, 1.5, S - T), (3.6, 1.5, S - T),
                      (-14.9, N + T, -1.5), (-12.0, N + T, -1.5), (-9.0, N + T, -1.5), (-5.0, N + T, -1.5), (3.1, N + T, -1.5), (5.3, N + T, -1.5)):
        part("z", x, z0, z1, 0.04, c0)
    D = m["desks"]
    room = lambda rect, y, way, pic, cols, rows, **k: D.room(rect, y, way, m[pic], cols, rows, teacher="wood", **k)
    room((W + T, -14.2, 1.6, S - T), 0.04, "e", "board", 3, 4, first=2.7, skip=((2, 3), (1, 3)))
    room((TX1 + 0.1, 3.5, 1.6, S - T), 0.04, "w", "board2", 3, 3, first=2.6)
    room((3.7, E - T, 1.6, S - T), 0.04, "e", "board", 3, 3, first=2.6, skip=((0, 2),))
    room((W + T, -15.0, N + T, -1.6), 0.04, "w", "board2", 3, 4, first=2.5, skip=((0, 3), (2, 3)))
    room((-4.9, 3.0, N + T, -1.6), 0.04, "e", "board", 3, 3, first=2.6, skip=((2, 2),))
    # the office: a counter, a desk, the drawers of names
    box((-12.1, 0.52, 3.9), (2.6, 1.04, 0.5), "wood", solid=True)
    box((-12.6, 0.38, 7.2), (1.5, 0.76, 0.8), "wood", solid=True)
    D.chair(-12.6, 0.04, 6.4, "s")
    box((-10.3, 0.7, 7.6), (0.5, 1.4, 1.6), "steel", solid=True)
    # the library, in what was the nurse's room
    for z in (-7.6, -5.9, -4.2):
        box((9.4, 0.8, z), (3.6, 1.6, 0.4), "wood", solid=True, pics={"s": m["books"], "n": m["books"]})
    box((6.7, 0.40, -6.6), (1.0, 0.72, 1.8), "wood", solid=True)
    # washrooms
    cv.stalls(b, -14.7, -12.3, N + T, 0.04, 2, "s", "stall", "tile")
    cv.stalls(b, -11.8, -9.3, N + T, 0.04, 2, "s", "stall", "tile")
    for x in (-12.35, -9.4):
        box((x, 0.8, -4.4), (0.4, 0.2, 1.6), "tile", solid=True, sides="nsewud")
    # the hall: coats on their pegs, the trophy case
    for x0, x1, z, side in ((-23.2, -16.2, 1.40, "n"), (-23.0, -17.0, -1.40, "s"), (-3.0, 1.4, 1.40, "n"), (6.9, 11.0, -1.40, "s")):
        b.show(side, x0, x1, 0.72, 1.72, z, m["coats"].uv(0, 0, x1 - x0, 1.0))
    box((TX0 + 0.33, 1.02, 5.0), (0.5, 2.0, 2.4), "wood", solid=True, pics={"e": m["trophy"]}, sides="nseu")
    for y in (c0, EAVE - 0.2):
        for x in (-20.0, -14.6, -7.2, -0.6, 5.0, 9.6):
            if y > c0 or x != -7.2:
                box((x, y - 0.55, 0.0), (0.42, 0.22, 0.42), "lamp", sides="nsewd")
                box((x, y - 0.22, 0.0), (0.05, 0.44, 0.05), "iron", sides="nsew")

    # --- the stair: up to the tall window and back ---
    z_top, z_land = -2.7, -6.1
    b.stair("z", z_top, z_land, -8.9, -7.1, 0.04, 2.2, "wood", "string", under="plaster")
    b.floor(-8.9, -5.1, N + T, z_land, 2.2, "wood", thick=0.24, under="plaster")
    b.rect("s", -7.1, -5.1, 1.96, 2.2, z_land, "wood")
    b.stair("z", z_land, z_top, -6.9, -5.1, 2.2, F1, "wood", "string", under="plaster")
    b.rail((-7.0, 0.04, z_top), (-7.0, 2.2, z_land), "iron")
    b.rail((-7.0, 2.2, z_land), (-7.0, F1, z_top), "iron")
    b.rail((-8.9, F1, z_top), (-7.0, F1, z_top), "iron")
    b.rail((-8.8, 2.2, N + T + 0.12), (-5.2, 2.2, N + T + 0.12), "wood")

    # --- inside, the upper floor: the art room takes the whole front west of the tower ---
    c1 = EAVE - 0.2
    for q in (("x", 1.5, W + T, TX0 + 0.1, [(-12.0, 1.1), (-21.6, 1.1)]), ("x", 1.5, TX1 - 0.1, E - T, [(-2.9, 1.1), (10.6, 1.1)]),
              ("x", -1.5, W + T, -9.0, [(-17.5, 1.1), (-10.0, 1.1)]), ("x", -1.5, -5.0, E - T, [(-3.9, 1.1), (3.4, 1.1)])):
        part(*q[:4], F1, c1, q[4])
    for x, z0, z1 in ((TX0, 1.5, S - T), (TX1, 1.5, S - T), (3.9, 1.5, S - T), (-16.5, N + T, -1.5), (-9.0, N + T, -1.5), (-5.0, N + T, -1.5), (2.2, N + T, -1.5)):
        part("z", x, z0, z1, F1, c1)
    room((TX1 + 0.1, 3.8, 1.6, S - T), F1, "e", "board2", 3, 3, first=2.7, skip=((1, 1),))
    room((4.0, E - T, 1.6, S - T), F1, "w", "board", 3, 3, first=2.6)
    room((W + T, -16.6, N + T, -1.6), F1, "w", "board", 3, 2, first=2.6)
    room((-16.4, -9.1, N + T, -1.6), F1, "w", "board2", 3, 3, first=2.4, skip=((0, 2), (1, 2)))
    room((-4.9, 2.1, N + T, -1.6), F1, "e", "board", 3, 2, first=2.7)
    for x, z in ((-20.5, 5.0), (-16.8, 4.4), (-13.0, 6.0)):                 # the art room's tables
        box((x, F1 + 0.42, z), (2.4, 0.84, 1.2), "desk", solid=True, pics={"u": m["pinned"]})
        for s in (-1, 1):
            D.chair(x - 0.5 * s, F1, z + s * 0.95, "n" if s > 0 else "s")
    b.show("s", -22.9, -19.5, F1 + 1.4, F1 + 2.1, 1.62, m["pinned"])        # what they painted
    b.show("s", -17.4, -14.0, F1 + 1.4, F1 + 2.1, 1.62, m["pinned"])
    box((8.6, F1 + 0.5, -7.4), (4.0, 1.0, 1.0), "wood", solid=True)         # the store room: a costume trunk, maps, a globe
    box((3.0, F1 + 0.9, -6.6), (0.6, 1.8, 2.4), "wood", solid=True, pics={"e": m["books"]})
    b.seen.lathe(cv.bl((9.4, 0, -4.4))[:2], [(F1 + 0.55, 0.0), (F1 + 0.75, 0.28), (F1 + 1.05, 0.28), (F1 + 1.25, 0.0)], 6, b.m["green"])
    box((9.4, F1 + 0.3, -4.4), (0.3, 0.6, 0.3), "wood", sides="nsew")
    b.seen.lathe(cv.bl((-8.6, 0, 12.2))[:2], [(F1, 0.5), (F1 + 0.8, 0.5)], 8, b.m["red"])        # the tower room: the band's drum
    for i in range(3):
        D.chair(-6.9 + i * 0.9, F1, 11.2 + 0.3 * (i % 2), "w")

    # --- the 1924 hall ---
    hm = (E + HX1) / 2 + 0.6                                                # its ridge, not quite central
    G, B = m["gym"], m["gym_big"]
    hf = [(17.4, 1.7, 1.6, 4.9, G, m["in_wide"]), (20.9, 3.0, 1.2, 5.3, B, m["in_wide"]), (24.4, 1.7, 1.6, 4.9, G, m["in_wide"]), (28.2, 1.6, 0.0, 2.5)]
    hb = [(15.4, 2.4, 0.0, 2.8), (21.8, 2.0, 3.0, 5.0, m["gym_low"], m["in_wide"]), (26.6, 2.0, 3.0, 5.0, m["gym_low"], m["in_wide"])]
    he = [(z, 1.9, 1.9, 4.5, m["gym_low"], m["in_wide"]) for z in (-9.6, -6.6, -3.0, 0.2, 3.0)]
    end = [(E, HE), (HX1, HE), (hm, HR)]
    for at, out, gaps in ((HS - T / 2, 1, hf), (HN + T / 2, -1, hb)):
        b.wall("x", at, E, HX1, 0.0, HE, out, "brick_b", gaps=gaps)
        b.wall("x", at, E, HX1, 0.04, 4.14, out, None, "lined", gaps=gaps, solid=False, reveal=None)
        b.wall("x", at, E, HX1, 4.14, HE, out, None, "plaster", gaps=gaps, solid=False, reveal=None)
        b.gable_end("x", at, end, out, "brick_b", "plaster")
    b.leaf("x", HS - T / 2, hf[3], 1, m["door"], "wood", leaves=2)
    b.show("s", 27.0, 29.4, 2.72, 3.22, HS + 0.03, m["gymname"])
    b.leaf("x", HN + T / 2, hb[0], -1, m["door"], "wood", leaves=2)
    b.wall("z", HX1 - T / 2, HN, HS, 0.0, HE, 1, "brick_b", gaps=he)
    b.wall("z", HX1 - T / 2, HN, HS, 0.04, 4.14, 1, None, "lined", gaps=he, solid=False, reveal=None)
    b.wall("z", HX1 - T / 2, HN, HS, 4.14, HE, 1, None, "plaster", gaps=he, solid=False, reveal=None)
    for z in (-11.6, -8.1, -4.8, -1.4, 1.6, 4.6):
        box((HX1 + 0.2, 2.2, z), (0.5, 4.4, 0.6), "brick_b", solid=True, sides="nse")
        b.poly([(HX1 + 0.45, 4.4, z - 0.3), (HX1 + 0.45, 4.4, z + 0.3), (HX1, 4.8, z + 0.3), (HX1, 4.8, z - 0.3)], "trim", look=(1, 1, 0))
    b.wall("z", E + T / 2, HN, N, 0.0, HE, -1, "brick_b")
    b.wall("z", E + T / 2, HN, N, 0.04, 4.14, -1, None, "lined", solid=False)
    b.wall("z", E + T / 2, HN, N, 4.14, HE, -1, None, "plaster", solid=False)
    b.wall("z", E - T / 2 + 0.01, N, HS - T, 0.04, 4.14, 1, "lined", gaps=[east[2]], solid=False, reveal=None)
    b.rect("e", N, HS - T, 4.14, HE + 0.1, E + 0.01, "plaster")
    b.slope([(E - 0.4, HE - 0.1, HN - 0.4), (E - 0.4, HE - 0.1, HS + 0.4), (hm, HR + 0.15, HS + 0.4), (hm, HR + 0.15, HN - 0.4)], "slate", under="wood", edge="copper", thick=0.18, edges=(0, 1, 3))
    b.slope([(HX1 + 0.6, HE - 0.15, HS + 0.4), (HX1 + 0.6, HE - 0.15, HN - 0.4), (hm, HR + 0.15, HN - 0.4), (hm, HR + 0.15, HS + 0.4)], "slate", under="wood", edge="copper", thick=0.18, edges=(0, 1, 3))
    b.beam((hm, HR + 0.18, HN - 0.4), (hm, HR + 0.18, HS + 0.4), 0.3, 0.16, b.m["copper"])
    for z in (-8.4, 0.9):
        box((hm, HR + 0.5, z), (1.0, 1.0, 1.0), "copper", sides="nsew")
        b.gable((hm, HR + 1.0, z), (1.4, 1.4), 0.5, b.m["slate"], ridge="x", solid=False)
    for z in (-9.2, -5.6, -2.0, 1.6):                                       # iron trusses
        b.beam((E + 0.1, HE - 0.1, z), (HX1 - 0.3, HE - 0.1, z), 0.14, 0.14, b.m["iron"])
        b.beam((E + 0.4, HE + 0.05, z), (hm, HR - 0.25, z), 0.14, 0.18, b.m["iron"])
        b.beam((HX1 - 0.3, HE + 0.05, z), (hm, HR - 0.25, z), 0.14, 0.18, b.m["iron"])
        b.beam((hm, HE - 0.1, z), (hm, HR - 0.3, z), 0.08, 0.08, b.m["iron"])
    for x, z in ((16.6, -3.8), (24.8, -3.8), (16.6, 2.9), (24.8, 2.9), (20.7, -7.4)):
        box((x, HE - 0.3, z), (1.2, 0.12, 0.4), "lamp", sides="nsewd")
    b.leaf("z", E - T / 2, (0.0, 1.8, 0.0, 2.6), -1, m["door_in"], "wood", leaves=2)
    # the court runs north and south; lunch is laid at the south end
    for x0, x1, z0, z1 in ((15.0, 27.0, -11.24, -11.16), (15.0, 27.0, -1.04, -0.96), (14.96, 15.04, -11.2, -1.0), (26.96, 27.04, -11.2, -1.0), (19.2, 19.28, -11.2, -6.6), (22.7, 22.78, -11.2, -6.6), (19.2, 22.78, -6.64, -6.56)):
        b.rect("u", x0, x1, z0, z1, 0.052, "line")
    cv.hoop(b, 21.0, HN + T + 0.75, "s", m["hoop"], "iron", "orange")
    for z, x0 in ((0.6, 17.2), (2.6, 16.4)):
        for i in range(3):
            x = x0 + i * 3.1
            box((x, 0.72, z), (2.6, 0.08, 0.75), "desk")
            box((x, 0.36, z), (2.0, 0.64, 0.10), "dark", sides="ns")
            b.hit((x, 0.38, z), (2.6, 0.76, 0.75))
            for s in (-1, 1):
                box((x, 0.24, z + s * 0.62), (2.4, 0.42, 0.28), "wood")
    box((E + 0.75, 1.36, 2.85), (0.8, 2.64, 2.9), "steel", pics={"e": m["hoppers"]}, sides="nseu")
    b.hit((E + 0.75, 1.36, 2.85), (0.8, 2.7, 2.9))

    # --- the front: the bus canopy, the flag, the bicycle shed ---
    cx0, cx1, cz0, cz1 = -2.6, 13.2, 12.6, 15.8
    b.slope([(cx0, 3.3, cz0), (cx0, 2.95, cz1), (cx1, 2.95, cz1), (cx1, 3.3, cz0)], "copper", under="wood", edge="green", thick=0.14)
    for x in (-2.0, 1.8, 5.6, 9.2, 12.6):
        b.post(x, 14.9, 0.0, 3.0, 0.12, "iron")
        b.beam((x, 2.4, 14.9), (x, 3.05, 13.4), 0.07, 0.07, b.m["iron"])
    for x, w in ((3.7, 2.4), (10.9, 2.0)):
        box((x, 0.44, 13.3), (w, 0.07, 0.45), "wood", sides="nsewud")
        box((x, 0.21, 13.3), (w - 0.3, 0.42, 0.1), "iron", sides="ns")
        b.hit((x, 0.22, 13.3), (w, 0.45, 0.45))
    box((-0.1, 0.0, 16.9), (27.0, 0.24, 0.24), "band", sides="su")          # the kerb
    cv.flagpole(b, -13.2, 13.4, 9.5, "steel", m["flag"])
    sx0, sx1 = -30.4, -26.9
    b.slope([(sx0, 2.2, 8.6), (sx0, 2.2, 14.2), (sx1, 2.7, 14.2), (sx1, 2.7, 8.6)], "slate", under="wood", edge="iron", thick=0.08)
    for x, z, h in ((sx0 + 0.1, 8.8, 2.1), (sx0 + 0.1, 14.0, 2.1), (sx1 - 0.1, 8.8, 2.6), (sx1 - 0.1, 14.0, 2.6)):
        b.post(x, z, 0.0, h, 0.1, "iron")
    b.pad(sx0, sx1, 8.6, 14.2, "flags", edge="paving")
    for i, r in enumerate(("red", "yellow", "green")):                      # they lean in a row along the shed
        cv.bicycle(b, -30.0 + i * 0.75 + (0.35 if i > 1 else 0.0), 11.1 + 0.12 * (i % 3), r, m["wheel"])

    # --- the yard behind: a hoop on a post, hopscotch, a climbing frame, the bins ---
    cv.hoop(b, -11.6, -13.4, "e", m["hoop"], "iron", "orange", post=True)
    for i, (x, z) in enumerate(((-4.0, -15.6), (-4.0, -14.9), (-4.35, -14.2), (-3.65, -14.2), (-4.0, -13.5), (-4.35, -12.8), (-3.65, -12.8), (-4.0, -12.1))):
        b.rect("u", x - 0.32, x + 0.32, z - 0.32, z + 0.32, 0.06, "line")
        b.rect("u", x - 0.27, x + 0.27, z - 0.27, z + 0.27, 0.068, "asphalt")
    gx, gz = 8.6, -13.2
    for i in range(3):
        for j in range(2):
            box((gx + i * 1.35, 1.0, gz - j * 1.8), (0.06, 2.0, 0.06), "red", sides="nsew")
    for y in (0.95, 1.95):
        for j in range(2):
            box((gx + 1.35, y, gz - j * 1.8), (2.7, 0.05, 0.05), "red", sides="nsu")
        for i in range(3):
            box((gx + i * 1.35, y, gz - 0.9), (0.05, 0.05, 1.8), "red", sides="ewu")
    b.hit((gx + 1.35, 1.0, gz - 0.9), (2.7, 2.0, 1.8))
    for x in (24.6, 25.9, 27.2):
        box((x, 0.62, HN - 0.9), (1.0, 1.24, 0.9), "dark", solid=True, pics={k: m["bin"] for k in "new"})

    notes = ("Oxgate north side: Mill School, 1894, on a lot of about 61 x 34 m, painted. Two storeys of plum brick on a stone base under a steep slate roof (15.2 m), a bell tower left "
             "of the middle (24.4 m) with the step-free arched front door in its foot, a turret bay on the west, and the lighter-brick hall of 1924 on the east: gym and lunchroom, with three "
             "cereal hoppers the works fills. Both floors are walkable: a two-flight stair (35 degrees or less), classrooms, art room, office, library, washrooms, a passage to the yard. "
             "One image, 1024 across, painted by the script; the old school's brick is the role `wall`, for the game to tint. The rooms are a part of their own, `inside`, to be hidden by distance.")

    def far(f):
        f.box(W, E, 0, EAVE, N, S, "nsw")
        f.ridge(W - o, E + o, N - o, S + o, EAVE - 0.05, RIDGE, hip0=xa - W + o, hip1=E + o - xb)
        f.box(TX0, TX1, 0, 16.6, 8.0, TZ1, "nsew")
        for dx, dz in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            f.poly([(tm + dx * 3.65 + dz * 3.65, 16.7, 11 + dz * 3.65 + dx * 3.65), (tm + dx * 3.65 - dz * 3.65, 16.7, 11 + dz * 3.65 - dx * 3.65), (tm, 24.4, 11.0)], (dx, 0.4, dz))
        f.box(E, HX1 + 0.3, 0, HE, HN, HS, "nse")
        f.ridge(E, HX1 + 0.6, HN - 0.4, HS + 0.4, HE - 0.1, HR + 0.15, along="z", at=hm)
        for p, q in zip(bay, bay[1:]):
            f.poly([(p[0], 0, p[1]), (q[0], 0, q[1]), (q[0], 8.9, q[1]), (p[0], 8.9, p[1])], (p[0] + q[0] - 2 * W, 0, p[1] + q[1] - 9.0), proud=0.4)
        for p, q in zip(out_bay, out_bay[1:]):
            f.poly([(p[0], 8.9, p[1]), (q[0], 8.9, q[1]), (W + 0.6, 12.6, 4.5)], (-1, 1, 0))
        f.poly([(cx0, 3.3, cz0), (cx0, 2.95, cz1), (cx1, 2.95, cz1), (cx1, 3.3, cz0)], (0, 1, 0))
        f.poly([(cx0, 2.8, cz1), (cx1, 2.8, cz1), (cx1, 3.0, cz1), (cx0, 3.0, cz1)], (0, 0, 1))
        for x, z, h in ((-22.0, -3.6, 15.0), (8.3, -3.0, 16.6), (10.0, 4.0, 14.2)):
            f.box(x - 0.55, x + 0.55, 10.0, h, z - 0.4, z + 0.4, "nsew")
    b.finish(notes, tints={"wall": "#9a5b4c"}, shots=(("front", -25, 14, 0.82), ("back", 150, 18, 0.82)), middle=(0.0, 8.0, 0.0), far=far,
             eyes=((-7.0, 1.7, 15.5, 0), (-9.0, 1.7, 0.0, 270), (-15.0, 1.7, 7.5, 250), (13.5, 1.7, -10.5, 135), (-7.0, 6.1, 0.0, 0), (-11.5, 6.1, 7.5, 280)))


if __name__ == "__main__":
    build()
