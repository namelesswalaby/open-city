"""Oxgate south side: South School (`oxgate_south_school`), 1974.

The energy crisis built it: brown brick and board-marked concrete, slit windows and a few
big ones in hoods, a heavy concrete brow leaning out round the roof, and three light scoops
over the middle. The plan is open: the commons is the library, with a carpeted mound to read
on and a long ramp that climbs two sides of the room to the upper floor. A stair tower stands
at the west end, the gym at the east with the stripes somebody's older sister painted.
Buses stop in front, on Saddler Street; the yard behind has concrete pipes to crawl through.

Both floors are walkable, by the ramp or the stair tower.

Game axes (x east, y up, z south), front +Z, zero in the middle of the lot (64 x 36 m).

    python3 build.py oxgate_south_school      (run from the art folder)
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl
from oxgate_mill_church_hall import T, door, face, finish, floor, footing, loft, pad, rail, sheet, stair, table, wall, window
from oxgate_mill_school import bicycle, classroom, flagpole, hoop, seat_at, washroom

NAME = "oxgate_south_school"
COLOURS = {
    "brick": ("#5e4334", 0.9),        # dark brown brick
    "concrete": ("#a8a095", 0.95),    # board-marked, streaked
    "concrete_dark": ("#857e75", 0.95),
    "bronze": ("#4a3a2c", 0.45),      # window frames
    "glass": ("#7f9fa8", 0.2),
    "orange": ("#d2662a", 0.6),
    "yellow": ("#dda53a", 0.6),
    "red": ("#9c3a2a", 0.6),
    "door": ("#d2662a", 0.55),
    "roof": ("#5f5d58", 0.95),
    "carpet": ("#8a5a34", 0.98),      # burnt orange, once
    "carpet_b": ("#6b6a3c", 0.98),    # avocado
    "tile_floor": ("#8d7f6e", 0.6),
    "gym_floor": ("#c0925a", 0.5),
    "plaster": ("#e0d6c0", 0.9),
    "dado": ("#c98f4a", 0.7),
    "wood": ("#8b6239", 0.6),
    "desk": ("#c9a874", 0.5),
    "chair": ("#d2662a", 0.5),
    "slate_board": ("#3a5a48", 0.8),
    "iron": ("#2f2c2a", 0.6),
    "steel": ("#b0b3b2", 0.35),
    "tile": ("#d9cfb4", 0.5),
    "stall": ("#8a5a34", 0.6),
    "hoop": ("#c8552b", 0.5),
    "gilt": ("#c9a24a", 0.35),
    "flag": ("#b23a33", 0.8),
    "book_a": ("#4d6a7a", 0.8),
    "book_b": ("#7a7a3e", 0.8),
    "plant": ("#5d7f3c", 0.9),
    "asphalt": ("#4c4c4d", 0.95),
    "paving": ("#9c978d", 0.95),
    "paint_line": ("#e8e2cf", 0.7),
    "lamp": ("#f6e7b0", 0.3),
    "bin": ("#5a4a3a", 0.6),
    "sign_panel": ("#efe8d6", 0.5),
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


def hood(b, along, at, out, gap, m, deep=0.7, cols=2, lean=0.0):
    """A big window in a concrete box that stands out from the wall."""
    u, w, s, h = gap
    put = face(b, along, at, out)
    window(b, along, at, out, gap, m, cols=cols, rows=1, frame="bronze", sill=None, head=None, solid=False)
    d = T / 2 + deep / 2
    put(u, h + 0.12, d, (w + 0.5, 0.24, deep), m["concrete"], solid=True)
    put(u, s - 0.1, d - 0.15, (w + 0.5, 0.2, deep - 0.3), m["concrete"], solid=True)
    put(u - w / 2 - 0.12, (s + h) / 2, d, (0.26, h - s, deep), m["concrete"])
    put(u + w / 2 + 0.12, (s + h) / 2, d - 0.1, (0.26, h - s, deep - 0.2), m["concrete"])


def slit(b, along, at, out, gap, m):
    window(b, along, at, out, gap, m, cols=1, rows=1, frame="bronze", sill=None, head=None, solid=False)


def hexes(b, x, y, z, m, n=5, r=0.75, seat="chair"):
    """A six-sided table with stools round it."""
    b.seen.disc(bl((x, y + 0.7, z)), r, 0.06, m["desk"], axis="z", sides=6)
    b.box((x, y + 0.34, z), (0.3, 0.68, 0.3), m["iron"])
    b.hit((x, y + 0.36, z), (r * 1.5, 0.72, r * 1.5))
    for i in range(n):
        a = 0.5 + math.tau * i / 6
        b.box((x + (r + 0.3) * math.cos(a), y + 0.22, z + (r + 0.3) * math.sin(a)), (0.34, 0.44, 0.34), m[seat])


def ramp(b, along, u0, u1, c0, c1, y0, y1, mat, under, thick=0.24, filled=False):
    """A sloping floor from u0 to u1, solid, its top from y0 to y1."""
    def ring(c):
        pts = [(u0, y0), (u1, y1), (u1, y0 - 0.02 if filled else y1 - thick), (u0, y0 - (0.02 if filled else thick))]
        return [(u, max(y, 0.0), c) if along == "x" else (c, max(y, 0.0), u) for u, y in pts]
    loft(b, ring(c0), ring(c1), mat, solid=True, a_mat=under, b_mat=under)


def build():
    oc.reset()
    m = {r: oc.mat(r, c, rough=k) for r, (c, k) in COLOURS.items()}
    b = Build(NAME)
    b.first = m["brick"]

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
    wall(b, "x", fz, WX0, WX1, TOP, m["brick"], big_f + slit_f + [out_f], line=m["plaster"], out=1, glazed=big_f + slit_f)
    for g, c in zip(big_f, (2, 3, 3, 2)):
        hood(b, "x", fz, 1, g, m, cols=c)
    for g in slit_f:
        slit(b, "x", fz, 1, g, m)
    door(b, "x", fz, 1, out_f, m, frame="bronze")
    big_b = [(-24.0, 4.8, 0.9, 2.8), (-11.8, 3.4, 0.9, 2.8), (-25.4, 2.8, 4.6, 6.3), (-13.0, 5.0, 4.6, 6.3)]
    slit_b = [(-20.4, 0.5, 0.5, 2.9), (-15.2, 0.5, 0.5, 2.9), (-14.2, 0.5, 0.5, 2.9), (-22.4, 0.5, 4.1, 6.5), (-21.4, 0.5, 4.1, 6.5), (-18.0, 0.5, 4.1, 6.5)]
    wall(b, "x", bz, WX0, WX1, TOP, m["brick"], big_b + slit_b, line=m["plaster"], out=-1, glazed=big_b + slit_b)
    for g, c in zip(big_b, (3, 2, 2, 3)):
        hood(b, "x", bz, -1, g, m, cols=c, deep=0.55)
    for g in slit_b:
        slit(b, "x", bz, -1, g, m)
    west = [(4.6, 1.8, 0.0, 2.4), (4.6, 1.8, F1, F1 + 2.4)]
    slit_w = [(-6.4, 0.5, 0.5, 2.9), (-5.4, 0.5, 0.5, 2.9), (9.6, 0.5, 0.5, 2.9), (-4.4, 0.5, 4.1, 6.5), (8.8, 0.5, 4.1, 6.5), (9.8, 0.5, 4.1, 6.5), (10.8, 0.5, 4.1, 6.5)]
    wall(b, "z", wx, WN, WS, TOP, m["brick"], west + slit_w, line=m["plaster"], out=-1, glazed=slit_w)
    for g in slit_w:
        slit(b, "z", wx, -1, g, m)
    east = [(4.6, 1.8, 0.0, 2.4), (4.6, 1.8, F1, F1 + 2.4)]
    wall(b, "z", ex, WN, WS, TOP, m["brick"], east + [(10.6, 0.5, 4.1, 6.5)], line=m["plaster"], out=1)
    slit(b, "z", ex, 1, (10.6, 0.5, 4.1, 6.5), m)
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
    wall(b, "z", xt, SZ0, SZ1, cut, m["concrete"], slots, out=-1, glazed=slots)
    for g in slots:
        slit(b, "z", xt, -1, g, m)
    wall(b, "x", zf, SX0, WX0, 10.55, m["concrete"], [(-30.2, 1.6, 0.0, 2.3), (-29.0, 0.45, 4.2, 9.2)], out=1)
    slit(b, "x", zf, 1, (-29.0, 0.45, 4.2, 9.2), m)
    door(b, "x", zf, 1, (-30.2, 1.6, 0.0, 2.3), m, frame="bronze")
    wall(b, "x", SZ0 + T / 2, SX0, WX0, 8.4, m["concrete"], out=-1)
    wall(b, "z", WX0 - 0.1, SZ0, SZ1, cut, m["concrete"], bottom=TOP, t=0.2)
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
    teeth = [(CN, 9.0), (-5.0, 7.0), (-4.999, 10.0), (2.4, 7.0), (2.401, 9.4), (CS, 7.0)]
    glass_n = [(-4.0, 2.4, 4.6, 6.2), (1.4, 0.5, 2.6, 6.4), (2.6, 0.5, 2.6, 6.4), (3.8, 0.5, 2.6, 6.4)]
    yard = (8.7, 1.5, 0.0, 2.3)
    wall(b, "x", CN + T / 2, WX1, CX1, 7.0, m["brick"], glass_n + [yard], line=m["plaster"], out=-1, glazed=glass_n)
    slit(b, "x", CN + T / 2, -1, glass_n[0], m)
    for g in glass_n[1:]:
        slit(b, "x", CN + T / 2, -1, g, m)
    door(b, "x", CN + T / 2, -1, yard, m, frame="bronze")
    entry = (6.4, 2.4, 0.0, 2.5)
    front = [entry, (3.4, 2.4, 0.6, 2.9), (6.2, 5.6, 4.0, 6.2), (-4.4, 4.0, 4.5, 6.3), (-5.6, 0.5, 0.5, 2.9), (-4.6, 0.5, 0.5, 2.9)]
    wall(b, "x", CS - T / 2, WX1, CX1, 6.8, m["concrete"], front, line=m["plaster"], out=1, glazed=front[1:])
    door(b, "x", CS - T / 2, 1, entry, m, leaves=2, frame="bronze")
    for g, c in zip(front[1:], (2, 4, 3, 1, 1)):
        window(b, "x", CS - T / 2, 1, g, m, cols=c, rows=1, frame="bronze", sill=None, head=None, solid=False)
    wall(b, "z", WX1 - T / 2, CN, CS, teeth, m["concrete"], bottom=TOP, line=m["plaster"], out=-1)
    wall(b, "z", WX1 - T / 2, CN + 0.05, WN + 0.05, TOP, m["brick"], line=m["plaster"], out=-1)
    wall(b, "z", CX1 - T / 2, CN + 0.05, CS, teeth, m["concrete"], [(-2.0, 2.2, 0.0, 2.5), (7.0, 1.1, 0.0, 2.2)], line=m["plaster"], out=1)
    for (za, ya), (zb, yb) in ((teeth[0], teeth[1]), (teeth[2], teeth[3]), (teeth[4], teeth[5])):
        if zb == CS:                                                             # the last one carries on over the front wall
            yb, zb = yb - 0.15, zb + 0.35
        sheet(b, [(WX1 - 0.3, ya, za - 0.15), (WX1 - 0.3, yb, zb), (CX1 + 0.05, yb, zb), (CX1 + 0.05, ya, za - 0.15)], 0.22, m["roof"], under=m["yellow" if za > 2 else "orange" if za > -6 else "red"])
        b.box(((WX1 + CX1) / 2, (6.95 + ya) / 2 - 0.1, za), (CX1 - WX1 - 0.4, ya - 6.95 - 0.1, 0.06), m["glass"], solid=True)
        for i in range(7):
            b.box((WX1 + 0.4 + (CX1 - WX1 - 0.8) * i / 6, (6.95 + ya) / 2 - 0.1, za), (0.09, ya - 7.0, 0.14), m["bronze"])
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
        b.box((x, 0.7, z), (sx, 1.4, sz), m["wood"], solid=True)
        n = 3
        for i in range(n):
            k = (i + 0.5) / n - 0.5
            for y in (0.35, 0.95):
                b.box((x + (sx * k if sx > sz else 0), y, z + (sz * k if sz > sx else 0)),
                      (sx / n - 0.12 if sx > sz else sx + 0.06, 0.34, sz / n - 0.12 if sz > sx else sz + 0.06), m[("book_a", "red", "book_b", "yellow")[(i + int(y * 10) + int(x)) % 4]])
    b.box((-1.2, 0.5, 5.4), (2.8, 1.0, 0.7), m["wood"], solid=True)              # the desk under the gallery
    b.box((-0.4, 1.2, 5.4), (0.45, 0.36, 0.3), m["iron"])
    seat_at(b, -1.6, 0.04, 6.2, "n", m)
    b.box((9.4, 0.35, 4.6), (0.8, 0.7, 2.0), m["concrete"], solid=True)
    b.seen.lathe(bl((9.4, 0, 4.2))[:2], [(0.7, 0.1), (1.3, 0.55), (2.2, 0.4), (2.7, 0.0)], 6, m["plant"], turn=20)
    b.seen.lathe(bl((9.4, 0, 5.2))[:2], [(0.7, 0.3), (1.1, 0.45), (1.4, 0.0)], 6, m["plant"], turn=10)

    # --- the way in: a concrete slab on two uneven legs ---
    b.slab([(1.6, CS), (10.6, CS), (12.4, 9.8), (12.4, 13.6), (4.4, 13.6), (1.6, 10.8)], 3.15, 3.85, m["concrete"], solid=True)
    b.slab([(4.6, 11.4), (5.6, 12.4), (5.6, 13.0), (4.0, 11.4)], 0.0, 3.15, m["concrete"], solid=True)
    b.box((11.6, 1.58, 12.6), (0.5, 3.15, 1.6), m["concrete"], solid=True)
    b.box((8.6, 3.5, 13.64), (5.6, 0.46, 0.06), m["sign_panel"])
    b.box((6.4, 3.1, 10.8), (2.6, 0.08, 0.3), m["lamp"])

    # --- the office: a low brick room with a slanted glass front ---
    az = 12.0
    gable = [(GS, 3.7), (10.4, 3.7), (az, 1.0)]
    wall(b, "z", 22.0 - T / 2, GS, az, gable, m["brick"], [(8.0, 1.1, 0.0, 2.2)], line=m["plaster"], out=1)
    wall(b, "z", CX1 + T / 2, CS, az, [(CS, 3.7), (10.4, 3.7), (az, 1.0)], m["brick"], line=m["plaster"], out=-1)
    b.box((16.0, 0.5, az - T / 2), (12.0, 1.0, T), m["brick"], solid=True)
    loft(b, [(CX1 + T, 0.95, az - 0.2), (22.0 - T, 0.95, az - 0.2), (22.0 - T, 3.62, 10.45), (CX1 + T, 3.62, 10.45)],
         [(CX1 + T, 1.0, az - 0.12), (22.0 - T, 1.0, az - 0.12), (22.0 - T, 3.67, 10.53), (CX1 + T, 3.67, 10.53)], m["glass"], solid=True)
    for i in range(7):
        x = CX1 + 0.35 + i * 11.3 / 6
        b.beam((x, 0.98, az - 0.1), (x, 3.68, 10.5), 0.1, 0.12, m["bronze"])
    b.box((16.0, 3.7, (GS + 10.5) / 2), (12.1, 0.24, 10.5 - GS), m["roof"], solid=True, faces={"bottom": m["plaster"], "front": m["concrete"], "left": m["concrete"]})
    b.box((14.2, 0.52, 8.6), (0.6, 1.04, 4.4), m["wood"], solid=True)            # the counter where you explain yourself
    for z, r in ((7.4, "orange"), (8.2, "orange"), (9.6, "yellow")):
        seat_at(b, 11.0, 0.04, z, "e", m)
    for x, z in ((16.8, 9.4), (19.2, 7.6)):
        b.box((x, 0.38, z), (1.6, 0.76, 0.8), m["desk"], solid=True)
        seat_at(b, x, 0.04, z - 0.8, "s", m)
    door(b, "z", 22.0 - T / 2, 1, (8.0, 1.1, 0.0, 2.2), m, frame="bronze")

    # --- the gym ---
    gb = [(13.4, 1.6, 0.0, 2.4), (24.0, 0.5, 4.0, 6.6), (25.2, 0.5, 4.0, 6.6), (28.6, 0.5, 4.0, 6.6)]
    wall(b, "x", GN + T / 2, CX1, GX1, 7.8, m["brick"], gb, line=m["plaster"], out=-1, glazed=gb[1:])
    for g in gb[1:]:
        slit(b, "x", GN + T / 2, -1, g, m)
    door(b, "x", GN + T / 2, -1, gb[0], m, leaves=2, frame="bronze")
    gf = [(26.4, 1.8, 0.0, 2.4), (14.0, 5.0, 4.8, 6.6)]
    wall(b, "x", GS - T / 2, CX1, GX1, 7.8, m["brick"], gf, line=m["plaster"], out=1, glazed=gf[1:])
    window(b, "x", GS - T / 2, 1, gf[1], m, cols=5, rows=1, frame="bronze", sill=None, head=None, solid=False)
    door(b, "x", GS - T / 2, 1, gf[0], m, leaves=2, frame="bronze")
    b.box((26.4, 2.85, GS + 0.6), (3.2, 0.3, 1.5), m["concrete"], solid=True)
    wall(b, "z", GX1 - T / 2, GN, GS, 7.8, m["brick"], line=m["plaster"], out=1)
    wall(b, "z", CX1 - T / 2, GN, CN, 7.8, m["brick"], line=m["plaster"], out=-1)
    wall(b, "z", CX1 + 0.05, CN, GS, 7.8, m["concrete"], bottom=7.0, t=0.2)
    floor(b, (CX1, GX1 - 0.1, GN + 0.1, GS - 0.1), 7.9, m["roof"], under=m["concrete_dark"], thick=0.3)
    brow(b, CX1, GX1, GN, GS, 7.4, 8.9, m, lean=0.7, skip=("w",))
    for z in (-10.6, -6.6, -2.6, 1.8):
        b.box(((CX1 + GX1) / 2, 7.2, z), (GX1 - CX1 - 0.6, 0.8, 0.35), m["concrete"])
    # the stripes: up the east wall, round the corner and along the front
    for i, r in enumerate(("red", "orange", "yellow")):
        y = 3.5 + 0.55 * i
        x = GX1 + 0.03
        b.box((x, y, GS - 1.6 - 0.27 * i), (0.04, 0.45, 3.2 + 0.54 * i), m[r])
        b.beam((x, y - 0.02, GS - 3.2 - 0.54 * i + 0.1), (x, y - 3.2, GS - 6.4 - 0.54 * i), 0.04, 0.45, m[r])
        b.box((27.0, y, GS + 0.03), (8.0, 0.45, 0.04), m[r])
        b.box((x, 0.3 + 0.55 * i, -7.0 - 0.1 * i), (0.04, 0.45, 13.2 - 0.9 * i), m[r])
    # inside the gym
    for x, z, sx, s in ((20.6, -12.6, 15.0, 0.07), (20.6, 4.0, 15.0, 0.07), (13.1, -4.3, 0.07, 16.6), (28.1, -4.3, 0.07, 16.6), (20.6, -4.3, 15.0, 0.07)):
        b.box((x, 0.045, z), (sx, 0.012, s), m["paint_line"])
    hoop(b, 20.6, GN + T + 0.7, "s", m)
    hoop(b, 20.6, GS - T - 0.7, "n", m)
    for i in range(3):                                                           # the benches, pulled out on one side
        b.box((GX1 - T - 0.35 - 0.7 * i, 0.6 - 0.2 * i, -3.6), (0.7, 1.2 - 0.4 * i, 9.0), m["wood"], solid=True)
    for x, y, r in ((12.4, 1.0, "red"), (13.4, 1.9, "yellow"), (11.9, 2.6, "orange"), (13.0, 3.3, "red"), (12.2, 4.2, "yellow"), (13.6, 4.7, "orange"), (11.6, 1.6, "yellow")):
        b.box((x, y, GS - T - 0.06), (0.28, 0.2, 0.16), m[r])          # holds for climbing, on the wall by the office
    b.box((CX1 + T + 0.5, 0.5, -11.8), (0.9, 1.0, 2.0), m["orange"], solid=True)  # the mats
    for x in (15.0, 21.0, 27.0):
        for z in (-8.6, -0.4):
            b.box((x, 6.72, z), (0.8, 0.14, 0.8), m["lamp"])

    # --- the west wing inside ---
    def inner(along, at, a, c, y, gaps=(), top=None):
        full = [(u, w, y, y + 2.2) for u, w in gaps]
        wall(b, along, at, a, c, top or (3.3 if y < 1 else TOP - 0.1), m["plaster"], full, bottom=y, t=0.16)
    y0, y1 = 0.04, F1
    inner("x", K0, WX0 + T, WX1 - T, y0, [(-22.6, 1.8), (-18.7, 1.0), (-16.5, 1.0), (-11.0, 1.8)])
    inner("x", K1, WX0 + T, WX1 - T, y0, [(-25.0, 1.2), (-12.0, 2.4)])
    for x, a, c in ((-19.7, -3.0, K0), (-17.6, -3.0, K0), (-15.5, -3.0, K0)):
        inner("z", x, a, c, y0)
    inner("x", -3.0, -19.7, -15.5, y0)
    washroom(b, -19.6, -17.7, -2.92, y0, 2, m)
    washroom(b, -17.5, -15.6, -2.92, y0, 2, m)
    for x in (-17.95, -15.85):
        b.box((x, 0.8, 0.6), (0.36, 0.2, 1.4), m["tile"], solid=True)
    for x, z, n in ((-25.4, -6.2, 5), (-22.0, -5.6, 6), (-25.0, -2.0, 6), (-21.8, -0.6, 4)):
        hexes(b, x, y0, z, m, n)
    b.box((WX0 + T + 0.04, 1.6, 0.0), (0.05, 1.2, 3.6), m["slate_board"])
    for x, z in ((-13.0, -6.4), (-10.4, -5.0), (-12.6, -2.6)):                    # the shop: benches with a vice on each
        b.box((x, 0.44, z), (1.9, 0.88, 0.9), m["wood"], solid=True)
        b.box((x + 0.75, 0.98, z + 0.3), (0.25, 0.2, 0.3), m["iron"])
    b.box((-8.7, 1.0, -1.0), (0.5, 2.0, 3.0), m["steel"], solid=True)
    b.box((-17.6, 0.45, -6.4), (2.8, 0.9, 0.5), m["book_a"], solid=True)         # low shelves in the nook between them
    # the lunchroom
    b.box((-26.2, 0.5, 9.8), (0.8, 1.0, 5.0), m["steel"], solid=True)
    b.box((-26.2, 1.4, 9.8), (0.5, 0.05, 4.8), m["glass"])
    b.box((-27.3, 1.0, 11.0), (0.7, 2.0, 2.4), m["steel"], solid=True)
    for x, z in ((-22.4, 8.2), (-22.0, 11.0), (-18.0, 8.4), (-17.6, 11.2), (-13.6, 8.0)):
        table(b, x, z, 2.6, 0.75, m, top="desk")
        for s in (-1, 1):
            b.box((x, 0.42, z + s * 0.62), (2.4, 0.05, 0.28), m["chair"])
    # upstairs: two rooms on the north, a pod on the south with its folding wall half across
    inner("x", K0, WX0 + T, WX1 - T, y1, [(-20.4, 1.2), (-10.0, 1.2)])
    inner("x", K1, WX0 + T, WX1 - T, y1, [(-24.6, 2.4), (-10.6, 2.0)])
    inner("z", -18.9, WN + T, K0, y1)
    classroom(b, (WX0 + T, -19.0, WN + T, K0), y1, "w", m, 4, 3, first=2.8, skip=((3, 2), (0, 2)))
    classroom(b, (-18.8, WX1 - T, WN + T, K0), y1, "w", m, 4, 4, first=2.9, skip=((3, 3), (1, 1)))
    for i in range(6):
        z = K1 + 0.4 + 0.6 * i
        b.beam((-17.0 + 0.2 * (i % 2), y1 + 1.6, z), (-17.0 + 0.2 * ((i + 1) % 2), y1 + 1.6, z + 0.6), 0.06, 3.1, m["dado"], solid=True)
    for x, z, n in ((-25.4, 8.6, 6), (-21.6, 10.4, 5), (-19.4, 8.0, 4), (-13.6, 10.6, 6), (-10.4, 9.6, 5)):
        hexes(b, x, y1, z, m, n, seat="yellow" if x > -17 else "chair")
    b.box((-22.0, y1 + 1.6, K1 + 0.12), (2.4, 1.1, 0.05), m["slate_board"])
    for x in (-24.0, -17.0, -10.8):
        for y in (3.27, TOP - 0.12):
            b.box((x, y, 4.6), (2.0, 0.08, 0.4), m["lamp"])
    for x, z in ((-23.6, -3.4), (-12.0, -4.0), (-22.0, 9.6), (-13.0, 9.6)):
        for y in (3.27, TOP - 0.12):
            b.box((x, y, z), (1.2, 0.08, 1.2), m["lamp"])
    # lockers downstairs: orange, then someone ran out of orange
    for x0, k, r in ((-15.0, 5, "orange"), (-21.0, 6, "orange"), (-18.0, 7, "dado")):
        zc = K1 - 0.28
        b.box((x0 + 0.21 * k, 0.92, zc), (0.42 * k, 1.76, 0.38), m[r], solid=True)
        for i in range(1, k):
            b.box((x0 + 0.42 * i, 0.92, zc - 0.195), (0.03, 1.7, 0.02), m["iron"])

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
    flagpole(b, -0.6, 13.2, 9.0, m)
    for i, r in enumerate(("orange", "book_a", "yellow", "red", "book_b")):
        bicycle(b, -6.6 + 0.62 * i + (0.5 if i > 2 else 0.0), 10.2 + 0.1 * (i % 2), m, r)
    b.box((-5.2, 0.4, 9.5), (3.6, 0.06, 0.06), m["steel"])
    for x in (-6.9, -3.5):
        b.box((x, 0.2, 9.5), (0.06, 0.4, 0.06), m["steel"])
    # the yard: three pipes, a pyramid of tyres' worth of timber, the balance logs
    for x, z, r, long in ((-23.0, -14.2, 0.95, 3.4), (-20.8, -14.6, 0.95, 2.6)):
        n = 10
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
    hoop(b, 4.4, -13.6, "w", m, wall_=False)
    for x in (17.4, 18.8, 20.2):
        b.box((x, 0.65, GN - 0.9), (1.2, 1.3, 1.0), m["bin"], solid=True)
        b.box((x, 1.33, GN - 0.9), (1.26, 0.08, 1.06), m["iron"])
    b.box((22.0, 1.1, GN - 0.8), (0.3, 2.2, 1.8), m["brick"], solid=True)

    notes = ("Oxgate south side: South School, 1974, on a lot of about 63 x 36 m. Brown brick and concrete, a leaning concrete "
             "brow (8.2 to 8.9 m), slit windows and hooded ones, three north-facing light scoops (10 m) over the commons, a "
             "slant-topped stair tower (10.6 m) and a striped gym. Step-free 2.4 m doors under a slab canopy. Both floors "
             "walkable: a carpeted ramp (9 degrees) climbs two sides of the library to a gallery and the upper classrooms, and "
             "the tower's stair joins them at the other end; lunchroom, workshop, washrooms, office with a slanted glass "
             "front, gym with climbing holds. Bus shelter in front; pipes and a timber pyramid in the yard. Blank sign boards.")
    finish(b, notes, (("front", 326, 20), ("back", 150, 26)), (0.0, 3.6, 0.0), zoom=1.04)


if __name__ == "__main__":
    build()
