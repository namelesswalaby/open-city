"""The second half of art/lib/oc_college.py: from what a script asked for to the faces that are seen, their paint,
their shade and the file. See there."""
import json
import math
import os

import bmesh
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import tessellate_polygon

import oc_build as oc
import oc_painter as op
import oc_college as cl

UP = cl.UP
C = cl.CELL


# ------------------------------------------------------------------------------------- the air
class Air:
    """Which 10 cm cells the outside air reaches."""

    def __init__(self, lo, hi):
        self.lo = np.array(lo) - 0.6
        self.n = np.ceil((np.array(hi) + 0.6 - self.lo) / C).astype(int)
        self.full = np.zeros(self.n, bool)
        self.axes = [self.lo[i] + (np.arange(self.n[i]) + 0.5) * C for i in range(3)]

    def block(self, x0, x1, y0, y1, z0, z1, e=0.03):
        s = []
        for i, (a, b) in enumerate(((x0, x1), (y0, y1), (z0, z1))):
            p = int(math.ceil((a - e - self.lo[i]) / C - 0.5))
            q = int(math.floor((b + e - self.lo[i]) / C - 0.5)) + 1
            s.append(slice(max(0, p), max(0, q)))
        self.full[tuple(s)] = True

    def shape(self, polys):
        """Any closed shape: up each column, in and out through its faces."""
        P = np.concatenate(polys)
        lo, hi = P.min(axis=0), P.max(axis=0)
        s = [slice(max(0, int((lo[i] - self.lo[i]) / C)), int((hi[i] - self.lo[i]) / C) + 1) for i in range(3)]
        X, Z = np.meshgrid(self.axes[0][s[0]], self.axes[2][s[2]], indexing="ij")
        Y = self.axes[1][s[1]]
        odd = np.zeros((X.shape[0], len(Y), X.shape[1]), bool)
        for p in polys:
            n = normal(p)
            if abs(n[1]) < 1e-4:
                continue
            inside = np.zeros(X.shape, bool)
            for a, b in zip(p, np.roll(p, -1, axis=0)):
                if a[2] != b[2]:
                    inside ^= ((a[2] > Z) != (b[2] > Z)) & (X < (b[0] - a[0]) * (Z - a[2]) / (b[2] - a[2]) + a[0])
            h = p[0][1] - (n[0] * (X - p[0][0]) + n[2] * (Z - p[0][2])) / n[1]
            odd ^= (inside[:, None, :] & (Y[None, :, None] > h[:, None, :]))
        self.full[tuple(s)] |= odd

    def flood(self):
        free = ~self.full
        r = np.zeros_like(free)
        for ax in range(3):
            v, f = np.moveaxis(r, ax, 0), np.moveaxis(free, ax, 0)
            v[0], v[-1] = f[0], f[-1]
        was = -1
        while True:
            for ax in (0, 2, 1):
                v, f = np.moveaxis(r, ax, 0), np.moveaxis(free, ax, 0)
                for i in range(1, len(v)):
                    v[i] |= v[i - 1] & f[i]
                for i in range(len(v) - 2, -1, -1):
                    v[i] |= v[i + 1] & f[i]
            now = int(r.sum())
            if now == was:
                break
            was = now
        self.air = r

    def at(self, P):
        i = np.floor((P - self.lo) / C).astype(int)
        out = np.any((i < 0) | (i >= self.n), axis=-1)
        i = np.clip(i, 0, self.n - 1)
        return self.air[i[..., 0], i[..., 1], i[..., 2]] | out

    def seen(self, o, du, dv, n):
        """A grid over a rectangle: which of its patches have air in front."""
        nu = int(np.clip(math.ceil(np.linalg.norm(du) / C), 2, 500))
        nv = int(np.clip(math.ceil(np.linalg.norm(dv) / C), 2, 500))
        a, b = (np.arange(nu) + 0.5) / nu, (np.arange(nv) + 0.5) / nv
        P = o + du * a[:, None, None] + dv * b[None, :, None]
        return self.at(P + n * 0.09) | self.at(P + n * 0.16)


def normal(p):
    n = np.zeros(3)
    for a, b in zip(p, np.roll(p, -1, axis=0)):
        n += np.cross(a, b)
    return n / (np.linalg.norm(n) or 1)


def frame(n, p):
    """The way a face is painted: u to the right as it is looked at, v up it; a flat one along its longer side."""
    if abs(n[1]) > 0.985:
        d = np.ptp(p, axis=0)
        u = np.array([0.0, 0.0, 1.0]) if d[2] > d[0] else np.array([1.0, 0.0, 0.0])
        if n[1] < 0:
            u = -u
        u = u - n * (u @ n)                                             # (a roof that falls a little is not quite level)
        u /= np.linalg.norm(u)
    else:
        u = np.cross(UP, n)
        u /= np.linalg.norm(u)
    return u, np.cross(n, u)


# ------------------------------------------------------------------------------------- cutting a wall round its openings
def cut(x0, x1, y0, y1, rects):
    """[(x0, x1, y0, y1, what)], what None for plain wall, "hole" for an opening. Rows first, then columns."""
    e = 1e-4
    if x1 - x0 < e or y1 - y0 < e:
        return []
    rs = [r for r in rects if r[0] < x1 - e and r[1] > x0 + e and r[2] < y1 - e and r[3] > y0 + e]
    if not rs:
        return [(x0, x1, y0, y1, None)]
    if len(rs) == 1:
        r = rs[0]
        if r[0] <= x0 + e and r[1] >= x1 - e and r[2] <= y0 + e and r[3] >= y1 - e:
            return [(x0, x1, y0, y1, "hole" if r[4] is None else r[4])]
    for a, lo, hi in ((2, y0, y1), (0, x0, x1)):
        marks = sorted({min(max(v, lo), hi) for r in rs for v in r[a:a + 2]} | {lo, hi})
        good = [m for m in marks if not any(r[a] < m - e and r[a + 1] > m + e for r in rs)]
        keep = [good[0]] + [m for p, m in zip(good, good[1:]) if m - p > e]
        # leave out a cut between two plain strips
        if len(keep) > 2:
            out = []
            for p, q in zip(keep, keep[1:]):
                out += cut(x0, x1, p, q, rs) if a == 2 else cut(p, q, y0, y1, rs)
            return out
    raise ValueError("openings that overlap: %s" % [tuple(round(v, 2) for v in r[:4]) for r in rs])


def rect(along, at, s, u0, u1, y0, y1):
    """The corners of a wall's rectangle as it is looked at: bottom left, bottom right, top right, top left."""
    if (along == "x") == (s < 0):
        u0, u1 = u1, u0
    p = (lambda u, y: (u, y, at)) if along == "x" else (lambda u, y: (at, y, u))
    return np.array([p(u0, y0), p(u1, y0), p(u1, y1), p(u0, y1)], float)


# ------------------------------------------------------------------------------------- everything asked for, as faces
def gather(b):
    """(corners, role or paint, foot) for every face, before any is thrown away; and the shapes that stop the air."""
    bm = b.seen.bm
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    names = [m.name.split(".")[0] for m in b.seen.slots]
    bm.verts.ensure_lookup_table()
    seen, islands = set(), []
    for f in bm.faces:
        if f in seen:
            continue
        stack, isle = [f], []
        seen.add(f)
        while stack:
            g = stack.pop()
            isle.append(g)
            for e in g.edges:
                for h in e.link_faces:
                    if h not in seen:
                        seen.add(h)
                        stack.append(h)
        islands.append(isle)
    faces, solids = [], []
    for isle in islands:
        polys = [np.array([(v.co.x, v.co.z, -v.co.y) for v in f.verts]) for f in isle]
        P = np.concatenate(polys)
        lo, hi = P.min(axis=0), P.max(axis=0)
        square = len(isle) == 6 and all(np.abs(normal(p)).max() > 0.9999 for p in polys)
        if square:
            solids.append((lo[0], hi[0], lo[1], hi[1], lo[2], hi[2]))
        elif (hi - lo).min() > 0.15:
            solids.append(polys)
        for f, p in zip(isle, polys):
            faces.append((p, names[f.material_index], lo[1]))
    return faces, solids


def convex(p, n):
    k = len(p)
    return all(np.dot(np.cross(p[(i + 1) % k] - p[i], p[(i + 2) % k] - p[(i + 1) % k]), n) > -1e-6 for i in range(k))


PLAIN = {"door_in": "room door", "door_out": "glazed door", "door": "door wood", "plaster": "plaster wall", "buff_brick": "buff brick wall", "buff_dark": "dark brick wall",
         "brick_new": "newer brick wall", "roof": "flat roof", "lino": "lino floor", "carpet": "carpet floor", "terrazzo": "terrazzo floor", "treads": "fire stair treads"}


def called(key, taken):
    """A piece's name on the guide, in plain words; those of one kind are told apart by a letter."""
    if isinstance(key, str):
        return PLAIN.get(key, key.replace("_", " "))
    if key[0] in ("window", "window_in"):
        kind = {"room": "bedroom window", "hall": "window", "shop": "shop window", "stair": "stair window"}.get(key[6] if len(key) > 7 else "", "window")
        name = "%s %dx%d panes" % (kind + (" from inside" if key[0] == "window_in" else ""), key[3] + 1, key[4] + 1)
    else:
        words = [k for k in key[1:] if isinstance(k, str) and k != "long"]
        name = "%s on %s" % ("lintel" if key[0] == "head" else "panel under window" if key[0] == "under" and len(words) > 1 and key[-1] is None else "sill",
                             words[0].replace("_", " "))
    n = taken[name] = taken.get(name, 0) + 1
    return "%s %s" % (name, "ABCDEFGHIJKLMNOPQRSTUVWXYZ"[n - 1] if n < 27 else n)


class Paints:
    """What each face asks for, then the sheets, then where each piece landed."""

    def __init__(self, b):
        self.b, self.asked, self.got = b, {}, {}

    def ask(self, sheet, key, mw, mh, fn, wrap=False):
        self.asked.setdefault((sheet, key), [mw, mh, fn, wrap, 0])[4] += 1

    def paint(self, path):
        out = {}
        for name, (w, h, px) in self.b.sizes.items():
            want = [(k[1], v) for k, v in self.asked.items() if k[0] == name]
            want.sort(key=lambda t: (not t[1][3], -t[1][1], str(t[0])))
            if os.environ.get("OC_PIECES"):
                for key, v in want:
                    print("OC_PIECE", name, key if not v[3] else "STRIP " + str(key), round(v[0], 2), round(v[1], 2), "x%d" % v[4])
            tall, scale = h, 1.0

            def lay(ss):
                t, taken = op.Sheet(w, tall, ss=ss, seed=self.b.seed), {}
                for key, (mw, mh, fn, wrap, n) in want:
                    if wrap:
                        r = t.place(w, max(8, round(mh * px * cl.FINE.get(key, 1.0) * min(1.0, scale * 1.1))), w / (40.0 * cl.FINE.get(key, 1.0)), mh, wrap=True, name=called(key, taken))
                    else:
                        r = t.place(max(6, min(w - 16, round(mw * px * scale))), max(6, round(mh * px * scale)), mw, mh, name=called(key, taken))
                    self.got[(name, key)] = r
                return t
            while True:                                                 # as fine as fits; under 33 dots a metre a taller sheet is better
                try:
                    lay(1).pack()
                    break
                except ValueError:
                    scale *= 0.95
                    if px * scale < 33 and tall < h * 1.25:
                        tall, scale = int(h * 1.25), 1.0
                    elif scale < 0.35:
                        raise ValueError("%s: too much for one sheet" % name)
            s = lay(4)
            for key, (mw, mh, fn, wrap, n) in want:
                fn(self.got[(name, key)])
            print("OC_SHEET %s: %d x %d, %d pieces at %.0f pixels a metre" % (name, w, tall, len(want), px * scale))
            s.save(path[name])
            out[name] = s
        return out


def clip(p, axis, lo, hi):
    """A convex outline between two heights along an axis."""
    for a, d in ((axis, lo), (-axis, -hi)):
        out = []
        for s, t in zip(p, np.roll(p, -1, axis=0)):
            x, y = s @ a - d, t @ a - d
            if x >= -1e-7:
                out.append(s)
            if (x > 1e-7 and y < -1e-7) or (x < -1e-7 and y > 1e-7):
                out.append(s + (t - s) * x / (x - y))
        p = np.array(out)
        if len(p) < 3:
            return None
    return p


def leaks(b, air, boxes, todo, kept, rays=60000):
    """Looks about from places a body can be: is there a face that was thrown away and is missed? Prints OC_LEAK for each kind."""
    def tree(polys):
        co, tris = [], []
        for p in polys:
            m = len(co)
            co += [Vector(q) for q in p]
            tris += [tuple(m + i for i in t) for t in tessellate_polygon([[Vector(q) for q in p]])]
        return BVHTree.FromPolygons(co, tris)
    # (what the scripts themselves leave out is not a loss)
    whole = [(p, role) for p, role, foot, what in todo if role.rstrip("!") not in ("none", "lamp", "door") and not (normal(p)[1] < -0.9 and p[:, 1].max() < 1.2)]
    at = np.concatenate([np.full(len(p) - 2, i) for i, (p, _) in enumerate(whole)])
    a, c = tree([p for p, _ in whole]), tree([k[0] for k in kept])
    rng = np.random.default_rng(3)
    cells = np.argwhere(air.air)
    mid = air.lo + (cells + 0.5) * C
    low = np.zeros(len(mid), bool)
    for r in b.indoors:
        low |= (mid[:, 0] > r[0]) & (mid[:, 0] < r[1]) & (mid[:, 2] > r[2]) & (mid[:, 2] < r[3]) & (mid[:, 1] > r[4] + 0.2) & (mid[:, 1] < r[5])
    out = (~low) & (mid[:, 1] > 0.3) & (mid[:, 1] < 3.0)
    lost = {}
    for group, n in ((mid[low], rays), (mid[out], rays // 3)):
        if not len(group):
            continue
        q = group[rng.integers(0, len(group), n)] + rng.uniform(-0.03, 0.03, (n, 3))
        d = rng.normal(size=(n, 3))
        d /= np.linalg.norm(d, axis=1)[:, None]
        for o, e in zip(q, d):
            hit, no, i, far = a.ray_cast(Vector(o), Vector(e))
            if hit is None or far < 0.05 or no.dot(Vector(e)) > -0.05:
                continue
            near = c.ray_cast(Vector(o), Vector(e), far + 0.06)[0]
            if near is None:
                role = whole[int(at[i])][1]
                lost.setdefault(role, []).append(([round(float(x), 2) for x in hit], [round(float(x), 1) for x in o]))
    for role, l in sorted(lost.items(), key=lambda t: -len(t[1])):
        print("OC_LEAK", role, len(l), *l[:3])


def bare(boxes, o, u, v, n, w, h):
    """Is there a place on this narrow face with nothing hard against it?"""
    x, y = (np.arange(0.015, d, 0.03) if d < 0.45 else np.linspace(0.05, d - 0.05, max(3, int(d / 0.2))) for d in (w, h))
    q = (o + n * 0.02)[None, None] + u * x[:, None, None] + v * y[None, :, None]
    q = q.reshape(-1, 1, 3)
    held = np.all((q > boxes[None, :, (0, 2, 4)]) & (q < boxes[None, :, (1, 3, 5)]), axis=2).any(axis=1)
    return not held.all()


def run(b, notes, middle, shots, zoom):
    faces, solids = gather(b)
    ends = np.concatenate([f[0] for f in faces] + [np.array([[s[0], s[2], s[4]], [s[1], s[3], s[5]]]) for s in b.stops])
    air = Air(ends.min(axis=0), ends.max(axis=0))
    for s in b.stops:
        air.block(*s)
    for s in solids:
        if isinstance(s, tuple):
            air.block(*s)
        else:
            air.shape(s)
    air.flood()
    boxes = np.array([s[:6] for s in b.stops] + [s[:6] for s in solids if isinstance(s, tuple)], float)

    # the walls, cut round the openings that show
    todo = [(p, role, foot, None) for p, role, foot in faces + b.extra]
    walls = []                                                         # a room's wall stands on its own floor, not on the building's
    for along, at, s, u0, u1, y0, y1, role, rects in b.planes:
        mine = {f[4] for f in b.levels for g in ((f[:4] if along == "x" else (*f[2:4], *f[:2])),) if min(u1, g[1]) - max(u0, g[0]) > 0.5 and g[2] - 0.4 < at < g[3] + 0.4}
        cuts = [y0, y1]
        if role == "plaster":
            um = (u0 + u1) / 2
            x, z = (um, at + s * 0.12) if along == "x" else (at + s * 0.12, um)
            mine |= {r[5] for r in b.indoors if r[0] < x < r[1] and r[2] < z < r[3] and y1 - 1.6 < r[5] < y1 - 0.2}      # over the ceiling it is a parapet
            cuts = [y0] + [y for y in sorted(mine) if y0 + 0.05 < y < y1 - (0.2 if y in {r[5] for r in b.indoors} else 1.0)] + [y1]
        walls += [(along, at, s, u0, u1, a, c - (0.02 if c < y1 else 0.0), role, [r for r in rects if r[2] < c - 0.01 and r[3] > a + 0.01]) for a, c in zip(cuts, cuts[1:])]
    pieces = []                                                        # a wall that is out of doors here and in a room there
    for w in walls:
        along, at, s, u0, u1, y0, y1, role, rects = w
        us, ys = b.breaks.get((along, round(at, 2)), ((), ()))
        us, ys = [u0] + [x for x in us if u0 + 0.01 < x < u1 - 0.01] + [u1], [y0] + [x for x in ys if y0 + 0.01 < x < y1 - 0.01] + [y1]
        pieces += [(along, at, s, a, c, d, e, role, [r for r in rects if r[0] < c - 0.01 and r[1] > a + 0.01 and r[2] < e - 0.01 and r[3] > d + 0.01])
                   for a, c in zip(us, us[1:]) for d, e in zip(ys, ys[1:])]
    for along, at, s, u0, u1, y0, y1, role, rects in pieces:
        if (along, round(at, 2)) in b.outside:
            role += "!"
        keep = []
        for r in rects:
            if r[4] is not None and r[4][0] in ("window_in", "role"):
                q = rect(along, at, s, *r[:4])
                if not air.seen(q[0], q[1] - q[0], q[3] - q[0], normal(q)).any():
                    continue
            r = (max(r[0], u0), min(r[1], u1), max(r[2], y0), min(r[3], y1), r[4])
            if r[4] is not None and r[4][0] in ("under", "head", "window_in"):      # laid on the wall, so the wall need not be cut for it
                if r[1] - r[0] > 0.01 and r[3] - r[2] > 0.01:
                    todo.append((rect(along, at + s * 0.012, s, *r[:4]), role, y0, r[4]))
                continue
            keep.append(r)
        for a0, a1, h0, h1, what in cut(u0, u1, y0, y1, keep):
            if what != "hole":
                todo.append((rect(along, at, s, a0, a1, h0, h1), role, y0, what))
    for along, at, u0, u1, y, way, thick, role in b.flats:
        x0, x1, z0, z1 = (u0, u1, at - thick / 2, at + thick / 2) if along == "x" else (at - thick / 2, at + thick / 2, u0, u1)
        q = [(x0, y, z1), (x1, y, z1), (x1, y, z0), (x0, y, z0)]
        todo.append((np.array(q if way > 0 else q[::-1], float), role, y, None))

    whole, todo = todo, []                                             # a floor that is a ceiling indoors and a soffit out of doors
    for p, role, foot, what in whole:
        for r in [r for r in b.indoors if r[4] < p[:, 1].mean() - 0.12 < r[5]] if role in b.soffits and normal(p)[1] < -0.99 else []:
            X, Z = np.array([1.0, 0, 0]), np.array([0, 0, 1.0])
            lo, hi = p.min(axis=0) - 1, p.max(axis=0) + 1
            mid_ = clip(p, X, r[0], r[1]) if r[0] < hi[0] - 1 and r[1] > lo[0] + 1 else None
            room = clip(mid_, Z, r[2], r[3]) if mid_ is not None else None
            if room is None or np.ptp(room[:, 0]) < 0.05 or np.ptp(room[:, 2]) < 0.05:
                continue
            for q in (clip(p, X, lo[0], r[0]), clip(p, X, r[1], hi[0]), clip(mid_, Z, lo[2], r[2]), clip(mid_, Z, r[3], hi[2])):
                if q is not None and min(np.ptp(q[:, 0]), np.ptp(q[:, 2])) > 0.02:
                    todo.append((q, role, foot, what))
            p = room
        todo.append((p, role, foot, what))
    kept, dropped, twins = [], 0, set()
    for p, role, foot, what in todo:
        n = normal(p)
        shown, role = role.endswith("!"), role.rstrip("!")             # (kept with the outside, though a room sees it as well)
        if (n[1] < -0.9 and p[:, 1].max() < 1.2) or (abs(n[1]) < 0.2 and p[:, 1].max() < 0.05 and p[:, 1].min() > -0.4) or p[:, 1].max() < -0.05:   # (a plinth stays: the land may fall)
            dropped += 1
            continue
        if (role == "lamp" and n[1] > -0.9 and np.ptp(p[:, 1]) < 0.12) or (role == "door" and abs(n[1]) > 0.9 and np.ptp(p, axis=0).min() < 0.07):
            dropped += 1                                               # a lamp's rim, the top of a door
            continue
        if role == "none" or (role == "door" and min(np.ptp(p, axis=0).max(), np.ptp(p[:, [0, 2]], axis=0).max()) < 0.07):
            continue                                                   # left out by the script; the edge of a door leaf
        if role.startswith("door_") and what is None:
            p = p - n * 0.018                                          # its two faces close up instead
        same = (tuple(sorted(map(tuple, np.round(p + 1e-4, 2) + 0.0))), tuple(np.round(n, 1)))
        if same in twins:
            continue
        twins.add(same)
        u, v = frame(n, p)
        a, c = p @ u, p @ v
        o, w, h = p[0] + u * (a.min() - a[0]) + v * (c.min() - c[0]), np.ptp(a), np.ptp(c)
        if w < 0.004 or h < 0.004:
            continue
        if n[1] < -0.9 and w * h < 6.0 and min(w, h) > 0.3 and max(w, h) < 5.0 and not air.at(o + u * w / 2 + v * h / 2 + np.outer(np.arange(0.12, 1.2, 0.1), (0, -1, 0))).all():
            dropped += 1                                               # the underside of a desk, on any floor
            continue
        if min(w, h) < 0.45 and what is None and not bare(boxes, o, u, v, n, w, h):
            dropped += 1                                               # the end of a wall in another wall
            continue
        m = air.seen(o, u * w, v * h, n)
        if not m.any() and what is None and min(w, h) < 0.45 and max(w, h) > 0.5:   # a sliver beside a corner: the grid is too coarse for it
            e, g = (0.12, 0.0) if w < h else (0.0, 0.12)
            if air.seen(o - u * e - v * g, u * (w + 2 * e), v * (h + 2 * g), n).any():
                m = np.ones((1, 1), bool)
        if not m.any():
            dropped += 1
            continue
        i, j = np.nonzero(m)
        mid = o + u * w * (i.mean() + 0.5) / m.shape[0] + v * h * (j.mean() + 0.5) / m.shape[1]
        flat = len(p) == 4 and w * h - abs(np.dot(sum(np.cross(p[k] - p[0], p[k + 1] - p[0]) for k in (1, 2)), n)) / 2 < 1e-4
        if flat and what is None:                                      # only as much of it as shows
            i0, i1, j0, j1 = i.min() / m.shape[0], (i.max() + 1) / m.shape[0], j.min() / m.shape[1], (j.max() + 1) / m.shape[1]
            i0, i1, j0, j1 = i0 - 0.12 / w, i1 + 0.12 / w, j0 - 0.12 / h, j1 + 0.12 / h      # (the grid's own coarseness)
            i0, i1, j0, j1 = 0 if i0 * w < 0.3 else i0, 1 if (1 - i1) * w < 0.3 else i1, 0 if j0 * h < 0.3 else j0, 1 if (1 - j1) * h < 0.3 else j1
            p = np.array([o + u * w * x + v * h * y for x, y in ((i0, j0), (i1, j0), (i1, j1), (i0, j1))])
        q = mid + n * 0.12
        inside = any(r[0] < q[0] < r[1] and r[2] < q[2] < r[3] and r[4] < q[1] < r[5] for r in b.indoors)
        if role == "plaster" and what is None and not inside:
            role = "concrete" if "concrete" in b.paint else b.bare
        kept.append((p, n, u, v, role, foot, what, "inside" if inside and not shown and role not in cl.OUTDOORS else "painted"))

    leaks(b, air, boxes, todo, kept)

    # what is asked of the sheets
    P = Paints(b)
    turn = {}
    asks = []
    for p, n, u, v, role, foot, what, sheet in kept:
        flip = False
        mat = sheet
        if what is not None and what[0] not in ("role", "shutter"):
            w, h = np.ptp(p @ u), np.ptp(p @ v)
            sort = what[0]
            if sort in ("window", "window_in"):
                key = (sort, round(w / 0.3), round(h / 0.3)) + tuple(what[1:5])
                asks.append([p, n, u, v, foot, sheet, "glass" if sort == "window" and sheet == "painted" else mat, ("w", key, 0, w, h, what), False])
                continue
            wall = b.paint[what[1]][2] if what[1] in b.paint else (lambda r: r.fill(b.colours["buff_brick"]))
            col = lambda x: b.colours.get(x, x) if x else None
            if sort == "under":
                key = (sort, round(w / 0.4), round(h / 0.3), what[1], what[2], what[3])
                fn = (lambda r, wall=wall, what=what: cl.paint_under(r, wall, col(what[2]), col(what[3]), what[4]))
            else:
                key = (sort, round(w / 0.4), what[1], what[2])
                fn = (lambda r, wall=wall, what=what: cl.paint_head(r, wall, col(what[2])))
            if w > 3.2:                                                 # a long sill is one piece laid again and again
                key, w = (sort, "long", round(h, 1)) + key[-2:], 3.0
            P.ask(sheet, key, w, h, fn)
            asks.append([p, n, u, v, foot, sheet, mat, ("p", key), False])
            continue
        if what is not None:
            role = what[1]
        if role.endswith("~"):
            role, flip = role[:-1], True
        if role == "lamp" and sheet == "inside":
            mat = "lamp"
        spec = b.paint.get(role) or cl.plain(b.colours.get(role, role if role.startswith("#") else "#8a8a8a"))
        if what is not None and what[0] == "shutter":
            spec = ("picture", 2.0, 2.0, lambda r, c=b.colours[what[1]]: cl.paint_shutter(r, c))
            role = what[1] + "_shutter"
        if spec[0] == "strip":
            high = cl.HIGH_IN.get(role, spec[1]) if sheet == "inside" else spec[1]
            P.ask(sheet, role, 0, high, spec[2], wrap=True)
            asks.append([p, n, u, v, foot, sheet, mat, ("s", role, high, spec[3]), False])
        else:
            P.ask(sheet, role, spec[1], spec[2], spec[3])
            if role.endswith("glass") and sheet == "painted":
                mat = "glass"
            asks.append([p, n, u, v, foot, sheet, mat, ({"grain": "g", "repeat": "r"}.get(spec[0], "p"), role), flip])
    seen = {}                                                           # windows of nearly one size share their pictures: the size most used is painted
    for a in asks:
        if a[7][0] == "w":
            seen.setdefault((a[5], a[7][1]), [0, a[7][3], a[7][4]])[0] += 1
    chief = {}
    for (sheet, key), (n, w, h) in sorted(seen.items(), key=lambda t: (-t[1][0], str(t[0]))):
        for other, (w2, h2) in [(c, seen[(sheet, c)][1:]) for (s2, _), c in list(chief.items()) if s2 == sheet]:
            if other[0] == key[0] and other[3:] == key[3:] and max(w / w2, w2 / w) < 1.32 and max(h / h2, h2 / h) < 1.2:
                chief[(sheet, key)] = other
                break
        else:
            chief[(sheet, key)] = key
    for a in asks:
        if a[7][0] == "w":
            key = chief[(a[5], a[7][1])]
            turn[(a[5], key)] = turn.get((a[5], key), -1) + 1
            a[7] = ("w", key, turn[(a[5], key)], *seen[(a[5], key)][1:], a[7][5])
    for a in asks:                                                      # as many painted lives as there are to share them
        k = a[7]
        if k[0] == "w":
            _, key, i, w, h, what = k
            many = turn[(a[5], key)] + 1
            lives = (2 if many > 5 else 1) if key[0] == "window_in" else min(4, 1 + many // 4) if many > 3 else 1
            v = (i * 5 + i // max(1, lives)) % lives
            f = cl.paint_window if key[0] == "window" else cl.paint_window_in
            c = b.colours.get(what[3], what[3])
            kind = what[4] if len(what) > 4 else ""
            P.ask(a[5], key + (v,), w, h, lambda r, what=what, v=v, key=key, f=f, c=c, kind=kind: f(r, what[1], what[2], c, v + 3 * (hash(key[1:3]) % 5), kind))
            a[7] = ("p", key + (v,))
    used = {k[1] for k in P.asked}
    lost = [k for k in b.paint if k not in used and k.rstrip("~") not in used and k not in b.known]
    if lost:
        print("OC_UNUSED paint nobody sees:", ", ".join(lost))         # a picture on the wrong side of its box, most likely
    png = {"painted": os.path.join(cl.ART, "data", b.name + "_sheet.png"), "inside": os.path.join(cl.ART, "data", b.name + "_inside_sheet.png")}
    sheets = P.paint(png)

    # faces onto the sheets
    had = {}
    rng = np.random.default_rng(b.seed + 1)
    skins = {k: op.Skin(sheets[k]) for k in sheets}
    for p, n, u, v, foot, sheet, mat, k, flip in asks:
        skin = skins[sheet]

        def lay(p, uv, who=(sheet, k[1] if isinstance(k[1], str) else k[1][0])):
            had[who] = had.get(who, 0) + len(p) - 2
            if len(p) > 4 and not convex(p, n):
                for t in tessellate_polygon([[Vector(q) for q in p]]):
                    if np.dot(np.cross(p[t[1]] - p[t[0]], p[t[2]] - p[t[0]]), n) < 0:
                        t = t[::-1]
                    lay(p[list(t)], uv)
                return
            for i in range(1, len(p) - 1, 2):
                q = [p[0], p[i], p[i + 1], p[min(i + 2, len(p) - 1)]]
                if k[0] == "p" and isinstance(k[1], tuple) and k[1][0] != "window":
                    skin.thin.add(len(skin.quads))
                skin.quad_uv(q, [uv(x) for x in q], role=mat)
        r = P.got[(sheet, k[1])]
        a, c = p @ u, p @ v
        if k[0] == "s":
            H, base = r.mh, k[3] == "base" and abs(n[1]) < 0.2
            t0, t1 = c.min(), c.max()
            rows = []
            if base:
                if t1 - foot <= H + 1e-4:
                    rows.append((t0, t1, t0 - foot, 1.0))
                else:                                                   # a taller wall: its foot as painted, then plain paint drawn out to the top
                    y = max(t0, foot + 2.2)
                    if y > t0 + 1e-4:
                        rows.append((t0, min(y, t1), t0 - foot, 1.0))
                    if y < t1 - 1e-4:
                        rows.append((y, t1, 2.05, min(1.0, 0.5 / (t1 - y))))
            else:
                s = (t0 % cl.COURSE)
                room = int((H - s - (t1 - t0)) / cl.COURSE + 1e-6)
                if room >= 0:
                    rows.append((t0, t1, s + cl.COURSE * int((math.sin(t0 * 12.9898) * 43758.5453) % 1 * (room + 1)), 1.0))
                else:
                    y = t0
                    while y < t1 - 1e-5:
                        hi = min(t1, y + H - s)
                        rows.append((y, hi, s, 1.0))
                        y, s = hi, 0.0
            pieces = [p] if len(p) <= 4 or convex(p, n) else [p[list(t)] if np.dot(np.cross(p[t[1]] - p[t[0]], p[t[2]] - p[t[0]]), n) > 0 else p[list(t)[::-1]]
                                                              for t in tessellate_polygon([[Vector(q) for q in p]])] if len(rows) > 1 else [p]
            for y0, y1, s, grow in rows:
                slide = op.BRICK * int((math.sin(y0 * 78.233 + n[0] * 3 + n[2] * 5) * 43758.5453) % 1 * 60)
                for piece in pieces:
                    q = clip(piece, v, y0, y1) if len(rows) > 1 else piece
                    if q is not None:
                        lay(q, lambda x, y0=y0, s=s, slide=slide, grow=grow: r.uv(x @ u + slide, (x @ v - y0) * grow + s, x @ u + slide, (x @ v - y0) * grow + s)[:2])
        else:
            a0, c0, w, h = a.min(), c.min(), np.ptp(a), np.ptp(c)
            if k[0] == "g":                                             # a grain keeps its size, runs the long way
                swap = h > w
                if swap:
                    w, h = h, w
                fw, fh = min(1.0, w / r.mw), min(1.0, h / r.mh)
                ox, oy = rng.uniform(0, 1 - fw), rng.uniform(0, 1 - fh)

                def uv(x, swap=swap):
                    s, t = (x @ u - a0), (x @ v - c0)
                    if swap:
                        s, t = t, s
                    s, t = (ox + s / w * fw) * r.mw, (oy + t / h * fh) * r.mh
                    return r.uv(s, t, s, t)[:2]
                lay(p, uv)
            elif k[0] == "r" or (isinstance(k[1], tuple) and k[1][1] == "long"):   # the same picture side by side
                m = max(1, round(w / r.mw))
                for i in range(m):
                    e0, e1 = a0 + w * i / m, a0 + w * (i + 1) / m
                    q = clip(p, u, e0, e1)
                    lay(q, lambda x, e0=e0: (lambda s, t: r.uv(s, t, s, t)[:2])((x @ u - e0) / (w / m) * r.mw, (x @ v - c0) / h * r.mh))
            else:
                lay(p, lambda x: (lambda s, t: r.uv(s, t, s, t)[:2])(((x @ u - a0) / w if not flip else 1 - (x @ u - a0) / w) * r.mw, (x @ v - c0) / h * r.mh))

    if os.environ.get("OC_THIN"):
        for p, n, u, v, foot, sheet, mat, k, flip in asks:
            w, h = np.ptp(p @ u), np.ptp(p @ v)
            print("OC_FACE", sheet, k[1] if isinstance(k[1], str) else k[1][0], "%.2f %.2f" % (w, h), "at", *["%.1f" % x for x in p.mean(axis=0)], "facing", *["%.0f" % x for x in n])
    if os.environ.get("OC_PIECES"):
        for who, t in sorted(had.items(), key=lambda t: -t[1]):
            print("OC_SPENT", *who, t)
    b.seen.bm.free()
    bpy.data.objects.remove(b.seen.obj)
    b.solid.finish()
    b.solid.obj.data.materials.clear()
    for m in list(bpy.data.materials):                                 # their names are wanted for the painted ones
        bpy.data.materials.remove(m)
    made = []
    for sheet, node in (("painted", b.name), ("inside", b.name + "_inside")):
        skin = skins[sheet]
        if not skin.quads:
            continue
        if sheet == "painted":
            skin.bake(rays=64)
        else:
            skin.bake(reach=2.4, rays=64, strength=0.48, inside=lambda q: 1.0)
        obj = skin.make(node, png[sheet])
        m = bmesh.new()
        m.from_mesh(obj.data)
        bmesh.ops.delete(m, geom=[f for f in m.faces if f.calc_area() < 1e-7], context="FACES")
        m.to_mesh(obj.data)
        m.free()
        made.append(obj)
        print("OC_NODE %s: %d triangles" % (node, len(obj.data.polygons)))
    rec = op.export_painted(b.name, cl.ROOT, notes)
    path = os.path.join(cl.ART, "data", b.name + ".json")
    P_ = np.concatenate([np.array([v.co for v in o.data.vertices]) for o in made])
    rec["size_m"] = [round(float(x), 3) for x in np.ptp(P_, axis=0)]
    rec["nodes"] = {o.name: {"triangles": len(o.data.polygons), "surfaces": len(o.data.materials)} for o in made}
    with open(path, "w", encoding="utf-8") as f:
        json.dump(rec, f, indent=2)
    print("OC_DROPPED %d faces nobody can see" % dropped)
    b.solid.obj.hide_render = True
    s = bpy.context.scene
    was = oc.bl if hasattr(oc, "bl") else None
    del was
    s.render.engine = "BLENDER_WORKBENCH"
    o = bpy.context.scene.display.shading
    keep = oc.preview

    size = [v * zoom for v in rec["size_m"]]
    # oc.preview sets the shading to role colours; draw with the image instead
    class T:
        pass
    real = bpy.ops.render.render

    def textured(**k):
        o.color_type = "TEXTURE"
        return real(**k)
    del keep
    preview(b.name, size, shots, (middle[0], -middle[2], middle[1]), textured)


def preview(name, size, shots, middle, render):
    s = bpy.context.scene
    s.display.shading.light = "STUDIO"
    s.render.resolution_x, s.render.resolution_y = 720, 540
    cam = bpy.data.objects.new("PreviewCam", bpy.data.cameras.new("PreviewCam"))
    cam.data.lens = 70
    s.collection.objects.link(cam)
    s.camera = cam
    mid, reach = Vector(middle), max(size) * 2.1
    for label, turn, lift in shots:
        a, e = math.radians(turn), math.radians(lift)
        cam.location = mid + Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))) * reach
        cam.rotation_euler = (mid - cam.location).to_track_quat("-Z", "Y").to_euler()
        s.render.filepath = os.path.join(cl.ART, "data", "%s_%s.png" % (name, label))
        render(write_still=True)
