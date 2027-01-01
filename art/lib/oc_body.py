"""A painted person: one smooth body on the game's nineteen joints, detail in one small image.

The body is described as soft solids (round limbs, a trunk whose width and depth follow a table, melted into each
other), and the mesh is rings cast on to them: few triangles, placed where a joint bends. Folds, seams and the face
are painted, and the paint is lit from above by the same solids, so shade sits where the form says it should.
Everything is numbers written here: no scan, no photograph, no download, nothing traced.

Game axes: +X the person's own left, +Y up, +Z the way they face; metres; feet on 0. Worked example: art/town_woman.py.
"""
import json
import math
import os
import struct
import zlib

import numpy as np

BONES = ["hips", "waist", "chest", "neck", "head",
         "collar_l", "upper_l", "fore_l", "hand_l", "thigh_l", "shin_l", "shoe_l",
         "collar_r", "upper_r", "fore_r", "hand_r", "thigh_r", "shin_r", "shoe_r"]


# ------------------------------------------------------------------ numbers
def V(*a):
    return np.array(a, float)


def unit(v):
    v = np.asarray(v, float)
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)


def ease(x, a, b):
    t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def smin(a, b, k):
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1)
    return b * (1 - h) + a * h - k * h * (1 - h)


def smax(a, b, k):
    return -smin(-a, -b, k)


class Table:
    """Rows of (y, value, value...): smooth between them (Catmull-Rom), read at any y."""
    def __init__(self, rows):
        r = np.array(sorted(rows), float)
        y, v = r[:, 0], r[:, 1:]
        n = len(y)
        m = np.zeros_like(v)
        for i in range(n):
            a, b = max(i - 1, 0), min(i + 1, n - 1)
            m[i] = (v[b] - v[a]) / (y[b] - y[a])
        self.y = np.linspace(y[0], y[-1], 600)
        i = np.clip(np.searchsorted(y, self.y, "right") - 1, 0, n - 2)
        h = (y[i + 1] - y[i])[:, None]
        t = ((self.y - y[i]) / (y[i + 1] - y[i]))[:, None]
        self.v = ((2 * t ** 3 - 3 * t ** 2 + 1) * v[i] + (t ** 3 - 2 * t ** 2 + t) * h * m[i]
                  + (-2 * t ** 3 + 3 * t ** 2) * v[i + 1] + (t ** 3 - t ** 2) * h * m[i + 1])

    def at(self, y):
        return [np.interp(y, self.y, self.v[:, k]) for k in range(self.v.shape[1])]


# ------------------------------------------------------------------ solids: distance, minus inside
def limb(p, a, b, ra, rb, flat=1.0, across=None):
    """A round limb from a to b. flat < 1 thins it along `across` (a hand, a wrist)."""
    a, b = V(*a), V(*b)
    ba = b - a
    pa = p - a
    t = np.clip(pa @ ba / (ba @ ba), 0, 1)
    q = pa - t[..., None] * ba
    if across is not None:
        n = unit(V(*across))
        q = q + (q @ n)[..., None] * n * (1 / flat - 1)
    return np.linalg.norm(q, axis=-1) - (ra * (1 - t) + rb * t)


class Pipe:
    """A limb as one smooth taper: rows of (x, y, z, radius) down its middle, curved through (Catmull-Rom). Limbs melted end
    to end swell at every join (a quarter of the melt); this has no joins."""
    def __init__(self, rows, n=4):
        self.q = np.array(curve(*[V(*r) for r in rows], n=n))

    def __call__(self, p):
        best, d2 = None, None
        for a, b in zip(self.q, self.q[1:]):
            v = b[:3] - a[:3]
            t = np.clip((p - a[:3]) @ v / (v @ v), 0, 1)
            d = np.linalg.norm(p - a[:3] - t[..., None] * v, axis=-1) - (a[3] + (b[3] - a[3]) * t)
            best = d if best is None else np.minimum(best, d)
        return best


def egg(p, c, r):
    r = V(*r)
    q = p - V(*c)
    k0 = np.linalg.norm(q / r, axis=-1)
    k1 = np.linalg.norm(q / (r * r), axis=-1)
    return k0 * (k0 - 1) / np.maximum(k1, 1e-6)


def trunk(p, table, cx=0.0, end=0.03):
    """A solid whose slice at each height is a rounded box: rows of (y, half width, front, back, squareness)."""
    y = p[..., 1]
    lo, hi = table.y[0], table.y[-1]
    a, zf, zb, n = table.at(np.clip(y, lo, hi))
    x = np.abs(p[..., 0] - cx)
    mid = (zf + zb) * 0.5
    dep = np.maximum((zf - zb) * 0.5, 1e-3)
    s = ((x / a) ** n + (np.abs(p[..., 2] - mid) / dep) ** n) ** (1 / n)
    d = (s - 1) * np.minimum(a, dep)
    over = np.maximum(lo - y, y - hi)
    return np.where(over > 0, np.maximum(d, 0) + over, d)


def gradient(f, p, e=0.0015):
    g = np.empty_like(p)
    for i in range(3):
        d = np.zeros(3)
        d[i] = e
        g[..., i] = f(p + d) - f(p - d)
    return g / (2 * e)


def cast(f, start, way, near=0.0, far=0.35, steps=90):
    """From inside, out along each ray, to the first place the surface is met."""
    start, way = np.broadcast_arrays(np.asarray(start, float), unit(way))
    t = np.full(start.shape[:-1], near)
    done = np.zeros(t.shape, bool)
    lo, hi = t.copy(), np.full(t.shape, far)
    for i in range(1, steps + 1):
        s = near + (far - near) * i / steps
        out = (f(start + way * s) > 0) & ~done
        hi[out], lo[out] = s, near + (far - near) * (i - 1) / steps
        done |= out
    lo[~done] = far
    for _ in range(18):
        m = (lo + hi) / 2
        o = f(start + way * m[..., None]) > 0
        hi, lo = np.where(o, m, hi), np.where(o, lo, m)
    return start + way * ((lo + hi) / 2)[..., None]


# ------------------------------------------------------------------ the mesh
class Body:
    """Welded points, triangles with their own place on the image, and up to four joints a point."""
    def __init__(self, width, height):
        self.W, self.H = width, height
        self.p, self.w, self.shell = [], [], []
        self.tris, self.uv, self.isle = [], [], []
        self.islands = {}

    def add(self, points, weights, shell):
        i = len(self.p)
        self.p += [np.asarray(q, float) for q in points]
        self.w += [dict(w) for w in weights]
        self.shell += [shell] * len(points)
        return list(range(i, len(self.p)))

    def island(self, name, x, y, w, h):
        self.islands[name] = (x, y, w, h)

    def tri(self, ids, uvs, isle):
        if len(set(ids)) == 3:
            x, y, w, h = self.islands[isle]
            self.tris.append(tuple(ids))
            self.uv.append([(x + u * w, y + v * h) for u, v in uvs])
            self.isle.append(isle)

    def sheet(self, ids, u, v, isle, closed=False, skip=()):
        """Rows of points joined to rows. u, v: 0 to 1 on the island, the same shape as ids (one column more if closed)."""
        for r in range(len(ids) - 1):
            n = len(ids[r])
            for c in range(n if closed else n - 1):
                if (r, c) in skip:
                    continue
                d = (c + 1) % n
                q = [ids[r][c], ids[r][d], ids[r + 1][d], ids[r + 1][c]]
                t = [(u[r][c], v[r][c]), (u[r][c + 1], v[r][c + 1]), (u[r + 1][c + 1], v[r + 1][c + 1]), (u[r + 1][c], v[r + 1][c])]
                a, b = self.p[q[0]] - self.p[q[2]], self.p[q[1]] - self.p[q[3]]
                order = ((0, 1, 2), (0, 2, 3)) if a @ a <= b @ b else ((0, 1, 3), (1, 2, 3))
                for o in order:
                    self.tri([q[i] for i in o], [t[i] for i in o], isle)

    def mirror(self, first_point, first_tri, keep=()):
        """The right side from the left. keep: points both sides share."""
        twin = {}
        for i in range(first_point, len(self.p)):
            if i in keep:
                twin[i] = i
        for i in range(first_point, len(self.p)):
            if i in twin:
                continue
            twin[i] = len(self.p)
            self.p.append(self.p[i] * V(-1, 1, 1))
            self.w.append({(k[:-2] + ("_r" if k.endswith("_l") else "_l") if k[-2:] in ("_l", "_r") else k): v for k, v in self.w[i].items()})
            self.shell.append(self.shell[i] + "'")
        for j in range(first_tri, len(self.tris)):
            t = self.tris[j]
            self.tris.append(tuple(twin.get(i, i) for i in (t[0], t[2], t[1])))
            u = self.uv[j]
            self.uv.append([u[0], u[2], u[1]])
            self.isle.append(self.isle[j])
        return twin

    def orient(self, first_tri=0):
        """Turn every connected piece from first_tri on the same way round, outside out."""
        edge = {}
        for j in range(first_tri, len(self.tris)):
            t = self.tris[j]
            for k in range(3):
                edge.setdefault(frozenset((t[k], t[(k + 1) % 3])), []).append(j)
        seen = set()

        def flip(j):
            t, u = self.tris[j], self.uv[j]
            self.tris[j], self.uv[j] = (t[0], t[2], t[1]), [u[0], u[2], u[1]]

        def runs(j, a, b):
            t = self.tris[j]
            return (a, b) in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0]))
        for s in range(first_tri, len(self.tris)):
            if s in seen:
                continue
            piece, todo = [], [s]
            seen.add(s)
            while todo:
                j = todo.pop()
                piece.append(j)
                t = self.tris[j]
                for k in range(3):
                    a, b = t[k], t[(k + 1) % 3]
                    for o in edge[frozenset((a, b))]:
                        if o not in seen:
                            seen.add(o)
                            if runs(o, a, b):
                                flip(o)
                            todo.append(o)
            q = np.array([[self.p[i] for i in self.tris[j]] for j in piece])
            m = q.reshape(-1, 3).mean(0)
            if np.einsum("ij,ij->i", q[:, 0] - m, np.cross(q[:, 1] - m, q[:, 2] - m)).sum() < 0:
                for j in piece:
                    flip(j)

    def cull(self, hidden):
        keep = [j for j, t in enumerate(self.tris) if not hidden(self.isle[j], np.array([self.p[i] for i in t]))]
        gone = len(self.tris) - len(keep)
        self.tris, self.uv, self.isle = [[a[j] for j in keep] for a in (self.tris, self.uv, self.isle)]
        return gone

    def arrays(self):
        self.P = np.array(self.p)
        self.T = np.array(self.tris)
        self.U = np.array(self.uv)
        self.N = self.normals(self.turned())
        return self

    def turned(self):
        """Which points are the edge of a cloth turned in under itself: a hem or a cuff."""
        return np.array([s.rstrip("'") in ("hem", "cuff") for s in self.shell])

    def normals(self, under=None):
        """One smooth normal a point, by the corner's angle. What is turned under (`under`, a flag a point) has no say in the normals of
        the cloth that shows, or every hem is lit as if it faced the ground."""
        P, T = self.P, self.T
        n = np.zeros_like(P)
        face = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]])
        face = unit(face)
        for k in range(3):
            a, b, c = P[T[:, k]], P[T[:, (k + 1) % 3]], P[T[:, (k + 2) % 3]]
            ang = np.arccos(np.clip((unit(b - a) * unit(c - a)).sum(1), -1, 1))
            if under is not None:
                ang = ang * np.where(under[T].any(1) & ~under[T[:, k]], 1e-6, 1)
            np.add.at(n, T[:, k], face * ang[:, None])
        return unit(n)

    # -------------------------------------------------------------- texels
    def texels(self, ss=2, grow=3):
        """For every texel an island covers: the point, normal and island under it. Edges are carried a few texels out."""
        W, H = self.W * ss, self.H * ss
        pos = np.zeros((H, W, 3))
        nor = np.zeros((H, W, 3))
        who = np.full((H, W), -1, int)
        names = list(self.islands)
        for t, u, isle in zip(self.T, self.U * ss, self.isle):
            if any(self.shell[i].endswith("'") for i in t):          # a mirrored side wears the first side's paint
                continue
            x0, y0 = np.floor(u.min(0)).astype(int) - 1
            x1, y1 = np.ceil(u.max(0)).astype(int) + 1
            x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, W), min(y1, H)
            if x1 <= x0 or y1 <= y0:
                continue
            gx, gy = np.meshgrid(np.arange(x0, x1) + 0.5, np.arange(y0, y1) + 0.5)
            (ax, ay), (bx, by), (cx, cy) = u
            det = (bx - ax) * (cy - ay) - (cx - ax) * (by - ay)
            if abs(det) < 1e-9:
                continue
            l1 = ((gx - ax) * (cy - ay) - (cx - ax) * (gy - ay)) / det
            l2 = ((bx - ax) * (gy - ay) - (gx - ax) * (by - ay)) / det
            l0 = 1 - l1 - l2
            m = (l0 >= -0.02) & (l1 >= -0.02) & (l2 >= -0.02)
            if not m.any():
                continue
            L = np.stack([l0[m], l1[m], l2[m]], 1)
            yy, xx = np.nonzero(m)
            pos[yy + y0, xx + x0] = L @ self.P[t]
            nor[yy + y0, xx + x0] = L @ self.N[t]
            who[yy + y0, xx + x0] = names.index(isle)
        for _ in range(grow * ss):
            empty = who < 0
            for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
                w2 = np.roll(who, (dy, dx), (0, 1))
                m = empty & (w2 >= 0) & (who < 0)
                who[m] = w2[m]
                pos[m] = np.roll(pos, (dy, dx), (0, 1))[m]
                nor[m] = np.roll(nor, (dy, dx), (0, 1))[m]
        return pos, unit(nor), who, names


# ------------------------------------------------------------------ paint
def rgb(h):
    h = h.lstrip("#")
    return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)])


class Coat:
    """Paint on a set of texels: colours laid over each other by masks."""
    def __init__(self, n, colour):
        self.c = np.tile(rgb(colour) if isinstance(colour, str) else colour, (n, 1)).astype(float)

    def lay(self, mask, colour, a=1.0):
        m = (np.clip(mask, 0, 1) * a)[:, None]
        self.c = self.c * (1 - m) + (rgb(colour) if isinstance(colour, str) else colour) * m

    def times(self, k):
        self.c = self.c * (k[:, None] if np.ndim(k) == 1 else k)

    def warm(self, k):
        """Shade by k (1 = none): light stays warm, shade goes brown, as on the painted buildings."""
        k = np.clip(k, 0.02, 1.6)[:, None]
        self.c = self.c * k ** np.array([0.90, 1.0, 1.08])


def stroke(x, y, pts, width, soft=None):
    """How much of a drawn line covers each (x, y): 1 on it. width may vary from end to end."""
    pts = [np.asarray(q, float) for q in pts]
    w = np.broadcast_to(width, len(pts))
    best = np.full(np.shape(x), 9.0)
    for a, b, wa, wb in zip(pts, pts[1:], w, w[1:]):
        d = b - a
        t = np.clip(((x - a[0]) * d[0] + (y - a[1]) * d[1]) / max(d @ d, 1e-12), 0, 1)
        best = np.minimum(best, np.hypot(x - a[0] - t * d[0], y - a[1] - t * d[1]) - (wa * (1 - t) + wb * t) / 2)
    s = soft if soft is not None else 0.0012
    return np.clip(0.5 - best / s, 0, 1)


def curve(*pts, n=8):
    """A smooth line through points."""
    p = np.array([pts[0]] + list(pts) + [pts[-1]], float)
    out = []
    for i in range(1, len(p) - 2):
        for t in np.linspace(0, 1, n, endpoint=False):
            a, b, c, d = p[i - 1:i + 3]
            out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3))
    return out + [p[-2]]


def oval(x, y, cx, cy, rx, ry, soft=0.3):
    return np.clip((1 - np.hypot((x - cx) / rx, (y - cy) / ry)) / soft + 0.5, 0, 1)


def noise(p, size, seed=0):
    """Soft lumps in space, about -1 to 1."""
    q = np.asarray(p, float) / size
    i = np.floor(q).astype(np.int64)
    f = q - i
    f = f * f * (3 - 2 * f)
    out = 0
    for c in range(8):
        o = np.array([c & 1, c >> 1 & 1, c >> 2 & 1])
        k = i + o
        h = (k[..., 0] * 374761393 + k[..., 1] * 668265263 + k[..., 2] * 2147483647 + seed * 974711) & 0xffffffff
        h = ((h ^ (h >> 13)) * 1274126177) & 0xffffffff
        out = out + (((h ^ (h >> 16)) & 0xffff) / 32767.5 - 1) * np.prod(np.where(o, f, 1 - f), axis=-1)
    return out


def folds(p, creases):
    """Cloth pushed in along each crease and out beside it, in metres. A crease: (points in space, width, depth)."""
    d = np.zeros(len(p))
    for pts, width, depth in creases:
        pts = np.array(pts, float)
        near = np.flatnonzero(((p > pts.min(0) - 3 * width) & (p < pts.max(0) + 3 * width)).all(1))
        if not len(near):
            continue
        q = p[near]
        best, fade = np.full(len(q), 9.0), np.zeros(len(q))
        total = max(len(pts) - 1, 1)
        for i, (a, b) in enumerate(zip(pts, pts[1:])):
            v = b - a
            t = np.clip((q - a) @ v / (v @ v), 0, 1)
            r = np.linalg.norm(q - a - t[:, None] * v, axis=1)
            m = r < best
            best[m] = r[m]
            fade[m] = np.sin(np.clip((i + t[m]) / total, 0.0, 1.0) * math.pi) ** 0.5
        s = best / width
        d[near] += depth * fade * (0.75 * np.exp(-((s - 1.35) / 0.55) ** 2) - np.exp(-(s / 0.6) ** 2))
    return d


def write_png(path, a):
    a = np.clip(np.round(a * 255), 0, 255).astype(np.uint8)

    def chunk(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xffffffff)
    h, w = a.shape[:2]
    raw = b"".join(b"\0" + a[y].tobytes() for y in range(h))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
                + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


# ------------------------------------------------------------------ the joints, as core/human_rig.gd lays them out
def down(way):
    """The turn that takes straight down to `way`, the shortest way round (Godot's Quaternion(a, b))."""
    a, b = V(0, -1, 0), unit(way)
    v, c = np.cross(a, b), a @ b
    k = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
    return np.eye(3) + k + k @ k / (1 + c)


class Rest:
    """Where each joint is, and how it is turned, in the pose the body is modelled in."""
    def __init__(self, leg=1.0, hips=1.0, span=1.0, slope=0.105, arm_out=20.0, fore_out=11.0, fore_fwd=12.0):
        self.leg, self.hips, self.span, self.slope = leg, hips, span, slope
        root = V(0, 0.08 + 0.83 * leg - 0.0006, 0)
        self.at, self.turn = {}, {}
        I = np.eye(3)

        def put(k, p, b=I):
            self.at[k], self.turn[k] = p, b
        belt = root + V(0, 0.1, 0)
        ribs = belt + V(0, 0.18, 0)
        neck = ribs + V(0, 0.27, 0)
        put("hips", root)
        put("waist", belt)
        put("chest", ribs)
        put("neck", neck)
        put("head", neck + V(0, 0.0667, 0.024))
        r = math.radians
        for side, s in (("_l", 1), ("_r", -1)):
            at = ribs + V(s * 0.068 * span, 0.26, 0.005)
            c, q = math.cos(-slope * s), math.sin(-slope * s)
            b = np.array([[c, -q, 0], [q, c, 0], [0, 0, 1]])
            put("collar" + side, at, b)
            sh = at + b @ V(s * 0.122 * span, -0.0036, 0.0062)
            u = V(s * math.sin(r(arm_out)), -math.cos(r(arm_out)), 0)
            put("upper" + side, sh, down(u))
            el = sh + u * 0.31
            f = unit(V(s * math.sin(r(fore_out)), -math.cos(r(fore_out)), math.tan(r(fore_fwd))))
            put("fore" + side, el, down(f))
            put("hand" + side, el + f * 0.26, down(f))
            th = root + V(s * 0.09 * hips, 0, 0)
            put("thigh" + side, th)
            put("shin" + side, th + V(0, -0.42 * leg, 0))
            put("shoe" + side, th + V(0, -0.83 * leg, 0))

    def record(self):
        return {k: [[round(float(x), 5) for x in self.at[k]], [round(float(x), 6) for x in self.turn[k].T.reshape(-1)]] for k in BONES}
