"""Oxgate east side: South-east School, an elementary school of 1994 on its 55 x 40 m plot by the ballfield's
car park, painted.

    python3 art/build.py oxgate_southeast_school

Brick with cream courses under seamed slate-blue roofs: a two-storey classroom wing with its gables east and
west, a tall commons with its gable to the street, a porch with the clock, a half-octagon library bay. The
outline, the porch, the bay, the stair and what a body bumps into are shapes. Brick, windows, trim, lockers,
the books behind the bay's glass and the lettering are paint, in one image made here.

Game axes (x east, y up, z south), front to the south, zero at the ground floor.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import numpy as np
import oc_build as oc
import oc_painter as op
import oc_painter_civic as cv
from oc_painter_civic import Civic, inner_window, old, outer_window

NAME = "oxgate_southeast_school"
WX0, WX1, WZ0, WZ1 = -23.5, -2.0, -13.5, 7.5     # the commons, tall, its gable to the street
EX0, EX1, EZ0, EZ1 = -2.0, 23.5, -10.5, 9.5      # the classrooms, two storeys
T = 0.3
F1, EAVE, WEAVE = 4.0, 7.6, 5.6
RZ, RX = -0.5, -12.75                            # the two ridges
SX0, SX1, ZA, ZB = -1.62, 0.08, 7.2, 1.28        # the stair
RING = [(10.84, 9.5), (10.84, 12.02), (13.28, 14.46), (16.72, 14.46), (19.16, 12.02), (19.16, 9.5)]      # the library's bay
RING_IN = [(10.98, 9.2), (10.98, 11.96), (13.34, 14.32), (16.66, 14.32), (19.02, 11.96), (19.02, 9.2)]
RING_EAVE = [(10.42, 9.46), (10.42, 12.2), (13.1, 14.88), (16.9, 14.88), (19.58, 12.2), (19.58, 9.46)]

PLAIN = {
    "cream": "#dfd7c5", "slate": "#2b3c47", "steel": "#a9b0b4", "iron": "#2a2d30", "plaster": "#ece7dc", "wood": "#9e7449", "seat": "#2b5582", "lamp": "#fbf0c8", "line": "#efe9da",
    "reveal": "#c9bfac", "frame": "#2b3c47", "curtain": "#35556e", "bike": "#c0432e",
}


def paint(b):
    k = {}

    def lined(r):                                                               # cream gloss to the elbow, a blue line
        cv.lined(r, "#c9d0cc", "#ece7dc", 1.2, matchboard=False, rail="#2b5582", top=None, skirting="#3a4248")

    def carpet(r):
        r.fill("#3d5a73")
        r.mottle(0.05, 0.05, 0.2)
        for c, s in (("#c9a24a", 0.3), ("#a8483a", 0.7), ("#7fa3a0", 1.1)):                # the flecks everybody bought that year
            for _ in range(70):
                x, y = r.rng.uniform(0, r.mw), r.rng.uniform(0, r.mh)
                r.fill(c, r.line(x, y, x + 0.1, y + r.rng.uniform(-0.08, 0.08), 0.03), 0.7)

    def lino(r):
        cv.tiles(r, "#c6bba6", "#b4a78f", 0.6)
        r.fill("#5f7f8c", ((r.X % 6.2) < 0.6) * ((r.Y % 1.8) < 0.6), 0.6)
    cv.strips(b, 31, {
        "brick": (3.0, 33, lambda r: (op.brick(r, "wall"), cv.runs(r, 16, r.mh, (0.5, 2.0), "#8c857c", 0.25)), "wall", "zero"),
        "block": (1.0, 33, lambda r: (op.stone(r, "#dfd7c5"), r.mottle(0.06, 0.06, 0.12)), "painted", "zero"),
        "roof": (2.0, 30, lambda r: cv.seamed(r, "#3a5c76", every=0.5, stain="#22384a")),
        "lined": (3.3, 28, lined), "terrazzo": (1.6, 30, lambda r: (cv.tiles(r, "#cfc9bc", "#c4bdae", 0.8), r.mottle(0.05, 0.05, 0.12))),
        "carpet": (1.6, 28, carpet), "lino": (1.8, 28, lino), "stage": (1.2, 26, lambda r: cv.boards(r, "#9e7449", 0.14)),
        "paving": (1.6, 28, lambda r: cv.ground(r, "#a29e95", joint=1.6))})
    b.paints["roof"].slide = 0.0

    sl, tr = "#2b3c47", "#dfd7c5"
    art = lambda r, x0, y0, x1, y1: [r.fill(c, r.box(x0 + 0.2 + i * 0.42, y0 + 0.12 + 0.07 * (i % 2), x0 + 0.5 + i * 0.42, y0 + 0.5 + 0.07 * (i % 2)), 0.95) for i, c in enumerate(("#efe8d6", "#c9a24a", "#7fa3a0", "#efe8d6", "#a8483a")) if x0 + 0.5 + i * 0.42 < x1]
    b.windows = {}
    for (w, h), c, n, q in (((2.4, 1.95), 3, 2, dict(blinds=(0.35, 0.1, 0.35), extra=art)), ((2.2, 1.85), 3, 2, dict(blinds=(0.0, 0.5, 0.2), seed=1.0)), ((1.65, 1.9), 2, 2, dict(blinds=(0.2, 0.0), seed=2.0)),
                            ((2.2, 2.75), 3, 3, dict(blinds=(), seed=3.0, glow=0.25)), ((2.8, 3.2), 3, 3, dict(blinds=(), seed=4.0, glow=0.25)), ((1.8, 2.45), 2, 3, dict(blinds=(), seed=5.0)),
                            ((2.4, 2.45), 2, 3, dict(blinds=(), seed=5.5)), ((2.0, 1.05), 2, 1, dict(blinds=(), seed=6.0))):
        b.windows[(w, h)] = (outer_window(b, w, h, c, n, sl, tr, meet=None, joints=0, sides=0.10, sill=0.13, head=0.21, px=36, **q),
                             inner_window(b, w, h, c, n, frame="#2b3c47", wall="#ece7dc", px=24, meet=None, seed=q.get("seed", 0.0)))
    b.doors = {}
    r = b.piece(1.0, 2.4, 38, name="door leaf")
    r.fill("#35556e")
    r.raised(0, 0, 1.0, 2.4, 0.03)
    cv.lights(r, 0.14, 1.0, 0.86, 2.24, 1, 1, "#2b3c47", 0.03, (), 0.3, night=False)
    cv.lights(r, 0.14, 0.30, 0.86, 0.86, 1, 1, "#2b3c47", 0.03, (), 0.9, night=False)
    r.fill("#a9b0b4", r.box(0.08, 0.90, 0.92, 0.96))
    r.fill("#a9b0b4", r.box(0.04, 0.03, 0.96, 0.24))
    b.doors["door"] = r

    r = b.piece(3.45, 3.45, 38, name="library window")                          # one side of the bay to the top of its glass, books behind
    op.stone(r, "#dfd7c5")
    r.shade(r.box(0, 0, 3.45, 0.2), op.STAIN, 0.4)
    r.fill("#e9e2d2", r.box(0, 0.93, 3.45, 1.03) + r.box(0, 3.38, 3.45, 3.45))
    r.shade(r.box(0, 0.88, 3.45, 0.93), op.NIGHT, 0.5)

    def stacks(q, x0, y0, x1, y1):
        cv.shelves(q, x0 + 0.15, y0, x1 - 0.15, y0 + 1.45, 3, lambda s, a, c, y, h, i: [s.fill(("#7c3930", "#35556e", "#c9a24a", "#54733c", "#d9cba8")[int(s.rng.integers(5))], s.box(u, y, u + 0.055, y + h * s.rng.uniform(0.6, 0.9))) for u in _steps(a, c, 0.06)], back="#4a3a2c", wood="#9e7449")
        for x in (0.9, 2.5):
            cv.lamp_in(q, x, y1 - 0.75, y1)
    cv.show_window(r, 0.0, 1.03, 3.45, 3.38, stacks, frame=sl, cols=2, warm="#9a7a50", dark="#4c3c2e", floor="#3d5a73", seed=0.5)
    k["bay"] = r
    r = b.piece(3.45, 3.45, 24, name="library window inside")
    r.fill("#ece7dc")
    r.shade(r.box(0, 0, 3.45, 0.12), op.NIGHT, 0.5)
    cv.daylight(r, 0.0, 1.0, 3.45, 3.4, 2, 1, "#2b3c47", 0.06, seed=2.0)
    r.fill("#9e7449", r.box(0, 0.93, 3.45, 1.0))
    k["bay_in"] = r
    r = b.piece(4.2, 0.5, 48, name="school name")
    cv.signboard(r, "SOUTH-EAST SCHOOL", "#f1eadb", "#2b5582", edge="#2b5582", serif=False)
    k["name"] = r
    r = b.piece(1.0, 1.0, 52, name="clock")
    cv.clock(r, "#f1eadb", "#2b3c47", at=(8, 25))
    k["clock"] = r
    r = b.piece(1.2, 1.2, 36, name="gable vent")
    r.fill("#dfd7c5")
    r.fill("#2b3c47", r.oval(0.6, 0.6, 0.45, 0.45))
    r.light(r.oval(0.6, 0.6, 0.45, 0.45) * ((r.Y / 0.12) % 1.0 < 0.35), "#8fa6b4", 0.6)
    k["vent"] = r
    r = b.piece(2.94, 1.76, 30, name="lockers")
    cv.locker_fronts(r, "#2b5582", 7)
    k["lockers"] = r
    for i, w in enumerate((("SPELLING", "FRIDAY"), ("7 X 8 = 56", "STILL"))):
        r = b.piece(4.2, 1.16, 30, name=f"whiteboard {i + 1}")
        cv.blackboard(r, w, colour="#f0f2f2", frame="#a9b0b4", chalk=("#2b5582", "#a8483a")[i])
        k["wb%d" % i] = r
    r = b.piece(2.8, 1.64, 32, name="bookcase")
    cv.books(r, "#9e7449", 4)
    k["books"] = r
    r = b.piece(3.0, 1.1, 30, name="pin board")
    cv.pinned(r, "#5f7f8c", n=7)
    k["pinned"] = r
    r = b.piece(2.4, 1.0, 28, name="desk front")
    r.fill("#9e7449")
    r.raised(0.05, 0.08, 1.17, 0.94, 0.03)
    r.raised(1.23, 0.08, 2.35, 0.94, 0.03)
    k["front"] = r
    r = b.piece(1.7, 1.0, 28, name="flag")
    r.fill("#2b5582")
    r.fill("#f1eadb", r.box(0, 0.38, 1.7, 0.62))
    r.fill("#c9a24a", r.oval(0.85, 0.5, 0.26, 0.26))
    k["flag"] = r
    r = b.piece(0.6, 0.6, 36, name="bicycle wheel")
    cv.wheel_face(r)
    k["wheel"] = r
    r = b.piece(1.6, 3.2, 26, name="stage curtain")
    r.fill("#35556e")
    f = np.sin(r.X * 2 * math.pi / 0.2)
    r.shade(np.clip(-f, 0, 1), op.NIGHT, 0.55)
    r.light(np.clip(f - 0.3, 0, 1), "#8fb0c4", 0.25)
    k["curtain"] = r
    b.plains(PLAIN)
    b.paint("wheel", k["wheel"])
    b.desks = cv.Desks(b, "#c4a273", "#2b5582", "#8c9296", px=36)
    b.tables = cv.tables(b, "#c4a273", "#3a4248")
    b.levels, b.casing_role, b.edge_role, b.string = [0.04, F1], "slate", "cream", "slate"
    return k


def _steps(a, c, d):
    return [a + d * i for i in range(int((c - a) / d))]


def build():
    oc.reset()
    rooms = [(WX0 + 0.1, WX1 - 0.1, 0.0, WEAVE - 0.02, WZ0 + 0.1, WZ1 - 0.1), (EX0 + 0.1, EX1 - 0.1, 0.0, EAVE - 0.02, EZ0 + 0.1, EZ1 - 0.1), cv.prism(RING_IN, 0.0, 4.5)]
    b = Civic(NAME, cv.Sheet(1024, 1408, seed=1994), rooms, px=38)
    k = paint(b)
    m = b.m

    # --- the ground ---
    old.pad(b, WX0, WX1, WZ0, WZ1, "terrazzo")
    old.pad(b, EX0, EX1, EZ0, EZ1, "terrazzo")
    b.skirt(WX0, WX1, WZ0, WZ1, "block", sides="nsw")
    b.skirt(EX0, EX1, EZ0, EZ1, "block", sides="nse")
    for r in ((-5.0, 9.4, EZ1, 13.6), (WX0 - 1.8, WX0, -4.8, 5.8), (-2.0, 6.4, EZ0 - 2.5, EZ0)):
        b.pad(*r, "paving", edge="paving")

    # --- the classrooms ---
    fz, bz, ex, wx = EZ1 - T / 2, EZ0 + T / 2, EX1 - T / 2, EX0 + T / 2
    door_f, bay = (2.2, 2.2, 0.0, 2.52), (15.0, 8.0, 0.0, 3.85)
    glass = [(7.4, 2.4, 1.0, 2.95), (21.35, 1.9, 1.0, 2.95), (6.95, 1.65, 5.0, 6.85), (9.05, 1.65, 5.0, 6.85), (21.35, 2.1, 5.0, 6.85)]
    old.wall(b, "x", fz, EX0, EX1, EAVE, "brick", [door_f, bay] + glass, line="lined", out=1, glazed=glass)
    glass = [(z, w, s, h) for s, h in ((1.0, 2.95), (5.0, 6.85)) for z, w in ((5.2, 2.2), (-0.55, 1.6), (-6.2, 2.2))]
    old.wall(b, "z", ex, EZ0, EZ1, EAVE, "brick", glass, line="lined", out=1, glazed=glass)
    door_b = (2.2, 1.85, 0.0, 2.42)
    glass = [(7.2, 2.4, 1.0, 2.95), (12.2, 2.4, 1.0, 2.95), (17.6, 2.4, 1.0, 2.95), (21.4, 1.7, 1.0, 2.95), (1.8, 2.1, 5.0, 6.85), (7.2, 2.4, 5.0, 6.85), (12.2, 2.4, 5.0, 6.85), (17.6, 2.4, 5.0, 6.85), (21.4, 1.7, 5.0, 6.85)]
    old.wall(b, "x", bz, EX0, EX1, EAVE, "brick", [door_b] + glass, line="lined", out=-1, glazed=glass)
    old.door(b, "x", fz, 1, door_f, m, leaves=2)
    old.door(b, "x", bz, -1, door_b, m, leaves=2)
    old.wall(b, "z", wx, WZ1, EZ1, EAVE, "brick", line="lined", out=-1)
    glass = [(-4.8, 2.0, 6.0, 7.05), (3.8, 2.0, 6.0, 7.05)]
    old.wall(b, "z", wx, EZ0, WZ1, EAVE, "brick", glass, bottom=WEAVE, line="lined", out=-1, glazed=glass, base=F1)
    old.wall(b, "z", wx, EZ0, WZ1, WEAVE, "lined", [(-2.8, 2.2, 0.0, 2.48)], line="lined", out=-1)
    for a, c in ((EX0, 0.95), (3.45, 10.84), (19.16, EX1)):                       # the cream courses are flat to the brick
        b.rect("s", a, c, 0.64, 0.86, EZ1 + 0.02, "cream")
    for a, c in ((5.3, 10.25), (19.75, EX1)):
        b.rect("s", a, c, 3.89, 4.15, EZ1 + 0.02, "cream")
    for y0, y1 in ((0.64, 0.86), (3.89, 4.15)):
        b.rect("e", EZ0, EZ1, y0, y1, EX1 + 0.02, "cream")
    for a, c, y0, y1 in ((EX0, 1.15, 0.64, 0.86), (3.25, EX1, 0.64, 0.86), (EX0, EX1, 3.89, 4.15)):
        b.rect("n", a, c, y0, y1, EZ0 - 0.02, "cream")
    top = RZ, 10.42
    for at, out in ((ex, 1), (wx, -1)):
        b.gable_end("z", at, [(EZ0, EAVE), (EZ1, EAVE), top], out, "brick", t=T)
        b.disc("e" if out > 0 else "w", (at + out * (T / 2 + 0.03), 8.85, RZ), 0.56, None, 10, uv=k["vent"])
    xa, xc = EX0 - 0.48, EX1 + 0.48
    for ze in (EZ1 + 0.55, EZ0 - 0.55):
        b.slope([(xa, 7.68, ze), (xc, 7.68, ze), (xc, 10.64, RZ), (xa, 10.64, RZ)], "roof", under="cream", edge="cream", thick=0.22, edges=(0, 1, 3))
    b.floor(EX0 + T, EX1 - T, EZ0 + T, EZ1 - T, EAVE, "plaster", thick=0.24, under="plaster")

    # --- the porch: a gable with the school's clock in it ---
    zp = EZ1 + 3.1
    for x in (-0.45, 4.85):
        b.block((x, 0.55, EZ1 + 2.65), (0.76, 1.10, 0.76), "block", solid=True)
        b.block((x, 2.65, EZ1 + 2.65), (0.66, 3.10, 0.66), "brick", solid=True, sides="nsew")
        b.block((x, 4.28, EZ1 + 2.65), (0.76, 0.18, 0.76), "cream", solid=True, sides="nsewd")
    b.block((2.2, 4.52, EZ1 + 1.55), (6.2, 0.32, 3.1), "cream", solid=True, sides="sewd")
    b.show("s", 0.1, 4.3, 4.30, 4.80, zp + 0.03, k["name"])
    b.block((2.2, 4.33, EZ1 + 1.55), (2.6, 0.06, 0.4), "lamp", sides="nsewd")
    b.gable_end("x", zp - 0.15, [(-0.8, 4.68), (5.2, 4.68), (2.2, 6.43)], 1, "brick", t=0.3)
    b.disc("s", (2.2, 5.42, zp + 0.03), 0.48, None, 12, uv=k["clock"])
    for s in (-1, 1):
        b.slope([(2.2, 6.65, EZ1), (2.2, 6.65, EZ1 + 3.35), (2.2 + s * 3.38, 4.72, EZ1 + 3.35), (2.2 + s * 3.38, 4.72, EZ1)], "roof", under="cream", edge="cream", thick=0.2, edges=(1, 2))
    b.block((6.2, 0.16, EZ1 + 3.25), (0.92, 0.32, 0.92), "block", solid=True)
    cv.flagpole(b, 6.2, EZ1 + 3.25, 10.2, "steel", k["flag"])

    # --- the library's bay ---
    b.slab(RING, -1.6, 0.0, m["block"], solid=True)
    b.slab(RING_IN, 0.0, 0.065, m["carpet"], solid=True)
    cx, cz = 15.0, 9.46
    small = [(cx + (x - cx) * 0.25, cz + (z - cz) * 0.25) for x, z in RING_EAVE]
    cap = [(cx + (x - cx) * 0.30, cz + (z - cz) * 0.30) for x, z in RING_EAVE]
    for i in range(5):
        (ax, az), (bx, bz_), (pa, qa), (pb, qb) = RING[i], RING[i + 1], RING_IN[i], RING_IN[i + 1]
        w = math.dist(RING[i], RING[i + 1])
        nx, nz = (bz_ - az) / w * -1, (bx - ax) / w                                # out of the bay
        u = k["bay"].uv(0, 0, min(w, 3.45), 3.45) if w < 3.0 else k["bay"]
        b.picture([(ax, 0, az), (bx, 0, bz_), (bx, 3.45, bz_), (ax, 3.45, az)], u)
        b.poly([(ax, 3.45, az), (bx, 3.45, bz_), (bx, 4.58, bz_), (ax, 4.58, az)], "brick", look=(nx, 0, nz))
        b.picture([(pb, 0.045, qb), (pa, 0.045, qa), (pa, 3.45, qa), (pb, 3.45, qb)], k["bay_in"])
        b.poly([(pb, 3.45, qb), (pa, 3.45, qa), (pa, 4.5, qa), (pb, 4.5, qb)], "plaster", look=(-nx, 0, -nz))
        for y, h, t in ((0.48, 0.96, 0.28), (4.0, 1.1, 0.28), (2.2, 2.48, 0.14)):
            b.beam((ax, y, az), (bx, y, bz_), t, h, m["block"], solid=True, seen=False)
        (ea, fa), (eb, fb), (sa, ta), (sb, tb), (ca, da), (cb, db) = RING_EAVE[i], RING_EAVE[i + 1], small[i], small[i + 1], cap[i], cap[i + 1]
        out = (nx, 0, nz)
        b.poly([(ea, 4.78, fa), (eb, 4.78, fb), (sb, 6.36, tb), (sa, 6.36, ta)], "roof", look=(nx, 1, nz))
        b.poly([(ea, 4.56, fa), (eb, 4.56, fb), (eb, 4.78, fb), (ea, 4.78, fa)], "cream", look=out)
        b.poly([(ea, 4.56, fa), (eb, 4.56, fb), (bx, 4.56, bz_), (ax, 4.56, az)], "cream", look=(0, -1, 0))
        b.poly([(sa, 6.36, ta), (sb, 6.36, tb), (sb, 6.94, tb), (sa, 6.94, ta)], "slate", look=out)
        b.poly([(ca, 6.92, da), (cb, 6.92, db), (cx, 7.45, cz)], "roof", look=(nx, 1, nz))
    for x, z in RING[1:-1]:
        b.block((x, 2.28, z), (0.42, 4.56, 0.42), "brick", solid=True, sides="nsew")
    b.poly([(x, 4.5, z) for x, z in RING_IN], "plaster", look=(0, -1, 0))
    b.slab(RING_EAVE, 4.56, 4.76, m["cream"], solid=True, seen=False)
    b.loft([(x, 4.78, z) for x, z in RING_EAVE], [(x, 6.36, z) for x, z in small], solid=True, seen=False)

    # --- the commons ---
    cfz, cbz, cwx = WZ1 - T / 2, WZ0 + T / 2, WX0 + T / 2
    b.levels = [0.04]
    glass = [(-18.2, 2.2, 1.05, 3.85), (RX, 2.8, 1.05, 4.25), (-7.3, 2.2, 1.05, 3.85)]
    old.wall(b, "x", cfz, WX0, WX1, WEAVE, "brick", glass, line="lined", out=1, glazed=glass)
    glass = [(-18.0, 2.2, 1.15, 3.85), (RX, 2.6, 1.15, 3.85), (-7.5, 2.2, 1.15, 3.85)]
    old.wall(b, "x", cbz, WX0, WX1, WEAVE, "brick", glass, line="lined", out=-1, glazed=glass)
    old.wall(b, "z", WX1 - T / 2, WZ0, EZ0, WEAVE, "brick", line="lined", out=1)
    door_w = (0.5, 2.0, 0.0, 2.45)
    glass = [(-8.2, 2.4, 1.15, 3.6), (4.6, 1.8, 1.15, 3.6)]
    old.wall(b, "z", cwx, WZ0, WZ1, WEAVE, "brick", [door_w] + glass, line="lined", out=-1, glazed=glass)
    old.door(b, "z", cwx, -1, door_w, m, leaves=2)
    for y0, y1 in ((0.64, 0.86), (4.5, 4.72)):
        b.rect("s", WX0, WX1, y0, y1, WZ1 + 0.02, "cream")
    b.rect("n", WX0, WX1, 0.64, 0.86, WZ0 - 0.02, "cream")
    for a, c in ((WZ0, -0.62), (1.62, WZ1)):
        b.rect("w", a, c, 0.64, 0.86, WX0 - 0.02, "cream")
    for at, out in ((cfz, 1), (cbz, -1)):
        b.gable_end("x", at, [(WX0, WEAVE), (WX1, WEAVE), (RX, 8.15)], out, "brick", t=T)
        b.disc("s" if out > 0 else "n", (RX, 6.85, at + out * (T / 2 + 0.03)), 0.52, None, 10, uv=k["vent"])
    za, zc = WZ0 - 0.48, WZ1 + 0.48
    b.slope([(WX0 - 0.52, 5.70, za), (WX0 - 0.52, 5.70, zc), (RX, 8.39, zc), (RX, 8.39, za)], "roof", under="cream", edge="cream", thick=0.22, edges=(0, 1, 3))
    b.slope([(WX1 + 0.02, 5.80, za), (WX1 + 0.02, 5.80, zc), (RX, 8.39, zc), (RX, 8.39, za)], "roof", under="cream", edge="cream", thick=0.22, edges=(0, 1, 3))
    b.floor(WX0 + T, WX1 - T, WZ0 + T, WZ1 - T, WEAVE + 0.1, "plaster", thick=0.12, under="plaster")
    for x, sx in ((-17.6, 0.5), (-7.9, 0.5)):
        b.block((x, 5.5, -2.0), (sx, 0.1, 8.0), "lamp", sides="nsewd")
    # the way in from the ballfield's car park, and the bicycles
    for z in (-1.1, 2.1):
        b.block((WX0 - 1.4, 1.62, z), (0.2, 3.24, 0.2), "slate", solid=True, sides="nsew")
    b.block((WX0 - 0.82, 3.3, 0.5), (1.66, 0.16, 3.8), "cream", solid=True, sides="nswd")
    b.gable((WX0 - 0.84, 3.38, 0.5), (1.72, 3.92), 0.78, m["roof"], ridge="x", ends=m["cream"], solid=True)
    for i in range(5):
        b.block((WX0 - 0.95, 0.42, 3.4 + i * 0.42), (0.72, 0.84, 0.06), "steel", solid=True, sides="nsewu")
    # and the one from the playground
    b.block((2.2, 2.66, EZ0 - 0.68), (2.7, 0.14, 1.36), "cream", solid=True, sides="newd")
    b.gable((2.2, 2.74, EZ0 - 0.68), (2.82, 1.44), 0.52, m["roof"], ridge="z", ends=m["cream"], solid=True)

    # --- inside the commons: a stage with its curtain, tables to eat at ---
    b.block((RX, 0.32, -11.4), (10.2, 0.64, 3.2), "stage", solid=True)
    b.rect("s", RX - 5.1, RX + 5.1, 0.52, 0.64, -9.79, "seat")
    # two treads up at each end of its front, three equal risers of 0.20 m from the floor at 0.04: the stage stands 0.60 m
    # over the floor and a walker steps 0.50 (Codex's review of Iteration 964)
    for sx in (RX - 4.2, RX + 4.2):
        for i, top in enumerate((0.44, 0.24)):
            z = -9.8 + 0.30 * i + 0.15
            b.block((sx, top / 2, z), (1.4, top, 0.30), "stage", solid=True, sides="sewu")
    for x in (-17.4, -15.0, -10.5, -8.1):                                         # drawn back between the windows
        b.block((x, 2.7, WZ0 + 0.45), (1.0, 4.1, 0.14), "curtain", pics={"s": k["curtain"]}, sides="nsew")
    for x in (-16.8, -11.2):
        for z in (-4.8, 1.2):
            b.table_at(x, 0.0, z, 3.2, 0.95, 0.76)
            for s in (-1, 1):
                b.block((x, 0.44, z + s * 0.66), (3.0, 0.07, 0.3), "seat", sides="nsewud")
                b.hit((x, 0.22, z + s * 0.66), (3.0, 0.44, 0.3))
    b.show("w", 1.0, 4.0, 1.4, 2.5, WX1 - 0.03, k["pinned"])

    # --- upstairs and the stair ---
    b.levels = [0.04, F1]
    hx1, hz0, hz1 = SX1 + 0.06, ZB, ZA + 0.06
    b.floor(EX0 + T, EX1 - T, EZ0 + T, EZ1 - T, F1, "lino", holes=[(EX0 + T, hx1, hz0, hz1)], thick=0.24, under="plaster", edge="cream")
    old.stair(b, "z", ZA, ZB, SX0, SX1, 0.04, F1, "stage")
    old.rail(b, (SX1, 0.04, ZA), (SX1, F1, ZB), "slate")
    old.rail(b, (hx1 + 0.05, F1, hz0), (hx1 + 0.05, F1, hz1 + 0.05), "slate")
    old.rail(b, (EX0 + T, F1, hz1 + 0.05), (hx1 + 0.05, F1, hz1 + 0.05), "slate")

    def inner(along, at, a, c, y, gaps=()):
        old.wall(b, along, at, a, c, y + 3.76 if y < 1 else EAVE - 0.24, "lined", [(u, w, y, y + h) for u, w, h in gaps], bottom=y, t=0.18, line="lined", base=max(y, 0.04))
    x1, z0, z1 = EX1 - T, EZ0 + T, EZ1 - T
    inner("x", 1.1, 4.4, x1, 0.0, [(6.2, 1.3, 2.28), (15.0, 7.2, 3.3), (20.8, 1.3, 2.28)])
    inner("z", 10.65, 1.1, z1, 0.0)
    inner("z", 19.35, 1.1, z1, 0.0)
    inner("x", -2.2, 4.4, x1, 0.0, [(7.8, 1.3, 2.28), (17.2, 1.3, 2.28)])
    inner("z", 13.6, z0, -2.2, 0.0)
    inner("x", 1.1, 1.8, x1, F1, [(7.2, 1.3, 2.28), (17.8, 1.3, 2.28)])
    inner("z", 12.8, 1.1, z1, F1)
    inner("x", -2.2, 0.6, x1, F1, [(5.6, 1.3, 2.28), (16.6, 1.3, 2.28)])
    inner("z", 11.8, z0, -2.2, F1)
    for y in (0.0, F1):
        b.block((11.8, y + 0.9, -1.92), (5.4, 1.8, 0.38), "seat", solid=True, sides="ewu")
        for a in (9.1, 11.8):
            b.show("s", a, a + 2.7, y + 0.04, y + 1.8, -1.73, k["lockers"])
        b.block((9.2, y + 0.9, 0.82), (2.4, 1.8, 0.38), "seat", solid=True, sides="ewu", pics=None)
        b.show("n", 8.0, 10.4, y + 0.04, y + 1.8, 0.63, k["lockers"].uv(0, 0, 2.52, 1.76))
        for x in (5.5, 12.0, 18.5):
            b.block((x, y + (3.72 if y < 1 else 3.32), -0.55), (2.4, 0.08, 0.5), "lamp", sides="nsewd")
    # the library
    b.floor(10.75, 19.25, 1.2, EZ1 - T, 0.065, "carpet", thick=0.02, solid=False)
    b.block((13.1, 0.52, 6.2), (2.4, 1.04, 0.76), "wood", solid=True, pics=dict.fromkeys("ns", k["front"]))
    b.block((13.6, 1.22, 6.2), (0.45, 0.36, 0.3), "slate")
    for x in (12.1, 17.9):
        b.block((x, 0.82, 10.6), (0.54, 1.64, 2.8), "wood", solid=True, pics=dict.fromkeys("ew", k["books"]))
    b.show("e", 2.2, 5.0, 0.04, 1.68, 10.76, k["books"])
    b.show("w", 2.2, 5.0, 0.04, 1.68, 19.24, k["books"])
    for z in (8.8, 12.1):
        b.table_at(15.0, 0.0, z, 2.1, 1.05, 0.76)
        for s, w in ((-1, "s"), (1, "n")):
            b.desks.chair(14.6 + 0.8 * (s > 0), 0.045, z + s * 0.8, w)
    # the office, open to the lobby
    b.table_at(6.6, 0.0, 6.4, 1.8, 0.8)
    b.block((6.4, 0.95, 6.4), (0.45, 0.36, 0.3), "slate")
    b.desks.chair(6.6, 0.04, 7.1, "n")
    b.show("w", 3.0, 6.0, 1.3, 2.4, 10.54, k["pinned"])
    # the classrooms
    for i, (y, x, z, wb) in enumerate(((0.04, 9.2, -6.2, 13.47), (0.04, 18.2, -6.2, 13.73), (F1, 6.4, -6.2, 11.67), (F1, 17.4, -6.2, 11.93), (F1, 18.2, 5.4, 12.93))):
        e = wb > x
        b.show("w" if e else "e", z - 2.1, z + 2.1, y + 0.97, y + 2.13, wb, k["wb%d" % (i % 2)])
        for dx in (-1.3, 0.7):
            for dz in (-1.3, 0.5):
                b.desks.desk(x + dx, y, z + dz, "e" if e else "w")

    notes = ("South-east School: an elementary school of 1994, 49.3 x 28.9 m on its 55 x 40 m plot by the ballfield car park. Brick with "
             "cream courses under seamed slate-blue roofs: two storeys of classrooms (ridge 10.6 m), a gabled commons (8.4 m), a porch "
             "with the clock, a half-octagon library bay. Step-free doors front (2.2 m), west (2.0 m) and to the playground (1.85 m). "
             "Walkable: lobby and stair, office, library, corridors with lockers, five classrooms, the commons and its stage. One "
             "image, 1024 across, painted by the script; the brick is the role `wall`, for the game to tint. The rooms are a part of "
             "their own, `inside`.")

    def far(f):
        f.box(EX0, EX1, 0, EAVE, EZ0, EZ1, "nse")
        f.poly([(EX0, WEAVE, EZ0), (EX0, WEAVE, EZ1), (EX0, EAVE, EZ1), (EX0, EAVE, EZ0)], (-1, 0, 0))
        f.poly([(EX0, 0, WZ1), (EX0, 0, EZ1), (EX0, WEAVE, EZ1), (EX0, WEAVE, WZ1)], (-1, 0, 0))
        for x, s in ((EX1, 1), (EX0, -1)):
            f.poly([(x, EAVE, EZ0), (x, EAVE, EZ1), (x, 10.42, RZ)], (s, 0, 0))
        for ze, s in ((EZ1 + 0.55, 1), (EZ0 - 0.55, -1)):
            f.poly([(xa, 7.68, ze), (xc, 7.68, ze), (xc, 10.64, RZ), (xa, 10.64, RZ)], (0, 1, s * 0.3))
        f.box(WX0, WX1, 0, WEAVE, WZ0, WZ1, "nsw")
        f.poly([(WX1, 0, WZ0), (WX1, 0, EZ0), (WX1, WEAVE, EZ0), (WX1, WEAVE, WZ0)], (1, 0, 0))
        for z, s in ((WZ1, 1), (WZ0, -1)):
            f.poly([(WX0, WEAVE, z), (WX1, WEAVE, z), (RX, 8.15, z)], (0, 0, s))
        for x, y in ((WX0 - 0.52, 5.7), (WX1 + 0.02, 5.8)):
            f.poly([(x, y, za), (x, y, zc), (RX, 8.39, zc), (RX, 8.39, za)], (0.3 if x > RX else -0.3, 1, 0))
        f.poly([(-0.8, 4.4, zp), (5.2, 4.4, zp), (5.2, 4.75, zp), (2.2, 6.45, zp), (-0.8, 4.75, zp)], (0, 0, 1))
        for s in (-1, 1):
            f.poly([(2.2, 6.65, EZ1), (2.2, 6.65, EZ1 + 3.35), (2.2 + s * 3.38, 4.72, EZ1 + 3.35), (2.2 + s * 3.38, 4.72, EZ1)], (s * 0.5, 1, 0))
        for x in (-0.45, 4.85):
            f.box(x - 0.33, x + 0.33, 0, 4.4, EZ1 + 2.32, EZ1 + 2.98, "sew")
        for i in range(5):
            (ax, az), (bx, bz_), (ea, fa), (eb, fb) = RING[i], RING[i + 1], RING_EAVE[i], RING_EAVE[i + 1]
            n = (-(bz_ - az), 0, bx - ax)
            f.poly([(ax, 0, az), (bx, 0, bz_), (bx, 4.7, bz_), (ax, 4.7, az)], n)
            f.poly([(ea, 4.75, fa), (eb, 4.75, fb), (cx, 6.9, cz)], (n[0], 3, n[2]))
    b.finish(notes, tints={"wall": "#b06249"}, shots=(("front", 28, 15, 1.1), ("back", 148, 17, 1.1)), middle=(-0.5, 3.4, 0.0), far=far,
             eyes=((2.2, 1.7, 19.0, 0), (19.5, 1.7, 21.0, 340), (2.8, 1.7, 7.8, 330), (15.0, 1.7, 3.0, 180), (-5.0, 1.7, 5.5, 300), (3.0, 5.7, -0.6, 90), (7.6, 1.7, -0.6, 90), (4.2, 5.7, -4.2, 60)))


if __name__ == "__main__":
    build()
