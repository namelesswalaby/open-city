"""Small painted houses, on top of art/lib/oc_painter.py: whole walls painted as one picture each, the things people hang in
their windows and leave on their porches, and the few shapes a gabled house is made of. Used by art/*_painted.py houses.

A Wall is one side of a house as one piece of the sheet, at its true proportions, windows and all. It is painted in the
house's own metres (x or z along, y up) and then any part of it can be put on the model: the doorway is left out of the near
model and left in on the far one, so a wall costs four or five faces near and one far off.

    front = Wall(s, "south", -3.6, 3.6, 0.5, 7.0, 300, "front")      # which way it faces, from, to, bottom, top, pixels wide
    front.siding("#d9c6b4")
    front.window(-1.85, 1.33, 2.77, 1.75, st, hang="sheet", life=("cat",))
    ...
    front.holed(k, 5.2, [(1.6, 1.08, 0.55, 2.73)], top=3.85)          # on the model, less a doorway
    front.gable(k, 5.2, 3.85, 6.95)
"""
import math
import os

import numpy as np

import oc_painter as op
from oc_painter import NIGHT, RUST, SOOT, STAIN, flip, mix, pane, ramp

AWAY = {"south": 1, "east": 1, "north": -1, "west": -1}
TURNED = ("north", "east")                       # seen from outside, these run from high to low


class Wall:
    def __init__(self, s, way, a0, a1, y0, y1, wide, name):
        self.way, self.a0, self.a1, self.y0, self.y1 = way, a0, a1, y0, y1
        mw, mh = a1 - a0, y1 - y0
        self.r = s.place(wide, max(8, round(wide / mw * mh)), mw, mh, name=name)

    # --- painting: a is the house's own x or z
    def x(self, a):
        return self.a1 - a if self.way in TURNED else a - self.a0

    def span(self, a, b):
        return tuple(sorted((self.x(a), self.x(b))))

    def box(self, a, b, y0, y1, soft=0.0):
        x0, x1 = self.span(a, b)
        return self.r.box(x0, y0 - self.y0, x1, y1 - self.y0, soft)

    def cut(self, a, b, y0, y1, name):
        x0, x1 = self.span(a, b)
        return self.r.cut(max(0, x0), max(0, y0 - self.y0), min(self.r.mw, x1), min(self.r.mh, y1 - self.y0), name)

    def boards(self, colour, board=0.16, worn=0.3):
        op.siding(self.r, colour, board, worn)

    def peel(self, amount, bare="#a08f78", under="#8d8a80"):
        """Paint let go in patches, more of it low down and along the boards."""
        r = self.r
        low = 1 - ramp(r.Y, 0.2, r.mh * 0.8)
        n = r.noise(0.9, 0.35, 4)
        m = ramp(n + 0.10 * low, 0.78 - amount * 0.30, 0.84 - amount * 0.30)
        r.fill(mix(bare, under, 0.5), m, 0.75)
        r.shade(m * r.noise(0.5, 0.05, 2), SOOT, 0.5)

    def grime(self, eave=None, foot=0.45, green=0.0):
        """Shade under the eaves, mud splashed up, moss on a side that never dries."""
        r = self.r
        if eave is not None:
            e = eave - self.y0
            r.shade(np.where(r.Y < e, ramp(r.Y, e - 0.75, e), 0) * np.ones_like(r.X), SOOT, 0.55)
        n = 0.45 + 0.65 * r.noise(0.5, 0.35)
        r.shade((1 - ramp(r.Y, 0.0, 0.9)) * n, SOOT, foot)
        if green:
            r.fill("#77804f", (1 - ramp(r.Y, 0.1, 1.5)) * ramp(r.noise(0.35, 0.25), 0.45, 0.7), green)

    def corners(self, trim, wide=0.14, top=None):
        r = self.r
        t = (top or self.y1) - self.y0
        for a, b in ((0, wide), (r.mw - wide, r.mw)):
            r.fill(trim, r.box(a, 0, b, t))
            r.shade(r.box(a, 0, b, t) * r.noise(0.2, 0.7), STAIN, 0.3)
        r.shade(r.box(wide, 0, wide + 0.05, t), SOOT, 0.55)
        r.shade(r.box(r.mw - wide - 0.03, 0, r.mw - wide, t), SOOT, 0.35)

    def band(self, y0, y1, colour, a=None, b=None):
        a, b = self.a0 if a is None else a, self.a1 if b is None else b
        r = self.r
        r.fill(colour, self.box(a, b, y0, y1))
        r.light(self.box(a, b, y1 - 0.03, y1), "#fffdf0", 0.35)
        r.shade(self.box(a, b, y0 - 0.07, y0), SOOT, 0.55)

    def pipe(self, a, y0, y1, colour="#d8d2c2", w=0.09):
        r = self.r
        x = self.x(a)
        b = (y0 - self.y0, y1 - self.y0)
        r.shade(r.box(x + w * 0.4, b[0], x + w * 1.4, b[1]), SOOT, 0.55)
        r.fill(colour, r.box(x - w / 2, b[0], x + w / 2, b[1]))
        r.light(r.box(x - w * 0.3, b[0], x - w * 0.05, b[1]), "#ffffff", 0.4)
        r.shade(r.box(x + w * 0.2, b[0], x + w / 2, b[1]), SOOT, 0.5)
        for y in np.arange(b[0] + 0.4, b[1], 1.3):
            r.shade(r.box(x - w * 0.7, y, x + w * 0.7, y + 0.05), SOOT, 0.7)

    def drips(self, places, colour=STAIN, a=0.4):
        for q, y, l in places:
            self.r.drip(self.x(q), y - self.y0, l, self.r.rng.uniform(0.06, 0.12), colour, a)

    def window(self, mid, sill, head, w, st, hang="lace", life=(), lights=1, glow=0.0, name="window", cross=False):
        window(self.cut(mid - w / 2 - 0.13, mid + w / 2 + 0.13, sill - 0.16, head + 0.18, name), st, hang, life, lights, glow, cross)

    def doorway(self, mid, w, sill, head, st, name="doorway", hall="#5a4a3a", dark=False):
        """The casing, and in the opening what the far copy shows of the hall."""
        q = self.cut(mid - w / 2 - 0.14, mid + w / 2 + 0.14, sill, head + 0.17, name)
        q.fill(st["trim"])
        q.raised(0, 0, q.mw, q.mh, 0.03)
        q.light(q.box(0, q.mh - 0.04, q.mw, q.mh), "#fffdf0", 0.5)
        m = q.box(0.14, 0, q.mw - 0.14, q.mh - 0.17)
        q.fill(NIGHT if dark else hall, m)
        q.shade(m * ramp(np.abs(q.X - q.mw / 2), 0.1, w * 0.55), NIGHT, 0.7)
        q.shade(m * (1 - ramp(q.Y, 0.0, 0.35)), NIGHT, 0.4)

    # --- on the model
    def uv(self, a, b, y0, y1):
        x0, x1 = self.span(a, b)
        return self.r.uv(x0, y0 - self.y0, x1, y1 - self.y0)

    def flat(self, k, at, a, b, y0, y1, **q):
        even(k, 0.80, 1.0, self.y0, self.y1)
        getattr(k, self.way)(a, b, y0, y1, at, self.uv(a, b, y0, y1), **q)
        k.even[-1][0].append(len(k.quads))

    def holed(self, k, at, holes=(), a=None, b=None, bottom=None, top=None, **q):
        from oc_game import wall_pieces
        for p0, p1, y0, y1 in wall_pieces(self.a0 if a is None else a, self.a1 if b is None else b, self.y0 if bottom is None else bottom,
                                          self.y1 if top is None else top, holes):
            self.flat(k, at, p0, p1, y0, y1, **q)

    def shape(self, k, at, pts, **q):
        """Four corners (a, y), from the bottom left as seen, wherever they are on this wall."""
        ps = [(a, y, at) if self.way in ("south", "north") else (at, y, a) for a, y in pts]
        us = []
        for a, y in pts:
            u = self.r.uv(self.x(a), y - self.y0, self.x(a), y - self.y0)
            us.append((u[0], u[1]))
        even(k, 0.80, 1.0, self.y0, self.y1)
        k.quad_uv(ps, us, **q)
        k.even[-1][0].append(len(k.quads))

    def gable(self, k, at, eave, ridge, a0=None, a1=None, **q):
        a0, a1 = self.a0 if a0 is None else a0, self.a1 if a1 is None else a1
        if self.way in TURNED:
            a0, a1 = a1, a0
        m, e = (a0 + a1) / 2, 0.02 if a1 > a0 else -0.02
        self.shape(k, at, [(a0, eave), (a1, eave), (m + e, ridge), (m - e, ridge)], **q)


def even(k, low, high, y0, y1):
    """The faces added next are one wall cut round its doors: bake() gives them a shade that runs evenly from y0 to y1, or each piece's own
    baked corners would show where the cuts are. What is dark on such a wall is painted there."""
    if not hasattr(k, "even"):
        k.even = []
    k.even.append(([len(k.quads)], low, high, y0, y1))


def bake(k, **q):
    k.bake(**q)
    for (a, b), low, high, y0, y1 in getattr(k, "even", []):
        for i in range(a, b):
            k.colours[i] = [np.clip(np.array([1.0, 0.985, 0.965]) * v, 0, 1)
                            for v in (low + (high - low) * (p[1] - y0) / (y1 - y0) for p in k.quads[i][0])]


# ------------------------------------------------------------------ what hangs in a window
CLOTHS = {"stripes": ("#d8d4c6", "#5c7f9a"), "flowers": ("#e8c9c0", "#b04a4a"), "stars": ("#37456e", "#e8d27a"), "plain": ("#b9b2a4", "#8b8478"),
          "tartan": ("#8c3b34", "#2f4a40"), "ducks": ("#a9c4c0", "#d9a13f"), "camo": ("#75794f", "#474a31")}


def cloth(q, x0, y0, x1, y1, kind):
    """A bedsheet somebody pinned up: a pattern off a bed, a sag along the top, folds, one corner let go."""
    a, b = CLOTHS[kind]
    w, h = x1 - x0, y1 - y0
    t = (q.X - x0) / w
    top = y1 - 0.10 * h * np.abs(np.sin(t * math.pi * 2.5)) * (0.4 + 0.6 * t)
    bottom = y0 + 0.16 * h * np.clip(1 - t * 2.6, 0, 1) ** 1.5
    m = q.box(x0, y0, x1, y1) * (q.Y < top) * (q.Y > bottom)
    q.fill(a, m)
    if kind == "stripes":
        q.fill(b, m * ((q.X / 0.13) % 1 < 0.45), 0.85)
    elif kind == "tartan":
        q.fill(b, m * ((q.X / 0.22) % 1 < 0.4), 0.6)
        q.fill(b, m * ((q.Y / 0.22) % 1 < 0.4), 0.6)
        q.fill("#d9c27a", m * ((q.X / 0.22) % 1 < 0.08), 0.6)
    elif kind != "plain":
        gx, gy = 0.21, 0.19
        row = np.floor(q.Y / gy)
        d = np.sqrt((((q.X / gx + 0.5 * (row % 2)) % 1 - 0.5) * gx) ** 2 + ((q.Y / gy % 1 - 0.5) * gy) ** 2)
        q.fill(b, m * (d < (0.075 if kind == "camo" else 0.055)), 0.9)
        if kind == "flowers":
            q.fill("#f2dc8c", m * (d < 0.02))
    q.shade(m * (0.5 + 0.5 * np.sin(q.X * 23 + q.Y * 2.0)), "#6a5a4c", 0.42)
    q.light(m * ramp(q.Y, y0, y1), "#fff4dc", 0.10)


def hang_in(q, x0, y0, x1, y1, st, hang, n=0):
    w, h = x1 - x0, y1 - y0
    c = st.get("cloth", "#f3ead6")
    kind, _, more = hang.partition(":")
    if kind == "sheet":
        cloth(q, x0, y0, x1, y1, more or "stripes")
    elif kind == "blind":
        b = y1 - h * float(more or (0.32, 0.62, 0.45)[n % 3])
        q.fill(c, q.box(x0, b, x1, y1))
        q.shade(q.box(x0, b, x1, y1) * ((q.Y / 0.055) % 1 < 0.3), SOOT, 0.35)       # slats
        q.fill(mix(c, "#6b4a1c", 0.45), q.box(x0, b, x1, b + 0.04))
        q.shade(q.box(x0, b - 0.08, x1, b), NIGHT, 0.5)
    elif kind == "roller":
        b = y1 - h * float(more or 0.5)
        q.fill(c, q.box(x0, b, x1, y1))
        q.fill(mix(c, "#6b4a1c", 0.45), q.box(x0, b, x1, b + 0.05))
        q.shade(q.box(x0, b - 0.08, x1, b), NIGHT, 0.5)
    elif kind in ("lace", "drape"):
        t = np.clip((q.Y - y0) / h, 0, 1)
        back = (0.20, 0.30, 0.25)[n % 3]
        swing = back + (0.5 - back) * ramp(t, 0.35, 1.0) ** 1.6 if kind == "lace" else back + 0.02 * np.sin(t * 9)
        m = q.box(x0, y0, x1, y1) * np.maximum(q.X < x0 + w * swing, q.X > x1 - w * swing)
        q.fill(c, m, 0.75 if kind == "lace" else 0.94)
        q.shade(m * (0.5 + 0.5 * np.sin(q.X * 40 + q.Y * 3)), "#7d7466", 0.42)
        if kind == "lace":
            q.fill("#fffaf0", q.box(x0, y1 - h * 0.13, x1, y1), 0.7)
        else:
            q.fill(mix(c, "#000000", 0.25), q.box(x0, y1 - h * 0.12, x1, y1))
    elif kind == "foil":                                                         # kitchen foil, for somebody who works nights
        m = q.box(x0, y0, x1, y1)
        q.fill("#aeb4b6", m)
        g = q.noise(0.16, 0.14, 2)
        q.light(m * ramp(g, 0.55, 0.75), "#ffffff", 0.75)
        q.shade(m * (1 - ramp(g, 0.25, 0.48)), "#4a5358", 0.65)
        q.shade(q.box(x0 + w * 0.48, y0, x0 + w * 0.50, y1), SOOT, 0.7)
    elif kind == "ply":
        m = q.box(x0 - 0.05, y0 - 0.04, x1 + 0.05, y1 + 0.03)
        q.fill("#b08b5a", m)
        q.shade(m * q.noise(0.9, 0.05, 2), "#6b4a2c", 0.6)
        q.shade(m * (np.abs(q.X - (x0 + w * 0.55)) < 0.012), NIGHT, 0.8)
        q.shade(m * ramp(q.noise(0.3, 0.5), 0.5, 0.8), STAIN, 0.5)
    elif kind == "card":                                                         # one pane gone, and the box it was mended with
        m = q.box(x0, y0, x0 + w, y0 + h * 0.46)
        q.fill("#a98357", m)
        q.shade(m * ((q.X / 0.03) % 1 < 0.4), "#6b4a2c", 0.22)
        q.fill("#c9bd9c", q.box(x0, y0 + h * 0.20, x1, y0 + h * 0.27))


def life_in(q, x0, y0, x1, y1, what, n=0):
    """Whoever lives here, on the sill."""
    w, h, c = x1 - x0, y1 - y0, (x0 + x1) / 2
    if what == "plant":
        a = c - 0.15
        q.fill("#a5512f", q.poly([(a + 0.04, y0), (a + 0.26, y0), (a + 0.30, y0 + 0.18), (a, y0 + 0.18)]))
        for i in range(9):
            d = (i - 4) * 0.07
            q.fill(("#5d8a45", "#7da657", "#476f3a")[i % 3], q.line(a + 0.15, y0 + 0.16, a + 0.15 + d, y0 + 0.52 - abs(d) * 0.5, 0.05))
    elif what == "cat":
        a = x0 + w * 0.62
        for col, g in (("#2a2624", 1.0), ("#3d3632", 0.80)):
            q.fill(col, q.oval(a, y0 + 0.14, 0.13 * g, 0.17 * g))
            q.fill(col, q.oval(a + 0.02, y0 + 0.36, 0.085 * g, 0.08 * g))
        for s in (-1, 1):
            q.fill("#2a2624", q.poly([(a + 0.02 + s * 0.085, y0 + 0.38), (a + 0.02 + s * 0.07, y0 + 0.50), (a + 0.02 + s * 0.01, y0 + 0.42)]))
            q.fill("#d9c94f", q.oval(a + 0.02 + s * 0.032, y0 + 0.37, 0.013, 0.016))
        q.fill("#2a2624", q.line(a - 0.10, y0 + 0.05, a - 0.26, y0 + 0.03, 0.05))
    elif what == "lamp":
        q.fill("#ffdf9a", q.oval(c, y0 + 0.50, 0.40, 0.40, 0.9), 0.45)
        q.fill("#f7cf7a", q.poly([(c - 0.16, y0 + 0.42), (c + 0.16, y0 + 0.42), (c + 0.09, y0 + 0.64), (c - 0.09, y0 + 0.64)]))
        q.fill("#7a4a24", q.box(c - 0.025, y0, c + 0.025, y0 + 0.42))
    elif what == "tv":
        q.fill("#7fb2d6", q.oval(c, y0 + h * 0.3, w * 0.55, h * 0.40, 0.8), 0.55)
        q.fill("#cfe8f2", q.box(c - 0.19, y0 + 0.10, c + 0.19, y0 + 0.36), 0.85)
    elif what == "drawings":                                                     # a child's, taped up to be seen from the road
        for i, (dx, dy, a, b) in enumerate(((-0.30, 0.12, "#d8482f", "#3f6fb0"), (0.02, 0.18, "#4f8c44", "#e0a92e"), (-0.12, 0.52, "#3f6fb0", "#d8482f"))):
            x, y = c + dx * w * 0.9, y0 + dy
            q.fill("#f6f1e2", q.box(x, y, x + 0.26, y + 0.31))
            q.fill(a, q.oval(x + 0.13, y + 0.19, 0.075, 0.07))
            q.fill(b, q.box(x + 0.04, y + 0.03, x + 0.22, y + 0.10))
            q.fill("#e8c53a", q.oval(x + 0.21, y + 0.26, 0.03, 0.03))
    elif what == "stars":
        for i in range(9):
            a, b = x0 + w * (0.1 + 0.8 * ((i * 0.382) % 1)), y0 + h * (0.12 + 0.76 * ((i * 0.618) % 1))
            q.fill(("#f2e27a", "#e98fae", "#8fd0c0")[i % 3], np.maximum(q.box(a - 0.05, b - 0.015, a + 0.05, b + 0.015), q.box(a - 0.015, b - 0.05, a + 0.015, b + 0.05)))
    elif what == "bottles":
        for i, col in enumerate(("#4d7a43", "#8a5a24", "#4d7a43", "#a9c0bc", "#8a5a24")):
            a = x0 + w * (0.12 + 0.19 * i)
            q.fill(col, q.box(a - 0.035, y0, a + 0.035, y0 + 0.17))
            q.fill(col, q.box(a - 0.014, y0 + 0.17, a + 0.014, y0 + 0.26))
    elif what == "trophies":
        for i in range(3):
            a, k = x0 + w * (0.22 + 0.28 * i), 0.8 + 0.25 * (i % 2)
            q.fill("#5e3e25", q.box(a - 0.05, y0, a + 0.05, y0 + 0.06))
            q.fill("#d9b04a", q.box(a - 0.012, y0 + 0.06, a + 0.012, y0 + 0.20 * k))
            q.fill("#e8c860", q.oval(a, y0 + 0.24 * k, 0.055, 0.07 * k))
    elif what == "guitar":
        a = x0 + w * 0.42
        q.fill("#a5602c", q.oval(a, y0 + 0.18, 0.15, 0.17))
        q.fill("#a5602c", q.oval(a, y0 + 0.40, 0.11, 0.12))
        q.fill("#241812", q.oval(a, y0 + 0.30, 0.045, 0.045))
        q.fill("#3c2616", q.box(a - 0.025, y0 + 0.34, a + 0.025, y0 + min(h, 0.95)))
    elif what == "boxes":
        for i, (a, b, d, e) in enumerate(((0.02, 0.0, 0.40, 0.30), (0.45, 0.0, 0.42, 0.36), (0.12, 0.30, 0.38, 0.26), (0.5, 0.36, 0.34, 0.24))):
            q.fill(("#b08b5a", "#a07a4a", "#bb9868", "#98744a")[i], q.box(x0 + w * a, y0 + b, x0 + w * (a + d), y0 + b + e))
            q.fill("#cfc19c", q.box(x0 + w * a, y0 + b + e * 0.45, x0 + w * (a + d), y0 + b + e * 0.58))
    elif what == "candle":
        q.fill("#ffdf9a", q.oval(c, y0 + 0.30, 0.25, 0.28, 0.9), 0.5)
        q.fill("#f3ead6", q.box(c - 0.02, y0, c + 0.02, y0 + 0.22))
        q.fill("#fff2b8", q.oval(c, y0 + 0.27, 0.018, 0.045))


def window(q, st, hang="lace", life=(), lights=1, glow=0.0, cross=False):
    """A house window with its trim, the size of the whole piece: sill 0.16 m, jambs 0.13, head 0.18."""
    x0, x1, y0, y1 = 0.13, q.mw - 0.13, 0.16, q.mh - 0.18
    trim, sash = st["trim"], st.get("sash", "#e9e4d6")
    life = (life,) if isinstance(life, str) else life
    q.fill(trim)
    q.mottle(0.4, 0.8, 0.05)
    q.fill(mix(sash, "#000000", 0.45), q.box(x0, y0, x1, y1))
    q.fill(sash, q.box(x0 + 0.02, y0, x1 - 0.02, y1 - 0.02))
    bar = 0.05
    w = (x1 - x0 - bar * (lights + 1)) / lights
    mid = y0 + (y1 - y0) * 0.5
    solid = hang.split(":")[0] in ("ply", "foil")
    for i in range(lights):
        a = x0 + bar + i * (w + bar)
        b = a + w
        pane(q, a, y0 + 0.06, b, y1 - 0.05, seed_x=q.rng.uniform(0, 9), warm=glow, lights=not solid)
        if hang != "none":
            hang_in(q, a, y0 + 0.06, b, y1 - 0.05, st, hang, i)
        if not solid:
            for n, what in enumerate(life):
                if what != "cooler" and n % lights == i:
                    life_in(q, a, y0 + 0.06, b, y1 - 0.05, what, i)
        if hang != "ply":
            q.fill(sash, q.box(a, mid - 0.025, b, mid + 0.025))
            q.light(q.box(a, mid + 0.008, b, mid + 0.025), "#ffffff", 0.5)
            if cross:
                q.fill(sash, q.box((a + b) / 2 - 0.013, y0 + 0.06, (a + b) / 2 + 0.013, y1 - 0.05))
    if "cooler" in life:
        op.cooler(q, x0 + (x1 - x0) * 0.5 - 0.26, y0 + 0.01, 0.52, 0.32)
    m = q.box(x0, y0, x1, y1)
    q.shade(m * (1 - ramp(y1 - q.Y, 0.0, 0.26)), NIGHT, 0.55)
    q.shade(m * (1 - ramp(q.X - x0, 0.0, 0.08)), NIGHT, 0.45)
    if "bars" in life:                                                           # security bars
        for a in np.arange(x0 + 0.06, x1, 0.12):
            q.fill("#23211f", q.box(a - 0.012, y0 - 0.02, a + 0.012, y1 + 0.02))
        for y in (y0 + 0.10, mid, y1 - 0.10):
            q.fill("#23211f", q.box(x0 - 0.03, y - 0.015, x1 + 0.03, y + 0.015))
    if "shut" not in life:
        q.light(q.box(0, q.mh - 0.04, q.mw, q.mh), "#fffdf0", 0.5)
    q.shade(q.box(0, y1, q.mw, y1 + 0.025), STAIN, 0.6)
    q.raised(0, y0, x0, y1, 0.02, dark="#7a6a52")
    q.raised(x1, y0, q.mw, y1, 0.02, dark="#7a6a52")
    q.light(q.box(0, y0 - 0.035, q.mw, y0), "#fffdf0", 0.5)
    q.shade(q.box(0, 0, q.mw, 0.06), SOOT, 0.6)
    q.shade(ramp(q.noise(0.16, 0.5, 2), 0.6, 0.85) * q.box(0, 0, q.mw, y0 + 0.4), STAIN, 0.25)


# ------------------------------------------------------------------ things painted on a wall
def ivy(wall, a, b, y0, y1, seed=0.0, colour="#4f6f3a"):
    """Climbing from the ground, thinning toward the top and the sides."""
    r = wall.r
    x0, x1 = wall.span(a, b)
    u, v = np.clip((r.X - x0) / (x1 - x0), 0, 1), np.clip((r.Y - (y0 - wall.y0)) / (y1 - y0), 0, 1)
    env = wall.box(a, b, y0, y1) * (1 - np.abs(u - 0.5) * 2) ** 0.4 * (1.05 - v ** 1.4)
    n = r.noise(0.55, 0.45, 2) * 0.55 + r.noise(0.10, 0.10, 1) * 0.45
    m = ramp(n + env * 0.62, 0.86, 0.90) * (env > 0.02)
    r.shade(np.roll(m, (int(0.05 * r.ny / r.mh), int(0.04 * r.nx / r.mw)), (0, 1)), NIGHT, 0.55)
    r.fill(colour, m)
    leaf = r.noise(0.09, 0.09, 1)
    r.light(m * ramp(leaf, 0.55, 0.8), "#c8d878", 0.32)
    r.shade(m * (1 - ramp(leaf, 0.2, 0.48)), "#1e2c18", 0.62)


def meter(wall, a, y):
    """The electric meter, its pipe up the wall and a grey box."""
    r, x, b = wall.r, wall.x(a), y - wall.y0
    r.shade(r.box(x - 0.10, b - 0.06, x + 0.20, b + 0.36), SOOT, 0.5)
    r.fill("#8f938f", r.box(x - 0.02, b + 0.3, x + 0.02, r.mh))
    r.fill("#a4a7a0", r.box(x - 0.14, b, x + 0.14, b + 0.36))
    r.raised(x - 0.14, b, x + 0.14, b + 0.36, 0.02)
    r.fill("#dfe6e4", r.oval(x, b + 0.21, 0.09, 0.09))
    r.fill("#50585a", r.oval(x, b + 0.21, 0.06, 0.05))


def lantern(wall, a, y, colour="#2b2825"):
    r, x, b = wall.r, wall.x(a), y - wall.y0
    r.light(r.oval(x, b, 0.40, 0.45, 0.9), "#ffd890", 0.40)
    r.fill(colour, r.box(x - 0.07, b - 0.13, x + 0.07, b + 0.15))
    r.fill("#ffe6a6", r.box(x - 0.045, b - 0.09, x + 0.045, b + 0.08))
    r.fill(colour, r.poly([(x - 0.09, b + 0.10), (x + 0.09, b + 0.10), (x, b + 0.21)]))


def fairy(wall, a, b, y, sag=0.10):
    """A string of coloured lights nobody has taken down."""
    r = wall.r
    x0, x1 = wall.span(a, b)
    n = max(3, int((x1 - x0) / 0.24))
    for i in range(n):
        t = (i + 0.5) / n
        x, h = x0 + (x1 - x0) * t, y - wall.y0 - sag * abs(math.sin(t * math.pi * 3))
        c = ("#e2492f", "#e8b53a", "#4f9a56", "#4f7fc4")[i % 4]
        r.light(r.oval(x, h, 0.10, 0.10, 0.9), c, 0.5)
        r.fill(c, r.oval(x, h, 0.032, 0.045))
        if i:
            r.fill("#2d3a2c", r.line(*last, x, h + 0.04, 0.015))
        last = (x, h + 0.04)


def number(wall, text, a, y, colour="#2b2825", size=0.16):
    wall.r.letters(text, wall.x(a), y - wall.y0, size, colour, thick=0.2, thin=0.14, serif=False)


# ------------------------------------------------------------------ pieces most houses need
def swatches(s, colours):
    """Plain colours, a small square each."""
    p = {}
    for n, c in colours.items():
        p[n] = s.place(14, 14, 0.5, 0.5, name="plain " + n)
        p[n].fill(c)
        p[n].mottle(0.2, 0.2, 0.05)
    return p


def planks(r, colour, wide=0.13, worn=0.4):
    r.blocks(colour, 1.7, wide, 0.012, mix(colour, "#000000", 0.6), vary=0.05, offset=0.41)
    r.mottle(0.9, 0.5, 0.08)
    if worn:
        r.fill(mix(colour, "#cbb892", 0.6), ramp(r.noise(0.7, 0.16, 2), 0.64 - 0.05 * worn, 0.86 - 0.05 * worn), 0.4)


def railing(r, trim, step=0.12, kind="stick"):
    """A porch rail and what shows between its sticks."""
    r.fill("#34302a")
    r.fill("#5a5444", r.box(0, 0, r.mw, r.mh * 0.45) * r.noise(0.3, 0.15), 0.6)
    n = max(1, round(r.mw / step))
    for i in range(n):
        c = r.mw * (i + 0.5) / n
        half = 0.022 if kind == "stick" else step * 0.36
        r.fill(trim, r.box(c - half, 0, c + half, r.mh))
        r.shade(r.box(c + half * 0.3, 0, c + half, r.mh), STAIN, 0.4)
    for a, b in ((0, 0.10), (r.mh - 0.09, r.mh)):
        r.fill(trim, r.box(0, a, r.mw, b))
    r.light(r.box(0, r.mh - 0.03, r.mw, r.mh), "#fffdf0", 0.5)
    r.shade(r.box(0, r.mh - 0.15, r.mw, r.mh - 0.09), NIGHT, 0.5)
    r.shade(r.box(0, 0, r.mw, 0.04), SOOT, 0.5)


def roofing(r, colour, row=0.20, tab=0.32, mend=0, moss=0.0, tarp=None):
    """One slope of roof as one picture, eaves at the bottom: new shingles where it was mended, a tarp where it was not."""
    op.shingles(r, colour, row, tab)
    r.shade(ramp(r.noise(1.6, 2.4), 0.5, 0.85), SOOT, 0.35)
    for i in range(mend):
        x, y = r.rng.uniform(0.1, 0.75) * r.mw, r.rng.uniform(0.15, 0.6) * r.mh
        w, h = r.rng.uniform(1.0, 2.2), row * r.rng.integers(3, 6)
        y = round(y / row) * row
        r.fill(mix(colour, "#1d1d20" if i % 2 else "#b0a898", 0.35), r.box(x, y, x + w, y + h), 0.65)
        r.shade(r.box(x, y - 0.04, x + w, y), NIGHT, 0.5)
    if moss:
        r.fill("#6f7a45", ramp(r.noise(0.7, 0.4, 3), 0.62 - 0.2 * moss, 0.8 - 0.2 * moss) * (1 - 0.7 * ramp(r.Y, 0, r.mh)), 0.7)
    if tarp:
        x0, x1, y0, y1 = tarp
        m = r.poly([(x0, y0), (x1, y0 + 0.12), (x1 - 0.08, y1), (x0 + 0.10, y1 - 0.06)])
        r.shade(np.roll(m, (int(0.08 * r.ny / r.mh), 0), (0, 1)), NIGHT, 0.5)
        r.fill("#3a72b4", m)
        r.shade(m * r.noise(0.7, 0.3), "#1c3a66", 0.55)
        r.light(m * ramp(r.noise(0.35, 0.8), 0.6, 0.8), "#bfe0ff", 0.4)
        for x in np.arange(x0 + 0.5, x1, 1.0):                                    # battens, and a tyre to be sure
            r.fill("#9a8058", r.box(x, y0 + 0.1, x + 0.07, y1 - 0.1))
        c = (x0 + (x1 - x0) * 0.68, y0 + (y1 - y0) * 0.45)
        r.fill("#1f1e1e", r.oval(*c, 0.30, 0.30))
        r.fill("#33548a", r.oval(*c, 0.15, 0.15))


def papered(r, colour, stripe=None, dado=None, hang=()):
    """A stretch of wall indoors: paper or paint, boards below, whatever they have put up. Nothing with letters: it is turned over."""
    r.fill(colour)
    if stripe:
        r.fill(stripe, ((r.X / 0.25) % 1 < 0.36), 0.75)
    r.mottle(1.2, 1.2, 0.06)
    r.shade(r.noise(0.8, 1.6) ** 2, STAIN, 0.28)
    if dado:
        r.fill(dado, r.box(0, 0, r.mw, 0.92))
        for i in range(max(1, round(r.mw / 0.6))):
            r.raised(0.05 + i * 0.6, 0.18, 0.55 + i * 0.6, 0.80, 0.03, lit=mix(dado, "#ffffff", 0.35), dark=mix(dado, "#000000", 0.6), sunk=True)
        r.light(r.box(0, 0.88, r.mw, 0.92), "#ffffff", 0.3)
    for what, x, y in hang:
        put_up(r, what, x, y)
    r.fill("#efe7d6", r.box(0, 0, r.mw, 0.12))
    r.fill("#efe7d6", r.box(0, r.mh - 0.09, r.mw, r.mh))
    r.shade(r.box(0, r.mh - 0.13, r.mw, r.mh - 0.09), STAIN, 0.5)
    r.shade(r.box(0, 0, r.mw, 0.04), NIGHT, 0.5)


def put_up(r, what, x, y):
    """Something on a wall, (x, y) its middle."""
    def framed(w, h, frame, field):
        r.shade(r.box(x - w / 2 + 0.03, y - h / 2 - 0.05, x + w / 2 + 0.04, y + h / 2 - 0.03), SOOT, 0.5)
        r.fill(frame, r.box(x - w / 2, y - h / 2, x + w / 2, y + h / 2))
        r.fill(field, r.box(x - w / 2 + 0.05, y - h / 2 + 0.05, x + w / 2 - 0.05, y + h / 2 - 0.05))
    if what == "landscape":
        framed(0.80, 0.56, "#c4963f", "#8fb0c0")
        r.fill("#5f7348", r.box(x - 0.35, y - 0.23, x + 0.35, y - 0.03))
        r.fill("#c98d45", r.poly([(x - 0.2, y - 0.1), (x + 0.02, y - 0.1), (x - 0.09, y + 0.08)]))
        r.fill("#f2e2ae", r.oval(x + 0.2, y + 0.12, 0.05, 0.05))
    elif what == "family":
        for dx, dy, w, h in ((-0.28, 0.10, 0.26, 0.34), (0.05, 0.16, 0.22, 0.22), (0.34, 0.05, 0.28, 0.36), (0.04, -0.14, 0.30, 0.24)):
            r.fill("#3c2616", r.box(x + dx - w / 2, y + dy - h / 2, x + dx + w / 2, y + dy + h / 2))
            r.fill("#d9cdb4", r.box(x + dx - w / 2 + 0.03, y + dy - h / 2 + 0.03, x + dx + w / 2 - 0.03, y + dy + h / 2 - 0.03))
            r.fill("#7a5a48", r.oval(x + dx, y + dy + 0.02, 0.045, 0.055))
            r.fill("#50627a", r.oval(x + dx, y + dy - h * 0.32, 0.08, 0.07))
    elif what == "mirror":
        framed(0.60, 0.90, "#8a5d38", "#9fb4b4")
        r.light(r.line(x - 0.15, y - 0.35, x + 0.15, y + 0.35, 0.14, 0.05), "#ffffff", 0.35)
    elif what == "clock":
        r.fill("#3c2616", r.oval(x, y, 0.17, 0.17))
        r.fill("#f3ead6", r.oval(x, y, 0.14, 0.14))
        r.fill("#1d1a18", r.line(x, y, x + 0.03, y + 0.10, 0.02))
        r.fill("#1d1a18", r.line(x, y, x - 0.07, y + 0.02, 0.025))
    elif what in ("poster", "poster2"):                                          # a band that never made it, turned to face the room
        a, b, c = ("#1f2430", "#d8482f", "#e8c53a") if what == "poster" else ("#e0a92e", "#2f4a6e", "#f3ead6")
        r.fill(a, r.box(x - 0.30, y - 0.42, x + 0.30, y + 0.42))
        r.fill(b, r.oval(x, y + 0.06, 0.21, 0.21))
        r.fill(a, r.oval(x, y + 0.06, 0.08, 0.08))
        r.fill(c, r.poly([(x - 0.24, y - 0.34), (x + 0.24, y - 0.34), (x + 0.16, y - 0.22), (x - 0.16, y - 0.22)]))
        r.light(r.poly([(x + 0.22, y + 0.42), (x + 0.30, y + 0.42), (x + 0.30, y + 0.32)]), "#ffffff", 0.7)
    elif what == "shelf":
        r.fill("#8a5d38", r.box(x - 0.70, y - 0.03, x + 0.70, y + 0.03))
        r.shade(r.box(x - 0.70, y - 0.16, x + 0.70, y - 0.03), NIGHT, 0.4)
        for i in range(8):
            h, c = 0.16 + 0.05 * ((i * 5) % 3), ("#a8472f", "#d9c27a", "#5c7f86", "#efe6d2", "#7c9a58", "#c98d35", "#6a4a6a", "#35546c")[i]
            r.fill(c, r.box(x - 0.64 + i * 0.16, y + 0.03, x - 0.52 + i * 0.16, y + 0.03 + h))
    elif what == "hooks":
        r.fill("#6b4529", r.box(x - 0.50, y - 0.05, x + 0.50, y + 0.05))
        for i, c in enumerate(("#35546c", "#8c3f32", "#5a6b45")):
            q = x - 0.33 + i * 0.33
            r.fill(c, r.poly([(q - 0.14, y - 0.75), (q + 0.14, y - 0.75), (q + 0.05, y), (q - 0.05, y)]))
            r.shade(r.box(q + 0.02, y - 0.75, q + 0.14, y), NIGHT, 0.3)
    elif what == "drawings":
        life_in(r, x - 0.5, y - 0.4, x + 0.5, y + 0.4, "drawings")
    elif what == "tiles":
        m = r.box(0, 0.92, r.mw, 1.50)
        r.fill("#dfe3cf", m)
        r.fill("#b9b69c", m * np.maximum((r.X / 0.15) % 1 < 0.08, ((r.Y - 0.92) / 0.145) % 1 < 0.08))
        r.fill("#7c9a7a", r.box(0, 1.46, r.mw, 1.52))
    elif what == "antlers":
        r.fill("#6b4529", r.oval(x, y - 0.12, 0.14, 0.18))
        for s in (-1, 1):
            for a in ((0.04, 0.0, 0.30, 0.30), (0.17, 0.15, 0.16, 0.42), (0.25, 0.25, 0.40, 0.40)):
                r.fill("#d8c8a4", r.line(x + s * a[0], y + a[1], x + s * a[2], y + a[3], 0.035))
        r.fill("#d8c8a4", r.oval(x, y - 0.10, 0.055, 0.10))
    elif what == "guitar":
        r.fill("#a5602c", r.oval(x, y - 0.32, 0.17, 0.18))
        r.fill("#a5602c", r.oval(x, y - 0.09, 0.13, 0.13))
        r.fill("#241812", r.oval(x, y - 0.20, 0.05, 0.05))
        r.fill("#3c2616", r.box(x - 0.025, y - 0.1, x + 0.025, y + 0.52))
    elif what == "crack":
        for i, (a, b) in enumerate(((-0.4, 0.5), (0.35, 0.2), (0.1, -0.3))):
            r.fill("#6b5a48", r.line(x + a * 0.2, y + b, x + a * 0.2 + 0.18, y + b - 0.32, 0.018), 0.8)


def daylight(r, st, hang=None):
    """A window from indoors."""
    trim = st["trim"]
    r.fill(trim)
    m = r.box(0.12, 0.12, r.mw - 0.12, r.mh - 0.12)
    r.fill("#cfdcd8", m)
    r.fill("#93a878", r.box(0.12, 0.12, r.mw - 0.12, 0.12 + (r.mh - 0.24) * 0.3) * (0.7 + 0.3 * r.noise(0.2, 0.2)))
    if hang:
        hang_in(r, 0.12, 0.12, r.mw - 0.12, r.mh - 0.12, st, hang)
        r.light(m, "#fff0cc", 0.18)
    r.fill(trim, r.box(0.12, r.mh * 0.5 - 0.025, r.mw - 0.12, r.mh * 0.5 + 0.025))
    r.raised(0, 0, r.mw, r.mh, 0.03)


# ------------------------------------------------------------------ shapes
def order(axis, up, a0, a1):
    """The left and right end, as seen, of a slope that falls to the `up` side (+1 or -1) of a ridge along `axis`."""
    way = ("east" if up > 0 else "west") if axis == "z" else ("south" if up > 0 else "north")
    return (a1, a0) if way in TURNED else (a0, a1)


def gable_roof(k, pic, trim, axis, mid, a0, a1, half, y_tip, y_top, thick=0.14, under=None, far=False, board=0.20, ends=(True, True), sides=(-1, 1)):
    """Two slopes with a picture each, a board up every edge, and what you see from below. mid: where the ridge runs; half: ridge to
    tip, level; y_tip, y_top: the upper face at the tip and the ridge. pic: (region or uv) or {-1: , 1: }."""
    P = (lambda a, l, y: (mid + l, y, a)) if axis == "z" else (lambda a, l, y: (a, y, mid + l))
    t = trim.uv()
    u = (under or trim).uv()
    get = pic if isinstance(pic, dict) else {-1: pic, 1: pic}
    for s in sides:
        l, r = order(axis, s, a0, a1)
        uv = get[s].uv()
        k.quad([P(l, s * half, y_tip), P(r, s * half, y_tip), P(r, 0, y_top), P(l, 0, y_top)], uv)
        k.quad([P(l, s * half, y_tip - thick), P(r, s * half, y_tip - thick), P(r, s * half, y_tip), P(l, s * half, y_tip)], t)     # the eaves board
        if not far:
            k.quad([P(r, s * half, y_tip - thick), P(l, s * half, y_tip - thick), P(l, 0, y_top - thick), P(r, 0, y_top - thick)], u)
        for a, on in ((l, ends[0] if l == a0 else ends[1]), (r, ends[0] if r == a0 else ends[1])):
            if not on:
                continue
            lo, hi = (a, s * half), (a, 0)
            pts = [P(*lo, y_tip - board), P(*hi, y_top - board), P(*hi, y_top), P(*lo, y_tip)]
            k.quad(pts if a == r else [pts[1], pts[0], pts[3], pts[2]], t)


def steps(k, tread, way, mid, wide, at, y, n, going, uv_side):
    """Steps falling away from a wall or a deck, one box each."""
    d = AWAY[way]
    h = y / n if n else 0
    for i in range(1, n):
        top = y - h * i
        z0, z1 = at + d * going * (i - 1), at + d * going * i
        lo, hi = min(z0, z1), max(z0, z1)
        if way in ("south", "north"):
            k.up(mid - wide / 2, mid + wide / 2, lo, hi, top, tread.uv(0, 0.06, min(tread.mw, wide), tread.mh))
            getattr(k, way)(mid - wide / 2, mid + wide / 2, 0, top, z1, tread.uv(0, 0, min(tread.mw, wide), tread.mh))
            k.east(lo, hi, 0, top, mid + wide / 2, uv_side)
            k.west(lo, hi, 0, top, mid - wide / 2, uv_side)


def rail(k, r, trim, axis, a, b, at, y0, y1, thick=0.05, sides=2, top=True):
    """A length of railing: a picture on each face and a rail to lean on."""
    uv = r.uv(0, 0, min(r.mw, b - a), r.mh)
    out, into = (k.south, k.north) if axis == "x" else (k.east, k.west)
    if sides != -1:
        out(a, b, y0, y1, at + thick / 2, uv)
    if sides != 1:
        into(a, b, y0, y1, at - thick / 2, uv)
    if top:
        if axis == "x":
            k.up(a, b, at - thick / 2, at + thick / 2, y1, trim)
        else:
            k.up(at - thick / 2, at + thick / 2, a, b, y1, trim)


def papers(k, r, way, a0, a1, at, y0, y1, holes=(), start=0):
    """A wall indoors, a stretch of paper repeated and turned over so it meets itself, less its holes. way: where it faces."""
    from oc_game import wall_pieces
    n = max(1, math.ceil((a1 - a0) / r.mw - 0.15))
    w = (a1 - a0) / n
    for i in range(n):
        b0 = a0 + w * i
        for p0, p1, q0, q1 in wall_pieces(b0, b0 + w, y0, y1, holes):
            t0, t1 = (p0 - b0) / w * r.mw, (p1 - b0) / w * r.mw
            if way in TURNED:
                t0, t1 = r.mw - t1, r.mw - t0
            if (i + start) % 2:
                t0, t1 = r.mw - t0, r.mw - t1
            even(k, 0.86, 0.98, y0, y1)
            getattr(k, way)(p0, p1, q0, q1, at, r.uv(t0, q0 - y0, t1, min(r.mh, q1 - y0)))
            k.even[-1][0].append(len(k.quads))


def floor(k, r, x0, x1, z0, z1, y, big=3.2, down=False):
    nx, nz = max(1, round((x1 - x0) / big)), max(1, round((z1 - z0) / big))
    for i in range(nx):
        for j in range(nz):
            a, b, dx, dz = x0 + (x1 - x0) * i / nx, z0 + (z1 - z0) * j / nz, (x1 - x0) / nx, (z1 - z0) / nz
            uv = r.uv()
            (k.down if down else k.up)(a, a + dx, b, b + dz, y, flip(uv) if (i + j) % 2 else uv)


def jambs(k, uv, way, a0, a1, y0, y1, at, deep, sill=None):
    """The four sides of an opening through a wall. at: the outer face; deep: how far in the wall goes."""
    d = -AWAY[way] * deep
    lo, hi = min(at, at + d), max(at, at + d)
    if way in ("south", "north"):
        k.east(lo, hi, y0, y1, a0, uv)
        k.west(lo, hi, y0, y1, a1, uv)
        k.down(a0, a1, lo, hi, y1, uv)
        if sill:
            k.up(a0, a1, lo, hi, y0, sill)
    else:
        k.south(lo, hi, y0, y1, a0, uv)
        k.north(lo, hi, y0, y1, a1, uv)
        k.down(lo, hi, a0, a1, y1, uv)
        if sill:
            k.up(lo, hi, a0, a1, y0, sill)


def leaf(k, r, axis, at, a0, a1, y0, y1, edge, free):
    """A door standing open: both faces and the free edge. axis: which way the leaf runs; free: the end away from its hinge."""
    uv = r.uv()
    e = r.uv(0, 0.2, 0.05, 1.0)
    if axis == "z":
        k.east(a0, a1, y0, y1, at + edge, uv)
        k.west(a0, a1, y0, y1, at - edge, flip(uv))
        (k.north if free == a0 else k.south)(at - edge, at + edge, y0, y1, free, e)
    else:
        k.south(a0, a1, y0, y1, at + edge, uv)
        k.north(a0, a1, y0, y1, at - edge, flip(uv))
        (k.west if free == a0 else k.east)(at - edge, at + edge, y0, y1, free, e)


# ------------------------------------------------------------------ what people leave outside (and what is solid about it)
def couch(k, stuff, way, mid, back, y, w=1.75, deep=0.80, hits=None):
    """An old couch with its back to a wall. stuff: a piece of its cloth. way: where it faces. back: the wall."""
    d = AWAY[way]
    seat, arm, tall = 0.42, 0.60, 0.82
    uv, dim = stuff.uv(), stuff.uv(0, 0, stuff.mw, stuff.mh * 0.5)

    def bx(a0, a1, y0, y1, p0, p1, sides):
        """a along the wall, p out from it."""
        z0, z1 = sorted((back + d * p0, back + d * p1))
        if way in ("south", "north"):
            names = {"front": "S" if d > 0 else "N", "back": "N" if d > 0 else "S", "lo": "W", "hi": "E", "top": "U"}
            k.box(a0, a1, y0, y1, z0, z1, uv, [names[s] for s in sides], uvs={"U": dim})
        else:
            names = {"front": "E" if d > 0 else "W", "back": "W" if d > 0 else "E", "lo": "N", "hi": "S", "top": "U"}
            k.box(z0, z1, y0, y1, a0, a1, uv, [names[s] for s in sides], uvs={"U": dim})
    a, b = mid - w / 2, mid + w / 2
    bx(a + 0.18, b - 0.18, y, y + seat, 0.22, deep, ("front", "top"))
    bx(a, b, y, y + tall, 0.04, 0.24, ("front", "top", "lo", "hi", "back"))
    for p, q in ((a, a + 0.18), (b - 0.18, b)):
        bx(p, q, y, y + arm, 0.20, deep, ("front", "top", "lo", "hi"))
    if hits is not None:
        c = (mid, y + arm / 2, back + d * (deep / 2 + 0.02))
        s = (w, arm, deep - 0.04)
        hits.append((c, s) if way in ("south", "north") else ((c[2], c[1], c[0]), (s[2], s[1], s[0])))


def hoop(k, p, way, mid, y, at, w=1.10, h=0.75, stand=0.28):
    """A backboard on brackets, a ring and its net. p: {"board", "net", "trim"} pieces. y: the ring's height."""
    d = AWAY[way]
    z = at + d * stand
    south = way in ("south", "north")
    f, g = getattr(k, way), getattr(k, {"south": "north", "north": "south", "east": "west", "west": "east"}[way])
    f(mid - w / 2, mid + w / 2, y - 0.12, y - 0.12 + h, z, p["board"].uv())
    g(mid - w / 2, mid + w / 2, y - 0.12, y - 0.12 + h, z - d * 0.04, p["trim"].uv())
    c, R, r2 = z + d * 0.30, 0.23, 0.13
    pt = (lambda a, b, q: (mid + a, q, c + d * b)) if south else (lambda a, b, q: (c + d * b, q, mid + a))
    net = p["net"].uv()
    ring = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    for i in range(4):
        (a, b), (e, g2) = ring[i], ring[(i + 1) % 4]
        q = [pt(a * r2, b * r2, y - 0.42), pt(e * r2, g2 * r2, y - 0.42), pt(e * R, g2 * R, y), pt(a * R, b * R, y)]
        k.quad(q, net)
        k.quad([q[1], q[0], q[3], q[2]], net)
    lo, hi = sorted((at, z))
    if south:
        k.box(mid - 0.05, mid + 0.05, y + 0.12, y + 0.22, lo, hi, p["trim"].uv(), "EWUD")
    else:
        k.box(lo, hi, y + 0.12, y + 0.22, mid - 0.05, mid + 0.05, p["trim"].uv(), "NSUD")


def hoop_paint(s):
    b = s.place(44, 32, 1.10, 0.75, name="hoop backboard")
    b.fill("#ece8dc")
    b.mottle(0.4, 0.4, 0.06)
    for q in ((0.03, 0.03, 1.07, 0.72), (0.36, 0.14, 0.74, 0.46)):
        b.fill("#c0472c", np.maximum(b.box(*q) - b.box(q[0] + 0.045, q[1] + 0.045, q[2] - 0.045, q[3] - 0.045), 0))
    for x in (0.2, 0.55, 0.9):
        b.drip(x, 0.7, 0.5, 0.07, RUST, 0.5)
    n = s.place(24, 24, 0.46, 0.42, name="hoop net")
    n.fill("#3a3632")
    for sgn in (1, -1):
        n.fill("#e9e4d6", np.abs(((n.X + sgn * n.Y) / 0.11) % 1 - 0.5) < 0.16, 0.9)
    n.fill("#d0541f", n.box(0, 0.35, 0.46, 0.42))
    return {"board": b, "net": n}


def solid_boxes(obj, hits):
    """Add boxes (centre, size) in the game's axes to a solid shape."""
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    for c, s in hits:
        vs = [bm.verts.new((c[0] + sx * s[0] / 2, -(c[2] + sz * s[2] / 2), c[1] + sy * s[1] / 2)) for sx in (-1, 1) for sz in (-1, 1) for sy in (-1, 1)]
        for f in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)):
            bm.faces.new([vs[i] for i in f])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(obj.data)
    bm.free()


class Script:
    """A model script with no build() of its own, for borrow_solid."""

    def __init__(self, path):
        self.path = path

    def build(self):
        import runpy
        runpy.run_path(self.path)


def houses(file, today, styles, paint, model, notes, only=None):
    """Build each painting of a house, near and far. today: the model it replaces, for its solid shape. paint(st, png) ->
    (sheet, pieces); model(sheet, pieces, st, far, hits) -> a baked Skin."""
    import importlib
    import oc_build as oc
    here = os.path.dirname(os.path.abspath(file))
    root = os.path.dirname(here)
    base = os.path.basename(file)[:-3]
    only = os.environ["OC_ONLY"].split(",") if "OC_ONLY" in os.environ else only
    for tail, st in styles.items():
        if only is not None and tail not in only:
            continue
        name = base + tail
        png = os.path.join(here, "data", name + "_sheet.png")
        with open(os.path.join(here, today + ".py"), encoding="utf-8") as f:
            whole = "\ndef build(" in f.read()
        solid = op.borrow_solid(importlib.import_module(today) if whole else Script(os.path.join(here, today + ".py")), name)
        s, p = paint(st, png)
        hits = []
        k = model(s, p, st, False, hits)
        if k.inner is None:
            k.make(name, png)
        else:
            k.make(name, png, part="outside")
            k.make("inside", png, part="inside")
            print("OC_BUILD   of which outside %d, inside %d" % (2 * k.inner, 2 * (len(k.quads) - k.inner)))
        solid_boxes(solid, hits) if hits else None
        solid.name = "solid-colonly"
        op.export_painted(name, root, "%s One role, `painted`, in its own colours: not for a block to tint. %sSame solid shape as %s%s." % (
            notes, "The rooms are a part of their own, `inside`. " if k.inner is not None else "", today,
            ", and %d thing%s left outside" % (len(hits), "" if len(hits) == 1 else "s") if hits else ""))
        oc.reset()
        small = png.replace("_sheet", "_far_sheet")
        s.save(small, shrink=4)
        k = model(s, p, st, True, [])
        k.make(name + "_far", small)
        op.export_painted(name + "_far", root, "From far off: the same picture a quarter the size, one surface. No solid shape.")
        oc.reset()
