"""Shared by the painted civic buildings (the movie palace, city hall and the rest of the squares): windows, doors,
courses of stone, a column, a flag, a plain sheet of roof and the walls of a room, on top of art/lib/oc_trade.py.
"""
import math

import numpy as np

import oc_painter as op
import oc_shape as sh
import oc_trade as ot


def ashlar(r, colour, joint="#8b8376", w=1.1, h=0.45, tints=(), wear=0.07):
    r.blocks(colour, w, h, 0.03, joint, vary=0.04, tints=tints, chance=0.3 if tints else 0.0, lip=0.08)
    r.mottle(2.8, 2.0, wear)


def bricks(r, colour="#8a4a38", joint="#b8a894", course=0.16, length=0.48):
    """Big painted bricks: they must still read across a street."""
    r.blocks(colour, length, course, 0.022, joint, vary=0.07, tints=("#7a3c30", "#9a5a40"), chance=0.25, lip=0.05)
    r.mottle(3.0, 2.2, 0.09)


def weather(r, runs=6, foot=0.45, seed=0):
    """Big soft wear first: dirt up from the pavement and a few streaks down from the top."""
    r.shade((1 - op.ramp(r.Y, 0.0, 2.4)) * (0.35 + 0.65 * r.noise(0.9, 0.7)), "#5a5038", foot)
    for _ in range(runs):
        r.drip(float(r.rng.uniform(0.05, 0.95) * r.mw), r.mh, float(r.rng.uniform(1.2, 4.0)), float(r.rng.uniform(0.18, 0.45)), "#5a5448", 0.28)


def band(r, y0, y1, colour, shadow=0.45, a=0.0, b=None):
    """A stone course across a wall, with its shadow under it."""
    b = r.mw if b is None else b
    r.fill(colour, r.box(a, y0, b, y1))
    r.shade(r.box(a, y0 - min(0.3, (y1 - y0)), b, y0), "#3a3024", shadow)
    r.light(r.box(a, y1 - 0.05, b, y1), alpha=0.35)


def sash(r, x0, y0, x1, y1, frame="#d8d0bc", stone="#d2cbb9", head="flat", bars=1, blind=0.0, lamp=0.0, lit=True, seed=0.0):
    """A tall window in a stone surround: lintel (or round or pointed head), sill and its shadow."""
    mid, half = (x0 + x1) / 2, (x1 - x0) / 2
    if head == "round":
        r.fill(stone, (r.box(x0 - 0.16, y0, x1 + 0.16, y1 - half) + r.oval(mid, y1 - half, half + 0.16, half + 0.16) * r.box(x0 - 0.2, y1 - half, x1 + 0.2, y1 + 0.3)).clip(0, 1))
    else:
        r.fill(stone, r.box(x0 - 0.14, y0, x1 + 0.14, y1 + 0.3))
        r.shade(r.box(x0 - 0.14, y1 + 0.05, x1 + 0.14, y1 + 0.1), "#4a4030", 0.4)
    r.fill(frame, r.box(x0, y0, x1, y1 - (half if head == "round" else 0)))
    if head == "round":
        r.fill(frame, r.oval(mid, y1 - half, half, half) * r.box(x0, y1 - half, x1, y1))
        r.fill("#2a3038", r.oval(mid, y1 - half, half - 0.09, half - 0.09) * r.box(x0, y1 - half + 0.04, x1, y1))
        r.fill(frame, r.box(mid - 0.03, y1 - half, mid + 0.03, y1))
        y1 = y1 - half
    op.pane(r, x0 + 0.08, y0 + 0.08, x1 - 0.08, y1 - 0.08, blind=blind, seed_x=seed, warm=lamp, lights=lit)
    for k in range(1, bars + 1):
        r.fill(frame, r.box(x0 + k * (x1 - x0) / (bars + 1) - 0.025, y0, x0 + k * (x1 - x0) / (bars + 1) + 0.025, y1))
    r.fill(frame, r.box(x0, (y0 + y1) / 2 - 0.04, x1, (y0 + y1) / 2 + 0.04))
    r.fill(stone, r.box(x0 - 0.2, y0 - 0.14, x1 + 0.2, y0))
    r.shade(r.box(x0 - 0.16, y0 - 0.32, x1 + 0.16, y0 - 0.14), "#3a3024", 0.4)


def door(r, x0, y0, x1, y1, colour="#4a2e1c", glass=True, pair=True, brass="#c8a23f"):
    """A shut door, or a pair, with raised panels and, if glazed, a pane in the upper half."""
    r.fill("#2a1e14", r.box(x0 - 0.08, y0, x1 + 0.08, y1 + 0.08))
    r.fill(colour, r.box(x0, y0, x1, y1))
    mid = (x0 + x1) / 2
    for a, b in (((x0, mid), (mid, x1)) if pair else ((x0, x1),)):
        r.raised(a + 0.12, y0 + 0.18, b - 0.12, y0 + (y1 - y0) * 0.38, 0.05, sunk=True)
        if glass:
            op.pane(r, a + 0.14, y0 + (y1 - y0) * 0.45, b - 0.14, y1 - 0.18, lights=True, seed_x=a)
        else:
            r.raised(a + 0.12, y0 + (y1 - y0) * 0.45, b - 0.12, y1 - 0.15, 0.05, sunk=True)
        x = b - 0.14 if b <= mid + 0.01 and pair else a + 0.14
        r.fill(brass, r.oval(x, y0 + 1.05, 0.05, 0.09))
    if pair:
        r.shade(r.box(mid - 0.02, y0, mid + 0.02, y1), "#100a06", 0.8)


def room(r, wall, dado=None, dado_h=1.1, rail="#4a3422", skirt=0.14):
    """A room's wall: plaster, a panelled dado, the skirting and the shade along the ceiling and floor."""
    r.fill(wall)
    r.mottle(1.8, 1.4, 0.06)
    if dado:
        r.fill(dado, r.box(0, 0, r.mw, dado_h))
        x = 0.1
        while x < r.mw - 0.5:
            r.raised(x, 0.22, min(x + 0.8, r.mw - 0.05), dado_h - 0.16, 0.035, sunk=True)
            x += 0.95
        r.fill(rail, r.box(0, dado_h, r.mw, dado_h + 0.1))
    r.fill(rail, r.box(0, 0, r.mw, skirt))
    ot.under(r, 0.45, 0.8)


def figure_coat(r, x, y, coat="#2a3a52", cap="#2a3a52"):
    """Someone's coat and cap on a hook: whoever works here has just stepped away."""
    r.fill("#3a2a1c", r.box(x - 0.3, y + 1.0, x + 0.3, y + 1.06))
    r.fill(coat, r.poly([(x - 0.22, y + 0.98), (x + 0.06, y + 0.98), (x + 0.18, y + 0.1), (x - 0.3, y + 0.14)]))
    r.shade(r.line(x - 0.08, y + 0.95, x - 0.04, y + 0.15, 0.03), "#101018", 0.6)
    r.fill(cap, r.oval(x + 0.2, y + 1.14, 0.14, 0.09))
    r.fill("#14141a", r.box(x + 0.18, y + 1.07, x + 0.4, y + 1.11))


def prism(t, r_side, poly, y0, y1, u_scale=None, top=None, under=None, skip=()):
    """A flat-topped shape of any outline [(x, z), ...], going round clockwise seen from above with +z towards the
    viewer (west front corner first). r_side: stretched over each side (or a list, one per side)."""
    n = len(poly)
    for i in range(n):
        if i in skip:
            continue
        (x0, z0), (x1, z1) = poly[i], poly[(i + 1) % n]
        r = r_side[i] if isinstance(r_side, (list, tuple)) else r_side
        if r is None:
            continue
        sh.shape(t, r, [(x0, y0, z0), (x1, y0, z1), (x1, y1, z1), (x0, y1, z0)], [(0, 0), (r.mw, 0), (r.mw, r.mh), (0, r.mh)])
    for r, y, rev in ((top, y1, False), (under, y0, True)):
        if r is None:
            continue
        xs, zs = [p[0] for p in poly], [p[1] for p in poly]
        w, d = max(xs) - min(xs) or 1, max(zs) - min(zs) or 1
        pts = [(x, y, z) for x, z in (poly[::-1] if rev else poly)]
        at = [((p[0] - min(xs)) / w * r.mw, (max(zs) - p[2]) / d * r.mh) for p in pts]
        for i in range(1, len(pts) - 1, 2):
            q = [0, i, i + 1] + ([i + 2] if i + 2 < len(pts) else [])
            sh.shape(t, r, [pts[k] for k in q], [at[k] for k in q])


def strut(t, r, a, b, w=0.08):
    """A thin rod or post from a to b: two crossed flat strips, seen from both sides (8 triangles)."""
    ax, ay, az = a
    bx, by, bz = b
    flat = abs(bx - ax) + abs(bz - az) < 1e-6
    for off in ((w / 2, 0, 0), (0, 0, w / 2) if flat else (0, w / 2, 0)):
        pts = [(ax - off[0], ay - off[1], az - off[2]), (ax + off[0], ay + off[1], az + off[2]),
               (bx + off[0], by + off[1], bz + off[2]), (bx - off[0], by - off[1], bz - off[2])]
        at = [(0, 0), (r.mw, 0), (r.mw, r.mh), (0, r.mh)]
        sh.shape(t, r, pts, at, light=0.95)
        sh.shape(t, r, [pts[1], pts[0], pts[3], pts[2]], at, light=0.8)


def flag(r, x, y, w=1.0, pole=2.4):
    """The Stars and Stripes hanging slack from a floor stand: stripes and a blue canton, no one star drawn large."""
    r.fill("#c8a23f", r.box(x - 0.03, y, x + 0.03, y + pole) + r.oval(x, y + pole + 0.06, 0.08, 0.08) + r.oval(x, y + 0.04, 0.22, 0.07))
    top, drop = y + pole - 0.05, pole * 0.62
    cloth = r.poly([(x + 0.03, top), (x + w * 0.75, top - drop * 0.35), (x + w * 0.62, top - drop), (x + 0.03, top - drop * 0.9)])
    r.fill("#e8e4d8", cloth)
    for k in range(7):
        a = x + 0.05 + k * w * 0.11
        r.fill("#a82a30", r.line(a, top, a + w * 0.08, top - drop, w * 0.05) * cloth)
    r.fill("#24386a", r.box(x, top - drop * 0.45, x + w * 0.36, top) * cloth)
    for i in range(3):
        for j in range(4):
            r.fill("#e8e4d8", r.oval(x + 0.08 + i * w * 0.1, top - 0.1 - j * drop * 0.1, 0.018, 0.018) * cloth)
    r.shade(r.line(x + w * 0.3, top, x + w * 0.22, top - drop, 0.08) * cloth, "#20182a", 0.35)


def steps(t, tread, side, x, wide, y_top, z0, going, rise, n, way=1, open_sides=False):
    """n steps going down from y_top at z0, to the south (way 1) or north (way -1)."""
    a, b = x - wide / 2, x + wide / 2
    for k in range(n):
        y = y_top - k * rise
        p0, p1 = sorted((z0 + way * k * going, z0 + way * (k + 1) * going))
        t.flat_up(a, b, p0, p1, y, tread, whole=True)
        t.face("south" if way > 0 else "north", a, b, y - rise, y, p1 if way > 0 else p0, side, whole=True, ground=False)
        if open_sides:
            t.face("west", p0, p1, 0, y, a, side, whole=True)
            t.face("east", p0, p1, 0, y, b, side, whole=True)


def column(t, shaft, stone, x, z, y0, y1, rad=0.56, sides=8):
    """A round column on a square base under a square cap."""
    t.box((x, y0 + 0.3, z), (rad * 2.55, 0.6, rad * 2.55), stone, sides="SEW" if t.far else "SNEWU")
    sh.round_wall(t, shaft, x, z, rad, y0 + 0.6, y1 - 0.44, 4 if t.far else sides, turn=math.pi / 4 if t.far else 0.0)
    t.box((x, y1 - 0.22, z), (rad * 2.65, 0.44, rad * 2.65), stone, sides="SEW" if t.far else "SNEWUD")


def reveals(t, r, along, a0, a1, mid, wide, y0, high, floor=True):
    """The two sides, head and sill of a doorway through a wall from a0 to a1; along "x": the wall runs east-west."""
    x0, x1, y1 = mid - wide / 2, mid + wide / 2, y0 + high
    if along == "x":
        t.face("east", a0, a1, y0, y1, x0, r, whole=True)
        t.face("west", a0, a1, y0, y1, x1, r, whole=True)
        t.flat_up(x0, x1, a0, a1, y1, r, down=True, whole=True)
        if floor:
            t.flat_up(x0, x1, a0, a1, y0, r, whole=True)
    else:
        t.face("south", a0, a1, y0, y1, x0, r, whole=True)
        t.face("north", a0, a1, y0, y1, x1, r, whole=True)
        t.flat_up(a0, a1, x0, x1, y1, r, down=True, whole=True)
        if floor:
            t.flat_up(a0, a1, x0, x1, y0, r, whole=True)


def ribbon(r, x0, y0, x1, y1, stone="#cfc6b0", metal="#b8bdc0", lit=True, seed=0.0, blind=0.0):
    """A mid-century strip window: three lights in an aluminium frame between a stone lintel and sill."""
    r.fill(stone, r.box(x0 - 0.1, y0 - 0.12, x1 + 0.1, y1 + 0.12))
    r.shade(r.box(x0 - 0.1, y0 - 0.26, x1 + 0.1, y0 - 0.12), "#3a2c20", 0.45)
    r.fill(metal, r.box(x0, y0, x1, y1))
    w = (x1 - x0) / 3
    for i in range(3):
        op.pane(r, x0 + i * w + 0.05, y0 + 0.05, x0 + (i + 1) * w - 0.05, y1 - 0.05, seed_x=seed + i, lights=lit,
                blind=blind if i != 1 else blind * 0.5)
    r.fill(metal, r.box(x0, y0 + (y1 - y0) * 0.32, x1, y0 + (y1 - y0) * 0.32 + 0.045))
