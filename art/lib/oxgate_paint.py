"""Painted buildings: one small image for everything flat (art/MODELLING.md, rule 5).

A script builds its shapes by role as before (`oc_game.Build`), then says how each role is
painted, and `Skin.finish` puts all of it into ONE image and one surface:

    skin = Skin(NAME)
    skin.elev("x", S, 1, (W, E), (0, 9.4), ("stone",), front)   # one wall, painted whole
    skin.strip("roof", 7.0, shingles)                          # goes round and round sideways
    skin.swatch("iron", "#2e2f30")                             # a plain thing
    skin.finish(b, notes, shots, middle, far=hull)

A painter is a function of a `Pen`, which works in the wall's own metres: (u, y), u along
the wall in the game's x or z and y up. Everything is made here from seeded numpy noise: no
photographs, no files read. As in the look test (look_paint.py, whose palette writer is used here) it is
painted large and shrunk, settled on 256 colours, and soft shade is baked into the corners with rays.
The image is packed inside the .glb. `far` is a second, plain
Build painted from the same image at a quarter of the size: `<name>_far.glb`, one surface.
"""
import json
import math
import os
import time
import zlib

import bmesh
import bpy
import numpy as np

import oc_build as oc
import look_paint

BIG = 3          # painted this many times larger, then shrunk


def rgb(c):
    if isinstance(c, str):
        c = c.lstrip("#")
        return np.array([int(c[i:i + 2], 16) / 255.0 for i in (0, 2, 4)])
    return np.array(c, float)


class Pen:
    """A picture in metres: u from u0 to the right, y from y0 up."""

    def __init__(self, u0, u1, y0, y1, w, h, seed):
        self.u0, self.u1, self.y0, self.y1 = u0, u1, y0, y1
        self.w, self.h = w, h
        self.a = np.zeros((h, w, 3))
        self.rng = np.random.default_rng(seed)
        self.U = u0 + (np.arange(w) + 0.5) * (u1 - u0) / w
        self.Y = y1 - (np.arange(h) + 0.5) * (y1 - y0) / h
        self.U, self.Y = np.meshgrid(self.U, self.Y)

    def noise(self, size, up=None):
        """Smooth noise 0..1 that joins its own ends; `up` for a different size upwards."""
        nx = max(1, round((self.u1 - self.u0) / size))
        ny = max(1, math.ceil((self.y1 - self.y0) / (up or size)))
        g = self.rng.random((ny + 2, nx))
        x = (self.U - self.u0) / (self.u1 - self.u0) * nx
        y = (self.Y - self.y0) / (up or size)
        i, j = np.floor(x).astype(int), np.clip(np.floor(y).astype(int), 0, ny)
        fx, fy = x - i, y - j
        fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
        p = g[j, i % nx] * (1 - fx) + g[j, (i + 1) % nx] * fx
        q = g[j + 1, i % nx] * (1 - fx) + g[j + 1, (i + 1) % nx] * fx
        return p * (1 - fy) + q * fy

    def lay(self, mask, colour, alpha=1.0):
        k = (np.asarray(mask, float) * alpha)[..., None]
        c = colour if isinstance(colour, np.ndarray) and colour.ndim == 3 else rgb(colour)
        self.a = self.a * (1 - k) + c * k

    def shade(self, mask, k):
        """Darker (k < 1) or lighter where the mask is."""
        m = np.asarray(mask, float)[..., None]
        self.a = self.a * (1 + (k - 1) * m)

    def fill(self, colour, rough=0.10, size=0.9):
        self.a = np.ones_like(self.a) * rgb(colour)
        self.shade(self.noise(size) - 0.5, 1 + rough * 1.6)
        self.a = self.a * (1 + rough * 0.5 * (self.rng.random((self.h, self.w, 1)) - 0.5))

    def rect(self, u0, u1, y0, y1, colour, alpha=1.0):
        self.lay((self.U >= u0) & (self.U < u1) & (self.Y >= y0) & (self.Y < y1), colour, alpha)

    def inside(self, pts):
        """The mask of a polygon given as (u, y) corners."""
        m = np.zeros(self.U.shape, bool)
        for (xa, ya), (xb, yb) in zip(pts, pts[1:] + pts[:1]):
            if ya != yb:
                m ^= ((ya > self.Y) != (yb > self.Y)) & (self.U < (xb - xa) * (self.Y - ya) / (yb - ya) + xa)
        return m

    def poly(self, pts, colour, alpha=1.0):
        self.lay(self.inside(list(pts)), colour, alpha)

    # --- surfaces ---
    def courses(self, length, height, tone=0.16, joint=0.02, dark="#6e675c", stagger=0.5, alpha=0.7):
        """Bricks, blocks or shingles: a tone each and a joint between."""
        n = max(1, round((self.u1 - self.u0) / length))
        r = np.floor((self.Y - self.y0) / height).astype(int)
        x = (self.U - self.u0) / (self.u1 - self.u0) * n + (r % 2) * stagger
        c = np.floor(x).astype(int) % n
        t = self.rng.random((r.max() + 2, n))[r, c]
        self.shade(t - 0.5, 1 + 2 * tone)
        fy = (self.Y - self.y0) - r * height
        self.lay((fy < joint) | ((x - np.floor(x)) * length < joint), dark, alpha)

    def boards(self, width, upright=False, tone=0.12, dark=0.62):
        """Boards lying down (or upright), each its own tone, a shadow line at each."""
        s = (self.U - self.u0) if upright else (self.Y - self.y0)
        if upright:
            width = (self.u1 - self.u0) / max(1, round((self.u1 - self.u0) / width))
        i = np.floor(s / width + 1e-6).astype(int)
        self.shade(self.rng.random(i.max() + 2)[i] - 0.5, 1 + 2 * tone)
        grain = self.noise(0.06, 1.5) if upright else self.noise(1.5, 0.06)
        self.shade(grain - 0.5, 1 + tone)
        px = (self.u1 - self.u0) / self.w if upright else (self.y1 - self.y0) / self.h
        self.shade(s - i * width < max(px * 1.01, width * 0.08), dark)

    def rubble(self, size, tones, mortar, joint=0.12):
        """Field stones: a jittered grid, each stone one of the tones."""
        nx = max(2, round((self.u1 - self.u0) / size))
        ny = max(1, math.ceil((self.y1 - self.y0) / (size * 0.72)))
        jx, jy = self.rng.random((ny + 3, nx)) * 0.8 + 0.1, self.rng.random((ny + 3, nx)) * 0.7 + 0.15
        pick, light = self.rng.integers(0, len(tones), (ny + 3, nx)), self.rng.random((ny + 3, nx))
        x, y = (self.U - self.u0) / (self.u1 - self.u0) * nx, (self.Y - self.y0) / (size * 0.72)
        i, j = np.floor(x).astype(int), np.floor(y).astype(int)
        near, second = np.full(x.shape, 9.0), np.full(x.shape, 9.0)
        a, b = np.zeros(x.shape, int), np.zeros(x.shape, int)
        for dj in (-1, 0, 1):
            for di in (-1, 0, 1):
                jj, ii = np.clip(j + dj + 1, 0, ny + 2), (i + di) % nx
                d = np.hypot(i + di + jx[jj, ii] - x, j + dj + jy[jj, ii] - y)
                closer = d < near
                second = np.where(closer, near, np.minimum(second, d))
                near = np.where(closer, d, near)
                a, b = np.where(closer, jj, a), np.where(closer, ii, b)
        self.a = np.stack([rgb(t) for t in tones])[pick[a, b]] * (0.82 + 0.34 * light[a, b])[..., None]
        self.shade(near, 0.86)
        self.lay(second - near < joint, mortar, 0.8)

    # --- weather ---
    def grime(self, y, height, strength=0.45, colour="#3a3428"):
        """Splashed dirt that fades out `height` above y."""
        k = np.clip(1 - (self.Y - y) / (height * (0.5 + self.noise(0.7))), 0, 1)
        self.lay(k, colour, strength)

    def streak(self, u, y, long, wide=0.12, colour="#2e2a22", alpha=0.35):
        """What the rain carries down from a sill."""
        k = np.clip(1 - np.abs(self.U - u) / wide, 0, 1) * np.clip((self.Y - y + long) / long, 0, 1) * (self.Y < y)
        self.lay(k * (0.5 + 0.5 * self.noise(0.1, 0.8)), colour, alpha)

    def stains(self, colour, alpha=0.3, size=1.6, share=0.35):
        self.lay(np.clip((self.noise(size) - 1 + share) * 4, 0, 1), colour, alpha)

    # --- windows and doors that never open ---
    def window(self, u, w, s, h, frame="#e6dfcf", glass=("#33464e", "#8fb0ba"), cols=2, rows=2, sill="#b9b09c", bar=0.05, edge=0.09, curtain=None, dirt=0.3):
        a, c = u - w / 2, u + w / 2
        self.rect(a - edge - 0.05, c + edge + 0.05, s - edge, h + edge + 0.05, "#1d1a16", 0.25)
        self.rect(a - edge, c + edge, s - edge, h + edge, frame)
        t = np.clip((self.Y - s) / (h - s), 0, 1)
        slant = np.clip(1 - np.abs((self.U - u) / w + (self.Y - s) / (h - s) - 0.75) * 5, 0, 1)
        g = rgb(glass[0]) + (rgb(glass[1]) - rgb(glass[0])) * np.clip(t * 0.6 + slant * 0.4, 0, 1)[..., None]
        pane = (self.U >= a) & (self.U < c) & (self.Y >= s) & (self.Y < h)
        self.lay(pane, g)
        if curtain:
            for k in (a, c):
                self.lay(pane & (np.abs(self.U - k) < w * (0.13 + 0.14 * t)), curtain, 0.85)
        self.lay(pane & (self.Y > h - 0.1), "#14191b", 0.5)
        for i in range(1, cols):
            x = a + w * i / cols
            self.rect(x - bar / 2, x + bar / 2, s, h, frame)
        for i in range(1, rows):
            y = s + (h - s) * i / rows
            self.rect(a, c, y - bar / 2, y + bar / 2, frame)
        if sill:
            self.rect(a - edge - 0.06, c + edge + 0.06, s - edge - 0.1, s - edge, sill)
            self.rect(a - edge - 0.04, c + edge + 0.04, s - edge - 0.17, s - edge - 0.1, "#1d1a16", 0.45)
            for k in (a, c):
                self.streak(k, s - edge - 0.1, 0.9, 0.12, alpha=dirt)

    def lancet(self, u, w, s, h, surround, colours, lead="#22211f", inner=False):
        """A pointed window of coloured diamonds in a stone surround."""
        def shape(g):
            k = w / 2 + g
            arc = [(k * math.cos(t), (w + g) * 0.95 * math.sin(t) ** 0.8) for t in (0.5, 1.0, 1.35)]
            y = h - w * 0.95
            return [(u - k, s - g), (u + k, s - g), (u + k, y)] + [(u + a, y + b) for a, b in arc] + [(u, h + g * 1.3)] + [(u - a, y + b) for a, b in arc[::-1]] + [(u - k, y)]
        self.poly(shape(0.2), surround)
        self.poly(shape(0.03), "#1a1815", 0.8)
        m = self.inside(shape(0.0))
        d = w / 2.6
        p, q = (self.U - u) / d + (self.Y - s) / (d * 1.5), (self.U - u) / d - (self.Y - s) / (d * 1.5)
        i, j = np.floor(p).astype(int), np.floor(q).astype(int)
        c = np.stack([rgb(x) for x in colours])[(i * 5 + j * 3) % len(colours)]
        c = c * (0.8 + 0.4 * self.noise(0.4))[..., None]
        if not inner:
            c = c * 0.62 + rgb("#4c6470") * 0.2
        self.lay(m, c)
        self.lay(m & ((p - i < 0.13) | (q - j < 0.13)), lead, 0.75)


class Skin:
    """Which part of the image each face of a building is painted with."""

    def __init__(self, name, size=1024, height=None, keep=("sign_panel",), rough=0.88):
        self.name, self.size, self.height, self.keep, self.rough = name, size, height or size, keep, rough
        self.items = []
        self.thin = {}          # role: the role that paints its narrow faces (a post cut from a boarded wall's role)

    def elev(self, along, at, out, us, ys, roles, paint, px=36, slack=0.12):
        """A whole upright wall (or, along "y", a floor: us its x, ys its -z). `at` is where the
        face is, `out` which way it looks; the painter works in the wall's own metres."""
        self.items.append({"kind": "elev", "along": along, "at": at, "out": out, "us": us, "ys": ys, "roles": roles, "paint": paint, "px": px, "slack": slack})

    def strip(self, role, high, paint, px=32, up=False):
        """A band right across the image that repeats sideways: `high` metres of it. Upright faces
        keep their own height (y = 0 at its foot) if they fit; the others start at its foot.
        up: turned, so that the band runs up the face."""
        self.items.append({"kind": "strip", "role": role, "high": high, "paint": paint, "px": px, "up": up})

    def swatch(self, role, colour, paint=None, side=20):
        """A small square stretched over each face: a thing of one colour."""
        self.items.append({"kind": "swatch", "role": role, "colour": colour, "paint": paint, "side": side})

    def layout(self):
        W, H = self.size, self.height
        k = 1.0
        while True:
            y, fits = 0, True
            for i in self.items:
                if i["kind"] == "strip":
                    i["wh"] = (W, max(4, round(i["high"] * i["px"] * k)))
                    i["at_px"] = (0, y + 1)
                    y += i["wh"][1] + 2
            rest = [i for i in self.items if i["kind"] != "strip"]
            for i in rest:
                if i["kind"] == "swatch":
                    i["wh"] = (i["side"], i["side"])
                else:
                    i["wh"] = tuple(max(4, round((s[1] - s[0]) * i["px"] * k)) for s in (i["us"], i["ys"]))
            shelves = []                                       # [y, height, x used]
            for i in sorted(rest, key=lambda i: -i["wh"][1]):
                w, h = i["wh"][0] + 4, i["wh"][1] + 4
                if w > W:
                    fits = False
                    break
                shelf = next((s for s in shelves if s[2] + w <= W and h <= s[1]), None)
                if shelf is None:
                    shelf = [y, h, 0]
                    shelves.append(shelf)
                    y += h
                i["at_px"] = (shelf[2] + 2, shelf[0] + 2)
                shelf[2] += w
            if fits and y <= H:
                self.used, self.k = y / H, k
                return
            k *= 0.97

    def draw(self):
        W, H = self.size, self.height
        self.layout()
        img = np.zeros((H, W, 3))
        for n, i in enumerate(self.items):
            (w, h), (x, y) = i["wh"], i["at_px"]
            seed = zlib.crc32(("%s %d" % (self.name, n)).encode())
            if i["kind"] == "strip":
                i["long"] = w / (i["px"] * self.k)
                p = Pen(0.0, i["long"], 0.0, i["high"], w * BIG, h * BIG, seed)
                i["paint"](p)
                img[y - 1:y + h + 1] = np.pad(shrink(p.a), ((1, 1), (0, 0), (0, 0)), mode="edge")
                continue
            if i["kind"] == "swatch":
                p = Pen(0.0, 1.0, 0.0, 1.0, w * BIG, h * BIG, seed)
                p.fill(i["colour"], 0.07, 0.3)
                p.shade(1 - p.Y, 0.86)
                if i["paint"]:
                    i["paint"](p)
            else:
                p = Pen(*i["us"], *i["ys"], w * BIG, h * BIG, seed)
                i["paint"](p)
            img[y - 2:y + h + 2, x - 2:x + w + 2] = np.pad(shrink(p.a), ((2, 2), (2, 2), (0, 0)), mode="edge")
        self.img = img
        print("OC_PAINT %s: %d x %d, %.0f%% used, scale %.2f" % (self.name, W, H, 100 * self.used, self.k))

    def material(self, by=1):
        """The one painted material; by: how many times smaller its image is."""
        a = self.img
        if by > 1:
            a = a.reshape(a.shape[0] // by, by, a.shape[1] // by, by, 3).mean((1, 3))
        h, w = a.shape[:2]
        name = self.name + ("_paint" if by == 1 else "_paint_far")
        sheet = look_paint.Sheet(w, h, ss=1)
        sheet.px = a.astype(np.float32)
        path = os.path.join(oc.ROOT, ".test", "paint", name + ".png")
        sheet.save(path)
        im = bpy.data.images.load(path)
        m = bpy.data.materials.new("painted")
        m.use_nodes = True
        m.use_backface_culling = True
        bsdf = m.node_tree.nodes.get("Principled BSDF")
        t = m.node_tree.nodes.new("ShaderNodeTexImage")
        t.image = im
        m.node_tree.links.new(t.outputs["Color"], bsdf.inputs["Base Color"])
        m.node_tree.nodes.active = t
        bsdf.inputs["Roughness"].default_value = self.rough
        bsdf.inputs["Metallic"].default_value = 0.0
        return m

    def dress(self, part, by=1):
        """Give a part's faces their places in the image, and the one material."""
        bm = part.bm
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        bm.normal_update()
        under = [f for f in bm.faces if f.normal.z < -0.95 and max(v.co.z for v in f.verts) < 0.06]      # lying on the ground
        bmesh.ops.delete(bm, geom=under, context="FACES")
        uv = bm.loops.layers.uv.new("UVMap")
        names = [m.name for m in part.slots]
        kept = [m for m in part.slots if m.name in self.keep]
        elevs = [i for i in self.items if i["kind"] == "elev"]
        plain = {i["role"]: i for i in self.items if i["kind"] != "elev"}
        W, H = self.size, self.height
        missing = set()
        for f in bm.faces:
            role = names[f.material_index]
            if role in self.keep:
                f.material_index = 1 + [m.name for m in kept].index(role)
                continue
            f.material_index = 0
            n = f.normal
            nx, ny, nz = n.x, n.z, -n.y                          # the game's axes
            pts = [(l.vert.co.x, l.vert.co.z, -l.vert.co.y) for l in f.loops]
            spot = None
            for i in elevs:
                if role not in i["roles"]:
                    continue
                axis = {"x": 2, "z": 0, "y": 1}[i["along"]]
                if (nx, ny, nz)[axis] * i["out"] < 0.9 or any(abs(p[axis] - i["at"]) > i["slack"] for p in pts):
                    continue
                got = [(p[2] if i["along"] == "z" else p[0], -p[2] if i["along"] == "y" else p[1]) for p in pts]
                (a, c), (lo, hi) = i["us"], i["ys"]
                if all(a - 0.4 < u < c + 0.4 and lo - 0.4 < v < hi + 0.4 for u, v in got):
                    spot = [((min(max(u, a), c) - a) / (c - a), (min(max(v, lo), hi) - lo) / (hi - lo)) for u, v in got]
                    break
            if spot is None:
                if role in self.thin and min(e.calc_length() for e in f.edges) < 0.35:
                    role = self.thin[role]
                i = plain.get(role)
                if i is None:
                    missing.add(role)
                    i = next(iter(plain.values()))
                if abs(ny) > 0.95:
                    got = [(p[0], -p[2]) for p in pts]
                    if i["kind"] == "strip" and max(g[1] for g in got) - min(g[1] for g in got) > max(g[0] for g in got) - min(g[0] for g in got):
                        got = [(v, u) for u, v in got]            # the long way along the band
                else:
                    r = math.hypot(nx, nz)
                    tx, tz = nz / r, -nx / r                       # level, along the face; and up its slope
                    ux, uy, uz = -ny * nx / r, r, -ny * nz / r
                    got = [(p[0] * tx + p[2] * tz, p[0] * ux + p[1] * uy + p[2] * uz) for p in pts]
                if i.get("up"):
                    got = [(v, u) for u, v in got]
                lo_u, hi_u = min(g[0] for g in got), max(g[0] for g in got)
                lo_v, hi_v = min(g[1] for g in got), max(g[1] for g in got)
                if i["kind"] == "strip":
                    high = i["high"]
                    upright = abs(ny) < 0.05 and not i.get("up")
                    if not (upright and lo_v >= -0.02 and hi_v <= high + 0.02):
                        k = min(1.0, high / max(hi_v - lo_v, 1e-6))
                        got = [(u, (v - lo_v) * k) for u, v in got]
                    base = math.floor(lo_u / i["long"]) * i["long"]
                    spot = [((u - base) / i["long"], min(max(v / high, 0.0), 1.0)) for u, v in got]
                else:
                    spot = [(0.04 + 0.92 * (u - lo_u) / max(hi_u - lo_u, 1e-6), 0.04 + 0.92 * (v - lo_v) / max(hi_v - lo_v, 1e-6)) for u, v in got]
            (w, h), (x, y) = i["wh"], i["at_px"]
            for l, (s, t) in zip(f.loops, spot):
                l[uv].uv = ((x + s * w) / W, 1 - (y + (1 - t) * h) / H)
        if missing:
            print("OC_PAINT no paint for", sorted(missing))
        bake(bm)
        if by == 1:
            flush(bm)
        part.mesh.materials.clear()
        part.slots = [self.material(by)] + kept
        for m in part.slots:
            part.mesh.materials.append(m)

    def finish(self, b, notes, shots, middle, zoom=1.0, far=None):
        """Paint b, write it with its record and its two pictures; then `far`, if there is one."""
        self.draw()
        self.dress(b.seen)
        record = export(b.name, [b.seen, b.solid], notes, 1)
        b.solid.obj.hide_render = True
        preview(b.name, max(record["size_m"]) * zoom, shots, middle)
        if far:
            for p in (b.seen, b.solid):
                bpy.data.objects.remove(p.obj)
            self.dress(far.seen, 4)
            export(far.name, [far.seen], "The far level of %s: its outline, painted from the same image at a quarter of the size. One surface." % b.name, 4)


FLUSH, IN = 0.002, 0.010                                    # m: two faces nearer than this lie in one plane; the smaller goes this far in


def area(at, n):
    return abs(sum(((at[k] - at[0]).cross(at[k + 1] - at[0]) for k in range(1, len(at) - 1)), n * 0.0).dot(n)) / 2


def shared(at, to, n):
    """The part of one flat outline that lies within another, both in the plane that looks along n (their corners run the same way round, and neither is dented)."""
    for a, b in zip(to, to[1:] + to[:1]):
        inward, cut = n.cross(b - a), []
        for p, q in zip(at, at[1:] + at[:1]):
            u, v = inward.dot(p - a), inward.dot(q - a)
            if u >= 0:
                cut.append(p)
            if u * v < 0:
                cut.append(p.lerp(q, u / (u - v)))
        at = cut
        if len(at) < 3:
            return []
    return at


def flush(bm):
    """Two faces in one plane that look the same way flicker where they overlap (a wall's end against the next wall's side, a door frame
    level with its opening). The larger stays; the smaller goes if it is all covered, and is set back by IN if some of it shows."""
    took = [0, 0]
    for again in range(4):                                  # (one set back can meet another set back)
        planes, gone, back = {}, [], []
        for f in sorted(bm.faces, key=lambda f: -f.calc_area()):
            planes.setdefault(tuple(round(c, 1) + 0.0 for c in f.normal), []).append((f, f.normal.copy(), [v.co.copy() for v in f.verts]))
        for flat in planes.values():
            for i, (f, n, at) in enumerate(flat):
                whole, under = area(at, n), 0.0
                for g, m, to in flat[:i]:
                    if m.dot(n) < 0.9999 or any(min(p[x] for p in at) > max(p[x] for p in to) or max(p[x] for p in at) < min(p[x] for p in to) for x in range(3)):
                        continue
                    if max(abs(m.dot(p - to[0])) for p in at) < FLUSH:
                        both = shared(at, to, m)
                        under += area(both, m) if len(both) > 2 else 0.0
                if under > 0.98 * whole:                    # (two larger ones that cover it between them do not lie over each other: the smaller of them was set back)
                    gone.append(f)
                elif under > 0.0002:
                    back.append((f, n))
        for f, n in back:
            for v in bmesh.ops.split(bm, geom=[f], use_only_faces=True)["geom"]:
                if isinstance(v, bmesh.types.BMVert):
                    v.co -= n * IN
        bmesh.ops.delete(bm, geom=gone, context="FACES")
        took = [took[0] + len(gone), took[1] + len(back)]
        if not gone and not back:
            break
    print("OC_PAINT flush: %d faces covered by another in their own plane taken away, %d times one set back" % tuple(took))


def shrink(a):
    h, w = a.shape[0] // BIG, a.shape[1] // BIG
    return np.clip(a.reshape(h, BIG, w, BIG, 3).mean((1, 3)), 0, 1)


def bake(bm, reach=2.6, rays=56, strength=0.62, floor=0.42):
    """Soft shade in each face's corners: how much open air a corner sees (look_paint's way)."""
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    verts = [v.co.copy() for v in bm.verts]
    bm.verts.index_update()
    polys = [[v.index for v in f.verts] for f in bm.faces]
    g = len(verts)
    verts += [Vector((x, y, -0.02)) for x, y in ((-200, -200), (200, -200), (200, 200), (-200, 200))]
    tree = BVHTree.FromPolygons(verts, polys + [[g, g + 1, g + 2, g + 3]])
    ball = np.random.default_rng(3).normal(size=(rays, 3))
    ball /= np.linalg.norm(ball, axis=1)[:, None]
    layer = bm.loops.layers.float_color.new("shade")
    seen = {}
    for f in bm.faces:
        n, mid = f.normal, f.calc_center_median()
        dirs = ball + np.array(n) * 1.001
        dirs /= np.linalg.norm(dirs, axis=1)[:, None]
        for l in f.loops:
            q = l.vert.co
            to = mid - q
            key = tuple(round(c, 2) for c in (*q, *n)) + tuple(c > 0 for c in to)
            if key not in seen:
                at = q + to.normalized() * min(0.35, to.length * 0.4) + n * 0.02
                hit = 0.0
                for d in dirs:
                    h = tree.ray_cast(at, Vector(d), reach)
                    if h[0] is not None:
                        hit += 1 - (h[3] / reach) ** 1.5
                a = max(1 - strength * hit / rays, floor)
                seen[key] = [oc._linear(c) for c in (a ** 0.90, a, a ** 1.06)] + [1.0]          # warm, not grey
            l[layer] = seen[key]


def export(name, parts, notes, by):
    """oc.export, with the image and where each face is on it."""
    for p in parts:
        p.finish()
        if "shade" in p.mesh.color_attributes:
            p.mesh.color_attributes.active_color = p.mesh.color_attributes["shade"]
    out = os.path.join(oc.ROOT, "mods", "base", "models", name + ".glb")
    bpy.ops.export_scene.gltf(filepath=out, export_format="GLB", export_yup=True, export_apply=True, export_materials="EXPORT",
                              export_normals=True, export_texcoords=True, export_vertex_color="ACTIVE", export_image_format="AUTO",
                              export_animations=False, export_cameras=False, export_lights=False)
    at = [v.co for p in parts for v in p.mesh.vertices]
    size = [round(max(c[i] for c in at) - min(c[i] for c in at), 3) for i in range(3)]
    image = next((n.image for m in parts[0].slots for n in m.node_tree.nodes if n.type == "TEX_IMAGE"), None)
    record = {
        "model": name, "file": "mods/base/models/%s.glb" % name, "bytes": os.path.getsize(out), "blender": bpy.app.version_string,
        "built": time.strftime("%Y-%m-%d"), "build_seconds": round(time.time() - oc._started, 2),
        "triangles": sum(len(p.mesh.polygons) for p in parts), "drawn_triangles": len(parts[0].mesh.polygons),
        "surfaces": len(parts[0].slots), "image_px": list(image.size) if image else None,
        "size_m": size, "roles": sorted(m.name for m in parts[0].slots), "notes": notes, "markers": [],
        "parts": [{"name": p.name, "hangs_from": None, "joint_m": [0, 0, 0], "lean_deg": 0.0, "triangles": len(p.mesh.polygons),
                   "roles": [m.name for m in p.slots]} for p in parts]}
    with open(os.path.join(oc.ROOT, "art", "data", name + ".json"), "w", encoding="utf-8") as f:
        json.dump(record, f, indent=2)
    print("OC_BUILD %s: %d triangles (%d drawn), %d surfaces, %d bytes" % (name, record["triangles"], record["drawn_triangles"], record["surfaces"], record["bytes"]))
    return record


def preview(name, reach, shots, middle):
    """The two pictures, as oc.preview makes them but showing the paint."""
    import mathutils
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_WORKBENCH"
    shading = scene.display.shading
    shading.light, shading.color_type, shading.show_object_outline = "STUDIO", "TEXTURE", True
    scene.view_settings.view_transform = "Standard"
    scene.render.resolution_x, scene.render.resolution_y = 720, 540
    scene.world = scene.world or bpy.data.worlds.new("World")
    scene.world.color = (0.35, 0.37, 0.4)
    data = bpy.data.cameras.new("PreviewCam")
    data.lens = 60
    data.clip_end = 2000
    cam = bpy.data.objects.new("PreviewCam", data)
    scene.collection.objects.link(cam)
    scene.camera = cam
    centre = mathutils.Vector((middle[0], -middle[2], middle[1]))
    for label, turn, lift in shots:
        a, e = math.radians(turn), math.radians(lift)
        cam.location = centre + mathutils.Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))) * reach * 2.0
        cam.rotation_euler = (centre - cam.location).to_track_quat("-Z", "Y").to_euler()
        scene.render.filepath = os.path.join(oc.ROOT, "art", "data", "%s_%s.png" % (name, label))
        bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(cam)
