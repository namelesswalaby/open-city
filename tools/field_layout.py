"""Where a land entry's "fields_within" lays its fields (core/square.gd, _laid_field), for the map's maker.

Iteration 1192. tools/make_region.py writes each "fields_within" box's "rough_squares": a square that is open country
and has no open neighbour (up, down, left, right) in its own field, because built squares (the map's "cells") have cut
the field round it. The game holds such a square as rough ground, not a field of one square. tools/check_scatter.py keeps
its own copy of this arithmetic and judges the result; this module only lets the maker see the fields as the game does.
"""


def _h32(a, b, c):
    m1 = 73856093
    x = ((a * m1) ^ (b * 19349663) ^ (c * 83492791)) & 0xffffffff
    x = (((x >> 16) ^ x) * 0x45d9f3b) & 0xffffffff
    x = (((x >> 16) ^ x) * 0x45d9f3b) & 0xffffffff
    return (x >> 16) ^ x


def unit(a, b, c):
    return _h32(a, b, c) / 4294967296.0


def rects(w, c, box):
    """Every field of the box's sections: [(i0, j0, width, height)], in the world's squares. w is a "fields_within"
    entry, c the land entry's (seed * 1000 + its seed) * 16, box [i0, j0, i1, j1]."""
    import math
    every = int(w.get("every", 16))
    layouts = w.get("layouts", [])
    out = []
    if not layouts:
        return out
    for su in range((box[2] - box[0]) // every + 1):
        for sv in range((box[3] - box[1]) // every + 1):
            lay = layouts[min(int(math.floor(unit(su, sv, c + 7) * len(layouts))), len(layouts) - 1)]
            turn = min(int(math.floor(unit(su, sv, c + 8) * 8)), 7)
            ox, oy = box[0] + su * every, box[1] + sv * every
            for x, y, rw, rh in lay:
                if turn & 4:
                    x, y, rw, rh = y, x, rh, rw
                if turn & 1:
                    x = every - x - rw
                if turn & 2:
                    y = every - y - rh
                out.append((ox + x, oy + y, rw, rh))
    return out


def lone_squares(w, c, is_open):
    """The open squares inside w's boxes that have no open neighbour in their own field. is_open(i, j) -> bool."""
    lone = []
    for box in [b for b in w.get("squares", []) if len(b) >= 4]:
        for i0, j0, rw, rh in rects(w, c, box):
            mine = {(i, j) for i in range(i0, i0 + rw) for j in range(j0, j0 + rh)
                    if box[0] <= i <= box[2] and box[1] <= j <= box[3] and is_open(i, j)}
            for i, j in sorted(mine):
                if not any(n in mine for n in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1))):
                    lone.append([i, j])
    return lone
