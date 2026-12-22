"""Oxgate north side: North School (`oxgate_north_school`), the bright one, 1957.

One storey of blond brick, glass and enamel panels, built the year the streets round it were.
Classrooms either side of a long corridor lit from above; a folded roof, like a paper fan,
over the glass lobby and out over the door on Mill Street; a round kindergarten at the west
end; a hall under a barrel roof at the east with a mosaic the first pupils laid on its blank
front. A slab of a chimney stands off the middle. The yard is behind.

Everything is on one floor and walkable: lobby, corridor, five classrooms, kindergarten,
washrooms, office, staff room, the hall with its kitchen, and five doors out.

Game axes (x east, y up, z south), front +Z, zero in the middle of the lot (64 x 32 m).

    python3 build.py oxgate_north_school      (run from the art folder)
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
from oxgate_mill_church_hall import T, door, face, finish, footing, loft, pad, sheet, table, wall, window
from oxgate_mill_school import classroom, flagpole, hoop, seat_at, washroom

NAME = "oxgate_north_school"
COLOURS = {
    "brick": ("#cfae7a", 0.9),        # blond Roman brick
    "brick_dark": ("#8f7350", 0.9),
    "aqua": ("#4f9f9c", 0.45),        # enamel panels
    "mustard": ("#d3a236", 0.45),
    "coral": ("#cb6549", 0.45),
    "white": ("#eceade", 0.5),        # fascias, steel, the folded roof
    "frame": ("#dfe0d8", 0.4),
    "roof": ("#8c8a82", 0.95),        # gravel
    "glass": ("#7f9fa8", 0.2),
    "block": ("#b8d0cc", 0.35),       # glass block
    "door": ("#cb6549", 0.5),
    "floor": ("#b9b5a4", 0.6),        # vinyl tile
    "hall_floor": ("#8fa39b", 0.55),  # terrazzo
    "gym_floor": ("#c79a60", 0.5),
    "plaster": ("#ebe6d6", 0.9),
    "dado": ("#a9c4b9", 0.6),         # glazed tile, to the elbow
    "wood": ("#b58a57", 0.6),         # birch
    "desk": ("#cdb07d", 0.5),
    "chair": ("#4f9f9c", 0.5),
    "slate_board": ("#3a5a48", 0.8),  # green, not black
    "iron": ("#3a3d40", 0.6),
    "steel": ("#b4b9ba", 0.35),
    "tile": ("#e4e3da", 0.5),
    "stall": ("#d3a236", 0.6),
    "hoop": ("#c8552b", 0.5),
    "gilt": ("#c9a24a", 0.35),
    "flag": ("#b23a33", 0.8),
    "rug": ("#5a78a8", 0.95),
    "asphalt": ("#505152", 0.95),
    "paving": ("#aaa69c", 0.95),
    "grass": ("#6f8a4c", 1.0),
    "paint_line": ("#f0ecdc", 0.7),
    "lamp": ("#f6e7b0", 0.3),
    "bin": ("#3e5d6b", 0.6),
    "sign_panel": ("#efe8d6", 0.5),
}

W, E = -30.0, 12.0                           # the classroom range
CZ = 1.4                                     # half the corridor
N, S = -9.4, 9.2
H = 3.2                                      # underside of the flat roofs
LX0, LX1, LZ = -2.2, 11.9, 10.0              # the lobby and office under the folded roof
GX0, GX1, GN, GS = 12.0, 31.0, -13.0, 6.0    # the hall
SPRING, CROWN = 4.4, 8.4
KX, KZ, KR = -25.2, 8.4, 6.2                 # the round room: middle and half-width across flats


def edge(b, p, q, y0, y1, mat, thick=0.25, solid=True, seen=True, k0=0.0, k1=1.0):
    """A straight wall between two (x, z) points, centred on the line; k0..k1 of its length."""
    dx, dz = q[0] - p[0], q[1] - p[1]
    length = math.hypot(dx, dz)
    nx, nz = -dz / length * thick / 2, dx / length * thick / 2
    a, c = (p[0] + dx * k0, p[1] + dz * k0), (p[0] + dx * k1, p[1] + dz * k1)
    ring = [(a[0] - nx, a[1] - nz), (c[0] - nx, c[1] - nz), (c[0] + nx, c[1] + nz), (a[0] + nx, a[1] + nz)]
    loft(b, [(x, y0, z) for x, z in ring], [(x, y1, z) for x, z in ring], mat, solid=solid, seen=seen)


def glazing(b, along, at, out, a, c, colours, m, sill=0.9, head=2.9, top=H, bars=2):
    """A wall of bays between white posts: an enamel panel, a strip of glass, a band over.
    colours: one panel colour a bay; None leaves the bay's glass down to the floor."""
    put = face(b, along, at, out)
    n = len(colours)
    w = (c - a) / n
    put((a + c) / 2, (sill + head) / 2, 0.0, (c - a, head - sill, 0.05), m["glass"])
    put((a + c) / 2, (head + top) / 2, 0.0, (c - a, top - head, 0.2), m["white"])
    put((a + c) / 2, head * 0.5, 0.0, (c - a, head, 0.14), m["glass"], solid=True, seen=False)
    put((a + c) / 2, sill, 0.05, (c - a, 0.07, 0.16), m["frame"])
    for i, r in enumerate(colours):
        put(a + w * (i + 0.5), sill / 2, 0.0, (w, sill, 0.05 if r is None else 0.12), m[r or "glass"])
        put(a + w * i, head / 2, 0.04, (0.12, head, 0.2), m["white"])
        for j in range(1, bars):
            put(a + w * (i + j / bars), (sill + head) / 2, 0.02, (0.05, head - sill, 0.08), m["frame"])
        put(a + w * (i + 0.5), sill + 0.62, 0.02, (w - 0.1, 0.05, 0.07), m["frame"])
    put(c, head / 2, 0.04, (0.12, head, 0.2), m["white"])


def room_wall(b, along, at, a, c, m, gaps=(), top=H, y=0.04, dado=True, t=0.16):
    """An inside wall, glazed tile to the elbow on the corridor walls. gaps: (middle, width)."""
    full = [(u, w, y, 2.24) for u, w in gaps]
    if dado:
        wall(b, along, at, a, c, 1.2, m["dado"], full, bottom=y, t=t + 0.02)
    wall(b, along, at, a, c, top, m["plaster"], [(u, w, s if not dado else 1.2, h) for u, w, s, h in full], bottom=1.2 if dado else y, t=t)


def flat_roof(b, x0, x1, z0, z1, m, y=H, thick=0.34):
    """A flat roof with a white edge, gravel over, white board under."""
    b.box(((x0 + x1) / 2, y + thick / 2, (z0 + z1) / 2), (x1 - x0, thick, z1 - z0), m["white"], solid=True)
    b.box(((x0 + x1) / 2, y + thick + 0.01, (z0 + z1) / 2), (x1 - x0 - 0.4, 0.04, z1 - z0 - 0.4), m["roof"])


def build():
    oc.reset()
    m = {r: oc.mat(r, c, rough=k) for r, (c, k) in COLOURS.items()}
    b = Build(NAME)
    b.first = m["brick"]

    # --- the ground ---
    pad(b, W, E, N, -CZ, m["floor"])
    pad(b, W, E, -CZ, CZ, m["hall_floor"])
    pad(b, -17.2, LX0, CZ, S, m["floor"])
    pad(b, LX0, 6.3, CZ, LZ, m["hall_floor"])
    pad(b, 6.3, E, CZ, LZ, m["floor"])
    pad(b, GX0, GX1, GN, GS, m["gym_floor"])
    pad(b, 7.0, E, -12.0, N, m["paving"])
    footing(b, W, E, N, CZ, m["brick_dark"])
    footing(b, -17.2, E, CZ, S, m["brick_dark"])
    footing(b, GX0, GX1, GN, GS, m["brick_dark"])
    pad(b, LX0 - 0.4, 7.0, LZ, 16.0, m["paving"])
    pad(b, -17.2, LX0 - 0.4, 14.2, 16.0, m["paving"])
    pad(b, 7.0, 30.0, 14.2, 16.0, m["paving"])
    pad(b, -28.0, 7.0, -15.9, N, m["asphalt"])

    # --- the north range: brick ends, bays of panels and glass on the yard ---
    bz = N + 0.1
    wall(b, "z", W + T / 2, N, CZ, H, m["brick"], [(0.0, 1.8, 0.0, 2.3)], line=m["plaster"], out=-1)
    door(b, "z", W + T / 2, -1, (0.0, 1.8, 0.0, 2.3), m, leaves=2, frame="white")
    glazing(b, "x", bz, -1, W + 0.2, -20.5, ("aqua", "aqua", "mustard", "aqua"), m)
    glazing(b, "x", bz, -1, -20.5, -11.3, ("aqua", "coral", "aqua", "aqua"), m)
    wash = [(-10.4, 1.0, 2.2, 2.9), (-9.2, 1.0, 2.2, 2.9), (-6.8, 1.6, 2.2, 2.9)]
    wall(b, "x", N + T / 2, -11.3, -5.3, H, m["brick"], wash, line=m["dado"], out=-1, glazed=wash)
    for g in wash:
        window(b, "x", N + T / 2, -1, g, m, cols=1, rows=1, sill=None, head=None, solid=False)
    glazing(b, "x", bz, -1, -5.3, 3.7, ("mustard", "aqua", "aqua", "aqua"), m)
    wall(b, "x", N + T / 2, 3.7, E, H, m["brick"], [(4.8, 1.4, 0.0, 2.3), (6.6, 0.9, 1.0, 2.6)], line=m["plaster"], out=-1)
    door(b, "x", N + T / 2, -1, (4.8, 1.4, 0.0, 2.3), m, frame="white")
    window(b, "x", N + T / 2, -1, (6.6, 0.9, 1.0, 2.6), m, cols=1, rows=2, sill="white", head=None)
    flat_roof(b, W - 0.7, E, N - 0.9, -CZ - 0.1, m)
    # --- the south classrooms ---
    wall(b, "z", -17.2 + T / 2, CZ, S, H, m["brick"], [(3.4, 1.2, 1.0, 2.7)], line=m["plaster"], out=-1)
    window(b, "z", -17.2 + T / 2, -1, (3.4, 1.2, 1.0, 2.7), m, cols=1, rows=2, sill="white", head=None)
    glazing(b, "x", S - 0.1, 1, -17.0, -9.7, ("mustard", "aqua", "aqua"), m)
    wall(b, "x", S - T / 2, -9.7, -8.7, H, m["brick"], line=m["plaster"], out=1)
    glazing(b, "x", S - 0.1, 1, -8.7, LX0, ("aqua", "aqua", "coral"), m)
    flat_roof(b, -17.9, LX0 - 0.1, CZ + 0.1, S + 1.0, m)
    b.box((-9.2, 2.2, S + 0.35), (0.3, 4.4, 1.3), m["brick"], solid=True)        # a fin wall between them, up through the roof
    # the corridor: its roof stands up on two strips of glass
    wall(b, "x", CZ, W, -17.2, H + 0.1, m["brick"], [(KX, 1.8, 0.0, 2.3)], t=0.24, line=m["dado"], out=1)
    for z, x1 in ((-CZ, E), (CZ, LX0)):
        b.box(((W + x1) / 2, 3.84, z), (x1 - W, 0.62, 0.05), m["glass"])
        b.box(((W + x1) / 2, 3.42, z), (x1 - W, 0.3, 0.2), m["white"], solid=True)
        n = round((x1 - W) / 2.4)
        for i in range(n + 1):
            b.box((W + (x1 - W) * i / n, 3.84, z), (0.1, 0.62, 0.12), m["frame"])
        b.hit(((W + x1) / 2, 3.84, z), (x1 - W, 0.62, 0.1))
    b.box((W + 0.1, 3.72, 0.0), (0.2, 0.9, 2 * CZ), m["aqua"], solid=True)
    flat_roof(b, W - 0.9, E, -CZ - 0.5, CZ + 0.5, m, y=4.15, thick=0.26)

    # --- the folded roof over the lobby and out to the street ---
    lo, hi, half = 3.9, 5.0, 1.25
    fold = [(-3.0 + half * i, hi if i % 2 else lo) for i in range(13)]
    z0, z1 = CZ + 0.5, 13.6
    for (xa, ya), (xb, yb) in zip(fold, fold[1:]):
        front = z1 + (0.7 if ya > yb or xa < 2 else 0.0)                         # the west half runs a little further
        sheet(b, [(xa, ya, z0), (xa, ya, front if xa < 2.1 else z1), (xb, yb, front if xa < 2.1 else z1), (xb, yb, z0)], 0.13, m["white"], under=m["mustard"])
    under = [(x, y - 0.14) for x, y in fold]
    wall(b, "x", CZ + 0.45, LX0, LX1, under, m["plaster"], bottom=2.7, t=0.14)
    wall(b, "x", LZ, LX0, LX1, under, m["glass"], bottom=2.55, t=0.05)
    b.box(((LX0 + LX1) / 2, 2.55, LZ), (LX1 - LX0, 0.14, 0.2), m["white"])
    front = (0.4, 2.0, 0.0, 2.5)
    for xa, xb in ((LX0 + 0.1, front[0] - 1.0), (front[0] + 1.0, 6.3)):
        b.box(((xa + xb) / 2, 1.27, LZ), (xb - xa, 2.46, 0.05), m["glass"])
        b.hit(((xa + xb) / 2, 1.27, LZ), (xb - xa, 2.54, 0.12))
    for x in (LX0 + 0.05, -0.75, 1.55, 2.0 + 1.2, 4.7, 6.2):
        b.box((x, 1.27, LZ), (0.12, 2.54, 0.2), m["white"])
    b.box((3.9, 0.95, LZ), (4.7, 0.06, 0.12), m["frame"])
    door(b, "x", LZ, 1, front, m, leaves=2, frame="white", t=0.2)
    wall(b, "x", LZ - 0.05, 6.3, LX1, 2.6, m["brick"], [(9.6, 3.2, 1.0, 2.4)], t=T, line=m["plaster"], out=1)
    window(b, "x", LZ - 0.05, 1, (9.6, 3.2, 1.0, 2.4), m, cols=4, rows=1, sill="white", head=None)
    wall(b, "z", LX0 + 0.05, S - 0.2, LZ, 4.0, m["brick"], t=0.2)
    b.box((LX0 - 0.05, 3.85, 5.6), (0.14, 0.9, 8.6), m["aqua"], solid=True)
    wall(b, "z", LX1 - 0.05, GS - 0.1, LZ, 3.95, m["brick"], t=0.24, line=m["plaster"], out=1)
    for x in (-1.75, 5.75):                                                      # V legs, one pair wider than the other
        s = 0.9 if x < 0 else 1.25
        for k in (-1, 1):
            b.beam((x, 0.0, 12.8), (x + k * s, 3.95 if s > 1 else 4.35, 12.8), 0.12, 0.12, m["white"])
        b.box((x, 0.1, 12.8), (0.6, 0.2, 0.5), m["brick_dark"])
        b.hit((x, 1.0, 12.8), (0.6, 2.0, 0.3))
    b.box((10.0, 2.95, LZ + 0.16), (3.0, 0.5, 0.06), m["sign_panel"])

    # --- the round kindergarten ---
    side = KR * math.tan(math.pi / 12)
    rv = KR / math.cos(math.pi / 12)

    def corner(i, r):                      # corner between side i-1 and side i; side 0 faces the street
        a = math.radians(30 * i - 15)
        return KX + r * math.sin(a), KZ + r * math.cos(a)
    kind = {0: "coral", 1: "door", 2: "aqua", 3: "brick", 4: "brick", 5: "brick", 6: "in", 7: "brick", 8: "slot", 9: "mustard", 10: "aqua", 11: "aqua"}
    for i in range(12):
        p, q, r = corner(i, rv), corner(i + 1, rv), kind[i]
        if r in ("brick", "in", "slot"):
            if r == "in":
                edge(b, p, q, 0.0, 2.4, m["brick"], k0=0.0, k1=0.23)
                edge(b, p, q, 0.0, 2.4, m["brick"], k0=0.77, k1=1.0)
                edge(b, p, q, 2.4, 3.3, m["brick"])
            else:
                edge(b, p, q, 0.0, 3.3, m["brick"])
            if r == "slot":                # small round-headed peepholes at a child's height, drawn on both faces
                for k, y in ((0.28, 0.9), (0.52, 1.35), (0.74, 0.75)):
                    edge(b, p, q, y, y + 0.42, m["block"], thick=0.31, solid=False, k0=k - 0.065, k1=k + 0.065)
        elif r == "door":
            edge(b, p, q, 0.0, 2.9, m["glass"], thick=0.06, k0=0.0, k1=0.3)
            edge(b, p, q, 0.0, 2.9, m["glass"], thick=0.06, k0=0.68, k1=1.0)
            edge(b, p, q, 2.35, 3.3, m["white"], thick=0.16)
            for k in (0.29, 0.69):
                edge(b, p, q, 0.0, 2.4, m["frame"], thick=0.16, solid=False, k0=k - 0.015, k1=k + 0.015)
        else:
            edge(b, p, q, 0.0, 0.55, m[r], thick=0.14)
            edge(b, p, q, 0.55, 2.9, m["glass"], thick=0.06)
            edge(b, p, q, 2.9, 3.3, m["white"], thick=0.2)
            edge(b, p, q, 0.52, 0.6, m["frame"], thick=0.2, solid=False)
            edge(b, p, q, 0.55, 2.9, m["frame"], thick=0.1, solid=False, k0=0.485, k1=0.515)
        b.box((p[0], 1.65, p[1]), (0.24, 3.3, 0.24), m["white"])
        ro, ri = (KR + 0.85) / math.cos(math.pi / 12), 1.35
        a0, a1, c1, c0 = corner(i, ro), corner(i + 1, ro), corner(i + 1, ri), corner(i, ri)
        sheet(b, [(a1[0], 3.25, a1[1]), (a0[0], 3.25, a0[1]), (c0[0], 5.3, c0[1]), (c1[0], 5.3, c1[1])], 0.2, m["roof"], under=m["wood"])
    b.seen.lathe(bl((KX, 0, KZ))[:2], [(4.95, 1.4), (5.75, 1.4), (6.2, 0.7), (6.3, 0.0)], 12, [m["white"], m["block"], m["block"]], turn=0.0)
    b.slab([corner(i, rv) for i in range(12)], 0.0, 0.04, m["floor"], solid=True)
    b.slab([corner(i, rv + 0.06) for i in range(12)], -1.4, 0.0, m["brick_dark"])
    # the link to the corridor
    pad(b, KX - 1.0, KX + 1.0, CZ, KZ - KR, m["hall_floor"])
    for x in (KX - 1.1, KX + 1.1):
        b.box((x, 1.6, (CZ + KZ - KR) / 2), (0.2, 3.2, KZ - KR - CZ + 0.2), m["brick"], solid=True)
    b.box((KX, 2.5, (CZ + KZ - KR) / 2), (2.4, 0.16, KZ - KR - CZ + 0.1), m["white"], solid=True)
    # what is in it: a rug, low tables, cubbies along the brick side, a play house
    b.seen.disc(bl((KX - 1.6, 0.05, KZ + 0.6)), 2.0, 0.03, m["rug"], axis="z", sides=14)
    b.seen.disc(bl((KX - 1.6, 0.07, KZ + 0.6)), 1.2, 0.02, m["mustard"], axis="z", sides=14)
    for x, z, r in ((KX + 2.4, KZ + 2.2, "coral"), (KX + 0.6, KZ + 3.9, "mustard"), (KX + 3.6, KZ - 0.4, "aqua")):
        b.seen.disc(bl((x, 0.5, z)), 0.62, 0.05, m["desk"], axis="z", sides=10)
        b.box((x, 0.25, z), (0.12, 0.5, 0.12), m["steel"])
        b.hit((x, 0.26, z), (0.9, 0.52, 0.9))
        for a in (0.4, 2.3, 4.6):
            b.box((x + 0.85 * math.cos(a), 0.15, z + 0.85 * math.sin(a)), (0.28, 0.3, 0.28), m[r])
    for i, r in enumerate(("aqua", "coral", "mustard", "rug")):
        b.box((KX + 1.9 + 0.62 * i, 0.55, KZ - 4.55 + 0.36 * i), (0.6, 1.1, 0.4), m["wood"], solid=True)
        b.box((KX + 1.86 + 0.62 * i, 0.72, KZ - 4.33 + 0.36 * i), (0.4, 0.3, 0.04), m[r])
    px, pz = KX - 3.9, KZ - 2.2                                                  # the play house
    b.box((px, 0.6, pz - 0.55), (1.3, 1.2, 0.05), m["coral"], solid=True)
    b.box((px - 0.62, 0.6, pz), (0.05, 1.2, 1.1), m["coral"], solid=True)
    b.box((px + 0.45, 0.6, pz + 0.55), (0.4, 1.2, 0.05), m["coral"], solid=True)
    b.gable((px, 1.2, pz), (1.6, 1.4), 0.55, m["aqua"], ridge="x", solid=False)

    # --- the hall under the barrel roof ---
    n = 10
    gm, gr = (GX0 + GX1) / 2, (GX1 - GX0) / 2

    def vault(x):
        k = max(-1.0, min(1.0, (x - gm) / (gr + 0.35)))
        return SPRING + (CROWN - SPRING) * math.sqrt(max(0.0, 1 - k * k)) * 1.0
    xs = [gm - (gr + 0.35) * math.cos(math.pi * i / n) for i in range(n + 1)]
    ring = [(x, SPRING + (CROWN - SPRING) * math.sin(math.pi * i / n)) for i, x in enumerate(xs)]
    for (xa, ya), (xb, yb) in zip(ring, ring[1:]):
        sheet(b, [(xa, ya, GN - 0.5), (xa, ya, GS + 0.9), (xb, yb, GS + 0.9), (xb, yb, GN - 0.5)], 0.22, m["roof"], under=m["wood"])
        b.beam((xa, ya - 0.1, GS + 0.92), (xb, yb - 0.1, GS + 0.92), 0.06, 0.3, m["white"])
    ends = [(GX0, SPRING - 0.1)] + [(x, y - 0.18) for x, y in ring[1:-1]] + [(GX1, SPRING - 0.1)]
    wall(b, "x", GS - T / 2, GX0, GX1, ends, m["brick"], [(28.6, 1.9, 0.0, 2.4)], line=m["plaster"], out=1)
    door(b, "x", GS - T / 2, 1, (28.6, 1.9, 0.0, 2.4), m, leaves=2, frame="white")
    hb = [(15.0, 1.2, 0.0, 2.3), (25.4, 2.2, 0.0, 2.6)]
    hi_ = [(18.0, 2.4, 4.6, 6.0), (21.4, 3.0, 4.6, 6.4), (25.2, 2.4, 4.6, 6.0)]
    wall(b, "x", GN + T / 2, GX0, GX1, ends, m["brick"], hb + hi_, line=m["plaster"], out=-1)
    door(b, "x", GN + T / 2, -1, hb[0], m, frame="white", light=False)
    door(b, "x", GN + T / 2, -1, hb[1], m, leaves=2, frame="white")
    for g in hi_:
        window(b, "x", GN + T / 2, -1, g, m, cols=3, rows=2, sill=None, head=None)
    strip = [(z, w, 2.5, 4.0) for z, w in ((-10.6, 2.6), (-6.0, 3.8), (-0.6, 4.4), (3.6, 1.6))]
    wall(b, "z", GX1 - T / 2, GN, GS, SPRING + 0.1, m["brick"], strip, line=m["plaster"], out=1, glazed=strip)
    for z, w, s, h in strip:
        b.box((GX1 - 0.12, (s + h) / 2, z), (0.16, h - s, w), m["block"])
        for i in range(1, round(w / 0.8)):
            b.box((GX1 - 0.11, (s + h) / 2, z - w / 2 + i * 0.8), (0.19, h - s, 0.04), m["white"])
        b.box((GX1 - 0.11, (s + h) / 2, z), (0.19, 0.04, w), m["white"])
    wall(b, "z", GX0 + T / 2, GN, GS, SPRING + 0.1, m["brick"], [(0.0, 1.8, 0.0, 2.4)], line=m["plaster"], out=-1)
    door(b, "z", GX0 + T / 2, -1, (0.0, 1.8, 0.0, 2.4), m, leaves=2, frame="white")
    for z in (-8.6, -4.2, 0.2, 4.0):                                             # bent-wood arches
        pts = [(x, y - 0.42) for x, y in ring[1:-1]]
        pts = [(GX0 + 0.45, 0.0)] + [(GX0 + 0.45, SPRING - 0.6)] + pts + [(GX1 - 0.45, SPRING - 0.6), (GX1 - 0.45, 0.0)]
        for (xa, ya), (xb, yb) in zip(pts, pts[1:]):
            b.beam((xa, ya, z), (xb, yb, z), 0.18, 0.36, m["wood"])
    # the mosaic: a sun over the works' chimneys, a crane, wheat; laid in chips of enamel
    put = face(b, "x", GS, 1)
    put(19.0, 3.2, 0.03, (9.6, 4.4, 0.04), m["white"])
    for i, (u, y, w, h, r) in enumerate((
            (16.0, 1.6, 3.4, 1.0, "aqua"), (19.4, 1.45, 3.2, 0.7, "rug"), (22.3, 1.7, 2.8, 1.2, "aqua"), (15.3, 2.7, 0.5, 1.2, "coral"), (16.1, 2.95, 0.4, 1.7, "coral"),
            (17.0, 2.55, 0.9, 0.9, "brick_dark"), (22.9, 2.9, 0.12, 1.4, "mustard"), (22.4, 2.8, 0.12, 1.2, "mustard"), (21.9, 2.95, 0.12, 1.5, "mustard"), (23.3, 2.75, 0.12, 1.1, "mustard"),
            (22.9, 3.75, 0.34, 0.5, "mustard"), (22.4, 3.55, 0.34, 0.5, "mustard"), (21.9, 3.85, 0.34, 0.5, "mustard"), (23.3, 3.45, 0.3, 0.45, "mustard"),
            (15.6, 4.2, 0.9, 0.24, "roof"), (16.6, 4.55, 1.2, 0.3, "roof"))):
        put(u, y, 0.06, (w, h, 0.04 + 0.006 * (i % 3)), m[r])
    b.seen.disc(bl((19.4, 4.15, GS + 0.07)), 0.85, 0.05, m["mustard"], axis="y", sides=12)
    b.seen.disc(bl((19.4, 4.15, GS + 0.09)), 0.5, 0.06, m["coral"], axis="y", sides=12)
    for (xa, ya), (xb, yb), w in (((19.9, 2.0), (20.0, 2.9), 0.08), ((20.2, 2.0), (20.1, 2.9), 0.08), ((19.7, 2.95), (20.7, 3.15), 0.5), ((20.7, 3.2), (20.9, 3.9), 0.12), ((20.85, 3.92), (21.3, 3.85), 0.1)):
        b.beam((xa, ya, GS + 0.09), (xb, yb, GS + 0.09), 0.05, w, m["rug"])
    # in the hall: a hoop, tables folded out at the kitchen end, a low stage of blocks
    for x, z, sx, s in ((21.0, 4.4, 12.0, 0.07), (21.0, -5.4, 12.0, 0.07), (15.0, -0.5, 0.07, 9.8), (27.0, -0.5, 0.07, 9.8)):
        b.box((x, 0.045, z), (sx, 0.012, s), m["paint_line"])
    hoop(b, 21.0, GS - T - 0.75, "n", m)
    wall(b, "x", -9.6, GX0 + T, GX1 - T, [(GX0 + T, SPRING - 0.15)] + [(x, y - 0.24) for x, y in ring[1:-1]] + [(GX1 - T, SPRING - 0.15)], m["plaster"],
         [(17.6, 3.6, 1.0, 2.3), (13.2, 1.1, 0.0, 2.2), (25.4, 2.4, 0.0, 2.6)], t=0.16)
    b.box((17.6, 1.0, -9.5), (3.8, 0.06, 0.7), m["steel"], solid=True)
    b.box((17.6, 2.45, -9.48), (3.8, 0.3, 0.2), m["coral"])
    b.box((17.6, 0.45, GN + 0.75), (4.6, 0.9, 0.8), m["steel"], solid=True)       # the kitchen
    b.box((19.2, 1.75, GN + 0.7), (1.9, 0.5, 0.8), m["steel"])
    b.box((21.8, 1.0, GN + 1.9), (0.9, 2.0, 0.9), m["white"], solid=True)
    wall(b, "z", 22.6, GN + T, -9.6, 3.2, m["plaster"], t=0.14)
    b.box(((GX0 + 22.6) / 2, 3.2, (GN - 9.6) / 2), (22.6 - GX0 - 0.4, 0.1, 3.2), m["plaster"], solid=True)
    for x, z in ((17.0, -7.7), (20.4, -7.4), (24.2, -7.8)):
        table(b, x, z, 2.8, 0.75, m, top="desk", leg="steel")
        for s in (-1, 1):
            for i in range(4):
                b.box((x - 1.05 + 0.7 * i, 0.24, z + s * 0.68), (0.32, 0.48, 0.32), m[("coral", "aqua")[(i + int(x)) % 2]])
    for x, z, h in ((29.6, -4.6, 0.4), (29.6, -2.6, 0.4), (29.6, -0.6, 0.8)):
        b.box((x, h / 2 + 0.04, z), (1.8, h, 1.9), m["wood"], solid=True)
    for x in (16.5, 21.5, 26.5):
        for z in (-6.4, -2.0, 2.2):
            b.box((x, 5.0, z), (0.5, 0.2, 0.5), m["lamp"])

    # --- the boiler room and the slab chimney ---
    wall(b, "x", -12.0 + 0.12, 7.0, E, 3.6, m["brick_dark"], [(8.2, 1.2, 0.0, 2.2)], t=0.24)
    wall(b, "z", 7.0 + 0.12, -12.0, N, 3.6, m["brick_dark"], t=0.24)
    door(b, "x", -11.88, -1, (8.2, 1.2, 0.0, 2.2), m, shut=True, light=False, leaf="iron", t=0.24)
    b.box((9.5, 3.7, -10.7), (5.2, 0.22, 2.9), m["white"], solid=True)
    b.box((10.6, 6.2, -10.8), (0.75, 12.4, 2.2), m["brick"], solid=True)
    b.box((10.6, 12.45, -10.8), (0.95, 0.16, 2.4), m["white"])
    b.box((10.6, 12.8, -11.2), (0.4, 0.6, 0.5), m["iron"])
    b.seen.disc(bl((10.2, 10.2, -10.8)), 0.75, 0.06, m["white"], axis="x", sides=12)   # a clock for the yard, on the west face
    b.beam((10.15, 10.2, -10.8), (10.15, 10.75, -10.7), 0.03, 0.07, m["iron"])
    b.beam((10.15, 10.2, -10.8), (10.15, 10.05, -10.4), 0.03, 0.09, m["iron"])

    # --- inside: walls, rooms ---
    room_wall(b, "x", -CZ, W + T, E, m, [(-22.0, 1.1), (-13.0, 1.1), (-9.0, 1.0), (-7.4, 1.0), (-3.6, 1.1), (4.8, 1.5), (7.0, 1.1)], top=3.3)
    room_wall(b, "x", CZ, -17.2, LX0, m, [(-11.2, 1.1), (-3.4, 1.1)], top=3.3)
    for x in (-20.5, -11.3, -8.2, -5.3, 3.7, 5.9):
        room_wall(b, "z", x, N + 0.2, -CZ, m, dado=x in (-8.2, 3.7, 5.9))
    room_wall(b, "z", -9.7, CZ, S - 0.2, m, dado=False)
    room_wall(b, "z", LX0, CZ, S, m, top=3.4)
    wall(b, "z", 6.3, CZ + 0.4, LZ - 0.2, 3.9, m["plaster"], [(5.2, 2.6, 1.05, 2.3), (8.4, 1.1, 0.0, 2.2)], t=0.14)   # the office and its hatch
    b.box((6.35, 1.05, 5.2), (0.6, 0.06, 2.8), m["wood"], solid=True)
    room_wall(b, "x", CZ, 6.3, E, m, top=3.3)
    classroom(b, (W + T, -20.6, N + 0.2, -1.5), 0.04, "w", m, 3, 4, first=2.8, skip=((1, 3),))
    classroom(b, (-20.4, -11.4, N + 0.2, -1.5), 0.04, "e", m, 4, 3, first=2.8, skip=((0, 2),))
    classroom(b, (-17.0, -9.8, 1.5, S - 0.2), 0.04, "e", m, 3, 3, first=2.7)
    classroom(b, (-9.6, LX0 - 0.1, 1.5, S - 0.2), 0.04, "w", m, 3, 3, first=2.7, skip=((2, 2), (1, 2)))
    for x, z in ((-3.0, -7.2), (-0.2, -7.4), (2.0, -4.6), (-1.4, -4.4)):        # the art and science room: benches
        b.box((x, 0.44, z), (1.9, 0.88, 0.9), m["aqua"], solid=True)
        b.box((x, 0.91, z), (2.0, 0.06, 1.0), m["iron"])
        for k in (-0.5, 0.45):
            seat = (x + k, 0.3, z + 0.8)
            b.box(seat, (0.34, 0.6, 0.34), m["wood"])
    b.box((3.5, 1.7, -5.6), (0.05, 1.2, 3.4), m["slate_board"])
    washroom(b, -11.1, -8.4, N + T, 0.04, 2, m)
    washroom(b, -8.0, -5.5, N + T, 0.04, 2, m)
    for x in (-8.5, -5.6):
        b.box((x, 0.8, -4.6), (0.42, 0.2, 1.8), m["tile"], solid=True)
    b.box((9.0, 0.4, -6.0), (2.2, 0.8, 0.9), m["coral"], solid=True)            # the staff room's couch
    b.box((9.0, 0.75, -6.4), (2.2, 0.7, 0.25), m["coral"])
    b.box((11.4, 0.45, -4.0), (0.6, 0.9, 2.6), m["wood"], solid=True)
    b.box((11.4, 1.05, -4.7), (0.4, 0.32, 0.4), m["iron"])                      # the coffee pot
    table(b, 8.6, -3.6, 1.2, 0.8, m, top="desk")
    b.box((9.4, 0.38, 6.4), (1.6, 0.76, 0.8), m["wood"], solid=True)            # the office
    seat_at(b, 9.4, 0.04, 5.6, "s", m)
    for z, r in ((2.4, "aqua"), (3.2, "steel"), (4.0, "steel")):
        b.box((11.4, 0.7, z), (0.6, 1.4, 0.7), m[r], solid=True)
    # the lobby: a round bench round a planter, a case, a map of the district's bus routes
    b.seen.disc(bl((3.6, 0.24, 6.0)), 1.15, 0.4, m["wood"], axis="z", sides=12)
    b.seen.disc(bl((3.6, 0.4, 6.0)), 0.65, 0.5, m["white"], axis="z", sides=12)
    b.seen.lathe(bl((3.6, 0, 6.0))[:2], [(0.6, 0.12), (1.2, 0.8), (1.9, 0.7), (2.6, 0.0)], 7, m["grass"], turn=17)
    b.hit((3.6, 0.3, 6.0), (1.7, 0.6, 1.7))
    b.box((LX0 + 0.3, 1.0, 4.6), (0.42, 2.0, 3.0), m["wood"], solid=True)
    b.box((LX0 + 0.53, 1.3, 4.6), (0.04, 1.1, 2.7), m["glass"])
    for i, z in enumerate((3.7, 4.3, 5.4)):
        b.box((LX0 + 0.56, 1.05, z), (0.1, 0.4 + 0.1 * i, 0.12), m["gilt"])
    # lockers along the corridor, in runs, not all of one colour
    for x0, k, z, r in ((-28.6, 9, -1, "aqua"), (-19.6, 11, -1, "aqua"), (-2.4, 8, -1, "mustard"), (-16.6, 9, 1, "coral"), (-9.8, 11, 1, "coral")):
        w = 0.42
        zc = z * (CZ - 0.28)
        b.box((x0 + w * k / 2, 0.92, zc), (w * k, 1.76, 0.38), m[r], solid=True)
        for i in range(1, k):
            b.box((x0 + w * i, 0.92, zc - z * 0.195), (0.03, 1.7, 0.02), m["iron"])
    for x in (-26.0, -18.5, -11.0, -3.5, 4.0, 9.5):
        b.box((x, 4.08, 0.0), (2.4, 0.08, 0.3), m["lamp"])
    for x, z in ((-25.0, -5.4), (-16.0, -5.4), (-13.4, 5.2), (-6.0, 5.2), (-0.8, -5.4), (8.8, -5.0)):
        b.box((x, H - 0.06, z), (2.6, 0.1, 0.4), m["lamp"])
    for x in (-0.5, 4.5):
        b.box((x, 3.55, 6.0), (0.4, 0.4, 0.4), m["lamp"])

    # --- outside: the street front, the yard ---
    b.box((14.0, 0.55, 12.4), (6.4, 1.1, 0.35), m["brick"], solid=True)          # a low wall with the school's name
    b.box((14.6, 0.68, 12.6), (4.6, 0.55, 0.06), m["sign_panel"])
    b.box((17.9, 0.9, 12.4), (0.35, 1.8, 1.6), m["brick"], solid=True)
    flagpole(b, 20.4, 12.2, 8.5, m)
    for i, x in enumerate((8.6, 9.5, 10.4)):                                     # bike loops
        for k in (-0.35, 0.35):
            b.box((x, 0.4, 12.6 + k), (0.05, 0.8, 0.05), m["steel"])
        b.box((x, 0.8, 12.6), (0.05, 0.05, 0.75), m["steel"])
    # the climbing dome: ten posts, two rings
    dx, dz, prev = -23.6, -12.9, None
    for i in range(10):
        a, a2 = math.tau * i / 10, math.tau * (i + 1) / 10
        p0 = (dx + 2.1 * math.cos(a), 0.0, dz + 2.1 * math.sin(a))
        p1 = (dx + 1.6 * math.cos(a), 1.15, dz + 1.6 * math.sin(a))
        q1 = (dx + 1.6 * math.cos(a2), 1.15, dz + 1.6 * math.sin(a2))
        b.beam(p0, p1, 0.05, 0.05, m["coral"])
        b.beam(p1, q1, 0.05, 0.05, m["mustard"])
        b.beam(p1, (dx, 2.0, dz), 0.05, 0.05, m["coral"])
    b.solid.lathe(bl((dx, 0, dz))[:2], [(0.0, 2.1), (1.15, 1.6), (2.0, 0.1)], 10, m["brick"])
    # swings: three seats, one of them wound round the bar
    sx, sz = -14.6, -13.4
    for x in (sx - 2.6, sx + 2.6):
        for k in (-1, 1):
            b.beam((x, 0.0, sz + k * 0.9), (x, 2.5, sz), 0.08, 0.08, m["steel"], solid=True)
    b.beam((sx - 2.7, 2.5, sz), (sx + 2.7, 2.5, sz), 0.09, 0.09, m["steel"])
    for i, (x, y) in enumerate(((sx - 1.6, 0.5), (sx, 0.5), (sx + 1.6, 1.5))):
        for k in (-0.2, 0.2):
            b.box((x + k, (y + 2.5) / 2, sz), (0.025, 2.5 - y, 0.025), m["iron"])
        b.box((x, y, sz), (0.5, 0.05, 0.2), m["iron"])
    # four-square, painted; a tether ball
    for k in (-1.6, 0.0, 1.6):
        b.box((-5.0 + k, 0.047, -12.9), (0.07, 0.014, 3.27), m["paint_line"])
        b.box((-5.0, 0.047, -12.9 + k), (3.27, 0.014, 0.07), m["paint_line"])
    b.box((1.6, 1.4, -13.2), (0.09, 2.8, 0.09), m["steel"], solid=True)
    b.beam((1.6, 2.75, -13.2), (2.1, 1.3, -13.0), 0.025, 0.025, m["white"])
    b.seen.lathe(bl((2.1, 0, -13.0))[:2], [(1.05, 0.0), (1.12, 0.13), (1.2, 0.14), (1.32, 0.0)], 7, m["mustard"])
    for x in (13.0, 14.3):
        b.box((x + 3.6, 0.6, GN - 0.8), (1.1, 1.2, 0.9), m["bin"], solid=True)
        b.box((x + 3.6, 1.23, GN - 0.8), (1.16, 0.08, 0.96), m["iron"])

    notes = ("Oxgate north side: North School, 1957, on a lot of about 63 x 32 m. One storey of blond brick, glass and enamel "
             "panels: classrooms either side of a corridor with a raised strip of glass, a folded white roof over the glass "
             "lobby and the step-free 2.0 m front doors, a round twelve-sided kindergarten on the west, a hall under a "
             "barrel roof on the east with a mosaic on its front, a slab chimney (12.4 m) off the middle. All walkable: "
             "lobby, office, staff room, five classrooms, kindergarten, washrooms, hall, kitchen; doors to the yard with its climbing dome, swings and "
             "painted four-square. Blank sign boards (sign_panel).")
    finish(b, notes, (("front", 328, 22), ("back", 156, 24)), (0.0, 3.0, 0.0), zoom=1.08)


if __name__ == "__main__":
    build()
