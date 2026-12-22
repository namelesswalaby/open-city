"""Oxgate north side: the Mill Street church hall (`oxgate_mill_church_hall`).

The parish's hall, 1926: brick to the sills, stucco and dark timber over it, under one big
shingle roof with its front gable clipped. The west slope runs on down over a low aisle, so
the ridge is well off the middle. The door on Mill Street is in a timber porch left of the
big window. Inside: a lobby, the hall open to its trusses, a stage, the kitchen with a
hatch. The co-op rents it on weekdays and gives out the vegetable boxes from the long
table; its beds, the hand cart and the picnic tables are in the side yard on the east.

Game axes (x east, y up, z south), front +Z, zero in the middle of the lot (30 x 38 m).
The helpers up to `build` are used by the other Oxgate scripts made after this one.

    python3 build.py oxgate_mill_church_hall      (run from the art folder)
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl, wall_pieces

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


# --- the church hall ------------------------------------------------------------------------

NAME = "oxgate_mill_church_hall"
COLOURS = {
    "brick": ("#8c5b41", 0.9),        # brown face brick, to the sills
    "stucco": ("#d9caa3", 0.95),      # over it, gone the colour of old paper
    "timber": ("#46352a", 0.8),       # posts, the porch, the bargeboards
    "shingle": ("#4f5a4b", 0.95),     # moss-green asphalt shingle
    "boards": ("#a5784c", 0.8),       # the underside of the roof
    "stone": ("#bdb29b", 0.85),
    "frame": ("#6e2f2a", 0.6),        # oxblood window paint
    "glass": ("#7f9fa8", 0.2),
    "door": ("#6e2f2a", 0.55),
    "floor": ("#b98a55", 0.55),       # maple
    "line_paint": ("#e8e2cf", 0.6),
    "plaster": ("#e6ddc6", 0.9),
    "stage": ("#7c5636", 0.7),
    "curtain": ("#7d2733", 0.9),
    "scenery": ("#6f9bb0", 0.9),
    "scenery_hill": ("#6d8a4a", 0.9),
    "tile": ("#b7b9ae", 0.6),
    "steel": ("#aab0b2", 0.35),
    "iron": ("#2a2d30", 0.6),
    "wood": ("#8a6440", 0.7),
    "chair": ("#4f6f5c", 0.6),
    "crate": ("#c39a5f", 0.8),
    "greens": ("#5f8a3a", 0.85),
    "roots": ("#c4702f", 0.8),
    "earth": ("#4b3a2b", 1.0),
    "paving": ("#9a958a", 0.95),
    "bell": ("#9a7b3a", 0.35),
    "bin": ("#35543f", 0.6),
    "lamp": ("#f6e7b0", 0.3),
    "sign_panel": ("#efe8d6", 0.5),
}

W, E, N, S = -9.0, 3.0, -15.0, 13.0          # the hall
AW = -11.6                                   # the low aisle's west wall
RX, RY, PITCH = -3.0, 8.5, 0.64              # the ridge: where, how high, how steep
CLIP = 6.9                                   # the front gable is cut off at this height
KE, KN, KS = 10.0, -13.0, -3.6               # the kitchen wing
SILL = 1.3


def roof_y(x):
    return RY - PITCH * abs(x - RX)


def build():
    oc.reset()
    m = {r: oc.mat(r, c, rough=k) for r, (c, k) in COLOURS.items()}
    b = Build(NAME)
    b.first = m["brick"]
    k = (RY - CLIP) / PITCH                  # half the clipped edge

    # --- the ground ---
    pad(b, AW, E, N, S, m["floor"])
    pad(b, E, KE, KN, KS, m["tile"])
    footing(b, AW, E, N, S, m["stone"])
    footing(b, E, KE, KN, KS, m["stone"])
    pad(b, -8.4, -4.0, S, 19.0, m["paving"])                    # the walk in from Mill Street
    pad(b, E + 0.1, 12.6, KS, 1.6, m["paving"])                 # the yard by the kitchen door
    pad(b, 5.2, 7.2, 1.6, 19.0, m["paving"])                    # the yard's own way in, for the cart
    pad(b, -4.0, 4.6, 16.6, 17.8, m["paving"])
    pad(b, -7.0, 9.0, -17.6, -16.2, m["paving"])                # behind

    # --- the walls: brick to the sill, stucco over ---
    top_f = [(AW, roof_y(AW) - 0.2), (RX - k, CLIP - 0.2), (RX + k, CLIP - 0.2), (E, roof_y(E) - 0.2)]
    top_b = [(AW, roof_y(AW) - 0.2), (RX, RY - 0.2), (E, roof_y(E) - 0.2)]
    front = [(-6.2, 1.8, 0.0, 2.5), (-0.6, 4.4, SILL, 4.1), (-10.4, 0.7, 1.4, 2.2)]
    attic = [(-3.4, 1.5, 5.0, 6.1)]
    fz, bz = S - T / 2, N + T / 2
    wall(b, "x", fz, AW, E, SILL, m["brick"], front, line=m["plaster"], out=1)
    wall(b, "x", fz, AW, E, top_f, m["stucco"], [(u, w, max(s, SILL), h) for u, w, s, h in front] + attic, bottom=SILL, line=m["plaster"], out=1)
    window(b, "x", fz, 1, front[1], m, cols=5, rows=3, head="timber")
    window(b, "x", fz, 1, front[2], m, cols=1, rows=1, head="timber", lift=0.12)
    window(b, "x", fz, 1, attic[0], m, cols=3, rows=2, sill="timber", head="timber", lift=0.12)
    back = [(-10.3, 1.1, 0.0, 2.2), (-5.4, 1.2, 2.6, 4.2), (0.6, 1.2, 2.6, 4.2)]
    wall(b, "x", bz, AW, E, SILL, m["brick"], back, line=m["plaster"], out=-1)
    wall(b, "x", bz, AW, E, top_b, m["stucco"], [(u, w, max(s, SILL), h) for u, w, s, h in back], bottom=SILL, line=m["plaster"], out=-1)
    window(b, "x", bz, -1, back[1], m, head="timber", lift=0.12)
    window(b, "x", bz, -1, back[2], m, head="timber", lift=0.12)
    door(b, "x", bz, -1, back[0], m, shut=True, light=False)
    # the east side: the kitchen's door and hatch, then three tall windows on the yard
    ex = E - T / 2
    east = [(-4.7, 1.1, 0.0, 2.2), (-8.3, 2.6, 1.05, 2.2), (-0.9, 1.9, SILL, 3.9), (3.2, 1.9, SILL, 3.9), (8.4, 2.6, SILL, 3.9)]
    wall(b, "z", ex, N, S, SILL, m["brick"], east, line=m["plaster"], out=1)
    wall(b, "z", ex, N, S, roof_y(E) - 0.2, m["stucco"], [(u, w, max(s, SILL), h) for u, w, s, h in east], bottom=SILL, line=m["plaster"], out=1)
    for g, c in zip(east[2:], (2, 2, 3)):
        window(b, "z", ex, 1, g, m, cols=c, rows=3, head="timber", lift=0.14)
    b.box((ex - 0.05, 1.02, -8.3), (0.6, 0.06, 2.8), m["wood"], solid=True)      # the hatch's shelf
    # the west side: the low aisle's wall, four small windows where they were wanted
    wx = AW + T / 2
    west = [(-11.6, 0.9, 1.4, 2.3), (-4.52, 1.8, 1.4, 2.4), (-0.6, 1.8, 1.4, 2.4), (3.0, 1.2, 1.4, 2.4)]
    wall(b, "z", wx, N, S, SILL, m["brick"], line=m["plaster"], out=-1)
    wall(b, "z", wx, N, S, roof_y(AW) - 0.2, m["stucco"], west, bottom=SILL, line=m["plaster"], out=-1)
    for g in west:
        window(b, "z", wx, -1, g, m, cols=2 if g[1] > 1 else 1, rows=1, head=None)
    # the timber: a rail at the sill, posts between the windows, studs in the front gable
    put = face(b, "x", fz, 1)
    put(-7.7, 2.75, 0.17, (0.8, 0.18, 0.08), m["timber"])
    put(-2.9, 4.42, 0.17, (11.5, 0.2, 0.09), m["timber"])
    for u, y0, y1 in ((-8.6, 0.2, 4.34), (-3.25, 0.2, 4.34), (2.2, 0.2, 4.34), (-7.2, 4.52, 5.7), (-5.7, 4.52, 6.6), (-4.45, 4.52, 6.7), (-2.3, 4.52, 6.7), (-0.9, 4.52, 6.6), (0.7, 4.52, 5.9)):
        put(u, (y0 + y1) / 2, 0.16, (0.2, y1 - y0, 0.07), m["timber"])
    b.beam((-7.1, 4.6, S + 0.02), (-5.8, 6.2, S + 0.02), 0.06, 0.16, m["timber"])
    b.beam((-0.8, 6.3, S + 0.02), (0.7, 4.6, S + 0.02), 0.06, 0.16, m["timber"])
    for z in (-14.52, -2.6, 1.4, 5.6, 10.7, 12.8):
        b.box((E + 0.04, 2.8, z), (0.1, 3.1, 0.2), m["timber"])
    for z in (-13.4, -8.0, -2.6, 1.5, 6.0, 11.0):
        b.box((AW - 0.14, 0.95, z), (0.3, 1.9, 0.5), m["brick"], solid=True)      # buttresses on the low side

    # --- the roof ---
    ze, zb = S + 0.7, N - 0.5
    xe, xw = E + 0.65, AW - 0.55
    rz = ze - 2.1                            # where the ridge ends, behind the clipped gable
    east_top = [(xe, roof_y(xe), ze), (xe, roof_y(xe), zb), (RX, RY, zb), (RX, RY, rz), (RX + k, CLIP, ze)]
    west_top = [(xw, roof_y(xw), zb), (xw, roof_y(xw), ze), (RX - k, CLIP, ze), (RX, RY, rz), (RX, RY, zb)]
    sheet(b, east_top, 0.2, m["shingle"], under=m["boards"])
    sheet(b, west_top, 0.2, m["shingle"], under=m["boards"])
    sheet(b, [(RX - k, CLIP, ze), (RX + k, CLIP, ze), (RX, RY, rz)], 0.2, m["shingle"], under=m["boards"])
    b.beam((RX, RY + 0.02, zb), (RX, RY + 0.02, rz), 0.3, 0.12, m["shingle"])
    for (x0, y0), (x1, y1), z in (((xw, roof_y(xw)), (RX - k, CLIP), ze), ((RX + k, CLIP), (xe, roof_y(xe)), ze),
                                  ((xw, roof_y(xw)), (RX, RY), zb), ((RX, RY), (xe, roof_y(xe)), zb)):
        b.beam((x0, y0 - 0.14, z), (x1, y1 - 0.14, z), 0.08, 0.34, m["timber"])   # bargeboards
    b.beam((RX - k, CLIP - 0.14, ze), (RX + k, CLIP - 0.14, ze), 0.08, 0.34, m["timber"])
    b.box((-7.2, 6.9, -6.0), (0.9, 3.0, 0.8), m["brick"])                        # the furnace chimney
    b.box((-7.2, 8.45, -6.0), (1.1, 0.14, 1.0), m["stone"])
    b.box((RX + 0.0, RY + 0.35, 1.5), (0.9, 0.7, 1.3), m["timber"])              # a ridge vent
    b.gable((RX, RY + 0.7, 1.5), (1.4, 1.7), 0.45, m["shingle"], ridge="z", solid=False)

    # --- the porch on Mill Street ---
    px0, px1, pz = -8.3, -4.1, 16.2
    for x, z in ((px0 + 0.2, pz - 0.25), (px1 - 0.2, pz - 0.25)):
        b.box((x, 0.45, z), (0.6, 0.9, 0.6), m["brick"], solid=True)
        b.box((x, 0.93, z), (0.7, 0.08, 0.7), m["stone"])
        b.box((x, 1.75, z), (0.24, 1.6, 0.24), m["timber"], solid=True)
    b.box((px0 + 0.2, 0.45, 14.5), (0.35, 0.9, 2.6), m["brick"], solid=True)     # a low wall on the weather side only
    b.box((px0 + 0.75, 0.42, 14.5), (0.5, 0.08, 2.2), m["wood"])                 # and a bench along it
    b.hit((px0 + 0.75, 0.22, 14.5), (0.5, 0.44, 2.2))
    for x in (px0 + 0.2, px1 - 0.2):
        b.box((x, 2.62, 14.6), (0.24, 0.24, 3.0), m["timber"])
    b.box(((px0 + px1) / 2, 2.62, pz - 0.25), (px1 - px0, 0.24, 0.22), m["timber"])
    pmx = (px0 + px1) / 2
    for s in (-1, 1):
        sheet(b, [(pmx, 4.05, S), (pmx, 4.05, pz + 0.3), (pmx + s * 2.6, 2.6, pz + 0.3), (pmx + s * 2.6, 2.6, S)][::s], 0.14, m["shingle"], under=m["boards"])
        b.beam((pmx, 3.92, pz + 0.3), (pmx + s * 2.6, 2.47, pz + 0.3), 0.07, 0.26, m["timber"])
    b.beam((pmx, 2.7, pz - 0.2), (pmx, 3.9, pz - 0.2), 0.18, 0.18, m["timber"])
    b.box((pmx, 3.0, pz - 0.06), (2.4, 0.42, 0.05), m["sign_panel"])             # the hall's name
    b.box((pmx, 2.45, 15.0), (0.25, 0.35, 0.25), m["lamp"])
    door(b, "x", fz, 1, front[0], m, leaves=2)

    # --- the kitchen wing ---
    kmz = (KN + KS) / 2
    south, eastw = [(4.4, 1.1, 0.0, 2.2), (7.6, 2.2, 1.1, 2.2)], [(-6.2, 1.2, 1.1, 2.2), (-10.6, 2.0, 1.1, 2.2)]
    wall(b, "x", KS - T / 2, E, KE, 2.7, m["brick"], south, line=m["plaster"], out=1)
    wall(b, "x", KN + T / 2, E, KE, 2.7, m["brick"], [(5.4, 0.9, 1.5, 2.2)], line=m["plaster"], out=-1)
    wall(b, "z", KE - T / 2, KN, KS, [(KN, 2.7), (kmz, 4.25), (KS, 2.7)], m["brick"], eastw, line=m["plaster"], out=1)
    door(b, "x", KS - T / 2, 1, south[0], m)
    window(b, "x", KS - T / 2, 1, south[1], m, cols=3, rows=1)
    window(b, "x", KN + T / 2, -1, (5.4, 0.9, 1.5, 2.2), m, cols=1, rows=1)
    window(b, "z", KE - T / 2, 1, eastw[0], m, cols=2, rows=1)
    window(b, "z", KE - T / 2, 1, eastw[1], m, cols=2, rows=1)
    b.box((KE + 0.02, 3.3, kmz), (0.06, 0.5, 0.8), m["timber"])                 # the gable vent
    sheet(b, [(E, 4.35, kmz), (E, 2.62, KS + 0.5), (KE + 0.5, 2.62, KS + 0.5), (KE + 0.5, 4.35, kmz)], 0.16, m["shingle"], under=m["boards"])
    sheet(b, [(E, 2.62, KN - 0.5), (E, 4.35, kmz), (KE + 0.5, 4.35, kmz), (KE + 0.5, 2.62, KN - 0.5)], 0.16, m["shingle"], under=m["boards"])
    b.box(((E + KE) / 2 - 0.15, 2.62, kmz), (KE - E - 0.3, 0.08, KS - KN - 0.6), m["plaster"], solid=True)
    b.box((8.9, 4.4, -11.6), (0.6, 1.9, 0.6), m["steel"])                        # the range's flue
    # the wood canopy over the kitchen's yard door
    sheet(b, [(3.5, 2.55, KS), (3.5, 2.35, KS + 1.2), (5.4, 2.35, KS + 1.2), (5.4, 2.55, KS)], 0.08, m["timber"], solid=False)
    # inside it: the range, sinks under the window, a table to work at, shelves
    b.box((8.2, 0.45, KN + 0.7), (2.6, 0.9, 0.8), m["steel"], solid=True)
    b.box((8.2, 1.9, KN + 0.65), (2.8, 0.5, 0.7), m["steel"])                    # the hood
    b.box((8.2, 0.92, KN + 0.7), (2.3, 0.04, 0.6), m["iron"])
    b.box((KE - 0.65, 0.45, -8.0), (0.7, 0.9, 5.2), m["wood"], solid=True)
    b.box((KE - 0.65, 0.92, -8.0), (0.74, 0.05, 5.2), m["steel"])
    table(b, 6.4, -8.6, 1.1, 2.6, m, top="steel", h=0.9)
    b.box((6.3, 1.0, -9.2), (0.4, 0.22, 0.4), m["steel"])
    b.box((3.35, 0.95, -11.4), (0.4, 1.9, 2.0), m["wood"], solid=True)
    for y in (0.7, 1.2, 1.7):
        b.box((3.42, y + 0.12, -11.4), (0.42, 0.2, 1.7), m["plaster"])           # the plates
    b.box((6.4, 2.54, -8.6), (0.4, 0.08, 1.6), m["lamp"])

    # --- inside the hall ---
    # the lobby: a low box by the door, coats on its wall
    lz, lx = 10.2, -3.6
    wall(b, "x", lz, W, lx, 2.7, m["plaster"], [(-6.2, 1.8, 0.0, 2.3)], t=0.14)
    wall(b, "z", lx, lz, S - T, 2.7, m["plaster"], [(11.4, 1.1, 0.0, 2.2)], t=0.14)
    b.box(((W + lx) / 2, 2.75, (lz + S - T) / 2), (lx - W + 0.14, 0.1, S - T - lz + 0.14), m["wood"], solid=True)
    b.box((-8.75, 1.65, 11.5), (0.08, 0.14, 2.0), m["wood"])
    for z, r in ((10.8, "chair"), (11.2, "curtain"), (12.1, "timber")):
        b.box((-8.62, 1.2, z), (0.16, 0.85, 0.34), m[r])
    b.box((-8.3, 2.95, 11.0), (0.9, 0.35, 0.6), m["crate"])                      # things left on the lobby's roof
    b.box((-7.0, 3.0, 12.0), (0.6, 0.45, 0.6), m["curtain"])
    # the aisle: posts, a washroom at the street end, the chair store at the back
    b.box((W, 4.25, (N + S) / 2), (0.24, 0.3, S - N - 0.6), m["timber"])
    for z in (-5.6, -1.9, 2.1, 5.6):
        b.box((W, 2.1, z), (0.24, 4.2, 0.24), m["timber"], solid=True)
    wall(b, "z", W, 7.4, S - T, 4.2, m["plaster"], [(8.4, 1.0, 0.0, 2.1)], t=0.14)
    wall(b, "x", 7.4, AW + T, W, [(AW + T, 2.75), (W, 4.3)], m["plaster"], t=0.14)
    door(b, "z", W, 1, (8.4, 1.0, 0.0, 2.1), m, t=0.14, light=False)
    b.box((-10.9, 0.4, 12.0), (0.5, 0.8, 0.5), m["tile"], solid=True)
    b.box((-9.6, 0.42, 12.2), (0.5, 0.12, 0.4), m["tile"])
    wall(b, "z", W, N + T, -7.6, 4.2, m["plaster"], [(-8.6, 1.2, 0.0, 2.1)], t=0.14)
    wall(b, "x", -7.6, AW + T, W, [(AW + T, 2.75), (W, 4.3)], m["plaster"], t=0.14)
    door(b, "z", W, 1, (-8.6, 1.2, 0.0, 2.1), m, t=0.14, light=False)
    for i in range(5):
        b.box((-10.9, 0.3 + 0.13 * i, -9.4 - 0.05 * i), (0.6, 0.05, 1.2), m["chair"])
        b.box((-10.9, 0.3 + 0.13 * i, -11.2 + 0.04 * i), (0.6, 0.05, 1.2), m["chair"])
    b.hit((-10.9, 0.5, -10.3), (0.7, 1.0, 3.4))
    # the trusses
    for z in (-7.6, -4.0, -0.2, 3.7, 7.6):
        b.box(((W + E) / 2, 4.5, z), (E - W, 0.26, 0.2), m["timber"])
        b.beam((RX, 4.6, z), (RX, RY - 0.35, z), 0.18, 0.18, m["timber"])
        for s, x in ((-1, W), (1, E - 0.2)):
            b.beam((x, roof_y(x) - 0.36, z), (RX, RY - 0.36, z), 0.18, 0.24, m["timber"])
            b.beam((RX, 5.2, z), (RX + s * 2.6, roof_y(RX + 2.6) - 0.4, z), 0.14, 0.14, m["timber"])
    for x, z in ((-5.6, -5.8), (-0.4, -5.8), (-5.6, 1.7), (-0.4, 1.7), (-3.0, 6.4)):
        b.box((x, 4.0, z), (0.05, 1.0, 0.05), m["iron"])
        b.seen.lathe(bl((x, 0, z))[:2], [(3.35, 0.3), (3.6, 0.16)], 8, m["lamp"])
    # the stage: the parish players' set still up
    sz = -10.4
    floor(b, (W + 0.07, E - T, N + T, sz), 0.9, m["stage"], thick=0.9)
    b.box(((W + E) / 2, 0.98, sz + 0.03), (E - W - 0.4, 0.05, 0.1), m["wood"])
    wall(b, "x", sz - 0.1, W, E - T, [(W, 4.4), (RX, 8.1), (E - T, 4.5)], m["plaster"], [(-2.7, 9.8, 0.0, 4.0)], t=0.2)
    b.box((-2.7, 4.05, sz + 0.02), (10.1, 0.22, 0.16), m["timber"])
    stair(b, "z", sz + 1.45, sz, 0.8, 2.1, 0.04, 0.9, m["stage"], filled=True)
    b.box((-2.7, 3.75, sz - 0.3), (9.8, 0.5, 0.1), m["curtain"])
    for u, w in ((-7.15, 0.9), (-6.4, 0.6), (1.75, 0.7)):
        b.box((u, 2.4, sz - 0.34), (w, 3.0, 0.16), m["curtain"])
        b.box((u + 0.2, 2.4, sz - 0.26), (w * 0.3, 3.0, 0.16), m["curtain"])
    b.box((-2.6, 2.6, N + 1.2), (8.6, 3.4, 0.05), m["scenery"])                   # a painted sky
    b.box((-4.4, 1.5, N + 1.35), (4.4, 1.2, 0.05), m["scenery_hill"])
    b.box((-0.2, 1.25, N + 1.42), (4.0, 0.7, 0.05), m["scenery_hill"])
    b.box((-0.9, 1.9, N + 1.5), (1.2, 2.0, 0.05), m["stucco"])                   # a painted mill, no door in it
    b.gable((-0.9, 2.9, N + 1.5), (1.6, 0.05), 0.7, m["curtain"], ridge="z", solid=False)
    b.hit((-2.6, 2.2, N + 1.3), (8.6, 2.6, 0.3))
    # the floor's old court lines, the piano, the co-op's boxes
    for x, z, sx, s in ((-3.0, -7.6, 8.0, 0.06), (-3.0, 5.4, 8.0, 0.06), (-7.0, -1.1, 0.06, 13.0), (1.0, -1.1, 0.06, 13.0), (-3.0, -1.1, 8.0, 0.06)):
        b.box((x, 0.043, z), (sx, 0.012, s), m["line_paint"])
    b.box((-5.0, 0.62, -9.9), (1.5, 1.24, 0.65), m["timber"], solid=True)
    b.box((-5.0, 0.74, -9.45), (1.3, 0.06, 0.35), m["plaster"])
    b.box((-5.0, 0.25, -8.9), (0.9, 0.5, 0.4), m["wood"])
    table(b, 1.9, 1.6, 0.8, 7.2, m)                                              # along the yard windows
    for i, z in enumerate((-1.4, -0.7, 0.1, 0.8, 2.3, 3.0, 3.8, 4.6)):
        b.box((1.9 + 0.04 * (i % 3), 0.9, z), (0.6, 0.3, 0.46), m["crate"])
        b.box((1.9 + 0.04 * (i % 3), 1.06, z), (0.5, 0.1, 0.38), m[("greens", "roots", "greens", "curtain")[i % 4]])
    b.box((1.9, 0.95, 1.55), (0.35, 0.4, 0.35), m["steel"])                      # the scale
    for x, z, n in ((-5.9, -3.6, 3), (-2.2, -4.6, 2), (-5.2, 2.9, 3)):
        table(b, x, z, 1.8, 0.8, m)
        for i in range(n):
            chair(b, x - 0.6 + 0.6 * i, z + 0.65, "n", m)
        chair(b, x - 0.1, z - 0.65, "s", m)
    b.box((lx + 0.1, 1.6, 12.2), (0.05, 0.9, 0.9), m["crate"])                  # the notice board
    b.box((lx + 0.14, 1.7, 12.1), (0.03, 0.35, 0.28), m["sign_panel"])

    # --- the yard: beds, picnic tables, the old bell, the cart, a fence with the gate left open ---
    for x, z, sx, s in ((10.7, 5.6, 4.0, 1.3), (11.3, 8.2, 2.8, 1.3), (10.4, 11.0, 3.4, 1.7)):
        b.box((x, 0.2, z), (sx, 0.4, s), m["wood"], solid=True)
        b.box((x, 0.41, z), (sx - 0.16, 0.04, s - 0.16), m["earth"])
        n = int(sx / 0.6)
        for i in range(n):
            b.seen.lathe(bl((x - sx / 2 + 0.45 + i * 0.6, 0, z))[:2], [(0.42, 0.2), (0.6, 0.26), (0.78, 0.0)], 5, m["greens"], turn=20)
    for x, z in ((6.0, -1.0), (10.6, -0.4)):
        table(b, x, z, 2.0, 0.8, m, leg="wood")
        for s in (-1, 1):
            b.box((x, 0.44, z + s * 0.75), (2.0, 0.06, 0.28), m["wood"])
            b.hit((x, 0.22, z + s * 0.75), (2.0, 0.44, 0.28))
    # the bell of the church that was here before, on a timber frame
    for s in (-1, 1):
        b.beam((1.9 + s * 0.75, 0.0, 15.3), (1.9 + s * 0.5, 2.3, 15.3), 0.16, 0.16, m["timber"])
    b.box((1.9, 2.35, 15.3), (1.5, 0.18, 0.2), m["timber"])
    b.box((1.9, 0.06, 15.3), (2.2, 0.12, 0.9), m["stone"])
    b.seen.lathe(bl((1.9, 0, 15.3))[:2], [(1.45, 0.4), (1.62, 0.3), (2.0, 0.24), (2.2, 0.1)], 10, m["bell"])
    b.hit((1.9, 1.2, 15.3), (1.7, 2.4, 0.3))
    # the hand cart
    b.box((8.6, 0.62, 3.2), (1.7, 0.08, 1.0), m["crate"], solid=True)
    for s in (-1, 1):
        b.box((8.6, 0.8, 3.2 + s * 0.48), (1.7, 0.3, 0.05), m["crate"])
        b.seen.disc(bl((8.5, 0.42, 3.2 + s * 0.6)), 0.42, 0.06, m["iron"], axis="y", sides=10)
        b.beam((7.8, 0.62, 3.2 + s * 0.35), (6.9, 0.2, 3.2 + s * 0.3), 0.05, 0.05, m["wood"])
    b.box((8.8, 0.82, 3.1), (0.6, 0.3, 0.46), m["crate"])
    # the fence: boards along the east and the street, none by the walk
    def fence(p, q):
        n = max(1, round(math.dist(p, q) / 2.2))
        for i in range(n + 1):
            x, z = p[0] + (q[0] - p[0]) * i / n, p[1] + (q[1] - p[1]) * i / n
            b.box((x, 0.45, z), (0.12, 1.3, 0.12), m["timber"])
        for y in (0.4, 0.85):
            b.beam((p[0], y, p[1]), (q[0], y, q[1]), 0.05, 0.18, m["timber"])
        b.beam((p[0], 0.5, p[1]), (q[0], 0.5, q[1]), 0.12, 1.0, m["timber"], solid=True, seen=False)
    fence((14.52, -15.0), (14.52, 18.4))
    fence((14.52, 18.4), (7.4, 18.4))
    fence((5.0, 18.4), (-3.2, 18.4))
    fence((7.4, 18.4), (7.9, 16.3))                                              # the gate, swung in
    # the board out on the street, the bins behind, the oil tank
    b.box((-9.8, 1.45, 17.6), (1.9, 1.1, 0.1), m["sign_panel"])
    b.box((-9.8, 2.06, 17.6), (2.2, 0.12, 0.3), m["shingle"])
    for x in (-10.8, -8.8):
        b.box((x, 0.95, 17.6), (0.12, 2.1, 0.14), m["timber"], solid=True)
    for x, z in ((4.4, -15.2), (5.4, -15.1)):
        b.box((x, 0.55, z), (0.8, 1.1, 0.8), m["bin"], solid=True)
        b.box((x, 1.13, z + 0.03), (0.86, 0.08, 0.88), m["iron"])
    b.seen.disc(bl((-3.0, 1.0, -15.9)), 0.55, 1.8, m["steel"], axis="x", sides=10)
    for x in (-3.6, -2.4):
        b.box((x, 0.3, -15.9), (0.12, 0.6, 0.8), m["iron"])
    b.hit((-3.0, 0.8, -15.9), (1.8, 1.6, 1.1))

    notes = ("Oxgate north side: the Mill Street church hall and its yard, a lot of about 30 x 38 m. A parish hall of "
             "1926: brown brick to the sills, stucco and dark timber over, one green shingle roof (8.5 m) whose west slope "
             "runs on over a low aisle and whose front gable is clipped. Step-free 1.8 m doors in a timber porch on Mill "
             "Street, left of the big window. Walkable inside: lobby, hall open to its trusses, stage (0.9 m, up a flight), "
             "washroom, chair store, kitchen with a hatch and its own yard door. The co-op's vegetable boxes, beds and hand "
             "cart; the bell of an older church on a frame. Blank sign boards (sign_panel).")
    finish(b, notes, (("front", 32, 16), ("back", 146, 20)), (0.0, 3.0, 0.0))


if __name__ == "__main__":
    build()
