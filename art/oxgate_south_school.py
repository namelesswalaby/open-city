"""Oxgate south side: South School (`oxgate_south_school`), 1974.

The energy crisis built it: brown brick and board-marked concrete, slit windows and a few
big ones in hoods, a heavy concrete brow leaning out round the roof, and three light scoops
over the middle. The plan is open: the commons is the library, with a carpeted mound to read
on and a long ramp that climbs two sides of the room to the upper floor. A stair tower stands
at the west end, the gym at the east with the stripes somebody's older sister painted.
Buses stop in front, on Saddler Street; the yard behind has concrete pipes to crawl through.

Both floors are walkable, by the ramp or the stair tower.

The concrete, the hoods, the scoops, the ramp, the mound and what a body meets are shapes. Brick, board marks, window
bars, the stripes' colours, carpets, books and names are paint, in one image made here.

Game axes (x east, y up, z south), front +Z, zero in the middle of the lot (64 x 36 m).

    python3 art/build.py oxgate_south_school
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
from oc_game import bl
from oc_painter_civic import Civic, inner_window, old, outer_window

T = 0.3
door, face, floor, footing, loft, pad = old.door, None, old.floor, old.footing, old.loft, old.pad
rail, sheet, stair, table, wall = old.rail, old.sheet, old.stair, old.table, old.wall
NAME = "oxgate_south_school"
PLAIN = {
    "bronze": "#4f3f30", "orange": "#d2662a", "yellow": "#dda53a", "red": "#9c3a2a", "plaster": "#e0d6c0", "dado": "#c98f4a", "wood": "#8b6239", "desk": "#c9a874", "chair": "#d2662a",
    "iron": "#33302e", "steel": "#b0b3b2", "tile": "#d9cfb4", "stall": "#8a5a34", "hoop": "#c8552b", "book_a": "#4d6a7a", "book_b": "#7a7a3e", "plant": "#5d7f3c", "line": "#e8e2cf",
    "lamp": "#fbf0c8", "bin": "#5a4a3a", "sign_panel": "#efe8d6", "reveal": "#b9ad98", "string": "#8f877c", "cap": "#a8a095",
}

WX0, WX1, WN, WS = -28.0, -8.0, -9.0, 13.0       # the west wing, two storeys
CX1, CN, CS = 10.0, -10.0, 8.0                   # the commons
GX1, GN, GS = 31.0, -14.0, 6.0                   # the gym
F1, TOP = 3.6, 7.0                               # the upper floor, the flat roofs
K0, K1 = 3.2, 6.0                                # the wing's corridor
SX0, SZ0, SZ1 = -31.9, -1.4, 6.4                 # the stair tower


def brow(b, x0, x1, z0, z1, y0, y1, m, lean=0.7, thick=0.35, skip=()):
    """The concrete band round a roof, leaning out as it rises. skip: sides left out."""
    lo = {"n": ((x0, z0), (x1, z0)), "s": ((x0, z1), (x1, z1)), "w": ((x0, z0), (x0, z1)), "e": ((x1, z0), (x1, z1))}
    for s, (p, q) in lo.items():
        if s in skip:
            continue
        nx, nz = {"n": (0, -1), "s": (0, 1), "w": (-1, 0), "e": (1, 0)}[s]
        # the corners are mitred: the top edge is longer than the foot at both ends
        ax, az = (1, 0) if nz else (0, 1)
        sides = {"n": "we", "s": "we", "w": "ns", "e": "ns"}[s]
        e0, e1 = (0.0 if sides[0] in skip else lean), (0.0 if sides[1] in skip else lean)
        foot = [(p[0], y0, p[1]), (q[0], y0, q[1]), (q[0] - nx * thick, y0, q[1] - nz * thick), (p[0] - nx * thick, y0, p[1] - nz * thick)]
        head = [(p[0] + nx * lean - ax * e0, y1, p[1] + nz * lean - az * e0), (q[0] + nx * lean + ax * e1, y1, q[1] + nz * lean + az * e1)]
        head += [(head[1][0] - nx * thick, y1, head[1][2] - nz * thick), (head[0][0] - nx * thick, y1, head[0][2] - nz * thick)]
        loft(b, foot, head, m["concrete"], solid=True)


def hood(b, along, at, out, gap, deep=0.7):
    """The concrete box a big window looks out of."""
    u, w, s, h = gap

    def put(u, y, d, sz, solid=False):
        c, q = ((u, y, at + out * d), sz) if along == "x" else ((at + out * d, y, u), (sz[2], sz[1], sz[0]))
        b.box(c, q, b.m["concrete"], solid=solid)
    d = T / 2 + deep / 2
    put(u, h + 0.12, d, (w + 0.5, 0.24, deep), solid=True)
    put(u, s - 0.1, d - 0.15, (w + 0.5, 0.2, deep - 0.3), solid=True)
    put(u - w / 2 - 0.12, (s + h) / 2, d, (0.26, h - s, deep))
    put(u + w / 2 + 0.12, (s + h) / 2, d - 0.1, (0.26, h - s, deep - 0.2))


def hexes(b, x, y, z, m, n=5, r=0.75, seat="chair"):
    """A six-sided table with stools round it."""
    b.seen.disc(bl((x, y + 0.7, z)), r, 0.06, m["desk"], axis="z", sides=6)
    b.block((x, y + 0.34, z), (0.3, 0.68, 0.3), "iron", sides="nsew")
    b.hit((x, y + 0.36, z), (r * 1.5, 0.72, r * 1.5))
    for i in range(n):
        a = 0.5 + math.tau * i / 6
        b.block((x + (r + 0.3) * math.cos(a), y + 0.22, z + (r + 0.3) * math.sin(a)), (0.34, 0.44, 0.34), seat)


def ramp(b, along, u0, u1, c0, c1, y0, y1, mat, under, thick=0.24, filled=False):
    """A sloping floor from u0 to u1, solid, its top from y0 to y1."""
    def ring(c):
        pts = [(u0, y0), (u1, y1), (u1, y0 - 0.02 if filled else y1 - thick), (u0, y0 - (0.02 if filled else thick))]
        return [(u, max(y, 0.0), c) if along == "x" else (c, max(y, 0.0), u) for u, y in pts]
    loft(b, ring(c0), ring(c1), mat, solid=True, a_mat=under, b_mat=under)


def paint(b):
    k = {}
    r = b.piece(31, 4.4, 33, wrap=True)
    op.brick(r, "wall")
    for _ in range(20):
        r.drip(r.rng.uniform(0, r.mw), 4.4, r.rng.uniform(0.6, 2.6), r.rng.uniform(0.05, 0.18), "#8c857c", r.rng.uniform(0.2, 0.45))
    b.paint("brick", r, "strip", role="wall", anchor="zero")
    r = b.piece(31, 2.9, 33, wrap=True)
    cv.concrete(r, "#b3ab9e", boarded=0.18)
    for _ in range(26):
        r.drip(r.rng.uniform(0, r.mw), r.mh, r.rng.uniform(0.6, 2.4), r.rng.uniform(0.06, 0.2), "#6a6054", r.rng.uniform(0.2, 0.45))
    b.paint("concrete", r, "strip")
    r = b.piece(31, 1.6, 26, wrap=True)
    cv.concrete(r, "#8f877c")
    b.paint("concrete_dark", r, "strip")
    r = b.piece(31, 3.3, 33, wrap=True)                                    # mustard paint to the elbow, a brown line, plaster
    cv.lined(r, "#c98f4a", "#e4dac4", 1.15, matchboard=False, rail="#6e3f24", top=None, skirting="#4a382a")
    b.paint("lined", r, "strip")
    for key, c, d in (("carpet", "#96603a", "#b5763f"), ("carpet_b", "#75743f", "#8b8a4c")):
        r = b.piece(31, 1.8, 30, wrap=True)
        r.fill(c)
        r.mottle(0.05, 0.05, 0.20)
        r.fill(d, op.ramp(r.noise(1.6, 0.8), 0.55, 0.8), 0.35)
        r.shade(r.noise(1.9, 0.9) ** 2, "#3a2416", 0.4)
        b.paint(key, r, "strip")
    r = b.piece(31, 1.6, 33, wrap=True)
    cv.tiles(r, "#9c8e7b", "#857662", 0.4)
    b.paint("tile_floor", r, "strip")
    r = b.piece(31, 1.4, 33, wrap=True)
    cv.boards(r, "#c79a62", 0.14)
    b.paint("gym_floor", r, "strip")
    r = b.piece(31, 2.0, 30, wrap=True)
    r.fill("#6b6963")
    r.mottle(0.05, 0.05, 0.18)
    r.mottle(2.4, 1.6, 0.16)
    r.shade((r.X / (r.mw / 6)) % 1.0 < 0.012, op.NIGHT, 0.5)
    b.paint("roof", r, "strip")
    r = b.piece(31, 1.8, 28, wrap=True)
    cv.ground(r, "#565657")
    b.paint("asphalt", r, "strip")
    r = b.piece(31, 1.6, 28, wrap=True)
    cv.ground(r, "#a39e93", joint=2.4)
    b.paint("paving", r, "strip")

    z = "#4f3f30"
    paper = lambda r, x0, y0, x1, y1: [r.fill(c, r.box(x0 + 0.25 + i * 0.6, y0 + 0.15 + 0.1 * (i % 2), x0 + 0.62 + i * 0.6, y0 + 0.62 + 0.1 * (i % 2)), 0.95) for i, c in enumerate(("#efe8d6", "#d2662a", "#efe8d6", "#dda53a")) if x0 + 0.62 + i * 0.6 < x1]
    ow = lambda w, h, cols, rows=1, px=36, **q: outer_window(b, w, h, cols, rows, z, None, sides=0.04, sill=0.04, head=0.04, joints=0, px=px, meet=None, **q)
    iw = lambda w, h, cols, px=26, **q: inner_window(b, w, h, cols, 1, frame="#8a6f52", wall="#e4dac4", px=px, meet=None, **q)
    wide, thin = iw(3.6, 1.8, 3), iw(0.5, 2.4, 1, px=30, seed=1.0)
    b.windows = {(3.2, 1.8): (ow(3.2, 1.8, 2, blinds=(0.45, 0.2), extra=paper), wide), (4.7, 1.9): (ow(4.7, 1.9, 3, blinds=(0.0, 0.3, 0.3), glow=0.3), wide), (0.5, 2.4): (ow(0.5, 2.4, 1, blinds=()), thin),
                 (0.45, 6.2): (ow(0.45, 6.2, 1, 5, px=30, blinds=()), thin), (2.4, 2.3): (ow(2.4, 2.3, 2, blinds=(), extra=paper), wide), (5.6, 2.2): (ow(5.6, 2.2, 4, blinds=(0.0, 0.0, 0.4, 0.4), px=33), iw(5.6, 2.2, 4, seed=3.0))}
    r = b.piece(8.8, 2.4, 33)                                              # the scoops' glass, half of one
    cv.lights(r, 0, 0, r.mw, r.mh, 3, 1, z, 0.09, (), 0.4)
    k["scoop"] = r
    r = b.piece(5.7, 3.0, 33)                                              # the office's slanted front, half of it
    cv.lights(r, 0, 0, r.mw, r.mh, 3, 1, z, 0.10, (0.5, 0.5, 0.0), 2.0, 0.35)
    for x, c in ((0.6, "#5d7f3c"), (1.1, "#5d7f3c"), (4.6, "#efe8d6")):
        r.fill(c, r.oval(x, 0.45, 0.28, 0.32), 0.9)
    k["slant"] = r

    b.doors = {}
    r = b.piece(1.0, 2.35, 40)
    cv.panel_door(r, "#c95f27", kick="#8a8378")
    b.doors["door"] = r
    r = b.piece(5.6, 0.46, 48)
    cv.signboard(r, "SOUTH SCHOOL", "#efe8d6", "#7a2f1e", serif=False)
    k["name"] = r
    r = b.piece(1.8, 2.1, 30)                                              # the climbing wall's notice
    cv.signboard(r, "MATS FIRST", "#dda53a", "#3a2a22", serif=False)
    k["mats"] = r
    for key, c in (("l_orange", "#d2662a"), ("l_dado", "#c98f4a")):
        r = b.piece(2.94, 1.76, 28)
        cv.locker_fronts(r, c, 7)
        k[key] = r
    for key, w in (("board", ("BE KIND", "FRACTIONS 3-4")), ("board2", ("THE HARBOR", "TRIP FRIDAY"))):
        r = b.piece(4.2, 1.5, 30)
        cv.blackboard(r, w, colour="#3a5a48", frame="#8b6239")
        k[key] = r
    r = b.piece(3.0, 1.4, 32)
    cv.books(r, "#8b6239", 3)
    k["books"] = r
    r = b.piece(3.4, 0.7, 30)
    cv.pinned(r, "#a8743e", n=8)
    k["pinned"] = r
    r = b.piece(3.0, 2.0, 30)                                              # the kitchen's steel
    r.fill("#b0b3b2")
    r.mottle(1.2, 0.3, 0.08)
    for i in range(3):
        r.raised(0.05 + i, 0.1, 0.95 + i, 0.9, 0.03)
        r.raised(0.05 + i, 1.0, 0.95 + i, 1.9, 0.03)
    k["steel"] = r
    r = b.piece(1.8, 1.05, 32)
    r.fill("#efe8d6")
    r.raised(0, 0, 1.8, 1.05, 0.05)
    r.fill("#c8552b", r.box(0.55, 0.12, 1.25, 0.62) - r.box(0.61, 0.18, 1.19, 0.56))
    k["hoop"] = r
    r = b.piece(1.7, 1.0, 28)
    r.fill("#b23a33")
    r.fill("#e9dcb4", r.oval(0.85, 0.5, 0.3, 0.3))
    r.fill("#b23a33", r.oval(0.85, 0.5, 0.2, 0.2))
    k["flag"] = r
    r = b.piece(0.6, 0.6, 36)
    cv.wheel_face(r, land="#8d877b")
    k["wheel"] = r
    b.name_all(k, {"scoop": "roof light glass", "slant": "office glass", "name": "school name", "mats": "mats sign", "l_orange": "lockers orange", "l_dado": "lockers brown", "board": "blackboard", "board2": "blackboard",
                   "books": "bookcase", "pinned": "pin board", "steel": "kitchen steel", "hoop": "backboard"})
    b.name_all(b.doors, {"door": "door leaf"})
    b.plains(PLAIN)
    b.paint("glass", b.plain("#7f9fa8", 24, draw=cv.glazed))
    b.paint("wheel", k["wheel"])
    b.desks = cv.Desks(b, "#c9a874", "#d2662a", "#8c8a86", px=40)
    b.tables = cv.tables(b, "#c9a874", "#6a645c")
    b.levels, b.casing_role, b.edge_role, b.string = [0.04, F1], "bronze", "cap", "string"
    return k


def build():
    oc.reset()
    saw = [(CN, 9.0), (-5.0, 7.0), (2.4, 7.0), (CS, 7.0)]

    def commons(x, y, z):
        top = 9.0 - (z - CN) * 0.4 if z < -5 else 10.0 - (z + 5) * 3 / 7.4 if z < 2.4 else 9.4 - (z - 2.4) * 2.4 / 5.6
        return WX1 - 0.25 < x < CX1 - 0.05 and CN + 0.1 < z < CS - 0.1 and 0 <= y < top - 0.12
    rooms = [(WX0 + 0.1, WX1 - 0.1, 0.0, TOP - 0.05, WN + 0.1, WS - 0.1), (SX0 + 0.1, WX0 + 0.2, 0.0, 8.1, SZ0 + 0.1, SZ1 - 0.1), commons, (CX1 - 0.2, GX1 - 0.1, 0.0, 7.65, GN + 0.1, GS - 0.1),
             cv.prism([(CX1 + 0.1, 0), (CX1 + 0.1, 1), (22.0 - 0.1, 1), (22.0 - 0.1, 0)], 0, 0),
             lambda x, y, z: CX1 + 0.1 < x < 21.9 and GS - 0.1 < z < 11.9 and 0 <= y < min(3.55, 3.55 - (z - 10.45) * 1.72)]
    b = Civic(NAME, cv.Sheet(1024, 1408, seed=1974), rooms, px=40)
    k = paint(b)
    m = b.m

    # --- the ground ---
    pad(b, WX0, WX1, WN, K0, m["carpet"])
    pad(b, WX0, WX1, K0, WS, m["tile_floor"])
    pad(b, SX0, WX0, SZ0, SZ1, m["tile_floor"])
    pad(b, WX1, CX1, CN, CS, m["carpet_b"])
    pad(b, CX1, GX1, GN, GS, m["gym_floor"])
    pad(b, CX1, 22.0, GS, 12.0, m["carpet"])
    for r in ((SX0, WX0, SZ0, SZ1), (WX0, WX1, WN, WS), (WX1, CX1, CN, CS), (CX1, GX1, GN, GS), (CX1, 22.0, GS, 12.0)):
        footing(b, *r, m["concrete_dark"], out=0.05)
    pad(b, WX1, CX1, CS, 17.9, m["paving"])
    pad(b, -30.0, WX1, 14.6, 17.9, m["paving"])
    pad(b, CX1, 30.0, 14.6, 17.9, m["paving"])
    pad(b, CX1, 13.0, 12.0, 14.6, m["paving"])
    pad(b, WX1, CX1, -17.9, CN, m["asphalt"])
    pad(b, -30.0, WX1, -17.9, WN, m["asphalt"])
    pad(b, CX1, 30.0, -17.9, GN, m["asphalt"])

    # --- the west wing ---
    fz, bz, wx, ex = WS - T / 2, WN + T / 2, WX0 + T / 2, WX1 - T / 2
    big_f = [(-24.6, 3.2, 0.9, 2.8), (-14.2, 4.4, 0.7, 2.8), (-22.2, 4.6, 4.7, 6.3), (-11.6, 2.8, 4.5, 6.4)]
    slit_f = [(-20.4, 0.5, 0.5, 2.9), (-19.4, 0.5, 0.5, 2.9), (-18.4, 0.5, 0.5, 2.9), (-26.9, 0.5, 4.1, 6.5), (-17.6, 0.5, 4.1, 6.5), (-16.6, 0.5, 4.1, 6.5), (-14.6, 0.5, 4.1, 6.5)]
    out_f = (-9.8, 1.5, 0.0, 2.3)
    wall(b, "x", fz, WX0, WX1, TOP, m["brick"], big_f + slit_f + [out_f], line="lined", out=1, glazed=big_f + slit_f)
    for g in big_f:
        hood(b, "x", fz, 1, g)
    door(b, "x", fz, 1, out_f, m, frame="bronze")
    big_b = [(-24.0, 4.8, 0.9, 2.8), (-11.8, 3.4, 0.9, 2.8), (-25.4, 2.8, 4.6, 6.3), (-13.0, 5.0, 4.6, 6.3)]
    slit_b = [(-20.4, 0.5, 0.5, 2.9), (-15.2, 0.5, 0.5, 2.9), (-14.2, 0.5, 0.5, 2.9), (-22.4, 0.5, 4.1, 6.5), (-21.4, 0.5, 4.1, 6.5), (-18.0, 0.5, 4.1, 6.5)]
    wall(b, "x", bz, WX0, WX1, TOP, m["brick"], big_b + slit_b, line="lined", out=-1, glazed=big_b + slit_b)
    for g in big_b:
        hood(b, "x", bz, -1, g, deep=0.55)
    west = [(4.6, 1.8, 0.0, 2.4), (4.6, 1.8, F1, F1 + 2.4)]
    slit_w = [(-6.4, 0.5, 0.5, 2.9), (-5.4, 0.5, 0.5, 2.9), (9.6, 0.5, 0.5, 2.9), (-4.4, 0.5, 4.1, 6.5), (8.8, 0.5, 4.1, 6.5), (9.8, 0.5, 4.1, 6.5), (10.8, 0.5, 4.1, 6.5)]
    wall(b, "z", wx, WN, WS, TOP, m["brick"], west + slit_w, line="lined", out=-1, glazed=slit_w)
    east = [(4.6, 1.8, 0.0, 2.4), (4.6, 1.8, F1, F1 + 2.4)]
    wall(b, "z", ex, WN, WS, TOP, m["brick"], east + [(10.6, 0.5, 4.1, 6.5)], line="lined", out=1, glazed=[(10.6, 0.5, 4.1, 6.5)])
    b.box((WX0 - 0.02, 3.35, 9.8), (0.1, 0.5, 6.2), m["concrete"])
    b.box(((WX0 + WX1) / 2, 3.35, WS + 0.02), (WX1 - WX0, 0.5, 0.12), m["concrete"])
    b.box(((WX0 + WX1) / 2, 3.35, WN - 0.02), (WX1 - WX0, 0.5, 0.12), m["concrete"])
    floor(b, (WX0 + T, WX1 - T, WN + T, WS - T), F1, m["carpet"], under=m["plaster"], thick=0.3)
    floor(b, (WX0 + 0.1, WX1 - 0.1, WN + 0.1, WS - 0.1), TOP + 0.2, m["roof"], under=m["plaster"], thick=0.3)
    brow(b, WX0, WX1, WN, WS, 6.7, 8.2, m)

    # --- the stair tower: concrete, slotted, its top cut on the slant ---
    cut = [(SZ0, 8.4), (SZ1, 10.6)]
    zf, xt = SZ1 - T / 2, SX0 + T / 2
    slots = [(1.0, 0.45, 1.2, 7.6), (3.4, 0.45, 1.2, 7.6)]
    wall(b, "z", xt, SZ0, SZ1, cut, "concrete", slots, out=-1, glazed=slots, line="concrete")
    wall(b, "x", zf, SX0, WX0, 10.55, "concrete", [(-30.2, 1.6, 0.0, 2.3), (-29.0, 0.45, 4.2, 9.2)], out=1, glazed=[(-29.0, 0.45, 4.2, 9.2)], line="concrete")
    door(b, "x", zf, 1, (-30.2, 1.6, 0.0, 2.3), m, frame="bronze")
    wall(b, "x", SZ0 + T / 2, SX0, WX0, 8.4, "concrete", out=-1, line="concrete")
    wall(b, "z", WX0 - 0.1, SZ0, SZ1, cut, "concrete", bottom=TOP, t=0.2, line="concrete")
    sheet(b, [(SX0, 8.25, SZ0), (SX0, 10.45, SZ1), (WX0, 10.45, SZ1), (WX0, 8.25, SZ0)], 0.2, m["roof"], under=m["plaster"])
    xm = (SX0 + T + WX0) / 2
    z_foot, z_land = 3.3, 0.6
    stair(b, "z", z_foot, z_land, SX0 + T, xm - 0.06, 0.04, 1.8, m["concrete_dark"])
    b.box(((SX0 + T + WX0) / 2, 1.68, (SZ0 + T + z_land) / 2), (WX0 - SX0 - T, 0.24, z_land - SZ0 - T), m["concrete_dark"], solid=True)
    stair(b, "z", z_land, z_foot, xm + 0.06, WX0, 1.8, F1, m["concrete_dark"])
    floor(b, (SX0 + T, WX0, z_foot, SZ1 - T), F1, m["tile_floor"], under=m["concrete"], thick=0.24)
    rail(b, (xm, 0.04, z_foot), (xm, 1.8, z_land), m["orange"])
    rail(b, (xm, 1.8, z_land), (xm, F1, z_foot), m["orange"])
    rail(b, (SX0 + T, F1, z_foot), (xm, F1, z_foot), m["orange"])

    # --- the commons: its walls rise to three scoops that face north ---
    b.levels = [0.04]                                                            # tall rooms: one dado
    teeth = [(CN, 9.0), (-5.0, 7.0), (-4.999, 10.0), (2.4, 7.0), (2.401, 9.4), (CS, 7.0)]
    glass_n = [(-4.0, 2.4, 4.6, 6.2), (1.4, 0.5, 2.6, 6.4), (2.6, 0.5, 2.6, 6.4), (3.8, 0.5, 2.6, 6.4)]
    yard = (8.7, 1.5, 0.0, 2.3)
    wall(b, "x", CN + T / 2, WX1, CX1, 7.0, m["brick"], glass_n + [yard], line="lined", out=-1, glazed=glass_n)
    door(b, "x", CN + T / 2, -1, yard, m, frame="bronze")
    entry = (6.4, 2.4, 0.0, 2.5)
    front = [entry, (3.4, 2.4, 0.6, 2.9), (6.2, 5.6, 4.0, 6.2), (-4.4, 4.0, 4.5, 6.3), (-5.6, 0.5, 0.5, 2.9), (-4.6, 0.5, 0.5, 2.9)]
    wall(b, "x", CS - T / 2, WX1, CX1, 6.8, m["concrete"], front, line="lined", out=1, glazed=front[1:])
    door(b, "x", CS - T / 2, 1, entry, m, leaves=2, frame="bronze")
    wall(b, "z", WX1 - T / 2, CN, CS, teeth, m["concrete"], bottom=TOP, line="lined", out=-1)
    wall(b, "z", WX1 - T / 2, CN + 0.05, WN + 0.05, TOP, m["brick"], line="lined", out=-1)
    wall(b, "z", CX1 - T / 2, CN + 0.05, CS, teeth, m["concrete"], [(-2.0, 2.2, 0.0, 2.5), (7.0, 1.1, 0.0, 2.2)], line="lined", out=1)
    for (za, ya), (zb, yb) in ((teeth[0], teeth[1]), (teeth[2], teeth[3]), (teeth[4], teeth[5])):
        if zb == CS:                                                             # the last one carries on over the front wall
            yb, zb = yb - 0.15, zb + 0.35
        sheet(b, [(WX1 - 0.3, ya, za - 0.15), (WX1 - 0.3, yb, zb), (CX1 + 0.05, yb, zb), (CX1 + 0.05, ya, za - 0.15)], 0.22, m["roof"], under=m["yellow" if za > 2 else "orange" if za > -6 else "red"])
        x0_, x1_, y0_, y1_ = WX1 - 0.05, CX1 - 0.2, 6.9, ya - 0.2
        for side, d in (("n", -0.03), ("s", 0.03)):
            for q0, q1 in ((x0_, 1.0), (1.0, x1_)):
                b.show(side, q0, q1, y0_, y1_, za + d, k["scoop"])
        b.hit((1.0, (y0_ + y1_) / 2, za), (CX1 - WX1 - 0.4, y1_ - y0_, 0.06))
    for z in (-5.0, 2.4):                                                        # the beams the scoops stand on
        b.box(((WX1 + CX1) / 2, 6.75, z), (CX1 - WX1 - 0.4, 0.55, 0.4), m["concrete"], solid=True)
    # the ramp up two sides of the room, and the gallery over the entrance
    ramp(b, "x", 7.4, -5.8, CN + T, -8.0, 0.04, 1.9, m["carpet_b"], m["concrete"], filled=True)
    b.box((-6.75, 1.78, (CN + T - 7.8) / 2), (1.9, 0.24, -7.8 - CN - T), m["concrete"], solid=True, faces={"top": m["carpet_b"]})
    ramp(b, "z", -7.8, 3.0, WX1 + 0.02, -5.9, 1.9, F1, m["carpet_b"], m["concrete"])
    floor(b, (WX1 + 0.02, 3.0, 3.0, CS - T), F1, m["carpet_b"], under=m["plaster"], thick=0.26)
    rail(b, (7.4, 0.04, -7.96), (-5.8, 1.9, -7.96), m["orange"], every=1.65)
    rail(b, (-5.86, 1.9, -7.9), (-5.86, F1, 3.0), m["orange"], every=1.6)
    rail(b, (-5.86, F1, 3.0), (3.0, F1, 3.0), m["orange"], every=1.8)
    rail(b, (3.0, F1, 3.0), (3.0, F1, CS - T), m["orange"], every=1.6)
    b.box((2.7, 1.65, 3.3), (0.5, 3.3, 0.5), m["concrete"], solid=True)
    b.box((-5.7, 0.95, -7.9), (0.4, 1.7, 0.4), m["concrete"], solid=True)
    # the mound: three steps of carpet, eight-sided, with a bite out of it where the story is read
    for i, r in enumerate(("orange", "carpet", "yellow")):
        s = 3.0 - 0.8 * i
        pts = [(0.2 + 0.25 * i + s * math.cos(math.radians(22.5 + 45 * k)), -3.4 - 0.2 * i + s * math.sin(math.radians(22.5 + 45 * k))) for k in range(8)]
        b.slab(pts, 0.3 * i, 0.3 * (i + 1), m[r], solid=True)
    for x, z, y, r in ((2.0, -2.2, 0.3, "red"), (-1.7, -4.6, 0.3, "book_b"), (0.3, -3.2, 0.9, "book_a")):    # bean bags
        b.seen.lathe(bl((x, 0, z))[:2], [(y, 0.36), (y + 0.22, 0.42), (y + 0.5, 0.16)], 8, m[r])
    # the shelves stand where the sun comes in
    for x, z, sx, sz in ((6.6, -5.6, 3.2, 0.5), (6.9, -4.0, 2.6, 0.5), (-3.9, 0.6, 0.5, 2.8), (4.6, 1.4, 3.0, 0.5), (4.2, 0.0, 2.2, 0.5)):
        b.block((x, 0.7, z), (sx, 1.4, sz), "wood", solid=True, pics=dict.fromkeys("ns" if sx > sz else "ew", k["books"]))
    b.box((-1.2, 0.5, 5.4), (2.8, 1.0, 0.7), m["wood"], solid=True)              # the desk under the gallery
    b.box((-0.4, 1.2, 5.4), (0.45, 0.36, 0.3), m["iron"])
    b.desks.chair(-1.6, 0.04, 6.2, "n")
    b.box((9.4, 0.35, 4.6), (0.8, 0.7, 2.0), m["concrete"], solid=True)
    b.seen.lathe(bl((9.4, 0, 4.2))[:2], [(0.7, 0.1), (1.3, 0.55), (2.2, 0.4), (2.7, 0.0)], 6, m["plant"], turn=20)
    b.seen.lathe(bl((9.4, 0, 5.2))[:2], [(0.7, 0.3), (1.1, 0.45), (1.4, 0.0)], 6, m["plant"], turn=10)

    # --- the way in: a concrete slab on two uneven legs ---
    b.slab([(1.6, CS), (10.6, CS), (12.4, 9.8), (12.4, 13.6), (4.4, 13.6), (1.6, 10.8)], 3.15, 3.85, m["concrete"], solid=True)
    b.slab([(4.6, 11.4), (5.6, 12.4), (5.6, 13.0), (4.0, 11.4)], 0.0, 3.15, m["concrete"], solid=True)
    b.box((11.6, 1.58, 12.6), (0.5, 3.15, 1.6), m["concrete"], solid=True)
    b.show("s", 5.8, 11.4, 3.27, 3.73, 13.63, k["name"])
    b.box((6.4, 3.1, 10.8), (2.6, 0.08, 0.3), m["lamp"])

    # --- the office: a low brick room with a slanted glass front ---
    az = 12.0
    gable = [(GS, 3.7), (10.4, 3.7), (az, 1.0)]
    wall(b, "z", 22.0 - T / 2, GS, az, gable, m["brick"], [(8.0, 1.1, 0.0, 2.2)], line="lined", out=1)
    wall(b, "z", CX1 + T / 2, CS, az, [(CS, 3.7), (10.4, 3.7), (az, 1.0)], "brick", line="lined", out=-1)
    b.wall("x", az - T / 2, CX1, 22.0, 0.0, 1.0, 1, "brick", "lined", line_base=0.04, cap="cap")
    loft(b, [(CX1 + T, 0.95, az - 0.2), (22.0 - T, 0.95, az - 0.2), (22.0 - T, 3.62, 10.45), (CX1 + T, 3.62, 10.45)],
         [(CX1 + T, 1.0, az - 0.12), (22.0 - T, 1.0, az - 0.12), (22.0 - T, 3.67, 10.53), (CX1 + T, 3.67, 10.53)], m["glass"], solid=True, seen=False)
    for q0, q1 in ((CX1 + T, 16.0), (16.0, 22.0 - T)):
        q = [(q0, 0.98, az - 0.12), (q1, 0.98, az - 0.12), (q1, 3.64, 10.53), (q0, 3.64, 10.53)]
        b.picture(q, k["slant"])
        b.picture([(x, y - 0.03, z - 0.05) for x, y, z in (q[1], q[0], q[3], q[2])], k["slant"], flip=True)
    b.box((16.0, 3.7, (GS + 10.5) / 2), (12.1, 0.24, 10.5 - GS), m["roof"], solid=True, faces={"bottom": m["plaster"], "front": m["concrete"], "left": m["concrete"]})
    b.box((14.2, 0.52, 8.6), (0.6, 1.04, 4.4), m["wood"], solid=True)            # the counter where you explain yourself
    for z, r in ((7.4, "orange"), (8.2, "orange"), (9.6, "yellow")):
        b.desks.chair(11.0, 0.04, z, "e")
    for x, z in ((16.8, 9.4), (19.2, 7.6)):
        b.box((x, 0.38, z), (1.6, 0.76, 0.8), m["desk"], solid=True)
        b.desks.chair(x, 0.04, z - 0.8, "s")
    door(b, "z", 22.0 - T / 2, 1, (8.0, 1.1, 0.0, 2.2), m, frame="bronze")

    # --- the gym ---
    gb = [(13.4, 1.6, 0.0, 2.4), (24.0, 0.5, 4.0, 6.6), (25.2, 0.5, 4.0, 6.6), (28.6, 0.5, 4.0, 6.6)]
    wall(b, "x", GN + T / 2, CX1, GX1, 7.8, m["brick"], gb, line="lined", out=-1, glazed=gb[1:])
    door(b, "x", GN + T / 2, -1, gb[0], m, leaves=2, frame="bronze")
    gf = [(26.4, 1.8, 0.0, 2.4), (14.0, 5.0, 4.8, 6.6)]
    wall(b, "x", GS - T / 2, CX1, GX1, 7.8, m["brick"], gf, line="lined", out=1, glazed=gf[1:])
    door(b, "x", GS - T / 2, 1, gf[0], m, leaves=2, frame="bronze")
    b.box((26.4, 2.85, GS + 0.6), (3.2, 0.3, 1.5), m["concrete"], solid=True)
    wall(b, "z", GX1 - T / 2, GN, GS, 7.8, m["brick"], line="lined", out=1)
    wall(b, "z", CX1 - T / 2, GN, CN + 0.05, 7.8, m["brick"], line="lined", out=-1)
    wall(b, "z", CX1 + 0.05, CN, GS, 7.8, "concrete", bottom=7.0, t=0.2, line="concrete")
    floor(b, (CX1, GX1 - 0.1, GN + 0.1, GS - 0.1), 7.9, m["roof"], under=m["concrete_dark"], thick=0.3)
    brow(b, CX1, GX1, GN, GS, 7.4, 8.9, m, lean=0.7, skip=("w",))
    for z in (-10.6, -6.6, -2.6, 1.8):
        b.box(((CX1 + GX1) / 2, 7.2, z), (GX1 - CX1 - 0.6, 0.8, 0.35), m["concrete"])
    # the stripes: up the east wall, round the corner and along the front
    for i, r in enumerate(("red", "orange", "yellow")):
        y, x = 3.5 + 0.55 * i, GX1 + 0.03
        z0, z1, h = GS - 3.2 - 0.54 * i, GS - 6.4 - 0.54 * i, 0.225
        low = 0.3 + 0.55 * i
        bend = 0.12
        b.poly([(x, y - h, GS + 0.03), (x, y - h, z0 + bend), (x, y + h, z0 - bend), (x, y + h, GS + 0.03)], r, look=(1, 0, 0))
        b.poly([(x, y - h, z0 + bend), (x, low - h, z1 + bend), (x, low + h, z1 - bend), (x, y + h, z0 - bend)], r, look=(1, 0, 0))
        b.poly([(x, low - h, z1 + bend), (x, low - h, GN + 0.3), (x, low + h, GN + 0.3), (x, low + h, z1 - bend)], r, look=(1, 0, 0))
        b.rect("s", 23.0, GX1 + 0.03, y - h, y + h, GS + 0.03, r)
    # inside the gym
    for x0, x1, zz0, zz1 in ((13.1, 28.1, -12.64, -12.56), (13.1, 28.1, 3.96, 4.04), (13.06, 13.14, -12.6, 4.0), (28.06, 28.14, -12.6, 4.0), (13.1, 28.1, -4.34, -4.26),
                             (18.8, 18.88, -12.6, -8.0), (22.32, 22.4, -12.6, -8.0), (18.8, 22.4, -8.04, -7.96), (18.8, 18.88, -0.6, 4.0), (22.32, 22.4, -0.6, 4.0), (18.8, 22.4, -0.64, -0.56)):
        b.rect("u", x0, x1, zz0, zz1, 0.052, "line")
    cv.hoop(b, 20.6, GN + T + 0.7, "s", k["hoop"], "iron", "hoop")
    cv.hoop(b, 20.6, GS - T - 0.7, "n", k["hoop"], "iron", "hoop")
    for i in range(3):                                                           # the benches, pulled out on one side
        b.box((GX1 - T - 0.35 - 0.7 * i, 0.6 - 0.2 * i, -3.6), (0.7, 1.2 - 0.4 * i, 9.0), m["wood"], solid=True)
    for x, y, r in ((12.4, 1.0, "red"), (13.4, 1.9, "yellow"), (11.9, 2.6, "orange"), (13.0, 3.3, "red"), (12.2, 4.2, "yellow"), (13.6, 4.7, "orange"), (11.6, 1.6, "yellow")):
        b.box((x, y, GS - T - 0.06), (0.28, 0.2, 0.16), m[r])          # holds for climbing, on the wall by the office
    b.show("e", -10.6, -8.8, 1.2, 3.3, CX1 + T + 0.6 - 0.57, k["mats"])
    b.box((CX1 + T + 0.5, 0.5, -11.8), (0.9, 1.0, 2.0), m["orange"], solid=True)  # the mats
    for x in (15.0, 21.0, 27.0):
        for z in (-8.6, -0.4):
            b.box((x, 6.72, z), (0.8, 0.14, 0.8), m["lamp"])

    # --- the west wing inside ---
    b.levels = [0.04, F1]
    def inner(along, at, a, c, y, gaps=(), top=None):
        full = [(u, w, y - 0.04, y + 2.2) for u, w in gaps]
        wall(b, along, at, a, c, top or (3.3 if y < 1 else TOP - 0.1), "lined", full, bottom=y, t=0.16, line="lined", base=y)
    y0, y1 = 0.04, F1
    inner("x", K0, WX0 + T, WX1 - T, y0, [(-22.6, 1.8), (-18.7, 1.0), (-16.5, 1.0), (-11.0, 1.8)])
    inner("x", K1, WX0 + T, WX1 - T, y0, [(-25.0, 1.2), (-12.0, 2.4)])
    for x, a, c in ((-19.7, -3.0, K0), (-17.6, -3.0, K0), (-15.5, -3.0, K0)):
        inner("z", x, a, c, y0)
    inner("x", -3.0, -19.7, -15.5, y0)
    cv.stalls(b, -19.6, -17.7, -2.92, y0, 2, "s", "stall", "tile")
    cv.stalls(b, -17.5, -15.6, -2.92, y0, 2, "s", "stall", "tile")
    for x in (-17.95, -15.85):
        b.box((x, 0.8, 0.6), (0.36, 0.2, 1.4), m["tile"], solid=True)
    for x, z, n in ((-25.4, -6.2, 5), (-22.0, -5.6, 6), (-25.0, -2.0, 6), (-21.8, -0.6, 4)):
        hexes(b, x, y0, z, m, n)
    b.show("e", -2.1, 2.1, 0.95, 2.45, WX0 + T + 0.03, k["board2"])
    for x, z in ((-13.0, -6.4), (-10.4, -5.0), (-12.6, -2.6)):                    # the shop: benches with a vice on each
        b.box((x, 0.44, z), (1.9, 0.88, 0.9), m["wood"], solid=True)
        b.box((x + 0.75, 0.98, z + 0.3), (0.25, 0.2, 0.3), m["iron"])
    b.box((-8.7, 1.0, -1.0), (0.5, 2.0, 3.0), m["steel"], solid=True)
    b.block((-17.6, 0.5, -6.4), (2.8, 0.92, 0.5), "wood", solid=True, pics={"n": k["books"], "s": k["books"]})         # low shelves in the nook between them
    # the lunchroom
    b.block((-26.2, 0.5, 9.8), (0.8, 1.0, 5.0), "steel", solid=True, pics={"e": k["steel"], "w": k["steel"]})
    b.box((-26.2, 1.4, 9.8), (0.5, 0.05, 4.8), m["glass"])
    b.block((-27.3, 1.0, 11.0), (0.7, 2.0, 2.4), "steel", solid=True, pics={"e": k["steel"]})
    for x, z in ((-22.4, 8.2), (-22.0, 11.0), (-18.0, 8.4), (-17.6, 11.2), (-13.6, 8.0)):
        table(b, x, z, 2.6, 0.75, m, top="desk")
        for s in (-1, 1):
            b.box((x, 0.42, z + s * 0.62), (2.4, 0.05, 0.28), m["chair"])
    # upstairs: two rooms on the north, a pod on the south with its folding wall half across
    inner("x", K0, WX0 + T, WX1 - T, y1, [(-20.4, 1.2), (-10.0, 1.2)])
    inner("x", K1, WX0 + T, WX1 - T, y1, [(-24.6, 2.4), (-10.6, 2.0)])
    inner("z", -18.9, WN + T, K0, y1)
    b.desks.room((WX0 + T, -19.0, WN + T, K0), y1, "w", k["board"], 4, 3, first=2.8, skip=((3, 2), (0, 2)), teacher="wood")
    b.desks.room((-18.8, WX1 - T, WN + T, K0), y1, "w", k["board2"], 4, 4, first=2.9, skip=((3, 3), (1, 1)), teacher="wood")
    for i in range(6):
        z = K1 + 0.4 + 0.6 * i
        b.beam((-17.0 + 0.2 * (i % 2), y1 + 1.6, z), (-17.0 + 0.2 * ((i + 1) % 2), y1 + 1.6, z + 0.6), 0.06, 3.1, m["dado"], solid=True)
    for x, z, n in ((-25.4, 8.6, 6), (-21.6, 10.4, 5), (-19.4, 8.0, 4), (-13.6, 10.6, 6), (-10.4, 9.6, 5)):
        hexes(b, x, y1, z, m, n, seat="yellow" if x > -17 else "chair")
    b.show("s", -23.2, -20.4, y1 + 1.0, y1 + 2.0, K1 + 0.11, k["board"])
    b.show("s", -16.0, -12.6, y1 + 1.3, y1 + 2.0, K1 + 0.11, k["pinned"])
    for x in (-24.0, -17.0, -10.8):
        for y in (3.27, TOP - 0.12):
            b.box((x, y, 4.6), (2.0, 0.08, 0.4), m["lamp"])
    for x, z in ((-23.6, -3.4), (-12.0, -4.0), (-22.0, 9.6), (-13.0, 9.6)):
        for y in (3.27, TOP - 0.12):
            b.box((x, y, z), (1.2, 0.08, 1.2), m["lamp"])
    # lockers downstairs: orange, then someone ran out of orange
    for x0, n_, r in ((-15.0, 5, "orange"), (-21.0, 6, "orange"), (-18.0, 7, "dado")):
        old.lockers(b, x0, n_, K1 - 0.09, "n", k["l_" + r])

    # --- outside ---
    for x0, x1 in ((-26.0, -20.0), (-17.6, -12.6)):                               # planters that are also benches
        b.box(((x0 + x1) / 2, 0.24, 15.4), (x1 - x0, 0.48, 1.0), m["concrete"], solid=True)
        b.box(((x0 + x1) / 2, 0.5, 15.4), (x1 - x0 - 0.7, 0.04, 0.6), m["plant"])
        for i in range(3):
            b.seen.lathe(bl((x0 + 1.0 + i * (x1 - x0 - 2.0) / 2, 0, 15.4))[:2], [(0.5, 0.3), (0.85, 0.36), (1.1, 0.0)], 6, m["plant"], turn=15)
    sheet(b, [(14.0, 3.0, 13.2), (14.0, 2.6, 16.2), (25.0, 2.6, 16.2), (25.0, 3.0, 13.2)], 0.22, m["concrete"])     # the bus shelter
    for x in (15.2, 23.8):
        b.box((x, 1.3, 14.2), (0.4, 2.6, 1.2), m["brick"], solid=True)
    b.box((19.4, 0.44, 14.0), (5.6, 0.1, 0.5), m["wood"])
    b.box((19.4, 0.2, 14.0), (5.0, 0.4, 0.2), m["concrete"])
    b.hit((19.4, 0.24, 14.0), (5.6, 0.48, 0.5))
    cv.flagpole(b, -0.6, 13.2, 9.0, "steel", k["flag"])
    for i, r in enumerate(("orange", "book_a", "yellow", "red", "book_b")):
        cv.bicycle(b, -6.6 + 0.62 * i + (0.5 if i > 2 else 0.0), 10.2 + 0.1 * (i % 2), r, k["wheel"])
    b.box((-5.2, 0.4, 9.5), (3.6, 0.06, 0.06), m["steel"])
    for x in (-6.9, -3.5):
        b.box((x, 0.2, 9.5), (0.06, 0.4, 0.06), m["steel"])
    # the yard: three pipes, a pyramid of tyres' worth of timber, the balance logs
    for x, z, r, long in ((-23.0, -14.2, 0.95, 3.4), (-20.8, -14.6, 0.95, 2.6)):
        n = 8
        for i in range(n):
            a0, a1 = math.tau * i / n, math.tau * (i + 1) / n
            p, q = (x + r * math.cos(a0), r + r * math.sin(a0) - 0.06), (x + r * math.cos(a1), r + r * math.sin(a1) - 0.06)
            pi_, qi = (x + 0.84 * r * math.cos(a0), r + 0.84 * r * math.sin(a0) - 0.06), (x + 0.84 * r * math.cos(a1), r + 0.84 * r * math.sin(a1) - 0.06)
            ring = [p, q, qi, pi_]
            loft(b, [(u, y, z - long / 2) for u, y in ring], [(u, y, z + long / 2) for u, y in ring], m["concrete"], solid=True, seen=True)
    for i in range(4):
        s = 3.4 - 0.85 * i
        b.box((-12.0, 0.2 + 0.4 * i, -14.0), (s, 0.4, s), m["wood" if i % 2 else "bin"], solid=True)
    for x, z, ln in ((-5.6, -14.6, 3.0), (-2.6, -13.6, 2.2), (0.6, -14.8, 2.8)):
        b.box((x, 0.25, z), (ln, 0.24, 0.24), m["wood"], solid=True)
    cv.hoop(b, 4.4, -13.6, "w", k["hoop"], "iron", "hoop", post=True)
    for x in (17.4, 18.8, 20.2):
        b.box((x, 0.65, GN - 0.9), (1.2, 1.3, 1.0), m["bin"], solid=True)
        b.box((x, 1.33, GN - 0.9), (1.26, 0.08, 1.06), m["iron"])
    b.box((22.0, 1.1, GN - 0.8), (0.3, 2.2, 1.8), m["brick"], solid=True)

    notes = ("Oxgate south side: South School, 1974, on a lot of about 63 x 36 m. Brown brick and concrete, a leaning concrete "
             "brow (8.2 to 8.9 m), slit windows and hooded ones, three north-facing light scoops (10 m) over the commons, a "
             "slant-topped stair tower (10.6 m) and a striped gym. Step-free 2.4 m doors under a slab canopy. Both floors "
             "walkable: a carpeted ramp (9 degrees) climbs two sides of the library to a gallery and the upper classrooms, and "
             "the tower's stair joins them at the other end; lunchroom, workshop, washrooms, office with a slanted glass "
             "front, gym with climbing holds. Bus shelter in front; pipes and a timber pyramid in the yard. One image, 1024 across, painted by the script; the brown brick "
             "is the role `wall`, for the game to tint. The rooms are a part of their own, `inside`.")

    def far(f):
        def crown(x0, x1, z0, z1, y0, y1, skip=""):
            f.box(x0, x1, 0, y0, z0, z1, "".join(q for q in "nsew" if q not in skip))
            a0, a1, c0, c1 = x0 - (0.7 if "w" not in skip else 0), x1 + (0.7 if "e" not in skip else 0), z0 - 0.7, z1 + 0.7
            for q, w in (([(x0, y0, z1), (x1, y0, z1), (a1, y1, c1), (a0, y1, c1)], (0, 0, 1)), ([(x0, y0, z0), (x1, y0, z0), (a1, y1, c0), (a0, y1, c0)], (0, 0, -1)),
                         ([(x0, y0, z0), (x0, y0, z1), (a0, y1, c1), (a0, y1, c0)], (-1, 0, 0)), ([(x1, y0, z0), (x1, y0, z1), (a1, y1, c1), (a1, y1, c0)], (1, 0, 0))):
                if {1: "s", -1: "n"}.get(w[2], {1: "e", -1: "w"}.get(w[0])) not in skip:
                    f.poly(q, w)
            f.poly([(a0, y1 - 0.9, c0), (a0, y1 - 0.9, c1), (a1, y1 - 0.9, c1), (a1, y1 - 0.9, c0)], (0, 1, 0), deep=1.0, proud=0.5)
        crown(WX0, WX1, WN, WS, 6.7, 8.2)
        crown(CX1, GX1, GN, GS, 7.4, 8.9, "w")
        f.box(SX0, WX0, 0, 8.4, SZ0, SZ1, "nsw")
        f.poly([(SX0, 8.4, SZ1), (WX0, 8.4, SZ1), (WX0, 10.5, SZ1), (SX0, 10.5, SZ1)], (0, 0, 1))
        f.poly([(SX0, 8.4, SZ0), (SX0, 8.4, SZ1), (SX0, 10.5, SZ1)], (-1, 0, 0))
        f.poly([(SX0, 8.4, SZ0), (SX0, 10.5, SZ1), (WX0, 10.5, SZ1), (WX0, 8.4, SZ0)], (0, 1, 0))
        f.box(WX1, CX1, 0, 7.0, CN, CS, "ns")
        for za, ya, zb in ((CN, 9.0, -5.0), (-5.0, 10.0, 2.4), (2.4, 9.4, CS)):
            f.poly([(WX1, ya, za), (WX1, 7.0, zb), (CX1, 7.0, zb), (CX1, ya, za)], (0, 1, 0))
            f.poly([(WX1, 7.0, za), (CX1, 7.0, za), (CX1, ya, za), (WX1, ya, za)], (0, 0, -1), deep=0.6)
            for x, w in ((WX1, -1), (CX1, 1)):
                f.poly([(x, 7.0, za), (x, 7.0, zb), (x, ya, za)], (w, 0, 0))
        f.poly([(1.6, 3.85, CS), (12.4, 3.85, CS), (12.4, 3.85, 13.6), (4.4, 3.85, 13.6), (1.6, 3.85, 10.8)], (0, 1, 0), deep=0.6)
        f.poly([(4.4, 3.15, 13.6), (12.4, 3.15, 13.6), (12.4, 3.85, 13.6), (4.4, 3.85, 13.6)], (0, 0, 1), deep=0.6)
        f.box(CX1, 22.0, 3.82, 3.82, GS, 10.5, "u", deep=0.6)
        f.poly([(CX1, 0.9, 12.0), (22.0, 0.9, 12.0), (22.0, 3.8, 10.5), (CX1, 3.8, 10.5)], (0, 0, 1))
        f.box(CX1, 22.0, 0, 0.95, GS, 12.0, "s")
        f.poly([(22.0, 0, GS), (22.0, 0, 12.0), (22.0, 0.9, 12.0), (22.0, 3.8, 10.5), (22.0, 3.8, GS)], (1, 0, 0))
        f.poly([(14.0, 3.0, 13.2), (14.0, 2.6, 16.2), (25.0, 2.6, 16.2), (25.0, 3.0, 13.2)], (0, 1, 0), deep=0.4)
    b.unflicker = True
    b.finish(notes, tints={"wall": "#86634d"}, shots=(("front", 326, 18, 0.88), ("back", 150, 22, 0.88)), middle=(0.0, 3.6, 0.0), far=far,
             eyes=((6.4, 1.7, 14.6, 0), (8.6, 1.7, 5.6, 320), (-24.0, 5.3, 2.5, 60), (-9.0, 1.7, 11.5, 290), (28.0, 1.7, 3.0, 310), (0.0, 5.3, 5.2, 350)))


if __name__ == "__main__":
    build()
