"""What Oxgate's painted homes and neighbourhood shops share, on top of oc_trade and oc_civic: a walk-in shell (outer
walls, inner walls, the sides of every doorway) and the paint for masonry, rooms, floors, shelves and goods.

A wall's picture is laid left to right as seen from outside; u() turns a place in the world into a place on it.
"""
import oc_civic as cv
import oc_painter as op
import oc_trade as ot

FACING = {"south": "north", "north": "south", "east": "west", "west": "east"}
GOODS = ("#b8392c", "#d9a13a", "#3f7a45", "#2f5f86", "#e6dcc0", "#7a4a6e")


def u(way, a, x0, x1, z0, z1):
    """Metres along the wall looking `way` of the place a (x for south and north, z for east and west)."""
    return {"south": a - x0, "north": x1 - a, "east": z1 - a, "west": a - z0}[way]


def span(way, x0, x1, z0, z1, thick=0.0):
    """(where the wall stands, from, to) of the wall looking `way`, or, with thick, of its inner face."""
    if way in ("south", "north"):
        return (z1 - thick if way == "south" else z0 + thick), x0 + thick, x1 - thick
    return (x1 - thick if way == "east" else x0 + thick), z0 + thick, z1 - thick


def outer(t, x0, x1, z0, z1, y1, walls, y0=0.0):
    """walls: {way: (piece, holes)}; holes [(middle, width, sill, head)] in the world."""
    for way, (r, holes) in walls.items():
        at, a, b = span(way, x0, x1, z0, z1)
        t.wall(way, at, a, b, y0, y1, r, holes)


def room(t, x0, x1, z0, z1, floor, head, thick, walls):
    """The same walls seen from indoors, and the jambs and head of every hole. walls: {way: (piece, holes, reveal)}."""
    for way, (r, holes, edge) in walls.items():
        at, a, b = span(way, x0, x1, z0, z1, thick)
        t.wall(FACING[way], at, a, b, floor, head, r, holes)
        if edge is not None and holes:
            out = span(way, x0, x1, z0, z1)[0]
            cv.reveals(t, way, out, thick, holes, edge, y_from=floor)


def partition(t, x, z0, z1, floor, head, thick, west, east, holes=(), edge=None):
    """A dividing wall running north and south at x, both its faces and its doorways' sides."""
    t.wall("west", x - thick / 2, z0, z1, floor, head, west, holes)
    t.wall("east", x + thick / 2, z0, z1, floor, head, east, holes)
    if edge is not None:
        cv.reveals(t, "east", x + thick / 2, thick, holes, edge, y_from=floor)


def block_wall(r, colour="#b8b2a2"):
    r.blocks(colour, 0.40, 0.20, 0.014, "#8f897a", vary=0.035, chance=0.25, tints=("#aea895", "#c2bcab"))
    r.mottle(3.0, 2.0, 0.09)


def shopfront(r, at, w, sill, head, panes=3, frame="#3a3f44", trim="#d3cab6", lit=True, show=None, day=False):
    """A wide window with a stone sill and a steel head; show(r, x0, y0, x1, y1) paints what stands behind the glass."""
    x0, x1 = at - w / 2, at + w / 2
    r.shade(r.box(x0 - 0.15, sill - 0.35, x1 + 0.15, sill - 0.12), "#3a2c22", 0.45)
    ot.glazing(r, x0, sill, x1, head, panes, frame, lit, day)
    if show:
        m = r.box(x0, sill, x1, head)
        show(r, x0, sill, x1, head)
        r.light(m * op.ramp(r.X + r.Y * 0.6, x0 + sill * 0.6 + w * 0.55, x0 + sill * 0.6 + w * 0.75) * (1 - op.ramp(r.X + r.Y * 0.6, x0 + sill * 0.6 + w * 0.75, x0 + sill * 0.6 + w * 0.95)), "#cfe6e6", 0.35)
        for i in range(panes + 1):
            x = x0 + i * w / panes
            r.fill(frame, r.box(x - 0.035, sill, x + 0.035, head))
    r.shade(r.box(x0, head - 0.2, x1, head), "#10141a", 0.45)
    r.fill(trim, r.box(x0 - 0.12, sill - 0.12, x1 + 0.12, sill))
    r.fill(frame, r.box(x0 - 0.12, head, x1 + 0.12, head + 0.1))
    r.drip(x0, sill - 0.12, 0.7, 0.14, "#6a5a48", 0.5)
    r.drip(x1, sill - 0.12, 0.5, 0.10, "#6a5a48", 0.45)


def doorframe(r, at, w, head, frame="#2a2e33", transom=0.0):
    r.fill(frame, r.box(at - w / 2 - 0.1, 0, at + w / 2 + 0.1, head + 0.1))
    if transom:
        ot.glazing(r, at - w / 2, head + 0.12, at + w / 2, head + 0.12 + transom, 3, frame, False)


def old(r, high=1.2, runs=6):
    """The wear on an outside wall: splashed foot, big patches, runs from the top."""
    r.mottle(4.0, 2.5, 0.07)
    cv.grime(r, runs, high, 0.45)


def wall_in(r, colour="#e2dccb", dado=None, high=1.1):
    r.fill(colour)
    r.mottle(2.0, 1.4, 0.07)
    if dado:
        r.fill(dado, r.box(0, 0, r.mw, high))
        r.fill("#5a5044", r.box(0, high, r.mw, high + 0.06))
    ot.under(r, 0.35, 0.6)
    r.shade(r.box(0, 0, r.mw, 0.18), "#3c342a", 0.6)


def poster(r, x, y, w, h, paper="#efe6cc", ink="#8a3a30"):
    r.fill("#3a3630", r.box(x - 0.04, y - 0.04, x + w + 0.04, y + h + 0.04))
    r.fill(paper, r.box(x, y, x + w, y + h))
    r.fill(ink, r.box(x + 0.08, y + h * 0.68, x + w - 0.08, y + h * 0.88))
    for k in range(3):
        r.fill("#6a645a", r.box(x + 0.08, y + h * (0.12 + 0.17 * k), x + w - 0.08 - 0.12 * k, y + h * (0.18 + 0.17 * k)))


def tiles(r, colour, other=None, size=0.45, grout="#6f6a60"):
    r.blocks(colour, size, size, 0.012, grout, vary=0.04, offset=0.0, tints=(other,) if other else (), chance=0.45 if other else 0.0)
    r.mottle(1.8, 1.8, 0.09)


def goods(r, shelf=0.42, back="#4a4238", colours=GOODS):
    """Shelves of boxes, tins and bottles."""
    r.fill(back)
    y = 0.14
    while y + shelf <= r.mh + 0.08:
        x = 0.04
        while x < r.mw - 0.14:
            w = float(r.rng.uniform(0.14, 0.34))
            h = float(r.rng.uniform(0.18, shelf - 0.08))
            if r.rng.random() < 0.9:
                c = colours[int(r.rng.integers(len(colours)))]
                r.fill(c, r.box(x, y, min(x + w, r.mw) - 0.02, y + h))
                r.fill("#f0ead8", r.box(x + 0.02, y + h * 0.35, min(x + w, r.mw) - 0.04, y + h * 0.6), 0.55)
            x += w
        r.fill("#d8d2c0", r.box(0, y - 0.06, r.mw, y))
        r.shade(r.box(0, y - 0.11, r.mw, y - 0.06), "#1c1814", 0.5)
        y += shelf


def ceiling(r, colour="#e8e4d8", lamps=()):
    """Ceiling tiles with strip lights painted on: lamps [(x, z, long, wide)] in the piece's metres."""
    r.blocks(colour, 0.9, 0.9, 0.02, "#b6b0a2", vary=0.03, offset=0.0)
    r.mottle(3.0, 3.0, 0.06)
    for x, y, w, h in lamps:
        r.light(r.oval(x, y, w * 1.1, h * 2.5, 0.8), "#fff0c0", 0.45)
        r.fill("#c9c4b4", r.box(x - w / 2 - 0.05, y - h / 2 - 0.05, x + w / 2 + 0.05, y + h / 2 + 0.05))
        r.fill("#fff8dc", r.box(x - w / 2, y - h / 2, x + w / 2, y + h / 2))


def tar(s, name, mw, mh):
    r = ot.block(s, name, mw, mh, 12)
    r.fill("#4a4c4e")
    r.mottle(3.0, 2.0, 0.16)
    r.mottle(0.6, 0.6, 0.08)
    for k in range(1, int(mw // 2.0) + 1):
        r.shade(r.box(2.0 * k, 0, 2.0 * k + 0.08, mh), "#1c1c1e", 0.4)
    return r


def coping(s, colour="#cfc8b8"):
    r = ot.strip(s, "coping " + colour, 4.0, 0.3, 40)
    r.fill(colour)
    r.mottle(0.9, 0.2, 0.12)
    for k in range(4):
        r.shade(r.box(k, 0, k + 0.03, 0.3), "#4a4438", 0.6)
    r.shade(r.box(0, 0, 4.0, 0.06), "#3a342a", 0.5)
    return r


def vent(s, name="vent", colour="#868c90", mw=1.8, mh=0.9):
    """The side of a rooftop unit: louvres and rust."""
    r = ot.block(s, name, mw, mh, 36)
    r.fill(colour)
    r.mottle(0.6, 0.4, 0.1)
    for k in range(int(mh / 0.12)):
        r.shade(r.box(0.12, 0.08 + 0.12 * k, mw - 0.12, 0.13 + 0.12 * k), "#1e2022", 0.55)
    r.drip(mw * 0.7, mh, mh, 0.14, "#8a4a26", 0.55)
    return r
