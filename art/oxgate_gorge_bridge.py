"""Main Street's bridge over Oxgate's gorge: everything the road does not draw, and its far version.

The game's road system draws the deck of `row_5_1` itself (core/ways.gd, the main_street look): the road
14 m wide at 29.28, the walks at 29.43 out to 11.0 m each side, the kerbs, the paint and a slab 0.6 m thick,
all solid. This model is the rest: girders, piers, abutments, stone edge, railings, lamps, the overlook,
and the landing at the head of the stair. Nothing here lies in the road or on the walks but the railings,
on the walks' outer 0.36 m.

Game axes (+X east toward Water Street, +Y up, +Z south). Zero is the water's level under the bridge's
middle: it stands at x -8253.5, y 0, z 7950, and its heights are the town's.
  * Land to land, x -8444 to -8063 (here -190.5 .. +190.5).
  * South railing, two openings:
      - the lift's, 2.50 m wide round x -8177 (here +76.5): it takes the gangway of
        oxgate_river_lift_shaft, whose edge is the walk's edge, z 7961, with nothing between them;
      - the stair's, at the bridge's own east end. A stone landing at 29.43 runs from the walk's edge
        round to the open end of oxgate_gorge_stair at x -8062 and on to x -8061, where Water Street's
        walk starts.
  * North railing: an overlook with a bench over the main channel's east pier.
  * Eleven piers: four in the water with cutwaters, one the river walk steps round, one with the park's
    notice board. The girders are deeper over the 40 m main channel.

What is flat is painted into one 512 x 512 image made below from numbers and a seed (art/MODELLING.md,
rule 5): one surface, and a second, "lamp", for the lights. oxgate_gorge_bridge_far is one surface.
"""
import json
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import bpy
import numpy as np
import oc_build as oc
from oc_game import bl

WALK = 29.43
W_END, E_END = -190.50, 190.50
EDGE = 11.0             # the walks' outer edge
RAIL_IN = 10.64         # the railings' inner face
SLAB = 28.68            # the underside of the road's own slab
GIRD_TOP = 28.70        # (the girders' tops go 2 cm into it)
GIRD_BOT = 26.86
CHANNEL_BOT = 25.33     # and at the main channel's two piers
GIRDERS = (-8.60, -2.90, 2.90, 8.60)
COPE = WALK + 0.86
RAIL_TOP = WALK + 1.12
LIFT_X = 76.50          # x -8177
LIFT_HALF = 1.25
BAY = (-56.20, -51.80)  # the overlook
PARK = 1.00
STAIR_N, STAIR_S, STAIR_X = 14.54, 18.46, 191.50    # the stair's top apron: its north and south faces, its open end
LAND_X = 192.50         # Water Street's walk

# ---- the painted image: strips that repeat along their length ------------------------------------------------------
SIZE, SS = 512, 3
# name: (height in pixels, metres that height stands for, metres the 512 stand for)
STRIPS = {
    "parapet": (44, 0.86, 12.70), "cope": (14, 0.42, 12.70), "fascia": (30, 0.80, 12.70),
    "web": (50, 1.84, 25.40), "steel": (16, 0.60, 12.70), "iron": (8, 0.10, 6.40),
    "column": (58, 2.40, 25.60), "concrete": (32, 1.40, 12.70), "stone": (50, 2.20, 25.60),
    "wet": (50, 2.20, 25.60), "paving": (44, 2.00, 12.70), "timber": (10, 0.40, 6.40), "signs": (34, 1.0, 512.0),
}
SIGNS = {"gauge": (0, 128), "board": (136, 48), "plaque": (192, 64)}      # on the signs' strip: first pixel, how many
PAD = 2
AT = {}
_y = PAD
for _n, _s in STRIPS.items():
    AT[_n] = _y
    _y += _s[0] + 2 * PAD
assert _y <= SIZE, _y


def rgb(h):
    h = h.lstrip("#")
    return np.array([int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4)])


def paint_sheet(path, size):
    rng = np.random.default_rng(29)
    sheet = np.zeros((SIZE, SIZE, 3))
    sheet[:] = rgb("#7c7870")
    W = SIZE * SS

    def cloud(H, waves, up=2.0):
        """Soft blotches, -1 to 1, that meet themselves at the strip's two ends."""
        x, y = np.arange(W) / W, np.arange(H)[:, None] / W
        out = np.zeros((H, W))
        for _ in range(18):
            k = rng.integers(1, waves + 1)
            out += np.sin(math.tau * (k * x + rng.uniform(-1, 1) * waves * up * y) + rng.uniform(0, math.tau)) / 6.0
        return np.clip(out, -1, 1)

    for name, (hpx, high, long_) in STRIPS.items():
        H = hpx * SS
        X = (np.arange(W) + 0.5) / W * long_            # metres along
        Y = (H - np.arange(H) - 0.5)[:, None] / H * high     # metres up
        XX, YY = np.broadcast_to(X, (H, W)), np.broadcast_to(Y, (H, W))
        base = {"parapet": "#98948b", "cope": "#c6bda8", "fascia": "#bdb4a0", "web": "#3f5049", "steel": "#2f3c37",
                "iron": "#2b3033", "column": "#96928a", "concrete": "#8f8b83", "stone": "#b9b09c", "wet": "#77725f",
                "paving": "#908e88", "timber": "#7d5939", "signs": "#e0ddd2"}[name]
        px = np.zeros((H, W, 3))
        px[:] = rgb(base)

        def put(mask, colour, a=1.0):
            m = np.clip(np.broadcast_to(mask, (H, W)) * a, 0, 1)[..., None]
            px[:] = px * (1 - m) + rgb(colour) * m

        def streaks(n, colour, a, reach, wide, top=None):
            """Runs of dirt or rust down from the top."""
            for _ in range(n):
                cx, w, r = rng.uniform(0, long_), wide * rng.uniform(0.5, 1.6), reach * rng.uniform(0.4, 1.0)
                d = np.abs((XX - cx + long_ / 2) % long_ - long_ / 2)
                t = (top or high) - YY
                put((d < w * (1 - 0.6 * np.clip(t / r, 0, 1))) * np.clip(1 - t / r, 0, 1) * (t >= 0), colour, a * rng.uniform(0.5, 1))

        def courses(course, block, joint, dark, tints):
            row = np.floor(YY / course).astype(int)
            n = int(round(long_ / block))
            col = np.floor(XX / long_ * n + 0.5 * (row % 2)).astype(int) % n
            shade = rng.uniform(-1, 1, (int(high / course) + 2, n))[row, col]
            put(shade > 0.35, tints[0], 0.45)
            put(shade < -0.45, tints[1], 0.45)
            fx = (XX / long_ * n + 0.5 * (row % 2)) % 1.0 * long_ / n
            put((YY % course < joint) | (fx < joint), dark, 0.75)
            put((YY % course > course - joint * 0.8), "#ffffff", 0.14)

        soft = cloud(H, 9)
        put(np.clip(soft, 0, 1), "#55503f", 0.20 if name not in ("iron", "steel", "web") else 0.10)
        put(np.clip(-soft, 0, 1), "#e6dcc4", 0.14 if name not in ("iron", "steel", "web") else 0.07)
        if name == "parapet":
            u = XX % (12.70 / 4)                        # four sunk panels
            inside = (u > 0.34) & (u < 2.84) & (YY > 0.20) & (YY < 0.68)
            put(inside, "#7f7b72", 0.55)
            put((u > 0.34) & (u < 2.84) & (YY > 0.63) & (YY < 0.68), "#3f3b34", 0.55)
            put((u > 0.34) & (u < 0.39) & (YY > 0.20) & (YY < 0.68), "#4a463e", 0.40)
            put((u > 0.34) & (u < 2.84) & (YY > 0.17) & (YY < 0.20), "#ded6c3", 0.45)
            put((u < 0.03), "#5a564d", 0.7)
            streaks(26, "#4d483d", 0.40, 0.7, 0.05)
            put(np.clip(1 - YY / 0.16, 0, 1), "#4c4a3a", 0.50)
        elif name == "cope":
            put(XX % (12.70 / 8) < 0.03, "#6d6656", 0.8)
        elif name == "fascia":
            put(XX % (12.70 / 4) < 0.03, "#6d6656", 0.8)
            put((YY > 0.60) & (YY < 0.64), "#6d6656", 0.55)
            put(YY > 0.75, "#e8dfca", 0.35)
            put(np.clip(1 - YY / 0.15, 0, 1), "#4f4a3e", 0.6)
            streaks(30, "#4d483d", 0.45, 0.8, 0.06, 0.60)
        elif name == "web":
            u = XX % (25.40 / 12)
            put(u < 0.10, "#293531", 0.9)
            put((u > 0.10) & (u < 0.14), "#6d7f77", 0.35)
            for lo, hi in ((0.0, 0.17), (1.67, 1.84)):
                put((YY > lo) & (YY < hi), "#293531", 0.85)
            put((YY > 0.17) & (YY < 0.20), "#6d7f77", 0.30)
            for v in (0.26, 1.58):                      # rivets
                put(((XX % 0.2117) - 0.106) ** 2 + (YY - v) ** 2 < 0.030 ** 2, "#66786f", 0.6)
            streaks(22, "#7a4a2c", 0.50, 1.3, 0.05, 1.66)
            put(np.clip(1 - np.abs(YY - 0.20) / 0.10, 0, 1) * (cloud(H, 14) > 0.25), "#7a4a2c", 0.45)
        elif name == "steel":
            put(np.clip(cloud(H, 16) - 0.4, 0, 1), "#7a4a2c", 0.7)
        elif name == "column":                          # its length is the pier's height, foot first
            put(XX % 2.56 < 0.045, "#6a665d", 0.65)
            for v in (0.62, 1.78):
                put((np.abs(YY - v) < 0.03) & (np.abs(XX % 2.56 - 1.28) < 0.03), "#57534a", 0.8)
            put(np.clip((XX - 21.0) / 4.6, 0, 1) * np.clip(cloud(H, 3, 40) + 0.35, 0, 1), "#4d483d", 0.45)
            put(np.clip(1 - XX / 2.4, 0, 1) * np.clip(cloud(H, 12) + 0.7, 0, 1), "#4d4a35", 0.55)
        elif name == "concrete":
            put(XX % (12.70 / 5) < 0.03, "#6a665d", 0.6)
            streaks(24, "#4d483d", 0.40, 1.2, 0.07)
        elif name in ("stone", "wet"):
            courses(0.55, 1.0667, 0.035, "#5f594b" if name == "stone" else "#3d3b2e", ("#d3cab5", "#8f8773") if name == "stone" else ("#8b8670", "#57543f"))
            if name == "stone":
                streaks(16, "#5a5546", 0.25, 2.0, 0.10)
            else:                                       # the water's mark, and weed under it
                put(np.clip(1.15 - YY / 1.4, 0, 1), "#3a4028", 0.75)
                put(np.abs(YY - 1.45 - 0.05 * np.sin(XX * math.tau / 25.6 * 3)) < 0.05, "#d0c8b0", 0.35)
        elif name == "paving":
            put((XX % 1.27 < 0.025) | (YY % 1.0 < 0.025), "#67655f", 0.7)
        elif name == "timber":
            put(YY % 0.10 < 0.018, "#3c2917", 0.9)
        elif name == "signs":
            pix = XX                                    # (here a metre is a pixel, and up is 0 to 1)
            g = pix < 128                               # the flood gauge: 3.6 m tall, lying on its side
            for k in range(6):
                put(g & (np.abs(pix - 12 - k * 21) < 3), "#a33b32", 1.0)
            for k in range(24):
                put(g & (np.abs(pix - 2 - k * 5.3) < 0.7) & (YY > 0.6), "#3b3a36", 0.9)
            n = (pix >= 134) & (pix < 188)              # the park's notice board: papers, no words
            put(n, "#6b4d33")
            for a, b_, c, d, col in ((139, 155, 0.45, 0.92, "#ece8da"), (158, 169, 0.55, 0.90, "#d9c36a"), (172, 182, 0.40, 0.85, "#b8cbd0"),
                                     (141, 152, 0.08, 0.36, "#e2d3c0"), (157, 180, 0.10, 0.32, "#f0ede2")):
                put((pix > a) & (pix < b_) & (YY > c) & (YY < d), col)
                put((pix > a + 2) & (pix < b_ - 2) & (YY > c + 0.05) & (YY < d - 0.08) & ((YY * 34) % 3 < 1), "#77736a", 0.6)
            q = (pix >= 190) & (pix < 260)              # the overlook's brass plate: the river's bend, cut in it
            put(q, "#9a7b3e")
            put(q & (np.abs(YY - 0.5 - 0.22 * np.sin((pix - 192) / 10.0)) < 0.07), "#5a4722", 0.9)
        px += rng.normal(0, 0.018, (H, W))[..., None]
        small = np.clip(px, 0, 1).reshape(hpx, SS, SIZE, SS, 3).mean(axis=(1, 3))
        y = AT[name]
        sheet[y:y + hpx] = small
        sheet[y - PAD:y] = small[:1]
        sheet[y + hpx:y + hpx + PAD] = small[-1:]
    if size != SIZE:
        k = SIZE // size
        sheet = sheet.reshape(size, k, size, k, 3).mean(axis=(1, 3))
    sheet = np.round(sheet * 63) / 63                   # few enough colours that the file stays small
    img = bpy.data.images.new("painted", size, size, alpha=False)
    rgba = np.ones((size, size, 4), np.float32)
    rgba[..., :3] = sheet[::-1]
    img.pixels.foreach_set(rgba.ravel())
    img.filepath_raw = path
    img.file_format = "PNG"
    img.save()
    bpy.data.images.remove(img)
    return bpy.data.images.load(path)


# ---- the mesh: only faces that can be seen, each on a piece of the image -------------------------------------------
class Shape:
    def __init__(self, solid=None):
        self.v, self.f, self.uv, self.m = [], [], [], []
        self.solid = solid

    def face(self, pts, uv, lamp=False):
        n = len(self.v)
        self.v += [bl(p) for p in pts]
        self.f.append(tuple(range(n, n + len(pts))))
        self.uv += uv
        self.m.append(1 if lamp else 0)

    @staticmethod
    def spot(strip, u, v):
        hpx = STRIPS[strip][0]
        return (u, 1.0 - (AT[strip] + hpx * (1.0 - min(max(v, 0.0), 1.0))) / SIZE)

    def quad(self, p, strip, along, up, turned=False):
        """p: four corners, anticlockwise from outside, from the lower left. along, up: the metres each side of the
        quad stands for on the strip, (from, to). turned: the strip runs up the quad and not along it."""
        high, long_ = STRIPS[strip][1:]
        if turned:
            c = [(up[0], along[0]), (up[0], along[1]), (up[1], along[1]), (up[1], along[0])]
        else:
            c = [(along[0], up[0]), (along[1], up[0]), (along[1], up[1]), (along[0], up[1])]
        self.face(p, [self.spot(strip, a / long_, b / high) for a, b in c])

    def box(self, x, y, z, strip, sides="NSEWUD", top=None, turned=False, solid=False, fit=True, under=None):
        """x, y, z: (from, to). fit: the strip's whole height is stretched over each face; else its metres are kept
        and the face is cut into courses. turned: the strip's length runs up the box from its foot."""
        (x0, x1), (y0, y1), (z0, z1) = x, y, z
        for s in sides:
            if s in "UD":
                st = (top or strip) if s == "U" else (under or strip)
                h = STRIPS[st][1]
                if s == "U":
                    p = [(x0, y1, z1), (x1, y1, z1), (x1, y1, z0), (x0, y1, z0)]
                else:
                    p = [(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)]
                if x1 - x0 >= z1 - z0:
                    self.quad(p, st, (x0, x1), (0, h))
                else:
                    self.quad(p[1:] + p[:1], st, (z0, z1), (0, h))
                continue
            a0, a1 = (x0, x1) if s in "NS" else (z0, z1)
            corner = {"S": lambda a, b: (a, b, z1), "N": lambda a, b: (a0 + a1 - a, b, z0),
                      "E": lambda a, b: (x1, b, a0 + a1 - a), "W": lambda a, b: (x0, b, a)}[s]
            h = STRIPS[strip][1]
            if turned:
                self.quad([corner(a0, y0), corner(a1, y0), corner(a1, y1), corner(a0, y1)], strip, (0, h), (0, y1 - y0), True)
                continue
            cuts = [y0, y1]
            if not fit:
                k = math.floor(y0 / h + 1e-6) + 1
                while k * h < y1 - 1e-6:
                    cuts.insert(-1, k * h)
                    k += 1
            for lo, hi in zip(cuts, cuts[1:]):
                base = math.floor(lo / h + 1e-6) * h
                self.quad([corner(a0, lo), corner(a1, lo), corner(a1, hi), corner(a0, hi)], strip, (a0, a1),
                          (0, h) if fit else (lo - base, hi - base))
        if solid:
            self.hit(x, y, z)

    def hit(self, x, y, z):
        if self.solid is not None:
            self.solid.box(bl([(q[0] + q[1]) / 2 for q in (x, y, z)]), (x[1] - x[0], z[1] - z[0], y[1] - y[0]), SOLID[0])

    def prow(self, x, y, z_base, z_tip, half, strip):
        """A pointed or blunt nose on a pier in the water, from z_base out to z_tip; half: its half width there."""
        way = 1 if z_tip > z_base else -1
        a, b = (x - 1.50, z_base), (x + 1.50, z_base)
        tip = [(x - half, z_tip), (x + half, z_tip)] if half else [(x, z_tip)]
        ring = [a] + tip + [b]
        for p, q in zip(ring, ring[1:]):
            if way < 0:
                p, q = q, p
            L, h = math.dist(p, q), STRIPS[strip][1]
            self.quad([(p[0], y[0], p[1]), (q[0], y[0], q[1]), (q[0], y[1], q[1]), (p[0], y[1], p[1])], strip, (0, L), (0, min(h, y[1] - y[0])))

        ring = ring if way > 0 else ring[::-1]
        self.face([(p[0], y[1], p[1]) for p in ring], [self.spot("cope", (p[0] - x) / 12.7, 0.5) for p in ring])

    def sign(self, p, which):
        a, n = SIGNS[which]
        self.face(p, [self.spot("signs", u / SIZE, v) for u, v in ((a, 0), (a + n, 0), (a + n, 1), (a, 1))])

    def make(self, name, materials):
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(self.v, [], self.f)
        for m in materials:
            mesh.materials.append(m)
        mesh.polygons.foreach_set("material_index", self.m)
        layer = mesh.uv_layers.new(name="UVMap")
        layer.data.foreach_set("uv", [c for q in self.uv for c in q])
        mesh.update()
        obj = bpy.data.objects.new(name, mesh)
        bpy.context.scene.collection.objects.link(obj)
        return obj


SOLID = [None]


def railing(s, x0, x1, side, posts=True):
    """The stone parapet and the iron rail over it, on the walk's outer edge. side: -1 north, 1 south."""
    z = (RAIL_IN, EDGE) if side > 0 else (-EDGE, -RAIL_IN)
    s.box((x0, x1), (WALK, COPE - 0.09), z, "parapet", "NS")
    s.box((x0, x1), (COPE - 0.09, COPE), (z[0] - 0.03, z[1] + 0.03), "cope", "NSUD")
    m = (z[0] + z[1]) / 2
    s.box((x0, x1), (RAIL_TOP - 0.06, RAIL_TOP), (m - 0.04, m + 0.04), "iron", "NSUD")
    if posts:
        n = max(1, round((x1 - x0) / 6.35))
        for i in range(n):
            px = x0 + (i + 0.5) * (x1 - x0) / n
            s.box((px - 0.04, px + 0.04), (COPE, RAIL_TOP - 0.06), (m - 0.04, m + 0.04), "iron", "NSEW")
    s.hit((x0, x1), (WALK - 0.05, RAIL_TOP), z)


def pylon(s, x0, x1, side, lamp=False, out=0.0):
    z = (RAIL_IN - 0.06, EDGE + out) if side > 0 else (-EDGE - out, -RAIL_IN + 0.06)
    s.box((x0, x1), (WALK, WALK + 1.24), z, "stone", "NSEWU", top="cope", fit=False, solid=True)
    if lamp:
        cx, cz = (x0 + x1) / 2, (z[0] + z[1]) / 2
        s.box((cx - 0.13, cx + 0.13), (WALK + 1.46, WALK + 1.52), (cz - 0.13, cz + 0.13), "iron", "NSEWU")
        light(s, cx, WALK + 1.24, cz, 0.11, 0.22)


def light(s, x, y, z, r, h):
    for a, b in (((x - r, z + r), (x + r, z + r)), ((x + r, z + r), (x + r, z - r)), ((x + r, z - r), (x - r, z - r)), ((x - r, z - r), (x - r, z + r))):
        s.face([(a[0], y, a[1]), (b[0], y, b[1]), (b[0], y + h, b[1]), (a[0], y + h, a[1])], [(0, 0)] * 4, True)
    s.face([(x - r, y, z - r), (x + r, y, z - r), (x + r, y, z + r), (x - r, y, z + r)], [(0, 0)] * 4, True)


def lamp_post(s, x, side):
    pylon(s, x - 0.32, x + 0.32, side)
    z = side * (RAIL_IN + EDGE) / 2
    s.box((x - 0.10, x + 0.10), (WALK + 1.24, WALK + 1.75), (z - 0.10, z + 0.10), "iron", "NSEWU")
    s.box((x - 0.06, x + 0.06), (WALK + 1.75, WALK + 4.35), (z - 0.06, z + 0.06), "iron", "NSEW", solid=True)
    a, b = sorted((z + side * 0.06, z - side * 1.35))
    s.box((x - 0.05, x + 0.05), (WALK + 4.28, WALK + 4.39), (a, b), "iron", "EWUD")
    c = z - side * 1.25
    s.box((x - 0.21, x + 0.21), (WALK + 4.14, WALK + 4.28), (c - 0.21, c + 0.21), "iron", "NSEWUD")
    light(s, x, WALK + 3.87, c, 0.15, 0.27)


PIERS = [   # x, foot, kind, the top of its cap
    (-171.00, 3.50, "bank", GIRD_BOT), (-151.50, -1.50, "bank", GIRD_BOT), (-131.00, -5.50, "river", GIRD_BOT),
    (-94.00, -5.50, "river", CHANNEL_BOT), (-54.00, -5.50, "river", CHANNEL_BOT), (-16.00, -5.50, "river", GIRD_BOT),
    (19.50, -5.50, "walk", GIRD_BOT), (58.00, -1.50, "board", GIRD_BOT), (96.50, -1.50, "park", GIRD_BOT),
    (128.50, 2.50, "bank", GIRD_BOT), (160.00, 10.50, "bank", GIRD_BOT)]


def pier(s, x, foot, kind, top):
    s.box((x - 1.20, x + 1.20), (top - 1.25, top), (-9.60, 9.60), "concrete", "NSEWUD", solid=True)
    low = foot
    if kind == "river":
        low = 3.60
        s.box((x - 1.50, x + 1.50), (foot, 1.60), (-8.30, 8.30), "wet", "EW", fit=True)
        s.box((x - 1.50, x + 1.50), (1.60, 3.30), (-8.30, 8.30), "stone", "EW", fit=True)
        for z0, z1, half in ((-8.30, -10.90, 0.0), (8.30, 9.90, 0.80)):
            s.prow(x, (foot, 1.60), z0, z1, half, "wet")
            s.prow(x, (1.60, 3.36), z0, z1, half, "stone")
        s.box((x - 1.62, x + 1.62), (3.30, 3.60), (-8.45, 8.45), "cope", "NSEWUD")
        s.hit((x - 1.5, x + 1.5), (foot, 3.60), (-8.45, 8.45))
        s.hit((x - 0.8, x + 0.8), (foot, 3.36), (-10.1, 9.9))
    for z in (-6.30, 6.30):
        s.box((x - 1.05, x + 1.05), (low, top - 1.25), (z - 1.15, z + 1.15), "column", "NSEW", turned=True, solid=True)
    if top - 1.25 - low > 13.0:
        s.box((x - 0.70, x + 0.70), (14.20, 15.35), (-5.15, 5.15), "concrete", "EWUD", solid=True)
    if kind == "walk":              # the river walk steps round it: a kerb to sit on
        ring = [(x - 2.3, 9.9), (x + 2.3, 9.9), (x + 3.1, 8.8), (x + 3.1, -8.8), (x + 2.3, -9.9), (x - 2.3, -9.9), (x - 3.1, -8.8), (x - 3.1, 8.8)]
        up = PARK + 0.62
        for p, q in zip(ring, ring[1:] + ring[:1]):
            s.quad([(p[0], foot, p[1]), (q[0], foot, q[1]), (q[0], PARK - 0.6, q[1]), (p[0], PARK - 0.6, p[1])], "wet", (0, math.dist(p, q)), (0, 2.2))
            s.quad([(p[0], PARK - 0.6, p[1]), (q[0], PARK - 0.6, q[1]), (q[0], up, q[1]), (p[0], up, p[1])], "stone", (0, math.dist(p, q)), (0, up - PARK + 0.6))
        s.face([(p[0], up, p[1]) for p in ring], [s.spot("cope", p[1] / 12.7, 0.5) for p in ring])
        s.hit((x - 3.1, x + 3.1), (foot, up), (-8.8, 8.8))
        s.hit((x - 2.3, x + 2.3), (foot, up), (-9.9, 9.9))
    if kind == "board":             # the park's notice board and the light over it
        s.box((x + 1.05, x + 1.18), (PARK + 1.0, PARK + 2.3), (5.50, 7.10), "steel", "NSEUD", solid=True)
        s.sign([(x + 1.19, PARK + 1.1, 7.0), (x + 1.19, PARK + 1.1, 5.6), (x + 1.19, PARK + 2.2, 5.6), (x + 1.19, PARK + 2.2, 7.0)], "board")
        s.box((x + 1.05, x + 1.45), (PARK + 2.95, PARK + 3.05), (6.10, 6.50), "steel", "NSEUD")
        light(s, x + 1.25, PARK + 2.75, 6.30, 0.13, 0.20)


def haunches(s, girders, solid=False):
    """The girders' deeper bellies over the main channel, x -94 to -54."""
    line = [(-100.0, GIRD_BOT), (-94.0, CHANNEL_BOT), (-86.0, 26.08), (-78.0, 26.62), (-70.0, 26.62), (-62.0, 26.08), (-54.0, CHANNEL_BOT), (-48.0, GIRD_BOT)]
    for z in girders:
        a, b = z - 0.20, z + 0.20
        for (x0, y0), (x1, y1) in zip(line, line[1:]):
            t = GIRD_BOT
            for p, along in (([(x0, y0, b), (x1, y1, b), (x1, t, b), (x0, t, b)], (x0, x1)), ([(x1, y1, a), (x0, y0, a), (x0, t, a), (x1, t, a)], (x1, x0))):
                uv = [s.spot("steel", m / STRIPS["steel"][1], h / STRIPS["steel"][2]) for m, h in zip((along[0], along[1], along[1], along[0]), (0.1, 0.1, 0.5, 0.5))]
                keep = [k for k in range(4) if p[k] != p[(k + 1) % 4]]      # (three corners where the belly meets the girder's underside)
                s.face([p[k] for k in keep], [uv[k] for k in keep])
            s.quad([(x0, y0, a), (x1, y1, a), (x1, y1, b), (x0, y0, b)], "steel", (x0, x1), (0.1, 0.5))
        if solid:
            s.hit((-97.0, -83.0), (25.9, GIRD_BOT), (a, b))
            s.hit((-65.0, -51.0), (25.9, GIRD_BOT), (a, b))


def near(s):
    # Girders, the beams between them and the brackets under the walks
    for z in GIRDERS:
        s.box((W_END + 6.0, E_END - 6.0), (GIRD_BOT, GIRD_TOP), (z - 0.20, z + 0.20), "web", "NSUD", top="steel", under="steel", solid=True)      # (its top is under the slab; without it tools/land_solid.gd looks down into a hollow girder)
    haunches(s, GIRDERS, True)
    bays = 29
    for i in range(1, bays):
        x = W_END + 6.0 + i * (E_END - W_END - 12.0) / bays
        s.box((x - 0.12, x + 0.12), (GIRD_BOT + 0.35, GIRD_BOT + 1.45), (GIRDERS[0], GIRDERS[-1]), "steel", "EWD", solid=True)
        for sg in (-1, 1):
            a, b, c = (x, GIRD_BOT + 0.40, sg * 8.80), (x, SLAB, sg * 10.85), (x, SLAB, sg * 8.80)
            e = 0.10
            for dx, ring in ((e, (a, b, c)), (-e, (a, c, b))):
                ring = ring if (sg < 0) == (dx > 0) else ring[::-1]
                ring = ring if dx > 0 else ring
                s.face([(x + dx, p[1], p[2]) for p in ring], [s.spot("steel", p[2] / 12.7, 0.3 + 0.2 * (p[1] - 27)) for p in ring])
            lo = [(x - e, a[1], a[2]), (x + e, a[1], a[2]), (x + e, b[1], b[2]), (x - e, b[1], b[2])]
            s.quad(lo if sg > 0 else lo[::-1], "steel", (0, 0.2), (0.1, 0.5))

    # The stone edge that covers the slab's sides, left out at the lift's gangway and the overlook
    for sg, runs in ((-1, ((W_END, BAY[0]), (BAY[1], E_END))), (1, ((W_END, LIFT_X - 1.60), (LIFT_X + 1.60, E_END)))):
        for x0, x1 in runs:
            z = (EDGE, EDGE + 0.12) if sg > 0 else (-EDGE - 0.12, -EDGE)
            s.box((x0, x1), (28.58, 29.36), z, "fascia", "NEWUD" if sg < 0 else "SEWUD", top="cope", under="concrete")

    # Railings: end stones, the lift's opening, the overlook
    e = 0.60
    for sg in (-1, 1):
        for x0 in (W_END, E_END - e):
            pylon(s, x0, x0 + e, sg)
    lamps_n, lamps_s = (-168.0, -106.0, -44.0, 18.0, 80.0, 142.0), (-137.0, -75.0, -13.0, 49.0, 115.0, 173.0)
    for sg, lamps, stops in ((-1, lamps_n, [BAY]), (1, lamps_s, [(LIFT_X - LIFT_HALF - 0.5, LIFT_X + LIFT_HALF + 0.5)])):
        cuts = [(W_END, W_END + e)] + sorted([(x - 0.32, x + 0.32) for x in lamps] + stops) + [(E_END - e, E_END)]
        for a, b in zip(cuts, cuts[1:]):
            railing(s, a[1], b[0], sg)
        for x in lamps:
            lamp_post(s, x, sg)
    pylon(s, LIFT_X - LIFT_HALF - 0.5, LIFT_X - LIFT_HALF, 1, True)
    pylon(s, LIFT_X + LIFT_HALF, LIFT_X + LIFT_HALF + 0.5, 1, True)

    # The overlook over the main channel's east pier
    x0, x1 = BAY
    zo = -12.55
    s.box((x0, x1), (WALK - 0.40, WALK), (zo, -EDGE), "fascia", "NEWUD", top="paving", under="concrete", solid=True)
    for x in (x0 + 0.5, (x0 + x1) / 2, x1 - 0.5):
        s.quad([(x + 0.15, 27.30, -8.80), (x - 0.15, 27.30, -8.80), (x - 0.15, 29.03, -12.30), (x + 0.15, 29.03, -12.30)], "steel", (0, 0.3), (0, 0.5))
        for dx in (-0.15, 0.15):
            r = [(x + dx, 27.30, -8.80), (x + dx, 29.03, -12.30), (x + dx, 29.03, -8.80)]
            s.face(r if dx < 0 else r[::-1], [s.spot("steel", p[2] / 12.7, 0.5) for p in r])
    s.box((x0, x1), (WALK, COPE), (zo, zo + 0.34), "parapet", "NS")
    s.box((x0 - 0.03, x1 + 0.03), (COPE, COPE + 0.09), (zo - 0.03, zo + 0.37), "cope", "NSEWUD")
    s.hit((x0, x1), (WALK, COPE + 0.09), (zo, zo + 0.34))
    for a, b in ((x0, x0 + 0.40), (x1 - 0.40, x1)):
        s.box((a, b), (WALK, COPE), (zo + 0.34, -RAIL_IN + 0.04), "parapet", "EWS")
        s.box((a, b), (COPE, COPE + 0.09), (zo + 0.37, -RAIL_IN + 0.07), "cope", "EWSU")
        s.hit((a, b), (WALK, COPE + 0.09), (zo + 0.34, -RAIL_IN))
    mx = (x0 + x1) / 2
    s.box((mx - 0.95, mx + 0.95), (WALK, WALK + 0.45), (zo + 0.42, zo + 0.90), "stone", "NSEWU", top="cope", fit=False, solid=True)
    s.sign([(mx - 0.45, COPE + 0.095, zo + 0.32), (mx + 0.45, COPE + 0.095, zo + 0.32), (mx + 0.45, COPE + 0.095, zo + 0.04), (mx - 0.45, COPE + 0.095, zo + 0.04)], "plaque")

    # Abutments: a plain one on the farm side, a stepped one in the town
    s.box((W_END, W_END + 6.0), (15.40, SLAB - 0.02), (-10.90, 10.90), "stone", "NSED", fit=False, solid=True)
    for sg in (-1, 1):
        z = sorted((sg * 10.90, sg * 11.70))
        s.box((W_END, W_END + 3.6), (17.60, 28.50), z, "stone", "SEUD" if sg > 0 else "NEUD",      # (its inner face is against the abutment)
              top="cope", fit=False, solid=True)
    s.box((W_END + 0.4, W_END + 1.5), (28.50, 29.75), (11.20, 11.68), "steel", "NSEWU", solid=True)
    s.box((E_END - 6.0, E_END), (17.60, SLAB - 0.02), (-10.90, 10.90), "stone", "NSWD", fit=False, solid=True)
    for a, b, top, z in ((3.4, 0.0, 28.50, (-12.30, -10.90)), (5.0, 3.4, 26.40, (-12.00, -10.90))):      # (the lower step ends where the higher begins)
        s.box((E_END - a, E_END - b), (17.60, top), z, "stone", "NWUD", top="cope", fit=False, solid=True)
    # The landing at the stair's head, level with the walk, and the wall along its open side
    s.box((E_END, LAND_X), (26.40, WALK), (EDGE, STAIR_N), "stone", "EUD", top="paving", fit=False, solid=True)
    s.box((E_END, STAIR_X), (26.40, WALK), (EDGE, STAIR_N), "stone", "S", fit=False)      # (its south face as far as the stair's own landing, which covers the rest)
    s.box((STAIR_X, LAND_X), (26.40, WALK), (STAIR_N, STAIR_S), "stone", "SEUWD", top="paving", fit=False, solid=True)
    s.box((E_END - 0.34, E_END), (26.40, WALK), (EDGE, STAIR_N), "stone", "NSWD", fit=False, solid=True)
    s.box((E_END - 0.34, E_END), (WALK, COPE), (EDGE, STAIR_N), "parapet", "NSEW")
    s.box((E_END - 0.37, E_END + 0.03), (COPE, COPE + 0.09), (EDGE + 0.03, STAIR_N), "cope", "NSEWUD")
    s.hit((E_END - 0.34, E_END), (WALK, COPE + 0.09), (EDGE, STAIR_N))

    for p in PIERS:
        pier(s, *p)
    # The flood gauge on the main channel's east pier
    g = -54.0 + 1.06
    s.sign([(g, 4.0, 6.10), (g, 7.6, 6.10), (g, 7.6, 6.60), (g, 4.0, 6.60)][::-1], "gauge")


def far(s):
    for sg in (-1, 1):
        z = (EDGE - 0.36, EDGE + 0.10) if sg > 0 else (-EDGE - 0.10, -EDGE + 0.36)
        out = "S" if sg > 0 else "N"
        s.box((W_END, E_END), (SLAB - 0.10, WALK), z, "fascia", out)
        s.box((W_END, E_END), (WALK, WALK + 1.0), z, "parapet", "NSU", top="cope")
        g = sg * 8.60
        s.box((W_END + 6.0, E_END - 6.0), (GIRD_BOT, GIRD_TOP), (g - 0.20, g + 0.20), "web", out)
        line = [(-100.0, GIRD_BOT), (-94.0, CHANNEL_BOT), (-78.0, 26.62), (-70.0, 26.62), (-54.0, CHANNEL_BOT), (-48.0, GIRD_BOT)]
        for (x0, y0), (x1, y1) in zip(line, line[1:]):
            p = [(x0, y0, g), (x1, y1, g), (x1, GIRD_BOT, g), (x0, GIRD_BOT, g)]
            if y0 == GIRD_BOT:
                p, uv = [p[0], p[1], p[2]], 3
            elif y1 == GIRD_BOT:
                p, uv = [p[0], p[1], p[3]], 3
            s.face(p if sg > 0 else p[::-1], [s.spot("steel", q[0] / 12.7, 0.5) for q in p])
    s.box((W_END, W_END + 6.0), (17.60, SLAB), (-11.0, 11.0), "stone", "NSE")
    s.box((E_END - 6.0, E_END), (17.60, SLAB), (-11.0, 11.0), "stone", "NSW")
    s.box((BAY[0], BAY[1]), (WALK - 0.4, COPE), (-12.55, -EDGE), "parapet", "NEW")
    for x, foot, kind, top in PIERS:
        s.box((x - 1.20, x + 1.20), (top - 1.25, top), (-9.60, 9.60), "concrete", "NSEW")
        low = 3.3 if kind == "river" else foot
        for z in (-6.30, 6.30):
            s.box((x - 1.05, x + 1.05), (low, top - 1.25), (z - 1.15, z + 1.15), "column", "NSEW", turned=True)
        if kind == "river":
            s.box((x - 1.50, x + 1.50), (-1.0, 3.5), (-9.60, 9.10), "stone", "NSEWU", top="cope")


def export(obj, solid, name, notes):
    out = os.path.join(oc.ROOT, "mods", "base", "models", name + ".glb")
    bpy.ops.export_scene.gltf(filepath=out, export_format="GLB", export_yup=True, export_apply=True, export_materials="EXPORT",
                              export_normals=True, export_texcoords=True, export_image_format="AUTO", export_animations=False,
                              export_cameras=False, export_lights=False)
    pieces = [obj] + ([solid.obj] if solid else [])
    pts = [v.co for o in pieces for v in o.data.vertices]
    parts = [{"name": o.name, "triangles": sum(len(p.vertices) - 2 for p in o.data.polygons), "roles": [m.name for m in o.data.materials]} for o in pieces]
    record = {"model": name, "file": "mods/base/models/%s.glb" % name, "bytes": os.path.getsize(out), "blender": bpy.app.version_string,
              "triangles": parts[0]["triangles"], "solid_triangles": parts[1]["triangles"] if solid else 0, "surfaces": len(parts[0]["roles"]),
              "image": "painted, %d x %d" % tuple(bpy.data.images[0].size), "size_m": [round(max(p[i] for p in pts) - min(p[i] for p in pts), 3) for i in range(3)],
              "notes": notes, "parts": parts}
    with open(os.path.join(oc.ROOT, "art", "data", name + ".json"), "w", encoding="utf-8") as f:
        json.dump(record, f, indent=2)
    print("OC_BUILD %s: %d triangles, %d surfaces, solid %d, %d bytes" % (name, record["triangles"], record["surfaces"], record["solid_triangles"], record["bytes"]))


def pictures(name, solid):
    import mathutils
    if solid:
        solid.obj.hide_render = True
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_WORKBENCH"
    sc.display.shading.light = "STUDIO"
    sc.display.shading.color_type = "TEXTURE"
    sc.render.resolution_x, sc.render.resolution_y = 960, 540
    sc.world = bpy.data.worlds.new("World")
    sc.world.color = (0.35, 0.37, 0.4)
    data = bpy.data.cameras.new("cam")
    data.lens, data.clip_end = 38, 2000
    cam = bpy.data.objects.new("cam", data)
    sc.collection.objects.link(cam)
    sc.camera = cam
    for label, at, to in (("front", (228.0, 48.0, 100.0), (40.0, 14.0, 0.0)), ("back", (-150.0, 9.0, -105.0), (-30.0, 18.0, 0.0))):
        cam.location = bl(at)
        cam.rotation_euler = (mathutils.Vector(bl(to)) - cam.location).to_track_quat("-Z", "Y").to_euler()
        sc.render.filepath = os.path.join(oc.ROOT, "art", "data", "%s_%s.png" % (name, label))
        bpy.ops.render.render(write_still=True)


def painted_material(path, size):
    m = bpy.data.materials.new("painted")
    m.use_nodes = True
    tree = m.node_tree
    bsdf = tree.nodes.get("Principled BSDF")
    bsdf.inputs["Roughness"].default_value = 0.88
    bsdf.inputs["Metallic"].default_value = 0.0
    tex = tree.nodes.new("ShaderNodeTexImage")
    tex.image = paint_sheet(path, size)
    tree.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    tree.nodes.active = tex
    return m


def build():
    tmp = os.path.join(bpy.app.tempdir, "oxgate_gorge_bridge_painted.png")
    oc.reset()
    SOLID[0] = oc.mat("concrete", "#98948b")
    solid = oc.Part("solid-colonly")
    s = Shape(solid)
    near(s)
    solid.finish()
    obj = s.make("oxgate_gorge_bridge", [painted_material(tmp, 512), oc.mat("lamp", "#f3e4b2", rough=0.28)])
    export(obj, solid, "oxgate_gorge_bridge",
           "Main Street's bridge over the gorge, 381 m from land to land, less what the road system draws (the road at 29.28, the walks at "
           "29.43 out to 11.0 m each side, their slab). Stands at x -8253.5, y 0 (the water), z 7950. Girders, eleven piers, abutments, stone "
           "edge, railings with twelve lamps, an overlook on the north. The south railing opens 2.50 m round x -8177 for the lift's gangway; "
           "a landing at 29.43 takes the walk's end round to the stair's open end at x -8062 and on to x -8061. One painted image and one "
           "lamp surface. Far version: oxgate_gorge_bridge_far.")
    pictures("oxgate_gorge_bridge", solid)

    oc.reset()
    s = Shape()
    far(s)
    obj = s.make("oxgate_gorge_bridge_far", [painted_material(tmp.replace(".png", "_far.png"), 256)])
    export(obj, None, "oxgate_gorge_bridge_far",
           "The far version of oxgate_gorge_bridge: the same place and zero, one surface, no solid. No lamps, rails, beams or landing.")
    pictures("oxgate_gorge_bridge_far", None)


if __name__ == "__main__":
    build()
