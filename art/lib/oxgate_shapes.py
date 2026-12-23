"""Shapes shared by the Oxgate scripts: walls with gaps, roof planes, floors, stairs and rails, as plain solids.

First written for the Mill Street church hall and moved here when that hall was painted; the fairground barns, the stand
and the south church still build with them. Game axes (x east, y up, z south).
"""
import math

import oc_build as oc
from oc_game import bl, wall_pieces

T = 0.3                               # a wall's thickness


# --- helpers ------------------------------------------------------------------------------

def loft(b, ra, rb, mat, solid=False, seen=True, a_mat=None, b_mat=None):
    """A solid between two rings of game points with the same number of corners."""
    b.first = b.first or mat
    for part in b._parts(solid, seen):
        own = part is b.seen
        la, lb = [part._v(*bl(p)) for p in ra], [part._v(*bl(p)) for p in rb]
        n = len(la)
        quads = [((la[::-1]), a_mat or mat), (lb, b_mat or mat)]
        quads += [((la[i], la[(i + 1) % n], lb[(i + 1) % n], lb[i]), mat) for i in range(n)]
        for verts, k in quads:
            f = part.bm.faces.new(verts)
            f.material_index = part._slot(k if own else b.first)


def sheet(b, pts, thick, mat, under=None, solid=True, seen=True):
    """A roof plane: its top corners (x, y, z) in order, `thick` measured straight down."""
    loft(b, [(x, y - thick, z) for x, y, z in pts], pts, mat, solid=solid, seen=seen, a_mat=under or mat)


def face(b, along, at, out):
    """A way to put boxes on a wall: put(u, y, d, (su, sy, sd), material), u along the wall,
    d metres out from its middle line."""
    def put(u, y, d, s, mat, solid=False, seen=True):
        if along == "x":
            b.box((u, y, at + out * d), s, mat, solid=solid, seen=seen)
        else:
            b.box((at + out * d, y, u), (s[2], s[1], s[0]), mat, solid=solid, seen=seen)
    return put


def level(top, u):
    """The height at u of a wall top given as a number or as corners [(u, y), ...]."""
    if not isinstance(top, (list, tuple)):
        return top
    for (u0, y0), (u1, y1) in zip(top, top[1:]):
        if u0 - 1e-6 <= u <= u1 + 1e-6:
            return y0 + (y1 - y0) * (u - u0) / max(u1 - u0, 1e-9)
    return top[0][1] if u < top[0][0] else top[-1][1]


def pieces_of(a, c, bottom, top, gaps):
    """The pieces of a flat-topped wall, cut in columns or in rows, whichever makes fewer (a
    long front with its windows in line needs a third as many cut in rows)."""
    cols = wall_pieces(a, c, bottom, top, gaps)
    ys = sorted({bottom, top} | {min(max(y, bottom), top) for g in gaps for y in g[2:]})
    rows = []
    for y0, y1 in zip(ys, ys[1:]):
        if y1 - y0 < 1e-6:
            continue
        u = a
        for l, q in sorted((g[0] - g[1] / 2, g[0] + g[1] / 2) for g in gaps if g[2] < y1 - 1e-6 and g[3] > y0 + 1e-6):
            if l > u + 1e-6:
                rows.append((u, l, y0, y1))
            u = max(u, q)
        if c > u + 1e-6:
            rows.append((u, c, y0, y1))
    joined = []                       # the same span in the next row up is one piece
    for l, q, y0, y1 in rows:
        k = next((i for i, o in enumerate(joined) if abs(o[0] - l) + abs(o[1] - q) + abs(o[3] - y0) < 1e-6), None)
        if k is None:
            joined.append((l, q, y0, y1))
        else:
            joined[k] = (l, q, joined[k][2], y1)
    rows = joined
    return rows if len(rows) < len(cols) else cols


def wall(b, along, at, a, c, top, mat, gaps=(), bottom=0.0, t=T, line=None, out=1, solid=True, seen=True, glazed=()):
    """A wall from a to c whose top may slope (a gable), less its gaps (middle, width, sill,
    head). line: another material for the inside face; out: which side is outdoors.
    glazed: the gaps that hold a window; the solid wall runs straight across them, so give
    those windows solid=False."""
    if glazed and solid:
        wall(b, along, at, a, c, top, mat, [g for g in gaps if g not in glazed], bottom, t, None, out, True, False)
        solid = False
    highest = max(y for _, y in top) if isinstance(top, (list, tuple)) else top
    gaps = [g for g in gaps if g[3] > bottom + 1e-6 and g[2] < highest - 1e-6]
    if isinstance(top, (list, tuple)):
        cuts = sorted({a, c} | {u for u, _ in top if a < u < c} | {min(max(g[0] + k * g[1] / 2, a), c) for g in gaps for k in (-1, 1)})
        low = min(y for _, y in top)
        flat = max([bottom] + [g[3] for g in gaps])
        pieces = [(p0, p1, y0, y1, y1) for p0, p1, y0, y1 in pieces_of(a, c, bottom, flat, gaps)] if flat < low - 0.01 else []
        if pieces:                    # one body under the lowest eave, then the gable over it
            pieces += [(p0, p1, flat, level(top, p0), level(top, p1)) for p0, p1 in
                       zip(sorted({a, c} | {u for u, _ in top if a < u < c}), sorted({a, c} | {u for u, _ in top if a < u < c})[1:])]
        else:
            for p0, p1 in zip(cuts, cuts[1:]):
                if p1 - p0 < 1e-6:
                    continue
                y = bottom
                for s, h in sorted((g[2], g[3]) for g in gaps if g[0] - g[1] / 2 <= p0 + 1e-6 and g[0] + g[1] / 2 >= p1 - 1e-6):
                    if s > y + 1e-6:
                        pieces.append((p0, p1, y, s, s))
                    y = max(y, h)
                if max(level(top, p0), level(top, p1)) > y + 1e-6:
                    pieces.append((p0, p1, y, max(level(top, p0), y), max(level(top, p1), y)))
    else:
        pieces = [(p0, p1, y0, y1, y1) for p0, p1, y0, y1 in pieces_of(a, c, bottom, top, gaps)]

    inside = {("x", 1): "back", ("x", -1): "front", ("z", 1): "right", ("z", -1): "left"}[(along, out)]
    for p0, p1, y0, ya, yb in pieces:
        if abs(ya - yb) < 1e-6:
            mid, y = (p0 + p1) / 2, (y0 + ya) / 2
            c_, s_ = ((mid, y, at), (p1 - p0, ya - y0, t)) if along == "x" else ((at, y, mid), (t, ya - y0, p1 - p0))
            b.box(c_, s_, mat, solid=solid, seen=seen, faces={inside: line} if line else None)
            continue
        ring = [(p0, y0), (p1, y0), (p1, yb), (p0, ya)]
        if min(ya, yb) < y0 + 1e-6:
            ring = [(p0, y0), (p1, y0), (p1, yb)] if ya < yb else [(p0, y0), (p1, y0), (p0, ya)]
        lo, hi = ([(u, y, at + d) if along == "x" else (at + d, y, u) for u, y in ring] for d in (-t / 2, t / 2))
        loft(b, lo, hi, mat, solid=solid, seen=seen, a_mat=line if out > 0 else None, b_mat=line if out < 0 else None)


def window(b, along, at, out, gap, m, cols=2, rows=2, frame="frame", sill="stone", head="stone", t=T, fw=0.07, glass="glass", lift=0.22, solid=True):
    """The window in a wall's gap: glass set back, a frame, bars, a sill and a lintel."""
    u, w, s, h = gap
    put = face(b, along, at, out)
    y, hh = (s + h) / 2, h - s
    put(u, y, 0.0, (w, hh, 0.04), m[glass])
    if solid:
        put(u, y, 0.0, (w, hh, 0.12), m[glass], solid=True, seen=False)
    # the frame, one ring of 32 triangles
    slot = b.seen._slot(m[frame])
    rings = []
    for grow, d in ((0.0, -0.04), (0.0, 0.08), (-fw, 0.08), (-fw, -0.04)):
        x0, x1, y0, y1 = u - w / 2 - grow, u + w / 2 + grow, s - grow, h + grow
        rings.append([b.seen._v(*bl((x, yy, at + out * d) if along == "x" else (at + out * d, yy, x))) for x, yy in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))])
    for ra, rb in zip(rings, rings[1:] + rings[:1]):
        for i in range(4):
            j = (i + 1) % 4
            b.seen.bm.faces.new((ra[i], ra[j], rb[j], rb[i])).material_index = slot
    for i in range(1, cols):
        put(u - w / 2 + w * i / cols, y, 0.02, (fw * 0.8, hh - 2 * fw, 0.09), m[frame])
    for i in range(1, rows):
        put(u, s + hh * i / rows, 0.02, (w - 2 * fw, fw * 0.7, 0.07), m[frame])
    if sill:
        put(u, s - 0.05, t / 2 + 0.02, (w + 0.2, 0.12, 0.16), m[sill])
    if head:
        put(u, h + lift / 2, t / 2 + 0.01, (w + 0.36, lift, 0.08), m[head])


def door(b, along, at, out, gap, m, leaves=1, leaf="door", frame="frame", shut=False, light=True, t=T, inwards=True, hinge=1):
    """A door in a wall's gap: a casing, and its leaves standing open (or shut and solid)."""
    u, w, s, h = gap
    put = face(b, along, at, out)
    for k in (-1, 1):
        put(u + k * (w / 2 + 0.05), (s + h) / 2, t / 2, (0.1, h - s, 0.08), m[frame])
    put(u, h + 0.06, t / 2, (w + 0.3, 0.12, 0.1), m[frame])
    lw = w / leaves
    for i in range(leaves):
        if shut:
            uu = u - w / 2 + lw * (i + 0.5)
            put(uu, (s + h) / 2, 0.02, (lw - 0.02, h - s, 0.06), m[leaf])
            if light:
                put(uu, s + (h - s) * 0.72, 0.02, (lw * 0.55, (h - s) * 0.32, 0.08), m["glass"])
        else:
            k = (-1 if i == 0 else 1) if leaves == 2 else hinge
            d = (t / 2 + lw / 2) * (-1 if inwards else 1)
            put(u + k * (w / 2 - 0.03), (s + h) / 2, d, (0.05, h - s - 0.03, lw - 0.02), m[leaf])
            if light:
                put(u + k * (w / 2 - 0.03), s + (h - s) * 0.72, d, (0.07, (h - s) * 0.3, lw * 0.55), m["glass"])
    if shut:
        put(u, (s + h) / 2, 0.0, (w, h - s, 0.2), m[leaf], solid=True, seen=False)


def stair(b, along, u0, u1, c0, c1, y0, y1, mat, soffit=0.22, filled=False):
    """A flight from u0 (at y0) to u1 (at y1) along "x" or "z", from c0 to c1 across: drawn
    as steps, solid as one ramp. Keep the run 1.45 times the rise, or more."""
    n = max(1, round((y1 - y0) / 0.175))
    ring = []
    for i in range(n):
        ua, ub = u0 + (u1 - u0) * i / n, u0 + (u1 - u0) * (i + 1) / n
        yy = y0 + (y1 - y0) * (i + 1) / n
        ring += [(ua, yy), (ub, yy)]
    ring += [(u1, y0)] if filled else [(u1, y1 - soffit - 0.15), (u0 + (u1 - u0) * 0.04, y0)]
    ring += [(u0, y0)]

    def at(ring_, c):
        return [(u, y, c) if along == "x" else (c, y, u) for u, y in ring_]
    loft(b, at(ring, c0), at(ring, c1), mat)
    ramp = [(u0, y0 - 0.1), (u1, y0 - 0.1 if filled else y1 - 0.35), (u1, y1), (u0, y0)]
    loft(b, at(ramp, c0), at(ramp, c1), mat, solid=True, seen=False)


def rail(b, p, q, mat, h=1.0, every=1.3, solid=True, bars=1):
    """A rail over two floor points (x, y, z), level or up a stair, solid to its top."""
    b.beam((p[0], p[1] + h, p[2]), (q[0], q[1] + h, q[2]), 0.07, 0.06, mat)
    for i in range(bars):
        k = h * (i + 1) / (bars + 1)
        b.beam((p[0], p[1] + k, p[2]), (q[0], q[1] + k, q[2]), 0.035, 0.035, mat)
    n = max(1, round(math.dist(p, q) / every))
    for i in range(n + 1):
        x, y, z = (p[j] + (q[j] - p[j]) * i / n for j in range(3))
        b.box((x, y + h / 2, z), (0.05, h, 0.05), mat)
    if solid:
        lo = [(p[0], p[1], p[2]), (q[0], q[1], q[2]), (q[0], q[1] + h, q[2]), (p[0], p[1] + h, p[2])]
        dx, dz = q[0] - p[0], q[2] - p[2]
        k = 0.05 / (math.hypot(dx, dz) or 1.0)
        loft(b, [(x - dz * k, y, z + dx * k) for x, y, z in lo], [(x + dz * k, y, z - dx * k) for x, y, z in lo], mat, solid=True, seen=False)


def floor(b, rect, y, mat, holes=(), thick=0.25, under=None, solid=True):
    """A floor (x0, x1, z0, z1) with its top at y, less its holes (the same four numbers)."""
    x0, x1, z0, z1 = rect
    zs = sorted({z0, z1} | {min(max(z, z0), z1) for h in holes for z in h[2:]})
    for a, c in zip(zs, zs[1:]):
        x = x0
        for h in sorted(h for h in holes if h[2] <= a + 1e-6 and h[3] >= c - 1e-6) + [(x1, x1, a, c)]:
            if h[0] - x > 0.01 and c - a > 0.01:
                b.box(((x + h[0]) / 2, y - thick / 2, (a + c) / 2), (h[0] - x, thick, c - a), mat, solid=solid, faces={"bottom": under} if under else None)
            x = max(x, h[1])


def pad(b, x0, x1, z0, z1, mat, top=0.04, deep=0.04):
    """A flat patch of ground: a path, a yard, a room's floor on the earth. Solid."""
    b.box(((x0 + x1) / 2, top - deep / 2, (z0 + z1) / 2), (x1 - x0, deep, z1 - z0), mat, solid=True)


def footing(b, x0, x1, z0, z1, mat, up=0.0, down=1.6, out=0.06):
    """A skirt round a building's foot that reaches below zero, for a slope."""
    h, y = up + down, (up - down) / 2
    for z in (z0, z1):
        b.box(((x0 + x1) / 2, y, z), (x1 - x0 + 2 * out, h, 2 * out), mat)
    for x in (x0, x1):
        b.box((x, y, (z0 + z1) / 2), (2 * out, h, z1 - z0 + 2 * out), mat)


def table(b, x, z, sx, sz, m, top="wood", leg="iron", h=0.75, solid=True):
    b.box((x, h - 0.03, z), (sx, 0.06, sz), m[top])
    ends = [(-1, 0), (1, 0)] if sx >= sz else [(0, -1), (0, 1)]
    for kx, kz in ends:
        b.box((x + kx * (sx / 2 - 0.15), (h - 0.06) / 2, z + kz * (sz / 2 - 0.15)),
              (0.06 if kx else sx * 0.7, h - 0.06, 0.06 if kz else sz * 0.7), m[leg])
    if solid:
        b.hit((x, h / 2, z), (sx, h, sz))


def chair(b, x, z, way, m, seat="chair", leg="iron"):
    """A chair looking `way`: "n", "s", "e" or "w". Not solid: a player walks through a row."""
    dx, dz = {"n": (0, -1), "s": (0, 1), "e": (1, 0), "w": (-1, 0)}[way]
    b.box((x, 0.44, z), (0.42, 0.05, 0.42), m[seat])
    b.box((x - dx * 0.2, 0.68, z - dz * 0.2), (0.04 if dx else 0.4, 0.4, 0.04 if dz else 0.4), m[seat])
    b.box((x, 0.21, z), (0.3, 0.42, 0.3), m[leg])


def finish(b, notes, shots, middle, zoom=1.0):
    record = oc.export(b.name, [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    size = record["size_m"]
    oc.preview(b.name, [s * zoom for s in size], shots=shots, middle=bl(middle))
    return record
