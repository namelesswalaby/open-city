"""What the painted buildings round Oxgate University's quad share, so they stand as one family with Old Main:
its brick, limestone, slate and green window frames, walls painted as repeating bays, the steps, the cornice
and the things in the rooms. On top of art/lib/oc_public.py and art/lib/oc_trade.py.
"""
import numpy as np

import oc_painter as op
import oc_public as cv
import oc_shape as sh
import oc_trade as ot

BRICK, MORTAR, LIME, LDARK, SLATE, BRONZE = "#8c4434", "#bca890", "#d6cdb6", "#9a9280", "#464a54", "#4e4028"
OAK, PLASTER, COPPER, BRASS, FRAME = "#7a5030", "#ddd6c2", "#5a8a78", "#c8a23f", "#3a4a3c"
JOINT = "#8f8672"
SPINES = ("#7c2f2a", "#2f4a66", "#3a5c42", "#a8823c", "#5a3a5c", "#c8bfa6", "#8a5a30")


# ---- pictures
def wall_strip(s, name, metres, high, px=28):
    """A wrapped wall: `metres` of bays side by side, the whole height in one picture."""
    return ot.strip(s, name, metres, high, px)


def quoin_column(r, u, y0, y1, half=(0.5, 0.34)):
    y, k = y0, 0
    while y < y1 - 0.3:
        w = half[k % 2]
        r.fill(LIME, r.box(u - w, y + 0.03, u + w, y + 0.45))
        r.shade(r.box(u - w, y, u + w, y + 0.05), "#3a3020", 0.4)
        y, k = y + 0.45, k + 1


def small(s, name, colour, grain=0.08):
    return ot.flat(s, name, colour, grain, 64, 32)


def stair(s):
    """The tread and riser every flight here is cut from."""
    t = ot.strip(s, "tread", 6.0, 0.6, 30)
    t.fill("#c8c0aa")
    t.mottle(0.5, 0.3, 0.13)
    for x in (0.0, 2.0, 4.0):
        t.shade(t.box(x, 0, x + 0.03, 0.6), "#4a4438", 0.6)
    t.shade(t.oval(2.9, 0.3, 0.8, 0.22, 0.9), "#5a5040", 0.3)
    r = ot.strip(s, "riser", 6.0, 0.18, 44)
    r.fill("#b2aa96")
    r.mottle(0.4, 0.2, 0.12)
    r.light(r.box(0, 0.13, 6, 0.18), alpha=0.5)
    r.shade(r.box(0, 0, 6, 0.05), "#2a2620", 0.5)
    return t, r


def coping(s, colour=LIME):
    r = ot.strip(s, "stone course", 6.0, 0.45, 40)
    r.fill(colour)
    r.mottle(0.5, 0.3, 0.1)
    for k in range(5):
        r.shade(r.box(1.2 * k, 0, 1.2 * k + 0.03, 0.45), "#4a4030", 0.5)
    r.shade(r.box(0, 0, 6, 0.09), "#3a3020", 0.5)
    r.light(r.box(0, 0.37, 6, 0.45), alpha=0.35)
    return r


def flat_roof(s, colour="#5c5e60"):
    """Tar and gravel, patched."""
    r = ot.strip(s, "gravel roof", 12.0, 12.0, 14)
    r.fill(colour)
    r.mottle(3.0, 3.0, 0.12, warm=False)
    r.mottle(0.12, 0.12, 0.12, warm=False)
    for k in range(4):
        r.shade(r.box(0, 3.0 * k, 12, 3.0 * k + 0.08), "#202024", 0.35)
    r.fill("#3c3c40", r.box(7.2, 4.4, 9.4, 5.9), 0.8)
    r.shade(r.oval(3.0, 8.5, 1.7, 1.1, 0.7), "#28303a", 0.35)
    return r


def slate_roof(s, name="roof slate", w=30.0, h=9.0, px=20):
    r = ot.block(s, name, w, h, px)
    op.shingles(r, SLATE, row=0.36, tab=0.46)
    r.mottle(4.0, 2.5, 0.1, warm=False)
    for _ in range(12):
        x, y = float(r.rng.uniform(0, w - 1)), float(r.rng.uniform(0, h - 0.6))
        r.fill("#6a6670", r.box(x, y, x + 0.46, y + 0.36), 0.7)
    r.shade((1 - op.ramp(r.Y, 0, 2.5)) * op.ramp(r.noise(1.4, 0.8), 0.5, 0.8), "#4a5a30", 0.5)
    return r


def column_skin(s, high, wide=0.86):
    """A fluted limestone column."""
    r = ot.block(s, "column", wide, high, 32)
    r.fill(LIME)
    r.mottle(0.4, 1.6, 0.12)
    for k in range(1, 5):
        u = wide * k / 5
        r.shade(r.box(u - 0.035, 0.7, u + 0.035, high - 0.6), "#7a7058", 0.45)
        r.light(r.box(u + 0.035, 0.7, u + 0.08, high - 0.6), alpha=0.3)
    for y0, y1 in ((0, 0.45), (high - 0.45, high)):
        r.fill("#e2dac6", r.box(0, y0, wide, y1))
        r.shade(r.box(0, y0, wide, y0 + 0.07), "#3a3020", 0.55)
    r.shade(1 - op.ramp(r.Y, 0.2, 2.0), "#6a5a40", 0.3)
    return r


def bookshelf(r, x0, y0, x1, y1, seed=0):
    """A run of oak shelves full of books, some leaning, some out."""
    dice = np.random.default_rng(seed + 5)
    r.fill("#4e311d", r.box(x0, y0, x1, y1))
    n = max(1, int(round((y1 - y0) / 0.55)))
    step = (y1 - y0) / n
    for k in range(n):
        y = y0 + k * step + 0.08
        x = x0 + 0.1
        while x < x1 - 0.2:
            w = float(dice.uniform(0.07, 0.17))
            h = float(dice.uniform(0.62, 0.92)) * (step - 0.12)
            if dice.random() < 0.06:
                x += w * 2
                continue
            r.fill(SPINES[int(dice.integers(len(SPINES)))], r.box(x, y, min(x + w, x1 - 0.1), y + h))
            r.shade(r.box(x + w - 0.025, y, x + w, y + h), "#20140c", 0.5)
            r.light(r.box(x + 0.01, y + h * 0.7, x + w - 0.03, y + h * 0.7 + 0.035), alpha=0.5)
            x += w
        r.fill(OAK, r.box(x0, y - 0.08, x1, y))
    r.fill(OAK, r.box(x0, y0, x0 + 0.08, y1) + r.box(x1 - 0.08, y0, x1, y1) + r.box(x0, y1 - 0.08, x1, y1))


def oak(s, name="oak", colour=OAK):
    r = ot.strip(s, name, 4.0, 0.5, 40)
    r.fill(colour)
    r.mottle(1.2, 0.05, 0.2)
    r.light(r.box(0, 0.42, 4, 0.5), alpha=0.25)
    r.shade(r.box(0, 0, 4, 0.06), "#2a1808", 0.5)
    return r


# ---- shapes
def flight(t, p_tread, p_riser, way, mid, wide, edge, ledges):
    """Steps cut into a plinth. way: the side they face; edge: where the lowest riser stands (on that axis);
    ledges [(how far back from the edge the riser is, its top), ...] lowest first; the last reaches `back`."""
    sign = 1 if way in ("south", "east") else -1
    y = 0.0
    for i, (back, top) in enumerate(ledges[:-1]):
        a = edge - sign * back
        b = edge - sign * ledges[i + 1][0]
        t.face(way, mid - wide / 2, mid + wide / 2, y, top, a, p_riser, ground=False)
        lo, hi = sorted((a, b))
        if way in ("south", "north"):
            t.flat_up(mid - wide / 2, mid + wide / 2, lo, hi, top, p_tread)
        else:                                                                # the tread's grain runs along the step
            sh.shape(t, p_tread, [(lo, top, mid - wide / 2), (lo, top, mid + wide / 2), (hi, top, mid + wide / 2), (hi, top, mid - wide / 2)],
                     [(0, 0), (wide, 0), (wide, hi - lo), (0, hi - lo)], 1.0)
        y = top


def ring(t, r, x0, x1, z0, z1, y0, y1, out, under=None, top=True):
    """A projecting course round a block: its faces, the soffit and the top."""
    a, b, c, d = x0 - out, x1 + out, z0 - out, z1 + out
    for way, at, lo, hi in (("south", d, a, b), ("north", c, a, b), ("east", b, c, d), ("west", a, c, d)):
        t.face(way, lo, hi, y0, y1, at, r, ground=False)
    for u0, u1, v0, v1 in ((a, b, c, z0), (a, b, z1, d), (a, x0, z0, z1), (x1, b, z0, z1)):
        if under:
            t.flat_up(u0, u1, v0, v1, y0, under, down=True, whole=True)
        if top:
            t.flat_up(u0, u1, v0, v1, y1, under or r, whole=True)


def chair(t, r, seat, x, z, y, face=1):
    """A chair at (x, z), its back toward +z (face 1) or -z: the back both ways and the seat, 6 triangles."""
    zb = z + face * 0.2
    t.face("south", x - 0.23, x + 0.23, y, y + 0.86, zb, r, whole=True, ground=False)
    t.face("north", x - 0.23, x + 0.23, y, y + 0.86, zb, r, whole=True, ground=False)
    t.flat_up(x - 0.23, x + 0.23, min(z - face * 0.2, zb), max(z - face * 0.2, zb), y + 0.46, seat, whole=True)


def chair_skin(s):
    """A wooden chair's back, legs and slats, the gaps painted as shadow."""
    r = ot.block(s, "chair back", 0.46, 0.86, 48)
    r.fill("#2a1c12")
    r.fill(OAK, r.box(0, 0, 0.07, 0.86) + r.box(0.39, 0, 0.46, 0.86) + r.box(0, 0.74, 0.46, 0.86) + r.box(0, 0.4, 0.46, 0.5))
    for u in (0.14, 0.23, 0.32):
        r.fill("#6a4228", r.box(u - 0.025, 0.5, u + 0.025, 0.74))
    r.fill("#5a3820", r.box(0.07, 0.18, 0.39, 0.22))
    return r


def room_floor(x_from, x_to, z_from, z_to, cuts):
    """A floor as strips of rectangles, less the bites [(x0, x1, z0, z1), ...] taken from its edges."""
    zs = sorted({z_from, z_to} | {v for c in cuts for v in c[2:] if z_from < v < z_to})
    for a, b in zip(zs, zs[1:]):
        xs = [(x_from, x_to)]
        for c0, c1, c2, c3 in cuts:
            if c2 < (a + b) / 2 < c3:
                xs = [(p, q) for u, v in xs for p, q in ((u, min(v, c0)), (max(u, c1), v)) if q - p > 1e-3]
        for u, v in xs:
            yield u, v, a, b


AHEAD = {"south": 1, "east": 1, "north": -1, "west": -1}
INWARD = {"south": ("east", "west"), "north": ("east", "west"), "east": ("south", "north"), "west": ("south", "north")}


def span(way, depth0, depth1, edge):
    """Where two depths behind a wall at `edge` fall on the wall's axis, low first."""
    return sorted((edge - AHEAD[way] * depth0, edge - AHEAD[way] * depth1))


def porch(t, way, edge, half, cheek, depth, y0, y1, r_wall, r_cheek, r_under, holes=(), mid=0.0):
    """A porch cut back into a side: its wall with the doors, the two cheeks at +-cheek and the soffit at y1."""
    t.wall(way, edge - AHEAD[way] * depth, mid - half, mid + half, y0, y1, r_wall, holes, Y0=y0)
    a, b = span(way, depth, 0.0, edge)
    for face, u in zip(INWARD[way], (mid - cheek, mid + cheek)):
        t.face(face, a, b, y0, y1, u, r_cheek, whole=True)
    if way in ("south", "north"):
        t.flat_up(mid - half, mid + half, a, b, y1, r_under, down=True, whole=True)
    else:
        t.flat_up(a, b, mid - half, mid + half, y1, r_under, down=True, whole=True)


def parapet(t, x0, x1, z0, z1, thick, over, deck, lip, r_roof, r_cope):
    """The roof deck inside its parapet: the deck, the parapet's inner faces and the coping."""
    a, b, c, d = x0 + thick, x1 - thick, z0 + thick, z1 - thick
    t.flat_up(a, b, c, d, deck, r_roof)
    for u0, u1, v0, v1 in ((x0 - over, x1 + over, z0 - over, c), (x0 - over, x1 + over, d, z1 + over), (x0 - over, a, c, d), (b, x1 + over, c, d)):
        t.flat_up(u0, u1, v0, v1, lip, r_cope, whole=True)
    for way, at, u, v in (("south", c, a, b), ("north", d, a, b), ("east", a, c, d), ("west", b, c, d)):
        t.face(way, u, v, deck, lip, at, r_cope, ground=False)


def entry(t, p, way, edge, half, depth, fl, top, r_wall, door, high, columns, thick=0.44, mid=0.0, steps=True):
    """A whole porch cut into a side: walls, fluted columns, the two steps in the plinth, the doorway and its open doors.
    p: needs "cheek", "under", "column", "plinth", "tread", "riser", "door"."""
    cheek = half - thick
    porch(t, way, edge, half, cheek, depth, fl, top, r_wall, p["cheek"], p["under"], [(mid, door, fl, fl + high)], mid)
    across = way in ("south", "north")
    for u in columns:
        u += mid
        c = edge - AHEAD[way] * 0.34
        t.box((u, (fl + top) / 2, c) if across else (c, (fl + top) / 2, u), (0.48, top - fl, 0.48), p["column"], sides="SNEW")
    if steps:                                                              # else the plinth's own top is the porch floor
        flight(t, p["tread"], p["riser"], way, mid, 2 * half, edge, [(0, fl / 2), (depth - 0.8, fl), (depth, fl)])
        a, b = span(way, 0.0, depth, edge)
        for face, u in zip(INWARD[way], (mid - cheek, mid + cheek)):
            t.face(face, a, b, 0, fl, u, p["plinth"])
    else:
        a, b = span(way, 0.0, depth, edge)
        if across:
            t.flat_up(mid - cheek, mid + cheek, a, b, fl, p["tread"])
        else:
            t.flat_up(a, b, mid - cheek, mid + cheek, fl, p["tread"], whole=True)
    a, b = span(way, depth, depth + thick, edge)
    cv.reveals(t, p["under"], "x" if across else "z", a, b, mid, door, fl, high)
    inward = edge - AHEAD[way] * (depth + thick + 0.6)
    for d in (-1, 1):
        u = mid + d * (door / 2 - 0.08)
        if across:
            t.box((u, fl + high / 2 - 0.02, inward), (0.08, high - 0.08, 1.18), p["door"], sides="EW")
        else:
            t.box((inward, fl + high / 2 - 0.02, u), (1.18, high - 0.08, 0.08), p["door"], sides="SN")


def stone_plinth(s, fl):
    r = ot.strip(s, "plinth", 6.0, fl, 44)
    r.fill(LDARK)
    r.mottle(0.6, 0.3, 0.14)
    for k in range(5):
        r.shade(r.box(1.2 * k, 0, 1.2 * k + 0.04, fl), "#3a3428", 0.6)
    r.light(r.box(0, fl - 0.06, 6, fl), alpha=0.3)
    r.shade(r.box(0, 0, 6, fl * 0.3), "#3a4024", 0.4)
    return r


def porch_stone(s, name, wide, fl, top, door, high, lamps=True, transom=True, px=40):
    """The limestone wall inside a porch, round its door: a transom, two lanterns, the shade under the soffit."""
    r = ot.block(s, name, wide, top - fl, px)
    cv.ashlar(r, LIME, JOINT, 1.2, 0.45)
    r.shade(op.ramp(r.Y, (top - fl) * 0.55, top - fl), "#3a3428", 0.32)
    mid = wide / 2
    r.fill("#c8bfa6", r.box(mid - door / 2 - 0.3, 0, mid + door / 2 + 0.3, min(top - fl, high + 1.3)))
    r.fill("#24180e", r.box(mid - door / 2, 0, mid + door / 2, high))
    if transom:
        for k in range(3):
            op.pane(r, mid - door / 2 + 0.06 + door / 3 * k, high + 0.14, mid - door / 2 - 0.06 + door / 3 * (k + 1), high + 0.94, seed_x=k, warm=0.7)
    if lamps:
        for u in (mid - door / 2 - 0.9, mid + door / 2 + 0.9):
            r.fill(BRONZE, r.box(u - 0.2, 2.0, u + 0.2, 2.8))
            r.fill("#f4e0a0", r.box(u - 0.13, 2.1, u + 0.13, 2.7))
            op.glows(r, u - 0.13, 2.1, u + 0.13, 2.7)
    cv.weather(r, 3, 0.35)
    return r


def cheek_stone(s, depth, high):
    r = ot.block(s, "porch side", depth, high, 30)
    cv.ashlar(r, LIME, JOINT, 0.9, 0.45)
    r.shade(op.ramp(r.Y, high * 0.5, high), "#3a3428", 0.3)
    cv.weather(r, 1, 0.35)
    return r
